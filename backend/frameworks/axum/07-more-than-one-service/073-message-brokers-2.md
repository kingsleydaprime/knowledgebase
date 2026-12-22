---
id: d6282d47-33b3-421c-91f9-32799d078034
---

# Message Brokers 2: Kafka, Order and Choosing

**Keeping order means every consumer sees a thing's events in the order they happened: for order 42, `order.paid` before `order.ready` before `order.collected`.**

## Before you start
<!-- bite: 560bfc01-e4c8-436e-864a-f01e0237aaac -->

You should have the `bus` interface in `contracts` and the RabbitMQ publisher from [[backend/frameworks/axum/07-more-than-one-service/072-message-brokers-1|Message Brokers 1]], on top of the JetStream publisher and readers from Splitting Out a Microservice 2 and 3.

This lesson applies Kafka and Azure Service Bus to Mama Put. If partitions, offsets and consumer groups are new, read the core's [[backend/10-messaging-and-async/05-kafka-1/index|Kafka 1]], [[backend/10-messaging-and-async/06-kafka-2/index|Kafka 2]] and [[backend/10-messaging-and-async/07-azure-service-bus/index|Azure Service Bus]] first.

After this lesson you will be able to:

1. Say when the order of events matters, and why retries and parallel consumers break it.
2. Keep each order's events in order with Kafka partitions keyed by order id.
3. Explain what keeping order costs when one message keeps failing.
4. Compare JetStream, RabbitMQ, Kafka and Azure Service Bus, and choose one for a real system.

## What keeping order means
<!-- bite: b8241b91-c7fd-4a26-baee-50c6211a9755 -->

Part 1's retries told Ada her food was ready before they sent her receipt. Two copies of a consumer can do the same thing without any retry at all. So how do you keep one order's events in order, what does that cost, and which broker should Mama Put actually run? **No broker can keep every event in order while many consumers work in parallel, so the useful promise is narrower: events with the same key, here the same order id, stay in order, and events of different orders don't wait for each other.** Kafka makes that promise with partitions.

This is part 2 of 2 on message brokers. Part 1 put Mama Put on RabbitMQ. This part sees order break, keeps it with Kafka, compares Azure Service Bus, and decides.

## Where we stopped
<!-- bite: 585b20ba-3e7b-4744-bc84-f833dd9b8bdd -->

Part 1 ended with a retry moving `order.paid` behind `order.ready`. You don't even need a retry to get there. Two copies of notifications, one queue:

1. 12:40:00.000: the relay publishes `order.paid` for order 42. Copy 1 takes it, and calls `GetContact`, which takes 300 ms today.
2. 12:40:00.100: the cook taps "ready" (it's a quick order). `order.ready` for order 42 is published. Copy 2 takes it and plans the "ready" text in 20 ms.
3. 12:40:00.300: copy 1 finally plans the receipt.

Ada gets "your food is ready" before "thank you, here's your receipt". Each copy handled its message correctly; together they handled them out of order.

For notifications this is a little embarrassing. For a consumer that **keeps state**, like the kitchen screen CQRS 1 and 2 will build, it's a real bug: apply `order.collected` and then a late `order.ready`, and a collected order is back on the kitchen screen, waiting for nobody.

## Think of it like this
<!-- bite: c9f6bcb2-ecc8-4019-850c-e2692acc64af -->

Back to the motor park. Instead of one bus per route, the park now has **six lanes**, and a rule: every passenger is put in a lane by their family name. All the Okafors go in lane 3, always. Each lane has one conductor, who loads passengers strictly in the order they arrived.

So the Okafor family always boards in the order they came. The Adeyemis, in lane 5, board in their own order, at the same time. Six lanes, six conductors working in parallel, and every family kept together.

But if the first Okafor in lane 3 has lost his ticket, the conductor can't skip him without breaking the rule. Everyone behind him in lane 3 waits, Okafors and every other family that happens to be in lane 3. The other five lanes carry on.

**Where the picture stops working.** In Kafka, the passengers aren't removed when they board. The lane is a log: it keeps everyone who passed through for days, and a new conductor can start again from the beginning.

## Terms used in this lesson
<!-- bite: b0831e23-e436-4f24-8d39-0148584b17b4 -->

1. **Topic**: This is Kafka's name for a stream of events, such as `mama-put.orders`. It's split into partitions.
2. **Partition**: This is one ordered log inside a topic. Events in a partition keep their order; events in different partitions don't wait for each other.
3. **Key**: This is the value Kafka hashes to choose a partition. Same key, same partition, every time. Mama Put's key is the order id.
4. **Offset**: This is an event's position in its partition: 0, 1, 2 and on. A consumer group remembers, per partition, the offset it has finished.
5. **Head-of-line blocking**: This is when one stuck message holds up every message behind it in the same line.

## Step 1: Kafka locally
<!-- bite: 09a9e665-d8d4-4081-95a1-051c90192f07 -->

Kafka 4 runs without ZooKeeper, as a single container for development:

```bash
docker run -d --name mamaput-kafka -p 9092:9092 apache/kafka:4.1.0
```

Then `cargo add rdkafka` in the `contracts` crate, the Rust client. Create the topics once, with the CLI Kafka ships:

```bash
docker exec mamaput-kafka /opt/kafka/bin/kafka-topics.sh \
  --bootstrap-server localhost:9092 --create \
  --topic mama-put.orders --partitions 6 --replication-factor 1 \
  --config retention.ms=604800000        # keep 7 days
docker exec mamaput-kafka /opt/kafka/bin/kafka-topics.sh \
  --bootstrap-server localhost:9092 --create \
  --topic mama-put.orders.dead --partitions 1 --replication-factor 1
```

**Six partitions** means at most six copies of a consumer can work in parallel, which is plenty for Mama Put and easy to raise later. (Raising it later moves keys between partitions, so for a while one order's events can be in two partitions. Pick a number with room to grow.) The replication factor is 1 here because this is one container; it is 3 in production, across three brokers.

## Step 2: publishing with a key
<!-- bite: bc154fed-9242-4c68-be38-0f3ab486d778 -->

`contracts/src/bus.rs` gains its third publisher. rdkafka's producer is a blocking client, so the send runs on Tokio's blocking pool — `spawn_blocking` is the same lesson as Background Jobs' photo work: never block a runtime worker on a network call:

```rust
pub struct KafkaPublisher {
    producer: Producer<DefaultProducerContext>,
}

impl KafkaPublisher {
    pub fn new(brokers: &str) -> Result<Self, BusError> {
        let producer: Producer<DefaultProducerContext> = ClientConfig::new()
            .set("bootstrap.servers", brokers)
            .set("message.timeout.ms", "30000")
            .set("acks", "all")                          // every in-sync replica has it: Kafka's confirm
            .set("enable.idempotence", "true")           // Kafka drops the producer's own retried duplicates
            .set("max.in.flight.requests.per.connection", "1")
            .set("partitioner", "murmur2")               // murmur2(key) % partitions, as Java does
            .create()
            .map_err(|e| BusError::Retry(e.to_string()))?;
        Ok(KafkaPublisher { producer })
    }
}

#[async_trait]
impl Publisher for KafkaPublisher {
    async fn publish(&self, event: &Envelope, key: &str) -> Result<(), BusError> {
        let bytes = serde_json::to_vec(event).map_err(|e| BusError::Retry(e.to_string()))?;
        let key = key.to_owned();
        let producer = self.producer.clone();
        tokio::task::spawn_blocking(move || {
            producer
                .send(Record::to(TOPIC).key(&key).value(&bytes)
                      .headers(vec![("type", event.kind.as_str())]),
                      Duration::from_secs(30))
                .map_err(|(e, _)| BusError::Retry(e.to_string()))?;
            Ok(())
        })
        .await
        .map_err(|e| BusError::Retry(e.to_string()))?
    }

    async fn close(&self) -> Result<(), BusError> {
        Ok(())
    }
}
```

The relay already calls `publisher.publish(&envelope, &order_key(&envelope))`, which is why part 1 gave `publish` a key. Every event of order 42 is hashed the same way and lands in the same partition. Which one doesn't matter; that it's always the same one does.

`acks: "all"` is Kafka's publisher confirm: `send` returns only once every in-sync copy of the partition has the event. The relay marks rows published after that, exactly as with RabbitMQ and JetStream.

One more thing the relay must do for order to survive: it reads the outbox `ORDER BY occurred_at` and publishes one at a time — it already does. If it published a batch in parallel, two events of order 42 could reach Kafka in either order, and the partition would faithfully keep the wrong one.

## Step 2: consuming, one partition at a time
<!-- bite: b506a3f0-1149-45a4-99b2-8c2b2b961d9c -->

rdkafka's `StreamConsumer` is async, and gives each partition to one member of the group. A copy reads one message at a time from a partition, and the next message in that partition is not handed out until the handler finishes and the offset is committed:

```rust
/// Reads mama-put.orders for consumer group `group` until `shutdown`.
pub async fn consume_kafka<H, Fut>(
    brokers: &str, group: &str, shutdown: impl Future<Output = ()>, handle: H,
) -> Result<(), BusError>
where
    H: Fn(Envelope) -> Fut,
    Fut: Future<Output = Result<(), Failure>>,
{
    let dead = KafkaPublisher::new(brokers)?; // for dead-lettering; same settings
    let consumer: StreamConsumer<DefaultConsumerContext> = ClientConfig::new()
        .set("bootstrap.servers", brokers)
        .set("group.id", group)
        .set("enable.auto.commit", "false")
        .set("auto.offset.reset", "latest")   // a new group starts at the end, like JetStream's New
        .create()
        .map_err(|e| BusError::Retry(e.to_string()))?;
    consumer.subscribe(&[TOPIC]).map_err(|e| BusError::Retry(e.to_string()))?;
    tokio::pin!(shutdown);
    loop {
        let message = tokio::select! {
            _ = &mut shutdown => return Ok(()),
            got = consumer.recv() => got.map_err(|e| BusError::Retry(e.to_string()))?,
        };
        let event: Envelope = match message.payload() {
            Some(bytes) => match serde_json::from_slice(bytes) {
                Ok(event) => event,
                Err(_) => { consumer.commit_message(&message, CommitMode::Sync).map_err(|e| BusError::Retry(e.to_string()))?; continue; }
            },
            None => continue, // our events always carry a value
        };
        handle_with_retries(&dead, &consumer, &message, event, &handle).await?;
    }
}
```

So order 42's `order.ready` can't start until its `order.paid` is finished: the problem from "Where we stopped" is gone. The group remembers its **offset** per partition, and we commit it only after the handler resolves. A copy that crashes before the commit hands its partitions to another copy, which starts from the last committed offset, so a few events are handled again. At-least-once, as always, and the handlers skip repeats.

## Seeing partitions and copies
<!-- bite: 550e443c-4918-4363-b627-0cd9c5e82880 -->

Six partitions, and what happens as copies of notifications come and go.

![The topic mama-put.orders has 6 partitions; every event of order 42 goes to the same partition because the key is the order id; with 2 copies of notifications each gets 3 partitions; with 4 copies they get 2, 2, 1 and 1; with 7 copies one copy gets no partition and sits idle, because a partition is read by only one member of a group](../../../images/ax-kafka-partitions.svg)

## Step 3: what order costs
<!-- bite: 4b653109-9dcb-44c5-b356-35be55c10624 -->

Now the hard part. `GetContact` fails for order 42's `order.paid`. What does the consumer do?

1. **Retry in place.** Keep calling, with the stream's growing delays, until it works. Order is kept. But everything behind it **in the same partition** waits: with 6 partitions, about a sixth of all orders get no receipts and no "ready" texts until the API comes back. That's head-of-line blocking.
2. **Skip it, and retry later from somewhere else** (a retry topic, like part 1's waiting rooms). Nothing waits. But order 42's later events now overtake its `order.paid`, and order is lost for that order, which is what we came here for.

There's no third option that keeps both. So the Kafka subscriber does the honest mix, reusing Splitting Out a Microservice 3's `retry_delay` (1 s doubling, capped at 2 minutes):

```rust
async fn handle_with_retries<H, Fut>(
    dead: &KafkaPublisher, consumer: &StreamConsumer<DefaultConsumerContext>,
    message: &BorrowedMessage<'_>, event: Envelope, handle: &H,
) -> Result<(), BusError>
where
    H: Fn(Envelope) -> Fut,
    Fut: Future<Output = Result<(), Failure>>,
{
    let mut attempt = 1u32;
    loop {
        match handle(event.clone()).await {
            Ok(()) => {
                consumer.commit_message(message, CommitMode::Sync).map_err(|e| BusError::Retry(e.to_string()))?;
                return Ok(());
            }
            Err(failure) => {
                // Permanent, or about 15 s of tries (1 + 2 + 4 + 8): dead-letter and move on.
                if matches!(failure, Failure::Skip(_)) || attempt >= 5 {
                    dead.publish_to_dead(&event, &failure.to_string())?;
                    consumer.commit_message(message, CommitMode::Sync).map_err(|e| BusError::Retry(e.to_string()))?;
                    return Ok(());
                }
                tokio::time::sleep(retry_delay(i64::from(attempt))).await;
                attempt += 1;
            }
        }
    }
}
```

Retry in place for about 15 seconds, keeping order through a short blip. After that, dead-letter and move on, because one broken message shouldn't stop a sixth of Mama Put. When an event is dead-lettered, its order's later events may now be applied without it, so the dead-letter alert must say which **order** is affected, and a person fixes that order. `publish_to_dead` sends the same envelope to `mama-put.orders.dead` with an `x-error` header naming the last failure.

## Seeing a stuck message
<!-- bite: bceb0d77-37be-49b3-88a1-23095cbd2603 -->

One failing `order.paid` in partition 2, and what it does to the orders behind it.

![Partition 2 holds order 42 paid, order 48 paid and order 42 ready; order 42's paid event fails; retrying in place keeps order 42's events in order but makes order 48 wait too; after 5 tries in about 15 seconds it is dead-lettered and orders 48 and 42 ready go through; partitions 0, 1, 3, 4 and 5 never waited](../../../images/ax-kafka-blocking.svg)

## Step 3: replay
<!-- bite: 2baa6a3f-9658-4475-aced-29fa41186507 -->

One thing Kafka does that RabbitMQ can't: it **keeps** events after they're read, for the 7 days we set. So a brand-new consumer group can start from the beginning and see a week of history, and an existing group can be wound back:

```bash
# Move the notifications group back to 10:00 this morning (the group must be stopped)
docker exec mamaput-kafka /opt/kafka/bin/kafka-consumer-groups.sh --bootstrap-server localhost:9092 \
  --group notifications --topic mama-put.orders --reset-offsets --to-datetime 2026-12-10T10:00:00.000 --execute
```

That's how you'd rebuild a consumer's state after a bug: fix the code, wind back, let it read again. (Idempotent handlers make this safe: every receipt already sent is skipped by `sent_notifications`' primary key.) CQRS 1 needs exactly this, and CQRS 2 shows how to get it even without Kafka.

## Step 4: Azure Service Bus, compared
<!-- bite: af290f17-ebf5-4ee5-9b66-0809f5e8cf9b -->

Many companies, especially ones already on Azure, use **Azure Service Bus** instead. It's a managed broker: Microsoft runs it, you pay per use. Its ideas map onto what you now know:

1. **Topics and subscriptions** work like RabbitMQ's exchange and queues: publish to the topic `mama-put-events`, and each subscription (`notifications`, `partner-webhooks`) gets its own copy, filtered by rules on the message's properties.
2. **Sessions** keep order per key, like Kafka's partitions. Set `sessionId` to the order id, and Service Bus gives all of order 42's messages, in order, to one receiver at a time. Unlike Kafka, the number of sessions isn't fixed: each order is its own session.
3. **Peek-lock** is its ack: a received message is locked for a time (30 seconds to 5 minutes) and must be completed before the lock ends, or it's given out again.
4. **Dead letters are built in.** Every queue and subscription has a dead-letter sub-queue, and a message delivered more than `MaxDeliveryCount` times (10 by default) moves there by itself.
5. **Duplicate detection**: give each message a `messageId` (our envelope's id), and Service Bus drops a repeat sent within a window you choose.

In code, it would be a third and fourth adapter in `bus.rs`, with the Azure SDK's Rust client. The handlers wouldn't change.

## Step 5: choosing
<!-- bite: 39dd362b-4a65-4139-8852-6ba781ec1750 -->

Everything side by side:

| | JetStream | RabbitMQ | Kafka | Azure Service Bus |
|---|---|---|---|---|
| Keeps events after reading | 7 days in the stream, forever in the outbox | No | Days or forever | No |
| Order per key | Only with one consumer | No (retries reorder) | Yes, per partition | Yes, per session |
| Routing to consumers | `filter_subjects` per consumer | Bindings and patterns | Every group reads everything | Subscription rules |
| Retries with a pause | Growing Nak delays, by our code | Waiting rooms | Hand-made (retry in place here) | Redelivery after the lock ends |
| Dead letters | Termed and logged | A queue, plus a delivery limit | Hand-made (a dead topic) | Built in |
| Who runs it | You (already running) | You | You (or a managed service) | Microsoft |
| Best at | Small systems with NATS already | Work queues and routing | Event history, high volume, replay | Teams on Azure who want it managed |

And Mama Put's decision, written down in `DECISIONS.md` at the workspace root:

**Mama Put stays on JetStream.** It's already running since [[backend/frameworks/axum/07-more-than-one-service/068-splitting-out-a-microservice-1|Splitting Out a Microservice 1]]; a few thousand events a day is nothing to it; and the outbox in Postgres already keeps every event we ever published, so we don't need Kafka's history. The two problems this lesson found are fixed where they belong instead: handlers that keep state check each event against the order's version ([[backend/frameworks/axum/07-more-than-one-service/080-cqrs-1|CQRS 1]] and [[backend/frameworks/axum/07-more-than-one-service/081-cqrs-2|CQRS 2]]), and the retry pauses and dead letters stay as parts 2 and 3 built them (`Nak` with delay, `max_deliver`, `Failure::Skip`).

**We'd switch** to RabbitMQ when several services need different subsets of events with real retry policies; to Kafka when events reach hundreds a second, or several teams want to replay history; to Service Bus if Mama Put moved to Azure. Because of the `bus` interface in `contracts`, any of those is one adapter and one setting, `EVENT_BUS`, and the adapters for RabbitMQ and Kafka stay in the repository, tested against containers in CI.

That's the real lesson of both parts: the patterns (outbox, envelope, ack after handling, idempotent handlers, dead letters, a key per order) are what you keep. The broker is a choice you can make again.

## The Rust in this lesson
<!-- bite: ba4db517-bd9b-4053-8825-76087ff1714a -->

1. **`spawn_blocking` around rdkafka's `send`**: rdkafka's producer API blocks the calling thread until delivery, and a blocked Tokio worker stalls every task on it. The send moves to the blocking pool; the async handler above it just awaits the join.
2. **`event.clone()` in the retry loop**: `Envelope` derives `Clone`, and the loop may handle the same event five times. Cloning a few hundred bytes of JSON is cheaper than reading the message again — and Kafka keeps the message until we commit anyway.
3. **`consumer.recv().await` in a `tokio::select!`**: `StreamConsumer` is async, so shutdown races the next message exactly as in `stream::consume`. A message fetched but not handled when shutdown wins is simply not committed, and the group rebalances it to a living copy.
4. **`CommitMode::Sync`**: the commit is a network round trip modelled as a blocking call — small enough to make inline here, and it must finish before the next message in this partition starts.

## Your project so far
<!-- bite: 98873d04-6423-45e7-acf8-6cf65fee9d21 -->

```text
mama-put/
├── DECISIONS.md                      ← stays on JetStream, and when we'd switch
└── contracts/
    ├── Cargo.toml                    ← rdkafka
    └── src/
        └── bus.rs                    ← KafkaPublisher (acks all, idempotent, murmur2 by key),
                                         consume_kafka (one message per partition at a time,
                                         offsets committed after handling), handle_with_retries,
                                         dead topic mama-put.orders.dead
```

Only the new and changed files are shown. Nothing in the API's or notifications' handlers changed: `EVENT_BUS=kafka` is enough to try it.

## Common mistakes
<!-- bite: 6f20966c-c42a-4430-9349-e0cd945d034c -->

1. **Expecting order across everything.** Only events with the same key keep their order. Choose the key that matters: here, the order id.
2. **Publishing a batch in parallel.** Two events of one order can reach the broker in either order, and the broker keeps whichever came first.
3. **Retrying in place forever.** One broken message stops its whole partition. Give up after a short while, dead-letter, and say which order is affected.
4. **More consumers than partitions.** The extras get nothing and sit idle.
5. **Choosing a broker by fashion.** Write down what you need (history? routing? order? who runs it?) and choose by that.

## Check your understanding
<!-- bite: 52f69d26-49b6-42f4-9047-9fc7079ccbe6 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8b6b9d13" -->
   A Kafka topic has 6 partitions. A consumer group has 4 copies. How are the partitions shared?

   - [x] 2, 2, 1 and 1
   - [ ] 1, 1, 1 and 1, with 2 partitions unread
   - [ ] 6 each: every copy reads every partition
   - [ ] 3, 3, 0 and 0

   <details><summary>Answer</summary>

   2, 2, 1 and 1. Every partition is given to exactly one member of the group, and the 6 are spread as evenly as they can be over 4 copies.

   </details>

2. <!-- q: mcq id="240d96a6" -->
   The same topic, but now the group has 8 copies. How many copies get no partition at all?

   - [x] 2
   - [ ] 0
   - [ ] 1
   - [ ] 8

   <details><summary>Answer</summary>

   2. Only 6 partitions exist, and each goes to one member, so 6 copies get one each and 2 sit idle until a copy leaves.

   </details>

3. <!-- q: open id="aff28658" -->
   Two copies of notifications share one RabbitMQ queue. Order 42's `order.paid` goes to copy 1, which is slow; its `order.ready` goes to copy 2, which is fast. Why does Kafka with the key set to the order id stop the "ready" text going first?

   <details><summary>Answer</summary>

   With the order id as key, both events land in the same partition, and a partition is read by one member of the group, one message at a time. So the member handling order 42 can't start `order.ready` until it has finished `order.paid`.

   </details>

4. <!-- q: open id="95a59c94" -->
   `order.paid` for order 42 keeps failing in partition 2. Describe what happens to order 48, whose events are also in partition 2, under "retry in place forever", and under the lesson's "about 15 seconds, then dead-letter".

   <details><summary>Answer</summary>

   Retrying forever, order 48 waits as long as order 42's event keeps failing, possibly until a person fixes it: head-of-line blocking. With the lesson's rule, order 48 waits about 15 seconds; then 42's event is dead-lettered with the order named in the alert, and 48 (and 42's later events) go through.

   </details>

5. <!-- q: mcq id="7b94f006" -->
   Which of these does Kafka do that RabbitMQ does not?

   - [x] Keep events after they're read, so a group can be wound back and read them again
   - [ ] Route each event only to the queues that asked for its type
   - [ ] Confirm to the publisher that an event is stored
   - [ ] Let several consumers share the work

   <details><summary>Answer</summary>

   Keep events after they're read. RabbitMQ removes a message once it's acked; Kafka keeps it for the retention time, so offsets can be reset and history replayed. Both confirm publishes and share work, and routing by type is RabbitMQ's strength.

   </details>

6. <!-- q: open id="33b45a8c" -->
   Give two reasons from the lesson why Mama Put stays on JetStream, and one change that would make Kafka the better choice.

   <details><summary>Answer</summary>

   Any two of: JetStream is already running; a few thousand events a day is tiny; the outbox in Postgres already keeps every event, so Kafka's history isn't needed; order is handled by version checks where state is kept. Kafka would win at hundreds of events a second, or when several teams want to replay history.

   </details>

## Practice
<!-- bite: c5c1606e-c8dd-449c-862e-3761d5e35e19 -->

1. Start Kafka, create the topics, and write the Kafka publisher and `consume_kafka` in `contracts/src/bus.rs`.
2. Check the relay publishes strictly one row at a time in `occurred_at` order when `EVENT_BUS=kafka` (it already does — prove it with a test that shuffles handler delays).
3. Write `handle_with_retries` and the dead topic, and test it with a handler that fails 3 times (kept in order) and one that always fails (dead-lettered after 5).
4. Run notifications with 2 copies, then 7, and look at the partition assignment with `kafka-consumer-groups.sh --describe`.
5. Write `DECISIONS.md`'s entry in your own words.

**Done when** 1,000 test events across 50 orders, with a random slow handler and 2 copies, are handled in order for every order; a seventh copy shows no partitions in `--describe`; and winding the group back an hour re-reads the events without sending a single second receipt.

## Before moving on
<!-- bite: 1faf4d04-70e0-4a67-b3e3-dc33308e5ef8 -->

Mama Put's events now sit behind an interface that RabbitMQ, Kafka or JetStream can fill, and you know what each one costs. The handlers never changed.

They do have one weak spot left, and it isn't the broker. Notifications calls `GetContact` and `GetDish` on the API for every message. What happens when the API is slow, or restarting, or overloaded? Right now notifications waits 500 ms, naks, and tries again — better than it was, but every event still piles onto an API that's already struggling. And anything on the internal network can call `GetContact` and read customers' details. Calling other services *safely* is a skill of its own: deadlines carried through retries, circuit breakers, and proving who's calling.

**Next:** [[backend/frameworks/axum/07-more-than-one-service/074-calling-services-safely-1|Calling Other Services Safely 1: Deadlines and Retries]]. Deadlines on every call, retries that back off, and a breaker so retries can't pile up.

## Related
<!-- bite: c852edab-075a-4f6b-b46e-4a509f7c14e5 -->

- [[backend/10-messaging-and-async/05-kafka-1/index|Kafka 1]] and [[backend/10-messaging-and-async/06-kafka-2/index|Kafka 2]]: partitions, keys, offsets and consumer groups, from the start
- [[backend/10-messaging-and-async/07-azure-service-bus/index|Azure Service Bus]]: sessions, peek-lock and dead-letter sub-queues
- [[backend/frameworks/axum/07-more-than-one-service/072-message-brokers-1|Previous: Message Brokers 1]]

## About this lesson
<!-- bite: 11243bf5-4236-4f30-bede-04f763029e75 -->

- **Not run yet:** written from the [[backend/frameworks/express/07-more-than-one-service/066-message-brokers-2|Express version]] in Rust on 2026-12-13, adapted to Axum's real state after [[backend/frameworks/axum/07-more-than-one-service/071-splitting-out-a-microservice-4|Splitting Out a Microservice 4]] (rdkafka with the send on `spawn_blocking`; topics created with Kafka's own CLI; JetStream in Redis Streams' place in the decision, with `Nak` delays and `max_deliver` where Express kept its hand-made dead letters), without running the code. Listed in the live-runs checks for this batch.
- **Level:** Advanced. Lesson 73, part 2 of 2 on message brokers, in [[backend/frameworks/axum/index|Axum]]. Covers why parallel consumers and retries reorder events, a Kafka topic with 6 partitions keyed by order id, `acks: all` and an idempotent producer, one partition per group member, retrying in place for a short while before dead-lettering to stop head-of-line blocking, winding a group back to replay, Azure Service Bus's topics, sessions, peek-lock and dead letters compared, and choosing a broker, with Mama Put staying on JetStream behind the `bus` interface. Written against Kafka 4.1 and rdkafka; not run yet.
