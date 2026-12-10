---
id: b88a78d9-3a27-403d-8bc1-011d65574cca
---

# Splitting Out a Microservice 3: Consumers and the Notifications Service

**This lesson carries on from [[backend/frameworks/net-http/07-more-than-one-service/061-splitting-out-a-microservice-2|Splitting Out a Microservice 2: The Outbox and the Relay]].**

## Step 5: streams and consumers in JetStream
<!-- bite: ee80d154-4e56-4ca1-bed4-218b05f28fde -->

A **stream** collects every message sent to its subjects and keeps it. The worker creates ours when it starts (it's safe to run every time):

```go
// EnsureStream creates or updates the ORDERS stream. Safe to run at every start.
func EnsureStream(ctx context.Context, js jetstream.JetStream) (jetstream.Stream, error) {
	return js.CreateOrUpdateStream(ctx, jetstream.StreamConfig{
		Name:       "ORDERS",
		Subjects:   []string{"orders.>"},
		Storage:    jetstream.FileStorage,
		MaxAge:     7 * 24 * time.Hour,
		Duplicates: 10 * time.Minute,
	})
}
```

1. **`Subjects: orders.>`**: everything published to `orders.paid`, `orders.ready` and so on lands in this stream.
2. **`FileStorage`**: kept on disk, so a NATS restart loses nothing. (Lesson 28 gives the NATS container a volume.)
3. **`MaxAge: 7 days`**: older messages are deleted. A consumer that's been broken for more than a week has a bigger problem than missed receipts, and a stream that grows forever is a disk that fills up.
4. **`Duplicates: 10 minutes`**: the window in which `Nats-Msg-Id` dedupes.

A **durable consumer** is a named reader of the stream that the server remembers: which messages it has finished, which are out with a reader, which to give out next. Several copies of the notifications service can all read through the *same* durable consumer, and JetStream gives each message to one of them, so they share the work. A *different* durable consumer, say `partner-webhooks`, gets every message too, with its own progress:

```text
ORDERS stream ──┬──► consumer "notifications"     → notifications copy 1, copy 2 (share the work)
                ├──► consumer "partner-webhooks"  → the API's worker
                └──► consumer "kitchen"           → each API server
```

`internal/notifications/consumer.go`:

```go
// Package notifications is the notifications service. It must not import the API's packages.
package notifications

import (
	"context"
	"encoding/json"
	"errors"
	"log/slog"
	"time"

	"github.com/nats-io/nats.go/jetstream"

	"mamaput/internal/contracts/events"
)

// ErrSkip tells the consumer an event can never be handled: drop it, don't retry it.
var ErrSkip = errors.New("skip this event")

type Handler func(ctx context.Context, e events.Envelope) error

// Consume reads the ORDERS stream as the durable consumer "notifications" until ctx ends.
// Every copy of the service shares the one consumer, so each event goes to one copy.
func Consume(ctx context.Context, js jetstream.JetStream, log *slog.Logger, handle Handler) error {
	cons, err := js.CreateOrUpdateConsumer(ctx, "ORDERS", jetstream.ConsumerConfig{
		Durable:        "notifications",
		FilterSubjects: []string{"orders.paid", "orders.ready"},
		AckPolicy:      jetstream.AckExplicitPolicy,
		AckWait:        30 * time.Second,
		MaxDeliver:     20,
		DeliverPolicy:  jetstream.DeliverAllPolicy,
	})
	if err != nil {
		return err
	}

	cc, err := cons.Consume(func(msg jetstream.Msg) {
		var e events.Envelope
		if err := json.Unmarshal(msg.Data(), &e); err != nil || e.ID == "" {
			log.Warn("bad event, dropping", "subject", msg.Subject())
			msg.Term()
			return
		}
		hctx, cancel := context.WithTimeout(ctx, 20*time.Second) // less than AckWait
		defer cancel()
		switch err := handle(hctx, e); {
		case err == nil:
			msg.Ack()
		case errors.Is(err, ErrSkip):
			log.Warn("event can't be handled, dropping", "id", e.ID, "type", e.Type, "error", err)
			msg.Term()
		default:
			meta, _ := msg.Metadata()
			log.Warn("event failed, will retry", "id", e.ID, "type", e.Type, "attempt", meta.NumDelivered, "error", err)
			msg.NakWithDelay(retryDelay(meta)) // try again later; a plain Nak would retry at once
		}
	})
	if err != nil {
		return err
	}
	<-ctx.Done()
	cc.Drain() // finish the messages in hand, take no more
	<-cc.Closed()
	return nil
}

// retryDelay waits longer after each failed attempt: 1s, 2s, 4s ... up to 2 minutes.
func retryDelay(meta *jetstream.MsgMetadata) time.Duration {
	attempt := uint64(1)
	if meta != nil {
		attempt = meta.NumDelivered
	}
	return min(time.Second<<min(attempt-1, 7), 2*time.Minute)
}
```

The ideas that matter:

1. **`FilterSubjects`**: this consumer only receives `orders.paid` and `orders.ready`. `order.placed` stays in the stream for anyone else, and notifications never sees it.
2. **`AckExplicitPolicy`**: a message counts as done only when we call `msg.Ack()`, and we call it only **after** the handler has succeeded.
3. **`AckWait: 30s`**: if a reader takes a message and doesn't answer within 30 seconds (it crashed, or hung), JetStream gives the message to another reader. That's lesson 18's "stalled job", handled by the server. The handler's own timeout is 20 seconds, so it gives up before the server does, and we don't end up with two readers working on one message.
4. **Three answers to a message:** `Ack` (done), `NakWithDelay` (failed, try again later), `Term` (this can never work: never deliver it again). A message that can't even be decoded is `Term`ed. A handler that knows the event is hopeless returns `ErrSkip`. Everything else is retried.
5. **`NakWithDelay`, not `Nak`.** A plain `Nak` puts the message straight back, and a provider that's down would be hammered in a tight loop. `retryDelay` doubles the wait each time, 1, 2, 4, 8 seconds and so on, up to 2 minutes: lesson 17's backoff for outgoing webhooks, again. `time.Second << n` is "one second, doubled n times".
6. **`MaxDeliver: 20`**: after 20 attempts JetStream stops delivering it. With the delays above, that's about half an hour of trying. Lesson 27 adds an alert for messages that hit the limit, so a person looks at them.
7. **`cons.Consume(func...)`** calls our function for each message, from a goroutine the library manages, and keeps fetching more in the background. **`Drain`** on shutdown stops fetching and lets the messages already in hand finish, the consumer's version of `http.Server.Shutdown`.

**Order isn't promised.** With two copies of the service, two events can be handled at the same time, and a retried event comes back later than ones behind it. Our handlers mustn't depend on order: `order.ready` arriving before `order.paid` must still do the right thing. Step 6's handlers only look at the event in front of them, so it's fine.

**Next:** [[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-4|Splitting Out a Microservice 4: A Notification Platform]].

## About this lesson
<!-- bite: 14a7cefd-0144-49c2-94f5-7ea76a67ce3e -->

Part 3 of 4 of the old lesson *Splitting Out a Microservice*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-4|Splitting Out a Microservice 4: A Notification Platform]] until it is brought to the standard.
