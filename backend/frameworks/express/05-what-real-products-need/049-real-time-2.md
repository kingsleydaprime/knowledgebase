---
id: 6f7f880d-af87-4e80-a584-c3ee7e4de1e5
---

# Real-time Updates 2: Logins, Many Servers and Customers

**Publish/subscribe is a way of sending messages where the sender publishes to a named channel and every subscriber to that channel gets a copy, without the sender knowing who's listening.**

## Before you start
<!-- bite: a3c169e5-b2b3-48da-9489-57fe4f6e0df8 -->

You should have the kitchen stream from [[backend/frameworks/express/05-what-real-products-need/048-real-time-1|Real-time Updates 1]].

After this lesson you will be able to:

1. Log a browser in to a stream when `EventSource` can't send an `Authorization` header.
2. Make it work with several servers, using Redis publish/subscribe.
3. Stream an order's progress to the customer who placed it, and test streams for leaks.

## What pub/sub is
<!-- bite: 1cee0b8f-d974-468a-bd6a-a5f836447766 -->

The kitchen stream works on one server. But the browser can't send our login header, and with two servers the payment can land on one while the screen listens on the other. So how do events reach every screen, safely?

This is part 2 of 2. We add one-use stream tickets, move the events onto Redis pub/sub, add a customer stream, and test it all.

## Where we stopped
<!-- bite: 732d850c-1baa-442a-9437-adb6997f2227 -->

Part 1 streams orders to the kitchen with an in-memory set of listeners. That breaks with a second server, and the browser can't log in to it the way every other route expects.

## Terms used in this lesson
<!-- bite: ad93f75c-a779-4cb6-886c-cebba9dd10b6 -->

1. **Publish/subscribe (pub/sub)**: This is a messaging style where publishers send messages to a named channel, and every subscriber to that channel receives them. Redis has it built in.
2. **Fan-out**: This is one event being sent to many listeners.

## Step 1: logging in a browser stream
<!-- bite: a21d7992-1c69-4d4b-b378-d3497e20b451 -->

Here's a snag. Every route uses `Authorization: Bearer <token>`. The browser's `EventSource` **can't send custom headers**. Its only option is `new EventSource(url)`.

Three ways out:

1. **Put the access token in the URL**: `?token=eyJ...`. Don't. URLs end up in server logs, proxy logs and browser history, and the token is a 15-minute key to the account.
2. **Use a fetch-based SSE client** in the browser, which can send headers. It works, and some teams prefer it. You lose `EventSource`'s built-in reconnection unless the library rebuilds it.
3. **A short-lived, one-use stream ticket.** The screen asks for a ticket with its normal token, then opens the stream with the ticket.

We'll do 3, because it keeps `EventSource` and keeps tokens out of URLs.

```ts
// POST /v2/kitchen/stream-tickets  (normal Bearer auth, staff only)
router.post("/stream-tickets", requirePermission("kitchen:watch"), async (req, res) => {
  const ticket = randomBytes(24).toString("base64url");
  await redis.set(`ticket:${ticket}`, JSON.stringify(req.user), "EX", 30);
  res.status(201).json({ data: { ticket, expiresInSeconds: 30 } });
});
```

```ts
// src/kitchen/require-stream-ticket.ts
export function createRequireStreamTicket(redis: Redis) {
  return async (req: Request, _res: Response, next: NextFunction) => {
    const ticket = typeof req.query.ticket === "string" ? req.query.ticket : "";
    const stored = ticket ? await redis.getdel(`ticket:${ticket}`) : null;
    if (!stored) throw new AppError("unauthenticated", "bad-stream-ticket", "Ask for a new stream ticket.");
    req.user = JSON.parse(stored);
    next();
  };
}
```

The ticket is still in a URL, so it might be logged, but look at what it's worth to anyone who finds it: it worked for 30 seconds, and only once. `GETDEL` reads and deletes in one command, so two requests can't both use it. (Store tickets in the **queue** Redis, the one that doesn't evict.)

And the kitchen permission is a new action in Authorization 1's policy table: `"kitchen:watch": isStaff`. Add it, and TypeScript tells you everywhere it needs handling.

When `EventSource` reconnects after a drop, it reuses the same URL, with the ticket that's already been used, and gets a 401. So the screen's code listens for the error, fetches a new ticket, and opens a new `EventSource`:

```js
// on the kitchen screen (browser JavaScript)
async function connect() {
  const { data } = await api.post("/v2/kitchen/stream-tickets");
  const source = new EventSource(`/v2/kitchen/orders/stream?ticket=${data.ticket}`);
  source.addEventListener("snapshot", (e) => drawAll(JSON.parse(e.data)));
  source.addEventListener("order.paid", (e) => upsertCard(JSON.parse(e.data)));
  source.addEventListener("order.status", (e) => upsertCard(JSON.parse(e.data)));
  source.onerror = () => {
    source.close();
    setTimeout(connect, 3000);
  };
}
connect();
```

## Step 2: more than one server
<!-- bite: 4d0d4225-030f-4b05-8bfa-3af8f502b977 -->

So far, `kitchenEvents.subscribe` could be a simple in-memory list of listeners. Then think about two servers behind a load balancer:

1. The kitchen tablet is connected to **server A**.
2. Paystack's webhook for Ada's payment lands on **server B**.
3. Server B marks the order paid and tells *its* listeners. It has none. The tablet, on A, hears nothing.

Each server only knows its own connections. So the news must go through something they all share, and that's Redis **pub/sub**: B **publishes** "order 42 paid" to a channel; A and B both **subscribe** to that channel; each passes it on to its own screens.

`src/kitchen/kitchen-events.ts`:

```ts
import { Redis } from "ioredis";

export type KitchenEvent = { id: string; type: "order.paid" | "order.status"; data: unknown };
type Listener = (event: KitchenEvent) => void;

const CHANNEL = "kitchen";

export function createKitchenEvents(redisUrl: string, log: (m: string, d: object) => void) {
  const publisher = new Redis(redisUrl);
  const subscriber = new Redis(redisUrl);       // a subscribing connection can't do anything else
  const listeners = new Set<Listener>();

  subscriber.subscribe(CHANNEL).catch((err) => log("kitchen subscribe failed", { error: err.message }));
  subscriber.on("message", (_channel, message) => {
    const event = JSON.parse(message) as KitchenEvent;
    for (const listener of listeners) {
      try {
        listener(event);
      } catch (err) {
        log("kitchen listener failed", { error: (err as Error).message });
      }
    }
  });

  return {
    async publish(type: KitchenEvent["type"], data: unknown) {
      const event: KitchenEvent = { id: `${Date.now()}-${crypto.randomUUID().slice(0, 8)}`, type, data };
      await publisher.publish(CHANNEL, JSON.stringify(event));
    },
    subscribe(listener: Listener) {
      listeners.add(listener);
      return () => listeners.delete(listener);
    },
    async close() {
      await Promise.all([publisher.quit(), subscriber.quit()]);
    },
  };
}

export type KitchenEvents = ReturnType<typeof createKitchenEvents>;
```

The design keeps Redis connections fixed: **one** subscription per server, however many screens are watching. Each screen is just an entry in the `listeners` set. A hundred screens don't mean a hundred Redis connections.

The subscriber needs its own connection because, once a Redis connection subscribes, it can only receive messages. Normal commands on it fail. So: one connection to publish, one to listen.

Which Redis? Pub/sub messages aren't stored, so eviction doesn't matter, but use the queue Redis anyway. The cache Redis is allowed to go down without harm; the kitchen feed shouldn't be.

**Publishing.** In the payments service, where `settle` gets `"paid"`:

```ts
if (result === "paid") {
  await jobs.sendReceipt(payment.id);
  await kitchenEvents.publish("order.paid", presentKitchenOrder(await ordersRepository.findById(payment.orderId)));
}
```

and in the orders service after a status change, `publish("order.status", { id, status })`. `settle` also runs in the worker (Background Jobs and Queues 2's hourly check), and that's fine: the worker publishes to the same Redis channel, and every API server passes it on. Anything that can publish to Redis can reach the kitchen.

If the publish fails, the order is still paid; the kitchen just doesn't hear about it until its next snapshot. That's why the snapshot matters: the live feed is a convenience on top of the truth, never the truth itself. (For extra safety, the screen can reconnect every few minutes on purpose, which gets a fresh snapshot.)

`presentKitchenOrder` sends what the kitchen needs (order id, dish, quantity, when it was paid, the customer's first name for calling out) and nothing else. No phone numbers on a tablet hanging on a wall that anyone in the shop can read.

## Seeing pub/sub
<!-- bite: c77bbe93-584a-409b-9500-43494d02e156 -->

The trace from the first quiz question, as a picture.

![Two servers, one feed: Paystack's webhook reaches server B, whose settle publishes order.paid on the Redis channel kitchen; Redis sends it to each server's single subscription; server A loops over its set of listeners and the kitchen tablet connected to A gets the event](../../../images/ex-pubsub.svg)

## Step 3: limits and the rest of the app
<!-- bite: 30e67eba-f878-4072-bc48-2ae75b54d24a -->

A stream holds a connection open for hours. A few things to check:

1. **Security 2's timeouts.** `server.requestTimeout` limits how long the *request* may take to arrive. A GET has no body, so it arrives at once, and the long *response* is fine. But a proxy in front may have its own response timeout; the heartbeat keeps most of them happy, and CI and Deployment 2 sets the proxy up properly.
2. **Compression.** If you ever add the `compression` middleware, it buffers output to compress it, and events get held back. Skip it for `text/event-stream` (its filter option does this), or let the proxy compress.
3. **Rate limits.** Opening a stream is one request, but the ticket route should be rate-limited like login, so nobody can make thousands of tickets.
4. **Connection count.** Each open stream is a socket. Thousands are fine for Node. Count them (a number that goes up on open and down on close) so Observability 2 can graph it, and so a leak shows up as a line that only goes up.
5. **Shutting down.** When the server stops (Production Config and Docker 1), it should end every stream so screens reconnect to a healthy server, instead of waiting for a timeout.

## Step 4: a stream for customers too
<!-- bite: 1b4dddd8-500c-46f0-8d7d-a962eba49006 -->

Ada would like to see "Your order is being cooked... Ready!" on her phone. Same building blocks:

1. `GET /v2/orders/:id/stream`, with a ticket that also records the order id, checked with Authorization 1's `owns` rule, so Ada can only watch her own order.
2. A snapshot first (the order's current status), then `order.status` events **for that order only**: the listener checks `event.data.id === orderId` before sending.
3. Close the stream from the server when the order is `collected`. There's nothing more to say.

Filtering by order id on each server is fine at Mama Put's size. A very large system would use a channel per order (`order:42`) instead, so servers only receive what their listeners care about.

## Step 5: testing
<!-- bite: fb3a491e-7a25-4fd4-b932-c289d1dd1ab5 -->

1. **The format** is a pure function: test that `send("order.paid", {...}, "1")` writes exactly `id: 1\nevent: order.paid\ndata: {...}\n\n`.
2. **`createKitchenEvents`** gets an in-memory version for tests (a set of listeners, no Redis), with the same `publish` and `subscribe`.
3. **The route**: supertest waits for the response to finish, and this one never does. Use Node's own `http.get` against `app.listen(0)` (port 0 means "any free port"), read the first chunk, and check it holds the snapshot. Then publish an event and check it arrives. Then destroy the request and check the listener count went back to zero, which is the leak test.
4. **Tickets**: a ticket works once; the second use is 401; a ticket older than 30 seconds is 401 (fake the clock, or set the TTL to 1 in the test).

## The TypeScript in this lesson
<!-- bite: d6423616-4a83-4a92-8fc1-91f1fac4eaef -->

1. **`typeof req.query.ticket === "string" ? req.query.ticket : ""`**: Query values can be a string, an array (`?ticket=a&ticket=b`), or missing. Checking `typeof` narrows it to exactly a string.
2. **`redis.getdel(key)`**: Gets and deletes in one command, so only one request can ever get the value.
3. **`for (const listener of listeners)`**: `for...of` works on sets as well as arrays.
4. **`crypto.randomUUID()` without an import**: In Node, `crypto` is also available globally, like in browsers. Importing it from `node:crypto` is the same thing, and clearer.

## Your project so far
<!-- bite: 2a2a262e-a565-4c62-8270-b3ec2c56c00b -->

```text
mama-put-api/
├── migrations/   001 … 019
└── src/
    ├── server.ts                 ← builds kitchenEvents (queue Redis), passes it to payments and orders
    ├── worker.ts                 ← builds kitchenEvents too, so the hourly check can publish
    ├── kitchen/
    │   ├── sse.ts                ← NEW: openStream: headers, retry, heartbeat, send, close
    │   ├── kitchen-events.ts     ← NEW: Redis pub/sub, one subscription per server, a set of listeners
    │   ├── kitchen-events.memory.ts ← NEW: the in-memory version for tests
    │   ├── require-stream-ticket.ts ← NEW: one-use, 30-second tickets with GETDEL
    │   ├── kitchen.routes.ts     ← NEW: POST /stream-tickets, GET /orders/stream (snapshot, then changes)
    │   ├── kitchen.presenter.ts  ← NEW: presentKitchenOrder: only what a wall screen should show
    │   └── kitchen.routes.test.ts ← NEW: snapshot arrives, events arrive, no leak after disconnect
    ├── auth/policy.ts            ← NEW action: kitchen:watch
    ├── orders/                   ← openForKitchen(); publishes order.status; GET /:id/stream for customers
    ├── payments/                 ← settle publishes order.paid
    └── jobs/ · shared/ · menu/ · webhooks/ · admin/ · docs/ · db/ · types/ · test-support/
```

## Common mistakes
<!-- bite: 8fdbff8f-1eb6-4955-91be-37b312bc176d -->

1. **Access tokens in the URL.** They end up in logs. Use a short, one-use ticket.
2. **In-memory events with more than one server.** The event happens on one server and the screen is on another. Go through Redis.
3. **One Redis subscription per screen.** Subscribe once per server and fan out in memory.
4. **Sending more than the screen needs.** A wall tablet is a public place.

## Check your understanding
<!-- bite: 757689d9-5dfd-4cb4-b627-54682d55e3c2 -->

Try each one before you open the answer.

1. <!-- q: open id="5cf66368" -->
   The tablet is on server A; the payment webhook arrives at server B. Trace how the order reaches the tablet.

   <details><summary>Answer</summary>

   B's `settle` returns `"paid"` and publishes `order.paid` to the `kitchen` channel in Redis. Redis sends it to every subscriber, including A's one subscription. A loops over its listeners, and the tablet's listener writes the event into its open response.

   </details>

2. <!-- q: mcq id="e3daecc3" -->
   Why can't the stream route use `requireUser`, like every other route?

   - [x] EventSource can't send an Authorization header
   - [ ] Streams don't need a login
   - [ ] requireUser is too slow for streams
   - [ ] The kitchen has no user account

   <details><summary>Answer</summary>

   `requireUser` reads the `Authorization` header, and `EventSource` can't send one. The screen trades its normal token for a one-use, 30-second ticket.

   </details>

3. <!-- q: mcq id="32921a10" -->
   Why put a short ticket in the stream URL instead of the access token itself?

   - [x] URLs end up in logs; a one-use 30-second ticket is useless by then
   - [ ] Tokens are too long for URLs
   - [ ] Tickets are faster to check
   - [ ] The token would expire mid-stream

   <details><summary>Answer</summary>

   URLs end up in logs, browser history and proxies. A ticket that works once, for 30 seconds, is useless by the time anyone reads it there.

   </details>

4. <!-- q: exact id="9e8736ad" answer="1" accept="one" -->
   A server has 40 kitchen and customer screens connected. With "subscribe once per server and fan out in memory", how many Redis subscriptions does that server hold for the kitchen channel?

   <details><summary>Answer</summary>

   1. Each screen is just a listener in the server's set.

   </details>

5. <!-- q: open id="b7fb6ca6" -->
   Why does the ticket route use `GETDEL` to read a ticket?

   <details><summary>Answer</summary>

   It gets and deletes the ticket in one command, so only one request can ever use it. A separate get then delete would let two requests in between.

   </details>

## Practice
<!-- bite: 9e1e504a-6d67-45fd-9d4b-10d97a79477e -->

1. Write the customer stream, `GET /v2/orders/:id/stream`, with tickets that record the order id, the `owns` check, filtering, and closing when the order is collected.
2. Count open streams, and show the number in `GET /v2/admin/queues`.
3. On shutdown (`SIGTERM`), end every open stream before the server stops, so screens reconnect elsewhere.
4. Write the tests from step 5, including the leak test.
5. Close the gap [[backend/frameworks/express/05-what-real-products-need/047-short-links-2|Short Links 2]] left open: when staff disable a link, publish its code on a `links` channel, and have every server delete it from its local cache at once instead of within 30 seconds.

**Done when** a test payment makes a card appear on the kitchen screen within a second without anyone refreshing, it still works with two servers on different ports (screen on one, webhook sent to the other), turning the Wi-Fi off and on shows every order paid in between, a used ticket gets 401, and the open-streams count goes back to zero after closing every tab.

## Before moving on
<!-- bite: 4b068fce-b53b-46d4-9330-535c46513051 -->

The kitchen now hears about every paid order the moment it happens, across any number of servers, and never misses one, because each connection starts from the truth.

Mama now has riders of her own, and customers want to talk to them: "the gate is on the left", "I'm outside". A stream only talks one way. A conversation needs both directions on one connection.

**Next:** [[backend/frameworks/express/05-what-real-products-need/050-websockets-1|WebSockets 1: A Chat Between Ada and Her Rider]]. Logging in before the upgrade, a checked message protocol, and messages stored once, in order.

## Related
<!-- bite: b89170ce-9eae-4fd0-a916-32988011fe0e -->

- [[backend/frameworks/express/05-what-real-products-need/048-real-time-1|Previous: Real-time Updates 1]]
- [[backend/frameworks/express/05-what-real-products-need/044-caching-1|Caching with Redis 1]] — the other Redis, and why the feed doesn't use it
- [[backend/frameworks/express/04-who-can-do-what/028-authorization-1|Authorization]] — `kitchen:watch` joins the policy table
- [[backend/frameworks/express/07-more-than-one-service/062-splitting-out-a-microservice-2|Splitting Out a Microservice]] — Redis Streams, which keep events instead of forgetting them

## About this lesson
<!-- bite: bf49fb07-6d75-404c-939c-dc0217e4a4d6 -->

**Level:** Advanced. Lesson 49, part 2 of 2 on real-time updates, in [[backend/frameworks/express/index|Express]]. Covers one-use stream tickets with `GETDEL`, Redis pub/sub with one subscription per server and fan-out in memory, limits on long-lived connections, a customer stream, and testing streams for leaks. Split from the single "Real-time Updates" lesson on 2026-12-09.
