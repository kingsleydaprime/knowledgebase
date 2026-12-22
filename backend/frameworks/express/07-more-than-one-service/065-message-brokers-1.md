---
id: a1598502-c6a6-4a9c-8d21-7915d5d18fce
---

# Message Brokers 1: RabbitMQ, Retries and Dead Letters

**A message broker is a server whose whole job is moving messages between programs: it takes them from senders, keeps them safe, routes them to the right queues, hands them to receivers, and deals with the ones that fail.**

## Before you start
<!-- bite: a733dec2-a294-453a-8d81-7e3646f00636 -->

You should have the notification platform from [[backend/frameworks/express/07-more-than-one-service/064-splitting-out-a-microservice-4|Splitting Out a Microservice 4]], and the outbox, relay and consumer groups from parts 2 and 3.

This lesson applies RabbitMQ; it doesn't teach it from nothing. If exchanges, bindings and acks are new, read the core's [[backend/10-messaging-and-async/03-rabbitmq-1/index|RabbitMQ 1]], [[backend/10-messaging-and-async/04-rabbitmq-2/index|RabbitMQ 2]] and [[backend/10-messaging-and-async/08-dead-letter-queues-1/index|Dead-Letter Queues 1]] first.

After this lesson you will be able to:

1. Put Mama Put's events behind one small interface, so the broker can change without the handlers changing.
2. Publish from the outbox to RabbitMQ with publisher confirms, so "published" means the broker has it.
3. Retry a failed message after a pause that grows, without sending it to every other consumer again.
4. Send messages that can never work to a dead-letter queue at once, and the rest after their last retry.

## What a message broker is
<!-- bite: 1a89059c-8a74-4822-9d59-835e07a109d1 -->

When notifications can't reach the API, its consumer tries the same message again on the very next loop, and a message that can never work comes back forever. In part 3's practice you patched that by hand with `XPENDING`. So what does a tool built for messages give you instead, and what would Mama Put look like on it? **RabbitMQ is a broker built around exchanges (which route) and queues (which hold), with retries and dead letters as settings rather than code.** Redis Streams can do much of this, as Splitting Out a Microservice 3 showed, but you write the routing, the retry pauses and the dead letters yourself.

This is part 1 of 2 on message brokers. This part moves Mama Put's events onto RabbitMQ, to see what a broker does for us. Part 2 tries Kafka, which keeps events in order, compares Azure Service Bus, and decides what Mama Put actually runs.

## Where we stopped
<!-- bite: 12e8aa18-fd18-43a6-b55d-b9cb29632873 -->

Three weak spots in the consumer from part 3, all in `processEntries`:

1. **Retries come back at once.** A handler that fails leaves its message pending; `XAUTOCLAIM` picks it up 60 seconds later, every time, however many times it has failed. If the API is down for ten minutes, that's ten tries per message, all at the same pace.
2. **Dead letters are hand-made.** The practice counted deliveries with `XPENDING` and copied messages to `events:dead` after 5. It works, but it's code we wrote, test and maintain.
3. **A hopeless message is retried like a hopeful one.** If `GetContact` says the customer doesn't exist (`NOT_FOUND`), no amount of waiting will make them exist. That message should go straight to the dead letters.

## Think of it like this
<!-- bite: 6f6186ef-688e-4c02-b3e0-2526054a0f96 -->

Think of a busy motor park.

Messages are passengers. The **exchange** is the park's caller, shouting destinations: "Ibadan! Ibadan!". Each **queue** is a bus loading for one route. A passenger for Ibadan is put on every bus that serves Ibadan, and each bus leaves at its own pace.

When a bus breaks down, its passengers don't go back to the caller to be shouted out again (then every bus to Ibadan would get them twice). They sit in a **waiting room** for that one bus: 10 minutes the first time, an hour the next. After the third breakdown, they're sent to the **station office**, where a person sorts out what's wrong.

**Where the picture stops working.** In the motor park, the waiting room is a room. In RabbitMQ, a waiting room is just another queue that nobody reads: messages sit there until their time runs out, and then RabbitMQ moves them back.

## Terms used in this lesson
<!-- bite: 646ac13f-d734-4f25-ace1-4f479f0864b2 -->

1. **Exchange**: This is where publishers send messages. It holds nothing; it routes each message to the queues bound to it, by routing key.
2. **Queue**: This is where messages wait for a consumer. Each consumer group in Splitting Out a Microservice 3's sense becomes one queue here.
3. **Binding**: This is a rule joining a queue to an exchange, such as "send me every `order.*`".
4. **Publisher confirm**: This is the broker telling the publisher "I have stored this message". Without it, a publish can be lost and nobody knows.
5. **Dead-letter exchange**: This is where RabbitMQ sends a message that a queue gives up on: rejected, expired, or delivered too many times.
6. **Message TTL**: This is how long a message may wait in a queue before it expires. Expired messages go to the dead-letter exchange, which is how a delay queue works.

## Step 1: one interface for the bus
<!-- bite: c23a091d-ffea-4ff1-bf5b-47372f613817 -->

Before touching RabbitMQ, put the bus behind an interface, so handlers never know which broker they're on. A new npm workspace, `bus/`, next to `contracts/`:

```ts
// bus/bus.ts
import type { Envelope } from "../contracts/events.ts";

export interface Publisher {
  // key: what keeps related events together (the order id). Part 2 uses it.
  publish(event: Envelope, key: string): Promise<void>;
  close(): Promise<void>;
}

export interface Subscriber {
  run(handle: (event: Envelope) => Promise<void>, isStopped: () => boolean): Promise<void>;
}

// Thrown by a handler when trying again can never help: dead-letter it now.
export class PermanentError extends Error {}
```

`bus/redis.ts` holds Splitting Out a Microservice 2–3's `XADD` and consumer loop, moved here unchanged and wrapped to fit. The relay calls `publisher.publish(envelope, row.data.orderId)` instead of `redis.xadd`, and notifications' `main.ts` builds a subscriber and passes it the handler. Which one is picked by one setting, `EVENT_BUS=redis`, checked at start-up like every setting in [[backend/frameworks/express/08-production/085-production-config-and-docker-1|Production Config and Docker 1]] will be.

Handlers now say what kind of failure they hit. In `notifications/src/handlers.ts`, a customer the API doesn't know is permanent:

```ts
const customer = await deps.customers.getContact(data.customerId).catch((err) => {
  if (err.code === grpc.status.NOT_FOUND) throw new PermanentError(`no customer ${data.customerId}`);
  throw err;                                   // anything else: worth trying again
});
```

So do a template with a missing blank (step 1 of part 4) and an event that fails its zod check. Everything else is treated as **transient**: it might work later.

## Step 2: RabbitMQ locally
<!-- bite: b04241d8-f74c-4c01-8bf3-6db17caa1338 -->

Add RabbitMQ next to Postgres and the two Redis servers:

```bash
docker run -d --name mama-put-rabbit -p 5672:5672 -p 15672:15672 rabbitmq:4-management
```

Port 5672 is AMQP, the protocol programs speak. Port 15672 is the management page at `http://localhost:15672` (user `guest`, password `guest`, which only works from localhost). You'll watch queues fill and empty there.

Then `npm install amqplib -w bus` and `npm install -D @types/amqplib -w bus`.

## Step 2: Mama Put's layout on RabbitMQ
<!-- bite: 80a152bc-ba92-437a-8344-6f1c957e453c -->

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

## Step 2: declaring it in code
<!-- bite: 4fe75b6d-2a9f-44ce-951e-dd8fe370e076 -->

`bus/rabbitmq.ts` declares everything at start-up. Declaring something that already exists with the same settings does nothing, so every copy of every service can run it:

```ts
const EXCHANGE = "mama-put.events";
const DELAYS = [10_000, 60_000, 300_000];        // 10 s, 1 min, 5 min

export async function declareQueue(ch: amqp.Channel, queue: string, patterns: string[]) {
  await ch.assertExchange(EXCHANGE, "topic", { durable: true });

  await ch.assertQueue(queue, { durable: true, arguments: { "x-queue-type": "quorum" } });
  for (const p of patterns) await ch.bindQueue(queue, EXCHANGE, p);

  // One waiting room per delay. Nobody consumes them; when a message's time is up,
  // RabbitMQ dead-letters it through the default exchange ("") straight back to `queue`.
  for (const ms of DELAYS) {
    await ch.assertQueue(`${queue}.retry.${ms / 1000}s`, {
      durable: true,
      arguments: {
        "x-queue-type": "quorum",
        "x-message-ttl": ms,
        "x-dead-letter-exchange": "",
        "x-dead-letter-routing-key": queue,
      },
    });
  }
  await ch.assertQueue(`${queue}.dead`, { durable: true, arguments: { "x-queue-type": "quorum" } });
}
```

Notifications calls `declareQueue(ch, "notifications.events", ["order.*", "promotion.*"])`; the API's worker calls `declareQueue(ch, "api.partner-webhooks", ["order.ready"])`.

**Quorum queues** keep their messages on disk and, in a cluster, on several servers, so a broker restart loses nothing. They're RabbitMQ 4's recommended kind for anything that matters. The core's [[backend/10-messaging-and-async/04-rabbitmq-2/index|RabbitMQ 2]] shows a restart with and without them.

## Seeing the layout
<!-- bite: e4682f4d-b7de-456c-becc-bca0a318564f -->

One exchange, two consumers' queues, and each queue's own waiting rooms.

![The relay publishes to the topic exchange mama-put.events with the event type as routing key; notifications.events is bound to order.* and promotion.* and api.partner-webhooks to order.ready only; a failed notifications message goes to notifications.events.retry.10s, then .60s, then .300s, each of which sends it back to notifications.events when its time runs out; after the last retry, or at once for a permanent error, it goes to notifications.events.dead](../../../images/ex-rabbit-layout.svg)

## Step 3: publishing with confirms
<!-- bite: e96af119-0d57-424d-a13d-eb6ce57d04f4 -->

The relay from Splitting Out a Microservice 2 marked a row published after `XADD` returned. With RabbitMQ, `publish` returning only means the message is in a buffer in your own process. If the connection drops a moment later, it's gone, and the outbox row says it was sent.

**Publisher confirms** fix that: the broker answers each message once it's safely stored (for a quorum queue, written to disk). The publisher in `bus/rabbitmq.ts`:

```ts
export async function createRabbitPublisher(url: string): Promise<Publisher> {
  const conn = await amqp.connect(url);
  const ch = await conn.createConfirmChannel();
  await ch.assertExchange(EXCHANGE, "topic", { durable: true });

  return {
    async publish(event, key) {
      ch.publish(EXCHANGE, event.type, Buffer.from(JSON.stringify(event)), {
        persistent: true,                    // written to disk, not only memory
        messageId: event.id,                 // the envelope's id: consumers skip repeats by it
        contentType: "application/json",
        headers: { "x-order-key": key },
      });
      await ch.waitForConfirms();            // throws if the broker refused or the connection dropped
    },
    async close() { await ch.close(); await conn.close(); },
  };
}
```

The relay only sets `published_at` after `publish` resolves, so a lost connection means the row is published again next time. The same at-least-once deal as before, and the same reason every consumer skips event ids it has handled.

Waiting for a confirm after every message is slow when there's a backlog. The relay can publish its batch of up to 100 rows, call `waitForConfirms()` once, and then mark all 100. If any failed, it throws, and the whole batch goes again: duplicates, never losses.

## Step 4: consuming, and what a failure does
<!-- bite: e34691ed-01bc-4e9a-8cfc-1a8c3d54d439 -->

The subscriber is short. What matters is what happens when the handler throws:

```ts
export async function createRabbitSubscriber(url: string, queue: string, patterns: string[]): Promise<Subscriber> {
  const conn = await amqp.connect(url);
  const ch = await conn.createConfirmChannel();
  await declareQueue(ch, queue, patterns);
  await ch.prefetch(10);                                  // at most 10 unacked messages at once

  return {
    async run(handle, isStopped) {
      await ch.consume(queue, async (msg) => {
        if (!msg) return;                                 // the queue was deleted
        const attempt = Number(msg.properties.headers?.["x-attempt"] ?? 1);
        try {
          await handle(parseEnvelope(msg.content));       // throws PermanentError on bad JSON or shape
          ch.ack(msg);
        } catch (err) {
          const permanent = err instanceof PermanentError;
          const next = permanent ? `${queue}.dead` : retryQueueFor(queue, attempt);   // .dead after the last delay
          ch.sendToQueue(next, msg.content, {
            ...msg.properties, persistent: true,
            headers: { ...msg.properties.headers, "x-attempt": attempt + 1, "x-last-error": String(err) },
          });
          await ch.waitForConfirms();
          ch.ack(msg);                                    // only after the copy is safely stored
        }
      });
      while (!isStopped()) await sleep(1000);
      await ch.close(); await conn.close();
    },
  };
}
```

Three details carry the lesson:

1. **`sendToQueue`, not `publish` to the exchange.** A failed message goes back only to the queue that failed it. If it went back through `mama-put.events`, the partner-webhooks queue would get a second copy of an event it had already handled.
2. **Copy, confirm, then ack.** If the consumer crashes after the copy is stored but before the ack, the message exists twice: once in the retry queue, once back in the main queue. That's a duplicate, which the handlers already survive. The other order (ack, then copy) could lose it.
3. **`prefetch(10)`** is Calling Other Services Safely 2's bulkhead for messages: one copy of notifications holds at most 10 unfinished messages, so a slow handler can't pull the whole queue into one process's memory.

`retryQueueFor(queue, attempt)` returns `.retry.10s` after attempt 1, `.retry.60s` after attempt 2, `.retry.300s` after attempt 3, and `.dead` after attempt 4.

## Seeing one message's retries
<!-- bite: ebb6ec95-e829-41aa-a9ab-cecc881eae23 -->

A receipt for order 42, while the API is down for six minutes.

![The order.paid event for order 42 fails at 0 s because the API is down; it waits 10 s in retry.10s and fails again at about 10 s; it waits 60 s and fails at about 70 s; it waits 300 s and at about 370 s the API is back and the receipt is planned; had attempt 4 failed too, the message would have gone to notifications.events.dead; a NOT_FOUND customer goes to dead at once on attempt 1](../../../images/ex-rabbit-retries.svg)

## Step 4: the dead-letter queue, and the safety net
<!-- bite: c91dafdb-acd6-4c09-b67b-1b735df0c932 -->

`notifications.events.dead` is a queue nobody consumes automatically. Each message in it carries its last error and attempt count in its headers, so a person can see why it died. Two admin actions, on notifications' internal admin routes from part 4:

1. **Look**: `GET /admin/dead-letters` uses a channel's `get` to read a page of messages without removing them, then `nack`s them back.
2. **Replay**: `POST /admin/dead-letters/replay` moves them back to `notifications.events` with `x-attempt` reset to 1, once the cause is fixed.

Count it as an alert, too: a dead-letter queue that's growing means something is broken that retries can't fix. Observability 2 graphs it.

One more thing RabbitMQ 4 does for free: a quorum queue counts deliveries itself, and after **20** returns (its default `x-delivery-limit`) it drops or dead-letters the message. That catches the one case our code can't: a message that crashes the whole process every time, so `catch` never runs. Give the main queue `"x-delivery-limit": 10` and `"x-dead-letter-exchange": ""` with `"x-dead-letter-routing-key": "notifications.events.dead"`, so even that kind of message ends up somewhere a person can see it. The core's [[backend/10-messaging-and-async/08-dead-letter-queues-1/index|Dead-Letter Queues 1]] shows this net catching a poison message.

## Step 5: what RabbitMQ gave us, and what it cost
<!-- bite: 2777496b-0963-4da4-8f8d-bc404fccbabe -->

Compare with Splitting Out a Microservice 3's Redis consumer:

| | Redis Streams (Splitting Out a Microservice 2–3) | RabbitMQ |
|---|---|---|
| Routing | Every group reads every event and ignores most | Each queue gets only what it's bound to |
| Retry pause | One fixed 60 s, by our `XAUTOCLAIM` | 10 s, 1 min, 5 min, by queue settings |
| Dead letters | Our code, counting `XPENDING` | A queue, plus a delivery limit as a safety net |
| Crashed consumer's messages | Our `XAUTOCLAIM` loop | Back in the queue when the connection drops |
| Keeping old events | Yes, the last ~100,000 | No: an acked message is gone |
| Another thing to run | No, Redis was already there | Yes: a broker to run, watch, back up and upgrade |

The last two rows matter most. RabbitMQ **forgets** a message once every queue has acked it, so you can't replay last week's events into a new consumer. And it's a new piece of infrastructure, with its own failure modes, for a business that sells rice.

## The TypeScript in this lesson
<!-- bite: 7173c3ca-d406-4ade-8783-5eced7efcdfa -->

1. **`export class PermanentError extends Error {}`**: A class with nothing added, used only so `err instanceof PermanentError` can tell this kind of failure from all the others.
2. **`msg.properties.headers?.["x-attempt"] ?? 1`**: `?.` stops at `undefined` instead of throwing if there are no headers; `??` then gives 1 for a message on its first try.
3. **`{ ...msg.properties.headers, "x-attempt": attempt + 1 }`**: Copies every header and replaces one. Quoted keys are needed because of the `-`.
4. **`Promise<Publisher>`**: The function is `async` and resolves to an object that must match the `Publisher` interface, so the relay can't tell RabbitMQ from Redis.

## Your project so far
<!-- bite: 5281c432-a82e-46fa-9759-2905dcf1ae69 -->

```text
mama-put/
├── package.json                      ← workspaces: api, notifications, contracts, bus
├── bus/                              ← NEW workspace
│   ├── package.json                  ← amqplib, ioredis
│   ├── bus.ts                        ← Publisher, Subscriber, PermanentError
│   ├── redis.ts                      ← Splitting Out a Microservice 2–3's XADD and consumer group, moved here
│   └── rabbitmq.ts                   ← declareQueue, confirms, retry queues, dead letters
├── api/
│   └── src/
│       ├── events/relay.ts           ← publisher.publish(envelope, orderId); batches confirmed together
│       └── worker.ts                 ← EVENT_BUS picks the publisher and the partner-webhooks subscriber
└── notifications/
    └── src/
        ├── main.ts                   ← EVENT_BUS picks the subscriber
        ├── handlers.ts               ← NOT_FOUND, bad templates and bad events throw PermanentError
        └── admin.routes.ts           ← dead letters: look and replay
```

Only the new and changed files are shown. `EVENT_BUS` stays `redis` by default; part 2 explains why.

## Common mistakes
<!-- bite: 54ee31b0-408a-4f33-9a28-51e158235ec9 -->

1. **Retrying through the exchange.** Every other queue bound to that key gets the message again. Send it back to the one queue that failed.
2. **Acking before the retry copy is confirmed.** A crash in between loses the message.
3. **No publisher confirms.** `publish` returning means "in my buffer", not "stored".
4. **Retrying permanent failures.** A customer who doesn't exist won't exist in 5 minutes either. Dead-letter it at once.
5. **A dead-letter queue nobody watches.** It fills quietly. Alert when it grows.

## Check your understanding
<!-- bite: c90d4b43-b254-4a00-a89c-9a1fb636bfd8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a585e48a" -->
   A message fails at 0 s. The retry delays are 10 s, 60 s and 300 s, and every attempt fails instantly. Roughly when is its fourth attempt, and where does it go if that fails too?

   - [x] At about 370 s, then to the dead-letter queue
   - [ ] At about 300 s, then to the dead-letter queue
   - [ ] At about 370 s, then back to retry.10s
   - [ ] At about 70 s, then to the dead-letter queue

   <details><summary>Answer</summary>

   At about 370 s (0 + 10 + 60 + 300), then to the dead-letter queue. Attempt 2 is at about 10 s, attempt 3 at about 70 s, attempt 4 at about 370 s, and there's no delay after the last one.

   </details>

2. <!-- q: open id="56bb796a" -->
   A developer retries a failed `order.ready` message by publishing it to `mama-put.events` again, with routing key `order.ready`. Notifications failed it; the partner-webhooks queue had handled it fine. What goes wrong?

   <details><summary>Answer</summary>

   The exchange routes it to every queue bound to `order.ready`, so the partner-webhooks queue gets a second copy and Okada Riders may get a second webhook (their duplicate check by event id should catch it, but we've made work and risk for nothing). Retries should go back only to the queue that failed, with `sendToQueue` through the retry queues.

   </details>

3. <!-- q: mcq id="ffcd4075" -->
   `GetContact` answers `NOT_FOUND` for the customer on an `order.paid` event. What should the consumer do with the message?

   - [x] Send it to the dead-letter queue at once
   - [ ] Retry after 10 s, 60 s and 300 s, then dead-letter it
   - [ ] Ack it and forget it
   - [ ] Leave it unacked so it comes back

   <details><summary>Answer</summary>

   Dead-letter it at once. A missing customer is a permanent failure: waiting won't create them. It still goes somewhere a person can look, because a paid order for an unknown customer is a bug worth seeing.

   </details>

4. <!-- q: open id="b8390e4b" -->
   The consumer stores the retry copy, then crashes before it acks the original. What happens to the message, and why is that the right way round?

   <details><summary>Answer</summary>

   The original wasn't acked, so when the connection drops RabbitMQ puts it back in the main queue, and the copy is also waiting in the retry queue: the message will be handled twice. Handlers already skip repeats by event id, so a duplicate is harmless. Acking first and then copying could lose the message entirely if the crash came between the two.

   </details>

5. <!-- q: mcq id="a7d0edb9" -->
   What does `await ch.waitForConfirms()` in the relay guarantee?

   - [x] The broker has stored every message published on that channel so far, or it throws
   - [ ] Every consumer has handled the messages
   - [ ] The messages are in the publisher's buffer
   - [ ] The outbox rows are marked published

   <details><summary>Answer</summary>

   That the broker has stored them (for a quorum queue, on disk), or the call throws. It says nothing about consumers. The relay marks outbox rows published only after it resolves, so a lost connection means a resend, never a loss.

   </details>

## Practice
<!-- bite: e06bfe4c-8c1a-4fb1-86bd-e1e674f58c50 -->

1. Make the `bus/` workspace with `Publisher`, `Subscriber` and `PermanentError`, and move Splitting Out a Microservice 2–3's Redis code into `bus/redis.ts` so everything still works with `EVENT_BUS=redis`.
2. Start RabbitMQ, write `bus/rabbitmq.ts`, and run both services with `EVENT_BUS=rabbitmq`.
3. Throw `PermanentError` for `NOT_FOUND`, a bad template and a bad event.
4. Add the dead-letter look and replay routes.

**Done when** with `EVENT_BUS=rabbitmq`, paying for an order sends one receipt; with the API stopped, the management page shows the message moving through `retry.10s`, `retry.60s` and `retry.300s`, and the receipt arrives once the API is back; an event for a customer that doesn't exist lands in `notifications.events.dead` on its first attempt; and switching back to `EVENT_BUS=redis` still works.

## Before moving on
<!-- bite: b631f4b6-2a26-4510-afbc-f5439f2e360e -->

RabbitMQ gave Mama Put real routing, retries that wait, and dead letters as settings. The handlers didn't change; only the bus did.

But look at what a retry did to order 42 in the picture: its `order.paid` waited six minutes in the retry queues, while its `order.ready`, published later, went straight through. Ada was told her food was ready before she got her receipt. A retry moves a message to the back of the line. For a receipt that's odd but harmless. For anything that has to see events in the order they happened, it's a bug.

**Next:** [[backend/frameworks/express/07-more-than-one-service/066-message-brokers-2|Message Brokers 2: Kafka, Order and Choosing]]. Partitions keyed by order id, what keeping order costs, Azure Service Bus compared, and what Mama Put runs.

## Related
<!-- bite: 958d39c2-a391-4202-8f96-c0e4807a4034 -->

- [[backend/10-messaging-and-async/03-rabbitmq-1/index|RabbitMQ 1]] and [[backend/10-messaging-and-async/04-rabbitmq-2/index|RabbitMQ 2]]: exchanges, queues, confirms and quorum queues, from the start
- [[backend/10-messaging-and-async/09-dead-letter-queues-2/index|Dead-Letter Queues 2]]: looking after a dead-letter queue
- [[backend/frameworks/express/07-more-than-one-service/064-splitting-out-a-microservice-4|Previous: Splitting Out a Microservice 4]]

## About this lesson
<!-- bite: 70589fbc-e3f0-4842-8c30-ffcda3abc636 -->

**Level:** Advanced. Lesson 65, part 1 of 2 on message brokers, in [[backend/frameworks/express/index|Express]]. Covers a `Publisher`/`Subscriber` interface with a `PermanentError`, Mama Put's events on a RabbitMQ topic exchange with one quorum queue per consumer, publisher confirms in the outbox relay, retry queues at 10 s, 1 min and 5 min that send a message back only to the queue that failed it, dead letters at once for permanent failures and after the last retry for the rest, a delivery limit as a safety net, and what RabbitMQ costs compared with Redis Streams. Added on 2026-12-10 as one of the missing Mama Put steps. Written against RabbitMQ 4 and amqplib 0.10; not run yet (see the subject's live-run list).
