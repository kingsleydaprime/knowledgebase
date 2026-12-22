---
id: 5e2e5ffd-4132-4592-98f6-fac4bed43d39
---

# Background Jobs and Queues 1: Queues and a Worker

**A background job is a piece of work written down to be done later by another program, instead of inside the request that noticed it needed doing.**

## Before you start
<!-- bite: addc4ba3-c2fa-4847-b806-4d1b60e249d7 -->

You should have signed outgoing webhooks from [[backend/frameworks/flask/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3: Sending Our Own Webhooks]].

After this lesson you will be able to:

1. Decide what belongs in a job, with one question.
2. Keep the queue in Postgres — this subject's choice, argued aloud — with dedupe keys, leases and heartbeats.
3. Enqueue the receipt email inside the payment transaction, and run it from `worker.py`, a second program with its own composition root and polite signal shutdown.

## What a background job is
<!-- bite: fde67968-8c5d-4873-9a62-0bd34a8db996 -->

Payments 3 ended with a hand-made sender loop. Mama now wants a receipt email after every payment, the hourly check on stuck payments, photo thumbnails, and refunds later. So what belongs in a job, where does the queue live, and how does a second program run the work? The request's whole job becomes "write the job down"; a worker process picks jobs up, runs them, and marks them done — surviving restarts, deploys, and the worker being down for an hour, because the queue is a table, not a memory.

This is part 1 of 3. We choose the queue, build the store and the one door into it, put the receipt job inside the payment transaction, and start the worker. Part 2 adds delayed and scheduled kinds, a sweeper for lost enqueues, polite shutdown in depth, queue watching and tests. Part 3 makes schedules trustworthy.

## Where we stopped
<!-- bite: 42a50f1c-ffc6-49be-bcdf-1b5b0b707509 -->

Payments 3's sender loop works, for exactly one kind of work. Meanwhile Ada pays and nobody emails her a receipt; the kitchen uploads a dish photo and no thumbnail is made; a payment whose webhook was lost sits `started` until someone remembers the verify route. Each of those wants its own little loop, its own retry policy, its own claim logic. That's a job queue wearing a trench coat. Time to build the general one.

## Think of it like this
<!-- bite: 9ebd395b-96f5-4d33-a730-e73380f1e8a5 -->

Mama's kitchen has two jobs: cooking lunch, and everything else. When the lunch rush hits, nobody should stop cooking to go buy more yams. Instead, someone writes "buy yams" on the order pad by the door — what, how much — and the runner at the market works down the pad between trips.

The web app is the cook: it must answer every request fast. The worker is the runner: it takes the pad (the `jobs` table), does the fetching and carrying in the background, and ticks each line off. A line stays on the pad until it's done, so a runner going home early loses nothing.

**Where the picture stops working.** A pad line can be read by two runners at once, and a runner can forget what he already fetched. So the pad needs rules a kitchen never needed — a name for each line so it can't be written twice, and a time limit on holding a line — which is exactly the queue mechanics below.

## Terms used in background jobs
<!-- bite: 3e445031-3c15-4a4f-a35c-a24a1d76ea47 -->

1. **Job**: This is one named piece of later work: a kind (`send_receipt`), a small payload of ids, and a status.
2. **Queue**: This is where waiting jobs live, here a Postgres table. Jobs wait there until a worker claims them.
3. **Worker**: This is a second program that claims jobs and runs them, beside the web app. Ours is `worker.py`, with its own composition root.
4. **Lease**: This is a claim with an expiry. A claimed job is `running` until its lease time; a heartbeat renews it while work continues, and an expired lease makes the job claimable again by anyone.
5. **Dedupe key**: This is a unique name we choose for a piece of work (`receipt-17`). Queueing it twice is harmless because the second insert does nothing.

## Step 1: what goes in a job?
<!-- bite: 32c6570f-02a7-42ae-8b45-90b5470c3245 -->

Ask one question about every piece of work in a request: **does the customer need the result in this answer?**

| Work | Needs it now? | Where it goes |
|---|---|---|
| Check the order, take the portions, write the row | Yes: the answer says "order placed" | In the request |
| Mark the payment paid (from the webhook) | Yes: it *is* the webhook's job | In the request |
| Send the receipt email | No | A job |
| Tell Okada Riders the order is ready | No | A job (already `webhook_deliveries`, generalised here) |
| Re-encode a photo and make a thumbnail | No: show the original until it's done | A job |
| Check payments stuck in `started` | Nobody asked; it's on a timer | A scheduled job (part 2) |

Two more signs something should be a job:

1. **It talks to a service that can be slow or down.** Email providers, partners' servers. You don't want their bad day to become your customer's error.
2. **It's heavy.** Resizing an image uses the CPU. In this app a heavy synchronous step inside a request delays that customer's answer by seconds for work they never asked to wait on.

And one sign it should **not**: if the work failing must make the request fail. "Take the portions" can't be a job, because if it fails, Ada must hear "sorry, finished", not "order placed".

## Step 2: the queue lives in Postgres (this subject's choice, stated plainly)
<!-- bite: 72b8abea-5b4b-4fab-b0eb-122cbf6162e7 -->

Express reached for Redis + BullMQ here. This subject does not, and the reasoning is worth writing down because it is a real production trade-off, not a simplification for teaching:

**For:** the queue is in the same database as the effects it describes. A payment and its receipt job can be written in *one transaction* (Step 4) — no crash gap between two systems, no sweeper needed for that pair. Claiming is the `FOR UPDATE SKIP LOCKED` you already know from webhook deliveries. No new infrastructure to run, back up, or explain.

**Against (honestly):** polling every 500 ms is wasted queries at scale; Postgres is not a broker — no fan-out, no priorities beyond ordering, throughput capped by claim contention. Redis/BullMQ (or RabbitMQ/Kafka, [[backend/frameworks/flask/07-more-than-one-service/065-message-brokers-1|Message Brokers 1]]) is the right call when job volume or latency demands it. The *shape* — enqueue small payloads, claim with leases, dedupe keys, processors as plain functions — is identical either way, which is why this subject teaches it on the database already standing. Caching with Redis 1 is two lessons into the next part of the course, and the queue decision can be revisited there with numbers in hand.

**The bookkeeping to add (migration `013_jobs.sql`, next number after `012_webhooks.sql`):**

```sql
CREATE TABLE jobs (
  id               bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  kind             text NOT NULL,
  payload          jsonb NOT NULL DEFAULT '{}',
  dedupe_key       text,
  status           text NOT NULL DEFAULT 'queued'
                   CHECK (status IN ('queued', 'running', 'done', 'failed')),
  attempts         integer NOT NULL DEFAULT 0,
  available_at     timestamptz NOT NULL DEFAULT now(),
  lease_expires_at timestamptz,
  last_error       text,
  created_at       timestamptz NOT NULL DEFAULT now(),
  finished_at      timestamptz
);

CREATE UNIQUE INDEX jobs_dedupe_idx ON jobs (dedupe_key) WHERE dedupe_key IS NOT NULL;
CREATE INDEX jobs_due_idx ON jobs (available_at) WHERE status IN ('queued', 'running');

ALTER TABLE payments ADD COLUMN receipt_sent_at timestamptz;
ALTER TABLE dishes ADD COLUMN thumbnail text;
```

`receipt_sent_at` is how the receipt processor knows "already sent" (Step 4); `thumbnail` is the processed photo's file name (Step 6).

## Step 3: the store, and one door into it
<!-- bite: 51e17355-b7cd-430d-ba3b-df5c0bf09dd6 -->

`app/jobs/store.py` — the queue mechanics, and nothing else. Sync psycopg, this subject's usual shape:

```python
import json
from dataclasses import dataclass
from datetime import datetime

from psycopg.rows import dict_row


@dataclass(frozen=True)
class Job:
    id: int
    kind: str
    payload: dict
    attempts: int


class PgJobsStore:
    def __init__(self, pool):
        self._pool = pool

    def enqueue(self, kind: str, payload: dict, dedupe_key: str | None = None,
                delay_seconds: float = 0, conn=None) -> bool:
        """Insert a job; False if the dedupe key already exists. `conn` joins a caller's transaction."""
        sql = (
            "INSERT INTO jobs (kind, payload, dedupe_key, available_at) "
            "VALUES (%s, %s::jsonb, %s, now() + make_interval(secs => %s)) "
            "ON CONFLICT (dedupe_key) WHERE dedupe_key IS NOT NULL DO NOTHING "
            "RETURNING id"
        )
        params = (kind, json.dumps(payload), dedupe_key, delay_seconds)
        if conn is not None:
            return conn.execute(sql, params).fetchone() is not None
        with self._pool.connection() as acquired:
            row = acquired.execute(sql, params).fetchone()
            acquired.commit()
            return row is not None

    def claim_due(self, kinds: list[str], limit: int, lease_seconds: int = 60) -> list[Job]:
        with self._pool.connection() as conn:
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(
                    """
                    UPDATE jobs
                       SET status = 'running', attempts = attempts + 1,
                           lease_expires_at = now() + make_interval(secs => %s)
                     WHERE id IN (
                       SELECT id FROM jobs
                        WHERE kind = ANY(%s)
                          AND ((status = 'queued' AND available_at <= now())
                               OR (status = 'running' AND lease_expires_at < now()))
                        ORDER BY available_at
                        LIMIT %s
                        FOR UPDATE SKIP LOCKED
                     )
                    RETURNING *
                    """,
                    (lease_seconds, kinds, limit),
                )
                rows = cur.fetchall()
            conn.commit()
            return [to_job(r) for r in rows]
```

`complete` (status `done`, lease cleared), `fail` (back to `queued` with a retry time, or `failed` when giving up) and `counts` (part 2's watching route) follow the same shape — write them with the store. One more method earns its place here, the **heartbeat**:

```python
    def heartbeat(self, job_id: int, lease_seconds: int = 60) -> None:
        with self._pool.connection() as conn:
            conn.execute(
                "UPDATE jobs SET lease_expires_at = now() + make_interval(secs => %s) "
                "WHERE id = %s AND status = 'running'",
                (lease_seconds, job_id),
            )
            conn.commit()
```

Read the claim with Payments and Webhooks 3's `claim_due` in mind: same `SKIP LOCKED` subquery, same lease push-forward, now over `kind = ANY(%s)` — psycopg adapts a Python list to a Postgres array, so one claim query serves every kind — and including *expired running* jobs (a dead worker's job becomes claimable without anyone sweeping it by hand — the lease *is* the sweep for running jobs). `enqueue` returns whether *this* call inserted, which callers mostly ignore: dedupe means "queue it again" is always safe to attempt.

Then the door the rest of the app knocks on — `app/jobs/jobs.py`, one method per job kind, exactly the shape Express's `Jobs` type had:

```python
from typing import Protocol


class Jobs(Protocol):
    def send_receipt(self, payment_id: int) -> None: ...
    def deliver_webhook(self, delivery_id: str) -> None: ...
    def process_photo(self, dish_id: int, file_name: str) -> None: ...
    def request_refund(self, refund_id: int) -> None: ...


class PgJobs:
    def __init__(self, store):
        self._store = store

    def send_receipt(self, payment_id: int) -> None:
        self._store.enqueue("send_receipt", {"payment_id": payment_id}, dedupe_key=f"receipt-{payment_id}")

    def deliver_webhook(self, delivery_id: str) -> None:
        self._store.enqueue("deliver_webhook", {"delivery_id": delivery_id}, dedupe_key=f"webhook-{delivery_id}")

    def process_photo(self, dish_id: int, file_name: str) -> None:
        self._store.enqueue("process_photo", {"dish_id": dish_id, "file_name": file_name}, dedupe_key=f"photo-{file_name}")

    def request_refund(self, refund_id: int) -> None:
        self._store.enqueue("request_refund", {"refund_id": refund_id}, dedupe_key=f"refund-{refund_id}")
```

Two habits here that matter more than they look.

**Every job has a dedupe key we choose.** The partial unique index won't add a job whose key already exists. So if the payment webhook arrives twice and both try to queue Ada's receipt, the second enqueue does nothing. Same idea as the idempotency keys in Idempotency 1: a name for the work makes "add it again" harmless. (Postgres lets many `NULL` dedupe keys coexist, which is how the index is partial: keyless jobs are always new.)

**The job data is tiny: ids, not objects.** `send_receipt` carries `{payment_id: 17}`, not Ada's email address and her order. Three reasons:

1. **Freshness.** The job might run a minute later, or (after retries) an hour later. Ada might have changed her email by then. The worker reads the current data from Postgres when it runs.
2. **Privacy.** Job data sits in the database (and may end up in logs when a job fails). An id there tells nobody anything. An email address and a phone number tell them a lot.
3. **Size.** A million small ids is fine; a million copies of order details isn't.

(The `enqueue(..., conn=...)` form exists for Step 4: a caller inside a transaction passes its connection, and the job row commits or rolls back with the effect it describes.)

## Step 4: the receipt job, inside the payment transaction
<!-- bite: 913390c7-bb53-4307-bc7e-21c40d5b0ec0 -->

`mark_succeeded` from Payments and Webhooks 1 gains its second sentence. Inside its transaction, when the order flips to paid (`rowcount == 1` on orders), the receipt job is inserted *on the same connection*:

```python
# in PgPaymentsRepository.mark_succeeded, after the paid_at update succeeds:
if cur.rowcount == 1:
    if self._jobs_store is not None:
        self._jobs_store.enqueue(
            "send_receipt", {"payment_id": row["id"]},
            dedupe_key=f"receipt-{row['id']}", conn=conn,
        )
    return {"kind": "paid", "payment_id": row["id"]}
```

Crash anywhere in that transaction and nothing is half-visible: no paid order without its receipt job, no receipt job for an unpaid payment. That is the Postgres-queue dividend from Step 2, spent deliberately. (The repository, not the service, reaches for the store here because the transaction lives in the repository — the same place the ledger will post in Payments and Webhooks 4. The repository gains an optional `jobs_store` constructor argument, `None` until this lesson, wired in the composition root.)

The processor is a plain function, no queue vocabulary in it. `app/jobs/processors.py` (processors take one `Deps` dataclass — every collaborator the worker needs, built once in each program's composition root — plus the payload):

```python
def send_receipt(deps, payload: dict) -> str:
    receipt = deps.payments.receipt_details(payload["payment_id"])
    if receipt is None or receipt["receipt_sent_at"] is not None:
        return "skipped"                    # gone, or already sent
    deps.mailer.send(
        to=receipt["email"],
        subject=f"Mama Put receipt for order {receipt['order_id']}",
        text=f"Thank you, {receipt['name']}! We received "
             f"N{receipt['amount_kobo'] // 100:,} for order {receipt['order_id']}.",
    )
    deps.payments.mark_receipt_sent(payload["payment_id"])
    return "sent"
```

(`receipt_details` joins payments, orders and users to get what the email needs; `mark_receipt_sent` sets the new column. The `Mailer` is a one-method protocol in `app/shared/mailer.py`; the console implementation prints the email in development, and production swaps in whichever email service Mama picks — injected from the composition root like every other dependency.)

Now the question you must ask of **every** job: *what if it runs twice?*

Jobs run at-least-once: a worker can send the email and crash before marking the job done, and the lease expires and another worker runs it again. Ada gets two receipts.

Can we stop that completely? Not here: we can't send an email and write to Postgres as one atomic step. So we choose which way to be wrong:

1. **Mark sent, then send**: a crash in between means Ada gets **no** receipt.
2. **Send, then mark sent** (what we do): a crash in between means Ada gets **two**.

For a receipt, two is far better than none, so we send first. The `receipt_sent_at` check at the top still stops every *normal* repeat (the dedupe key already stopped most of them). For money, opposite choices apply — the guarded `UPDATE` in Payments and Webhooks 2 made "twice" impossible, and Payments and Webhooks 4's refunds will choose mark-before-send on purpose. Every job deserves this question, and the answer depends on what "twice" costs.

The webhook delivery processor keeps Payments and Webhooks 3's division of labour: the *delivery row* owns attempts and backoff, the *job* is just a wakeup:

```python
def deliver_webhook(deps, payload: dict) -> str:
    delivery = deps.deliveries.find_by_id(payload["delivery_id"])
    if delivery is None or delivery.delivered_at is not None:
        return "skipped"
    try:
        deps.sender.send(delivery)
    except Exception as err:
        # Record the delivery's own backoff state, then re-queue a delayed wakeup.
        attempts = delivery.attempts + 1
        give_up = attempts >= MAX_ATTEMPTS
        wait = None if give_up else backoff_seconds(attempts)
        deps.deliveries.mark_failed(delivery.id, str(err), wait)
        if not give_up:
            deps.jobs_store.enqueue("deliver_webhook", {"delivery_id": delivery.id},
                                    delay_seconds=wait)
        return "retry-scheduled" if not give_up else "gave-up"
    deps.deliveries.mark_delivered(delivery.id)
    return "sent"
```

Note the processor returns outcomes instead of raising for delivery failures: the delivery row *is* the retry state from Payments and Webhooks 3, so the job layer doesn't keep a second, competing attempt counter. (For jobs where the job row itself is the state — receipts, refunds — the worker's retry is the mechanism, next step.)

## Seeing the receipt inside the transaction
<!-- bite: 1d89c136-d9d8-4ad5-a7cc-188f4c87d7ff -->

The dividend, in one picture: the job and the effect it describes commit together or not at all.

![Payment, paid_at and receipt job in one transaction: mark_succeeded flips the payment with the conditional UPDATE, sets paid_at, then inserts the send_receipt job on the same psycopg connection with dedupe key receipt-<payment id>; a crash anywhere rolls all of it back, so a paid order without its receipt job cannot exist](../../../images/fl-payment-job-tx.svg)

## Step 5: the worker program
<!-- bite: 39562703-7ca5-42c9-8036-41f63ce92d78 -->

The worker is a **second program**, with its own composition root, like the web app's `create_app`. Same repositories and services, but it doesn't listen on a port. It just takes jobs and runs them. Why separate? Because the two pull in different directions: the web server must answer every request quickly; a worker resizing photos hogs the CPU. Separate, you can run three web copies and one worker, or one web copy and five workers at lunchtime, and a crashing photo job can never take the website down with it.

`app/jobs/worker_loop.py` — the claiming loop, shared shape for any number of workers. Sync threads this time: processors are plain blocking functions, so each runs on a thread from one pool, a semaphore per kind caps how many of each run at once, and a small daemon heartbeat thread renews the job's lease while it runs:

```python
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

CONCURRENCY = {"send_receipt": 5, "deliver_webhook": 10, "process_photo": 1,
               "request_refund": 2, "check_unsettled": 1, "sweep_lost": 1}
MAX_JOB_ATTEMPTS = 5
LEASE_SECONDS = 60
HEARTBEAT_SECONDS = 20


def run_worker(store, handlers, stop: threading.Event, poll_seconds: float = 0.5) -> None:
    semaphores = {kind: threading.Semaphore(n) for kind, n in CONCURRENCY.items()}
    executor = ThreadPoolExecutor(max_workers=10, thread_name_prefix="mama-worker")

    def run_one(job) -> None:
        with semaphores[job.kind]:
            beat_stop = threading.Event()

            def beat():
                while not beat_stop.wait(HEARTBEAT_SECONDS):
                    store.heartbeat(job.id, LEASE_SECONDS)

            heartbeat_thread = threading.Thread(target=beat, daemon=True, name=f"beat-{job.id}")
            heartbeat_thread.start()
            try:
                handlers[job.kind](job.payload)
                store.complete(job.id)
            except Exception as err:
                give_up = job.attempts >= MAX_JOB_ATTEMPTS
                retry_at = datetime.now(timezone.utc) + timedelta(
                    seconds=min(10 * 2 ** job.attempts, 300))
                store.fail(job.id, str(err), None if give_up else retry_at, give_up)
                print(f"job {job.id} ({job.kind}) "
                      f"{'failed for good' if give_up else 'failed, will retry'}: {err}")
            finally:
                beat_stop.set()

    futures: set = set()
    try:
        while not stop.is_set():
            futures = {f for f in futures if not f.done()}
            claimed = store.claim_due(list(CONCURRENCY), limit=20, lease_seconds=LEASE_SECONDS)
            if not claimed:
                stop.wait(poll_seconds)
                continue
            for job in claimed:
                futures.add(executor.submit(run_one, job))
    finally:
        executor.shutdown(wait=True)   # drain: finish in hand, take nothing new
```

Concurrency is chosen per kind: emails and webhooks mostly *wait* on the network, so 5–10 at once is useful; photos are CPU work, one at a time is right on a small server. Two photo jobs at once just take twice as long each. The heartbeat is what makes a long photo job safe: without it, a job running past its 60-second lease would look dead and be claimed again mid-thumbnail; with it, the lease keeps moving while the work honestly continues. The heartbeat thread is a daemon — stated plainly, it dies with the process, and the lease it was renewing simply expires, which is the recovery story anyway.

`worker.py` at the project root — the second entry point, beside `app/main.py`'s `app = create_app()` (which gunicorn serves as `app.main:app`):

```python
import signal
import threading

stop = threading.Event()

def ask_stop(signum, frame):
    stop.set()

signal.signal(signal.SIGTERM, ask_stop)
signal.signal(signal.SIGINT, ask_stop)

print("worker started")
try:
    run_worker(deps.jobs_store, handlers, stop)
finally:
    provider.close()
    sender.close()
    pool.close()
```

(`deps` and `handlers` are built above this in the same file by the worker's own composition root — repositories, mailer, sender, provider, the same builders the web app uses; the full file is in the practice of reading it in the project tree below. Run it as a plain script, `uv run python worker.py`, in a second terminal — not as a Flask CLI command, because the worker needs no app context and no routes, only the pool and a signal handler in its main thread. `signal.signal` only works in the main thread, which is exactly where the claim loop polls its stop event.)

```bash
uv run flask run                 # terminal 1: the web app (dev server)
uv run python worker.py          # terminal 2: the worker
```

Things to notice:

1. **Shutdown is polite by construction.** The signal sets the stop event; the claim loop stops taking new work, `executor.shutdown(wait=True)` runs in-flight jobs to completion, and only then does the pool close. A deploy SIGTERM mid-photo lets that one finish instead of stranding it — and even if it didn't, the lease would expire and another worker would redo it. (Part 2 adds the sweeper that re-queues anything the gap still loses.)
2. **Processors raise, the loop decides.** A processor that raises is a job failure: `run_one` records it, backs off exponentially (10 s, 20 s, 40 s…), and gives up after five attempts with a log line a person can find. A processor that *returns* an outcome string (like `deliver_webhook`'s `"retry-scheduled"`) is a job that handled its own failure — the delivery row owns that retry state, deliberately, from Payments and Webhooks 3.
3. **The web app's sender loop from Payments and Webhooks 3 retires.** Webhook sending now happens only through `deliver_webhook` jobs in this worker; remove the sender thread start from `create_app` (its `run_once` logic survives inside the processor, and `send()` itself is unchanged). One queue, one worker shape, three job kinds — that was the point of this lesson. The wakeup enqueue joins the orders service's ready branch alongside the delivery row:

```python
        delivery_id = self._deliveries.enqueue(...)
        if self._jobs is not None:
            self._jobs.deliver_webhook(delivery_id)
```

## Seeing the two programs
<!-- bite: 18fff81f-5140-467b-ac4e-1ef784d6f650 -->

How the web app, the queue table and the worker fit together.

![Two programs and one Postgres queue: the web app answers fast and writes jobs rows (the receipt job inside mark_succeeded transaction, with dedupe key receipt-<payment id>), worker.py claims due jobs with SKIP LOCKED and per-kind thread limits plus a heartbeat, reads and writes Postgres, and retries a failed job after 10, 20, 40 and 80 seconds](../../../images/fl-two-programs.svg)

## Step 6: photo processing, the CPU job
<!-- bite: 1f44471b-f8c5-4d97-bb4b-59e65e4ec6ce -->

The third processor earns the separate worker: `process_photo` makes a thumbnail with Pillow (`uv add pillow`):

```python
import io
from pathlib import Path

from PIL import Image


def process_photo(deps, payload: dict) -> str:
    dish_id, file_name = payload["dish_id"], payload["file_name"]
    source = deps.photos_folder / file_name
    data = source.read_bytes()
    image = Image.open(io.BytesIO(data))
    image.thumbnail((512, 512))
    thumb_name = f"thumb-{file_name}"
    image.save(deps.photos_folder / thumb_name)
    deps.menu_repository.update_thumbnail(dish_id, thumb_name)
    return "done"
```

The upload route from Security 2 enqueues it after saving (its dedupe key is `photo-<file_name>`, hyper-specific per upload, so a replayed enqueue can never collide with a different photo) — the menu blueprint gains an optional `jobs` door for exactly this call. Until the job runs, the dish shows the original — the processor is an improvement, not a gate, which is exactly the "needs it now? No" test from Step 1.

## The Python in this lesson
<!-- bite: d0d724c4-1cac-47e0-a8de-e665b45ad811 -->

1. **`ON CONFLICT (dedupe_key) WHERE dedupe_key IS NOT NULL DO NOTHING`**: The partial unique index must be named in the conflict target with its predicate, or Postgres cannot infer it. Keyless jobs (`dedupe_key=None`) never conflict — many NULLs are allowed by the index.
2. **`kind = ANY(%s)` with a Python list**: psycopg3 adapts the list to a Postgres array; `= ANY` matches any of the worker's kinds in one claim query, so one loop serves every queue.
3. **`signal.signal(signal.SIGTERM, ask_stop)`**: Registers a handler in the main thread. It only sets an event — the claim loop notices between polls, which is exactly where stopping is safe. (Signal handlers cannot run in worker threads, and ours never needs to.)
4. **`executor.shutdown(wait=True)` in `finally`**: The drain. In-flight jobs finish before the pool closes; nothing half-sends. The threads are the pool's, joined at exit — not daemons to lose track of.
5. **`threading.Semaphore` per kind**: Caps each kind's concurrency without a queue per kind. A claimed photo job waits for the photo semaphore inside its thread; the claim is already held, heartbeat running, so waiting is safe.

## Your project so far
<!-- bite: ab100f62-7f99-4088-b53a-c24904948f62 -->

```text
mama-put/
├── migrations/
│   └── 013_jobs.sql              ← NEW: jobs; payments.receipt_sent_at; dishes.thumbnail
├── worker.py                     ← NEW: second program — composition root, signals, run_worker
└── app/
    ├── main.py                   ← jobs_store/jobs built beside the pool; sender thread start REMOVED
    ├── orders/service.py         ← ready also enqueues the deliver_webhook wakeup job
    ├── menu/routes.py            ← photo upload enqueues process_photo (optional jobs door)
    ├── payments/pg_repository.py ← mark_succeeded enqueues send_receipt on its own connection
    ├── shared/mailer.py          ← NEW: Mailer protocol + ConsoleMailer
    └── jobs/
        ├── store.py              ← NEW: PgJobsStore (enqueue/claim/complete/fail/heartbeat/counts) + in-memory fake
        ├── jobs.py               ← NEW: PgJobs, the one door (send_receipt/deliver/process_photo/request_refund)
        ├── processors.py         ← NEW: Deps dataclass + send_receipt/deliver_webhook/process_photo
        └── worker_loop.py        ← NEW: claim loop, executor, semaphores, heartbeat, drain
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 2013b4cf-c9a5-4578-ae93-85bd4475848f -->

1. **Stuffing objects into payloads.** Carry ids and read fresh data in the processor; a queued email address is stale data and a privacy leak in one.
2. **Forgetting the dedupe key.** "Enqueue again" must be harmless, because crashes and sweeps make it happen. Name the work.
3. **Doing the enqueue in a second transaction.** The receipt job's whole value is sharing `mark_succeeded`'s transaction; enqueued afterwards, the crash gap is back.
4. **One global concurrency number.** Ten email jobs and ten photo jobs are different loads. Cap per kind.
5. **Long leases instead of heartbeats — or neither.** A fixed lease alone makes long honest jobs look dead; no lease at all strands a killed worker's jobs forever. Lease plus heartbeat is the pair.

## Check your understanding
<!-- bite: 86c08c39-5021-455a-8995-2d6a5cb86b09 -->

Try each one before you open the answer.

1. <!-- q: open id="a4406d89" -->
   The receipt job is enqueued inside `mark_succeeded`'s transaction, but the webhook wakeup job is enqueued after the delivery row, in its own query. Why the difference, and what covers the second one's gap?

   <details><summary>Answer</summary>

   The receipt job describes the very payment being committed, so sharing the transaction removes its crash gap entirely. The wakeup describes a delivery row from a different write; a crash between them still loses the wakeup, and part 2's sweeper — checking Postgres truth every 10 minutes — re-queues it under the same dedupe key.

   </details>

2. <!-- q: mcq id="1be2d638" -->
   A worker sends Ada's receipt email, then is killed before marking the job done. What happens?

   - [x] The lease expires, another worker re-runs the job, and Ada may get a second receipt — chosen deliberately over losing the first
   - [ ] The email is guaranteed exactly-once
   - [ ] The job is lost forever
   - [ ] Postgres rolls the email back

   <details><summary>Answer</summary>

   Email cannot commit atomically with Postgres, so at-least-once is the ceiling. Send-then-mark chooses a possible duplicate receipt over a possible missing one; the `receipt_sent_at` check stops every repeat that isn't a crash.

   </details>

3. <!-- q: exact id="47378fcb" answer="40" -->
   A job fails with attempts = 3 (this was its third run). The worker retries with `10 * 2 ** attempts` seconds, capped at 300. How many seconds until the retry?

   <details><summary>Answer</summary>

   40 seconds: 10 × 2³. The sequence is 20, 40, 80, 160, then the 300 cap — a stated number per attempt, no jitter at the job layer.

   </details>

4. <!-- q: open id="f373315e" -->
   Why heartbeat a lease instead of just making leases long enough for the longest job?

   <details><summary>Answer</summary>

   A long fixed lease delays recovery from a genuinely dead worker by that whole window, and the longest job keeps growing. A heartbeat separates the two cases: alive workers keep renewing, dead ones stop, and their jobs become claimable within one ordinary lease.

   </details>

5. <!-- q: mcq id="f9757200" -->
   Why is the worker a separate program (`worker.py`) rather than a Flask CLI command or a thread in the web app?

   - [x] It has its own composition root and lifetime: signals are handled in its main thread, CPU work never delays a request, and it scales independently of the web copies
   - [ ] Flask forbids background threads
   - [ ] CLI commands cannot loop
   - [ ] Threads cannot use psycopg pools

   <details><summary>Answer</summary>

   The web app must answer fast and the worker must finish jobs; coupled, a photo job delays customers and a deploy restarts both. Separate programs scale and die independently, and `signal.signal` needs a main thread that is not serving requests.

   </details>

6. <!-- q: open id="0e196e56" -->
   The deliveries processor returns `"retry-scheduled"` instead of raising when Okada Riders is down. Why doesn't the worker's own retry also fire?

   <details><summary>Answer</summary>

   Two retry owners would compete: the delivery row's backoff (Payments and Webhooks 3) and the job row's attempts. Returning an outcome marks the job done and leaves exactly one retry state — the delivery's — with a delayed wakeup job carrying the next try.

   </details>

## Practice
<!-- bite: 9804bbb3-7a3d-4aaf-8bcb-69a31897dc66 -->

1. Enqueue `send_receipt` for a settled payment by hand, watch `worker.py` claim it, print the console mail, and mark `receipt_sent_at`. Run the processor again directly: it returns `"skipped"`.
2. Break the mailer (raise in `send`), run the worker, and watch the job retry at 20, 40 seconds… then fix the mailer and watch it complete. Use a scratch claim with `attempts` set high to see the give-up at five.

**Done when** a paid payment's receipt job exists in the same commit as `paid_at`, the worker sends and marks it exactly once across two runs, a failing job retries with growing gaps and gives up loudly at five attempts, and the web app's sender thread is gone.

## Before moving on
<!-- bite: 11081a60-aa00-47ab-881b-05256f9b383b -->

Jobs are written down in Postgres, claimed with leases and heartbeats, deduped by name, and run by a second program that stops politely. The receipt rides inside the payment transaction.

What remains: work that should happen *later* or *on a timetable*, the enqueues a crash can still lose between two writes, watching the queues before they surprise you, and testing processors without a worker at all.

**Next:** [[backend/frameworks/flask/05-what-real-products-need/040-background-jobs-2|Background Jobs and Queues 2: Using Jobs Safely]]. Delayed jobs, a planner tick, the sweeper, polite shutdown in depth, queue counts, and processor tests.

## Related
<!-- bite: 8ba54104-828f-47ef-8f7b-810e9deb2ab7 -->

- [[backend/frameworks/flask/05-what-real-products-need/038-payments-and-webhooks-3|Previous: Payments and Webhooks 3]]
- [[backend/08-cross-cutting/04-error-handling/index|Error Handling]] — a raising processor is a job failure, recorded the same way

## About this lesson
<!-- bite: ca8d1827-7ad5-43cb-a7fa-0bb9fe2c3047 -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]] in Flask idiom (Postgres queue with sync psycopg, `worker.py` as a plain-script second program run with `uv run python worker.py` — chosen over a Flask CLI command because the worker needs no app context and `signal.signal` must live in its own main thread — threaded executor with per-kind semaphores and a daemon heartbeat thread per job), and not run as a whole. Verified in scratch while writing against real Postgres: dedupe enqueue inserts once, a heartbeat measurably extends the lease, a second claim while running gets nothing, the receipt job commits inside the settle transaction and a raising enqueue rolls the whole settle back (payment stays `started`, no capture), the worker sends a receipt and marks the job done, and photo processing writes a thumbnail and stamps the dish row. Scratch ran on `postgres:16-alpine`; lessons pin `postgres:17` (official runs queued in LIVE-RUNS). Migration added: `013_jobs.sql`. No new routes; contract pin stays 41.
- **Level:** Intermediate → Advanced. Lesson 39, part 1 of 3 on background jobs, in [[backend/frameworks/flask/index|Flask]]. Covers what belongs in a job, the Postgres-queue decision argued against Redis/BullMQ, the store and one door into it with dedupe keys and tiny id payloads, the receipt job inside the payment transaction with send-then-mark chosen aloud, the worker as a second program with leases, heartbeats and signal handling, and photo processing as the CPU job.
