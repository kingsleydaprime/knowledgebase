---
id: 2458e16d-ccf2-4809-8319-07fc0e1f89fc
---

# Real-time Updates 1: A Stream for the Kitchen

**Real-time updates mean the server tells the client the moment something changes, instead of the client asking again and again.**

## Before you start
<!-- bite: dad67e03-adf5-4065-a399-fbaf7a4bbfb8 -->

You should have caching and both Redis servers from [[backend/frameworks/express/05-what-real-products-need/045-caching-2|Caching with Redis 2]], and the "only paid orders get cooked" rule from [[backend/frameworks/express/05-what-real-products-need/037-payments-and-webhooks-2|Payments and Webhooks 2]].

After this lesson you will be able to:

1. Compare polling, long polling, server-sent events and WebSockets, and pick one.
2. Stream events from Express with server-sent events, with heartbeats and clean-up.
3. Never lose an order when the screen's connection drops, with "snapshot, then changes".

## What real-time updates are
<!-- bite: 456063cc-0d0f-4cbb-afea-8a5044607a97 -->

The kitchen tablet shows new orders only when a cook taps refresh, so a paid order can sit unseen for minutes. So how does a server *tell* a screen the moment something changes, instead of waiting to be asked? **The connection stays open, and the server writes to it whenever there's news.** Every response so far ended when it was sent. This lesson's response doesn't end: the kitchen screen opens one connection in the morning, and new orders arrive on it all day.

This is part 1 of 2. Here we choose server-sent events and build the kitchen stream on one server. Part 2 logs a browser in to the stream, makes it work across many servers, and adds a stream for customers.

## Where we stopped
<!-- bite: 1629a0ee-0e51-4e0e-8e69-0fd039ee3b66 -->

The kitchen has a tablet on the wall showing open orders. It calls `GET /v2/orders?status=pending&paid=true` when the cook taps refresh.

At 12:40, Ada pays. Her order is in the database, paid, ready to cook. And it sits there until someone wipes their hands and taps refresh. Maybe 30 seconds, maybe 3 minutes. Ada watches the clock.

The obvious fix, "refresh every 2 seconds by itself", is called polling. It works, but count it: one tablet, 30 requests a minute, 43,000 a day, nearly all answering "nothing new". Five branches, a customer-facing "where's my order" screen on every phone... it adds up to most of your traffic, all saying nothing.

## Think of it like this
<!-- bite: d4226027-c5b7-4752-8439-7546a8566d37 -->

Bayo is waiting for his food. He can walk up to the counter every minute and ask "is it ready?". Mama says "no" fifty times and gets annoyed.

Or Mama can say "sit down, I'll shout your name". Bayo sits. The moment it's ready, Mama shouts "Bayo!".

Asking every minute is polling. "I'll shout your name" is a server-sent event: Bayo keeps listening, and Mama speaks only when there's something to say.

**Where the picture stops working.** If Bayo steps outside to take a call, he misses the shout, and Mama doesn't shout twice. Our screens will step outside too (Wi-Fi drops), so when they come back, they must be able to ask "what did I miss?".

## Terms used in real-time updates
<!-- bite: 2bbf602a-e45c-4f8e-aba7-eed9ac320dd2 -->

1. **Polling**: This is the client asking again on a timer, "anything new?". Simple, wasteful.
2. **Long polling**: This is the client asking, and the server *holding* the request open until there's news (or a timeout), then the client asks again straight away.
3. **Server-sent events (SSE)**: This is one long HTTP response that the server keeps writing small text events into. One direction: server to client.
4. **WebSocket**: This is a two-way connection that starts as HTTP and then switches to its own protocol. Both sides can send at any time.
5. **`EventSource`**: This is the browser's built-in SSE client. It connects, reads events, and reconnects by itself if the connection drops.
6. **Heartbeat**: This is a tiny message sent every so often just to keep the connection alive, so proxies don't close it for being quiet.

## Step 1: choosing
<!-- bite: 12ac10b4-01c3-4ec9-8782-71c4ae4a0441 -->

| | Direction | Works through ordinary HTTP | Reconnects by itself | Good for |
|---|---|---|---|---|
| Polling | client asks | yes | n/a | rare checks ("every 5 minutes") |
| Long polling | client asks, server waits | yes | you write it | old systems |
| **SSE** | server → client | **yes** | **yes** (`EventSource`) | feeds, dashboards, notifications, "your order is ready" |
| WebSocket | both ways | needs an upgrade | you write it | chat, games, collaborative editing |

The kitchen screen only *listens*. When a cook taps "ready", that's a normal `PATCH` request, which we already have. So the stream is one-way: server to screen. That's exactly what SSE is for.

SSE is also just HTTP. Our middleware, auth, logging, proxies and HTTPS all work on it unchanged. A WebSocket switches away from HTTP after the first request, so middleware stops applying, and proxies need extra setup. Choose WebSockets when you really need both directions at high speed (Ada chatting with her rider, say). The `ws` package is the usual choice in Node then, and [[backend/frameworks/express/05-what-real-products-need/050-websockets-1|WebSockets 1]] builds exactly that chat.

## Step 2: what an SSE response looks like
<!-- bite: 529c14a1-d91d-4ac7-888f-5bb39f055d87 -->

An SSE response is plain text, with a special content type, and it doesn't end:

```text
HTTP/1.1 200 OK
Content-Type: text/event-stream
Cache-Control: no-cache

id: 1700000000123-0
event: order.paid
data: {"id":"42","dishId":"1","quantity":2,"paidAt":"2026-11-21T12:40:03.000Z"}

: ping

id: 1700000004311-0
event: order.status
data: {"id":"42","status":"ready"}

```

Each event is a few lines, ended by a **blank line**:

1. **`event:`** names the kind of event. The browser can listen for each name separately.
2. **`data:`** is the content. We send JSON on one line.
3. **`id:`** is the event's id. If the connection drops, `EventSource` reconnects and sends the last id it saw in a `Last-Event-ID` header.
4. A line starting with **`:`** is a comment. The browser ignores it, which makes it the perfect heartbeat.

## Step 3: the stream in Express
<!-- bite: ab708eca-28f8-434b-a05e-dafcbc3b56c4 -->

`src/kitchen/sse.ts`, a tiny helper that knows the format:

```ts
import type { Response } from "express";

export function openStream(res: Response) {
  res.writeHead(200, {
    "Content-Type": "text/event-stream",
    "Cache-Control": "no-cache, no-transform",
    Connection: "keep-alive",
    "X-Accel-Buffering": "no",        // tells nginx-style proxies not to hold events back
  });
  res.flushHeaders();
  res.write("retry: 3000\n\n");        // if we disconnect, reconnect after 3 s

  const heartbeat = setInterval(() => res.write(": ping\n\n"), 25_000);

  return {
    send(event: string, data: unknown, id?: string) {
      if (id) res.write(`id: ${id}\n`);
      res.write(`event: ${event}\ndata: ${JSON.stringify(data)}\n\n`);
    },
    close() {
      clearInterval(heartbeat);
    },
  };
}
```

`res.writeHead` sends the status and headers right away; `res.write` sends a piece of the body and keeps the response open. We never call `res.end()` or `res.json()`; the response ends only when someone disconnects.

The heartbeat every 25 seconds matters more than it looks. Proxies and load balancers close connections that have been quiet for a while (often 60 seconds). A quiet kitchen at 3 p.m. would be disconnected again and again. A comment line every 25 seconds keeps it awake.

`JSON.stringify` never produces a raw newline inside its output (newlines in strings become `\n`), so the `data:` is always one line, which keeps the format safe. If you ever send plain text, each line needs its own `data:` prefix.

The route, `src/kitchen/kitchen.routes.ts`:

```ts
router.get("/orders/stream", requireStreamTicket, async (req, res) => {
  const stream = openStream(res);

  // 1. Everything open right now.
  const open = await ordersService.openForKitchen(req.user!);
  stream.send("snapshot", open.map(presentKitchenOrder));

  // 2. Then every change, as it happens.
  const unsubscribe = kitchenEvents.subscribe((event) => {
    stream.send(event.type, event.data, event.id);
  });

  req.on("close", () => {
    unsubscribe();
    stream.close();
  });
});
```

`req.on("close")` fires when the tablet goes away: the browser tab closes, the Wi-Fi drops, the cook pulls the plug. Forget it, and every disconnected screen leaves a subscriber and a timer behind, still trying to write into a dead connection. A few days of that, and the server runs out of memory. **Every open must have a close.**

And the order of 1 and 2 is the next step's whole point.

## Seeing the kitchen stream
<!-- bite: 5bbf83ca-c6f2-4a99-b70c-cc9de73acf63 -->

One connection's day, including the moment the Wi-Fi drops.

![The kitchen stream: the tablet opens GET /v2/orders/stream with retry 3000; it first gets a snapshot of every open paid order from Postgres, then each order.paid and order.status event as it happens, with a ping heartbeat every 25 seconds; if the Wi-Fi drops it reconnects after 3 seconds and starts again from a snapshot](../../../images/ex-sse.svg)

## Step 4: never miss an order
<!-- bite: a962513f-92cf-4f6f-bd42-552ea1e90883 -->

The tablet's Wi-Fi drops for 20 seconds. In that time, two orders are paid. `EventSource` reconnects. Did the kitchen miss them?

Redis pub/sub (step 6) doesn't store messages: if you weren't listening when it was sent, it's gone. So the stream starts with a **snapshot**: the full list of open, paid orders, straight from Postgres. Then it sends changes.

On every connection, including every reconnection, the screen gets the whole truth first. It throws away what it had and draws the snapshot. The two missed orders are in it. Nothing is lost, and we didn't need to store every event in a replay log.

One small gap: an order paid in the instant *between* reading the snapshot and subscribing would be in neither. Swap the order to close it: subscribe first (holding events in a short list), then read the snapshot, then send the snapshot and the held events. The screen may get an event for an order already in the snapshot, so it must handle "update order 42" by replacing, not adding a second card. Handling duplicates gracefully is cheaper than preventing them perfectly. (The practice task does this.)

What about `Last-Event-ID`? A system that keeps every event (Redis Streams can, and we'll meet them in [[backend/frameworks/express/07-more-than-one-service/062-splitting-out-a-microservice-2|Splitting Out a Microservice 2]]) can use it to send just what was missed. For a kitchen with maybe 30 open orders, a fresh snapshot is simpler and always right.

## The TypeScript in this lesson
<!-- bite: 3c1d7c07-9642-42de-9ea7-441b5771778c -->

1. **`res.writeHead(200, {...})` and `res.write(...)`**: These come from Node's own response object, under Express. `writeHead` sends the status and headers; `write` sends a piece of the body without ending it.
2. **`setInterval(...)` and `clearInterval(heartbeat)`**: `setInterval` returns a handle; passing it to `clearInterval` stops the timer.
3. **`req.on("close", () => {...})`**: Requests are event emitters. `"close"` fires when the connection is gone, for whatever reason.
4. **`type KitchenEvent = { ...; type: "order.paid" | "order.status"; ... }`** and **`KitchenEvent["type"]`**: An indexed access type: "the type of the `type` field of `KitchenEvent`". The `publish` parameter can never drift from the event definition.
5. **`new Set<Listener>()`**: A collection with no duplicates and fast add and delete. Good for "everyone currently listening".
6. **`return () => listeners.delete(listener)`**: `subscribe` returns its own undo function, the same pattern as Payments and Webhooks 3's `start`.

## Your project so far
<!-- bite: d77a120c-a29b-4081-aa07-cf8bcd6a7bcd -->

```text
mama-put-api/
└── src/
    ├── kitchen/
    │   ├── sse.ts                ← NEW: openStream: headers, retry, heartbeat, send, close
    │   ├── kitchen-events.memory.ts ← NEW: an in-memory set of listeners (Redis in part 2)
    │   ├── kitchen.routes.ts     ← NEW: GET /orders/stream (snapshot, then changes)
    │   └── kitchen.presenter.ts  ← NEW: presentKitchenOrder: only what a wall screen should show
    ├── auth/policy.ts            ← NEW action: kitchen:watch
    ├── orders/                   ← openForKitchen(); publishes order.status
    └── payments/                 ← settle publishes order.paid
```

Only the new and changed files are shown. The stream works on one server for now.

## Common mistakes
<!-- bite: 5edf7d00-5345-4272-b805-5eb3dea407f1 -->

1. **Polling when you mean "tell me".** Thousands of requests saying "nothing new".
2. **No heartbeat.** Proxies close quiet connections, and the screen silently stops getting orders.
3. **No clean-up on `close`.** Every disconnect leaks a listener and a timer.
4. **Trusting the live feed alone.** Pub/sub forgets. Send a snapshot on every connection.
5. **Choosing WebSockets for one-way updates.** SSE is simpler and stays inside normal HTTP.

## Check your understanding
<!-- bite: 62403484-5ce4-4bf6-8618-4adde549e56b -->

Try each one before you open the answer.

1. <!-- q: open id="4faf8702" -->
   Why SSE instead of WebSockets for the kitchen screen?

   <details><summary>Answer</summary>

   The screen only listens; actions are ordinary `PATCH` requests. SSE is plain HTTP, so auth, logging and proxies work as they are, and `EventSource` reconnects by itself. WebSockets add a second protocol for a two-way channel we don't need.

   </details>

2. <!-- q: exact id="f8ae03bc" answer="43200" accept="43,200" -->
   A tablet polls `GET /v2/orders` every 2 seconds, all day. How many requests is that in 24 hours?

   <details><summary>Answer</summary>

   30 a minute × 60 × 24 = 43,200, nearly all answering "nothing new".

   </details>

3. <!-- q: open id="7919772d" -->
   The Wi-Fi drops for a minute and three orders are paid. How does the kitchen find out about them?

   <details><summary>Answer</summary>

   When it reconnects, the stream starts with a snapshot of every open, paid order from Postgres, and the three are in it. Nothing depends on having heard the live events.

   </details>

4. <!-- q: mcq id="d60b6e00" -->
   Why does the stream write `: ping` every 25 seconds?

   - [x] So proxies don't close the quiet connection
   - [ ] To tell the screen the time
   - [ ] To ask the browser if it's still there
   - [ ] To refresh the snapshot

   <details><summary>Answer</summary>

   A line starting with `:` is a comment the browser ignores. It keeps the connection busy, so proxies and load balancers don't close it as idle.

   </details>

5. <!-- q: open id="294112f2" -->
   What would happen, over a week, if the stream route forgot `req.on("close")`?

   <details><summary>Answer</summary>

   Every disconnected screen would leave its listener in the set and its heartbeat timer running. Memory would climb all week, the server would keep writing to dead connections, and eventually it would slow down or crash.

   </details>

## Practice
<!-- bite: 2d65f1bc-f135-4f9d-974a-3b112840901b -->

1. Close the snapshot gap: subscribe first and hold events in an array, read the snapshot, send it, then send the held events and switch to sending live.
2. Open the stream with `curl -N` and pay for an order in another terminal.

**Done when** the paid order appears in the `curl` output within a second, `: ping` lines arrive every 25 seconds, and stopping `curl` removes the listener (log the listener count on close).

## Before moving on
<!-- bite: ec55c6e7-da2b-4251-a02c-b0551732081b -->

The kitchen hears about every paid order the moment it happens, the connection stays alive, and a reconnect never loses an order.

But three things are missing: a browser's `EventSource` can't send our `Authorization` header, the events only reach screens on the same server, and customers have no stream of their own.

**Next:** [[backend/frameworks/express/05-what-real-products-need/049-real-time-2|Real-time Updates 2: Logins, Many Servers and Customers]]. One-use stream tickets, Redis pub/sub across servers, and an "is my food ready?" stream for Ada.

## Related
<!-- bite: 2a7f7e0b-296d-45a0-b948-af4299ff863d -->

- [[backend/02-networking-and-protocols/index|Networking and Protocols]]: long-lived connections, SSE and WebSockets in any framework
- [[backend/frameworks/express/05-what-real-products-need/047-short-links-2|Previous: Short Links 2]]

## About this lesson
<!-- bite: bd374208-4432-43a2-bc5e-8ffa17d3a5ce -->

**Level:** Advanced. Lesson 48, part 1 of 2 on real-time updates, in [[backend/frameworks/express/index|Express]]. Covers polling, long polling, SSE and WebSockets compared, the SSE format, a stream in Express with `retry`, heartbeats and clean-up on close, and "snapshot, then changes". Split from the single "Real-time Updates" lesson on 2026-12-09.

