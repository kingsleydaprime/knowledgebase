---
id: 2a66e4c3-2316-4ff8-8f0d-8465b1c3bb23
---

# Payments and Webhooks 4: Refunds and a Ledger That Balances

**A ledger is a list of every movement of money, written once and never changed.**

## Before you start
<!-- bite: 1a43ccc9-d1cc-4295-8aff-b01d00c6a97a -->

You should have `settle` and `mark_succeeded` from [[backend/frameworks/axum/05-what-real-products-need/041-payments-and-webhooks-1|Payments and Webhooks 1]], Paystack's webhook from [[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-2|Payments and Webhooks 2]], jobs added inside a transaction and the worker program from [[backend/frameworks/axum/05-what-real-products-need/045-background-jobs-2|Background Jobs 2]], and `SELECT ... FOR UPDATE` from [[backend/frameworks/axum/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]].

After this lesson you will be able to:

1. Record every movement of money as entries that add up to zero, in a ledger nobody edits.
2. Record Paystack's fee on each payment, so the books show what Mama really kept.
3. Refund all or part of a payment, without ever refunding more than was paid, and without sending a refund twice.

## What a ledger is
<!-- bite: fcd9aad2-2c07-4cdf-899f-76c7e0fb048f -->

Ada paid twice for one order. The cold suya needs ₦500 back. And Mama's accountant wants to know how much money Mama Put really kept last week, after Paystack's fees and every refund. Where in our database is that written down? **Each movement is two or more entries, one per account it touches, and the entries of a movement always add up to zero: money leaving an account is negative, money arriving is positive. An account's balance isn't stored anywhere; it's the sum of its entries.** That rule is called **double-entry**, and it's how accountants have kept books for 500 years, because a mistake that loses or invents money shows up as a sum that isn't zero.

This is part 4 of 5 on payments and webhooks. Parts 1 to 3 took money and told our partner; the background-jobs lessons sit between because refunds are sent by a job. This part records where the money goes and sends some of it back. [[backend/frameworks/axum/05-what-real-products-need/048-payments-and-webhooks-5|Payments and Webhooks 5]] checks our books against Paystack's every morning.

## Where we stopped
<!-- bite: 7fb9aeee-8b58-493e-a556-72073f4cd790 -->

Payments and Webhooks 1 left two loose ends, both written as log lines:

1. **Paid twice.** When Ada pays in two tabs, `settle` logs "order paid twice, refund needed", and a person is meant to refund it from Paystack's dashboard.
2. **No fees.** Paystack keeps a fee from every payment. Our `payments` table records ₦3,000 paid, but only about ₦2,855 reaches Mama.

And now staff need to give money back: the wrong dish, food that came cold, a customer who waited an hour. Our `payments` table can say "paid". It can't say "paid ₦3,000, Paystack kept ₦145, then ₦500 went back".

## Think of it like this
<!-- bite: edc6a3f8-912f-45b8-8953-4a3db90bc32b -->

Mama keeps her money in three tins: one for the day's sales, one for what she owes the market association, one for change. When a customer pays ₦3,000, she doesn't just write "₦3,000". She writes where every naira went: ₦2,855 into sales, ₦145 to the association. If she gives ₦500 back for cold suya, she writes that too: ₦500 out of sales, back to the customer.

At the end of the day she adds every line. Money that went in has to equal money that came from somewhere. If her lines don't add up, she knows a line is wrong before she even counts the tins.

**Where the picture stops working.** Mama can cross out a wrong line. We never do: a mistake gets a new line that undoes it, so the history of what happened, mistakes included, is never lost.

## Terms used in this lesson
<!-- bite: d5a0ecff-2d6e-46ce-95a0-e22086ee2c08 -->

1. **Account**: This is one place money can be, such as `customers` (money customers have paid us), `mama_put` (money that is Mama's, held at Paystack until it's paid out to her bank), or `paystack_fees`.
2. **Movement**: This is one event that moves money, such as a capture or a refund. It's made of entries that add up to zero.
3. **Entry**: This is one line of a movement: an account and an amount in kobo, negative for money leaving, positive for money arriving.
4. **Capture**: This is the moment a payment's money really arrives. For Paystack, that's a successful charge.
5. **Refund**: This is money sent back to the customer's card or bank, for all or part of a payment.
6. **Append-only**: This means rows are only ever added, never changed or deleted.

## Step 1: the tables
<!-- bite: 4ff0f343-5e38-48f8-9f77-acdc1800926b -->

`migrations/0012a_ledger_and_refunds.sql`. The lettered name sits it between `0012_job_bookkeeping` and the `0013` migration a later lesson uses, until the subject's migrations are renumbered together:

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

The ledger is append-only. When [[backend/frameworks/axum/08-production/093-production-config-and-docker-2|Production Config and Docker 2]] gives the app its own database user, revoke `UPDATE` and `DELETE` on both ledger tables from it, so even a bug can't rewrite history.

## Step 2: posting a movement
<!-- bite: 96780b13-d830-4c13-be5a-2e579256cfa6 -->

Every movement goes through one function, which refuses anything that doesn't add up. `src/ledger.rs`:

```rust
//! The ledger: every movement of money, written once and never changed.
//! `post` is the only door in, and it works on a caller's connection or transaction.

use sqlx::PgConnection;

use crate::{db::StoreError, money::Kobo};

/// One place money can be. Stored as its snake_case name.
#[derive(Clone, Copy, Debug, PartialEq, Eq, sqlx::Type)]
#[sqlx(type_name = "text", rename_all = "snake_case")]
pub enum Account {
    Customers,
    MamaPut,
    PaystackFees,
}

/// One line of a movement: negative is money leaving, positive is money arriving.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Entry {
    pub account: Account,
    pub amount_kobo: i64,
}

/// Posts a movement on `conn` (a transaction, usually). Returns `false` when this reference
/// was already posted: posting the same movement twice does nothing, like an idempotency key.
pub async fn post(
    conn: &mut PgConnection,
    reference: &str,
    kind: &str,
    order_id: Option<i64>,
    entries: &[Entry],
) -> Result<bool, StoreError> {
    let sum: i64 = entries.iter().map(|e| e.amount_kobo).sum();
    if sum != 0 {
        // A bug in our code, not bad input: made loud, like a query that cannot encode.
        return Err(sqlx::Error::Encode(format!("unbalanced movement {reference}: adds up to {sum}").into()).into());
    }
    let movement_id = sqlx::query_scalar!(
        "INSERT INTO ledger_movements (reference, kind, order_id) VALUES ($1, $2, $3)
          ON CONFLICT (reference) DO NOTHING RETURNING id",
        reference,
        kind,
        order_id,
    )
    .fetch_optional(&mut *conn)
    .await?;
    let Some(movement_id) = movement_id else {
        return Ok(false);
    };
    for entry in entries {
        sqlx::query!(
            "INSERT INTO ledger_entries (movement_id, account, amount_kobo) VALUES ($1, $2, $3)",
            movement_id,
            entry.account,
            entry.amount_kobo,
        )
        .execute(&mut *conn)
        .await?;
    }
    Ok(true)
}

/// The check that should always find nothing: every movement adds up to zero.
pub async fn unbalanced_movements(pool: &sqlx::PgPool) -> Result<Vec<(i64, i64)>, StoreError> {
    let rows = sqlx::query!(
        "SELECT movement_id, sum(amount_kobo) AS \"total!\" FROM ledger_entries
          GROUP BY movement_id HAVING sum(amount_kobo) <> 0"
    )
    .fetch_all(pool)
    .await?;
    Ok(rows.into_iter().map(|r| (r.movement_id, r.total)).collect())
}
```

`post` takes a `&mut PgConnection`, not the pool. A transaction derefs to its connection ([[backend/frameworks/axum/05-what-real-products-need/044-background-jobs-1|Background Jobs 1]]), so it runs inside the caller's transaction: the money is recorded together with the change that moved it, or not at all.

## Step 3: posting the capture
<!-- bite: ac7a5ce5-621b-42cf-b4bb-ba469d46a83f -->

Paystack tells us its fee in the webhook and in the verify answer, as `data.fees`, in kobo. Add `fees: i64` to both response structs in `paystack.rs` (the verify `Transaction` and the webhook `Charge`), and a `fees: Kobo` field to `Seen` in `model.rs`, filled in both places that build one. Use the fee Paystack reports, not one you work out yourself: their prices change, and the reported fee is the one they really took.

Now `mark_succeeded` records the money in the same transaction that marks the payment. It returns a small struct so `settle` learns about the paid-twice refund without a second query:

```rust
/// What `mark_succeeded` did, and the refund it decided on, if any.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Settlement {
    pub outcome: Outcome,
    pub refund_id: Option<i64>,
}
```

```rust
    /// Marks the payment succeeded and its order paid, together, posts the capture (with Paystack's
    /// fee), and — for a second payment on a paid order — decides the refund and queues its job,
    /// all in one transaction. Only the first caller changes anything.
    pub async fn mark_succeeded(&self, reference: &str, fees: Kobo) -> Result<Settlement, StoreError> {
        let mut tx = self.pool.begin().await?;
        let settled = sqlx::query!(
            "UPDATE payments SET status = 'succeeded', settled_at = now(), fees_kobo = $2
              WHERE reference = $1 AND status = 'started'
              RETURNING id, order_id, amount_kobo",
            reference,
            fees.0 as i32,
        )
        .fetch_optional(&mut *tx)
        .await?;
        let Some(settled) = settled else {
            return Ok(Settlement { outcome: Outcome::AlreadySettled, refund_id: None });
        };

        // The money really arrived, fee and all: customers paid, Mama kept the rest, Paystack its cut.
        ledger::post(
            &mut tx,
            &format!("capture:{reference}"),
            "capture",
            Some(settled.order_id),
            &[
                Entry { account: Account::Customers, amount_kobo: -settled.amount_kobo },
                Entry { account: Account::MamaPut, amount_kobo: settled.amount_kobo - fees.0 },
                Entry { account: Account::PaystackFees, amount_kobo: fees.0 },
            ],
        )
        .await?;

        let paid = sqlx::query!("UPDATE orders SET paid_at = now() WHERE id = $1 AND paid_at IS NULL", settled.order_id)
            .execute(&mut *tx)
            .await?
            .rows_affected();
        if paid == 1 {
            tx.commit().await?;
            return Ok(Settlement { outcome: Outcome::Paid, refund_id: None });
        }

        // Paid twice: Ada's money really did arrive twice, so both captures stand.
        // The refund is decided here, in this transaction, and its job queued with it:
        // a crash after this commit can lose neither.
        let refund = sqlx::query_scalar!(
            "INSERT INTO refunds (payment_id, amount_kobo, reason) VALUES ($1, $2, 'paid-twice')
              ON CONFLICT (payment_id) WHERE reason = 'paid-twice' DO NOTHING RETURNING id",
            settled.id,
            settled.amount_kobo as i32,
        )
        .fetch_optional(&mut *tx)
        .await?;
        if let Some(refund_id) = refund {
            jobs::add(&mut tx, &RequestRefund { refund_id }).await?;
        }
        tx.commit().await?;
        Ok(Settlement { outcome: Outcome::OrderWasAlreadyPaid, refund_id: refund })
    }
```

Two things changed from [[backend/frameworks/axum/05-what-real-products-need/041-payments-and-webhooks-1|Payments and Webhooks 1]], and both matter:

1. **The second payment is captured too.** Pretending the second payment didn't happen would make our books disagree with Paystack's. Part 5 will catch exactly that.
2. **The refund is decided in the same transaction.** The old log line (and its `tracing::error!` in `settle`, now gone) becomes a `refunds` row and a queued job. If the app crashes a moment later, both are still there.

`settle` passes the fee and returns the same `Outcome` words as before, so anything checking its answer for `Paid` keeps working:

```rust
        let settled = self.store.mark_succeeded(reference, seen.fees).await?;
        Ok(settled.outcome)
```

## Seeing the ledger
<!-- bite: 095889b9-2039-42ee-8ce5-d62f94edc968 -->

Order 42 for ₦3,000, paid, then refunded in full. Paystack's fee was ₦145 (1.5% plus ₦100, its local-card price when this was written).

![Order 42, N3,000, paid then refunded, in the ledger: the capture moves -300,000 kobo from customers, +285,500 to mama_put and +14,500 to paystack_fees; the refund moves +300,000 back to customers and -300,000 from mama_put; each movement adds up to zero, and mama_put ends at -14,500: the refund cost N145](../../../images/ax-ledger.svg)

Look at where `mama_put` ends: −14,500 kobo. Paystack keeps its fee when you refund, so a refunded order costs Mama ₦145. The ledger shows that without anyone having to remember it. (Check this against your own Paystack statement: fee rules differ by country and payment method.)

## Step 4: asking for a refund
<!-- bite: 27de931d-500a-4724-a2c8-4244caeb4293 -->

Staff refund with a new route, `POST /v2/payments/{reference}/refunds`, behind a new policy action for staff. The policy grows the way [[backend/frameworks/axum/04-who-can-do-what/033-authorization-1|Authorization 1]] taught: a marker type, an `Action` variant, and one `match` arm:

```rust
pub struct PaymentsRefund;

impl Permission for PaymentsRefund {
    const ACTION: Action = Action::PaymentsRefund;
}
```

```rust
        Action::PaymentsRefund => staff,
```

The `match` in `allows` must cover every action, so adding the variant without deciding who may refund the money does not compile.

The rule that matters: **never refund more than was paid**, counting every earlier refund that hasn't failed. Two staff refunding the same payment at the same moment is the lost-update race from [[backend/frameworks/axum/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]] again. So the store locks the payment row first. `src/payments/refunds.rs`:

```rust
//! Refunds: asking for one (staff), sending it (a job), and Paystack's answer (a webhook).

use serde::{Deserialize, Serialize};
use sqlx::{PgConnection, PgPool};

use super::store::PgPaymentStore;
use crate::{
    db::StoreError,
    jobs::{Failure, Job, Ran, hopeless},
    ledger::{self, Account, Entry},
    money::Kobo,
    payments::provider::{Provider, ProviderError},
};

/// Sending one refund to Paystack. Lives here, with the store it drives, like `SendReceipt`.
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct RequestRefund {
    pub refund_id: i64,
}

impl Job for RequestRefund {
    const QUEUE: &'static str = "refunds";
    const MAX_ATTEMPTS: usize = 3;

    fn key(&self) -> String {
        format!("refund-{}", self.refund_id)
    }
}

/// What asking for a refund decided.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum RefundAsk {
    Requested(i64),
    NotFound,
    NotPaid,
    TooMuch { left: Kobo },
}
```

```rust
    /// Decides a staff refund under a lock on the payment row, and queues its job in the same
    /// transaction. What is left is what was paid, less every refund that has not failed.
    pub async fn request(&self, reference: &str, amount: Kobo, staff_id: i64) -> Result<RefundAsk, StoreError> {
        let mut tx = self.pool.begin().await?;
        let Some(payment) = sqlx::query!(
            "SELECT id, amount_kobo, status FROM payments WHERE reference = $1 FOR UPDATE",
            reference,
        )
        .fetch_optional(&mut *tx)
        .await?
        else {
            return Ok(RefundAsk::NotFound);
        };
        if payment.status != "succeeded" {
            return Ok(RefundAsk::NotPaid);
        }
        let taken: i64 = sqlx::query_scalar!(
            "SELECT coalesce(sum(amount_kobo), 0) FROM refunds WHERE payment_id = $1 AND status <> 'failed'",
            payment.id,
        )
        .fetch_one(&mut *tx)
        .await?;
        if taken + amount.0 > payment.amount_kobo {
            return Ok(RefundAsk::TooMuch { left: Kobo(payment.amount_kobo - taken) });
        }
        let refund_id = sqlx::query_scalar!(
            "INSERT INTO refunds (payment_id, amount_kobo, reason, requested_by) VALUES ($1, $2, 'staff', $3) RETURNING id",
            payment.id,
            amount.0 as i32,
            staff_id,
        )
        .fetch_one(&mut *tx)
        .await?;
        // Queued here, inside the transaction: in Express the queue is Redis, so this add sits
        // outside the commit and a sweeper must re-find lost refunds. Ours is Postgres, so the
        // row and the job commit together or not at all — no sweeper needed.
        jobs::add(&mut tx, &RequestRefund { refund_id }).await?;
        tx.commit().await?;
        Ok(RefundAsk::Requested(refund_id))
    }
```

The handler (`Can<PaymentsRefund>`, `State` for the payments service, `ValidatedJson` for `{ "amountKobo": 50000 }`) turns `NotFound` into 404 `payment-not-found`, `NotPaid` into 409 `payment-not-succeeded`, and `TooMuch` into 422 `refund-too-large` naming what is left. On `Requested` it answers `202 Accepted`: the refund is on its way, not done. The route joins the payments router, so it gets [[backend/frameworks/axum/04-who-can-do-what/038-idempotency-2|Idempotency 2]]' middleware like the checkout: a double tap on "Refund" with the same key makes one refund — and even without a key, the lock and the sum above refuse a second one past what was paid.

## Step 5: sending a refund to Paystack
<!-- bite: 5d878a2f-3d56-4618-8ff5-915bf6230e8c -->

`Provider` gains a method, and `Paystack` gets its body. `answer()` learns one distinction on the way: a 4xx is Paystack *saying no* (`Refused`), while a 5xx or a timeout is something going wrong on the way (`Unreachable`). Both are still 502s for Ada; for refunds, they mean opposite things.

```rust
    /// Asks the payment company to send money back. Returns its refund id, as text.
    async fn refund(&self, reference: &str, amount: Kobo) -> Result<String, ProviderError> {
        let body = json!({"transaction": reference, "amount": amount.0});
        let sent = self.client.post(self.url(&["refund"])).bearer_auth(&self.secret_key).json(&body).send().await;
        let done: Refunded = Self::answer(sent).await?;
        Ok(done.id.to_string())
    }
```

with `#[derive(Deserialize)] struct Refunded { id: i64 }` beside the other answer types. The job, in `refunds.rs`:

```rust
/// Sends one refund. Marked `sending` BEFORE Paystack is called: a run with no answer is
/// hopeless (killed, never retried), because Paystack may or may not have the refund.
pub async fn request_refund(store: &PgRefundStore, provider: &dyn Provider, refund_id: i64) -> Result<Ran, Failure> {
    let Some(charge) = store.start_sending(refund_id).await? else {
        return Ok(Ran::Skipped); // already sending, sent, or gone: only one run ever gets here
    };
    match provider.refund(&charge.reference, charge.amount).await {
        Ok(provider_refund_id) => {
            store.mark_pending(refund_id, &provider_refund_id).await?;
            Ok(Ran::Done)
        }
        Err(ProviderError::Refused(_)) => {
            store.mark_failed(refund_id, "Paystack refused the refund").await?;
            Ok(Ran::Done)
        }
        Err(e) => Err(hopeless(format!("refund {refund_id} unknown: check Paystack before doing anything ({e})"))),
    }
}
```

`start_sending` is a conditional `UPDATE ... SET status = 'sending' WHERE id = $1 AND status = 'requested'`, returning the payment's reference and the refund's amount (one join). Only one run ever gets past it.

The worker grows one registration, and `Deps` gains the refund store and a clone of the provider it already builds:

```rust
        .register({
            let (deps, me) = (deps.clone(), me.clone());
            move |_| {
                WorkerBuilder::new(format!("refunds-{me}"))
                    .backend(jobs::storage::<RequestRefund>(&deps.pool))
                    .retry(retries::<RequestRefund>())
                    .data(deps.clone())
                    .build(refund)
            }
        })
```

### Which way to be wrong

[[backend/frameworks/axum/05-what-real-products-need/044-background-jobs-1|Background Jobs 1]] asked of every job: *what if it runs twice?* For receipts, we chose "send, then mark", because two receipts are better than none. For refunds, the answer flips.

1. **Mark, then send** (what we do): a crash or a timeout in between leaves the refund in `sending`. Ada gets her money a little late, after a person checks Paystack's dashboard and either marks it `pending` or puts it back to `requested`.
2. **Send, then mark**: a crash in between means a retry sends it again. For a partial refund Paystack would happily accept the second one. Mama pays twice.

Late money is a phone call. Money sent twice may never come back. So a refund is marked *before* it's sent, and a run with no answer isn't retried — it comes back `hopeless`, so apalis marks the job `Killed` on its first try. [[backend/frameworks/axum/05-what-real-products-need/048-payments-and-webhooks-5|Payments and Webhooks 5]]' reconciliation lists every refund stuck in `sending`, so none is forgotten.

Note what did *not* need a sweeper: both refund paths (paid-twice in step 3, staff in step 4) queue the job inside the deciding transaction, because our queue is Postgres. The Express version, whose queue is Redis, adds a sweeper for refunds left `requested` by a crash between commit and queueing. Same race, closed by the table this subject chose in [[backend/frameworks/axum/05-what-real-products-need/044-background-jobs-1|Background Jobs 1]].

## Step 6: Paystack's answer
<!-- bite: d5c7a2de-d75a-4e9a-8595-20c2b78a3dbc -->

A refund takes time: Paystack accepts it as `pending`, and later sends a webhook, `refund.processed` (or `refund.failed`). In `webhook.rs`, beside `charge.success`:

```rust
    if event.event == "refund.processed" || event.event == "refund.failed" {
        let refund: RefundCharge = serde_json::from_value(event.data).map_err(|_| bad_body())?;
        if event.event == "refund.processed" {
            // Our job may not have saved Paystack's refund id yet. 503 asks Paystack to send it again later.
            return match payments.mark_refund_processed(&refund.id.to_string()).await? {
                RefundOutcome::Unknown => Err(ApiError::new(
                    StatusCode::SERVICE_UNAVAILABLE,
                    "refund-not-known-yet",
                    "Refund not here yet",
                    "We do not know this refund yet. Please send it again later.",
                )),
                _ => Ok(StatusCode::OK),
            };
        }
        payments.mark_refund_failed(&refund.id.to_string()).await?;
        return Ok(StatusCode::OK);
    }
```

`mark_refund_processed` changes the refund and posts the money in one transaction:

```rust
    /// Paystack says the refund is done: mark it and post the money, together. Only from
    /// `sending` or `pending`, so a second webhook changes nothing (and the movement's
    /// reference, `refund:<id>`, refuses a second posting anyway).
    pub async fn mark_processed(&self, provider_refund_id: &str) -> Result<RefundOutcome, StoreError> {
        let mut tx = self.pool.begin().await?;
        let updated = sqlx::query!(
            "UPDATE refunds r SET status = 'processed'
              FROM payments p
              WHERE r.provider_refund_id = $1 AND r.status IN ('sending', 'pending') AND p.id = r.payment_id
              RETURNING r.id, r.amount_kobo, p.order_id",
            provider_refund_id,
        )
        .fetch_optional(&mut *tx)
        .await?;
        let Some(done) = updated else {
            let known = sqlx::query_scalar!(
                "SELECT EXISTS(SELECT 1 FROM refunds WHERE provider_refund_id = $1)",
                provider_refund_id,
            )
            .fetch_one(&mut *tx)
            .await?;
            return Ok(if known { RefundOutcome::AlreadyProcessed } else { RefundOutcome::Unknown });
        };
        ledger::post(
            &mut tx,
            &format!("refund:{}", done.id),
            "refund",
            Some(done.order_id),
            &[
                Entry { account: Account::Customers, amount_kobo: i64::from(done.amount_kobo) },
                Entry { account: Account::MamaPut, amount_kobo: -i64::from(done.amount_kobo) },
            ],
        )
        .await?;
        tx.commit().await?;
        Ok(RefundOutcome::Processed)
    }
```

The money is posted when the refund is **processed**, not when it's asked for. Until Paystack says it's done, the money hasn't moved.

The 503 handles a real race: Paystack can finish a refund and send the webhook before our job has stored `provider_refund_id`. Answering 503 tells Paystack to try again later, the same way [[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-2|Payments and Webhooks 2]]' webhook asks for a retry when something on our side isn't ready.

`PaymentService` gains the refund store as a field (built in `main`, in the worker's `Deps`, and in `TestApp`, one line each) and two small delegating methods, `mark_refund_processed` and `mark_refund_failed` — the webhook handler still only talks to the service.

## Seeing a refund's life
<!-- bite: 37e8a975-4d37-4504-ba79-e572c8c2fb10 -->

Every state a refund can be in, and what moves it on.

![A refund's life: requested in the same transaction as the decision; a job moves it to sending before calling Paystack; Paystack accepts (pending) or refuses (failed); a timeout leaves it in sending for a person; refund.processed marks it processed and posts the ledger movement](../../../images/ax-refund-states.svg)

## Step 7: reading the books
<!-- bite: 55795d28-c504-4dbd-9ce6-5ea413af25ec -->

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

And the check that should always find nothing, because every movement adds up to zero — `ledger::unbalanced_movements` above, or by hand:

```sql
SELECT movement_id, sum(amount_kobo) FROM ledger_entries GROUP BY movement_id HAVING sum(amount_kobo) <> 0;
```

If that ever returns a row, money was created or lost by a bug. Stop and look. [[backend/frameworks/axum/05-what-real-products-need/048-payments-and-webhooks-5|Payments and Webhooks 5]] runs it every morning.

## Step 8: testing it
<!-- bite: 54c4f2e7-04ad-4d41-bc14-998d23c6d256 -->

`tests/refunds.rs`, on the real database like the payment tests:

1. `post` refuses an unbalanced movement (the `Encode` error), and posting the same reference twice returns `false` the second time with one movement in the table.
2. Settling a ₦3,000 payment with a ₦145 fee posts the capture: balances are `customers` −300,000, `mama_put` +285,500, `paystack_fees` +14,500.
3. Paying one order in two tabs creates exactly one `paid-twice` refund and one queued job — the partial unique index and the guarded payment update together.
4. A staff refund of more than is left asks `TooMuch` (422 through the route); a failed earlier refund does not count against what is left.
5. The refund job against a provider fake that times out: the refund stays `sending`, the work returns `hopeless`, and nothing is posted. Against one that answers: `pending`, then `refund.processed` posts the movement once, however many times the webhook is sent.

The fake provider needs a `refund` answer too: `TestApp`'s `FakePaystack` gains one field, a `Mutex<Option<Result<String, ProviderError>>>` defaulting to `Ok("fake-refund-1")`, and `refund` reads it. `Provider` is not `Clone`, so the fake answers with a freshly made error each call — `ProviderError` is an enum of strings, easy to rebuild.

## The Rust in this lesson
<!-- bite: 17421f0c-4b09-4b5e-aef7-faa1aec272e2 -->

1. **An enum stored as text**, `#[sqlx(type_name = "text", rename_all = "snake_case")]` on `Account`: the same pattern as `PaymentStatus`, with `snake_case` turning `MamaPut` into `mama_put`.
2. **`entries.iter().map(|e| e.amount_kobo).sum::<i64>()`**: Walk the entries carrying a running total — the `0` a fold starts from is the start, here written by `sum`.
3. **A `&mut PgConnection` parameter**: A transaction derefs to its connection, so one function can post on a pool connection or inside any caller's transaction.
4. **`let Some(x) = ... else { ... }` to leave early**: The insert that posted nothing (conflict) and the update that matched nothing both say so in one pattern.
5. **Marker permissions**, `Can<PaymentsRefund>`: A handler that takes one cannot run for anyone without the permission — the [[backend/frameworks/axum/04-who-can-do-what/033-authorization-1|Authorization 1]] extractor, reused.

## Your project so far
<!-- bite: 32f24f1a-4d5e-4ed5-979e-89a7f678551e -->

```text
mama-put/
├── migrations/
│   └── 0012a_ledger_and_refunds.sql ← NEW: ledger_movements, ledger_entries, refunds (partial index), payments.fees_kobo
├── src/
│   ├── ledger.rs                   ← NEW: post() refuses unbalanced movements, posts each reference once; unbalanced_movements
│   ├── auth/policy.rs              ← NEW action: PaymentsRefund (staff)
│   ├── bin/worker.rs               ← the refunds worker registered; Deps gains the refund store and provider
│   └── payments/
│       ├── model.rs                ← Seen.fees; Settlement (outcome + refund_id)
│       ├── paystack.rs             ← fees in both schemas; refund(); 4xx refused vs 5xx unreachable in answer()
│       ├── store.rs                ← mark_succeeded(reference, fees): posts the capture; paid twice inserts the refund and queues its job
│       ├── refunds.rs              ← NEW: PgRefundStore request (FOR UPDATE), start_sending, mark_pending/failed/processed; RequestRefund job and its work
│       ├── service.rs              ← settle passes the fee; mark_refund_processed/failed delegate
│       ├── handlers.rs             ← POST /v2/payments/{reference}/refunds (staff, idempotent, 202)
│       └── webhook.rs              ← refund.processed (503 while unknown), refund.failed
└── tests/
    ├── common/mod.rs               ← FakePaystack gains a refund answer
    └── refunds.rs                  ← NEW: ledger postings, paid-twice once, too-much, the job's no-answer, processed posts once
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 7fe3ce9b-d01d-4bd9-bf6c-e4736c724294 -->

1. **Storing balances.** They drift from the entries. Work them out with `sum`.
2. **Editing or deleting ledger rows to fix a mistake.** Post a correcting movement instead, so the history stays true.
3. **Working out the fee yourself.** Prices change. Record the fee the provider reports.
4. **Retrying a refund that got no answer.** It may already be on its way. Mark it before sending, and let a person check.
5. **Posting a refund when it's asked for.** The money hasn't moved yet. Post when the provider says it's processed.

## Check your understanding
<!-- bite: d22ef3a6-3f5c-47d0-b545-0aa33c2757db -->

Try each one before you open the answer.

1. <!-- q: open id="52f406f6" -->
   A ₦2,000 order (200,000 kobo) is paid, and Paystack reports a fee of 3,000 kobo. Write the capture movement's three entries, and check they add up to zero.

   <details><summary>Answer</summary>

   `customers` −200,000, `mama_put` +197,000, `paystack_fees` +3,000. Then −200,000 + 197,000 + 3,000 = 0.

   </details>

2. <!-- q: mcq id="1e31d52c" -->
   Why does the ledger have no `balance` column?

   - [x] A stored balance can drift from the entries; a sum of the entries can't
   - [ ] Postgres can't store negative numbers in a balance
   - [ ] Balances are kept in Redis instead
   - [ ] Paystack sends the balance in every webhook

   <details><summary>Answer</summary>

   If a bug updates one and not the other, a stored balance disagrees with the entries and you can't tell which is right. Working the balance out from the entries means it can never disagree with them.

   </details>

3. <!-- q: open id="8cd5a5c9" -->
   A payment of 300,000 kobo already has a processed refund of 100,000 and a failed refund of 50,000. A member of staff asks for a refund of 250,000. What does `request` return, and why?

   <details><summary>Answer</summary>

   `TooMuch { left: 200,000 }`. Failed refunds don't count, so 100,000 has been taken, and 100,000 + 250,000 = 350,000 is more than the 300,000 paid.

   </details>

4. <!-- q: mcq id="3872b3a1" -->
   The refund job marks a refund `sending`, calls Paystack, and the call times out. What does the job do?

   - [x] Leaves it in `sending` and doesn't retry (hopeless), so a person checks Paystack
   - [ ] Retries at once, since a timeout means Paystack never got it
   - [ ] Marks it `failed` and asks staff to try again
   - [ ] Posts the refund to the ledger, since it probably worked

   <details><summary>Answer</summary>

   A timeout says nothing about whether Paystack accepted it. A retry could send the money twice, and a partial refund would be accepted again. So the job stops, the refund stays in `sending`, and part 5's report lists it until a person checks.

   </details>

5. <!-- q: open id="b41194c3" -->
   Order 42 was paid (₦3,000, fee ₦145) and later refunded in full. What is the `mama_put` account's total for this order, in kobo, and what does it mean?

   <details><summary>Answer</summary>

   285,500 − 300,000 = −14,500 kobo. Paystack kept its ₦145 fee when the money went back, so the refunded order cost Mama ₦145.

   </details>

6. <!-- q: gap id="bd24c4c1" answers="processed|refund.processed" -->
   A refund's money is posted to the ledger when Paystack says the refund is ___, not when staff ask for it.

   <details><summary>Answer</summary>

   Processed. Until the `refund.processed` webhook arrives, the money hasn't moved, so the ledger doesn't say it has.

   </details>

## Practice
<!-- bite: 914b8489-6deb-4bca-8410-c517853eb047 -->

1. Add the migration, `ledger.rs`, the fee in both Paystack schemas, and the capture in `mark_succeeded`.
2. Add the refunds store, route, job and the two refund webhooks.
3. With Paystack's test keys, pay for an order, refund ₦500 of it, then try to refund more than is left.

**Done when** the balance query shows the fee in `paystack_fees`; the ₦500 refund is `processed` with a matching ledger movement; the too-large refund gets `422 refund-too-large`; paying one order twice creates exactly one `paid-twice` refund; and the "should find nothing" query finds nothing.

## Before moving on
<!-- bite: 9f40f256-61f2-43fb-93e8-6e48d8f2faf4 -->

Every naira now has a trail: in from the customer, out to Paystack's fees, back to the customer when something went wrong. The books balance by construction, and a refund can't go out twice.

But it's all *our* side of the story. What if a webhook never arrived and a customer paid without us knowing? What if Paystack collected a different amount from the one we asked for? Our ledger would balance perfectly and still be wrong.

**Next:** [[backend/frameworks/axum/05-what-real-products-need/048-payments-and-webhooks-5|Payments and Webhooks 5]]. Reconciling with Paystack every morning: comparing our books with Paystack's, one Lagos day at a time.

## Related
<!-- bite: 5f45f320-f7a3-4499-847d-08e4d5df16d6 -->

- [[backend/16-build-real-systems/02-payment-processing/index|Payment Processing]]: a double-entry ledger and reconciliation, built from scratch
- [[backend/frameworks/axum/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]]: the `FOR UPDATE` that keeps two refunds from overspending a payment
- [[backend/frameworks/axum/05-what-real-products-need/046-background-jobs-3|Previous: Background Jobs 3]]

## About this lesson
<!-- bite: aa46f72f-e1bb-4970-bb6a-aa33d00059c7 -->

- **Not run yet:** written from the [[backend/frameworks/express/05-what-real-products-need/042-payments-and-webhooks-4|Express version]] in Rust on 2026-12-12, without running the code. Listed in the live-runs checks for this batch.
- **Level:** Advanced. Lesson 47, part 4 of 5 on payments and webhooks, in [[backend/frameworks/axum/index|Axum]]. Covers double-entry ledgers (movements, entries, append-only) through one `post` on the caller's transaction, recording Paystack's reported fee in the capture, the paid-twice refund decided and queued inside `mark_succeeded`'s transaction, staff refunds guarded by `FOR UPDATE` and a `Can<PaymentsRefund>` permission, refunds marked sending before they are sent (a no-answer is `hopeless`, never retried), `refund.processed` posting only when Paystack says done (503 while the id is unknown), reading balances and the kept-that-day query, and tests for all of it. Migration `0012a` sits between `0012` and `0013` until the subject's migrations are renumbered together.
- **Written:** added on 2026-12-10 as a stub from the missing Mama Put steps; written 2026-12-12 from the Express version, adapted to Axum's state after [[backend/frameworks/axum/05-what-real-products-need/046-background-jobs-3|Background Jobs 3]] (jobs ride in the Postgres transaction, so no sweeper; `answer()` tells 4xx refusals from 5xx let-downs).