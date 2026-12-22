---
id: 94883cb0-7097-42e3-9b88-03d9265e006a
---

# Payments and Webhooks 2: Receiving Paystack's Webhook

**Receiving a webhook means exposing one route that another system calls when something happens on its side, verifying that the call really is from them, doing the work exactly once, and answering 200 fast enough that they stop retrying.**

## Before you start
<!-- bite: 89620b10-c165-4e17-88b9-8508d1e3a0a9 -->

You should have the payments table, the Paystack client and `settle` from [[backend/frameworks/fastapi/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1: Starting a Checkout]], with `orders.paid_at` in the model.

After this lesson you will be able to:

1. Read a webhook's raw body and verify its HMAC signature over the exact bytes, before parsing anything.
2. Settle a payment exactly once, however many times the webhook (or verify call) arrives.
3. Test webhooks on your own laptop, by tunnel or by signing one yourself.
4. Refuse to cook unpaid orders, in the service where no screen can skip it.

## What receiving a webhook means
<!-- bite: dafce1d2-8dc1-48ce-bb5c-6ceb02a41823 -->

When the payment succeeds, Paystack sends a POST to the webhook URL you set in its dashboard (Settings → API Keys & Webhooks). So how do we know it's really Paystack, and mark the order paid exactly once when the same webhook arrives twice? Payments are the first place you meet this, because the money moved somewhere you cannot see.

This is part 2 of 3. We receive Paystack's `charge.success`, check it, settle once, and add the verify-call backup. Part 3 sends our own webhooks out.

## Where we stopped
<!-- bite: ef385345-b00b-469e-89ac-aa00f98027bf -->

Part 1 left a customer at Paystack's page with a live checkout link. When she pays, nothing on our side changes — the order stays unpaid forever, unless Paystack tells us.

## Terms used in this lesson
<!-- bite: da909076-cb8c-4214-814a-4e7996139d46 -->

1. **Signature**: This is also called an **HMAC**. It is a hash of the exact request body, made with a secret only Paystack and we share. If the signature matches, the request really is from Paystack, byte for byte.
2. **Raw body**: This is the request body exactly as it arrived, before any parsing. Signatures are computed over raw bytes, so re-serialising parsed JSON (different whitespace, different key order) breaks them — the raw-body problem below.
3. **Event id**: This is Paystack's name for one charge: `data.id`, unique per transaction. Paired with the event name it is our dedupe key for "have we handled this exact webhook".

## Step 1: receiving the webhook
<!-- bite: 3c106774-572a-438c-9bc9-d450fe712de5 -->

When the payment succeeds, Paystack sends a POST to the webhook URL you set in its dashboard (Settings → API Keys & Webhooks). The body looks like this, trimmed:

```json
{
  "event": "charge.success",
  "data": {
    "id": 4099260516,
    "reference": "mp-42-0c9e2b7e-3f4a-4d61-9a55-1d2b8e6f7a10",
    "amount": 300000,
    "currency": "NGN",
    "status": "success"
  }
}
```

And one header that matters: `x-paystack-signature`. Paystack computes it as the **HMAC SHA-512** of the exact body bytes, using your secret key, written as hex. We compute the same thing. If they match, only someone with our secret key could have made this request, and that's Paystack.

### The raw body problem — FastAPI's version

Here's the catch. In FastAPI, a handler that declares a Pydantic body has already parsed the JSON before your code runs — and parsing destroys the exact bytes (whitespace, key order) the signature was computed over. Re-serialising the parsed model gives different bytes, a different HMAC, and every real webhook fails.

The fix is the mechanism Idempotency 1 already taught you: **read the raw body yourself, first**, with `await request.body()`. Starlette caches those bytes, so nothing downstream is harmed — but this route declares *no* body parameter at all, so FastAPI never parses anything before the signature check. The handler takes the `Request` and does the order of operations by hand:

1. Read raw bytes (`await request.body()` — the same cached read the idempotency middleware uses).
2. Verify HMAC-SHA512 over those exact bytes.
3. Only then `json.loads` and validate with Pydantic models.

One placement note: this router lives **outside** `/v1` and `/v2`, mounted once in the lifespan at `/webhooks/paystack`. Our API versions describe *our* shapes; this route receives Paystack's shape, which we don't control. It also sits under the body-size limit from Security 2 (a Paystack payload is a few hundred bytes; the 20 KB wall is headroom here, not a constraint).

### Checking the signature

`app/shared/signatures.py`:

```python
import hashlib
import hmac


def hmac_hex(algorithm: str, secret: str, message: bytes) -> str:
    return hmac.new(secret.encode(), message, getattr(hashlib, algorithm)).hexdigest()


def same_hex(a: str, b: str) -> bool:
    try:
        x, y = bytes.fromhex(a), bytes.fromhex(b)
    except ValueError:
        return False
    return len(x) > 0 and len(x) == len(y) and hmac.compare_digest(x, y)
```

Why not just `a == b`? Because `==` on strings stops comparing at the first difference in CPython's implementation, so a wrong signature that starts with the right characters takes a tiny bit longer to reject than one that's wrong from the first character. With enough attempts and careful timing, an attacker can use that difference to discover the right signature one character at a time. `hmac.compare_digest` always compares every byte, so it takes the same time whatever the answer. The length check first is what `compare_digest` needs to stay safe, and `bytes.fromhex` on garbage like `"not hex!"` raises `ValueError`, caught above.

### The webhook route

`app/payments/paystack_webhook.py`:

```python
import hashlib
import hmac
import json

from fastapi import APIRouter, Request, Response
from pydantic import BaseModel, ValidationError

from app.shared.errors import AppError
from app.shared.signatures import same_hex


class _Charge(BaseModel):
    id: int
    reference: str
    amount: int
    currency: str
    status: str


class _Envelope(BaseModel):
    event: str
    data: dict


def create_paystack_webhook_router(secret_key: str, payments_service, received_events):
    router = APIRouter(prefix="/webhooks/paystack", tags=["webhooks"])

    @router.post("")
    async def paystack_webhook(request: Request):
        # 1. Is it really from Paystack? (raw bytes, before any parsing)
        raw = await request.body()
        signature = request.headers.get("x-paystack-signature", "")
        expected = hmac.new(secret_key.encode(), raw, hashlib.sha512).hexdigest()
        if not same_hex(expected, signature):
            raise AppError("unauthenticated", "bad-webhook-signature", "The webhook signature is not valid.")

        # 2. Only now, parse it.
        try:
            envelope = _Envelope.model_validate(json.loads(raw))
        except (ValueError, ValidationError):
            raise AppError("rule_broken", "bad-webhook-body", "Unexpected webhook body.")
        event, data = envelope.event, envelope.data

        # 3. Events we don't handle: say "thanks", or Paystack keeps resending them.
        if event != "charge.success":
            return Response(status_code=200)

        charge = _Charge.model_validate(data)
        event_key = f"{event}:{charge.id}"

        # 4. Seen it already? Then we're done.
        if await received_events.has("paystack", event_key):
            return Response(status_code=200)

        # 5. Do the work (safe to repeat), THEN record it.
        from app.payments.paystack import SeenPayment

        await payments_service.settle(
            charge.reference,
            SeenPayment(
                succeeded=charge.status == "success",
                amount_kobo=charge.amount,
                currency=charge.currency,
            ),
        )
        await received_events.record("paystack", event_key)
        return Response(status_code=200)

    return router
```

Read it top to bottom; the order is the security.

1. **Signature first, before anything else.** Before parsing, before looking up anything. An unsigned request gets a 401 and costs us one hash.
2. **Parse only after.** We never run `json.loads` on bytes from a stranger and trust the result. (A bad body that *is* signed by Paystack would be very strange; we answer a 422 problem and it shows in our logs.)
3. **Answer 200 to events we don't care about.** Paystack sends other events too: transfers, refunds, subscriptions. If we answered 404, Paystack would think delivery failed and retry for days.
4. **Skip what we've handled.** Paystack's events don't carry their own event id, so we make a key from the event name and the charge's id, which is unique per transaction.
5. **Work first, record second.** This order is deliberate. If we recorded "handled" first and then crashed before `settle`, Paystack's retry would be skipped as "seen", and Ada's payment would be lost forever. Working first means the worst case is doing the work twice, and `settle` is built to be safe twice (the conditional `UPDATE` from part 1).

Which shows something important: the received-events table is a shortcut, not the real protection. The real protection is that `settle` is idempotent by itself. The table just saves us repeating work. Whenever you handle a webhook, ask "what if this exact one arrives twice, at the same time?", and make sure the answer is "nothing bad".

`app/payments/received_events.py` is two small queries:

```python
import asyncpg


class PgReceivedEvents:
    def __init__(self, pool: asyncpg.Pool):
        self._pool = pool

    async def has(self, provider: str, event_key: str) -> bool:
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT 1 FROM webhook_events_received WHERE provider = $1 AND event_key = $2",
                provider, event_key,
            )
            return row is not None

    async def record(self, provider: str, event_key: str) -> None:
        async with self._pool.acquire() as conn:
            await conn.execute(
                """INSERT INTO webhook_events_received (provider, event_key) VALUES ($1, $2)
                   ON CONFLICT DO NOTHING""",
                provider, event_key,
            )
```

### Answer fast

Paystack waits only a short time for our 200. If we're slow, it counts as failed and sends it again. Our handler does two quick queries, so we're fine. But if handling a payment ever means sending an email, a receipt PDF, and a notification, don't do it here. Record the payment, answer 200, and do the slow work afterwards, as a background job. That's [[backend/frameworks/fastapi/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]], two lessons on.

## Seeing the webhook checked
<!-- bite: d028e6ec-1968-4472-a14e-769c17aa7607 -->

Every check the handler makes, in order — first the exact-bytes signature, then the settle-once arbitration.

![Receiving a Paystack webhook: read the raw bytes with await request.body(), check the HMAC-SHA512 signature against x-paystack-signature with compare_digest or answer 401, skip an event already recorded with a 200, otherwise settle the payment with amount and currency checked and a conditional UPDATE where status is started, record the event after the work, and answer 200](../../../images/fa-hmac-bytes.svg)

![Settling exactly once: the first conditional UPDATE where status is started changes the payment and sets paid_at; a duplicate webhook or a racing verify call finds status already succeeded, updates nothing, and is acked without doing the work twice](../../../images/fa-settle-once.svg)

## Step 2: testing webhooks on your own laptop
<!-- bite: a30be497-4d38-4537-a91c-c1665830dffb -->

Paystack's servers can't reach `http://127.0.0.1:8000`. That's your laptop, not the internet.

During development, use a **tunnel**: a small program that gives you a public HTTPS address and forwards everything it receives to your laptop. [[devops/02-networking-and-web/03-local-https-tunnels|Local HTTPS Tunnels]] shows how. Start one pointing at port 8000, copy its address, and in Paystack's dashboard (test mode) set the webhook URL to `https://<your-tunnel-address>/webhooks/paystack`. Pay with a test card, and watch the request arrive in your logs.

You can also send yourself a correctly signed webhook, which is handy for checking the signature code without any tunnel:

```bash
BODY='{"event":"charge.success","data":{"id":1,"reference":"mp-42-...","amount":300000,"currency":"NGN","status":"success"}}'
SIG=$(printf '%s' "$BODY" | openssl dgst -sha512 -hmac "$PAYSTACK_SECRET_KEY" | sed 's/^.* //')

curl -X POST http://127.0.0.1:8000/webhooks/paystack \
  -H "Content-Type: application/json" \
  -H "x-paystack-signature: $SIG" \
  --data "$BODY"
```

Use a real reference from part 1 instead of `mp-42-...`. Then try it with one character of `$BODY` changed after signing: you should get the 401.

## Step 3: the backup, verifying ourselves
<!-- bite: b637bbe0-dd4c-4da4-9daf-bbf0a2e14cea -->

Webhooks are reliable, not perfect. Our server might be down for the 72 hours Paystack keeps retrying (it happens, though rarely). Or a setting in the dashboard might be wrong. So we add a second path to the truth: asking Paystack directly.

When Ada lands back on our site, her app calls (on any of the three mounts, like every other feature route):

```python
@payments_router.get("/payments/{reference}", response_model=Envelope[PaymentCheckOut])
async def check_payment(reference: str, user: AuthUser = Depends(require_user)):
    return {"data": await payments_service.check(user, reference)}
```

and in the service:

```python
async def check(self, actor: AuthUser, reference: str):
    payment = await self._payments.find_by_reference(reference)
    if payment is None:
        raise not_found("Payment", reference)
    await self._orders.get(actor, payment.order_id)          # 404 unless it's actor's order

    if payment.status == "started":
        await self.settle(reference, await self._provider.verify(reference))
    latest = await self._payments.find_by_reference(reference)
    return {"reference": latest.reference, "status": latest.status}
```

The browser's visit is only a *nudge* to go and ask Paystack. The answer comes from `provider.verify`, using our secret key, from our server, and it goes through the same `settle` as the webhook. So whether the webhook or the verify call gets there first, the order is paid once, with the same checks.

For payments still `started` after an hour, a scheduled job can run the same verify for each. That's the safety net under the safety net, and it's one of the jobs in [[backend/frameworks/fastapi/05-what-real-products-need/040-background-jobs-2|Background Jobs and Queues 2]].

This step adds the verify route (×3 mounts) and the webhook route itself (×1): regenerate `openapi.json` and update the contract pin, 66 → **70**.

## Step 4: only paid orders get cooked
<!-- bite: af5e86dc-7621-4e9b-8824-1ed82f61f8ff -->

Now Mama's rule: the kitchen doesn't cook unpaid orders. In the orders service's `update_status`, before the change:

```python
if status == "ready" and order.paid_at is None:
    raise rule_broken("order-not-paid", "This order hasn't been paid for yet.")
```

(`Order.paid_at` arrived with part 1's migration and model change.) The kitchen screen in [[backend/frameworks/fastapi/05-what-real-products-need/048-real-time-1|Real-time Updates 1]] will show only paid orders, but the rule lives here, in the service, where no screen can skip it.

## The Python in this lesson
<!-- bite: bb4d1d84-e41e-40b1-ab5e-064f6ba63631 -->

1. **`await request.body()`**: Reads and caches the raw bytes. No body parameter is declared on this handler at all — deliberately: declaring one would make FastAPI parse before we verify, which is the whole trap.
2. **`hmac.new(key, msg, hashlib.sha512).hexdigest()`**: HMAC with SHA-512 over the exact bytes. `hmac.compare_digest` (in `same_hex`) does the timing-safe comparison on the decoded bytes.
3. **`json.loads(raw)` after verification**: Parsing happens only once the bytes are known authentic. `json.loads` also raises `ValueError` on garbage, which the except maps to our problem instead of a 500.
4. **`Response(status_code=200)`**: A bare ack with no body. Paystack retries on anything but 2xx, so the ack *is* the contract: fast, empty, unambiguous.
5. **`async with pool.acquire()` per query in received-events**: The shortcut table is queried on the pool directly — its `record` uses `ON CONFLICT DO NOTHING`, so recording the same event twice from two webhook copies is harmless by construction.

## Your project so far
<!-- bite: b65dacf4-2c3c-40a8-a30d-95609ae52177 -->

```text
mama-put/
├── openapi.json                  ← regenerated: 70 operations (verify route x3, webhook x1)
└── app/
    ├── factory.py                ← lifespan mounts the webhook router once, unversioned
    ├── payments/
    │   ├── paystack_webhook.py   ← NEW: raw-body HMAC check, parse-after-verify, settle, record
    │   ├── received_events.py    ← NEW: has/record over webhook_events_received
    │   ├── service.py            ← gains check(): the verify-call backup through settle
    │   └── routes.py             ← GET /payments/{reference} behind require_user
    └── shared/
        └── signatures.py         ← NEW: hmac_hex, same_hex (compare_digest)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: fc642e6f-33a8-4605-927d-83fe0f61f64e -->

1. **Verifying the signature over re-serialised JSON.** Whitespace and key order change the bytes and break every real webhook. Verify over `await request.body()` exactly as received.
2. **Parsing before verifying.** Unsigned bytes from a stranger get one hash computation and a 401 — nothing more.
3. **Recording "handled" before doing the work.** A crash then loses the payment forever when the retry is skipped as "seen". Work first, record second; settle makes the repeat safe.
4. **Answering 404 to events you don't handle.** Paystack retries for days. Unknown events get a fast 200.
5. **Trusting the redirect (again).** The verify route exists precisely so the browser's visit is only a nudge toward asking Paystack ourselves.

## Check your understanding
<!-- bite: 24fcd51e-8055-42de-84c5-a2b8cda583c8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ff45b7ed" -->
   Someone sends a webhook-shaped body with header `x-paystack-signature` computed over a *re-serialised* version of the same JSON (their copy has no spaces after colons; the bytes that arrived do). What happens?

   - [x] 401 bad-webhook-signature: the HMAC over the exact raw bytes doesn't match a signature made over different bytes
   - [ ] 200: the JSON is the same, so the signature must be
   - [ ] 200: signature checks are optional for small bodies
   - [ ] 422 validation_failed from the door

   <details><summary>Answer</summary>

   Signatures are over exact bytes. Re-serialised JSON is different bytes, so its HMAC differs — which is why the handler reads `await request.body()` and never declares a parsed body parameter.

   </details>

2. <!-- q: mcq id="5148a4ee" -->
   The same `charge.success` webhook arrives twice, a minute apart. What happens on the second arrival?

   - [x] 200 immediately: the event key `charge.success:<charge id>` is already recorded (and even without the table, `settle`'s conditional UPDATE would no-op)
   - [ ] The order is marked paid a second time
   - [ ] 409 Conflict
   - [ ] 401, because the signature is stale

   <details><summary>Answer</summary>

   The received-events check short-circuits it. And beneath that shortcut, `mark_succeeded`'s `WHERE status = 'started'` guarantees exactly-once even if the shortcut table were lost.

   </details>

3. <!-- q: open id="374da7b2" -->
   Why compare signatures with `hmac.compare_digest` instead of `==`?

   <details><summary>Answer</summary>

   `==` can stop at the first differing character, leaking how much of a guessed signature is right through timing. `compare_digest` compares every byte in constant time (for equal lengths), so rejection timing carries no prefix information.

   </details>

4. <!-- q: mcq id="d32f386e" -->
   The handler records `handled` first, then crashes before `settle` runs. Paystack retries the webhook. What happens, and how does the lesson's order fix it?

   - [x] With record-first, the retry is skipped as seen and the payment is lost; work-first (settle, then record) makes the retry redo safe work instead
   - [ ] Nothing; Paystack stops retrying after one failure
   - [ ] The order is paid twice
   - [ ] The 401 signature check catches it

   <details><summary>Answer</summary>

   Record-first turns a crash into permanent loss. Work-first turns the same crash into a repeated `settle`, which the conditional UPDATE makes harmless — at-least-once delivery plus an idempotent handler.

   </details>

5. <!-- q: mcq id="ef03100c" -->
   Paystack sends an event this app doesn't handle, correctly signed. What should the route answer?

   - [x] 200, quickly, having done nothing
   - [ ] 404, so Paystack stops sending it
   - [ ] 422 validation_failed
   - [ ] 401, because the event is unknown

   <details><summary>Answer</summary>

   A non-2xx answer makes Paystack retry the event for days. Acking unknown events with 200 is what "thanks, noted" means in webhook protocol.

   </details>

## Practice
<!-- bite: 80395b17-7d98-4858-8dbe-aaa2652d4a3f -->

1. With a Paystack test key in `.env`, pay for a real order through the tunnelled webhook URL and watch `payments.status` flip to `succeeded` and `orders.paid_at` set — without ever visiting the redirect.
2. Send yourself the signed curl from Step 2 twice, and once with one body character changed after signing.

**Done when** the tunnelled payment settles the order exactly once, the self-signed curl settles a second test payment, the tampered body gets 401 `bad-webhook-signature`, and marking an unpaid order ready answers 422 `order-not-paid`.

## Before moving on
<!-- bite: cf195762-c503-470b-ac36-1f566ced6279 -->

A customer can now pay and be believed: signature checked over exact bytes, amount and currency compared against what we asked, the order marked paid exactly once however many times the webhook or verify call arrives, and the kitchen refuses unpaid orders.

Now the other direction: when the kitchen marks an order ready, Okada Riders should hear about it at once — signed, timestamped, and retried until they ack.

**Next:** [[backend/frameworks/fastapi/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3: Sending Our Own Webhooks]]. Signed deliveries to Okada Riders with backoff and jitter, claimed safely by rival senders.

## Related
<!-- bite: 7dbbf646-1352-4fe2-a8f0-7c71233941cd -->

- [[backend/frameworks/fastapi/05-what-real-products-need/036-payments-and-webhooks-1|Previous: Payments and Webhooks 1]]
- [[backend/08-cross-cutting/04-error-handling/index|Error Handling]] — the 401 here is an `AppError`, answered by the same handler system

## About this lesson
<!-- bite: cc264602-b0d4-4b02-b729-6e580d7cb730 -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/037-payments-and-webhooks-2|Payments and Webhooks 2]] in FastAPI/Starlette idiom, and not run. The raw-body mechanism is Idempotency 1's, reused deliberately: the handler declares no body parameter, reads `await request.body()` (cached bytes), verifies HMAC-SHA512 with `hmac.compare_digest` over the exact bytes, and only then parses. Signature failure answers our 401 problem shape above routing's exception handlers (the handler raises `AppError`); a signed-but-malformed body answers the 422 door dialect, not Express's 400. The webhook router mounts once, unversioned, in the lifespan; contract pin moves 66 → 70 in-lesson (verify route ×3 mounts + webhook ×1). Live-check risks: `compare_digest` on str vs bytes inputs, `_Envelope`/`_Charge` validation of real Paystack payloads (extra fields ignored by default), and `Response(status_code=200)` behaviour through the middleware stack.
- **Level:** Intermediate → Advanced. Lesson 37, part 2 of 3 on payments and webhooks, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers receiving a signed webhook over exact raw bytes, settle-once with conditional updates, duplicate deliveries, the verify-call backup, and refusing to cook unpaid orders.
