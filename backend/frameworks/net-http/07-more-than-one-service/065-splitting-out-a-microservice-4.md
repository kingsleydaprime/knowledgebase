---
id: 580e22be-673c-4aa2-8142-745bebc3815b
---

# Splitting Out a Microservice 4: A Notification Platform

**The notifications service is the second program Mama Put runs: it listens to what happened (`order.paid`, `order.ready`), decides who should be told, asks the API for what only the API knows, sends through providers whose keys live nowhere else, and records every send.**

## Before you start
<!-- bite: 45fe5de2-8a0a-4e69-ae60-c71b6bcf54c2 -->

You should have:

1. [[backend/frameworks/net-http/07-more-than-one-service/064-splitting-out-a-microservice-3|Splitting Out a Microservice 3]]' `Consume` and stream, with `orders.paid` and `orders.ready` arriving.
2. [[backend/frameworks/net-http/06-other-ways-to-talk/055-grpc-1|gRPC 1]]' contracts and [[backend/frameworks/net-http/06-other-ways-to-talk/056-grpc-2|gRPC 2]]' deadlines and status codes — the new `CustomersService` is both.
3. [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]]' migration runner — notifications embeds and runs its own.

After this lesson you will be able to:

1. Build the notifications service: handlers that ignore what isn't theirs, terminate what can never work, and record what they sent.
2. Serve `GetContact` from the API over gRPC, and call it with a deadline from notifications.
3. Say what changed in the API, and test the whole chain across both services.

## What the notifications service is
<!-- bite: 0f6de0e6-6f19-4e20-9098-41898d991470 -->

Order 42 is paid, the event is in the stream, and a durable consumer is reading. Now the words have to happen: fetch Ada's email from the API, send her receipt exactly once (crashes permitting), and record that you did. What does the service that does this contain, and what must it never contain? The notifications service owns its database and its templates; it does not own customers or orders. The API's worker stopped sending receipts the moment this service started — that is the split from part 1, finished.

This is part 4 of 4, and the steps keep the old lesson's numbering (6, 7, 8), so cross-references in earlier code still line up.

## Step 6: the notifications service
<!-- bite: 6c24de18-30a5-4cb6-b60a-7381014049e1 -->

```text
internal/notifications/
├── consumer.go            ← Consume (above)
├── handlers.go            ← one function per event type
├── sent.go                ← sent_notifications: WasSent, Record
├── preferences.go         ← who wants texts, who wants emails
├── customers.go           ← the gRPC client for the API's CustomersService
├── providers.go           ← Mailer and SMS interfaces, and console versions for development
├── boundary_test.go       ← step 2
└── migrations/
    ├── 001_sent_notifications.sql
    └── 002_preferences.sql
```

`internal/notifications/migrations/001_sent_notifications.sql`:

```sql
CREATE TABLE sent_notifications (
  event_id     uuid        NOT NULL,
  kind         text        NOT NULL,     -- 'receipt-email', 'ready-sms', ...
  customer_id  bigint      NOT NULL,
  sent_at      timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (event_id, kind)
);
```

Embedded with `//go:embed migrations/*.sql` and run by [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]]' `db.Migrate`, which is exactly why it was written to know nothing about dishes. Notifications runs its migrations itself when it starts; it's the only program that uses its database.

### The handlers

`internal/notifications/handlers.go`:

```go
type Handlers struct {
	Customers   Customers
	Menu        Menu
	Sent        *SentStore
	Preferences *Preferences
	Mailer      Mailer
	SMS         SMS
}

func (h *Handlers) Handle(ctx context.Context, e events.Envelope) error {
	switch {
	case e.Type == events.OrderPaid && e.Version == 1:
		var data events.OrderPaidV1
		if err := json.Unmarshal(e.Data, &data); err != nil {
			return fmt.Errorf("%w: %v", ErrSkip, err)
		}
		return h.receipt(ctx, e.ID, data)
	case e.Type == events.OrderReady && e.Version == 1:
		var data events.OrderReadyV1
		if err := json.Unmarshal(e.Data, &data); err != nil {
			return fmt.Errorf("%w: %v", ErrSkip, err)
		}
		return h.readyText(ctx, e.ID, data)
	}
	return nil // a type or version we don't know: not for us, and that's fine
}

func (h *Handlers) receipt(ctx context.Context, eventID string, d events.OrderPaidV1) error {
	if d.CustomerID == nil {
		return nil // an anonymous v1 order: nobody to tell
	}
	if sent, err := h.Sent.WasSent(ctx, eventID, "receipt-email"); err != nil || sent {
		return err
	}
	contact, err := h.Customers.Contact(ctx, *d.CustomerID)
	if err != nil {
		return err // the API is unreachable: retry later
	}
	if contact.Email == "" || !h.Preferences.WantsEmail(ctx, *d.CustomerID) {
		return nil
	}
	dish, err := h.Menu.Dish(ctx, d.DishID)
	if err != nil {
		return err
	}
	err = h.Mailer.Send(ctx, Email{
		To:      contact.Email,
		Subject: fmt.Sprintf("Mama Put receipt for order %d", d.OrderID),
		Text: fmt.Sprintf("Thank you, %s! %d × %s, %s.",
			contact.FirstName, d.Quantity, dish.Name, naira(d.TotalKobo)),
	})
	if err != nil {
		return err
	}
	return h.Sent.Record(ctx, eventID, "receipt-email", *d.CustomerID)
}
```

(`readyText` is the same shape, for `ready-sms`, with the phone number and `h.SMS.Send`.)

1. **Unknown types and versions are ignored**, returning `nil`, so they're acked. The API will publish events notifications doesn't care about, and new versions before notifications has learned them. Ignoring them is what lets the API add events and versions without breaking anyone.
2. **A body that can't be decoded is `ErrSkip`**, wrapped with `%w` so `errors.Is` still finds it in the consumer. Retrying it twenty times won't make the JSON valid.
3. **`WasSent`, then send, then `Record`**: [[backend/frameworks/net-http/05-what-real-products-need/040-background-jobs-1|Background Jobs and Queues 1]]' choice. If the service crashes after sending but before recording, the event is delivered again and the receipt is sent twice. A duplicate receipt is better than none. The primary key on `(event_id, kind)` means the record itself can never be doubled. (Some email providers accept an idempotency key with each send; when yours does, pass the event ID, and the provider drops the duplicate for you.)
4. **Contact details come from the API**, fresh, at the moment of sending. Not from the event, and not from a copy kept in notifications' database.
5. **If a call to the API fails, the handler returns the error**, the consumer NAKs with a delay, and it's retried. The customer gets the receipt a little late. **That's the whole point of the split:** the API being briefly unreachable delays texts; texts being broken never delays orders.

## Seeing a send
<!-- bite: bedf62d4-28d6-4811-b613-3c472332e04b -->

![WasSent, then send, then Record: if the service crashes after sending but before recording, the event is delivered again and the receipt goes twice (a duplicate receipt beats none, and the primary key on (event_id, kind) stops the record being doubled); contact details are fetched fresh from the API at send time, never kept](../../../images/nh-receipt-flow.svg)

### Asking the API: `CustomersService`

A second gRPC service beside [[backend/frameworks/net-http/06-other-ways-to-talk/055-grpc-1|gRPC 1]]' `MenuService`, in `proto/mamaput/customers/v1/customers.proto`:

```proto
syntax = "proto3";

package mamaput.customers.v1;

option go_package = "mamaput/internal/gen/mamaput/customers/v1;customersv1";

// Contact details for Mama Put's own services. Personal data: callers must be allowed (Calling Other Services Safely 3).
service CustomersService {
  // How to reach one customer. NOT_FOUND if there's no such customer.
  rpc GetContact(GetContactRequest) returns (GetContactResponse);
}

message GetContactRequest {
  int64 customer_id = 1;
}

message GetContactResponse {
  string first_name = 1;
  string email = 2;
  optional string phone = 3;
}
```

It returns the **first name**, not the full name, and nothing else: exactly what a message needs. The phone number is a new column, `migrations/016_users_phone.sql` (`ALTER TABLE users ADD COLUMN phone text`), which customers fill in through the app. `optional` because many won't.

The API serves it in `internal/grpcapi/customers.go`, a thin call to `auth.Service`'s user lookup, like `MenuServer`. On the notifications side, `customers.go` wraps the generated client in the small interface the handlers use:

```go
type Contact struct {
	FirstName, Email, Phone string
}

type Customers interface {
	Contact(ctx context.Context, customerID int64) (Contact, error)
}

type GRPCCustomers struct{ Client customersv1.CustomersServiceClient }

func (g GRPCCustomers) Contact(ctx context.Context, id int64) (Contact, error) {
	ctx, cancel := context.WithTimeout(ctx, 500*time.Millisecond)
	defer cancel()
	res, err := g.Client.GetContact(ctx, &customersv1.GetContactRequest{CustomerId: id})
	if status.Code(err) == codes.NotFound {
		return Contact{}, fmt.Errorf("%w: customer %d is gone", ErrSkip, id)
	}
	if err != nil {
		return Contact{}, err
	}
	return Contact{FirstName: res.GetFirstName(), Email: res.GetEmail(), Phone: res.GetPhone()}, nil
}
```

The handlers depend on `Customers`, the interface, so tests use a fake ([[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]]). A deleted customer is `ErrSkip`: they'll never come back. And every call has its deadline, from [[backend/frameworks/net-http/06-other-ways-to-talk/056-grpc-2|gRPC 2]].

`GetContact` returns personal data to another service. Right now, anything that can reach port 50051 could call it. That's not acceptable for long, and it's the first thing [[backend/frameworks/net-http/07-more-than-one-service/070-calling-services-safely-3|Calling Other Services Safely 3]] fixes, with service-to-service authentication.

### `cmd/notifications/main.go`

The same `run` shape as the API since [[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]], building its own world:

```go
func run(ctx context.Context, getenv func(string) string, stdout io.Writer) error {
	logger := slog.New(slog.NewJSONHandler(stdout, nil)).With("service", "notifications")

	pool, err := pgxpool.New(ctx, getenv("NOTIFICATIONS_DATABASE_URL"))
	if err != nil {
		return err
	}
	defer pool.Close()
	if err := db.Migrate(ctx, pool, notifications.Migrations); err != nil {
		return err
	}

	nc, err := nats.Connect(getenv("NATS_URL"), nats.Name("notifications"))
	if err != nil {
		return err
	}
	defer nc.Drain()
	js, err := jetstream.New(nc)
	if err != nil {
		return err
	}

	conn, err := grpc.NewClient(getenv("API_GRPC_ADDR"), grpc.WithTransportCredentials(insecure.NewCredentials()))
	if err != nil {
		return err
	}
	defer conn.Close()

	h := &notifications.Handlers{
		Customers:   notifications.GRPCCustomers{Client: customersv1.NewCustomersServiceClient(conn)},
		Menu:        notifications.GRPCMenu{Client: menuv1.NewMenuServiceClient(conn)},
		Sent:        notifications.NewSentStore(pool),
		Preferences: notifications.NewPreferences(pool),
		Mailer:      notifications.ConsoleMailer{Log: logger},
		SMS:         notifications.ConsoleSMS{Log: logger},
	}

	go serveHealth(ctx, getenv("HEALTH_ADDR"), pool, nc) // GET /healthz: Production Config and Docker 3
	logger.Info("notifications started")
	return notifications.Consume(ctx, js, logger, h.Handle)
}
```

Its own database URL, its own logger with `service=notifications` on every line ([[backend/frameworks/net-http/08-production/076-observability-1|Observability 1]] will be glad), the stream through NATS, and the API only through gRPC. Two things in `main.go` stand out:

1. **`ConsoleMailer` and `ConsoleSMS`** log what they would send. Real providers come with real keys, which belong to this service alone: the API no longer holds the email or SMS secrets at all, which is one more reason for the split.
2. **`defer nc.Drain()`** on the NATS connection, the same idea as the consumer's drain: finish what's in flight, then close.

Run it beside the API and the worker:

```bash
go run ./cmd/notifications
```

Pay for an order with [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-2|Payments and Webhooks 2]]' signed webhook, and within a second the notifications log shows the receipt it would have sent. Stop notifications, pay for two more orders, start it again: both receipts appear, because the stream kept them. Okay!!!!! Two services, one truth.

## Seeing the three outcomes
<!-- bite: c52e1b6c-989d-42ca-8820-fb945da2526e -->

![The three answers of a notifications handler: an unknown type or version is nil (acked, ignored); a body that cannot be decoded, or a customer who is gone, is ErrSkip (Term: never again); anything else, like the API being unreachable, is an error the consumer NAKs with a delay and retries](../../../images/nh-handler-outcomes.svg)

## Step 7: what changes in the API
<!-- bite: 8e7d0891-2957-488b-881a-ff54ad871f2f -->

1. **The worker runs the relay** (`go relay.Run(ctx)`), and creates the stream at start-up with `EnsureStream`.
2. **Receipts move out.** `TypeSendReceipt`, its handler and the sweeper's receipt check are deleted from the API. The email provider's key is removed from the API's config.
3. **Partner webhooks hear from the stream.** The worker gets a durable consumer `partner-webhooks` filtered to `orders.ready`, whose handler calls [[backend/frameworks/net-http/05-what-real-products-need/039-payments-and-webhooks-3|Payments and Webhooks 3]]' `Deliveries.Enqueue` with the event ID as the delivery's idempotency key. The `Notifier` interface in the orders service is gone.
4. **`Settle` and `SetStatus` don't call anything after committing.** They write to the outbox inside their transactions, and that's all. The services got simpler.
5. **The API serves `CustomersService`** on its gRPC port.

Look at item 4 again. The old code had a list of things to remember after each change ("queue the receipt, tell the kitchen, tell Okada"). Each forgotten line was a bug. Now a change records one event, and everything that cares subscribes. Adding a new reaction to "order ready" doesn't touch the orders code at all.

## Step 8: testing across services
<!-- bite: be1b4db5-3f07-4ff8-8340-4fad767bf2da -->

1. **Handlers alone**, with fakes for `Customers`, `Menu`, `Mailer` and `SMS`, and a real `SentStore` against the test database: an `order.paid` event sends one email; the same event again sends nothing; a customer who turned emails off gets none; an unknown type returns `nil`; a broken body returns `ErrSkip`; a failing `Customers` returns an error (so it'll be retried).
2. **The outbox**, with [[backend/frameworks/net-http/04-who-can-do-what/036-testing-2|Testing 2]]' integration build tag and a real NATS: settle a payment, run `RunOnce`, and check one message arrived in `ORDERS` with the event's ID as `Nats-Msg-Id`. Then mark it unpublished, run `RunOnce` again, and check the stream still has **one** message.
3. **The consumer**, with a real NATS: a handler that fails the first time is called again after the delay and then acked; `ErrSkip` is never redelivered; an event on `orders.placed` never reaches it. (This lesson's code was tested exactly like that: after one failure and one retry, the consumer had nothing pending and nothing waiting for an ack.)
4. **The boundary**: step 2's test, in every run.
5. **The whole chain, once**: [[backend/frameworks/net-http/08-production/088-production-config-and-docker-3|Production Config and Docker 3]]' Docker Compose file starts everything; a test pays for an order through the API and waits up to 5 seconds for the console mailer's log line. Slow, so it runs in CI only ([[backend/frameworks/net-http/08-production/093-ci-and-deployment-1|CI and Deployment 1]]).

For tests that need NATS, start it like Postgres in [[backend/frameworks/net-http/04-who-can-do-what/036-testing-2|Testing 2]]: a container, and `t.Skip` if `NATS_URL` isn't set. NATS also runs happily inside a Go test (the server is a Go package, `github.com/nats-io/nats-server/v2/server`), which some teams prefer to a container.

## The Go in this lesson
<!-- bite: 58a46e7b-1d8d-46aa-8634-aaea067578b2 -->

1. **`fmt.Errorf("%w: %v", ErrSkip, err)`**: wraps the sentinel with `%w` (so `errors.Is` finds it in the consumer) and adds the cause as text with `%v`.
2. **`errors.Is(err, ErrSkip)`**: the consumer's question — handled (ack), hopeless (terminate), or try again (NAK with delay).
3. **`//go:embed migrations/*.sql` into an `embed.FS`**: the service's migrations travel inside its binary, exactly like the API's, which is why `db.Migrate` knows nothing about dishes.
4. **A generated client behind a small interface**: `GRPCCustomers` wraps `customersv1.CustomersServiceClient`; handlers depend on the `Customers` interface, so tests fake it.

## Your project so far
<!-- bite: d86f2a04-5a20-4032-91a1-34aedeb016ab -->

```text
mama-put/
├── go.mod                         ← github.com/nats-io/nats.go
├── proto/mamaput/
│   ├── menu/v1/menu.proto
│   └── customers/v1/customers.proto      ← NEW: CustomersService.GetContact
├── migrations/
│   ├── 015_outbox.sql             ← NEW: the outbox table and its unpublished index
│   └── 016_users_phone.sql        ← NEW: users.phone
├── cmd/
│   ├── api/main.go                ← serves CustomersService too
│   ├── worker/main.go             ← EnsureStream, the relay, the partner-webhooks consumer; no receipts
│   └── notifications/main.go      ← NEW: its own database, NATS, gRPC clients, health, Consume
└── internal/
    ├── contracts/events/events.go ← NEW: Envelope, event names, Subject, OrderPaidV1, OrderReadyV1
    ├── outbox/outbox.go           ← NEW: Add (needs a pgx.Tx), Relay (SKIP LOCKED, WithMsgID), EnsureStream
    ├── payments/postgres.go       ← MarkSucceeded writes order.paid to the outbox
    ├── orders/postgres.go         ← status changes and placing write their events to the outbox
    ├── grpcapi/customers.go       ← NEW: CustomersServer
    ├── jobs/                      ← receipt job and its sweeper check removed
    └── notifications/             ← NEW: the notifications service
        ├── consumer.go            ← Consume: durable consumer, Ack / NakWithDelay / Term, Drain
        ├── handlers.go            ← receipt and ready text; unknown events ignored
        ├── sent.go · preferences.go · customers.go · providers.go
        ├── boundary_test.go       ← imports nothing of the API's
        └── migrations/            ← 001_sent_notifications.sql, 002_preferences.sql
```

## Common mistakes
<!-- bite: a561f939-108e-4b01-b57e-6e8138b429f2 -->

1. **Recording before sending.** `WasSent`, send, then `Record` — in that order. Record first and a crash after it loses the receipt for good; send first and a crash means a possible duplicate, which beats none.
2. **Contact details from the event, or from a copy you keep.** Events carry facts; addresses live in the API. Fetch them fresh over gRPC at the moment of sending.
3. **Treating unknown events as errors.** A new event type or version is not a failure — ignore it (return `nil`) so the API can publish new things without breaking you.
4. **Keeping provider keys in the API.** The email and SMS secrets belong to this service alone; the split is worth nothing if both keep them.
5. **A handler that can't say "skip".** A deleted customer will never come back: `ErrSkip`, terminate, move on.

## Check your understanding
<!-- bite: 37a7c3cf-40fa-4703-98c9-656ecbb9d24d -->

Try each one before you open the answer.

1. <!-- q: open id="086559a3-18f7-4457-8ea6-c33f0a96c5d5" -->
   Follow a payment from Paystack's webhook to Ada's receipt email, naming each step and what happens if the process crashes after it.

   <details><summary>Answer</summary>

   The webhook reaches `Settle`; `MarkSucceeded` updates the payment and the order and adds `order.paid` to the outbox in one transaction (a crash before `COMMIT` changes nothing, and Paystack retries). The relay publishes it to `ORDERS` and marks it published (a crash before its `COMMIT` means it's published again, and JetStream drops the copy). The `notifications` consumer receives it; the handler fetches Ada's contact over gRPC, sends the email and records it (a crash before `Ack` means it's delivered again: `WasSent` catches it if `Record` ran, otherwise Ada gets a second receipt), and then it's acked.

   </details>

2. <!-- q: mcq id="3a51387b-6330-400e-9270-fae95e374f86" -->
   An event of a type this service has never seen arrives. What should the handler do?

   - [ ] Return an error, so the consumer retries it later
   - [ ] Return `ErrSkip`, so it is terminated
   - [x] Return `nil`: ack it and ignore it
   - [ ] Panic, so the missing case gets noticed

   <details><summary>Answer</summary>

   Return `nil`. The API will publish events notifications doesn't care about, and new versions before notifications has learned them; ignoring both is what lets the API add events and versions without breaking anyone. (A *broken* body is different: that one is `ErrSkip`, because retrying won't fix the JSON.)

   </details>

3. <!-- q: open id="2de3a2b3-c2f0-477e-aa67-a3056fd64ba4" -->
   The service sends Ada's receipt, then crashes before `Record`. The event is redelivered. Walk through what happens, and why the code is deliberately ordered `WasSent`, send, `Record`.

   <details><summary>Answer</summary>

   `WasSent` says no (nothing was recorded), the contact is fetched again, and the receipt is sent a second time. That duplicate is the accepted cost: the other order — record, then send — would lose the receipt entirely on the same crash. A duplicate receipt beats none, and where the provider accepts an idempotency key, passing the event ID lets the provider drop the repeat.

   </details>

4. <!-- q: mcq id="d441365e-3924-43ba-b0b6-5e92a6352cf9" -->
   `GetContact` answers `NOT_FOUND`: the customer has been deleted. What should the handler do with the event?

   - [ ] Return the error, so the consumer retries it with a delay
   - [x] Return `ErrSkip` (wrapped): terminate it, never redeliver
   - [ ] Send to a guessed email address
   - [ ] Ack it and also record it as sent

   <details><summary>Answer</summary>

   `ErrSkip`. A deleted customer will never come back, so retrying twenty times with growing delays only wastes the stream's time. `GRPCCustomers.Contact` turns `NOT_FOUND` into `ErrSkip` for exactly this reason — while an unreachable API returns a plain error, which *is* worth retrying.

   </details>

5. <!-- q: open id="065a11c7-64fa-4b41-9421-cb968207e9cc" -->
   Why does the handler fetch Ada's email over gRPC at send time, instead of reading it from the event or keeping a copy in notifications' database?

   <details><summary>Answer</summary>

   Three reasons, one per option: the event should carry facts, not personal data that is stored and replayed to every consumer; a kept copy goes stale (Ada changes her email, and the receipt goes to the old address) and makes notifications a second owner of data that belongs to the API; and fetching fresh means the address is right *now*, which is the only moment that matters. The call has a 500 ms deadline, and if it fails the event waits and retries — texts being late is fine, texts being wrong is not.

   </details>

## Practice
<!-- bite: d15ee9ed-a5a4-4709-ac48-40ea32053ecf -->

1. Write `sent.go` (`WasSent`, `Record` with `ON CONFLICT DO NOTHING`), `preferences.go` (default: emails yes, texts yes), and the handler tests from step 8.
2. Add the outbox writes for `order.ready` and `order.collected` in the orders store's status change, inside its transaction, and a test that a failed status change leaves no event behind.
3. Build the `partner-webhooks` consumer in the worker, and delete the `Notifier` interface from the orders service.
4. Feed the kitchen from the stream: an **ordered consumer** (`js.OrderedConsumer`, which needs no durable name and is perfect for a live screen) on `orders.paid` in each API server, passing events to [[backend/frameworks/net-http/05-what-real-products-need/049-real-time-1|Real-time Updates 1]]' hub. Keep the snapshot.
5. Write `ConsoleSMS` and `readyText`, and check an `order.ready` for a customer with no phone number is acked without sending.
6. Use `nats stream info ORDERS` and `nats consumer info ORDERS notifications` while you stop and start notifications, and watch the "unprocessed" count go up and come back down.

**Done when** a paid order produces exactly one receipt log line in notifications; stopping notifications and paying for two orders delivers both receipts when it starts again; relaying the same outbox rows twice leaves one message per event in the stream; a handler that fails once is retried after a delay; the boundary test fails if you import `orders` into notifications; and `make test` and `make test-integration` pass.

## Before moving on
<!-- bite: 8b597744-c60e-4c92-8eba-39da55fff06e -->

Mama Put is two services now. The API owns orders and payments and says what happened; the notifications service listens and tells customers. They share a contract package and a gRPC definition, and nothing else: not code (a test proves it), not a database (a Postgres user proves it). The outbox means an event can't be lost or invented, the message ID means a crash doesn't double it, and the consumer means a broken SMS provider makes texts late and nothing else.

But look at `Customers.Contact`: notifications calls the API, and the API might be slow, or down, or deploying. A 500 ms timeout helps, but what if every call times out for a minute? What about retries, and which calls are safe to retry? And right now anything on the network can ask port 50051 for a customer's phone number. Calling other services safely is a skill of its own. That is [[backend/frameworks/net-http/07-more-than-one-service/068-calling-services-safely-1|Calling Other Services Safely 1]] two lessons from now — first [[backend/frameworks/net-http/07-more-than-one-service/066-message-brokers-1|Message Brokers 1]] asks whether JetStream is even the right broker, and what RabbitMQ and Kafka would give (and cost) instead.

**Next:** [[backend/frameworks/net-http/07-more-than-one-service/066-message-brokers-1|Message Brokers 1: RabbitMQ, Retries and Dead Letters]].

## Related
<!-- bite: 0a2071b7-913a-46e4-85db-bf173a4cde2b -->

- [[backend/frameworks/net-http/07-more-than-one-service/066-message-brokers-1|Next: Message Brokers 1: RabbitMQ, Retries and Dead Letters]]
- [[backend/frameworks/net-http/07-more-than-one-service/064-splitting-out-a-microservice-3|Previous: Splitting Out a Microservice 3: Consumers and the Notifications Service]]
- [[backend/frameworks/net-http/05-what-real-products-need/037-payments-and-webhooks-1|Payments and Webhooks 1]] — the transaction the outbox joins
- [[backend/frameworks/net-http/05-what-real-products-need/040-background-jobs-1|Background Jobs and Queues 1]] — the gap the outbox closes, and "safe to run twice"
- [[backend/frameworks/net-http/06-other-ways-to-talk/055-grpc-1|gRPC 1]] — the contract notifications calls the API through
- [[backend/frameworks/express/07-more-than-one-service/064-splitting-out-a-microservice-4|The notification platform in Express]] — templates, channels and quiet hours, built on this service

## About this lesson
<!-- bite: a8cd607e-8d41-4481-8147-ab4eddc1d2b9 -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, pictures, tagged quiz) without running the code again. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 65, part 4 of 4 on splitting out a microservice, in [[backend/frameworks/net-http/index|net/http]]. Written for Go 1.24 or later, nats.go with its `jetstream` package, and NATS Server 2.10 or later with JetStream on. Covers the notifications service itself — idempotent handlers (`WasSent`, send, `Record`), ignoring unknown events, `ErrSkip` for the hopeless, a gRPC `CustomersService` for contact details, its own `main` with embedded migrations, what changed in the API, and testing across services.
- **History:** steps 6–8 of the old lesson *Splitting Out a Microservice*, split on 2026-12-10 into 4 parts without re-checking the content (the title came from the shared lesson list; the content builds the service); brought to the standard on 2026-12-12, its Go list, mistakes and quiz trimmed to this part. Earlier parts: [[backend/frameworks/net-http/07-more-than-one-service/062-splitting-out-a-microservice-1|Splitting Out a Microservice 1: Where to Cut]], [[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-2|Splitting Out a Microservice 2: The Outbox and the Relay]], [[backend/frameworks/net-http/07-more-than-one-service/064-splitting-out-a-microservice-3|Splitting Out a Microservice 3: Consumers and the Notifications Service]].
