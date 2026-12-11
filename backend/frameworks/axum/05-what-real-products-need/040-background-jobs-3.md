---
id: afc0df0b-fcca-4ef1-bda6-7e7d99cdae44
---

# Background Jobs and Queues 3: A Scheduler You Can Trust

**This lesson carries on from [[backend/frameworks/axum/05-what-real-products-need/039-background-jobs-2|Background Jobs and Queues 2: Using Jobs Safely]].**

## Step 8: later, and on a timetable
<!-- bite: e4efc6d6-a6ec-4413-8913-0055a57dba9b -->

**Delayed jobs.** The reminder is `add_after(..., REMIND_AFTER)`, which sets the job's `run_at` 15 minutes ahead. It waits in the table, and a restart of the API or the worker doesn't lose it, because it isn't in either program at all. Postgres only announces jobs that are due *now*, so the worker's 5-second look in `storage` is what finds it when its time comes.

**Scheduled jobs.** Lesson 17's safety net, once an hour: ask Paystack about every payment still `started` after 15 minutes. And lesson 15's cleanup, once a night. In the worker above, two `CronScheduler`s tick on a timetable in Lagos time.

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

And if a worker *doesn't* stop politely (the machine loses power, or it's killed after the 25 seconds)? Every worker writes a heartbeat to `apalis.workers` every 30 seconds. A job locked by a worker that has missed its heartbeats is put back to `Pending`, and another worker takes it. That's the lease from lesson 17, done for you, and it's also why every job must be safe to run twice.

This is why jobs should be short. A job that takes 20 minutes can't finish politely in the 25 seconds a deploy gives it. Split long work into many small jobs. Lesson 38 does the same for the web server.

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

There's also **apalis-board**, a ready-made web page listing every queue and job, with their errors and a "retry" button. It shows job data and errors, so it must only ever be reachable by admins, never on the open internet. (One more reason job data holds ids, not personal details.) Lesson 37 turns the counts into graphs and alerts.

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

60 tests, all passing.

## The Rust in this lesson
<!-- bite: 5485cca6-3586-4d10-9cf9-0c7476d4ca1e -->

1. **`src/bin/`**: Each file there is a separate program, built with the library as a dependency. `cargo run --bin worker` runs one by name.
2. **A trait with associated constants**, `const QUEUE: &'static str;`: Each type that implements `Job` says its own queue and tries, and generic code reads them as `J::QUEUE`.
3. **Generic functions over a trait**, `fn add<J: Job>(...)`: One function for every kind of job. `jobs::storage::<SendReceipt>(&pool)` picks the kind with a turbofish.
4. **`conn.begin()` inside a transaction**: sqlx makes a savepoint, and dropping it without `commit` rolls back to it, not the whole transaction.
5. **`&mut tx` where a `&mut PgConnection` is wanted**: A transaction derefs to its connection, so it can be passed anywhere a connection can.
6. **`Box<dyn Error + Send + Sync>`** and **`.is::<T>()`**: Any error at all, boxed, so `?` works with every error type. `is` asks what type is really inside the box.
7. **`tokio::task::spawn_blocking(move || ...)`**: Runs CPU-heavy or blocking code on a thread kept for it, and gives back a future for the result.
8. **`match` with a binding and a guard**, `Err(e) if e.kind() == ErrorKind::NotFound => ...`, and **`read => read?`**: A name in a pattern catches whatever is left.
9. **`rsplit_once('.')`** and **`map_or`**: Splits at the *last* dot. `map_or(default, f)` gives `default` for `None`, or `f` of the value.
10. **`{ let (deps, me) = (deps.clone(), me.clone()); move |_| ... }`**: A block whose last expression is a closure. Clone first, then `move` the clones in, so the closure owns everything it uses and can be called again.
11. **`tokio::select!`**: Runs several futures at once and takes the first to finish; the others are dropped.
12. **`Arc<AtomicUsize>`** and **`fetch_add`**: A counter many tasks can add to safely, without a lock.
13. **`[profile.dev.package.image] opt-level = 3`**: Optimises one dependency in development builds, leaving your own code quick to compile.
14. **`sqlx::query_scalar(...)` without the `!`**: The same query, checked when it runs instead of when it compiles, for tables your development database doesn't know.

## Your project so far
<!-- bite: 7be37ce5-49ff-4009-8b50-c7c5dce08e1a -->

```text
mama-put/
├── Cargo.toml                    ← apalis, apalis-postgres, apalis-cron (jiff), jiff-cron, image; image crates optimised in dev
├── migrations/
│   └── 0010_job_bookkeeping.sql  ← NEW: payments.receipt_sent_at, orders.reminded_at, dishes.photo_thumb
├── src/
│   ├── main.rs                   ← jobs::setup; jobs::Queue in the state; no more webhook sender here
│   ├── bin/
│   │   └── worker.rs             ← NEW: the worker program: a worker per queue, the timetable, the webhook sender
│   ├── lib.rs                    ← AppState.jobs
│   ├── jobs/mod.rs               ← NEW: Job, add/add_after (savepoint, keys), storage (LISTEN + 5 s), retries, hopeless, Queue
│   ├── mail.rs                   ← NEW: Mailer, LogMailer
│   ├── maintenance.rs            ← NEW: CheckUnsettled, CleanUp (keyed by their tick), clean_up in bites
│   ├── money.rs                  ← Kobo::naira_text
│   ├── menu/
│   │   ├── process.rs            ← NEW: ProcessPhoto: re-encode on spawn_blocking, thumbnail, newer photo wins
│   │   ├── photos.rs             ← upload queues the photo job (logged, not refused, if it can't)
│   │   └── store.rs, model.rs, versions.rs ← photo_thumb, set_processed_photo, thumbnailUrl
│   ├── orders/
│   │   ├── reminders.rs          ← NEW: RemindUnpaid, 15 minutes later, looks again before sending
│   │   └── store.rs              ← the reminder added in the order's transaction
│   └── payments/
│       ├── receipts.rs           ← NEW: SendReceipt: send, then mark sent
│       ├── store.rs              ← the receipt added in the settling transaction; receipt details; started_between
│       └── service.rs            ← check_unsettled
└── tests/
    ├── common/mod.rs             ← TestApp::new and ::with are async, and set up apalis's tables
    └── jobs.rs                   ← NEW: 6 tests, two with a real worker
```

## Common mistakes
<!-- bite: 41f41c14-a830-4d97-a637-21ff81c491c9 -->

1. **Doing slow work in the request.** The customer waits for your email provider. Add a job.
2. **Adding the job outside the transaction it belongs to.** A crash in between loses it, or adds one for nothing. Pass the transaction to `jobs::add`.
3. **Adding a job inside a transaction without a savepoint.** One duplicate key spoils the whole transaction.
4. **Putting whole objects in job data.** Stale by the time it runs, and personal data in dashboards and logs. Put ids in, and read the rest when it runs.
5. **Jobs that aren't safe to run twice.** They will run twice. Decide which way to be wrong, and check what's already done first.
6. **Trusting what was true when the job was added.** Fifteen minutes later, Ada may have paid. Look again.
7. **Retrying what can never work.** It wastes tries and hides real failures. Make it `hopeless`, and check it really stops.
8. **Heavy CPU work on Tokio's own threads.** It stalls everything else. Use `spawn_blocking`, and keep heavy queues at a low concurrency.
9. **`retry` before `concurrency`.** Each retry takes another slot. Limit first, then retry.
10. **Two worker programs with the same worker names.** apalis can't tell them apart. Make each name unique.
11. **Very long jobs.** They can't stop politely in a deploy. Split them.

## Check your understanding
<!-- bite: 87f123f7-634a-40e4-b1ef-39ab076e8600 -->

1. Which of these belong in a job, and why: taking the plates, sending a receipt, making a thumbnail?
2. Why does putting the jobs in Postgres remove the need for net/http's sweeper?
3. `add_after` uses a savepoint. What would go wrong without it, in the payment's transaction?
4. The receipt job sends first and marks sent second. What does a crash between the two cost, and why is that the better way round?
5. Why does the photo worker run one job at a time, when the receipt worker runs four?
6. A hopeless job written as our own error type was still tried four times. Why, and what fixed it?
7. Three workers run the timetable. Why does the hourly payment check run once, not three times?
8. Why do the webhooks to Okada Riders stay in lesson 17's table instead of becoming apalis jobs?

<details>
<summary>Answers, after your attempt</summary>

1. Taking the plates stays in the request: if it fails, the answer must say so. The receipt is a job: Ada doesn't need it in the answer, and the email service can be slow or down. The thumbnail is a job: it's heavy CPU work, and the original photo shows until it's ready.
2. Because the job is written in the same transaction as the payment. If anything fails, both roll back; if it commits, both are there. With the queue in Redis, a crash between the two writes loses the job, so something must look for lost jobs later.
3. Postgres spoils a whole transaction when one statement fails. If the receipt's key was already taken, the failed insert would make the payment's transaction fail too. The savepoint undoes only the insert.
4. Two receipts instead of one. The other way round, a crash would mean no receipt at all, which is worse: Ada would have paid with nothing to show for it.
5. Photos are CPU work: on a small server, two at once each take twice as long, and they slow everything else. Receipts mostly wait on the network, so four at once cost almost nothing.
6. The retry layer stopped, but the job was saved as `Failed` with attempts left, and apalis hands those out again at once. Returning an `AbortError` marks it `Killed`, which is never handed out again.
7. Each timetable only adds a job, keyed by the moment it was meant for. The first one in wins, and the other two hit the unique key and are ignored. And the check ends in `settle`, which is safe twice anyway.
8. Their retries can wait hours, and apalis's retries wait in the worker's memory, holding a concurrency slot. The table's `next_attempt_at` and lease handle long waits properly.

</details>

## Practice
<!-- bite: b69f014c-4c16-48a4-a408-0ab803cdea54 -->

1. Add `AskForReview`: an email an hour after an order is `collected`, asking how the food was. Add it in the same transaction as the status change. (Hint: `OrderEvents` gains a `collected` method, or `set_status` gets the job's door.)
2. Make `clean_up` also delete `Done` jobs from `apalis.jobs` that finished more than a week ago, in bites.
3. Add `GET /v2/admin/queues` for admins, returning each queue's counts by status, with a new permission in the policy and a row in the permissions test.
4. Write a test that a photo that isn't really an image (HTML named `.png`) is hopeless.
5. Run two worker programs at once, add 20 receipts, and check from the log that each was sent once.

**Done when** paying for an order logs its receipt email from the worker within a second; an unpaid order has a reminder due in 15 minutes; an uploaded photo gains a `thumbnailUrl`; Ctrl+C stops the worker with "worker stopped"; and `cargo test` runs 60 tests and passes.

## Before moving on
<!-- bite: c7fda08a-8a0c-47b6-a7c9-0b0948c3d598 -->

Mama Put now does its slow work in the background. Receipts, reminders and thumbnails happen without anyone waiting; every job is written in the same transaction as the change it's about, safe to run twice, tried again when it can help and never when it can't; and the timetable checks on payments and tidies up, once, however many workers run it.

One worry is left at lunchtime: the menu. Every phone opens the app and asks for it, hundreds of times a minute, and every time Postgres works it out again, though it changes a few times a day. Keeping the answer ready, and making sure it's never wrong, is caching: the next lesson.

## Related
<!-- bite: f127566a-8118-4873-9683-e1c1677606dd -->

- [[backend/frameworks/axum/05-what-real-products-need/043-caching-1|Next: Caching]]
- [[backend/frameworks/net-http/05-what-real-products-need/039-background-jobs-1|The same lesson in net/http]] — jobs in Redis with asynq, and the sweeper that needs
- [[backend/frameworks/axum/05-what-real-products-need/035-payments-and-webhooks-1|Payments and Webhooks]] — the hand-made queue this lesson starts from
- [[backend/frameworks/axum/02-the-core-backend/004-middleware|Middleware]] — Tower layers, and why their order matters

## About this lesson
<!-- bite: d92b11a1-eacc-46e0-b7dd-39790acab56c -->

**Level:** Advanced. Lesson 18 of the [[backend/frameworks/axum/index|Axum]] subject. Written for Rust 1.85 or later (built and checked with 1.96), apalis 1.2 with apalis-postgres and apalis-cron, jiff-cron 0.3 and image 0.25. Covers what belongs in a job, why the queue lives in Postgres and how that closes the gap a Redis queue needs a sweeper for, a `Job` trait with keys, adding jobs inside a transaction with a savepoint, `LISTEN`/`NOTIFY` with a polling fallback for delayed jobs, receipts, reminders and photo re-encoding on `spawn_blocking` as plain functions safe to run twice, a worker program in `src/bin` with a worker per queue, Tower concurrency and retry layers and their order, retries tested for real and `AbortError` for hopeless jobs, delayed jobs, a timetable deduplicated by keys, batched cleanup, polite shutdown and heartbeats, watching the queue with SQL, and testing jobs with a fake mailer and real workers.

Split from the old lesson *Background Jobs and Queues* on 2026-12-10 into 3 parts, without re-checking the content; this is part 3. Earlier parts: [[backend/frameworks/axum/05-what-real-products-need/038-background-jobs-1|Background Jobs and Queues 1: Queues and a Worker]], [[backend/frameworks/axum/05-what-real-products-need/039-background-jobs-2|Background Jobs and Queues 2: Using Jobs Safely]].
