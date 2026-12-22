---
id: c5d594be-3940-4968-86a9-8a628075a854
---

# Message Brokers 2: Kafka, Order and Choosing

**Keeping order means every consumer sees a thing's events in the order they happened: for order 42, `order.paid` before `order.ready` before `order.collected`.**

## Before you start
<!-- bite: 5dbe3826-8d08-417c-af9b-d2365422f950 -->

You should have the `internal/bus` package and the RabbitMQ publisher and subscriber from [[backend/frameworks/net-http/07-more-than-one-service/066-message-brokers-1|Message Brokers 1]].

This lesson applies Kafka and Azure Service Bus to Mama Put. If partitions, offsets and consumer groups are new, read the core's [[backend/10-messaging-and-async/05-kafka-1/index|Kafka 1]], [[backend/10-messaging-and-async/06-kafka-2/index|Kafka 2]] and [[backend/10-messaging-and-async/07-azure-service-bus/index|Azure Service Bus]] first.

After this lesson you will be able to:

1. Say when the order of events matters, and why retries and parallel consumers break it.
2. Keep each order's events in order with Kafka partitions keyed by order id.
3. Explain what keeping order costs when one message keeps failing.
4. Compare JetStream, RabbitMQ, Kafka and Azure Service Bus, and choose one for a real system.

## What keeping order means
<!-- bite: 607bf229-e3b2-4f2c-b27e-51acf2ef452d -->

Part 1's retries told Ada her food was ready before they sent her receipt. Two copies of a consumer can do the same thing without any retry at all. So how do you keep one order's events in order, what does that cost, and which broker should Mama Put actually run? **No broker can keep every event in order while many consumers work in parallel, so the useful promise is narrower: events with the same key, here the same order id, stay in order, and events of different orders don't wait for each other.** Kafka makes that promise with partitions.

This is part 2 of 2 on message brokers. Part 1 put Mama Put on RabbitMQ. This part sees order break, keeps it with Kafka, compares Azure Service Bus, and decides.

## Where we stopped
<!-- bite: 814f913f-4733-4f75-a6ef-c13a4b0ecc89 -->

Part 1 ended with a retry moving `order.paid` behind `order.ready`. You don't even need a retry to get there. Two copies of notifications sharing one durable consumer (or one RabbitMQ queue — the shape is the same):

1. 12:40:00.000: the relay publishes `order.paid` for order 42. Copy 1 takes it, and calls `GetContact`, which takes 300 ms today.
2. 12:40:00.100: the cook taps "ready" (it's a quick order). `order.ready` for order 42 is published. Copy 2 takes it and plans the "ready" text in 20 ms.
3. 12:40:00.300: copy 1 finally plans the receipt.

Ada gets "your food is ready" before "thank you, here's your receipt". Each copy handled its message correctly; together they handled them out of order.

For notifications this is a little embarrassing. For a consumer that **keeps state**, like the kitchen screen [[backend/frameworks/net-http/07-more-than-one-service/074-cqrs-1|CQRS 1]] and [[backend/frameworks/net-http/07-more-than-one-service/075-cqrs-2|CQRS 2]] will build, it's a real bug: apply `order.collected` and then a late `order.ready`, and a collected order is back on the kitchen screen, waiting for nobody.

## Think of it like this
<!-- bite: 2245b7e7-08df-4ab6-aa7c-ed3727187113 -->

Back to the motor park. Instead of one bus per route, the park now has **six lanes**, and a rule: every passenger is put in a lane by their family name. All the Okafors go in lane 3, always. Each lane has one conductor, who loads passengers strictly in the order they arrived.

So the Okafor family always boards in the order they came. The Adeyemis, in lane 5, board in their own order, at the same time. Six lanes, six conductors working in parallel, and every family kept together.

But if the first Okafor in lane 3 has lost his ticket, the conductor can't skip him without breaking the rule. Everyone behind him in lane 3 waits, Okafors and every other family that happens to be in lane 3. The other five lanes carry on.

**Where the picture stops working.** In Kafka, the passengers aren't removed when they board. The lane is a log: it keeps everyone who passed through for days, and a new conductor can start again from the beginning.

## Terms used in this lesson
<!-- bite: e6b94040-00cf-4e1a-824b-5da91541a66c -->

1. **Topic**: This is Kafka's name for a stream of events, such as `mama-put.orders`. It's split into partitions.
2. **Partition**: This is one ordered log inside a topic. Events in a partition keep their order; events in different partitions don't wait for each other.
3. **Key**: This is the value Kafka hashes to choose a partition. Same key, same partition, every time. Mama Put's key is the order id.
4. **Offset**: This is an event's position in its partition: 0, 1, 2 and on. A consumer group remembers, per partition, the offset it has finished.
5. **Head-of-line blocking**: This is when one stuck message holds up every message behind it in the same line.

## Step 1: Kafka locally
<!-- bite: 110777c1-8f25-4640-84ab-54281fe0c127 -->

Kafka 4 runs without ZooKeeper, as a single container for development:

```bash
docker run -d --name mamaput-kafka -p 9092:9092 apache/kafka:4.1.0
```

Then the Go client, in the `mama-put` folder: `go get github.com/segmentio/kafka-go`. Create the topic once (kafka-go has no admin client worth using here, so the container's own tool does it):

```bash
docker exec mamaput-kafka kafka-topics.sh --bootstrap-server localhost:9092 \
  --create --topic mama-put.orders --partitions 6 --replication-factor 1 \
  --config retention.ms=604800000    # keep 7 days
```

**Six partitions** means at most six copies of a consumer can work in parallel, which is plenty for Mama Put and easy to raise later. (Raising it later moves keys between partitions, so for a while one order's events can be in two partitions. Pick a number with room to grow.)

## Step 2: publishing with a key
<!-- bite: af344bc8-94ea-42cc-9331-64c0738f4028 -->

`bus/kafka.go`, say:

```go
func NewKafkaPublisher(brokers []string) *kafka.Writer {
	return &kafka.Writer{
		Addr:         kafka.TCP(brokers...),
		Topic:        "mama-put.orders",
		Balancer:     &kafka.Hash{},      // same key -> same partition, every time
		RequiredAcks: kafka.RequireAll,  // every in-sync replica has it: Kafka's confirm
		MaxAttempts:  3,                 // producer-side retries of a write that never landed
	}
}

func (p *kafkaPublisher) Publish(ctx context.Context, e events.Envelope, key string) error {
	b, err := json.Marshal(e)
	if err != nil {
		return err
	}
	return p.w.WriteMessages(ctx, kafka.Message{
		Key:   []byte(key),
		Value: b,
		Headers: []kafka.Header{
			{Key: "type", Value: []byte(e.Type)},
			{Key: "event-id", Value: []byte(e.ID)},
		},
	})
}

func (p *kafkaPublisher) Close() error { return p.w.Close() }
```

The relay already calls `publisher.Publish(ctx, envelope, row.data.orderId)`, which is why part 1 gave `Publish` a key. Every event of order 42 is hashed the same way and lands in the same partition. Which one doesn't matter; that it's always the same one does.

`RequiredAcks: kafka.RequireAll` is Kafka's publisher confirm: `WriteMessages` returns only once every in-sync copy of the partition has the event. The relay marks rows published after that, exactly as with RabbitMQ and JetStream.

One more thing the relay must do for order to survive: it reads the outbox `ORDER BY occurred_at` and publishes one at a time. If it published a batch in parallel, two events of order 42 could reach Kafka in either order, and the partition would faithfully keep the wrong one.

## Step 2: consuming, one partition at a time
<!-- bite: 2e5a99fb-c1e3-48b1-af90-79f68ca5bd24 -->

```go
func (s *kafkaSubscriber) Run(ctx context.Context, handle func(context.Context, events.Envelope) error) error {
	r := kafka.NewReader(kafka.ReaderConfig{
		Brokers:     s.brokers,
		Topic:       "mama-put.orders",
		GroupID:     s.group,              // "notifications", "api-partner-webhooks", ...
		StartOffset: kafka.LastOffset,     // a new group starts at the end, like DeliverNew
	})
	defer r.Close()
	for {
		m, err := r.FetchMessage(ctx)
		if err != nil {
			if errors.Is(err, context.Canceled) {
				return nil
			}
			return err
		}
		e, err := parseEnvelope(m.Value)
		if err == nil {
			err = handleWithRetries(ctx, s.dead, handle, e) // the offset commits only after this
		}
		if err != nil && errors.Is(err, bus.ErrPermanent) {
			// parseEnvelope said never: dead-letter it here, then commit past it
			_ = s.dead.Publish(ctx, e, string(m.Key))
		}
		if err := r.CommitMessages(ctx, m); err != nil {
			return err
		}
	}
}
```

Kafka gives each partition to **one** member of the group. This copy's loop handles one `FetchMessage` at a time and commits its offset before fetching the next, so within a partition nothing overtakes anything else: order 42's `order.ready` can't start until its `order.paid` is finished, because both are in the same partition and the same loop reads them in offset order. The problem from "Where we stopped" is gone.

The group remembers its **offset** per partition. A copy that crashes before `CommitMessages` hands its partitions to another copy, which starts from the last committed offset, so a few events are handled again. At-least-once, as always, and the handlers skip repeats.

## Seeing partitions and copies
<!-- bite: b9635693-da29-42f8-99b3-30c70a9c252a -->

Six partitions, and what happens as copies of notifications come and go.

![The topic mama-put.orders has 6 partitions; every event of order 42 goes to the same partition because the key is the order id; with 2 copies of notifications each gets 3 partitions; with 4 copies they get 2, 2, 1 and 1; with 7 copies one copy gets no partition and sits idle, because a partition is read by only one member of a group](../../../images/nh-kafka-partitions.svg)

## Step 3: what order costs
<!-- bite: 6e039721-e3ad-463f-902b-9fb274737e3b -->

Now the hard part. `GetContact` fails for order 42's `order.paid`. What does the consumer do?

1. **Retry in place.** Keep calling, with [[backend/frameworks/net-http/07-more-than-one-service/068-calling-services-safely-1|Calling Other Services Safely 1]]' backoff, until it works. Order is kept. But everything behind it **in the same partition** waits: with 6 partitions, about a sixth of all orders get no receipts and no "ready" texts until the API comes back. That's head-of-line blocking.
2. **Skip it, and retry later from somewhere else** (a retry topic, like part 1's retry queues). Nothing waits. But order 42's later events now overtake its `order.paid`, and order is lost for that order, which is what we came here for.

There's no third option that keeps both. So `handleWithRetries` does the honest mix:

```go
func handleWithRetries(ctx context.Context, dead *kafka.Writer,
	handle func(context.Context, events.Envelope) error, e events.Envelope) error {
	var err error
	for attempt := 1; attempt <= 5; attempt++ {
		if err = handle(ctx, e); err == nil {
			return nil
		}
		if errors.Is(err, bus.ErrPermanent) {
			break // never going to work: dead-letter below, at once
		}
		if attempt < 5 {
			wait(ctx, backoff(attempt)) // 1 s, 2 s, 4 s, 8 s, each plus jitter
		}
	}
	// Dead-letter it, with the error and the order id in headers, then commit past it:
	// the partition moves, and the alert names the order.
	return publishDead(ctx, dead, e, err)
}
```

Retry in place for about 15 seconds, keeping order through a short blip. After that, dead-letter and move on, because one broken message shouldn't stop a sixth of Mama Put. When an event is dead-lettered, its order's later events may now be applied without it, so the dead-letter alert must say which **order** is affected, and a person fixes that order.

## Seeing a stuck message
<!-- bite: f2d3155a-e17c-41ff-810f-78d100731053 -->

One failing `order.paid` in partition 2, and what it does to the orders behind it.

![Partition 2 holds order 42 paid, order 48 paid and order 42 ready; order 42's paid event fails; retrying in place keeps order 42's events in order but makes order 48 wait too; after 5 tries in about 15 seconds it is dead-lettered and orders 48 and 42 ready go through; partitions 0, 1, 3, 4 and 5 never waited](../../../images/nh-kafka-blocking.svg)

## Step 3: replay
<!-- bite: ce30306f-60d9-4746-8f23-70e8279bf9a5 -->

One thing Kafka does that RabbitMQ can't: it **keeps** events after they're read, for the 7 days we set. So a brand-new consumer group can start from the last offset and see new events only — or be wound back:

```bash
# Move the notifications group back to 10:00 this morning (the group must be stopped)
docker exec mamaput-kafka kafka-consumer-groups.sh --bootstrap-server localhost:9092 \
  --group notifications --topic mama-put.orders --reset-offsets --to-datetime 2026-12-10T10:00:00.000 --execute
```

That's how you'd rebuild a consumer's state after a bug: fix the code, wind back, let it read again. (Idempotent handlers make this safe: every receipt already sent is skipped by `sent_notifications`' primary key.) [[backend/frameworks/net-http/07-more-than-one-service/074-cqrs-1|CQRS 1]] needs exactly this ability, and [[backend/frameworks/net-http/07-more-than-one-service/075-cqrs-2|CQRS 2]] shows how to get it even without Kafka — in Mama Put's case, from the outbox itself.

## Step 4: Azure Service Bus, compared
<!-- bite: a7edab0e-e7be-4416-8c8f-c32863bab4e3 -->

Many companies, especially ones already on Azure, use **Azure Service Bus** instead. It's a managed broker: Microsoft runs it, you pay per use. Its ideas map onto what you now know:

1. **Topics and subscriptions** work like RabbitMQ's exchange and queues: publish to the topic `mama-put-events`, and each subscription (`notifications`, `partner-webhooks`) gets its own copy, filtered by rules on the message's properties.
2. **Sessions** keep order per key, like Kafka's partitions. Set `sessionId` to the order id, and Service Bus gives all of order 42's messages, in order, to one receiver at a time. Unlike Kafka, the number of sessions isn't fixed: each order is its own session.
3. **Peek-lock** is its ack: a received message is locked for a time (30 seconds to 5 minutes) and must be completed before the lock ends, or it's given out again.
4. **Dead letters are built in.** Every queue and subscription has a dead-letter sub-queue, and a message delivered more than `MaxDeliveryCount` times (10 by default) moves there by itself.
5. **Duplicate detection**: give each message a `messageId` (our envelope's id), and Service Bus drops a repeat sent within a window you choose.

In code, it would be a third adapter, `bus/servicebus.go`, with the Azure SDK for Go's `azservicebus` client: `NewClient`, `NewSender(topic, nil)`, `NewReceiver(topic, subscription, nil)`. The handlers wouldn't change.

## Step 5: choosing
<!-- bite: 3eded2fc-b67c-4ae7-b03d-c00884110a27 -->

Everything side by side:

| | JetStream | RabbitMQ | Kafka | Azure Service Bus |
|---|---|---|---|---|
| Keeps events after reading | 7 days (the stream's `MaxAge`) | No | Days or forever (retention) | No |
| Order per key | Only with one consumer | No (retries reorder) | Yes, per partition | Yes, per session |
| Routing to consumers | Subject filters per consumer | Bindings and patterns | Every group reads everything | Subscription rules |
| Retries with a pause | `NakWithDelay` doubling | Retry queues | Hand-made (in place, then a dead topic) | Redelivery after the lock ends |
| Dead letters | Nowhere built in | A queue, plus a delivery limit | Hand-made (a dead topic) | Built in |
| Who runs it | You (already running) | You | You (or a managed service) | Microsoft |
| Best at | Small systems that need a replayable stream | Work queues and routing | Event history, high volume, replay | Teams on Azure who want it managed |

And Mama Put's decision, written down in `DECISIONS.md`:

**Mama Put stays on JetStream.** It's already running since [[backend/frameworks/net-http/07-more-than-one-service/062-splitting-out-a-microservice-1|Splitting Out a Microservice 1]]; a few thousand events a day is nothing to it; and the outbox in Postgres already keeps every event we ever published, so we don't need Kafka's history. The two problems this lesson found are fixed where they belong instead: handlers that keep state check each event against the order's version ([[backend/frameworks/net-http/07-more-than-one-service/074-cqrs-1|CQRS 1]] and [[backend/frameworks/net-http/07-more-than-one-service/075-cqrs-2|CQRS 2]]), and the retry pauses and dead letters stay as parts 2 and 3 built them (`NakWithDelay`, `MaxDeliver`, `ErrSkip`).

**We'd switch** to RabbitMQ when several services need different subsets of events with real retry policies; to Kafka when events reach hundreds a second, or several teams want to replay history; to Service Bus if Mama Put moved to Azure. Because of the `bus/` interface, any of those is one adapter and one setting, `EVENT_BUS`, and the adapters for RabbitMQ and Kafka stay in the repository, tested against containers in CI.

That's the real lesson of both parts: the patterns (outbox, envelope, ack after handling, idempotent handlers, a key per order) are what you keep. The broker is a choice you can make again.

## The Go in this lesson
<!-- bite: 7092402a-068e-4f48-82a2-6d7da568d85d -->

1. **`kafka.Hash{}` as the `Balancer`**: kafka-go's key-hashing balancer — the same key always lands in the same partition, which is the entire ordering trick. (Its default balancer spreads by count, which would scatter one order across all six.)
2. **`kafka.RequireAll`**: request acks from every in-sync replica before `WriteMessages` returns. `RequireNone` or `RequireOne` would trade the confirm for speed.
3. **`FetchMessage` + `CommitMessages` after handling**: the offset moves only when we say so. Fetch-and-commit-later is peek-lock in Kafka clothes.
4. **`kafka.LastOffset`**: a new group's starting point — the end of the log, the way [[backend/frameworks/net-http/07-more-than-one-service/064-splitting-out-a-microservice-3|Splitting Out a Microservice 3]]' `DeliverNewPolicy` behaves.

## Your project so far
<!-- bite: d000d891-aa6d-42bf-81e7-3bb619bd1191 -->

```text
mama-put/
├── DECISIONS.md                      ← stays on JetStream, and when we'd switch
└── internal/bus/
    ├── bus.go · jetstream.go · rabbitmq.go
    ├── kafka.go                      ← NEW: keyed writer (RequireAll), reader group,
    │                                   retry-in-place then dead topic
    └── *_test.go                     ← NEW: each adapter against its own container
```

Only the new and changed files are shown. Nothing in `internal/orders/` or `internal/notifications/` changed: `EVENT_BUS=kafka` is enough to try it.

## Common mistakes
<!-- bite: 17dc499e-23d2-4b9a-a3df-cabf161da171 -->

1. **Expecting order across everything.** Only events with the same key keep their order. Choose the key that matters: here, the order id.
2. **Publishing a batch in parallel.** Two events of one order can reach the broker in either order, and the broker keeps whichever came first.
3. **Retrying in place forever.** One broken message stops its whole partition. Give up after a short while, dead-letter, and say which order is affected.
4. **More consumers than partitions.** The extras get nothing and sit idle.
5. **Choosing a broker by fashion.** Write down what you need (history? routing? order? who runs it?) and choose by that.

## Check your understanding
<!-- bite: cb0d9f54-94bb-491d-90ed-e66c12400789 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0edf7977-9bcf-4b6f-a9c4-830788349b2d" -->
   A Kafka topic has 6 partitions. A consumer group has 4 copies. How are the partitions shared?

   - [x] 2, 2, 1 and 1
   - [ ] 1, 1, 1 and 1, with 2 partitions unread
   - [ ] 6 each: every copy reads every partition
   - [ ] 3, 3, 0 and 0

   <details><summary>Answer</summary>

   2, 2, 1 and 1. Every partition is given to exactly one member of the group, and the 6 are spread as evenly as they can be over 4 copies.

   </details>

2. <!-- q: mcq id="b9f38a6f-0879-4dc7-85d7-11402ce041b4" -->
   The same topic, but now the group has 8 copies. How many copies get no partition at all?

   - [x] 2
   - [ ] 0
   - [ ] 1
   - [ ] 8

   <details><summary>Answer</summary>

   2. Only 6 partitions exist, and each goes to one member, so 6 copies get one each and 2 sit idle until a copy leaves.

   </details>

3. <!-- q: open id="02f8b5c4-3855-4898-b209-c6d503575419" -->
   Two copies of notifications share one JetStream durable consumer. Order 42's `order.paid` goes to copy 1, which is slow; its `order.ready` goes to copy 2, which is fast. Why does Kafka with the key set to the order id stop the "ready" text going first?

   <details><summary>Answer</summary>

   With the order id as key, both events land in the same partition, and a partition is read by one member of the group, one message at a time (our loop commits each offset before fetching the next). So the member handling order 42 can't start `order.ready` until it has finished `order.paid`.

   </details>

4. <!-- q: open id="3707989d-7220-449e-bf84-f5ebc1afff76" -->
   `order.paid` for order 42 keeps failing in partition 2. Describe what happens to order 48, whose events are also in partition 2, under "retry in place forever", and under the lesson's "about 15 seconds, then dead-letter".

   <details><summary>Answer</summary>

   Retrying forever, order 48 waits as long as order 42's event keeps failing, possibly until a person fixes it: head-of-line blocking. With the lesson's rule, order 48 waits about 15 seconds; then 42's event is dead-lettered with the order named in the alert, and 48 (and 42's later events) go through.

   </details>

5. <!-- q: mcq id="79840ca3-7aea-4f60-8cf9-212e3b4e033d" -->
   Which of these does Kafka do that RabbitMQ does not?

   - [x] Keep events after they're read, so a group can be wound back and read them again
   - [ ] Route each event only to the queues that asked for its type
   - [ ] Confirm to the publisher that an event is stored
   - [ ] Let several consumers share the work

   <details><summary>Answer</summary>

   Keep events after they're read. RabbitMQ removes a message once it's acked; Kafka keeps it for the retention time, so offsets can be reset and history replayed. Both confirm publishes and share work, and routing by type is RabbitMQ's strength. (JetStream also keeps them — seven days, in Mama Put's case — which is part of why it stays.)

   </details>

## Practice
<!-- bite: 9aaec26e-3876-44d8-829b-a263de2c5a0e -->

1. Start Kafka, create the topic, and write `bus/kafka.go` with the keyed writer and the reader loop.
2. Make the relay publish strictly one row at a time in `occurred_at` order when `EVENT_BUS=kafka`.
3. Write `handleWithRetries` and a dead topic, and test it with a handler that fails 3 times (kept in order) and one that always fails (dead-lettered after 5 tries).
4. Run notifications with 2 copies, then 7, and look at the partition assignment with `kafka-consumer-groups.sh --describe`.
5. Write `DECISIONS.md`'s entry in your own words.

**Done when** 1,000 test events across 50 orders, with a random slow handler and 2 copies, are handled in order for every order; a seventh copy shows no partitions in `--describe`; and winding the group back an hour re-reads the events without sending a single second receipt.

## Before moving on
<!-- bite: 3da5c5b0-baa9-4172-9ce6-57208f81b1ac -->

Mama Put's events now sit behind an interface that RabbitMQ, Kafka or JetStream can fill, and you know what each one costs. The handlers never changed.

They do have one weak spot left, and it isn't the broker. Notifications calls `GetContact` and `GetDish` on the API for every message. What happens when the API is slow, or restarting, or overloaded? Right now notifications waits, retries in a tight loop, and piles more load onto an API that's already struggling. And anything on the internal network can call `GetContact` and read customers' details. Calling other services *safely* is a skill of its own: deadlines, careful retries, circuit breakers, and proving who's calling.

**Next:** [[backend/frameworks/net-http/07-more-than-one-service/068-calling-services-safely-1|Calling Other Services Safely 1: Deadlines and Retries]]. Deadlines on every call, retries that back off, and a passing-on of the time that remains.

## Related
<!-- bite: 3d594112-08e0-43e8-b0c0-fb8e52fada1a -->

- [[backend/10-messaging-and-async/05-kafka-1/index|Kafka 1]] and [[backend/10-messaging-and-async/06-kafka-2/index|Kafka 2]]: partitions, keys, offsets and consumer groups, from the start
- [[backend/10-messaging-and-async/07-azure-service-bus/index|Azure Service Bus]]: sessions, peek-lock and dead-letter sub-queues
- [[backend/frameworks/net-http/07-more-than-one-service/066-message-brokers-1|Previous: Message Brokers 1]]
- [[backend/frameworks/express/07-more-than-one-service/066-message-brokers-2|The same lesson in Express]] — kafkajs and `acks: -1`

## About this lesson
<!-- bite: 22015835-b2ce-41ed-a0ab-581aa89e3603 -->

- **Not run yet:** written from the Express version in Go on 2026-12-12, not run. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 67, part 2 of 2 on message brokers, in [[backend/frameworks/net-http/index|net/http]]. Covers why parallel consumers and retries reorder events, a Kafka topic with 6 partitions keyed by order id, `RequireAll` confirms, one partition per group member, retrying in place for a short while before dead-lettering to stop head-of-line blocking, winding a group back to replay, Azure Service Bus's topics, sessions, peek-lock and dead letters compared, and choosing a broker, with Mama Put staying on JetStream behind the `bus/` interface. Written for Go 1.24 or later, Kafka 4.1, `segmentio/kafka-go` and RabbitMQ 4.
- **History:** written on 2026-12-12 from [[backend/frameworks/express/07-more-than-one-service/066-message-brokers-2|Message Brokers 2 in Express]], with JetStream in Redis Streams' place in the decision.
