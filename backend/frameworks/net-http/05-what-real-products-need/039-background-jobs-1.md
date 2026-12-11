---
id: 0481f0d8-e356-49fb-961d-41ba81bce203
---

# Background Jobs and Queues 1: Queues and a Worker

A payment lands and Ada should get a receipt — but her request has already answered. How does work that nobody is waiting for still happen, reliably, after the answer was sent?

## Before you start
<!-- bite: bbc2082b-451a-4a55-b793-f3b8a6c0e8a3 -->

You should have:

1. Finished [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3]], with payments, the Okada Riders webhooks and their hand-made sender loop.
2. Docker, for running Redis next to Postgres.

After this lesson you will be able to:

1. Decide which work belongs in the request and which belongs in a job.
2. Run Redis for a queue, and add jobs with asynq through one small door the rest of the app knows nothing about.
3. Write a worker program with its own `run`, handlers that are plain functions, retries, and failures that should never be retried.
4. Ask of every job "what if it runs twice?", and choose the safe direction for each kind of work.

## What a background job is
<!-- bite: b23fca7f-ba57-4388-8461-ff3d163af97e -->

**A background job is a piece of work the server writes down to do *later*, instead of doing it while the customer waits, and a queue is where those jobs wait until a worker picks them up.** Receipts, emails, image processing, calls to slow partners: the customer's request just leaves a note saying "please do this", answers at once, and a separate program does the work, retrying it if it fails.

This is part 1 of 3 on background jobs. Here we build the queue and the worker as a second program. Part 2 uses jobs safely — dedupe, the Postgres–Redis gap, polite shutdown. Part 3 puts them on a timetable with a scheduler Mama can trust.

## Where we stopped
<!-- bite: 4d250f8f-c037-4ff1-8542-fe2b3d5c4c6a -->

At the end of [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3]] we had built, without saying so, a little job queue: the `webhook_deliveries` table, a goroutine that wakes every 5 seconds, a lease so two servers don't send the same webhook, backoff with jitter.

It works. But look at what's coming:

1. **Receipts.** When a payment succeeds, Ada should get an email.
2. **Photos.** [[backend/frameworks/net-http/04-who-can-do-what/031-security-2|Security 2]] said real systems re-encode every uploaded photo and make smaller copies. That's a second or two of hard work per photo.
3. **The safety net.** [[backend/frameworks/net-http/05-what-real-products-need/037-payments-and-webhooks-2|Payments and Webhooks 2]] promised an hourly check on payments still `started`, in case a webhook never arrived.
4. **Cleaning up.** [[backend/frameworks/net-http/04-who-can-do-what/033-idempotency-2|Idempotency 2]] promised that old idempotency keys would be deleted after a day.
5. **Webhooks** to Okada Riders, which already have their own loop.

Write a table, a loop and a lease for each, and you have five little queues, each with its own bugs. Time for a real one.

## Think of it like this
<!-- bite: 87f7393e-7900-495c-a682-e0c062874773 -->

At Mama Put, the person who takes your order isn't the person who cooks it. The waiter writes your order on a slip and pins it to the board in the kitchen. Then he's free to take the next customer's order.

The cooks take slips off the board, one at a time, and cook. If there's a rush, Mama calls in another cook, and two people take slips off the same board. If a cook burns a pot, he puts the slip back up and tries again.

The board is the queue. Each slip is a job. The cooks are workers. And the waiter, who just pins slips up and moves on, is our API.

**Where the picture stops working.** At Mama Put, if the board falls off the wall, the slips are on the floor and someone picks them up. In software, if the queue loses a job, nobody knows it was ever there. So we'll keep the truth in Postgres too, and check it now and then.

## Terms used in this lesson
<!-- bite: 450966c0-f8cc-4e55-acde-c5f36e0a383f -->

1. **Job**: This is also called a **task**. It's one piece of work to do later, with a type and a little data, like `receipt:send` with `{"paymentId": 17}`.
2. **Queue**: This is where jobs wait. Ours live in Redis.
3. **Producer**: This is the code that adds jobs. Our API is a producer.
4. **Worker**: This is the code that takes jobs from a queue and runs them. Ours is its own program, `cmd/worker`, separate from the web server.
5. **Concurrency**: This is how many jobs one worker runs at the same time.
6. **Retry** and **backoff**: A retry runs a failed job again; backoff is waiting longer between each try.
7. **Delayed job**: This is a job that shouldn't start until a certain time, like "in an hour".
8. **Scheduled job**: This is a job added again and again on a timetable, like "at five past every hour", written as a **cron** pattern.
9. **Archived job**: This is asynq's name for a job that failed for good: it ran out of retries, or was told not to retry. It's kept so a person can look.
10. **Redis**: This is an in-memory database. asynq uses it to hold queues, because Redis can hand jobs out very fast, and safely, to many workers at once.

## Step 1: what goes in a job?
<!-- bite: 55a1ff0f-b599-404e-8167-27c7dee7bb25 -->

Ask one question about every piece of work in a request: **does the customer need the result in this answer?**

| Work | Needs it now? | Where it goes |
|---|---|---|
| Check the order, take the portions, write the row | Yes: the answer says "order placed" | In the request |
| Mark the payment paid (from the webhook) | Yes: it *is* the webhook's job | In the request |
| Send the receipt email | No | A job |
| Tell Okada Riders the order is ready | No | A job |
| Re-encode a photo and make a thumbnail | No: show the original until it's done | A job |
| Check payments stuck in `started` | Nobody asked; it's on a timer | A scheduled job |

Two more signs something should be a job:

1. **It talks to a service that can be slow or down.** Email providers, partners' servers. You don't want their bad day to become your customer's error.
2. **It's heavy.** Resizing an image uses a CPU core for a second or more. Go runs every request in its own goroutine, so one slow photo doesn't freeze other requests the way it would in Node. But it still uses a whole core, and twenty photos at once on a two-core server would make every request slow. Heavy work belongs on machines you can size and count separately.

And one sign it should **not**: if the work failing must make the request fail. "Take the portions" can't be a job, because if it fails, Ada must hear "sorry, finished", not "order placed".

## What to install
<!-- bite: 4b0cae48-4c2b-4494-87e1-03e6fb179b41 -->

Start Redis in Docker:

```bash
docker run -d --name mama-put-redis -p 6379:6379 redis:7 \
  redis-server --appendonly yes --maxmemory-policy noeviction
```

The two settings matter for a queue:

1. **`--appendonly yes`** writes every change to disk too. Without it, restarting Redis empties every queue.
2. **`--maxmemory-policy noeviction`** says "if memory is full, refuse new data; never delete old data to make room". Some Redis setups quietly delete keys when memory runs low, which is fine for a cache ([[backend/frameworks/net-http/05-what-real-products-need/044-caching-1|Caching with Redis 1]]) and terrible for a queue: your jobs would just disappear.

Then the queue library, and the Go team's image package for resizing:

```bash
go get github.com/hibiken/asynq
go get golang.org/x/image/draw
```

**asynq** is the job queue most Go projects reach for: jobs in Redis, retries with backoff, delays, schedules, unique jobs, and a web dashboard. (It's the Go cousin of BullMQ in the Express subject, and of Sidekiq in Ruby.) And its command-line tool, for looking inside the queues:

```bash
go get -tool github.com/hibiken/asynq/tools/asynq
```

In `.env`:

```text
REDIS_URL=redis://localhost:6379/0
```

## Seeing the queue and the worker
<!-- bite: 8bbd8294-6fbe-45ac-b9f9-0fdc8a432d40 -->

Two programs, one board: the API pins slips up and answers, the worker cooks.

![Two programs and a queue: the API (producer) adds small jobs carrying only ids to queues in Redis (emails, webhooks, photos, maintenance); cmd/worker takes them off and runs the handlers, which read the truth from Postgres. A failed job is retried with backoff — webhooks reuse Payments and Webhooks 3's 30 s doubling to a 6 h cap, with jitter — and a job that runs out of attempts is archived for a person to see](../../../images/nh-queue.svg)

## Step 2: the jobs, and one door into them
<!-- bite: 7a62427b-f056-444d-a8aa-3bac6f5c9332 -->

Each kind of job has a **type** (a name) and a **payload** (its data, as JSON). `internal/jobs/jobs.go`:

```go
// Package jobs is the one door into the job queue. Nothing else imports asynq.
package jobs

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"time"

	"github.com/hibiken/asynq"
)

const (
	TypeSendReceipt    = "receipt:send"
	TypeDeliverWebhook = "webhook:deliver"
	TypeProcessPhoto   = "photo:process"
	TypeAskForReview   = "review:ask"

	// Maintenance jobs, added on a timetable (step 5).
	TypeCheckUnsettled = "payments:check-unsettled"
	TypeSweepLostJobs  = "jobs:sweep-lost"
	TypeCleanUp        = "maintenance:clean-up"
)

type ReceiptPayload struct {
	PaymentID int64 `json:"paymentId"`
}

type WebhookPayload struct {
	DeliveryID string `json:"deliveryId"`
}

type PhotoPayload struct {
	DishID   int64  `json:"dishId"`
	FileName string `json:"fileName"`
}

type ReviewPayload struct {
	OrderID int64 `json:"orderId"`
}

// Client adds jobs. The API holds one.
type Client struct{ c *asynq.Client }

func NewClient(redis asynq.RedisConnOpt) *Client { return &Client{c: asynq.NewClient(redis)} }

func (c *Client) Close() error { return c.c.Close() }

func (c *Client) add(ctx context.Context, typ string, payload any, opts ...asynq.Option) error {
	data, err := json.Marshal(payload)
	if err != nil {
		return err
	}
	_, err = c.c.EnqueueContext(ctx, asynq.NewTask(typ, data), opts...)
	if errors.Is(err, asynq.ErrTaskIDConflict) {
		return nil // already queued: adding it again is harmless, which is the point
	}
	if err != nil {
		return fmt.Errorf("queue %s: %w", typ, err)
	}
	return nil
}

func (c *Client) SendReceipt(ctx context.Context, paymentID int64) error {
	return c.add(ctx, TypeSendReceipt, ReceiptPayload{paymentID},
		asynq.Queue("emails"), asynq.TaskID(fmt.Sprintf("receipt-%d", paymentID)), asynq.MaxRetry(5))
}

func (c *Client) DeliverWebhook(ctx context.Context, deliveryID string) error {
	return c.add(ctx, TypeDeliverWebhook, WebhookPayload{deliveryID},
		asynq.Queue("webhooks"), asynq.TaskID("webhook-"+deliveryID), asynq.MaxRetry(15))
}

func (c *Client) ProcessPhoto(ctx context.Context, dishID int64, fileName string) error {
	return c.add(ctx, TypeProcessPhoto, PhotoPayload{dishID, fileName},
		asynq.Queue("photos"), asynq.TaskID("photo-"+fileName), asynq.MaxRetry(3), asynq.Timeout(time.Minute))
}

func (c *Client) AskForReview(ctx context.Context, orderID int64) error {
	return c.add(ctx, TypeAskForReview, ReviewPayload{orderID},
		asynq.Queue("emails"), asynq.TaskID(fmt.Sprintf("review-%d", orderID)), asynq.ProcessIn(time.Hour))
}
```

The rest of the app never sees asynq. The payments service doesn't know about SQL, and it won't know about queues either. In `internal/payments/service.go`, it declares what it needs, the [[backend/frameworks/net-http/02-the-core-backend/005-structuring-a-go-service|Structuring a Go Service]] way:

```go
type Receipts interface {
	SendReceipt(ctx context.Context, paymentID int64) error
}
```

and `*jobs.Client` satisfies it without saying so. A test hands over a fake that records what was asked.

Two habits here matter more than they look.

**Every job has a `TaskID` we choose.** asynq refuses a job whose ID is already in the queue, with `ErrTaskIDConflict`, and `add` treats that as success. So if the payment webhook arrives twice and both try to queue Ada's receipt, the second does nothing. Same idea as [[backend/frameworks/net-http/04-who-can-do-what/032-idempotency-1|Idempotency 1]]' keys: a name for the work makes "add it again" harmless.

**The payload is tiny: IDs, not objects.** `receipt:send` carries `{"paymentId": 17}`, not Ada's email address and her order. Three reasons:

1. **Freshness.** The job might run a minute later, or (after retries) an hour later. Ada might have changed her email by then. The worker reads the current data from Postgres when it runs.
2. **Privacy.** Job data sits in Redis, shows up in queue dashboards, and often ends up in logs when a job fails. An ID tells nobody anything. An email address and a phone number tell them a lot.
3. **Size.** Redis keeps everything in memory. A million small IDs is fine; a million copies of order details isn't.

Why four queues, not one? So each kind of work has its own priority. A thousand photos waiting to be resized shouldn't hold up Ada's receipt. Step 3 gives each queue its weight.

In `run`, the producer side is two lines:

```go
redisOpt, err := asynq.ParseRedisURI(getenv("REDIS_URL"))
if err != nil {
	return fmt.Errorf("REDIS_URL: %w", err)
}
jobClient := jobs.NewClient(redisOpt)
defer jobClient.Close()
```

and `jobClient` goes to whichever services need it, like every other dependency.

## Step 3: the worker program
<!-- bite: cb1bf9c0-a737-4bf8-a189-c8c4cd8ae05e -->

The worker is a **second program**, with its own `main` and its own `run`, in `cmd/worker/`. Same module, same packages, same stores and services, but it doesn't listen for HTTP. It just takes jobs and runs them.

Why separate? Because the two pull in different directions. The web server must answer every request quickly; a worker resizing photos uses whole CPU cores. Separate, you can run three web servers and one worker, or one web server and five workers at lunchtime, and a crashing photo job can never take the website down with it.

### The work itself, as plain functions

First, each job's work, as an ordinary function that takes its dependencies and its data. No asynq inside, which makes them easy to test. `internal/payments/receipts.go`:

```go
type Mailer interface {
	Send(ctx context.Context, to, subject, text string) error
}

type ReceiptDetails struct {
	PaymentID     int64
	OrderID       int64
	Email, Name   string
	Amount        money.Kobo
	ReceiptSentAt *time.Time
}

// SendReceipt emails the receipt for one paid payment. It's safe to run twice:
// a receipt already sent is skipped.
func SendReceipt(ctx context.Context, store ReceiptStore, mail Mailer, paymentID int64) (string, error) {
	r, err := store.ReceiptDetails(ctx, paymentID)
	if errors.Is(err, ErrPaymentNotFound) {
		return "skipped", nil // gone: nothing will ever make it come back
	}
	if err != nil {
		return "", err
	}
	if r.ReceiptSentAt != nil {
		return "skipped", nil
	}

	text := fmt.Sprintf("Thank you, %s! We received ₦%s for order %d.", r.Name, r.Amount.NairaText(), r.OrderID)
	if err := mail.Send(ctx, r.Email, fmt.Sprintf("Mama Put receipt for order %d", r.OrderID), text); err != nil {
		return "", err
	}
	return "sent", store.MarkReceiptSent(ctx, paymentID)
}
```

(`ReceiptDetails` joins payments, orders and users to get what the email needs; `MarkReceiptSent` sets a new column, `payments.receipt_sent_at`. Both are in `ReceiptStore`, an interface with those two methods. `NairaText` is a new `money.Kobo` method that writes `300000` as `3,000.00`. The `Mailer` in development just logs the email; in production it calls whichever email service Mama picks.)

`migrations/013_job_bookkeeping.sql`:

```sql
ALTER TABLE payments ADD COLUMN receipt_sent_at timestamptz;
ALTER TABLE dishes ADD COLUMN photo_large text, ADD COLUMN photo_thumb text;
ALTER TABLE webhook_deliveries ADD COLUMN gave_up_at timestamptz;
```

Now the question you must ask of **every** job: *what if it runs twice?*

asynq promises each job runs at least once, not exactly once. Picture the worker sending the email, and then crashing before it tells Redis "done". asynq notices the job was never finished and runs it again. Ada gets two receipts.

Can we stop that completely? Not here: we can't send an email and write to Postgres as one atomic step. So we choose which way to be wrong:

1. **Mark sent, then send**: a crash in between means Ada gets **no** receipt.
2. **Send, then mark sent**: a crash in between means Ada gets **two**.

For a receipt, two is far better than none, so we send first. The `ReceiptSentAt` check at the top still stops every *normal* repeat (the `TaskID` already stops most of them). For money, we made the opposite choice in [[backend/frameworks/net-http/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1]], where the guarded `UPDATE` makes "twice" impossible. Every job deserves this question, and the answer depends on what "twice" costs.

[[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3]]' webhook `send` moves into `internal/webhooks` as `Deliver(ctx, deliveries, sender, id)`: find the delivery, skip it if it's already delivered, send it, mark it delivered. When the send fails, it records `last_error` and returns the error, so the job is retried. The sending code itself (the signature, the timestamp, the event ID, no redirects) doesn't change at all.

### Turning jobs into calls

The worker's handlers are thin: decode the payload, call the plain function. `internal/jobs/handlers.go`:

```go
// Decode reads a job's payload. A payload that can't be read never will be: don't retry it.
func Decode[T any](t *asynq.Task) (T, error) {
	var v T
	if err := json.Unmarshal(t.Payload(), &v); err != nil {
		return v, fmt.Errorf("bad %s payload: %v: %w", t.Type(), err, asynq.SkipRetry)
	}
	return v, nil
}
```

`asynq.SkipRetry` is how a handler says "this will never work; don't try again". Wrapped in the error with `%w`, asynq finds it with `errors.Is` and archives the job at once, instead of retrying it five times. Retrying hopeless jobs wastes time and buries the real failures in noise.

Now `cmd/worker/main.go`:

```go
package main

import (
	"context"
	"fmt"
	"io"
	"log/slog"
	"os"
	"time"

	"github.com/hibiken/asynq"

	"mamaput/internal/db"
	"mamaput/internal/jobs"
	"mamaput/internal/menu"
	"mamaput/internal/payments"
	"mamaput/internal/webhooks"
)

func main() {
	if err := run(os.Getenv, os.Stdout); err != nil {
		fmt.Fprintln(os.Stderr, "mama-put worker:", err)
		os.Exit(1)
	}
}

func run(getenv func(string) string, stdout io.Writer) error {
	logger := slog.New(slog.NewTextHandler(stdout, nil))
	ctx := context.Background()

	pool, err := db.Open(ctx, getenv("DATABASE_URL"))
	if err != nil {
		return err
	}
	defer pool.Close()
	redisOpt, err := asynq.ParseRedisURI(getenv("REDIS_URL"))
	if err != nil {
		return fmt.Errorf("REDIS_URL: %w", err)
	}

	// ... the stores, mailer, photos folder and sender, built exactly as in cmd/api
	paymentStore := payments.NewPostgresStore(pool)
	deliveries := webhooks.NewDeliveries(pool)
	sender := webhooks.NewSender(deliveries, getenv("OKADA_WEBHOOK_SECRET"), logger)
	mailer := payments.LogMailer{Log: logger}
	photos, err := menu.OpenPhotos(getenv("PHOTOS_DIR"))
	if err != nil {
		return err
	}
	photoSlot := make(chan struct{}, 1) // one photo at a time

	mux := asynq.NewServeMux()
	mux.HandleFunc(jobs.TypeSendReceipt, func(ctx context.Context, t *asynq.Task) error {
		p, err := jobs.Decode[jobs.ReceiptPayload](t)
		if err != nil {
			return err
		}
		_, err = payments.SendReceipt(ctx, paymentStore, mailer, p.PaymentID)
		return err
	})
	mux.HandleFunc(jobs.TypeDeliverWebhook, func(ctx context.Context, t *asynq.Task) error {
		p, err := jobs.Decode[jobs.WebhookPayload](t)
		if err != nil {
			return err
		}
		return webhooks.Deliver(ctx, deliveries, sender, p.DeliveryID)
	})
	mux.HandleFunc(jobs.TypeProcessPhoto, func(ctx context.Context, t *asynq.Task) error {
		p, err := jobs.Decode[jobs.PhotoPayload](t)
		if err != nil {
			return err
		}
		select {
		case photoSlot <- struct{}{}:
			defer func() { <-photoSlot }()
		case <-ctx.Done():
			return ctx.Err()
		}
		return menu.ProcessPhoto(ctx, menuStore, photos, p.DishID, p.FileName)
	})
	// ... TypeAskForReview, and the maintenance jobs from step 5

	srv := asynq.NewServer(redisOpt, asynq.Config{
		Concurrency:     10,
		Queues:          map[string]int{"emails": 4, "webhooks": 4, "photos": 1, "maintenance": 1},
		RetryDelayFunc:  retryDelay,
		ShutdownTimeout: 25 * time.Second,
		ErrorHandler: asynq.ErrorHandlerFunc(func(ctx context.Context, t *asynq.Task, err error) {
			retried, _ := asynq.GetRetryCount(ctx)
			max, _ := asynq.GetMaxRetry(ctx)
			logger.Error("job failed", "type", t.Type(), "attempt", retried+1,
				"for_good", retried >= max || errors.Is(err, asynq.SkipRetry), "error", err)
		}),
	})

	logger.Info("Mama Put worker started")
	return srv.Run(mux)
}

func retryDelay(n int, err error, t *asynq.Task) time.Duration {
	if t.Type() == jobs.TypeDeliverWebhook {
		return webhooks.Backoff(n + 1) // Payments and Webhooks 3's: 30 s doubling to 6 h, with jitter
	}
	return asynq.DefaultRetryDelayFunc(n, err, t)
}
```

(Add `"errors"` to the imports; `menuStore` is built with the others.)

Read the config, because each line is a decision:

1. **`Concurrency: 10`**: this worker runs up to ten jobs at once, each in its own goroutine. Emails and webhooks mostly *wait* on the network, so ten at once costs almost nothing.
2. **`Queues` with weights**: out of every 10 jobs taken, about 4 are emails, 4 webhooks, 1 photo, 1 maintenance, when all four queues have work waiting. An empty queue's share goes to the others. That's how a pile of photos can't starve Ada's receipt.
3. **`photoSlot`, a channel with room for one.** asynq's concurrency is for the whole worker, not per queue. Photos are CPU work, and two at once on a small server just take twice as long each. So the photo handler must put a token into `photoSlot` before it starts, and takes it out when it's done. A second photo job waits at the `select` until the first finishes, or gives up if its context is cancelled. A buffered channel used this way is called a **semaphore**, and it's the standard Go way to say "at most N at once".
4. **`RetryDelayFunc`**: how long to wait before each retry. Webhooks use [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3]]' backoff, now exported from `webhooks` as `Backoff`. Everything else gets asynq's default, which grows quickly from seconds to minutes, with jitter.
5. **`ErrorHandler`** runs after every failed attempt, not just the last. `GetRetryCount` and `GetMaxRetry` tell you which it was. "Failed for good" is the one a person needs to see; [[backend/frameworks/net-http/08-production/075-observability-1|Observability 1]] sends it to an alert.
6. **`srv.Run(mux)`** blocks until the worker is told to stop. Step 6 is what happens then.

The `Makefile` gets one more target, and you run it in a second terminal next to `make run`:

```makefile
worker:
	go run ./cmd/worker
```

```bash
make worker
```

**Next:** [[backend/frameworks/net-http/05-what-real-products-need/040-background-jobs-2|Background Jobs and Queues 2: Using Jobs Safely]].

## The Go in this lesson
<!-- bite: 4596e2ce-6c11-4bfb-94f0-ac07c9c7ef36 -->

1. **`asynq.NewTask(type, payload)`** and **`EnqueueContext(ctx, task, opts...)`**: A job is a type name plus a JSON payload. `EnqueueContext` adds it to Redis, cancelled with `ctx` like every other call.
2. **A `TaskID` we choose** (`asynq.TaskID("receipt-17")`): asynq refuses a job whose ID is already waiting, with `ErrTaskIDConflict`, which `add` treats as success. Adding the same job twice on purpose becomes impossible.
3. **`func Decode[T any](t *asynq.Task) (T, error)`**: A generic helper, like [[backend/frameworks/net-http/02-the-core-backend/007-validation-1|Input Validation 1]]'s, for job payloads. A payload that can't be read never will be, so the error wraps `asynq.SkipRetry`.
4. **`asynq.SkipRetry`**: How a handler says "this will never work; don't try again" — a gone photo, an undecodable payload. The job is archived at once instead of failing five times.
5. **`asynq.NewServeMux()`** with **`HandleFunc`**: The worker's routing table: job type in, handler out. Handlers stay thin — decode, call a plain function.
6. **`asynq.NewServer` with `Concurrency` and weighted `Queues`**: Concurrency is jobs at once, each in its own goroutine. Queue weights share the worker out (about 4 emails, 4 webhooks, 1 photo, 1 maintenance of every 10), so a pile of photos can't starve a receipt.
7. **A `photoSlot` channel**, room for one: A buffered channel used as a **semaphore** — take a token before heavy CPU work, give it back after. asynq's concurrency is whole-worker, so this is how photos stay at one-at-a-time.
8. **`RetryDelayFunc`** and **`ErrorHandler`**: How long before each retry (webhooks reuse [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3]]' backoff), and a hook that runs after *every* failed attempt, so "failed for good" can be logged for a person.

## Check your understanding
<!-- bite: 42abaf25-fe59-44a8-aeb8-07bb489668c6 -->

Try each one before you open the answer.

1. <!-- q: open id="7af07f4b-6b3a-4f5b-86d9-023725e6aa8c" -->
   Which of these belong in the request, and which in a job: taking the portions for an order; sending Ada her receipt; re-encoding her photo upload; checking payments stuck in `started`?

   <details><summary>Answer</summary>

   Taking the portions stays in the request: if it fails, Ada must hear "sorry, finished", not "order placed" — the answer depends on it. The receipt, the photo and the stuck-payment check are jobs: nobody needs their result in this answer, they talk to slow things or do heavy work, and failing them shouldn't fail a customer. The check is a scheduled job, on a timetable.

   </details>

2. <!-- q: mcq id="da2431bd-af5c-4aa6-852f-54174aa6f94e" -->
   `SendReceipt` is called twice with payment 17 before the worker runs. What happens?

   - [ ] Two receipt jobs wait in Redis and both emails are sent
   - [x] The second add is refused with `ErrTaskIDConflict`, and `add` treats that as success: one job
   - [ ] asynq runs them at the same moment and one crashes
   - [ ] The API errors, so Ada sees a failure

   <details><summary>Answer</summary>

   Every job here gets a `TaskID` we choose (`receipt-17`). asynq refuses a duplicate waiting ID, and `add` maps that refusal to success: the work is already queued, which is all the caller wanted. Dedupe by ID, not by hoping nobody calls twice.

   </details>

3. <!-- q: open id="ffb1c10a-9346-4378-9360-ca823e5d6758" -->
   The worker sends Ada's receipt email, then crashes before telling Redis the job finished. What happens next, and why is that the right failure for a receipt (but would be wrong for a payment)?

   <details><summary>Answer</summary>

   asynq runs the job again — at-least-once, never exactly-once — so Ada may get two receipts. For a receipt, two is far better than none (the other choice, marking sent first, loses the email entirely on a crash). For money we chose the opposite: `MarkSucceeded`'s guarded update makes "twice" impossible, because two payments are far worse than a delayed one.

   </details>

4. <!-- q: open id="1a8cfe2a-72d6-4263-99ba-56c81c318c53" -->
   The photo job can't find the upload — it was deleted before the job ran. Retry five times, or not? What in the code says so?

   <details><summary>Answer</summary>

   Not. The file will never come back, so the handler returns an error wrapping `asynq.SkipRetry`: asynq archives the job at once instead of burning five attempts. Retries are for "the email service is down for a minute", not for "gone for good". `Decode` uses the same trick for unreadable payloads.

   </details>

5. <!-- q: open id="6453d759-2791-4fb1-b9ff-c3fe33bec1db" -->
   Twenty photos land at once on a worker with `Concurrency: 10`. What stops all ten goroutines resizing at once, and why is the worker's own concurrency not enough?

   <details><summary>Answer</summary>

   `photoSlot`, a buffered channel with room for one, used as a semaphore: a photo job takes the token before it starts and gives it back when done, so a second photo waits however much concurrency the worker has. asynq's `Concurrency` is for the whole worker — emails mostly wait on the network, so ten at once is fine — but resizing burns a CPU core each. Two at once on a small server just take twice as long each; the channel is Go's standard "at most N at once" for CPU work.

   </details>

## Before moving on
<!-- bite: af2ef609-bf32-459a-a5c3-3c9edccf7aca -->

The queue and the worker exist: the API pins jobs up through one small door that knows asynq, and `cmd/worker` cooks them — plain functions first, thin handlers after — retrying what fails and archiving what never will.

But the board has a hole in it: a job is pinned in Redis in a separate step from the Postgres work it describes, and a crash between the two loses it for ever. Part 2 makes jobs safe to use — and closes that gap with a sweeper that reads the truth.

**Next:** [[backend/frameworks/net-http/05-what-real-products-need/040-background-jobs-2|Background Jobs and Queues 2: Using Jobs Safely]]. Receipts, webhooks and photos move onto the queue, the sender loop is deleted, and every repeated job is asked what "twice" costs.

## Related
<!-- bite: 1ce18377-b8be-4f35-9b79-934350073745 -->

- [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-3|Previous: Payments and Webhooks 3: Sending Our Own Webhooks]]
- [[backend/frameworks/net-http/05-what-real-products-need/040-background-jobs-2|Next: Background Jobs and Queues 2: Using Jobs Safely]]
- [[backend/frameworks/express/05-what-real-products-need/038-background-jobs-1|The same lesson in Express]] — BullMQ and `Worker`, the same board with different cooks

## About this lesson
<!-- bite: b3ab1bc5-547f-406a-91a6-cd369b3f1c55 -->

- **Not run yet:** brought to the standard on 2026-12-11 (question line, picture, tagged quiz) without running the code again.
- **Level:** Intermediate to Advanced. Lesson 39, part 1 of 3 on background jobs, in [[backend/frameworks/net-http/index|net/http]]. Covers what belongs in a job, Redis for the queue, asynq behind one door (`internal/jobs`) with chosen `TaskID`s, the worker as its own program with plain-function handlers, retries and `SkipRetry`, weighted queues and a semaphore for CPU work. Written for Go 1.24 or later.
- **History:** split from the old lesson *Background Jobs and Queues* on 2026-12-10 without re-checking; brought to the standard on 2026-12-11. Its project tree, mistakes, practice and the scheduler half of its Go list live in [[backend/frameworks/net-http/05-what-real-products-need/040-background-jobs-2|Background Jobs and Queues 2]] and [[backend/frameworks/net-http/05-what-real-products-need/041-background-jobs-3|Background Jobs and Queues 3]] now.
