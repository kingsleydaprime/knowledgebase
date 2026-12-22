---
id: 4a54555a-a9ba-48f8-bc46-648fcbd46fbb
---

# Splitting Out a Microservice 2: The Outbox and the Relay

**The outbox is a table in the service's own database where it writes the events it wants to publish, in the same transaction as the change itself.**

## Before you start
<!-- bite: f4421805-6dc3-41bf-b476-b8cafbb8a7b1 -->

You should have:

1. [[backend/frameworks/net-http/07-more-than-one-service/062-splitting-out-a-microservice-1|Splitting Out a Microservice 1]], with `cmd/notifications` laid out, the boundary test passing, and NATS with JetStream running.
2. [[backend/frameworks/net-http/05-what-real-products-need/037-payments-and-webhooks-1|Payments and Webhooks 1]]' `Settle` and `MarkSucceeded`, and [[backend/frameworks/net-http/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]]' transactions — the outbox joins both.
3. [[backend/frameworks/net-http/03-designing-the-api-properly/022-versioning-1|Versioning 1]]' rule for changing a contract without breaking its callers — events are a contract too.

After this lesson you will be able to:

1. Design events as a versioned contract: an envelope, `json.RawMessage` data, and the facts of what happened — no personal data.
2. Write an event to the outbox in the same `pgx.Tx` as the change it describes, so the two commit together or not at all.
3. Relay outbox rows to JetStream with `FOR UPDATE SKIP LOCKED` and a message ID, so a crash re-publishes duplicates that the stream drops.

## What an outbox is
<!-- bite: 1c691c3c-534d-421b-8bfc-1441b77ad2f6 -->

Ada pays. Somewhere in the API, the payment is marked succeeded — and then, a moment later, the receipt is queued, the kitchen is told, Okada Riders is told. What if the program crashes in between? The order is paid, but nobody ever hears about it. How do "the order is paid" and "tell everyone it's paid" end up committed together, or not at all? **A separate loop — the relay — then publishes them and marks them sent.** Publishing straight to NATS after committing (or before) leaves a crash-shaped hole between the two; the outbox closes it, because Postgres can commit "the order is paid" and "there is an `order.paid` event to send" together, or not at all.

This is part 2 of 4. Part 1 cut the service out. Here: the events themselves, the outbox, and the relay. [[backend/frameworks/net-http/07-more-than-one-service/064-splitting-out-a-microservice-3|Splitting Out a Microservice 3]] consumes them.

## Step 3: designing events
<!-- bite: fe763279-f425-4b14-a473-64ffca6b422b -->

An event says what happened, in the past tense, from the point of view of the service that owns the thing:

1. `order.placed`: a customer placed an order.
2. `order.paid`: an order's payment succeeded.
3. `order.ready`: the kitchen marked it ready.
4. `order.collected`: it was picked up.

Every event has the same **envelope**. `internal/contracts/events/events.go`:

```go
// Package events is the contract between Mama Put's services: every event's name and shape.
// It imports nothing from either service, and both import it.
package events

import (
	"encoding/json"
	"time"
)

// Envelope wraps every event.
type Envelope struct {
	ID         string          `json:"id"`         // unique per event; consumers use it to skip duplicates
	Type       string          `json:"type"`       // "order.paid"
	Version    int             `json:"version"`    // the version of THIS type's data shape
	OccurredAt time.Time       `json:"occurredAt"` // when it happened, not when it was sent
	Source     string          `json:"source"`     // "api"
	Data       json.RawMessage `json:"data"`
}

const (
	OrderPlaced    = "order.placed"
	OrderPaid      = "order.paid"
	OrderReady     = "order.ready"
	OrderCollected = "order.collected"
)

// Subject is where an event type is published in NATS: "order.paid" goes to "orders.paid".
func Subject(eventType string) string {
	return "orders." + eventType[len("order."):]
}

// OrderPaidV1 is the data of order.paid, version 1.
type OrderPaidV1 struct {
	OrderID    int64     `json:"orderId"`
	CustomerID *int64    `json:"customerId"` // null for v1's anonymous orders
	DishID     int64     `json:"dishId"`
	Quantity   int       `json:"quantity"`
	TotalKobo  int64     `json:"totalKobo"`
	PaidAt     time.Time `json:"paidAt"`
}

// OrderReadyV1 is the data of order.ready, version 1.
type OrderReadyV1 struct {
	OrderID    int64     `json:"orderId"`
	CustomerID *int64    `json:"customerId"` // null for v1's anonymous orders
	ReadyAt    time.Time `json:"readyAt"`
}
```

Both services import this one package, so each shape is written once.

1. **`Data json.RawMessage`** keeps the data as raw JSON bytes inside the envelope. A consumer reads the envelope first, looks at `Type` and `Version`, and only then decodes `Data` into the right struct. One envelope type carries every kind of event.
2. **Plain types only.** `TotalKobo int64`, not `money.Kobo`; `CustomerID *int64`, not `auth.Identity`. The contract package must import nothing from either service, or importing it would drag the API's packages into notifications, and step 2's test would fail.
3. **`CustomerID` is a pointer** because v1 still takes orders with no customer ([[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3: The Last Plate]]). An event states the facts, including "nobody".

**Versions, because [[backend/frameworks/net-http/03-designing-the-api-properly/022-versioning-1|Versioning 1]] promised.** Events are an API too: other services depend on their shape, and the same rules apply. Adding a field is safe: `encoding/json` ignores fields a struct doesn't have, so old consumers carry on. Removing or changing a field is breaking: publish `version: 2` *alongside* `version: 1` for a while, move every consumer to v2, then stop publishing v1.

**How much data should an event carry?** Two styles:

1. **Thin events**: just IDs. `{"orderId": 42}`. Consumers call back to get the rest. Always fresh, but every event causes a call.
2. **Fat events**: everything a consumer might want, including copies of data. No calls needed, but you're spreading copies of data everywhere, and they go stale.

Ours sit in between: the **facts of what happened** (who, what, how much, when), but not copies of data that lives elsewhere and changes on its own, like the customer's email address or the dish's name. Personal contact details especially don't belong in events: events are stored, replayed and read by every consumer, now and in the future.

## Seeing what an event carries
<!-- bite: bc49f5b9-1721-48fb-a235-81846855b93f -->

![An event carries the facts of what happened, not copies of other services' data: order.paid has the ids, quantity, total and time, but no email or phone (personal data lives in the API; notifications fetches it fresh over gRPC); thin events would mean a call back per event, fat ones spread copies that go stale](../../../images/nh-envelope-facts.svg)

## Step 4: the outbox
<!-- bite: ec928205-342c-434b-8246-16432bb9e3f8 -->

Here's the problem [[backend/frameworks/net-http/05-what-real-products-need/037-payments-and-webhooks-1|Payments and Webhooks 1]], [[backend/frameworks/net-http/05-what-real-products-need/040-background-jobs-1|Background Jobs and Queues 1]] and [[backend/frameworks/net-http/05-what-real-products-need/049-real-time-1|Real-time Updates 1]] kept pointing at. In `Settle`, we update Postgres, then tell other systems:

```go
outcome, err := s.store.MarkSucceeded(ctx, reference) // Postgres
// ...then queue the receipt (Redis), tell the kitchen (Redis)
```

Crash between the two, and the order is paid but nobody ever hears about it. Do it the other way round, and a crash means everyone hears about a payment that was never saved. There's no transaction that covers Postgres *and* Redis, or Postgres *and* NATS. [[backend/frameworks/net-http/05-what-real-products-need/040-background-jobs-1|Background Jobs and Queues 1]]' sweeper was a patch for exactly this gap.

The **outbox** closes it by writing the event to **Postgres**, in the **same transaction** as the change. `migrations/015_outbox.sql`:

```sql
CREATE TABLE outbox (
  id            uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
  type          text        NOT NULL,
  version       integer     NOT NULL,
  data          jsonb       NOT NULL,
  occurred_at   timestamptz NOT NULL DEFAULT now(),
  published_at  timestamptz
);

CREATE INDEX outbox_unpublished_idx ON outbox (occurred_at) WHERE published_at IS NULL;
```

`internal/outbox/outbox.go`:

```go
// Package outbox records events in the same transaction as the change, and relays them to NATS.
package outbox

import (
	"context"
	"encoding/json"
	"fmt"
	"log/slog"
	"time"

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgxpool"
	"github.com/nats-io/nats.go/jetstream"

	"mamaput/internal/contracts/events"
)

// Add writes an event into the outbox, inside the caller's transaction.
func Add(ctx context.Context, tx pgx.Tx, eventType string, version int, data any) error {
	b, err := json.Marshal(data)
	if err != nil {
		return fmt.Errorf("outbox: encode %s: %w", eventType, err)
	}
	_, err = tx.Exec(ctx, "INSERT INTO outbox (type, version, data) VALUES ($1, $2, $3)", eventType, version, b)
	return err
}
```

`Add` takes a **`pgx.Tx`**, not the pool. That's the whole point, and the type system enforces it: you can't call `Add` without being inside a transaction.

In [[backend/frameworks/net-http/05-what-real-products-need/037-payments-and-webhooks-1|Payments and Webhooks 1]]' `MarkSucceeded`, inside the `pgx.BeginFunc` it already had, the order update now returns what the event needs, and the event goes in right after:

```go
var paid events.OrderPaidV1
err = tx.QueryRow(ctx, `
	UPDATE orders SET paid_at = now() WHERE id = $1 AND paid_at IS NULL
	RETURNING id, customer_id, dish_id, quantity, total_kobo, paid_at`, orderID).
	Scan(&paid.OrderID, &paid.CustomerID, &paid.DishID, &paid.Quantity, &paid.TotalKobo, &paid.PaidAt)
if errors.Is(err, pgx.ErrNoRows) {
	outcome = OrderWasAlreadyPaid
	return nil
}
if err != nil {
	return err
}
outcome = Paid
return outbox.Add(ctx, tx, events.OrderPaid, 1, paid)
```

Now "the order is paid" and "there's an `order.paid` event to send" are committed together, or not at all. Postgres guarantees it. The same goes in the orders store's status change, for `order.ready` and `order.collected`, and in `PlaceTakingPortions` for `order.placed`. (`payments` now imports `outbox` and `contracts/events`. Both are small and know nothing about payments, so the one-way rule from [[backend/frameworks/net-http/02-the-core-backend/005-structuring-a-go-service|Structuring a Go Service]] still holds.)

### The relay

Something must move events from the outbox to NATS. That's the **relay**, a loop in the API's worker:

```go
// Relay moves events from the outbox to the ORDERS stream.
type Relay struct {
	Pool *pgxpool.Pool
	JS   jetstream.JetStream
	Log  *slog.Logger
}

// RunOnce publishes up to 100 waiting events, and says how many it published.
func (r *Relay) RunOnce(ctx context.Context) (int, error) {
	sent := 0
	err := pgx.BeginFunc(ctx, r.Pool, func(tx pgx.Tx) error {
		rows, err := tx.Query(ctx, `
			SELECT id, type, version, data, occurred_at FROM outbox
			 WHERE published_at IS NULL
			 ORDER BY occurred_at, id
			 LIMIT 100
			 FOR UPDATE SKIP LOCKED`)
		if err != nil {
			return err
		}
		batch, err := pgx.CollectRows(rows, func(row pgx.CollectableRow) (events.Envelope, error) {
			var e events.Envelope
			err := row.Scan(&e.ID, &e.Type, &e.Version, &e.Data, &e.OccurredAt)
			e.Source = "api"
			return e, err
		})
		if err != nil {
			return err
		}
		for _, e := range batch {
			b, err := json.Marshal(e)
			if err != nil {
				return err
			}
			// WithMsgID: if we publish this event again (a crash before COMMIT), JetStream drops the copy.
			if _, err := r.JS.Publish(ctx, events.Subject(e.Type), b, jetstream.WithMsgID(e.ID)); err != nil {
				return fmt.Errorf("publish %s: %w", e.ID, err)
			}
			if _, err := tx.Exec(ctx, "UPDATE outbox SET published_at = now() WHERE id = $1", e.ID); err != nil {
				return err
			}
			sent++
		}
		return nil
	})
	return sent, err
}

// Run loops until ctx ends: straight on while there's a backlog, resting when there's nothing to send.
func (r *Relay) Run(ctx context.Context) {
	for ctx.Err() == nil {
		n, err := r.RunOnce(ctx)
		if err != nil && ctx.Err() == nil {
			r.Log.Error("outbox relay failed", "error", err)
		}
		if n == 0 || err != nil {
			select {
			case <-ctx.Done():
			case <-time.After(500 * time.Millisecond):
			}
		}
	}
}
```

Read it closely; every line matters:

1. **`FOR UPDATE SKIP LOCKED`** is [[backend/frameworks/net-http/05-what-real-products-need/037-payments-and-webhooks-1|Payments and Webhooks 1]]' trick again: run the relay in two workers, and they take different rows, never the same one.
2. **`ORDER BY occurred_at, id`**: oldest first, so events go out roughly in the order they happened. (`id` breaks ties between events in the same microsecond.)
3. **`js.Publish` waits for JetStream to say "stored".** Unlike plain NATS, a JetStream publish gets an acknowledgement back once the message is safely in the stream. If it doesn't come, `Publish` returns an error, the transaction rolls back, and the rows are tried again next time.
4. **`jetstream.WithMsgID(e.ID)`** sets a header, `Nats-Msg-Id`, to the event's own ID. JetStream remembers recent IDs (the stream's *duplicate window*, below), and **silently drops** a second message with the same ID. So if the relay publishes, then crashes before `COMMIT`, the rows are still unpublished, get published again next time, and JetStream throws the copies away.

I tested that last point against a real NATS server: four events relayed, then marked unpublished again (a pretend crash), then relayed again. The stream had **4** messages, not 8.

The dedupe only works inside the duplicate window (10 minutes, below), so a relay that's been down for an hour can still send a copy. That's why consumers must handle duplicates anyway (step 6). The window makes duplicates rare; the consumer makes them harmless.

### What this replaces

Look back at the honest gaps from earlier lessons:

1. **[[backend/frameworks/net-http/05-what-real-products-need/037-payments-and-webhooks-1|Payments and Webhooks 1]]**: the status change and the partner webhook's `Enqueue` were two separate steps. Now the API's worker has a consumer of `order.ready` that creates the Okada Riders delivery. The event can't be lost, because it was committed with the status change.
2. **[[backend/frameworks/net-http/05-what-real-products-need/040-background-jobs-1|Background Jobs and Queues 1]]**: the receipt job and its sweeper. The receipt job is gone from the API entirely; notifications sends receipts from `order.paid`.
3. **[[backend/frameworks/net-http/05-what-real-products-need/049-real-time-1|Real-time Updates 1]]**: the kitchen's Redis publish could fail and leave the screen waiting for its next snapshot. The kitchen can be fed from the stream instead, and hear about every paid order.

One reliable record of "what happened", many readers.

## Seeing a relay crash
<!-- bite: 21714cfc-58d0-4e8e-9b07-6116273e5340 -->

The relay publishes four events, then crashes before `COMMIT`. The rows are still unpublished, so the next run publishes them again — with the same `Nats-Msg-Id`, inside the 10-minute duplicate window. JetStream drops the copies:

![The outbox in one picture: the change and its event commit together in Postgres, so a crash cannot lose or invent either; the relay publishes with the event id as Nats-Msg-Id, marks the row published, and if it crashes before COMMIT it publishes again next time and JetStream drops the copies: 4 events relayed twice are 4 in the stream, not 8](../../../images/nh-outbox-crash.svg)

## The Go in this lesson
<!-- bite: cb5e511c-87da-478a-a8e3-ea00d2c7bdc8 -->

1. **`json.RawMessage`**: raw JSON bytes kept as they are inside the envelope, decoded later once you know the type — one envelope type carries every kind of event.
2. **A function that only accepts a transaction, `Add(ctx, tx pgx.Tx, ...)`**: the type makes "this must be in the same transaction" impossible to forget. You cannot call it without being inside one.
3. **`pgx.CollectRows(rows, func(pgx.CollectableRow) (T, error))`**: scans every row with your function and returns a slice — the relay's batch, in one call.
4. **`jetstream.WithMsgID(id)`**: a publish option; JetStream silently drops a second message with the same ID inside the stream's duplicate window.

## Your project so far
<!-- bite: 880b9986-a5bd-4b2e-b6e0-f30bc57627f8 -->

```text
mama-put/
├── go.mod                         ← github.com/nats-io/nats.go
├── migrations/
│   └── 015_outbox.sql             ← NEW: the outbox table and its unpublished index
├── cmd/worker/main.go             ← EnsureStream at start-up, relay.Run in a goroutine
└── internal/
    ├── contracts/events/events.go ← NEW: Envelope, event names, Subject, OrderPaidV1, OrderReadyV1
    ├── outbox/outbox.go           ← NEW: Add (needs a pgx.Tx), Relay, EnsureStream
    ├── payments/postgres.go       ← MarkSucceeded writes order.paid to the outbox, same transaction
    └── orders/postgres.go         ← placed / ready / collected write their events the same way
```

## Common mistakes
<!-- bite: 641d7396-d4f6-4ebc-aa5a-771feab22133 -->

1. **Publishing after the commit**, or before it. A crash in between loses or invents an event. Write to the outbox in the same transaction.
2. **No message ID on publish.** Every relay crash becomes a duplicate in the stream.
3. **Personal data in events.** They're stored and read by everyone, for years. Facts and IDs; fetch contact details when you need them.
4. **Events in the services' own types.** The contract package must import nothing from either side, or the boundary test fails.

## Check your understanding
<!-- bite: 757a13d2-8ef2-478c-b8ca-76448551eb63 -->

Try each one before you open the answer.

1. <!-- q: mcq id="cb844032-5215-4852-972a-030007150af5" -->
   `MarkSucceeded` updates Postgres, then publishes `order.paid` to NATS, then crashes. What has the world lost?

   - [ ] Nothing: NATS remembers the publish
   - [x] The notification: the order is paid, but no receipt is ever queued, and no sweeper knows to look
   - [ ] The payment: it rolls back
   - [ ] Only the kitchen screen is stale

   <details><summary>Answer</summary>

   The notification. The two writes live in two systems with no shared transaction, so a crash between them leaves "paid" committed and "announced" never attempted. The outbox closes the hole by committing both in Postgres; the relay's later failure is just a delay.

   </details>

2. <!-- q: open id="a20491b9-8edd-4c21-b644-fd2c8d452f17" -->
   The relay publishes three events and crashes before `COMMIT`. What happens next, and why does Ada still get one receipt?

   <details><summary>Answer</summary>

   The rows are still unpublished, so the relay publishes them again on its next run. They carry the same `Nats-Msg-Id` (the event's own ID), inside the stream's 10-minute duplicate window, so JetStream drops the copies and the stream holds each event once. If the window had passed, the consumer's own checks (part 4's `WasSent`) catch the duplicate instead — the window makes duplicates rare; the consumer makes them harmless.

   </details>

3. <!-- q: exact id="018ff2cc-c38e-4609-bf71-5adc111e1cf0" answer="10" accept="ten" -->
   The ORDERS stream's duplicate window (`Duplicates`) is how many minutes?

   <details><summary>Answer</summary>

   10 minutes. Inside it, a second message with a known `Nats-Msg-Id` is silently dropped. A relay down for longer than that can still re-send a copy — which is why consumers must handle duplicates anyway.

   </details>

4. <!-- q: open id="a2ecc421-e171-462f-8d14-080ec1d77184" -->
   Why does `outbox.Add` take a `pgx.Tx` and not the pool?

   <details><summary>Answer</summary>

   The type is the enforcement. `Add` can only be called inside a transaction the caller already holds, so "the event is written in the same transaction as the change" is impossible to forget — there is no pool-shaped door to walk through by mistake.

   </details>

5. <!-- q: mcq id="5e854271-58c6-4fcc-9cfe-6e0eb56c4406" -->
   Which of these belongs in `order.paid`'s data?

   - [ ] The customer's email address, so notifications never has to ask
   - [x] The order id, customer id, dish id, quantity, total in kobo and the time paid
   - [ ] Only `{"orderId": 42}`, with everything else fetched by callback
   - [ ] The current dish name and the customer's phone number

   <details><summary>Answer</summary>

   The facts of what happened. The dish's name *as ordered* is a fact of the order; the customer's current email and phone are other data that changes on its own, and personal data in events gets stored, replayed and read by every consumer forever. Notifications fetches contact details fresh over gRPC when it sends (part 4).

   </details>

## Practice
<!-- bite: 8a4f6c6d-1195-4c54-a1f7-219080ee7afc -->

1. Add `015_outbox.sql`, `contracts/events` and `outbox.Add`. Write `order.paid` inside `MarkSucceeded`'s transaction, and test that settling twice writes one event.
2. Write the relay and `EnsureStream`, run it in the worker, and relay four events twice (mark them unpublished again in between): check the stream still holds four messages.
3. Add the outbox writes for `order.placed`, `order.ready` and `order.collected` in the orders store, inside their transactions, with a test that a failed change leaves no event behind.

**Done when** a paid order produces exactly one message in `ORDERS` with the event's ID as `Nats-Msg-Id`; killing the relay mid-batch and restarting it leaves no duplicates and no losses; and a rolled-back status change writes no event.

## Before moving on
<!-- bite: 6c22fc42-0658-4163-92a4-2287d95b93cc -->

The events now exist, committed with the changes they describe, and the relay moves them to JetStream at least once. Nothing is listening yet. [[backend/frameworks/net-http/07-more-than-one-service/064-splitting-out-a-microservice-3|Splitting Out a Microservice 3]] builds the reader: durable consumers that ack after handling, retry with growing delays, and terminate what can never work.

**Next:** [[backend/frameworks/net-http/07-more-than-one-service/064-splitting-out-a-microservice-3|Splitting Out a Microservice 3: Consumers and the Notifications Service]].

## Related
<!-- bite: aa7a5665-7afc-4871-b933-bcda83a8eda4 -->

- [[backend/frameworks/net-http/07-more-than-one-service/064-splitting-out-a-microservice-3|Next: Splitting Out a Microservice 3: Consumers and the Notifications Service]]
- [[backend/frameworks/net-http/07-more-than-one-service/062-splitting-out-a-microservice-1|Previous: Splitting Out a Microservice 1: Where to Cut]]
- [[backend/frameworks/net-http/05-what-real-products-need/037-payments-and-webhooks-1|Payments and Webhooks 1]] — `MarkSucceeded`, the transaction the outbox joins
- [[backend/frameworks/express/07-more-than-one-service/062-splitting-out-a-microservice-2|The same lesson in Express]] — Redis Streams and `XADD` instead of JetStream

## About this lesson
<!-- bite: 919bebc0-33ce-4512-a8d3-532b4f551ce9 -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, pictures, tagged quiz) without running the code again. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 63, part 2 of 4 on splitting out a microservice, in [[backend/frameworks/net-http/index|net/http]]. Covers events as a versioned contract with an envelope and `json.RawMessage`, thin and fat events, the outbox in the same `pgx.Tx` as the change, and a relay with `FOR UPDATE SKIP LOCKED` and JetStream message IDs for deduplication.
- **History:** part 2 of the old lesson *Splitting Out a Microservice*, split on 2026-12-10 without re-checking the content; brought to the standard on 2026-12-12.
