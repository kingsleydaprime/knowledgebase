---
id: 1ff10c5e-94e9-4a7e-ac57-07d213e1ef25
---

# Real-time 1: Polling, Long Polling, Server-Sent Events and WebSockets

**Real-time means the client hears about a change the moment it happens. There are four ways to do it, from polling to WebSockets.**

## Before you start
<!-- bite: f3724e07-c356-466d-bccd-c4b655fc12f1 -->

You should have finished [[backend/02-networking-and-protocols/04-http-internals-2/index|HTTP Internals 2]] (keep-alive and chunked bodies) and [[backend/02-networking-and-protocols/09-rest-graphql-and-grpc-2/index|REST, GraphQL and gRPC 2]]. You need Node.js 23.6 or later.

After this lesson you will be able to:

1. Count what polling costs in requests and in waiting time.
2. Explain long polling, server-sent events and WebSockets, and what each one holds open.
3. Stream events from a plain Node server with server-sent events, with heartbeats and clean-up.
4. Pick one of the four for a given feature.

## What real-time means
<!-- bite: cb3f4cce-0a17-4eef-a0b2-8fbad19d7825 -->

Every response in this section so far has ended once it was sent. Real-time features need the opposite: a kitchen screen that shows a paid order the second Ada pays, a "your rider is 2 minutes away" dot that moves, a chat message that appears without pulling to refresh.

This lesson starts five on real-time. Here we compare the four ways and build the simplest push, server-sent events. [[backend/02-networking-and-protocols/02-tcp-ip-2/index|Lesson 2]] and [[backend/02-networking-and-protocols/03-http-internals-1/index|lesson 3]] build a WebSocket by hand, from the handshake down to the bytes. [[backend/02-networking-and-protocols/04-http-internals-2/index|Lesson 4]] keeps connections alive through bad networks, and [[backend/02-networking-and-protocols/14-real-time-5/index|part 5]] makes it all work across many servers.

## Where we stopped
<!-- bite: 8e8df423-f732-4759-bdb6-69c75005e957 -->

The kitchen tablet calls `GET /orders?status=paid` when the cook taps refresh. Ada pays at 12:40, and her order sits unseen until someone wipes their hands and taps. Maybe 30 seconds, maybe 3 minutes.

## Think of it like this
<!-- bite: 82a84b66-339c-495e-b6b7-f2f358758bab -->

Bayo is waiting for his food. He can walk to the counter every minute and ask "is it ready?" (polling). He can ask once and stand there until it's ready (long polling). He can sit down and Mama shouts his name when it's ready (server-sent events). Or he and Mama can each have a walkie-talkie, so either can talk any time: "it's ready", "please add pepper" (WebSocket).

**Where the picture stops working.** If Bayo steps outside to take a call, he misses the shout, and Mama won't shout twice. Real connections drop all the time, so the client must be able to come back and ask "what did I miss?". That's [[backend/02-networking-and-protocols/13-real-time-4/index|part 4]].

## Terms used in real-time
<!-- bite: c1c98910-b5d8-4079-8ded-0c9897308549 -->

1. **Polling**: This is the client asking again on a timer: "anything new?". Simple, and mostly wasted requests.
2. **Long polling**: This is the client asking, and the server holding the request open until there's news (or a timeout), then the client asks again at once.
3. **SSE (server-sent events)**: This is one long HTTP response that the server keeps writing small text events into. It goes one way only, server to client.
4. **`EventSource`**: This is the browser's built-in SSE client. It connects, reads events and reconnects by itself, sending the last event id it saw.
5. **WebSocket**: This is a two-way connection that starts as an HTTP request and then switches to its own small protocol. Either side can send at any time.
6. **Heartbeat**: This is a tiny message sent every so often just to keep a quiet connection alive, so proxies don't close it for being idle.
7. **Push**: This is the server sending news without being asked.

## What polling really costs
<!-- bite: 9b94b7eb-b45f-463e-8a64-64cc87e2b991 -->

Polling every 2 seconds feels light. Count it for one tablet over a day: 86,400 seconds ÷ 2 = **43,200 requests**, nearly all answering "nothing new".

![Requests per day from one screen polling every 1, 2, 5 or 10 seconds: 86,400, 43,200, 17,280 and 8,640](../../images/bn-poll-cost.svg)

Five branches with two screens each is 432,000 requests a day, before a single customer's phone polls for "where's my order". And polling less often makes the *wait* worse: news arrives at a random moment between two polls, so on average it waits **half the interval**. Every 10 seconds means a 5-second wait on average and 10 at worst.

So polling trades requests for delay, and you can't win both. It's still the right answer for rare checks ("has the export finished?" every 30 seconds).

## The four ways side by side
<!-- bite: 46c944c1-e5a9-4f51-ac95-bef11c977319 -->

![Four ways to get news: polling asks on a timer, long polling holds each request until news, server-sent events and WebSockets keep one connection open and push news the moment it happens](../../images/bn-realtime-timelines.svg)

1. **Polling** asks on every tick; the orange events are only seen at the next tick.
2. **Long polling** holds a request open until the event, answers, and the client asks again at once. News is immediate, but each event costs a full request and response, and it's fiddly to get right.
3. **SSE** holds one response open all day and writes each event into it. One direction only. It's plain HTTP, so it passes through proxies and works with HTTP/2.
4. **WebSocket** holds one connection that both sides can write to. The client can send too: "I've started cooking order 42".

## The four ways in one table
<!-- bite: 1f83d35b-4dad-4ae4-8904-18e107d187e1 -->

Here is the same comparison as a table, to look up later:

| | Direction | Plain HTTP | Reconnects by itself | Good for |
|---|---|---|---|---|
| Polling | client asks | yes | not needed | rare checks |
| Long polling | client asks, server waits | yes | you write it | old systems |
| SSE | server to client | yes | yes (`EventSource`) | feeds, notifications, order status |
| WebSocket | both ways | starts as HTTP, then its own protocol | you write it | chat, live location, games, kitchen screens that answer back |

## Step 1: server-sent events by hand
<!-- bite: 67a73939-ac4e-4f75-ab8f-4726f86c1d5d -->

An SSE response is just text with a special `Content-Type`. Each event is a few `field: value` lines, ended by a blank line. In `wire/`, create `sse.ts`:

```ts
import http from "node:http";

export function startSse(port = 8080, heartbeatMs = 15_000) {
  const screens = new Set<http.ServerResponse>();

  const server = http.createServer((req, res) => {
    if (req.url !== "/events") {
      res.writeHead(404).end();
      return;
    }
    res.writeHead(200, {
      "Content-Type": "text/event-stream", // this response never really ends
      "Cache-Control": "no-cache",
      Connection: "keep-alive",
    });
    res.write(": connected\n\n"); // a line starting with ":" is a comment
    screens.add(res);
    const beat = setInterval(() => res.write(": heartbeat\n\n"), heartbeatMs);
    req.on("close", () => { // the screen went away: stop writing to it
      clearInterval(beat);
      screens.delete(res);
    });
  });

  // Every event: an id, a name, the data, then a blank line to say "event over".
  function publish(id: number, event: string, data: unknown): void {
    for (const res of screens) res.write(`id: ${id}\nevent: ${event}\ndata: ${JSON.stringify(data)}\n\n`);
  }

  server.listen(port);
  return { server, publish, screens };
}
```

## Step 1: the parts that matter
<!-- bite: 894a0bf0-5cd3-48fe-ab3a-7aee88b82afe -->

Four parts of `sse.ts` matter:

1. **`text/event-stream`** tells the browser this is SSE. The response never ends.
2. **The event format**: `id:`, `event:`, `data:`, then a blank line. The id lets a reconnecting client say where it got to.
3. **The heartbeat**: a comment line (starting with `:`) every 15 seconds. Many proxies and load balancers close a connection that's been silent for 60 seconds.
4. **`req.on("close")`**: when the screen goes away, stop its heartbeat and forget it. Forget this, and every disconnected screen stays in the `Set` forever: a slow memory leak.

## Step 2: watch it live
<!-- bite: 43bff255-56c9-4931-9ed8-b4d15ff126d8 -->

Add this to the bottom of `sse.ts`, then run it:

```ts
if (import.meta.main) {
  const { publish } = startSse();
  let order = 40;
  setInterval(() => publish(++order, "order-paid", { order }), 3000);
}
```

In another terminal, `-N` tells curl not to buffer:

```bash
curl -N http://localhost:8080/events
```

A new `order-paid` event appears every 3 seconds, on one connection that never closes. Stop curl with Ctrl+C and check the server didn't crash.

## Step 2: the browser side
<!-- bite: e2d341b2-8dfb-48c3-bb11-fc2e732117b2 -->

In a browser, the client side is three lines (try it in the console of any page on `localhost:8080`):

```js
const events = new EventSource("/events");
events.addEventListener("order-paid", (e) => console.log("paid:", JSON.parse(e.data)));
```

**Done when** `curl -N` shows a new event every 3 seconds, and stopping and restarting curl works without restarting the server.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py real-time-1/typescript` runs the tests (they connect with `fetch`, read the stream, and check the screen is forgotten when it leaves) and checks this page still shows the same code.

## When to choose which
<!-- bite: 8f656073-a242-4d48-a5f1-35bf23cd8181 -->

1. **Order status, notifications, live scores, a news feed**: SSE. One direction is all you need, and it reconnects by itself.
2. **Chat, live rider location sent from the rider's phone, collaborative editing, games, a kitchen screen that marks orders done**: WebSocket. The client talks too, often.
3. **"Has my export finished?"**: polling every 10–30 seconds. Simple, and the delay doesn't matter.
4. **Long polling**: only when you can't use the other two (very old clients or proxies).

## Check your understanding
<!-- bite: 3b6accea-2319-422e-b075-50486a7fadcc -->

Try each one before you open the answer.

1. <!-- q: exact id="5b4588f1" answer="28800" accept="28,800" -->
   A screen polls every 3 seconds, all day. How many requests does it make in one day (86,400 seconds)?

   <details><summary>Answer</summary>

   28,800 = 86,400 ÷ 3.

   </details>

2. <!-- q: exact id="145ab2b7" answer="2" accept="2 s|2 seconds|2s" -->
   A screen polls every 4 seconds, and an order is paid at a random moment. On average, how many seconds pass before the screen sees it?

   <details><summary>Answer</summary>

   2 seconds, half the interval. The worst case is the full 4.

   </details>

3. <!-- q: mcq id="d000e391" -->
   The rider's phone sends its location every 5 seconds, and the customer's screen shows it live. Which fits the rider's side best?

   - [ ] polling
   - [ ] server-sent events
   - [x] a WebSocket
   - [ ] long polling

   <details><summary>Answer</summary>

   A WebSocket: the rider's phone sends to the server often, so it needs a client-to-server direction on an open connection. SSE only goes server to client. (The customer's screen, which only listens, could use SSE.)

   </details>

4. <!-- q: gap id="c679382b" answers="text/event-stream;blank|empty" -->
   An SSE response has `Content-Type: ___`, and each event ends with a ___ line.

   <details><summary>Answer</summary>

   `text/event-stream`, and a blank (empty) line.

   </details>

5. <!-- q: open id="183f2292" -->
   An SSE server works for a day, then the server's memory keeps climbing until it crashes. The code adds each response to a set of screens. What was probably forgotten?

   <details><summary>Answer</summary>

   Removing the screen from the set (and clearing its heartbeat timer) when its connection closes, in `req.on("close")`. Every phone that ever connected stays in memory, and the server keeps trying to write to dead responses.

   </details>

## Before moving on
<!-- bite: f1d1a06d-692b-4a09-b940-002bbeb3071e -->

SSE was easy because it's still HTTP. A WebSocket isn't: it starts as HTTP and then *changes protocol* on the same connection. In [[backend/02-networking-and-protocols/11-real-time-2/index|Real-time 2]] we write that switch by hand, and a real browser WebSocket will connect to it.

## Related
<!-- bite: 10757937-cfce-40fc-9fa3-ae5cc9cf07a2 -->

- [[backend/frameworks/express/05-what-real-products-need/048-real-time-1|Express: Real-time Updates]]: SSE for the Mama Put kitchen screen, with Redis.
- [[architecture/index|Architecture]]: real-time systems at the scale of whole designs.

## About this lesson
<!-- bite: 6bb01d24-28b0-4336-8217-483825d7fa01 -->

- **Level:** intermediate. Part 1 of 5 on real-time, in backend section 02.
- **Checked:** the request counts (86,400, 43,200, 17,280 and 8,640 a day) are asserted by `scripts/diagrams/backend_networking.py`. The lab's test reads `id: 42\nevent: order-paid\ndata: {"order":42}` off a real streamed response and checks the screen is removed on disconnect. The 60-second idle limit is a common load balancer default (for example AWS's Application Load Balancer), not a rule.
