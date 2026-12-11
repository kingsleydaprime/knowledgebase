---
id: 4a54555a-a9ba-48f8-bc46-648fcbd46fbb
---

# Splitting Out a Microservice 2: The Outbox and the Relay

**This lesson carries on from [[backend/frameworks/net-http/07-more-than-one-service/061-splitting-out-a-microservice-1|Splitting Out a Microservice 1: Where to Cut]].**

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
3. **`CustomerID` is a pointer** because v1 still takes orders with no customer (lesson 12). An event states the facts, including "nobody".

**Versions, because lesson 10 promised.** Events are an API too: other services depend on their shape, and the same rules apply. Adding a field is safe: `encoding/json` ignores fields a struct doesn't have, so old consumers carry on. Removing or changing a field is breaking: publish `version: 2` *alongside* `version: 1` for a while, move every consumer to v2, then stop publishing v1.

**How much data should an event carry?** Two styles:

1. **Thin events**: just IDs. `{"orderId": 42}`. Consumers call back to get the rest. Always fresh, but every event causes a call.
2. **Fat events**: everything a consumer might want, including copies of data. No calls needed, but you're spreading copies of data everywhere, and they go stale.

Ours sit in between: the **facts of what happened** (who, what, how much, when), but not copies of data that lives elsewhere and changes on its own, like the customer's email address or the dish's name. Personal contact details especially don't belong in events: events are stored, replayed and read by every consumer, now and in the future.

## Step 4: the outbox
<!-- bite: ec928205-342c-434b-8246-16432bb9e3f8 -->

Here's the problem lessons 17, 18 and 20 kept pointing at. In `Settle`, we update Postgres, then tell other systems:

```go
outcome, err := s.store.MarkSucceeded(ctx, reference) // Postgres
// ...then queue the receipt (Redis), tell the kitchen (Redis)
```

Crash between the two, and the order is paid but nobody ever hears about it. Do it the other way round, and a crash means everyone hears about a payment that was never saved. There's no transaction that covers Postgres *and* Redis, or Postgres *and* NATS. Lesson 18's sweeper was a patch for exactly this gap.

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

In lesson 17's `MarkSucceeded`, inside the `pgx.BeginFunc` it already had, the order update now returns what the event needs, and the event goes in right after:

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

Now "the order is paid" and "there's an `order.paid` event to send" are committed together, or not at all. Postgres guarantees it. The same goes in the orders store's status change, for `order.ready` and `order.collected`, and in `PlaceTakingPortions` for `order.placed`. (`payments` now imports `outbox` and `contracts/events`. Both are small and know nothing about payments, so the one-way rule from lesson 4 still holds.)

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

1. **`FOR UPDATE SKIP LOCKED`** is lesson 17's trick again: run the relay in two workers, and they take different rows, never the same one.
2. **`ORDER BY occurred_at, id`**: oldest first, so events go out roughly in the order they happened. (`id` breaks ties between events in the same microsecond.)
3. **`js.Publish` waits for JetStream to say "stored".** Unlike plain NATS, a JetStream publish gets an acknowledgement back once the message is safely in the stream. If it doesn't come, `Publish` returns an error, the transaction rolls back, and the rows are tried again next time.
4. **`jetstream.WithMsgID(e.ID)`** sets a header, `Nats-Msg-Id`, to the event's own ID. JetStream remembers recent IDs (the stream's *duplicate window*, below), and **silently drops** a second message with the same ID. So if the relay publishes, then crashes before `COMMIT`, the rows are still unpublished, get published again next time, and JetStream throws the copies away.

I tested that last point against a real NATS server: four events relayed, then marked unpublished again (a pretend crash), then relayed again. The stream had **4** messages, not 8.

The dedupe only works inside the duplicate window (10 minutes, below), so a relay that's been down for an hour can still send a copy. That's why consumers must handle duplicates anyway (step 6). The window makes duplicates rare; the consumer makes them harmless.

### What this replaces

Look back at the honest gaps from earlier lessons:

1. **Lesson 17**: the status change and the partner webhook's `Enqueue` were two separate steps. Now the API's worker has a consumer of `order.ready` that creates the Okada Riders delivery. The event can't be lost, because it was committed with the status change.
2. **Lesson 18**: the receipt job and its sweeper. The receipt job is gone from the API entirely; notifications sends receipts from `order.paid`.
3. **Lesson 20**: the kitchen's Redis publish could fail and leave the screen waiting for its next snapshot. The kitchen can be fed from the stream instead, and hear about every paid order.

One reliable record of "what happened", many readers.

**Next:** [[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-3|Splitting Out a Microservice 3: Consumers and the Notifications Service]].

## About this lesson
<!-- bite: 919bebc0-33ce-4512-a8d3-532b4f551ce9 -->

Part 2 of 4 of the old lesson *Splitting Out a Microservice*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/net-http/07-more-than-one-service/064-splitting-out-a-microservice-4|Splitting Out a Microservice 4: A Notification Platform]] until it is brought to the standard.
