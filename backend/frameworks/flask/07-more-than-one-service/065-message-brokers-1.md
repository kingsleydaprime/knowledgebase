---
id: 8d01c34e-9823-40dc-9a0b-abc9e2032323
---

# Message Brokers 1: RabbitMQ, Retries and Dead Letters

**A message broker is a server whose whole job is moving messages between programs: it takes them from senders, keeps them safe, routes them to the right queues, hands them to receivers, and deals with the ones that fail.**

## Before you start
<!-- bite: 32779236-8b55-411f-a7e9-6798ac013582 -->

You should have the notification platform from [[backend/frameworks/flask/07-more-than-one-service/064-splitting-out-a-microservice-4|Splitting Out a Microservice 4: A Notification Platform]], and the outbox, relay and consumer groups from [[backend/frameworks/flask/07-more-than-one-service/063-splitting-out-a-microservice-3|Splitting Out 3]].

This lesson applies RabbitMQ; it doesn't teach it from nothing. If exchanges, bindings and acks are new, read the core's [[backend/10-messaging-and-async/03-rabbitmq-1/index|RabbitMQ 1]], [[backend/10-messaging-and-async/04-rabbitmq-2/index|RabbitMQ 2]] and [[backend/10-messaging-and-async/08-dead-letter-queues-1/index|Dead-Letter Queues 1]] first.

After this lesson you will be able to:

1. Put Mama Put's events behind one small interface, so the broker can change without the handlers changing.
2. Publish from the outbox to RabbitMQ with publisher confirms, so "published" means the broker has it.
3. Retry a failed message after a pause that grows, without sending it to every other consumer again.
4. Send messages that can never work to a dead-letter queue at once, and the rest after their last retry.

## What a message broker is
<!-- bite: d7c73c2c-e0d9-4bb1-bb16-e6ea8d874aa7 -->

When notifications can't reach the API, its consumer tries the same message again after one fixed pause, and a message that can never work comes back forever until the delivery count saves it. In part 3 you patched that by hand with `xpending_range`. So what does a tool built for messages give you instead, and what would Mama Put look like on it? **RabbitMQ is a broker built around exchanges (which route) and queues (which hold), with retries and dead letters as settings rather than code.** Redis Streams can do much of this, as Splitting Out 3 showed, but you write the routing, the retry pauses and the dead letters yourself.

This is part 1 of 2 on message brokers. This part moves Mama Put's events onto RabbitMQ, to see what a broker does for us. Part 2 tries Kafka, which keeps events in order, compares Azure Service Bus, and decides what Mama Put actually runs.

## Where we stopped
<!-- bite: 5d369157-a421-40d8-867a-c61e70b8ee33 -->

Three weak spots in the consumer from part 3, all in its loop:

1. **Retries come back at one pace.** A handler that fails leaves its message pending; `xautoclaim` picks it up 60 seconds later, every time, however many times it has failed. If the API is down for ten minutes, that's ten tries per message, all at the same pace.
2. **Dead letters are hand-made.** Part 3 counted deliveries with `xpending_range` and copied messages to `events:dead` after 5. It works, but it's code we wrote, test and maintain.
3. **A hopeless message is retried like a hopeful one.** If `GetContact` says the customer doesn't exist (status `NOT_FOUND`), no amount of waiting will make them exist. That message should go straight to the dead letters.

## Think of it like this
<!-- bite: 5d80e2ec-234e-43f0-9a8b-588519cef02d -->

Think of a busy motor park.

Messages are passengers. The **exchange** is the park's caller, shouting destinations: "Ibadan! Ibadan!". Each **queue** is a bus loading for one route. A passenger for Ibadan is put on every bus that serves Ibadan, and each bus leaves at its own pace.

When a bus breaks down, its passengers don't go back to the caller to be shouted out again (then every bus to Ibadan would get them twice). They sit in a **waiting room** for that one bus: ten minutes the first time, an hour the next. After the third breakdown, they're sent to the **station office**, where a person sorts out what's wrong.

**Where the picture stops working.** In the motor park, the waiting room is a room. In RabbitMQ, a waiting room is just another queue that nobody reads: messages sit there until their time runs out, and then RabbitMQ moves them back.

## Terms used in this lesson
<!-- bite: 5ceabd7f-e9f7-4bd8-8724-d22daa0cb256 -->

1. **Exchange**: This is where publishers send messages. It holds nothing; it routes each message to the queues bound to it, by routing key.
2. **Queue**: This is where messages wait for a consumer. Each consumer group in Splitting Out 3's sense becomes one queue here.
3. **Binding**: This is a rule joining a queue to an exchange, such as "send me every `order.*`".
4. **Publisher confirm**: This is the broker telling the publisher "I have stored this message". Without it, a publish can be lost and nobody knows.
5. **Dead-letter exchange**: This is where RabbitMQ sends a message that a queue gives up on: rejected, expired, or delivered too many times.
6. **Message time to live (TTL)**: This is how long a message may wait in a queue before it expires. Expired messages go to the dead-letter exchange, which is how a delay queue works.

## Step 1: one interface for the bus
<!-- bite: 7ab0ec7d-e2cc-45db-8bac-bdc57633b5fc -->

Before touching RabbitMQ, put the bus behind an interface, so handlers never know which broker they're on. A new package, `bus/`, beside `contracts/` in this subject's one uv project (part 1 of this arc chose one project over a workspace restructure, and the choice still holds — the boundary is the interface, not the folder move):

```python
# bus/bus.py
from typing import Protocol


class PermanentError(Exception):
    """Raised by a handler when trying again can never help: dead-letter it now."""


class Publisher(Protocol):
    def publish(self, envelope: dict, key: str) -> None:
        """Store one event, confirmed by the broker, or raise."""
        ...

    def close(self) -> None: ...


class Subscriber(Protocol):
    def run(self, handle, stop) -> None:
        """Consume until `stop` (a threading.Event) is set. Blocking: run on a thread."""
        ...
```

`bus/redis.py` holds Splitting Out 2–3's `XADD` relay publisher and consumer loop, moved here unchanged and wrapped to fit. The relay calls `publisher.publish(envelope, str(row.data.orderId))` instead of `xadd`, and the notifications factory builds a subscriber thread and passes it the handler. Which one is picked by one setting, `EVENT_BUS=redis`, read in the composition root like every other setting.

Handlers now say what kind of failure they hit. In `notifications/handlers.py`, a customer the API doesn't know is permanent:

```python
import grpc
from bus.bus import PermanentError

try:
    customer = deps.customers.get_contact(data.customer_id)
except grpc.RpcError as err:
    if err.code() == grpc.StatusCode.NOT_FOUND:
        raise PermanentError(f"no customer {data.customer_id}") from err
    raise              # anything else: worth trying again
```

So do a template with a missing blank (Step 1 of Splitting Out 4) and an event that fails its pydantic check. Everything else is treated as **transient**: it might work later.

## Step 2: RabbitMQ locally — and which Python client, said aloud
<!-- bite: c16d1bc5-c897-41ac-8876-6f20357bca22 -->

Add RabbitMQ next to Postgres and the two Redis servers:

```bash
docker run -d --name mama-put-rabbit -p 5672:5672 -p 15672:15672 rabbitmq:4-management
```

Port 5672 is AMQP (Advanced Message Queuing Protocol, the protocol programs speak). Port 15672 is the management page at `http://localhost:15672` (user `guest`, password `guest`, which only works from localhost). You'll watch queues fill and empty there.

Then `uv add pika`. The client choice is this subject's to make aloud: **pika, the synchronous client**, over the async `aio-pika` the FastAPI sibling chose. There is no event loop in threaded Flask for an async client to live on; pika's blocking calls are honest here because the consumer already runs on its own thread and the relay on its own loop thread, where blocking is exactly what they do. An async broker client would need a loop thread translating back and forth for zero benefit.

**Honest scope:** the RabbitMQ adapter below is *written-not-run* — it is queued in LIVE-RUNS against the container above, and you should run its walk before trusting it in anger. Everything it relies on (confirms, retry queues by TTL, quorum queues) is the layout the core's RabbitMQ lessons prove; what is new here is only the pika spelling of it.

## Step 2 (continued): Mama Put's layout on RabbitMQ
<!-- bite: e5f6756a-8920-403a-a200-27131121f55d -->

Each part of Splitting Out 2–3's design has a RabbitMQ shape:

| Splitting Out 2–3, on Redis | On RabbitMQ |
|---|---|
| The stream `events:orders` | A **topic exchange**, `mama-put.events`. It stores nothing; it routes. |
| The group `notifications` | A queue, `notifications.events`, bound to `order.*` and `promotion.*` |
| The group `partner-webhooks` | A queue, `api.partner-webhooks`, bound to `order.ready` only |
| Copies sharing a group | Several consumers on one queue; RabbitMQ gives each message to one |
| `xack` | `basic_ack` |
| `xautoclaim` after 60 s | Automatic: when a consumer's connection drops, its unacked messages go back to the queue |
| `events:dead` | A queue, `notifications.dead` |

The routing key is the event's type. Notice the partner-webhooks queue is now **bound only to what it wants**: it never sees `order.paid` or `promotion.published` at all. On Redis, every group read every event and ignored most of them.

## Step 2 (continued): declaring it in code
<!-- bite: 133a2084-f2fc-4af1-84cf-40665dc9e94b -->

`bus/rabbitmq.py` declares everything at start-up. Declaring something that already exists with the same settings does nothing, so every copy of every service can run it:

```python
import pika

EXCHANGE = "mama-put.events"
DELAYS_MS = [10_000, 60_000, 300_000]        # 10 s, 1 min, 5 min


def declare_queue(channel, queue: str, patterns: list[str]) -> None:
    channel.exchange_declare(exchange=EXCHANGE, exchange_type="topic", durable=True)
    channel.queue_declare(queue=queue, durable=True, arguments={
        "x-queue-type": "quorum",
        "x-delivery-limit": 10,
        "x-dead-letter-exchange": "",
        "x-dead-letter-routing-key": f"{queue}.dead",
    })
    for pattern in patterns:
        channel.queue_bind(queue=queue, exchange=EXCHANGE, routing_key=pattern)

    # One waiting room per delay. Nobody consumes them; when a message's time is up,
    # RabbitMQ dead-letters it through the default exchange ("") straight back to `queue`.
    for ms in DELAYS_MS:
        channel.queue_declare(queue=f"{queue}.retry.{ms // 1000}s", durable=True, arguments={
            "x-queue-type": "quorum",
            "x-message-ttl": ms,
            "x-dead-letter-exchange": "",
            "x-dead-letter-routing-key": queue,
        })
    channel.queue_declare(queue=f"{queue}.dead", durable=True,
                          arguments={"x-queue-type": "quorum"})
```

Notifications calls `declare_queue(channel, "notifications.events", ["order.*", "promotion.*"])`; the API's worker calls it for `api.partner-webhooks` bound to `order.ready` only.

**Quorum queues** keep their messages on disk and, in a cluster, on several servers, so a broker restart loses nothing. They're RabbitMQ 4's recommended kind for anything that matters. The core's [[backend/10-messaging-and-async/04-rabbitmq-2/index|RabbitMQ 2]] shows a restart with and without them.

## Seeing the layout
<!-- bite: 256ba81b-a013-4df6-afd0-f5d18cf382be -->

One exchange, two consumers' queues, and each queue's own waiting rooms.

![The relay publishes to the topic exchange mama-put.events with the event type as routing key; the queue notifications.events is bound to order.* and promotion.* and the queue api.partner-webhooks to order.ready only; a failed notifications message is copied only back to its own queue's retry queues at 10, 60 and 300 seconds, each sending it back when its time runs out; after the last retry, or at once for a permanent error, it goes to notifications.events.dead.](../../../images/fl10-rabbit-layout.svg)

## Step 3: publishing with confirms
<!-- bite: 0e500f36-10cf-4b4e-bce5-8d7ce824e8fb -->

The relay from Splitting Out 2 marked a row published after `XADD` returned. With RabbitMQ, `basic_publish` returning only means the message is in a buffer in your own process. If the connection drops a moment later, it's gone, and the outbox row says it was sent.

**Publisher confirms** fix that: the broker answers each message once it's safely stored (for a quorum queue, written to disk). With pika, enabling confirms makes `basic_publish` itself synchronous: it returns `True` on the broker's ack and raises on a nack or an unroutable message. (That per-message shape *is* the pinned difference from the Express and FastAPI siblings, whose clients confirm a whole batch with one await: pika has no batch-confirm call to make, so the relay confirms row by row and marks each row published as its own confirm lands — slower under a huge backlog, never wrong.)

```python
# bus/rabbitmq.py (publisher half)
class RabbitPublisher:
    def __init__(self, url: str):
        self._connection = pika.BlockingConnection(pika.URLParameters(url))
        self._channel = self._connection.channel()
        self._channel.exchange_declare(exchange=EXCHANGE, exchange_type="topic", durable=True)
        self._channel.confirm_delivery()          # basic_publish now waits for the broker

    def publish(self, envelope: dict, key: str) -> None:
        confirmed = self._channel.basic_publish(
            exchange=EXCHANGE,
            routing_key=envelope["type"],
            body=json.dumps(envelope).encode(),
            properties=pika.BasicProperties(
                delivery_mode=2,                  # persistent: on disk, not only memory
                message_id=envelope["id"],        # consumers skip repeats by it
                content_type="application/json",
                headers={"x-order-key": key},
            ),
            mandatory=True,                       # unroutable -> an error, not a silent drop
        )
        if not confirmed:
            raise RuntimeError(f"broker did not confirm {envelope['type']}")

    def close(self) -> None:
        self._channel.close()
        self._connection.close()
```

The relay only sets `published_at` after `publish` returns without raising, so a lost connection means the row is published again next time. The same at-least-once deal as before, and the same reason every consumer skips event ids it has handled.

## Step 4: consuming, and what a failure does
<!-- bite: 029eb694-b67a-435c-8fb6-fa0910603b5f -->

The subscriber is a pika callback on the consumer thread. What matters is what happens when the handler raises:

```python
# bus/rabbitmq.py (subscriber half)
def retry_queue_for(queue: str, attempt: int) -> str:
    if attempt <= 1:
        return f"{queue}.retry.10s"
    if attempt == 2:
        return f"{queue}.retry.60s"
    if attempt == 3:
        return f"{queue}.retry.300s"
    return f"{queue}.dead"


class RabbitSubscriber:
    def __init__(self, url: str, queue: str, patterns: list[str]):
        self._connection = pika.BlockingConnection(pika.URLParameters(url))
        self._channel = self._connection.channel()
        declare_queue(self._channel, queue, patterns)
        self._channel.confirm_delivery()
        self.queue = queue

    def run(self, handle, stop) -> None:
        import threading
        ch = self._channel
        ch.basic_qos(prefetch_count=10)           # at most 10 unacked at once

        def on_message(channel, method, properties, body):
            attempt = int((properties.headers or {}).get("x-attempt", 1))
            try:
                handle(parse_envelope(body))      # raises PermanentError on bad JSON/shape
            except PermanentError as err:
                self._copy_to(f"{self.queue}.dead", body, properties, attempt + 1, str(err))
                channel.basic_ack(method.delivery_tag)
            except Exception as err:              # noqa: BLE001 - transient: retry with a pause
                self._copy_to(retry_queue_for(self.queue, attempt), body, properties,
                              attempt + 1, str(err))
                channel.basic_ack(method.delivery_tag)
            else:
                channel.basic_ack(method.delivery_tag)

        ch.basic_consume(queue=self.queue, on_message_callback=on_message, auto_ack=False)
        # start_consuming blocks this thread; arrange the stop from the stop event
        watcher = threading.Thread(target=self._watch_stop, args=(stop,), daemon=True)
        watcher.start()
        ch.start_consuming()
```

Three details carry the lesson, and a fourth is this subject's sync tax:

1. **`basic_publish` to the queue, not to the exchange.** A failed message goes back only to the queue that failed it. If it went back through `mama-put.events`, the partner-webhooks queue would get a second copy of an event it had already handled.
2. **Copy, confirm, then ack.** If the consumer crashes after the copy is stored but before the ack, the message exists twice: once in the retry queue, once back in the main queue. That's a duplicate, which the handlers already survive. The other order (ack, then copy) could lose it.
3. **`prefetch_count=10`** is Calling Other Services Safely 2's bulkhead for messages: one copy of notifications holds at most 10 unfinished messages, so a slow handler can't pull the whole queue into one process's memory.
4. **Stopping a blocking consume takes a second thread.** `start_consuming()` never returns on its own, so `_watch_stop` waits on the stop event and then asks the connection — from its own thread, with `connection.add_callback_threadsafe(channel.stop_consuming)` — to unwind. That two-thread dance is the sync client's shape of Express's `while (!isStopped()) sleep(1000)`, and it is exactly why the consumer owns a thread instead of sharing one.

`retry_queue_for(queue, attempt)` returns `.retry.10s` after attempt 1, `.retry.60s` after attempt 2, `.retry.300s` after attempt 3, and `.dead` after attempt 4.

## Seeing one message's retries
<!-- bite: c12c5613-b06c-4199-9d16-3b55dd3f6000 -->

A receipt for order 42, while the API is down for six minutes.

![A failed order.paid message for order 42 on RabbitMQ: attempt 1 at 0 seconds fails because the API is down; it waits 10 seconds in retry.10s and attempt 2 fails at about 10 seconds; it waits 60 seconds and attempt 3 fails at about 70 seconds; it waits 300 seconds and attempt 4 at about 370 seconds succeeds once the API is back; had attempt 4 failed too, the message would have gone to the dead-letter queue, and a permanent failure goes there on attempt 1.](../../../images/fl10-rabbit-retries.svg)

## Step 4 (continued): the dead-letter queue, and the safety net
<!-- bite: 4bd85d23-11e0-4014-82ba-a3f6c9610bdf -->

`notifications.events.dead` is a queue nobody consumes automatically. Each message in it carries its last error and attempt count in its headers, so a person can see why it died. Two admin actions, on notifications' internal admin routes from Splitting Out 4:

1. **Look**: `GET /admin/dead-letters` uses a channel's `basic_get` to read a page of messages without removing them, then `basic_nack`s each back with `requeue=True`.
2. **Replay**: `POST /admin/dead-letters/replay` moves them back to `notifications.events` with `x-attempt` reset to 1, once the cause is fixed.

Count it as an alert, too: a dead-letter queue that's growing means something is broken that retries can't fix. Observability 2 graphs it.

One more thing RabbitMQ 4 does for free: a quorum queue counts deliveries itself, and after **20** returns (its default delivery limit) it drops or dead-letters the message. That catches the one case our code can't: a message that crashes the whole process every time, so the `except` never runs. Give the main queue `"x-delivery-limit": 10` and the dead-letter settings shown in Step 2, so even that kind of message ends up somewhere a person can see it. The core's [[backend/10-messaging-and-async/08-dead-letter-queues-1/index|Dead-Letter Queues 1]] shows this net catching a poison message.

## Step 5: what RabbitMQ gave us, and what it cost
<!-- bite: e3f2398f-51cb-43e7-aba2-bd338e656e78 -->

Compare with Splitting Out 3's Redis consumer:

| | Redis Streams (Splitting Out 2–3) | RabbitMQ |
|---|---|---|
| Routing | Every group reads every event and ignores most | Each queue gets only what it's bound to |
| Retry pause | One fixed 60 s, by our `xautoclaim` | 10 s, 1 min, 5 min, by queue settings |
| Dead letters | Our code, counting deliveries | A queue, plus a delivery limit as a safety net |
| Crashed consumer's messages | Our `xautoclaim` loop | Back in the queue when the connection drops |
| Keeping old events | Yes, the last ~100,000 | No: an acked message is gone |
| Another thing to run | No, Redis was already there | Yes: a broker to run, watch, back up and upgrade |

The last two rows matter most. RabbitMQ **forgets** a message once every queue has acked it, so you can't replay last week's events into a new consumer. And it's a new piece of infrastructure, with its own failure modes, for a business that sells rice.

## The Python in this lesson
<!-- bite: 8e791e02-bc57-45ec-88a5-f3f7bb111c0e -->

1. **`channel.confirm_delivery()` then a bare `basic_publish`**: enabling confirms changes the call's contract — it now blocks until the broker acks (for a quorum queue, until it's on disk) and raises or returns falsy otherwise. The relay code around it doesn't change shape; only what "returned" promises does.
2. **`pika.BasicProperties(delivery_mode=2, message_id=..., headers={...})`**: the AMQP properties bag. `delivery_mode=2` is "persistent", `message_id` is our envelope id, and `x-order-key` is the partition hint Part 2 (Kafka) will use for real.
3. **`except PermanentError` before `except Exception`**: the permanent branch dead-letters at once; the general branch copies to the retry queue for the attempt number. Order matters — a permanent error is also an `Exception`.
4. **`connection.add_callback_threadsafe(...)`**: pika's one sanctioned way to touch a blocking connection from another thread. The watcher thread does nothing else; all channel work stays on the consuming thread.

## Your project so far
<!-- bite: c32b9e36-a848-49e6-9ef7-e069b34dd2dc -->

```text
mama-put/
├── pyproject.toml                      ← pika added (uv lockfile updated)
├── bus/
│   ├── bus.py                          ← NEW: Publisher, Subscriber, PermanentError
│   ├── redis.py                        ← NEW: Splitting Out 2-3's XADD + consumer loop, moved here
│   └── rabbitmq.py                     ← NEW: declare_queue, confirms, retry queues, dead letters
├── app/
│   ├── jobs/relay.py                   ← publisher.publish(envelope, order key); marks after confirm
│   └── worker.py                       ← EVENT_BUS picks publisher + partner-webhooks subscriber
└── notifications/
    ├── handlers.py                     ← NOT_FOUND, bad templates, bad events raise PermanentError
    └── admin_routes.py                 ← dead letters: look (basic_get) and replay
```

Only the new and changed files are shown. `EVENT_BUS` stays `redis` by default; part 2 explains why.

## Common mistakes
<!-- bite: 49996e92-54d9-4003-9e7b-b50cae912715 -->

1. **Retrying through the exchange.** Every other queue bound to that key gets the message again. Send it back to the one queue that failed.
2. **Acking before the retry copy is confirmed.** A crash in between loses the message.
3. **No publisher confirms.** `basic_publish` returning means "in my buffer", not "stored" — until confirms are on, when it means the broker's ack.
4. **Retrying permanent failures.** A customer who doesn't exist won't exist in 5 minutes either. Dead-letter it at once.
5. **A dead-letter queue nobody watches.** It fills quietly. Alert when it grows.

## Limits and tradeoffs
<!-- bite: 30335d04-7975-4db1-8c52-7f94469e07a9 -->

1. **Per-message confirms cost throughput.** pika confirms one publish at a time on a blocking channel; a 100-row relay batch is 100 broker round-trips. At Mama Put's volume that's nothing; at hundreds a second it's the argument for the batch-confirming clients the siblings use — stated, not hidden.
2. **The sync consumer owns a thread and a second watcher thread.** That is the honest price of a blocking client in a threaded runtime; the alternative (an async client) buys a loop thread and a translation layer instead.
3. **Acked messages are gone.** RabbitMQ keeps nothing for replay. If Mama Put ever needs history replay as a feature, that is Kafka's argument (next lesson) or the outbox's (CQRS 2) — not this broker's.

## Check your understanding
<!-- bite: 1533c4f2-7604-4c13-9450-fbb5c717d8bf -->

Try each one before you open the answer.

1. <!-- q: mcq id="b44cdf35" -->
   A message fails at 0 s. The retry delays are 10 s, 60 s and 300 s, and every attempt fails instantly. Roughly when is its fourth attempt, and where does it go if that fails too?

   - [x] At about 370 s, then to the dead-letter queue
   - [ ] At about 300 s, then to the dead-letter queue
   - [ ] At about 370 s, then back to retry.10s
   - [ ] At about 70 s, then to the dead-letter queue

   <details><summary>Answer</summary>

   At about 370 s (0 + 10 + 60 + 300), then to the dead-letter queue. Attempt 2 is at about 10 s, attempt 3 at about 70 s, attempt 4 at about 370 s, and there's no delay after the last one.

   </details>

2. <!-- q: open id="2e301401" -->
   A developer retries a failed `order.ready` message by publishing it to `mama-put.events` again, with routing key `order.ready`. Notifications failed it; the partner-webhooks queue had handled it fine. What goes wrong?

   <details><summary>Answer</summary>

   The exchange routes it to every queue bound to `order.ready`, so the partner-webhooks queue gets a second copy and Okada Riders may get a second webhook (their duplicate check by event id should catch it, but we've made work and risk for nothing). Retries should go back only to the queue that failed, with `basic_publish` to that queue through the retry queues.

   </details>

3. <!-- q: mcq id="3c383ea0" -->
   `GetContact` answers `NOT_FOUND` for the customer on an `order.paid` event. What should the consumer do with the message?

   - [x] Send it to the dead-letter queue at once
   - [ ] Retry after 10 s, 60 s and 300 s, then dead-letter it
   - [ ] Ack it and forget it
   - [ ] Leave it unacked so it comes back

   <details><summary>Answer</summary>

   Dead-letter it at once. A missing customer is a permanent failure: waiting won't create them. It still goes somewhere a person can look, because a paid order for an unknown customer is a bug worth seeing.

   </details>

4. <!-- q: open id="15585288" -->
   The consumer stores the retry copy, then crashes before it acks the original. What happens to the message, and why is that the right way round?

   <details><summary>Answer</summary>

   The original wasn't acked, so when the connection drops RabbitMQ puts it back in the main queue, and the copy is also waiting in the retry queue: the message will be handled twice. Handlers already skip repeats by event id, so a duplicate is harmless. Acking first and then copying could lose the message entirely if the crash came between the two.

   </details>

5. <!-- q: mcq id="0b3f59c3" -->
   With `confirm_delivery()` on, what does a relay `basic_publish` that returns `True` guarantee?

   - [x] The broker has stored that message (for a quorum queue, on disk), or the call would have raised
   - [ ] Every consumer has handled the message
   - [ ] The message is in the publisher's buffer
   - [ ] The outbox row is marked published

   <details><summary>Answer</summary>

   That the broker stored it, or the call raised instead of returning. It says nothing about consumers. The relay marks outbox rows published only after it returns, so a lost connection means a resend, never a loss.

   </details>

6. <!-- q: exact id="ddd70d25" answer="370|370s" accept="370 seconds" -->
   Attempts fail instantly at 0 s, then after waits of 10 s, 60 s and 300 s. At about how many seconds does attempt 4 happen?

   <details><summary>Answer</summary>

   About 370 seconds: 0 + 10 + 60 + 300. If attempt 4 fails too, the message goes to the dead-letter queue — there is no fourth wait.

   </details>

7. <!-- q: open id="95cf7704" -->
   Why does this subject pick the synchronous pika over the async `aio-pika` its FastAPI sibling picked?

   <details><summary>Answer</summary>

   There is no event loop in threaded Flask for an async client to run on. The consumer already owns a blocking thread and the relay a blocking loop, so pika's blocking calls fit without a loop thread translating between worlds. The price (per-message confirms, a watcher thread to stop consuming) is stated in the lesson rather than hidden.

   </details>

8. <!-- q: mcq id="63986636" -->
   A message crashes the consumer process every time, so the handler's `except` never runs. What eventually saves it from looping forever?

   - [x] The quorum queue's `x-delivery-limit` (10 here): after that many returns the broker dead-letters it itself
   - [ ] The retry queues: each crash counts as an attempt and advances the delay
   - [ ] Publisher confirms stop the publisher until a person looks
   - [ ] RabbitMQ drops it silently on the first crash

   <details><summary>Answer</summary>

   The delivery limit. The broker counts returns itself — no consumer code runs on a crash — and at 10 it dead-letters the message to `notifications.events.dead` instead of returning it again.

   </details>

9. <!-- q: open id="4d811671" -->
   The relay switches to RabbitMQ and a 100-row backlog takes noticeably longer than one XADD batch did. What is the cause in this lesson's design, and why is it accepted?

   <details><summary>Answer</summary>

   pika confirms per publish: each row waits for its own broker ack before `basic_publish` returns, so 100 rows are 100 round-trips. The Express/FastAPI clients batch-confirm with one call, but pika's blocking API has no batch confirm — and at Mama Put's volume (thousands of events a day) the cost is noise bought back with a client that fits the threaded runtime.

   </details>

10. <!-- q: mcq id="9f14e845" -->
    Which of these does RabbitMQ *not* give Mama Put, that Redis Streams already did?

    - [x] Keeping events after they are acked, so a new consumer can replay last week's history
    - [ ] Routing only `order.ready` to the partner-webhooks queue
    - [ ] Retries that wait 10 s, then 60 s, then 300 s
    - [ ] Dead letters in a queue a person can inspect

    <details><summary>Answer</summary>

    Retention. An acked RabbitMQ message is gone; the Redis stream keeps roughly the last 100,000 events, and the Postgres outbox keeps all of them. That last row of the comparison table is why part 2 keeps Mama Put on Redis Streams.

    </details>

## Practice
<!-- bite: fd5031d5-7319-49cf-abae-f18eff303eaf -->

1. Make the `bus/` package with `Publisher`, `Subscriber` and `PermanentError`, and move Splitting Out 2–3's Redis code into `bus/redis.py` so everything still works with `EVENT_BUS=redis`.
2. Start RabbitMQ, write `bus/rabbitmq.py`, and run both services with `EVENT_BUS=rabbitmq`.
3. Raise `PermanentError` for `NOT_FOUND`, a bad template and a bad event.
4. Add the dead-letter look and replay routes.

**Done when** with `EVENT_BUS=rabbitmq`, paying for an order sends one receipt; with the API stopped, the management page shows the message moving through `retry.10s`, `retry.60s` and `retry.300s`, and the receipt arrives once the API is back; an event for a customer that doesn't exist lands in `notifications.events.dead` on its first attempt; and switching back to `EVENT_BUS=redis` still works.

## Before moving on
<!-- bite: 98666555-3d51-458c-8e60-dbdfea6f27e8 -->

RabbitMQ gave Mama Put real routing, retries that wait, and dead letters as settings. The handlers didn't change; only the bus did.

But look at what a retry did to order 42 in the picture: its `order.paid` waited six minutes in the retry queues, while its `order.ready`, published later, went straight through. Ada was told her food was ready before she got her receipt. A retry moves a message to the back of the line. For a receipt that's odd but harmless. For anything that has to see events in the order they happened, it's a bug.

**Next:** [[backend/frameworks/flask/07-more-than-one-service/066-message-brokers-2|Message Brokers 2: Kafka, Order and Choosing]]. Partitions keyed by order id, what keeping order costs, Azure Service Bus compared, and what Mama Put runs.

## Related
<!-- bite: 0e7b1c0d-2a70-4be0-9e1d-e9ac662241e4 -->

- [[backend/10-messaging-and-async/03-rabbitmq-1/index|RabbitMQ 1]] and [[backend/10-messaging-and-async/04-rabbitmq-2/index|RabbitMQ 2]] — exchanges, queues, confirms and quorum queues, from the start
- [[backend/10-messaging-and-async/09-dead-letter-queues-2/index|Dead-Letter Queues 2]] — looking after a dead-letter queue
- [[backend/frameworks/flask/07-more-than-one-service/064-splitting-out-a-microservice-4|Previous: Splitting Out a Microservice 4]]

## About this lesson
<!-- bite: 0a6aea16-fe3f-41af-b078-993c98d9c514 -->

- **Not run yet:** written from [[backend/frameworks/express/07-more-than-one-service/065-message-brokers-1|Message Brokers 1]] in Flask idiom (one `bus/` package in the single uv project — the workspace restructure stays deferred practice, per part 1; **sync pika chosen aloud over `aio-pika`**, because threaded Flask has no event loop and the consumer already blocks on its own thread; publisher confirms are per-message in pika's blocking API, pinned against the siblings' batch confirm; stopping a blocking consume takes a watcher thread using `add_callback_threadsafe`), and this adapter specifically is **written-not-run** — pika had no installable wheel in the authoring environment, so no pika line was executed while writing; the layout's claims (confirms, TTL retry queues, quorum delivery limits) rest on the core's proven RabbitMQ lessons and are queued in LIVE-RUNS against `rabbitmq:4-management`. Retry waits 10/60/300 accumulating to attempt 4 at ~370 s are asserted in the diagram script. No API routes added; pin stays 57.
- **Level:** Advanced. Lesson 65, part 1 of 2 on message brokers, in [[backend/frameworks/flask/index|Flask]]. Covers a `Publisher`/`Subscriber` interface with a `PermanentError`, Mama Put's events on a RabbitMQ topic exchange with one quorum queue per consumer, publisher confirms in the outbox relay (per-message, sync), retry queues at 10 s, 1 min and 5 min that send a message back only to the queue that failed it, dead letters at once for permanent failures and after the last retry for the rest, a delivery limit as a safety net, and what RabbitMQ costs compared with Redis Streams.
