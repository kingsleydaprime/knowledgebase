---
id: 405a891e-b340-4318-acc0-4a0d940f9318
---

# Message Brokers 2: Kafka, Order and Choosing

**Keeping order means every consumer sees a thing's events in the order they happened: for order 42, `order.paid` before `order.ready` before `order.collected`.**

## Before you start
<!-- bite: 7bde80d4-8dfc-49c1-a68f-5d2faa9d4131 -->

You should have the `contracts/bus.py` interface and the RabbitMQ adapter from [[backend/frameworks/fastapi/07-more-than-one-service/065-message-brokers-1|Message Brokers 1]].

This lesson applies Kafka and Azure Service Bus to Mama Put. If partitions, offsets and consumer groups are new, read the core's [[backend/10-messaging-and-async/05-kafka-1/index|Kafka 1]], [[backend/10-messaging-and-async/06-kafka-2/index|Kafka 2]] and [[backend/10-messaging-and-async/07-azure-service-bus/index|Azure Service Bus]] first.

After this lesson you will be able to:

1. Say when the order of events matters, and why retries and parallel consumers break it.
2. Keep each order's events in order with Kafka partitions keyed by order id.
3. Explain what keeping order costs when one message keeps failing.
4. Compare Redis Streams, RabbitMQ, Kafka and Azure Service Bus, and choose one for a real system.

## What keeping order means
<!-- bite: f76a776e-ae1e-4db4-b9c6-e5de8a6d2396 -->

Part 1's retries told Ada her food was ready before they sent her receipt. Two copies of a consumer can do the same thing without any retry at all. So how do you keep one order's events in order, what does that cost, and which broker should Mama Put actually run? **No broker can keep every event in order while many consumers work in parallel, so the useful promise is narrower: events with the same key, here the same order id, stay in order, and events of different orders don't wait for each other.** Kafka makes that promise with partitions.

This is part 2 of 2 on message brokers. Part 1 put Mama Put's events behind a bus interface and tried RabbitMQ. This part sees order break, keeps it with Kafka, compares Azure Service Bus, and decides.

## Where we stopped
<!-- bite: 26583476-a152-4a0d-b11a-5eaff26eb414 -->

Part 1's retries moved `order.paid` behind `order.ready`. You don't even need a retry to get there. Two copies of notifications, one queue:

1. 12:40:00.000: the relay publishes `order.paid` for order 42. Copy 1 takes it, and calls `GetContact`, which takes 300 ms today.
2. 12:40:00.100: the cook taps "ready" (it's a quick order). `order.ready` for order 42 is published. Copy 2 takes it and plans the "ready" text in 20 ms.
3. 12:40:00.300: copy 1 finally plans the receipt.

Ada gets "your food is ready" before "thank you, here's your receipt". Each copy handled its message correctly; together they handled them out of order.

For notifications this is a little embarrassing. For a consumer that **keeps state**, like the kitchen screen CQRS 1 and 2 will build, it's a real bug: apply `order.collected` and then a late `order.ready`, and a collected order is back on the kitchen screen, waiting for nobody.

## Think of it like this
<!-- bite: 2c375c2a-16ce-46ef-a740-b4587c40191b -->

Back to the motor park. Instead of one bus per route, the park now has **six lanes**, and a rule: every passenger is put in a lane by their family name. All the Okafors go in lane 3, always. Each lane has one conductor, who loads passengers strictly in the order they arrived.

So the Okafor family always boards in the order they came. The Adeyemis, in lane 5, board in their own order, at the same time. Six lanes, six conductors working in parallel, and every family kept together.

But if the first Okafor in lane 3 has lost his ticket, the conductor can't skip him without breaking the rule. Everyone behind him in lane 3 waits, Okafors and every other family that happens to be in lane 3. The other five lanes carry on.

**Where the picture stops working.** In Kafka, the passengers aren't removed when they board. The lane is a log: it keeps everyone who passed through for days, and a new conductor can start again from the beginning.

## Terms used in this lesson
<!-- bite: 71e9ff16-0dda-4a9e-b1db-32738ed5a79c -->

1. **Topic**: This is Kafka's name for a stream of events, such as `mama-put.orders`. It's split into partitions.
2. **Partition**: This is one ordered log inside a topic. Events in a partition keep their order; events in different partitions don't wait for each other.
3. **Key**: This is the value Kafka hashes to choose a partition. Same key, same partition, every time. Mama Put's key is the order id.
4. **Offset**: This is an event's position in its partition: 0, 1, 2 and on. A consumer group remembers, per partition, the offset it has finished.
5. **Head-of-line blocking**: This is when one stuck message holds up every message behind it in the same line.

## Step 1: Kafka locally, and why aiokafka
<!-- bite: 55aaf4b5-a21b-4abe-88c9-274f13fd1ae3 -->

Kafka 4 runs without ZooKeeper, as a single container for development:

```bash
docker run -d --name mama-put-kafka -p 9092:9092 apache/kafka:4.1.0
```

Then `uv add aiokafka` in the workspace, the Python client built for asyncio. Why aiokafka over the alternatives, said aloud because this subject has rejected the sync shape three times now: **kafka-python is synchronous** (threadpool bridging, un-cancellable calls, the pika problem again), and **confluent-kafka is a C extension** whose async story is callback threads of its own. **aiokafka is async-native**: `AIOKafkaProducer`/`AIOKafkaConsumer` are awaitables on our event loop, producers send with `await producer.send_and_wait(...)`, consumers iterate `async for msg in consumer`. The cost of that purity is that aiokafka trails the official Java client on some edge features — a trade this subject accepts, exactly as with `grpc.aio`.

Create the topic once, from a small script in `contracts/scripts/create_topics.py`:

```python
from aiokafka.admin import AIOKafkaAdminClient, NewTopic

admin = AIOKafkaAdminClient(bootstrap_servers="localhost:9092")
await admin.start()
await admin.create_topics([NewTopic(
    name="mama-put.orders",
    num_partitions=6,
    replication_factor=1,                                # 3 in production, across three brokers
    topic_configs={"retention.ms": str(7 * 24 * 60 * 60 * 1000)},   # keep 7 days
)])
await admin.close()
```

**Six partitions** means at most six copies of a consumer can work in parallel, which is plenty for Mama Put and easy to raise later. (Raising it later moves keys between partitions, so for a while one order's events can be in two partitions. Pick a number with room to grow.)

## Step 2: publishing with a key
<!-- bite: d467d9cd-ca06-4dab-8e41-4dc4b482cdb9 -->

`contracts/bus_kafka.py`:

```python
from aiokafka import AIOKafkaProducer


class KafkaPublisher:
    def __init__(self, brokers: str):
        self._producer = AIOKafkaProducer(bootstrap_servers=brokers)

    async def start(self) -> None:
        await self._producer.start()

    async def publish(self, event: Envelope, key: str) -> None:
        # acks=-1 equivalent: aiokafka waits for the broker ack (producer completion),
        # which with in-sync replicas configured is Kafka's publisher confirm.
        await self._producer.send_and_wait(
            "mama-put.orders", key=key.encode(), value=json.dumps(event.model_dump()).encode(),
            headers=[("type", event.type.encode())],
        )

    async def close(self) -> None:
        await self._producer.stop()
```

The relay already calls `publisher.publish(envelope, row.data.orderId)`, which is why part 1 gave `publish` a key. Every event of order 42 is hashed the same way and lands in the same partition. Which one doesn't matter; that it's always the same one does.

`send_and_wait` resolving is Kafka's publisher confirm: the relay marks rows published only after it, exactly as with RabbitMQ's confirms.

One more thing the relay must do for order to survive: it reads the outbox `ORDER BY occurred_at` and publishes one at a time. If it published a batch in parallel, two events of order 42 could reach Kafka in either order, and the partition would faithfully keep the wrong one.

## Step 2 (continued): consuming, one partition at a time
<!-- bite: 29ca9adf-3685-4cfd-a1e5-4bec25f0f993 -->

```python
from aiokafka import AIOKafkaConsumer


async def run(handle, stop: asyncio.Event) -> None:
    consumer = AIOKafkaConsumer("mama-put.orders", bootstrap_servers=brokers,
                                group_id="notifications", enable_auto_commit=False)
    await consumer.start()
    try:
        async for msg in consumer:
            event = parse_envelope(msg.value)            # PermanentError on bad shape
            await handle_with_retries(handle, event)
            await consumer.commit()                      # offset moves only after handling resolves
            if stop.is_set():
                break
    finally:
        await consumer.stop()
```

Kafka gives each partition to **one** member of the group. Inside a partition, aiokafka hands you one message at a time, and the next waits until you've committed the last. So order 42's `order.ready` can't start until its `order.paid` is finished: the problem from "Where we stopped" is gone.

The group remembers its **offset** per partition, and we commit it only after the handler resolves (auto-commit off, deliberately). A copy that crashes before the commit hands its partitions to another copy, which starts from the last committed offset, so a few events are handled again. At-least-once, as always, and the handlers skip repeats.

## Seeing partitions and copies
<!-- bite: 944854b2-03be-4585-bf83-33ed975b0af1 -->

Six partitions, and what happens as copies of notifications come and go.

![The topic mama-put.orders has 6 partitions; every event of order 42 goes to the same partition because the key is the order id; with 2 copies of notifications each gets 3 partitions; with 4 copies they get 2, 2, 1 and 1; with 7 copies one copy gets no partition and sits idle, because a partition is read by only one member of a group; a stuck head message blocks its partition for about 15 s of retries, then dead-letters and the partition moves on](../../../images/fa-kafka-partitions.svg)

## Step 3: what order costs
<!-- bite: db3cfbdc-f84c-4241-a93c-7508fa20b796 -->

Now the hard part. `GetContact` fails for order 42's `order.paid`. What does the consumer do?

1. **Retry in place.** Keep calling, with Calling Other Services Safely 1's backoff, until it works. Order is kept. But everything behind it **in the same partition** waits: with 6 partitions, about a sixth of all orders get no receipts and no "ready" texts until the API comes back. That's head-of-line blocking.
2. **Skip it, and retry later from somewhere else** (a retry topic, like part 1's retry queues). Nothing waits. But order 42's later events now overtake its `order.paid`, and order is lost for that order, which is what we came here for.

There's no third option that keeps both. So the handler wrapper does the honest mix:

```python
async def handle_with_retries(handle, event: Envelope) -> None:
    for attempt in range(1, 6):
        try:
            await handle(event)
            return
        except PermanentError as err:
            await dead_letters.publish(event, err)     # to mama-put.orders.dead, with the error
            return                                     # move on: the partition is free again
        except Exception as err:
            if attempt == 5:
                await dead_letters.publish(event, err)
                return
            await asyncio.sleep(backoff_seconds(attempt))   # 1, 2, 4, 8 s, with jitter (stdlib random)
```

Retry in place for about 15 seconds (1 + 2 + 4 + 8 = 15), keeping order through a short blip. After that, dead-letter and move on, because one broken message shouldn't stop a sixth of Mama Put. When an event is dead-lettered, its order's later events may now be applied without it, so the dead-letter alert must say which **order** is affected, and a person fixes that order.

## Step 3 (continued): replay
<!-- bite: 04ee4b4e-04a4-4921-97db-23835c13a31b -->

One thing Kafka does that RabbitMQ can't: it **keeps** events after they're read, for the 7 days we set. So a brand-new consumer group can start from the beginning and see a week of history, and an existing group can be wound back:

```bash
# Move the notifications group back to 10:00 this morning (the group must be stopped)
docker exec mama-put-kafka /opt/kafka/bin/kafka-consumer-groups.sh --bootstrap-server localhost:9092 \
  --group notifications --topic mama-put.orders --reset-offsets --to-datetime 2026-12-10T10:00:00.000 --execute
```

That's how you'd rebuild a consumer's state after a bug: fix the code, wind back, let it read again. (Idempotent handlers make this safe: every receipt already sent is skipped by `deliveries`' unique key.) CQRS 1 needs exactly this, and CQRS 2 shows how to get it even without Kafka — from our outbox, which is history already.

## Step 4: Azure Service Bus, compared
<!-- bite: b8f7d1da-4019-4700-a6bc-3558a0cbcbb2 -->

Many companies, especially ones already on Azure, use **Azure Service Bus** instead. It's a managed broker: Microsoft runs it, you pay per use. Its ideas map onto what you now know:

1. **Topics and subscriptions** work like RabbitMQ's exchange and queues: publish to the topic `mama-put-events`, and each subscription (`notifications`, `partner-webhooks`) gets its own copy, filtered by rules on the message's properties.
2. **Sessions** keep order per key, like Kafka's partitions. Set `sessionId` to the order id, and Service Bus gives all of order 42's messages, in order, to one receiver at a time. Unlike Kafka, the number of sessions isn't fixed: each order is its own session.
3. **Peek-lock** is its ack: a received message is locked for a time (30 seconds to 5 minutes) and must be completed before the lock ends, or it's given out again.
4. **Dead letters are built in.** Every queue and subscription has a dead-letter sub-queue, and a message delivered more than `MaxDeliveryCount` times (10 by default) moves there by itself.
5. **Duplicate detection**: give each message a `messageId` (our envelope's id), and Service Bus drops a repeat sent within a window you choose.

In code, it would be a third adapter, `contracts/bus_servicebus.py`, with the Azure SDK's client, a sender for `"mama-put-events"` and a receiver per subscription. The handlers wouldn't change.

## Step 5: choosing — Mama Put stays on Redis Streams
<!-- bite: cbd3a36a-fc9c-49d8-82d1-4e8625b41832 -->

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

And Mama Put's decision, written down in `DECISIONS.md` at the workspace root:

**Mama Put stays on Redis Streams — the bus it already runs.** It's already running for the cache, limits and tickets; a few thousand events a day is nothing to it; and the outbox in Postgres **already keeps every event we ever published**, so we don't need Kafka's history — CQRS 2's replay reads the outbox directly. Kafka would duplicate retention we already own, at the cost of a cluster to run. The two problems this lesson found are fixed where they belong instead: handlers that keep state check each event against the order's version (CQRS 1 and 2 — newer news wins, out-of-order is harmless), and dead letters stay as Splitting Out a Microservice 3 built them, with the delivery-count practice now a thing we can borrow from RabbitMQ's design if it bites.

**We'd switch** to RabbitMQ when several services need different subsets of events with real retry policies; to Kafka when events reach hundreds a second, or several teams want to replay history from the broker itself; to Service Bus if Mama Put moved to Azure. Because of the `contracts/bus.py` interface, any of those is one adapter and one setting, `EVENT_BUS`, and the RabbitMQ and Kafka adapters stay in the repository, tested against containers in CI.

That's the real lesson of both parts: the patterns (outbox, envelope, ack after handling, idempotent handlers, dead letters, a key per order) are what you keep. The broker is a choice you can make again — and "make again" is only true because Splitting Out 2 and Message Brokers 1 put the interface in first.

## The Python in this lesson
<!-- bite: 2b5f0086-d6f2-4c47-b9bb-e9863e893beb -->

1. **`AIOKafkaProducer` + `send_and_wait`**: The awaited send resolves on broker ack — aiokafka's publisher confirm, the `acks=-1` equivalent when in-sync replicas are configured. The relay marks rows published only after it.
2. **`async for msg in consumer` with `enable_auto_commit=False`**: One message at a time per partition, offset committed by hand after handling. Auto-commit would ack work that may not have happened.
3. **`key=order_id.encode()`**: The partition key. Same key → same partition → same order, every time, from the hash Kafka and aiokafka share.
4. **`asyncio.sleep(backoff_seconds(attempt))` in place**: Retry-in-place is a sleep inside the consumption loop — which is precisely why it blocks the partition behind the stuck message. The cost is visible in the code shape.
5. **`NewTopic(..., topic_configs={"retention.ms": ...})`**: Retention is a topic setting, not a consumer feature. History length is chosen per topic at creation.

## Your project so far
<!-- bite: a9d98907-5570-4661-9db8-4932fc249bc8 -->

```text
mama-put/
├── DECISIONS.md                      ← stays on Redis Streams (outbox is the history), and when we'd switch
└── contracts/
    ├── bus.py · bus_redis.py · bus_rabbit.py
    └── bus_kafka.py                  ← NEW: keyed publisher (send_and_wait), subscriber, retry-in-place then dead topic
```

Only the new and changed files are shown. `EVENT_BUS=redis` remains the running choice.

## Common mistakes
<!-- bite: 6b0723f4-63ee-4169-9dd3-246751d5735c -->

1. **Keying by nothing.** Round-robin partitions scatter one order's events across lanes, and order is gone. Key by order id, always the same key.
2. **Publishing a batch in parallel.** Order must survive the *producer* too: outbox in `occurred_at` order, one send at a time.
3. **Retrying in place forever.** One stuck message then blocks a sixth of all orders. Bounded in-place retries, then dead-letter loudly.
4. **Auto-committing offsets.** Ack-equivalent before handling is done loses messages on crash. Commit after, by hand.
5. **Choosing Kafka for the history.** If your outbox already keeps every event, Kafka's retention duplicates what Postgres owns. Choose for order and volume, not habit.

## Check your understanding
<!-- bite: 46801b23-b887-4b9f-990d-70290fa61166 -->

Try each one before you open the answer.

1. <!-- q: exact id="3e66125d" answer="1" -->
   With 6 partitions and 7 consumer copies in one group, how many copies sit idle with no partition?

   <details><summary>Answer</summary>

   1 copy idle: each partition goes to exactly one member (6 partitions, 7 members → one member gets none). With 4 copies it's 2, 2, 1, 1.

   </details>

2. <!-- q: open id="799b74df" -->
   Copy 1 takes order 42's `order.paid` (300 ms `GetContact`); copy 2 meanwhile handles `order.ready` in 20 ms. Why can't Kafka partitioning let this happen for one order, and what would it cost if it could?

   <details><summary>Answer</summary>

   Both events share key 42, so they land in one partition, which one member reads one message at a time in order — `order.ready` cannot start until `order.paid` completes. The cost is head-of-line blocking: a stuck message stalls everything behind it in that partition.

   </details>

3. <!-- q: exact id="89c3cc1e" answer="15" -->
   Retry-in-place waits 1, 2, 4, 8 seconds between 5 attempts. Roughly how long does a stuck message block its partition before dead-lettering? (Seconds.)

   <details><summary>Answer</summary>

   About 15 seconds (1 + 2 + 4 + 8). Long enough for a blip to pass, short enough that one broken message doesn't stall a sixth of orders for long.

   </details>

4. <!-- q: mcq id="ae608090" -->
   Why does Mama Put stay on Redis Streams despite Kafka's replay?

   - [x] The Postgres outbox already keeps every published event, so Kafka's history would duplicate it
   - [ ] Kafka can't keep order
   - [ ] Redis Streams are faster per message
   - [ ] Kafka needs ZooKeeper

   <details><summary>Answer</summary>

   The outbox is the history (CQRS 2 replays from it). Kafka would duplicate retention Mama Put already owns, plus a cluster to run. Switching triggers are volume and multi-team replay, written down in `DECISIONS.md`.

   </details>

5. <!-- q: open id="d975d661" -->
   The consumer dies after handling a message but before committing its offset. What happens on restart, and why is that the right failure?

   <details><summary>Answer</summary>

   The partition resumes from the last committed offset, so the handled message is delivered again. At-least-once: a duplicate the idempotent handlers skip, rather than a loss from committing early.

   </details>

## Practice
<!-- bite: 8f98a741-e2d0-4cf4-8e5e-744d34b07252 -->

1. Run Kafka locally, create the topic, and implement the adapter behind `EVENT_BUS=kafka` in a test environment only.
2. Replay the out-of-order scenario from "Where we stopped" against it, and the stuck-message scenario with a rigged failing handler.

**Done when** order 42's events arrive in order across two copies; the stuck `order.paid` blocks only its partition for about 15 seconds then dead-letters with the order id in the alert; winding the group back replays history into handlers that skip already-sent receipts; and `EVENT_BUS=redis` still runs the whole system unchanged.

## Before moving on
<!-- bite: 0971b656-ad59-441a-9eb3-30c1eae95ba0 -->

The bus question is settled for now — in `DECISIONS.md`, with the adapters in the repo and Redis Streams underneath — and the patterns (outbox, envelope, ack-after-work, idempotent handlers, a key per order) are what carry over to whichever broker comes next.

Back inside the services themselves, a new worry has been building since notifications started calling the API: those calls are the weakest link in the whole design. Part 6's first three lessons are about calling other services without letting their bad day become yours.

**Next:** [[backend/frameworks/fastapi/07-more-than-one-service/067-calling-services-safely-1|Calling Other Services Safely 1: Deadlines and Retries]]. Why slow is worse than down, a deadline on every call, and retries that back off.

## Related
<!-- bite: ea8bc04a-3043-4212-84bf-8de529829e6e -->

- [[backend/frameworks/fastapi/07-more-than-one-service/065-message-brokers-1|Previous: Message Brokers 1]]
- [[backend/10-messaging-and-async/05-kafka-1/index|Kafka 1]] — partitions and offsets from the ground up
- [[backend/10-messaging-and-async/07-azure-service-bus/index|Azure Service Bus]] — sessions and peek-lock, measured

## About this lesson
<!-- bite: 40699bf0-15f3-497f-a258-60f0ca4617ee -->

- **Not run yet:** written from [[backend/frameworks/express/07-more-than-one-service/066-message-brokers-2|Message Brokers 2]] in FastAPI/aiokafka idiom, and not run. Adaptations pinned: Kafka is spoken with **aiokafka** (async-native `AIOKafkaProducer`/`AIOKafkaConsumer`) over sync kafka-python (threadpool bridging) and confluent-kafka (C callbacks), publisher confirms via awaited `send_and_wait`, manual offset commits after handling (`enable_auto_commit=False`), order-id keyed partitions (6; assignment 3+3 / 2+2+1+1 / one idle at 7 asserted from the shared Express model), retry-in-place for about 15 s (1+2+4+8) then a dead topic with the order named in the alert. **Decision mirrors the other subjects: Mama Put stays on Redis Streams**, because the Postgres outbox already retains every published event (CQRS 2 replays from it) — Kafka's history would duplicate retention the API already owns; switch triggers (volume, multi-team replay, Azure) are written in `DECISIONS.md`. Live-check risks: aiokafka producer/consumer APIs and partitioner behaviour in the installed version, manual-commit crash-recovery semantics, offset-reset tooling against the container, and assignment behaviour as copies join/leave.
- **Level:** Advanced. Lesson 66, part 2 of 2 on message brokers, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers order per key and why parallel consumers break it, Kafka partitions keyed by order id via aiokafka, head-of-line blocking and retry-in-place-then-dead-letter, replay by offset reset, Azure Service Bus compared, and the decision to stay on Redis Streams with the outbox as history.
