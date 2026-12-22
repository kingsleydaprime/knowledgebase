---
id: 5a884324-7c51-44ae-a332-1f62d374b8c3
---

# Message Brokers 1: RabbitMQ, Retries and Dead Letters

**A message broker is a server whose whole job is moving messages between programs: it takes them from senders, keeps them safe, routes them to the right queues, hands them to receivers, and deals with the ones that fail.**

## Before you start
<!-- bite: a3db26ed-fa4d-4700-8c40-79e5bbf58a79 -->

You should have:

1. The notifications service from [[backend/frameworks/net-http/07-more-than-one-service/065-splitting-out-a-microservice-4|Splitting Out a Microservice 4]], and the outbox, relay and durable consumers from parts 2 and 3.
2. Docker, for a local RabbitMQ (step 2).

This lesson applies RabbitMQ; it doesn't teach it from nothing. If exchanges, bindings and acks are new, read the core's [[backend/10-messaging-and-async/03-rabbitmq-1/index|RabbitMQ 1]], [[backend/10-messaging-and-async/04-rabbitmq-2/index|RabbitMQ 2]] and [[backend/10-messaging-and-async/08-dead-letter-queues-1/index|Dead-Letter Queues 1]] first.

After this lesson you will be able to:

1. Put Mama Put's events behind one small interface, so the broker can change without the handlers changing.
2. Publish from the outbox to RabbitMQ with publisher confirms, so "published" means the broker has it.
3. Retry a failed message after a pause that grows, without sending it to every other consumer again.
4. Send messages that can never work to a dead-letter queue at once, and the rest after their last retry.

## What a message broker is
<!-- bite: 4e2125ea-2c82-4e31-8193-3b00d64bbcfd -->

The relay in [[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-2|Splitting Out a Microservice 2]] publishes straight to JetStream, and [[backend/frameworks/net-http/07-more-than-one-service/064-splitting-out-a-microservice-3|Splitting Out a Microservice 3]]' consumer retries a failed message after 1 second, then 2, then 4 — hammering a down API every few seconds — and after 20 tries simply stops, leaving the message where it died with nowhere for a person to look. So what does a tool built for messages give you instead, and what would Mama Put look like on it? **RabbitMQ is a broker built around exchanges (which route) and queues (which hold), with retries and dead letters as settings rather than code.** JetStream can do much of this, as [[backend/frameworks/net-http/07-more-than-one-service/064-splitting-out-a-microservice-3|Splitting Out a Microservice 3]] showed — but the routing is subject filters you write, the retry pauses are `NakWithDelay` math you write, and dead letters are a message that stops being delivered, with no queue to go and look at.

This is part 1 of 2 on message brokers. This part moves Mama Put's events onto RabbitMQ, to see what a broker does for us. [[backend/frameworks/net-http/07-more-than-one-service/067-message-brokers-2|Message Brokers 2]] tries Kafka, which keeps events in order, compares Azure Service Bus, and decides what Mama Put actually runs.

## Where we stopped
<!-- bite: 50693d02-3b5e-4eb9-83c7-b4ae21bd74a2 -->

Three weak spots in the JetStream setup from parts 2 and 3:

1. **The broker is hard-wired.** The relay calls `jetstream.JetStream.Publish` directly; notifications' `Consume` builds its own consumer config. Changing broker means rewriting the relay, the consumer and both `main`s.
2. **Retries start too hot and end nowhere.** `retryDelay` doubles from 1 second: if the API is down for ten minutes, a message is tried every few seconds at first. After `MaxDeliver: 20` (about half an hour) JetStream stops delivering it — and that's the end of the story. No queue collects it, no alert names it.
3. **A hopeless message and a hopeful one differ only by a convention.** `ErrSkip` exists, and the notifications handlers use it well — but it's notifications' own sentinel, known to one consumer. A generic bus should say "permanent" once, in one place.

## Think of it like this
<!-- bite: 4cab567a-c5a0-43e0-a144-7d04b861dd58 -->

Think of a busy motor park.

Messages are passengers. The **exchange** is the park's caller, shouting destinations: "Ibadan! Ibadan!". Each **queue** is a bus loading for one route. A passenger for Ibadan is put on every bus that serves Ibadan, and each bus leaves at its own pace.

When a bus breaks down, its passengers don't go back to the caller to be shouted out again (then every bus to Ibadan would get them twice). They sit in a **waiting room** for that one bus: 10 minutes the first time, an hour the next. After the third breakdown, they're sent to the **station office**, where a person sorts out what's wrong.

**Where the picture stops working.** In the motor park, the waiting room is a room. In RabbitMQ, a waiting room is just another queue that nobody reads: messages sit there until their time runs out, and then RabbitMQ moves them back.

## Terms used in this lesson
<!-- bite: 5969a2a2-3f4b-4e55-8786-b9b1f8a37c09 -->

1. **Exchange**: This is where publishers send messages. It holds nothing; it routes each message to the queues bound to it, by routing key.
2. **Queue**: This is where messages wait for a consumer. Each durable consumer in [[backend/frameworks/net-http/07-more-than-one-service/064-splitting-out-a-microservice-3|Splitting Out a Microservice 3]]' sense becomes one queue here.
3. **Binding**: This is a rule joining a queue to an exchange, such as "send me every `order.*`".
4. **Publisher confirm**: This is the broker telling the publisher "I have stored this message". Without it, a publish can be lost and nobody knows.
5. **Dead-letter exchange**: This is where RabbitMQ sends a message that a queue gives up on: rejected, expired, or delivered too many times.
6. **Message TTL**: This is how long a message may wait in a queue before it expires. Expired messages go to the dead-letter exchange, which is how a delay queue works.

## Step 1: one interface for the bus
<!-- bite: 632436e1-6e47-43e3-8ca4-53b5153a9eb9 -->

Before touching RabbitMQ, put the bus behind an interface, so handlers never know which broker they're on. A new package, `internal/bus`, next to `internal/contracts`:

```go
// Package bus is the one door between Mama Put's services and whichever broker
// is carrying their events. Handlers and the relay see only this.
package bus

import (
	"context"
	"errors"

	"mamaput/internal/contracts/events"
)

type Publisher interface {
	// Publish sends one event. key keeps related events together (the order id);
	// Message Brokers 2 uses it.
	Publish(ctx context.Context, e events.Envelope, key string) error
	Close() error
}

type Subscriber interface {
	Run(ctx context.Context, handle func(context.Context, events.Envelope) error) error
}

// ErrPermanent is wrapped by a handler when trying again can never help:
// not worth a retry, straight to the dead letters.
var ErrPermanent = errors.New("permanent failure")
```

`bus/jetstream.go` holds part 2's relay publish and part 3's `Consume`, moved here unchanged and wrapped to fit: the relay calls `publisher.Publish(ctx, envelope, orderID)` instead of `JS.Publish`, and notifications' `main` builds a subscriber and passes it the handler. Which one is built is one setting, `EVENT_BUS=jetstream` (the default), checked at start-up like every setting in [[backend/frameworks/net-http/08-production/086-production-config-and-docker-1|Production Config and Docker 1]].

Handlers now say what kind of failure they hit, in the bus's one vocabulary. In `notifications`, `ErrSkip` *is* that idea in JetStream clothes, so it becomes a name for the same sentinel:

```go
var ErrSkip = bus.ErrPermanent // notifications' handlers keep their word; the bus owns the meaning
```

And `GRPCCustomers.Contact` already maps `NOT_FOUND` to it. So does a body that can't be decoded, and a template with a missing blank (part 4 of Splitting Out, in Express). Everything else is **transient**: it might work later.

## Step 2: RabbitMQ locally
<!-- bite: 4c3d35f7-bda7-49c3-8372-c0233bc7813b -->

Add RabbitMQ next to Postgres, Redis and NATS:

```bash
docker run -d --name mamaput-rabbit -p 5672:5672 -p 15672:15672 rabbitmq:4-management
```

Port 5672 is AMQP, the protocol programs speak. Port 15672 is the management page at `http://localhost:15672` (user `guest`, password `guest`, which only works from localhost). You'll watch queues fill and empty there.

Then the Go client, in the `mama-put` folder: `go get github.com/rabbitmq/amqp091-go`.

## Step 2: Mama Put's layout on RabbitMQ
<!-- bite: 5993fb13-a7ee-47b0-b4e5-1d9ffd64d2cc -->

Each part of parts 2 and 3's design has a RabbitMQ shape:

| JetStream (parts 2 and 3) | On RabbitMQ |
|---|---|
| The stream `ORDERS` | A **topic exchange**, `mama-put.events`. It stores nothing; it routes. |
| The durable consumer `notifications` | A queue, `notifications.events`, bound to `order.*` |
| The durable consumer `partner-webhooks` | A queue, `api.partner-webhooks`, bound to `order.ready` only |
| Copies sharing a consumer | Several consumers on one queue; RabbitMQ gives each message to one |
| `Ack` | `ack` |
| `AckWait` redelivery after 30 s | Automatic: when a consumer's connection drops, its unacked messages go back to the queue |
| (nowhere) | A queue, `notifications.events.dead` |

The routing key is the event's type. Notice the partner-webhooks queue is now **bound only to what it wants**: it never sees `order.paid` at all. On JetStream its consumer filter does the same job — but here the routing is the broker's setting to read in the management page, not code to grep for.

## Step 2: declaring it in code
<!-- bite: 7912ef92-e0ab-40a0-99fe-fc819b560dfe -->

`bus/rabbitmq.go` declares everything at start-up. Declaring something that already exists with the same settings does nothing (AMQP errors if the settings *differ*), so every copy of every service can run it:

```go
const exchange = "mama-put.events"

var delays = []time.Duration{10 * time.Second, time.Minute, 5 * time.Minute}

func declareQueue(ch *amqp.Channel, queue string, patterns []string) error {
	if err := ch.ExchangeDeclare(exchange, "topic", true, false, false, false, nil); err != nil {
		return err
	}
	main := amqp.Table{
		"x-queue-type":              "quorum",
		"x-delivery-limit":          10, // the safety net below
		"x-dead-letter-exchange":    "",
		"x-dead-letter-routing-key": queue + ".dead",
	}
	if _, err := ch.QueueDeclare(queue, true, false, false, false, main); err != nil {
		return err
	}
	for _, p := range patterns {
		if err := ch.QueueBind(queue, p, exchange, false, nil); err != nil {
			return err
		}
	}
	// One waiting room per delay. Nobody consumes them; when a message's time is up,
	// RabbitMQ dead-letters it through the default exchange ("") back to queue.
	for _, d := range delays {
		waiting := amqp.Table{
			"x-queue-type":            "quorum",
			"x-message-ttl":           int(d.Milliseconds()),
			"x-dead-letter-exchange":  "",
			"x-dead-letter-routing-key": queue,
		}
		name := fmt.Sprintf("%s.retry.%ds", queue, int(d.Seconds()))
		if _, err := ch.QueueDeclare(name, true, false, false, false, waiting); err != nil {
			return err
		}
	}
	_, err := ch.QueueDeclare(queue+".dead", true, false, false, false,
		amqp.Table{"x-queue-type": "quorum"})
	return err
}
```

Notifications calls `declareQueue(ch, "notifications.events", []string{"order.*"})`; the API's worker calls it with `"api.partner-webhooks"` and `[]string{"order.ready"}`.

**Quorum queues** keep their messages on disk and, in a cluster, on several servers, so a broker restart loses nothing. They're RabbitMQ 4's recommended kind for anything that matters. The core's [[backend/10-messaging-and-async/04-rabbitmq-2/index|RabbitMQ 2]] shows a restart with and without them.

## Seeing the layout
<!-- bite: d4741b97-de03-4c73-8e1f-4e549d7f6cc2 -->

One exchange, two consumers' queues, and each queue's own waiting rooms.

![The relay publishes to the topic exchange mama-put.events with the event type as routing key; notifications.events is bound to order.* and api.partner-webhooks to order.ready only; a failed notifications message goes to notifications.events.retry.10s, then .60s, then .300s, each of which sends it back to notifications.events when its time runs out; after the last retry, or at once for a permanent error, it goes to notifications.events.dead](../../../images/nh-rabbit-layout.svg)

## Step 3: publishing with confirms
<!-- bite: 0079d7ef-774a-4714-8b43-aea4cb616cb3 -->

The relay from part 2 marked a row published after JetStream's `Publish` returned an acknowledgement — that acknowledgement was the storage receipt. With RabbitMQ, `Publish` returning only means the message is in a buffer in your own process. If the connection drops a moment later, it's gone, and the outbox row says it was sent.

**Publisher confirms** fix that: the broker answers each message once it's safely stored (for a quorum queue, written to disk). The publisher in `bus/rabbitmq.go`:

```go
func NewRabbitPublisher(amqpURL string) (*rabbitPublisher, error) {
	conn, err := amqp.Dial(amqpURL)
	if err != nil {
		return nil, err
	}
	ch, err := conn.Channel()
	if err != nil {
		return nil, err
	}
	if err := ch.Confirm(false); err != nil { // confirms on, no mandatory flag fuss
		return nil, err
	}
	if err := ch.ExchangeDeclare(exchange, "topic", true, false, false, false, nil); err != nil {
		return nil, err
	}
	return &rabbitPublisher{
		ch:       ch,
		confirms: ch.NotifyPublish(make(chan amqp.Confirmation, 1)),
	}, nil
}

func (p *rabbitPublisher) Publish(ctx context.Context, e events.Envelope, key string) error {
	b, err := json.Marshal(e)
	if err != nil {
		return err
	}
	err = p.ch.PublishWithContext(ctx, exchange, e.Type, false, false, amqp.Publishing{
		ContentType:  "application/json",
		DeliveryMode: amqp.Persistent, // written to disk, not only memory
		MessageId:    e.ID,            // the envelope's id: consumers skip repeats by it
		Headers:      amqp.Table{"x-order-key": key},
		Body:         b,
	})
	if err != nil {
		return err
	}
	// Wait for the broker's answer. A nack (or a dropped connection surfacing as
	// one) means "not stored": the relay leaves the row unpublished and tries again.
	select {
	case c := <-p.confirms:
		if !c.Ack {
			return fmt.Errorf("broker refused %s", e.ID)
		}
		return nil
	case <-ctx.Done():
		return ctx.Err()
	}
}
```

The relay only sets `published_at` after `Publish` returns nil, so a lost connection means the row is published again next time. The same at-least-once deal as before, and the same reason every consumer skips event ids it has handled.

Waiting for a confirm after every message is slow when there's a backlog. The relay can publish its batch of up to 100 rows, then collect 100 confirms, and only then mark all 100. If any is nacked, the whole batch stays unpublished and goes again: duplicates, never losses.

## Step 4: consuming, and what a failure does
<!-- bite: b57ed2ef-3463-4fc9-815d-2643cfd9163e -->

The subscriber is short. What matters is what happens when the handler fails. (`parseEnvelope`, `attemptOf` and `retryQueueFor` are small helpers in the same file: decode-or-error, read the `x-attempt` header as an int, and pick the next queue from the attempt count and whether the error is permanent.)

```go
func (s *rabbitSubscriber) Run(ctx context.Context, handle func(context.Context, events.Envelope) error) error {
	if err := s.ch.Qos(10, 0, false); err != nil { // at most 10 unacked at once: a bulkhead
		return err
	}
	msgs, err := s.ch.Consume(s.queue, "", false, false, false, false, nil)
	if err != nil {
		return err
	}
	for {
		select {
		case <-ctx.Done():
			return nil
		case d := <-msgs:
			if err := s.one(ctx, d, handle); err != nil {
				return err
			}
		}
	}
}

func (s *rabbitSubscriber) one(ctx context.Context, d amqp.Delivery,
	handle func(context.Context, events.Envelope) error) error {
	attempt := attemptOf(d.Headers) // "x-attempt", 1 on a first delivery
	e, err := parseEnvelope(d.Body)
	if err == nil {
		err = handle(ctx, e)
	}
	if err == nil {
		return d.Ack(false)
	}
	next := retryQueueFor(s.queue, attempt, err) // .dead at once if errors.Is(err, ErrPermanent)
	h := amqp.Table{}
	for k, v := range d.Headers {
		h[k] = v
	}
	h["x-attempt"] = int64(attempt + 1)
	h["x-last-error"] = err.Error()
	copy := amqp.Publishing{
		ContentType: d.ContentType, DeliveryMode: amqp.Persistent,
		MessageId: d.MessageId, Headers: h, Body: d.Body,
	}
	// Copy to the retry (or dead) queue through the default exchange: this queue only.
	if err := s.ch.PublishWithContext(ctx, "", next, false, false, copy); err != nil {
		return err
	}
	if c := <-s.confirms; !c.Ack {
		return fmt.Errorf("retry copy for %s was refused", d.MessageId)
	}
	return d.Ack(false) // only after the copy is safely stored
}
```

Three details carry the lesson:

1. **Copy to the one queue, not through the exchange.** A failed message is published with routing key = its own queue's retry queue, never back to `mama-put.events`. If it went through the exchange, the partner-webhooks queue would get a second copy of an event it had already handled.
2. **Copy, confirm, then ack.** If the consumer crashes after the copy is stored but before the ack, the message exists twice: once in the retry queue, once back in the main queue. That's a duplicate, which the handlers already survive. The other order (ack, then copy) could lose it.
3. **`Qos(10, 0, false)`** is [[backend/frameworks/net-http/07-more-than-one-service/069-calling-services-safely-2|Calling Other Services Safely 2]]' bulkhead for messages: one copy of notifications holds at most 10 unfinished messages, so a slow handler can't pull the whole queue into one process's memory.

`retryQueueFor(queue, attempt, err)` returns `.retry.10s` after attempt 1, `.retry.60s` after attempt 2, `.retry.300s` after attempt 3, and `.dead` after attempt 4 — or `.dead` at once when `errors.Is(err, bus.ErrPermanent)`.

## Seeing one message's retries
<!-- bite: 9796b86c-2411-411c-9a47-881e9e02d237 -->

A receipt for order 42, while the API is down for six minutes.

![The order.paid event for order 42 fails at 0 s because the API is down; it waits 10 s in retry.10s and fails again at about 10 s; it waits 60 s and fails at about 70 s; it waits 300 s and at about 370 s the API is back and the receipt is sent; had attempt 4 failed too, the message would have gone to notifications.events.dead; a NOT_FOUND customer goes to dead at once on attempt 1](../../../images/nh-rabbit-retries.svg)

## Step 4: the dead-letter queue, and the safety net
<!-- bite: 8efea3fe-1f74-464d-ae41-12de99313190 -->

`notifications.events.dead` is a queue nobody consumes automatically. Each message in it carries its last error and attempt count in its headers, so a person can see why it died. Notifications' small admin surface (it gains HTTP routes in [[backend/frameworks/net-http/07-more-than-one-service/071-api-gateway|API Gateway]]) gets two dead-letter actions:

1. **Look**: `GET /admin/dead-letters` reads a page of messages with `ch.Get(queue, false)` — no automatic ack — then `Nack`s each back where it was, so looking changes nothing.
2. **Replay**: `POST /admin/dead-letters/replay` publishes them back to `notifications.events` with `x-attempt` reset to 1, confirms each, then acks the dead copies — once the cause is fixed.

Count the queue's depth as an alert, too: a dead-letter queue that's growing means something is broken that retries can't fix. [[backend/frameworks/net-http/08-production/077-observability-2|Observability 2]] graphs it.

One more thing RabbitMQ 4 does for free, and the reason `declareQueue` sets `x-delivery-limit: 10` on the main queue: a quorum queue counts deliveries itself, and after that many returns it dead-letters the message (to `.dead`, by the matching routing key). That catches the one case our code can't: a message that crashes the whole process every time, so the `err` paths above never run. The core's [[backend/10-messaging-and-async/08-dead-letter-queues-1/index|Dead-Letter Queues 1]] shows this net catching a poison message.

## Step 5: what RabbitMQ gave us, and what it cost
<!-- bite: f2e469a1-ad27-4367-902a-018fa13ae846 -->

Compare with parts 2 and 3's JetStream consumer:

| | JetStream (parts 2 and 3) | RabbitMQ |
|---|---|---|
| Routing | Subject filters on each consumer | Each queue gets only what it's bound to |
| Retry pause | `NakWithDelay` doubling from 1 s, 20 tries, by our math | 10 s, 1 min, 5 min, by queue settings |
| Dead letters | Nowhere built in: `MaxDeliver` stops, `Term` drops | A queue, plus a delivery limit as a safety net |
| Crashed consumer's messages | Redelivered after the 30 s `AckWait` | Back in the queue when the connection drops |
| Keeping old events | Yes: 7 days in the stream, replayable | No: an acked message is gone |
| Another thing to run | No, NATS was already there | Yes: a broker to run, watch, back up and upgrade |

The last two rows matter most. RabbitMQ **forgets** a message once every queue has acked it, so you can't replay last week's events into a new consumer. And it's a new piece of infrastructure, with its own failure modes, for a business that sells rice. Whether that trade is worth it is [[backend/frameworks/net-http/07-more-than-one-service/067-message-brokers-2|Message Brokers 2]]' decision.

## The Go in this lesson
<!-- bite: a3f9d551-f52a-46bb-b2b2-68e0e6d4c0c1 -->

1. **A sentinel error, `bus.ErrPermanent`**: handlers wrap it with `%w`; the subscriber asks `errors.Is(err, bus.ErrPermanent)`. One vocabulary for "never again", whichever broker carries the message.
2. **`ch.Confirm(false)` + `ch.NotifyPublish(...)`**: publisher confirms as a channel of answers. Each `PublishWithContext` is matched by one `amqp.Confirmation` — ack means stored, nack means refused.
3. **`amqp.Table`**: AMQP's header map, `map[string]any` under the hood — which is why `x-attempt` comes back as `int64(1)` and has to be converted, not just read.
4. **`ch.Qos(prefetch, 0, false)`**: the broker won't hand one consumer more than `prefetch` unacked messages. A limit on the sender's side of the bulkhead.

## Your project so far
<!-- bite: a6b54e77-d622-4ca3-a706-ffccf30df517 -->

```text
mama-put/
├── go.mod                              ← github.com/rabbitmq/amqp091-go
└── internal/
    ├── bus/                            ← NEW: the one door to any broker
    │   ├── bus.go                      ← Publisher, Subscriber, ErrPermanent
    │   ├── jetstream.go                ← parts 2 and 3's Publish and Consume, moved here
    │   └── rabbitmq.go                 ← NEW: declareQueue, confirms, retry queues, dead letters
    ├── outbox/outbox.go                ← the relay now calls bus.Publisher (WithMsgID inside the adapter)
    └── notifications/
        ├── main (cmd/notifications)    ← EVENT_BUS picks the subscriber
        └── handlers.go                 ← NOT_FOUND etc. return bus.ErrPermanent (as ErrSkip)
```

Only the new and changed files are shown. `EVENT_BUS` stays `jetstream` by default; part 2 explains why.

## Common mistakes
<!-- bite: 717dc9d7-0c5b-4ab8-8a54-37d4f2accdc4 -->

1. **Retrying through the exchange.** Every other queue bound to that key gets the message again. Copy it back to the one queue that failed.
2. **Acking before the retry copy is confirmed.** A crash in between loses the message.
3. **No publisher confirms.** `Publish` returning means "in my buffer", not "stored" — the JetStream ack was doing this job for free.
4. **Retrying permanent failures.** A customer who doesn't exist won't exist in 5 minutes either. Dead-letter it at once.
5. **A dead-letter queue nobody watches.** It fills quietly. Alert when it grows.

## Check your understanding
<!-- bite: e9212fae-5344-4ff1-8e4b-9b8a139381b6 -->

Try each one before you open the answer.

1. <!-- q: mcq id="5c568ac1-7a57-4503-bc59-1d6912808492" -->
   A message fails at 0 s. The retry delays are 10 s, 60 s and 300 s, and every attempt fails instantly. Roughly when is its fourth attempt, and where does it go if that fails too?

   - [x] At about 370 s, then to the dead-letter queue
   - [ ] At about 300 s, then to the dead-letter queue
   - [ ] At about 370 s, then back to retry.10s
   - [ ] At about 70 s, then to the dead-letter queue

   <details><summary>Answer</summary>

   At about 370 s (0 + 10 + 60 + 300), then to the dead-letter queue. Attempt 2 is at about 10 s, attempt 3 at about 70 s, attempt 4 at about 370 s, and there's no delay after the last one.

   </details>

2. <!-- q: open id="181e3c5b-fa6a-43c4-a152-fc980aa32944" -->
   A developer retries a failed `order.ready` message by publishing it to `mama-put.events` again, with routing key `order.ready`. Notifications failed it; the partner-webhooks queue had handled it fine. What goes wrong?

   <details><summary>Answer</summary>

   The exchange routes it to every queue bound to `order.ready`, so the partner-webhooks queue gets a second copy and Okada Riders may get a second webhook (their duplicate check by event id should catch it, but we've made work and risk for nothing). Retries should go back only to the queue that failed, through its retry queues.

   </details>

3. <!-- q: mcq id="db3a964f-c380-4b28-a638-b5d1b6bf2a1c" -->
   `GetContact` answers `NOT_FOUND` for the customer on an `order.paid` event. What should the consumer do with the message?

   - [x] Send it to the dead-letter queue at once
   - [ ] Retry after 10 s, 60 s and 300 s, then dead-letter it
   - [ ] Ack it and forget it
   - [ ] Leave it unacked so it comes back

   <details><summary>Answer</summary>

   Dead-letter it at once. A missing customer is a permanent failure: waiting won't create them. It still goes somewhere a person can look, because a paid order for an unknown customer is a bug worth seeing.

   </details>

4. <!-- q: open id="ffd463e8-dd9f-4d32-83fc-3c2658fa9ac1" -->
   The consumer stores the retry copy, then crashes before it acks the original. What happens to the message, and why is that the right way round?

   <details><summary>Answer</summary>

   The original wasn't acked, so when the connection drops RabbitMQ puts it back in the main queue, and the copy is also waiting in the retry queue: the message will be handled twice. Handlers already skip repeats by event id, so a duplicate is harmless. Acking first and then copying could lose the message entirely if the crash came between the two.

   </details>

5. <!-- q: mcq id="3793b08f-e212-4f76-8fa3-b79019927493" -->
   What does a publisher confirm (`NotifyPublish` answering) guarantee?

   - [x] The broker has stored the message, or the answer is a nack
   - [ ] Every consumer has handled the message
   - [ ] The message is in the publisher's buffer
   - [ ] The outbox rows are marked published

   <details><summary>Answer</summary>

   That the broker has stored it (for a quorum queue, on disk), or the confirmation is a nack. It says nothing about consumers. The relay marks outbox rows published only after `Publish` returns nil, so a lost connection means a resend, never a loss.

   </details>

## Practice
<!-- bite: b7ed9594-8558-42dd-b3d6-c0668c51c310 -->

1. Make `internal/bus` with `Publisher`, `Subscriber` and `ErrPermanent`, and move parts 2 and 3's JetStream code into `bus/jetstream.go` so everything still works with `EVENT_BUS=jetstream`.
2. Start RabbitMQ, write `bus/rabbitmq.go`, and run both services with `EVENT_BUS=rabbitmq`.
3. Make every permanent failure return `bus.ErrPermanent` (as `ErrSkip`): `NOT_FOUND`, a bad template, a bad event.
4. Add the dead-letter look and replay routes to notifications' admin surface.

**Done when** with `EVENT_BUS=rabbitmq`, paying for an order sends one receipt; with the API stopped, the management page shows the message moving through `retry.10s`, `retry.60s` and `retry.300s`, and the receipt arrives once the API is back; an event for a customer that doesn't exist lands in `notifications.events.dead` on its first attempt; and switching back to `EVENT_BUS=jetstream` still works.

## Before moving on
<!-- bite: 84b41303-d9c0-4074-9ef6-82b5abb592ff -->

RabbitMQ gave Mama Put real routing, retries that wait, and dead letters as settings. The handlers didn't change; only the bus did.

But look at what a retry did to order 42 in the picture: its `order.paid` waited six minutes in the retry queues, while its `order.ready`, published later, went straight through. Ada was told her food was ready before she got her receipt. A retry moves a message to the back of the line. For a receipt that's odd but harmless. For anything that has to see events in the order they happened, it's a bug.

**Next:** [[backend/frameworks/net-http/07-more-than-one-service/067-message-brokers-2|Message Brokers 2: Kafka, Order and Choosing]]. Partitions keyed by order id, what keeping order costs, Azure Service Bus compared, and what Mama Put runs.

## Related
<!-- bite: d5de46f9-c6b5-45ba-be6f-6e45948bd895 -->

- [[backend/10-messaging-and-async/03-rabbitmq-1/index|RabbitMQ 1]] and [[backend/10-messaging-and-async/04-rabbitmq-2/index|RabbitMQ 2]]: exchanges, queues, confirms and quorum queues, from the start
- [[backend/10-messaging-and-async/09-dead-letter-queues-2/index|Dead-Letter Queues 2]]: looking after a dead-letter queue
- [[backend/frameworks/net-http/07-more-than-one-service/065-splitting-out-a-microservice-4|Previous: Splitting Out a Microservice 4]]
- [[backend/frameworks/express/07-more-than-one-service/065-message-brokers-1|The same lesson in Express]] — amqplib and `waitForConfirms` instead of amqp091-go

## About this lesson
<!-- bite: 1b7654a9-5c60-4c52-9703-742868e72222 -->

- **Not run yet:** written from the Express version in Go on 2026-12-12, not run. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 66, part 1 of 2 on message brokers, in [[backend/frameworks/net-http/index|net/http]]. Covers a `Publisher`/`Subscriber` interface with a permanent-failure sentinel, Mama Put's events on a RabbitMQ topic exchange with one quorum queue per consumer, publisher confirms in the outbox relay, retry queues at 10 s, 1 min and 5 min that send a message back only to the queue that failed it, dead letters at once for permanent failures and after the last retry for the rest, a delivery limit as a safety net, and what RabbitMQ costs compared with JetStream. Written for Go 1.24 or later, RabbitMQ 4 and `rabbitmq/amqp091-go`.
- **History:** written on 2026-12-12 from [[backend/frameworks/express/07-more-than-one-service/065-message-brokers-1|Message Brokers 1 in Express]], with JetStream — the broker parts 2 and 3 actually use — in Redis Streams' place.
