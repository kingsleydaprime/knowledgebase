---
id: b88a78d9-3a27-403d-8bc1-011d65574cca
---

# Splitting Out a Microservice 3: Consumers and the Notifications Service

**A durable consumer is a named reader of a stream that the server remembers: which messages it has finished, which are out with a reader, and which to give out next.**

## Before you start
<!-- bite: 9e1a3376-9ae4-4926-bf45-35e32f18ac52 -->

You should have:

1. [[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-2|Splitting Out a Microservice 2]]' outbox and relay, with events arriving in the `ORDERS` stream.
2. [[backend/frameworks/net-http/05-what-real-products-need/040-background-jobs-1|Background Jobs and Queues 1]]' stalled jobs and leases — the problem JetStream's ack wait solves for streams.
3. [[backend/frameworks/net-http/02-the-core-backend/005-structuring-a-go-service|Structuring a Go Service]]' interfaces — the handler here is one, so tests can fake everything around it.

After this lesson you will be able to:

1. Create the `ORDERS` stream (file storage, a 7-day age limit, a duplicate window) and say why each setting is there.
2. Read it with a durable consumer under explicit acks: ack after handling, wait 30 seconds before redelivering, and answer every failure with the right voice — retry later, or never again.
3. Explain why handlers must not depend on event order.

## What a durable consumer is
<!-- bite: c9a52552-855e-4d24-b9cc-52f5e9a898cb -->

The relay is publishing `order.paid` into JetStream, where it sits in a stream. Now something has to read it — and survive being stopped, crashing mid-handler, and meeting a message that can never work. What does a reader owe the stream, and what does the stream owe the reader? **Several copies of a service can read through the one consumer and share the work; a different consumer keeps its own progress and gets every message too.** Unlike a queue you drain and forget, the stream is a log — a consumer that was broken for a day starts again where it stopped, and the messages are still there.

This is part 3 of 4. Part 2 wrote the events; this part reads them. [[backend/frameworks/net-http/07-more-than-one-service/065-splitting-out-a-microservice-4|Splitting Out a Microservice 4]] builds the handlers that do something with them.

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
2. **`FileStorage`**: kept on disk, so a NATS restart loses nothing. ([[backend/frameworks/net-http/08-production/088-production-config-and-docker-3|Production Config and Docker 3]] gives the NATS container a volume.)
3. **`MaxAge: 7 days`**: older messages are deleted. A consumer that's been broken for more than a week has a bigger problem than missed receipts, and a stream that grows forever is a disk that fills up.
4. **`Duplicates: 10 minutes`**: the window in which `Nats-Msg-Id` dedupes.

A **durable consumer** is a named reader of the stream that the server remembers: which messages it has finished, which are out with a reader, which to give out next. Several copies of the notifications service can all read through the *same* durable consumer, and JetStream gives each message to one of them, so they share the work. A *different* durable consumer, say `partner-webhooks`, gets every message too, with its own progress:

```text
ORDERS stream ──┬──► consumer "notifications"     → notifications copy 1, copy 2 (share the work)
                ├──► consumer "partner-webhooks"  → the API's worker
                └──► consumer "kitchen"           → each API server
```

## Seeing the consumers
<!-- bite: 8680771a-46fb-436c-8888-a5d078aec38d -->

![One ORDERS stream (file storage, 7 days, 10 minute duplicate window), three durable consumers with their own progress: notifications takes orders.paid and orders.ready and its copies share the work, partner-webhooks takes only orders.ready, the kitchen takes orders.paid; a new consumer can start from DeliverAll and catch up](../../../images/nh-jetstream-consumers.svg)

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
3. **`AckWait: 30s`**: if a reader takes a message and doesn't answer within 30 seconds (it crashed, or hung), JetStream gives the message to another reader. That's [[backend/frameworks/net-http/05-what-real-products-need/040-background-jobs-1|Background Jobs and Queues 1]]' "stalled job", handled by the server. The handler's own timeout is 20 seconds, so it gives up before the server does, and we don't end up with two readers working on one message.
4. **Three answers to a message:** `Ack` (done), `NakWithDelay` (failed, try again later), `Term` (this can never work: never deliver it again). A message that can't even be decoded is `Term`ed. A handler that knows the event is hopeless returns `ErrSkip`. Everything else is retried.
5. **`NakWithDelay`, not `Nak`.** A plain `Nak` puts the message straight back, and a provider that's down would be hammered in a tight loop. `retryDelay` doubles the wait each time, 1, 2, 4, 8 seconds and so on, up to 2 minutes: [[backend/frameworks/net-http/05-what-real-products-need/039-payments-and-webhooks-3|Payments and Webhooks 3]]' backoff for outgoing webhooks, again. `time.Second << n` is "one second, doubled n times".
6. **`MaxDeliver: 20`**: after 20 attempts JetStream stops delivering it. With the delays above, that's about half an hour of trying. [[backend/frameworks/net-http/08-production/077-observability-2|Observability 2]] adds an alert for messages that hit the limit, so a person looks at them.
7. **`cons.Consume(func...)`** calls our function for each message, from a goroutine the library manages, and keeps fetching more in the background. **`Drain`** on shutdown stops fetching and lets the messages already in hand finish, the consumer's version of `http.Server.Shutdown`.

**Order isn't promised.** With two copies of the service, two events can be handled at the same time, and a retried event comes back later than ones behind it. Our handlers mustn't depend on order: `order.ready` arriving before `order.paid` must still do the right thing. Step 6's handlers only look at the event in front of them, so it's fine.

## Seeing the retries
<!-- bite: 46356e7d-33ed-4d38-9c96-bd23d2a514ed -->

![The consumer answers a failed message with NakWithDelay: 1 s, 2 s, 4 s, 8 s, doubling to a 2 minute cap (time.Second << n); after 20 deliveries (MaxDeliver) JetStream stops, about half an hour of trying in all; a plain Nak would put the message straight back and hammer a down provider](../../../images/nh-retry-delays.svg)

## The Go in this lesson
<!-- bite: c2c0547d-99ca-4bcc-82e4-6d70c109b83e -->

1. **`cons.Consume(func(msg jetstream.Msg))`**: calls your function for each message, fetching more in the background, until you `Stop` or `Drain`. The callback runs one message at a time for each copy — a built-in bulkhead.
2. **`msg.Ack()`, `msg.NakWithDelay(d)`, `msg.Term()`**: done; try again later; never again. Three answers, and picking the wrong one is the whole lesson.
3. **`time.Second << n`**: a `time.Duration` is a number of nanoseconds, so shifting left doubles it `n` times — `retryDelay`'s 1 s, 2 s, 4 s… up to the 2-minute cap.
4. **`switch err := handle(hctx, e); { case err == nil: ... }`**: a `switch` with a short statement and no value — each `case` is a condition, checked in order.

## Your project so far
<!-- bite: 91c25ed8-384e-4496-ac39-6dbc47400126 -->

```text
mama-put/
└── internal/
    ├── outbox/outbox.go      ← EnsureStream (from part 2): ORDERS, file storage, 7 days, 10-minute duplicates
    └── notifications/
        └── consumer.go       ← NEW: Consume — durable consumer "notifications",
                                FilterSubjects, AckExplicit, AckWait 30 s, MaxDeliver 20, Drain
```

## Common mistakes
<!-- bite: 8d27bead-e1bc-4220-84d9-57dc0faf51ed -->

1. **Acking before handling.** A crash mid-handler loses the event. Ack after, every time.
2. **A plain `Nak` on failure.** The message comes straight back and hammers whatever's broken. `NakWithDelay` with a growing wait.
3. **Retrying what can never work.** A broken body, a deleted customer: `Term` them with `ErrSkip`.
4. **Handlers that assume order.** Two copies, retries and backoff all reorder events. Look at the event, not at what came before.

## Check your understanding
<!-- bite: 47dd8f60-f510-42af-9fef-ea20a23ab418 -->

Try each one before you open the answer.

1. <!-- q: mcq id="38978220-d035-4876-93af-ee4cc25de0c9" -->
   The consumer uses `AckExplicitPolicy`. What does that buy you?

   - [ ] The server acks each message as soon as it is delivered
   - [x] A message counts as done only when the handler calls `Ack` — after it has succeeded
   - [ ] Messages are delivered in publish order to every copy
   - [ ] Duplicates are dropped by the server

   <details><summary>Answer</summary>

   The second one. With explicit acks, JetStream only records progress when we say so, and we say so only after the handler succeeded. Crash mid-handler and the message is redelivered after the ack wait — handled once, by whichever copy stays alive.

   </details>

2. <!-- q: exact id="83fa6b02-516d-4e41-879c-7b8348ef6d93" answer="20" accept="twenty" -->
   `MaxDeliver` is 20. After about how many attempts — and roughly how long of trying — does JetStream stop delivering a failing message?

   <details><summary>Answer</summary>

   20 attempts, about half an hour of trying: `NakWithDelay` doubles 1 s, 2 s, 4 s… to a 2-minute cap, and 20 deliveries of that add up to roughly 26 minutes. Then JetStream stops (a person looks at the stream), instead of retrying forever at full speed.

   </details>

3. <!-- q: open id="abe53b80-0a93-44f6-9932-430346e4461b" -->
   The SMS provider is down for ten minutes. What happens to `order.ready` events, and to the API?

   <details><summary>Answer</summary>

   The handler returns the provider's error, the consumer NAKs each event with a growing delay (1, 2, 4… seconds), and they're retried until the provider is back, then sent and acked. The API doesn't notice: it wrote the events to its outbox and carried on — which is the entire point of the split from part 1.

   </details>

4. <!-- q: open id="c2b90bbe-d839-4272-9609-91e73bccc0df" -->
   Why does the handler's timeout (20 s) have to be shorter than `AckWait` (30 s)?

   <details><summary>Answer</summary>

   If the handler were still working when `AckWait` ran out, JetStream would give the same message to another copy, and two copies would send the same text at once. Giving up first means the message is NAKed cleanly before the server hands it to anyone else.

   </details>

5. <!-- q: mcq id="2b3897ee-ee39-4936-82fb-c6e34f554a04" -->
   An event arrives that cannot even be decoded into an envelope. What should the consumer do?

   - [ ] `NakWithDelay` — it might decode next time
   - [x] `Term` it: log it and never take that message again
   - [ ] Ack it silently
   - [ ] Leave it unacked so it blocks the stream

   <details><summary>Answer</summary>

   `Term` it. Retrying a message that can never be parsed helps nobody, and an unacked message blocks redelivery logic forever. The log line keeps the evidence; the stream moves on.

   </details>

## Practice
<!-- bite: df28e1f5-8fcd-4d35-b309-9031bd9cf90d -->

1. Write `consumer.go` and `EnsureStream`. With a real NATS (`NATS_URL` set, integration build tag like [[backend/frameworks/net-http/04-who-can-do-what/036-testing-2|Testing 2]]), check: a handler that fails once is called again after the delay, then acked; an `ErrSkip` is never redelivered; an event on `orders.placed` never reaches a consumer filtered to paid/ready.
2. Run two copies of a test consumer on the one durable consumer and confirm each message goes to exactly one of them.
3. Use `nats stream info ORDERS` and `nats consumer info ORDERS notifications` while you stop a consumer mid-work; watch the unacked count go up and come back down.

**Done when** a failing handler is retried with growing delays and then acked; a terminated message is never redelivered; two copies sharing the consumer handle each message once between them; and stopping the consumer drains in-flight messages instead of losing them.

## Before moving on
<!-- bite: 5e4b96a4-220a-43ac-adb3-166d62c6166f -->

The stream is read safely now: acked after handling, retried with patience, terminated when hopeless. But `Consume`'s handler is still a signature. [[backend/frameworks/net-http/07-more-than-one-service/065-splitting-out-a-microservice-4|Splitting Out a Microservice 4]] writes the handlers, serves the contact details they need over gRPC, and wires up `cmd/notifications` — the second service, running.

**Next:** [[backend/frameworks/net-http/07-more-than-one-service/065-splitting-out-a-microservice-4|Splitting Out a Microservice 4: A Notification Platform]].

## Related
<!-- bite: 4682af30-d9d1-4394-a71a-3462e5add33a -->

- [[backend/frameworks/net-http/07-more-than-one-service/065-splitting-out-a-microservice-4|Next: Splitting Out a Microservice 4: A Notification Platform]]
- [[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-2|Previous: Splitting Out a Microservice 2: The Outbox and the Relay]]
- [[backend/frameworks/express/07-more-than-one-service/063-splitting-out-a-microservice-3|The same lesson in Express]] — Redis Streams consumer groups instead of JetStream durables

## About this lesson
<!-- bite: 14a7cefd-0144-49c2-94f5-7ea76a67ce3e -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, pictures, tagged quiz) without running the code again. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 64, part 3 of 4 on splitting out a microservice, in [[backend/frameworks/net-http/index|net/http]]. Covers streams with file storage, an age limit and a duplicate window, durable consumers with explicit acks, ack wait, delayed NAKs and terminated messages, and draining on shutdown.
- **History:** part 3 of the old lesson *Splitting Out a Microservice*, split on 2026-12-10 without re-checking the content; brought to the standard on 2026-12-12.
