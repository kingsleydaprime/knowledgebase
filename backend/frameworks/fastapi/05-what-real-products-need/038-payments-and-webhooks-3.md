---
id: 7fd160a9-99a5-4215-a6d0-74055bc3c19e
---

# Payments and Webhooks 3: Sending Our Own Webhooks

**Sending a webhook means writing the event down first, then delivering it from a background loop that signs it, retries it with growing waits, and only marks it done when the receiver answers 2xx.**

## Before you start
<!-- bite: ee29622b-7ea3-4626-b957-e5e78ec6472a -->

You should have payments settling from [[backend/frameworks/fastapi/05-what-real-products-need/037-payments-and-webhooks-2|Payments and Webhooks 2]], with the `webhook_deliveries` table from Payments and Webhooks 1's second migration.

After this lesson you will be able to:

1. Write a webhook delivery down before sending it, so a crash or a partner outage loses nothing.
2. Sign outgoing webhooks with a timestamp, so recorded ones can't be replayed next week.
3. Claim due deliveries safely with `FOR UPDATE SKIP LOCKED`, retry with backoff and jitter, and give up eventually — loudly.

## What sending a webhook means
<!-- bite: 4e4f6378-614b-4d7b-8566-bb99311c675d -->

Now the other direction. When the kitchen marks order 42 ready, Okada Riders should hear about it at once. So how do we send a webhook they'd trust — signed, timestamped, and retried until they ack? The receiver is another company's server; it will sometimes be down, slow, or gone. At-least-once delivery with an event id they can dedupe on is the whole contract.

This is part 3 of 3. We enqueue on `order.ready`, build the sender loop, claim work so two copies can't double-send, and test it with a fake partner. Background Jobs 1 will move this delivery into the general job queue; here it gets its own loop so the mechanics are visible first.

## Where we stopped
<!-- bite: 620c283d-cf69-4e62-891c-c1673915d04e -->

Payments and Webhooks 2 ended with orders paid but riders uninformed: Mama still phones Okada Riders when food is ready. They've given us a URL, `https://okada-riders.example/hooks/mama-put`, and we've agreed on a shared secret.

## Step 1: sending our own webhooks
<!-- bite: fc716199-5d00-49bc-bb2a-839b9549656b -->

Sending a webhook is more than one `httpx` call. Everything we needed from Paystack, Okada Riders needs from us:

1. **A signature**, so they know it's really from us.
2. **A timestamp in the signature**, so nobody can record one of our webhooks and replay it next week.
3. **An event id**, so they can ignore duplicates.
4. **Retries**, because their server will sometimes be down, and they're relying on at-least-once delivery.

### Writing it down first

When the order becomes ready, we don't call Okada Riders right there. We write the webhook into `webhook_deliveries` and move on. A separate sender picks it up.

`app/webhooks/deliveries.py`:

```python
import asyncpg


class PgDeliveries:
    def __init__(self, pool: asyncpg.Pool):
        self._pool = pool

    async def enqueue(self, url: str, event_type: str, payload: dict) -> None:
        async with self._pool.acquire() as conn:
            await conn.execute(
                "INSERT INTO webhook_deliveries (url, event_type, payload) VALUES ($1, $2, $3::jsonb)",
                url, event_type, json.dumps(payload),
            )
```

(and in the orders service, after a successful change to `ready`):

```python
await self._deliveries.enqueue(
    self._delivery_webhook_url,
    "order.ready",
    {
        "orderId": order.id,
        "readyAt": datetime.now(timezone.utc).isoformat(),
        "quantity": order.quantity,
        "dishId": order.dish_id,
    },
)
```

Why write it down instead of sending at once? Three reasons. The cook's tap on "ready" doesn't wait for Okada Riders' server. If their server is down, the webhook isn't lost; it's sitting in a table. And a restart of our app loses nothing, because the queue is in Postgres, not in memory.

Notice what's **not** in the payload: Ada's name, email or phone. The rider needs to know an order is ready at Mama's; they don't need her details until a delivery is booked, and then through Okada Riders' own system. Send another company only what it needs. Everything you send, you can't take back.

(One honest gap: the status change and the `enqueue` are two separate queries. If the app crashed exactly between them, the order would be ready and the webhook never written. Putting both in one transaction fixes it, and doing that properly, for events between services, is the **outbox** in [[backend/frameworks/fastapi/07-more-than-one-service/062-splitting-out-a-microservice-2|Splitting Out a Microservice 2]].)

### Claiming work safely

`claim_due` is where two copies of our app could trip over each other. Run two servers (we will, in Scaling Out 1), and both sender loops wake up every 5 seconds. Without care, both pick the same webhook and send it twice.

```python
async def claim_due(self, limit: int) -> list[Delivery]:
    async with self._pool.acquire() as conn:
        rows = await conn.fetch(
            """UPDATE webhook_deliveries
                  SET attempts = attempts + 1,
                      next_attempt_at = now() + interval '1 minute'
                WHERE id IN (
                  SELECT id FROM webhook_deliveries
                   WHERE delivered_at IS NULL AND next_attempt_at <= now()
                   ORDER BY next_attempt_at
                   LIMIT $1
                   FOR UPDATE SKIP LOCKED
                )
                RETURNING *""",
            limit,
        )
        return [to_delivery(row) for row in rows]
```

Two things make this safe:

1. **`FOR UPDATE SKIP LOCKED`** locks the rows this sender picks, and tells any other sender looking at the same moment to *skip* locked rows instead of waiting for them. So two senders take different webhooks.
2. **Pushing `next_attempt_at` a minute forward** is a lease: "this is mine for a minute". If our server dies mid-send, the row isn't stuck forever. A minute later it's due again and someone else picks it up.

`mark_delivered` sets `delivered_at = now()`. `mark_failed` saves `last_error` and sets `next_attempt_at` from the backoff, or, when giving up, sets it to a far future date (`'infinity'` in Postgres) so it's never picked again but stays in the table for a person to see.

### The sender loop

`app/webhooks/sender.py`. The `httpx.AsyncClient` is injected exactly like Paystack's in Payments and Webhooks 1 — built in the lifespan with its own 5-second timeout, closed at shutdown, never global:

```python
import asyncio
import hashlib
import hmac
import json
import random
from datetime import datetime, timezone

import httpx

MAX_ATTEMPTS = 15


def backoff_seconds(attempts: int) -> float:
    base = min(30 * 2 ** (attempts - 1), 6 * 3600)     # 30 s, 1 min, 2 min, ... up to 6 h
    return base + random.uniform(0, base * 0.2)        # plus up to 20% jitter


class WebhookSender:
    def __init__(self, deliveries, secret: str, client: httpx.AsyncClient):
        self._deliveries = deliveries
        self._secret = secret
        self._client = client

    async def _send(self, delivery) -> None:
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
        response = await self._client.post(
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

    async def run_once(self) -> None:
        due = await self._deliveries.claim_due(10)
        for delivery in due:
            try:
                await self._send(delivery)
                await self._deliveries.mark_delivered(delivery.id)
            except Exception as err:
                give_up = delivery.attempts >= MAX_ATTEMPTS
                await self._deliveries.mark_failed(
                    delivery.id, str(err), None if give_up else backoff_seconds(delivery.attempts)
                )
                print(f"webhook delivery {'gave up' if give_up else 'failed, will retry'}: {delivery.id} attempts={delivery.attempts} error={err}")

    async def run_forever(self, stop: asyncio.Event) -> None:
        while not stop.is_set():
            try:
                await self.run_once()
            except Exception as err:
                print(f"webhook sender crashed: {err!r}")
            try:
                await asyncio.wait_for(stop.wait(), timeout=5)
            except TimeoutError:
                pass
```

A lot of small decisions, each one learned the hard way by someone:

1. **What gets signed is `timestamp.body`**, not just the body. The receiver checks the timestamp is recent, so a webhook recorded today is useless next week, even though its signature is real.
2. **`MamaPut-Event-Id`** is the delivery's id, the same on every retry. That's what lets Okada Riders skip duplicates.
3. **Only 2xx counts.** A redirect, a 404, a 500: all failures. `follow_redirects=False` (httpx's default, stated anyway) stops the client from quietly following a redirect somewhere we didn't agree to send.
4. **A 5-second timeout** on the sender's own client. A slow partner mustn't hold up the queue.
5. **Backoff that grows**: 30 seconds, then 1 minute, 2, 4, ... up to 6 hours between tries. If their server is down for an hour, hammering it every 5 seconds helps nobody, and may be part of why it's down.
6. **Jitter.** If 500 webhooks all failed at the same moment, without jitter they'd all retry at the same moment too, and knock the partner over again. `random.uniform` spreads them out — the standard library is all this needs.
7. **Give up eventually**, and log it, so a person can look. Fifteen attempts, with the gaps capped at 6 hours, take about a day and a half.

Start it in the lifespan, beside the pool — a background task owned by the same lifecycle as everything else, cancelled cleanly at shutdown:

```python
sender = WebhookSender(deliveries, delivery_secret, httpx.AsyncClient(timeout=httpx.Timeout(5.0)))
stop_sender = asyncio.Event()
sender_task = asyncio.create_task(sender.run_forever(stop_sender))
yield
stop_sender.set()
await sender_task
await sender._client.aclose()
await pool.close()
```

And yes: this is a small, hand-made job queue. In [[backend/frameworks/fastapi/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]] we generalise it into the app's job system, and having built one yourself, you'll know exactly what it does for you.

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

One more thing worth knowing. Here the URL comes from our own config. Some products let *customers* type in their own webhook URL. Then you must check it doesn't point inside your own network, or someone sets their URL to `http://169.254.169.254/` or `http://localhost:5432` and makes your server attack itself. That's called **SSRF** (server-side request forgery), and [[backend/frameworks/fastapi/04-who-can-do-what/031-security-2|Security 2]]'s ideas apply: treat the URL as hostile input.

## Seeing a delivery retried
<!-- bite: 99f5a147-fd39-4fba-9f29-0bf2ee40318a -->

What happens to one `order.ready` webhook, including when Okada Riders is down.

![Sending order.ready to Okada Riders: the kitchen marks order 42 ready and a webhook_deliveries row is queued; every 5 seconds the sender claims due rows with SKIP LOCKED (two senders take disjoint batches), signs timestamp.body with HMAC-SHA256 and POSTs; a 2xx marks it delivered, anything else waits 30 seconds then 1, 2, 4 up to 64 minutes plus jitter, capped at 6 hours, and gives up after 15 attempts](../../../images/fa-skip-locked.svg)

## Step 2: testing it
<!-- bite: 9af6aebc-393b-4257-bb2d-27dac0a27892 -->

Testing 1 and 2's tools cover all of this without Okada Riders running.

**The partner is a fake transport.** Build the sender on an `httpx.AsyncClient` whose transport answers from a script, and assert on the requests it captured:

```python
requests_seen = []

def handler(request: httpx.Request) -> httpx.Response:
    requests_seen.append(request)
    if len(requests_seen) == 1:
        return httpx.Response(500)          # down the first time
    return httpx.Response(200)

client = httpx.AsyncClient(transport=httpx.MockTransport(handler), timeout=5.0)
sender = WebhookSender(fake_deliveries, "test-secret", client)
await sender.run_once()                     # fails, schedules a retry
await sender.run_once()                     # (claim again after backoff in the fake store) succeeds
```

Then assert what a receiver would assert: the `MamaPut-Signature` recomputes over `f"{t}.{body}"` from the captured request, the `MamaPut-Event-Id` is identical across both attempts, and the first attempt scheduled a retry roughly 30 seconds out (plus jitter). Signing bugs — the classic being signing the parsed dict instead of the exact body string sent — fail here, in milliseconds, with no partner anywhere.

**The store is a fake too.** `sender` only needs `claim_due`/`mark_delivered`/`mark_failed`; a recording fake with those three methods proves the retry/give-up bookkeeping (attempts counted, `next_attempt_at` pushed by backoff, infinity on give-up) without Postgres. The real `SKIP LOCKED` claim gets its one integration outing in Background Jobs 2's database tests.

## The Python in this lesson
<!-- bite: 85f6f58e-58eb-4911-903a-ddaf3c72d941 -->

1. **`asyncio.create_task(sender.run_forever(stop))`**: Background loops are tasks on the app's event loop, owned by the lifespan that created them: set the stop event, await the task, then close clients. No threads, no daemon processes to lose track of.
2. **`asyncio.wait_for(stop.wait(), timeout=5)`**: Sleeps in interruptible chunks — setting the event wakes the loop immediately instead of waiting out a long `asyncio.sleep`, which is what makes shutdown prompt.
3. **`random.uniform(0, base * 0.2)`**: Jitter from the standard library: a uniform random extra up to 20% of the base wait. Identical failures no longer retry in lockstep.
4. **`httpx.MockTransport(handler)`**: A fake transport that calls your handler function instead of a network. Captured `httpx.Request` objects are assertable in full — headers, body bytes, signature.
5. **`json.dumps(..., separators=(",", ":"))`**: Compact serialisation, because the signature covers these exact bytes: the string that is signed is the string that must be sent, built once and reused for both.

## Your project so far
<!-- bite: 910a176e-8d52-446b-b819-69ba34c42355 -->

```text
mama-put/
├── .env                          ← NEW settings: DELIVERY_WEBHOOK_URL, DELIVERY_WEBHOOK_SECRET
└── app/
    ├── factory.py                ← lifespan starts the sender task, stops + closes it at shutdown
    ├── orders/
    │   └── service.py            ← updateStatus enqueues order.ready (no customer PII)
    └── webhooks/
        ├── deliveries.py         ← NEW: enqueue, claim_due (SKIP LOCKED + lease), mark_*
        └── sender.py             ← NEW: sign (timestamp.body), send, backoff+jitter, run loop
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: cd9d161c-01f0-47f4-9fe8-b107cecfe193 -->

1. **Sending from the request.** The cook's tap waits on a partner's server, and a crash loses the webhook. Write it down first (this lesson), deliver from a loop.
2. **Signing the parsed object instead of the sent bytes.** Build the body string once; sign that string; send that string.
3. **Claiming without SKIP LOCKED (or without a lease).** Two senders double-send, or one dead sender strands the row. Both halves matter.
4. **Retrying forever, hammering.** Backoff with jitter and a cap, then give up loudly after 15 attempts.
5. **Following redirects or trusting curated URLs blindly.** `follow_redirects=False`, and customer-supplied URLs are SSRF bait.

## Check your understanding
<!-- bite: 8cdcbe26-8cc1-450d-b59a-d0f6d505f425 -->

Try each one before you open the answer.

1. <!-- q: open id="12921506" -->
   Why write the webhook into `webhook_deliveries` instead of sending it when the order becomes ready?

   <details><summary>Answer</summary>

   The cook's request doesn't wait on Okada Riders, their outage doesn't lose the event (it's a row in Postgres, surviving restarts), and retries are a scheduling problem the sender loop owns — not the request's problem.

   </details>

2. <!-- q: mcq id="23eff0e0" -->
   A delivery fails its first attempt. About how long until the first retry (before jitter)?

   - [x] 30 seconds
   - [ ] 5 seconds
   - [ ] 1 minute
   - [ ] 6 hours

   <details><summary>Answer</summary>

   `backoff_seconds(1)` is `min(30 * 2**0, 6h)` = 30 s, plus up to 20% jitter. Then 60 s, 120 s, doubling to the 6-hour cap.

   </details>

3. <!-- q: mcq id="e4585b62" -->
   Okada Riders answers `302` redirecting to a different host. What does the sender do?

   - [x] Treats it as failure and retries later — only 2xx counts, and redirects are never followed
   - [ ] Follows the redirect and delivers there
   - [ ] Marks it delivered (the server responded)
   - [ ] Gives up permanently at once

   <details><summary>Answer</summary>

   `follow_redirects=False` plus the 2xx-only check: a redirect is not an ack from the agreed endpoint, so it schedules a retry like any other failure.

   </details>

4. <!-- q: open id="f3e9c8d8" -->
   Why is the timestamp inside the signed text (`timestamp.body`) instead of just a header?

   <details><summary>Answer</summary>

   If it weren't signed, an attacker could rewrite the timestamp to look fresh forever. Signing `timestamp.body` binds the freshness claim to the signature the receiver verifies — a replayed webhook fails the 5-minute window no matter what header games are played.

   </details>

5. <!-- q: gap id="c918281c" answers="event id|Event-Id" -->
   The header that stays identical across every retry so the receiver can skip duplicates is `MamaPut-Event-___`.

   <details><summary>Answer</summary>

   `MamaPut-Event-Id` — the delivery row's id, stable across attempts, which is exactly the receiver's dedupe key.

   </details>

## Practice
<!-- bite: e42103f8-355b-4fb2-bc60-fa5831ee5c2f -->

1. Point `DELIVERY_WEBHOOK_URL` at a local receiver you can watch (a one-file `python -m http.server`-style echo, or `nc`-style netcat on a spare port in a scratch terminal), mark an order ready, and watch the signed POST arrive.
2. Stop the receiver, mark another order ready, and watch the retry schedule in the table (`attempts`, `next_attempt_at`, `last_error`). Restart the receiver and watch it deliver without any new kitchen action.

**Done when** a ready order produces a signed delivery your receiver accepts (signature recomputed by hand from the captured body matches), an outage shows growing `next_attempt_at` gaps in the table, and recovery delivers with no menu-side action.

## Before moving on
<!-- bite: 0c7f1d4d-fe8a-4c71-a28e-bc5b585842e4 -->

When the kitchen marks an order ready, Okada Riders now hear about it signed, timestamped, and retried until they ack — claimed safely even with two app copies running.

But this sender loop, the receipt emails still to come, photo processing, and the hourly payment checks are all the same shape of problem: work that should happen *later*, reliably, without tying up a request. That's a job queue, and it's next.

**Next:** [[backend/frameworks/fastapi/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1: Queues and a Worker]]. What belongs in a job, a Postgres queue claimed with SKIP LOCKED, and the worker as a second program.

## Related
<!-- bite: 33b599e8-92a0-4953-9870-445431f58efd -->

- [[backend/frameworks/fastapi/05-what-real-products-need/037-payments-and-webhooks-2|Previous: Payments and Webhooks 2]]
- [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries]] — the event id, from the receiver's side

## About this lesson
<!-- bite: 1884221c-c5a6-410b-b3ba-625aa3ee31af -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3]] in FastAPI/asyncpg idiom, and not run. Adaptations pinned: the sender is an asyncio task owned by the lifespan (created/stopped/closed there, client injected — never a request-time call and never a module-global); claims use asyncpg `FOR UPDATE SKIP LOCKED` with a 60-second `next_attempt_at` lease; backoff jitter is stdlib `random.uniform`. The loop is superseded as the delivery mechanism by Background Jobs 1's worker in the next lesson. Live-check risks: UUID column handling through asyncpg (`uuid` → `str` at the boundary), `interval` arithmetic in the claim SQL, task cancellation cleanliness at shutdown, and MockTransport capture shape in the installed httpx.
- **Level:** Intermediate → Advanced. Lesson 38, part 3 of 3 on payments and webhooks, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers writing deliveries down before sending, HMAC-SHA256 signed `timestamp.body` with event ids, SKIP LOCKED claiming with leases, backoff with jitter and give-up, and receiver-side verification.
