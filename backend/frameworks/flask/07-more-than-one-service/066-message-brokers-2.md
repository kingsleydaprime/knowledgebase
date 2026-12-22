---
id: 0631050f-b3f4-44aa-96e0-fa9aa29593d4
---

# Message Brokers 2: Kafka, Order and Choosing

**Keeping order means every consumer sees a thing's events in the order they happened: for order 42, `order.paid` before `order.ready` before `order.collected`.**

## Before you start
<!-- bite: 10a644d8-e35a-4723-b696-ed0c7a17f6e0 -->

You should have the `bus/` package and the RabbitMQ publisher and subscriber from [[backend/frameworks/flask/07-more-than-one-service/065-message-brokers-1|Message Brokers 1: RabbitMQ, Retries and Dead Letters]].

This lesson applies Kafka and Azure Service Bus to Mama Put. If partitions, offsets and consumer groups are new, read the core's [[backend/10-messaging-and-async/05-kafka-1/index|Kafka 1]], [[backend/10-messaging-and-async/06-kafka-2/index|Kafka 2]] and [[backend/10-messaging-and-async/07-azure-service-bus/index|Azure Service Bus]] first.

After this lesson you will be able to:

1. Say when the order of events matters, and why retries and parallel consumers break it.
2. Keep each order's events in order with Kafka partitions keyed by order id.
3. Explain what keeping order costs when one message keeps failing.
4. Compare Redis Streams, RabbitMQ, Kafka and Azure Service Bus, and choose one for a real system.

## What keeping order means
<!-- bite: d33b8323-2aae-4069-af48-8761e8a7adbc -->

Part 1's retries told Ada her food was ready before they sent her receipt. Two copies of a consumer can do the same thing without any retry at all. So how do you keep one order's events in order, what does that cost, and which broker should Mama Put actually run? **No broker can keep every event in order while many consumers work in parallel, so the useful promise is narrower: events with the same key, here the same order id, stay in order, and events of different orders don't wait for each other.** Kafka makes that promise with partitions.

This is part 2 of 2 on message brokers. Part 1 put Mama Put on RabbitMQ. This part sees order break, keeps it with Kafka, compares Azure Service Bus, and decides.

## Where we stopped
<!-- bite: c5b7be6a-5071-45e8-b2ae-545eba814c68 -->

Part 1 ended with a retry moving `order.paid` behind `order.ready`. You don't even need a retry to get there. Two copies of notifications, one queue:

1. 12:40:00.000: the relay publishes `order.paid` for order 42. Copy 1 takes it, and calls `GetContact`, which takes 300 ms today.
2. 12:40:00.100: the cook taps "ready" (it's a quick order). `order.ready` for order 42 is published. Copy 2 takes it and plans the "ready" text in 20 ms.
3. 12:40:00.300: copy 1 finally plans the receipt.

Ada gets "your food is ready" before "thank you, here's your receipt". Each copy handled its message correctly; together they handled them out of order.

For notifications this is a little embarrassing. For a consumer that **keeps state**, like the kitchen screen [[backend/frameworks/flask/07-more-than-one-service/073-cqrs-1|CQRS 1]] will build, it's a real bug: apply `order.collected` and then a late `order.ready`, and a collected order is back on the kitchen screen, waiting for nobody.

## Think of it like this
<!-- bite: e5182a1e-422a-4da9-ab14-b095c9534e75 -->

Back to the motor park. Instead of one bus per route, the park now has **six lanes**, and a rule: every passenger is put in a lane by their family name. All the Okafors go in lane 3, always. Each lane has one conductor, who loads passengers strictly in the order they arrived.

So the Okafor family always boards in the order they came. The Adeyemis, in lane 5, board in their own order, at the same time. Six lanes, six conductors working in parallel, and every family kept together.

But if the first Okafor in lane 3 has lost his ticket, the conductor can't skip him without breaking the rule. Everyone behind him in lane 3 waits, Okafors and every other family that happens to be in lane 3. The other five lanes carry on.

**Where the picture stops working.** In Kafka, the passengers aren't removed when they board. The lane is a log: it keeps everyone who passed through for days, and a new conductor can start again from the beginning.

## Terms used in this lesson
<!-- bite: 7b9d99e3-fd6b-4557-8fbc-937318763cd8 -->

1. **Topic**: This is Kafka's name for a stream of events, such as `mama-put.orders`. It's split into partitions.
2. **Partition**: This is one ordered log inside a topic. Events in a partition keep their order; events in different partitions don't wait for each other.
3. **Key**: This is the value Kafka hashes to choose a partition. Same key, same partition, every time. Mama Put's key is the order id.
4. **Offset**: This is an event's position in its partition: 0, 1, 2 and on. A consumer group remembers, per partition, the offset it has finished.
5. **Head-of-line blocking**: This is when one stuck message holds up every message behind it in the same line.

## Step 1: Kafka locally — and which Python client, said aloud
<!-- bite: 84e53ad2-3272-40c2-9428-2ad59e6d687a -->

Kafka 4 runs without ZooKeeper, as a single container for development:

```bash
docker run -d --name mama-put-kafka -p 9092:9092 apache/kafka:4.1.0
```

Then `uv add confluent-kafka`. The client choice, said aloud as this subject promised in part 1: **confluent-kafka, the synchronous client over librdkafka**, over the async `aiokafka` the FastAPI sibling chose (no event loop here for it to live on — the consumer thread blocks in `poll()`, which is honest threaded Flask) and over `kafka-python` (pure Python, effectively unmaintained, and slow at exactly the volume you'd switch for). One more honest scope note, same as part 1's: this adapter is **written-not-run** and queued in LIVE-RUNS against the container above; the claims it rests on are proven in the core's Kafka lessons, and what is new is the sync spelling.

Create the topic once, from a small script in `bus/scripts/create_topics.py`:

```python
from confluent_kafka.admin import AdminClient, NewTopic

admin = AdminClient({"bootstrap.servers": "localhost:9092"})
futures = admin.create_topics([
    NewTopic("mama-put.orders", num_partitions=6, replication_factor=1,
             config={"retention.ms": str(7 * 24 * 60 * 60 * 1000)})   # keep 7 days
])
for name, future in futures.items():
    future.result(10)
```

**Six partitions** means at most six copies of a consumer can work in parallel, which is plenty for Mama Put and easy to raise later. (Raising it later moves keys between partitions, so for a while one order's events can be in two partitions. Pick a number with room to grow.)

## Step 2: publishing with a key
<!-- bite: 50dca516-e30c-417f-ae3c-e4e8f50ba2a8 -->

`bus/kafka.py`:

```python
import json
from confluent_kafka import Producer

TOPIC = "mama-put.orders"


class KafkaPublisher:
    def __init__(self, brokers: str):
        self._producer = Producer({
            "bootstrap.servers": brokers,
            "client.id": "mama-put-api",
            "acks": "all",                              # Kafka's confirm: all in-sync copies
            "enable.idempotence": True,                 # the broker drops producer retries' duplicates
            "max.in.flight.requests.per.connection": 1, # one unacked batch out: order survives retries
        })
        self._error = None

    def _on_delivery(self, err, msg):
        if err is not None:
            self._error = err

    def publish(self, envelope: dict, key: str) -> None:
        self._error = None
        self._producer.produce(
            TOPIC, key=key.encode(), value=json.dumps(envelope).encode(),
            headers=[("type", envelope["type"].encode())], callback=self._on_delivery)
        remaining = self._producer.flush(10)            # wait until delivered or fail loudly
        if remaining or self._error is not None:
            raise RuntimeError(f"kafka did not confirm {envelope['type']}: {self._error}")

    def close(self) -> None:
        self._producer.flush(10)
```

The relay already calls `publisher.publish(envelope, row.data.orderId)`, which is why part 1 gave `publish` a key. Every event of order 42 is hashed the same way and lands in the same partition. Which one doesn't matter; that it's always the same one does.

`acks: "all"` is Kafka's publisher confirm: `flush` returning 0 means every in-sync copy of the partition has the event. The relay marks rows published after that, exactly as with RabbitMQ.

One more thing the relay must do for order to survive: it reads the outbox `ORDER BY occurred_at` and publishes one at a time. If it published a batch in parallel, two events of order 42 could reach Kafka in either order, and the partition would faithfully keep the wrong one.

## Step 2 (continued): consuming, one partition at a time
<!-- bite: ed5c1aa3-4635-4b43-8bf3-6051c122fb77 -->

```python
# bus/kafka.py (subscriber half)
import random
import time
from confluent_kafka import Consumer, KafkaError


def handle_with_retries(handle, event, dead, log=print):
    """Retry in place ~15 s keeping order, then dead-letter and move on (Step 3)."""
    waits = [1, 2, 4, 8]
    for attempt in range(5):
        try:
            handle(event)
            return
        except PermanentError as err:
            dead.publish(event, str(err))
            return
        except Exception as err:                       # noqa: BLE001
            if attempt == 4:
                dead.publish(event, str(err))
                return
            wait = waits[attempt]
            time.sleep(wait + random.uniform(0, wait * 0.2))


class KafkaSubscriber:
    def __init__(self, brokers: str, group_id: str):
        self._consumer = Consumer({
            "bootstrap.servers": brokers,
            "group.id": group_id,
            "auto.offset.reset": "latest",
            "enable.auto.commit": False,             # we commit after handling, below
        })
        self._group_id = group_id

    def run(self, handle, stop) -> None:
        self._consumer.subscribe([TOPIC])
        dead = _DeadTopicPublisher(self._consumer)  # same broker, topic + ".dead"
        try:
            while not stop.is_set():
                msg = self._consumer.poll(1.0)       # blocks this thread, 1 s at a time
                if msg is None:
                    continue
                if msg.error():
                    if msg.error().code() == KafkaError._PARTITION_EOF:
                        continue
                    raise RuntimeError(f"kafka consume error: {msg.error()}")
                event = parse_envelope(msg.value())
                handle_with_retries(handle, event, dead)
                self._consumer.commit(message=msg)   # offset moves only after handling
        finally:
            self._consumer.close()
```

Kafka gives each partition to **one** member of the group. Inside a partition, messages are handled one at a time on the polling thread — each `poll` returns the next message only after the previous handling finished — so order 42's `order.ready` can't start until its `order.paid` is finished: the problem from "Where we stopped" is gone. (In this sync client there is no `partitionsConsumedConcurrently` knob to set: one thread polling is one message at a time, and parallelism comes from partitions times copies, never from inside a partition. That is a *difference* from the kafkajs/aiokafka siblings, stated because it changes how you scale: more copies, up to the partition count, and no further.)

The group remembers its **offset** per partition, and `commit(message=msg)` advances it only after handling succeeds. A copy that crashes before the commit hands its partitions to another copy, which starts from the last committed offset, so a few events are handled again. At-least-once, as always, and the handlers skip repeats.

## Seeing partitions and copies
<!-- bite: 8da192ae-a5df-4629-bf0b-27f2e68561ec -->

Six partitions, and what happens as copies of notifications come and go.

![The topic mama-put.orders has 6 partitions and every event of order 42 goes to the same partition because the key is the order id: with 2 copies of notifications each gets 3 partitions; with 4 copies they get 2, 2, 1 and 1; with 7 copies the seventh gets no partition and sits idle, because a partition is read by only one member of a group.](../../../images/fl10-kafka-partitions.svg)

## Step 3: what order costs
<!-- bite: 6487e762-7ea4-459c-8c94-f554d6aa6767 -->

Now the hard part. `GetContact` fails for order 42's `order.paid`. What does the consumer do?

1. **Retry in place.** Keep calling, with [[backend/frameworks/flask/07-more-than-one-service/067-calling-services-safely-1|Calling Other Services Safely 1]]'s backoff, until it works. Order is kept. But everything behind it **in the same partition** waits: with 6 partitions, about a sixth of all orders get no receipts and no "ready" texts until the API comes back. That's head-of-line blocking.
2. **Skip it, and retry later from somewhere else** (a retry topic, like part 1's retry queues). Nothing waits. But order 42's later events now overtake its `order.paid`, and order is lost for that order, which is what we came here for.

There's no third option that keeps both. So `handle_with_retries` (above) does the honest mix: **sleep 1, 2, 4, 8 seconds with jitter — about 15 seconds — retrying in place; on the fifth failure (or at once on a `PermanentError`), publish to `mama-put.orders.dead` with the error and the order id, then move on.** Order is kept through a short blip. After that, one broken message doesn't stop a sixth of Mama Put. When an event is dead-lettered, its order's later events may now be applied without it, so the dead-letter alert must say which **order** is affected, and a person fixes that order.

## Seeing a stuck message
<!-- bite: 21a028a2-a14f-4553-8802-b70b7b3cb454 -->

One failing `order.paid` in partition 2, and what it does to the orders behind it.

![Partition 2 holds order 42 paid, order 48 paid and order 42 ready in that order: order 42's paid event keeps failing, so retrying in place for about 15 seconds keeps order 42's order but makes order 48 wait too; after 5 tries the paid event is dead-lettered to mama-put.orders.dead with the order named, and orders 48 and 42 ready go through; the other five partitions never waited.](../../../images/fl10-kafka-blocking.svg)

## Step 3 (continued): replay
<!-- bite: 2de0249a-aaf1-45b9-a5a4-93fff07e3da2 -->

One thing Kafka does that RabbitMQ can't: it **keeps** events after they're read, for the 7 days we set. So a brand-new consumer group can start from the beginning and see a week of history, and an existing group can be wound back:

```bash
# Move the notifications group back to 10:00 this morning (the group must be stopped)
docker exec mama-put-kafka /opt/kafka/bin/kafka-consumer-groups.sh --bootstrap-server localhost:9092 \
  --group notifications --topic mama-put.orders --reset-offsets --to-datetime 2026-12-10T10:00:00.000 --execute
```

That's how you'd rebuild a consumer's state after a bug: fix the code, wind back, let it read again. (Idempotent handlers make this safe: every receipt already sent is skipped by `deliveries`' unique key.) [[backend/frameworks/flask/07-more-than-one-service/073-cqrs-1|CQRS 1]] needs exactly this, and [[backend/frameworks/flask/07-more-than-one-service/074-cqrs-2|CQRS 2]] shows how to get it even without Kafka.

## Step 4: Azure Service Bus, compared
<!-- bite: afe8d5b3-14fe-43fa-8b94-17eb29e0f575 -->

Many companies, especially ones already on Azure, use **Azure Service Bus** instead. It's a managed broker: Microsoft runs it, you pay per use. Its ideas map onto what you now know:

1. **Topics and subscriptions** work like RabbitMQ's exchange and queues: publish to the topic `mama-put-events`, and each subscription (`notifications`, `partner-webhooks`) gets its own copy, filtered by rules on the message's properties.
2. **Sessions** keep order per key, like Kafka's partitions. Set `sessionId` to the order id, and Service Bus gives all of order 42's messages, in order, to one receiver at a time. Unlike Kafka, the number of sessions isn't fixed: each order is its own session.
3. **Peek-lock** is its ack: a received message is locked for a time (30 seconds to 5 minutes) and must be completed before the lock ends, or it's given out again.
4. **Dead letters are built in.** Every queue and subscription has a dead-letter sub-queue, and a message delivered more than `MaxDeliveryCount` times (10 by default) moves there by itself.
5. **Duplicate detection**: give each message a `messageId` (our envelope's id), and Service Bus drops a repeat sent within a window you choose.

In code, it would be a third adapter, `bus/service_bus.py`, with Azure's Python SDK sender and receiver for the topic and subscription. The handlers wouldn't change.

## Step 5: choosing
<!-- bite: ea4217b3-4777-41c0-b159-929fa1413fa4 -->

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

**Mama Put stays on Redis Streams.** It's already running and backed up for limits and pub/sub; a few thousand events a day is nothing to it; and the outbox in Postgres already keeps every event we ever published, so we don't need Kafka's history. The two problems this lesson found are fixed where they belong instead: handlers that keep state check each event against the order's version ([[backend/frameworks/flask/07-more-than-one-service/073-cqrs-1|CQRS 1]] and [[backend/frameworks/flask/07-more-than-one-service/074-cqrs-2|CQRS 2]]), and dead letters stay as Splitting Out 3 built them.

**We'd switch** to RabbitMQ when several services need different subsets of events with real retry policies; to Kafka when events reach hundreds a second, or several teams want to replay history; to Service Bus if Mama Put moved to Azure. Because of the `bus/` interface, any of those is one adapter and one setting, `EVENT_BUS`, and the adapters for RabbitMQ and Kafka stay in the repository, tested against containers in CI.

That's the real lesson of both parts: the patterns (outbox, envelope, ack after handling, idempotent handlers, dead letters, a key per order) are what you keep. The broker is a choice you can make again.

## The Python in this lesson
<!-- bite: 5871c32f-3eb1-480a-b999-d1e7387ebde5 -->

1. **`producer.flush(10)` returning the count still queued**: librdkafka's synchronous confirm. The return value *is* the ack check — 0 means delivered, anything else means the relay must not mark the outbox row published.
2. **`enable.idempotence` plus `max.in.flight.requests.per.connection: 1`**: the producer-side pair that keeps a retried produce from duplicating or reordering. Order is a property of the whole path — relay sequencing, this setting, and one-assigned-member-per-partition — not of the partition alone.
3. **`consumer.poll(1.0)` in a `while not stop.is_set()` loop**: the blocking consume, sliced into 1-second waits so shutdown is noticed within a second. There is no callback to stop from another thread, unlike pika's `start_consuming`.
4. **`msg.error().code() == KafkaError._PARTITION_EOF`**: the end-of-partition signal arrives as a per-message error object, not an exception. Treating it as fatal would kill a healthy consumer at the tail of every partition.

## Your project so far
<!-- bite: 8216f75b-97f5-41d4-8c4b-8a798a0b3c6d -->

```text
mama-put/
├── DECISIONS.md                      ← stays on Redis Streams, and when we'd switch
└── bus/
    ├── bus.py · redis.py · rabbitmq.py
    ├── kafka.py                      ← NEW: keyed publisher (acks all), polling subscriber, retries in place then dead topic
    ├── scripts/create_topics.py      ← NEW: mama-put.orders, 6 partitions, 7 days
    └── *_test.py                     ← NEW: each adapter against its own container
```

Only the new and changed files are shown. Nothing in `api/` or `notifications/` changed: `EVENT_BUS=kafka` is enough to try it.

## Common mistakes
<!-- bite: a1dea218-d2eb-4b3d-94a5-f5488342859f -->

1. **Expecting order across everything.** Only events with the same key keep their order. Choose the key that matters: here, the order id.
2. **Publishing a batch in parallel.** Two events of one order can reach the broker in either order, and the broker keeps whichever came first.
3. **Retrying in place forever.** One broken message stops its whole partition. Give up after a short while, dead-letter, and say which order is affected.
4. **More consumers than partitions.** The extras get nothing and sit idle.
5. **Choosing a broker by fashion.** Write down what you need (history? routing? order? who runs it?) and choose by that.

## Limits and tradeoffs
<!-- bite: f3fd068d-abdf-415b-9ac3-69c0b4cc05a6 -->

1. **Order per partition is bought with head-of-line blocking.** The 15-second in-place retry is the price, paid by every order sharing the stuck message's partition — about a sixth of traffic at 6 partitions. Shorten it and short blips lose order; lengthen it and blips stall a partition.
2. **Raising the partition count breaks key placement.** Existing keys land in new partitions, so one order's events can briefly live in two partitions and global-per-key order is lost for the overlap. Choose 6 with headroom, on purpose.
3. **The sync consumer scales by copies, not threads.** One polling thread handles one message at a time; raising parallelism means more processes up to one per partition. That matches how the notifications service already runs (one consumer thread per process), and it is the honest limit of the blocking client.

## Check your understanding
<!-- bite: a009bacc-688c-4774-9b5e-6875e6aca198 -->

Try each one before you open the answer.

1. <!-- q: mcq id="84d77440" -->
   A Kafka topic has 6 partitions. A consumer group has 4 copies. How are the partitions shared?

   - [x] 2, 2, 1 and 1
   - [ ] 1, 1, 1 and 1, with 2 partitions unread
   - [ ] 6 each: every copy reads every partition
   - [ ] 3, 3, 0 and 0

   <details><summary>Answer</summary>

   2, 2, 1 and 1. Every partition is given to exactly one member of the group, and the 6 are spread as evenly as they can be over 4 copies.

   </details>

2. <!-- q: exact id="8238e66d" answer="2|two" -->
   The same topic, but now the group has 8 copies. How many copies get no partition at all?

   <details><summary>Answer</summary>

   2. Only 6 partitions exist, and each goes to one member, so 6 copies get one each and 2 sit idle until a copy leaves.

   </details>

3. <!-- q: open id="614bb9d5" -->
   Two copies of notifications share one RabbitMQ queue. Order 42's `order.paid` goes to copy 1, which is slow; its `order.ready` goes to copy 2, which is fast. Why does Kafka with the key set to the order id stop the "ready" text going first?

   <details><summary>Answer</summary>

   With the order id as key, both events land in the same partition, and a partition is read by one member of the group, one message at a time. So the member handling order 42 can't start `order.ready` until it has finished `order.paid`.

   </details>

4. <!-- q: open id="66769790" -->
   `order.paid` for order 42 keeps failing in partition 2. Describe what happens to order 48, whose events are also in partition 2, under "retry in place forever", and under the lesson's "about 15 seconds, then dead-letter".

   <details><summary>Answer</summary>

   Retrying forever, order 48 waits as long as order 42's event keeps failing, possibly until a person fixes it: head-of-line blocking. With the lesson's rule (waits of 1, 2, 4 and 8 seconds), order 48 waits about 15 seconds; then 42's event is dead-lettered with the order named in the alert, and 48 (and 42's later events) go through.

   </details>

5. <!-- q: mcq id="4b5288d1" -->
   Which of these does Kafka do that RabbitMQ does not?

   - [x] Keep events after they're read, so a group can be wound back and read them again
   - [ ] Route each event only to the queues that asked for its type
   - [ ] Confirm to the publisher that an event is stored
   - [ ] Let several consumers share the work

   <details><summary>Answer</summary>

   Keep events after they're read. RabbitMQ removes a message once it's acked; Kafka keeps it for the retention time, so offsets can be reset and history replayed. Both confirm publishes and share work, and routing by type is RabbitMQ's strength.

   </details>

6. <!-- q: open id="b7534fb5" -->
   Give two reasons from the lesson why Mama Put stays on Redis Streams, and one change that would make Kafka the better choice.

   <details><summary>Answer</summary>

   Any two of: Redis is already running for limits and pub/sub; a few thousand events a day is tiny; the outbox in Postgres already keeps every event, so Kafka's history isn't needed; order is handled by version checks where state is kept. Kafka would win at hundreds of events a second, or when several teams want to replay history.

   </details>

7. <!-- q: exact id="e8ecf8d3" answer="15|15s" accept="15 seconds" -->
   The lesson's in-place retry waits 1, 2, 4 and 8 seconds between 5 tries. About how long is order 48, behind the stuck message in the same partition, delayed at most?

   <details><summary>Answer</summary>

   About 15 seconds (1 + 2 + 4 + 8, plus jitter). After that the stuck event is dead-lettered and the partition moves on.

   </details>

8. <!-- q: open id="46618015" -->
   The relay publishes a 100-row backlog with a thread pool "to go faster", still `EVENT_BUS=kafka`. What breaks, and where?

   <details><summary>Answer</summary>

   Per-order ordering. Two events of order 42 published in parallel can reach Kafka in either order, and the partition then faithfully keeps the wrong one forever. The relay must publish rows one at a time in `occurred_at` order — the partition can only preserve the order it is given.

   </details>

9. <!-- q: mcq id="ae7f9a6a" -->
   In the sync confluent consumer, how does parallelism scale, compared with the kafkajs sibling's `partitionsConsumedConcurrently`?

   - [x] By copies up to the partition count: one polling thread handles one message at a time, and there is no intra-partition parallelism knob
   - [ ] By threads inside one copy, up to 3 partitions at once per copy
   - [ ] By raising `prefetch`, as with RabbitMQ
   - [ ] It doesn't: a sync client reads one partition total

   <details><summary>Answer</summary>

   One thread polling means one message in handling at a time, across whatever partitions this copy owns. Parallelism is copies (bounded by the 6 partitions) — the options the async siblings expose simply don't exist in the blocking API, and the lesson says so rather than pretending otherwise.

   </details>

10. <!-- q: gap id="79a9aac3" answers="partition|partitions" -->
    A consumer group copy sits idle with no work. The usual cause is that the topic has fewer ___ than the group has copies.

    <details><summary>Answer</summary>

    Fewer partitions than copies. Each partition goes to exactly one member, so with 6 partitions the seventh copy (and eighth) get nothing until a copy leaves.

    </details>

## Practice
<!-- bite: 14c63a25-394f-43d1-a611-de325e6369f1 -->

1. Start Kafka, create the topic, and write `bus/kafka.py` with the keyed publisher and the subscriber.
2. Make the relay publish strictly one row at a time in `occurred_at` order when `EVENT_BUS=kafka`.
3. Write `handle_with_retries` and a dead topic, and test it with a handler that fails 3 times (kept in order) and one that always fails (dead-lettered after 5).
4. Run notifications with 2 copies, then 7, and look at the partition assignment with `kafka-consumer-groups.sh --describe`.
5. Write `DECISIONS.md`'s entry in your own words.

**Done when** 1,000 test events across 50 orders, with a random slow handler and 2 copies, are handled in order for every order; a seventh copy shows no partitions in `--describe`; and winding the group back an hour re-reads the events without sending a single second receipt.

## Before moving on
<!-- bite: 6132af3d-7804-4cbd-92b0-649332b2d2c2 -->

Mama Put's events now sit behind an interface that RabbitMQ, Kafka or Redis can fill, and you know what each one costs. The handlers never changed.

They do have one weak spot left, and it isn't the broker. Notifications calls `GetContact` and `GetDish` on the API for every message. What happens when the API is slow, or restarting, or overloaded? Right now notifications waits, retries in a tight loop, and piles more load onto an API that's already struggling. And anything on the internal network can call `GetContact` and read customers' details. Calling other services *safely* is a skill of its own: deadlines, careful retries, circuit breakers, and proving who's calling.

**Next:** [[backend/frameworks/flask/07-more-than-one-service/067-calling-services-safely-1|Calling Other Services Safely 1: Deadlines and Retries]]. Deadlines on every call, retries that back off, and a budget so retries can't pile up.

## Related
<!-- bite: 18295052-0edc-48bf-9be8-0327032c6b0f -->

- [[backend/10-messaging-and-async/05-kafka-1/index|Kafka 1]] and [[backend/10-messaging-and-async/06-kafka-2/index|Kafka 2]] — partitions, keys, offsets and consumer groups, from the start
- [[backend/10-messaging-and-async/07-azure-service-bus/index|Azure Service Bus]] — sessions, peek-lock and dead-letter sub-queues
- [[backend/frameworks/flask/07-more-than-one-service/065-message-brokers-1|Previous: Message Brokers 1]]

## About this lesson
<!-- bite: ed7e6609-beaf-4446-9235-2720442f79fd -->

- **Not run yet:** written from [[backend/frameworks/express/07-more-than-one-service/066-message-brokers-2|Message Brokers 2]] in Flask idiom (**confluent-kafka sync chosen aloud over `aiokafka`** — no event loop in threaded Flask; one polling thread, so parallelism is copies up to the partition count and the async siblings' concurrent-partitions knob does not exist, pinned in-lesson; `kafka-python` named and rejected as unmaintained), and this adapter specifically is **written-not-run** for the same reason as part 1's (no confluent wheel available while writing); queued in LIVE-RUNS against `apache/kafka:4.1.0`. Partition sharing for 2/4/7/8 copies over 6 partitions and the 1+2+4+8 = 15 s in-place retry are asserted in the diagram script. No routes changed; pin stays 57.
- **Level:** Advanced. Lesson 66, part 2 of 2 on message brokers, in [[backend/frameworks/flask/index|Flask]]. Covers why parallel consumers and retries reorder events, a Kafka topic with 6 partitions keyed by order id, `acks: "all"` with idempotent produce and `flush` as the confirm, one partition per group member on a blocking poll loop, retrying in place for about 15 seconds before dead-lettering to stop head-of-line blocking, winding a group back to replay, Azure Service Bus's topics, sessions, peek-lock and dead letters compared, and choosing a broker, with Mama Put staying on Redis Streams behind the `bus/` interface.
