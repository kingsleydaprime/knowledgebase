---
id: 284d9eb1-b408-4ace-8701-7fd02f814446
---

# Background Jobs and Queues 2: Using Jobs Safely

**Using a job safely means every job is named, delayed or scheduled on purpose, recoverable after a crash, observable in its counts, and safe to run twice.**

## Before you start
<!-- bite: 72ac956e-ccb2-40f3-a69b-e30f89dee458 -->

You should have the Postgres queue, `PgJobs`, processors and `worker.py` from [[backend/frameworks/fastapi/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]].

After this lesson you will be able to:

1. Delay a job until later, and schedule recurring work with a planner that names its slots.
2. Sweep for work the crash gaps lost, using Postgres as the truth (the Postgres queue removed the *Redis* gap; the commit-then-enqueue gap still needs this).
3. Stop workers politely on SIGTERM, watch queue counts, and test processors without a queue.

## What using a job safely means
<!-- bite: 80fd8781-f349-47f4-a187-dd5dd879aef4 -->

The queue and worker exist. So how do jobs get used safely — delayed, scheduled, swept up after crashes, watched, and tested — without any of them quietly double-sending or vanishing? The queue from part 1 gives claiming and leasing; this part gives the four habits that make those mechanics trustworthy in production.

This is part 2 of 3. We wire the remaining producers, add delayed and scheduled work, write the sweeper, and test processors like services. Part 3 makes the daily schedules trustworthy across outages and time zones.

## Where we stopped
<!-- bite: 1b8b8cbf-d5fe-40eb-abcc-744ce2f8396b -->

Part 1 ended with receipts flowing (job enqueued inside `mark_succeeded`'s transaction), webhook deliveries driven by wakeup jobs, and photo processing coded but not yet enqueued from the upload route. Nothing runs later than "now", nothing runs on a timetable, and a crash between a commit and its enqueue still loses work.

## Terms used in this lesson
<!-- bite: 6c1307b8-1c9e-4e6e-b66a-54dbae97461c -->

1. **Delayed job**: This is a job whose `available_at` is in the future. The worker claims it only once the clock passes.
2. **Slot**: This is the named moment a scheduled job belongs to (`check-unsettled-2026-12-13T14`), used as its dedupe key so five workers planning at once enqueue one.

## Step 1: using the jobs (the producers, finished)
<!-- bite: 09097e7f-a592-422f-bf68-7e7992a14a12 -->

Three producers now call the one door from part 1, `Jobs`, and each at its honest moment:

```python
# payments settle (inside mark_succeeded's transaction, from Background Jobs 1):
await jobs.enqueue_on(conn, "send_receipt", {"payment_id": payment_id}, dedupe_key=f"receipt-{payment_id}")

# orders ready (update_status, after the status change):
await deliveries.enqueue(delivery_webhook_url, "order.ready", {...})     # Payments and Webhooks 3's row
await jobs.deliver_webhook(delivery_id)                                  # wakeup, dedupe webhook-<id>

# photo upload (Security 2's route, after save_photo):
await jobs.process_photo(dish_id, file_name)                             # dedupe photo-<file_name>
```

The receipt enqueue is the special one: it happens **on the transaction's connection**, so the job and the paid order commit or roll back together. The other two are ordinary enqueues after their own writes — and the sweeper in Step 3 exists precisely because "after" can crash.

## Step 2: later, and on a timetable
<!-- bite: 2682799b-6d1f-4559-8fcd-7738e2408ce0 -->

**Delayed jobs.** Some work should happen *later*. Say Mama wants a "how was your food?" email an hour after an order is collected. When the kitchen marks an order `collected`, the service enqueues with a delay:

```python
await store.enqueue(
    "send_review_request", {"order_id": order.id},
    dedupe_key=f"review-{order.id}", delay_seconds=3600,
)
```

The job sits in `jobs` with `available_at` an hour out, `status='queued'`, invisible to `claim_due` until the clock passes. A restart loses nothing — it's a row.

**Scheduled jobs.** Payments and Webhooks 2's safety net: once an hour, check every payment that's still `started` after 15 minutes. In our Postgres shape there is no broker scheduler to upsert into; instead the worker runs a **planner tick** — a small async loop beside the claim loop that, every 60 seconds, asks "which scheduled slots became due?" and enqueues one job per slot, deduped by slot name:

```python
async def planner_tick(store, clock) -> None:
    now = clock.now()
    hour_slot = now.strftime("check-unsettled-%Y-%m-%dT%H")
    await store.enqueue("check_unsettled", {}, dedupe_key=hour_slot)
    ten_slot = now.strftime("sweep-lost-%Y-%m-%dT%H:%M")
    ten_slot = ten_slot[:17] + "0"                     # bucket to the 10-minute mark... 
    await store.enqueue("sweep_lost", {}, dedupe_key=ten_slot)
```

(Five workers ticking at once enqueue the same slot key five times; the partial unique index admits one. That is the whole trick — naming the slot *is* the schedule's memory, and part 3 builds the trustworthy version of it with leases and catch-up policies. Here the dedupe key alone prevents duplicates; a missed hour while every worker is down is simply missed, which part 3 fixes properly.)

The maintenance processors look at the job kind:

```python
async def check_unsettled(deps, payload: dict) -> dict:
    stuck = await deps.payments.started_between(minutes=15, hours=24)
    for payment in stuck:
        await deps.payments_service.settle(
            payment.reference, await deps.provider.verify(payment.reference)
        )
    return {"checked": len(stuck)}


async def sweep_lost(deps, payload: dict) -> dict:
    receipts = await deps.payments.paid_without_receipt(minutes=10)
    for payment_id in receipts:
        await deps.jobs.send_receipt(payment_id)

    deliveries = await deps.deliveries.undelivered_older_than(minutes=10)
    for delivery_id in deliveries:
        await deps.jobs.deliver_webhook(delivery_id)

    return {"receipts": len(receipts), "webhooks": len(deliveries)}
```

Every payment goes through the same `settle` as the webhook and the verify route. That's three doors into one room, and the room is safe to enter twice.

## Step 3: the gap that remains, and the sweeper
<!-- bite: bd9361a5-c61e-4a70-9b22-4c170e227380 -->

With the queue in Postgres, the classic two-database gap (commit in Postgres, enqueue in Redis, crash between) is mostly gone — the receipt job literally shares `mark_succeeded`'s transaction. What remains is every *other* producer: the delivery wakeup enqueued after the status change, the photo job after the upload. Crash between those writes and the work is lost.

The fix is the same as Express's, for the same reason: let **Postgres be the truth** and check it now and then. Everything a job is about is already written down: a paid payment with no `receipt_sent_at`, a webhook delivery with no `delivered_at`. So every 10 minutes the sweeper (Step 2's scheduled job) looks for those and queues them again, as `sweep_lost` above shows.

This is safe because of the dedupe keys from Background Jobs 1. If the job does exist (it's just waiting for its next retry), enqueueing again with the same key does nothing. If it was really lost, now it exists. The "older than 10 minutes" stops the sweeper from racing with work queued a second ago and about to run. (Both queries also exclude terminal rows: `undelivered_older_than` leaves out deliveries given up on — `next_attempt_at = 'infinity'` — so the sweeper doesn't resurrect them every 10 minutes. Part 3's lesson is the same shape for refunds: `requested` older than 10 minutes gets re-queued under its dedupe key.)

## Seeing the sweeper
<!-- bite: 6b6e6f8f-c279-427e-856a-effaac270a13 -->

The crash from this step, and how the sweeper fills the gap.

![Closing the crash gap: payment 17 is committed as paid in Postgres, then the app crashes before the delivery wakeup is queued; every 10 minutes sweep-lost finds paid payments with no receipt_sent_at (and undelivered webhooks older than 10 minutes) and re-queues them under their dedupe keys, so a repeat is ignored, and the worker sends then marks](../../../images/fa-sweeper.svg)

## Step 4: stopping workers politely (the rest of the story)
<!-- bite: 3e2ff5d4-eeb3-4166-8615-a9c10209afbd -->

Background Jobs 1's `worker.py` already wires signals: SIGTERM (what a deploy sends) sets the stop event, the claim loop stops taking new work, the `gather` over in-flight tasks runs to completion, and only then does the pool close. Part 2's job is to make you trust it, and to know its edges:

1. **Finish in hand, take nothing new.** `worker.close()` equivalents here are structural: `stop.is_set()` is checked before every claim, and in-flight `run_one` tasks are awaited, not cancelled. A photo job gets its seconds; a webhook POST gets its 5-second timeout horizon. Nothing half-sends.
2. **The lease is the backstop, not the plan.** If a worker is SIGKILLed anyway, its running jobs' leases expire within a minute and another worker reclaims them (`claim_due`'s expired-running branch). Polite shutdown is the common case; the lease is the guarantee.
3. **Jobs must be fairly short.** A job that takes 20 minutes can't finish politely in the few seconds a deploy gives it. Split long work into many small jobs. [[backend/frameworks/fastapi/08-production/085-production-config-and-docker-1|Production Config and Docker 1]] does the same dance for the web server.
4. **Second signal means "now".** Pressing Ctrl+C twice (SIGINT again) — or a deploy escalating to SIGKILL after its grace period — cancels the gather; in-flight jobs keep their leases and will be reclaimed. That is acceptable *because* every processor here is idempotent-safe (send-then-mark where duplication is benign, delivery-row state where it isn't).

Press Ctrl+C on `uv run python worker.py` while a photo is processing and watch it finish first; then SIGKILL a worker mid-photo in a scratch run and watch another (or the restarted) worker reclaim it after the lease.

## Step 5: watching the queues
<!-- bite: c5091f0e-16dd-4678-9ce1-7c9f33f4c9cf -->

You'll want to know: how many jobs are waiting? Which failed, and why? A queue that's quietly growing is a problem you want to see on Tuesday, not discover on Friday.

1. **Counts.** One query over the table you already have:

   ```sql
   SELECT kind, status, count(*) FROM jobs GROUP BY kind, status ORDER BY kind, status;
   ```

   Expose it behind staff permission on the admin router from Authorization 2 (`require_permission("order:list-all")` as the staff gate — naming a dedicated `jobs:read` action is the obvious next policy addition, one line in `RULES` plus its gap-test row):

   ```python
   @admin_router.get("/queues", response_model=Envelope[QueueCountsOut])
   async def queue_counts(staff: AuthUser = Depends(require_permission("order:list-all"))):
       return {"data": await jobs_store.counts()}
   ```

   Observability 2 and 3 turns the same numbers into graphs and alerts.
2. **A dashboard** would be a ready-made page listing queues and jobs with a retry button. It shows job payloads and errors, so it must only ever be reachable by admins, never on the open internet — one more reason job data holds ids, not personal details. Ours is the counts route above until the need is proven.

(This route adds one operation per mount: regenerate `openapi.json`, pin 70 → **73**.)

## Step 6: testing jobs
<!-- bite: ef18aa21-ea5b-495a-80a3-c452d29d1283 -->

**Processors are plain functions**, so they're tested like services, with no worker at all:

```python
async def test_send_receipt_sends_once():
    sent: list[str] = []
    mailer = SimpleNamespace(send=lambda to, subject, text: sent.append(to))
    # SimpleNamespace does not await; use a tiny fake class with an async send in real tests.
    ...
    first = await send_receipt(deps, {"payment_id": 17})
    second = await send_receipt(deps, {"payment_id": 17})
    assert (first, second) == ("sent", "skipped")
    assert sent == ["ada@test.example"]
```

**HTTP/service tests use a recording `Jobs`.** The in-memory store from Testing 1's `build_test_app` can double as the recorder: its `enqueue` appends `(kind, payload, dedupe_key)` to a list you assert on. Then a test can check "a signed `charge.success` webhook queues exactly one receipt, and settling it three times still queues one" — the assertion that mattered in Background Jobs 1, without a worker ever running.

**An integration test with the real queue** checks the wiring once, in Testing 2's style: insert a job that fails twice then succeeds (a processor with a counter file or a table flag), run `run_worker` against the test database with a stop event set after the fact, and assert the attempt count and final `done`. Use the `_test` database and the name check from Testing 2 — `reset_data` truncates `jobs` along with everything else.

## The Python in this lesson
<!-- bite: e76a51ab-eddd-4227-91e9-4a1b2952dd61 -->

1. **`loop.add_signal_handler(signal.SIGTERM, stop.set)`**: Registers an asyncio-native signal callback. Unlike `signal.signal` thread-tricks, the callback runs in the event loop between awaits — exactly where the stop event is polled.
2. **`asyncio.wait_for(stop.wait(), timeout=...)`**: Interruptible sleep. The claim loop wakes instantly on shutdown instead of sleeping through a long poll interval.
3. **`now.strftime("check-unsettled-%Y-%m-%dT%H")`**: Slot naming by formatting the clock — the dedupe key *is* the schedule's memory, no cron library required at this scale.
4. **`GROUP BY kind, status` counts**: One aggregate query over the queue table is the whole dashboard data source; there is no separate metrics pipeline to keep in step.
5. **A fake with `async def send(...)`**: Test doubles for async protocols must be async themselves — a synchronous fake silently returns coroutines that never run, and the test passes for the wrong reason.

## Your project so far
<!-- bite: 7a2b8792-7980-48de-834e-ac1763356b4e -->

```text
mama-put/
├── openapi.json                  ← regenerated: 73 operations (admin queues route x3)
└── app/
    ├── factory.py                ← admin router gains GET /queues (staff-gated counts)
    ├── jobs/
    │   ├── store.py              ← counts() for the admin route
    │   ├── processors.py         ← gains check_unsettled, sweep_lost (maintenance kinds)
    │   └── worker_loop.py        ← gains the planner tick beside the claim loop
    ├── orders/
    │   └── service.py            ← ready enqueues the delivery row + wakeup job
    └── payments/
        └── pg_repository.py      ← receipt_details / mark_receipt_sent / paid_without_receipt
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 7926e5f8-6371-47ac-8290-16a690aa2e46 -->

1. **Scheduled jobs via `while True: sleep; enqueue` in N workers.** N copies enqueue N times. Name the slot; dedupe on it.
2. **A sweeper without dedupe keys.** It becomes a duplicator. Every re-queue path must use the same key the original used.
3. **Sweeping too eagerly.** "Older than 10 minutes" is what stops the sweeper racing live work. Younger thresholds re-send in-flight jobs.
4. **Cancelling in-flight jobs on shutdown.** Drain first (`gather` the running tasks), close last. Leases are the backstop for SIGKILL, not the plan.
5. **Testing processors only through the worker.** Plain-function processors test in milliseconds with fakes; the worker loop needs one integration outing, not a unit suite.

## Check your understanding
<!-- bite: 3d683169-6027-4f87-aa56-aa388824eace -->

Try each one before you open the answer.

1. <!-- q: open id="31cea108" -->
   A review-request email should go out one hour after collection. How is that expressed in this queue, and what happens if every worker is down for that hour?

   <details><summary>Answer</summary>

   Enqueue with `available_at = now + 3600s` and dedupe key `review-<order_id>`. If the workers are down, the row simply waits in Postgres; the first claim after recovery picks it up late, not never — which is the behaviour a review request wants (part 3 examines when "late" is wrong).

   </details>

2. <!-- q: mcq id="a172e7f6" -->
   The sweeper finds a paid payment whose receipt job *does* exist (queued 11 minutes ago, worker busy). It enqueues `send_receipt` again. What happens?

   - [x] Nothing: the dedupe key `receipt-<payment_id>` already exists, so the insert is a no-op
   - [ ] A second job queues and Ada gets two receipts
   - [ ] The existing job is cancelled and replaced
   - [ ] Postgres errors and the sweeper fails

   <details><summary>Answer</summary>

   The partial unique index on `dedupe_key` swallows the duplicate. That is what makes sweeping safe to run blindly every 10 minutes.

   </details>

3. <!-- q: open id="bfdf3c8e" -->
   A deploy sends SIGTERM while a photo job is mid-thumbnail. Walk through what each layer does, in order.

   <details><summary>Answer</summary>

   The signal sets the stop event; the claim loop claims nothing new; the `gather` over in-flight tasks runs the photo to completion; only then does the pool close and the process exit. If the process were SIGKILLed instead, the job's lease would expire in a minute and another worker would redo the thumbnail — wasted work, not lost work.

   </details>

4. <!-- q: mcq id="53b7e833" -->
   Counts show `deliver_webhook` failed = 40 and growing, others zero. What is the counts route for, in one sentence?

   - [x] Seeing a quietly growing failure backlog on Tuesday instead of discovering it Friday — per-kind, per-status numbers behind a staff gate
   - [ ] Replacing the worker's retry logic
   - [ ] Letting customers retry their own jobs
   - [ ] Proving the queue is Postgres-backed

   <details><summary>Answer</summary>

   `GET /admin/queues` groups `jobs` by kind and status; a growing failed count with a reason in `last_error` is the earliest warning a partner or a processor is broken.

   </details>

5. <!-- q: open id="6ab70b0d" -->
   Why test processors as plain functions with recording fakes instead of only through a running worker?

   <details><summary>Answer</summary>

   The processor owns the rule ("send once, skip if sent"); the worker owns transport (claim, retry, shutdown). Testing the rule directly is milliseconds-fast and pinpoints failures; the worker loop gets one integration test for the transport. Testing everything through the worker would tangle the two and slow the suite to the queue's pace.

   </details>

## Practice
<!-- bite: 0983cf3a-710e-4009-81ac-f15c331beaf3 -->

1. Point the review-request delay at a real collected order: enqueue, watch `available_at` in `psql`, confirm the job runs only after the delay (use 10 seconds while practising, not an hour).
2. Simulate the crash gap: stop the worker, settle a payment via webhook (receipt job queued in-transaction), then delete that job row by hand (`DELETE FROM jobs WHERE kind='send_receipt'`). Restart the worker and watch the sweeper re-queue it within its tick, exactly once.

**Done when** the delayed job demonstrably waits for its `available_at`, the deleted receipt job is resurrected by the sweeper exactly once (one email, `receipts: 1` in its return), and `/admin/queues` shows the counts moving.

## Before moving on
<!-- bite: ce8159d9-414f-4118-84a9-4c48c1216567 -->

Jobs are delayed, scheduled, swept, watched and politely stopped. The remaining scheduling hole is the daily kind: a summary that must run once per Lagos day, survive outages without losing days or doubling, and be able to answer "did Tuesday's run happen?".

**Next:** [[backend/frameworks/fastapi/05-what-real-products-need/041-background-jobs-3|Background Jobs and Queues 3: A Scheduler You Can Trust]]. Lagos time with `zoneinfo`, one run per slot claimed in Postgres, catch-up policies, and schedules as code.

## Related
<!-- bite: 668e62d8-2297-4149-92ed-7b29c94b4b2e -->

- [[backend/frameworks/fastapi/05-what-real-products-need/039-background-jobs-1|Previous: Background Jobs and Queues 1]]
- [[backend/05-database-internals/12-the-connection-pool/index|The Connection Pool]] — pool sizing for worker processes

## About this lesson
<!-- bite: 12f84065-d341-4cf8-b40c-552144d75129 -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/040-background-jobs-2|Background Jobs and Queues 2]] adapted to the Postgres queue, and not run. Adaptations pinned: delayed work is `available_at` + dedupe keys (no broker delay fields); the timetable is a planner tick naming slots by dedupe key, with lease-based slot claiming deferred to part 3 as the trustworthy version; the sweeper still exists because commit-then-enqueue gaps survive even with one database (only the receipt pair shares a transaction); polite shutdown uses asyncio signal handlers draining gathered in-flight tasks. The queues admin route adds one operation per mount (contract pin 70 → 73). Live-check risks: signal-handler behaviour under uvicorn-managed vs standalone worker processes, drain timing on SIGTERM mid-job, and sweeper queries against the real tables' shapes.
- **Level:** Intermediate → Advanced. Lesson 40, part 2 of 3 on background jobs, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers using jobs from every producer, delayed jobs, planner-ticked schedules, the lost-job sweeper, polite worker shutdown, queue counts, and testing processors and producers.
