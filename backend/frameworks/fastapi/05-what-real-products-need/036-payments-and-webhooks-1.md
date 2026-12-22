---
id: a6e15688-4dbf-4d54-93c7-ea0a76527c98
---

# Payments and Webhooks 1: Starting a Checkout

**A webhook is an HTTP request that another system sends to *your* server when something happens on its side.**

## Before you start
<!-- bite: 63685c67-29bd-436f-a50d-16adea1e2aab -->

You should have tested, idempotent orders from [[backend/frameworks/fastapi/04-who-can-do-what/035-testing-2|Testing 2]], with prices still stored as whole naira (`price_naira`) — Versioning 2's kobo practice is optional in this subject, so payments convert to kobo at the Paystack boundary instead.

After this lesson you will be able to:

1. Explain why a payment can't be finished inside one request, and why the redirect back to your site can't be trusted.
2. Wrap an outside service like Paystack in one small file, with timeouts and checked responses.
3. Start a Paystack checkout from FastAPI, with an amount in kobo and a reference you control.

## What a webhook is
<!-- bite: 663447c5-9384-4453-bf28-ddee7f4b6c54 -->

Orders are tested and safe to retry, but nobody pays for them. So how does an API take money, when the paying happens on someone else's website, in someone else's time? **Instead of you asking "has Ada paid yet?" every few seconds, the payment company calls you and says "Ada just paid".** Payments are where you meet webhooks first, because a payment finishes on someone else's website, in someone else's time, and the only reliable way to hear about it is for them to tell you.

This is part 1 of 3. Here we plan the payment, build the tables and the Paystack client, and start a checkout. Part 2 receives Paystack's webhook and marks the order paid exactly once; part 3 sends our own webhooks to a delivery partner.

## Where we stopped
<!-- bite: 129ed7df-05fb-484d-ad76-e1cc0e161490 -->

Right now, placing an order writes a row and takes the portions. Nobody pays. Ada could order twenty plates of jollof and walk away.

Mama wants it simple: you order, you pay, and only then does the kitchen cook. And when the food is ready, the okada riders from **Okada Riders** (the delivery company Mama works with) should hear about it straight away, without someone phoning them.

So this lesson has two directions:

1. **Webhooks coming in**: Paystack telling us "this payment succeeded".
2. **Webhooks going out**: us telling Okada Riders "order 42 is ready for pickup".

## Think of it like this
<!-- bite: 67ee11f2-914e-4138-ad7e-18b4757c3388 -->

Ada buys a plate, but she pays at the bank across the road, not at Mama's table. Mama can't see the bank.

Ada comes back and says "I've paid, see?" and waves a paper. Should Mama believe the paper? Anyone can write on paper.

So Mama and the bank agree on a better way. When someone pays, the bank sends its own messenger to Mama, with a note sealed with a stamp only the bank has. Mama checks the stamp, and *then* she believes it. If the messenger comes twice with the same note, she doesn't cook twice.

The messenger is the webhook. The stamp is the signature. Ada's paper is the redirect back to our website, and we never trust it by itself.

**Where the picture stops working.** A real messenger knows when he has delivered the note. A webhook doesn't always: the request can be lost, or our server can be down. So the bank keeps sending the same note until Mama says "got it", and Mama must be ready to receive the same note many times.

## Terms used in payments and webhooks
<!-- bite: f2fab0ee-5d37-4fe1-b3fa-cd1d0121eb90 -->

1. **Payment provider**: This is the company that takes the card or bank transfer and moves the money, here **Paystack**. We never touch card numbers ourselves; the customer types them on Paystack's page.
2. **Checkout**: This is Paystack's payment page. We ask Paystack to start one, and it gives us a link to send the customer to.
3. **Reference**: This is a unique name *we* give each payment attempt, like `mp-42-0c9e…`. It's how we and Paystack talk about the same payment.
4. **Verify call**: This is an API call *we* make to Paystack, asking "what really happened to payment `mp-42-…`?". It's our backup when we haven't heard a webhook.

## Step 1: why paying can't happen in one request
<!-- bite: 9c12388c-f7a3-41c6-a709-6bc08a95c185 -->

Every request so far went: request in, work, answer out, done. A payment can't work like that, because the middle part happens somewhere we can't see:

1. Ada asks us to pay for order 42.
2. We ask Paystack to start a checkout. Paystack gives us a link.
3. We send Ada the link. Her app opens Paystack's page.
4. Ada types her card details, and maybe a one-time code from her bank. This could take ten seconds or ten minutes. She might give up.
5. Paystack sends Ada's browser back to our site.
6. Separately, Paystack sends **us** a webhook: `charge.success` for `mp-42-…`.

Step 5 is tempting. Ada's browser lands on `https://mamaput.example/payment-done?reference=mp-42-…`, so why not mark the order paid right there?

Because anyone can type that URL. Ada (or someone less honest than Ada) can visit it without paying a kobo. And the opposite also happens: Ada pays, closes the tab before the redirect, and never lands on step 5 at all. The redirect is just the browser, and the browser is the customer's.

So, the rule for the whole lesson: **an order becomes paid only when Paystack itself says so**: through a signed webhook, or through a verify call we make to Paystack ourselves.

## Seeing a payment
<!-- bite: 595c1254-6ee1-4d30-8caf-5e1f19277078 -->

The whole journey of one payment, numbered. This part builds steps 1 to 3; part 2 builds the webhook.

![Paying for order 42: the app asks Mama Put API to start a payment, which records reference mp-42 as started with the amount in kobo and asks Paystack for a checkout link; Ada pays on Paystack's page for seconds to minutes; the redirect back is only a hint anyone can visit, while the signed webhook charge.success, or our own verify call, is what sets paid_at exactly once](../../../images/fa-payment-flow.svg)

## Step 2: the tables
<!-- bite: 842f96fd-83d6-46b4-b70d-e76d68f9bef1 -->

`migrations/011_payments.sql` (the next number after `010_idempotency_keys.sql`):

```sql
CREATE TABLE payments (
  id           bigint  GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  order_id     bigint  NOT NULL REFERENCES orders (id),
  reference    text    NOT NULL UNIQUE,
  amount_kobo  integer NOT NULL CHECK (amount_kobo > 0),
  status       text    NOT NULL DEFAULT 'started'
               CHECK (status IN ('started', 'succeeded', 'failed')),
  created_at   timestamptz NOT NULL DEFAULT now(),
  settled_at   timestamptz
);

CREATE INDEX payments_order_id_idx ON payments (order_id);

ALTER TABLE orders ADD COLUMN paid_at timestamptz;
```

Why a separate `payments` table, instead of a `paid` column on the order? Because one order can have **several payment attempts**. Ada starts paying, her card is declined, she tries another card. Each attempt gets its own row and its own reference. The order is paid when one of them succeeds, and `orders.paid_at` records when.

`amount_kobo` is copied onto the payment when it starts. That's the amount we *asked* for, and later we'll check Paystack collected exactly that.

`migrations/012_webhooks.sql`:

```sql
-- Webhooks we've received and finished handling.
CREATE TABLE webhook_events_received (
  provider     text NOT NULL,
  event_key    text NOT NULL,
  handled_at   timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (provider, event_key)
);

-- Webhooks we send, and how far each has got.
CREATE TABLE webhook_deliveries (
  id              uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
  url             text        NOT NULL,
  event_type      text        NOT NULL,
  payload         jsonb       NOT NULL,
  attempts        integer     NOT NULL DEFAULT 0,
  next_attempt_at timestamptz NOT NULL DEFAULT now(),
  delivered_at    timestamptz,
  last_error      text,
  created_at      timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX webhook_deliveries_due_idx
  ON webhook_deliveries (next_attempt_at)
  WHERE delivered_at IS NULL;
```

The first table is for webhooks coming in, the second for webhooks going out. We'll fill each in its own part. (The index has a `WHERE`, which makes it a **partial index**: it only holds rows that still need sending, so it stays small however many thousands have been delivered.)

Run `uv run python scripts/migrate.py`.

## Step 3: talking to Paystack — one client, built in the lifespan
<!-- bite: 2adf5a1b-a5d5-4ed4-b7f3-177249423c7d -->

Every outside service gets one small file that knows how to talk to it, and the rest of the app talks to that file through a type we own. It's the same idea as the repositories: the orders service doesn't know about SQL, and the payments service won't know about Paystack's URLs.

Rules for the client itself, made aloud because they decide its shape:

1. **The `httpx.AsyncClient` is built in the lifespan composition root and injected** — never a module-global client. One client per app process, created at startup, closed (`aclose()`) at shutdown beside the pool, and replaceable in tests (a fake transport or a fake provider entirely). Global clients hide lifetimes; injected clients have one.
2. **Timeouts are explicit**: `httpx.Timeout(10.0)` on the client, so a hanging Paystack cannot hang Ada's request with it. (A later lesson exploits exactly this knob.)
3. **Responses are validated** with Pydantic models, and failures become our own `upstream` errors — Paystack's error text never reaches customers.

First, one new kind of error. So far every error was the *client's* fault or a broken rule. Now there's a third case: Paystack is down, or slow, or answers nonsense. That's nobody's fault in the request, and the usual status is **502 Bad Gateway**: "I'm a gateway to another service, and it let me down". In `app/shared/errors.py`, the `ErrorKind` literal gains `"upstream"`, and `STATUS` gains `"upstream": 502`. (Unlike Express's `Record<ErrorKind, number>`, nothing in Python forces the table entry to exist — which is why API Docs 2's contract discipline and the policy-gap habit from Authorization 1 both exist: a missing entry is a `KeyError` at the first 502, caught by tests that exercise the path.)

`app/payments/paystack.py` (`httpx` was a dev dependency for Testing 1's ASGITransport; application code needs it at runtime, so promote it):

```bash
uv add httpx
```

```python
import httpx
from pydantic import BaseModel, ValidationError

from app.shared.errors import AppError


class PaymentProvider(Protocol):
    async def start_checkout(self, *, email: str, amount_kobo: int, reference: str, callback_url: str) -> str: ...
    async def verify(self, reference: str) -> "SeenPayment": ...
```

```python
class SeenPayment(BaseModel):
    succeeded: bool
    amount_kobo: int
    currency: str
    fees_kobo: int | None = None


class _InitializeData(BaseModel):
    authorization_url: str
    reference: str


class _InitializeResponse(BaseModel):
    status: bool
    data: _InitializeData


class _VerifyData(BaseModel):
    status: str
    amount: int
    currency: str
    fees: int | None = None


class _VerifyResponse(BaseModel):
    status: bool
    data: _VerifyData


def _upstream(code: str) -> AppError:
    return AppError("upstream", code, "We couldn't reach the payment service. Please try again.")


class PaystackClient:
    def __init__(self, client: httpx.AsyncClient):
        self._client = client

    async def aclose(self) -> None:
        await self._client.aclose()

    async def _call(self, method: str, path: str, model: type[BaseModel], **kwargs) -> BaseModel:
        try:
            response = await self._client.request(method, path, **kwargs)
        except httpx.HTTPError:
            raise _upstream("payment-provider-unreachable")
        if response.status_code >= 400:
            raise _upstream("payment-provider-error")
        try:
            return model.model_validate_json(response.text)
        except ValidationError:
            raise _upstream("payment-provider-bad-response")

    async def start_checkout(self, *, email: str, amount_kobo: int, reference: str, callback_url: str) -> str:
        body = await self._call(
            "POST", "/transaction/initialize", _InitializeResponse,
            json={"email": email, "amount": amount_kobo, "reference": reference, "callback_url": callback_url},
        )
        return body.data.authorization_url

    async def verify(self, reference: str) -> SeenPayment:
        body = await self._call("GET", f"/transaction/verify/{reference}", _VerifyResponse)
        return SeenPayment(
            succeeded=body.data.status == "success",
            amount_kobo=body.data.amount,
            currency=body.data.currency,
            fees_kobo=body.data.fees,
        )


def create_paystack_client(secret_key: str) -> PaystackClient:
    client = httpx.AsyncClient(
        base_url="https://api.paystack.co",
        timeout=httpx.Timeout(10.0),
        headers={"Authorization": f"Bearer {secret_key}", "Content-Type": "application/json"},
    )
    return PaystackClient(client)
```

And in the lifespan, beside the pool — built once, closed at shutdown, stored on state like every other lifespan resource:

```python
paystack = create_paystack_client(os.environ["PAYSTACK_SECRET_KEY"])
app.state.paystack_checkout = paystack
# ...services built with paystack as their provider...
yield
await paystack.aclose()
await pool.close()
```

Three habits in there, and they matter for every outside service, not just Paystack:

1. **A timeout on every call.** `httpx.Timeout(10.0)` gives up after 10 seconds, connect and read alike unless separated. Without it, if Paystack hangs, Ada's request hangs with it, and so does every request behind hers.
2. **Validate what comes *back*.** We validate what clients send us (Input Validation 1 and 2). An outside service's answer is input too. If Paystack ever changes its response, we get a clear `payment-provider-bad-response`, not an `AttributeError` somewhere deep in our code.
3. **Don't pass their errors to our customers.** Paystack's error messages are written for us, not for Ada, and can mention things she shouldn't see. She gets a calm "please try again"; the details go in our logs.

`amount` is in kobo. Our stored prices are whole naira (`price_naira`), so the conversion happens exactly once, here at the boundary: an order totalling ₦3,000 is `300000`. Send `3000` and Ada is asked to pay ₦30.

## Step 4: starting a checkout
<!-- bite: ef54ee1f-d27c-4fe0-99f6-eb8bcec6b8a3 -->

The customer flow is a new route: "pay for this order". It creates a payment attempt, asks Paystack for a checkout link, and gives the link back.

`app/payments/models.py`:

```python
from dataclasses import dataclass
from datetime import datetime
from typing import Literal

PaymentStatus = Literal["started", "succeeded", "failed"]


@dataclass(frozen=True)
class Payment:
    id: int
    order_id: int
    reference: str
    amount_kobo: int
    status: PaymentStatus
    settled_at: datetime | None = None
```

`app/payments/service.py`:

```python
import uuid

from app.auth.models import AuthUser
from app.payments.models import Payment
from app.payments.paystack import PaymentProvider, SeenPayment
from app.shared.errors import conflict


class PaymentsService:
    def __init__(self, payments, orders_service, users, provider, public_url):
        self._payments = payments
        self._orders = orders_service
        self._users = users
        self._provider = provider
        self._public_url = public_url

    async def start_checkout(self, actor: AuthUser, order_id: int) -> dict:
        order = await self._orders.get(actor, order_id)          # 404 if it isn't Ada's
        if order.paid_at is not None:
            raise conflict("order-already-paid", "This order is already paid.")

        user = await self._users.find_by_id(actor.id)
        if user is None:
            raise conflict("account-missing", "Your account no longer exists.")

        reference = f"mp-{order.id}-{uuid.uuid4()}"
        amount_kobo = order.total_naira * 100                     # stored naira -> kobo, at the boundary
        await self._payments.create(order.id, reference, amount_kobo)

        checkout_url = await self._provider.start_checkout(
            email=user.email,
            amount_kobo=amount_kobo,
            reference=reference,
            callback_url=f"{self._public_url}/payment-done",
        )
        return {"reference": reference, "checkout_url": checkout_url}

    # The ONE place that marks a payment as succeeded. Both the webhook and the
    # verify call end up here, and it's safe to call many times.
    async def settle(self, reference: str, seen: SeenPayment) -> str:
        payment = await self._payments.find_by_reference(reference)
        if payment is None:
            print(f"payment for an unknown reference: {reference}")
            return "unknown"
        if not seen.succeeded:
            await self._payments.mark_failed(reference)
            return "failed"
        if seen.currency != "NGN" or seen.amount_kobo != payment.amount_kobo:
            print(f"PAYMENT AMOUNT MISMATCH {reference}: expected {payment.amount_kobo}, got {seen.amount_kobo} {seen.currency}")
            return "mismatch"
        result = await self._payments.mark_succeeded(reference)
        if result == "order-was-already-paid":
            print(f"order paid twice, refund needed: {reference} order {payment.order_id}")
        return result
```

Look at what `start_checkout` reuses. `orders_service.get(actor, order_id)` already hides other customers' orders as 404 (Authorization 2), so Bayo can't start paying for Ada's order. The amount comes from **our** database, never from the request: a client that sends `{ "amount": 100 }` has nowhere to put it.

The reference is `mp-` + the order id + a random UUID. Paystack only allows letters, digits, `-`, `.` and `=` in a reference, which is why it's dashes and not underscores. The order id makes it readable in Paystack's dashboard; the random part makes every attempt unique, so Ada's second try doesn't clash with her first.

Now `settle`, the most important function in this lesson. It checks three things before believing a "success":

1. **We know this reference.** A webhook for a payment we never started gets logged and ignored.
2. **The currency and amount are exactly what we asked for.** If someone found a way to pay ₦30 for a ₦3,000 order, this is where it stops. A mismatch is logged loudly, because it should never happen and someone must look.
3. **It hasn't already been counted.** That's inside `mark_succeeded`, next.

And at the end, one awkward case. Ada opens checkout in two tabs and pays in both. Both succeed at Paystack; she's paid twice. Our database can't undo that, so we log "refund needed" for now. ([[backend/frameworks/fastapi/05-what-real-products-need/042-payments-and-webhooks-4|Payments and Webhooks 4]] turns that log line into an automatic refund.)

`app/payments/pg_repository.py`, the important method:

```python
async def mark_succeeded(self, reference: str) -> str:
    async with self._pool.acquire() as conn:
        async with conn.transaction():
            row = await conn.fetchrow(
                """UPDATE payments SET status = 'succeeded', settled_at = now()
                    WHERE reference = $1 AND status = 'started'
                   RETURNING order_id""",
                reference,
            )
            if row is None:
                return "already-settled"
            result = await conn.execute(
                "UPDATE orders SET paid_at = now() WHERE id = $1 AND paid_at IS NULL",
                row["order_id"],
            )
            return "paid" if result == "UPDATE 1" else "order-was-already-paid"
```

The same trick for the third time: a conditional `UPDATE`. `WHERE status = 'started'` means only the **first** caller changes the row. If the webhook arrives twice at the same instant, Postgres locks the row for the first, and the second finds the status already `succeeded` and updates nothing. No double counting, without any "check, then update" race. The transaction makes sure the payment and the order change together, or not at all.

The other methods (`create`, `find_by_reference`, `mark_failed` with `WHERE status = 'started'`) are plain SQL like Data with PostgreSQL 2 — write them in the practice. The `Order` model gains `paid_at: datetime | None` from the new column (`to_order` maps it in both repositories; the in-memory one sets it to `None` until its `mark_succeeded` equivalent lands in the practice), which is what `start_checkout`'s already-paid check and the kitchen rule in part 2 read.

The route, in `app/payments/routes.py`, mounted per version like every other feature (legacy + `/v1` + `/v2`):

```python
@payments_router.post("/orders/{order_id}/payments", status_code=201, response_model=Envelope[CheckoutOut])
async def start_checkout(order_id: int, user: AuthUser = Depends(require_user)):
    return {"data": await payments_service.start_checkout(user, order_id)}
```

`POST /orders`'s idempotency middleware from Idempotency 2 scopes `/orders/...` writes, so a retried "Pay" tap with the same key gets the same checkout link back instead of starting a second payment. The route is one more operation per mount: the contract pin moves 63 → **66** with the regeneration its lesson taught.

```bash
curl -X POST http://127.0.0.1:8000/v2/orders/42/payments \
  -H "Authorization: Bearer $TOKEN" \
  -H "Idempotency-Key: pay-42-first-try"
```

```json
{
  "data": {
    "reference": "mp-42-0c9e2b7e-3f4a-4d61-9a55-1d2b8e6f7a10",
    "checkout_url": "https://checkout.paystack.com/abc123xyz"
  }
}
```

Open that link in a browser and you'll see Paystack's test checkout. Paystack's docs list the test cards that succeed or fail. Pay with a successful one. Paystack now wants to tell us about it, which brings us to the webhook.

## The Python in this lesson
<!-- bite: e90eecaf-f782-4e2d-b533-3a0ea8745150 -->

1. **`httpx.AsyncClient(timeout=httpx.Timeout(10.0))`**: One timeout object governing connect/read/write/pool waits. `httpx.Timeout(10.0)` sets the same budget for each phase; passing separate values per phase is possible and rarely needed.
2. **`await self._client.request(method, path, json=...)`**: One funnel for every outbound call, which is where timeout-to-error translation and status checking live exactly once (`_call`). Call sites never touch the client directly.
3. **`model.model_validate_json(response.text)`**: Pydantic parses JSON text straight into the small response model — a `ValidationError` here means Paystack changed its answer shape, mapped to `payment-provider-bad-response`.
4. **`amount_kobo = order.total_naira * 100`**: The one conversion site between stored naira and provider kobo. Every other place in the app keeps speaking the stored unit.

## Your project so far
<!-- bite: b60fa1db-ff22-4ccb-ab5e-24f483c490be -->

```text
mama-put/
├── .env · .env.example           ← NEW settings: PAYSTACK_SECRET_KEY, PUBLIC_URL
├── migrations/
│   ├── 011_payments.sql          ← NEW: payments (one row per attempt), orders.paid_at
│   └── 012_webhooks.sql          ← NEW: webhook_events_received, webhook_deliveries
├── openapi.json                  ← regenerated: 66 operations (checkout route x 3 mounts)
└── app/
    ├── factory.py                ← lifespan builds the httpx client + PaystackClient, closes it at shutdown
    ├── payments/
    │   ├── models.py             ← NEW: Payment, PaymentStatus
    │   ├── paystack.py           ← NEW: the only file that knows Paystack URLs; timeouts, checked responses
    │   ├── service.py            ← NEW: start_checkout, settle
    │   ├── pg_repository.py      ← NEW: create, find_by_reference, mark_succeeded, mark_failed
    │   └── routes.py             ← NEW: POST /orders/{order_id}/payments per version mount
    └── shared/
        └── errors.py             ← NEW kind: upstream (502)
```

Only the new and changed files are shown. Nothing marks a payment paid yet; part 2 does.

## Common mistakes
<!-- bite: 6ad3a155-62f6-4826-a17e-feef426bff96 -->

1. **Marking the order paid on the redirect.** Anyone can visit `/payment-done?reference=...`. Only a signed webhook or your own verify call counts.
2. **Trusting the amount without checking it.** Compare the amount and the currency with what *you* asked for.
3. **Amounts in naira.** Paystack counts kobo. `3000` is ₦30.
4. **A module-global httpx client.** Lifetime, timeouts and testability all belong to the lifespan that built it. Inject it.
5. **The live secret key in `.env.example`, a test, or a commit.** It can move money. Test keys while building, the live key only in production config, never in git. (Production Config and Docker 1 covers where secrets live.)

## Check your understanding
<!-- bite: 1cdfa51d-98b9-477e-b36e-56afb85d6dae -->

Try each one before you open the answer.

1. <!-- q: open id="44a0e9da" -->
   Ada pays, then closes the tab before Paystack redirects her back. Is her order marked paid? How?

   <details><summary>Answer</summary>

   Yes. The redirect never happens, but Paystack still sends the `charge.success` webhook to our server, and that's what marks it paid. The redirect was never part of the truth.

   </details>

2. <!-- q: exact id="77cf28d7" answer="300000" accept="300,000" -->
   Ada's order is 2 plates at ₦1,500. Paystack counts in kobo (₦1 = 100 kobo). What `amount` do we send when starting the checkout?

   <details><summary>Answer</summary>

   2 × 1,500 = ₦3,000 = 300,000 kobo — our stored `total_naira` (3000) × 100, converted once at the provider boundary.

   </details>

3. <!-- q: mcq id="153fcd79" -->
   Why does each payment attempt get a reference *we* make, like `mp-42-0c9e…`, instead of using the order id?

   - [x] One order can have several payment attempts, and each needs its own name
   - [ ] Paystack refuses numbers
   - [ ] It hides the order id from Ada
   - [ ] It makes the amount harder to change

   <details><summary>Answer</summary>

   One order can have several attempts (a card declined, then a transfer). Our own unique reference names each attempt, and it's how we and Paystack talk about the same one.

   </details>

4. <!-- q: mcq id="57a65391" -->
   Paystack takes 30 seconds to answer `initialize`. What should our Paystack client do?

   - [x] Give up at its timeout and raise an upstream error, answered 502
   - [ ] Wait as long as it takes
   - [ ] Answer 201 and hope
   - [ ] Retry in a loop until it answers

   <details><summary>Answer</summary>

   A call to an outside service gets a timeout (`httpx.Timeout(10.0)` on the lifespan-built client) and a clear error, here our `upstream` kind, answered 502.

   </details>

5. <!-- q: open id="67a3e4f4" -->
   Why does only `paystack.py` know Paystack's URLs, with the rest of the app talking to a `PaymentProvider` protocol?

   <details><summary>Answer</summary>

   So switching or faking the provider touches one file. Tests hand the service a fake provider (or an httpx MockTransport), and the rest of the app never learns Paystack's details. It's the repository idea again, for an outside service — with the client itself injected from the lifespan, never global.

   </details>

## Practice
<!-- bite: 69916254-3dd9-4a85-84c5-f629d7a4e869 -->

1. Write the rest of `app/payments/pg_repository.py` for this part: `create` and `find_by_reference`, with a `to_payment` that turns a row into a `Payment`.
2. With a Paystack **test** secret key in `.env`, start a checkout for one of your orders and open the link.

**Done when** `POST /v2/orders/{order_id}/payments` returns a Paystack checkout link, the `payments` table has one `started` row with the amount in kobo, and a second attempt for the same order makes a second row with a new reference.

## Before moving on
<!-- bite: 8e5ac5c3-16fe-4c28-8af9-f6cd4d535f13 -->

A customer can now start paying: a payment row with our own reference, a checkout link from Paystack, and an amount in kobo.

But when Ada finishes paying, nothing on our side changes. The order stays unpaid.

**Next:** [[backend/frameworks/fastapi/05-what-real-products-need/037-payments-and-webhooks-2|Payments and Webhooks 2: Receiving Paystack's Webhook]]. Reading the raw body, checking the HMAC signature over exact bytes, and marking the order paid exactly once, however many times the webhook arrives.

## Related
<!-- bite: 9b5a491e-e058-4d66-8ab6-0e5251b2e161 -->

- [[backend/frameworks/fastapi/04-who-can-do-what/031-security-2|Security 2]] — why the secret key must never reach the browser
- [[backend/frameworks/fastapi/04-who-can-do-what/035-testing-2|Previous: Testing 2]]

## About this lesson
<!-- bite: db8b2f29-3718-4d91-935e-68504af9fc05 -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1]] in FastAPI/httpx idiom, and not run. Design decisions made aloud: the Paystack client is an `httpx.AsyncClient` built in the lifespan composition root and injected into `PaystackClient` (never a module-global client), with `httpx.Timeout(10.0)` explicit; response shapes are validated with Pydantic models and failures become the `upstream` error kind (502); amounts convert naira→kobo once at this boundary because this subject kept whole-naira storage (Versioning 2's kobo practice remains optional). Migrations added: `011_payments.sql`, `012_webhooks.sql`. The checkout route adds one operation per mount (contract pin 63 → 66, regenerated in-lesson). Live-check risks: httpx timeout/exception surface in the installed version, Paystack initialize response field names, and lifespan client shutdown ordering against the pool.
- **Level:** Intermediate → Advanced. Lesson 36, part 1 of 3 on payments and webhooks, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers why a payment spans several requests and why the redirect can't be trusted, payment attempts with our own references, an httpx Paystack client with timeouts and checked responses built in the lifespan, and starting a checkout.
