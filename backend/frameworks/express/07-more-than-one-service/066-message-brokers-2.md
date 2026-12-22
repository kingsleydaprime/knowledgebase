---
id: 38bd0fea-b402-4c8a-9ceb-c337f3e48af3
---

# Message Brokers 2: Kafka, Order and Choosing

**Keeping order means every consumer sees a thing's events in the order they happened: for order 42, `order.paid` before `order.ready` before `order.collected`.**

## Before you start
<!-- bite: e269f76b-c393-478c-9e27-e2653beba86b -->

You should have the `bus/` workspace and the RabbitMQ publisher and subscriber from [[backend/frameworks/express/07-more-than-one-service/065-message-brokers-1|Message Brokers 1]].

This lesson applies Kafka and Azure Service Bus to Mama Put. If partitions, offsets and consumer groups are new, read the core's [[backend/10-messaging-and-async/05-kafka-1/index|Kafka 1]], [[backend/10-messaging-and-async/06-kafka-2/index|Kafka 2]] and [[backend/10-messaging-and-async/07-azure-service-bus/index|Azure Service Bus]] first.

After this lesson you will be able to:

1. Say when the order of events matters, and why retries and parallel consumers break it.
2. Keep each order's events in order with Kafka partitions keyed by order id.
3. Explain what keeping order costs when one message keeps failing.
4. Compare Redis Streams, RabbitMQ, Kafka and Azure Service Bus, and choose one for a real system.

## What keeping order means
<!-- bite: f9342336-aaa8-4d4e-b95e-fe15773ebc62 -->

Part 1's retries told Ada her food was ready before they sent her receipt. Two copies of a consumer can do the same thing without any retry at all. So how do you keep one order's events in order, what does that cost, and which broker should Mama Put actually run? **No broker can keep every event in order while many consumers work in parallel, so the useful promise is narrower: events with the same key, here the same order id, stay in order, and events of different orders don't wait for each other.** Kafka makes that promise with partitions.

This is part 2 of 2 on message brokers. Part 1 put Mama Put on RabbitMQ. This part sees order break, keeps it with Kafka, compares Azure Service Bus, and decides.

## Where we stopped
<!-- bite: 9f2159b4-5840-41ee-977b-d93e04370f21 -->

Part 1 ended with a retry moving `order.paid` behind `order.ready`. You don't even need a retry to get there. Two copies of notifications, one queue:

1. 12:40:00.000: the relay publishes `order.paid` for order 42. Copy 1 takes it, and calls `GetContact`, which takes 300 ms today.
2. 12:40:00.100: the cook taps "ready" (it's a quick order). `order.ready` for order 42 is published. Copy 2 takes it and plans the "ready" text in 20 ms.
3. 12:40:00.300: copy 1 finally plans the receipt.

Ada gets "your food is ready" before "thank you, here's your receipt". Each copy handled its message correctly; together they handled them out of order.

For notifications this is a little embarrassing. For a consumer that **keeps state**, like the kitchen screen CQRS 1 and 2 will build, it's a real bug: apply `order.collected` and then a late `order.ready`, and a collected order is back on the kitchen screen, waiting for nobody.

## Think of it like this
<!-- bite: 68b56b71-43d3-4167-9ffa-93f437c70e73 -->

Back to the motor park. Instead of one bus per route, the park now has **six lanes**, and a rule: every passenger is put in a lane by their family name. All the Okafors go in lane 3, always. Each lane has one conductor, who loads passengers strictly in the order they arrived.

So the Okafor family always boards in the order they came. The Adeyemis, in lane 5, board in their own order, at the same time. Six lanes, six conductors working in parallel, and every family kept together.

But if the first Okafor in lane 3 has lost his ticket, the conductor can't skip him without breaking the rule. Everyone behind him in lane 3 waits, Okafors and every other family that happens to be in lane 3. The other five lanes carry on.

**Where the picture stops working.** In Kafka, the passengers aren't removed when they board. The lane is a log: it keeps everyone who passed through for days, and a new conductor can start again from the beginning.

## Terms used in this lesson
<!-- bite: 5ca08afe-e95c-4531-999e-ecf5334594f3 -->

1. **Topic**: This is Kafka's name for a stream of events, such as `mama-put.orders`. It's split into partitions.
2. **Partition**: This is one ordered log inside a topic. Events in a partition keep their order; events in different partitions don't wait for each other.
3. **Key**: This is the value Kafka hashes to choose a partition. Same key, same partition, every time. Mama Put's key is the order id.
4. **Offset**: This is an event's position in its partition: 0, 1, 2 and on. A consumer group remembers, per partition, the offset it has finished.
5. **Head-of-line blocking**: This is when one stuck message holds up every message behind it in the same line.

## Step 1: Kafka locally
<!-- bite: 170c9556-58b5-4630-905c-6a8a468478a7 -->

Kafka 4 runs without ZooKeeper, as a single container for development:

```bash
docker run -d --name mama-put-kafka -p 9092:9092 apache/kafka:4.1.0
```

Then `npm install kafkajs -w bus`, the same client the core uses. Create the topic once, from a small script in `bus/scripts/create-topics.ts`:

```ts
const admin = kafka.admin();
await admin.connect();
await admin.createTopics({
  topics: [{
    topic: "mama-put.orders",
    numPartitions: 6,
    replicationFactor: 1,                                // 3 in production, across three brokers
    configEntries: [{ name: "retention.ms", value: String(7 * 24 * 60 * 60 * 1000) }],   // keep 7 days
  }],
});
```

**Six partitions** means at most six copies of a consumer can work in parallel, which is plenty for Mama Put and easy to raise later. (Raising it later moves keys between partitions, so for a while one order's events can be in two partitions. Pick a number with room to grow.)

## Step 2: publishing with a key
<!-- bite: 11dd7df5-741d-4746-a44b-b91a70a29ad2 -->

`bus/kafka.ts`:

```ts
import { Kafka, Partitioners } from "kafkajs";

export async function createKafkaPublisher(brokers: string[]): Promise<Publisher> {
  const kafka = new Kafka({ clientId: "mama-put-api", brokers });
  const producer = kafka.producer({
    createPartitioner: Partitioners.DefaultPartitioner,    // murmur2(key) % partitions, as Java does
    idempotent: true,                                       // Kafka drops the producer's own retried duplicates
    maxInFlightRequests: 1,
  });
  await producer.connect();

  return {
    async publish(event, key) {
      await producer.send({
        topic: "mama-put.orders",
        acks: -1,                                           // all in-sync replicas have it: Kafka's confirm
        messages: [{ key, value: JSON.stringify(event), headers: { type: event.type } }],
      });
    },
    async close() { await producer.disconnect(); },
  };
}
```

The relay already calls `publisher.publish(envelope, row.data.orderId)`, which is why part 1 gave `publish` a key. Every event of order 42 is hashed the same way and lands in the same partition. Which one doesn't matter; that it's always the same one does.

`acks: -1` is Kafka's publisher confirm: `send` resolves only once every in-sync copy of the partition has the event. The relay marks rows published after that, exactly as with RabbitMQ.

One more thing the relay must do for order to survive: it reads the outbox `ORDER BY occurred_at` and publishes one at a time. If it published a batch in parallel, two events of order 42 could reach Kafka in either order, and the partition would faithfully keep the wrong one.

## Step 2: consuming, one partition at a time
<!-- bite: a4e3be08-c0e0-48e1-b1d6-e4e9145c1d1d -->

```ts
export async function createKafkaSubscriber(brokers: string[], groupId: string): Promise<Subscriber> {
  const kafka = new Kafka({ clientId: groupId, brokers });
  const consumer = kafka.consumer({ groupId });
  await consumer.connect();
  await consumer.subscribe({ topic: "mama-put.orders", fromBeginning: false });

  return {
    async run(handle, isStopped) {
      await consumer.run({
        partitionsConsumedConcurrently: 3,           // different partitions in parallel; one partition in order
        eachMessage: async ({ message }) => {
          const event = parseEnvelope(message.value!);
          await handleWithRetries(handle, event);     // the offset is committed only after this resolves
        },
      });
      while (!isStopped()) await sleep(1000);
      await consumer.disconnect();
    },
  };
}
```

Kafka gives each partition to **one** member of the group. Inside a partition, `eachMessage` is called for one message at a time, and the next waits until it resolves. So order 42's `order.ready` can't start until its `order.paid` is finished: the problem from "Where we stopped" is gone.

The group remembers its **offset** per partition, and kafkajs commits it after `eachMessage` resolves. A copy that crashes before the commit hands its partitions to another copy, which starts from the last committed offset, so a few events are handled again. At-least-once, as always, and the handlers skip repeats.

## Seeing partitions and copies
<!-- bite: 315a8a5b-e9df-4cfc-ab09-5d4b3b89fe3f -->

Six partitions, and what happens as copies of notifications come and go.

![The topic mama-put.orders has 6 partitions; every event of order 42 goes to the same partition because the key is the order id; with 2 copies of notifications each gets 3 partitions; with 4 copies they get 2, 2, 1 and 1; with 7 copies one copy gets no partition and sits idle, because a partition is read by only one member of a group](../../../images/ex-kafka-partitions.svg)

## Step 3: what order costs
<!-- bite: be92c8c9-2ba5-4d2a-8b7c-137bc436827b -->

Now the hard part. `GetContact` fails for order 42's `order.paid`. What does the consumer do?

1. **Retry in place.** Keep calling, with Calling Other Services Safely 1's backoff, until it works. Order is kept. But everything behind it **in the same partition** waits: with 6 partitions, about a sixth of all orders get no receipts and no "ready" texts until the API comes back. That's head-of-line blocking.
2. **Skip it, and retry later from somewhere else** (a retry topic, like part 1's retry queues). Nothing waits. But order 42's later events now overtake its `order.paid`, and order is lost for that order, which is what we came here for.

There's no third option that keeps both. So `handleWithRetries` does the honest mix:

```ts
async function handleWithRetries(handle: Handler, event: Envelope) {
  for (let attempt = 1; ; attempt++) {
    try { return await handle(event); }
    catch (err) {
      if (err instanceof PermanentError || attempt === 5) {
        await deadLetters.publish(event, err);         // to mama-put.orders.dead, with the error
        return;                                         // then move on: the partition is free again
      }
      await sleep(backoff(attempt));                    // 1, 2, 4, 8 s, with jitter
    }
  }
}
```

Retry in place for about 15 seconds, keeping order through a short blip. After that, dead-letter and move on, because one broken message shouldn't stop a sixth of Mama Put. When an event is dead-lettered, its order's later events may now be applied without it, so the dead-letter alert must say which **order** is affected, and a person fixes that order.

## Seeing a stuck message
<!-- bite: b6cab06f-81a9-4254-a62e-97e808c80de1 -->

One failing `order.paid` in partition 2, and what it does to the orders behind it.

![Partition 2 holds order 42 paid, order 48 paid and order 42 ready; order 42's paid event fails; retrying in place keeps order 42's events in order but makes order 48 wait too; after 5 tries in about 15 seconds it is dead-lettered and orders 48 and 42 ready go through; partitions 0, 1, 3, 4 and 5 never waited](../../../images/ex-kafka-blocking.svg)

## Step 3: replay
<!-- bite: d139a28a-37d3-41e0-99ed-adf701eff539 -->

One thing Kafka does that RabbitMQ can't: it **keeps** events after they're read, for the 7 days we set. So a brand-new consumer group can start from the beginning and see a week of history, and an existing group can be wound back:

```bash
# Move the notifications group back to 10:00 this morning (the group must be stopped)
docker exec mama-put-kafka /opt/kafka/bin/kafka-consumer-groups.sh --bootstrap-server localhost:9092 \
  --group notifications --topic mama-put.orders --reset-offsets --to-datetime 2026-12-10T10:00:00.000 --execute
```

That's how you'd rebuild a consumer's state after a bug: fix the code, wind back, let it read again. (Idempotent handlers make this safe: every receipt already sent is skipped by `deliveries`' unique key.) CQRS 1 needs exactly this, and CQRS 2 shows how to get it even without Kafka.

## Step 4: Azure Service Bus, compared
<!-- bite: 8b84185d-03a7-45aa-b75d-f40965ffffe6 -->

Many companies, especially ones already on Azure, use **Azure Service Bus** instead. It's a managed broker: Microsoft runs it, you pay per use. Its ideas map onto what you now know:

1. **Topics and subscriptions** work like RabbitMQ's exchange and queues: publish to the topic `mama-put-events`, and each subscription (`notifications`, `partner-webhooks`) gets its own copy, filtered by rules on the message's properties.
2. **Sessions** keep order per key, like Kafka's partitions. Set `sessionId` to the order id, and Service Bus gives all of order 42's messages, in order, to one receiver at a time. Unlike Kafka, the number of sessions isn't fixed: each order is its own session.
3. **Peek-lock** is its ack: a received message is locked for a time (30 seconds to 5 minutes) and must be completed before the lock ends, or it's given out again.
4. **Dead letters are built in.** Every queue and subscription has a dead-letter sub-queue, and a message delivered more than `MaxDeliveryCount` times (10 by default) moves there by itself.
5. **Duplicate detection**: give each message a `messageId` (our envelope's id), and Service Bus drops a repeat sent within a window you choose.

In code, it would be a third adapter, `bus/service-bus.ts`, with `@azure/service-bus`'s `ServiceBusClient`, `createSender("mama-put-events")` and `createReceiver("mama-put-events", "notifications")`. The handlers wouldn't change.

## Step 5: choosing
<!-- bite: 0ccb76d5-de28-4c65-b63c-1b5245cc097e -->

Everything side by side:

| | Redis Streams | RabbitMQ | Kafka | Azure Service Bus |
|---|---|---|---|---|
| Keeps events after reading | The last ~100,000 | No | Days or forever | No |
| Order per key | Only with one consumer | No (retries reorder) | Yes, per partition | Yes, per session |
| Routing to consumers | Every group reads everything | Bindings and patterns | Every group reads everything | Subscription rules |
| Retries with a pause | Hand-made | Retry queues | Hand-made (retry topics) | Redelivery after the lock ends |
| Dead letters | Hand-made | A queue, plus a delivery limit | Hand-made (a dead topic) | Built in |
| Who runs it | You (already running) | You | You (or a managed service) | Microsoft |
| Best at | Small systems with Redis already | Work queues and routing | Event history, high volume, replay | Teams on Azure who want it managed |

And Mama Put's decision, written down in `DECISIONS.md`:

**Mama Put stays on Redis Streams.** It's already running and backed up for BullMQ; a few thousand events a day is nothing to it; and the outbox in Postgres already keeps every event we ever published, so we don't need Kafka's history. The two problems this lesson found are fixed where they belong instead: handlers that keep state check each event against the order's version (CQRS 1 and 2), and dead letters stay as Splitting Out a Microservice 3 built them.

**We'd switch** to RabbitMQ when several services need different subsets of events with real retry policies; to Kafka when events reach hundreds a second, or several teams want to replay history; to Service Bus if Mama Put moved to Azure. Because of the `bus/` interface, any of those is one adapter and one setting, `EVENT_BUS`, and the adapters for RabbitMQ and Kafka stay in the repository, tested against containers in CI.

That's the real lesson of both parts: the patterns (outbox, envelope, ack after handling, idempotent handlers, dead letters, a key per order) are what you keep. The broker is a choice you can make again.

## The TypeScript in this lesson
<!-- bite: 778ed4a2-66c1-425d-a6b8-db3230e76df1 -->

1. **`message.value!`**: The `!` tells TypeScript "this isn't null here". Kafka allows empty values (used to delete keys); our events never have them, so we promise it. If one ever did, `parseEnvelope` would throw `PermanentError`.
2. **`for (let attempt = 1; ; attempt++)`**: A `for` loop with no condition runs until something inside it `return`s or throws.
3. **`partitionsConsumedConcurrently: 3`**: An option object's property; kafkajs reads it to handle up to 3 partitions at once in one copy, still one message at a time per partition.

## Your project so far
<!-- bite: f7c0e409-d083-4bab-9e76-c5cd0d431ef1 -->

```text
mama-put/
├── DECISIONS.md                      ← stays on Redis Streams, and when we'd switch
└── bus/
    ├── bus.ts · redis.ts · rabbitmq.ts
    ├── kafka.ts                      ← NEW: keyed publisher (acks -1), subscriber, retries in place then dead letters
    ├── scripts/create-topics.ts      ← NEW: mama-put.orders, 6 partitions, 7 days
    └── *.test.ts                     ← NEW: each adapter against its own container
```

Only the new and changed files are shown. Nothing in `api/` or `notifications/` changed: `EVENT_BUS=kafka` is enough to try it.

## Common mistakes
<!-- bite: 2191ab59-0188-4a6d-bd59-a091ce487372 -->

1. **Expecting order across everything.** Only events with the same key keep their order. Choose the key that matters: here, the order id.
2. **Publishing a batch in parallel.** Two events of one order can reach the broker in either order, and the broker keeps whichever came first.
3. **Retrying in place forever.** One broken message stops its whole partition. Give up after a short while, dead-letter, and say which order is affected.
4. **More consumers than partitions.** The extras get nothing and sit idle.
5. **Choosing a broker by fashion.** Write down what you need (history? routing? order? who runs it?) and choose by that.

## Check your understanding
<!-- bite: 6b0d521d-f18c-4427-a660-d0fc7d396519 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3fe643d8" -->
   A Kafka topic has 6 partitions. A consumer group has 4 copies. How are the partitions shared?

   - [x] 2, 2, 1 and 1
   - [ ] 1, 1, 1 and 1, with 2 partitions unread
   - [ ] 6 each: every copy reads every partition
   - [ ] 3, 3, 0 and 0

   <details><summary>Answer</summary>

   2, 2, 1 and 1. Every partition is given to exactly one member of the group, and the 6 are spread as evenly as they can be over 4 copies.

   </details>

2. <!-- q: mcq id="5a747971" -->
   The same topic, but now the group has 8 copies. How many copies get no partition at all?

   - [x] 2
   - [ ] 0
   - [ ] 1
   - [ ] 8

   <details><summary>Answer</summary>

   2. Only 6 partitions exist, and each goes to one member, so 6 copies get one each and 2 sit idle until a copy leaves.

   </details>

3. <!-- q: open id="7940ba20" -->
   Two copies of notifications share one RabbitMQ queue. Order 42's `order.paid` goes to copy 1, which is slow; its `order.ready` goes to copy 2, which is fast. Why does Kafka with the key set to the order id stop the "ready" text going first?

   <details><summary>Answer</summary>

   With the order id as key, both events land in the same partition, and a partition is read by one member of the group, one message at a time. So the member handling order 42 can't start `order.ready` until it has finished `order.paid`.

   </details>

4. <!-- q: open id="435539e7" -->
   `order.paid` for order 42 keeps failing in partition 2. Describe what happens to order 48, whose events are also in partition 2, under "retry in place forever", and under the lesson's "about 15 seconds, then dead-letter".

   <details><summary>Answer</summary>

   Retrying forever, order 48 waits as long as order 42's event keeps failing, possibly until a person fixes it: head-of-line blocking. With the lesson's rule, order 48 waits about 15 seconds; then 42's event is dead-lettered with the order named in the alert, and 48 (and 42's later events) go through.

   </details>

5. <!-- q: mcq id="1cf6f729" -->
   Which of these does Kafka do that RabbitMQ does not?

   - [x] Keep events after they're read, so a group can be wound back and read them again
   - [ ] Route each event only to the queues that asked for its type
   - [ ] Confirm to the publisher that an event is stored
   - [ ] Let several consumers share the work

   <details><summary>Answer</summary>

   Keep events after they're read. RabbitMQ removes a message once it's acked; Kafka keeps it for the retention time, so offsets can be reset and history replayed. Both confirm publishes and share work, and routing by type is RabbitMQ's strength.

   </details>

6. <!-- q: open id="ca7a7e7c" -->
   Give two reasons from the lesson why Mama Put stays on Redis Streams, and one change that would make Kafka the better choice.

   <details><summary>Answer</summary>

   Any two of: Redis is already running and backed up for BullMQ; a few thousand events a day is tiny; the outbox in Postgres already keeps every event, so Kafka's history isn't needed; order is handled by version checks where state is kept. Kafka would win at hundreds of events a second, or when several teams want to replay history.

   </details>

## Practice
<!-- bite: b53f797e-7893-4aa5-a803-3e67a2d289c4 -->

1. Start Kafka, create the topic, and write `bus/kafka.ts` with the keyed publisher and the subscriber.
2. Make the relay publish strictly one row at a time in `occurred_at` order when `EVENT_BUS=kafka`.
3. Write `handleWithRetries` and a dead topic, and test it with a handler that fails 3 times (kept in order) and one that always fails (dead-lettered after 5).
4. Run notifications with 2 copies, then 7, and look at the partition assignment with `kafka-consumer-groups.sh --describe`.
5. Write `DECISIONS.md`'s entry in your own words.

**Done when** 1,000 test events across 50 orders, with a random slow handler and 2 copies, are handled in order for every order; a seventh copy shows no partitions in `--describe`; and winding the group back an hour re-reads the events without sending a single second receipt.

## Before moving on
<!-- bite: bd14de83-fcc9-4813-9688-b4d984dfeb72 -->

Mama Put's events now sit behind an interface that RabbitMQ, Kafka or Redis can fill, and you know what each one costs. The handlers never changed.

They do have one weak spot left, and it isn't the broker. Notifications calls `GetContact` and `GetDish` on the API for every message. What happens when the API is slow, or restarting, or overloaded? Right now notifications waits, retries in a tight loop, and piles more load onto an API that's already struggling. And anything on the internal network can call `GetContact` and read customers' details. Calling other services *safely* is a skill of its own: deadlines, careful retries, circuit breakers, and proving who's calling.

**Next:** [[backend/frameworks/express/07-more-than-one-service/067-calling-services-safely-1|Calling Other Services Safely 1: Deadlines and Retries]]. Deadlines on every call, retries that back off, and a budget so retries can't pile up.

## Related
<!-- bite: cb7a5dfd-0901-43b1-a4e6-d59922ee0f65 -->

- [[backend/10-messaging-and-async/05-kafka-1/index|Kafka 1]] and [[backend/10-messaging-and-async/06-kafka-2/index|Kafka 2]]: partitions, keys, offsets and consumer groups, from the start
- [[backend/10-messaging-and-async/07-azure-service-bus/index|Azure Service Bus]]: sessions, peek-lock and dead-letter sub-queues
- [[backend/frameworks/express/07-more-than-one-service/065-message-brokers-1|Previous: Message Brokers 1]]

## About this lesson
<!-- bite: ab6b2316-91c3-44dc-ab28-c9c47fc58b6b -->

**Level:** Advanced. Lesson 66, part 2 of 2 on message brokers, in [[backend/frameworks/express/index|Express]]. Covers why parallel consumers and retries reorder events, a Kafka topic with 6 partitions keyed by order id, `acks: -1` and an idempotent producer, one partition per group member, retrying in place for a short while before dead-lettering to stop head-of-line blocking, winding a group back to replay, Azure Service Bus's topics, sessions, peek-lock and dead letters compared, and choosing a broker, with Mama Put staying on Redis Streams behind the `bus/` interface. Added on 2026-12-10 as one of the missing Mama Put steps. Written against Kafka 4.1, kafkajs 2 and RabbitMQ 4; not run yet (see the subject's live-run list).
