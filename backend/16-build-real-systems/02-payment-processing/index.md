---
id: 6b05dcff-e514-4083-8e0e-6855af34dfdd
---

# Payment Processing: A Ledger That Always Balances

**A payment system records money that really moved, so every rule is strict: a payment only moves forward through its states, every movement of money is written as entries that add up to zero, the provider's webhooks are verified and applied exactly once whatever order they arrive in, and every day the books are checked against the provider's own report.**

## What the system must do
<!-- bite: 846bc71f-3151-4b57-866c-d89b68ed0462 -->

Mama Put takes card payments through a provider (Paystack, Flutterwave, Stripe; the design doesn't depend on which). The customer pays on the provider's page; the provider tells Mama Put what happened by **webhook**: an HTTP request to Mama Put's server saying "payment pay_123 was authorized", then "captured", maybe later "refunded".

**Must do**: track each payment's state; record revenue, fees and refunds so the accounts are always right; act on webhooks. **Must be**: impossible to unbalance, safe against forged webhooks, correct when webhooks arrive twice, late or out of order, and checkable against the provider. **Scale** is small (thousands of payments a day); correctness is everything.

This lesson designs the payment state machine and a **double-entry ledger**, builds the webhook handler, and checks it against duplicates, disorder and a day's reconciliation.

## Before you start
<!-- bite: 6d952d18-eacc-4b72-91dc-43824d024e65 -->

You should have finished [[backend/16-build-real-systems/01-a-url-shortener/index|A URL Shortener]]. This lesson uses [[backend/11-system-design/09-event-driven-architecture-2/index|Event-Driven Architecture 2]], [[backend/12-microservices/07-sagas-2/index|Sagas 2]] and [[backend/15-testing-and-hardening/10-breaking-it-money-and-flaky-networks/index|Breaking It: Money and Flaky Networks]].

After this lesson you will be able to:

1. Model a payment as states that only move forward.
2. Record money with double-entry, and prove the books balance.
3. Handle provider webhooks: verified, applied once, in any order.
4. Reconcile with the provider's report, and say what each kind of mismatch means.

## Where we stopped
<!-- bite: 1cd88fda-d539-4f2a-bb92-38baa307c78e -->

The shortener lost nothing serious if a click went uncounted. Today `payments.sql` holds payments, the provider events already applied, and the ledger; `payments.ts` verifies webhooks, moves payments forward, posts ledger entries and reconciles.

## Think of it like this
<!-- bite: cdee773d-0234-4fdc-97ab-686d9013fd0a -->

Mama Put's cashier keeps a book where every naira that moves is written twice: once where it left, once where it arrived. "₦30 from the customer's card; ₦29.55 to Mama Put; ₦0.45 to the bank's fee." Add up every line ever written and you get zero, every time. If you don't, something's wrong, and you know straight away.

The bank sends a boy with notes: "Ada's payment went through". Sometimes he brings the same note twice; sometimes "it went through" arrives before "it's being checked". The cashier keeps every note she's acted on, and never moves a payment backwards.

Every evening, the bank sends its own list. The cashier checks it against her book, line by line.

**Where the picture stops working.** The bank's boy can be impersonated. The notes must carry a seal only the bank can make: the webhook signature.

## Terms used in this lesson
<!-- bite: 4ec15bce-4b14-4afd-87ba-731117c6d8fa -->

1. **Webhook**: This is an HTTP request a provider sends to your server to say something happened.
2. **State machine**: This is a set of states and the moves allowed between them.
3. **Double-entry ledger**: This is a record where every movement of money is two or more entries that add up to zero: what left one account arrived in others.
4. **Authorize and capture**: Authorize reserves the money on the card; capture actually takes it.
5. **Reconciliation**: This is comparing your records with the provider's, and investigating every difference.

## The design
<!-- bite: 9297a0ed-0349-4801-a221-6cf587ec507d -->

![Payments: the provider sends signed webhooks; the handler verifies, skips events already applied, moves the payment forward only, and posts balanced ledger entries in one transaction; a daily job reconciles with the provider's settlement report](../../images/br-payments.svg)

A payment moves `created → authorized → captured → refunded`, or to `failed` before capture. Money is posted to the ledger only on capture (the customer's card pays; Mama Put's revenue and the provider's fee receive) and on refund (back to the card). Balances are never stored: an account's balance is the sum of its entries, so it can't drift from them.

## Step 1: tables
<!-- bite: 224249b3-859a-49d9-b13a-848587297d8b -->

Create `payments.sql`:

```sql
CREATE TABLE payments (
  ref          text PRIMARY KEY,                 -- the provider's reference for this payment
  order_id     bigint NOT NULL,
  amount_kobo  int NOT NULL,
  status       text NOT NULL DEFAULT 'created'
               CHECK (status IN ('created', 'authorized', 'captured', 'refunded', 'failed'))
);
-- Every provider event applied, so a repeat is recognised and skipped.
CREATE TABLE provider_events (id text PRIMARY KEY, received_at timestamptz NOT NULL DEFAULT now());

-- Double-entry ledger: every movement of money is two or more entries that add up to zero. Money leaving
-- an account is negative, money arriving positive. A balance is the sum of an account's entries.
CREATE TABLE ledger (
  id          bigserial PRIMARY KEY,
  txn         text NOT NULL,                     -- the entries of one movement share this
  account     text NOT NULL,                     -- 'customer_card', 'mama_put_revenue', 'provider_fees'
  amount_kobo bigint NOT NULL
);
```

**Done when** `payments.sql` exists.

## Step 2: the handler
<!-- bite: 61eb42a7-f723-46a7-8247-115400bee8a8 -->

Create `payments.ts`:

```ts
import { createHmac, timingSafeEqual } from "node:crypto";
import type pg from "pg";

export type ProviderEvent = { id: string; type: "authorized" | "captured" | "refunded" | "failed"; ref: string; amount_kobo: number };
const FEE = 0.015;                                   // the provider keeps 1.5% of each captured payment

// The provider signs every webhook with a secret only it and Mama Put know.
export const signEvent = (body: string, secret: string) => createHmac("sha256", secret).update(body).digest("hex");
export function verify(body: string, signature: string, secret: string) {
  const good = Buffer.from(signEvent(body, secret)), given = Buffer.from(signature);
  return good.length === given.length && timingSafeEqual(good, given);
}

// A payment only moves forward: created → authorized → captured → refunded, or to failed before capture.
// An event that would move it backwards (a late "authorized" after "captured") changes nothing.
const RANK: Record<string, number> = { created: 0, authorized: 1, captured: 2, refunded: 3 };
const allowed = (from: string, to: string) =>
  to === "failed" ? from === "created" || from === "authorized" : from !== "failed" && RANK[to] > RANK[from];

// Write one movement of money. Refuses unless the entries add up to zero, so the ledger can't be unbalanced.
async function post(c: pg.PoolClient, txn: string, entries: [string, number][]) {
  if (entries.reduce((t, [, a]) => t + a, 0) !== 0) throw new Error(`unbalanced: ${txn}`);
  for (const [account, amount] of entries) {
    await c.query("INSERT INTO ledger (txn, account, amount_kobo) VALUES ($1, $2, $3)", [txn, account, amount]);
  }
}

// Apply one webhook: verify it, skip it if seen before, move the payment if the move is allowed, and post the
// money in the same transaction. Returns what happened, for the test and for the logs.
export async function handleWebhook(db: pg.Pool, body: string, signature: string, secret: string) {
  if (!verify(body, signature, secret)) return "rejected: bad signature";
  const e: ProviderEvent = JSON.parse(body);
  const c = await db.connect();
  try {
    await c.query("BEGIN");
    const fresh = await c.query("INSERT INTO provider_events (id) VALUES ($1) ON CONFLICT DO NOTHING", [e.id]);
    if (fresh.rowCount === 0) { await c.query("ROLLBACK"); return "skipped: already applied"; }
    const { rows: [p] } = await c.query("SELECT * FROM payments WHERE ref = $1 FOR UPDATE", [e.ref]);
    if (!p || !allowed(p.status, e.type)) { await c.query("COMMIT"); return `ignored: ${p?.status ?? "unknown"} → ${e.type}`; }
    await c.query("UPDATE payments SET status = $2 WHERE ref = $1", [e.ref, e.type]);
    const fee = Math.round(p.amount_kobo * FEE);
    if (e.type === "captured") {
      await post(c, `capture:${e.ref}`, [["customer_card", -p.amount_kobo], ["mama_put_revenue", p.amount_kobo - fee], ["provider_fees", fee]]);
    } else if (e.type === "refunded") {
      // The customer gets everything back; Mama Put bears the fee, as most providers don't return it.
      await post(c, `refund:${e.ref}`, [["customer_card", p.amount_kobo], ["mama_put_revenue", -p.amount_kobo]]);
    }
    await c.query("COMMIT");
    return `applied: ${p.status} → ${e.type}`;
  } catch (err) {
    await c.query("ROLLBACK");
    throw err;
  } finally {
    c.release();
  }
}

// Compare captured payments with the provider's settlement report for the day, both ways.
export async function reconcile(db: pg.Pool, report: { ref: string; amount_kobo: number }[]) {
  const { rows } = await db.query("SELECT ref, amount_kobo FROM payments WHERE status IN ('captured', 'refunded')");
  const ours = new Map(rows.map((r) => [r.ref, r.amount_kobo]));
  const theirs = new Map(report.map((r) => [r.ref, r.amount_kobo]));
  const problems: string[] = [];
  for (const [ref, amount] of theirs) {
    if (!ours.has(ref)) problems.push(`${ref}: captured at the provider, not here (a missed webhook?)`);
    else if (ours.get(ref) !== amount) problems.push(`${ref}: amount ${ours.get(ref)} here, ${amount} at the provider`);
  }
  for (const ref of ours.keys()) if (!theirs.has(ref)) problems.push(`${ref}: captured here, not at the provider`);
  return problems;
}
```

1. **`verify`** checks the HMAC signature in constant time before the body is trusted.
2. **`provider_events`** records each event id; a repeat inserts nothing and is skipped, as in Event-Driven Architecture 2.
3. **`allowed`** only lets a payment move to a higher rank, so a late event can't undo a newer one.
4. **`post`** refuses entries that don't add up to zero, and the money is posted in the same transaction as the state change.
5. **`reconcile`** compares both ways: in their report and not ours, and in ours and not theirs.

**Done when** `payments.ts` exists.

## Step 3: a forged webhook
<!-- bite: af0bfaf1-b30b-4f1c-914a-71b565370612 -->

Send a "captured" webhook with a made-up signature.

<details><summary>What you should see</summary>

"rejected: bad signature", and the payment still `created`. Without the check, anyone who finds the webhook URL can mark orders paid by sending JSON. Get the secret from the provider's dashboard, keep it in the secret store, and verify against the raw body bytes, before parsing.

</details>

**Done when** the forged webhook changed nothing.

## Step 4: twice, and out of order
<!-- bite: 7a3620a7-bd98-45f5-a52d-bcfe747fffad -->

Send "authorized", "captured", and "captured" again for one payment. For another, send "captured" and then a late "authorized".

<details><summary>What you should see</summary>

The repeat: "skipped: already applied", and revenue ₦29.55 with fees ₦0.45, posted once. Providers retry webhooks until you answer `200`, so repeats are normal, not rare. The late "authorized": "ignored: captured → authorized", and the payment stays `captured`. Order of arrival isn't order of events.

</details>

**Done when** the money moved once and the payment didn't go backwards.

## Step 5: the books balance
<!-- bite: bde835fe-3000-40eb-af09-37ae0dcc0b3d -->

Run 100 payments through: most authorized and captured, every seventh refunded, every tenth failed. Add up the ledger.

<details><summary>What you should see</summary>

The whole ledger sums to 0, and no single movement is unbalanced. Revenue minus refunds, fees and the customers' side all add up. This is the property to assert in tests and to check every night in production: a query that should always return zero. If it doesn't, stop and look before anything else; an unbalanced ledger means money was created or lost by a bug.

</details>

![A captured ₦30 payment as ledger entries: −3,000 kobo from the customer's card, +2,955 to Mama Put's revenue, +45 to provider fees, adding up to zero](../../images/br-ledger.svg)

**Done when** the ledger summed to zero.

## Step 6: reconciling
<!-- bite: c2f3954a-eca2-4d4c-ad9e-6a76e3e2df78 -->

Capture three payments, leave a fourth's webhook "lost", and reconcile against a provider report that has all four, one with a different amount.

<details><summary>What you should see</summary>

Two problems: `pay_d` captured at the provider and not here (a missed webhook: the customer paid, and Mama Put doesn't know, so the order wasn't cooked), and `pay_b` with ₦35 at the provider against ₦30 here. Each needs a person or a fixing job: fetch the payment's real state from the provider's API for the first; investigate the second (a wrong amount sent at checkout, or a currency mistake). Run reconciliation daily, alert on any line, and never "fix" by editing the ledger: post a correcting movement.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py payment-processing/typescript` starts a throwaway PostgreSQL, runs the checks, and checks this page still shows the same code.

**Done when** reconciliation found both problems.

## Where it fails, and what each section adds
<!-- bite: 8904f102-959a-4acd-9b8e-fe7462249b0f -->

1. **Webhooks stop arriving** (the provider is down, or your endpoint returns errors): reconciliation catches it a day later; a job that asks the provider about payments stuck in `authorized` for over an hour catches it in an hour. Section 10's jobs.
2. **Customer pays, then the order fails**: a saga refunds (section 12), posting a refund movement, never deleting the capture.
3. **Two webhooks for one payment at the same moment**: `SELECT … FOR UPDATE` serialises them; the event table catches duplicates. Section 05's locks.
4. **Amounts**: always integers in kobo, never floating-point naira. $0.1 + 0.2 \neq 0.3$ in floating point.
5. **Audit**: the ledger is append-only. Corrections are new entries; no `UPDATE` or `DELETE` touches it, which a database permission can enforce.

## Your turn
<!-- bite: d997724f-e8af-4255-a44f-a90c1e2b062b -->

On your own, without the lab: Mama Put adds a wallet customers can top up and pay from. Write the ledger accounts and the entries for: a ₦50 top-up by card (provider keeps 1.5%), a ₦30 order paid from the wallet, and a ₦30 refund to the wallet. Check each movement sums to zero.

<details><summary>What you should see</summary>

Accounts: `customer_card`, `provider_fees`, `customer_wallet:<id>` (money Mama Put holds for the customer, a liability), `mama_put_revenue`. Top-up of 5,000 kobo: `customer_card` −5,000, `customer_wallet` +5,000, and the fee as a separate movement: `mama_put_revenue` −75, `provider_fees` +75 (Mama Put bears it, so the customer's wallet shows the full ₦50). Order from wallet: `customer_wallet` −3,000, `mama_put_revenue` +3,000. Refund to wallet: `mama_put_revenue` −3,000, `customer_wallet` +3,000. Each sums to zero. The wallet's balance is the sum of its entries; a payment from it must check that sum inside the same transaction, with a lock on the customer, so two orders can't spend the same ₦30.

</details>

**Done when** every movement sums to zero.

## Check your understanding
<!-- bite: 7e623715-7586-438a-a28a-42728edbd764 -->

Try each one before you open the answer.

1. <!-- q: exact id="9ffd96c0" answer="0" -->
   A ledger has recorded thousands of captures and refunds correctly. What's the sum of every entry's amount?

   <details><summary>Answer</summary>

   0. Every movement adds up to zero, so all of them together do too. Any other answer means a bug.

   </details>

2. <!-- q: mcq id="d33af8d2" -->
   A provider sends the same "captured" webhook three times. What should happen?

   - [ ] capture three times
   - [x] apply it once; the event id is recorded, and the repeats are skipped but still answered `200`
   - [ ] reject the repeats with an error
   - [ ] refund two of them

   <details><summary>Answer</summary>

   Answer `200` so the provider stops retrying, and do nothing the second and third time.

   </details>

3. <!-- q: mcq id="c74921b4" -->
   Why are balances worked out from the ledger instead of stored in a column and updated?

   - [ ] it's faster
   - [x] a stored balance can drift from the entries through a bug or a lost update; a sum of entries can't disagree with them
   - [ ] databases can't store money
   - [ ] the provider requires it

   <details><summary>Answer</summary>

   If speed matters, cache the sum, but keep the entries as the truth and check the cache against them.

   </details>

4. <!-- q: mcq id="33cd78d3" -->
   Reconciliation shows a payment captured at the provider and still `authorized` in Mama Put's records. What most likely happened?

   - [ ] the provider made a mistake
   - [x] the "captured" webhook never arrived or failed to apply, so the customer paid and the order may not have been fulfilled
   - [ ] the ledger is unbalanced
   - [ ] the payment was refunded

   <details><summary>Answer</summary>

   Ask the provider's API for its current state, apply it, and find out why the webhook was lost.

   </details>

5. <!-- q: open id="9fae7758" -->
   A teammate proposes storing amounts as `numeric(10,2)` naira and updating `orders.paid_amount` directly on each webhook, "simpler than a ledger". Explain what this loses, using cases from this lesson.

   <details><summary>Answer</summary>

   It loses the history: one column says what's paid now, not how it got there, so a refund, a partial capture, or a fee can't be explained later, and there's no way to prove the books balance. A duplicate webhook would add the amount twice with nothing to show it happened, and a late or out-of-order event can overwrite a newer value. Fees and refunds have nowhere to go, so revenue reports will be wrong by the fees. Reconciliation needs per-payment records of captures and refunds to compare with the provider's report. Decimals in naira aren't wrong in PostgreSQL's `numeric`, but integer kobo avoids rounding everywhere else (JavaScript, JSON, the provider's API, which uses kobo). A ledger is a few more inserts per payment and buys correctness that can be checked with one query.

   </details>

## Before moving on
<!-- bite: 0befb595-9567-49ac-bc71-20bd7954a579 -->

A paid order needs to tell people: a text to the customer, a push to the rider's app, an email receipt. [[backend/16-build-real-systems/03-a-notification-platform/index|A Notification Platform]] designs the system that sends them all, without spamming anyone or waking them at 3 a.m.

## Related
<!-- bite: 4eff40ae-ad67-434a-b17a-426d0ff354b9 -->

- [[backend/15-testing-and-hardening/10-breaking-it-money-and-flaky-networks/index|Breaking It: Money and Flaky Networks]]: idempotent payment requests.
- [[backend/11-system-design/09-event-driven-architecture-2/index|Event-Driven Architecture 2]]: duplicate and out-of-order events.
- [[backend/12-microservices/06-sagas-1/index|Sagas 1]]: refunds as compensations.

## About this lesson
<!-- bite: 869229ff-9ab1-41aa-85a3-933c18d5501f -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 16.
- **Checked (once run):** the lab runs against a throwaway PostgreSQL with `pg` 8.23.1 and asserts: a webhook with a bad signature leaves the payment `created`; a repeated "captured" is skipped, with revenue at 2,955 kobo and fees at 45 posted once; "captured" then "authorized" leaves the payment `captured`; after 100 payments (refunds and failures among them) the ledger sums to 0 with no unbalanced movement; reconciling three captured payments and one with a lost webhook against a report where one amount differs finds exactly those two problems. The design exercise is the learner's own and isn't in the lab.
