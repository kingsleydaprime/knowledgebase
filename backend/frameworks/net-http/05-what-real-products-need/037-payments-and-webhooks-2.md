---
id: 89db5812-7dba-41f3-9c13-2ed754b56aec
---

# Payments and Webhooks 2: Receiving Paystack's Webhook

Paystack knows Ada paid ₦3,000, and it wants to tell Mama Put. How does our server know that message really came from Paystack — and not from Ada, or anyone else?

## Before you start
<!-- bite: 24ec24a6-8f5d-4df3-9315-73d568799690 -->

You should have:

1. Finished [[backend/frameworks/net-http/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1]], so a checkout can start and `Settle` is the one place a payment becomes paid — waiting, so far, for someone to call it.
2. Paystack's dashboard open in test mode, where the webhook URL is set (Step 6).

After this lesson you will be able to:

1. Receive a webhook: read the exact bytes, check Paystack's HMAC signature on them, and only then decode.
2. Give webhooks their own short middleware chain, outside the API versions and away from the rate limiter.
3. Skip duplicates without ever losing a payment: work first, record second, and rely on `Settle` being safe twice.
4. Verify a payment ourselves as the backup, and refuse to cook an order that hasn't been paid for.

## What a webhook is
<!-- bite: 1c63ec3d-83e1-497e-b0dc-1190e0b3c8c9 -->

**A webhook is an HTTP POST another system sends to a URL on our server when something happens.** Paystack sends one called `charge.success` when a payment succeeds. It is a claim, not a proof: anyone can POST to our address claiming Ada paid. What makes it believable is the **signature** — an HMAC worked out from the exact body bytes with a secret only Paystack and we know. Check that, and the message is Paystack's.

This is part 2 of the payments lessons. Part 1 started checkouts; here the news comes back and lands in `Settle`. Part 3 turns the same machinery around and sends our own signed webhooks to Okada Riders.

## Where we stopped
<!-- bite: 8f088b77-5350-46c0-a3b1-0ff18b48eed3 -->

Step 4 ended with Paystack's checkout page open in Ada's browser and a `payments` row waiting at `started`. `Settle` exists but nothing calls it. Ada is about to pay — and to come back to our site and say so, which Part 1 said we must never believe on its own.

## Step 5: receiving the webhook
<!-- bite: ddcf1b97-15da-4910-9872-196a9d8f6faa -->

When the payment succeeds, Paystack sends a POST to the webhook URL you set in its dashboard (Settings → API Keys & Webhooks). The body looks like this, trimmed:

```json
{
  "event": "charge.success",
  "data": {
    "id": 4099260516,
    "reference": "mp-42-K7Q3VJXN2MZ4WQ6R5T7YB3HDAE",
    "amount": 300000,
    "currency": "NGN",
    "status": "success"
  }
}
```

And one header that matters: `x-paystack-signature`. Paystack works it out as the **HMAC SHA-512** of the exact body bytes, using your secret key, written as hex. We work out the same thing. If they match, only someone with our secret key could have made this request, and that's Paystack.

### No raw body problem in Go

In Express, this is the hard part: the JSON parser runs for every request, reads the body, turns it into an object and throws the bytes away, so the webhook route has to be mounted before it, with a special raw parser. And you can't rebuild the bytes from the object: `{"event": "charge.success"}` with a space and without one are different bytes, with different signatures.

In Go, there's no such problem. Nothing reads a body unless your handler does. The body is just bytes until **you** decide to decode it, so the webhook handler reads the bytes, checks the signature on them, and only then decodes those same bytes. [[backend/frameworks/net-http/02-the-core-backend/007-validation-1|Input Validation 1]]'s design, where each handler decodes its own body, pays off here without you doing anything.

### Its own small chain

There's one thing to arrange, though. Our chain from [[backend/frameworks/net-http/04-who-can-do-what/030-security-1|Security 1]] runs the **rate limit** on every request, per address. Paystack sends from a few addresses, and on a busy lunch hour, hundreds of payments' webhooks from those same few addresses would hit the limit, and we'd start refusing Paystack. CORS and `Authenticate` mean nothing here either: Paystack isn't a browser, and it has no login. The signature is this route's protection.

So `app.New` grows a **root mux** with two doors, each with its own chain:

```go
func New(d Deps) http.Handler {
	api := http.NewServeMux()
	// ... everything from before goes on api ...

	hooks := http.NewServeMux()
	payments.NewWebhooks(d.Payments, d.PaystackSecret, d.ReceivedEvents).Register(hooks)

	root := http.NewServeMux()
	root.Handle("/webhooks/", httpx.Chain(httpx.MuxProblems(hooks),
		httpx.RequestID, httpx.LogRequests(d.Logger), httpx.RecoverPanic))
	root.Handle("/", httpx.Chain(httpx.MuxProblems(api),
		httpx.RequestID, httpx.LogRequests(d.Logger), httpx.RecoverPanic,
		httpx.SecurityHeaders, httpx.CORS(d.CORS),
		httpx.RateLimit(d.GeneralLimit, d.ClientIP), auth.Authenticate(d.Tokens)))
	return root
}
```

`/webhooks/` is more specific than `/`, so webhooks go through the short chain: request IDs, logging and panic recovery, which every request deserves, and nothing else. Everything else goes through the full one. It's [[backend/frameworks/net-http/03-designing-the-api-properly/021-versioning-1|Versioning 1]]'s "a mux inside a mux" again, this time to give two groups of routes different middleware.

It also lives outside `/v1` and `/v2`. Our API versions describe *our* shapes; this route receives Paystack's shape, which we don't control.

### Checking the signature

`internal/httpx/signatures.go`, since our own outgoing webhooks will need the same:

```go
package httpx

import (
	"crypto/hmac"
	"encoding/hex"
	"hash"
)

// HMACHex is the hex HMAC of message with secret, using the hash h (sha256.New, sha512.New).
func HMACHex(h func() hash.Hash, secret string, message []byte) string {
	mac := hmac.New(h, []byte(secret))
	mac.Write(message)
	return hex.EncodeToString(mac.Sum(nil))
}

// SameHex compares two hex signatures in constant time.
func SameHex(a, b string) bool {
	x, errX := hex.DecodeString(a)
	y, errY := hex.DecodeString(b)
	return errX == nil && errY == nil && len(x) > 0 && hmac.Equal(x, y)
}
```

Why not `a == b`? Because `==` stops at the first different character. A wrong signature that starts with the right three characters takes a tiny bit longer to reject than one that's wrong from the first. With enough attempts and careful timing, an attacker can use that difference to discover the right signature one character at a time. `hmac.Equal` always compares every byte, so it takes the same time whatever the answer. It's `subtle.ConstantTimeCompare` from [[backend/frameworks/net-http/02-the-core-backend/004-middleware|Middleware]] with a friendlier name. `len(x) > 0` refuses an empty signature, which would otherwise "match" an empty one.

### The webhook handler

`internal/payments/webhooks.go`:

```go
package payments

import (
	"context"
	"crypto/sha512"
	"encoding/json"
	"fmt"
	"io"
	"net/http"

	"mamaput/internal/apperr"
	"mamaput/internal/httpx"
	"mamaput/internal/money"
)

type ReceivedEvents interface {
	Has(ctx context.Context, provider, key string) (bool, error)
	Record(ctx context.Context, provider, key string) error
}

type Webhooks struct {
	svc      *Service
	secret   string
	received ReceivedEvents
}

func NewWebhooks(svc *Service, secret string, received ReceivedEvents) *Webhooks {
	return &Webhooks{svc: svc, secret: secret, received: received}
}

func (h *Webhooks) Register(mux *http.ServeMux) {
	mux.Handle("POST /webhooks/paystack", httpx.HandlerFunc(h.paystack))
}

var errBadSignature = apperr.New(apperr.Unauthenticated, "bad-webhook-signature", "The webhook signature is not valid.")

func (h *Webhooks) paystack(w http.ResponseWriter, r *http.Request) error {
	// 1. Is it really from Paystack? Check the exact bytes, before anything else.
	body, err := io.ReadAll(http.MaxBytesReader(w, r.Body, 100<<10))
	if err != nil {
		return apperr.New(apperr.TooLarge, "body-too-large", "The webhook body is too large.")
	}
	if !httpx.SameHex(httpx.HMACHex(sha512.New, h.secret, body), r.Header.Get("X-Paystack-Signature")) {
		return errBadSignature
	}

	// 2. Only now, decode it.
	var event struct {
		Event string          `json:"event"`
		Data  json.RawMessage `json:"data"`
	}
	if err := json.Unmarshal(body, &event); err != nil {
		return apperr.New(apperr.Invalid, "bad-webhook-body", "Unexpected webhook body.")
	}

	// 3. Events we don't handle: say "thanks", or Paystack keeps resending them.
	if event.Event != "charge.success" {
		w.WriteHeader(http.StatusOK)
		return nil
	}
	var charge struct {
		ID        int64  `json:"id"`
		Reference string `json:"reference"`
		Amount    int64  `json:"amount"`
		Currency  string `json:"currency"`
		Status    string `json:"status"`
	}
	if err := json.Unmarshal(event.Data, &charge); err != nil || charge.ID == 0 || charge.Reference == "" {
		return apperr.New(apperr.Invalid, "bad-webhook-body", "Unexpected charge in webhook.")
	}
	key := fmt.Sprintf("%s:%d", event.Event, charge.ID)

	// 4. Seen it already? Then we're done.
	seen, err := h.received.Has(r.Context(), "paystack", key)
	if err != nil {
		return err
	}
	if seen {
		w.WriteHeader(http.StatusOK)
		return nil
	}

	// 5. Do the work (safe to repeat), THEN record it.
	if _, err := h.svc.Settle(r.Context(), charge.Reference, Seen{
		Succeeded: charge.Status == "success", Amount: money.Kobo(charge.Amount), Currency: charge.Currency,
	}); err != nil {
		return err
	}
	if err := h.received.Record(r.Context(), "paystack", key); err != nil {
		return err
	}
	w.WriteHeader(http.StatusOK)
	return nil
}
```

Read it top to bottom; the order is the security.

1. **Signature first, before anything else.** Before decoding, before looking anything up. An unsigned request gets a 401 and costs us one hash. The body is capped at 100 KB, because even checking a signature means reading the body, and a stranger could send gigabytes.
2. **Decode only after.** We never decode bytes from a stranger. `json.RawMessage` keeps `data` as raw bytes until we know which event it is, so each event can decode it into its own shape.
3. **Answer 200 to events we don't care about.** Paystack sends other events too: transfers, refunds, subscriptions. If we answered 404, Paystack would think delivery failed and retry for days.
4. **Skip what we've handled.** Paystack's events don't carry their own event ID, so we make a key from the event name and the charge's ID, which is unique per transaction.
5. **Work first, record second.** This order is deliberate. If we recorded "handled" first and then crashed before `Settle`, Paystack's retry would be skipped as "seen", and Ada's payment would be lost for ever. Working first means the worst case is doing the work twice, and `Settle` is built to be safe twice (the guarded `UPDATE` from step 4).

Which shows something important: the received-events table is a shortcut, not the real protection. The real protection is that `Settle` is idempotent by itself. The table just saves us repeating work. Whenever you handle a webhook, ask "what if this exact one arrives twice, at the same time?", and make sure the answer is "nothing bad".

Notice also that this route doesn't use [[backend/frameworks/net-http/04-who-can-do-what/032-idempotency-1|Idempotency 1]]'s `idempotency.Require`. That middleware needs a logged-in user and a key the client chose. Paystack has neither; the charge ID is its natural key, and `Settle` is safe to repeat anyway.

The received-events store is two small queries: `Has` is `SELECT EXISTS (SELECT 1 FROM webhook_events_received WHERE provider = $1 AND event_key = $2)`, and `Record` is an `INSERT ... ON CONFLICT DO NOTHING`. Write them in `internal/payments/postgres.go`.

### Answer fast

Paystack waits only a short time for our 200. If we're slow, it counts as failed and sends it again. Our handler does a few quick queries, so we're fine. But if handling a payment ever means sending an email, a receipt PDF and a notification, don't do it here. Record the payment, answer 200, and do the slow work afterwards. That's exactly what [[backend/frameworks/net-http/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]] is for.

## Seeing a webhook arrive
<!-- bite: 684061d8-4850-424d-8cd4-2314349a379e -->

The order of the checks is the lesson: exact bytes, signature, decode, skip, settle, record, answer 200.

![Receiving a Paystack webhook in Go: the handler reads the exact body bytes itself (nothing in Go reads a request body unless the handler does), checks the HMAC-SHA512 signature on those bytes, and only then decodes them. A charge.success is settled through the one Settle, then recorded, then answered 200. A bad signature is 401 before any decoding](../../../images/nh-webhook-in.svg)

## Step 6: testing webhooks on your own laptop
<!-- bite: 10c0483b-d261-44d1-a8b0-4df6a38fed78 -->

Paystack's servers can't reach `http://localhost:8080`. That's your laptop, not the internet.

During development, use a **tunnel**: a small program that gives you a public HTTPS address and forwards everything it receives to your laptop. [[devops/02-networking-and-web/03-local-https-tunnels|Local HTTPS Tunnels]] shows how. Start one pointing at port 8080, copy its address, and in Paystack's dashboard (test mode) set the webhook URL to `https://<your-tunnel-address>/webhooks/paystack`. Pay with a test card, and watch the request arrive in your logs.

You can also send yourself a correctly signed webhook, which is handy for checking the signature code without any tunnel:

```bash
BODY='{"event":"charge.success","data":{"id":1,"reference":"mp-42-...","amount":300000,"currency":"NGN","status":"success"}}'
SIG=$(printf '%s' "$BODY" | openssl dgst -sha512 -hmac "$PAYSTACK_SECRET_KEY" | sed 's/^.* //')

curl -si -X POST localhost:8080/webhooks/paystack \
  -H "Content-Type: application/json" -H "X-Paystack-Signature: $SIG" \
  --data "$BODY" | head -1
```

`openssl dgst -sha512 -hmac` makes the same HMAC our Go code makes; `sed 's/^.* //'` keeps only the hex at the end of its output. Use a real reference from step 4 instead of `mp-42-...`, and the amount of that order. Then send it again with one character of `$BODY` changed after signing: you should get the 401.

## Step 7: the backup, verifying ourselves
<!-- bite: ab8667f6-1824-45ed-97ca-b317fcdc629f -->

Webhooks are reliable, not perfect. Our server might be down for the days Paystack keeps retrying (it happens, though rarely). Or a setting in the dashboard might be wrong. So we add a second path to the truth: asking Paystack directly.

When Ada lands back on our site, her app calls `GET /v2/payments/{reference}`, and the service does:

```go
func (s *Service) Check(ctx context.Context, actor auth.Identity, reference string) (Payment, error) {
	p, err := s.store.FindByReference(ctx, reference)
	if err != nil {
		return Payment{}, err
	}
	if _, err := s.orders.Get(ctx, actor, p.OrderID); err != nil {
		return Payment{}, ErrPaymentNotFound // not Ada's: the same 404 as "no such payment"
	}
	if p.Status == StatusStarted {
		seen, err := s.provider.Verify(ctx, reference)
		if err != nil {
			return Payment{}, err
		}
		if _, err := s.Settle(ctx, reference, seen); err != nil {
			return Payment{}, err
		}
		return s.store.FindByReference(ctx, reference)
	}
	return p, nil
}
```

The browser's visit is only a *nudge* to go and ask Paystack. The answer comes from `Verify`, using our secret key, from our server, and it goes through the same `Settle` as the webhook. So whether the webhook or the verify call gets there first, the order is paid once, with the same checks.

Someone else's payment is the same `ErrPaymentNotFound` as no payment at all: [[backend/frameworks/net-http/04-who-can-do-what/029-authorization-2|Authorization 2]]' rule, so references can't be probed.

For payments still `started` after an hour, a scheduled job can run the same verify for each. That's the safety net under the safety net, and it's one of the jobs in [[backend/frameworks/net-http/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]].

## Step 8: only paid orders get cooked
<!-- bite: 121d8fb2-8f7f-4b88-8a67-143dbb3d9e4f -->

Now Mama's rule: the kitchen doesn't cook unpaid orders. In the orders service's `SetStatus`, after loading the order and before the change:

```go
var ErrNotPaid = apperr.New(apperr.RuleBroken, "order-not-paid", "This order hasn't been paid for yet.")

if to == StatusReady && order.PaidAt == nil {
	return Order{}, ErrNotPaid
}
```

The kitchen screen in [[backend/frameworks/net-http/05-what-real-products-need/048-real-time-1|Real-time Updates 1]] will show only paid orders, but the rule lives here, in the service, where no screen can skip it.

What about v1's anonymous orders, which have no customer and so can't start a checkout? They're paid at the counter, in cash, as before: a staff route `POST /v2/orders/{id}/paid-in-cash` (guarded by a new `order:mark-paid` action) sets `paid_at`. Write it in the practice; it's [[backend/frameworks/net-http/04-who-can-do-what/028-authorization-1|Authorization 1]]' policy, one more row.

**Next:** [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3: Sending Our Own Webhooks]].

## The Go in this lesson
<!-- bite: f9e008c3-466a-4e1d-9101-4cba47fd5719 -->

1. **`io.ReadAll(http.MaxBytesReader(w, r.Body, 100<<10))`**: Read the body, refusing it past a limit. Here the bytes themselves are the evidence, so they are read first and decoded only after the signature check.
2. **`json.RawMessage`**: Keeps part of a JSON document as raw bytes, to decode later into a type you choose once you know what it is — here, `data` into a charge, after the event name is known.
3. **`hmac.New(sha512.New, key)`** and **`hmac.Equal`**: An HMAC is a `hash.Hash`; write the message into it and `Sum(nil)` gives the code. `sha512.New` is passed as a **function value**, so `hmac` can make fresh hashes inside. `hmac.Equal` compares in constant time, however many leading bytes match.
4. **`hash.Hash`** and **`func() hash.Hash`**: The standard interface every hash satisfies, and the shape of a function that makes one. That's how `HMACHex` works with SHA-256 and SHA-512 alike.
5. **`SELECT EXISTS (...)`** for `Has`: Answers true/false about a row without fetching it. `Record` is the matching `INSERT ... ON CONFLICT DO NOTHING`, so recording the same event twice is harmless.

## Check your understanding
<!-- bite: f1259aad-5a2c-41c9-b0f8-17187f7d2a72 -->

Try each one before you open the answer.

1. <!-- q: open id="dcfc96b7-6c01-4ba5-b83b-f4d8563a795f" -->
   Why must the signature be checked on the exact bytes that arrived, before decoding?

   <details><summary>Answer</summary>

   The signature covers the bytes, not the meaning. Decoding then re-encoding can change spacing or key order — `{"event": "charge.success"}` and `{"event":"charge.success"}` are the same JSON with different signatures. In Go the handler reads the body itself, checks the signature on those bytes, and only then decodes the same bytes.

   </details>

2. <!-- q: open id="307e889c-fc08-4b64-840b-63413a553a28" -->
   Paystack sends the same `charge.success` three times at once. What stops the order being counted three times?

   <details><summary>Answer</summary>

   All three may pass the signature check and even find the event not yet recorded. All three call `Settle`. But `MarkSucceeded`'s `UPDATE ... WHERE status = 'started'` changes the row for only one of them; the others find it already `succeeded` and change nothing, so `paid_at` is set once. The received-events table only saves repeating the work — `Settle` being safe twice is the real protection.

   </details>

3. <!-- q: open id="1b95d55e-577d-4a3a-9671-092bf5b65956" -->
   Why does the handler run `Settle` *before* recording the event as received? What would recording first risk?

   <details><summary>Answer</summary>

   Recording first risks losing the payment for ever: crash between recording and settling, and Paystack's retry is skipped as "already seen". Working first means the worst case is settling twice, which the guarded update makes harmless. Record second, knowing the work is safe to repeat.

   </details>

4. <!-- q: mcq id="e51fc327-988e-4bfc-b59e-cfdaa6d1d53f" -->
   Why does `/webhooks/` get its own short chain, with no rate limit and no login?

   - [ ] Because webhooks are less important than API requests
   - [x] Paystack sends from a few addresses, has no login, and is authenticated by the signature instead
   - [ ] Because middleware cannot run on POST routes
   - [ ] To make the handler faster

   <details><summary>Answer</summary>

   The per-address rate limiter would refuse Paystack itself on a busy lunch hour, and `Authenticate` means nothing to a sender with no token. The HMAC signature is this route's protection, so the chain keeps only what every request deserves: request ID, logging, panic recovery.

   </details>

5. <!-- q: open id="a2becd86-8132-4191-9bc0-29177d5e068f" -->
   Ada's webhook never arrives — our server was down, or the dashboard setting is wrong. How does her order still become paid, and what stops a stranger using that same path on someone else's payment?

   <details><summary>Answer</summary>

   Her app calls `GET /v2/payments/{reference}`; for a still-`started` payment, `Check` asks Paystack itself (`Verify`, with our secret) and settles through the same `Settle`. Anyone else's reference gets the same 404 as no such payment, so references can't be probed. An hourly job re-checks stuck payments later (Background Jobs 1).

   </details>

## Before moving on
<!-- bite: ec3a232f-738c-4f51-b209-f719cc551fc1 -->

Paystack's word now lands safely: signature checked on the exact bytes, duplicates absorbed by `Settle`, a verify call behind it, and the kitchen refusing unpaid orders in the service. Money is coming in exactly once.

The same trick, turned around, is next: when an order is ready, Mama Put must tell Okada Riders — signed, timestamped, and retried until they confirm.

**Next:** [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3: Sending Our Own Webhooks]]. Our own webhook queue in Postgres, a sender that signs `timestamp.body`, and a pretend partner to receive it all.

## Related
<!-- bite: c6ef2a3b-e2d2-4bc9-9627-d0d39484bb33 -->

- [[backend/frameworks/net-http/05-what-real-products-need/036-payments-and-webhooks-1|Previous: Payments and Webhooks 1: Starting a Checkout]]
- [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-3|Next: Payments and Webhooks 3: Sending Our Own Webhooks]]
- [[devops/02-networking-and-web/03-local-https-tunnels|Local HTTPS Tunnels]] — receiving webhooks on your laptop
- [[backend/frameworks/express/05-what-real-products-need/036-payments-and-webhooks-2|The same lesson in Express]] — where the raw body needs special mounting

## About this lesson
<!-- bite: be63dd3a-013c-4fce-93b3-7b3ebc65d3a8 -->

- **Not run yet:** brought to the standard on 2026-12-11 (question line, picture, tagged quiz) without running the code again.
- **Level:** Advanced. Lesson 37, part 2 on payments and webhooks, in [[backend/frameworks/net-http/index|net/http]]. Covers receiving Paystack's webhook: the exact bytes read by the handler itself, HMAC-SHA512 checked with `hmac.Equal` before decoding, webhooks on their own short chain outside the versions, work-first-record-second duplicate handling, answering 200 fast, testing through a tunnel, the verify call as backup, and paid-before-cooked in the orders service. Written for Go 1.24 or later and pgx v5.
- **History:** split from the old lesson *Payments and Webhooks* on 2026-12-10 without re-checking; brought to the standard on 2026-12-11. Its Go list is the webhook half of the payments list now in [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3]].
