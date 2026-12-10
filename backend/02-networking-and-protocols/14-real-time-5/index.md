---
id: d894a8f7-25cf-46f6-9702-60763226eb69
---

# Real-time 5: Scaling WebSockets Across Servers

**A WebSocket stays on the server it reached, so with several servers each event must be shared between them, usually through Redis pub/sub.**

## Before you start
<!-- bite: 01e025cf-48e5-4c0b-9fba-fbe273f2748a -->

You should have finished [[backend/02-networking-and-protocols/13-real-time-4/index|Real-time 4]]. It helps to know what a load balancer does (from [[backend/02-networking-and-protocols/06-tls-2/index|TLS 2]]).

After this lesson you will be able to:

1. Explain why broadcasting breaks the moment there are two servers.
2. Share events between servers with publish/subscribe, and say what Redis and Postgres offer for it.
3. Work out how many connections one server can hold, from memory and file descriptor limits.
4. Protect the server from a slow client with a send buffer limit.
5. Plan how to load test a WebSocket server.

## What scaling WebSockets means
<!-- bite: d3d0ca70-ab37-4b51-b65a-d30fd0d71a99 -->

An HTTP request can go to any server: each one is answered and forgotten. A WebSocket stays on the server it first reached, for hours. That's what makes real-time hard to scale. The connection has an address, and news has to be delivered to that address.

This is the last real-time lesson. It joins the section together: TCP connections that cost memory (TCP/IP 2), load balancers (TLS 2), the frames and heartbeats from the last three lessons, and the way they all behave when there are ten thousand of them.

## Where we stopped
<!-- bite: 7c3fc005-5cf7-42d7-b23a-f0b46860ab42 -->

The echo server has auth, heartbeats, backoff and catch-up, on one process. Mama Put grows, so you run two servers behind a load balancer. The next day the cooks complain: about half of the paid orders never appear on the kitchen screen.

## Think of it like this
<!-- bite: f9494835-d3f6-421e-915a-a3c8aa19ec08 -->

The school has two halls. The kitchen screen is in Hall B. Ada pays at the desk in Hall A. The monitor in Hall A shouts "order 42 paid!", but only Hall A can hear it. The fix: every monitor shouts into one shared intercom, and every hall's speaker repeats what comes out of it to everyone in that hall.

The intercom is pub/sub. Each server publishes news to it, and each server listens to it and passes the news on to its own screens.

**Where the picture stops working.** A real intercom doesn't remember. If Hall B's speaker was unplugged for a second, it missed that message for good. Redis pub/sub is the same, which is why the catch-up numbers from Real-time 4 still matter, and why some systems use a log (Redis Streams, Kafka) instead.

## Terms used in scaling real-time
<!-- bite: 3eba910b-16af-4fbc-b120-bf4bae477112 -->

1. **Pub/sub (publish/subscribe)**: This is a messaging style where senders publish messages to a named channel, and everyone subscribed to that channel receives them.
2. **Redis**: This is an in-memory data store with pub/sub built in: `PUBLISH orders "..."` and `SUBSCRIBE orders`.
3. **`LISTEN` / `NOTIFY`**: These are PostgreSQL's own pub/sub commands, handy if you already have Postgres and not Redis.
4. **Fan-out**: This is one event being delivered to many listeners.
5. **Sticky session**: This is a load balancer sending all of one client's requests to the same server. WebSockets are naturally sticky (one connection); long polling and SSE fallbacks may need it to be set up.
6. **Backpressure**: This is what happens when a client reads more slowly than you send: unsent data piles up in the server's memory. `bufferedAmount` in the browser, `socket.writableLength` in Node.
7. **File descriptor limit**: This is the maximum number of open files and connections a process may have (`ulimit -n`).

## The broken broadcast
<!-- bite: aa8d534f-bdcc-4eb9-9cc6-a25d46e65205 -->

With one server, "broadcast to all screens" is a loop over a `Set`. With two, each server's `Set` only holds *its own* connections. Ada's payment request lands on server A, and server A loops over its screens. The kitchen screen is on server B, so it hears nothing.

The fix: servers don't broadcast directly. They publish to a shared channel, and every server subscribes to it and broadcasts to its own screens:

![Two servers share news through Redis pub/sub: Ada's payment lands on server A, which publishes to the orders channel, and server B receives it and sends it to the kitchen screen connected to it](../../images/bn-ws-scale.svg)

## Step 1: two servers and a bus
<!-- bite: 3acbb90d-509c-4e27-9e74-86b6f33e1d78 -->

In `wire/`, create `live-server.ts`. `Bus` stands in for Redis, so you can see the logic without running Redis:

```ts
// Stands in for Redis PUBLISH / SUBSCRIBE: every subscriber on a channel gets every message.
export class Bus {
  private channels = new Map<string, Set<(message: string) => void>>();

  subscribe(channel: string, handler: (message: string) => void): void {
    if (!this.channels.has(channel)) this.channels.set(channel, new Set());
    this.channels.get(channel)!.add(handler);
  }

  publish(channel: string, message: string): number {
    const handlers = this.channels.get(channel) ?? new Set();
    for (const h of handlers) h(message);
    return handlers.size; // Redis also answers with the number of subscribers
  }
}

// A screen connected to one server. `buffered` is bytes queued but not yet sent,
// what a real WebSocket calls bufferedAmount.
export type Screen = { name: string; received: string[]; buffered: number; open: boolean };

export class LiveServer {
  private screens = new Set<Screen>();
  private bus: Bus | null;
  private maxBuffered: number;
  name: string;

  constructor(name: string, bus: Bus | null, maxBuffered = 1_000_000) {
    this.name = name;
    this.bus = bus;
    this.maxBuffered = maxBuffered;
    bus?.subscribe("orders", (m) => this.sendToMyScreens(m));
  }

  connect(screen: Screen): void { this.screens.add(screen); }

  orderPaid(order: number): void {
    const message = JSON.stringify({ order, status: "paid" });
    if (this.bus) this.bus.publish("orders", message); // reaches every server
    else this.sendToMyScreens(message); // only screens on THIS server
  }

  private sendToMyScreens(message: string): void {
    for (const s of this.screens) {
      if (s.buffered > this.maxBuffered) { // too slow to keep up: cut it loose
        s.open = false;
        this.screens.delete(s);
        continue;
      }
      s.received.push(message);
    }
  }

  get connections(): number { return this.screens.size; }
}
```

## Step 1: three things to see
<!-- bite: e4832d84-fdc1-4a4b-9659-a82c286a6cb5 -->

Look at three things in `live-server.ts`:

1. `orderPaid` with a bus publishes to `"orders"`; without one, it only reaches local screens. That's the bug and the fix side by side.
2. Every `LiveServer` subscribes in its constructor, so each one passes the news on to its own screens.
3. `sendToMyScreens` checks `buffered` before sending. A tablet on terrible Wi-Fi can't take messages as fast as you send them, so they pile up in your memory. Past the limit, it's cut loose (it will reconnect and catch up, thanks to Real-time 4).

## Step 1: see the bug and the fix
<!-- bite: 06744c23-b8b1-4afa-9e1d-f17e7ab1b983 -->

Write a script that makes two servers *without* a bus, connects a screen to B, pays an order on A, and prints what the screen received. Then do it with a shared `Bus`.

**Done when** your script shows the screen on server B receiving nothing without the bus, and the paid order with it.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py real-time-5/typescript` checks the broken and fixed broadcasts and the slow-screen cut-off, and checks this page still shows the same code.

## Step 2: the real thing with Redis
<!-- bite: 59402ff6-31f8-4f07-a7d3-2fe0fc9e485c -->

With Redis running (`docker run -p 6379:6379 redis:7`), the `Bus` becomes two Redis connections, because a connection that has called `SUBSCRIBE` can't send other commands:

```ts
import { createClient } from "redis";

const pub = createClient();
const sub = pub.duplicate();
await Promise.all([pub.connect(), sub.connect()]);

await sub.subscribe("orders", (message) => sendToMyScreens(message));
await pub.publish("orders", JSON.stringify({ order: 42, status: "paid" }));
```

## What Redis pub/sub doesn't do
<!-- bite: 23ff348f-92d0-4f4e-91b2-4b438cc8a6aa -->

Remember two things Redis pub/sub does *not* do: it doesn't store messages (a server that's restarting misses them), and it doesn't guarantee delivery. That's fine for "refresh the screen" news, as long as Real-time 4's catch-up can recover from the database. For events that must never be lost, use a log you can replay: Redis Streams or Kafka, in Messaging and Async Processing.

If you have Postgres and not Redis, `LISTEN orders` and `NOTIFY orders, '...'` do the same job for modest traffic, and a `NOTIFY` sent inside a transaction only goes out if the transaction commits, which is handy for "order paid" events.

## How many connections can one server hold?
<!-- bite: 6bbaa190-e64d-46a7-b2d3-101e35d6e937 -->

An idle WebSocket uses little CPU but real memory: kernel buffers, your framework's objects, your own state per screen. Measure it for your own server (lesson 15 covers how). Say it's 50 KB per connection. Then 50,000 connections need:

$$50{,}000 \times 50\ \text{KB} = 2{,}500{,}000\ \text{KB} = 2.5\ \text{GB}$$

That's 2.5 GB of RAM before you've done anything useful. Check the other limits too:

1. **File descriptors.** Each connection is one. The default `ulimit -n` is often 1024, so the 1025th connection fails with `EMFILE` unless you raise it.
2. **The load balancer's limits** and its idle timeout (Real-time 1's heartbeats keep connections inside it).
3. **The event loop.** Broadcasting one message to 50,000 sockets is 50,000 writes. If a popular event fires often, that's where CPU goes.

## Load testing it
<!-- bite: d02abc4c-b46b-48b7-b0f5-030df4199568 -->

A WebSocket server needs a different load test from an API:

1. **Connection count**: open 10,000 connections slowly and hold them. Watch memory per connection.
2. **Connection rate**: what happens when 5,000 connect in one second (the herd from Real-time 4)?
3. **Fan-out**: with 10,000 connected, publish one event a second and measure how long until the last screen gets it.
4. **Slow clients**: make some test clients read slowly and check memory stays flat.

Tools such as k6 (which has WebSocket support) and Artillery do all four. Writing these tests is part of [[backend/15-testing-and-hardening/03-load-and-performance-testing/index|Load and Performance Testing]].

## Check your understanding
<!-- bite: 6e3767f1-4836-4165-b31b-2f55c819a94b -->

Try each one before you open the answer.

1. <!-- q: exact id="dc234203" answer="1.28" accept="1.28 GB|1.28GB" -->
   Each WebSocket connection uses 64 KB on your server. How many gigabytes do 20,000 connections need? (Use 1 GB = 1,000,000 KB.)

   <details><summary>Answer</summary>

   1.28 GB: 20,000 × 64 KB = 1,280,000 KB.

   </details>

2. <!-- q: mcq id="91c2ff9c" -->
   You run three servers, and each subscribes to the Redis channel `orders` once. A server runs `PUBLISH orders "..."`. How many servers receive it?

   - [ ] 1, the one that published
   - [ ] 2, the other two
   - [x] 3, every subscriber, including the one that published
   - [ ] none until they poll

   <details><summary>Answer</summary>

   3. Every subscriber gets it, the publisher included (it subscribed too). That's why each server only sends to its *own* screens: nobody gets the event twice.

   </details>

3. <!-- q: mcq id="7de1f222" -->
   A server holds 1,000 WebSockets fine, and connection 1,025 fails with `EMFILE`. What should you check first?

   - [ ] Redis memory
   - [x] the process's file descriptor limit (`ulimit -n`)
   - [ ] the TLS certificate
   - [ ] the DNS TTL

   <details><summary>Answer</summary>

   The file descriptor limit. `EMFILE` means "too many open files", and every connection is one. The common default of 1024 fits exactly this failure.

   </details>

4. <!-- q: gap id="f5a75968" answers="store|keep|save;replay|log|stream" -->
   Redis pub/sub doesn't ___ messages, so a server that was restarting misses them. For events that must never be lost, use something you can ___, like Redis Streams or Kafka.

   <details><summary>Answer</summary>

   Store (keep), then replay: a log such as Redis Streams or Kafka keeps messages so a consumer can read from where it stopped.

   </details>

5. <!-- q: open id="405a578f" -->
   One tablet on very slow Wi-Fi is subscribed to a busy feed. Why can it hurt the whole server, and what should the server do?

   <details><summary>Answer</summary>

   Messages it can't receive yet pile up in the server's send buffer for that socket, in memory, and keep growing while the feed is busy. Enough slow clients (or one for long enough) can exhaust memory. The server should watch each socket's buffered amount and, past a limit, drop messages for it or disconnect it, so it reconnects and catches up from the sequence numbers.

   </details>

## Before moving on
<!-- bite: e3cb793c-2b4e-4be5-8e97-3e6b3b704f26 -->

That's the end of Networking and Protocols. You've carried Ada's order from bytes on a TCP stream, through HTTP, TLS and DNS, into three API styles, and out to a kitchen screen in real time across several servers. Next is [[backend/03-api-engineering/index|API Engineering]]: now that you know how requests travel, how to design them so they can change, be paged through, be limited and be safely retried.

## Related
<!-- bite: cfbf5623-5c74-4323-96c9-38e490bdb388 -->

- [[backend/frameworks/express/05-what-real-products-need/048-real-time-2|Express: Real-time Updates]]: the Mama Put kitchen screen with Redis pub/sub.
- [[architecture/index|Architecture]]: fan-out and pub/sub in whole system designs.
- [[backend/15-testing-and-hardening/03-load-and-performance-testing/index|Load and Performance Testing]]: testing all of this under load.

## About this lesson
<!-- bite: 9418b099-0378-4b00-90a6-30bd772ffa5f -->

- **Level:** advanced. Part 5 of 5 on real-time, and the last lesson of backend section 02.
- **Checked:** the lab checks the screen on server B misses the order without a bus and gets it with one, and that a screen over its buffer limit is disconnected while others carry on. The 2.5 GB figure is asserted by `scripts/diagrams/backend_networking.py` from an assumed 50 KB per connection; measure your own, because it depends heavily on the framework and buffer sizes. The Redis snippet uses the `redis` npm package (version 4 or later); it isn't a lab, since it needs a running Redis.
