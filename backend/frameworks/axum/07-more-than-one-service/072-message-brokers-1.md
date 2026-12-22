---
id: afd3b3ae-eaa4-4aa0-9637-d00638df6f8e
---

# Message Brokers 1: RabbitMQ, Retries and Dead Letters

**A message broker is a server whose whole job is moving messages between programs: it takes them from senders, keeps them safe, routes them to the right queues, hands them to receivers, and deals with the ones that fail.**

## Before you start
<!-- bite: aa0b9d22-23f1-433a-8436-ab7830bd6ecc -->

You should have the notifications service from [[backend/frameworks/axum/07-more-than-one-service/071-splitting-out-a-microservice-4|Splitting Out a Microservice 4]], and the outbox, relay and durable readers from [[backend/frameworks/axum/07-more-than-one-service/069-splitting-out-a-microservice-2|Splitting Out a Microservice 2]] and [[backend/frameworks/axum/07-more-than-one-service/070-splitting-out-a-microservice-3|Splitting Out a Microservice 3]].

This lesson applies RabbitMQ; it doesn't teach it from nothing. If exchanges, bindings and acks are new, read the core's [[backend/10-messaging-and-async/03-rabbitmq-1/index|RabbitMQ 1]], [[backend/10-messaging-and-async/04-rabbitmq-2/index|RabbitMQ 2]] and [[backend/10-messaging-and-async/08-dead-letter-queues-1/index|Dead-Letter Queues 1]] first.

After this lesson you will be able to:

1. Put Mama Put's events behind one small interface, so the broker can change without the handlers changing.
2. Publish from the outbox to RabbitMQ with publisher confirms, so "published" means the broker has it.
3. Retry a failed message after a pause that grows, without sending it to every other consumer again.
4. Send messages that can never work to a dead-letter queue at once, and the rest after their last retry.

## What a message broker is
<!-- bite: a39fddcb-1ca3-4fd5-8d2d-65fed0778a94 -->

Notifications can't reach the API, its reader tries the same event again on a growing delay, and an event that can never work is dropped after twenty tries by `max_deliver`. So what does a tool built for messages give you instead — and what would Mama Put look like on it? **RabbitMQ is a broker built around exchanges (which route) and queues (which hold), with retries and dead letters as settings rather than code.** JetStream can do much of this, as Splitting Out a Microservice 3 showed, but you write the retry pauses and the "give up" counting yourself.

This is part 1 of 2 on message brokers. This part moves Mama Put's events onto RabbitMQ, to see what a broker does for us. [[backend/frameworks/axum/07-more-than-one-service/073-message-brokers-2|Message Brokers 2]] tries Kafka, which keeps events in order per key, compares Azure Service Bus, and decides what Mama Put actually runs.

## Where we stopped
<!-- bite: 633c7307-2c7b-4a04-8ea9-3466f955d9dd -->

Our JetStream reader from Splitting Out a Microservice 3 is better than it first looks — the delays grow and hopeless events are terminated — but three things are still ours to get right:

1. **The retry pauses are code.** `retry_delay` doubles 1 s up to 2 minutes and `max_deliver: 20` stops the tries. That works, but it is a loop we wrote, test and maintain in `contracts`.
2. **There is no dead-letter queue to look at.** A hopeless event is `Term`ed and logged. The log line is all a person gets: no queue to inspect, nothing to replay from, no count to alert on except by parsing logs.
3. **Every consumer is given everything it filtered for, and no more** — JetStream's `filter_subjects` already does this well. But a retry comes back to the same durable consumer through the stream, mixed in with new events, and the count of tries lives in the server's delivery counter, not in a queue anybody can see.

## Think of it like this
<!-- bite: 25e7c81b-9983-44a8-9ff0-304227b4a808 -->

Think of a busy motor park.

Messages are passengers. The **exchange** is the park's caller, shouting destinations: "Ibadan! Ibadan!". Each **queue** is a bus loading for one route. A passenger for Ibadan is put on every bus that serves Ibadan, and each bus leaves at its own pace.

When a bus breaks down, its passengers don't go back to the caller to be shouted out again (then every bus to Ibadan would get them twice). They sit in a **waiting room** for that one bus: ten minutes the first time, an hour the next. After the third breakdown, they're sent to the **station office**, where a person sorts out what's wrong.

**Where the picture stops working.** In the motor park, the waiting room is a room. In RabbitMQ, a waiting room is just another queue that nobody reads: messages sit there until their time runs out, and then RabbitMQ moves them back.

## Terms used in this lesson
<!-- bite: 0f7c860a-87ec-4aaf-9604-b846af160254 -->

1. **Exchange**: This is where publishers send messages. It holds nothing; it routes each message to the queues bound to it, by routing key.
2. **Queue**: This is where messages wait for a consumer. Each durable consumer in Splitting Out a Microservice 3's sense becomes one queue here.
3. **Binding**: This is a rule joining a queue to an exchange, such as "send me every `order.*`".
4. **Publisher confirm**: This is the broker telling the publisher "I have stored this message". Without it, a publish can be lost and nobody knows.
5. **Dead-letter exchange**: This is where RabbitMQ sends a message that a queue gives up on: rejected, expired, or delivered too many times.
6. **Message TTL**: This is how long a message may wait in a queue before it expires. Expired messages go to the dead-letter exchange, which is how a delay queue works.

## Step 1: one interface for the bus
<!-- bite: 74f3d145-0b90-411f-ab6c-03d7a6879322 -->

Before touching RabbitMQ, put the bus behind a small interface in the crate both services already share, so handlers never know which broker they're on. `contracts/src/bus.rs`:

```rust
//! The bus: how events leave the outbox, and how readers get them. The handlers only ever
//! see envelopes and the three answers from Splitting Out a Microservice 3.

use async_trait::async_trait;

use crate::events::Envelope;

/// Publishing is the relay's job, behind one trait so the broker can change under it.
/// `key` is what keeps related events together (the order id); Message Brokers 2 uses it.
#[async_trait]
pub trait Publisher: Send + Sync {
    async fn publish(&self, event: &Envelope, key: &str) -> Result<(), BusError>;
    async fn close(&self) -> Result<(), BusError>;
}

/// Publishing failed in a way that might work later. The outbox row stays unpublished.
#[derive(Debug, thiserror::Error)]
pub enum BusError {
    #[error("{0}")]
    Retry(String),
}
```

The subscriber side needs no trait object: a reader is a function that takes a handler closure, which is what `stream::consume` already is. JetStream keeps that function; RabbitMQ gets a second one beside it in step 4. Express needed a `Subscriber` interface because its handlers were objects; ours are closures, so the seam is already a function.

The JetStream publisher wraps the code the relay already runs. In `contracts/src/bus.rs`, beside the trait:

```rust
/// JetStream publishing, as before: the event's own id is the message id, and the second
/// await waits for JetStream to say the message is stored.
pub struct JetStreamPublisher {
    pub js: async_nats::jetstream::Context,
}

#[async_trait]
impl Publisher for JetStreamPublisher {
    async fn publish(&self, event: &Envelope, _key: &str) -> Result<(), BusError> {
        let message = PublishMessage::build()
            .payload(serde_json::to_vec(event).map_err(|e| BusError::Retry(e.to_string()))?.into())
            .message_id(&event.id);
        self.js.send_publish(crate::events::subject(&event.kind), message).await
            .map_err(|e| BusError::Retry(e.to_string()))?
            .await
            .map_err(|e| BusError::Retry(e.to_string()))?;
        Ok(())
    }

    async fn close(&self) -> Result<(), BusError> {
        Ok(()) // the JetStream context is shared; the process closes it by ending
    }
}
```

The relay takes the publisher instead of a JetStream context:

```rust
pub struct Relay {
    pub pool: PgPool,
    pub publisher: Arc<dyn Publisher>,
}
```

and publishes each row through it, with the order id as the key (`order.paid`'s data carries `orderId`; the relay reads it out of the raw JSON it already has):

```rust
self.publisher.publish(&envelope, &order_key(&envelope)).await?;
```

Handlers already say what kind of failure they hit: [[backend/frameworks/axum/07-more-than-one-service/071-splitting-out-a-microservice-4|Splitting Out a Microservice 4]]' handlers return `Failure::Skip` for a customer the API doesn't know and for unreadable data, and `Failure::Retry` for everything else. That is the permanent/transient split this lesson needs, already written. Which publisher and subscriber a process builds is picked by one setting, `EVENT_BUS=jetstream` (the default) or `EVENT_BUS=rabbitmq`, read at start-up like every other setting.

## Step 2: RabbitMQ locally
<!-- bite: 1bc45384-c32d-4828-9528-80b1a10abe22 -->

Add RabbitMQ next to Postgres and NATS:

```bash
docker run -d --name mamaput-rabbit -p 5672:5672 -p 15672:15672 rabbitmq:4-management
```

Port 5672 is AMQP, the protocol programs speak. Port 15672 is the management page at `http://localhost:15672` (user `guest`, password `guest`, which only works from localhost). You'll watch queues fill and empty there.

Then, in the `contracts` crate (both services publish and consume, so both need it):

```bash
cargo add lapin async-trait
```

**lapin** is the async Rust AMQP client. Its API is futures all the way down, which suits our readers: a delivery is a stream item, and acking is an `.await`.

## Step 2: Mama Put's layout on RabbitMQ
<!-- bite: 78bdee35-3d7f-4547-8868-70af79c36881 -->

Each part of Splitting Out a Microservice 2–3's design has a RabbitMQ shape:

| Splitting Out a Microservice 2–3, on JetStream | On RabbitMQ |
|---|---|
| The stream `ORDERS` | A **topic exchange**, `mama-put.events`. It stores nothing; it routes. |
| The durable consumer `notifications` | A queue, `notifications.events`, bound to `order.*` |
| The durable consumer `partner-webhooks` | A queue, `api.partner-webhooks`, bound to `order.ready` only |
| Copies sharing a consumer | Several consumers on one queue; RabbitMQ gives each message to one |
| Ack after handling | `ack` |
| An unanswered message comes back after `ack_wait` | Automatic: when a consumer's connection drops, its unacked messages go back to the queue |
| Terminated, logged | A queue, `notifications.events.dead` |

The routing key is the event's type. Notice the partner-webhooks queue is bound only to what it wants: it never sees `order.paid` at all. On JetStream, `filter_subjects` already keeps it that way; on RabbitMQ the binding does it.

## Step 2: declaring it in code
<!-- bite: 01a04789-5cc6-47b5-8d8c-bb8df78cd79c -->

`contracts/src/bus.rs` declares everything at start-up. Declaring something that already exists with the same settings does nothing, so every copy of every service can run it:

```rust
const EXCHANGE: &str = "mama-put.events";
const DELAYS_MS: [u32; 3] = [10_000, 60_000, 300_000]; // 10 s, 1 min, 5 min

/// The waiting rooms and the dead queue for one main queue, declared and bound.
pub async fn declare_queue(channel: &Channel, queue: &str, patterns: &[&str]) -> Result<(), lapin::Error> {
    channel.exchange_declare(EXCHANGE, ExchangeKind::Topic,
        ExchangeDeclareOptions { durable: true, ..Default::default() }, FieldTable::default()).await?;
    let mut args = FieldTable::default();
    args.insert("x-queue-type".into(), AMQPValue::LongString("quorum".into()));
    args.insert("x-delivery-limit".into(), AMQPValue::Long(10));
    args.insert("x-dead-letter-exchange".into(), AMQPValue::LongString("".into()));
    args.insert("x-dead-letter-routing-key".into(), AMQPValue::LongString(format!("{queue}.dead")));
    channel.queue_declare(queue, QueueDeclareOptions { durable: true, ..Default::default() }, args.clone()).await?;
    for p in patterns {
        channel.queue_bind(queue, EXCHANGE, p, QueueBindOptions::default(), FieldTable::default()).await?;
    }
    // One waiting room per delay. Nobody consumes them; when a message's TTL runs out,
    // RabbitMQ dead-letters it through the default exchange ("") back to `queue`.
    for ms in DELAYS_MS {
        let mut retry_args = args.clone();
        retry_args.insert("x-message-ttl".into(), AMQPValue::Long(ms as i64));
        retry_args.insert("x-dead-letter-exchange".into(), AMQPValue::LongString("".into()));
        retry_args.insert("x-dead-letter-routing-key".into(), AMQPValue::LongString(queue.into()));
        channel.queue_declare(&format!("{queue}.retry.{}s", ms / 1000),
            QueueDeclareOptions { durable: true, ..Default::default() }, retry_args).await?;
    }
    let mut dead_args = FieldTable::default();
    dead_args.insert("x-queue-type".into(), AMQPValue::LongString("quorum".into()));
    channel.queue_declare(&format!("{queue}.dead"), QueueDeclareOptions { durable: true, ..Default::default() }, dead_args).await?;
    Ok(())
}
```

Notifications calls `declare_queue(ch, "notifications.events", &["order.*"])`; the API's worker calls it with `"api.partner-webhooks"` and `&["order.ready"]`.

**Quorum queues** keep their messages on disk and, in a cluster, on several servers, so a broker restart loses nothing. They're RabbitMQ 4's recommended kind for anything that matters. The core's [[backend/10-messaging-and-async/04-rabbitmq-2/index|RabbitMQ 2]] shows a restart with and without them.

## Seeing the layout
<!-- bite: 2adad71e-8c66-4a4d-ab42-97813751ec29 -->

One exchange, two consumers' queues, and each queue's own waiting rooms.

![The outbox relay publishes to the topic exchange mama-put.events with the event type as routing key; notifications.events is bound to order.* and api.partner-webhooks to order.ready only; a failed notifications message waits in retry.10s, then retry.60s, then retry.300s, each of which sends it back to notifications.events when its time runs out; after the last retry, or at once for a permanent failure, it goes to notifications.events.dead](../../../images/ax-rabbit-layout.svg)

## Step 3: publishing with confirms
<!-- bite: 3c9bf143-d5f6-442e-975c-50f9f741e50a -->

The relay from Splitting Out a Microservice 2 marked a row published only after JetStream's second await said the message was stored. With RabbitMQ, `basic_publish` returning only means the message is in a buffer in your own process. If the connection drops a moment later, it's gone, and the outbox row says it was sent.

**Publisher confirms** fix that: the broker answers each message once it's safely stored (for a quorum queue, written to disk). The publisher in `bus.rs`:

```rust
pub struct RabbitPublisher {
    channel: Channel,
}

#[async_trait]
impl Publisher for RabbitPublisher {
    async fn publish(&self, event: &Envelope, key: &str) -> Result<(), BusError> {
        let mut props = BasicProperties::default()
            .with_message_id(event.id.clone())
            .with_content_type("application/json".into())
            .with_delivery_mode(2); // persistent: written to disk, not only memory
        let mut headers = FieldTable::default();
        headers.insert("x-order-key".into(), AMQPValue::LongString(key.into()));
        props = props.with_headers(headers);
        // The publish future resolves when the broker confirms it stored the message,
        // or errors if the broker refused or the connection dropped.
        self.channel
            .basic_publish(EXCHANGE, &event.kind, BasicPublishOptions::default(),
                           &serde_json::to_vec(event).map_err(|e| BusError::Retry(e.to_string()))?, props)
            .await
            .map_err(|e| BusError::Retry(e.to_string()))?
            .await
            .map_err(|e| BusError::Retry(e.to_string()))?;
        Ok(())
    }

    async fn close(&self) -> Result<(), BusError> {
        self.channel.close(200, "done").await.map_err(|e| BusError::Retry(e.to_string()))
    }
}
```

The relay only sets `published_at` after `publish` resolves, so a lost connection means the row is published again next time. The same at-least-once deal as before, and the same reason every consumer skips event ids it has handled.

Waiting for a confirm after every message is slow when there's a backlog. The relay can publish its batch of up to 100 rows with confirms outstanding, wait for all of them, and then mark all 100. If any failed, it throws, and the whole batch goes again: duplicates, never losses.

## Step 4: consuming, and what a failure does
<!-- bite: 6a67957d-bce7-453f-9bec-878536068446 -->

The RabbitMQ subscriber sits beside `stream::consume` in `contracts`, with the same handler shape — a closure returning a future of `Result<(), Failure>` — so a service's handler runs unchanged on either broker:

```rust
/// Reads `queue` until `shutdown`, handing each event to `handle`.
/// Done acks; `Failure::Skip` dead-letters at once; `Failure::Retry` copies the message
/// to this queue's next waiting room (or dead, after the last) and only then acks.
pub async fn consume_rabbitmq<H, Fut>(
    channel: Channel, queue: &str, shutdown: impl Future<Output = ()>, handle: H,
) -> Result<(), lapin::Error>
where
    H: Fn(Envelope) -> Fut,
    Fut: Future<Output = Result<(), Failure>>,
{
    channel.basic_qos(10, BasicQosOptions::default()).await?; // at most 10 unacked at once
    let mut consumer = channel.basic_consume(queue, "mama-put", BasicConsumeOptions::default(), FieldTable::default()).await?;
    tokio::pin!(shutdown);
    loop {
        let delivery = tokio::select! {
            _ = &mut shutdown => return Ok(()),
            next = consumer.next() => match next {
                Some(Ok(d)) => d,
                Some(Err(e)) => return Err(e),
                None => return Ok(()),
            },
        };
        let attempt = attempt_of(&delivery);
        let outcome = match serde_json::from_slice::<Envelope>(&delivery.data) {
            Ok(event) => handle(event).await,
            Err(_) => Err(Failure::Skip("unreadable envelope".into())),
        };
        match outcome {
            Ok(()) => delivery.ack(BasicAckOptions::default()).await?,
            Err(failure) => {
                let next = next_queue(queue, attempt, &failure); // waiting room, or .dead
                republish(&channel, &next, &delivery, attempt + 1, &failure.to_string()).await?;
                delivery.ack(BasicAckOptions::default()).await?; // only after the copy is safely stored
            }
        }
    }
}
```

Three details carry the lesson:

1. **`republish` sends to the queue, not the exchange.** A failed message goes back only to the queue that failed it. If it went back through `mama-put.events`, the partner-webhooks queue would get a second copy of an event it had already handled.
2. **Copy, confirm, then ack.** If the consumer crashes after the copy is stored but before the ack, the message exists twice: once in the waiting room, once back in the main queue. That's a duplicate, which the handlers already survive. The other order (ack, then copy) could lose it.
3. **`basic_qos(10)`** is Calling Other Services Safely 2's bulkhead for messages: one copy of notifications holds at most 10 unfinished messages, so a slow handler can't pull the whole queue into one process's memory.

`next_queue` returns `.retry.10s` after attempt 1, `.retry.60s` after attempt 2, `.retry.300s` after attempt 3, and `.dead` after attempt 4 — and `.dead` at once for `Failure::Skip`, whatever the attempt. `republish` publishes with `basic_publish("", &next, …)` (the default exchange routes by queue name), persistent delivery, the `x-attempt` and `x-last-error` headers carried across, and awaits the confirm before `consume_rabbitmq` acks.

## Seeing one message's retries
<!-- bite: 8ade8717-69df-40e0-b4e9-b1af8a398a2b -->

A receipt for order 42, while the API is down for six minutes.

![The order.paid event for order 42 fails at 0 s because the API is down; it waits 10 s in retry.10s and fails again at about 10 s; it waits 60 s and fails at about 70 s; it waits 300 s and at about 370 s the API is back and the receipt is sent; had attempt 4 failed too, the message would have gone to notifications.events.dead; a NOT_FOUND customer goes to dead at once on attempt 1](../../../images/ax-rabbit-retries.svg)

## Step 4: the dead-letter queue, and the safety net
<!-- bite: b0440de9-9bd0-404d-ab55-576d792e98bd -->

`notifications.events.dead` is a queue nobody consumes automatically. Each message in it carries its last error and attempt count in its headers, so a person can see why it died. Notifications has no HTTP server yet — [[backend/frameworks/axum/07-more-than-one-service/077-api-gateway|API Gateway]] gives it its first routes — so looking and replaying are operator tools for now: the management page shows the queue, and two small functions in `bus.rs` do the rest, run from an example binary:

1. **Look**: `basic_get` reads a page of messages without removing them, then nacks them back.
2. **Replay**: republishing each message to `notifications.events` with `x-attempt` reset to 1, once the cause is fixed.

Count the queue's depth as an alert, too: a dead-letter queue that's growing means something is broken that retries can't fix.

One more thing RabbitMQ 4 does for free: a quorum queue counts deliveries itself, and after **20** returns (its default `x-delivery-limit`) it dead-letters the message. That catches the one case our code can't: a message that crashes the whole process every time, so the handler never returns. We set `"x-delivery-limit": 10` on the main queue in step 2, with dead-lettering to `.dead`, so even that kind of message ends up somewhere a person can see it. The core's [[backend/10-messaging-and-async/08-dead-letter-queues-1/index|Dead-Letter Queues 1]] shows this net catching a poison message.

## Step 5: what RabbitMQ gave us, and what it cost
<!-- bite: 7acc2a4c-7ac9-4a06-ac3f-3738fbf48c33 -->

Compare with Splitting Out a Microservice 3's JetStream consumer:

| | JetStream (Splitting Out a Microservice 2–3) | RabbitMQ |
|---|---|---|
| Routing | `filter_subjects` per consumer | Bindings and patterns |
| Retry pause | Growing, by our `retry_delay`, 1 s to 2 min | 10 s, 1 min, 5 min, by queue settings |
| Dead letters | `Term`ed and logged; count them in logs | A queue you can look at, plus a delivery limit as a safety net |
| Crashed consumer's messages | Back after `ack_wait` (30 s) | Back in the queue when the connection drops |
| Keeping old events | The stream keeps 7 days; the outbox keeps all | No: an acked message is gone |
| Another thing to run | No, NATS was already there | Yes: a broker to run, watch, back up and upgrade |

The last two rows matter most. RabbitMQ **forgets** a message once every queue has acked it, so you can't replay last week's events into a new consumer. And it's a new piece of infrastructure, with its own failure modes, for a business that sells rice.

## The Rust in this lesson
<!-- bite: 7db209ff-d5d6-4e8d-917d-6581b5c923e6 -->

1. **`#[async_trait] pub trait Publisher`**: an async trait made object-safe by the macro, so the relay can hold `Arc<dyn Publisher>` and not care which broker is behind it. A future can only be awaited once, and the trait hides that behind method calls.
2. **`channel.basic_publish(...).await?.await?`**: lapin's publish returns a future that, once awaited, gives the confirmation future — the same two-await shape as JetStream's `send_publish` in Splitting Out a Microservice 2, and for the same reason.
3. **`FieldTable` and `AMQPValue`**: RabbitMQ's untyped header map. Queue arguments (`x-queue-type`, `x-message-ttl`) and message headers (`x-attempt`) travel in it, built with `.insert(...)` — stringly-typed on purpose, because the broker reads them, not the compiler.
4. **`consumer.next().await`** with `StreamExt`: lapin's consumer is a stream of deliveries, so the reading loop is a `tokio::select!` between the next delivery and shutdown, exactly like `stream::consume`'s loop over JetStream messages.
5. **`delivery.ack(BasicAckOptions::default()).await?`**: acking is async because it is a network round trip; the copy-then-ack order in step 4 only works because the republish's confirm is awaited first.

## Your project so far
<!-- bite: 58996e6d-b87d-4a84-af71-f5aa8c83e557 -->

```text
mama-put/
├── Cargo.toml                      ← workspace members unchanged; EVENT_BUS documented in .env.example
├── contracts/
│   ├── Cargo.toml                  ← NEW: lapin, async-trait
│   └── src/
│       ├── bus.rs                  ← NEW: Publisher, BusError, JetStreamPublisher, RabbitPublisher,
│       │                                declare_queue, consume_rabbitmq, dead-letter look/replay
│       └── stream.rs               ← consume (JetStream) unchanged; shared by both subscribers' handlers
├── src/
│   ├── outbox.rs                   ← Relay holds Arc<dyn Publisher>; marks rows after publish resolves
│   └── bin/worker.rs               ← EVENT_BUS picks the publisher; partner-webhooks via consume_rabbitmq
└── notifications/
    └── src/main.rs                 ← EVENT_BUS picks consume or consume_rabbitmq for the same handlers
```

Only the new and changed files are shown. `EVENT_BUS` stays `jetstream` by default; part 2 explains why.

## Common mistakes
<!-- bite: 3446fc63-0c89-42dc-9bea-90204c43bb41 -->

1. **Retrying through the exchange.** Every other queue bound to that key gets the message again. Send it back to the one queue that failed.
2. **Acking before the retry copy is confirmed.** A crash in between loses the message.
3. **No publisher confirms.** `basic_publish` returning means "in my buffer", not "stored".
4. **Retrying permanent failures.** A customer who doesn't exist won't exist in 5 minutes either. Dead-letter it at once — our handlers already say so with `Failure::Skip`.
5. **A dead-letter queue nobody watches.** It fills quietly. Alert when it grows.

## Check your understanding
<!-- bite: 516a681b-686e-4597-9efb-a831b2072611 -->

Try each one before you open the answer.

1. <!-- q: mcq id="e29e5b40" -->
   A message fails at 0 s. The retry delays are 10 s, 60 s and 300 s, and every attempt fails instantly. Roughly when is its fourth attempt, and where does it go if that fails too?

   - [x] At about 370 s, then to the dead-letter queue
   - [ ] At about 300 s, then to the dead-letter queue
   - [ ] At about 370 s, then back to retry.10s
   - [ ] At about 70 s, then to the dead-letter queue

   <details><summary>Answer</summary>

   At about 370 s (0 + 10 + 60 + 300), then to the dead-letter queue. Attempt 2 is at about 10 s, attempt 3 at about 70 s, attempt 4 at about 370 s, and there's no delay after the last one.

   </details>

2. <!-- q: open id="bf6fa15a" -->
   A developer retries a failed `order.ready` message by publishing it to `mama-put.events` again, with routing key `order.ready`. Notifications failed it; the partner-webhooks queue had handled it fine. What goes wrong?

   <details><summary>Answer</summary>

   The exchange routes it to every queue bound to `order.ready`, so the partner-webhooks queue gets a second copy and Okada Riders may get a second webhook (their duplicate check by event id should catch it, but we've made work and risk for nothing). Retries should go back only to the queue that failed, through its waiting rooms.

   </details>

3. <!-- q: mcq id="0b643a44" -->
   `GetContact` answers `NOT_FOUND` for the customer on an `order.paid` event. What should the consumer do with the message?

   - [x] Send it to the dead-letter queue at once
   - [ ] Retry after 10 s, 60 s and 300 s, then dead-letter it
   - [ ] Ack it and forget it
   - [ ] Leave it unacked so it comes back

   <details><summary>Answer</summary>

   Dead-letter it at once. A missing customer is a permanent failure: waiting won't create them. It still goes somewhere a person can look, because a paid order for an unknown customer is a bug worth seeing. Our handlers already say this: `Failure::Skip`.

   </details>

4. <!-- q: open id="b20492c9" -->
   The consumer stores the retry copy, then crashes before it acks the original. What happens to the message, and why is that the right way round?

   <details><summary>Answer</summary>

   The original wasn't acked, so when the connection drops RabbitMQ puts it back in the main queue, and the copy is also waiting in the retry queue: the message will be handled twice. Handlers already skip repeats by event id, so a duplicate is harmless. Acking first and then copying could lose the message entirely if the crash came between the two.

   </details>

5. <!-- q: mcq id="755c5870" -->
   What does awaiting the publisher confirm in `RabbitPublisher::publish` guarantee?

   - [x] The broker has stored the message (for a quorum queue, on disk), or the call errors
   - [ ] Every consumer has handled the message
   - [ ] The message is in the publisher's buffer
   - [ ] The outbox rows are marked published

   <details><summary>Answer</summary>

   That the broker has stored it (for a quorum queue, on disk), or the call errors. It says nothing about consumers. The relay marks outbox rows published only after it resolves, so a lost connection means a resend, never a loss.

   </details>

## Practice
<!-- bite: 9fb00433-ce8a-4745-b9bc-48bf5367db57 -->

1. Make `contracts/src/bus.rs` with `Publisher`, `BusError` and `JetStreamPublisher`, move the relay onto the trait, and check everything still works with `EVENT_BUS=jetstream`.
2. Start RabbitMQ, write `declare_queue`, `RabbitPublisher` and `consume_rabbitmq`, and run both services with `EVENT_BUS=rabbitmq`.
3. Confirm the permanent cases need no new code: a `NOT_FOUND` customer is dead-lettered on its first attempt because the handler returns `Failure::Skip`.
4. Write the dead-letter look and replay helpers and run them from an example.

**Done when** with `EVENT_BUS=rabbitmq`, paying for an order sends one receipt; with the API stopped, the management page shows the message moving through `retry.10s`, `retry.60s` and `retry.300s`, and the receipt arrives once the API is back; an event for a customer that doesn't exist lands in `notifications.events.dead` on its first attempt; and switching back to `EVENT_BUS=jetstream` still works.

## Before moving on
<!-- bite: bb53184a-ad17-4b2e-b118-0def9f8f580d -->

RabbitMQ gave Mama Put real routing, retries that wait, and dead letters as settings. The handlers didn't change; only the bus did.

But look at what a retry did to order 42 in the picture: its `order.paid` waited six minutes in the waiting rooms, while its `order.ready`, published later, went straight through. Ada was told her food was ready before she got her receipt. A retry moves a message to the back of the line. For a receipt that's odd but harmless. For anything that has to see events in the order they happened, it's a bug.

**Next:** [[backend/frameworks/axum/07-more-than-one-service/073-message-brokers-2|Message Brokers 2: Kafka, Order and Choosing]]. Partitions keyed by order id, what keeping order costs, Azure Service Bus compared, and what Mama Put runs.

## Related
<!-- bite: a6721b92-24c1-470b-8ddd-455da1ae113e -->

- [[backend/10-messaging-and-async/03-rabbitmq-1/index|RabbitMQ 1]] and [[backend/10-messaging-and-async/04-rabbitmq-2/index|RabbitMQ 2]]: exchanges, queues, confirms and quorum queues, from the start
- [[backend/10-messaging-and-async/08-dead-letter-queues-1/index|Dead-Letter Queues 1]]: looking after a dead-letter queue
- [[backend/frameworks/axum/07-more-than-one-service/071-splitting-out-a-microservice-4|Previous: Splitting Out a Microservice 4]]

## About this lesson
<!-- bite: 7a01ecea-4a70-4d8e-8469-70ff7ce291e8 -->

- **Not run yet:** written from the [[backend/frameworks/express/07-more-than-one-service/065-message-brokers-1|Express version]] in Rust on 2026-12-13, adapted to Axum's real state after [[backend/frameworks/axum/07-more-than-one-service/071-splitting-out-a-microservice-4|Splitting Out a Microservice 4]] (the bus interface lives in `contracts` beside the stream reader; there is no `Subscriber` trait because handlers are closures; the permanent/transient split reuses `Failure::Skip`/`Retry`; JetStream takes Redis Streams' place in the comparison), without running the code. Listed in the live-runs checks for this batch.
- **Level:** Advanced. Lesson 72, part 1 of 2 on message brokers, in [[backend/frameworks/axum/index|Axum]]. Covers a `Publisher` interface in `contracts` with JetStream and RabbitMQ implementations, publisher confirms in the outbox relay, a RabbitMQ topic exchange with one quorum queue per consumer, waiting rooms at 10 s, 1 min and 5 min that send a message back only to the queue that failed it, dead letters at once for permanent failures and after the last retry for the rest, a delivery limit as a safety net, and what RabbitMQ costs compared with JetStream. Written against RabbitMQ 4 and lapin; not run yet.
