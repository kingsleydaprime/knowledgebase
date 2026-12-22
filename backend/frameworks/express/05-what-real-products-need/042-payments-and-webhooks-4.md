---
id: bfa68e0f-52d2-4cec-adfe-e742bbf8d4c6
---

# Payments and Webhooks 4: Refunds and a Ledger That Balances

**A ledger is a list of every movement of money, written once and never changed.**

## Before you start
<!-- bite: a17f5ae1-7544-4c0b-98df-584532a12d9c -->

You should have `settle`, `markSucceeded` and Paystack's webhook from [[backend/frameworks/express/05-what-real-products-need/037-payments-and-webhooks-2|Payments and Webhooks 2]], the job queues from [[backend/frameworks/express/05-what-real-products-need/040-background-jobs-2|Background Jobs and Queues 2]], and `SELECT ... FOR UPDATE` from [[backend/frameworks/express/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]].

After this lesson you will be able to:

1. Record every movement of money as entries that add up to zero, in a ledger nobody edits.
2. Record Paystack's fee on each payment, so the books show what Mama really kept.
3. Refund all or part of a payment, without ever refunding more than was paid, and without sending a refund twice.

## What a ledger is
<!-- bite: ea8dbb31-66ef-4dbb-bf77-9b6100941e42 -->

Ada paid twice for one order. The cold suya needs ₦500 back. And Mama's accountant wants to know how much money Mama Put really kept last week, after Paystack's fees and every refund. Where in our database is that written down? **Each movement is two or more entries, one per account it touches, and the entries of a movement always add up to zero: money leaving an account is negative, money arriving is positive. An account's balance isn't stored anywhere; it's the sum of its entries.** That rule is called **double-entry**, and it's how accountants have kept books for 500 years, because a mistake that loses or invents money shows up as a sum that isn't zero.

This is part 4 of the payments lessons. Parts 1 to 3 took money and told our partner. This part records where the money goes and sends some of it back. Part 5 checks our books against Paystack's every morning.

## Where we stopped
<!-- bite: e484c401-f1aa-4369-a7ff-69a1021df049 -->

Payments and Webhooks 2 left two loose ends, both written as log lines:

1. **Paid twice.** When Ada pays in two tabs, `markSucceeded` logs "order paid twice, refund needed", and a person is meant to refund it from Paystack's dashboard.
2. **No fees.** Paystack keeps a fee from every payment. Our `payments` table records ₦3,000 paid, but only about ₦2,855 reaches Mama.

And now staff need to give money back: the wrong dish, food that came cold, a customer who waited an hour. Our `payments` table can say "paid". It can't say "paid ₦3,000, Paystack kept ₦145, then ₦500 went back".

## Think of it like this
<!-- bite: 27a88bb2-ede0-48c2-a55e-aa4e73a1a5d0 -->

Mama keeps her money in three tins: one for the day's sales, one for what she owes the market association, one for change. When a customer pays ₦3,000, she doesn't just write "₦3,000". She writes where every naira went: ₦2,855 into sales, ₦145 to the association. If she gives ₦500 back for cold suya, she writes that too: ₦500 out of sales, back to the customer.

At the end of the day she adds every line. Money that went in has to equal money that came from somewhere. If her lines don't add up, she knows a line is wrong before she even counts the tins.

**Where the picture stops working.** Mama can cross out a wrong line. We never do: a mistake gets a new line that undoes it, so the history of what happened, mistakes included, is never lost.

## Terms used in this lesson
<!-- bite: 5f3890b3-a8ba-4aed-a6c7-fb664a353c96 -->

1. **Account**: This is one place money can be, such as `customers` (money customers have paid us), `mama_put` (money that is Mama's, held at Paystack until it's paid out to her bank), or `paystack_fees`.
2. **Movement**: This is one event that moves money, such as a capture or a refund. It's made of entries that add up to zero.
3. **Entry**: This is one line of a movement: an account and an amount in kobo, negative for money leaving, positive for money arriving.
4. **Capture**: This is the moment a payment's money really arrives. For Paystack, that's a successful charge.
5. **Refund**: This is money sent back to the customer's card or bank, for all or part of a payment.
6. **Append-only**: This means rows are only ever added, never changed or deleted.

## Step 1: the tables
<!-- bite: dcb04425-0753-4aba-9726-662e261f91e6 -->

`migrations/017_ledger_and_refunds.sql`:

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

## Step 1: the refunds table
<!-- bite: 73c20535-065a-43e0-818e-c9ca88d75619 -->

The same migration adds refunds:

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

The ledger is append-only. When [[backend/frameworks/express/08-production/086-production-config-and-docker-2|Production Config and Docker 2]] gives the app its own database user, revoke `UPDATE` and `DELETE` on both ledger tables from it, so even a bug can't rewrite history.

## Step 2: posting a movement
<!-- bite: efcfd496-5e16-4733-a314-c5300e46675e -->

Every movement goes through one function, which refuses anything that doesn't add up. `src/ledger/ledger.ts`:

```ts
import type pg from "pg";

export type Account = "customers" | "mama_put" | "paystack_fees";
export type Entry = { account: Account; amountKobo: number };

export async function post(
  tx: pg.PoolClient,
  movement: { reference: string; kind: "capture" | "refund" | "correction"; orderId: string | null; entries: Entry[] },
) {
  const sum = movement.entries.reduce((total, e) => total + e.amountKobo, 0);
  if (sum !== 0) throw new Error(`unbalanced movement ${movement.reference}: adds up to ${sum}`);

  const { rows } = await tx.query<{ id: string }>(
    `INSERT INTO ledger_movements (reference, kind, order_id) VALUES ($1, $2, $3)
     ON CONFLICT (reference) DO NOTHING RETURNING id`,
    [movement.reference, movement.kind, movement.orderId],
  );
  if (rows.length === 0) return "already-posted" as const;

  for (const e of movement.entries) {
    await tx.query(
      "INSERT INTO ledger_entries (movement_id, account, amount_kobo) VALUES ($1, $2, $3)",
      [rows[0].id, e.account, e.amountKobo],
    );
  }
  return "posted" as const;
}
```

`post` takes a `tx`, not the pool. It must run inside the caller's transaction, so the money is recorded together with the change that moved it, or not at all. And the unique `reference` makes posting the same movement twice do nothing, the same idea as an idempotency key.

## Step 3: posting the capture
<!-- bite: 1cbfab6c-70cc-4caa-9b33-33fb1e3f03ee -->

Paystack tells us its fee in the webhook and in the verify answer, as `data.fees`, in kobo. Add `fees: z.number().int()` to both response schemas in `paystack.ts`, and `feesKobo` to what `verify` and the webhook pass to `settle`. Use the fee Paystack reports, not one you work out yourself: their prices change, and the reported fee is the one they really took.

Now `markSucceeded` records the money in the same transaction that marks the payment:

```ts
async markSucceeded(reference: string, feesKobo: number) {
  return inTransaction(pool, async (tx) => {
    const updated = await tx.query<{ id: string; order_id: string; amount_kobo: number }>(
      `UPDATE payments SET status = 'succeeded', settled_at = now(), fees_kobo = $2
        WHERE reference = $1 AND status = 'started'
       RETURNING id, order_id, amount_kobo`,
      [reference, feesKobo],
    );
    if (updated.rowCount === 0) return { kind: "already-settled" } as const;
    const p = updated.rows[0];

    await post(tx, { reference: `capture:${reference}`, kind: "capture", orderId: p.order_id, entries: [
      { account: "customers", amountKobo: -p.amount_kobo },
      { account: "mama_put", amountKobo: p.amount_kobo - feesKobo },
      { account: "paystack_fees", amountKobo: feesKobo },
    ] });

    const order = await tx.query("UPDATE orders SET paid_at = now() WHERE id = $1 AND paid_at IS NULL", [p.order_id]);
    if (order.rowCount === 1) return { kind: "paid" } as const;

    const refund = await tx.query<{ id: string }>(
      `INSERT INTO refunds (payment_id, amount_kobo, reason) VALUES ($1, $2, 'paid-twice')
       ON CONFLICT DO NOTHING RETURNING id`,
      [p.id, p.amount_kobo],
    );
    return { kind: "order-was-already-paid", refundId: refund.rows[0]?.id ?? null } as const;
  });
},
```

## Step 3: what changed in settle
<!-- bite: 5ae89cc1-33bf-4502-89f5-74aeb770541a -->

Two things changed from Payments and Webhooks 2, and both matter.

1. **The second payment is captured too.** Ada's money really did arrive twice, so both captures go in the ledger. Pretending the second didn't happen would make our books disagree with Paystack's.
2. **The refund is decided in the same transaction.** The old log line becomes a `refunds` row. If the app crashes a moment later, the row is still there, and nothing depends on someone reading a log.

`markSucceeded` now returns an object, so `settle` reads its `kind`, queues the refund, and returns the same words as before:

```ts
const result = await payments.markSucceeded(reference, seen.feesKobo);
if (result.kind === "order-was-already-paid" && result.refundId) await jobs.requestRefund(result.refundId);
return result.kind;
```

Anything that checks `settle`'s answer for `"paid"` keeps working, because `settle` still returns the same words.

## Seeing the ledger
<!-- bite: f624127e-34e4-4442-8921-0476ed64832c -->

Order 42 for ₦3,000, paid, then refunded in full. Paystack's fee was ₦145 (1.5% plus ₦100, its local-card price when this was written).

![Order 42, N3,000, paid then refunded, in the ledger: the capture moves -300,000 kobo from customers, +285,500 to mama_put and +14,500 to paystack_fees; the refund moves +300,000 back to customers and -300,000 from mama_put; each movement adds up to zero, and mama_put ends at -14,500: the refund cost N145](../../../images/ex-ledger.svg)

Look at where `mama_put` ends: −14,500 kobo. Paystack keeps its fee when you refund, so a refunded order costs Mama ₦145. The ledger shows that without anyone having to remember it. (Check this against your own Paystack statement: fee rules differ by country and payment method.)

## Step 4: asking for a refund
<!-- bite: fd975989-48d7-4596-bc33-cad20b5de9e5 -->

Staff refund with a new route, `POST /v2/payments/:reference/refunds`, body `{ "amountKobo": 50000 }`, behind a new policy action, `payments:refund`, for staff. The rule that matters: **never refund more than was paid**, counting every earlier refund that hasn't failed.

Two staff refunding the same payment at the same moment is the lost-update race from Batch A again. So the repository locks the payment row first. `src/payments/refunds.pg-repository.ts`:

```ts
async request(reference: string, amountKobo: number, staffId: string) {
  return inTransaction(pool, async (tx) => {
    const found = await tx.query<{ id: string; amount_kobo: number; status: string }>(
      "SELECT id, amount_kobo, status FROM payments WHERE reference = $1 FOR UPDATE",
      [reference],
    );
    const p = found.rows[0];
    if (!p) return { kind: "not-found" } as const;
    if (p.status !== "succeeded") return { kind: "not-paid" } as const;

    const { rows: [{ taken }] } = await tx.query<{ taken: number }>(
      "SELECT coalesce(sum(amount_kobo), 0)::int AS taken FROM refunds WHERE payment_id = $1 AND status <> 'failed'",
      [p.id],
    );
    if (taken + amountKobo > p.amount_kobo) return { kind: "too-much", leftKobo: p.amount_kobo - taken } as const;

    const { rows } = await tx.query<{ id: string }>(
      "INSERT INTO refunds (payment_id, amount_kobo, reason, requested_by) VALUES ($1, $2, 'staff', $3) RETURNING id",
      [p.id, amountKobo, staffId],
    );
    return { kind: "requested", refundId: rows[0].id } as const;
  });
},
```

The service turns `not-found` into 404, `not-paid` into `409 payment-not-succeeded`, and `too-much` into `422 refund-too-large` with how much is left. On `requested` it calls `jobs.requestRefund(refundId)` and answers `202 Accepted`: the refund is on its way, not done. The route also gets Idempotency 2's `idempotent`, so a double tap on "Refund" makes one refund.

## Step 5: sending a refund to Paystack
<!-- bite: d6d7f46a-40ac-4e8a-9cd6-20266a2059a7 -->

`PaymentProvider` gains a method, and `paystack.ts` gets its body:

```ts
async refund({ reference, amountKobo }) {
  const body = await call("/refund", RefundResponse, {
    method: "POST",
    body: JSON.stringify({ transaction: reference, amount: amountKobo }),
  });
  return { providerRefundId: String(body.data.id) };
},
```

`call` from Payments and Webhooks 1 throws `payment-provider-error` for any status that isn't 2xx. For refunds we need to tell "Paystack said no" (a 4xx, such as a payment already fully refunded) from "something went wrong on the way". So `call` now throws `payment-provider-refused` for a 4xx and keeps `payment-provider-error` for the rest.

The job, `src/jobs/processors/request-refund.ts`:

```ts
export async function requestRefund(deps: { refunds: RefundsRepository; provider: PaymentProvider }, data: { refundId: string }) {
  const refund = await deps.refunds.startSending(data.refundId);   // requested -> sending, or null
  if (!refund) return "skipped";

  try {
    const { providerRefundId } = await deps.provider.refund({
      reference: refund.paymentReference,
      amountKobo: refund.amountKobo,
    });
    await deps.refunds.markPending(refund.id, providerRefundId);
    return "pending";
  } catch (err) {
    if (err instanceof AppError && err.code === "payment-provider-refused") {
      await deps.refunds.markFailed(refund.id, err.message);
      return "refused";
    }
    // No answer: Paystack may or may not have the refund. Don't guess, and don't retry.
    throw new UnrecoverableError(`refund ${refund.id} unknown: check Paystack before doing anything`);
  }
}
```

`startSending` is a conditional `UPDATE ... SET status = 'sending' WHERE id = $1 AND status = 'requested'`, so only one run ever gets past it.

## Step 5: which way to be wrong
<!-- bite: 5c7660f5-36c6-42f3-9b71-ed311a61c5a7 -->

Background Jobs and Queues 2 asked of every job: *what if it runs twice?* For receipts, we chose "send, then mark", because two receipts are better than none. For refunds, the answer flips.

1. **Mark, then send** (what we do): a crash or a timeout in between leaves the refund in `sending`. Ada gets her money a little late, after a person checks Paystack's dashboard and either marks it `pending` or puts it back to `requested`.
2. **Send, then mark**: a crash in between means a retry sends it again. For a partial refund Paystack would happily accept the second one. Mama pays twice.

Late money is a phone call. Money sent twice may never come back. So a refund is marked *before* it's sent, and a run with no answer isn't retried. Part 5's reconciliation lists every refund stuck in `sending`, so none is forgotten.

Add `requested` refunds older than 10 minutes to Background Jobs and Queues 2's sweeper, for the crash between the transaction and `jobs.requestRefund`. The job id `refund-${id}` keeps the sweeper harmless.

## Step 6: Paystack's answer
<!-- bite: 65d7690b-d412-4598-8a25-fe5296a89985 -->

A refund takes time: Paystack accepts it as `pending`, and later sends a webhook, `refund.processed` (or `refund.failed`). In `paystack.webhook.ts`, beside `charge.success`:

```ts
case "refund.processed": {
  const done = await refunds.markProcessed(String(event.data.id));
  if (done === "unknown") return res.sendStatus(503);   // our job hasn't saved the id yet: send it again later
  break;
}
case "refund.failed":
  await refunds.markFailed(String(event.data.id), "Paystack could not complete the refund");
  break;
```

`markProcessed` changes the refund and posts the money in one transaction:

```ts
const updated = await tx.query<{ id: string; amount_kobo: number; order_id: string }>(
  `UPDATE refunds r SET status = 'processed'
     FROM payments p
    WHERE r.provider_refund_id = $1 AND r.status IN ('sending', 'pending') AND p.id = r.payment_id
   RETURNING r.id, r.amount_kobo, p.order_id`,
  [providerRefundId],
);
const r = updated.rows[0];
if (!r) return (await isKnown(tx, providerRefundId)) ? "already-processed" : "unknown";

await post(tx, { reference: `refund:${r.id}`, kind: "refund", orderId: r.order_id, entries: [
  { account: "customers", amountKobo: r.amount_kobo },
  { account: "mama_put", amountKobo: -r.amount_kobo },
] });
return "processed";
```

`isKnown` is one `SELECT` for a refund with that `provider_refund_id`. No row updated and none known means our job hasn't saved the id yet.

The money is posted when the refund is **processed**, not when it's asked for. Until Paystack says it's done, the money hasn't moved.

The 503 handles a real race: Paystack can finish a refund and send the webhook before our job has stored `provider_refund_id`. Answering 503 tells Paystack to try again later, the same way Payments and Webhooks 2's webhook asks for a retry when something on our side isn't ready.

## Seeing a refund's life
<!-- bite: 410b6e12-7eca-4048-9dc5-b8033484050d -->

Every state a refund can be in, and what moves it on.

![A refund's life: requested in the same transaction as the decision; a job moves it to sending BEFORE calling Paystack; Paystack accepts (pending) or refuses (failed); a timeout leaves it in sending for a person; refund.processed marks it processed and posts the ledger movement](../../../images/ex-refund-states.svg)

## Step 7: reading the books
<!-- bite: 983bf48c-f66a-48df-98c2-9f1d8ac9d9b3 -->

Now the accountant's questions are queries. Balances, worked out from the entries:

```sql
SELECT account, sum(amount_kobo) AS balance_kobo FROM ledger_entries GROUP BY account;
```

What Mama kept on one Lagos day, after fees and refunds:

```sql
SELECT coalesce(sum(e.amount_kobo), 0) AS kept_kobo
  FROM ledger_entries e JOIN ledger_movements m ON m.id = e.movement_id
 WHERE e.account = 'mama_put'
   AND m.created_at >= $1::date::timestamp AT TIME ZONE 'Africa/Lagos'
   AND m.created_at <  ($1::date + 1)::timestamp AT TIME ZONE 'Africa/Lagos';
```

And the check that should always find nothing, because every movement adds up to zero:

```sql
SELECT movement_id, sum(amount_kobo) FROM ledger_entries GROUP BY movement_id HAVING sum(amount_kobo) <> 0;
```

If that ever returns a row, money was created or lost by a bug. Stop and look. Part 5 runs it every morning.

## The TypeScript in this lesson
<!-- bite: f7ec23f4-74d1-4e37-a115-b3b7d9ed1b00 -->

1. **`entries.reduce((total, e) => total + e.amountKobo, 0)`**: `reduce` walks an array carrying a running value. The `0` is where the total starts.
2. **`refund.rows[0]?.id ?? null`**: `?.` gives `undefined` instead of crashing when there's no row; `??` then swaps `undefined` for `null`.
3. **`const { rows: [{ taken }] } = await ...`**: Destructuring two levels at once: the first row of `rows`, then its `taken` field.
4. **`return { kind: "too-much", leftKobo: ... } as const`**: Each result shape has its own fields. After `if (r.kind === "too-much")`, TypeScript knows `r.leftKobo` exists.

## Your project so far
<!-- bite: 66cfb03d-b2a5-42a2-8f3c-b40e65792a96 -->

```text
mama-put-api/
├── migrations/
│   └── 017_ledger_and_refunds.sql ← NEW: ledger_movements, ledger_entries, refunds, payments.fees_kobo
└── src/
    ├── ledger/
    │   └── ledger.ts             ← NEW: post(): refuses unbalanced movements, posts each reference once
    ├── payments/
    │   ├── paystack.ts           ← fees in both schemas; refund(); 4xx = payment-provider-refused
    │   ├── payments.pg-repository.ts ← markSucceeded posts the capture; paid twice inserts a refund
    │   ├── payments.service.ts   ← settle queues the paid-twice refund
    │   ├── refunds.pg-repository.ts ← NEW: request (FOR UPDATE), startSending, markPending, markProcessed, markFailed
    │   ├── refunds.routes.ts     ← NEW: POST /v2/payments/:reference/refunds (staff, idempotent, 202)
    │   └── paystack.webhook.ts   ← refund.processed, refund.failed
    ├── jobs/
    │   ├── jobs.ts               ← requestRefund(refundId), jobId refund-<id>
    │   └── processors/
    │       ├── request-refund.ts ← NEW: mark sending, then call; no answer = no retry
    │       └── maintenance.ts    ← the sweeper also finds requested refunds
    └── auth/policy.ts            ← NEW action: payments:refund
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: d9209f65-bd32-4c06-a111-006ca10526fc -->

1. **Storing balances.** They drift from the entries. Work them out with `sum`.
2. **Editing or deleting ledger rows to fix a mistake.** Post a correcting movement instead, so the history stays true.
3. **Working out the fee yourself.** Prices change. Record the fee the provider reports.
4. **Retrying a refund that got no answer.** It may already be on its way. Mark it before sending, and let a person check.
5. **Posting a refund when it's asked for.** The money hasn't moved yet. Post when the provider says it's processed.

## Check your understanding
<!-- bite: fd897883-554a-4510-a3f3-78a74a2ce648 -->

Try each one before you open the answer.

1. <!-- q: open id="a9b4eff5" -->
   A ₦2,000 order (200,000 kobo) is paid, and Paystack reports a fee of 3,000 kobo. Write the capture movement's three entries, and check they add up to zero.

   <details><summary>Answer</summary>

   `customers` −200,000, `mama_put` +197,000, `paystack_fees` +3,000. Then −200,000 + 197,000 + 3,000 = 0.

   </details>

2. <!-- q: mcq id="963ae2bb" -->
   Why does the ledger have no `balance` column?

   - [x] A stored balance can drift from the entries; a sum of the entries can't
   - [ ] Postgres can't store negative numbers in a balance
   - [ ] Balances are kept in Redis instead
   - [ ] Paystack sends the balance in every webhook

   <details><summary>Answer</summary>

   If a bug updates one and not the other, a stored balance disagrees with the entries and you can't tell which is right. Working the balance out from the entries means it can never disagree with them.

   </details>

3. <!-- q: open id="b77c5f81" -->
   A payment of 300,000 kobo already has a processed refund of 100,000 and a failed refund of 50,000. A member of staff asks for a refund of 250,000. What does `request` return, and why?

   <details><summary>Answer</summary>

   `too-much`, with 200,000 left. Failed refunds don't count, so 100,000 has been taken, and 100,000 + 250,000 = 350,000 is more than the 300,000 paid.

   </details>

4. <!-- q: mcq id="59a5742d" -->
   The refund job marks a refund `sending`, calls Paystack, and the call times out. What does the job do?

   - [x] Leaves it in `sending` and doesn't retry, so a person checks Paystack
   - [ ] Retries at once, since a timeout means Paystack never got it
   - [ ] Marks it `failed` and asks staff to try again
   - [ ] Posts the refund to the ledger, since it probably worked

   <details><summary>Answer</summary>

   A timeout says nothing about whether Paystack accepted it. A retry could send the money twice, and a partial refund would be accepted again. So the job stops, the refund stays in `sending`, and part 5's report lists it until a person checks.

   </details>

5. <!-- q: open id="1a11c686" -->
   Order 42 was paid (₦3,000, fee ₦145) and later refunded in full. What is the `mama_put` account's total for this order, in kobo, and what does it mean?

   <details><summary>Answer</summary>

   285,500 − 300,000 = −14,500 kobo. Paystack kept its ₦145 fee when the money went back, so the refunded order cost Mama ₦145.

   </details>

6. <!-- q: gap id="5ffdfc07" answers="processed|refund.processed" -->
   A refund's money is posted to the ledger when Paystack says the refund is ___, not when staff ask for it.

   <details><summary>Answer</summary>

   Processed. Until the `refund.processed` webhook arrives, the money hasn't moved, so the ledger doesn't say it has.

   </details>

## Practice
<!-- bite: 7105a059-f57e-4675-8549-cc4a9f050def -->

1. Add the migration, `ledger.ts`, the fee in both Paystack schemas, and the capture in `markSucceeded`.
2. Add the refunds repository, route, job and the two refund webhooks.
3. With Paystack's test keys, pay for an order, refund ₦500 of it, then try to refund more than is left.

**Done when** the balance query shows the fee in `paystack_fees`; the ₦500 refund is `processed` with a matching ledger movement; the too-large refund gets `422 refund-too-large`; paying one order twice creates exactly one `paid-twice` refund; and the "should find nothing" query finds nothing.

## Before moving on
<!-- bite: fbd55370-7572-424d-9270-2d99e9a4188b -->

Every naira now has a trail: in from the customer, out to Paystack's fees, back to the customer when something went wrong. The books balance by construction, and a refund can't go out twice.

But it's all *our* side of the story. What if a webhook never arrived and a customer paid without us knowing? What if Paystack collected a different amount from the one we asked for? Our ledger would balance perfectly and still be wrong.

**Next:** [[backend/frameworks/express/05-what-real-products-need/043-payments-and-webhooks-5|Payments and Webhooks 5: Reconciling with Paystack Every Morning]]. Comparing our books with Paystack's, one Lagos day at a time.

## Related
<!-- bite: cb387455-dd1c-4ff3-9a97-a7ea46f0236f -->

- [[backend/16-build-real-systems/02-payment-processing/index|Payment Processing]]: a double-entry ledger and reconciliation, built from scratch
- [[backend/frameworks/express/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]]: the `FOR UPDATE` that keeps two refunds from overspending a payment
- [[backend/frameworks/express/05-what-real-products-need/041-background-jobs-3|Previous: Background Jobs and Queues 3]]

## About this lesson
<!-- bite: 43db484d-361f-4be3-b80d-226534e30275 -->

**Level:** Advanced. Lesson 42, part 4 of the payments lessons, in [[backend/frameworks/express/index|Express]]. Covers double-entry ledgers (movements, entries, append-only), recording Paystack's fee, refunds with a lock against over-refunding, an automatic refund for a double payment, marking before sending for money, and refund webhooks. Added on 2026-12-10 as one of the missing Mama Put steps; it sits after the background-jobs lessons because refunds are sent by a job. Written against Paystack's REST API and `pg` 8; not run yet (see the subject's live-run list).
