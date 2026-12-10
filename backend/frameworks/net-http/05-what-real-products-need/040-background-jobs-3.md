---
id: bbe4438d-2a0d-4d80-953c-29f420ef6d81
---

# Background Jobs and Queues 3: A Scheduler You Can Trust

**This lesson carries on from [[backend/frameworks/net-http/05-what-real-products-need/039-background-jobs-2|Background Jobs and Queues 2: Using Jobs Safely]].**

## Step 5: later, and on a timetable
<!-- bite: 7ff88ade-26be-4338-92ff-67c45553003f -->

**Delayed jobs.** Some work should happen *later*. Mama wants a "how was your food?" email an hour after an order is collected. That's `AskForReview` from step 2, with `asynq.ProcessIn(time.Hour)`: the job waits in Redis as **scheduled** and becomes ready after an hour. A restart of our API doesn't lose it, because it isn't in our API at all. Call it from `SetStatus` when an order becomes `collected`.

**Scheduled jobs.** Lesson 17's safety net, once an hour: check every payment still `started` after 15 minutes. And lesson 15's cleanup, once a night. asynq's **scheduler** adds a job each time a cron pattern comes round. In `cmd/worker`'s `run`, before `srv.Run`:

```go
lagos, err := time.LoadLocation("Africa/Lagos")
if err != nil {
	return err
}
scheduler := asynq.NewScheduler(redisOpt, &asynq.SchedulerOpts{Location: lagos})

every := []struct {
	cron string
	typ  string
	once time.Duration
}{
	{"5 * * * *", jobs.TypeCheckUnsettled, 50 * time.Minute},  // 5 past every hour
	{"*/10 * * * *", jobs.TypeSweepLostJobs, 9 * time.Minute}, // every 10 minutes
	{"30 3 * * *", jobs.TypeCleanUp, 23 * time.Hour},          // 3:30 every morning
}
for _, e := range every {
	_, err := scheduler.Register(e.cron, asynq.NewTask(e.typ, nil),
		asynq.Queue("maintenance"), asynq.Unique(e.once), asynq.MaxRetry(2))
	if err != nil {
		return fmt.Errorf("schedule %s: %w", e.typ, err)
	}
}
if getenv("RUN_SCHEDULER") == "true" {
	if err := scheduler.Start(); err != nil {
		return err
	}
	defer scheduler.Shutdown()
}
```

The **cron** pattern is five fields: minute, hour, day of the month, month, day of the week. `5 * * * *` means "minute 5, every hour, every day". `30 3 * * *` is "3:30 every morning", in Lagos time because of `Location`. `*/10` means "every 10th minute".

**Many workers, one timetable.** Each scheduler adds its jobs on its own. Run five worker processes, each with a scheduler, and five copies of "check unsettled payments" go in at 5 past the hour. Three layers stop that being a problem:

1. **Only one process runs the scheduler.** The worker starts it only when `RUN_SCHEDULER=true`, and you set that on exactly one worker. The others just run jobs. (The scheduler is tiny; if its process is down for a while, the jobs simply start late, and the sweeper catches up on anything that matters.)
2. **`asynq.Unique(e.once)` as a backstop**, for the minutes during a deploy when an old and a new scheduler both run. It makes asynq refuse a task identical (same type, same payload, same queue) to one already queued, with `ErrDuplicateTask`. But read the small print: the lock is let go as soon as the first task **finishes**, so a quick job that's already done doesn't block a late copy. `Unique` stops duplicates that pile up; it doesn't promise "once".
3. **Every scheduled job is safe to run twice.** Checking unsettled payments ends in `Settle`; the sweeper's re-queues are deduped by `TaskID`; deleting old rows twice deletes nothing the second time. That's the real guarantee, as it was for webhooks in lesson 17.

(The Express subject's BullMQ has a "job scheduler" that stores one schedule in Redis however many workers ask for it. asynq leaves that to you. Every queue library handles this differently; always check what yours actually promises.)

The maintenance handlers are plain functions too:

```go
// CheckUnsettled asks Paystack about payments that have been "started" for a while.
func (s *Service) CheckUnsettled(ctx context.Context) (int, error) {
	stuck, err := s.store.StartedBetween(ctx, 15*time.Minute, 24*time.Hour)
	if err != nil {
		return 0, err
	}
	for _, p := range stuck {
		seen, err := s.provider.Verify(ctx, p.Reference)
		if err != nil {
			return 0, err // the whole job retries; payments already settled are skipped next time
		}
		if _, err := s.Settle(ctx, p.Reference, seen); err != nil {
			return 0, err
		}
	}
	return len(stuck), nil
}
```

Every payment goes through the same `Settle` as the webhook and the verify route. That's three doors into one room, and the room is safe to enter twice.

`TypeCleanUp` runs three `DELETE`s: idempotency keys older than a day (lesson 15), received webhook events older than 30 days, and delivered webhooks older than 90. Each `DELETE` takes `LIMIT`-sized bites (`DELETE FROM ... WHERE ctid IN (SELECT ctid FROM ... LIMIT 5000)`, in a loop until nothing's deleted), so one huge delete never locks a busy table for minutes.

## Step 6: stopping workers politely
<!-- bite: a1572893-608c-4951-9028-4000f77bf2a2 -->

When you deploy a new version, the old worker gets a signal to stop (`SIGTERM`, or `SIGINT` when you press Ctrl+C). If it just died, the photo it was halfway through would be lost work, and a webhook halfway through might be sent twice.

`srv.Run` handles this for you. When the signal comes, asynq:

1. Stops taking new jobs.
2. Waits for running jobs to finish, for up to `ShutdownTimeout` (25 seconds in our config).
3. If some are still running after that, **cancels their contexts**, and puts those jobs back in the queue so another worker runs them again.
4. Returns from `Run`, so `run` returns, and every `defer` runs: the scheduler stops, and the database pool closes.

Point 3 is why every job handler must **respect its context**: pass `ctx` to every query and every HTTP call, and the job stops promptly when asked. The photo handler's `select` on `ctx.Done()` is the same idea, for a job waiting on the semaphore. A handler that ignores `ctx` can't be stopped, only killed.

Press Ctrl+C on `make worker` while a photo is processing, and watch it finish first.

This is also why jobs must be fairly short. A job that takes 20 minutes can't finish politely in the 25 seconds a deploy gives it. Split long work into many small jobs. Lesson 28 does the same for the web server.

## Step 7: the gap between Postgres and Redis
<!-- bite: 31265502-8f94-4357-b900-20b054934ccd -->

Look at the receipts code again:

```go
outcome, err := s.store.MarkSucceeded(ctx, reference) // Postgres
// ...
s.receipts.SendReceipt(ctx, p.ID)                      // Redis
```

Two different databases. If our app crashes between those two lines, or Redis is down for a moment, the payment is marked paid and the receipt job never exists. Nothing will ever send it. And there's no transaction that covers both Postgres and Redis.

The fix is to let **Postgres** be the truth, and check it now and then. Everything a job is about is already written down in Postgres: a paid payment with no `receipt_sent_at`, a webhook delivery with no `delivered_at`. So every 10 minutes, the sweeper looks for those and queues them again:

```go
func SweepLostJobs(ctx context.Context, payments LostReceipts, deliveries LostWebhooks, q Queue) error {
	ids, err := payments.PaidWithoutReceipt(ctx, 10*time.Minute)
	if err != nil {
		return err
	}
	for _, id := range ids {
		if err := q.SendReceipt(ctx, id); err != nil {
			return err
		}
	}
	hooks, err := deliveries.Undelivered(ctx, 10*time.Minute) // not delivered, not given up
	if err != nil {
		return err
	}
	for _, id := range hooks {
		if err := q.DeliverWebhook(ctx, id); err != nil {
			return err
		}
	}
	return nil
}
```

This is safe because of the `TaskID`s from step 2. If the job does exist (it's just waiting for its next retry), adding it again gets `ErrTaskIDConflict`, which `add` treats as success, and nothing happens. If it was really lost, now it exists. The "older than 10 minutes" stops the sweeper racing with work that was queued a second ago and is about to run. And `Undelivered` leaves out deliveries with a `gave_up_at`, so the sweeper doesn't bring the hopeless ones back to life every 10 minutes.

One detail about `TaskID`: asynq only remembers an ID while the job is in the queue (waiting, scheduled, retrying or archived). Once it **completes**, the ID is free again. That's exactly what we want for the sweeper (a finished receipt is never found by `PaidWithoutReceipt`, so it's never queued again), but it means the `TaskID` alone isn't a promise that work happens only once. The `ReceiptSentAt` check inside `SendReceipt` is.

There's a neater way to close this gap, where the job is written into Postgres *in the same transaction* as the change, and a relay moves it to the queue. That's the **outbox** in lesson 25. The sweeper is the simpler cousin, and for receipts it's enough.

## Step 8: watching the queues
<!-- bite: 02bfff40-a521-4edf-83d8-12908628e9c1 -->

You'll want to know: how many jobs are waiting? Which failed, and why? A queue that's quietly growing is a problem you want to see on Tuesday, not discover on Friday.

1. **The command line.** asynq's tool, added in "What to install":

   ```bash
   go tool asynq --uri redis://localhost:6379/0 stats
   go tool asynq --uri redis://localhost:6379/0 task ls --queue emails --state archived
   ```

   The first shows every queue's waiting, running, scheduled, retrying and archived counts; the second lists the jobs that failed for good, with their last error.

2. **An admin route.** `asynq.NewInspector(redisOpt)` reads the same numbers from Go. `GET /v2/admin/queues`, behind a new `admin:read-queues` action, returns each queue's sizes from `inspector.GetQueueInfo(name)`. Lesson 27 turns them into graphs and alerts.

3. **A dashboard.** **Asynqmon** is a ready-made web page that lists every queue and job, shows the errors, and has a "retry" button. It's very useful, and it shows job payloads and errors, so it must only ever be reachable by admins, never on the open internet. (That's one more reason job data holds IDs, not personal details.)

## Step 9: testing jobs
<!-- bite: d05b3b78-9180-484a-b11d-3a845e081f2f -->

**The work is plain functions**, so it's tested like services, with no Redis at all:

```go
func TestSendReceiptOnce(t *testing.T) {
	store := &fakeReceipts{details: ReceiptDetails{PaymentID: 17, OrderID: 42,
		Email: "ada@test.example", Name: "Ada", Amount: 300000}}
	mail := &recordingMailer{}

	first, err := SendReceipt(t.Context(), store, mail, 17)
	if err != nil || first != "sent" {
		t.Fatalf("first: %q, %v", first, err)
	}
	second, err := SendReceipt(t.Context(), store, mail, 17)
	if err != nil || second != "skipped" {
		t.Fatalf("second: %q, %v", second, err)
	}
	if len(mail.sent) != 1 || mail.sent[0] != "ada@test.example" {
		t.Errorf("sent %v, want exactly one, to Ada", mail.sent)
	}
}
```

(`fakeReceipts.MarkReceiptSent` sets `details.ReceiptSentAt`, as the real store does.)

**HTTP tests use a fake queue** that records what was asked. In `apptest`:

```go
type RecordingJobs struct {
	mu       sync.Mutex
	Receipts []int64
	Webhooks []string
	Photos   []string
}

func (j *RecordingJobs) SendReceipt(_ context.Context, id int64) error {
	j.mu.Lock()
	defer j.mu.Unlock()
	j.Receipts = append(j.Receipts, id)
	return nil
}

// DeliverWebhook and ProcessPhoto the same way.
```

Then a test can check "a signed `charge.success` webhook queues exactly one receipt, and sending it three times still queues one". (The fake records every call; asynq's `TaskID` is what dedupes in real life. So the test checks the more important thing: that only the call that really settled the payment asked at all.)

**An integration test with real Redis** checks the wiring once: start an `asynq.Server` on a test Redis database, add a job whose handler fails twice and then succeeds, and check it ran three times. Point it at a separate Redis database number (`redis://localhost:6379/15`), and empty it before each test with `FLUSHDB`, the same care as lesson 16's `_test` Postgres database. Put it behind the `integration` build tag, and use a `RetryDelayFunc` that returns a few milliseconds, so the test doesn't wait for real backoff.

## The Go in this lesson
<!-- bite: d975584e-e62f-48e7-9184-d7368e8b93c1 -->

1. **A second `main` package**, `cmd/worker`: One module can build many programs. Each folder under `cmd/` with `package main` is one, sharing everything in `internal/`.
2. **`asynq.NewTask(type, payload)`** and **`client.EnqueueContext(ctx, task, opts...)`**: A job is a type name and some bytes; options like `asynq.Queue`, `asynq.TaskID`, `asynq.MaxRetry`, `asynq.ProcessIn` and `asynq.Unique` are functional options, as in lesson 12.
3. **`errors.Is(err, asynq.ErrTaskIDConflict)`**: A sentinel error from a library, checked like our own.
4. **`fmt.Errorf("...: %w", asynq.SkipRetry)`**: Wrapping a library's sentinel so the library can recognise it in your error. Errors as values, carrying a message back to whoever runs your code.
5. **`func Decode[T any](t *asynq.Task) (T, error)`**: A generic helper, like lesson 6's, for job payloads.
6. **`asynq.NewServeMux()`** and **`mux.HandleFunc(type, func(ctx, *asynq.Task) error)`**: The same shape as `net/http`'s mux, for jobs: a type name instead of a path, an error instead of a response.
7. **`make(chan struct{}, 1)` as a semaphore**: Sending puts a token in; when it's full, the next sender waits. `struct{}` takes no memory; the channel only counts.
8. **`select` with `ctx.Done()`**: Wait for a token *or* for cancellation, whichever comes first, so waiting never outlives the job.
9. **`defer func() { <-photoSlot }()`**: Takes the token back out when the handler returns, however it returns.
10. **`image.Decode`**, **`image.NewRGBA`** and **`jpeg.Encode`**: Decode any registered format into pixels, make a new blank image, write pixels as a JPEG. `b.Dx()` and `b.Dy()` are a rectangle's width and height.
11. **`draw.CatmullRom.Scale(dst, dst.Bounds(), src, src.Bounds(), draw.Over, nil)`**: A high-quality scaler from `golang.org/x/image/draw`. `CatmullRom` is the slowest and best of its scalers; `ApproxBiLinear` is faster.
12. **`strings.TrimSuffix(name, path.Ext(name))`**: `path.Ext` gives `.jpg`; `TrimSuffix` takes it off the end.
13. **An anonymous struct slice for a table**, `[]struct{ cron, typ string; once time.Duration }`: The table-test shape, used in real code to keep a list of similar things readable.
14. **`asynq.ErrorHandlerFunc(func(...))`**: A function type with a method, so a plain function satisfies an interface. It's `http.HandlerFunc` from lesson 1, in another library.

## Your project so far
<!-- bite: d199d064-462a-491b-bf27-6636578008e2 -->

```text
mama-put/
├── .env                           ← REDIS_URL; RUN_SCHEDULER=true on one worker only
├── Makefile                       ← worker target
├── go.mod                         ← hibiken/asynq; x/image; asynq CLI as a tool
├── migrations/
│   └── 013_job_bookkeeping.sql    ← NEW: receipt_sent_at, photo_large/photo_thumb, gave_up_at
├── cmd/
│   ├── api/main.go                ← builds jobs.Client; the sender goroutine is gone
│   └── worker/main.go             ← NEW: the worker: handlers, queues and weights, retries, scheduler
└── internal/
    ├── jobs/                      ← NEW: the one door into asynq
    │   ├── jobs.go                ← types, payloads, Client (TaskIDs, queues, retries, delays)
    │   └── handlers.go            ← Decode[T] (bad payloads skip retries)
    ├── payments/
    │   ├── service.go             ← Settle queues a receipt on Paid; CheckUnsettled
    │   ├── receipts.go            ← NEW: SendReceipt (send, then mark), Mailer, LogMailer
    │   └── postgres.go            ← ReceiptDetails, MarkReceiptSent, StartedBetween, PaidWithoutReceipt
    ├── menu/
    │   ├── process.go             ← NEW: ProcessPhoto, fit, square, writeJPEG
    │   ├── handlers.go            ← upload queues the photo job
    │   └── postgres.go            ← SetProcessedPhoto (only if the photo hasn't changed)
    ├── webhooks/
    │   ├── deliver.go             ← NEW: Deliver, one delivery, for the job
    │   ├── sender.go              ← send and Backoff stay; Run, RunOnce and ClaimDue are gone
    │   └── deliveries.go          ← Enqueue returns the ID; Undelivered; MarkGaveUp
    ├── maintenance/
    │   └── maintenance.go         ← NEW: SweepLostJobs, CleanUp in small bites
    └── apptest/
        └── jobs.go                ← NEW: RecordingJobs
```

## Common mistakes
<!-- bite: 53a65bba-70ae-4cb2-a450-fe044b577a72 -->

1. **Putting objects in job payloads.** They go stale, they leak personal data into Redis and logs, and they fill memory. Send IDs, read fresh data in the worker.
2. **No `TaskID`.** Then every repeat of the trigger adds another job. Name the work.
3. **Retrying hopeless jobs.** A file that won't decode won't decode on try five. Wrap `asynq.SkipRetry`.
4. **Catching an error in a handler and returning `nil`.** asynq thinks the job worked, and never retries it. Return the error.
5. **Not asking "what if it runs twice?"** Every job runs at least once, and sometimes twice. Decide which way to be wrong, on purpose.
6. **A scheduler in every worker.** Five workers, five runs an hour. Run it in one, and make the jobs safe to repeat anyway.
7. **Trusting Redis to remember everything.** A job can be lost between Postgres and Redis. Keep the truth in Postgres, and sweep.
8. **Ignoring `ctx` in handlers.** Then a deploy can't stop them, only kill them.
9. **Long jobs.** They can't finish in a shutdown. Split them.
10. **Redis set to evict keys.** Queues silently lose jobs. Use `noeviction` for the queue's Redis.
11. **A queue dashboard on the open internet.** It shows payloads and errors. Admins only.
12. **Huge `DELETE`s in cleanup jobs.** They lock busy tables. Delete in bites.

## Check your understanding
<!-- bite: 6434cba7-2804-4f26-b551-a7475935c76f -->

1. Which of these should be a job: sending the receipt; taking the portions; telling Okada Riders an order is ready; checking the Idempotency-Key? Why?
2. The receipt job sends the email, then the worker crashes before marking it sent. What happens next, and why was that the better way to be wrong?
3. Why does `SendReceipt` check `ReceiptSentAt`, when the job already has a `TaskID`?
4. You run three workers. How many times does the hourly payment check run, and what makes that safe?
5. Redis is down for ten seconds just as Ada's payment settles. Follow her receipt: how does it still get sent?
6. Why does the photo handler use a channel when asynq already has a `Concurrency` setting?

<details>
<summary>Answers, after your attempt</summary>

1. The receipt and the Okada Riders message are jobs: Ada doesn't need them in her answer, and both talk to services that can be slow or down. Taking the portions and checking the key are not: the answer depends on them, and if they fail, the request must fail.
2. asynq sees the job was never finished and runs it again; `ReceiptSentAt` is still empty, so Ada gets a second receipt. The other order (mark, then send) would risk her getting none. For a receipt, a duplicate is a small annoyance; a missing one is a customer with no proof of payment.
3. Because asynq only remembers a `TaskID` while the job is in the queue. Once it completes, the same ID can be added again (the sweeper, an admin's retry button). And a job can run twice after a crash. The `TaskID` stops most repeats; the check in the work itself is what guarantees it.
4. Normally once, because only the worker with `RUN_SCHEDULER=true` adds it. During a deploy, an old and a new scheduler might both add it; `Unique` refuses the second while the first is still queued or running, and if a copy slips through anyway, the check ends in `Settle`, which is safe to run twice. The promise comes from the job being safe to repeat, not from the queue.
5. `MarkSucceeded` works (Postgres is fine), and `SendReceipt` fails to queue (Redis is down). The failure is logged and the webhook still gets its 200. Within 10 minutes, the sweeper finds a paid payment with no `receipt_sent_at`, older than 10 minutes, and queues it. Redis is back by then, and the worker sends it.
6. Because asynq's concurrency is for the whole worker, across every queue. Ten email jobs at once is fine; ten photos at once would fight over the CPU. The channel limits photos alone to one at a time, while emails and webhooks keep using the other slots.

</details>

## Practice
<!-- bite: 4cea7c7d-ae5a-4057-9d96-37c53ad9ca0b -->

1. Write `square(img, n)`: crop the largest centred square from the image, then scale it to `n` by `n`. Test it with an `image.NewRGBA` of 800 by 600, and check the result is 400 by 400.
2. Write `TypeCleanUp`'s three bite-sized `DELETE`s, and an integration test that inserts 12,000 old idempotency keys and checks they're all gone after one run.
3. Make the worker's error handler set `gave_up_at` when a `webhook:deliver` job fails for good, and write `Undelivered` so the sweeper skips those.
4. Add `GET /v2/admin/queues` with `asynq.NewInspector`, behind a new `admin:read-queues` action (and a `TestPermissions` row).
5. Read the EXIF orientation of uploaded JPEGs (a small library such as `github.com/rwcarlsen/goexif` can), and rotate the pixels before writing the large and thumbnail copies.

**Done when** paying for an order logs a receipt email from the worker (not the API); marking an order ready delivers the Okada webhook through a job, with lesson 17's signature; an uploaded photo gets large and thumbnail copies within seconds; `go tool asynq stats` shows the four queues; stopping Redis for a minute and starting it again still ends with every receipt sent; and `make test` passes.

## Before moving on
<!-- bite: 972bba99-269e-4dfd-b0a7-0b275cba9ace -->

Mama Put API now does slow work in the background. The API just writes a note; a separate worker sends receipts, delivers webhooks, processes photos, checks unsettled payments every hour and cleans up every night, with retries, priorities, and schedules that are safe however many workers there are. And Postgres stays the truth: anything Redis loses, the sweeper finds.

With Redis in the house, a different question comes up. Every phone that opens the app asks for the menu. Every time, we ask Postgres, which reads the same forty dishes and builds the same JSON. Lunchtime means thousands of identical answers, worked out from scratch. That's caching, the next lesson.

## Related
<!-- bite: 99d8085e-ebb0-40ee-b923-2623a420de8b -->

- [[backend/frameworks/net-http/05-what-real-products-need/043-caching-1|Next: Caching with Redis]]
- [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries]] — why "at least once" needs work that's safe twice
- [[backend/frameworks/express/05-what-real-products-need/038-background-jobs-1|The same lesson in Express]] — BullMQ and job schedulers
- [[backend/frameworks/net-http/05-what-real-products-need/035-payments-and-webhooks-1|Payments and Webhooks]] — the hand-made queue this replaces

## About this lesson
<!-- bite: 9f5eff77-99c7-48a6-820e-d75cc1a8c925 -->

**Level:** Advanced. Lesson 18 of the [[backend/frameworks/net-http/index|net/http]] subject. Written for Go 1.24 or later, asynq and Redis 7, with `golang.org/x/image/draw`. Covers what belongs in a job, Redis settings for a queue, one package as the door into asynq with task IDs and small payloads, a worker program with weighted queues, a semaphore for CPU work, per-type retry delays and `SkipRetry`, delayed and scheduled jobs (one scheduler, `Unique` as a backstop, jobs safe to repeat), graceful shutdown and context, a sweeper for the Postgres-to-Redis gap, watching queues, and testing jobs as plain functions.

Split from the old lesson *Background Jobs and Queues* on 2026-12-10 into 3 parts, without re-checking the content; this is part 3. Earlier parts: [[backend/frameworks/net-http/05-what-real-products-need/038-background-jobs-1|Background Jobs and Queues 1: Queues and a Worker]], [[backend/frameworks/net-http/05-what-real-products-need/039-background-jobs-2|Background Jobs and Queues 2: Using Jobs Safely]].
