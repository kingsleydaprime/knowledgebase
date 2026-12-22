---
id: 6f37372e-d67a-4ed9-95d0-bdb070e7531d
---

# Background Jobs and Queues 1: Queues and a Worker

**A background job is a piece of work written down to happen later: the request that caused it answers first, and a separate worker process picks it up, runs it, and retries it if it fails.**

## Before you start
<!-- bite: 0d758ca4-2018-4b5e-a3a7-9504a3336908 -->

You should have the webhook sender loop from [[backend/frameworks/fastapi/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3]], payments settling from [[backend/frameworks/fastapi/05-what-real-products-need/037-payments-and-webhooks-2|Payments and Webhooks 2]], and `FOR UPDATE SKIP LOCKED` from Transactions and Isolation 2.

After this lesson you will be able to:

1. Say which work belongs in a background job and which must stay in the request.
2. Build a Postgres-backed job queue — claimed with `SKIP LOCKED`, deduped, leased — and say honestly when you'd reach for Redis or a broker instead.
3. Run the worker as a second program (`worker.py`) beside the web app, with processors as plain testable functions.

## What a background job is
<!-- bite: 3929dc4d-72b3-42c0-9230-9866469e713c -->

The webhook sender from Payments and Webhooks 3 is a small hand-made job queue. Now Mama wants receipt emails, photo thumbnails, and hourly payment checks — all the same shape of work. So what belongs in a job, and how does a FastAPI app run them beside the web server? The queue is the notebook between them. Jobs are for work the customer doesn't need in the answer — emails, partner notifications, image processing, periodic checks — and for work that talks to services that can be slow or down.

This is part 1 of 3. Here we decide what qualifies as a job, build the queue on Postgres (this subject's choice, reasons below), and run the first worker. Part 2 adds delayed/scheduled jobs, the sweeper, and polite shutdown; part 3 makes schedules trustworthy.

## Where we stopped
<!-- bite: 827f3de9-78e8-4605-99ed-127660f19ab3 -->

Payments and Webhooks 2 left receipts unsent (the webhook handler must answer fast, so it cannot send email inline), and Payments and Webhooks 3's sender loop is a one-off queue with its own claiming, leasing and backoff inside `webhook_deliveries`. Photo uploads from Security 2 are stored but never thumbnailed. Three jobs-in-waiting, one pattern. This lesson generalises the pattern instead of copying it three times.

## Think of it like this
<!-- bite: d32d9735-ea06-4749-bd7e-42accbf43ace -->

Mama's stand now sells all day. Some jobs she does while the customer waits: take the order, take the portions, write it down. Some she does *after*: wash the pots, copy the day's takings into the book, phone the rider. If she did the washing between every customer, the queue would never move.

A background job is the after-work, written on a slip so it isn't forgotten when the lunch rush hits. The worker is whoever does the slips in order, one eye on the pile.

**Where the picture stops working.** Mama's slips are done exactly once by one person standing there. Jobs run at-least-once: a worker can crash after doing the work but before crossing it off, and the slip gets done again. Every job in this lesson is designed around that fact before its happy path.

## Terms used in background jobs
<!-- bite: 4411ae3b-56c7-4b41-81a4-8d9055c2fb90 -->

1. **Job**: This is a small, selfDescribing piece of work waiting in a queue: a kind (`send_receipt`), a tiny payload of ids, and bookkeeping (attempts, when it may next run). Jobs carry *ids, not objects*, for reasons Step 3 gives.
2. **Queue**: This is the ordered pile of waiting jobs. Ours is a table, claimed in `available_at` order.
3. **Worker**: This is a separate program that claims jobs and runs them. It shares the codebase and repositories with the web app; it just never answers an HTTP request.
4. **Lease**: This is also called a **claim expiry**. When a worker takes a job it sets `lease_expires_at` a little ahead; if it dies, the lease lapses and the job becomes claimable again (Payments and Webhooks 3's `next_attempt_at` push-forward, generalised).
5. **Dedupe key**: This is also called a **job id**. It is a unique name we choose for a unit of work (`receipt-17`); inserting the same key twice does nothing, which makes "queue it again" harmless.

## Step 1: what goes in a job?
<!-- bite: 5bcffdac-24c2-4321-89c7-1fa60ed0a5ae -->

Ask one question about every piece of work in a request: **does the customer need the result in this answer?**

| Work | Needs it now? | Where it goes |
|---|---|---|
| Check the order, take the portions, write the row | Yes: the answer says "order placed" | In the request |
| Mark the payment paid (from the webhook) | Yes: it *is* the webhook's job | In the request |
| Send the receipt email | No | A job |
| Tell Okada Riders the order is ready | No | A job (already `webhook_deliveries`) |
| Re-encode a photo and make a thumbnail | No: show the original until it's done | A job |
| Check payments stuck in `started` | Nobody asked; it's on a timer | A scheduled job (part 2) |

Two more signs something should be a job:

1. **It talks to a service that can be slow or down.** Email providers, partners' servers. You don't want their bad day to become your customer's error.
2. **It's heavy.** Resizing an image uses the CPU. In this app a heavy synchronous step inside a `def` handler runs in the threadpool (Your First FastAPI Server) — survivable — but it still delays that customer's answer by seconds for work they never asked to wait on.

And one sign it should **not**: if the work failing must make the request fail. "Take the portions" can't be a job, because if it fails, Ada must hear "sorry, finished", not "order placed".

## Step 2: the queue lives in Postgres (this subject's choice, stated plainly)
<!-- bite: d269c4bf-72ff-443e-b0a1-5d052ad53f73 -->

Express reached for Redis + BullMQ here. This subject does not, and the reasoning is worth writing down because it is a real production trade-off, not a simplification for teaching:

**For:** the queue is in the same database as the effects it describes. A payment and its receipt job can be written in *one transaction* (Step 4) — no crash gap between two systems, no sweeper needed for that pair. Claiming is the `FOR UPDATE SKIP LOCKED` you already know from webhook deliveries. No new infrastructure to run, back up, or explain.

**Against (honestly):** polling every 500 ms is wasted queries at scale; Postgres is not a broker — no fan-out, no priorities beyond ordering, throughput capped by claim contention. Redis/BullMQ (or RabbitMQ/Kafka, [[backend/frameworks/fastapi/07-more-than-one-service/065-message-brokers-1|Message Brokers 1]]) is the right call when job volume or latency demands it. The *shape* — enqueue small payloads, claim with leases, dedupe keys, processors as plain functions — is identical either way, which is why this subject teaches it on the database already standing.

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

`receipt_sent_at` is how the receipt processor knows "already sent" (Step 4); `thumbnail` is the processed photo's file name (Step 5).

## Step 3: the store, and one door into it
<!-- bite: 1200e4a5-6aa8-4660-a9ee-284ac250aeb3 -->

`app/jobs/store.py` — the queue mechanics, and nothing else:

```python
import json
from dataclasses import dataclass
from datetime import datetime

import asyncpg


@dataclass(frozen=True)
class Job:
    id: int
    kind: str
    payload: dict
    attempts: int


class PgJobsStore:
    def __init__(self, pool: asyncpg.Pool):
        self._pool = pool

    async def enqueue(self, kind: str, payload: dict, dedupe_key: str | None = None,
                      delay_seconds: float = 0, conn=None) -> bool:
        """Insert a job; False if the dedupe key already exists. `conn` joins a caller's transaction."""
        sql = """
            INSERT INTO jobs (kind, payload, dedupe_key, available_at)
            VALUES ($1, $2::jsonb, $3, now() + make_interval(secs => $4))
            ON CONFLICT (dedupe_key) WHERE dedupe_key IS NOT NULL DO NOTHING
            RETURNING id
        """
        if conn is not None:
            row = await conn.fetchrow(sql, kind, json.dumps(payload), dedupe_key, delay_seconds)
        else:
            async with self._pool.acquire() as acquired:
                row = await acquired.fetchrow(sql, kind, json.dumps(payload), dedupe_key, delay_seconds)
        return row is not None

    async def claim_due(self, kinds: list[str], limit: int, lease_seconds: int = 60) -> list[Job]:
        async with self._pool.acquire() as conn:
            rows = await conn.fetch(
                """UPDATE jobs
                      SET status = 'running', attempts = attempts + 1,
                          lease_expires_at = now() + make_interval(secs => $3)
                    WHERE id IN (
                      SELECT id FROM jobs
                       WHERE kind = ANY($1)
                         AND ((status = 'queued' AND available_at <= now())
                              OR (status = 'running' AND lease_expires_at < now()))
                       ORDER BY available_at
                       LIMIT $2
                       FOR UPDATE SKIP LOCKED
                    )
                    RETURNING *""",
                kinds, limit, lease_seconds,
            )
            return [to_job(row) for row in rows]

    async def complete(self, job_id: int) -> None:
        async with self._pool.acquire() as conn:
            await conn.execute(
                "UPDATE jobs SET status = 'done', finished_at = now(), lease_expires_at = NULL WHERE id = $1",
                job_id,
            )

    async def fail(self, job_id: int, error: str, retry_at: datetime | None, give_up: bool) -> None:
        async with self._pool.acquire() as conn:
            if give_up:
                await conn.execute(
                    "UPDATE jobs SET status = 'failed', last_error = $2, finished_at = now() WHERE id = $1",
                    job_id, error,
                )
            else:
                await conn.execute(
                    """UPDATE jobs SET status = 'queued', last_error = $2,
                              available_at = $3, lease_expires_at = NULL
                        WHERE id = $1""",
                    job_id, error, retry_at,
                )
```

Read the claim with Payments and Webhooks 3's `claim_due` in mind: same `SKIP LOCKED` subquery, same lease push-forward, now over `kind = ANY($1)` and including *expired running* jobs (a dead worker's job becomes claimable without anyone sweeping it by hand — the lease *is* the sweep for running jobs). `enqueue` returns whether *this* call inserted, which callers mostly ignore: dedupe means "queue it again" is always safe to attempt.

Then the door the rest of the app knocks on — `app/jobs/jobs.py`, one method per job kind, exactly the shape Express's `Jobs` type had:

```python
from typing import Protocol


class Jobs(Protocol):
    async def send_receipt(self, payment_id: int) -> None: ...
    async def deliver_webhook(self, delivery_id: str) -> None: ...
    async def process_photo(self, dish_id: int, file_name: str) -> None: ...
    async def request_refund(self, refund_id: int) -> None: ...


class PgJobs:
    def __init__(self, store: PgJobsStore):
        self._store = store

    async def send_receipt(self, payment_id: int) -> None:
        await self._store.enqueue("send_receipt", {"payment_id": payment_id}, dedupe_key=f"receipt-{payment_id}")

    async def deliver_webhook(self, delivery_id: str) -> None:
        await self._store.enqueue("deliver_webhook", {"delivery_id": delivery_id}, dedupe_key=f"webhook-{delivery_id}")

    async def process_photo(self, dish_id: int, file_name: str) -> None:
        await self._store.enqueue("process_photo", {"dish_id": dish_id, "file_name": file_name}, dedupe_key=f"photo-{file_name}")

    async def request_refund(self, refund_id: int) -> None:
        await self._store.enqueue("request_refund", {"refund_id": refund_id}, dedupe_key=f"refund-{refund_id}")
```

Two habits here that matter more than they look.

**Every job has a dedupe key we choose.** The partial unique index won't add a job whose key already exists. So if the payment webhook arrives twice and both try to queue Ada's receipt, the second enqueue does nothing. Same idea as the idempotency keys in Idempotency 1: a name for the work makes "add it again" harmless. (Postgres lets many `NULL` dedupe keys coexist, which is how the index is partial: keyless jobs are always new.)

**The job data is tiny: ids, not objects.** `send_receipt` carries `{payment_id: 17}`, not Ada's email address and her order. Three reasons:

1. **Freshness.** The job might run a minute later, or (after retries) an hour later. Ada might have changed her email by then. The worker reads the current data from Postgres when it runs.
2. **Privacy.** Job data sits in the database (and may end up in logs when a job fails). An id there tells nobody anything. An email address and a phone number tell them a lot.
3. **Size.** A million small ids is fine; a million copies of order details isn't.

(The `enqueue(..., conn=...)` form exists for Step 4: a caller inside a transaction passes its connection, and the job row commits or rolls back with the effect it describes.)

## Step 4: the receipt job, inside the payment transaction
<!-- bite: 30639838-6ba4-4974-8d93-12739b83f659 -->

`mark_succeeded` from Payments and Webhooks 1 gains its second sentence. Inside its transaction, when the order flips to paid (`UPDATE 1` on orders), the receipt job is inserted *on the same connection*:

```python
# in PgPaymentsRepository.mark_succeeded, after the paid_at update succeeds:
if result == "UPDATE 1":
    await self._jobs.enqueue(
        "send_receipt", {"payment_id": payment_id},
        dedupe_key=f"receipt-{payment_id}", conn=conn,
    )
```

Crash anywhere in that transaction and nothing is half-visible: no paid order without its receipt job, no receipt job for an unpaid payment. That is the Postgres-queue dividend from Step 2, spent deliberately. (The repository, not the service, reaches for the store here because the transaction lives in the repository — the same place the ledger will post in Payments and Webhooks 4.)

The processor is a plain function, no queue vocabulary in it. `app/jobs/processors.py`:

```python
async def send_receipt(deps, payload: dict) -> str:
    receipt = await deps.payments.receipt_details(payload["payment_id"])
    if receipt is None or receipt.receipt_sent_at is not None:
        return "skipped"                    # gone, or already sent
    await deps.mailer.send(
        to=receipt.email,
        subject=f"Mama Put receipt for order {receipt.order_id}",
        text=f"Thank you, {receipt.name}! We received ₦{receipt.amount_kobo // 100:,} for order {receipt.order_id}.",
    )
    await deps.payments.mark_receipt_sent(payload["payment_id"])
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
async def deliver_webhook(deps, payload: dict) -> str:
    delivery = await deps.deliveries.find_by_id(payload["delivery_id"])
    if delivery is None or delivery.delivered_at is not None:
        return "skipped"
    try:
        await deps.sender.send(delivery)
    except Exception as err:
        # Record the delivery's own backoff state, then re-queue a delayed wakeup.
        attempts = delivery.attempts + 1
        give_up = attempts >= MAX_ATTEMPTS
        await deps.deliveries.mark_failed(delivery.id, str(err), None if give_up else backoff_seconds(attempts))
        if not give_up:
            await deps.jobs.enqueue("deliver_webhook", {"delivery_id": delivery.id},
                                    delay_seconds=backoff_seconds(attempts))
        return "retry-scheduled" if not give_up else "gave-up"
    await deps.deliveries.mark_delivered(delivery.id)
    return "sent"
```

Note the processor returns outcomes instead of raising for delivery failures: the delivery row *is* the retry state from Payments and Webhooks 3, so the job layer doesn't keep a second, competing attempt counter. (For jobs where the job row itself is the state — receipts, refunds — the worker's retry is the mechanism, next step.)

## Step 5: the worker program
<!-- bite: 25877181-b84f-4c5a-9049-7bf1a8efc1d9 -->

The worker is a **second program**, with its own composition root, like the web app's lifespan. Same repositories and services, but it doesn't listen on a port. It just takes jobs and runs them. Why separate? Because the two pull in different directions: the web server must answer every request quickly; a worker resizing photos hogs the CPU. Separate, you can run three web copies and one worker, or one web copy and five workers at lunchtime, and a crashing photo job can never take the website down with it.

`app/jobs/worker_loop.py` — the claiming loop, shared shape for any number of workers:

```python
import asyncio
from datetime import datetime, timedelta, timezone

CONCURRENCY = {"send_receipt": 5, "deliver_webhook": 10, "process_photo": 1,
               "request_refund": 2, "check_unsettled": 1, "sweep_lost": 1}
MAX_JOB_ATTEMPTS = 5


async def run_worker(store, handlers, stop: asyncio.Event) -> None:
    semaphores = {kind: asyncio.Semaphore(n) for kind, n in CONCURRENCY.items()}
    in_flight: set[asyncio.Task] = set()

    async def run_one(kind, job):
        async with semaphores[kind]:
            try:
                await handlers[kind](job.payload)
                await store.complete(job.id)
            except Exception as err:
                give_up = job.attempts >= MAX_JOB_ATTEMPTS
                retry_at = datetime.now(timezone.utc) + timedelta(seconds=min(10 * 2 ** job.attempts, 300))
                await store.fail(job.id, str(err), None if give_up else retry_at, give_up)
                print(f"job {job.id} ({kind}) {'failed for good' if give_up else 'failed, will retry'}: {err}")

    while not stop.is_set():
        claimed = await store.claim_due(list(CONCURRENCY), limit=20)
        if not claimed:
            try:
                await asyncio.wait_for(stop.wait(), timeout=0.5)
            except TimeoutError:
                pass
            continue
        for job in claimed:
            task = asyncio.create_task(run_one(job.kind, job))
            in_flight.add(task)
            task.add_done_callback(in_flight.discard)
        if in_flight:
            await asyncio.gather(*in_flight, return_exceptions=True)
```

Concurrency is chosen per kind: emails and webhooks mostly *wait* on the network, so 5–10 at once is useful; photos are CPU work, one at a time is right on a small server. Two photo jobs at once just take twice as long each.

`worker.py` at the project root — the second entry point, beside `app/main.py`'s uvicorn:

```python
import asyncio
import os
import signal

from dotenv import load_dotenv

from app.db.pool import create_pool
from app.jobs.worker_loop import run_worker
# ...build PgJobsStore, repositories, mailer, sender, handlers dict...

async def main():
    load_dotenv()
    pool = await create_pool(os.environ["DATABASE_URL"])
    store = PgJobsStore(pool)
    handlers = {
        "send_receipt": lambda payload: send_receipt(deps, payload),
        "deliver_webhook": lambda payload: deliver_webhook(deps, payload),
        "process_photo": lambda payload: process_photo(deps, payload),
        "request_refund": lambda payload: request_refund(deps, payload),
    }
    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGTERM, signal.SIGINT):
        loop.add_signal_handler(sig, stop.set)
    print("worker started")
    try:
        await run_worker(store, handlers, stop)
    finally:
        await pool.close()


asyncio.run(main())
```

Run it in a second terminal, next to the web app:

```bash
uv run uvicorn app.main:app --reload     # terminal 1: the web app
uv run python worker.py                  # terminal 2: the worker
```

Things to notice:

1. **Shutdown is polite by construction.** The signal sets the stop event; the loop finishes in-flight jobs (the `gather`) and claims nothing new; `main` closes the pool. A deploy SIGTERM mid-photo lets that one finish instead of stranding it — and even if it didn't, the lease would expire and another worker would redo it. (Part 2 adds the sweeper that re-queues anything the gap still loses.)
2. **Processors raise, the loop decides.** A processor that raises is a job failure: `run_one` records it, backs off exponentially (10 s, 20 s, 40 s…), and gives up after five attempts with a log line a person can find. A processor that *returns* an outcome string (like `deliver_webhook`'s `"retry-scheduled"`) is a job that handled its own failure — the delivery row owns that retry state, deliberately, from Payments and Webhooks 3.
3. **The web app's sender loop from Payments and Webhooks 3 retires.** Webhook sending now happens only through `deliver_webhook` jobs in this worker; remove the lifespan sender task (its `run_once` logic survives inside the processor). One queue, one worker shape, three job kinds — that was the point of this lesson.

## Seeing the two programs
<!-- bite: 22e517ba-2299-440a-97bc-254f0bb57ad2 -->

How the web app, the queue table and the worker fit together, with the receipt job written inside `mark_succeeded`'s transaction.

![Two programs and one Postgres queue: the web app answers fast and writes jobs (send_receipt enqueued inside the payment transaction with dedupe key receipt-<payment>), the worker claims due jobs with SKIP LOCKED and per-kind concurrency, reads and writes Postgres, and retries a failed job after 10, 20, 40 and 80 seconds](../../../images/fa-payment-job-tx.svg)

## Step 6: photo processing, the CPU job
<!-- bite: 4b50893a-4b23-4f89-888b-e7d74ba7ab81 -->

The third processor earns the separate worker: `process_photo` makes a thumbnail with Pillow (`uv add pillow`):

```python
import io
from pathlib import Path

from PIL import Image


async def process_photo(deps, payload: dict) -> str:
    dish_id, file_name = payload["dish_id"], payload["file_name"]
    source = deps.photos_folder / file_name
    data = source.read_bytes()
    image = Image.open(io.BytesIO(data))
    image.thumbnail((512, 512))
    thumb_name = f"thumb-{file_name}"
    image.save(deps.photos_folder / thumb_name)
    await deps.menu_repository.update_thumbnail(dish_id, thumb_name)
    return "done"
```

The upload route from Security 2 enqueues it after saving (its dedupe key is `photo-<file_name>`, hyper-specific per upload, so a replayed enqueue can never collide with a different photo). Until the job runs, the dish shows the original — the processor is an improvement, not a gate, which is exactly the "needs it now? No" test from Step 1.

## The Python in this lesson
<!-- bite: fa05ad60-bd0d-4448-8229-4d4e049f58bc -->

1. **`ON CONFLICT (dedupe_key) WHERE dedupe_key IS NOT NULL DO NOTHING`**: The partial unique index must be named in the conflict target with its predicate, or Postgres cannot infer it. Keyless jobs (`dedupe_key=None`) never conflict — many NULLs are allowed by the index.
2. **`kind = ANY($1)` with a Python list**: asyncpg sends the list as a Postgres array; `= ANY` matches any of the worker's kinds in one claim query, so one loop serves every queue.
3. **`asyncio.Semaphore(n)` per kind**: Bounds concurrent executions per kind without threads — the async analogue of BullMQ's per-queue concurrency numbers.
4. **`loop.add_signal_handler(SIGTERM, stop.set)`**: The asyncio-native way to receive Unix signals: the callback sets the event, the loop notices between awaits, in-flight work drains through the `gather`, and nothing is cancelled mid-statement.
5. **`make_interval(secs => $4)`**: Postgres builds the delay interval server-side from the bound parameter — available_at arithmetic stays in the database's clock, one clock for the queue.
6. **`Image.thumbnail((512, 512))`**: In-place downsizing that preserves aspect ratio and never enlarges. CPU work — which is why it is in this lesson's worker and not in the upload request.

## Your project so far
<!-- bite: d9b63219-7dba-406a-bb5e-a25554cd41ac -->

```text
mama-put/
├── pyproject.toml                ← now also depends on pillow (httpx already present)
├── worker.py                     ← NEW: the second entry point (uv run python worker.py)
├── migrations/
│   └── 013_jobs.sql              ← NEW: jobs queue; payments.receipt_sent_at; dishes.thumbnail
└── app/
    ├── factory.py                ← lifespan builds PgJobsStore; sender loop retired (jobs own delivery now)
    ├── jobs/
    │   ├── store.py              ← NEW: PgJobsStore (enqueue/claim_due/complete/fail)
    │   ├── jobs.py               ← NEW: Jobs protocol + PgJobs (the one door: send_receipt, ...)
    │   ├── processors.py         ← NEW: send_receipt, deliver_webhook, process_photo (plain functions)
    │   └── worker_loop.py        ← NEW: claim loop, per-kind concurrency, retry with backoff
    ├── payments/
    │   └── pg_repository.py      ← mark_succeeded enqueues send_receipt in its transaction
    ├── menu/
    │   └── photos.py             ← upload enqueue goes through Jobs.process_photo
    └── shared/
        └── mailer.py             ← NEW: Mailer protocol + console implementation
```

## Common mistakes
<!-- bite: afce5218-ff3f-4a0e-887b-001f4fade6e7 -->

1. **Job data carrying objects instead of ids.** Stale emails, private data in logs, bloated rows. Carry ids; read fresh at run time.
2. **No dedupe key.** "Queue it again" from two code paths double-sends. Name every unit of work you can name.
3. **Check-then-insert claiming.** Two workers both see "no job" and both run it. One conditional `UPDATE ... SKIP LOCKED` decides.
4. **Catching a processor's exception and swallowing it.** The worker thinks the job succeeded. Raise, or return an explicit handled outcome — never both-silently.
5. **Jobs in the web process for CPU work.** Photo resizing in a request stalls that customer's answer and every request queued behind the event loop's thread. That's what the second program is for.
6. **Forgetting the lease.** A claimed job with no expiry strands forever when its worker dies. Every claim sets one; every claim query reclaims expired ones.

## Check your understanding
<!-- bite: e8624b60-9a34-4ab0-a76f-79de2fb47a0c -->

Try each one before you open the answer.

1. <!-- q: mcq id="30a9ba2f" -->
   Which of these belongs in a background job rather than the request?

   - [x] Sending Ada's receipt email after her payment settles
   - [ ] Taking portions when she places the order
   - [ ] Marking the payment succeeded in the webhook handler
   - [ ] Checking that the dish exists before accepting the order

   <details><summary>Answer</summary>

   The receipt needs nothing from the answer; the rest change what the answer itself must say. The test from Step 1: does the caller need the result *in this response*?

   </details>

2. <!-- q: open id="ef96162f" -->
   The receipt processor sends the email, then crashes before marking it sent. What does Ada get, and why was that the chosen direction?

   <details><summary>Answer</summary>

   Two receipts (the lease expires, the job reruns, `receipt_sent_at` was never set). Send-then-mark was chosen because a missing receipt is worse than a duplicated one — and the `receipt_sent_at` check plus the dedupe key stop every non-crash repeat.

   </details>

3. <!-- q: mcq id="f0748ea8" -->
   `send_receipt` is enqueued twice with dedupe key `receipt-17` (webhook duplicate). What happens?

   - [x] The second insert does nothing: the partial unique index on `dedupe_key` already holds `receipt-17`
   - [ ] Two jobs queue and both send
   - [ ] The first job is cancelled and replaced
   - [ ] Postgres errors and the webhook fails

   <details><summary>Answer</summary>

   `INSERT ... ON CONFLICT (dedupe_key) WHERE dedupe_key IS NOT NULL DO NOTHING` makes re-queueing harmless — the same naming trick as idempotency keys, applied to work.

   </details>

4. <!-- q: open id="3895709a" -->
   Why does the `send_receipt` payload carry only `payment_id`, not Ada's email and order total?

   <details><summary>Answer</summary>

   Freshness (she may change her email before the job runs; the worker reads current data), privacy (job payloads sit in tables and logs), and size. Ids are the durable, minimal payload.

   </details>

5. <!-- q: mcq id="e3c8b5cf" -->
   A processor catches a send failure, records it on the delivery row, schedules its own retry, and *returns* `"retry-scheduled"` instead of raising. What does the worker loop do with that job?

   - [x] Marks it complete: the delivery row now owns the retry state, and the follow-up job was already enqueued with its backoff delay
   - [ ] Retries it immediately with backoff, double-scheduling
   - [ ] Marks it failed for good
   - [ ] Crashes the worker loop

   <details><summary>Answer</summary>

   Two retry owners would fight: the job row's attempts/backoff and the delivery row's. For webhooks the delivery row won that argument in Payments and Webhooks 3, so the processor handles its failure explicitly and the job completes. Raising is for jobs whose own row is the retry state.

   </details>

## Practice
<!-- bite: 408e074f-fc44-443d-82c9-96e076a151ab -->

1. Run both programs (`uv run uvicorn app.main:app --reload` and `uv run python worker.py`), place and pay for an order through the test-mode checkout, and watch the receipt job appear and complete in `jobs` (the console mailer prints the email).
2. Stop the worker, place and pay for another order, and watch the job sit `queued`. Start the worker again and watch it drain — the payment and its receipt survived the gap because both live in Postgres.

**Done when** a paid order produces exactly one receipt job (duplicate webhooks don't add another), the console mailer prints it from the worker process, a stopped worker leaves jobs queued rather than lost, and Ctrl+C on the worker finishes in-flight work before exiting.

## Before moving on
<!-- bite: ba3c86d6-16c6-47fd-8adc-f91bf8f9c380 -->

Work that doesn't belong in a request now has a home: a Postgres queue claimed safely by a second program, deduped by name, leased against crashes, with the receipt job written inside the very transaction that settled the payment.

Jobs 2 adds the rest of the vocabulary: work that should happen *later*, work that should happen *on a timetable*, the sweeper for anything the crash gaps still lose, and polite shutdown done properly. (Signals already landed in this lesson's `worker.py`; part 2 hardens what happens around them.)

**Next:** [[backend/frameworks/fastapi/05-what-real-products-need/040-background-jobs-2|Background Jobs and Queues 2: Using Jobs Safely]]. Delayed and scheduled jobs, the lost-job sweeper, watching the queues, and testing processors.

## Related
<!-- bite: 81a09105-a4ee-45c0-89d2-a9ad5dc80b69 -->

- [[backend/frameworks/fastapi/05-what-real-products-need/038-payments-and-webhooks-3|Previous: Payments and Webhooks 3]]
- [[backend/05-database-internals/12-the-connection-pool/index|The Connection Pool]] — the pool this queue claims from, measured in the core

## About this lesson
<!-- bite: 13f827bd-29b6-4900-8051-417b0279b696 -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]] adapted to this subject's Postgres-queue decision, and not run. The deviation from Express is stated in Step 2 and is the lesson's spine: jobs ride the same Postgres (same-transaction enqueue for receipts, `SKIP LOCKED` claims already taught), at the honest cost of polling and broker features — BullMQ/Redis and brokers are named as the scale-out answer in Message Brokers 1. Migration added: `013_jobs.sql`. Live-check risks: partial-unique-index conflict inference in `enqueue`, `kind = ANY($1)` array binding, lease-expiry reclaim under two workers, signal-handler shutdown draining in-flight jobs, and Pillow thumbnail behaviour on the accepted formats.
- **Level:** Intermediate → Advanced. Lesson 39, part 1 of 3 on background jobs, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers what belongs in a job, a Postgres queue (chosen over Redis/BullMQ for this subject, with the trade-off stated), dedupe keys and id-only payloads, processors as plain functions, and the worker as a second entry point with per-kind concurrency.
