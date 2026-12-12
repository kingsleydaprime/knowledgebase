---
id: 8c176a9e-ab09-4ea8-93fb-b6b1c126cdfe
---

# Background Jobs and Queues 1: Queues and a Worker

**A background job is work the server writes down to do later, instead of doing it while the customer waits: sending a receipt, shrinking a photo, checking on a payment. A queue is where those jobs wait, and a worker is a separate program that takes them one by one and does them, trying again when something fails.** In this subject the jobs wait in PostgreSQL, the database we already have, so a job can be added in the same transaction as the change it's about. A payment and its receipt job are saved together, or not at all.

## Before you start
<!-- bite: 989698db-26bf-4c90-8e74-8ba6afb1ebab -->

You should have:

1. Finished [[backend/frameworks/axum/05-what-real-products-need/040-payments-and-webhooks-1|lesson 17]], so payments settle through `settle`, Okada Riders gets webhooks, and `cargo test` runs 54 tests.

After this lesson you will be able to:

1. Decide which work belongs in a request and which belongs in a job.
2. Add jobs in the same transaction as the change they're about, so neither can happen without the other.
3. Run a worker program beside the API, with a worker per queue, each with its own concurrency, retries and backoff.
4. Make every job safe to run twice, and stop retrying jobs that can never work.
5. Run jobs later, and on a timetable, without running them twice when several workers are up.
6. Stop workers politely, watch the queues, and test jobs.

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

At the end of lesson 17 we had built, without saying so, a little job queue: the `webhook_deliveries` table, a task that wakes every 5 seconds, a lease so two servers don't send the same webhook, backoff with jitter.

It works. But look at what's coming:

1. **Receipts.** When a payment succeeds, Ada should get an email.
2. **Reminders.** If Ada orders and doesn't pay within 15 minutes, a nudge.
3. **Photos.** Lesson 14 checked uploaded photos by their bytes. Real systems also re-encode every photo and make a small copy for lists. That's a second or two of hard work per photo.
4. **The safety net.** Lesson 17 promised an hourly check on payments still `started`, in case a webhook never arrived.
5. **Cleaning up.** Lesson 15 promised that old idempotency keys would be deleted after a day.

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
6. **Retry** and **backoff**: A retry runs a failed job again; backoff is waiting longer between each try.
7. **Delayed job**: This is a job that mustn't start until a certain time, like "in 15 minutes".
8. **Scheduled job**: This is a job added again and again on a timetable, like "at five past every hour", written as a **cron** pattern.
9. **Killed job**: This is apalis's name for a job that was told it can never work, so it's never tried again. It stays in the table so a person can look.
10. **`LISTEN` and `NOTIFY`**: These are Postgres's way of sending a message to whoever is listening, the moment a transaction commits. Workers listen, so they hear about a new job at once instead of checking the table over and over.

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
2. **It's heavy.** Resizing an image keeps a CPU core busy for a second or more. Tokio runs every request on a few shared threads, and lesson 1 warned that blocking one of them stalls every request waiting behind it. `spawn_blocking` moves the work to a thread of its own, but on a two-core server twenty photos at once still slow everything down. Heavy work belongs in a program you can size and count separately.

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

**Every job has a key we choose.** apalis keeps a unique index on each queue's keys, so a second job with the same key is refused, and `add_after` treats that refusal as success. If the receipt for payment 17 is already queued, or already sent, adding `receipt-17` again does nothing. It's lesson 15's idempotency key again: a name for the work makes "add it again" harmless. And unlike some queues, which forget a key once the job is finished, apalis keeps it for as long as the row is in the table.

**The data is tiny: ids, not copies.** A receipt job carries `{"paymentId": 17}`, not Ada's email and her order. The job might run a minute later, or after retries an hour later, and Ada might have changed her email by then; the job reads the current data when it runs. And job data ends up in dashboards and in logs when a job fails. An id tells nobody anything.

**The connection can be a transaction.** `add` takes a `&mut PgConnection`, and a transaction is one (it derefs to the connection it holds). So a store passes its transaction, and the job becomes part of it.

**The savepoint.** In Postgres, when one statement in a transaction fails, the whole transaction is spoiled: every statement after it is refused until you roll back. So if `push_tasks` hit the unique index inside the payment's transaction, the payment would fail too, just because its receipt was already queued. `conn.begin()` on a connection that's *already* in a transaction doesn't start a new one; sqlx makes a **savepoint** instead, a point inside the transaction to roll back to. If the insert fails, dropping `savepoint` undoes only the insert, and the payment's transaction carries on. Lesson 8's "a transaction rolls back on `Drop`", one level down.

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

For a receipt, two is far better than none, so we send first. The `sent` check at the top still stops every *normal* repeat. For money, lesson 17 made the opposite choice: the guarded `UPDATE` makes "twice" impossible. Every job deserves this question, and the answer depends on what "twice" costs.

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

1. **Re-encoding.** `load_from_memory` turns the file into plain pixels, and `JpegEncoder` writes a brand-new file from them. Anything hidden in the original (lesson 14's worry) doesn't survive that, and neither does the metadata, including the GPS position phones put in photos. `to_rgb8` drops any transparency, which JPEG can't hold.
2. **`spawn_blocking`.** Decoding and resizing are pure CPU work with no `.await` in them. On Tokio's own threads they'd stall everything else this program is doing; `spawn_blocking` runs them on a thread kept for blocking work, and `.await` waits for the answer. The first `?` after it is for the thread itself (it can panic), the `map_err` for the image.
3. **`hopeless` for failures no retry can fix.** A file that won't decode will never decode, and a file that's gone won't come back.
4. **`set_processed_photo` checks the original's name.** Its SQL is `UPDATE dishes SET photo = $3, photo_thumb = $4 WHERE id = $1 AND photo = $2`. If the cook uploaded a *newer* photo while this job was running, the old job's result doesn't overwrite it. Jobs run late, and late work must not undo newer work.

`resize` keeps the shape, so a 2400 × 1600 photo becomes 1200 × 800. `resize_to_fill` crops the middle to make a square. `DishV2` gains `thumbnailUrl`, `null` until the job has made one.

**Next:** [[backend/frameworks/axum/05-what-real-products-need/044-background-jobs-2|Background Jobs and Queues 2: Using Jobs Safely]].

## About this lesson
<!-- bite: 453ee0d8-0a23-4699-b23d-0658217e28fd -->

Part 1 of 3 of the old lesson *Background Jobs and Queues*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/axum/05-what-real-products-need/045-background-jobs-3|Background Jobs and Queues 3: A Scheduler You Can Trust]] until it is brought to the standard.
