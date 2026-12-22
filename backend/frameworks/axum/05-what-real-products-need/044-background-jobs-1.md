---
id: 8c176a9e-ab09-4ea8-93fb-b6b1c126cdfe
---

# Background Jobs and Queues 1: Queues and a Worker

**A background job is work the server writes down to do later, instead of doing it while the customer waits: sending a receipt, shrinking a photo, checking on a payment.**

## Before you start
<!-- bite: 989698db-26bf-4c90-8e74-8ba6afb1ebab -->

You should have:

1. Finished [[backend/frameworks/axum/05-what-real-products-need/043-payments-and-webhooks-3|Payments and Webhooks 3]], so payments settle through `settle`, Okada Riders gets webhooks, and `cargo test` passes.

After this lesson you will be able to:

1. Decide which work belongs in a request and which belongs in a job.
2. Keep the queue in PostgreSQL, so a job is added in the same transaction as the change it is about.
3. Add jobs through one door: a `Job` trait, keys of our own choosing, tiny data, and a savepoint around the insert.
4. Write each job's work as a plain function that is safe to run twice — and hopeless when no retry can help.

## What a background job is
<!-- bite: fc17ba2a-2caf-4f37-93ed-7a52edd12a4f -->

The webhook sender works: a loop, a table, a lease. But Mama now wants a receipt email after every payment, a reminder to anyone who hasn't paid in 15 minutes, a thumbnail for every dish photo, and an hourly check on payments nobody heard back about. Five more little loops, each with its own bugs? How does work nobody is waiting for get done later — safely, however many times it runs, and together with the change it belongs to? **A queue is where those jobs wait, and a worker is a separate program that takes them one by one and does them, trying again when something fails.** In this subject the jobs wait in PostgreSQL, the database we already have, so a job can be added in the same transaction as the change it's about. A payment and its receipt job are saved together, or not at all.

This is part 1 of 3 on background jobs. Here: what belongs in a job, why the queue lives in Postgres, the one door into it, and the work itself as plain functions. [[backend/frameworks/axum/05-what-real-products-need/045-background-jobs-2|Background Jobs 2]] adds the jobs inside their transactions and builds the worker program; [[backend/frameworks/axum/05-what-real-products-need/046-background-jobs-3|Background Jobs 3]] runs them later and on a timetable, stops them politely, and tests them.

## What to install
<!-- bite: af5ba6c4-6b7f-45dd-979e-5827de8a92a6 -->

```bash
cargo add apalis apalis-postgres
cargo add apalis-cron --no-default-features --features jiff,serde
cargo add jiff-cron
cargo add image --no-default-features --features jpeg,png,webp
```

1. **`apalis`** is a job library for Rust. Its workers are built from **Tower** layers, the same `tower` as Axum's middleware: concurrency limits, retries and timeouts are the layers you already know, put around a job instead of a request.
2. **`apalis-postgres`** keeps the jobs in PostgreSQL, in tables of its own in a schema called `apalis`. It needs the `hstore` extension, which it adds itself.
3. **`apalis-cron`** runs things on a timetable (step 8). The `jiff` feature reads the timetable with jiff, which we already use for time. **`jiff-cron`** is the crate it uses for that; we name its `TimeZone` type ourselves. (It uses an older jiff, 0.2, so the project now has two versions of jiff. That's allowed in Rust, and harmless here: the timetable's time zone is the only place they meet.)
4. **`image`** decodes and encodes pictures, for the photo job (step 4). Only the formats we accept are turned on, so it builds faster.

Decoding photos without optimisation is very slow, and `cargo build` doesn't optimise by default. Add this to the end of `Cargo.toml`, and those crates alone are built optimised, even while you develop:

```toml
# Resizing photos is slow without optimisation, even while developing. Optimise just those crates.
[profile.dev.package.image]
opt-level = 3
[profile.dev.package.zune-jpeg]
opt-level = 3
[profile.dev.package.png]
opt-level = 3
```

The photo test went from 11 seconds to under 2.

There's no new server to start. That's the point of the next two steps.

## Where we stopped
<!-- bite: de4dd57b-0892-4965-8820-c9b17fc23fd5 -->

At the end of [[backend/frameworks/axum/05-what-real-products-need/043-payments-and-webhooks-3|Payments and Webhooks 3]] we had built, without saying so, a little job queue: the `webhook_deliveries` table, a task that wakes every 5 seconds, a lease so two servers don't send the same webhook, backoff with jitter.

It works. But look at what's coming:

1. **Receipts.** When a payment succeeds, Ada should get an email.
2. **Reminders.** If Ada orders and doesn't pay within 15 minutes, a nudge.
3. **Photos.** [[backend/frameworks/axum/04-who-can-do-what/036-security-2|Security 2]] checked uploaded photos by their bytes. Real systems also re-encode every photo and make a small copy for lists. That's a second or two of hard work per photo.
4. **The safety net.** [[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-2|Payments and Webhooks 2]] promised an hourly check on payments still `started`, in case a webhook never arrived.
5. **Cleaning up.** [[backend/frameworks/axum/04-who-can-do-what/037-idempotency-1|Idempotency 1]] promised that old idempotency keys would be deleted after a day.

Write a table, a loop and a lease for each, and you have five little queues, each with its own bugs. Time for a real one.

## Think of it like this
<!-- bite: 054f94aa-9478-4dc4-8211-e686c9a9b293 -->

At Mama Put, the person who takes your order isn't the person who cooks it. The waiter writes your order on a slip and pins it to the board in the kitchen. Then he's free to take the next customer's order.

The cooks take slips off the board, one at a time, and cook. If there's a rush, Mama calls in another cook, and two people take slips off the same board. If a cook burns a pot, he puts the slip back up and tries again.

The board is the queue. Each slip is a job. The cooks are workers. And the waiter, who just pins slips up and moves on, is our API.

**Where the picture stops working.** At Mama Put, the waiter writes the slip and the order in the same book, at the same moment, so they can't disagree. In software they usually live in two different places, and a crash between writing one and the other loses a job, or makes one for nothing. Keeping both in one database is how we get Mama's book back.

## Terms used in this lesson
<!-- bite: 8c079ae6-b8d1-4d7b-93d3-e852cc5cd2ea -->

1. **Job**: This is also called a **task**. It's one piece of work to do later, with a kind and a little data, like `receipts` with `{"paymentId": 17}`.
2. **Queue**: This is where jobs wait. Ours is a table in Postgres, and each kind of job has its own queue.
3. **Producer**: This is the code that adds jobs. Our API is a producer.
4. **Worker**: This is the code that takes jobs from a queue and runs them. Ours is its own program, `src/bin/worker.rs`, separate from the web server.
5. **Concurrency**: This is how many jobs one worker runs at the same time.
6. **`LISTEN` and `NOTIFY`**: These are Postgres's way of sending a message to whoever is listening, the moment a transaction commits. Workers listen, so they hear about a new job at once instead of checking the table over and over.

(Retry and backoff, and the killed job, are [[backend/frameworks/axum/05-what-real-products-need/045-background-jobs-2|Background Jobs 2]]' Terms; delayed and scheduled jobs are [[backend/frameworks/axum/05-what-real-products-need/046-background-jobs-3|Background Jobs 3]]'.)

## Step 1: what goes in a job?
<!-- bite: 46897c1c-eda4-45bf-9ffe-bdfbd3687bed -->

Ask one question about every piece of work in a request: **does the customer need the result in this answer?**

| Work | Needs it now? | Where it goes |
|---|---|---|
| Check the order, take the plates, write the row | Yes: the answer says "order placed" | In the request |
| Mark the payment paid (from the webhook) | Yes: it *is* the webhook's job | In the request |
| Send the receipt email | No | A job |
| Nudge Ada if she hasn't paid in 15 minutes | No: it's for later | A delayed job |
| Re-encode a photo and make a thumbnail | No: show the original until it's done | A job |
| Check payments stuck in `started` | Nobody asked; it's on a timer | A scheduled job |

Two more signs something should be a job:

1. **It talks to a service that can be slow or down.** Email providers, partners' servers. You don't want their bad day to become your customer's error.
2. **It's heavy.** Resizing an image keeps a CPU core busy for a second or more. Tokio runs every request on a few shared threads, and [[backend/frameworks/axum/02-the-core-backend/002-what-axum-is-and-a-first-server|Your First Axum Server]] warned that blocking one of them stalls every request waiting behind it. `spawn_blocking` moves the work to a thread of its own, but on a two-core server twenty photos at once still slow everything down. Heavy work belongs in a program you can size and count separately.

And one sign it should **not** be a job: if the work failing must make the request fail. "Take the plates" can't be a job, because if it fails, Ada must hear "sorry, finished", not "order placed".

## Step 2: why the jobs live in Postgres
<!-- bite: d308ca7c-a547-45bf-855d-896f7161476d -->

Most job systems keep their queue in Redis, a very fast in-memory database. The net/http and Express versions of this lesson do. So why not here?

Picture the receipt. The payment is marked paid in Postgres, and then the receipt job is added to Redis. Two different databases. If the app crashes between those two lines, or Redis is down for a moment, the payment is paid and the receipt job never exists. Nothing will ever send it. There's no transaction that covers both Postgres and Redis, so those lessons need a **sweeper**: a job every 10 minutes that looks for paid payments with no receipt and queues them again.

With the jobs in Postgres, that gap isn't there. The payment, the order and the receipt job are written in **one transaction**. If anything fails, all three roll back, and Paystack's retry starts again from nothing. If it commits, all three are there. No sweeper needed.

The cost: Postgres can't hand out jobs as fast as Redis. A Redis queue can take tens of thousands of jobs a second; Postgres comfortably handles hundreds. Mama Put sends a few thousand emails a day, so that's plenty, and one less server to run, back up and watch. If you ever need more, apalis has a Redis backend too, and the work functions in this lesson wouldn't change.

The jobs need somewhere to record what they did, so that a job that runs twice can see it already did its work. `migrations/0012_job_bookkeeping.sql`:

```sql
-- What jobs have done, so a job that runs twice can see it already did its work.
ALTER TABLE payments ADD COLUMN receipt_sent_at timestamptz;
ALTER TABLE orders ADD COLUMN reminded_at timestamptz;
ALTER TABLE dishes ADD COLUMN photo_thumb text;
```

```bash
sqlx migrate run
```

apalis's own tables come from apalis, not from our migrations. `jobs::setup` (next step) runs apalis's migrations, which it keeps in its own table, `apalis._sqlx_migrations`, so they never mix with ours.

## Step 3: one door into the queue
<!-- bite: 5dba125c-6382-4853-979e-4930d5f6d377 -->

The rest of the app should never see apalis, the way it never sees SQL outside a store. `src/jobs/mod.rs`:

```rust
//! The one door into the job queue. Only this module and the worker program know apalis.
//!
//! Jobs wait in Postgres, in apalis's own tables, so a job can be added in the same transaction
//! as the change it's about: both happen, or neither does.

use std::time::Duration;

use apalis::{
    layers::retry::backoff::{ExponentialBackoff, ExponentialBackoffMaker, MakeBackoff},
    prelude::{AbortError, BackendExt, BackoffRetryPolicy, PollWith, RetryIfPolicy, RetryPolicy, Strategy, TaskBuilder},
};
use apalis_postgres::{Config, PostgresStorage, Pubsub, queries::push_tasks};
use serde::{Serialize, de::DeserializeOwned};
use sqlx::{Acquire, PgConnection, PgPool};

use crate::db::StoreError;

/// One kind of work to do later. The data is small: ids, never copies of what's in the database.
pub trait Job: Serialize + DeserializeOwned + Clone + Send + Sync + Unpin + 'static {
    /// The queue it waits in. Each queue has its own worker, with its own concurrency.
    const QUEUE: &'static str;
    /// Tries in all, before it's left as failed for a person to look at.
    const MAX_ATTEMPTS: usize;
    /// A name for this piece of work. A second job with the same key is never added.
    fn key(&self) -> String;
}

/// Adds a job, to run as soon as a worker is free.
pub async fn add<J: Job>(conn: &mut PgConnection, job: &J) -> Result<(), StoreError> {
    add_after(conn, job, Duration::ZERO).await
}

/// Adds a job that waits `delay` before it may run.
/// Inside a transaction, it's part of the transaction: if that rolls back, the job was never added.
pub async fn add_after<J: Job>(conn: &mut PgConnection, job: &J, delay: Duration) -> Result<(), StoreError> {
    let args = serde_json::to_vec(job).expect("a job is always JSON");
    let task = TaskBuilder::new(args).idempotency_key(job.key()).max_attempts(J::MAX_ATTEMPTS).run_after(delay).build();

    // A savepoint: if the key is already taken, only this insert is undone, not the caller's transaction.
    let mut savepoint = conn.begin().await?;
    match push_tasks(&mut *savepoint, J::QUEUE, vec![task]).await {
        Ok(()) => Ok(savepoint.commit().await?),
        // Already queued, or already done: adding it again is harmless, which is the point of the key.
        Err(apalis_postgres::Error::Database(e)) => match StoreError::from(e) {
            e if e.is_unique_violation() => Ok(()),
            e => Err(e),
        },
        Err(e) => Err(sqlx::Error::Encode(e.into()).into()),
    }
}
```

Each kind of job is a type that implements `Job`: its data, its queue, how many tries it gets, and its **key**. Four decisions sit in those forty lines.

**Every job has a key we choose.** apalis keeps a unique index on each queue's keys, so a second job with the same key is refused, and `add_after` treats that refusal as success. If the receipt for payment 17 is already queued, or already sent, adding `receipt-17` again does nothing. It's [[backend/frameworks/axum/04-who-can-do-what/037-idempotency-1|Idempotency 1]]' key again: a name for the work makes "add it again" harmless. And unlike some queues, which forget a key once the job is finished, apalis keeps it for as long as the row is in the table.

**The data is tiny: ids, not copies.** A receipt job carries `{"paymentId": 17}`, not Ada's email and her order. The job might run a minute later, or after retries an hour later, and Ada might have changed her email by then; the job reads the current data when it runs. And job data ends up in dashboards and in logs when a job fails. An id tells nobody anything.

**The connection can be a transaction.** `add` takes a `&mut PgConnection`, and a transaction is one (it derefs to the connection it holds). So a store passes its transaction, and the job becomes part of it.

**The savepoint.** In Postgres, when one statement in a transaction fails, the whole transaction is spoiled: every statement after it is refused until you roll back. So if `push_tasks` hit the unique index inside the payment's transaction, the payment would fail too, just because its receipt was already queued. `conn.begin()` on a connection that's *already* in a transaction doesn't start a new one; sqlx makes a **savepoint** instead, a point inside the transaction to roll back to. If the insert fails, dropping `savepoint` undoes only the insert, and the payment's transaction carries on. [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]' "a transaction rolls back on `Drop`", one level down.

## Seeing the job inside the transaction
<!-- bite: 9332d568-ebe3-4c76-a139-74a0da394a57 -->

The payment and its receipt job commit together or not at all — and a duplicate key costs only the insert, never the payment.

![The payment and its receipt job are written in one Postgres transaction: the job is added inside it, a duplicate key is refused by a savepoint that undoes only the insert, a rollback loses both together, and a commit keeps both, so no sweeper is needed to find lost jobs](../../../images/ax-job-transaction.svg)

The rest of the file is what the worker needs:

```rust
/// Where a worker reads jobs of kind `J` from. It hears about a new job the moment the transaction that
/// added it commits (Postgres's `LISTEN`/`NOTIFY`), and looks every 5 seconds for jobs that were waiting until later.
pub fn storage<J: Job>(pool: &PgPool) -> PollWith<PostgresStorage<J>, Strategy> {
    let told = Pubsub::new(pool.clone(), J::QUEUE.to_owned());
    PostgresStorage::new(pool)
        .with_config(Config::default().queue(J::QUEUE))
        .poll_with_strategy(Strategy::new().stream(told).interval(Duration::from_secs(5)))
}

/// Creates apalis's tables (in their own `apalis` schema) if they aren't there yet.
pub async fn setup(pool: &PgPool) -> Result<(), apalis_postgres::Error> {
    PostgresStorage::<()>::setup(pool).await
}

/// What a job's work returns when it fails: any error at all. The worker logs it, and tries again.
pub type Failure = Box<dyn std::error::Error + Send + Sync>;

/// A failure that no number of tries will fix: a file that's gone, a photo that won't decode.
/// apalis marks the job `Killed`, and it's never handed out again.
pub fn hopeless(why: impl Into<String>) -> Failure {
    Box::new(AbortError::new(why.into()))
}

/// Was this failure `hopeless`?
pub fn is_hopeless(failure: &Failure) -> bool {
    failure.is::<AbortError>()
}

/// How a worker retries `J`: up to `MAX_ATTEMPTS` tries in all, waiting longer each time
/// (about 1 s, 2 s, 4 s ... up to a minute, with jitter), and never for a `hopeless` failure.
pub fn retries<J: Job>() -> RetryIfPolicy<BackoffRetryPolicy<ExponentialBackoff>, fn(&Failure) -> bool> {
    let backoff = ExponentialBackoffMaker::new(Duration::from_secs(1), Duration::from_secs(60), 0.5, Default::default())
        .expect("valid backoff settings")
        .make_backoff();
    RetryPolicy::retries(J::MAX_ATTEMPTS - 1).with_backoff(backoff).retry_if(worth_retrying)
}

fn worth_retrying(failure: &Failure) -> bool {
    !is_hopeless(failure)
}

/// What a job did. Both are successes: `Skipped` means the work was already done, or no longer needed.
#[derive(Debug, PartialEq, Eq)]
pub enum Ran {
    Done,
    Skipped,
}

/// For adding jobs outside a transaction, from a handler. Cheap to clone.
#[derive(Clone)]
pub struct Queue {
    pool: PgPool,
}

impl Queue {
    pub fn new(pool: PgPool) -> Self {
        Queue { pool }
    }

    pub async fn add<J: Job>(&self, job: &J) -> Result<(), StoreError> {
        add(&mut *self.pool.acquire().await?, job).await
    }
}
```

1. **`storage`** is where a worker reads one kind of job from. `Pubsub` listens with Postgres's `LISTEN`; apalis's tables send a `NOTIFY` when a job is added that's due now, and Postgres delivers it the moment the adding transaction commits. A job added in a transaction that rolls back is never announced, because it never existed. The 5-second `interval` is for jobs that were waiting until later: nothing announces "it's time now", so the worker looks.
2. **`Failure`** is what a job's work returns when it fails: any error at all, boxed. `?` turns a store error, a mail error or an I/O error into one.
3. **`hopeless`** is for failures no retry can fix. Step 7 shows why it has to be an `AbortError`.
4. **`Queue`** is for code that isn't in a transaction, like a handler. `AppState` gains `jobs: jobs::Queue`, built in `main` with `jobs::Queue::new(pool.clone())`.

`main` also runs `jobs::setup(&pool).await?` right after our own migrations.

## Step 4: the work itself, as plain functions
<!-- bite: 9f8fc0cf-4d1c-4b2d-80b1-85cc46cfb161 -->

Each job's work is an ordinary async function that takes what it needs and the job's data. No apalis inside, so it's easy to test.

**Receipts**, `src/payments/receipts.rs`:

```rust
//! The receipt job: an email after a payment succeeds.

use serde::{Deserialize, Serialize};

use super::store::PgPaymentStore;
use crate::{
    jobs::{Failure, Job, Ran},
    mail::Mailer,
    money::Kobo,
};

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct SendReceipt {
    pub payment_id: i64,
}

impl Job for SendReceipt {
    const QUEUE: &'static str = "receipts";
    const MAX_ATTEMPTS: usize = 5;

    fn key(&self) -> String {
        format!("receipt-{}", self.payment_id)
    }
}

pub struct ReceiptDetails {
    pub order_id: i64,
    pub amount: Kobo,
    pub sent: bool,
    pub email: String,
    pub name: String,
}

/// Emails the receipt for one paid payment. Safe to run twice: a receipt already sent is skipped.
pub async fn send_receipt(store: &PgPaymentStore, mail: &dyn Mailer, payment_id: i64) -> Result<Ran, Failure> {
    let Some(r) = store.receipt_details(payment_id).await? else {
        return Ok(Ran::Skipped); // gone, or never paid: nothing will make it come back
    };
    if r.sent {
        return Ok(Ran::Skipped);
    }
    let subject = format!("Mama Put receipt for order {}", r.order_id);
    let text = format!("Thank you, {}! We received ₦{} for order {}.", r.name, r.amount.naira_text(), r.order_id);
    // Send first, then mark: a crash in between means two receipts, never none.
    mail.send(&r.email, &subject, &text).await?;
    store.mark_receipt_sent(payment_id).await?;
    Ok(Ran::Done)
}
```

(`receipt_details` joins payments, orders and users; `mark_receipt_sent` sets the new column. Both are in `PgPaymentStore`. `naira_text` is a new `Kobo` method that writes `120000` as `1,200.00`.)

Now the question you must ask of **every** job: *what if it runs twice?*

apalis promises each job runs at least once, not exactly once. Picture the worker sending the email and then crashing before it marks the job done. The job comes round again (step 9 shows how), and Ada gets two receipts.

Can we stop that completely? Not here: we can't send an email and write to Postgres as one step. So we choose which way to be wrong:

1. **Mark sent, then send**: a crash in between means Ada gets **no** receipt.
2. **Send, then mark sent**: a crash in between means Ada gets **two**.

For a receipt, two is far better than none, so we send first. The `sent` check at the top still stops every *normal* repeat. For money, [[backend/frameworks/axum/05-what-real-products-need/041-payments-and-webhooks-1|Payments and Webhooks 1]] made the opposite choice: the guarded `UPDATE` makes "twice" impossible. Every job deserves this question, and the answer depends on what "twice" costs.

**Reminders**, `src/orders/reminders.rs`:

```rust
/// Reminds the customer, if the order is still unpaid and nobody has reminded them yet.
/// The job was added fifteen minutes ago: what was true then may not be now, so look again.
pub async fn remind_unpaid(pool: &PgPool, mail: &dyn Mailer, order_id: i64) -> Result<Ran, Failure> {
    let unpaid = sqlx::query!(
        r#"SELECT o.total_kobo AS "total: Kobo", u.email, u.name
           FROM orders o JOIN users u ON u.id = o.customer_id
           WHERE o.id = $1 AND o.paid_at IS NULL AND o.reminded_at IS NULL"#,
        order_id
    )
    .fetch_optional(pool)
    .await?;
    let Some(unpaid) = unpaid else {
        return Ok(Ran::Skipped); // paid, already reminded, or gone
    };
    let text = format!("{}, your order {order_id} (₦{}) is waiting for payment.", unpaid.name, unpaid.total.naira_text());
    mail.send(&unpaid.email, "Your Mama Put order is waiting", &text).await?;
    sqlx::query!("UPDATE orders SET reminded_at = now() WHERE id = $1", order_id).execute(pool).await?;
    Ok(Ran::Done)
}
```

The job was added fifteen minutes ago, so it looks again before acting. By now Ada may have paid, and the `WHERE` finds nothing. Jobs that run later must check what's true *now*, not trust what was true when they were added. (`RemindUnpaid` is a `Job` like `SendReceipt`: queue `reminders`, three tries, key `remind-unpaid-<order>`.)

**Photos**, `src/menu/process.rs`:

```rust
/// Makes `<name>-large.jpg` (at most 1200 pixels a side) and `<name>-thumb.jpg` (400 × 400),
/// and swaps them in, unless a newer photo arrived first.
pub async fn process_photo(menu: &MenuService, photos: &Photos, job: &ProcessPhoto) -> Result<Ran, Failure> {
    let bytes = match tokio::fs::read(photos.dir().join(&job.file_name)).await {
        Err(e) if e.kind() == ErrorKind::NotFound => return Err(hopeless(format!("{} is gone", job.file_name))),
        read => read?,
    };

    // Decoding and resizing keep a CPU core busy for a second or more: not on the threads that answer requests.
    let made = tokio::task::spawn_blocking(move || -> Result<(Vec<u8>, Vec<u8>), ImageError> {
        let image = image::load_from_memory(&bytes)?;
        let large = if image.width() > 1200 || image.height() > 1200 { image.resize(1200, 1200, FilterType::Lanczos3) } else { image.clone() };
        let thumb = image.resize_to_fill(400, 400, FilterType::Lanczos3);
        Ok((jpeg(&large, 82)?, jpeg(&thumb, 75)?))
    })
    .await?;
    let (large, thumb) = made.map_err(|e| hopeless(format!("can't read {} as an image: {e}", job.file_name)))?;

    let base = job.file_name.rsplit_once('.').map_or(job.file_name.as_str(), |(base, _)| base);
    let (large_name, thumb_name) = (format!("{base}-large.jpg"), format!("{base}-thumb.jpg"));
    tokio::fs::write(photos.dir().join(&large_name), large).await?;
    tokio::fs::write(photos.dir().join(&thumb_name), thumb).await?;

    if menu.set_processed_photo(job.dish_id, &job.file_name, &large_name, &thumb_name).await? {
        Ok(Ran::Done)
    } else {
        Ok(Ran::Skipped) // the cook uploaded a newer photo while we worked
    }
}

/// A brand-new JPEG from the pixels alone: no metadata, so no GPS position from the phone.
fn jpeg(image: &DynamicImage, quality: u8) -> Result<Vec<u8>, ImageError> {
    let mut out = Vec::new();
    JpegEncoder::new_with_quality(&mut out, quality).encode_image(&image.to_rgb8())?;
    Ok(out)
}
```

Four things are going on:

1. **Re-encoding.** `load_from_memory` turns the file into plain pixels, and `JpegEncoder` writes a brand-new file from them. Anything hidden in the original ([[backend/frameworks/axum/04-who-can-do-what/036-security-2|Security 2]]' worry) doesn't survive that, and neither does the metadata, including the GPS position phones put in photos. `to_rgb8` drops any transparency, which JPEG can't hold.
2. **`spawn_blocking`.** Decoding and resizing are pure CPU work with no `.await` in them. On Tokio's own threads they'd stall everything else this program is doing; `spawn_blocking` runs them on a thread kept for blocking work, and `.await` waits for the answer. The first `?` after it is for the thread itself (it can panic), the `map_err` for the image.
3. **`hopeless` for failures no retry can fix.** A file that won't decode will never decode, and a file that's gone won't come back.
4. **`set_processed_photo` checks the original's name.** Its SQL is `UPDATE dishes SET photo = $3, photo_thumb = $4 WHERE id = $1 AND photo = $2`. If the cook uploaded a *newer* photo while this job was running, the old job's result doesn't overwrite it. Jobs run late, and late work must not undo newer work.

`resize` keeps the shape, so a 2400 × 1600 photo becomes 1200 × 800. `resize_to_fill` crops the middle to make a square. `DishV2` gains `thumbnailUrl`, `null` until the job has made one.

## The Rust in this lesson
<!-- bite: 86061ce5-50b2-4e0b-be76-39587f2b00ef -->

1. **A trait with associated constants**, `const QUEUE: &'static str;`: Each type that implements `Job` says its own queue and tries, and generic code reads them as `J::QUEUE`.
2. **Generic functions over a trait**, `fn add<J: Job>(...)`: One function for every kind of job. `jobs::storage::<SendReceipt>(&pool)` picks the kind with a turbofish.
3. **`conn.begin()` inside a transaction**: sqlx makes a savepoint, and dropping it without `commit` rolls back to it, not the whole transaction.
4. **`&mut tx` where a `&mut PgConnection` is wanted**: A transaction derefs to its connection, so it can be passed anywhere a connection can.
5. **`Box<dyn Error + Send + Sync>`** and **`.is::<T>()`**: Any error at all, boxed, so `?` works with every error type. `is` asks what type is really inside the box.
6. **`tokio::task::spawn_blocking(move || ...)`**: Runs CPU-heavy or blocking code on a thread kept for it, and gives back a future for the result.
7. **`match` with a binding and a guard**, `Err(e) if e.kind() == ErrorKind::NotFound => ...`, and **`read => read?`**: A name in a pattern catches whatever is left.
8. **`rsplit_once('.')`** and **`map_or`**: Splits at the *last* dot. `map_or(default, f)` gives `default` for `None`, or `f` of the value.
9. **`[profile.dev.package.image] opt-level = 3`**: Optimises one dependency in development builds, leaving your own code quick to compile.

(`src/bin/` programs and the closure blocks that register workers are [[backend/frameworks/axum/05-what-real-products-need/045-background-jobs-2|Background Jobs 2]]' list; `tokio::select!` is [[backend/frameworks/axum/05-what-real-products-need/046-background-jobs-3|Background Jobs 3]]'.)

## Your project so far
<!-- bite: bbebf500-31df-426a-9624-6af642fa821e -->

```text
mama-put/
├── Cargo.toml                    ← apalis, apalis-postgres, apalis-cron (jiff), jiff-cron, image; image crates optimised in dev
├── migrations/
│   └── 0012_job_bookkeeping.sql  ← NEW: payments.receipt_sent_at, orders.reminded_at, dishes.photo_thumb
├── src/
│   ├── main.rs                   ← jobs::setup after our migrations; jobs::Queue in the state
│   ├── lib.rs                    ← AppState.jobs
│   ├── jobs/mod.rs               ← NEW: Job, add/add_after (savepoint, keys), storage (LISTEN + 5 s), retries, hopeless, Queue
│   ├── mail.rs                   ← NEW: Mailer, LogMailer
│   ├── money.rs                  ← Kobo::naira_text
│   ├── menu/
│   │   ├── process.rs            ← NEW: ProcessPhoto's work: re-encode on spawn_blocking, thumbnail, newer photo wins
│   │   └── store.rs, model.rs, versions.rs ← photo_thumb, set_processed_photo, thumbnailUrl
│   ├── orders/
│   │   └── reminders.rs          ← NEW: RemindUnpaid's work: look again before reminding
│   └── payments/
│       ├── receipts.rs           ← NEW: SendReceipt's work: send, then mark sent
│       └── store.rs              ← receipt_details, mark_receipt_sent
```

Only the new or changed files of this part are shown. Adding the jobs inside their transactions, the worker program and the timetable are the next two parts' trees.

## Common mistakes
<!-- bite: 08a722ea-169c-4ba8-8416-0e90b0a55d70 -->

1. **Doing slow work in the request.** The customer waits for your email provider. Add a job.
2. **Putting whole objects in job data.** Stale by the time it runs, and personal data in dashboards and logs. Put ids in, and read the rest when it runs.
3. **Jobs that aren't safe to run twice.** They will run twice. Decide which way to be wrong, and check what's already done first.
4. **Heavy CPU work on Tokio's own threads.** It stalls everything else. Use `spawn_blocking`, and keep heavy queues at a low concurrency.

(Adding outside the transaction, and the savepoint, are [[backend/frameworks/axum/05-what-real-products-need/045-background-jobs-2|Background Jobs 2]]'s; trusting stale truths and long jobs are [[backend/frameworks/axum/05-what-real-products-need/046-background-jobs-3|Background Jobs 3]]'.)

## Check your understanding
<!-- bite: 7c56682c-511c-474b-abb5-eeb83aedebc3 -->

Try each one before you open the answer.

1. <!-- q: open id="c2086bdc" -->
   Which of these belong in a job, and why: taking the plates, sending a receipt, making a thumbnail?

   <details><summary>Answer</summary>

   Taking the plates stays in the request: if it fails, the answer must say so. The receipt is a job: Ada doesn't need it in the answer, and the email service can be slow or down. The thumbnail is a job: it's heavy CPU work, and the original photo shows until it's ready.

   </details>

2. <!-- q: open id="72d5b9a1" -->
   Why does putting the jobs in Postgres remove the need for net/http's sweeper?

   <details><summary>Answer</summary>

   Because the job is written in the same transaction as the payment. If anything fails, both roll back; if it commits, both are there. With the queue in Redis, a crash between the two writes loses the job, so something must look for lost jobs later.

   </details>

3. <!-- q: open id="22568978" -->
   `add_after` uses a savepoint. What would go wrong without it, in the payment's transaction?

   <details><summary>Answer</summary>

   Postgres spoils a whole transaction when one statement fails. If the receipt's key was already taken, the failed insert would make the payment's transaction fail too. The savepoint undoes only the insert.

   </details>

4. <!-- q: open id="f6e93206" -->
   The receipt job sends first and marks sent second. What does a crash between the two cost, and why is that the better way round?

   <details><summary>Answer</summary>

   Two receipts instead of one. The other way round, a crash would mean no receipt at all, which is worse: Ada would have paid with nothing to show for it.

   </details>

5. <!-- q: mcq id="c9ff4f92" -->
   Why does a job carry `{"paymentId": 17}` instead of Ada's email and her order?

   - [ ] Postgres rows can't hold text that long
   - [x] The job may run much later, when the email or order has changed, and job data shows up in logs and dashboards — an id is current when read, and tells nobody anything
   - [ ] Apalis refuses jobs with more than one field

   <details><summary>Answer</summary>

   The job reads the current data when it runs, so a changed email is used, not the stale copy. And an id in a log or dashboard says nothing about Ada; her email address would.

   </details>

## Practice
<!-- bite: 39bee665-51d3-4958-9a81-e74780d89e21 -->

1. Add a test that a photo that isn't really an image (HTML named `.png`) is hopeless: one try, `Killed`, never handed out again.
2. Write a test at the store level: settle a payment three times concurrently, and check exactly one `receipts` job is waiting — the key refusing the other two must not spoil any transaction.

**Done when** settling a payment leaves exactly one job in the `receipts` queue of `apalis.jobs` however often `settle` runs; a second add of `receipt-17` inside a transaction leaves the payment standing; `send_receipt` run twice sends one email; and `cargo test` passes.

## Before moving on
<!-- bite: f3513142-467c-4e27-9f8e-1db58c2e4fb4 -->

The queue has a door, and the work is plain functions that survive being run twice. But nothing runs them yet: the receipt is queued, the reminder is due in fifteen minutes, and no program is listening. The API still does every job's adding inside its transactions, and a second program still has to do the doing.

**Next:** [[backend/frameworks/axum/05-what-real-products-need/045-background-jobs-2|Background Jobs 2]]. Using jobs safely: the jobs added inside their transactions, the worker program with a worker per queue, and retries tested for real.

## Related
<!-- bite: 083f0fa7-bdbf-4128-a945-7645594b4222 -->

- [[backend/frameworks/axum/05-what-real-products-need/043-payments-and-webhooks-3|Previous: Payments and Webhooks 3]]
- [[backend/frameworks/axum/05-what-real-products-need/045-background-jobs-2|Next: Background Jobs 2]]
- [[backend/frameworks/axum/02-the-core-backend/004-middleware|Middleware]] — Tower layers, and why their order matters

## About this lesson
<!-- bite: 453ee0d8-0a23-4699-b23d-0658217e28fd -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, "What a background job is" bite, picture, tagged quiz split from parts 2–3, stale "lesson N" mentions now named links, `**Next:**` and Previous hand-offs, About corrected) without running the code again.
- **Level:** Advanced. Lesson 44, part 1 of 3 on background jobs, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.85 or later (built and checked with 1.96), apalis 1.2 with apalis-postgres and apalis-cron, jiff-cron 0.3 and image 0.25. Covers what belongs in a job, why the queue lives in Postgres and how that closes the gap a Redis queue needs a sweeper for, a `Job` trait with keys and tiny data, adding jobs inside a transaction with a savepoint, `LISTEN`/`NOTIFY` with a 5-second polling fallback, and receipts, reminders and photo re-encoding on `spawn_blocking` as plain functions safe to run twice.
- **Written:** split from the old lesson *Background Jobs and Queues* on 2026-12-10 into 3 parts; this is part 1. Brought to the standard on 2026-12-12.
