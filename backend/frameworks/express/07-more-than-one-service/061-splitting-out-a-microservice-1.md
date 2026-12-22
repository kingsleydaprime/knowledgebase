---
id: b5842dc4-4cfb-4654-aaf2-be091e670530
---

# Splitting Out a Microservice 1: Where to Cut

**A microservice is a separate program, with its own code, its own data and its own deploys, that does one part of a bigger system's job and talks to the other parts only through the network.**

## Before you start
<!-- bite: a18be7aa-a1cd-4a59-ab37-98ebcd1348e0 -->

You should have everything up to [[backend/frameworks/express/06-other-ways-to-talk/060-mcp-in-production-3|MCP in Production 3]], and especially the jobs from [[backend/frameworks/express/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]] and the gRPC server from [[backend/frameworks/express/06-other-ways-to-talk/054-grpc-1|gRPC 1]].

After this lesson you will be able to:

1. Say honestly when splitting a service is worth it, and what it costs.
2. Choose a good first service to split out, and decide which data it owns.
3. Design events: names, a shared envelope, versions, and how much data they carry.

## What a microservice is
<!-- bite: 004ad131-9798-4f28-9a5b-f8b1f972f58b -->

So far Mama Put has been one program, plus its worker. But one SMS provider's bad hour just made our delivery partner's webhooks late, and changing a receipt's wording means deploying payments too. So when should a job become a program of its own, and where do we draw the line? **Splitting one out means taking a job your main app does today and giving it to a new service of its own.** This lesson makes Mama Put two services, and the hard part isn't writing the second one. It's how they talk without becoming one program again, tangled across a network.

This is part 1 of 4. Here we decide whether to split at all, what to split out first, who owns which data, and what the events between the services look like. Part 2 publishes those events reliably with an outbox. Part 3 builds the notifications service that reads them, and part 4 grows it into a platform for every message.

## Where we stopped
<!-- bite: e34e3a71-0f18-415d-9d16-91c0f6a600eb -->

Look at everything the API's worker does to talk to customers:

1. Receipt emails (Background Jobs and Queues 2), through an email provider, with its own API key.
2. "How was your food?" emails, delayed an hour.
3. Soon: a text message when the order is ready, through an SMS provider, with another key.

And look at what happened last Tuesday (pretend). The SMS provider was slow for an hour. The worker's `emails` queue filled up, retries piled on, the worker used all its CPU, and Payments and Webhooks 3's partner webhooks to Okada Riders, in the same worker, ran late. One provider's bad hour reached our delivery partner.

Also, Mama has hired someone to look after customer messages: wording, templates, which messages to send when. Every small change to a template means deploying the *whole* API, payments and all.

Those are the two real reasons to split something out: **one part's failures shouldn't reach the rest**, and **one part should change on its own schedule**. Notifications has both.

## Think of it like this
<!-- bite: 0865ec04-e257-4bcc-9755-9d811f0b4504 -->

When Mama Put was small, Mama took orders, cooked, collected money and shouted "Bayo, your food is ready!", all herself.

Now it's busy. She hires a boy just for calling names and sending texts. He has his own corner, his own phone, his own list of customers' numbers. Mama doesn't tell him how to send a text; she just rings a little bell and calls "order 42 is ready" into the room. Anyone whose job involves ready orders hears it. The boy hears, looks up who ordered 42, and texts them.

If the boy's phone runs out of credit, Mama keeps cooking. The orders don't stop. The texts are late, and that's all.

The bell and the call into the room are **events**. The boy is the notifications service. "Mama doesn't care who's listening" is the point.

**Where the picture stops working.** In a room, if the boy steps out, he misses the call. Our events must wait for him: when he comes back, everything called while he was away must still be there, in order. That's what a stream with consumer groups gives us.

## Terms used in microservices
<!-- bite: 0aa08098-5041-47b9-9ad2-b68fd272e79b -->

1. **Monolith**: This is one program that does everything. Not an insult: most good systems start as one, and many stay one.
2. **Service boundary**: This is the line around what a service owns: its job, its code, its data.
3. **Event**: This is a message saying something **already happened**, like `order.paid`. The sender doesn't know or care who's listening.
4. **Command**: This is a message asking someone to **do** something, like "send this email". Compare with an event: a command has a target; an event doesn't.
5. **Eventual consistency**: This means different services see a change at slightly different times. For a moment, the API knows order 42 is paid and notifications doesn't yet. Soon, they agree.

## Step 1: should you, really?
<!-- bite: 8245a85d-2457-4a00-912d-5fd2f9a2b018 -->

Microservices are fashionable, and many teams regret them. Be honest about the costs before paying them:

| You get | You pay |
|---|---|
| A failure in one service stays there | Every call between services can fail, be slow, or arrive twice |
| Each service deploys on its own | Changes that span services need careful ordering (versions, both shapes for a while) |
| Each service keeps its own secrets and data | Data is in several places; "join" across services means network calls |
| Teams can own their service | Debugging means following one request through several programs (Observability 3) |
| Scale only the busy part | More to run, watch, secure and pay for |

The usual good advice is **"monolith first"**: build one well-structured program, with clear folders and services inside (Structuring an Express App and Wiring Dependencies), and split only when a real reason appears. Feature folders that only talk through service interfaces are already most of the way there. That's why this split will be fairly painless.

Mama Put, honestly, could stay one program for years. We're splitting notifications to learn how, and because it's the classic **good first candidate**:

1. It has clear edges: "something happened; tell the customer".
2. It doesn't need to answer anyone in a hurry. A receipt a minute late is fine.
3. It talks to unreliable outside providers, whose failures we want kept away from orders and payments.
4. Nothing else needs to wait for it. Nobody's request fails because a text wasn't sent.

A **bad** first candidate would be "payments" or "menu": the API needs them in the middle of placing an order, so every order would become a network call that can fail.

## Step 2: the new layout
<!-- bite: 27cdc9e3-4a70-4286-9895-7c3ec8981215 -->

Two services, plus things they share, in one repository (a **monorepo**):

```text
mama-put/
├── api/              ← the old mama-put-api, moved down one folder
├── notifications/    ← NEW: the notifications service
├── proto/            ← moved up from api/: .proto files both services use
└── contracts/        ← NEW: event definitions both services use
```

A monorepo keeps shared contracts in one place, lets one pull request change both sides, and runs all tests together (CI and Deployment 1). Some companies use one repository per service instead; then shared contracts go in their own repository or package. Both work. For two services and one team, a monorepo is simpler.

Each service still has its own `package.json`, its own dependencies, its own tests and (in Production Config and Docker 2) its own Docker image. Sharing a repository is not sharing a program.

One file ties the folders together, `mama-put/package.json`:

```json
{
  "name": "mama-put",
  "private": true,
  "workspaces": ["api", "notifications", "contracts"]
}
```

These are **npm workspaces**. Run `npm install` once in `mama-put/`, and npm installs every folder's dependencies into one `node_modules` at the top, with one `package-lock.json`. That matters for `contracts/`: its file imports `zod`, and Node looks for `zod` in `node_modules` folders *above* the file. With workspaces, `mama-put/node_modules/zod` is right there. (`contracts/` gets a tiny `package.json` of its own, listing `zod` as its dependency.) From now on, run `npm install` at the top, and run a service's scripts with `npm run dev -w api` or `npm run dev -w notifications`.

## Step 3: who owns which data
<!-- bite: 03379b35-c335-4748-9b46-845853c2a71a -->

The most important rule in this lesson: **a service's database is private.** The notifications service never reads the API's tables, and the API never reads notifications' tables. Everything goes through events or APIs.

Why so strict? Because a shared table is a hidden contract. If notifications reads `users.email` directly, then renaming that column in the API breaks notifications, with no warning, and the two services can never deploy separately again. You'd have a monolith with network problems.

So the notifications service gets its own database, on the same Postgres server for now, with its own user that can't see the API's database:

```sql
CREATE DATABASE mama_put_notifications;
CREATE USER notifications WITH PASSWORD '...';
GRANT ALL ON DATABASE mama_put_notifications TO notifications;
```

It owns:

1. **`sent_notifications`**: every message sent, so we never send the same one twice and support can see what a customer got.
2. **`preferences`**: whether each customer wants texts, emails or both. The API doesn't need to know.

It does **not** own customers' email addresses and phone numbers. Those belong to the API, which is where people edit them. When notifications needs them, it asks (part 3).

## Seeing the two services
<!-- bite: dfe60e82-4728-4970-b0e6-4a1eb43c05a8 -->

Who owns what after the split, and the only two ways data crosses between the services.

![The API owns orders, payments, customers and the menu in the mama_put database; notifications owns sent_notifications and preferences in mama_put_notifications; events like order.paid flow from the API to notifications through a stream, details flow back over gRPC, and neither service reads the other's database](../../../images/ex-service-split.svg)

## Step 4: designing events
<!-- bite: f6a7ab26-5706-4619-89f8-7a5034399e66 -->

An event says what happened, in the past tense, from the point of view of the service that owns the thing:

1. `order.placed`: a customer placed an order.
2. `order.paid`: an order's payment succeeded.
3. `order.ready`: the kitchen marked it ready.
4. `order.collected`: it was picked up.

Every event has the same **envelope**, `contracts/events.ts`:

```ts
import { z } from "zod";

export const Envelope = z.object({
  id: z.uuid(),                 // unique per event; consumers use it to skip duplicates
  type: z.string(),             // "order.paid"
  version: z.number().int(),    // the version of THIS type's data shape
  occurredAt: z.iso.datetime(), // when it happened, not when it was sent
  source: z.string(),           // "api"
  data: z.unknown(),
});
export type Envelope = z.infer<typeof Envelope>;

export const OrderPaidV1 = z.object({
  orderId: z.string(),
  customerId: z.string(),
  dishId: z.string(),
  quantity: z.number().int(),
  totalKobo: z.number().int(),
  paidAt: z.iso.datetime(),
});

export const OrderReadyV1 = z.object({
  orderId: z.string(),
  customerId: z.string(),
  readyAt: z.iso.datetime(),
});

export const EVENTS = {
  "order.paid": { 1: OrderPaidV1 },
  "order.ready": { 1: OrderReadyV1 },
} as const;
```

Both services import this file, so the shape is written once.

## Step 4: versions, and how much an event carries
<!-- bite: 9567413a-6b36-44e0-853e-4ad7d573922b -->

Two questions every event raises: how it changes safely, and how much it should say.

**Versions, because Versioning 1 promised.** Events are an API too: other services depend on their shape. The same rules apply. Adding a field is safe (consumers ignore fields they don't know, because our zod objects aren't `.strict()`). Removing or changing a field is breaking: publish `version: 2` *alongside* `version: 1` for a while, move every consumer to v2, then stop publishing v1.

**How much data should an event carry?** Two styles:

1. **Thin events**: just ids. `{ orderId: "42" }`. Consumers call back to get the rest. Always fresh, but every event causes a call.
2. **Fat events**: everything a consumer might want, including copies of data. No calls needed, but you're spreading copies of data everywhere, and they go stale.

Ours sit in between: the **facts of what happened** (who, what, how much, when), but not copies of data that lives elsewhere and changes on its own, like the customer's email address or the dish's name. Personal contact details especially don't belong in events: events are stored, replayed and read by every consumer, now and in the future.

## The TypeScript in this lesson
<!-- bite: d7e24102-f661-4fd9-8a80-bcd88f65dbbb -->

1. **`import { Envelope } from "../../contracts/events.ts"`**: An import from outside the service's own folder, using a relative path. Both services do this, so there's one copy of the contract. (Production Config and Docker 2 makes sure the Docker builds include `contracts/`.)
2. **`export const Envelope = z.object(...)` and `export type Envelope = z.infer<typeof Envelope>`**: The same name for a value (the schema) and a type (its shape). TypeScript keeps values and types apart, so this is allowed and common with zod.
3. **`z.uuid()`, `z.iso.datetime()`**: zod 4's top-level checks for a UUID and for an ISO 8601 date-time string like `2026-11-21T12:40:03.000Z`.

## Your project so far
<!-- bite: fc9417f6-7ed3-47e5-9928-d8ab8988e0f1 -->

```text
mama-put/
├── package.json · package-lock.json      ← NEW: npm workspaces: api, notifications, contracts
├── node_modules/                         ← NEW: one, shared, at the top
├── proto/                                ← moved up from api/
│   └── mamaput/menu/v1/menu.proto
├── contracts/
│   ├── package.json                      ← NEW: depends on zod
│   └── events.ts                         ← NEW: Envelope, OrderPaidV1, OrderReadyV1, EVENTS
├── api/                                  ← the old mama-put-api, moved down one folder
└── notifications/                        ← NEW: empty for now; its database, mama_put_notifications, exists
```

Only the new and moved parts are shown. Nothing inside `api/` changed yet.

## Common mistakes
<!-- bite: 5edc0259-8f7c-49b5-aa8a-06f5da1fa497 -->

1. **Splitting too early, or the wrong thing.** A service the main flow waits on turns every request into network calls that can fail.
2. **Sharing a database.** A shared table is a hidden contract, and the two services can never deploy apart.
3. **Personal data in events.** Events are stored and read by everyone, forever. Carry ids; fetch details when needed.
4. **Commands dressed as events.** `send-receipt-email` from the API means the API still decides what notifications does. Say what happened (`order.paid`), and let notifications decide.

## Check your understanding
<!-- bite: c0096644-3f5a-4dba-8883-a84d517a6724 -->

Try each one before you open the answer.

1. <!-- q: open id="39c5c09a" -->
   Why is notifications a better first service to split out than payments?

   <details><summary>Answer</summary>

   Nothing in the main flow waits for notifications: a receipt can be late without any request failing. Payments is needed in the middle of an order, so splitting it out would turn every order into a network call that can fail. Notifications also talks to unreliable providers whose problems we want kept away from orders.

   </details>

2. <!-- q: open id="7a08b559" -->
   Why can't the notifications service just read `users.email` from the API's database?

   <details><summary>Answer</summary>

   Because then the table is a hidden contract: rename or change the column, and notifications breaks without warning, and the two services can't be deployed separately any more. Each service's database is private; data crosses only through events and APIs.

   </details>

3. <!-- q: mcq id="9ca9eaa9" -->
   Which of these is an **event**, not a command?

   - [x] `order.paid`
   - [ ] `send-receipt-email`
   - [ ] `charge-card`
   - [ ] `text-customer`

   <details><summary>Answer</summary>

   `order.paid` says something already happened, and it has no target: whoever cares listens. The others ask someone to do something, so they are commands.

   </details>

4. <!-- q: mcq id="2f25df79" -->
   Which of these should **not** go in `order.paid`'s data?

   - [x] The customer's email address
   - [ ] `customerId`
   - [ ] `totalKobo`
   - [ ] `paidAt`

   <details><summary>Answer</summary>

   The email address. Events are stored, replayed and read by every consumer, now and later, so personal contact details stay out. The event carries `customerId`, and notifications asks the API for the email when it needs it.

   </details>

5. <!-- q: gap id="47f18b49" answers="monolith|a monolith" -->
   The usual good advice is "___ first": build one well-structured program, and split a service out only when a real reason appears.

   <details><summary>Answer</summary>

   Monolith.

   </details>

6. <!-- q: open id="8e050882" -->
   The API team wants to rename `totalKobo` to `amountKobo` in `order.paid`. Notifications reads `totalKobo` today. How do they make the change without breaking it?

   <details><summary>Answer</summary>

   Renaming is a breaking change, like removing a field. Publish `version: 2` with `amountKobo` alongside `version: 1` for a while, move every consumer to v2, then stop publishing v1. (Adding a new field would have been safe, because consumers ignore fields they don't know.)

   </details>

## Practice
<!-- bite: f58828f3-a206-494b-92a9-3fe9967b1e9a -->

1. Move `mama-put-api` into `mama-put/api`, move `proto/` up beside it, add the top-level `package.json` with workspaces, and run `npm install` once at the top.
2. Write `contracts/events.ts` (with its own small `package.json`), and import `Envelope` from a file in the API to check the path works.
3. Create the `mama_put_notifications` database and the `notifications` user.

**Done when** `npm run dev -w api` starts the API from its new folder exactly as before, there's one `node_modules` at the top, and connecting as the `notifications` user can't read any table in `mama_put`.

## Before moving on
<!-- bite: 67cee14c-74fc-4f72-871e-60e1b1c12c4a -->

Mama Put now has the shape of two services: one repository, two programs, two private databases, and one shared contract for the events between them.

But nothing publishes those events yet. And the obvious way, save the payment and then send the event, has a gap that a crash can fall through.

**Next:** [[backend/frameworks/express/07-more-than-one-service/062-splitting-out-a-microservice-2|Splitting Out a Microservice 2: The Outbox and the Relay]]. Writing each event in the same transaction as the change, and a relay that gets it to the stream at least once.

## Related
<!-- bite: 1569b4b4-bcce-48b3-9494-74ef41e151af -->

- [[backend/04-structuring-a-backend/index|Structuring a Backend]]: monoliths, modules and where to draw boundaries
- [[backend/frameworks/express/03-designing-the-api-properly/021-versioning-1|Versioning 1]]: the same rules, now for events
- [[backend/frameworks/express/06-other-ways-to-talk/060-mcp-in-production-3|Previous: MCP in Production 3]]

## About this lesson
<!-- bite: 5c0a7e6a-2a88-4122-8d97-aa50c092a24d -->

**Level:** Advanced. Lesson 61, part 1 of 4 on splitting out a microservice, in [[backend/frameworks/express/index|Express]]. Covers the real reasons to split a service and the costs, "monolith first", choosing a good first service, a monorepo with npm workspaces, private databases per service, events versus commands, event envelopes, versions and how much data to carry, and keeping personal data out of events. Split from the single "Splitting Out a Microservice" lesson on 2026-12-10.
