---
id: 422a2a27-01d2-4dfe-ab55-f7d4e4660159
---

# Payments and Webhooks 4: Refunds and a Ledger That Balances

**A ledger is an append-only book of money movements, where every movement is a set of entries that sum to zero across named accounts, and balances are worked out from the entries rather than stored.**

## Before you start
<!-- bite: 484a9de0-3beb-4b95-93df-84eedc59c27d -->

You should have settling payments from [[backend/frameworks/fastapi/05-what-real-products-need/037-payments-and-webhooks-2|Payments and Webhooks 2]], the job queue and worker from [[backend/frameworks/fastapi/05-what-real-products-need/041-background-jobs-3|Background Jobs and Queues 3]], and the `payments:refund` policy slot this lesson adds.

After this lesson you will be able to:

1. Keep a double-entry ledger where every movement sums to zero and balances are computed, never stored.
2. Post the capture (with Paystack's actual fee) inside `mark_succeeded`'s transaction, and turn "paid twice" into a queued refund in the same breath.
3. Send refunds marks-first — `sending` before the call, no answer means stop and ask a human — and post the money only when Paystack says `processed`.

## What a ledger is
<!-- bite: f27b039c-c640-414d-8f39-56055bd327bc -->

Ada paid twice (two tabs, two checkouts). And Mama wants staff to be able to refund a customer who says the food never came. So how does money move backwards — recorded so the books always balance, and never sent twice? Double-entry is the centuries-old trick behind every accounting system: money never appears or vanishes, it only moves between accounts, so the books can be checked arithmetically at any moment.

This is the first of two payments lessons beyond the original three. Here we post captures, build refunds that cannot double-send, and learn what a refund costs. Next: reconciliation against Paystack's own list, every morning.

## Where we stopped
<!-- bite: adc6c01e-a715-4cf8-8941-977365322f45 -->

Payments and Webhooks 2 left one log line hanging: "order paid twice, refund needed". Ada's money really did arrive twice, our books currently only know "order paid", and a log line is not a refund. Meanwhile staff have no way to give money back at all — and the double-entry books that would prove where every kobo went do not exist yet.

## Think of it like this
<!-- bite: fa891a07-6eb2-4a42-9b1b-5f7879cd5452 -->

Mama's notebook has two columns for every plate sold: money in, money out, and the two must agree at the end of the day or someone miscounted. When she refunds a plate, she doesn't erase the sale — she writes the reverse movement underneath it, so the whole story stays readable: sold, then refunded, and the fee the bank kept is right there in the difference.

**Where the picture stops working.** A notebook is written by one hand. Our ledger is written by concurrent transactions and read by auditors who were not there. So movements are posted by exactly one function that refuses unbalanced entries, references make reposting a no-op, and history is append-only — corrections are new movements, never edits.

## Terms used in this lesson
<!-- bite: 15ff6aed-3c25-47e1-968d-7ec3de80174c -->

1. **Ledger**: This is the append-only book: `ledger_movements` (what happened, named by a reference) plus `ledger_entries` (the per-account amounts that movement caused).
2. **Movement**: This is one transaction's worth of entries, linked to a reference like `capture:mp-42-…` or `refund:7`. Each movement sums to zero.
3. **Account**: This is a named bucket money moves between: `customers`, `mama_put`, `paystack_fees`. A balance is the sum of an account's entries — computed, never stored.
4. **Capture**: This is the movement recorded when Paystack has collected: customers −amount, mama_put +(amount − fee), paystack_fees +fee.
5. **Refund**: This is money sent back through Paystack. It takes time: requested → sending → pending → processed (or failed), and the ledger movement posts only at `processed`.

## Step 1: the tables
<!-- bite: 2fa3b9c4-a0fa-4a60-bd34-11eb593afcce -->

`migrations/015_ledger_and_refunds.sql` (next after `014_scheduled_runs.sql`):

```sql
CREATE TABLE ledger_movements (
  id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  reference  text NOT NULL UNIQUE,        -- 'capture:mp-42-...', 'refund:7': posting twice is impossible
  kind       text NOT NULL CHECK (kind IN ('capture', 'refund', 'correction')),
  order_id   bigint REFERENCES orders (id),
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE ledger_entries (
  movement_id bigint NOT NULL REFERENCES ledger_movements (id),
  account     text   NOT NULL CHECK (account IN ('customers', 'mama_put', 'paystack_fees')),
  amount_kobo bigint NOT NULL CHECK (amount_kobo <> 0),
  PRIMARY KEY (movement_id, account)
);

ALTER TABLE payments ADD COLUMN fees_kobo integer;
```

And the refunds table, same migration:

```sql
CREATE TABLE refunds (
  id                 bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  payment_id         bigint  NOT NULL REFERENCES payments (id),
  amount_kobo        integer NOT NULL CHECK (amount_kobo > 0),
  reason             text    NOT NULL CHECK (reason IN ('paid-twice', 'staff')),
  status             text    NOT NULL DEFAULT 'requested'
                     CHECK (status IN ('requested', 'sending', 'pending', 'processed', 'failed')),
  provider_refund_id text UNIQUE,
  requested_by       bigint REFERENCES users (id),
  last_error         text,
  created_at         timestamptz NOT NULL DEFAULT now()
);

-- One automatic refund per double payment, however often it's noticed.
CREATE UNIQUE INDEX refunds_paid_twice_idx ON refunds (payment_id) WHERE reason = 'paid-twice';
```

Notice what isn't there: no `balance` column anywhere. A stored balance can drift from the entries (a bug updates one and not the other), and then which do you believe? A balance worked out from the entries can't disagree with them.

The ledger is append-only. When [[backend/frameworks/fastapi/08-production/086-production-config-and-docker-2|Production Config and Docker 2]] gives the app its own database user, revoke `UPDATE` and `DELETE` on both ledger tables from it, so even a bug can't rewrite history.

## Step 2: posting a movement
<!-- bite: 75636a3d-a353-4467-b7c2-3724e278482f -->

Every movement goes through one function, which refuses anything that doesn't add up. `app/ledger/ledger.py`:

```python
from typing import Literal

Account = Literal["customers", "mama_put", "paystack_fees"]


async def post(conn, *, reference: str, kind: str, order_id: int | None, entries: list[tuple[str, int]]) -> str:
    total = sum(amount for _, amount in entries)
    if total != 0:
        raise ValueError(f"unbalanced movement {reference}: adds up to {total}")
    row = await conn.fetchrow(
        """INSERT INTO ledger_movements (reference, kind, order_id) VALUES ($1, $2, $3)
           ON CONFLICT (reference) DO NOTHING RETURNING id""",
        reference, kind, order_id,
    )
    if row is None:
        return "already-posted"
    for account, amount in entries:
        await conn.execute(
            "INSERT INTO ledger_entries (movement_id, account, amount_kobo) VALUES ($1, $2, $3)",
            row["id"], account, amount,
        )
    return "posted"
```

`post` takes a **connection** (`conn`), not the pool. It must run inside the caller's transaction, so the money is recorded together with the change that moved it, or not at all. And the unique `reference` makes posting the same movement twice do nothing, the same idea as an idempotency key. An unbalanced movement is a programmer error — `ValueError`, loud at the call site, never a silent ledger.

## Step 3: posting the capture
<!-- bite: 93b8849c-dac0-45b8-90ee-9a8cd2110795 -->

Paystack tells us its fee in the webhook and in the verify answer, as `data.fees`, in kobo. `_VerifyData` and the webhook's `_Charge` already carry `fees` from Payments and Webhooks 1–2 (optional there, read here), and `SeenPayment.fees_kobo` passes it to `settle`. Use the fee Paystack reports, not one you work out yourself: their prices change, and the reported fee is the one they really took.

Now `mark_succeeded` records the money in the same transaction that marks the payment:

```python
async def mark_succeeded(self, reference: str, fees_kobo: int | None) -> dict:
    async with self._pool.acquire() as conn:
        async with conn.transaction():
            row = await conn.fetchrow(
                """UPDATE payments SET status = 'succeeded', settled_at = now(), fees_kobo = $2
                    WHERE reference = $1 AND status = 'started'
                   RETURNING id, order_id, amount_kobo""",
                reference, fees_kobo,
            )
            if row is None:
                return {"kind": "already-settled"}
            await post(
                conn,
                reference=f"capture:{reference}", kind="capture", order_id=row["order_id"],
                entries=[
                    ("customers", -row["amount_kobo"]),
                    ("mama_put", row["amount_kobo"] - (fees_kobo or 0)),
                    ("paystack_fees", fees_kobo or 0),
                ],
            )
            result = await conn.execute(
                "UPDATE orders SET paid_at = now() WHERE id = $1 AND paid_at IS NULL",
                row["order_id"],
            )
            if result == "UPDATE 1":
                return {"kind": "paid"}
            refund = await conn.fetchrow(
                """INSERT INTO refunds (payment_id, amount_kobo, reason)
                   VALUES ($1, $2, 'paid-twice')
                   ON CONFLICT (payment_id) WHERE reason = 'paid-twice' DO NOTHING
                   RETURNING id""",
                row["id"], row["amount_kobo"],
            )
            return {"kind": "order-was-already-paid", "refund_id": refund["id"] if refund else None}
```

Note the zero-fee entry: a movement with `fees_kobo=0` would violate the entries' `amount_kobo <> 0` check, so a missing fee is written as 0 into `mama_put`'s share and the `paystack_fees` entry is *omitted* when the fee is zero — adjust the entries list accordingly in your code (build it conditionally). Every movement still sums to zero.

## Step 3 (continued): what changed in settle
<!-- bite: c60aa3a6-aa5c-4b09-b9e6-fb8da2378049 -->

Two things changed from Payments and Webhooks 2, and both matter.

1. **The second payment is captured too.** Ada's money really did arrive twice, so both captures go in the ledger. Pretending the second didn't happen would make our books disagree with Paystack's.
2. **The refund is decided in the same transaction.** The old log line becomes a `refunds` row (the partial unique index makes "one automatic refund per double payment" structural, however often noticed). If the app crashes a moment later, the row is still there, and nothing depends on someone reading a log.

`mark_succeeded` now returns an outcome dict, so `settle` reads its `kind`, queues the refund job, and returns the same words as before:

```python
result = await self._payments.mark_succeeded(reference, seen.fees_kobo)
if result["kind"] == "order-was-already-paid" and result["refund_id"]:
    await self._jobs.request_refund(result["refund_id"])
return result["kind"]
```

(`PaymentsService.__init__` gains the `jobs` dependency it queues through — injected from the lifespan like everything else.) Anything that checks `settle`'s answer for `"paid"` keeps working, because `settle` still returns the same words.

## Seeing the ledger
<!-- bite: a302b483-76d7-492d-becc-82989fa01a79 -->

Order 42 for ₦3,000, paid, then refunded in full. Paystack's fee was ₦145 (1.5% plus ₦100, its local-card price when this was written).

![Order 42, N3,000, paid then refunded, in the ledger: the capture moves -300,000 kobo from customers, +285,500 to mama_put and +14,500 to paystack_fees; the refund moves +300,000 back to customers and -300,000 from mama_put; each movement adds up to zero, and mama_put ends at -14,500: the refund cost N145](../../../images/fa-ledger-sum.svg)

Look at where `mama_put` ends: −14,500 kobo. Paystack keeps its fee when you refund, so a refunded order costs Mama ₦145. The ledger shows that without anyone having to remember it. (Check this against your own Paystack statement: fee rules differ by country and payment method.)

## Step 4: asking for a refund
<!-- bite: 7c39d11b-7c33-40b6-8ea0-13dfc4a96c53 -->

Staff refund with a new route, `POST /payments/{reference}/refunds`, body `{ "amount_kobo": 50000 }`, behind a new policy action. The policy file gains `"payments:refund"` in the `Action` literal and `"payments:refund": lambda actor, resource: _is_staff(actor)` in `RULES` — and the gap test from Authorization 1 is what proves the literal and the table stayed in step. The rule that matters: **never refund more than was paid**, counting every earlier refund that hasn't failed.

Two staff refunding the same payment at the same moment is the lost-update race from Transactions and Isolation 1 again. So the repository locks the payment row first. `app/payments/refunds_pg_repository.py`:

```python
async def request(self, reference: str, amount_kobo: int, staff_id: int) -> tuple[str, int | None, int | None]:
    """(kind, refund_id, left_kobo): requested / not-found / not-paid / too-much."""
    async with self._pool.acquire() as conn:
        async with conn.transaction():
            payment = await conn.fetchrow(
                "SELECT id, amount_kobo, status FROM payments WHERE reference = $1 FOR UPDATE",
                reference,
            )
            if payment is None:
                return "not-found", None, None
            if payment["status"] != "succeeded":
                return "not-paid", None, None
            taken = await conn.fetchval(
                "SELECT coalesce(sum(amount_kobo), 0)::int FROM refunds WHERE payment_id = $1 AND status <> 'failed'",
                payment["id"],
            )
            if taken + amount_kobo > payment["amount_kobo"]:
                return "too-much", None, payment["amount_kobo"] - taken
            refund_id = await conn.fetchval(
                """INSERT INTO refunds (payment_id, amount_kobo, reason, requested_by)
                   VALUES ($1, $2, 'staff', $3) RETURNING id""",
                payment["id"], amount_kobo, staff_id,
            )
            return "requested", refund_id, None
```

The service turns `not-found` into 404, `not-paid` into `409 payment-not-succeeded`, and `too-much` into `422 refund-too-large` naming how much is left. On `requested` it calls `jobs.request_refund(refund_id)` and answers `202 Accepted`: the refund is on its way, not done.

The route also needs retries made safe: a double tap on "Refund" must make one refund, not two. Idempotency 2's middleware scopes `/orders/...` writes today; extending its scope pattern to `/payments/{reference}/refunds` (one regex alternative, same claim machinery) gives the route the same protection — the key then travels into the refund row's creation exactly as checkout keys travel into orders.

## Step 5: sending a refund to Paystack
<!-- bite: 5315d4e1-40cb-49c0-91c9-0ee50a9b32d3 -->

`PaymentProvider` gains a method, and `paystack.py` gets its body:

```python
async def refund(self, *, reference: str, amount_kobo: int) -> str:
    body = await self._call(
        "POST", "/refund", _RefundResponse,
        json={"transaction": reference, "amount": amount_kobo},
    )
    return str(body.data.id)
```

`_call` from Payments and Webhooks 1 throws `payment-provider-error` for any status ≥400. For refunds we need to tell "Paystack said no" (a 4xx, such as a payment already fully refunded) from "something went wrong on the way". So `_call` now distinguishes: 4xx → `payment-provider-refused`, everything else non-2xx/transport → `payment-provider-error`/`-unreachable`. One branch added where the status is checked; every existing caller keeps working (the new code is only *raised* on 4xx, which previously collapsed into `-error`).

The job is the `request_refund` processor from Background Jobs 1's registry, filled in now. `app/jobs/processors.py` gains it, with its own signal exception in the same module:

```python
class RefundUnknown(Exception):
    """We asked Paystack and got no usable answer. A human checks the dashboard."""


async def request_refund(deps, payload: dict) -> str:
    refund = await deps.refunds.start_sending(payload["refund_id"])   # requested -> sending, or None
    if refund is None:
        return "skipped"

    try:
        provider_refund_id = await deps.provider.refund(
            reference=refund.payment_reference, amount_kobo=refund.amount_kobo
        )
    except AppError as err:
        if err.code == "payment-provider-refused":
            await deps.refunds.mark_failed(refund.id, str(err))
            return "refused"
        raise RefundUnknown(f"refund {refund.id} unknown outcome: {err.code}")
    await deps.refunds.mark_pending(refund.id, provider_refund_id)
    return "pending"
```

`start_sending` is a conditional `UPDATE ... SET status = 'sending' WHERE id = $1 AND status = 'requested' RETURNING ...` (joining `payments` for the reference), so only one run ever gets past it. And the worker loop learns the one special case: a `RefundUnknown` is **not** retried by the queue's backoff — `run_one` in `worker_loop.py` catches it, marks the job `failed` (give-up) with the message, and logs it loudly for a human. Retrying a maybe-sent refund is how money doubles.

## Step 5 (continued): which way to be wrong
<!-- bite: d97c5786-e85a-428d-9c15-514aa19cbc3e -->

Background Jobs 1 asked of every job: *what if it runs twice?* For receipts, we chose "send, then mark", because two receipts are better than none. For refunds, the answer flips.

1. **Mark, then send** (what we do): a crash or a timeout in between leaves the refund in `sending`. Ada gets her money a little late, after a person checks Paystack's dashboard and either marks it `pending` or puts it back to `requested`.
2. **Send, then mark**: a crash in between means a retry (or the sweeper) sends it again. For a partial refund Paystack would happily accept the second one. Mama pays twice.

Late money is a phone call. Money sent twice may never come back. So a refund is marked *before* it's sent, and a run with no answer isn't retried. Part 5's reconciliation lists every refund stuck in `sending`, so none is forgotten.

Add `requested` refunds older than 10 minutes to Background Jobs 2's sweeper, for the crash between the transaction and `jobs.request_refund`. The job id `refund-<id>` keeps the sweeper harmless.

## Step 6: Paystack's answer
<!-- bite: 95a07712-66fd-48bb-95d9-d440ed7e9e59 -->

A refund takes time: Paystack accepts it as `pending`, and later sends a webhook, `refund.processed` (or `refund.failed`). In `paystack_webhook.py`, beside `charge.success`:

```python
if event == "refund.processed":
    outcome = await refunds.mark_processed(str(data["id"]))
    if outcome == "unknown":
        return Response(status_code=503)   # our job hasn't saved the id yet: send it again later
    return Response(status_code=200)
if event == "refund.failed":
    await refunds.mark_failed_by_provider(str(data["id"]), "Paystack could not complete the refund")
    return Response(status_code=200)
```

`mark_processed` changes the refund and posts the money in one transaction:

```python
async with conn.transaction():
    row = await conn.fetchrow(
        """UPDATE refunds r SET status = 'processed'
             FROM payments p
            WHERE r.provider_refund_id = $1 AND r.status IN ('sending', 'pending') AND p.id = r.payment_id
            RETURNING r.id, r.amount_kobo, p.order_id""",
        provider_refund_id,
    )
    if row is None:
        known = await conn.fetchval("SELECT 1 FROM refunds WHERE provider_refund_id = $1", provider_refund_id)
        return "already-processed" if known else "unknown"
    await post(
        conn,
        reference=f"refund:{row['id']}", kind="refund", order_id=row["order_id"],
        entries=[("customers", row["amount_kobo"]), ("mama_put", -row["amount_kobo"])],
    )
    return "processed"
```

The money is posted when the refund is **processed**, not when it's asked for. Until Paystack says it's done, the money hasn't moved.

The 503 handles a real race: Paystack can finish a refund and send the webhook before our job has stored `provider_refund_id`. Answering 503 tells Paystack to try again later, the same way Payments and Webhooks 2's webhook answers fast and lets retries carry the truth.

## Seeing a refund's life
<!-- bite: 21ada116-ad28-4238-b351-39dcd7f74a2c -->

Every state a refund can be in, and what moves it on.

![A refund's life: requested in the decision transaction, marked sending before the Paystack call, pending when accepted, processed posts the ledger movement, failed when Paystack refuses, and still sending after a timeout is left for a person to check Paystack, never retried blind](../../../images/fa-refund-states.svg)

## Step 7: reading the books
<!-- bite: db1ac046-00cf-46c3-8d74-772054a84909 -->

Balances are sums, so reading them is one query per account:

```sql
SELECT account, sum(amount_kobo)::bigint AS balance_kobo
  FROM ledger_entries
 GROUP BY account
 ORDER BY account;
```

And the checks reconciliation will run every morning (next lesson) include the two this lesson's invariants make possible: movements that don't sum to zero (`GROUP BY movement_id HAVING sum(amount_kobo) <> 0` — always empty if `post` did its job, which is how you *prove* it), and succeeded payments with no capture movement (a `LEFT JOIN` on `'capture:' || reference`). The ledger's job is to make both questions answerable in SQL.

## The Python in this lesson
<!-- bite: 4764ceb8-9ee4-4241-a2ed-545136bdf500 -->

1. **`raise ValueError` for unbalanced postings**: A programmer error, not a client error — it must never be caught and turned into a response. The ledger function refusing loudly is the enforcement; the transaction rolling back is the containment.
2. **`ON CONFLICT (reference) DO NOTHING`**: Posting the same movement twice (a retried settle) returns `"already-posted"` instead of double-counting — the reference *is* the idempotency key for money.
3. **`SELECT ... FOR UPDATE` on the payment row**: The refund-request transaction locks the payment so two staff refunds serialise; the sum-then-insert inside can't over-refund. Same shape as `change_quantity`'s lock in Transactions and Isolation 1.
4. **A signal exception (`RefundUnknown`)**: An exception whose *type* is the instruction ("do not retry this job"), caught specially by the worker loop — control flow by exception class, deliberately, in exactly one named place.
5. **`UPDATE ... FROM payments ... RETURNING`**: Postgres updates refunds by joining payments for the facts the movement needs (amount, order), returning them in the same statement that flips the status — no read-then-write window.

## Your project so far
<!-- bite: 7df01438-f524-47c5-9e1c-d63205a554f1 -->

```text
mama-put/
├── migrations/
│   └── 015_ledger_and_refunds.sql   ← NEW: ledger_movements/entries, refunds, payments.fees_kobo
├── openapi.json                     ← regenerated: 79 operations (refund route x3)
└── app/
    ├── auth/
    │   └── policy.py                ← gains "payments:refund" (staff; gap test covers it)
    ├── payments/
    │   ├── pg_repository.py         ← mark_succeeded posts the capture (with fee) in its transaction
    │   ├── refunds_pg_repository.py ← NEW: request (FOR UPDATE), start_sending, mark_*, mark_processed
    │   ├── paystack.py              ← refund(); _call distinguishes refused (4xx) from errors
    │   ├── paystack_webhook.py      ← refund.processed (503 while unknown) / refund.failed cases
    │   ├── routes.py                ← POST /payments/{reference}/refunds behind payments:refund
    │   └── service.py               ← settle queues paid-twice refunds; request_refund (202)
    ├── jobs/
    │   ├── processors.py            ← request_refund processor (mark-before-send)
    │   └── worker_loop.py           ← RefundUnknown: fail for good, never retry
    └── ledger/
        └── ledger.py                ← NEW: post() — unbalanced refused, once per reference
```

## Common mistakes
<!-- bite: f6f1396d-faa9-4cec-9a0d-e3fa6d22bad0 -->

1. **A stored balance column.** It drifts from the entries and then nobody knows which is true. Sum the entries.
2. **Posting the refund when asked, not when processed.** Until Paystack says it's done, the money hasn't moved. Requested ≠ sent ≠ processed.
3. **Retrying a no-answer refund.** "Maybe sent" retried is "sent twice" waiting to happen. Stop at `sending`, alert a human.
4. **Refund without the lock.** Two staff, one payment, summed separately: over-refund. `FOR UPDATE` on the payment row serialises the decision.
5. **Editing ledger history.** Corrections are new movements (`kind = 'correction'`), never updates. The book only grows.

## Check your understanding
<!-- bite: 10267947-64b6-4637-ae37-d30ef79e93cf -->

Try each one before you open the answer.

1. <!-- q: exact id="f4d3295c" answer="-14500" accept="-14,500" -->
   Order 42 (₦3,000 = 300,000 kobo) is paid (fee 14,500 kobo) then refunded in full. Where does the `mama_put` account end, in kobo?

   <details><summary>Answer</summary>

   −14,500: capture credits mama_put 285,500, the refund debits the full 300,000, and Paystack keeps its fee either way. A refunded order costs Mama ₦145.

   </details>

2. <!-- q: mcq id="600d0a4f" -->
   `post()` is called inside a transaction with entries summing to 500 (not zero). What happens?

   - [x] It raises before writing anything; the caller's transaction rolls back, so no half-movement exists
   - [ ] It writes the movement and lets reconciliation sort it out
   - [ ] It silently balances by adjusting the last entry
   - [ ] Postgres's checks reject it (there is no sum constraint)

   <details><summary>Answer</summary>

   The sum check is `post`'s own first line: unbalanced is a programmer error, raised loudly, contained by the surrounding transaction. There is no database constraint for it — the function is the constraint.

   </details>

3. <!-- q: mcq id="a0bdd807" -->
   `refund.processed` arrives for a provider refund id we have never stored. What should the webhook answer?

   - [x] 503, so Paystack sends it again later — our job may simply not have saved the id yet
   - [ ] 200, and ignore it
   - [ ] 404
   - [ ] Post the movement with the amount from the webhook

   <details><summary>Answer</summary>

   Unknown means our `request_refund` job hasn't recorded `provider_refund_id` yet (the webhook raced it). 503 asks for a later retry, by which time the id is stored and the movement posts exactly once.

   </details>

4. <!-- q: open id="e890659e" -->
   Why is a refund marked `sending` *before* the Paystack call, when receipts are sent *before* marking?

   <details><summary>Answer</summary>

   Because the failure modes price differently. A duplicated receipt email costs an apology; a duplicated refund costs money that may never come back. Mark-first means a timeout leaves the refund visibly stuck for a human (late money is a phone call); send-first means a crash between send and mark retries into a second payment.

   </details>

5. <!-- q: open id="4bf70e38" -->
   Two staff members submit refunds of ₦2,000 and ₦1,500 against one ₦3,000 payment at the same moment. Walk the lock that prevents over-refunding.

   <details><summary>Answer</summary>

   Both transactions `SELECT ... FOR UPDATE` the payment row; the second waits. The first sums existing refunds (0), inserts ₦2,000, commits. The second then sums (200,000 kobo taken), sees 200,000 + 150,000 > 300,000, and answers `too-much` with 100,000 left. Without the lock, both sums read 0 and both insert — ₦3,500 refunded against ₦3,000 paid.

   </details>

## Practice
<!-- bite: bc05a12d-417b-4718-b832-e61fb6ade877 -->

1. Pay for an order in test mode, refund it in full from the staff route, and watch the states walk `requested → sending → pending → processed` in the table (use a slow test-mode refund or poll the row to catch `pending`). Then run the balance query: `mama_put` should show exactly −fee for that payment alone.
2. Request a refund larger than the remaining balance, and a second staff refund racing the first (two `curl`s at once): confirm one `requested` and one 422 `refund-too-large`, with the left amount in the detail.
3. Stop the worker mid-`sending` (SIGSTOP is fine on your laptop), let the provider call hang in a scratch run against a fake transport that never answers, and confirm the refund stays `sending` with no retry — then inspect `refunds` and write down what a human would check in Paystack's dashboard to unstick it.

**Done when** balances sum to zero per movement (`GROUP BY movement_id HAVING sum <> 0` is empty), a full refund leaves `mama_put` at exactly −fee, the racing refunds produce one row, and a no-answer refund is stuck in `sending` with a loud log line rather than retried.

## Before moving on
<!-- bite: d56bcf13-d245-4f75-a6ac-109f633e7f32 -->

Money now moves in both directions with a paper trail: captures posted with Paystack's real fee, refunds that cannot double-send, and balances that are sums, not someone's memory.

One thing remains unproven: that our books match Paystack's. Fees change, webhooks get lost, dashboards get misconfigured. Tomorrow morning, systematically, we compare.

**Next:** [[backend/frameworks/fastapi/05-what-real-products-need/043-payments-and-webhooks-5|Payments and Webhooks 5: Reconciling with Paystack Every Morning]]. One Lagos day of Paystack against our books, fixing what's safe and reporting the rest.

## Related
<!-- bite: 07fed1f1-33d0-42cd-b7f8-2f87f31b10b5 -->

- [[backend/frameworks/fastapi/05-what-real-products-need/041-background-jobs-3|Previous: Background Jobs and Queues 3]]
- [[backend/frameworks/fastapi/05-what-real-products-need/040-background-jobs-2|Background Jobs and Queues 2]] — the sweeper this lesson's stuck `sending` refunds join

## About this lesson
<!-- bite: 697f8553-20e4-47cd-ba30-5d97745e095d -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/042-payments-and-webhooks-4|Payments and Webhooks 4]] in FastAPI/asyncpg idiom, and not run. Ledger posting is one `post(conn, …)` function refusing unbalanced movements and deduping by reference, called inside the caller's transaction (capture in `mark_succeeded`, refund in `mark_processed`) — the asyncpg analogue of Express's `post(tx, …)`. Refund sending is mark-before-send with a dedicated `RefundUnknown` worker outcome (never retried by the queue), the deliberate opposite of the receipt processor's send-then-mark. Migration added: `015_ledger_and_refunds.sql`. The refund route (×3 mounts, idempotency-scoped) takes the contract pin 76 → 79. Live-check risks: partial-index `ON CONFLICT (payment_id) WHERE reason='paid-twice'` inference, fee-omission handling when `fees` is absent (entries must still sum zero), `UPDATE … FROM payments` returning shape, and the worker loop's give-up path for `RefundUnknown`.
- **Level:** Advanced. Lesson 42, part 4 of 5 on payments and webhooks (the refunds/ledger part), in [[backend/frameworks/fastapi/index|FastAPI]]. Covers double-entry movements posted once per reference, capture posting with Paystack's reported fee, paid-twice refunds decided in the settle transaction, staff refunds locked against over-refunding, mark-before-send refund execution, and processed-only ledger posting with the 503 race.
