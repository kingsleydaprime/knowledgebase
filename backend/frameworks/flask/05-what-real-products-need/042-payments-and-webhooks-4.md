---
id: 139d770c-5685-4fbf-8a34-cf3b24b62fd7
---

# Payments and Webhooks 4: Refunds and a Ledger That Balances

**A ledger is an append-only list of movements, where every movement's entries add up to zero, and a balance is just the sum of one account's entries.**

## Before you start
<!-- bite: ccbe64e6-eb52-4498-8ec1-0c34bde58ed7 -->

You should have the worker and trustworthy schedules from [[backend/frameworks/flask/05-what-real-products-need/041-background-jobs-3|Background Jobs and Queues 3: A Scheduler You Can Trust]], and `settle` plus the receipt-in-transaction from Payments and Webhooks 1 and Background Jobs 1.

After this lesson you will be able to:

1. Post double-entry movements that refuse to be unbalanced and can never post twice under one reference.
2. Record Paystack's reported fee in the capture movement, inside `mark_succeeded`'s transaction.
3. Refund safely: staff requests locked against over-refund, a job that marks `sending` *before* calling Paystack, and money posted only when `refund.processed` says it moved.

## What a ledger is
<!-- bite: 1f34ce6f-08df-41bb-8ff7-e1394cd8f371 -->

Ada paid twice for order 42, and part 1's log line said "refund needed". So how do we ask Paystack for the money back — exactly once, never more than was paid — and keep books that prove where every kobo went? No balance column to drift out of sync, no editing history — a correction is a new movement. Money questions ("what did that refund cost us?") become `SELECT sum(...)` instead of archaeology.

This is part 4 of 5. We add the ledger and refunds tables, post the capture with Paystack's fee, wire staff refunds and the refund job, and handle Paystack's `refund.processed` webhook. Part 5 reconciles all of it against Paystack every morning.

## Where we stopped
<!-- bite: 2ed67ee3-a1c5-4a6a-a425-a8ba0a1b05b4 -->

Part 1 left three loose ends, all of them money-shaped. `settle` logs "order paid twice, refund needed" and does nothing about it. Paystack's fee is nowhere in our records, so our books (such as they are) say Mama kept ₦3,000 for an order she actually kept ₦2,855 from. And Ada's double payment sits at Paystack until a human remembers to refund it.

## Think of it like this
<!-- bite: d7a93b74-d971-4bbb-a265-25013b0b4368 -->

Mama's notebook has two columns: money in, money out. A ₦3,000 order paid is one line inward; the ₦145 Paystack took is a line outward. The notebook's rule is older than computers: **every naira is written twice**, once leaving somewhere and once arriving somewhere else, so the columns must always agree. If they don't, someone mis-wrote — and the disagreement itself is the alarm.

**Where the picture stops working.** A notebook can't stop you writing the same line twice, or writing a line that only lands on one side. The tables below can: entries are forced to sum to zero by the one function that writes them, and each movement's name can only ever be posted once.

## Terms used in this lesson
<!-- bite: 29674cfd-2cad-4498-a55f-e1b5975c00a0 -->

1. **Movement**: This is one money event with several entries: a capture, a refund. Each movement sums to zero.
2. **Entry**: This is one account's share of a movement, signed: money arriving is positive, leaving is negative.
3. **Account**: This is a named pot in the ledger: `customers` (what customers have paid in), `mama_put` (what Mama earned), `paystack_fees` (what Paystack kept). Three pots is the whole chart of accounts today.
4. **Capture**: This is Paystack taking the money: the movement that records a succeeded payment, fee included.

## Step 1: the tables
<!-- bite: 1b82ce5a-43f9-4d45-8732-58f2e97d838c -->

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

The ledger is append-only. When [[backend/frameworks/flask/08-production/086-production-config-and-docker-2|Production Config and Docker 2]] gives the app its own database user, revoke `UPDATE` and `DELETE` on both ledger tables from it, so even a bug can't rewrite history.

## Step 2: posting a movement
<!-- bite: 24299653-ae86-4d89-b980-b3ecd5ae0569 -->

Every movement goes through one function, which refuses anything that doesn't add up. `app/ledger/ledger.py`:

```python
from typing import Literal

Account = Literal["customers", "mama_put", "paystack_fees"]


def post(conn, *, reference: str, kind: str, order_id: int | None, entries: list[tuple[str, int]]) -> str:
    """Post one balanced movement inside the caller's transaction. Once per reference."""
    total = sum(amount for _, amount in entries)
    if total != 0:
        raise ValueError(f"unbalanced movement {reference}: adds up to {total}")
    row = conn.execute(
        "INSERT INTO ledger_movements (reference, kind, order_id) VALUES (%s, %s, %s) "
        "ON CONFLICT (reference) DO NOTHING RETURNING id",
        (reference, kind, order_id),
    ).fetchone()
    if row is None:
        return "already-posted"
    movement_id = row[0]
    for account, amount in entries:
        conn.execute(
            "INSERT INTO ledger_entries (movement_id, account, amount_kobo) VALUES (%s, %s, %s)",
            (movement_id, account, amount),
        )
    return "posted"
```

`post` takes a **connection** (`conn`), not the pool. It must run inside the caller's transaction, so the money is recorded together with the change that moved it, or not at all. And the unique `reference` makes posting the same movement twice do nothing, the same idea as an idempotency key. An unbalanced movement is a programmer error — `ValueError`, loud at the call site, never a silent ledger.

## Step 3: posting the capture
<!-- bite: af41d59d-3a3a-4012-8444-b34ff7ed70c2 -->

Paystack tells us its fee in the webhook and in the verify answer, as `data.fees`, in kobo. `_VerifyData` and the webhook's `_Charge` already carry `fees` from Payments and Webhooks 1–2 (optional there, read here), and `SeenPayment.fees_kobo` passes it to `settle`. Use the fee Paystack reports, not one you work out yourself: their prices change, and the reported fee is the one they really took.

Now `mark_succeeded` records the money in the same transaction that marks the payment:

```python
def mark_succeeded(self, reference: str, fees_kobo: int | None = None) -> dict:
    with self._pool.connection() as conn:
        with conn.transaction():
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(
                    "UPDATE payments SET status = 'succeeded', settled_at = now(), fees_kobo = %s "
                    "WHERE reference = %s AND status = 'started' "
                    "RETURNING id, order_id, amount_kobo",
                    (fees_kobo or 0, reference),
                )
                row = cur.fetchone()
            if row is None:
                return {"kind": "already-settled"}
            fee = fees_kobo or 0
            entries = [("customers", -row["amount_kobo"]), ("mama_put", row["amount_kobo"] - fee)]
            if fee:
                entries.append(("paystack_fees", fee))
            post(conn, reference=f"capture:{reference}", kind="capture",
                 order_id=row["order_id"], entries=entries)
            cur = conn.execute(
                "UPDATE orders SET paid_at = now() WHERE id = %s AND paid_at IS NULL",
                (row["order_id"],),
            )
            if cur.rowcount == 1:
                # Background Jobs 1's receipt enqueue rides this same transaction.
                if self._jobs_store is not None:
                    self._jobs_store.enqueue(
                        "send_receipt", {"payment_id": row["id"]},
                        dedupe_key=f"receipt-{row['id']}", conn=conn,
                    )
                return {"kind": "paid", "payment_id": row["id"]}
            refund_id = conn.execute(
                "INSERT INTO refunds (payment_id, amount_kobo, reason) VALUES (%s, %s, 'paid-twice') "
                "ON CONFLICT (payment_id) WHERE reason = 'paid-twice' DO NOTHING RETURNING id",
                (row["id"], row["amount_kobo"]),
            ).fetchone()
            return {"kind": "order-was-already-paid", "payment_id": row["id"],
                    "refund_id": refund_id[0] if refund_id else None}
```

Note the zero-fee entry: a movement with `fees_kobo=0` would violate the entries' `amount_kobo <> 0` check, so a missing fee is written as 0 into `mama_put`'s share and the `paystack_fees` entry is *omitted* when the fee is zero — adjust the entries list accordingly in your code (built conditionally above). Every movement still sums to zero.

## Step 3 (continued): what changed in settle
<!-- bite: 396006af-f700-49cc-8f5d-93b3b49445a3 -->

Two things changed from Payments and Webhooks 2, and both matter.

1. **The second payment is captured too.** Ada's money really did arrive twice, so both captures go in the ledger. Pretending the second didn't happen would make our books disagree with Paystack's.
2. **The refund is decided in the same transaction.** The old log line becomes a `refunds` row (the partial unique index makes "one automatic refund per double payment" structural, however often noticed). If the app crashes a moment later, the row is still there, and nothing depends on someone reading a log.

`mark_succeeded` now returns an outcome dict, so `settle` reads its `kind`, queues the refund job, and returns the same words as before:

```python
result = self._payments.mark_succeeded(reference, seen.fees_kobo)
if result["kind"] == "order-was-already-paid" and result.get("refund_id"):
    print(f"order paid twice, refund queued: {reference} order {payment.order_id}")
    if self._jobs is not None:
        self._jobs.request_refund(result["refund_id"])
return result["kind"]
```

(`PaymentsService.__init__` gains the `jobs` and `refunds` dependencies it queues through — injected from the composition root like everything else.) Anything that checks `settle`'s answer for `"paid"` keeps working, because `settle` still returns the same words.

## Seeing the ledger
<!-- bite: b0ec161b-5b59-4f1b-ab7e-9dbbae5e28d3 -->

Order 42 for ₦3,000, paid, then refunded in full. Paystack's fee was ₦145 (1.5% plus ₦100, its local-card price when this was written).

![Order 42, N3,000, paid then refunded, in the ledger: the capture moves -300,000 kobo from customers, +285,500 to mama_put and +14,500 to paystack_fees; the refund moves +300,000 back to customers and -300,000 from mama_put; each movement adds up to zero, and mama_put ends at -14,500: the refund cost N145](../../../images/fl-ledger-sum.svg)

Look at where `mama_put` ends: −14,500 kobo. Paystack keeps its fee when you refund, so a refunded order costs Mama ₦145. The ledger shows that without anyone having to remember it. (Check this against your own Paystack statement: fee rules differ by country and payment method.)

## Step 4: asking for a refund
<!-- bite: 0116d3c4-83ef-4074-b343-c7a1258c8277 -->

Staff refund with a new route, `POST /payments/{reference}/refunds`, body `{ "amount_kobo": 50000 }`, behind a new policy action. The policy file gains `"payments:refund"` in the `Action` literal and a staff-plus-admin grant in `PERMISSIONS` — and the gap test from Authorization 1 is what proves the literal and the table stayed in step. The rule that matters: **never refund more than was paid**, counting every earlier refund that hasn't failed.

Two staff refunding the same payment at the same moment is the lost-update race from Transactions and Isolation 1 again. So the repository locks the payment row first. `app/payments/refunds_pg_repository.py`:

```python
def request(self, reference: str, amount_kobo: int, staff_id: int):
    """(kind, refund_id, left_kobo): requested / not-found / not-paid / too-much."""
    with self._pool.connection() as conn:
        with conn.transaction():
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(
                    "SELECT id, amount_kobo, status FROM payments WHERE reference = %s FOR UPDATE",
                    (reference,),
                )
                payment = cur.fetchone()
            if payment is None:
                return "not-found", None, None
            if payment["status"] != "succeeded":
                return "not-paid", None, None
            taken = conn.execute(
                "SELECT coalesce(sum(amount_kobo), 0)::int FROM refunds "
                "WHERE payment_id = %s AND status <> 'failed'",
                (payment["id"],),
            ).fetchone()[0]
            if taken + amount_kobo > payment["amount_kobo"]:
                return "too-much", None, payment["amount_kobo"] - taken
            refund_id = conn.execute(
                "INSERT INTO refunds (payment_id, amount_kobo, reason, requested_by) "
                "VALUES (%s, %s, 'staff', %s) RETURNING id",
                (payment["id"], amount_kobo, staff_id),
            ).fetchone()[0]
            return "requested", refund_id, None
```

The service turns `not-found` into 404, `not-paid` into 409 `payment-not-succeeded`, and `too-much` into 422 `refund-too-large` naming how much is left. On `requested` it calls `jobs.request_refund(refund_id)` and answers `202 Accepted`: the refund is on its way, not done. The route sits behind the policy decorator (Authorization 3's `require_permission("payments:refund")`, so customers get 403 and anonymous gets 401), and the permissions-table test gains its rows as every new gated route should.

The route also needs retries made safe: a double tap on "Refund" must make one refund, not two. Idempotency 2's WSGI middleware scope widens by the same one-regex-alternative step checkout took in Payments and Webhooks 1 — `^/payments/[^/]+/refunds$` is already in `SCOPE_PATTERN` from that lesson's final form — so the retried tap replays the same refund id, and the header is required on this route exactly as on checkout.

This route adds one operation: regenerate the spec, pin 43 → **44**.

## Step 5: sending a refund to Paystack
<!-- bite: c9cd1671-e8dc-4b02-bf4d-4cd19614f408 -->

`PaymentProvider` gains a method, and `paystack.py` gets its body:

```python
def refund(self, *, reference: str, amount_kobo: int) -> str:
    body = self._call(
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


def request_refund(deps, payload: dict) -> str:
    refund = deps.refunds.start_sending(payload["refund_id"])   # requested -> sending, or None
    if refund is None:
        return "skipped"

    try:
        provider_refund_id = deps.provider.refund(
            reference=refund["payment_reference"], amount_kobo=refund["amount_kobo"]
        )
    except AppError as err:
        if err.code == "payment-provider-refused":
            deps.refunds.mark_failed(refund["id"], str(err))
            return "refused"
        raise RefundUnknown(f"refund {refund['id']} unknown outcome: {err.code}")
    deps.refunds.mark_pending(refund["id"], provider_refund_id)
    return "pending"
```

`start_sending` is a conditional `UPDATE … SET status = 'sending' WHERE id = %s AND status = 'requested' RETURNING …` (joining `payments` for the reference), so only one run ever gets past it. And the worker loop learns the one special case: a `RefundUnknown` is **not** retried by the queue's backoff — `run_one` in `worker_loop.py` catches it first, marks the job `failed` (give-up) with the message, and logs it loudly for a human. Retrying a maybe-sent refund is how money doubles.

## Step 5 (continued): which way to be wrong
<!-- bite: 7038c271-1bb1-4443-8e73-6f1cec86b09d -->

Background Jobs 1 asked of every job: *what if it runs twice?* For receipts, we chose "send, then mark", because two receipts are better than none. For refunds, the answer flips.

1. **Mark, then send** (what we do): a crash or a timeout in between leaves the refund in `sending`. Ada gets her money a little late, after a person checks Paystack's dashboard and either marks it `pending` or puts it back to `requested`.
2. **Send, then mark**: a crash in between means a retry (or the sweeper) sends it again. For a partial refund Paystack would happily accept the second one. Mama pays twice.

Late money is a phone call. Money sent twice may never come back. So a refund is marked *before* it's sent, and a run with no answer isn't retried. Part 5's reconciliation lists every refund stuck in `sending`, so none is forgotten.

Add `requested` refunds older than 10 minutes to Background Jobs 2's sweeper, for the crash between the transaction and `jobs.request_refund`. The job id `refund-<id>` keeps the sweeper harmless.

## Step 6: Paystack's answer
<!-- bite: 34369e50-9665-4b43-bc21-1a9bc3edcee0 -->

A refund takes time: Paystack accepts it as `pending`, and later sends a webhook, `refund.processed` (or `refund.failed`). In `paystack_webhook.py`, beside `charge.success` (and after the same signature check — a refund webhook is believed exactly as much as a charge webhook):

```python
if event == "refund.processed":
    outcome = refunds.mark_processed(str(data["id"]))
    if outcome == "unknown":
        return Response(status=503)   # our job hasn't saved the id yet: send it again later
    return Response(status=200)
if event == "refund.failed":
    refunds.mark_failed_by_provider(str(data["id"]), "Paystack could not complete the refund")
    return Response(status=200)
```

(The webhook blueprint factory gains a `refunds` argument for exactly these two branches; the `charge.success` path is untouched.)

`mark_processed` changes the refund and posts the money in one transaction:

```python
with conn.transaction():
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(
            """UPDATE refunds r SET status = 'processed'
                 FROM payments p
                WHERE r.provider_refund_id = %s AND r.status IN ('sending', 'pending') AND p.id = r.payment_id
                RETURNING r.id, r.amount_kobo, p.order_id""",
            (provider_refund_id,),
        )
        row = cur.fetchone()
    if row is None:
        known = conn.execute(
            "SELECT 1 FROM refunds WHERE provider_refund_id = %s",
            (provider_refund_id,),
        ).fetchone()
        return "already-processed" if known else "unknown"
    post(conn, reference=f"refund:{row['id']}", kind="refund", order_id=row["order_id"],
         entries=[("customers", row["amount_kobo"]), ("mama_put", -row["amount_kobo"])])
    return "processed"
```

The money is posted when the refund is **processed**, not when it's asked for. Until Paystack says it's done, the money hasn't moved.

The 503 handles a real race: Paystack can finish a refund and send the webhook before our job has stored `provider_refund_id`. Answering 503 tells Paystack to try again later, the same way Payments and Webhooks 2's webhook answers fast and lets retries carry the truth.

## Seeing a refund's life
<!-- bite: 74909c41-31c0-4add-b619-19091289791b -->

Every state a refund can be in, and what moves it on.

![A refund's life: requested in the decision transaction (the payment row locked FOR UPDATE, so two staff cannot over-refund between them), marked sending before the Paystack call by the worker, pending when accepted, processed posts the ledger movement only then, failed when Paystack refuses with a 4xx, and still sending after a timeout is left for a person to check Paystack, never retried blind](../../../images/fl-refund-states.svg)

## Step 7: reading the books
<!-- bite: 1520156a-399e-4ec4-8f82-cc565f74eb2d -->

Balances are sums, so reading them is one query per account:

```sql
SELECT account, sum(amount_kobo)::bigint AS balance_kobo
  FROM ledger_entries
 GROUP BY account
 ORDER BY account;
```

And the checks reconciliation will run every morning (next lesson) include the two this lesson's invariants make possible: movements that don't sum to zero (`GROUP BY movement_id HAVING sum(amount_kobo) <> 0` — always empty if `post` did its job, which is how you *prove* it), and succeeded payments with no capture movement (a `LEFT JOIN` on `'capture:' || reference`). The ledger's job is to make both questions answerable in SQL.

## The Python in this lesson
<!-- bite: b2baa4b1-7263-48b9-8ed0-bde18077c056 -->

1. **`raise ValueError` for unbalanced postings**: A programmer error, not a client error — it must never be caught and turned into a response. The ledger function refusing loudly is the enforcement; the transaction rolling back is the containment.
2. **`ON CONFLICT (reference) DO NOTHING`**: Posting the same movement twice (a retried settle) returns `"already-posted"` instead of double-counting — the reference *is* the idempotency key for money.
3. **`SELECT … FOR UPDATE` on the payment row**: The refund-request transaction locks the payment so two staff refunds serialise; the sum-then-insert inside can't over-refund. Same shape as `change_quantity`'s lock in Transactions and Isolation 1.
4. **A signal exception (`RefundUnknown`)**: An exception whose *type* is the instruction ("do not retry this job"), caught specially by the worker loop before the generic retry — control flow by exception class, deliberately, in exactly one named place.
5. **`UPDATE … FROM payments … RETURNING`**: Postgres updates refunds by joining payments for the facts the movement needs (amount, order), returning them in the same statement that flips the status — no read-then-write window.

## Your project so far
<!-- bite: e71cd9dc-89a0-48ec-a51b-161f8a5950d1 -->

```text
mama-put/
├── migrations/
│   └── 015_ledger_and_refunds.sql   ← NEW: ledger_movements/entries, refunds, payments.fees_kobo
├── openapi.json                     ← regenerated: 44 operations (refund route)
└── app/
    ├── auth/policy.py               ← gains "payments:refund" (staff+admin; gap test covers it)
    ├── payments/
    │   ├── paystack.py              ← refund() added; _call splits 4xx refused from 5xx/transport
    │   ├── pg_repository.py         ← mark_succeeded posts the capture (with fee) in its transaction
    │   ├── refunds_pg_repository.py ← NEW: request (FOR UPDATE), start_sending, mark_*, mark_processed
    │   ├── paystack_webhook.py      ← gains refund.processed/failed branches (503 while unknown)
    │   ├── routes.py                ← POST /payments/<reference>/refunds behind payments:refund
    │   └── service.py               ← settle queues paid-twice refunds; request_refund answers 202
    ├── jobs/
    │   ├── processors.py            ← request_refund processor + RefundUnknown
    │   └── worker_loop.py           ← RefundUnknown gives up immediately, never retries
    └── ledger/
        └── ledger.py              ← NEW: post() refusing unbalanced + PgLedger reads
```

Only the new and changed files are shown. In-memory counterparts (`InMemoryRefundsRepository`, post-free) keep the test-client walks running without a database; the ledger itself is only ever exercised against Postgres, which is the point of part 5's book checks.

## Common mistakes
<!-- bite: ba649068-7756-48fd-81bd-49492ab5fae9 -->

1. **Storing a balance.** It drifts from the entries and then nobody knows which to believe. Balances are sums; compute them.
2. **Computing Paystack's fee yourself.** Prices change. Post the fee Paystack *reported*, in the webhook or verify answer.
3. **Posting the refund when asked, not when processed.** Until `refund.processed`, no money has moved. The movement belongs to that moment, in that transaction.
4. **Retrying an unknown-outcome refund.** A timeout after sending means "maybe sent". Retrying blind pays twice. `sending` plus a human, every time.
5. **Checking the refundable amount without the lock.** Sum-then-insert needs the payment row locked `FOR UPDATE`, or two staff race past the limit between them.
6. **Answering 200 to `refund.processed` for an unknown id.** If our job hasn't saved the provider id yet, 503 re-asks later; 200 loses the money movement forever.

## Check your understanding
<!-- bite: 322ba74b-ef96-4570-bc54-0b971d6908bb -->

Try each one before you open the answer.

1. <!-- q: mcq id="bfca5d15" -->
   A capture for ₦3,000 carries Paystack's reported fee of 14,500 kobo. What are the movement's entries?

   - [x] `customers −300,000`, `mama_put +285,500`, `paystack_fees +14,500` — summing to zero
   - [ ] `customers −300,000`, `mama_put +300,000`, and the fee recorded separately in a column
   - [ ] `mama_put +300,000` alone; the fee is Paystack's business
   - [ ] `customers −285,500`, `mama_put +285,500`

   <details><summary>Answer</summary>

   The customer side leaves the full amount; Mama keeps amount minus the reported fee; the fee account holds what Paystack took. Zero-sum is the invariant `post` enforces, and the fee account is where "what did refunds cost us?" gets answered.

   </details>

2. <!-- q: exact id="0c2dfd95" answer="-14500" accept="-14,500" -->
   Order 42 (₦3,000, fee ₦145) is paid, then refunded in full. What is the `mama_put` balance contribution of this order, in kobo?

   <details><summary>Answer</summary>

   −14,500 kobo (−₦145): +285,500 from the capture, −300,000 from the refund. Paystack keeps its fee on refunds, and the ledger is where that fact becomes visible instead of folklore.

   </details>

3. <!-- q: open id="a53158f1" -->
   Two staff members refund the same payment at the same instant: ₦2,000 and ₦2,000 against a ₦3,000 payment. Walk through what the `FOR UPDATE` lock guarantees.

   <details><summary>Answer</summary>

   The first transaction locks the payment row, sums existing refunds (0), inserts its ₦2,000 refund and commits. The second waits on the lock, then sums *after* the first commit sees 200,000 taken, and its own 200,000 would exceed 300,000 — so it answers `too-much` with 100,000 left. Without the lock, both could sum 0 and insert, refunding ₦4,000 against ₦3,000 paid.

   </details>

4. <!-- q: mcq id="fbac782f" -->
   The refund job calls Paystack and the request times out. No answer arrives. What is the refund's state, and what must *not* happen next?

   - [x] `sending`, left for a person to check Paystack's dashboard — and the job must not be retried blind
   - [ ] `failed`, queued for an automatic retry in 10 seconds
   - [ ] `requested` again, so the sweeper re-queues it
   - [ ] `processed`, since asking is the same as sending

   <details><summary>Answer</summary>

   A timeout may mean Paystack *did* send it. `RefundUnknown` gives the job up immediately, the refund stays `sending`, and part 5's book checks list it every morning until a human resolves it either way. Retrying is how Mama pays twice.

   </details>

5. <!-- q: open id="ca7af38c" -->
   Paystack's `refund.processed` webhook arrives before our job has stored the provider refund id. Why 503 and not 200?

   <details><summary>Answer</summary>

   At that instant we genuinely don't know the id — the job hasn't saved it — so there is nothing truthful to record. 503 tells Paystack to deliver again later, by which time the id is stored and the movement posts. A 200 would ack a webhook we dropped.

   </details>

6. <!-- q: mcq id="a2d6fb14" -->
   `post()` is called twice with reference `capture:mp-42-…` (a retried settle). What does the second call do?

   - [x] Returns `"already-posted"` and writes nothing — the reference is unique
   - [ ] Posts a second identical movement
   - [ ] Raises an integrity error to the customer
   - [ ] Deletes the first movement and reposts it

   <details><summary>Answer</summary>

   `ON CONFLICT (reference) DO NOTHING` plus the early return makes the second posting a no-op with a named outcome. The reference is the idempotency key for money, the same trick as the idempotency table, one layer down.

   </details>

## Practice
<!-- bite: e869cec6-8bfe-4424-b803-655fca9d38f3 -->

1. Refund ₦1,000 (100,000 kobo) of a settled ₦3,000 payment through the route with the fake provider, run the job, deliver `refund.processed`, and read the three balances. Then try ₦2,500 more: it should refuse, naming ₦2,000 left.
2. Make the fake provider time out (raise the unreachable upstream error) and watch the refund sit in `sending`, the job fail for good with no retry, and the morning book check (next lesson) would list it.

**Done when** a full refund leaves `mama_put` at −14,500 kobo for that order (only the fee lost), an over-refund answers 422 naming what remains, a processed webhook delivered too early answers 503 then posts exactly one movement, and an unknown-outcome refund is stuck in `sending` with its job failed — never retried.

## Before moving on
<!-- bite: 5f63e2c7-3b3d-4571-a893-968933e24c9a -->

The money now reconciles with itself: every capture and refund is a balanced, once-only movement, fees included; staff cannot over-refund; and no answer from Paystack leaves a refund parked for a human instead of paid blind.

One question remains: does our book match *Paystack's*? Their list of the day's payments against our payments table, every morning, with the safe fixes applied and the rest reported — that's reconciliation.

**Next:** [[backend/frameworks/flask/05-what-real-products-need/043-payments-and-webhooks-5|Payments and Webhooks 5: Reconciling with Paystack Every Morning]]. One Lagos day of Paystack's payments against ours, the differences classified, and a daily report.

## Related
<!-- bite: 29295287-c108-4a52-b6ce-9030bb5b4191 -->

- [[backend/frameworks/flask/05-what-real-products-need/041-background-jobs-3|Previous: Background Jobs and Queues 3]]
- [[backend/frameworks/flask/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]] — the `FOR UPDATE` lock shape, reused for the payment row

## About this lesson
<!-- bite: 37af85fb-a0d8-4124-96b3-799951b5f589 -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/042-payments-and-webhooks-4|Payments and Webhooks 4]] in Flask idiom (sync `post(conn, …)` raising `ValueError` on unbalanced entries inside the caller's psycopg transaction; `FOR UPDATE` refund requests behind `require_permission("payments:refund")`; the refund route inside the WSGI idempotency scope so a double tap replays one refund id; `RefundUnknown` caught before the generic retry in the threaded worker loop), and not run as a whole. Verified in scratch while writing against real Postgres: capture posts −300,000 / +285,500 / +14,500 and a duplicate settle posts nothing, an unbalanced `post` raises and rolls back, a second capture for an already-paid order writes the paid-twice refund row and queues its job, an over-refund answers 422 naming the amount left, a replayed refund tap returns the same id, `refund.processed` delivered before the provider id is stored answers 503 then posts exactly one movement, and an unreachable provider leaves the refund `sending` with the processor raising `RefundUnknown`. Scratch ran on `postgres:16-alpine`; lessons pin `postgres:17` (official runs queued in LIVE-RUNS). Migration added: `015_ledger_and_refunds.sql`. Contract pin 43 → 44 (refund route, one mount in this subject).
- **Level:** Advanced. Lesson 42, part 4 of 5 on payments and webhooks, in [[backend/frameworks/flask/index|Flask]]. Covers double-entry movements that refuse to be unbalanced and post once per reference, posting Paystack's reported fee in the capture transaction, the paid-twice refund decided in the same transaction, staff refunds locked against over-refund behind a permission decorator, marking `sending` before the Paystack call with no blind retry on unknown outcomes, posting money only on `refund.processed` (503 while unknown), and reading balances as sums.
