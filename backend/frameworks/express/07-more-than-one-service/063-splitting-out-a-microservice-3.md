---
id: d7ad3961-a3c2-470d-adb1-b9138f6f099f
---

# Splitting Out a Microservice 3: Consumers and the Notifications Service

**A consumer group is a named group of readers sharing one stream.**

## Before you start
<!-- bite: 87b15f04-8007-4fc4-99b3-c58634ab1e1d -->

You should have the outbox and the relay publishing to `events:orders` from [[backend/frameworks/express/07-more-than-one-service/062-splitting-out-a-microservice-2|Splitting Out a Microservice 2]], and the gRPC client with deadlines from [[backend/frameworks/express/06-other-ways-to-talk/055-grpc-2|gRPC 2]].

After this lesson you will be able to:

1. Consume events with Redis Streams consumer groups, acking only after the work is done.
2. Recover messages a crashed copy was holding, and set aside ones that can never work.
3. Build the notifications service: handlers that ignore unknown events, skip repeats, and fetch fresh details from the API over gRPC.
4. Test each piece, and the contract between the services.

## What a consumer group is
<!-- bite: 27123cc8-06e6-41f5-9da5-8749accb5aac -->

Part 2 got every event into a stream, at least once. Now someone has to read them: two copies sharing the work, a copy that crashes halfway, the same event twice. So how does a service listen without losing a receipt or sending two? **Each message goes to one member of the group, and the group remembers how far it has read, so a reader that was away picks up where it left off.** That's the "events must wait for him" from part 1's picture of the boy who calls names.

This is part 3 of 4. We read the stream with a consumer group, build the notifications service on top of it, see what leaves the API, and test it all.

## Where we stopped
<!-- bite: 08731187-c8d6-4563-9755-f59ecc92524a -->

Part 2 made the API publish every change as an event in `events:orders`, at least once, through the outbox and the relay. The `notifications/` folder is still empty, and receipts still come from the API's own worker.

## Terms used in this lesson
<!-- bite: 4c2f52bd-e8a8-47af-84e6-b76519a8ca89 -->

1. **Consumer group**: This is a named group of readers sharing one stream. Each message goes to one member of the group, and the group remembers how far it has read.
2. **Acknowledge (ack)**: This is a consumer telling the stream "I've finished this message", so it isn't given out again.
3. **Pending**: This is a message given to a consumer that hasn't acked it yet. If that consumer crashes, the message stays pending until another one claims it.

## Step 1: consuming with consumer groups
<!-- bite: 82806047-de09-407c-8403-5b9f5c0c0a0c -->

A Redis Stream keeps its messages after they're read. A **consumer group** is a named reader with a bookmark: "group `notifications` has read up to message X". Several copies of the notifications service can join the same group; each message goes to **one** of them, and the group's bookmark moves on. A different group (the API's `partner-webhooks`) has its own bookmark and gets *every* message too.

```text
events:orders ──┬──► group "notifications"     → notifications copy 1, copy 2 (share the work)
                └──► group "partner-webhooks"  → api worker (its own bookmark)
```

`notifications/src/consumer.ts`:

```ts
import { Redis } from "ioredis";
import { Envelope } from "../../contracts/events.ts";

const STREAM = "events:orders";

export function createConsumer(deps: {
  redis: Redis;
  group: string;
  name: string;                                     // this copy's name, e.g. its hostname
  handle: (event: Envelope) => Promise<void>;
  log: (m: string, d: object) => void;
}) {
  const { redis, group, name } = deps;

  async function ensureGroup() {
    try {
      await redis.xgroup("CREATE", STREAM, group, "$", "MKSTREAM");
    } catch (err) {
      if (!String(err).includes("BUSYGROUP")) throw err;   // already exists: fine
    }
  }

  async function processEntries(entries: [string, string[]][]) {
    for (const [messageId, fields] of entries) {
      const raw = fields[fields.indexOf("event") + 1];
      const parsed = Envelope.safeParse(JSON.parse(raw ?? "null"));
      if (!parsed.success) {
        deps.log("bad event, skipping", { messageId });
        await redis.xack(STREAM, group, messageId);
        continue;
      }
      try {
        await deps.handle(parsed.data);
        await redis.xack(STREAM, group, messageId);
      } catch (err) {
        deps.log("event handling failed, will retry", { messageId, type: parsed.data.type, error: (err as Error).message });
        // not acked: it stays pending and is picked up again below
      }
    }
  }

  async function loop(isStopped: () => boolean) {
    await ensureGroup();
    while (!isStopped()) {
      // 1. Messages another copy took and never finished (it crashed): claim them after 60 s.
      const [, stuck] = (await redis.xautoclaim(STREAM, group, name, 60_000, "0-0", "COUNT", 10)) as [string, [string, string[]][]];
      if (stuck.length) await processEntries(stuck);

      // 2. New messages, waiting up to 5 s for some to arrive.
      const result = (await redis.xreadgroup("GROUP", group, name, "COUNT", 10, "BLOCK", 5000, "STREAMS", STREAM, ">")) as
        | [string, [string, string[]][]][]
        | null;
      if (result) await processEntries(result[0][1]);
    }
  }

  return { loop };
}
```

## Seeing two groups on one stream
<!-- bite: 7d25c6d7-aa9a-4b29-9e17-879858ad1193 -->

One stream, two groups, each with its own bookmark.

![The stream events:orders feeds two consumer groups: in the group notifications, copy 1 and copy 2 share the messages so each event is handled once; the group partner-webhooks in the API worker gets every event too, with its own bookmark](../../../images/ex-consumer-groups.svg)

## Step 1: what each command does
<!-- bite: 52e2c45a-a3d3-4f69-8a8b-d43677a5603b -->

The consumer above is short, but every Redis command in it matters.

The important ideas:

1. **`XGROUP CREATE ... $ MKSTREAM`** creates the group once, starting from "now" (`$`), and creates the stream if it doesn't exist yet. Running it again gives a `BUSYGROUP` error, which just means "already there".
2. **`XREADGROUP ... STREAMS events:orders >`**: `>` means "messages nobody in my group has been given yet". `BLOCK 5000` waits up to 5 seconds for new ones instead of asking in a tight loop.
3. **`XACK` only after handling succeeded.** Until then the message is *pending*: given to this copy, not finished.
4. **`XAUTOCLAIM`**: if a copy crashed while holding messages, they stay pending forever. Every loop, we claim pending messages older than 60 seconds and handle them ourselves. That's Background Jobs and Queues 1's "stalled job", done by hand. A message that keeps failing would come back forever, so in the practice you'll count deliveries (`XPENDING` tells you) and move a message that's failed many times to a "dead letters" stream for a person to look at.
5. **A bad message is acked and logged**, not retried. It will never become valid.
6. **One consumer reads in order**, but with two copies, messages are processed side by side, so order across copies isn't guaranteed. Our handlers don't depend on order (step 2 checks what was already sent rather than trusting the order of events). If you ever need strict order per order, partition by order id. That's where systems like Kafka shine.

Redis Streams are a good fit for Mama Put: already running, simple, fast. Bigger systems use Kafka, NATS JetStream or RabbitMQ for the same idea with more guarantees, more tools, and more to run. The patterns here (outbox, envelopes, groups, acks, idempotent handlers) carry over unchanged.

## Seeing a message's life
<!-- bite: 0f279c41-f823-4edf-b0ac-1f3bd7af1e2e -->

Where a message goes after `XREADGROUP` hands it out, including when things go wrong.

![A message handed out by XREADGROUP is pending; if the handler succeeds it is acked; if the handler throws it stays pending; if the copy crashes, after 60 seconds another copy claims it with XAUTOCLAIM and handles it; a message that can never parse is acked and logged; one that keeps failing goes to events:dead for a person](../../../images/ex-pending.svg)

## Step 2: the notifications service
<!-- bite: f2113482-cab4-45f6-9474-6fc741ee2a8e -->

`notifications/` is a new Node project, same setup as the API: TypeScript run directly, zod, pg, ioredis, `@grpc/grpc-js`.

```text
notifications/
├── package.json · tsconfig.json · .env.example
├── migrations/
│   ├── 001_sent_notifications.sql
│   └── 002_preferences.sql
└── src/
    ├── main.ts               ← composition root: db, redis, grpc clients, providers, consumer
    ├── consumer.ts           ← the consumer group loop
    ├── handlers.ts           ← one function per event type
    ├── sent.ts               ← sent_notifications: wasSent, record
    ├── clients/              ← gRPC clients for the API: menu, customers
    ├── providers/            ← mailer.ts, sms.ts (console versions for development)
    └── health.ts             ← a tiny HTTP server: GET /health
```

`notifications/migrations/001_sent_notifications.sql`:

```sql
CREATE TABLE sent_notifications (
  event_id     uuid        NOT NULL,
  kind         text        NOT NULL,     -- 'receipt-email', 'ready-sms', ...
  customer_id  text        NOT NULL,
  sent_at      timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (event_id, kind)
);
```

## Step 2: the handlers
<!-- bite: 5aae1cd7-6789-42ab-bfe2-d99dcab33bba -->

One function per event type, and a rule for everything else.

The handlers, `notifications/src/handlers.ts`:

```ts
import { EVENTS, type Envelope } from "../../contracts/events.ts";

export function createHandlers(deps: Deps) {
  async function onOrderPaid(event: Envelope) {
    const data = EVENTS["order.paid"][1].parse(event.data);
    if (await deps.sent.wasSent(event.id, "receipt-email")) return;

    const [customer, dish] = await Promise.all([
      deps.customers.getContact(data.customerId),
      deps.menu.getDish(data.dishId),
    ]);
    if (!customer.email || !(await deps.preferences.wantsEmail(data.customerId))) return;

    await deps.mailer.send({
      to: customer.email,
      subject: `Mama Put receipt for order ${data.orderId}`,
      text: `Thank you, ${customer.firstName}! ${data.quantity} × ${dish.name}, ₦${(data.totalKobo / 100).toLocaleString("en-NG")}.`,
    });
    await deps.sent.record(event.id, "receipt-email", data.customerId);
  }

  async function onOrderReady(event: Envelope) {
    const data = EVENTS["order.ready"][1].parse(event.data);
    if (await deps.sent.wasSent(event.id, "ready-sms")) return;
    const customer = await deps.customers.getContact(data.customerId);
    if (!customer.phone || !(await deps.preferences.wantsSms(data.customerId))) return;
    await deps.sms.send(customer.phone, `Mama Put: order ${data.orderId} is ready. Come and enjoy!`);
    await deps.sent.record(event.id, "ready-sms", data.customerId);
  }

  return async function handle(event: Envelope) {
    if (event.type === "order.paid" && event.version === 1) return onOrderPaid(event);
    if (event.type === "order.ready" && event.version === 1) return onOrderReady(event);
    // Anything else: not for us. Returning normally acks it.
  };
}
```

1. **Unknown types and versions are ignored**, not errors. The API will publish events notifications doesn't care about (`order.placed`), and new versions before notifications has learned them. Ignoring them is what lets the API change without asking notifications first.
2. **`wasSent` then send then `record`**: Background Jobs and Queues 2's choice. If the service crashes after sending but before recording, the message is redelivered and sent again. A duplicate receipt is better than none. The primary key `(event_id, kind)` stops normal repeats.
3. **Contact details come from the API**, fresh, at the moment of sending, via gRPC: a new `CustomersService.GetContact` in `proto/mamaput/customers/v1/customers.proto`, served by the API next to `MenuService`. It returns first name, email and phone, and nothing else.
4. **If a gRPC call fails, the handler throws**, the message isn't acked, and it's retried. The customer gets the receipt a little late. That's the whole point of the split: the API being briefly unreachable delays texts; it never loses them, and texts being slow never delays orders.

## Step 2: running it
<!-- bite: 7fc83f25-ee9f-4c4f-a465-6752871e564f -->

One warning before it runs, then three terminals.

`GetContact` returns personal data to another service. Right now, anything that can reach port 50051 could call it. That's not acceptable for long, and it's the first thing Calling Other Services Safely 3 fixes, with service-to-service authentication. Until then, the port must stay on the internal network only.

`main.ts` builds everything and runs the loop, with a polite shutdown like Background Jobs and Queues 1's worker: on `SIGTERM`, set `stopped`, let the current message finish, close Redis, Postgres and the gRPC clients.

Run it in a third terminal:

```bash
npm run dev -w notifications
```

Pay for an order (or send yourself a signed test webhook, Payments and Webhooks 2), and watch: the API commits the payment and the outbox row together; the relay publishes it; the notifications service reads it, calls the API over gRPC for the contact and dish name, and the console mailer prints the receipt.

## Step 3: what changes in the API
<!-- bite: 15e2c9d2-2741-4c38-a155-53ec6c8a64ad -->

1. **Deleted**: the `send-receipt` job and processor, the `emails` queue, the `Mailer`, the receipts part of the sweeper, the email provider's key. The API no longer sends any email at all.
2. **Added**: the outbox, the relay (in the worker), `addToOutbox` in `markSucceeded`, `updateStatus` and `place`, and `CustomersService` on the gRPC server.
3. **Changed**: partner webhooks now come from the API's own consumer group, `partner-webhooks`, reading `order.ready`, instead of from inside `updateStatus`.

Count what the notifications team can now do without touching the API: change any message's wording, add a WhatsApp channel, switch email providers, add quiet hours. And what the API team can do without touching notifications: everything, as long as the events keep their shape.

## Step 4: testing across services
<!-- bite: 40e31770-d188-4fa6-97b4-9d5b958c3f8c -->

1. **Handlers, alone**: fake `customers`, `menu`, `mailer`, `sent`. Feed an `order.paid` envelope; check one email. Feed it again; check still one. Feed an unknown type; check nothing happens and nothing throws.
2. **The outbox, against Postgres** (Testing 2's integration tests): `markSucceeded` leaves exactly one `order.paid` row; a second call leaves still one; a failed transaction leaves none.
3. **The relay**: after `runOnce`, rows have `published_at` and the stream has the events. Point it at a test Redis database.
4. **The consumer**: put three events in a test stream; run one loop; check they're acked. Make the handler throw once; check the message is still pending, then gets handled after `XAUTOCLAIM`.
5. **The contract**: both sides import `contracts/events.ts`, so a test in the API that builds every event it publishes and parses it with the contract schema catches drift before it ships. CI and Deployment 1 runs the tests of both services on every change, which is the real payoff of the monorepo.

## The TypeScript in this lesson
<!-- bite: cc0fa8cb-5401-4927-8b48-3659d269472f -->

1. **`EVENTS["order.paid"][1].parse(event.data)`**: Looks up the schema for a type and version, then checks the data. Because `EVENTS` is `as const`, TypeScript knows exactly which schema that is, and `data` gets its real type.
2. **`(await redis.xreadgroup(...)) as [string, [string, string[]][]][] | null`**: Stream commands return deeply nested arrays, and ioredis types them loosely. The cast writes out what Redis really returns: a list of streams, each with a list of `[messageId, [field, value, field, value...]]`.
3. **`for (const [messageId, fields] of entries)`**: Destructuring each entry into its two parts right in the loop.
4. **`fields[fields.indexOf("event") + 1]`**: Stream fields come as a flat list, `["event", "{...}"]`. The value is the item after the field's name.
5. **`return onOrderPaid(event)`** inside an `async` function: returning a promise from an async function waits for it, so errors from the handler still reach the consumer's `catch`.

## Your project so far
<!-- bite: 6f4cfd78-e994-4c31-8246-afb7a07b9e8e -->

```text
mama-put/
├── proto/mamaput/
│   ├── menu/v1/menu.proto
│   └── customers/v1/customers.proto      ← NEW: CustomersService.GetContact
├── contracts/events.ts
├── api/
│   └── src/
│       ├── events/
│       │   ├── outbox.ts · relay.ts
│       │   └── partner-webhooks.consumer.ts ← NEW: order.ready → webhook delivery (closes Payments and Webhooks 3's gap)
│       ├── grpc/customers.server.ts      ← NEW: GetContact
│       ├── worker.ts                     ← runs the relay and the partner-webhooks consumer; no more emails
│       └── jobs/ · mcp/ · graphql/ · kitchen/ · menu/ · auth/ · shared/ · webhooks/ · admin/ · docs/ · db/
└── notifications/                        ← NEW service
    ├── package.json · tsconfig.json · .env.example
    ├── migrations/   001_sent_notifications.sql · 002_preferences.sql
    └── src/
        ├── main.ts                       ← composition root, polite shutdown
        ├── consumer.ts                   ← XGROUP, XREADGROUP, XACK, XAUTOCLAIM
        ├── handlers.ts                   ← order.paid → receipt email; order.ready → text
        ├── sent.ts · preferences.ts
        ├── clients/menu.ts · clients/customers.ts
        ├── providers/mailer.ts · providers/sms.ts
        ├── health.ts
        └── *.test.ts
```

Only the new and changed files are shown. The API's mailer, `emails` queue and receipt job are gone.

## Common mistakes
<!-- bite: a7d83c80-b984-462d-a3be-9fc8b4ece4ce -->

1. **Acking before handling.** A crash loses the message. Ack after.
2. **Treating unknown event types as errors.** Then every new event the API adds breaks every consumer.
3. **No plan for messages that always fail.** They come back forever. Count attempts and move them aside.

## Check your understanding
<!-- bite: d13295eb-0ef1-4501-bb05-80b3a129fb35 -->

Try each one before you open the answer.

1. <!-- q: open id="39ee5e36" -->
   Two copies of notifications are in the same consumer group. Does each send a receipt?

   <details><summary>Answer</summary>

   No. A consumer group gives each message to one member. They share the work; each event is handled once by the group (or occasionally twice after a crash, which the event id handles).

   </details>

2. <!-- q: open id="27d80815" -->
   The API starts publishing `order.placed`, which notifications has never heard of. What does notifications do?

   <details><summary>Answer</summary>

   Ignores it. The handler only acts on the types and versions it knows; anything else returns normally and is acked. That's what lets the API add events without coordinating with every consumer.

   </details>

3. <!-- q: mcq id="dc017713" -->
   When should a consumer `XACK` a message?

   - [x] After the handler has finished successfully
   - [ ] As soon as `XREADGROUP` returns it
   - [ ] Before calling the API over gRPC
   - [ ] Never: `MAXLEN` trims it anyway

   <details><summary>Answer</summary>

   After handling succeeded. Ack earlier, and a crash in the middle loses the message, because the stream thinks it's done.

   </details>

4. <!-- q: mcq id="2ee69507" -->
   A copy of notifications crashes while holding three messages. What happens to them?

   - [x] They stay pending, and after 60 s another copy claims them with `XAUTOCLAIM`
   - [ ] They are lost
   - [ ] They go to the `partner-webhooks` group instead
   - [ ] Redis gives them to every group again

   <details><summary>Answer</summary>

   They stay pending, given to a copy that's gone. Every loop, the other copies run `XAUTOCLAIM`, take pending messages older than 60 seconds, and handle them.

   </details>

5. <!-- q: gap id="748e78a1" answers="5|five" -->
   `XREADGROUP ... COUNT 10 BLOCK 5000` waits up to ___ seconds for new messages, instead of asking in a tight loop.

   <details><summary>Answer</summary>

   5 seconds (5000 milliseconds).

   </details>

6. <!-- q: open id="22638858" -->
   The API is restarting when notifications handles an `order.paid`, so `GetContact` fails. What happens to that customer's receipt?

   <details><summary>Answer</summary>

   The handler throws, so the message isn't acked. It stays pending and is handled again later, so the receipt arrives a little late but is never lost. And no order waited for notifications at any point: that's the whole point of the split.

   </details>

## Practice
<!-- bite: a2612154-5204-4013-a5fa-45dbd1ae1ce0 -->

1. Write `customers.proto` and `CustomersService.GetContact` in the API, returning only first name, email and phone.
2. Write the API's `partner-webhooks` consumer, and delete the `deliveries.enqueue` call from `updateStatus`.
3. Add dead letters: use `XPENDING` to find messages delivered more than 5 times, copy them to `events:dead` with the error, and ack them. Add an admin route in the API (or a script) to look at them.
4. Move the "how was your food?" email to notifications: on `order.collected`, schedule it an hour later (BullMQ in notifications' own Redis queue, or a `send_at` column and a loop).
5. Write the tests from step 4.

**Done when** paying for an order sends one receipt from the notifications service while the API has no email code left; stopping the notifications service, paying for three orders, and starting it again sends all three receipts; and killing the API's worker in the middle of relaying and starting it again still gives no customer two receipts.

## Before moving on
<!-- bite: 1190b425-7e16-408b-9df2-764d10ca35b6 -->

Mama Put is now two services: the API, which owns orders, payments and customers, and notifications, which owns how and when customers hear from us. They share no tables. The API says what happened, reliably, through the outbox and a stream; notifications listens, at its own pace, and asks the API for details over gRPC.

But look at what notifications actually does: two messages, worded inside `handlers.ts`, sent by whichever channel the code picked. Mama's new helper wants to change the wording herself, add WhatsApp, stop texts at midnight, cap the lunch specials, and know whether a text really arrived. Each of those is a job the handler shouldn't be doing in code.

**Next:** [[backend/frameworks/express/07-more-than-one-service/064-splitting-out-a-microservice-4|Splitting Out a Microservice 4: A Notification Platform]]. Versioned templates, channels per customer, quiet hours, limits, and delivery receipts.

## Related
<!-- bite: 23120b5e-915d-4307-8b4a-3e6d8507f97a -->

- [[backend/frameworks/express/06-other-ways-to-talk/054-grpc-1|gRPC 1]]: the calls notifications makes back to the API
- [[backend/frameworks/express/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]]: at-least-once delivery, the first time
- [[backend/frameworks/express/07-more-than-one-service/062-splitting-out-a-microservice-2|Previous: Splitting Out a Microservice 2]]

## About this lesson
<!-- bite: 729f32f4-8ae4-4a6a-9ee5-391b8d2cd5d0 -->

**Level:** Advanced. Lesson 63, part 3 of 4 on splitting out a microservice, in [[backend/frameworks/express/index|Express]]. Covers Redis Streams consumer groups with `XGROUP`, `XREADGROUP`, `XACK` and `XAUTOCLAIM`, pending messages and dead letters, ignoring unknown events, idempotent handlers, the notifications service fetching fresh details over gRPC, what moved out of the API, and testing handlers, the outbox, the relay, the consumer and the shared contract. Split from the single "Splitting Out a Microservice" lesson on 2026-12-10.
