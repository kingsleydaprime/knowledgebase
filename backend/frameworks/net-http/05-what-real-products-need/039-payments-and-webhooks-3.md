---
id: 02be7727-45ae-461a-9073-00fd7ae66ff2
---

# Payments and Webhooks 3: Sending Our Own Webhooks

**An outgoing webhook is a signed message we send to a partner when something happens here — "order 42 is ready" to Okada Riders — delivered at least once until they answer that they got it.**

## Before you start
<!-- bite: 84582db3-88df-4ef5-9960-9af7f08c754f -->

You should have:

1. Finished [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-2|Payments and Webhooks 2]], so Paystack's signed word settles payments and only paid orders get cooked.
2. Met `ClaimDue`'s raw material — `pgx.CollectRows` and guarded updates — in [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]].

After this lesson you will be able to:

1. Write a webhook delivery down first, and send it from a separate loop, so a crash can't lose it.
2. Sign outgoing webhooks as `timestamp.body`, with an event ID the partner can dedupe on.
3. Claim due deliveries safely when two senders run at once, with `FOR UPDATE SKIP LOCKED` and a lease.
4. Retry with backoff and jitter, never follow redirects, and test it all against a pretend partner.

## What an outgoing webhook is
<!-- bite: b1fd9284-4c80-422c-ae8b-c6653c7e58d8 -->

Order 42 is ready, and the riders from Okada Riders must hear about it straight away. Why not just call their URL from the status change — and what makes the message trustworthy when it finally lands? An outgoing webhook is written down first as a row in Postgres, then sent by a separate loop that signs it, waits for a 2xx, and retries with backoff until it lands or runs out of attempts. The partner checks our signature the same way we checked Paystack's.

This is part 3 of the payments lessons. Parts 1 and 2 took money in; this part tells our partner about ready orders. Parts 4 and 5 come back to money: refunds with a ledger, and reconciling with Paystack every morning.

## Where we stopped
<!-- bite: bbdee014-2546-4433-afa6-fb6f755682c2 -->

Payments and Webhooks 2 ended with money safely in, exactly once. But a ready order still needs a phone call: someone at Mama Put rings Okada Riders to say a rider can collect order 42. Forgetting once means food going cold. The call can be a machine — if the machine writes the message down before sending it, so neither a crash nor a busy partner can lose it.

## Step 9: sending our own webhooks
<!-- bite: ec025588-e874-4a19-b16a-285ceba1b653 -->

Now the other direction. When the kitchen marks order 42 ready, Okada Riders should hear about it at once. They've given us a URL, and we've agreed on a shared secret.

Sending a webhook is more than one `http.Post`. Everything we needed from Paystack, Okada Riders needs from us:

1. **A signature**, so they know it's really from us.
2. **A timestamp in the signature**, so nobody can record one of our webhooks and replay it next week.
3. **An event ID**, so they can ignore duplicates.
4. **Retries**, because their server will sometimes be down, and they're relying on at-least-once delivery.

### Writing it down first

When the order becomes ready, we don't call Okada Riders right there. We write the webhook into `webhook_deliveries` and move on. A separate sender picks it up. `internal/webhooks/deliveries.go`:

```go
// Package webhooks sends signed webhooks to partners, from a queue in Postgres.
package webhooks

import (
	"context"
	"encoding/json"
	"time"

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgxpool"
)

type Delivery struct {
	ID        string
	URL       string
	EventType string
	Payload   json.RawMessage
	Attempts  int
	CreatedAt time.Time
}

type Deliveries struct{ pool *pgxpool.Pool }

func NewDeliveries(pool *pgxpool.Pool) *Deliveries { return &Deliveries{pool: pool} }

func (d *Deliveries) Enqueue(ctx context.Context, url, eventType string, data any) error {
	payload, err := json.Marshal(data)
	if err != nil {
		return err
	}
	_, err = d.pool.Exec(ctx,
		"INSERT INTO webhook_deliveries (url, event_type, payload) VALUES ($1, $2, $3)",
		url, eventType, payload)
	return err
}
```

The orders service gets a small interface for it, `type Notifier interface { OrderReady(ctx context.Context, o Order) error }`, so `orders` doesn't import `webhooks`. `run` gives it a little adapter that calls `Enqueue(ctx, okadaURL, "order.ready", ...)`. In `SetStatus`, after a successful change to `ready`:

```go
if to == StatusReady {
	if err := s.notify.OrderReady(ctx, order); err != nil {
		return Order{}, err
	}
}
```

and the adapter's payload is:

```go
map[string]any{
	"orderId":  strconv.FormatInt(o.ID, 10),
	"dishId":   strconv.FormatInt(o.DishID, 10),
	"quantity": o.Quantity,
	"readyAt":  time.Now().UTC(),
}
```

Why write it down instead of sending at once? Three reasons. The cook's tap on "ready" doesn't wait for Okada Riders' server. If their server is down, the webhook isn't lost; it's sitting in a table. And a restart of our app loses nothing, because the queue is in Postgres, not in memory.

Notice what's **not** in the payload: Ada's name, email or phone. The rider needs to know an order is ready at Mama's; they don't need her details until a delivery is booked, and then through Okada Riders' own system. Send another company only what it needs. Everything you send, you can't take back.

(One honest gap: the status change and the `Enqueue` are two separate queries. If the app crashed exactly between them, the order would be ready and the webhook never written. Putting both in one transaction fixes it, and doing that properly, for events between services, is the **outbox** in [[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-2|Splitting Out a Microservice 2]]).

### The sender

`internal/webhooks/sender.go`:

```go
package webhooks

import (
	"bytes"
	"context"
	"crypto/sha256"
	"encoding/json"
	"fmt"
	"log/slog"
	"math/rand/v2"
	"net/http"
	"strconv"
	"time"

	"mamaput/internal/httpx"
)

const maxAttempts = 15

func backoff(attempts int) time.Duration {
	base := 30 * time.Second << (attempts - 1) // 30 s, 1 min, 2 min, 4 min ...
	if base > 6*time.Hour || base <= 0 {
		base = 6 * time.Hour
	}
	return base + rand.N(base/5) // plus up to 20% jitter
}

type Sender struct {
	deliveries *Deliveries
	secret     string
	client     *http.Client
	log        *slog.Logger
}

func NewSender(d *Deliveries, secret string, log *slog.Logger) *Sender {
	client := &http.Client{
		Timeout: 5 * time.Second,
		CheckRedirect: func(*http.Request, []*http.Request) error {
			return http.ErrUseLastResponse // never follow a redirect somewhere we didn't agree to send
		},
	}
	return &Sender{deliveries: d, secret: secret, client: client, log: log}
}

func (s *Sender) send(ctx context.Context, d Delivery) error {
	body, err := json.Marshal(map[string]any{
		"id": d.ID, "type": d.EventType, "createdAt": d.CreatedAt, "data": d.Payload,
	})
	if err != nil {
		return err
	}
	ts := strconv.FormatInt(time.Now().Unix(), 10)
	sig := httpx.HMACHex(sha256.New, s.secret, append([]byte(ts+"."), body...))

	req, err := http.NewRequestWithContext(ctx, "POST", d.URL, bytes.NewReader(body))
	if err != nil {
		return err
	}
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("MamaPut-Event-Id", d.ID)
	req.Header.Set("MamaPut-Signature", "t="+ts+",v1="+sig)

	res, err := s.client.Do(req)
	if err != nil {
		return err
	}
	defer res.Body.Close()
	if res.StatusCode < 200 || res.StatusCode >= 300 {
		return fmt.Errorf("answered %d", res.StatusCode)
	}
	return nil
}

// RunOnce sends every delivery that's due now. Tests call it directly.
func (s *Sender) RunOnce(ctx context.Context) error {
	due, err := s.deliveries.ClaimDue(ctx, 10)
	if err != nil {
		return err
	}
	for _, d := range due {
		err := s.send(ctx, d)
		if err == nil {
			if err := s.deliveries.MarkDelivered(ctx, d.ID); err != nil {
				return err
			}
			continue
		}
		giveUp := d.Attempts >= maxAttempts
		var retryIn time.Duration
		if !giveUp {
			retryIn = backoff(d.Attempts)
		}
		if err := s.deliveries.MarkFailed(ctx, d.ID, err.Error(), giveUp, retryIn); err != nil {
			return err
		}
		s.log.Warn("webhook delivery failed", "id", d.ID, "attempts", d.Attempts, "giving_up", giveUp, "error", err)
	}
	return nil
}

// Run sends due deliveries every few seconds until ctx is cancelled.
func (s *Sender) Run(ctx context.Context, every time.Duration) {
	ticker := time.NewTicker(every)
	defer ticker.Stop()
	for {
		select {
		case <-ctx.Done():
			return
		case <-ticker.C:
			if err := s.RunOnce(ctx); err != nil {
				s.log.Error("webhook sender", "error", err)
			}
		}
	}
}
```

A lot of small decisions, each one learned the hard way by someone:

1. **What gets signed is `timestamp.body`**, not just the body. The receiver checks the timestamp is recent, so a webhook recorded today is useless next week, even though its signature is real.
2. **`MamaPut-Event-Id`** is the delivery's ID, the same on every retry. That's what lets Okada Riders skip duplicates.
3. **Only 2xx counts.** A redirect, a 404, a 500: all failures. Go's client follows redirects by itself, up to ten; `CheckRedirect` returning `http.ErrUseLastResponse` stops that, so a 302 comes back to us as a 302, and counts as a failure.
4. **A 5-second timeout**, on a client of its own. A slow partner mustn't hold up the queue.
5. **Backoff that grows**: 30 seconds, then 1 minute, 2, 4, ... up to 6 hours between tries. If their server is down for an hour, hammering it every 5 seconds helps nobody, and may be part of why it's down. `30 * time.Second << (attempts - 1)` doubles by shifting; the `base <= 0` check catches the shift overflowing for very large numbers.
6. **Jitter.** If 500 webhooks all failed at the same moment, without jitter they'd all retry at the same moment too, and knock the partner over again. `rand.N` from `math/rand/v2` adds a random extra. It's `math/rand`, not `crypto/rand`, on purpose: jitter needs to be spread out, not secret.
7. **Give up eventually**, and log it, so a person can look. Fifteen attempts, with the gaps capped at 6 hours, take about a day and a half.
8. **`Run` stops when its context is cancelled.** `select` waits for whichever comes first: the next tick, or `ctx.Done()`. [[backend/frameworks/net-http/08-production/086-production-config-and-docker-1|Lesson 086]] cancels that context when the server shuts down, so the sender stops cleanly between deliveries.

### Claiming work safely

`ClaimDue` is where two copies of our app could trip over each other. Run two servers (we will, in [[backend/frameworks/net-http/08-production/086-production-config-and-docker-1|Production Config and Docker 1]]), and both senders wake up every 5 seconds. Without care, both pick the same webhook and send it twice.

```go
func (d *Deliveries) ClaimDue(ctx context.Context, limit int) ([]Delivery, error) {
	rows, err := d.pool.Query(ctx, `
		UPDATE webhook_deliveries
		   SET attempts = attempts + 1,
		       next_attempt_at = now() + interval '1 minute'
		 WHERE id IN (
		       SELECT id FROM webhook_deliveries
		        WHERE delivered_at IS NULL AND next_attempt_at <= now()
		        ORDER BY next_attempt_at
		        LIMIT $1
		        FOR UPDATE SKIP LOCKED)
		RETURNING id, url, event_type, payload, attempts, created_at`, limit)
	if err != nil {
		return nil, err
	}
	return pgx.CollectRows(rows, func(row pgx.CollectableRow) (Delivery, error) {
		var x Delivery
		err := row.Scan(&x.ID, &x.URL, &x.EventType, &x.Payload, &x.Attempts, &x.CreatedAt)
		return x, err
	})
}
```

Two things make this safe:

1. **`FOR UPDATE SKIP LOCKED`** locks the rows this sender picks, and tells any other sender looking at the same moment to *skip* locked rows instead of waiting for them. So two senders take different webhooks.
2. **Pushing `next_attempt_at` a minute forward** is a lease: "this is mine for a minute". If our server dies mid-send, the row isn't stuck for ever. A minute later it's due again, and someone else picks it up.

`pgx.CollectRows` runs the function for each row and gathers the results into a slice, closing the rows for you: a shorter way to write [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]]' `for rows.Next()` loop. A `uuid` column scans straight into a `string`.

`MarkDelivered` sets `delivered_at = now()`. `MarkFailed` saves `last_error` and sets `next_attempt_at = now() + retryIn`, or, when giving up, to `'infinity'`, Postgres's "later than any date", so it's never picked again but stays in the table for a person to see. Pass `retryIn` to Postgres as `$3 * interval '1 second'` with `retryIn.Seconds()`.

And yes: this is a small, hand-made job queue. In [[backend/frameworks/net-http/05-what-real-products-need/040-background-jobs-1|Background Jobs and Queues 1]] we hand jobs like this to a real queue library, and having built one yourself, you'll know exactly what it does for you.

Start it in `run`, before `ListenAndServe`:

```go
ctx, cancel := context.WithCancel(context.Background())
defer cancel()
sender := webhooks.NewSender(deliveries, getenv("OKADA_WEBHOOK_SECRET"), logger)
go sender.Run(ctx, 5*time.Second)
```

`go` starts `Run` in its own goroutine, so it ticks away beside the HTTP server. When `run` returns, `cancel()` stops it. ([[backend/frameworks/net-http/08-production/086-production-config-and-docker-1|Lesson 086]] replaces this with a context that's cancelled when the process is asked to stop.)

### What Okada Riders does with it

They'll ask "how do we check your signature?", so write it down for them. This is roughly the code on *their* side, and writing it is a good way to check your own design:

```go
func FromMamaPut(body []byte, header, secret string, now time.Time) bool {
	var ts, sig string
	for _, part := range strings.Split(header, ",") {
		k, v, _ := strings.Cut(part, "=")
		switch k {
		case "t":
			ts = v
		case "v1":
			sig = v
		}
	}
	sent, err := strconv.ParseInt(ts, 10, 64)
	if err != nil || now.Sub(time.Unix(sent, 0)).Abs() > 5*time.Minute {
		return false // missing, or older than 5 minutes: a replay
	}
	return httpx.SameHex(httpx.HMACHex(sha256.New, secret, []byte(ts+"."+string(body))), sig)
}
```

Then they check `MamaPut-Event-Id` against the IDs they've already seen, answer 200 quickly, and do their work. It's everything we did for Paystack, from the other side. Good webhook design is just being the sender you'd want to receive from.

One more thing worth knowing. Here the URL comes from our own settings. Some products let *customers* type in their own webhook URL. Then you must check it doesn't point inside your own network, or someone sets their URL to `http://169.254.169.254/` or `http://localhost:5432` and makes your server attack itself. That's called **SSRF** (server-side request forgery), and [[backend/frameworks/net-http/04-who-can-do-what/031-security-1|Security 1]]' rule applies: treat the URL as hostile input. In Go, the safe way is a `net.Dialer` with a `Control` function that refuses private addresses *after* the name is looked up, because a friendly-looking name can point anywhere.

## Seeing a webhook go out
<!-- bite: a9776aa1-152c-4eac-a8bf-18b9d0b5e652 -->

The sender in one picture: write the row, claim it, sign it, and let backoff do the waiting.

![Sending order.ready to Okada Riders: the kitchen marks order 42 ready and a delivery row is queued; the sender claims due rows, signs timestamp.body with HMAC-SHA256 and POSTs. A 2xx marks it delivered; anything else waits 30 s, 1, 2, 4 ... 64 minutes (capped at 6 h, plus jitter) and gives up after 15 attempts, so nothing is lost to a crash between the status change and the send](../../../images/nh-webhook-out.svg)

## Step 10: a pretend partner, for trying it
<!-- bite: ea88fb14-7012-46ab-ade6-f41a54994d2b -->

To watch our webhooks arrive, run a tiny partner on your laptop. `cmd/fake-okada/main.go`:

```go
package main

import (
	"fmt"
	"io"
	"log"
	"net/http"
)

func main() {
	http.HandleFunc("POST /hooks/mama-put", func(w http.ResponseWriter, r *http.Request) {
		body, _ := io.ReadAll(r.Body)
		fmt.Printf("%s %s\n%s\n\n", r.Header.Get("MamaPut-Event-Id"), r.Header.Get("MamaPut-Signature"), body)
	})
	log.Fatal(http.ListenAndServe("localhost:9090", nil))
}
```

```bash
go run ./cmd/fake-okada
```

(It's a toy on your own machine, so the [[backend/frameworks/net-http/02-the-core-backend/002-what-net-http-is-and-a-first-server|Your First net/http Server]] rule about timeouts doesn't apply. Never ship it.) Pay for an order, mark it ready as staff, and within 5 seconds the fake partner prints the event. Stop the fake partner, mark another order ready, wait a minute, start it again, and watch the retry arrive with the same event ID.

## Step 11: testing it
<!-- bite: 203336e6-ffa8-468f-9f6d-7c4aa163e481 -->

[[backend/frameworks/net-http/04-who-can-do-what/036-testing-2|Testing 2]]' tools cover all of this without Paystack or Okada Riders running.

**Paystack is an `httptest.NewServer`.** The real `Paystack` type talks to it, so the request-building and response-checking code is tested too:

```go
func TestVerify(t *testing.T) {
	fake := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.Header.Get("Authorization") != "Bearer sk_test_x" {
			w.WriteHeader(http.StatusUnauthorized)
			return
		}
		fmt.Fprint(w, `{"status":true,"data":{"status":"success","amount":300000,"currency":"NGN"}}`)
	}))
	defer fake.Close()

	p := NewPaystack(fake.URL, "sk_test_x", fake.Client())
	seen, err := p.Verify(t.Context(), "mp-1-ABC")
	if err != nil || !seen.Succeeded || seen.Amount != 300000 {
		t.Fatalf("got %+v, %v", seen, err)
	}
}
```

Add rows for a 500 (`payment-provider-error`), a body that isn't JSON (`payment-provider-bad-response`), and a server that never answers, with a client `Timeout` of 50 ms (`payment-provider-unreachable`).

**For the app tests, the provider is a fake** that answers from a map, and `apptest` gets `a.PaystackSecret` so tests can sign webhooks exactly as Paystack would:

```go
func TestWebhookPaysOnceHoweverOftenItArrives(t *testing.T) {
	a := apptest.New(t)
	tok := a.Login(t, auth.RoleCustomer)
	orderID, total := a.PlaceOrderAs(t, tok)
	ref := a.StartCheckout(t, tok, orderID)

	body := fmt.Sprintf(`{"event":"charge.success","data":{"id":7,"reference":%q,"amount":%d,"currency":"NGN","status":"success"}}`, ref, total)
	sig := httpx.HMACHex(sha512.New, a.PaystackSecret, []byte(body))

	var wg sync.WaitGroup
	for range 3 {
		wg.Add(1)
		go func() {
			defer wg.Done()
			rec := a.Do(t, "POST", "/webhooks/paystack", body, apptest.Header("X-Paystack-Signature", sig))
			if rec.Code != 200 {
				t.Errorf("status %d: %s", rec.Code, rec.Body)
			}
		}()
	}
	wg.Wait()

	if !a.OrderIsPaid(t, orderID) {
		t.Error("order not paid")
	}
}
```

Note `body` is a **string**, and `a.Do` sends a string exactly as given, so the bytes we signed are the bytes that arrive.

And the tests that matter just as much:

1. A wrong signature gives 401, and the order stays unpaid.
2. One changed character in a signed body gives 401.
3. An amount one kobo short is logged as a mismatch, and the order stays unpaid.
4. An event we don't handle (`transfer.success`) gets 200 and changes nothing.
5. Marking an unpaid order `ready` gives 422 `order-not-paid`.
6. For the sender: an `httptest.NewServer` partner that answers 500 twice and then 200 gets exactly one successful delivery, with the same `MamaPut-Event-Id` all three times. Call `RunOnce` directly instead of waiting for the ticker (and move `next_attempt_at` back in the test database between runs). That's why it's exported.
7. `FromMamaPut` refuses a correct signature with a timestamp 6 minutes old.

The double-payment race (the webhook and the verify call at the same instant) belongs in the Postgres integration tests, like the last-plate race in [[backend/frameworks/net-http/04-who-can-do-what/036-testing-2|Testing 2]], because only a real database shows it.

## The Go in this lesson
<!-- bite: ef0ba471-0792-4efe-9eeb-3056d0d5dd9b -->

1. **`30 * time.Second << (attempts - 1)`**: A `time.Duration` is a number of nanoseconds, so it can be shifted like any integer. Shifting left by one doubles it.
2. **`math/rand/v2`** and **`rand.N(d)`**: The newer random package. `rand.N` gives a random value from 0 up to (not including) `d`, and works on durations directly.
3. **`CheckRedirect` returning `http.ErrUseLastResponse`**: Tells the client "don't follow; give me the redirect itself".
4. **`time.NewTicker`**, **`select`** and **`ctx.Done()`**: A ticker sends on its channel `C` every period. `select` waits on several channels and runs the case for whichever is ready first.
5. **`go sender.Run(ctx, 5*time.Second)`**: Starts a function in a new goroutine and carries on at once.
6. **`pgx.CollectRows(rows, fn)`**: Turns query rows into a slice, one call of `fn` per row, and closes the rows.
7. **`httptest.NewServer(handler)`** and **`fake.Client()`**: A real server on a random local port, for testing code that makes HTTP calls; `Client()` is a client already set up to talk to it.

## Your project so far
<!-- bite: 0ca2beef-0aca-48cc-9ea5-f21706655939 -->

```text
mama-put/
├── .env                           ← PAYSTACK_SECRET_KEY, PUBLIC_URL, OKADA_WEBHOOK_URL, OKADA_WEBHOOK_SECRET
├── migrations/
│   ├── 011_payments.sql           ← NEW: payments (one row per attempt); orders.paid_at
│   └── 012_webhooks.sql           ← NEW: webhook_events_received; webhook_deliveries (partial index)
├── cmd/
│   ├── api/main.go                ← Paystack client with a timeout, payments service, sender goroutine
│   └── fake-okada/main.go         ← NEW: a pretend partner that prints what it receives (never shipped)
└── internal/
    ├── apperr/apperr.go           ← Upstream kind (502)
    ├── app/app.go                 ← root mux: /webhooks/ with a short chain, everything else with the full one
    ├── httpx/
    │   └── signatures.go          ← NEW: HMACHex, SameHex
    ├── orders/
    │   ├── orders.go              ← Order.PaidAt; ErrNotPaid
    │   └── service.go             ← SetStatus: ready needs paid; Notifier.OrderReady
    ├── payments/                  ← NEW package
    │   ├── payments.go            ← Payment, Seen, Provider, errors
    │   ├── paystack.go            ← StartCheckout, Verify: context, checked answers, calm errors
    │   ├── service.go             ← StartCheckout, Settle (the one place), Check (verify backup)
    │   ├── postgres.go            ← MarkSucceeded (guarded UPDATE in a transaction), received events
    │   ├── handlers.go            ← POST /v2/orders/{id}/payments, GET /v2/payments/{reference}
    │   └── webhooks.go            ← POST /webhooks/paystack: signature, decode, skip, settle, record
    └── webhooks/                  ← NEW package
        ├── deliveries.go          ← Enqueue, ClaimDue (SKIP LOCKED + lease), MarkDelivered, MarkFailed
        └── sender.go              ← signed t.body, event ID, timeout, no redirects, backoff + jitter, Run
```

## Common mistakes
<!-- bite: 5583f962-404f-405c-9d1d-4b6eedfa9bc7 -->

1. **Marking an order paid from the redirect.** Anyone can visit that URL. Only a signed webhook or your own verify call counts.
2. **Taking the amount from the request.** Read it from your database.
3. **Checking the signature on re-encoded JSON.** Sign and check the exact bytes that arrived.
4. **Comparing signatures with `==`.** Use `hmac.Equal`.
5. **`http.DefaultClient` or `http.Get` for outside calls.** No timeout. Build a client with one.
6. **Forgetting `res.Body.Close()`.** Connections leak until the program can't make new ones.
7. **Recording a webhook as handled before handling it.** A crash in between loses it for ever. Work first, record second, and make the work safe to repeat.
8. **Answering 404 or 400 to events you don't handle.** The sender retries for days. Answer 200.
9. **Rate-limiting webhooks per address.** Paystack sends from a few addresses. Give webhooks their own chain, protected by the signature.
10. **Sending partners more than they need.** No customer details in a "ready" webhook.
11. **Retrying at a fixed interval, with no jitter.** You'll hammer a struggling partner, all at once.
12. **Following redirects when sending webhooks.** Stop them, and count them as failures.

## Check your understanding
<!-- bite: c38aa7f4-2a3b-425b-b8d5-33a1a9724ff4 -->

Try each one before you open the answer.

1. <!-- q: open id="d0c45d2a-0052-4c36-8031-84f7703a6dc6" -->
   Why does `SetStatus` write a `webhook_deliveries` row instead of calling Okada Riders there and then?

   <details><summary>Answer</summary>

   A call can fail, hang, or be halfway through when the server crashes — and then the message is simply gone. Writing the row first, in the same breath as the status change, makes the webhook survive anything: a separate sender retries it until Okada Riders answers 2xx. One honest gap remains (the status change and the `Enqueue` are two queries, so a crash exactly between them can still lose one); a real job queue written in the same transaction is [[backend/frameworks/net-http/05-what-real-products-need/042-background-jobs-3|Background Jobs and Queues 3]]'s fix.

   </details>

2. <!-- q: open id="fe33ddb7-dd20-47c2-afd2-d671da314720" -->
   Why is a timestamp inside our outgoing signature, and what does Okada Riders do with it?

   <details><summary>Answer</summary>

   So a recorded webhook can't be replayed later: the signature covers the time it was sent. Okada Riders refuses any webhook whose timestamp is more than 5 minutes from their clock, even if the signature is correct.

   </details>

3. <!-- q: open id="96bf339c-ec9a-4d64-aa79-73310b0b72be" -->
   Two copies of our app run the sender at the same moment. Why don't they send the same webhook twice?

   <details><summary>Answer</summary>

   `FOR UPDATE SKIP LOCKED`: each sender locks the rows it claims, and the other skips locked rows instead of waiting for them. And the claim pushes `next_attempt_at` a minute forward, so even after the lock is released, nobody else picks it up until that lease runs out.

   </details>

4. <!-- q: open id="fbfe17fb-3928-40d7-a8dd-6bf7ff7e7767" -->
   Okada Riders' server is down. A webhook fails its first attempt, then its second. How long does the sender wait before the second and third tries — and what keeps a thousand waiting senders from all retrying at the same second?

   <details><summary>Answer</summary>

   30 seconds, then 60: `backoff` doubles from 30 seconds (30 s, 1, 2, 4 ... 64 minutes, capped at 6 hours). Each wait also gets jitter — a random extra of up to 20% — so senders that failed together don't all land on a recovering partner at the same moment.

   </details>

5. <!-- q: mcq id="f67df1c1-cbfa-465f-afb7-0dce3125d5cb" -->
   The partner answers every retry with the same event ID. Why must it stay the same, and what does the partner do with it?

   - [ ] It's just a label; a fresh ID each try is cleaner
   - [x] Delivery is at-least-once, so the partner dedupes on the event ID — same ID, seen it, ignore it
   - [ ] The ID carries the signature, so changing it breaks the signature
   - [ ] It stops the redirects

   <details><summary>Answer</summary>

   We retry until a 2xx, and a 2xx can be lost after the partner acted. So the same webhook may legitimately arrive twice. The event ID is how the partner recognises the repeat and does the work once — the same reason Paystack's charge ID is our dedupe key in Part 2.

   </details>

## Practice
<!-- bite: ef1b7c47-895a-4855-b21e-c9b7ea6c620b -->

1. Write the rest of `payments.PostgresStore`: `Create`, `FindByReference`, `MarkFailed` (guarded by `status = 'started'`), and the received-events `Has` and `Record`. Add `Deliveries.MarkDelivered` and `MarkFailed`.
2. Add `POST /v2/orders/{id}/paid-in-cash` for staff, with a new `order:mark-paid` action in the policy and a row in `TestPermissions`.
3. Write the Paystack tests from step 11, including the one that never answers.
4. Write the sender test: a partner that fails twice then succeeds, and check the event ID is the same each time and `delivered_at` is set once.
5. Add the payment routes to `openapi/v2.yaml`, with a 502 problem response on `POST /v2/orders/{id}/payments`.

**Done when** a test-mode payment marks its order paid through the webhook (with a tunnel) or through `GET /v2/payments/{reference}` (without one); a forged webhook gets 401; the kitchen can't mark an unpaid order ready; `fake-okada` prints a signed `order.ready` event; and `make test` passes.

## Before moving on
<!-- bite: 0f81fae6-8d7a-4e3c-a176-c58081183eac -->

Mama Put API now takes real money. Payments start from our own numbers, become "paid" only on Paystack's signed word or our own check, and count exactly once however many times the news arrives. And Okada Riders hears about every ready order, signed, timestamped and retried until they've got it.

But look at what the sender really is: a loop in our API process, reading a table every 5 seconds. It's fine for one kind of job. Mama now wants more: a receipt email after payment, a reminder if an order sits unpaid for 15 minutes, a nightly sales summary, those leftover-payment checks. Each could be its own little loop, but then we'd be writing a job system by hand, badly. That's background jobs, the next lesson. (Payments and Webhooks 4 and 5 pick the money back up after the jobs lessons: refunds and a ledger, then a morning reconciliation.)

**Next:** [[backend/frameworks/net-http/05-what-real-products-need/040-background-jobs-1|Background Jobs and Queues 1: Queues and a Worker]]. Redis, asynq and the worker as its own program — the sender loop above becomes a real job queue.

## Related
<!-- bite: 50e5ae2b-b831-4ce8-bc3b-37f5b3d735fb -->

- [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-2|Previous: Payments and Webhooks 2: Receiving Paystack's Webhook]]
- [[backend/frameworks/net-http/05-what-real-products-need/040-background-jobs-1|Next: Background Jobs and Queues 1: Queues and a Worker]]
- [[devops/02-networking-and-web/03-local-https-tunnels|Local HTTPS Tunnels]] — receiving webhooks on your laptop
- [[backend/frameworks/express/05-what-real-products-need/038-payments-and-webhooks-3|The same lesson in Express]] — where the raw body needs special mounting
- [[backend/frameworks/net-http/04-who-can-do-what/033-idempotency-1|Idempotency]] — why "safe to repeat" is the real protection

## About this lesson
<!-- bite: f5700834-b918-4f57-89aa-31f03ba0b315 -->

- **Not run yet:** brought to the standard on 2026-12-11 (question line, picture, tagged quiz) without running the code again.
- **Level:** Advanced. Part 3 on payments and webhooks, in [[backend/frameworks/net-http/index|net/http]]. Covers sending our own signed webhooks: writing the delivery down first, signing `timestamp.body` with an event ID, claiming due rows safely with `FOR UPDATE SKIP LOCKED` and a lease, backoff with jitter and no redirects, and testing against a pretend partner. Written for Go 1.24 or later and pgx v5.
- **History:** split from the old lesson *Payments and Webhooks* on 2026-12-10 without re-checking; brought to the standard on 2026-12-11. Its Go list's client and webhook items live in [[backend/frameworks/net-http/05-what-real-products-need/037-payments-and-webhooks-1|Payments and Webhooks 1]] and [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-2|Payments and Webhooks 2]] now; the whole-topic quiz questions those parts teach moved there with them.
