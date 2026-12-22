---
id: bd0c6f40-4909-41e4-a715-a4fd749cea1f
---

# Payments and Webhooks 1: Starting a Checkout

**A webhook is an HTTP request that another system sends to *your* server when something happens on its side.**

## Before you start
<!-- bite: f6615ea0-beae-450a-ac11-287c05bcb065 -->

You should have tested, idempotent orders from [[backend/frameworks/flask/04-who-can-do-what/035-testing-2|Testing 2]], with prices still stored as whole naira (`price_naira`) — Versioning 2's kobo practice is optional in this subject, so payments convert to kobo at the Paystack boundary instead.

After this lesson you will be able to:

1. Explain why a payment can't be finished inside one request, and why the redirect back to your site can't be trusted.
2. Wrap an outside service like Paystack in one small file: a sync `httpx` client built in the composition root and injected, never module-global, with timeouts and checked responses.
3. Start a Paystack checkout from Flask, with an amount in kobo and a reference you control — and a retried tap that returns the same checkout instead of a second payment.

## What a webhook is
<!-- bite: 37ff3ae3-8d1b-4f59-8947-d948bc52366c -->

Orders are tested and safe to retry, but nobody pays for them. So how does an API take money, when the paying happens on someone else's website, in someone else's time? **Instead of you asking "has Ada paid yet?" every few seconds, the payment company calls you and says "Ada just paid".** Payments are where you meet webhooks first, because a payment finishes on someone else's website, in someone else's time, and the only reliable way to hear about it is for them to tell you.

This is part 1 of 3. Here we plan the payment, build the tables and the Paystack client, and start a checkout. Part 2 receives Paystack's webhook and marks the order paid exactly once; part 3 sends our own webhooks to a delivery partner.

## Where we stopped
<!-- bite: 336ff48a-3692-4506-98c7-66a8df55d8cb -->

Right now, placing an order writes a row and takes the portions. Nobody pays. Ada could order twenty plates of jollof and walk away.

Mama wants it simple: you order, you pay, and only then does the kitchen cook. And when the food is ready, the okada riders from **Okada Riders** (the delivery company Mama works with) should hear about it straight away, without someone phoning them.

So this lesson has two directions:

1. **Webhooks coming in**: Paystack telling us "this payment succeeded".
2. **Webhooks going out**: us telling Okada Riders "order 42 is ready for pickup".

## Think of it like this
<!-- bite: def5243c-9c48-4768-afa9-9c73849dcb7d -->

Ada buys a plate, but she pays at the bank across the road, not at Mama's table. Mama can't see the bank.

Ada comes back and says "I've paid, see?" and waves a paper. Should Mama believe the paper? Anyone can write on paper.

So Mama and the bank agree on a better way. When someone pays, the bank sends its own messenger to Mama, with a note sealed with a stamp only the bank has. Mama checks the stamp, and *then* she believes it. If the messenger comes twice with the same note, she doesn't cook twice.

The messenger is the webhook. The stamp is the signature. Ada's paper is the redirect back to our website, and we never trust it by itself.

**Where the picture stops working.** A real messenger knows when he has delivered the note. A webhook doesn't always: the request can be lost, or our server can be down. So the bank keeps sending the same note until Mama says "got it", and Mama must be ready to receive the same note many times.

## Terms used in payments and webhooks
<!-- bite: 4a41ebf6-4bb6-4436-9108-3b14552f1e87 -->

1. **Payment provider**: This is the company that takes the card or bank transfer and moves the money, here **Paystack**. We never touch card numbers ourselves; the customer types them on Paystack's page.
2. **Checkout**: This is Paystack's payment page. We ask Paystack to start one, and it gives us a link to send the customer to.
3. **Reference**: This is a unique name *we* give each payment attempt, like `mp-42-0c9e…`. It's how we and Paystack talk about the same payment.
4. **Verify call**: This is an API call *we* make to Paystack, asking "what really happened to payment `mp-42-…`?". It's our backup when we haven't heard a webhook.

## Step 1: why paying can't happen in one request
<!-- bite: dc581df0-c5fb-47db-aeed-7d903d74ac7b -->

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
<!-- bite: 509b25ed-8157-410f-8ec4-a65ce2c6dd6e -->

The whole journey of one payment, numbered. This part builds steps 1 to 3; part 2 builds the webhook.

![Paying for order 42: the app records a payments row as started with our reference and the amount in kobo, asks Paystack (sync httpx client, 10 second timeout) for a checkout link and answers 201 with it; Ada pays on Paystack page seconds to minutes later; the redirect back is dashed because anyone can type that URL, while the signed charge.success webhook, or our own verify call, is what sets paid_at exactly once](../../../images/fl-payment-flow.svg)

## Step 2: the tables
<!-- bite: 87b9d7af-08a9-46a0-816a-be303a9cb68a -->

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

`migrations/012_webhooks.sql` prepares both webhook directions; part 2 fills the first table, part 3 the second, so we write them now and use them when we get there:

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

(The index has a `WHERE`, which makes it a **partial index**: it only holds rows that still need sending, so it stays small however many thousands have been delivered.)

The orders repositories gain `paid_at` in their select lists (`SELECT_ORDER` and `RETURNING_ORDER` in `app/orders/pg_repository.py`, and `"paid_at": None` in the in-memory order dict), because part 2's kitchen rule and this lesson's already-paid check read it. Run `uv run python scripts/migrate.py`.

## Step 3: talking to Paystack — one sync client, built in the composition root
<!-- bite: 7e618ac2-84f3-4d61-8630-fd5ecc9b07a2 -->

Every outside service gets one small file that knows how to talk to it, and the rest of the app talks to that file through a type we own. It's the same idea as the repositories: the orders service doesn't know about SQL, and the payments service won't know about Paystack's URLs.

Rules for the client itself, made aloud because they decide its shape:

1. **The sync `httpx.Client` is built in `create_app`'s composition root and injected** — never a module-global client. One client per app process, created at startup, and replaceable in tests (a fake transport or a fake provider entirely). Why sync `httpx` and not `requests`? This subject's whole stack is sync psycopg behind services, and a later lesson proxies a gateway the same way, so one sync HTTP client story with explicit timeouts beats two client libraries with two timeout idioms. The `requests` library would work; it would just be a second vocabulary to learn for the same calls.
2. **Timeouts are explicit**: `httpx.Timeout(10.0)` on the client, so a hanging Paystack cannot hang Ada's request with it.
3. **Responses are validated** with Pydantic models, and failures become our own `upstream` errors — Paystack's error text never reaches customers.
4. **Closing happens at process teardown, registered with the composition root (`atexit`), like the pool's close.** Flask has no lifespan shutdown hook, and the hook people reach for — `@app.teardown_appcontext` — runs after *every* request context pops, not once at process end. Closing a shared client there would break the second request: a closed `httpx.Client` answers `RuntimeError` forever after. So the client is process-owned, closed when the process goes, exactly the way `create_pool` already registers its pool close. If a client were built per request, `teardown_appcontext` would be its home; ours is not.

First, one new kind of error. So far every error was the *client's* fault or a broken rule. Now there's a third case: Paystack is down, or slow, or answers nonsense. That's nobody's fault in the request, and the usual status is **502 Bad Gateway**: "I'm a gateway to another service, and it let me down". In `app/shared/errors.py`, the `ErrorKind` literal gains `"upstream"`, and `STATUS` gains `"upstream": 502`. (Unlike Express's `Record<ErrorKind, number>`, nothing in Python forces the table entry to exist — which is why the contract discipline and the policy-gap habit both exist: a missing entry is a `KeyError` at the first 502, caught by tests that exercise the path.)

`app/payments/paystack.py` (`uv add httpx` — application code needs it at runtime, not just in tests):

```python
from dataclasses import dataclass
from typing import Protocol

import httpx
from pydantic import BaseModel, ValidationError

from app.shared.errors import AppError


@dataclass(frozen=True)
class SeenPayment:
    succeeded: bool
    amount_kobo: int
    currency: str
    fees_kobo: int | None = None


class PaymentProvider(Protocol):
    def start_checkout(self, *, email: str, amount_kobo: int, reference: str, callback_url: str) -> str: ...
    def verify(self, reference: str) -> SeenPayment: ...
```

```python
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
    def __init__(self, client: httpx.Client):
        self._client = client

    def close(self) -> None:
        self._client.close()

    def _call(self, method: str, path: str, model: type[BaseModel], **kwargs) -> BaseModel:
        try:
            response = self._client.request(method, path, **kwargs)
        except httpx.HTTPError:
            raise _upstream("payment-provider-unreachable")
        if response.status_code >= 400:
            raise _upstream("payment-provider-error")
        try:
            return model.model_validate_json(response.text)
        except ValidationError:
            raise _upstream("payment-provider-bad-response")

    def start_checkout(self, *, email: str, amount_kobo: int, reference: str, callback_url: str) -> str:
        body = self._call(
            "POST", "/transaction/initialize", _InitializeResponse,
            json={"email": email, "amount": amount_kobo, "reference": reference, "callback_url": callback_url},
        )
        return body.data.authorization_url

    def verify(self, reference: str) -> SeenPayment:
        body = self._call("GET", f"/transaction/verify/{reference}", _VerifyResponse)
        return SeenPayment(
            succeeded=body.data.status == "success",
            amount_kobo=body.data.amount,
            currency=body.data.currency,
            fees_kobo=body.data.fees,
        )


def create_paystack_client(secret_key: str) -> PaystackClient:
    client = httpx.Client(
        base_url="https://api.paystack.co",
        timeout=httpx.Timeout(10.0),
        headers={"Authorization": f"Bearer {secret_key}", "Content-Type": "application/json"},
    )
    return PaystackClient(client)
```

And in the composition root in `app/main.py`, beside the pool — built once, injected into the payments service, closed at process exit:

```python
    provider = create_paystack_client(os.environ["PAYSTACK_SECRET_KEY"])
    payments_service = PaymentsService(
        PgPaymentsRepository(pool, jobs_store), orders_service, users_repository,
        provider, os.environ.get("PUBLIC_URL", "http://127.0.0.1:5000"),
        jobs=jobs, refunds=refunds_repository,
    )
    if provider is not None and hasattr(provider, "close"):
        atexit.register(provider.close)
```

(Parts of that wiring — `jobs_store`, `jobs`, `refunds_repository` — arrive in later lessons of this batch; the provider line is this lesson's addition, and the service constructor grows arguments as they land. The full final wiring is in Payments and Webhooks 4's project tree.)

Three habits in there, and they matter for every outside service, not just Paystack:

1. **A timeout on every call.** `httpx.Timeout(10.0)` gives up after 10 seconds, connect and read alike unless separated. Without it, if Paystack hangs, Ada's request hangs with it, and so does every request behind hers.
2. **Validate what comes *back*.** We validate what clients send us (Input Validation 1 and 2). An outside service's answer is input too. If Paystack ever changes its response, we get a clear `payment-provider-bad-response`, not an `AttributeError` somewhere deep in our code.
3. **Don't pass their errors to our customers.** Paystack's error messages are written for us, not for Ada, and can mention things she shouldn't see. She gets a calm "please try again"; the details go in our logs.

`amount` is in kobo. Our stored prices are whole naira (`price_naira`), so the conversion happens exactly once, here at the boundary: an order totalling ₦3,000 is `300000`. Send `3000` and Ada is asked to pay ₦30.

## Step 4: starting a checkout
<!-- bite: 88e35026-e61a-49a9-9bce-1963856421c3 -->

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

from app.payments.paystack import SeenPayment
from app.shared.errors import conflict


class PaymentsService:
    def __init__(self, payments, orders_service, users, provider, public_url):
        self._payments = payments
        self._orders = orders_service
        self._users = users
        self._provider = provider
        self._public_url = public_url

    def start_checkout(self, actor, order_id: int) -> dict:
        order = self._orders.get(actor, order_id)          # 404 if it isn't Ada's
        if order.get("paid_at") is not None:
            raise conflict("order-already-paid", "This order is already paid.")

        user = self._users.find_by_id(actor.id)
        if user is None:
            raise conflict("account-missing", "Your account no longer exists.")

        reference = f"mp-{order['id']}-{uuid.uuid4()}"
        amount_kobo = order["total_naira"] * 100           # stored naira -> kobo, at the boundary
        self._payments.create(order["id"], reference, amount_kobo)

        checkout_url = self._provider.start_checkout(
            email=user["email"],
            amount_kobo=amount_kobo,
            reference=reference,
            callback_url=f"{self._public_url}/payment-done",
        )
        return {"reference": reference, "checkout_url": checkout_url}

    # The ONE place that marks a payment as succeeded. Both the webhook and the
    # verify call end up here, and it's safe to call many times.
    def settle(self, reference: str, seen: SeenPayment) -> str:
        payment = self._payments.find_by_reference(reference)
        if payment is None:
            print(f"payment for an unknown reference: {reference}")
            return "unknown"
        if not seen.succeeded:
            self._payments.mark_failed(reference)
            return "failed"
        if seen.currency != "NGN" or seen.amount_kobo != payment.amount_kobo:
            print(f"PAYMENT AMOUNT MISMATCH {reference}: expected {payment.amount_kobo}, got {seen.amount_kobo} {seen.currency}")
            return "mismatch"
        result = self._payments.mark_succeeded(reference)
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

And at the end, one awkward case. Ada opens checkout in two tabs and pays in both. Both succeed at Paystack; she's paid twice. Our database can't undo that, so we log "refund needed" for now. ([[backend/frameworks/flask/05-what-real-products-need/042-payments-and-webhooks-4|Payments and Webhooks 4]] turns that log line into an automatic refund.)

`app/payments/pg_repository.py`, the important method — sync psycopg, in this subject's usual shape:

```python
def mark_succeeded(self, reference: str) -> str:
    with self._pool.connection() as conn:
        with conn.transaction():
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(
                    """UPDATE payments SET status = 'succeeded', settled_at = now()
                        WHERE reference = %s AND status = 'started'
                       RETURNING order_id""",
                    (reference,),
                )
                row = cur.fetchone()
            if row is None:
                return "already-settled"
            cur = conn.execute(
                "UPDATE orders SET paid_at = now() WHERE id = %s AND paid_at IS NULL",
                (row["order_id"],),
            )
            return "paid" if cur.rowcount == 1 else "order-was-already-paid"
```

The same trick for the third time: a conditional `UPDATE`. `WHERE status = 'started'` means only the **first** caller changes the row. If the webhook arrives twice at the same instant, Postgres locks the row for the first, and the second finds the status already `succeeded` and updates nothing. No double counting, without any "check, then update" race. The transaction makes sure the payment and the order change together, or not at all.

The other methods (`create`, `find_by_reference`, `mark_failed` with `WHERE status = 'started'`) are plain SQL like Data with PostgreSQL 2 — write them in the practice. The in-memory repository in `app/payments/repository.py` mirrors the same method names over a dict for the test-client walks (its `mark_succeeded` also flips the in-memory order's `paid_at` through the orders repository).

The route, in `app/payments/routes.py`, registered once (this subject's orders blueprint was never versioned, so payments follows it — a deliberate difference from the FastAPI sibling, whose every router mounts three times):

```python
@payments_bp.post("/orders/<int:order_id>/payments")
@login_required
def start_checkout(order_id):
    return ok(payments_service.start_checkout(g.current_user, order_id), status=201)
```

One Flask-specific step before it works end to end: Idempotency 2's WSGI middleware scopes `POST /orders` *exactly*. A double-tapped "Pay" must return the same checkout link, not start a second payment, so the scope widens by one pattern — in `app/shared/idempotent.py`:

```python
SCOPE_PATTERN = re.compile(r"^/orders(?:/\d+/payments)?$|^/payments/[^/]+/refunds$")
```

(The refunds alternative arrives in Payments and Webhooks 4; the checkout alternative is this lesson's. The rest of the middleware — peek-verified identity, raw-body fingerprint, release on ≥400 — is unchanged, and a checkout that 502s upstream releases its key, so the retry can try again.) The route is one more operation: the contract pin moves 39 → **40** with the regeneration its lesson taught. Note the served spec is the counter: a route without `@swag_from` does not appear in flasgger's document at all, which part 2 will use deliberately for the webhook route.

```bash
curl -X POST http://127.0.0.1:5000/orders/42/payments \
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
<!-- bite: eb37958c-37f9-4a79-9fa3-c4a9e6c3dbd0 -->

1. **`httpx.Client(timeout=httpx.Timeout(10.0))`**: One timeout object governing connect/read/write/pool waits. `httpx.Timeout(10.0)` sets the same budget for each phase; passing separate values per phase is possible and rarely needed.
2. **`self._client.request(method, path, json=...)`**: One funnel for every outbound call, which is where timeout-to-error translation and status checking live exactly once (`_call`). Call sites never touch the client directly.
3. **`model.model_validate_json(response.text)`**: Pydantic parses JSON text straight into the small response model — a `ValidationError` here means Paystack changed its answer shape, mapped to `payment-provider-bad-response`.
4. **`amount_kobo = order["total_naira"] * 100`**: The one conversion site between stored naira and provider kobo. Every other place in the app keeps speaking the stored unit.
5. **`atexit.register(provider.close)` beside the pool's**: Process-lifetime resources close at process exit in this subject. `@app.teardown_appcontext` fires per request context, so it is the wrong hook for a shared client — it would close on the first request and break every call after.

## Your project so far
<!-- bite: 85d38da4-64ef-41e2-a484-212d4fdcabb2 -->

```text
mama-put/
├── migrations/
│   ├── 011_payments.sql          ← NEW: payments; orders.paid_at
│   └── 012_webhooks.sql          ← NEW: received events; outgoing deliveries (used in parts 2-3)
├── openapi.json                  ← regenerated: 40 operations (checkout route)
└── app/
    ├── main.py                   ← provider built in the composition root, atexit close
    ├── orders/
    │   ├── pg_repository.py      ← paid_at in the select lists
    │   └── repository.py         ← in-memory orders gain paid_at
    ├── payments/
    │   ├── models.py             ← NEW: Payment dataclass
    │   ├── paystack.py           ← NEW: sync httpx client, 10 s timeout, _call funnel
    │   ├── pg_repository.py      ← NEW: create/find/mark_failed/mark_succeeded (conditional UPDATE)
    │   ├── repository.py         ← NEW: in-memory payments for tests
    │   ├── service.py            ← NEW: start_checkout, settle
    │   └── routes.py             ← NEW: POST /orders/<id>/payments behind login_required
    └── shared/
        ├── errors.py             ← "upstream" kind -> 502
        └── idempotent.py         ← scope pattern widens to checkout
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: a65f812b-3d61-4049-a254-eef4b0055571 -->

1. **Trusting the redirect.** Anyone can type `payment-done?reference=…`. The order becomes paid only through Paystack's signed webhook or our own verify call.
2. **A module-global HTTP client.** Its lifetime is invisible and tests can't swap it. Build it in the composition root, inject it, close it at process exit with `atexit`.
3. **Closing the shared client from `teardown_appcontext`.** That hook runs per request context: the first request closes the client and every later call raises `RuntimeError`. Process-owned resources close at process exit.
4. **No timeout.** A hanging Paystack hangs Ada's request and every request queued behind hers. `httpx.Timeout(10.0)`, always.
5. **Passing Paystack's error text to customers.** It was written for us. Ours is a calm problem pointing at no internal detail, 502 `payment-provider-error` and friends.
6. **Sending naira where kobo belongs.** The conversion happens once, at this boundary. Everywhere else the app speaks stored naira.

## Check your understanding
<!-- bite: 39c05d96-6ead-4caa-88e1-447183a4ef32 -->

Try each one before you open the answer.

1. <!-- q: open id="197bac29" -->
   Ada pays, then closes the tab before Paystack redirects her back. Is her order marked paid? How?

   <details><summary>Answer</summary>

   Yes. The redirect never happens, but Paystack still sends the `charge.success` webhook to our server, and that's what marks it paid. The redirect was never part of the truth.

   </details>

2. <!-- q: exact id="32f11abd" answer="300000" accept="300,000" -->
   Ada's order is 2 plates at ₦1,500. Paystack counts in kobo (₦1 = 100 kobo). What `amount` do we send when starting the checkout?

   <details><summary>Answer</summary>

   ₦3,000 = 300,000 kobo — our stored `total_naira` (3000) converted once at the provider boundary.

   </details>

3. <!-- q: mcq id="a339fa47" -->
   Why does each payment attempt get a reference *we* make, like `mp-42-0c9e…`, instead of using the order id?

   - [x] One order can have several payment attempts, and each needs its own name
   - [ ] Paystack refuses numbers
   - [ ] It hides the order id from Ada
   - [ ] It makes the amount harder to change

   <details><summary>Answer</summary>

   One order can have several attempts (a card declined, then a transfer). Our own unique reference names each attempt, and it's how we and Paystack talk about the same one.

   </details>

4. <!-- q: mcq id="643da3fc" -->
   Paystack takes 30 seconds to answer `initialize`. What should our Paystack client do?

   - [x] Give up at its timeout and raise an upstream error, answered 502
   - [ ] Wait as long as it takes
   - [ ] Answer 201 and hope
   - [ ] Retry in a loop until it answers

   <details><summary>Answer</summary>

   A call to an outside service gets a timeout (`httpx.Timeout(10.0)` on the composition-root-built client) and a clear error, here our `upstream` kind, answered 502.

   </details>

5. <!-- q: open id="021d92e0" -->
   Why does only `paystack.py` know Paystack's URLs, with the rest of the app talking to a `PaymentProvider` protocol?

   <details><summary>Answer</summary>

   So switching or faking the provider touches one file. Tests hand the service a fake provider (or an `httpx` mock transport), and the rest of the app never learns Paystack's details. It's the repository idea again, for an outside service — with the client itself injected from the composition root, never global.

   </details>

6. <!-- q: mcq id="fe2ea719" -->
   Why not close the Paystack client from `@app.teardown_appcontext`?

   - [x] That hook runs after every request context pops, so it would close the shared client after the first request and break every later call
   - [ ] Flask forbids closing clients there
   - [ ] `httpx` clients cannot be closed
   - [ ] Teardown hooks only run at process exit

   <details><summary>Answer</summary>

   `teardown_appcontext` is per-context, not per-process. A process-owned client closes at process exit — registered with `atexit` in the composition root, beside the pool's close, which is this subject's existing pattern.

   </details>

## Practice
<!-- bite: bd2aa219-3b18-442b-8eaf-07f502748a62 -->

1. Write the rest of `app/payments/pg_repository.py` for this lesson: `create` and `find_by_reference`, with a `to_payment` that turns a row into a `Payment`.
2. With a Paystack **test** secret key in `.env`, start a checkout for one of your orders and open the link.

**Done when** `POST /orders/{order_id}/payments` returns a Paystack checkout link, the `payments` table has one `started` row with the amount in kobo, a second attempt for the same order makes a second row with a new reference, and a retried tap with the same `Idempotency-Key` returns the same reference.

## Before moving on
<!-- bite: 13fd5d13-9ab4-4a87-9100-03043a4c5c2d -->

A customer can now start paying: a payment row with our own reference, a checkout link from Paystack, and an amount in kobo.

But when Ada finishes paying, nothing on our side changes. The order stays unpaid.

**Next:** [[backend/frameworks/flask/05-what-real-products-need/037-payments-and-webhooks-2|Payments and Webhooks 2: Receiving Paystack's Webhook]]. Reading the raw body with `request.get_data()`, checking the HMAC signature over exact bytes, and marking the order paid exactly once, however many times the webhook arrives.

## Related
<!-- bite: 46c9a044-857e-4c6c-854d-f4198473cba2 -->

- [[backend/frameworks/flask/04-who-can-do-what/031-security-2|Security 2]] — why the secret key must never reach the browser
- [[backend/frameworks/flask/04-who-can-do-what/035-testing-2|Previous: Testing 2]]

## About this lesson
<!-- bite: 39122570-d224-46a8-b49b-914a5e782147 -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1]] in Flask idiom (sync `httpx.Client` chosen over `requests` aloud, built in `create_app`'s composition root and injected, closed with `atexit` because `teardown_appcontext` is per-request — verified in scratch: a client closed early raises `RuntimeError` on the next call, and sequential requests through the real client path both succeed), and not run as a whole. Verified in scratch while writing with the real Flask test client and a fake provider: checkout without a key is refused by the widened WSGI scope, a replayed tap returns the same reference, another customer starting Ada's checkout is 404, and the `httpx` mock-transport client answers initialize/verify/error/timeout cases as described. Scratch ran on `postgres:16-alpine`; lessons pin `postgres:17` (official runs queued in LIVE-RUNS). Migrations added: `011_payments.sql`, `012_webhooks.sql`. Contract pin 39 → 40 (checkout route, one mount in this subject).
- **Level:** Intermediate → Advanced. Lesson 36, part 1 of 3 on payments and webhooks, in [[backend/frameworks/flask/index|Flask]]. Covers why a payment spans several requests and why the redirect can't be trusted, payment attempts with our own references, a sync httpx Paystack client with a 10-second timeout and checked responses built in the composition root, widening the idempotency WSGI scope to checkout, and starting a checkout.
