---
id: afc0df0b-fcca-4ef1-bda6-7e7d99cdae44
---

# Background Jobs and Queues 3: A Scheduler You Can Trust

[[backend/frameworks/axum/05-what-real-products-need/044-background-jobs-2|Background Jobs 2]]' workers run a job the moment it is queued — a receipt within a second. But a reminder must *wait* fifteen minutes, the safety net must ask Paystack about stuck payments at five past every hour whether or not anyone is awake, and three workers ticking the same timetable must not run it three times. How does a scheduler you can trust do all that?

## Before you start
<!-- bite: 11184ef6-f238-493b-8f39-e2d6f99011f6 -->

You should have:

1. Finished [[backend/frameworks/axum/05-what-real-products-need/044-background-jobs-2|Background Jobs 2]], so the worker program runs receipts, reminders and photos, and `cargo test` passes.

After this lesson you will be able to:

1. Run a job later, and add jobs on a Lagos timetable keyed by their moment, so several workers still add each job once.
2. Stop workers politely, and know what rescues a job whose worker died anyway.
3. Watch the queues with SQL, and test jobs — including stopping a real worker when the job is done.

## What a scheduler you can trust is
<!-- bite: 0478c9fd-ee42-43e4-b4fc-f7e14bc46f6e -->

**A scheduler you can trust does not do the work itself: on its timetable it only adds a job, keyed by the moment it was meant for, so however many workers tick, the job is added once.** And every scheduled job is safe to run twice anyway, which is the real guarantee. If every worker is down at five past, that hour is simply missed — and the next hour's run checks the same stuck payments.

This is part 3 of 3 on background jobs. Here delayed and scheduled jobs, polite stopping, watching the queues, and testing. The jobs themselves — receipts in [[backend/frameworks/axum/05-what-real-products-need/044-background-jobs-2|Background Jobs 2]], refunds in [[backend/frameworks/axum/05-what-real-products-need/046-payments-and-webhooks-4|Payments and Webhooks 4]] — are other lessons'.

## Where we stopped
<!-- bite: f7b37b2e-23e4-40b9-8ffa-a2db6adabb44 -->

The worker in `worker.rs` already registers two timetable workers, but the job types they add and the helpers that add them are not written yet. The reminder is `add_after` fifteen minutes out, and nothing in the text has explained what finds it when its time comes, or why three timetables ticking means one check.

## Terms used in this lesson
<!-- bite: 307e0d3f-d47e-499d-9d70-5749373251f3 -->

1. **Delayed job**: This is a job that mustn't start until a certain time, like "in 15 minutes".
2. **Scheduled job**: This is a job added again and again on a timetable, like "at five past every hour", written as a **cron** pattern.

(Job, queue, producer, worker and concurrency are [[backend/frameworks/axum/05-what-real-products-need/043-background-jobs-1|Background Jobs 1]]' Terms; retry, backoff and the killed job are [[backend/frameworks/axum/05-what-real-products-need/044-background-jobs-2|Background Jobs 2]]'.)

## Step 8: later, and on a timetable
<!-- bite: e4efc6d6-a6ec-4413-8913-0055a57dba9b -->

**Delayed jobs.** The reminder is `add_after(..., REMIND_AFTER)`, which sets the job's `run_at` 15 minutes ahead. It waits in the table, and a restart of the API or the worker doesn't lose it, because it isn't in either program at all. Postgres only announces jobs that are due *now*, so the worker's 5-second look in `storage` is what finds it when its time comes.

**Scheduled jobs.** [[backend/frameworks/axum/05-what-real-products-need/041-payments-and-webhooks-2|Payments and Webhooks 2]]' safety net, once an hour: ask Paystack about every payment still `started` after 15 minutes. And [[backend/frameworks/axum/04-who-can-do-what/036-idempotency-1|Idempotency 1]]' cleanup, once a night. In the worker above, two `CronScheduler`s tick on a timetable in Lagos time.

The patterns have **six** fields in jiff-cron, the first being seconds: seconds, minutes, hours, day of the month, month, day of the week. `0 5 * * * *` means "second 0 of minute 5, every hour". `0 30 3 * * *` is "3:30 every morning". I checked what they mean by asking for their next times:

```text
0 5 * * * *: ["2026-11-22T22:05:00+01:00[Africa/Lagos]", "2026-11-22T23:05:00+01:00[Africa/Lagos]"]
0 30 3 * * *: ["2026-11-23T03:30:00+01:00[Africa/Lagos]", "2026-11-24T03:30:00+01:00[Africa/Lagos]"]
```

**Many workers, one timetable.** Run three copies of the worker, and three timetables tick at 5 past the hour. With most job systems you then make sure only one process runs the timetable. Here, a tick doesn't do the work. It only *adds* a job, and the job's key holds the moment it was meant for. `src/maintenance.rs`:

```rust
/// Ask Paystack about payments left `started`. Every hour, at 5 past.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct CheckUnsettled {
    /// The moment the timetable meant, in seconds since 1970.
    pub due: u64,
}

impl Job for CheckUnsettled {
    const QUEUE: &'static str = "check-unsettled";
    const MAX_ATTEMPTS: usize = 2;

    fn key(&self) -> String {
        format!("check-unsettled-{}", self.due)
    }
}
```

All three timetables add `check-unsettled-1795381500` (22:05 in Lagos, as seconds since 1970). The first one in wins; the other two hit the unique key, and `add` shrugs. So the check runs once, whichever worker's clock ticked first, and no process is special. (If every worker is down at 5 past, that hour's check is simply missed. The next one, at 6:05, checks the same payments.)

## Seeing three timetables add once
<!-- bite: 7869c380-e216-4d08-960c-568999a369b0 -->

Each tick only adds, never does — the key does the deduping, not a leader process.

![Three workers tick the same Lagos timetable, but a tick only adds a job keyed by the moment it was meant for, check-unsettled-<due>: the first add wins and the other two are ignored, so the hourly payment check runs once, and if every worker is down that hour the next hour checks the same payments](../../../images/ax-timetable-key.svg)

And every scheduled job is safe to run twice anyway, which is the real guarantee. The check ends in `settle`:

```rust
    /// Asks Paystack about payments that have been `started` for a while: the safety net under the webhook.
    /// Each one goes through `settle`, so one already settled another way is simply skipped.
    pub async fn check_unsettled(&self) -> Result<usize, PaymentError> {
        let stuck = self.store.started_between(Duration::from_secs(15 * 60), Duration::from_secs(24 * 60 * 60)).await?;
        for reference in &stuck {
            let seen = self.provider.verify(reference).await?;
            self.settle(reference, seen).await?;
        }
        Ok(stuck.len())
    }
```

That's three doors into one room: the webhook, the verify route and this check all settle through `settle`, and the room is safe to enter twice. The cleanup deletes in bites:

```rust
/// Deletes idempotency keys older than a day, webhook events received over 30 days ago, and webhooks
/// delivered over 90 days ago. In bites of 5,000, so one big delete never holds a busy table for long.
pub async fn clean_up(pool: &PgPool) -> Result<u64, StoreError> {
    let mut deleted = 0;
    loop {
        let bite = sqlx::query!(
            "DELETE FROM idempotency_keys WHERE ctid IN (
               SELECT ctid FROM idempotency_keys WHERE created_at < now() - interval '1 day' LIMIT 5000)"
        )
        .execute(pool)
        .await?
        .rows_affected()
            + sqlx::query!(
                "DELETE FROM webhook_events_received WHERE ctid IN (
                   SELECT ctid FROM webhook_events_received WHERE handled_at < now() - interval '30 days' LIMIT 5000)"
            )
            .execute(pool)
            .await?
            .rows_affected()
            + sqlx::query!(
                "DELETE FROM webhook_deliveries WHERE ctid IN (
                   SELECT ctid FROM webhook_deliveries WHERE delivered_at < now() - interval '90 days' LIMIT 5000)"
            )
            .execute(pool)
            .await?
            .rows_affected();
        deleted += bite;
        if bite == 0 {
            return Ok(deleted);
        }
    }
}
```

`ctid` is the row's physical address in Postgres. `DELETE ... WHERE ctid IN (SELECT ctid ... LIMIT 5000)` deletes 5,000 rows at a time, in a loop until nothing's left, so one huge delete never holds a busy table for minutes. Deleting old rows twice deletes nothing the second time.

## Step 9: stopping workers politely
<!-- bite: dfca0019-ed57-4a0e-822f-3111d5893162 -->

When you deploy a new version, the old worker is asked to stop (`SIGTERM`, or `SIGINT` when you press Ctrl+C). If it just died, a photo halfway through would be lost work, and a receipt halfway through might be sent twice.

`run_with_signal(tokio::signal::ctrl_c())` handles this. When the signal comes, the monitor:

1. Stops every worker taking new jobs.
2. Waits for running jobs to finish, for up to `shutdown_timeout`, 25 seconds here.
3. Returns, so `main` prints "worker stopped" and ends.

```text
2026-11-22T20:28:24.288297Z  INFO worker: Mama Put worker started
2026-11-22T20:28:27.172987Z  INFO worker: worker stopped
```

And if a worker *doesn't* stop politely (the machine loses power, or it's killed after the 25 seconds)? Every worker writes a heartbeat to `apalis.workers` every 30 seconds. A job locked by a worker that has missed its heartbeats is put back to `Pending`, and another worker takes it. That's the lease from [[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-3|Payments and Webhooks 3]], done for you, and it's also why every job must be safe to run twice.

This is why jobs should be short. A job that takes 20 minutes can't finish politely in the 25 seconds a deploy gives it. Split long work into many small jobs. [[backend/frameworks/axum/08-production/091-production-config-and-docker-1|Production Config and Docker 1]] does the same for the web server.

## Step 10: watching the queues
<!-- bite: dab8f0a2-a386-4d19-8627-75f35a57b4c5 -->

You'll want to know: how many jobs are waiting? Which failed, and why? A queue that's quietly growing is a problem you want to see on Tuesday, not discover on Friday.

The queue is a table, so it's one query away:

```bash
psql "$DATABASE_URL" -c "SELECT job_type, status, count(*) FROM apalis.jobs GROUP BY job_type, status ORDER BY job_type"
```

```text
 job_type | status | count
----------+--------+-------
 photos   | Done   |     1
 receipts | Done   |     2
```

`SELECT id, last_error FROM apalis.jobs WHERE status IN ('Failed', 'Killed')` lists what went wrong. Done jobs stay in the table, so the cleanup job is the place to delete old ones too (a practice below).

There's also **apalis-board**, a ready-made web page listing every queue and job, with their errors and a "retry" button. It shows job data and errors, so it must only ever be reachable by admins, never on the open internet. (One more reason job data holds ids, not personal details.) [[backend/frameworks/axum/08-production/083-observability-3|Observability 3]] turns the counts into graphs and alerts.

## Step 11: testing jobs
<!-- bite: a2411bad-0adb-421b-9df8-cba5636265a1 -->

**`TestApp` sets up apalis's tables.** `#[sqlx::test]` runs our migrations for each test's fresh database, but not apalis's. So `TestApp::new` and `TestApp::with` now begin with `jobs::setup(&pool).await`, which makes them `async`: every test says `TestApp::new(pool).await`. The order service's own tests in `src/orders/service.rs` call `jobs::setup` too, because a customer's order now adds a reminder.

**apalis's tables aren't checked when you compile.** sqlx's `query!` checks a query against your development database, which has only *our* tables until the API has run once. So tests that look at `apalis.jobs` use `sqlx::query_scalar(...)` without the `!`, which is checked when it runs instead.

`tests/jobs.rs` has six tests. The receipt one shows the transaction and the key working together:

```rust
#[sqlx::test]
async fn a_payment_queues_one_receipt_and_it_is_sent_once(pool: PgPool) {
    let app = TestApp::new(pool).await;
    let ada = app.user("ada@example.com", "customer").await;
    let order = app.order(&ada, app.dish("Jollof rice", 1500, 40).await).await;
    let started = app.post(&format!("/v2/orders/{order}/payments")).bearer(&ada).send().await;
    let reference = started.body["data"]["reference"].as_str().unwrap().to_owned();

    // The webhook, its retry and the app's check, all at once: one settles, so one receipt is queued.
    let seen = Seen { succeeded: true, amount: Kobo(150000), currency: "NGN".into() };
    join_all((0..3).map(|_| app.payments.settle(&reference, seen.clone()))).await;
    assert_eq!(waiting(&app.pool, "receipts").await, 1);

    // And the job itself, run twice, sends one email.
    let payment_id: i64 = sqlx::query_scalar!("SELECT id FROM payments").fetch_one(&app.pool).await.unwrap();
    let (store, outbox) = (PgPaymentStore::new(app.pool.clone()), Outbox::default());
    assert_eq!(send_receipt(&store, &outbox, payment_id).await.unwrap(), Ran::Done);
    assert_eq!(send_receipt(&store, &outbox, payment_id).await.unwrap(), Ran::Skipped);
    assert_eq!(*outbox.0.lock().unwrap(), [("ada@example.com".to_owned(), format!("Mama Put receipt for order {order}"))]);
}
```

`Outbox` is a fake `Mailer` that keeps emails in a `Vec` instead of sending them. The others:

1. `an_unpaid_order_gets_one_reminder_later`: Ada's order adds one reminder, due in about 15 minutes; a v1 order adds none; the reminder runs once.
2. `a_duplicate_job_leaves_the_transaction_alone`: a second job with the same key, in the same transaction, doesn't spoil it; and a job added in a transaction that rolls back was never added.
3. `a_photo_gets_a_thumbnail_unless_a_newer_one_came_first`: a real 2000 × 1000 PNG becomes 1200 × 600 and 400 × 400 JPEGs, the menu shows the thumbnail, a late job for an older photo is `Skipped`, and a missing file is hopeless.
4. `a_failing_job_is_tried_again` and `a_hopeless_job_is_tried_once`: step 7's table, kept as tests, running a real worker.

The worker tests need to stop the worker when the job is finished. A worker runs until it's told to stop, so the test races it against a loop that watches the job's status:

```rust
/// Runs a real worker on one `Flaky` job until it's finished. Returns how often it ran, and how it ended.
async fn run_worker(pool: &PgPool, job: Flaky) -> (usize, String) {
    jobs::setup(pool).await.unwrap();
    jobs::add(&mut pool.acquire().await.unwrap(), &job).await.unwrap();
    let tries = Arc::new(AtomicUsize::new(0));
    let worker = WorkerBuilder::new(job.key())
        .backend(jobs::storage::<Flaky>(pool))
        .retry(jobs::retries::<Flaky>())
        .data(tries.clone())
        .build(flaky);
    let finished = async {
        loop {
            tokio::time::sleep(Duration::from_millis(100)).await;
            let status: String = sqlx::query_scalar("SELECT status FROM apalis.jobs").fetch_one(pool).await.unwrap();
            if status == "Done" || status == "Killed" {
                return status;
            }
        }
    };
    tokio::select! {
        _ = worker.run() => unreachable!("a worker runs until it's stopped"),
        status = finished => (tries.load(Ordering::SeqCst), status),
    }
}
```

`tokio::select!` runs both futures at once on this one task, and takes whichever finishes first. When `finished` returns, the worker's future is dropped, which stops it. (I first tried `tokio::spawn` for the worker, and it didn't compile: "implementation of `FnOnce` is not general enough", one of the rough edges of lifetimes in async Rust. `select!` needs no spawning, so the problem never comes up.)

```bash
cargo test
```

All passing.

## The Rust in this lesson
<!-- bite: 5485cca6-3586-4d10-9cf9-0c7476d4ca1e -->

1. **`tokio::select!`**: Runs several futures at once and takes the first to finish; the others are dropped.
2. **`Arc<AtomicUsize>`** and **`fetch_add`**: A counter many tasks can add to safely, without a lock.
3. **`sqlx::query_scalar(...)` without the `!`**: The same query, checked when it runs instead of when it compiles, for tables your development database doesn't know.

(`src/bin/` programs are [[backend/frameworks/axum/05-what-real-products-need/044-background-jobs-2|Background Jobs 2]]' list; the trait constants, savepoints and `spawn_blocking` are [[backend/frameworks/axum/05-what-real-products-need/043-background-jobs-1|Background Jobs 1]]'.)

## Your project so far
<!-- bite: 7be37ce5-49ff-4009-8b50-c7c5dce08e1a -->

```text
mama-put/
├── src/
│   ├── bin/
│   │   └── worker.rs             ← grows: the two timetable workers (hourly check, nightly clean-up)
│   ├── maintenance.rs            ← NEW: CheckUnsettled, CleanUp (keyed by their tick), clean_up in bites
│   └── payments/
│       ├── store.rs              ← started_between: payments left started, 15 minutes to a day old
│       └── service.rs            ← check_unsettled: verify each, settle through the one place
└── tests/
    ├── common/mod.rs             ← TestApp::new and ::with are async, and set up apalis's tables
    └── jobs.rs                   ← NEW: 6 tests, two with a real worker
```

Only the new or changed files of this part are shown. The queue door, the work functions and the worker program are [[backend/frameworks/axum/05-what-real-products-need/043-background-jobs-1|Background Jobs 1]]' and [[backend/frameworks/axum/05-what-real-products-need/044-background-jobs-2|Background Jobs 2]]' trees.

## Common mistakes
<!-- bite: 41f41c14-a830-4d97-a637-21ff81c491c9 -->

1. **Trusting what was true when the job was added.** Fifteen minutes later, Ada may have paid. Look again.
2. **Retrying what can never work.** It wastes tries and hides real failures. Make it `hopeless`, and check it really stops.
3. **Very long jobs.** They can't stop politely in a deploy. Split them.

(Slow work in requests, whole objects in job data and CPU work on Tokio's threads are [[backend/frameworks/axum/05-what-real-products-need/043-background-jobs-1|Background Jobs 1]]'; outside-the-transaction adds, missing savepoints and layer order are [[backend/frameworks/axum/05-what-real-products-need/044-background-jobs-2|Background Jobs 2]]'.)

## Check your understanding
<!-- bite: 87f123f7-634a-40e4-b1ef-39ab076e8600 -->

Try each one before you open the answer. (The job-or-request, Postgres-queue, savepoint and receipt questions are [[backend/frameworks/axum/05-what-real-products-need/043-background-jobs-1|Background Jobs 1]]'; concurrency and hopeless questions are [[backend/frameworks/axum/05-what-real-products-need/044-background-jobs-2|Background Jobs 2]]'.)

1. <!-- q: open id="6611855d" -->
   Three workers run the timetable. Why does the hourly payment check run once, not three times?

   <details><summary>Answer</summary>

   Each timetable only adds a job, keyed by the moment it was meant for. The first one in wins, and the other two hit the unique key and are ignored. And the check ends in `settle`, which is safe twice anyway.

   </details>

2. <!-- q: mcq id="2e6ccbda" -->
   Ada's reminder job was added 15 minutes ago. Since then she has paid. What does the job do when it runs?

   - [ ] Sends the reminder anyway; it was queued fair and square
   - [x] Looks again, finds the order paid, and skips itself — the `WHERE` no longer matches
   - [ ] Fails, so it is retried until she actually pays

   <details><summary>Answer</summary>

   It skips. A job that runs later must check what is true now, not trust what was true when it was added — here, `paid_at IS NULL AND reminded_at IS NULL` finds nothing.

   </details>

3. <!-- q: open id="f870d2a7" -->
   A worker is killed mid-job (power cut, no polite shutdown). What happens to that job, and what makes it possible?

   <details><summary>Answer</summary>

   Every worker heartbeats into `apalis.workers` every 30 seconds. A job locked by a worker that missed its heartbeats is put back to `Pending`, and another worker takes it — the lease from [[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-3|Payments and Webhooks 3]], done for you. Which is also why every job must be safe to run twice.

   </details>

4. <!-- q: open id="b91d1277" -->
   It is Tuesday and a queue has been quietly growing. Which query shows what went wrong, and why is the queue being a table good news here?

   <details><summary>Answer</summary>

   `SELECT id, last_error FROM apalis.jobs WHERE status IN ('Failed', 'Killed')` lists the failures with their errors, and the group-by over `job_type, status` shows the growth. Because the queue is a Postgres table, watching it is one query away — no special dashboard needed to see it on Tuesday.

   </details>

5. <!-- q: exact id="ede92107" answer="900" -->
   The unpaid-order reminder is added with `add_after(..., REMIND_AFTER)`, 15 minutes out. In seconds, how long does the job wait in the table?

   <details><summary>Answer</summary>

   900 seconds: 15 × 60. It waits in Postgres, announced to no one — the worker's 5-second look is what finds it when its time comes, and a restart of either program loses nothing.

   </details>

## Practice
<!-- bite: b69f014c-4c16-48a4-a408-0ab803cdea54 -->

1. Make `clean_up` also delete `Done` jobs from `apalis.jobs` that finished more than a week ago, in bites.
2. Add `GET /v2/admin/queues` for admins, returning each queue's counts by status, with a new permission in the policy and a row in the permissions test.

**Done when** the group-by query shows the queues' counts; a payment still `started` after 15 minutes is checked at five past the hour and settled if Paystack says success; Ctrl+C stops the worker with "worker stopped" after running jobs finish; and `cargo test` passes, including the two real-worker tests.

## Before moving on
<!-- bite: c7fda08a-8a0c-47b6-a7c9-0b0948c3d598 -->

Mama Put now does its slow work in the background. Receipts, reminders and thumbnails happen without anyone waiting; every job is written in the same transaction as the change it's about, safe to run twice, tried again when it can help and never when it can't; and the timetable checks on payments and tidies up, once, however many workers run it.

But the payments lessons are not finished, and now they can be: a refund is a job too, sent by a worker and never twice, and the ledger it posts into is next. After that, one worry is left at lunchtime: the menu. Every phone opens the app and asks for it, hundreds of times a minute, and every time Postgres works it out again, though it changes a few times a day. Keeping the answer ready, and making sure it's never wrong, is caching — after the payments lessons end.

**Next:** [[backend/frameworks/axum/05-what-real-products-need/046-payments-and-webhooks-4|Payments and Webhooks 4]]. Refunds and a ledger that balances: every naira accounted for, fees included, and refunds that never go out twice.

## Related
<!-- bite: f127566a-8118-4873-9683-e1c1677606dd -->

- [[backend/frameworks/axum/05-what-real-products-need/044-background-jobs-2|Previous: Background Jobs 2]]
- [[backend/frameworks/axum/05-what-real-products-need/046-payments-and-webhooks-4|Next: Payments and Webhooks 4]]
- [[backend/frameworks/net-http/05-what-real-products-need/039-background-jobs-1|The same lesson in net/http]] — jobs in Redis with asynq, and the sweeper that needs
- [[backend/frameworks/axum/05-what-real-products-need/040-payments-and-webhooks-1|Payments and Webhooks 1]] — the hand-made queue this lesson starts from

## About this lesson
<!-- bite: d92b11a1-eacc-46e0-b7dd-39790acab56c -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, "What a scheduler you can trust is" bite, picture, tagged quiz split from parts 1–2, stale "lesson N" mentions now named links, `**Next:**` hand-off repointed to Payments and Webhooks 4, About corrected) without running the code again.
- **Level:** Advanced. Lesson 45, part 3 of 3 on background jobs, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.85 or later (built and checked with 1.96), apalis 1.2 with apalis-postgres and apalis-cron, jiff-cron 0.3 and image 0.25. Covers delayed jobs found by the worker's 5-second look, six-field Lagos cron patterns, a timetable that only adds jobs keyed by their moment, the hourly `CheckUnsettled` ending in `settle`, batched cleanup by `ctid`, polite shutdown with a 25-second drain and heartbeat rescue for killed workers, watching queues with SQL and apalis-board's admin-only warning, and testing jobs with a fake mailer, an async `TestApp`, unchecked `apalis.jobs` queries and a real worker stopped by `tokio::select!`.
- **Written:** split from the old lesson *Background Jobs and Queues* on 2026-12-10 into 3 parts; this is part 3. Brought to the standard on 2026-12-12. Earlier parts: [[backend/frameworks/axum/05-what-real-products-need/043-background-jobs-1|Background Jobs and Queues 1: Queues and a Worker]], [[backend/frameworks/axum/05-what-real-products-need/044-background-jobs-2|Background Jobs and Queues 2: Using Jobs Safely]].
