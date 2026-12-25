---
id: b220e682-57da-46a3-ba07-c33231b415fa
---

# Payments and Webhooks 1: Starting a Checkout

**Taking a payment means sending the customer to a payment company's page, and then waiting for that company to *tell your server*, in a signed message called a webhook, that the money really arrived.**

## Before you start
<!-- bite: 04970484-ccbf-4e7a-a2d3-87fdb1242bb8 -->

You should have:

1. Finished [[backend/frameworks/net-http/04-who-can-do-what/036-testing-2|Testing 2: Permissions, Contracts and a Real Database]], so you have `apptest`, `dbtest` and the integration-test setup.
2. A free Paystack account in **test mode**, with its test secret key (it starts `sk_test_`). Test mode moves no real money.

After this lesson you will be able to:

1. Explain why a payment can't be finished inside one request, and why the redirect back to your site proves nothing.
2. Call an outside API from Go safely: an `http.Client` with a timeout, responses checked before use, and a calm error for the customer.
3. Write the payments tables, with a status for every attempt and a unique reference.
4. Mark a payment succeeded in exactly one place, guarded so it can only happen once, however often the news arrives.

## What taking a payment is
<!-- bite: 01b7994a-53e6-411c-a509-a7a424dadff2 -->

Ada pays on Paystack's page and comes back to Mama Put saying the payment is done. Why shouldn't the server believe her — and who should it believe instead, and how? Your server never sees a card number, and it never believes the customer's word that they paid. It believes the payment company, and only after checking the message is genuinely from them.

This is part 1 of the payments lessons. Here we start a checkout and build the one place a payment becomes paid. Part 2 receives Paystack's webhook and checks payments ourselves; part 3 sends our own webhooks to Okada Riders. Part 4 refunds and keeps a ledger, and part 5 reconciles our books with Paystack's every morning.

## Where we stopped
<!-- bite: e08c0d32-8fe1-4243-9103-20aa282dcba7 -->

Right now, placing an order writes a row and takes the portions. Nobody pays. Ada could order twenty plates of jollof and walk away.

Mama wants it simple: you order, you pay, and only then does the kitchen cook. And when the food is ready, the riders from **Okada Riders** (the delivery company Mama works with) should hear about it straight away, without someone phoning them.

So this lesson has two directions:

1. **Webhooks coming in**: Paystack telling us "this payment succeeded".
2. **Webhooks going out**: us telling Okada Riders "order 42 is ready for pickup".

## Think of it like this
<!-- bite: a346269d-70aa-4927-92c8-65c41b7587d0 -->

Ada buys a plate, but she pays at the bank across the road, not at Mama's table. Mama can't see the bank.

Ada comes back and says "I've paid, see?" and waves a paper. Should Mama believe the paper? Anyone can write on paper.

So Mama and the bank agree on a better way. When someone pays, the bank sends its own messenger to Mama, with a note sealed with a stamp only the bank has. Mama checks the stamp, and *then* she believes it. If the messenger comes twice with the same note, she doesn't cook twice.

The messenger is the webhook. The stamp is the signature. Ada's paper is the redirect back to our site, and we never trust it by itself.

**Where the picture stops working.** A real messenger knows when he has delivered the note. A webhook doesn't always: the request can be lost, or our server can be down. So the bank keeps sending the same note until Mama says "got it", and Mama must be ready to receive the same note many times.

## Terms used in this lesson
<!-- bite: 1b3d3ef0-c559-4bfb-9cd1-4216e5ad0e46 -->

1. **Payment provider**: This is the company that takes the card or bank transfer and moves the money, here **Paystack**. We never touch card numbers ourselves; the customer types them on Paystack's page.
2. **Checkout**: This is Paystack's payment page. We ask Paystack to start one, and it gives us a link to send the customer to.
3. **Reference**: This is a unique name *we* give each payment attempt, like `mp-42-K7Q3...`. It's how we and Paystack talk about the same payment.
4. **Webhook**: This is an HTTP POST another system sends to a URL on our server when something happens. Paystack sends one called `charge.success` when a payment succeeds.
5. **Signature**: This is a code worked out from the webhook's exact body and a secret only the sender and we know. If the code matches, the webhook really came from the sender and wasn't changed on the way.
6. **HMAC**: This stands for **hash-based message authentication code**. It's the recipe for that code: mix the secret and the message, then hash them. Without the secret, nobody can make a matching code.
7. **At-least-once delivery**: This means the sender promises every webhook arrives *at least* once, and sometimes more than once. Receivers must cope with duplicates.
8. **Verify call**: This is an API call *we* make to Paystack, asking "what really happened to payment `mp-42-...`?". It's our backup when we haven't heard a webhook.
9. **Backoff**: This is waiting longer after each failed try: 30 seconds, then a minute, then two. **Jitter** is a small random extra on each wait, so many retries don't all land at the same moment.

## What to install
<!-- bite: 0509cd68-1713-46c1-972b-edfd31cb115a -->

Nothing new in Go: `net/http` is a full HTTP **client** as well as a server, and `crypto/hmac` makes signatures. You need settings, in `.env`:

```text
PAYSTACK_SECRET_KEY=sk_test_...
PUBLIC_URL=http://localhost:8080
OKADA_WEBHOOK_URL=http://localhost:9090/hooks/mama-put
OKADA_WEBHOOK_SECRET=<another long random value, made with openssl rand -base64 32>
```

`PUBLIC_URL` is where customers' browsers reach us; Paystack sends them back there. The Okada settings point at a pretend partner on your own laptop for now; step 10 makes one.

## Step 1: why paying can't happen in one request
<!-- bite: 2fcef7b8-5eb2-475e-bcee-67388eb6cc06 -->

Every request so far went: request in, work, answer out, done. A payment can't work like that, because the middle part happens somewhere we can't see:

1. Ada asks us to pay for order 42.
2. We ask Paystack to start a checkout. Paystack gives us a link.
3. We send Ada the link. Her app opens Paystack's page.
4. Ada types her card details, and maybe a one-time code from her bank. This could take ten seconds or ten minutes. She might give up.
5. Paystack sends Ada's browser back to our site.
6. Separately, Paystack sends **us** a webhook: `charge.success` for `mp-42-...`.

Step 5 is tempting. Ada's browser lands on `https://mamaput.example/payment-done?reference=mp-42-...`, so why not mark the order paid right there?

Because anyone can type that URL. Ada (or someone less honest than Ada) can visit it without paying a kobo. And the opposite also happens: Ada pays, closes the tab before the redirect, and never lands on step 5 at all. The redirect is just the browser, and the browser is the customer's.

So, the rule for the whole lesson: **an order becomes paid only when Paystack itself says so**: through a signed webhook, or through a verify call we make to Paystack ourselves.

## Seeing the payment travel
<!-- bite: 4581fcc5-0025-48c5-b01c-63174a285740 -->

Why paying takes a round trip through Paystack, and why the trip back proves nothing.

![Paying for order 42: Mama Put starts a payment with reference mp-42-..., Paystack gives a checkout link; Ada pays on Paystack's page; the redirect back is only a hint, because anyone can visit that address. The signed webhook from Paystack, or our own verify call in Payments and Webhooks 2, is what marks the order paid](../../../images/nh-payment-flow.svg)

## Step 2: the tables
<!-- bite: 9fa81597-f684-40c5-a90c-3d10789d5ab4 -->

`migrations/011_payments.sql`:

```sql
CREATE TABLE payments (
  id           bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  order_id     bigint NOT NULL REFERENCES orders (id),
  reference    text   NOT NULL UNIQUE,
  amount_kobo  bigint NOT NULL CHECK (amount_kobo > 0),
  status       text   NOT NULL DEFAULT 'started'
               CHECK (status IN ('started', 'succeeded', 'failed')),
  created_at   timestamptz NOT NULL DEFAULT now(),
  settled_at   timestamptz
);

CREATE INDEX payments_order_id_idx ON payments (order_id);

ALTER TABLE orders ADD COLUMN paid_at timestamptz;
```

Why a separate `payments` table, instead of a `paid` column on the order? Because one order can have **several payment attempts**. Ada starts paying, her card is declined, she tries another card. Each attempt gets its own row and its own reference. The order is paid when one of them succeeds, and `orders.paid_at` records when.

`amount_kobo` is copied onto the payment when it starts. That's the amount we *asked* for, and later we'll check Paystack collected exactly that.

`migrations/012_webhooks.sql`:

```sql
-- Webhooks we've received and finished handling.
CREATE TABLE webhook_events_received (
  provider     text NOT NULL,
  event_key    text NOT NULL,
  handled_at   timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (provider, event_key)
);

-- Webhooks we send, and how far each has got.
CREATE TABLE webhook_deliveries (
  id              uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
  url             text        NOT NULL,
  event_type      text        NOT NULL,
  payload         jsonb       NOT NULL,
  attempts        integer     NOT NULL DEFAULT 0,
  next_attempt_at timestamptz NOT NULL DEFAULT now(),
  delivered_at    timestamptz,
  last_error      text,
  created_at      timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX webhook_deliveries_due_idx
  ON webhook_deliveries (next_attempt_at)
  WHERE delivered_at IS NULL;
```

The first table is for webhooks coming in, the second for webhooks going out. The index is **partial**, like [[backend/frameworks/net-http/04-who-can-do-what/033-idempotency-1|Idempotency 1]]': it only holds rows still waiting to be sent, so it stays small however many thousands have been delivered. `gen_random_uuid()` is built into Postgres since version 13.

```bash
make migrate
```

## Step 3: talking to Paystack
<!-- bite: 56342753-31a7-42eb-8914-2a4be4682e10 -->

Every outside service gets one small file that knows how to talk to it, and the rest of the app talks to it through an interface we own. It's the [[backend/frameworks/net-http/02-the-core-backend/005-structuring-a-go-service|Structuring a Go Service]] idea again: the orders service doesn't know about SQL, and the payments service won't know about Paystack's URLs.

First, one new kind of error. So far every error was the *client's* fault (400s) or a broken rule. Now there's a third case: Paystack is down, or slow, or answers nonsense. That's nobody's fault in the request, and the usual status is **502 Bad Gateway**: "I'm a gateway to another service, and it let me down". Add `Upstream` to the kinds in `apperr`, and `apperr.Upstream: http.StatusBadGateway` to `statusFor`.

`internal/payments/payments.go`:

```go
// Package payments takes payments through a provider, and settles them exactly once.
package payments

import (
	"context"
	"time"

	"mamaput/internal/apperr"
	"mamaput/internal/money"
)

type Status string

const (
	StatusStarted   Status = "started"
	StatusSucceeded Status = "succeeded"
	StatusFailed    Status = "failed"
)

type Payment struct {
	ID        int64
	OrderID   int64
	Reference string
	Amount    money.Kobo
	Status    Status
	CreatedAt time.Time
}

// Seen is what the provider says happened to a payment.
type Seen struct {
	Succeeded bool
	Amount    money.Kobo
	Currency  string
}

// Provider is a payment company, as this package needs it.
type Provider interface {
	StartCheckout(ctx context.Context, email string, amount money.Kobo, reference, callbackURL string) (checkoutURL string, err error)
	Verify(ctx context.Context, reference string) (Seen, error)
}

var (
	ErrPaymentNotFound = apperr.New(apperr.NotFound, "payment-not-found", "There's no such payment.")
	ErrAlreadyPaid     = apperr.New(apperr.Conflict, "order-already-paid", "This order is already paid.")
	errUpstream        = func(code string) *apperr.Error {
		return apperr.New(apperr.Upstream, code, "We couldn't reach the payment service. Please try again.")
	}
)
```

Now the Paystack side, `internal/payments/paystack.go`:

```go
package payments

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"net/http"
	"net/url"

	"mamaput/internal/money"
)

type Paystack struct {
	baseURL   string
	secretKey string
	client    *http.Client
}

// NewPaystack talks to baseURL ("https://api.paystack.co" in real life; a test server in tests).
func NewPaystack(baseURL, secretKey string, client *http.Client) *Paystack {
	return &Paystack{baseURL: baseURL, secretKey: secretKey, client: client}
}

func (p *Paystack) call(ctx context.Context, method, path string, body, out any) error {
	var reqBody *bytes.Reader
	if body != nil {
		b, err := json.Marshal(body)
		if err != nil {
			return err
		}
		reqBody = bytes.NewReader(b)
	} else {
		reqBody = bytes.NewReader(nil)
	}
	req, err := http.NewRequestWithContext(ctx, method, p.baseURL+path, reqBody)
	if err != nil {
		return err
	}
	req.Header.Set("Authorization", "Bearer "+p.secretKey)
	req.Header.Set("Content-Type", "application/json")

	res, err := p.client.Do(req)
	if err != nil {
		return fmt.Errorf("%w: %v", errUpstream("payment-provider-unreachable"), err)
	}
	defer res.Body.Close()
	if res.StatusCode < 200 || res.StatusCode >= 300 {
		return fmt.Errorf("%w: status %d", errUpstream("payment-provider-error"), res.StatusCode)
	}
	if err := json.NewDecoder(http.MaxBytesReader(nil, res.Body, 1<<20)).Decode(out); err != nil {
		return fmt.Errorf("%w: %v", errUpstream("payment-provider-bad-response"), err)
	}
	return nil
}

func (p *Paystack) StartCheckout(ctx context.Context, email string, amount money.Kobo, reference, callbackURL string) (string, error) {
	var out struct {
		Status bool `json:"status"`
		Data   struct {
			AuthorizationURL string `json:"authorization_url"`
		} `json:"data"`
	}
	err := p.call(ctx, "POST", "/transaction/initialize", map[string]any{
		"email": email, "amount": int64(amount), "reference": reference, "callback_url": callbackURL,
	}, &out)
	if err != nil {
		return "", err
	}
	if !out.Status || out.Data.AuthorizationURL == "" {
		return "", errUpstream("payment-provider-bad-response")
	}
	return out.Data.AuthorizationURL, nil
}

func (p *Paystack) Verify(ctx context.Context, reference string) (Seen, error) {
	var out struct {
		Status bool `json:"status"`
		Data   struct {
			Status   string `json:"status"` // "success", "failed", "abandoned", ...
			Amount   int64  `json:"amount"` // in kobo
			Currency string `json:"currency"`
		} `json:"data"`
	}
	if err := p.call(ctx, "GET", "/transaction/verify/"+url.PathEscape(reference), nil, &out); err != nil {
		return Seen{}, err
	}
	if !out.Status || out.Data.Currency == "" {
		return Seen{}, errUpstream("payment-provider-bad-response")
	}
	return Seen{Succeeded: out.Data.Status == "success", Amount: money.Kobo(out.Data.Amount), Currency: out.Data.Currency}, nil
}
```

`fmt.Errorf("%w: %v", errUpstream(...), err)` wraps **our** calm error, with Paystack's details tacked on after it. `WriteError` ([[backend/frameworks/net-http/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]]) finds the `*apperr.Error` with `errors.As`, sends its calm message to Ada, and logs the whole thing, details included. Paystack's messages are written for us, not for her, and can mention things she shouldn't see.

Four habits in there, and they matter for every outside service, not just Paystack:

1. **A timeout on every call.** In `run`, the client is built as `&http.Client{Timeout: 10 * time.Second}`. **`http.DefaultClient` has no timeout at all**: if Paystack hangs, Ada's request hangs with it, for ever, and so does every request behind hers. Never use the default client for anything outside your own machine. [[backend/frameworks/net-http/07-more-than-one-service/068-calling-services-safely-1|Lesson 068]] goes much further with this.
2. **The request carries the caller's context.** `NewRequestWithContext(ctx, ...)` means that if Ada gives up and her request is cancelled, our call to Paystack is cancelled too, instead of carrying on for nobody.
3. **Check what comes *back*.** We validate what clients send us ([[backend/frameworks/net-http/02-the-core-backend/007-validation-1|Input Validation 1]]). An outside service's answer is input too. If Paystack ever changes its response, we get a clear `payment-provider-bad-response`, not an empty checkout link quietly sent to Ada. The answer's size is capped as well: `MaxBytesReader` works on any reader, with `nil` for the writer when there's no response to close.
4. **The base URL is a setting.** In production it's `https://api.paystack.co`; in a test it's an `httptest.NewServer`'s address (step 11), so the real code runs against a pretend Paystack.

`amount` is in kobo. That's why we moved to kobo in [[backend/frameworks/net-http/03-designing-the-api-properly/022-versioning-1|Versioning 1]]: ₦3,000 is `300000`. Send `3000` and Ada is asked to pay ₦30. `money.Kobo` makes the unit part of the type, so `int64(amount)` is the one, visible place it becomes a plain number.

## Step 4: starting a checkout
<!-- bite: e87dc6ee-fabd-4563-ba49-52f32c5d13e5 -->

The customer flow is a new route: "pay for this order". It creates a payment attempt, asks Paystack for a checkout link, and gives the link back.

The service needs orders (to check Ada may pay for this one), users (for her email), a store and the provider. Each is a small interface, declared here, the way [[backend/frameworks/net-http/02-the-core-backend/005-structuring-a-go-service|Structuring a Go Service]] taught. `internal/payments/service.go`:

```go
package payments

import (
	"context"
	"crypto/rand"
	"errors"
	"log/slog"
	"strconv"

	"mamaput/internal/auth"
	"mamaput/internal/money"
	"mamaput/internal/orders"
)

type Orders interface {
	Get(ctx context.Context, actor auth.Identity, id int64) (orders.Order, error)
}

type Users interface {
	Find(ctx context.Context, id int64) (auth.User, error)
}

type Store interface {
	Create(ctx context.Context, orderID int64, reference string, amount money.Kobo) error
	FindByReference(ctx context.Context, reference string) (Payment, error)
	MarkFailed(ctx context.Context, reference string) error
	MarkSucceeded(ctx context.Context, reference string) (Outcome, error)
}

type Outcome string

const (
	Paid                Outcome = "paid"
	AlreadySettled      Outcome = "already-settled"
	OrderWasAlreadyPaid Outcome = "order-was-already-paid"
	Unknown             Outcome = "unknown"
	Failed              Outcome = "failed"
	Mismatch            Outcome = "mismatch"
)

type Service struct {
	store     Store
	orders    Orders
	users     Users
	provider  Provider
	publicURL string
	log       *slog.Logger
}

func NewService(store Store, orders Orders, users Users, provider Provider, publicURL string, log *slog.Logger) *Service {
	return &Service{store: store, orders: orders, users: users, provider: provider, publicURL: publicURL, log: log}
}

type Checkout struct {
	Reference   string
	CheckoutURL string
}

func (s *Service) StartCheckout(ctx context.Context, actor auth.Identity, orderID int64) (Checkout, error) {
	order, err := s.orders.Get(ctx, actor, orderID) // 404 unless it's actor's order
	if err != nil {
		return Checkout{}, err
	}
	if order.PaidAt != nil {
		return Checkout{}, ErrAlreadyPaid
	}
	user, err := s.users.Find(ctx, actor.UserID)
	if err != nil {
		return Checkout{}, err
	}

	reference := "mp-" + strconv.FormatInt(order.ID, 10) + "-" + rand.Text()
	if err := s.store.Create(ctx, order.ID, reference, order.Total); err != nil {
		return Checkout{}, err
	}
	link, err := s.provider.StartCheckout(ctx, user.Email, order.Total, reference, s.publicURL+"/payment-done")
	if err != nil {
		return Checkout{}, err
	}
	return Checkout{Reference: reference, CheckoutURL: link}, nil
}
```

(`Order` gains `PaidAt *time.Time`, scanned from `paid_at` like `CustomerID` in [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]]).

Look at what `StartCheckout` reuses. `orders.Get(ctx, actor, orderID)` already hides other customers' orders as 404 ([[backend/frameworks/net-http/04-who-can-do-what/030-authorization-2|Authorization 2]]), so Bayo can't start paying for Ada's order. And the amount comes from **our** database, `order.Total`, never from the request: there's no request body at all, so a client that sends `{"amount": 100}` has nowhere to put it.

The reference is `mp-`, the order ID, and [[backend/frameworks/net-http/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]]' `rand.Text()`. Paystack only allows letters, digits, `-`, `.` and `=` in a reference, and `rand.Text` uses only capital letters and digits. The order ID makes it readable in Paystack's dashboard; the random part makes every attempt unique, so Ada's second try doesn't clash with her first.

`payments` imports `orders` and `auth`. Nothing imports `payments` except `app` and `run`, so the arrows still point one way.

### Settling: the one place a payment becomes paid

```go
// Settle is the ONE place a payment is marked succeeded. The webhook and the
// verify call both end here, and it is safe to call any number of times.
func (s *Service) Settle(ctx context.Context, reference string, seen Seen) (Outcome, error) {
	p, err := s.store.FindByReference(ctx, reference)
	if errors.Is(err, ErrPaymentNotFound) {
		s.log.Warn("payment for an unknown reference", "reference", reference)
		return Unknown, nil
	}
	if err != nil {
		return "", err
	}
	if !seen.Succeeded {
		return Failed, s.store.MarkFailed(ctx, reference)
	}
	if seen.Currency != "NGN" || seen.Amount != p.Amount {
		s.log.Error("PAYMENT AMOUNT MISMATCH", "reference", reference,
			"expected", p.Amount, "got", seen.Amount, "currency", seen.Currency)
		return Mismatch, nil
	}
	outcome, err := s.store.MarkSucceeded(ctx, reference)
	if outcome == OrderWasAlreadyPaid {
		s.log.Error("order paid twice, refund needed", "reference", reference, "order", p.OrderID)
	}
	return outcome, err
}
```

This is the most important function in the lesson. It checks three things before believing a "success":

1. **We know this reference.** A webhook for a payment we never started gets logged and ignored.
2. **The currency and amount are exactly what we asked for.** If someone found a way to pay ₦30 for a ₦3,000 order, this is where it stops. A mismatch is logged at `Error` level, because it should never happen and a person must look.
3. **It hasn't already been counted.** That's inside `MarkSucceeded`, next.

And at the end, one awkward case. Ada opens checkout in two tabs and pays in both. Both succeed at Paystack; she's paid twice. Our database can't undo that, so we log "refund needed" and someone refunds the second payment from the Paystack dashboard. (Automating that refund — a `refunds` row here, a job to send it — is [[backend/frameworks/net-http/05-what-real-products-need/043-payments-and-webhooks-4|Payments and Webhooks 4]]'s work.)

`Settle` never returns an error for "unknown", "failed" or "mismatch". Those are answers, not failures: the webhook was received and understood. Only a real problem, like the database being down, is an error, and that's what makes Paystack retry later.

`internal/payments/postgres.go`, the method that matters:

```go
func (s *PostgresStore) MarkSucceeded(ctx context.Context, reference string) (Outcome, error) {
	outcome := AlreadySettled
	err := pgx.BeginFunc(ctx, s.pool, func(tx pgx.Tx) error {
		var orderID int64
		err := tx.QueryRow(ctx, `
			UPDATE payments SET status = 'succeeded', settled_at = now()
			 WHERE reference = $1 AND status = 'started'
			RETURNING order_id`, reference).Scan(&orderID)
		if errors.Is(err, pgx.ErrNoRows) {
			return nil // someone settled it first; nothing to do
		}
		if err != nil {
			return err
		}

		tag, err := tx.Exec(ctx, "UPDATE orders SET paid_at = now() WHERE id = $1 AND paid_at IS NULL", orderID)
		if err != nil {
			return err
		}
		outcome = Paid
		if tag.RowsAffected() == 0 {
			outcome = OrderWasAlreadyPaid
		}
		return nil
	})
	return outcome, err
}
```

The guarded `UPDATE`, for the fourth time in this subject. `WHERE status = 'started'` means only the **first** caller changes the row. If the webhook and the verify call arrive at the same instant, Postgres locks the row for one, and the other finds the status already `succeeded` and updates nothing. No double counting, without any "check, then update" race. The transaction makes the payment and the order change together, or not at all.

The other methods (`Create`, `FindByReference` returning `ErrPaymentNotFound` for no rows, and `MarkFailed` with `WHERE status = 'started'`) are plain pgx like [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]]. Write them in the practice.

### The route

`internal/payments/handlers.go`:

```go
func (h *Handler) Register(mux *http.ServeMux, idempotent func(http.Handler) http.Handler) {
	mux.Handle("POST /v2/orders/{id}/payments",
		auth.RequireUser(idempotent(httpx.HandlerFunc(h.start))))
	mux.Handle("GET /v2/payments/{reference}", auth.RequireUser(httpx.HandlerFunc(h.check)))
}

type checkoutV2 struct {
	Reference   string `json:"reference"`
	CheckoutURL string `json:"checkoutUrl"`
}

func (h *Handler) start(w http.ResponseWriter, r *http.Request) error {
	who, err := auth.Current(r.Context())
	if err != nil {
		return err
	}
	id, err := httpx.PathID(r, "id")
	if err != nil {
		return err
	}
	c, err := h.svc.StartCheckout(r.Context(), who, id)
	if err != nil {
		return err
	}
	return httpx.WriteData(w, http.StatusCreated, checkoutV2{Reference: c.Reference, CheckoutURL: c.CheckoutURL})
}
```

`idempotent` is [[backend/frameworks/net-http/04-who-can-do-what/033-idempotency-1|Idempotency 1]]'s `idempotency.Require`, so a retried "Pay" tap gets the same checkout link back instead of starting a second payment. (It needs a body to fingerprint; an empty one is fine, and hashes the same every time.)

```bash
curl -s -X POST localhost:8080/v2/orders/42/payments \
  -H "Authorization: Bearer $TOKEN" -H "Idempotency-Key: pay-42-first-try"
```

```json
{
  "data": {
    "reference": "mp-42-K7Q3VJXN2MZ4WQ6R5T7YB3HDAE",
    "checkoutUrl": "https://checkout.paystack.com/abc123xyz"
  }
}
```

Open that link in a browser and you'll see Paystack's test checkout. Paystack's docs list the test cards that succeed or fail. Pay with a successful one. Paystack now wants to tell us about it, which brings us to the webhook.

**Next:** [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-2|Payments and Webhooks 2: Receiving Paystack's Webhook]].

## The Go in this lesson
<!-- bite: fb81698e-c856-4b8f-ad63-6337e6768327 -->

1. **`http.Client{Timeout: ...}`**: Go's HTTP client. One client is safe to share between goroutines and keeps connections open for reuse, so make it once in `run` and pass it in. Never use `http.DefaultClient` (or `http.Get`) for outside calls: it has no timeout.
2. **`http.NewRequestWithContext(ctx, method, url, body)`** and **`client.Do(req)`**: Build a request that's cancelled with `ctx`, then send it.
3. **`defer res.Body.Close()`**: Always close a response body, or the connection can't be reused, and your program slowly runs out of them.
4. **`url.PathEscape(reference)`**: Makes text safe to put inside a URL path, so a reference with `/` or `?` in it can't change which URL we call.
5. **`fmt.Errorf("%w: %v", ourErr, theirErr)`**: Wraps our error (`%w`, so `errors.As` finds it) and adds theirs as plain text (`%v`) for the logs.
6. **Anonymous structs**, `var out struct { Status bool ... }`: A struct type written in place, used once, for decoding one response. No need to name what only one function uses.

## Check your understanding
<!-- bite: 03244d26-3cf1-4713-88ce-d365fca96410 -->

Try each one before you open the answer.

1. <!-- q: open id="33f72fea-7681-4661-88df-4f2fd1c72b86" -->
   Why can't Mama Put mark an order paid when Ada's browser lands back on `/payment-done`?

   <details><summary>Answer</summary>

   Because the browser is the customer's: anyone can type that address without paying, and a customer who closes the tab early never arrives at all. The redirect is a hint to go and check, never proof. Only Paystack's signed webhook, or our own verify call, can say a payment happened.

   </details>

2. <!-- q: open id="d72d5867-ed78-4786-b5af-796671843171" -->
   Ada opens checkout in two tabs and pays in both. Both payments succeed at Paystack. What does `Settle` do about the second one, and why isn't that the end of it?

   <details><summary>Answer</summary>

   The second payment's row is still marked `succeeded` at Paystack and in our `payments` table — the money really arrived — but its order already has `paid_at`, so `MarkSucceeded` answers `OrderWasAlreadyPaid` and `Settle` logs "order paid twice, refund needed". Logging isn't refunding: [[backend/frameworks/net-http/05-what-real-products-need/043-payments-and-webhooks-4|Payments and Webhooks 4]] turns that log line into a real refund, sent automatically.

   </details>

3. <!-- q: mcq id="7a35f8e1-18fe-4c39-85a5-ccc15b84c1c3" -->
   Where does the amount charged come from?

   - [ ] The request body, so the client can offer a discount
   - [x] Our database: `order.Total`, read in `StartCheckout`
   - [ ] Paystack's checkout page, from what Ada actually pays
   - [ ] The reference, which carries the amount in it

   <details><summary>Answer</summary>

   From `order.Total` in `StartCheckout`. There is no request body at all, so a client sending `{"amount": 100}` has nowhere to put it. `Settle` then checks that what Paystack collected is exactly that amount, in NGN, before believing anything.

   </details>

4. <!-- q: open id="d12ae937-f136-4039-bf7e-f63b803029cc" -->
   Why does the Paystack client get a 10-second timeout, and what does `http.DefaultClient` get wrong?

   <details><summary>Answer</summary>

   An outside call can hang forever — a stuck Paystack, a dead network. `http.DefaultClient` has no timeout, so the request (and Ada, and the goroutine) waits with it. One shared client with `Timeout: 10 * time.Second` bounds every call, and a timeout becomes the calm 502 the customer sees.

   </details>

5. <!-- q: open id="d6fe81ce-1678-4ad3-be83-85771969ab96" -->
   The webhook and the verify call arrive at the same instant for one payment. What stops the order being counted paid twice?

   <details><summary>Answer</summary>

   `MarkSucceeded`'s guarded update: `UPDATE payments SET status = 'succeeded' ... WHERE reference = $1 AND status = 'started'`. Postgres locks the row for the first caller; the second finds no `started` row to change and does nothing. The check is inside the update, so there is no check-then-update race.

   </details>

## Before moving on
<!-- bite: 11b7b456-424b-4de1-926b-9b5b275a15fb -->

A checkout can now start: our own amount, our own reference, a Paystack link, and one guarded place — `Settle` — where a payment is allowed to become paid. But nothing has called it yet. Ada's browser coming back proves nothing, so the word has to come from Paystack itself, signed.

**Next:** [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-2|Payments and Webhooks 2: Receiving Paystack's Webhook]]. The webhook arrives, the signature is checked on the exact bytes, duplicates are skipped, and a verify call stands behind it.

## Related
<!-- bite: 711a1ead-0bf1-4024-aa8a-fd050cbfd6ec -->

- [[backend/frameworks/net-http/04-who-can-do-what/036-testing-2|Previous: Testing 2: Permissions, Contracts and a Real Database]]
- [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-2|Next: Payments and Webhooks 2: Receiving Paystack's Webhook]]
- [[backend/frameworks/net-http/04-who-can-do-what/033-idempotency-1|Idempotency 1]] — safe-to-repeat thinking, on payments next
- [[backend/frameworks/express/05-what-real-products-need/036-payments-and-webhooks-1|The same lesson in Express]] — where the raw body needs special mounting

## About this lesson
<!-- bite: 47d2d928-a59e-4d94-a055-4918acf74223 -->

- **Not run yet:** brought to the standard on 2026-12-11 (question line, picture, tagged quiz) without running the code again.
- **Level:** Advanced. Part 1 on payments and webhooks, in [[backend/frameworks/net-http/index|net/http]]. Covers why paying spans requests, the payments table with a unique reference per attempt, a Paystack client with timeouts and checked answers, starting a checkout from our own amount, and `Settle`: the one place a payment becomes paid, guarded in SQL so it happens exactly once. Written for Go 1.24 or later and pgx v5, against Paystack's test mode.
- **History:** split from the old lesson *Payments and Webhooks* on 2026-12-10 without re-checking; brought to the standard on 2026-12-11. Its Go list's webhook, sender and test items live in [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-2|Payments and Webhooks 2]] and [[backend/frameworks/net-http/05-what-real-products-need/039-payments-and-webhooks-3|Payments and Webhooks 3]] now; its quiz, practice and project tree stay in part 3.
