---
id: 7be72e05-e9d9-4eab-96f4-99bfb1985731
---

# Background Jobs and Queues 2: Using Jobs Safely

**Using a job safely means every producer enqueues at its honest moment under a dedupe key, every delayed or lost piece of work is still findable in Postgres, and every worker can be stopped without losing the job in its hands.**

## Before you start
<!-- bite: 48c5737a-1104-4068-b5d9-e9cec78d1d1d -->

You should have the Postgres queue, `PgJobs` door, processors and `worker.py` from [[backend/frameworks/flask/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1: Queues and a Worker]].

After this lesson you will be able to:

1. Delay jobs with `available_at` and schedule maintenance kinds with a planner tick whose dedupe keys name the slot.
2. Close the crash gap between two writes with a sweeper that re-derives lost work from Postgres truth.
3. Stop workers politely under SIGTERM, watch queue counts behind a staff gate, and test processors as plain functions.

## What using a job safely means
<!-- bite: b7f3cf42-4391-410a-8b13-df481293db53 -->

The queue and worker run. So how do jobs get scheduled for later, what happens to work lost between two writes, how do workers stop politely, and how do we know the queues are healthy? The queue mechanics from part 1 are the easy half; this lesson is the discipline around them.

This is part 2 of 3. Part 3 makes the daily timetable trustworthy.

## Where we stopped
<!-- bite: 96a24f16-cbc9-4c27-90ae-38e62d3783a3 -->

Part 1 left three producers half-wired: the receipt rides in its transaction, but the delivery wakeup and the photo job enqueue *after* their main writes, and nothing runs later or on a timetable. Crash between those two writes and the work is gone — the one gap the Postgres queue didn't close by itself.

## Terms used in this lesson
<!-- bite: ba8a7674-6c7b-4318-9d2c-68bc1840e41d -->

1. **Delayed job**: This is a job whose `available_at` is in the future. It sits in the table, invisible to claims, until its time arrives.
2. **Planner tick**: This is a small periodic check that enqueues scheduled kinds for the current slot. Naming the slot in the dedupe key is what stops five workers enqueueing five copies.
3. **Sweeper**: This is a scheduled job that compares Postgres truth against the queue and re-enqueues anything missing, under the same dedupe keys, so repeats are no-ops.

## Step 1: using the jobs (the producers, finished)
<!-- bite: ed78d163-394a-4f1d-9505-82ab14f6edfe -->

Three producers now call the one door from part 1, `Jobs`, and each at its honest moment:

```python
# payments settle (inside mark_succeeded's transaction, from Background Jobs 1):
self._jobs_store.enqueue(
    "send_receipt", {"payment_id": row["id"]},
    dedupe_key=f"receipt-{row['id']}", conn=conn,
)

# orders ready (update_status, after the status change):
delivery_id = self._deliveries.enqueue(delivery_webhook_url, "order.ready", {...})   # Payments and Webhooks 3's row
if self._jobs is not None:
    self._jobs.deliver_webhook(delivery_id)                                          # wakeup, dedupe webhook-<id>

# photo upload (Security 2's route, after save_photo):
if jobs is not None:
    jobs.process_photo(dish_id, file_name)                                           # dedupe photo-<file_name>
```

The receipt enqueue is the special one: it happens **on the transaction's connection**, so the job and the paid order commit or roll back together. The other two are ordinary enqueues after their own writes — and the sweeper in Step 3 exists precisely because "after" can crash.

## Step 2: later, and on a timetable
<!-- bite: 97239efb-6292-40b7-bff8-0f4eab66f5ea -->

**Delayed jobs.** Some work should happen *later*. Say Mama wants a "how was your food?" email an hour after an order is collected. When the kitchen marks an order `collected`, the service enqueues with a delay:

```python
store.enqueue(
    "send_review_request", {"order_id": order["id"]},
    dedupe_key=f"review-{order['id']}", delay_seconds=3600,
)
```

The job sits in `jobs` with `available_at` an hour out, `status='queued'`, invisible to `claim_due` until the clock passes. A restart loses nothing — it's a row. (The review-request processor itself is a `send_receipt`-shaped plain function: read the order, mail the customer. It earns no new machinery.)

**Scheduled jobs.** Payments and Webhooks 2's safety net: once an hour, check every payment that's still `started` after 15 minutes. In our Postgres shape there is no broker scheduler to upsert into; instead the worker runs a **planner tick** — a small loop beside the claim loop that, every 60 seconds, asks "which scheduled slots became due?" and enqueues one job per slot, deduped by slot name:

```python
def planner_tick(store, now) -> None:
    hour_slot = now.strftime("check-unsettled-%Y-%m-%dT%H")
    store.enqueue("check_unsettled", {}, dedupe_key=hour_slot)
    ten_slot = now.strftime("sweep-lost-%Y-%m-%dT%H:%M")[:17] + "0"   # bucket to the 10-minute mark
    store.enqueue("sweep_lost", {}, dedupe_key=ten_slot)
```

(Five workers ticking at once enqueue the same slot key five times; the partial unique index admits one. That is the whole trick — naming the slot *is* the schedule's memory, and part 3 builds the trustworthy version of it with run claims and catch-up policies. Here the dedupe key alone prevents duplicates; a missed hour while every worker is down is simply missed, which part 3 fixes properly.)

The planner runs as a daemon thread in `worker.py`, started beside the claim loop and stopped by the same event:

```python
def planner():
    while not stop.wait(60):
        plan_tick(deps.jobs_store, datetime.now(timezone.utc))

planner_thread = threading.Thread(target=planner, daemon=True, name="planner")
planner_thread.start()
```

The maintenance processors look at the job kind:

```python
def check_unsettled(deps, payload: dict) -> dict:
    stuck = deps.payments.started_between(minutes=15, hours=24)
    for payment in stuck:
        deps.payments_service.settle(
            payment.reference, deps.provider.verify(payment.reference)
        )
    return {"checked": len(stuck)}


def sweep_lost(deps, payload: dict) -> dict:
    receipts = deps.payments.paid_without_receipt(minutes=10)
    for payment_id in receipts:
        deps.jobs.send_receipt(payment_id)

    deliveries = deps.deliveries.undelivered_older_than(minutes=10)
    for delivery_id in deliveries:
        deps.jobs.deliver_webhook(delivery_id)

    return {"receipts": len(receipts), "webhooks": len(deliveries)}
```

Every payment goes through the same `settle` as the webhook and the verify route. That's three doors into one room, and the room is safe to enter twice. (`started_between` is one `SELECT … WHERE status = 'started'` with `make_interval` bounds; `paid_without_receipt` is its succeeded sibling. Both belong on the payments repository next to `receipt_details`.)

## Step 3: the gap that remains, and the sweeper
<!-- bite: 8abf300b-79e9-40ee-9ebe-c0071e3f2138 -->

With the queue in Postgres, the classic two-database gap (commit in Postgres, enqueue in Redis, crash between) is mostly gone — the receipt job literally shares `mark_succeeded`'s transaction. What remains is every *other* producer: the delivery wakeup enqueued after the status change, the photo job after the upload. Crash between those writes and the work is lost.

The fix is the same reasoning as before: let **Postgres be the truth** and check it now and then. Everything a job is about is already written down: a paid payment with no `receipt_sent_at`, a webhook delivery with no `delivered_at`. So every 10 minutes the sweeper (Step 2's scheduled job) looks for those and queues them again, as `sweep_lost` above shows.

This is safe because of the dedupe keys from Background Jobs 1. If the job does exist (it's just waiting for its next retry), enqueueing again with the same key does nothing. If it was really lost, now it exists. The "older than 10 minutes" stops the sweeper from racing with work queued a second ago and about to run. (Both queries also exclude terminal rows: `undelivered_older_than` leaves out deliveries given up on — parked at `9999-01-01` — so the sweeper doesn't resurrect them every 10 minutes. Part 4's lesson is the same shape for refunds: `requested` older than 10 minutes gets re-queued under its dedupe key.)

## Seeing the sweeper
<!-- bite: 59de7e15-ffe5-428b-80f7-4fe225b1748c -->

The crash from this step, and how the sweeper fills the gap.

![Closing the crash gap: the delivery wakeup is lost between the status write and the enqueue; every 10 minutes sweep-lost finds paid payments with no receipt_sent_at and undelivered webhooks older than 10 minutes from Postgres truth and re-queues them under their dedupe keys, so a repeat is ignored, the lost one is restored once, and the worker sends then marks](../../../images/fl-sweeper.svg)

## Step 4: stopping workers politely (the rest of the story)
<!-- bite: 32d77189-3671-4df9-afad-cc42006907da -->

Background Jobs 1's `worker.py` already wires signals: SIGTERM (what a deploy sends) sets the stop event, the claim loop stops taking new work, the executor drains in-flight threads, and only then do the clients and pool close. Part 2's job is to make you trust it, and to know its edges:

1. **Finish in hand, take nothing new.** `stop.is_set()` is checked before every claim, and `executor.shutdown(wait=True)` awaits running jobs rather than cancelling them. A photo job gets its seconds; a webhook POST gets its 5-second timeout horizon. Nothing half-sends. The heartbeat threads stop with their jobs (`beat_stop.set()` in `run_one`'s `finally`), and they are daemons besides — if the process dies anyway, a heartbeat dies too and the lease simply runs out.
2. **The lease is the backstop, not the plan.** If a worker is SIGKILLed anyway, its running jobs' leases expire within a minute and another worker reclaims them (`claim_due`'s expired-running branch). Polite shutdown is the common case; the lease is the guarantee.
3. **Jobs must be fairly short.** A job that takes 20 minutes can't finish politely in the few seconds a deploy gives it. Split long work into many small jobs. [[backend/frameworks/flask/08-production/085-production-config-and-docker-1|Production Config and Docker 1]] does the same dance for the web server.
4. **Second signal means "now".** Pressing Ctrl+C twice (SIGINT again) sets the same event — the drain still finishes in-flight work first, because the handler only sets an event. Only SIGKILL cancels mid-job, and then the lease story applies: the job is reclaimed and redone. That is acceptable *because* every processor here is idempotent-safe (send-then-mark where duplication is benign, delivery-row state where it isn't).

Press Ctrl+C on `uv run python worker.py` while a photo is processing and watch it finish first; then SIGKILL a worker mid-photo in a scratch run and watch another (or the restarted) worker reclaim it after the lease.

## Step 5: watching the queues
<!-- bite: c913ba84-e72f-46fa-84f2-b795720c866a -->

You'll want to know: how many jobs are waiting? Which failed, and why? A queue that's quietly growing is a problem you want to see on Tuesday, not discover on Friday.

1. **Counts.** One query over the table you already have:

   ```sql
   SELECT kind, status, count(*) FROM jobs GROUP BY kind, status ORDER BY kind, status;
   ```

   Expose it behind staff permission on the admin blueprint from Authorization 2 (`require_permission("order:list-all")` as the staff gate — naming a dedicated `jobs:read` action is the obvious next policy addition, one line in `PERMISSIONS` plus its gap-test row):

   ```python
   @admin_bp.get("/queues")
   @require_permission("order:list-all")
   def queue_counts():
       return ok(jobs_store.counts())
   ```

   Observability 2 and 3 turns the same numbers into graphs and alerts.
2. **A dashboard** would be a ready-made page listing queues and jobs with a retry button. It shows job payloads and errors, so it must only ever be reachable by admins, never on the open internet — one more reason job data holds ids, not personal details. Ours is the counts route above until the need is proven.

(This route adds one operation: regenerate the spec, pin 41 → **42**. Derive it from the served document as every pin change in this subject has.)

## Step 6: testing jobs
<!-- bite: 17e0cdcc-ee8f-4e0d-b5af-ff56b9fe342c -->

**Processors are plain functions**, so they're tested like services, with no worker at all:

```python
def test_send_receipt_sends_once():
    sent = []

    class FakeMailer:
        def send(self, *, to, subject, text):
            sent.append(to)

    deps.mailer = FakeMailer()
    first = send_receipt(deps, {"payment_id": 17})
    second = send_receipt(deps, {"payment_id": 17})
    assert (first, second) == ("sent", "skipped")
    assert sent == ["ada@test.example"]
```

**HTTP/service tests use a recording `Jobs`.** The in-memory store from Testing 1's `build_test_app` doubles as the recorder: its `enqueue` appends `(kind, payload, dedupe_key)` to a list you assert on. Then a test can check "a signed `charge.success` webhook queues exactly one receipt, and settling it three times still queues one" — the assertion that matters in Background Jobs 1, without a worker ever running.

**An integration test with the real queue** checks the wiring once, in Testing 2's style: insert a job that fails twice then succeeds (a processor with a counter in a table flag), run `run_worker` against the test database with a stop event set after the fact, and assert the attempt count and final `done`. Use the `_test` database and the name check from Testing 2 — `reset_data` truncates `jobs` and the rest of the new tables along with everything else (add them to its `TRUNCATE` list as the tables land).

## The Python in this lesson
<!-- bite: 0d02c262-1cc9-43f7-af66-071efce413df -->

1. **`signal.signal` + a `threading.Event` stop**: The handler runs in the main thread between polls and only sets the event. Unlike an async loop's signal callback there is no loop to wake — the worker thread *is* the polling loop, and `stop.wait(poll)` is its interruptible sleep.
2. **`stop.wait(60)` in the planner thread**: The same interruptible sleep, one level up. Setting the event wakes the planner instantly at shutdown instead of letting it linger a minute.
3. **`now.strftime("check-unsettled-%Y-%m-%dT%H")`**: Slot naming by formatting the clock — the dedupe key *is* the schedule's memory, no cron library required at this scale.
4. **`GROUP BY kind, status` counts**: One aggregate query over the queue table is the whole dashboard data source; there is no separate metrics pipeline to keep in step.
5. **A fake with a plain `def send(...)`**: Test doubles for sync protocols are plain functions — a Flask subject's processors block, so their fakes block too, and a `ThreadPoolExecutor` thread runs them exactly as the tests call them.

## Your project so far
<!-- bite: 16f9c2d0-d406-48a9-8c94-c065c8223ff2 -->

```text
mama-put/
├── openapi.json                  ← regenerated: 42 operations (admin queues route)
├── worker.py                     ← planner thread beside the claim loop, same stop event
└── app/
    ├── admin/routes.py           ← gains GET /queues (staff-gated counts)
    ├── jobs/
    │   ├── processors.py         ← gains check_unsettled, sweep_lost (maintenance kinds)
    │   └── schedules.py          ← NEW: planner_tick (slot-named dedupe), grows the timetable in part 3
    ├── orders/service.py         ← ready enqueues the delivery row + wakeup job (finished wiring)
    └── payments/
        └── pg_repository.py      ← started_between / paid_without_receipt for the maintenance jobs
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 88caa858-51e0-43c3-b32f-1594ac591da0 -->

1. **Scheduled jobs via `while True: sleep; enqueue` in N workers.** N copies enqueue N times. Name the slot; dedupe on it.
2. **A sweeper without dedupe keys.** It becomes a duplicator. Every re-queue path must use the same key the original used.
3. **Sweeping too eagerly.** "Older than 10 minutes" is what stops the sweeper racing live work. Younger thresholds re-send in-flight jobs.
4. **Cancelling in-flight jobs on shutdown.** Drain first (`executor.shutdown(wait=True)`), close last. Leases are the backstop for SIGKILL, not the plan.
5. **Testing processors only through the worker.** Plain-function processors test in milliseconds with fakes; the worker loop needs one integration outing, not a unit suite.

## Check your understanding
<!-- bite: 4538c5ac-882b-48f3-b278-d5b8239f6b16 -->

Try each one before you open the answer.

1. <!-- q: open id="b764aafc" -->
   A review-request email should go out one hour after collection. How is that expressed in this queue, and what happens if every worker is down for that hour?

   <details><summary>Answer</summary>

   Enqueue with `available_at` an hour out (`delay_seconds=3600`) and dedupe key `review-<order_id>`. If the workers are down, the row simply waits in Postgres; the first claim after recovery picks it up late, not never — which is the behaviour a review request wants (part 3 examines when "late" is wrong).

   </details>

2. <!-- q: mcq id="fa6675ae" -->
   The sweeper finds a paid payment whose receipt job *does* exist (queued 11 minutes ago, worker busy). It enqueues `send_receipt` again. What happens?

   - [x] Nothing: the dedupe key `receipt-<payment_id>` already exists, so the insert is a no-op
   - [ ] A second job queues and Ada gets two receipts
   - [ ] The existing job is cancelled and replaced
   - [ ] Postgres errors and the sweeper fails

   <details><summary>Answer</summary>

   The partial unique index on `dedupe_key` swallows the duplicate. That is what makes sweeping safe to run blindly every 10 minutes.

   </details>

3. <!-- q: open id="1913cc00" -->
   A deploy sends SIGTERM while a photo job is mid-thumbnail. Walk through what each layer does, in order.

   <details><summary>Answer</summary>

   The signal handler sets the stop event; the claim loop claims nothing new; the executor drain (`shutdown(wait=True)`) runs the photo to completion and stops its heartbeat; only then do the clients and pool close and the process exit. If the process were SIGKILLed instead, the job's lease would expire in a minute and another worker would redo the thumbnail — wasted work, not lost work.

   </details>

4. <!-- q: mcq id="e2a02e09" -->
   Counts show `deliver_webhook` failed = 40 and growing, others zero. What is the counts route for, in one sentence?

   - [x] Seeing a quietly growing failure backlog on Tuesday instead of discovering it Friday — per-kind, per-status numbers behind a staff gate
   - [ ] Replacing the worker's retry logic
   - [ ] Letting customers retry their own jobs
   - [ ] Proving the queue is Postgres-backed

   <details><summary>Answer</summary>

   `GET /admin/queues` groups `jobs` by kind and status; a growing failed count with a reason in `last_error` is the earliest warning a partner or a processor is broken.

   </details>

5. <!-- q: open id="fa59efe2" -->
   Why test processors as plain functions with recording fakes instead of only through a running worker?

   <details><summary>Answer</summary>

   The processor owns the rule ("send once, skip if sent"); the worker owns transport (claim, retry, shutdown). Testing the rule directly is milliseconds-fast and pinpoints failures; the worker loop gets one integration test for the transport. Testing everything through the worker would tangle the two and slow the suite to the queue's pace.

   </details>

6. <!-- q: mcq id="6473caf6" -->
   Five worker processes each run the planner tick for the 14:00 slot. How many `check_unsettled` jobs exist for 14:00 afterwards?

   - [x] One: the dedupe key `check-unsettled-<date>T14` admits a single insert, the other four are no-ops
   - [ ] Five, one per worker
   - [ ] None until a worker claims one
   - [ ] One per worker per minute boundary crossed

   <details><summary>Answer</summary>

   The slot name is the dedupe key, so exactly one insert wins no matter how many planners tick — the same partial-unique-index trick as the idempotency keys, now naming time slots instead of requests.

   </details>

## Practice
<!-- bite: dbbd5d4a-a4f2-4019-ba3d-b3f45681f859 -->

1. Point the review-request delay at a real collected order: enqueue, watch `available_at` in `psql`, confirm the job runs only after the delay (use 10 seconds while practising, not an hour).
2. Simulate the crash gap: stop the worker, settle a payment via webhook (receipt job queued in-transaction), then delete the *delivery wakeup* job row by hand (`DELETE FROM jobs WHERE kind='deliver_webhook'`). Restart the worker and watch the sweeper re-queue it within its tick, exactly once.

**Done when** the delayed job demonstrably waits for its `available_at`, the deleted wakeup job is resurrected by the sweeper exactly once (one delivery, `webhooks: 1` in its return), and `/admin/queues` shows the counts moving.

## Before moving on
<!-- bite: 4ab46b1f-8263-49db-88a7-178c27f317e2 -->

Jobs are delayed, scheduled, swept, watched and politely stopped. The remaining scheduling hole is the daily kind: a summary that must run once per Lagos day, survive outages without losing days or doubling, and be able to answer "did Tuesday's run happen?".

**Next:** [[backend/frameworks/flask/05-what-real-products-need/041-background-jobs-3|Background Jobs and Queues 3: A Scheduler You Can Trust]]. Lagos time with `zoneinfo`, one run per slot claimed in Postgres, catch-up policies, and schedules as code.

## Related
<!-- bite: 6d2e1b30-d885-4a91-900b-a88ea5d9d2bc -->

- [[backend/frameworks/flask/05-what-real-products-need/039-background-jobs-1|Previous: Background Jobs and Queues 1]]
- [[backend/frameworks/flask/04-who-can-do-what/035-testing-2|Testing 2]] — the `_test` database discipline the queue integration test reuses

## About this lesson
<!-- bite: c6176530-3f2d-473b-b979-d671c93214f9 -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/040-background-jobs-2|Background Jobs and Queues 2]] in Flask idiom (planner tick on a daemon thread stopped by the same `threading.Event` as the claim loop; `signal.signal` setting an event the threaded executor drains on), and not run as a whole. Verified in scratch while writing: slot-named planner enqueues dedupe to one row across repeated ticks, the sweeper's queries exclude given-up deliveries parked at `9999-01-01`, queue counts answer staff 200 / customer 403 / anon 401 through the real test client, and a worker run completes a queued receipt job and stamps `receipt_sent_at`. Scratch ran on `postgres:16-alpine`; lessons pin `postgres:17` (official runs queued in LIVE-RUNS). Contract pin 41 → 42 (admin queues route, one mount in this subject).
- **Level:** Intermediate → Advanced. Lesson 40, part 2 of 3 on background jobs, in [[backend/frameworks/flask/index|Flask]]. Covers delayed jobs via `available_at`, slot-named planner ticks, the sweeper re-deriving lost enqueues from Postgres truth under dedupe keys, polite SIGTERM shutdown with executor drain and lease backstop, staff-gated queue counts, and testing processors as plain functions.
