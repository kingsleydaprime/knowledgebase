---
id: 566ae2b3-7ffd-4e16-af07-99e5de32aee0
---

# Background Jobs and Queues 2: Using Jobs Safely

[[backend/frameworks/axum/05-what-real-products-need/043-background-jobs-1|Background Jobs 1]] built the door into the queue and the work itself as plain functions. But a queued receipt just sits in Postgres until somebody runs it, and the API that queued it is busy answering Ada. How do jobs get written inside the very transaction they belong to, who is awake to run them at lunchtime without slowing the API down — and what honestly happens when a job keeps failing?

## Before you start
<!-- bite: 2c4d6492-77d9-4735-9caa-23e80f247972 -->

You should have:

1. Finished [[backend/frameworks/axum/05-what-real-products-need/043-background-jobs-1|Background Jobs 1]], so the `jobs` module exists, `send_receipt` and friends are plain functions, and `cargo test` passes.

After this lesson you will be able to:

1. Add each job inside the transaction of the change it is about — payment, order, photo — and say why a queueing failure is logged for one and fatal for the others.
2. Run a worker program beside the API, one worker per queue, each with its own concurrency and retries, limit before retry.
3. Say what retries really do: short waits inside the worker, hopeless jobs `Killed` on the first try by `AbortError`.

## What using a job safely is
<!-- bite: ea1fcd5b-4aeb-4e12-84e0-461badfb1565 -->

**Using a job safely means the job is written in the same transaction as the change it is about, run by a program of its own, and safe however many times it runs and however it fails.** The adding and the changing commit together or not at all; the doing happens elsewhere, in a program that can be sized and counted separately; and a failure is either worth retrying for a minute or hopeless on the first try.

This is part 2 of 3 on background jobs. Here the jobs are added in their transactions, the worker program is built, and retries are tested for real. [[backend/frameworks/axum/05-what-real-products-need/045-background-jobs-3|Background Jobs 3]] runs jobs later and on a timetable, stops workers politely, and tests the whole thing.

## Where we stopped
<!-- bite: 69eceb49-f878-4dfd-8028-daf85294758b -->

`send_receipt` exists and nothing calls it. `mark_succeeded` does not queue it, `place_taking_portions` does not add the reminder, the photo handler does not queue the thumbnail, and there is no `src/bin/worker.rs`. The queue is a door with nobody behind it.

## Terms used in this lesson
<!-- bite: 373afad2-3398-487c-ac0d-963fc26d4b15 -->

1. **Retry** and **backoff**: A retry runs a failed job again; backoff is waiting longer between each try.
2. **Killed job**: This is apalis's name for a job that was told it can never work, so it's never tried again. It stays in the table so a person can look.

(Job, queue, producer, worker and concurrency are [[backend/frameworks/axum/05-what-real-products-need/043-background-jobs-1|Background Jobs 1]]' Terms; delayed and scheduled jobs are [[backend/frameworks/axum/05-what-real-products-need/045-background-jobs-3|Background Jobs 3]]'.)

## Step 5: adding the jobs
<!-- bite: 3348699d-a88b-40af-92ad-ebceb7fb6e81 -->

**Receipts**, in the payment's own transaction. `mark_succeeded` from [[backend/frameworks/axum/05-what-real-products-need/040-payments-and-webhooks-1|Payments and Webhooks 1]] now ends like this:

```rust
    /// Marks the payment succeeded and its order paid, together, and queues the receipt in the same
    /// transaction. Only the first caller changes anything.
    pub async fn mark_succeeded(&self, reference: &str) -> Result<Outcome, StoreError> {
        let mut tx = self.pool.begin().await?;
        let settled = sqlx::query!(
            "UPDATE payments SET status = 'succeeded', settled_at = now()
             WHERE reference = $1 AND status = 'started'
             RETURNING id, order_id",
            reference
        )
        .fetch_optional(&mut *tx)
        .await?;
        let Some(settled) = settled else {
            return Ok(Outcome::AlreadySettled); // someone settled it first; dropping `tx` ends it
        };
        let paid = sqlx::query!("UPDATE orders SET paid_at = now() WHERE id = $1 AND paid_at IS NULL", settled.order_id)
            .execute(&mut *tx)
            .await?
            .rows_affected();
        if paid == 0 {
            tx.commit().await?;
            return Ok(Outcome::OrderWasAlreadyPaid);
        }
        // Paid, and the receipt is on its way: both, or (if anything here fails) neither.
        jobs::add(&mut tx, &SendReceipt { payment_id: settled.id }).await?;
        tx.commit().await?;
        Ok(Outcome::Paid)
    }
```

Two small changes from [[backend/frameworks/axum/05-what-real-products-need/040-payments-and-webhooks-1|Payments and Webhooks 1]]. `RETURNING id, order_id` gives the payment's id for the job. And the receipt is added only on `Paid`: the one call that actually changed the payment. Repeats of the webhook get `AlreadySettled` and queue nothing; a second payment for an order already paid gets no receipt, but a refund.

**Reminders**, in the order's transaction, in `place_taking_portions`, just before the commit:

```rust
        // A nudge in fifteen minutes, if it's still unpaid then. v1's orders have nobody to nudge.
        if order.customer_id.is_some() {
            jobs::add_after(&mut tx, &RemindUnpaid { order_id: order.id }, REMIND_AFTER).await?;
        }
```

A retried order ([[backend/frameworks/axum/04-who-can-do-what/036-idempotency-1|Idempotency 1]]) returns the first order before reaching this line, so it doesn't add a second reminder; and if it did, the key would refuse it.

**Photos**, from the upload handler, which has no transaction to join:

```rust
    let dish = menu.set_photo(id, &name).await?;
    // The thumbnail is made in the background. If queueing fails, the original still shows: log it, don't refuse.
    if let Err(e) = jobs.add(&ProcessPhoto { dish_id: id, file_name: name }).await {
        tracing::error!(cause = %e, "couldn't queue the photo job");
    }
    Ok(Data(dish.into()))
```

(The handler gains `State(jobs): State<Queue>`, and the router a `Queue: FromRef<S>` bound.) A failure to queue is **logged, not returned**. The photo is saved and it shows; only the thumbnail is missing. Refusing the upload over that would be worse for the cook than a missing thumbnail.

## Step 6: the worker program
<!-- bite: 4944d1ae-8b45-40b1-acd4-10d6caf74b02 -->

The worker is a **second program** in the same crate. Cargo builds every file in `src/bin/` as a program of its own, with the library as its dependency, exactly like `main.rs`. `src/bin/worker.rs`:

```rust
//! The worker: a second program, beside the API, that runs jobs. It answers no HTTP at all.
//!
//! cargo run --bin worker

use std::{str::FromStr, sync::Arc, time::Duration};

use apalis::prelude::*;
use apalis_cron::{CronScheduler, Tick, jiff::JiffSchedule};
use jiff_cron::jiff::tz::TimeZone;
use mama_put::{
    auth::PgAuthStore,
    clock::Clock,
    db,
    jobs::{self, Failure, retries},
    mail::{LogMailer, Mailer},
    maintenance::{self, CheckUnsettled, CleanUp},
    menu::{MenuService, Photos, PgMenuStore, ProcessPhoto, process_photo},
    orders::{OrderService, PgOrderStore, RemindUnpaid, remind_unpaid},
    payments::{PaymentService, Paystack, PgPaymentStore, SendReceipt, send_receipt},
    webhooks::{Deliveries, OkadaRiders, Sender},
};
use sqlx::PgPool;
use tracing::info;

/// Everything the jobs need. Each worker gets a clone.
#[derive(Clone)]
struct Deps {
    pool: PgPool,
    payment_store: PgPaymentStore,
    payments: PaymentService,
    menu: MenuService,
    photos: Photos,
    mail: Arc<dyn Mailer>,
}

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    dotenvy::dotenv().ok();
    tracing_subscriber::fmt().with_env_filter("mama_put=info,worker=info,apalis=warn").init();

    let pool = db::connect(&env("DATABASE_URL")?).await?;
    jobs::setup(&pool).await?;

    // The same pieces the API builds, for the jobs that need them.
    let menu = MenuService::new(Arc::new(PgMenuStore::new(pool.clone())));
    let deliveries = Deliveries::new(pool.clone());
    let okada = OkadaRiders { deliveries: deliveries.clone(), url: env("OKADA_WEBHOOK_URL")?, clock: Clock::system() };
    let orders = OrderService::new(Arc::new(PgOrderStore::new(pool.clone())), menu.clone(), Arc::new(okada), Clock::system())?;
    let client = reqwest::Client::builder().timeout(Duration::from_secs(8)).build()?;
    let paystack_url = std::env::var("PAYSTACK_BASE_URL").unwrap_or_else(|_| "https://api.paystack.co".into());
    let paystack = Paystack::new(paystack_url.parse()?, &env("PAYSTACK_SECRET_KEY")?, client);
    let payment_store = PgPaymentStore::new(pool.clone());
    let payments = PaymentService::new(payment_store.clone(), orders, PgAuthStore::new(pool.clone()), Arc::new(paystack), &env("PUBLIC_URL")?);
    let photos = Photos::new(std::env::var("UPLOAD_DIR").unwrap_or_else(|_| "uploads".into()));
    let deps = Deps { pool: pool.clone(), payment_store, payments, menu, photos, mail: Arc::new(LogMailer) };

    // Payments and Webhooks 3's webhooks to Okada Riders now go out from here, not from the API.
    let sender = Sender::new(deliveries, &env("OKADA_WEBHOOK_SECRET")?, Clock::system())?;
    tokio::spawn(sender.run(Duration::from_secs(5)));

    // Two copies of this program must not share worker names.
    let me = format!("{:08x}", getrandom::u32()?);
    let lagos = TimeZone::get("Africa/Lagos")?;

    info!("Mama Put worker started");
    // One worker per queue. `register` takes a closure it may call again to restart a worker, so each
    // closure owns its own clones: the `{ let deps = ...; move |_| ... }` blocks.
    Monitor::new()
        .register({
            let (deps, me) = (deps.clone(), me.clone());
            move |_| {
                WorkerBuilder::new(format!("receipts-{me}"))
                    .backend(jobs::storage::<SendReceipt>(&deps.pool))
                    .concurrency(4) // emails mostly wait on the network: four at once costs little
                    .retry(retries::<SendReceipt>())
                    .data(deps.clone())
                    .build(receipt)
            }
        })
        .register({
            let (deps, me) = (deps.clone(), me.clone());
            move |_| {
                WorkerBuilder::new(format!("reminders-{me}"))
                    .backend(jobs::storage::<RemindUnpaid>(&deps.pool))
                    .concurrency(4)
                    .retry(retries::<RemindUnpaid>())
                    .data(deps.clone())
                    .build(reminder)
            }
        })
        .register({
            let (deps, me) = (deps.clone(), me.clone());
            move |_| {
                WorkerBuilder::new(format!("photos-{me}"))
                    .backend(jobs::storage::<ProcessPhoto>(&deps.pool))
                    .concurrency(1) // CPU work: two at once just take twice as long each
                    .retry(retries::<ProcessPhoto>())
                    .data(deps.clone())
                    .build(photo)
            }
        })
        .register({
            let (deps, me) = (deps.clone(), me.clone());
            move |_| {
                WorkerBuilder::new(format!("check-unsettled-{me}"))
                    .backend(jobs::storage::<CheckUnsettled>(&deps.pool))
                    .retry(retries::<CheckUnsettled>())
                    .data(deps.clone())
                    .build(check_unsettled)
            }
        })
        .register({
            let (deps, me) = (deps.clone(), me.clone());
            move |_| {
                WorkerBuilder::new(format!("clean-up-{me}"))
                    .backend(jobs::storage::<CleanUp>(&deps.pool))
                    .retry(retries::<CleanUp>())
                    .data(deps.clone())
                    .build(clean_up)
            }
        })
        // The timetable. Each tick only *adds* a job, keyed by the time it was meant for,
        // so however many workers run this, the job itself is added once.
        .register({
            let (pool, me, lagos) = (deps.pool.clone(), me.clone(), lagos.clone());
            move |_| {
                let every_hour = JiffSchedule::from_str("0 5 * * * *").expect("a valid cron pattern"); // 5 past every hour
                WorkerBuilder::new(format!("timetable-hourly-{me}"))
                    .backend(CronScheduler::new(every_hour).with_timezone(lagos.clone()))
                    .data(pool.clone())
                    .build(add_check_unsettled)
            }
        })
        .register({
            let (pool, me) = (deps.pool.clone(), me.clone());
            move |_| {
                let every_morning = JiffSchedule::from_str("0 30 3 * * *").expect("a valid cron pattern"); // 3:30 every morning
                WorkerBuilder::new(format!("timetable-nightly-{me}"))
                    .backend(CronScheduler::new(every_morning).with_timezone(lagos.clone()))
                    .data(pool.clone())
                    .build(add_clean_up)
            }
        })
        // When told to stop, wait up to 25 seconds for running jobs to finish.
        .shutdown_timeout(Duration::from_secs(25))
        .run_with_signal(tokio::signal::ctrl_c())
        .await?;
    info!("worker stopped");
    Ok(())
}
```

and each job's handler is three lines, calling the plain function:

```rust
async fn receipt(job: SendReceipt, deps: Data<Deps>) -> Result<(), Failure> {
    let ran = send_receipt(&deps.payment_store, &*deps.mail, job.payment_id).await?;
    info!(payment_id = job.payment_id, ?ran, "receipt");
    Ok(())
}
```

```bash
cargo run --bin worker
```

in a second terminal, next to `cargo run --bin mama-put` (the API's name is the package's name). Read it, because each line is a decision.

1. **Why a separate program?** Because the two pull in different directions. The API must answer every request quickly; a worker resizing photos uses whole CPU cores. Separate, you can run three APIs and one worker, or one API and five workers at lunchtime, and a crashing photo job can never take the website down with it.
2. **One worker per queue.** Each `register` builds a `WorkerBuilder` for one kind of job, so each queue has its own concurrency: four receipts at once, because emails mostly wait on the network, but **one photo at a time**, because photos are CPU work and two at once just take twice as long each. A thousand photos waiting can't hold up Ada's receipt: they're in another queue, with another worker.
3. **`concurrency` and `retry` are Tower layers.** `concurrency(4)` is `tower::limit::ConcurrencyLimitLayer`, the same kind of layer as [[backend/frameworks/axum/02-the-core-backend/004-middleware|Middleware]]' timeout. And the order matters, as it did there. Put `retry` before `concurrency`, and apalis warns that "each retry may consume a separate concurrency slot": the retry layer would sit outside the limit, so every retry would queue for a new slot instead of keeping its own. Limit first, then retry inside it.
4. **`data(deps.clone())`** gives the handler its dependencies, like `State` in a handler. `Data<Deps>` dereferences to `Deps`, so `deps.payment_store` just works.
5. **`register` takes a closure it may call again**, to restart a worker that stopped. So each closure must own clones of what it uses, and `{ let deps = deps.clone(); move |_| ... }` is the usual Rust way to write that: clone first, then `move` the clones into the closure.
6. **Worker names are unique per program.** apalis records every worker in `apalis.workers`, and a job is locked by a worker's name. Two copies of the program with the same names would look like one worker to apalis, so each copy adds a random suffix.
7. **The Okada Riders sender moved here.** [[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-3|Payments and Webhooks 3]]' `tokio::spawn(sender.run(...))` is gone from the API's `main`. The API answers requests; the worker does the sending.

Why didn't the webhooks become apalis jobs too? Because of how their retries work. A webhook to a partner may wait **six hours** between tries. apalis's retries, as the next step shows, wait in the worker's memory, holding a place in its concurrency while they wait. That's fine for "try again in a few seconds", and wrong for "try again this afternoon". [[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-3|Payments and Webhooks 3]]' table, with `next_attempt_at` and its lease, already does long waits properly. A good tool isn't the right tool for every job.

## Step 7: retries, honestly
<!-- bite: b1664d06-9038-49ae-89b1-8ccabe7ba016 -->

`jobs::retries`, from step 3:

```rust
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
```

Tower's `ExponentialBackoff` waits between 1 second and a minute, doubling, with jitter (`0.5`), and `retry_if` stops for failures not worth retrying. I didn't trust that from reading it, so I ran it: a real worker, on a real job, three ways.

| The job | Tries | Waits between | Ended as |
|---|---|---|---|
| Fails twice, then works | 3 | about 1 s, then 2 s | `Done` |
| Always fails | 4 | about 1 s, 2 s, 5 s | `Failed`, attempts 4 |
| Hopeless, written as our own error type | 4 | **none** | `Failed` |
| Hopeless, written as `AbortError` | 1 | | `Killed` |

The third row was a surprise, and it's why `hopeless` returns an `AbortError`. `retry_if` did stop the retries inside the worker. But the job was then saved as `Failed` with 1 attempt out of 4, and apalis hands out `Failed` jobs that still have attempts left. So it came straight back, three more times, with no wait at all. Only a job whose error is an `AbortError` is marked `Killed`, and `Killed` jobs are never handed out again. Read the library's own code when something matters; then test it.

## Seeing the four retry stories
<!-- bite: e1cbb3f9-e582-4540-b734-c24fbd839924 -->

That table was run, not guessed: the same job three ways, plus one that works on its third try.

![The worker retries inside its concurrency limit: a job that fails twice then works takes three tries, a job that always fails takes its four and is left Failed, a hopeless job written as our own error type still spent all four tries, and only an AbortError is Killed after one try and never handed out again](../../../images/ax-worker-retries.svg)

Two things follow:

1. **Retries are for the short term.** They happen in the worker, within a minute or so. A job that's still failing after `MAX_ATTEMPTS` is left as `Failed`, for a person (or [[backend/frameworks/axum/08-production/083-observability-3|Observability 3]]' alerts) to see.
2. **`MAX_ATTEMPTS` is in two places on purpose.** The job's `max_attempts` in the table, and `retries(MAX_ATTEMPTS - 1)` in the worker, both come from one constant, so the table never thinks a job has tries left that the worker has already used.

## The Rust in this lesson
<!-- bite: 1e7be480-2725-4080-b12e-4515df89ca21 -->

1. **`src/bin/`**: Each file there is a separate program, built with the library as a dependency. `cargo run --bin worker` runs one by name.
2. **`{ let (deps, me) = (deps.clone(), me.clone()); move |_| ... }`**: A block whose last expression is a closure. Clone first, then `move` the clones in, so the closure owns everything it uses and can be called again.

(A trait's associated constants, savepoints and `spawn_blocking` are [[backend/frameworks/axum/05-what-real-products-need/043-background-jobs-1|Background Jobs 1]]' list; `tokio::select!` is [[backend/frameworks/axum/05-what-real-products-need/045-background-jobs-3|Background Jobs 3]]'.)

## Your project so far
<!-- bite: ec203bfd-157b-40bf-8b49-0b7088bec798 -->

```text
mama-put/
├── src/
│   ├── main.rs                   ← the webhook sender task is gone from here (the worker runs it)
│   ├── bin/
│   │   └── worker.rs             ← NEW: the worker program: a worker per queue so far, and the webhook sender
│   ├── menu/
│   │   └── photos.rs             ← upload queues the photo job (logged, not refused, if it can't)
│   ├── orders/
│   │   └── store.rs              ← the reminder added in the order's transaction
│   └── payments/
│       └── store.rs              ← the receipt added in the settling transaction
```

Only the new or changed files of this part are shown. The queue door and the work functions are [[backend/frameworks/axum/05-what-real-products-need/043-background-jobs-1|Background Jobs 1]]'; the timetable registrations inside `worker.rs` grow in [[backend/frameworks/axum/05-what-real-products-need/045-background-jobs-3|Background Jobs 3]].

## Common mistakes
<!-- bite: 505af319-772c-48df-af7a-0da90953fda8 -->

1. **Adding the job outside the transaction it belongs to.** A crash in between loses it, or adds one for nothing. Pass the transaction to `jobs::add`.
2. **Adding a job inside a transaction without a savepoint.** One duplicate key spoils the whole transaction.
3. **`retry` before `concurrency`.** Each retry takes another slot. Limit first, then retry.
4. **Two worker programs with the same worker names.** apalis can't tell them apart. Make each name unique.

(Slow work in requests and unsafe-to-run-twice jobs are [[backend/frameworks/axum/05-what-real-products-need/043-background-jobs-1|Background Jobs 1]]'; trusting stale truths and very long jobs are [[backend/frameworks/axum/05-what-real-products-need/045-background-jobs-3|Background Jobs 3]]'.)

## Check your understanding
<!-- bite: c32bff65-697e-4f4c-9af3-0625138d4e53 -->

Try each one before you open the answer.

1. <!-- q: open id="bbeba3ce" -->
   Why does the photo worker run one job at a time, when the receipt worker runs four?

   <details><summary>Answer</summary>

   Photos are CPU work: on a small server, two at once each take twice as long, and they slow everything else. Receipts mostly wait on the network, so four at once cost almost nothing.

   </details>

2. <!-- q: open id="cf1aa817" -->
   A hopeless job written as our own error type was still tried four times. Why, and what fixed it?

   <details><summary>Answer</summary>

   The retry layer stopped, but the job was saved as `Failed` with attempts left, and apalis hands those out again at once. Returning an `AbortError` marks it `Killed`, which is never handed out again.

   </details>

3. <!-- q: open id="55fcea41" -->
   Why do the webhooks to Okada Riders stay in [[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-3|Payments and Webhooks 3]]' table instead of becoming apalis jobs?

   <details><summary>Answer</summary>

   Their retries can wait hours, and apalis's retries wait in the worker's memory, holding a concurrency slot. The table's `next_attempt_at` and lease handle long waits properly.

   </details>

4. <!-- q: mcq id="44e4e3a5" -->
   In the worker builders, `concurrency` comes before `retry`. What goes wrong the other way round?

   - [ ] Nothing; the layers commute
   - [x] The retry layer sits outside the limit, so each retry queues for a new concurrency slot instead of keeping its own
   - [ ] Jobs are retried before they are ever limited, so photos run four at a time

   <details><summary>Answer</summary>

   As apalis itself warns, with retry first "each retry may consume a separate concurrency slot". Limit first, then retry inside it.

   </details>

5. <!-- q: open id="4c8c434a" -->
   Queueing the photo job can fail in the upload handler, and we only log it. Why is that acceptable there, when queueing the receipt had to be inside the payment's transaction?

   <details><summary>Answer</summary>

   Because the two failures cost different things. A lost thumbnail job leaves the original photo showing — degraded, not wrong. A lost receipt job would mean a paid customer with no receipt and nothing to retry from, so it is written in the payment's own transaction instead.

   </details>

## Practice
<!-- bite: 99944f8c-9eca-463e-abc2-d3064dc8d6b9 -->

1. Add `AskForReview`: an email an hour after an order is `collected`, asking how the food was. Add it in the same transaction as the status change, and register its worker. (Hint: `OrderEvents` gains a `collected` method, or `set_status` gets the job's door.)
2. Run two worker programs at once, add 20 receipts, and check from the log that each was sent once.

**Done when** paying for an order logs its receipt email from the worker program within a second of settling; an unpaid v2 order has a reminder due in about 15 minutes and a v1 order has none; an uploaded photo is queued and its files appear; two workers together still send each receipt once; and `cargo test` passes.

## Before moving on
<!-- bite: 6be164f6-4d8e-48a5-8815-2e6640586113 -->

Jobs are added where they belong, run by their own program, one worker per queue, and fail honestly — retried in the worker for a minute, or killed at once when no retry can help. What is missing is time itself: the reminder must wait fifteen minutes, the payment check must run every hour whether anyone settles or not, and old rows must be tidied nightly.

**Next:** [[backend/frameworks/axum/05-what-real-products-need/045-background-jobs-3|Background Jobs 3]]. A scheduler you can trust: delayed jobs, a Lagos timetable that runs once however many workers tick, polite stopping, watching the queues, and testing jobs.

## Related
<!-- bite: 2e90c02e-1f4c-4078-bba8-0ff8f4943501 -->

- [[backend/frameworks/axum/05-what-real-products-need/043-background-jobs-1|Previous: Background Jobs 1]]
- [[backend/frameworks/axum/05-what-real-products-need/045-background-jobs-3|Next: Background Jobs 3]]
- [[backend/frameworks/axum/05-what-real-products-need/040-payments-and-webhooks-1|Payments and Webhooks 1]] — the guarded `settle` the receipt now rides in

## About this lesson
<!-- bite: 35d60c6a-a207-4577-9817-b7be378a24df -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, "What using a job safely is" bite, picture, tagged quiz split from parts 1 and 3, stale "lesson N" mentions now named links, `**Next:**` and Previous hand-offs, About corrected) without running the code again.
- **Level:** Advanced. Lesson 44, part 2 of 3 on background jobs, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.85 or later (built and checked with 1.96), apalis 1.2 with apalis-postgres and apalis-cron, jiff-cron 0.3 and image 0.25. Covers adding receipts in the settling transaction (only on `Paid`), reminders in the order's transaction, photos from the handler with failures logged not refused, a worker program in `src/bin` with a worker per queue, Tower concurrency and retry layers and their order, unique worker names, why long-waiting webhooks stay in their own table, and retries tested for real — `AbortError` for hopeless jobs, `MAX_ATTEMPTS` in two places.
- **Written:** split from the old lesson *Background Jobs and Queues* on 2026-12-10 into 3 parts; this is part 2. Brought to the standard on 2026-12-12.
