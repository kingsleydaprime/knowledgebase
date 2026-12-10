---
id: 566ae2b3-7ffd-4e16-af07-99e5de32aee0
---

# Background Jobs and Queues 2: Using Jobs Safely

**This lesson carries on from [[backend/frameworks/axum/05-what-real-products-need/038-background-jobs-1|Background Jobs and Queues 1: Queues and a Worker]].**

## Step 5: adding the jobs
<!-- bite: 3348699d-a88b-40af-92ad-ebceb7fb6e81 -->

**Receipts**, in the payment's own transaction. `mark_succeeded` from lesson 17 now ends like this:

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

Two small changes from lesson 17. `RETURNING id, order_id` gives the payment's id for the job. And the receipt is added only on `Paid`: the one call that actually changed the payment. Repeats of the webhook get `AlreadySettled` and queue nothing; a second payment for an order already paid gets no receipt, but a refund.

**Reminders**, in the order's transaction, in `place_taking_portions`, just before the commit:

```rust
        // A nudge in fifteen minutes, if it's still unpaid then. v1's orders have nobody to nudge.
        if order.customer_id.is_some() {
            jobs::add_after(&mut tx, &RemindUnpaid { order_id: order.id }, REMIND_AFTER).await?;
        }
```

A retried order (lesson 15) returns the first order before reaching this line, so it doesn't add a second reminder; and if it did, the key would refuse it.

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

    // Lesson 17's webhooks to Okada Riders now go out from here, not from the API.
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
3. **`concurrency` and `retry` are Tower layers.** `concurrency(4)` is `tower::limit::ConcurrencyLimitLayer`, the same kind of layer as lesson 7's timeout. And the order matters, as it did in lesson 3. Put `retry` before `concurrency`, and apalis warns that "each retry may consume a separate concurrency slot": the retry layer would sit outside the limit, so every retry would queue for a new slot instead of keeping its own. Limit first, then retry inside it.
4. **`data(deps.clone())`** gives the handler its dependencies, like `State` in a handler. `Data<Deps>` dereferences to `Deps`, so `deps.payment_store` just works.
5. **`register` takes a closure it may call again**, to restart a worker that stopped. So each closure must own clones of what it uses, and `{ let deps = deps.clone(); move |_| ... }` is the usual Rust way to write that: clone first, then `move` the clones into the closure.
6. **Worker names are unique per program.** apalis records every worker in `apalis.workers`, and a job is locked by a worker's name. Two copies of the program with the same names would look like one worker to apalis, so each copy adds a random suffix.
7. **The Okada Riders sender moved here.** Lesson 17's `tokio::spawn(sender.run(...))` is gone from the API's `main`. The API answers requests; the worker does the sending.

Why didn't the webhooks become apalis jobs too? Because of how their retries work. A webhook to a partner may wait **six hours** between tries. apalis's retries, as the next step shows, wait in the worker's memory, holding a place in its concurrency while they wait. That's fine for "try again in a few seconds", and wrong for "try again this afternoon". Lesson 17's table, with `next_attempt_at` and its lease, already does long waits properly. A good tool isn't the right tool for every job.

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

Two things follow:

1. **Retries are for the short term.** They happen in the worker, within a minute or so. A job that's still failing after `MAX_ATTEMPTS` is left as `Failed`, for a person (or lesson 37's alerts) to see.
2. **`MAX_ATTEMPTS` is in two places on purpose.** The job's `max_attempts` in the table, and `retries(MAX_ATTEMPTS - 1)` in the worker, both come from one constant, so the table never thinks a job has tries left that the worker has already used.

**Next:** [[backend/frameworks/axum/05-what-real-products-need/040-background-jobs-3|Background Jobs and Queues 3: A Scheduler You Can Trust]].

## About this lesson
<!-- bite: 35d60c6a-a207-4577-9817-b7be378a24df -->

Part 2 of 3 of the old lesson *Background Jobs and Queues*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/axum/05-what-real-products-need/040-background-jobs-3|Background Jobs and Queues 3: A Scheduler You Can Trust]] until it is brought to the standard.
