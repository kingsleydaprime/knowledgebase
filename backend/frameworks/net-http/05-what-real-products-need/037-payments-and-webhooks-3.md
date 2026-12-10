---
id: 02be7727-45ae-461a-9073-00fd7ae66ff2
---

# Payments and Webhooks 3: Sending Our Own Webhooks

**This lesson carries on from [[backend/frameworks/net-http/05-what-real-products-need/036-payments-and-webhooks-2|Payments and Webhooks 2: Receiving Paystack's Webhook]].**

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

(One honest gap: the status change and the `Enqueue` are two separate queries. If the app crashed exactly between them, the order would be ready and the webhook never written. Putting both in one transaction fixes it, and doing that properly, for events between services, is the **outbox** in lesson 25.)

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
8. **`Run` stops when its context is cancelled.** `select` waits for whichever comes first: the next tick, or `ctx.Done()`. Lesson 28 cancels that context when the server shuts down, so the sender stops cleanly between deliveries.

### Claiming work safely

`ClaimDue` is where two copies of our app could trip over each other. Run two servers (we will, in lesson 28), and both senders wake up every 5 seconds. Without care, both pick the same webhook and send it twice.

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

`pgx.CollectRows` runs the function for each row and gathers the results into a slice, closing the rows for you: a shorter way to write lesson 9's `for rows.Next()` loop. A `uuid` column scans straight into a `string`.

`MarkDelivered` sets `delivered_at = now()`. `MarkFailed` saves `last_error` and sets `next_attempt_at = now() + retryIn`, or, when giving up, to `'infinity'`, Postgres's "later than any date", so it's never picked again but stays in the table for a person to see. Pass `retryIn` to Postgres as `$3 * interval '1 second'` with `retryIn.Seconds()`.

And yes: this is a small, hand-made job queue. In lesson 18 we hand jobs like this to a real queue library, and having built one yourself, you'll know exactly what it does for you.

Start it in `run`, before `ListenAndServe`:

```go
ctx, cancel := context.WithCancel(context.Background())
defer cancel()
sender := webhooks.NewSender(deliveries, getenv("OKADA_WEBHOOK_SECRET"), logger)
go sender.Run(ctx, 5*time.Second)
```

`go` starts `Run` in its own goroutine, so it ticks away beside the HTTP server. When `run` returns, `cancel()` stops it. (Lesson 28 replaces this with a context that's cancelled when the process is asked to stop.)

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

One more thing worth knowing. Here the URL comes from our own settings. Some products let *customers* type in their own webhook URL. Then you must check it doesn't point inside your own network, or someone sets their URL to `http://169.254.169.254/` or `http://localhost:5432` and makes your server attack itself. That's called **SSRF** (server-side request forgery), and lesson 14's rule applies: treat the URL as hostile input. In Go, the safe way is a `net.Dialer` with a `Control` function that refuses private addresses *after* the name is looked up, because a friendly-looking name can point anywhere.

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

(It's a toy on your own machine, so the lesson 1 rule about timeouts doesn't apply. Never ship it.) Pay for an order, mark it ready as staff, and within 5 seconds the fake partner prints the event. Stop the fake partner, mark another order ready, wait a minute, start it again, and watch the retry arrive with the same event ID.

## Step 11: testing it
<!-- bite: 203336e6-ffa8-468f-9f6d-7c4aa163e481 -->

Lesson 16's tools cover all of this without Paystack or Okada Riders running.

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

The double-payment race (the webhook and the verify call at the same instant) belongs in the Postgres integration tests, like the last-plate race in lesson 16, because only a real database shows it.

## The Go in this lesson
<!-- bite: ef0ba471-0792-4efe-9eeb-3056d0d5dd9b -->

1. **`http.Client{Timeout: ...}`**: Go's HTTP client. One client is safe to share between goroutines and keeps connections open for reuse, so make it once in `run` and pass it in. Never use `http.DefaultClient` (or `http.Get`) for outside calls: it has no timeout.
2. **`http.NewRequestWithContext(ctx, method, url, body)`** and **`client.Do(req)`**: Build a request that's cancelled with `ctx`, then send it.
3. **`defer res.Body.Close()`**: Always close a response body, or the connection can't be reused, and your program slowly runs out of them.
4. **`url.PathEscape(reference)`**: Makes text safe to put inside a URL path, so a reference with `/` or `?` in it can't change which URL we call.
5. **`fmt.Errorf("%w: %v", ourErr, theirErr)`**: Wraps our error (`%w`, so `errors.As` finds it) and adds theirs as plain text (`%v`) for the logs.
6. **Anonymous structs**, `var out struct { Status bool ... }`: A struct type written in place, used once, for decoding one response. No need to name what only one function uses.
7. **`json.RawMessage`**: Keeps part of a JSON document as raw bytes, to decode later into a type you choose once you know what it is.
8. **`hmac.New(sha512.New, key)`** and **`hmac.Equal`**: An HMAC is a `hash.Hash`; write the message into it and `Sum(nil)` gives the code. `sha512.New` is passed as a **function value**, so `hmac` can make fresh hashes inside.
9. **`hash.Hash`** and **`func() hash.Hash`**: The standard interface every hash satisfies, and the shape of a function that makes one. That's how `HMACHex` works with SHA-256 and SHA-512 alike.
10. **`30 * time.Second << (attempts - 1)`**: A `time.Duration` is a number of nanoseconds, so it can be shifted like any integer. Shifting left by one doubles it.
11. **`math/rand/v2`** and **`rand.N(d)`**: The newer random package. `rand.N` gives a random value from 0 up to (not including) `d`, and works on durations directly.
12. **`CheckRedirect` returning `http.ErrUseLastResponse`**: Tells the client "don't follow; give me the redirect itself".
13. **`time.NewTicker`**, **`select`** and **`ctx.Done()`**: A ticker sends on its channel `C` every period. `select` waits on several channels and runs the case for whichever is ready first.
14. **`go sender.Run(ctx, 5*time.Second)`**: Starts a function in a new goroutine and carries on at once.
15. **`pgx.CollectRows(rows, fn)`**: Turns query rows into a slice, one call of `fn` per row, and closes the rows.
16. **`httptest.NewServer(handler)`** and **`fake.Client()`**: A real server on a random local port, for testing code that makes HTTP calls; `Client()` is a client already set up to talk to it.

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
<!-- bite: b6798a36-f383-448c-89d7-09132eb959fa -->

1. Why can't Mama Put mark an order paid when Ada's browser lands on `/payment-done`?
2. Paystack sends the same `charge.success` three times at once. Follow it through: what stops the order being counted three times?
3. Why does the webhook handler run `Settle` *before* recording the event as received?
4. Express needs special care to get a webhook's raw body. Why doesn't Go?
5. Why is the timestamp inside our outgoing signature, and what does Okada Riders do with it?
6. Two copies of our app run the sender at the same moment. Why don't they send the same webhook twice?

<details>
<summary>Answers, after your attempt</summary>

1. Because the browser is the customer's: anyone can type that URL without paying, and a customer who closes the tab early never visits it. Only Paystack, through a signed webhook or our own verify call, can say a payment happened.
2. All three pass the signature check, and maybe all three find the event not yet recorded. All three call `Settle`. But `MarkSucceeded`'s `UPDATE ... WHERE status = 'started'` changes the row for only one of them; the others find it already `succeeded` and change nothing. The order's `paid_at` is set once.
3. So a crash in between can't lose the payment. If we recorded first and crashed, Paystack's retry would be skipped as "already seen". Working first means the worst case is running `Settle` twice, which is safe.
4. Because nothing in Go reads a request body unless the handler does. There's no app-wide JSON parser that consumes it first; the handler reads the bytes itself, checks the signature on them, and then decodes them.
5. So a recorded webhook can't be replayed later: the signature covers the time it was sent. Okada Riders refuses any webhook whose timestamp is more than 5 minutes from their clock, even if the signature is correct.
6. `FOR UPDATE SKIP LOCKED`: each sender locks the rows it claims, and the other skips locked rows instead of waiting for them. And the claim pushes `next_attempt_at` a minute forward, so even after the lock is released, nobody else picks it up until that lease runs out.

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

But look at what the sender really is: a loop in our API process, reading a table every 5 seconds. It's fine for one kind of job. Mama now wants more: a receipt email after payment, a reminder if an order sits unpaid for 15 minutes, a nightly sales summary, those leftover-payment checks. Each could be its own little loop, but then we'd be writing a job system by hand, badly. That's background jobs, the next lesson.

## Related
<!-- bite: 50e5ae2b-b831-4ce8-bc3b-37f5b3d735fb -->

- [[backend/frameworks/net-http/05-what-real-products-need/038-background-jobs-1|Next: Background Jobs and Queues]]
- [[devops/02-networking-and-web/03-local-https-tunnels|Local HTTPS Tunnels]] — receiving webhooks on your laptop
- [[backend/frameworks/express/05-what-real-products-need/035-payments-and-webhooks-1|The same lesson in Express]] — where the raw body needs special mounting
- [[backend/frameworks/net-http/04-who-can-do-what/031-idempotency-1|Idempotency]] — why "safe to repeat" is the real protection

## About this lesson
<!-- bite: ac071e25-dd32-41a0-965f-2b235a8c39fb -->

**Level:** Advanced. Lesson 17 of the [[backend/frameworks/net-http/index|net/http]] subject. Written for Go 1.24 or later and pgx v5, against Paystack's test mode. Covers why payments span requests, a provider interface and a Paystack client with timeouts, context and checked answers, a 502 kind, one idempotent `Settle` guarded in SQL, verifying HMAC-SHA512 webhook signatures on raw bytes with `hmac.Equal`, a separate middleware chain for webhooks, the verify call as a backup, paid-before-cooked, and signed outgoing webhooks from a Postgres queue with timestamps, event IDs, `SKIP LOCKED` leases, backoff, jitter and no redirects.

Split from the old lesson *Payments and Webhooks* on 2026-12-10 into 3 parts, without re-checking the content; this is part 3. Earlier parts: [[backend/frameworks/net-http/05-what-real-products-need/035-payments-and-webhooks-1|Payments and Webhooks 1: Starting a Checkout]], [[backend/frameworks/net-http/05-what-real-products-need/036-payments-and-webhooks-2|Payments and Webhooks 2: Receiving Paystack's Webhook]].
