---
id: 33313a24-4d18-488a-8f30-bd4c1ee79fad
---

# Payments and Webhooks 3: Sending Our Own Webhooks

**Sending a webhook means writing the event down first, then delivering it from a background loop that signs it, retries it with growing waits, and only marks it done when the receiver answers 2xx.**

## Before you start
<!-- bite: 1c5c16c3-0ea1-49f0-b949-a84598c57334 -->

You should have Paystack webhooks received and checked from [[backend/frameworks/flask/05-what-real-products-need/037-payments-and-webhooks-2|Payments and Webhooks 2: Receiving Paystack's Webhook]], and the `webhook_deliveries` table from its migration.

After this lesson you will be able to:

1. Send your **own** signed webhooks to a delivery partner, with a timestamp and an event id.
2. Retry failed deliveries with growing backoff and jitter, and give up cleanly.
3. Test incoming and outgoing webhooks without Paystack or the partner running.

## What sending a webhook means
<!-- bite: e85a3cf7-b569-41d9-b5aa-2496a97341bc -->

Paystack tells us when Ada pays. Now we have news of our own: order 42 is ready for pickup. So how do we tell Okada Riders in a way they can trust, and what if their server is down? The receiver is another company's server; it will sometimes be down, slow, or gone. At-least-once delivery with an event id they can dedupe on is the whole contract.

This is part 3 of 3. We enqueue on `order.ready`, build the sender, claim work so two copies can't double-send, and test it with a fake partner. Background Jobs 1 will move this delivery into the general job queue; here it gets its own loop so the mechanics are visible first.

## Where we stopped
<!-- bite: 8e390b63-8655-43bc-b486-c4b835fae19d -->

Payments and Webhooks 2 ended with orders paid but riders uninformed: Mama still phones Okada Riders when food is ready. They've given us a URL, `https://okada-riders.example/hooks/mama-put`, and we've agreed on a shared secret.

## Step 1: sending our own webhooks
<!-- bite: 0a9fb3a8-9f36-471f-ac76-277e034d09b0 -->

Sending a webhook is more than one `httpx` call. Everything we needed from Paystack, Okada Riders needs from us:

1. **A signature**, so they know it's really from us.
2. **A timestamp in the signature**, so nobody can record one of our webhooks and replay it next week.
3. **An event id**, so they can ignore duplicates.
4. **Retries**, because their server will sometimes be down, and they're relying on at-least-once delivery.

### Writing it down first

When the order becomes ready, we don't call Okada Riders right there. We write the webhook into `webhook_deliveries` and move on. A separate sender picks it up.

`app/webhooks/deliveries.py`:

```python
import json
from dataclasses import dataclass
from datetime import datetime

from psycopg.rows import dict_row


@dataclass(frozen=True)
class Delivery:
    id: str
    url: str
    event_type: str
    payload: dict
    attempts: int
    next_attempt_at: datetime
    delivered_at: datetime | None
    last_error: str | None
    created_at: datetime


class PgDeliveries:
    def __init__(self, pool):
        self._pool = pool

    def enqueue(self, url: str, event_type: str, payload: dict) -> str:
        with self._pool.connection() as conn:
            delivery_id = conn.execute(
                "INSERT INTO webhook_deliveries (url, event_type, payload) VALUES (%s, %s, %s::jsonb) RETURNING id",
                (url, event_type, json.dumps(payload)),
            ).fetchone()[0]
            conn.commit()
            return str(delivery_id)
```

(and in the orders service, after a successful change to `ready` — the service gained optional `deliveries` and `delivery_url` dependencies in `create_orders_service`, injected from the composition root):

```python
updated = self._orders_repository.update_status(order_id, status)
if status == "ready" and self._deliveries is not None:
    self._deliveries.enqueue(
        self._delivery_url,
        "order.ready",
        {
            "orderId": order["id"],
            "readyAt": datetime.now(timezone.utc).isoformat(),
            "quantity": order["quantity"],
            "dishId": order["dish_id"],
        },
    )
return updated
```

Why write it down instead of sending at once? Three reasons. The cook's tap on "ready" doesn't wait for Okada Riders' server. If their server is down, the webhook isn't lost; it's sitting in a table. And a restart of our app loses nothing, because the queue is in Postgres, not in memory.

Notice what's **not** in the payload: Ada's name, email or phone. The rider needs to know an order is ready at Mama's; they don't need her details until a delivery is booked, and then through Okada Riders' own system. Send another company only what it needs. Everything you send, you can't take back.

(One honest gap: the status change and the `enqueue` are two separate queries. If the app crashed exactly between them, the order would be ready and the webhook never written. Background Jobs 2's sweeper closes this gap for deliveries by re-checking Postgres truth, and doing it properly in one transaction is the **outbox** in [[backend/frameworks/flask/07-more-than-one-service/062-splitting-out-a-microservice-2|Splitting Out a Microservice 2]].)

### Claiming work safely

`claim_due` is where two copies of our app could trip over each other. Run two servers (we will, in Scaling Out 1), and both sender loops wake up every 5 seconds. Without care, both pick the same webhook and send it twice.

```python
def claim_due(self, limit: int) -> list[Delivery]:
    with self._pool.connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                UPDATE webhook_deliveries
                   SET attempts = attempts + 1,
                       next_attempt_at = now() + interval '1 minute'
                 WHERE id IN (
                   SELECT id FROM webhook_deliveries
                    WHERE delivered_at IS NULL AND next_attempt_at <= now()
                    ORDER BY next_attempt_at
                    LIMIT %s
                    FOR UPDATE SKIP LOCKED
                 )
                RETURNING *
                """,
                (limit,),
            )
            rows = cur.fetchall()
        conn.commit()
        return [to_delivery(r) for r in rows]
```

Two things make this safe:

1. **`FOR UPDATE SKIP LOCKED`** locks the rows this sender picks, and tells any other sender looking at the same moment to *skip* locked rows instead of waiting for them. So two senders take different webhooks.
2. **Pushing `next_attempt_at` a minute forward** is a lease: "this is mine for a minute". If our server dies mid-send, the row isn't stuck forever. A minute later it's due again and someone else picks it up.

`mark_delivered` sets `delivered_at = now()`. `mark_failed` saves `last_error` and sets `next_attempt_at` from the backoff, or, when giving up, sets it to a far-future date (`'9999-01-01'`) so it's never picked again but stays in the table for a person to see. (FastAPI's sibling uses Postgres `'infinity'` here; psycopg cannot load an infinite timestamp back into a Python `datetime` — it raises on read — so this subject writes the largest ordinary date instead. Same intent, readable back.)

### The sender loop

`app/webhooks/sender.py`. The sync `httpx.Client` is injected exactly like Paystack's in Payments and Webhooks 1 — built in the composition root with its own 5-second timeout, closed at process exit, never global:

```python
import hashlib
import hmac
import json
import random
import threading
from datetime import datetime, timezone

import httpx

MAX_ATTEMPTS = 15


def backoff_seconds(attempts: int) -> float:
    base = min(30 * 2 ** (attempts - 1), 6 * 3600)     # 30 s, 1 min, 2 min, ... up to 6 h
    return base + random.uniform(0, base * 0.2)        # plus up to 20% jitter


class WebhookSender:
    def __init__(self, deliveries, secret: str, client: httpx.Client):
        self._deliveries = deliveries
        self._secret = secret
        self._client = client

    def send(self, delivery) -> None:
        timestamp = int(datetime.now(timezone.utc).timestamp())
        body = json.dumps(
            {
                "id": str(delivery.id),
                "type": delivery.event_type,
                "createdAt": delivery.created_at.isoformat(),
                "data": delivery.payload,
            },
            separators=(",", ":"),
        )
        signature = hmac.new(
            self._secret.encode(), f"{timestamp}.{body}".encode(), hashlib.sha256
        ).hexdigest()
        response = self._client.post(
            delivery.url,
            content=body,
            headers={
                "Content-Type": "application/json",
                "MamaPut-Event-Id": str(delivery.id),
                "MamaPut-Signature": f"t={timestamp},v1={signature}",
            },
            follow_redirects=False,
        )
        if not 200 <= response.status_code < 300:
            raise RuntimeError(f"answered {response.status_code}")

    def run_once(self) -> None:
        due = self._deliveries.claim_due(10)
        for delivery in due:
            try:
                self.send(delivery)
                self._deliveries.mark_delivered(delivery.id)
            except Exception as err:
                give_up = delivery.attempts >= MAX_ATTEMPTS
                self._deliveries.mark_failed(
                    delivery.id, str(err), None if give_up else backoff_seconds(delivery.attempts)
                )
                print(f"webhook delivery {'gave up' if give_up else 'failed, will retry'}: {delivery.id} attempts={delivery.attempts} error={err}")

    def run_forever(self, stop: threading.Event) -> None:
        while not stop.is_set():
            try:
                self.run_once()
            except Exception as err:
                print(f"webhook sender crashed: {err!r}")
            stop.wait(5)
```

A lot of small decisions, each one learned the hard way by someone:

1. **What gets signed is `timestamp.body`**, not just the body. The receiver checks the timestamp is recent, so a webhook recorded today is useless next week, even though its signature is real.
2. **`MamaPut-Event-Id`** is the delivery's id, the same on every retry. That's what lets Okada Riders skip duplicates.
3. **Only 2xx counts.** A redirect, a 404, a 500: all failures. `follow_redirects=False` (httpx's default, stated anyway) stops the client from quietly following a redirect somewhere we didn't agree to send.
4. **A 5-second timeout** on the sender's own client. A slow partner mustn't hold up the queue.
5. **Backoff that grows**: 30 seconds, then 1 minute, 2, 4, ... up to 6 hours between tries. If their server is down for an hour, hammering it every 5 seconds helps nobody, and may be part of why it's down.
6. **Jitter.** If 500 webhooks all failed at the same moment, without jitter they'd all retry at the same moment too, and knock the partner over again. `random.uniform` spreads them out — the standard library is all this needs.
7. **Give up eventually**, and log it, so a person can look. Fifteen attempts, with the gaps capped at 6 hours, take about a day and a half.

Starting it is Flask's honest version of a lifespan task: there is no lifespan here, so the composition root (and only the composition root, in the real-services build path) starts one **daemon thread** running `run_forever`, stores its stop event on `app.extensions`, and registers stop-and-close calls with `atexit` beside the pool and provider closes:

```python
    if webhook_sender is not None:
        stop_sender = threading.Event()
        app.extensions["webhook_sender_stop"] = stop_sender
        thread = threading.Thread(
            target=webhook_sender.run_forever, args=(stop_sender,),
            daemon=True, name="webhook-sender",
        )
        thread.start()
        atexit.register(stop_sender.set)
```

Daemon, stated plainly: the thread lives and dies with the process, is never joined, and if the process is killed mid-send the delivery's one-minute lease simply expires and the next sender picks the row up. Tests never start it — they inject services and call `run_once()` directly, which is why the loop body and the one-shot are separate methods. And yes: this is a small, hand-made job queue. In [[backend/frameworks/flask/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]] we generalise it into the app's job system, the sender loop thread retires, and having built one yourself, you'll know exactly what it does for you.

### What Okada Riders does with it

They'll ask "how do we check your signature?", so write it down for them. This is roughly the code on *their* side, and it's a good way to check your own design:

```python
def is_from_mama_put(raw_body: bytes, header: str, secret: str) -> bool:
    parts = dict(part.split("=", 1) for part in header.split(","))
    try:
        timestamp = int(parts["t"])
    except (KeyError, ValueError):
        return False
    if abs(int(datetime.now(timezone.utc).timestamp()) - timestamp) > 5 * 60:
        return False    # older than 5 minutes: replay
    expected = hmac.new(secret.encode(), f"{timestamp}.".encode() + raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, parts.get("v1", ""))
```

Then they check `MamaPut-Event-Id` against the ids they've already seen, answer 200 quickly, and do their work. It's everything we did for Paystack, from the other side. Good webhook design is just being the sender you'd want to receive from.

One more thing worth knowing. Here the URL comes from our own config. Some products let *customers* type in their own webhook URL. Then you must check it doesn't point inside your own network, or someone sets their URL to `http://169.254.169.254/` or `http://localhost:5432` and makes your server attack itself. That's called **SSRF** (server-side request forgery), and [[backend/frameworks/flask/04-who-can-do-what/031-security-2|Security 2]]'s ideas apply: treat the URL as hostile input.

## Seeing a delivery retried
<!-- bite: 392e7ec9-967b-4c7c-b8ab-73788bbd0224 -->

What happens to one `order.ready` webhook, including when Okada Riders is down.

![Sending order.ready to Okada Riders: the kitchen marks order 42 ready and a webhook_deliveries row is queued; every 5 seconds the sender claims due rows with SKIP LOCKED (two senders take disjoint batches), signs timestamp.body with HMAC-SHA256 and POSTs with a 5 second timeout; a 2xx marks it delivered, anything else waits 30 seconds then 1, 2, 4 up to 64 minutes plus jitter, capped at 6 hours, and gives up after 15 attempts to a far-future next_attempt_at](../../../images/fl-webhook-out.svg)

## Step 2: testing it
<!-- bite: 894e2b12-aaf2-4f40-a6de-1fa678e0f88b -->

Testing 1 and 2's tools cover all of this without Okada Riders running.

**The partner is a fake transport.** Build the sender on a sync `httpx.Client` whose transport answers from a script, and assert on the requests it captured:

```python
requests_seen = []

def handler(request: httpx.Request) -> httpx.Response:
    requests_seen.append(request)
    if len(requests_seen) == 1:
        return httpx.Response(500)          # down the first time
    return httpx.Response(200)

client = httpx.Client(transport=httpx.MockTransport(handler), timeout=5.0)
sender = WebhookSender(fake_deliveries, "test-secret", client)
sender.run_once()                     # fails, schedules a retry
sender.run_once()                     # (claim again in the fake store) succeeds
```

Then assert what a receiver would assert: the `MamaPut-Signature` recomputes over `f"{t}.{body}"` from the captured request, the `MamaPut-Event-Id` is identical across both attempts, and the first attempt scheduled a retry roughly 30 seconds out (plus jitter). Signing bugs — the classic being signing the parsed dict instead of the exact body string sent — fail here, in milliseconds, with no partner anywhere.

**The store is a fake too.** `sender` only needs `claim_due`/`mark_delivered`/`mark_failed`; the in-memory deliveries fake from Testing 1's support (same shape, a list instead of SQL) proves the retry/give-up bookkeeping without Postgres. The real `SKIP LOCKED` claim gets its one integration outing in Background Jobs 2's database tests — two claims, disjoint batches, verified against a real database while this lesson was written.

## The Python in this lesson
<!-- bite: 625bc768-7754-44bb-a244-af8b59775be0 -->

1. **`threading.Thread(..., daemon=True)` started by the composition root**: Flask has no lifespan to own background work, so the one place that builds real services starts the loop thread and registers its stop with `atexit`. Daemon means the thread dies with the process; the delivery lease, not the thread, is the recovery story.
2. **`stop.wait(5)` instead of `time.sleep(5)`**: Sleeping on the stop event wakes the loop immediately at shutdown instead of waiting out a poll interval — the sync spelling of an interruptible sleep.
3. **`separators=(",", ":")` in `json.dumps`**: The signed body is compact and byte-stable. What we sign is exactly what we send, because `send()` signs the string it then posts as `content=`.
4. **`random.uniform(0, base * 0.2)`**: Jitter from the standard library: a uniform random extra up to 20% of the base wait. Identical failures no longer retry in lockstep.
5. **`'9999-01-01'` instead of `'infinity'`**: psycopg raises when loading an infinite `timestamptz` into a Python datetime, so a given-up row would crash every later read of it. The largest ordinary date is never due again and reads back fine.

## Your project so far
<!-- bite: f60dccf8-cc5e-4b37-8429-f8b082296f57 -->

```text
mama-put/
└── app/
    ├── main.py                   ← sender thread started in the real-services path only; atexit stop/close
    ├── orders/service.py         ← ready enqueues an order.ready delivery (payload: ids only)
    └── webhooks/
        ├── deliveries.py         ← NEW: enqueue/find/claim_due (SKIP LOCKED)/mark_*; in-memory fake
        └── sender.py             ← NEW: sign t.body, 2xx only, backoff+jitter, give up after 15
```

Only the new and changed files are shown. No new routes this lesson, so the contract pin stays at 41.

## Common mistakes
<!-- bite: ebf30a8d-a48f-450b-9f65-f34e8e0e03ea -->

1. **Sending inline in the status-change request.** The cook's tap waits on the partner's server, and a down partner loses the notification. Write the row first; let the sender knock.
2. **Sending personal data to the partner.** Name, email and phone stay ours. The payload carries ids and quantities only.
3. **Signing the parsed dict, or re-serialising after signing.** Sign the exact string you post. The captured-request test exists to catch precisely this.
4. **Following redirects.** A 3xx is not their acceptance. Only 2xx marks delivered, and `follow_redirects=False` keeps the client honest.
5. **Retrying in lockstep.** Backoff without jitter makes a recovering partner get hit by every queued webhook at the same second.
6. **Writing `'infinity'` and reading it back with psycopg.** The write works; the read crashes. Give-up rows use `'9999-01-01'` in this subject.

## Check your understanding
<!-- bite: 34bcd048-89c8-4372-90b9-7a0a14c6b318 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8b81eb9c" -->
   Two copies of our app both run the sender every 5 seconds. What stops both sending the same delivery?

   - [x] `claim_due` uses SKIP LOCKED and a lease, so each row is claimed by one sender
   - [ ] They take turns by clock minute
   - [ ] The sender thread is daemonised
   - [ ] Postgres serialises the whole table

   <details><summary>Answer</summary>

   `claim_due` takes due rows with `FOR UPDATE SKIP LOCKED` and gives each a one-minute lease (`next_attempt_at` pushed forward), so each row goes to one sender and a dead sender's row becomes due again.

   </details>

2. <!-- q: exact id="38d5bae8" answer="480" -->
   The backoff is `30 * 2 ** (attempts - 1)` seconds, capped at 6 hours, plus jitter. Ignoring jitter, how many seconds does the sender wait after the 5th failed attempt?

   <details><summary>Answer</summary>

   480 seconds (8 minutes): 30, 60, 120, 240, 480 — doubling from 30 seconds, before the cap matters.

   </details>

3. <!-- q: open id="27ce3305" -->
   Why is the signature over `timestamp.body` instead of just the body?

   <details><summary>Answer</summary>

   The timestamp inside the signed text lets the receiver reject old messages: a recorded webhook replayed next week has a real signature but a stale time, and the 5-minute freshness check refuses it.

   </details>

4. <!-- q: mcq id="5a83379e" -->
   Okada Riders' server is down for an hour. What does our sender do during that hour, and what does Ada's customer experience?

   - [x] Nothing visible: deliveries wait in the table, retrying with growing gaps, while the kitchen's "ready" tap already answered
   - [ ] The ready request fails after 5 seconds
   - [ ] Every 5 seconds it hammers their server again
   - [ ] The deliveries are dropped and re-sent manually

   <details><summary>Answer</summary>

   Write-first is the whole point: the tap answered, the rows wait, and the gaps grow 30 seconds, 1, 2, 4 minutes… up to 6 hours with jitter, so a recovering partner isn't knocked over by a synchronized retry storm.

   </details>

5. <!-- q: open id="20c72ffb" -->
   Why does the sender loop run on a daemon thread started by the composition root, rather than inside `create_app` unconditionally?

   <details><summary>Answer</summary>

   Flask has no lifespan, and `create_app` runs for every test with fakes injected: an unconditional thread would poll a real queue (or a fake) during test imports and in every worker process. The composition root's real-services path is the one place that owns process lifetime, so it starts the thread there, registers its stop with `atexit`, and tests call `run_once()` directly instead.

   </details>

6. <!-- q: mcq id="86cf0ff6" -->
   Fifteen attempts have failed. What is true of the delivery row now?

   - [x] It stays in the table with `next_attempt_at` at 9999-01-01 and the last error recorded, for a person to see
   - [ ] It is deleted
   - [ ] Its `delivered_at` is set anyway
   - [ ] It retries hourly forever

   <details><summary>Answer</summary>

   Give-up is a visible terminal state, not a cleanup: the row keeps its attempts and `last_error`, parked at the far-future date so no sender — and no sweeper — ever picks it again, while a human finds it in the table.

   </details>

## Practice
<!-- bite: 13a64d3f-3a26-475a-97dc-b6f0da8bb786 -->

1. Point the sender at a local fake partner (Testing 1's mock transport in a test, or a tiny Flask route on another port) that fails twice and then succeeds. Watch exactly one successful delivery, with the same `MamaPut-Event-Id` all three times.
2. Kill the sender mid-claim (stop the process between claim and send) and confirm the delivery becomes due again after its lease minute and is sent by the next sender, once.

**Done when** a fake partner that fails twice then succeeds gets exactly one successful delivery with a stable event id and a recomputable signature, the retry gaps match the backoff schedule plus at most 20% jitter, and a given-up row shows its last error at `9999-01-01`.

## Before moving on
<!-- bite: fd61428f-a366-43e0-a3dc-fd69d9048798 -->

Paystack can tell us, and we can tell Okada Riders: signed both ways, retried politely, written down first.

But look at what we built by hand along the way: a table of work to do, a loop that wakes up every 5 seconds, retries with backoff, a lease so two servers don't collide. That's a job queue, and we'll need many more: receipts by email, the hourly check on unsettled payments, resizing dish photos, refunds. Writing a little queue for each would be a mess. So we build the general one — in the database we already have.

**Next:** [[backend/frameworks/flask/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1: Queues and a Worker]]. What belongs in a job, a Postgres queue with dedupe keys and leases, the receipt inside the payment transaction, and `worker.py` as a second program.

## Related
<!-- bite: 1c894a48-4ea2-46bf-81e0-072931f4e2d4 -->

- [[backend/frameworks/flask/04-who-can-do-what/033-idempotency-2|Idempotency 2]] — the lease-and-claim shape, and at-least-once thinking
- [[backend/frameworks/flask/05-what-real-products-need/037-payments-and-webhooks-2|Previous: Payments and Webhooks 2]]

## About this lesson
<!-- bite: 51e083f9-beaa-48bd-b73c-b3d1b4cd37b6 -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3]] in Flask idiom (sync sender on a daemon thread started by the composition root's real-services path — Flask has no lifespan to own it — `run_once` separated so tests never start the thread; Postgres `'infinity'` replaced with `'9999-01-01'` because psycopg raises loading an infinite timestamp, caught in scratch), and not run as a whole. Verified in scratch while writing: a mock-transport partner answering 500 then 200 receives two attempts with identical event ids and a signature that recomputes over the captured bytes, backoff waits stay within base plus 20% jitter up to the 6-hour cap, two Postgres claims take disjoint batches, and a given-up row reads back parked at 9999 with the sweeper excluding it. Scratch ran on `postgres:16-alpine`; lessons pin `postgres:17` (official runs queued in LIVE-RUNS). No new routes; contract pin stays 41.
- **Level:** Intermediate → Advanced. Lesson 38, part 3 of 3 on payments and webhooks, in [[backend/frameworks/flask/index|Flask]]. Covers writing deliveries down first, signing `timestamp.body` with a stable event id, claiming due work with SKIP LOCKED and a lease, capped backoff with jitter and a visible give-up, the receiver's side of the check, SSRF awareness for partner URLs, and testing the sender with a fake transport.
