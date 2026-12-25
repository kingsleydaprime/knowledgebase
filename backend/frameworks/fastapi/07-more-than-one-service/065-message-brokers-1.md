---
id: 82b884cf-fd17-46a9-abe1-1f6115abaa4d
---

# Message Brokers 1: RabbitMQ, Retries and Dead Letters

**A message broker is a server whose whole job is moving messages between programs: it takes them from senders, keeps them safe, routes them to the right queues, hands them to receivers, and deals with the ones that fail.**

## Before you start
<!-- bite: af4478f2-4862-4317-a3da-0ea624b8304c -->

You should have the notification platform from [[backend/frameworks/fastapi/07-more-than-one-service/064-splitting-out-a-microservice-4|Splitting Out a Microservice 4]], and the outbox, relay and consumer groups from parts 2 and 3.

This lesson applies RabbitMQ; it doesn't teach it from nothing. If exchanges, bindings and acks are new, read the core's [[backend/10-messaging-and-async/03-rabbitmq-1/index|RabbitMQ 1]], [[backend/10-messaging-and-async/04-rabbitmq-2/index|RabbitMQ 2]] and [[backend/10-messaging-and-async/08-dead-letter-queues-1/index|Dead-Letter Queues 1]] first.

After this lesson you will be able to:

1. Put Mama Put's events behind one small interface, so the broker can change without the handlers changing.
2. Publish from the outbox to RabbitMQ with publisher confirms, so "published" means the broker has it.
3. Retry a failed message after a pause that grows, without sending it to every other consumer again.
4. Send messages that can never work to a dead-letter queue at once, and the rest after their last retry.

## What a message broker is
<!-- bite: 84587e96-50e1-4572-a18c-55ecb0e69603 -->

When notifications can't reach the API, its consumer tries the same message again on the very next loop, and a message that can never work comes back forever. In Splitting Out a Microservice 3's practice you patched that by hand with `XPENDING`. So what does a tool built for messages give you instead, and what would Mama Put look like on it? **RabbitMQ is a broker built around exchanges (which route) and queues (which hold), with retries and dead letters as settings rather than code.** Redis Streams can do much of this, as Splitting Out a Microservice 3 showed, but you write the routing, the retry pauses and the dead letters yourself.

This is part 1 of 2 on message brokers. This part moves Mama Put's events onto RabbitMQ (behind the interface), to see what a broker does for us. Part 2 tries Kafka, which keeps events in order, compares Azure Service Bus, and decides.

## Where we stopped
<!-- bite: 57514be5-2c9a-40a7-a43b-3cdb54822bb5 -->

Three weak spots in the consumer from part 3, all in its process loop:

1. **Retries come back at once.** A handler that fails leaves its message pending; `XAUTOCLAIM` picks it up 60 seconds later, every time, however many times it has failed. If the API is down for ten minutes, that's ten tries per message, all at the same fixed pace.
2. **Dead letters are hand-made.** The practice counted deliveries with `XPENDING` and copied messages to `events:dead` after 5. It works, but it's code we wrote, test and maintain.
3. **A hopeless message is retried like a hopeful one.** If `GetContact` says the customer doesn't exist (`NOT_FOUND`), no amount of waiting will make them exist. That message should go straight to the dead letters.

## Think of it like this
<!-- bite: 564bb904-f882-4a11-ab05-3d35e68d681b -->

Think of a busy motor park.

Messages are passengers. The **exchange** is the park's caller, shouting destinations: "Ibadan! Ibadan!". Each **queue** is a bus loading for one route. A passenger for Ibadan is put on every bus that serves Ibadan, and each bus leaves at its own pace.

When a bus breaks down, its passengers don't go back to the caller to be shouted out again (then every bus to Ibadan would get them twice). They sit in a **waiting room** for that one bus: 10 minutes the first time, an hour the next. After the third breakdown, they're sent to the **station office**, where a person sorts out what's wrong.

**Where the picture stops working.** In the motor park, the waiting room is a room. In RabbitMQ, a waiting room is just another queue that nobody reads: messages sit there until their time runs out, and then RabbitMQ moves them back.

## Terms used in this lesson
<!-- bite: 6b5aabc4-5c29-4348-a35b-76fa1cf53a10 -->

1. **Exchange**: This is where publishers send messages. It holds nothing; it routes each message to the queues bound to it, by routing key.
2. **Queue**: This is where messages wait for a consumer. Each consumer group in Splitting Out a Microservice 3's sense becomes one queue here.
3. **Binding**: This is a rule joining a queue to an exchange, such as "send me every `order.*`".
4. **Publisher confirm**: This is the broker telling the publisher "I have stored this message". Without it, a publish can be lost and nobody knows.
5. **Dead-letter exchange**: This is where RabbitMQ sends a message that a queue gives up on: rejected, expired, or delivered too many times.
6. **Message TTL**: This is how long a message may wait in a queue before it expires. Expired messages go to the dead-letter exchange, which is how a delay queue works.

## Step 1: one interface for the bus
<!-- bite: f45502a2-51bb-42a2-a8e1-4946410c1824 -->

Before touching RabbitMQ, put the bus behind an interface, so handlers never know which broker they're on. In this subject the interface lives in the shared contracts workspace, `contracts/bus.py` (Protocols, as everywhere in this codebase):

```python
from typing import Protocol


class PermanentError(Exception):
    """Thrown by a handler when trying again can never help: dead-letter it now."""


class Publisher(Protocol):
    async def publish(self, event: Envelope, key: str) -> None:
        """key: what keeps related events together (the order id). Part 2 uses it."""
        ...

    async def close(self) -> None: ...


class Subscriber(Protocol):
    async def run(self, handle, stop: asyncio.Event) -> None: ...
```

`contracts/bus_redis.py` holds Splitting Out a Microservice 2–3's `XADD` relay and consumer loop, moved here unchanged and wrapped to fit. The relay calls `publisher.publish(envelope, row.data.orderId)` instead of `redis.xadd`, and notifications' composition root builds a subscriber and passes it the handler. Which one is picked by one setting, `EVENT_BUS=redis`, checked at start-up like every setting in Production Config and Docker 1.

Handlers now say what kind of failure they hit. In notifications' handlers, a customer the API doesn't know is permanent:

```python
try:
    customer = await customers.get_contact(data.customer_id)
except GrpcError as err:
    if err.code == grpc.StatusCode.NOT_FOUND:
        raise PermanentError(f"no customer {data.customer_id}") from err
    raise                                      # anything else: worth trying again
```

So do a template with a missing blank (Splitting Out 4) and an event that fails its Pydantic check. Everything else is treated as **transient**: it might work later.

## Step 2: RabbitMQ locally, and why aio-pika
<!-- bite: 5f07ab67-6834-4840-a724-2ce0bc918711 -->

Add RabbitMQ next to Postgres and the two Redis servers:

```bash
docker run -d --name mama-put-rabbit -p 5672:5672 -p 15672:15672 rabbitmq:4-management
```

Port 5672 is AMQP, the protocol programs speak. Port 15672 is the management page at `http://localhost:15672` (user `guest`, password `guest`, which only works from localhost). You'll watch queues fill and empty there.

Then `uv add aio-pika` in the workspace. Why aio-pika over pika, the older and better-known Python client? **pika is synchronous**: in an async app it would mean running every publish/consume in a threadpool — threads to manage, cancellation that doesn't exist, backpressure bookkeeping across a boundary. **aio-pika is async-native** (built on asyncio): coroutines in, coroutines out, on the same event loop as everything else in this subject. The same reasoning that picked `grpc.aio` over sync gRPC and redis-py's async client over its sync one. (Its API is a fluent asyncio spelling of AMQP: `await connect()`, `channel.queue_declare(...)`, `await exchange.publish(message, routing_key=...)`.)

## Step 2 (continued): Mama Put's layout on RabbitMQ
<!-- bite: 117025b7-e23d-45d8-ad96-e1d4a0f57160 -->

Each part of Splitting Out a Microservice 2–3's design has a RabbitMQ shape:

| Splitting Out a Microservice 2–3, on Redis | On RabbitMQ |
|---|---|
| The stream `events:orders` | A **topic exchange**, `mama-put.events`. It stores nothing; it routes. |
| The group `notifications` | A queue, `notifications.events`, bound to `order.*` and `promotion.*` |
| The group `partner-webhooks` | A queue, `api.partner-webhooks`, bound to `order.ready` only |
| Copies sharing a group | Several consumers on one queue; RabbitMQ gives each message to one |
| `XACK` | `ack` |
| `XAUTOCLAIM` after 60 s | Automatic: when a consumer's connection drops, its unacked messages go back to the queue |
| `events:dead` | A queue, `notifications.dead` |

The routing key is the event's type. Notice the partner-webhooks queue is now **bound only to what it wants**: it never sees `order.paid` or `promotion.published` at all. On Redis, every group read every event and ignored most of them.

Declaring it in code (aio-pika): declaring something that already exists with the same settings does nothing, so every copy of every service can run it:

```python
DELAYS_MS = [10_000, 60_000, 300_000]        # 10 s, 1 min, 5 min


async def declare_queue(channel, queue: str, patterns: list[str]) -> None:
    exchange = await channel.declare_exchange("mama-put.events", aio_pika.ExchangeType.TOPIC, durable=True)
    q = await channel.declare_queue(queue, durable=True, arguments={"x-queue-type": "quorum"})
    for p in patterns:
        await q.bind(exchange, routing_key=p)

    # One waiting room per delay. Nobody consumes them; when a message's time is up,
    # RabbitMQ dead-letters it through the default exchange ("") straight back to `queue`.
    for ms in DELAYS_MS:
        await channel.declare_queue(f"{queue}.retry.{ms // 1000}s", durable=True, arguments={
            "x-queue-type": "quorum",
            "x-message-ttl": ms,
            "x-dead-letter-exchange": "",
            "x-dead-letter-routing-key": queue,
        })
    await channel.declare_queue(f"{queue}.dead", durable=True, arguments={"x-queue-type": "quorum"})
```

Notifications calls `declare_queue(ch, "notifications.events", ["order.*", "promotion.*"])`; the API's worker calls `declare_queue(ch, "api.partner-webhooks", ["order.ready"])`.

**Quorum queues** keep their messages on disk and, in a cluster, on several servers, so a broker restart loses nothing. They're RabbitMQ 4's recommended kind for anything that matters. The core's [[backend/10-messaging-and-async/04-rabbitmq-2/index|RabbitMQ 2]] shows a restart with and without them.

## Step 3: publishing with confirms
<!-- bite: 68d76584-4cd7-4152-a929-03e9f4af0ba5 -->

The relay from Splitting Out a Microservice 2 marked a row published after `XADD` returned. With RabbitMQ, `publish` returning only means the message is in a buffer in your own process. If the connection drops a moment later, it's gone, and the outbox row says it was sent.

**Publisher confirms** fix that: the broker answers each message once it's safely stored (for a quorum queue, written to disk). aio-pika's channel confirms by default behaviour in this spelling — `publish` awaits the broker's ack and raises on nack/disconnect:

```python
async def publish(self, event: Envelope, key: str) -> None:
    message = aio_pika.Message(
        body=json.dumps(event.model_dump()).encode(),
        delivery_mode=aio_pika.DeliveryMode.PERSISTENT,   # written to disk, not only memory
        message_id=str(event.id),                          # consumers skip repeats by it
        content_type="application/json",
        headers={"x-order-key": key},
    )
    await self._exchange.publish(message, routing_key=event.type)   # awaits the broker's confirm
```

The relay only sets `published_at` after `publish` resolves, so a lost connection means the row is published again next time. The same at-least-once deal as before, and the same reason every consumer skips event ids it has handled. (Every message is `persistent`, carries `messageId=event.id` and a header with the order key, exactly as the layout above needs.)

Waiting for a confirm after every message is slow when there's a backlog. The relay can publish its batch of up to 100 rows, then mark all 100 published once the batch's confirms are in. If any failed, it throws, and the whole batch goes again: duplicates, never losses.

## Step 4: consuming, and what a failure does
<!-- bite: d73f8b2b-620f-4801-bd4a-9e91a504ccdf -->

The subscriber is short. What matters is what happens when the handler throws:

```python
async def on_message(self, message: aio_pika.IncomingMessage) -> None:
    async with message.process(requeue=False):       # ack on success; no auto-requeue on failure
        attempt = int(message.headers.get("x-attempt", 1))
        try:
            await self._handle(parse_envelope(message.body))
        except PermanentError:
            await self._copy_to(f"{self._queue}.dead", message, attempt, "permanent")
        except Exception as err:
            nxt = retry_queue_for(self._queue, attempt)   # .retry.10s, .60s, .300s, then .dead
            await self._copy_to(nxt, message, attempt + 1, str(err))
```

Three details carry the lesson:

1. **`sendToQueue` (a direct copy to one queue), not publish to the exchange.** A failed message goes back only to the queue that failed it. If it went back through `mama-put.events`, the partner-webhooks queue would get a second copy of an event it had already handled.
2. **Copy, confirm, then ack.** If the consumer crashes after the copy is stored but before the ack, the message exists twice: once in the retry queue, once back in the main queue. That's a duplicate, which the handlers already survive. The other order (ack, then copy) could lose it.
3. **`prefetch` (channel QoS, `await channel.set_qos(prefetch_count=10)`)** is Calling Other Services Safely 2's bulkhead for messages: one copy of notifications holds at most 10 unfinished messages, so a slow handler can't pull the whole queue into one process's memory.

`retry_queue_for(queue, attempt)` returns `.retry.10s` after attempt 1, `.retry.60s` after attempt 2, `.retry.300s` after attempt 3, and `.dead` after attempt 4.

## Seeing one message's retries
<!-- bite: 870c1530-559c-4131-89ff-dddc585afb1a -->

A receipt for order 42, while the API is down for six minutes.

![The order.paid event for order 42 fails at 0 s because the API is down; it waits 10 s in retry.10s and fails again at about 10 s (0 + 10); it waits 60 s and fails at about 70 s (10 + 60); it waits 300 s and at about 370 s (70 + 300) the API is back and the receipt is planned; had attempt 4 failed too, the message would have gone to notifications.events.dead; a NOT_FOUND customer goes to dead at once on attempt 1](../../../images/fa-rabbit-retries.svg)

## Step 4 (continued): the dead-letter queue, and the safety net
<!-- bite: 40abdff4-9540-456c-8c03-743312c8f9c5 -->

`notifications.events.dead` is a queue nobody consumes automatically. Each message in it carries its last error and attempt count in its headers (`x-attempt`, `x-last-error`), so a person can see why it died. Two admin actions, on notifications' internal admin routes from part 4:

1. **Look**: `GET /admin/dead-letters` reads a page of messages without removing them (read them with `basic_get`, then `nack` each one with `requeue=True` to put it back; without requeue, RabbitMQ would delete it).
2. **Replay**: `POST /admin/dead-letters/replay` moves them back to `notifications.events` with `x-attempt` reset to 1, once the cause is fixed.

Count it as an alert, too: a dead-letter queue that's growing means something is broken that retries can't fix. Observability 2 graphs it.

One more thing RabbitMQ 4 does for free: a quorum queue counts deliveries itself, and after **20** returns (its default `x-delivery-limit`) it drops or dead-letters the message. That catches the one case our code can't: a message that crashes the whole process every time, so `except` never runs. Give the main queue `"x-delivery-limit": 10` and dead-letter routing to `notifications.events.dead`, so even that kind of message ends up somewhere a person can see it. The core's [[backend/10-messaging-and-async/08-dead-letter-queues-1/index|Dead-Letter Queues 1]] shows this net catching a poison message.

## Step 5: what RabbitMQ gave us, and what it cost
<!-- bite: bce43096-04fa-4b13-94b9-c997b7337ea0 -->

Compare with Splitting Out a Microservice 3's Redis consumer:

| | Redis Streams (Splitting Out a Microservice 2–3) | RabbitMQ |
|---|---|---|
| Routing | Every group reads every event and ignores most | Each queue gets only what it's bound to |
| Retry pause | One fixed 60 s, by our `XAUTOCLAIM` | 10 s, 1 min, 5 min, by queue settings |
| Dead letters | Our code, counting `XPENDING` | A queue, plus a delivery limit as a safety net |
| Crashed consumer's messages | Our `XAUTOCLAIM` loop | Back in the queue when the connection drops |
| Keeping old events | Yes, the last ~100,000 | No: an acked message is gone |
| Another thing to run | No, Redis was already there | Yes: a broker to run, watch, back up and upgrade |

The last two rows matter most. RabbitMQ **forgets** a message once every queue has acked it, so you can't replay last week's events into a new consumer. And it's a new piece of infrastructure, with its own failure modes, for a business that sells rice. Part 2 weighs Kafka against both, and makes the choice.

## The Python in this lesson
<!-- bite: 7a33fa3f-774d-4d41-b917-817b010ae149 -->

1. **`aio_pika.connect()` + channel**: One asyncio connection, channels multiplexed over it. The async-native choice over sync pika — no threadpool between our coroutines and the broker.
2. **`message.process(requeue=False)`**: aio-pika's ack context manager: exit normally acks; an exception inside *rejects* without requeue (our copy-then-ack ordering stays in our hands).
3. **`await channel.set_qos(prefetch_count=10)`**: The prefetch bulkhead — at most 10 unacked deliveries to this consumer at once.
4. **`x-message-ttl` + dead-letter routing to "":** A queue nobody reads, whose expiry *is* the delay. The retry queues are configuration, not code.
5. **`headers["x-attempt"]`**: Attempt counting rides in message headers, incremented on each copy — the broker's own delivery-limit net counts deliveries independently of it.

## Your project so far
<!-- bite: 79920c35-c567-4faa-a10c-1f9c8ecb1bb6 -->

```text
mama-put/
├── contracts/
│   ├── bus.py                 ← NEW: Publisher/Subscriber Protocols, PermanentError
│   └── bus_redis.py             ← Splitting Out 2–3's relay+consumer, wrapped to the interface
├── api + notifications          ← EVENT_BUS picks the adapter at startup (redis stays the default)
└── bus-rabbit (adapter)         ← contracts/bus_rabbit.py: declares exchange/queues/retries/dead, confirms, prefetch
```

Only the new and changed files are shown. `EVENT_BUS=redis` remains the running choice; RabbitMQ exists behind the interface, tested against a container.

## Common mistakes
<!-- bite: 8c6357e5-a9de-4d26-881d-a2c40664b739 -->

1. **Retrying through the exchange.** A failed message re-enters routing and every bound queue gets it again. Copy back to the *one* queue that failed it.
2. **Acking before the retry copy is confirmed.** Copy, confirm, then ack — duplicates are survivable, losses are not.
3. **No delivery limit.** A message that crashes the consumer process never reaches `except`. The broker's own count is the safety net.
4. **Treating the broker as storage.** Once acked, RabbitMQ forgets. History lives in our outbox; the broker is transport.
5. **Sync pika in an async app.** Threads and un-cancellable calls across the loop boundary. aio-pika, or stay on Redis.

## Check your understanding
<!-- bite: 0f9ba948-0619-4d74-8224-cbf3e120003e -->

Try each one before you open the answer.

1. <!-- q: exact id="3dbddb94" answer="370" -->
   A message fails at 0 s, ~10 s and ~70 s, waiting 10 s, 60 s then 300 s between tries. At about how many seconds is attempt 4?

   <details><summary>Answer</summary>

   About 370 s (70 + 300). The fourth try is the last: handled, or dead-lettered.

   </details>

2. <!-- q: mcq id="348e1b08" -->
   `GetContact` returns NOT_FOUND for a customer. The handler raises `PermanentError`. Where does the message go, and when?

   - [x] Straight to `notifications.events.dead`, on attempt 1
   - [ ] To `retry.10s`, then through the delays
   - [ ] Back to the exchange for other queues
   - [ ] It is acked and dropped silently

   <details><summary>Answer</summary>

   `PermanentError` short-circuits the retry queues: waiting can't make a nonexistent customer exist, so it dead-letters at once, carrying the error in its headers.

   </details>

3. <!-- q: open id="7864abe5" -->
   Why must a failed message be copied back to its own queue (`sendToQueue`) rather than republished to the exchange?

   <details><summary>Answer</summary>

   Republishing would route it by type again — `order.ready` would land in `api.partner-webhooks` a second time, double-handled. The retry queues belong to one consumer's queue, so the copy goes straight there.

   </details>

4. <!-- q: exact id="627e985f" answer="10" accept="ten" -->
   A message crashes the consumer process every time, so no `except` block ever runs. The queue's own delivery limit (as configured in this lesson) dead-letters it after how many deliveries?

   <details><summary>Answer</summary>

   10 (our `"x-delivery-limit": 10` on the quorum queue; RabbitMQ's default is 20). The broker counts deliveries itself, catching the poison messages application code never sees.

   </details>

5. <!-- q: open id="a92bf221" -->
   Why aio-pika and not pika in this codebase?

   <details><summary>Answer</summary>

   pika is synchronous: it would force threadpool bridging, un-cancellable blocking calls, and prefetch bookkeeping across the loop boundary. aio-pika is async-native on the same event loop as our services — the same reasoning that picked `grpc.aio` and redis-py's async client.

   </details>

## Practice
<!-- bite: 83335c6f-9d53-436b-8b04-54291c8d0992 -->

1. Add the `contracts/bus.py` interface, wrap Redis behind it (`EVENT_BUS=redis` default), and mark permanent failures in the handlers.
2. Run RabbitMQ locally, implement the adapter, and replay Splitting Out 3's consumer tests against it.

**Done when** both adapters pass the same handler tests; with the API down, a receipt's retries land at about 0/10/70/370 seconds in the management UI; a NOT_FOUND customer dead-letters on attempt 1; and `EVENT_BUS` unchanged still runs the whole system on Redis.

## Before moving on
<!-- bite: 3e913131-7727-4bdf-9738-fbcab5c050c0 -->

Behind one small interface, Mama Put's events can travel over RabbitMQ with growing retry pauses and real dead letters — and the handlers didn't change.

But part 1's retries created a new problem while solving the old ones: Ada heard "your food is ready" before her receipt. Order matters more than it looked, and Kafka is the broker that promises it — at a price. Part 2 weighs all four buses and decides what Mama Put actually runs.

**Next:** [[backend/frameworks/fastapi/07-more-than-one-service/066-message-brokers-2|Message Brokers 2: Kafka, Order and Choosing]]. Partitions keyed by order id, what keeping order costs, Azure Service Bus compared, and the decision.

## Related
<!-- bite: bc5d9417-6289-4550-95ae-cab95e63b867 -->

- [[backend/frameworks/fastapi/07-more-than-one-service/064-splitting-out-a-microservice-4|Previous: Splitting Out a Microservice 4]]
- [[backend/10-messaging-and-async/03-rabbitmq-1/index|RabbitMQ 1]] — exchanges and bindings from the ground up
- [[backend/10-messaging-and-async/08-dead-letter-queues-1/index|Dead-Letter Queues 1]] — the delivery-limit safety net, measured

## About this lesson
<!-- bite: 080555b2-c58a-4523-8fef-b91b573e783d -->

- **Not run yet:** written from [[backend/frameworks/express/07-more-than-one-service/065-message-brokers-1|Message Brokers 1]] in FastAPI/aio-pika idiom, and not run. Adaptations pinned: the bus sits behind `Publisher`/`Subscriber` Protocols in the shared contracts package (Redis adapter from Splitting Out 2–3 stays the default behind `EVENT_BUS=redis`); RabbitMQ is spoken with **aio-pika** (async-native) rather than sync pika bridged through a threadpool, for the same reason as `grpc.aio` and redis-py's async client; publisher confirms gate the outbox `published_at` marking, retries are TTL waiting-room queues copied back only to the failing queue (10 s/60 s/300 s → attempts at about 0/10/70/370 s, asserted in the diagram script from the shared Express model), permanent failures (`PermanentError`, e.g. `NOT_FOUND` contact) dead-letter at once, and a quorum-queue `x-delivery-limit` safety net catches process-crashing poison messages. Live-check risks: aio-pika declaration/confirm/prefetch APIs in the installed version, TTL dead-letter routing through the default exchange, delivery-limit counting semantics, and confirm batching behaviour of the relay under backlog.
- **Level:** Advanced. Part 1 of 2 on message brokers, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers one bus interface in contracts, RabbitMQ layout (topic exchange, per-consumer queues, retry waiting rooms, dead letters), publisher confirms from the outbox relay, copy-confirm-ack consumption with growing pauses, the delivery-limit safety net, and what a broker costs versus Redis Streams.
