---
id: 580e22be-673c-4aa2-8142-745bebc3815b
---

# Splitting Out a Microservice 4: A Notification Platform

**This lesson carries on from [[backend/frameworks/net-http/07-more-than-one-service/062-splitting-out-a-microservice-3|Splitting Out a Microservice 3: Consumers and the Notifications Service]].**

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

Embedded with `//go:embed migrations/*.sql` and run by lesson 8's `db.Migrate`, which is exactly why it was written to know nothing about dishes. Notifications runs its migrations itself when it starts; it's the only program that uses its database.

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
3. **`WasSent`, then send, then `Record`**: lesson 18's choice. If the service crashes after sending but before recording, the event is delivered again and the receipt is sent twice. A duplicate receipt is better than none. The primary key on `(event_id, kind)` means the record itself can never be doubled. (Some email providers accept an idempotency key with each send; when yours does, pass the event ID, and the provider drops the duplicate for you.)
4. **Contact details come from the API**, fresh, at the moment of sending. Not from the event, and not from a copy kept in notifications' database.
5. **If a call to the API fails, the handler returns the error**, the consumer NAKs with a delay, and it's retried. The customer gets the receipt a little late. **That's the whole point of the split:** the API being briefly unreachable delays texts; texts being broken never delays orders.

### Asking the API: `CustomersService`

A second gRPC service beside lesson 22's `MenuService`, in `proto/mamaput/customers/v1/customers.proto`:

```proto
syntax = "proto3";

package mamaput.customers.v1;

option go_package = "mamaput/internal/gen/mamaput/customers/v1;customersv1";

// Contact details for Mama Put's own services. Personal data: callers must be allowed (lesson 26).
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

The handlers depend on `Customers`, the interface, so tests use a fake (lesson 5). A deleted customer is `ErrSkip`: they'll never come back. And every call has its deadline, from lesson 22.

`GetContact` returns personal data to another service. Right now, anything that can reach port 50051 could call it. That's not acceptable for long, and it's the first thing lesson 26 fixes, with service-to-service authentication.

### `cmd/notifications/main.go`

The same `run` shape as the API since lesson 5, building its own world:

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

	go serveHealth(ctx, getenv("HEALTH_ADDR"), pool, nc) // GET /healthz: lesson 28
	logger.Info("notifications started")
	return notifications.Consume(ctx, js, logger, h.Handle)
}
```

Its own database URL, its own logger with `service=notifications` on every line (lesson 27 will be glad), the stream through NATS, and the API only through gRPC. Two things in `main.go` stand out:

1. **`ConsoleMailer` and `ConsoleSMS`** log what they would send. Real providers come with real keys, which belong to this service alone: the API no longer holds the email or SMS secrets at all, which is one more reason for the split.
2. **`defer nc.Drain()`** on the NATS connection, the same idea as the consumer's drain: finish what's in flight, then close.

Run it beside the API and the worker:

```bash
go run ./cmd/notifications
```

Pay for an order with lesson 17's signed webhook, and within a second the notifications log shows the receipt it would have sent. Stop notifications, pay for two more orders, start it again: both receipts appear, because the stream kept them. Okay!!!!! Two services, one truth.

## Step 7: what changes in the API
<!-- bite: 8e7d0891-2957-488b-881a-ff54ad871f2f -->

1. **The worker runs the relay** (`go relay.Run(ctx)`), and creates the stream at start-up with `EnsureStream`.
2. **Receipts move out.** `TypeSendReceipt`, its handler and the sweeper's receipt check are deleted from the API. The email provider's key is removed from the API's config.
3. **Partner webhooks hear from the stream.** The worker gets a durable consumer `partner-webhooks` filtered to `orders.ready`, whose handler calls lesson 17's `Deliveries.Enqueue` with the event ID as the delivery's idempotency key. The `Notifier` interface in the orders service is gone.
4. **`Settle` and `SetStatus` don't call anything after committing.** They write to the outbox inside their transactions, and that's all. The services got simpler.
5. **The API serves `CustomersService`** on its gRPC port.

Look at item 4 again. The old code had a list of things to remember after each change ("queue the receipt, tell the kitchen, tell Okada"). Each forgotten line was a bug. Now a change records one event, and everything that cares subscribes. Adding a new reaction to "order ready" doesn't touch the orders code at all.

## Step 8: testing across services
<!-- bite: be1b4db5-3f07-4ff8-8340-4fad767bf2da -->

1. **Handlers alone**, with fakes for `Customers`, `Menu`, `Mailer` and `SMS`, and a real `SentStore` against the test database: an `order.paid` event sends one email; the same event again sends nothing; a customer who turned emails off gets none; an unknown type returns `nil`; a broken body returns `ErrSkip`; a failing `Customers` returns an error (so it'll be retried).
2. **The outbox**, with lesson 16's integration build tag and a real NATS: settle a payment, run `RunOnce`, and check one message arrived in `ORDERS` with the event's ID as `Nats-Msg-Id`. Then mark it unpublished, run `RunOnce` again, and check the stream still has **one** message.
3. **The consumer**, with a real NATS: a handler that fails the first time is called again after the delay and then acked; `ErrSkip` is never redelivered; an event on `orders.placed` never reaches it. (This lesson's code was tested exactly like that: after one failure and one retry, the consumer had nothing pending and nothing waiting for an ack.)
4. **The boundary**: step 2's test, in every run.
5. **The whole chain, once**: lesson 28's Docker Compose file starts everything; a test pays for an order through the API and waits up to 5 seconds for the console mailer's log line. Slow, so it runs in CI only (lesson 29).

For tests that need NATS, start it like Postgres in lesson 16: a container, and `t.Skip` if `NATS_URL` isn't set. NATS also runs happily inside a Go test (the server is a Go package, `github.com/nats-io/nats-server/v2/server`), which some teams prefer to a container.

## The Go in this lesson
<!-- bite: 58a46e7b-1d8d-46aa-8634-aaea067578b2 -->

1. **Several `main` packages in one module**: Each `cmd/<name>` builds its own program: `go build ./cmd/notifications`.
2. **`go list -deps -f '{{.ImportPath}}'`**: Every package a program needs, directly or not. Run from a test with `os/exec`, it turns an architecture rule into a failing test.
3. **`json.RawMessage`**: Raw JSON bytes kept as they are, to decode later once you know the type.
4. **A function that only accepts a transaction, `Add(ctx, tx pgx.Tx, ...)`**: The type makes "this must be in the same transaction" impossible to forget.
5. **`pgx.CollectRows(rows, func(pgx.CollectableRow) (T, error))`**: Scans every row with your function and returns a slice.
6. **`jetstream.WithMsgID(id)`**: A publish option; JetStream drops a second message with the same ID inside the stream's duplicate window.
7. **`cons.Consume(func(msg jetstream.Msg))`**: Calls your function for each message, fetching more in the background, until you `Stop` or `Drain`.
8. **`msg.Ack()`, `msg.NakWithDelay(d)`, `msg.Term()`**: Done, try again later, never again.
9. **`time.Second << n`**: A `time.Duration` is a number of nanoseconds, so shifting left doubles it `n` times.
10. **`switch err := handle(hctx, e); { case err == nil: ... }`**: A `switch` with a short statement and no value: each `case` is a condition, checked in order.
11. **`fmt.Errorf("%w: %v", ErrSkip, err)`**: Wraps the sentinel with `%w` (so `errors.Is` finds it) and adds the cause as text with `%v`.
12. **`//go:embed migrations/*.sql`** into an `embed.FS`: The service's migrations travel inside its binary, as in lesson 8.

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

1. **Splitting too early, or splitting the wrong thing.** Something the main flow waits on becomes a network call that can fail. Split what can be late.
2. **Sharing a database "for now".** It becomes the hidden contract that stops either side changing. Each service owns its data.
3. **Importing the other service's packages** because it's the same module. Write the boundary test on day one.
4. **Publishing after the commit**, or before it. A crash in between loses or invents an event. Write to the outbox in the same transaction.
5. **No message ID on publish.** Every relay crash becomes a duplicate.
6. **Acking before handling.** A crash mid-handler loses the event. Ack after.
7. **A plain `Nak` on failure.** The message comes straight back and hammers whatever's broken. Nak with a growing delay.
8. **Retrying what can never work.** A broken body, a deleted customer: `Term` them.
9. **Handlers that assume order.** Two copies, retries and backoff all reorder events. Look at the event, not at what came before.
10. **Personal data in events.** They're stored and read by everyone. Facts and IDs; fetch contact details when you need them.
11. **Events in the services' own types.** The contract package must import nothing from either side.

## Check your understanding
<!-- bite: 37a7c3cf-40fa-4703-98c9-656ecbb9d24d -->

1. Why is notifications a good first service to split out, and payments a bad one?
2. Everything is one Go module. What stops `internal/notifications` importing `internal/orders`, and why does it matter?
3. Follow a payment from Paystack's webhook to Ada's receipt email, naming each step and what happens if the process crashes after it.
4. The relay publishes three events and crashes before `COMMIT`. What happens next, and why does Ada still get one receipt?
5. The SMS provider is down for ten minutes. What happens to `order.ready` events, and to the API?
6. Why does the handler's timeout (20 s) have to be shorter than `AckWait` (30 s)?

<details>
<summary>Answers, after your attempt</summary>

1. Nothing waits for notifications: a receipt a minute late is fine, it has clear edges, and its outside providers fail in ways we want kept away from orders. Payments is needed in the middle of placing and paying for an order, so splitting it would turn the main flow into network calls that can fail.
2. Nothing in Go itself, since `internal/` only protects against other modules. The boundary test does: `go list -deps` lists every package `cmd/notifications` needs, and any `mamaput/` package outside the allowed list fails the build. Without it, one import would tie the two services' code together and they could no longer change separately.
3. The webhook reaches `Settle`; `MarkSucceeded` updates the payment and the order and adds `order.paid` to the outbox in one transaction (a crash before `COMMIT` changes nothing, and Paystack retries). The relay publishes it to `ORDERS` and marks it published (a crash before its `COMMIT` means it's published again, and JetStream drops the copy). The `notifications` consumer receives it; the handler fetches Ada's contact over gRPC, sends the email and records it (a crash before `Ack` means it's delivered again: `WasSent` catches it if `Record` ran, otherwise Ada gets a second receipt), and then it's acked.
4. The rows are still unpublished, so the relay publishes them again on its next run. They have the same `Nats-Msg-Id`, inside the 10-minute duplicate window, so JetStream drops the copies, and the stream holds each event once. If the window had passed, notifications' `WasSent` check would catch the duplicate.
5. `readyText` returns the SMS error, the consumer NAKs each event with a growing delay (1, 2, 4 ... seconds), and they're retried until the provider is back, then sent and acked. The API doesn't notice: it wrote the events to its outbox and carried on.
6. If the handler were still working when `AckWait` ran out, JetStream would give the same message to another copy, and two copies would send the same text at once. Giving up first means the message is NAKed cleanly before the server hands it to anyone else.

</details>

## Practice
<!-- bite: d15ee9ed-a5a4-4709-ac48-40ea32053ecf -->

1. Write `sent.go` (`WasSent`, `Record` with `ON CONFLICT DO NOTHING`), `preferences.go` (default: emails yes, texts yes), and the handler tests from step 8.
2. Add the outbox writes for `order.ready` and `order.collected` in the orders store's status change, inside its transaction, and a test that a failed status change leaves no event behind.
3. Build the `partner-webhooks` consumer in the worker, and delete the `Notifier` interface from the orders service.
4. Feed the kitchen from the stream: an **ordered consumer** (`js.OrderedConsumer`, which needs no durable name and is perfect for a live screen) on `orders.paid` in each API server, passing events to lesson 20's hub. Keep the snapshot.
5. Write `ConsoleSMS` and `readyText`, and check an `order.ready` for a customer with no phone number is acked without sending.
6. Use `nats stream info ORDERS` and `nats consumer info ORDERS notifications` while you stop and start notifications, and watch the "unprocessed" count go up and come back down.

**Done when** a paid order produces exactly one receipt log line in notifications; stopping notifications and paying for two orders delivers both receipts when it starts again; relaying the same outbox rows twice leaves one message per event in the stream; a handler that fails once is retried after a delay; the boundary test fails if you import `orders` into notifications; and `make test` and `make test-integration` pass.

## Before moving on
<!-- bite: 8b597744-c60e-4c92-8eba-39da55fff06e -->

Mama Put is two services now. The API owns orders and payments and says what happened; the notifications service listens and tells customers. They share a contract package and a gRPC definition, and nothing else: not code (a test proves it), not a database (a Postgres user proves it). The outbox means an event can't be lost or invented, the message ID means a crash doesn't double it, and the consumer means a broken SMS provider makes texts late and nothing else.

But look at `Customers.Contact`: notifications calls the API, and the API might be slow, or down, or deploying. A 500 ms timeout helps, but what if every call times out for a minute? What about retries, and which calls are safe to retry? And right now anything on the network can ask port 50051 for a customer's phone number. Calling other services safely is a skill of its own. That's the next lesson.

## Related
<!-- bite: 0a2071b7-913a-46e4-85db-bf173a4cde2b -->

- [[backend/frameworks/net-http/07-more-than-one-service/066-calling-services-safely-1|Next: Calling Other Services Safely]]
- [[backend/frameworks/express/07-more-than-one-service/060-splitting-out-a-microservice-1|The same lesson in Express]] — npm workspaces, and Redis Streams with consumer groups instead of JetStream
- [[backend/frameworks/net-http/05-what-real-products-need/035-payments-and-webhooks-1|Payments and Webhooks]] — the transaction the outbox joins
- [[backend/frameworks/net-http/05-what-real-products-need/038-background-jobs-1|Background Jobs and Queues]] — the gap the outbox closes, and "safe to run twice"
- [[backend/frameworks/net-http/06-other-ways-to-talk/053-grpc-1|gRPC]] — the contract notifications calls the API through

## About this lesson
<!-- bite: a8cd607e-8d41-4481-8147-ab4eddc1d2b9 -->

**Level:** Advanced. Lesson 25 of the [[backend/frameworks/net-http/index|net/http]] subject. Written for Go 1.24 or later, nats.go with its `jetstream` package, and NATS Server 2.10 or later with JetStream on. Covers when to split a service and good first candidates, several programs in one module and an import-boundary test with `go list -deps`, a private database per service, events as a versioned contract with an envelope and `json.RawMessage`, thin and fat events, the outbox in the same `pgx.Tx` as the change, a relay with `FOR UPDATE SKIP LOCKED` and JetStream message IDs for deduplication, streams with file storage, an age limit and a duplicate window, durable consumers with explicit acks, ack wait, delayed NAKs and terminated messages, draining on shutdown, idempotent handlers, a gRPC service for contact details, and testing handlers, the relay, the consumer and the boundary.

Split from the old lesson *Splitting Out a Microservice* on 2026-12-10 into 4 parts, without re-checking the content; this is part 4. Earlier parts: [[backend/frameworks/net-http/07-more-than-one-service/060-splitting-out-a-microservice-1|Splitting Out a Microservice 1: Where to Cut]], [[backend/frameworks/net-http/07-more-than-one-service/061-splitting-out-a-microservice-2|Splitting Out a Microservice 2: The Outbox and the Relay]], [[backend/frameworks/net-http/07-more-than-one-service/062-splitting-out-a-microservice-3|Splitting Out a Microservice 3: Consumers and the Notifications Service]].
