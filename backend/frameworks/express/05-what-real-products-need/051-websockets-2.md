---
id: 87a09c46-1219-4fad-92f2-b59946020df6
---

# WebSockets 2: Many Servers, Slow Phones and Missed Messages

**Backpressure is what happens when one side sends faster than the other can receive.**

## Before you start
<!-- bite: 50cacd89-d9ae-440f-bc3b-d0548762aa03 -->

You should have the chat from [[backend/frameworks/express/05-what-real-products-need/050-websockets-1|WebSockets 1]] and Redis pub/sub from [[backend/frameworks/express/05-what-real-products-need/049-real-time-2|Real-time Updates 2]].

After this lesson you will be able to:

1. Deliver chat messages across any number of servers with one Redis channel per chat.
2. Make a phone that missed messages notice the gap and fill it, from Postgres.
3. Protect the server from phones that stop reading or send too fast, and close every socket politely on a deploy.

## What backpressure is
<!-- bite: 3d024e47-8a2e-48fc-a20f-e7952ca0498c -->

Ada's phone is connected to server 1. Tunde's is connected to server 2. Tunde types "I'm outside", server 2 stores it, and sends it to everyone in the room, on server 2. Ada hears nothing. How do two servers share one conversation? **The unsent data has to wait somewhere, and for a WebSocket that's in the server's memory, in a buffer for that one connection. Handling backpressure means watching that buffer and doing something before it grows without end.** A phone in a tunnel, or one whose app is frozen, stops reading but stays connected. Everything we send it waits in our memory.

This is part 2 of 2. Part 1 built the chat on one server. Here we spread it across servers, recover from gaps, protect the server from slow and noisy phones, and close politely.

## Where we stopped
<!-- bite: 1c1446a8-fe97-4871-85ab-6a0cc0a679ce -->

`rooms.send` from part 1 only knows the sockets on its own server. The kitchen stream had the same problem in Real-time Updates 2, and solved it with one Redis channel, `kitchen`, that every server listens to.

The chat is different in one way: there are hundreds of chats, and each server only has sockets for a few of them. If every server heard every chat message, each would throw most of them away. So each chat gets its own channel, and a server only listens to the chats it has sockets for.

## Think of it like this
<!-- bite: 35586e14-3a34-408b-99e4-9c49fe20d8a6 -->

Mama's shop has two counters, one at the front and one at the back. Ada is at the front, Tunde is at the back. When Tunde says something for Ada, the back counter doesn't shout it to the whole shop. It writes it on the board for "order 42", and whoever is serving anyone in order 42 reads that board.

And the board has a number on each line. If Ada sees line 9 and then line 12, she knows she missed two, and asks for them.

**Where the picture stops working.** Mama's board keeps every line. Redis pub/sub keeps nothing: a message published while a server isn't listening is simply gone. That's why Postgres, not Redis, is where messages live, and the numbers let a phone ask Postgres for what it missed.

## Terms used in this lesson
<!-- bite: 2ae5e504-3205-44de-8dc3-d03df4423f6d -->

1. **Channel**: This is a name in Redis pub/sub. Messages published to it go to whoever is subscribed at that moment, and are not kept.
2. **Gap**: This is when a phone receives message 12 but has only shown up to 9. Messages 10 and 11 are missing.
3. **Buffered amount**: This is how many bytes are waiting to be sent on one socket. `ws` reports it as `ws.bufferedAmount`.
4. **Close code**: This is a number sent when a WebSocket closes, saying why. `1001` means "going away" (a server restarting), `1008` means "policy violation", and `1013` means "try again later".
5. **Jitter**: This is a random extra wait added to each retry, so thousands of phones don't all retry at the same moment.

## Step 1: one channel per chat
<!-- bite: e4b59f0d-8281-48e5-a3e0-b28212e344dc -->

`src/chat/chat-bus.ts`:

```ts
import { Redis } from "ioredis";

type Listener = (message: ServerMessage) => void;

export function createChatBus(redisUrl: string, log: Log) {
  const publisher = new Redis(redisUrl);
  const subscriber = new Redis(redisUrl);
  const listeners = new Map<string, Set<Listener>>();         // channel -> this server's listeners

  subscriber.on("message", (channel, text) => {
    const message = JSON.parse(text) as ServerMessage;
    for (const listener of listeners.get(channel) ?? []) listener(message);
  });

  return {
    async publish(orderId: string, message: ServerMessage) {
      await publisher.publish(`chat:${orderId}`, JSON.stringify(message));
    },
    async join(orderId: string, listener: Listener) {
      const channel = `chat:${orderId}`;
      const set = listeners.get(channel) ?? new Set();
      if (set.size === 0) await subscriber.subscribe(channel);  // first listener on this server
      set.add(listener);
      listeners.set(channel, set);
      return async () => {
        set.delete(listener);
        if (set.size === 0) { listeners.delete(channel); await subscriber.unsubscribe(channel); }
      };
    },
  };
}
```

## Step 1: how the bus works
<!-- bite: 8c8f9870-3efb-4a32-964f-4a60c3ccd32a -->

1. **Subscribe on the first, unsubscribe on the last.** A server subscribes to `chat:42` when its first socket for order 42 joins, and unsubscribes when the last one leaves. Redis only sends a server the chats it's serving.
2. **Still one subscriber connection per server.** A subscribing Redis connection can hold any number of channels. A thousand open chats are a thousand channels on one connection, not a thousand connections.
3. **Everything goes through Redis, even on the same server.** After `store`, the server doesn't call `rooms.send` itself; it publishes, and every subscribed server, its own included, passes the message to its sockets. One path means a message can't be delivered twice on the sender's server, or skipped on the other.

In `onConnection`, `rooms.join` becomes `bus.join(orderId, (m) => ws.send(JSON.stringify(m)))`, and after a successful `store`:

```ts
ws.send(JSON.stringify({ type: "ack", clientId: msg.clientId, seq: result.message.seq }));
if (result.kind === "stored") {
  await bus.publish(orderId, { type: "message", ...presentMessage(result.message) })
    .catch((err) => log.warn({ orderId, error: err.message }, "chat publish failed"));
}
```

The message is published **after** it's stored. If the publish fails, the message isn't lost; it's in Postgres, and step 2's gap check will fetch it. Real-time Updates 1 said the same about the kitchen: the live feed is a convenience on top of the truth.

## Seeing two servers share a chat
<!-- bite: e71ffcc6-011d-46a4-8e86-23c65dab07a5 -->

Tunde on server 2, Ada on server 1.

![Ada is connected to server 1 and her rider Tunde to server 2: server 2 stores Tunde's message, then publishes it on the Redis channel chat:42; each server subscribed to chat:42 when its first member of that chat joined, and passes the message to its own sockets in room 42](../../../images/ex-ws-servers.svg)

Does the load balancer need **sticky sessions**, always sending Ada to the same server? No. A WebSocket stays on the server it connected to for its whole life anyway. When it reconnects, it can land anywhere, because nothing about the chat lives in one server's memory: messages are in Postgres, and delivery is through Redis.

## Step 2: noticing a gap
<!-- bite: 0e58ecec-6b7c-4663-bf57-45c4c113567a -->

Messages can still go missing on the way to a phone: a publish that failed, a moment when Redis restarted and a server was briefly unsubscribed, or a phone whose connection dropped and came back. Each message has a number, so the phone can tell.

The phone keeps `last`, the number of the last message it showed. When a message arrives:

1. **Number ≤ `last`**: a repeat. Ignore it.
2. **Number = `last` + 1**: show it, and add one to `last`.
3. **Number > `last` + 1**: a gap. Hold the message, and send `{ "type": "history", "after": last }`. Part 1's `history` answers with everything after `last`, and the phone shows them in order, then the one it was holding.

The same `after` is used when the phone reconnects: `wss://mamaput.example/v2/chat?ticket=...&after=9`. A rider back from a tunnel gets exactly what he missed, no more.

None of this is new server code. Part 1 already numbered messages and answered `history`. The numbers were the plan all along.

## Seeing a gap filled
<!-- bite: dcdbe256-acb1-4c0f-9e46-86a0904a3ba7 -->

Tunde's phone, after a moment without signal.

![Tunde's phone has shown up to message 9 when message 12 arrives: 10 and 11 are missing, so it holds 12 and asks for history after 9; 10 and 11 come back, and the phone shows 10, 11, 12 in order; a repeat of 11 later is ignored](../../../images/ex-chat-gap.svg)

## Step 3: a phone that stops reading
<!-- bite: a4281de9-a7d8-4b23-ae5b-993a90cb9e0a -->

`ws.send` never waits. If the phone isn't reading, the text joins that socket's buffer, in our memory, and `ws.bufferedAmount` grows. A chat message is small, but a server with 2,000 sockets, a few of them stuck, can run out of memory slowly enough that nobody notices until it falls over.

Chat messages aren't the worry; something chattier is. Ada's app shows "Tunde is typing…", which means `{ "type": "typing" }` messages, several a second, relayed but never stored. So every send goes through one function, with two limits:

```ts
const DROP_TYPING_AT = 64 * 1024;          // 64 KB waiting: stop sending things that don't matter
const CLOSE_AT = 1024 * 1024;              // 1 MiB waiting: this phone isn't reading

function deliver(ws: WebSocket, message: ServerMessage) {
  if (ws.bufferedAmount > CLOSE_AT) return ws.close(1013, "too slow");
  if (message.type === "typing" && ws.bufferedAmount > DROP_TYPING_AT) return;
  ws.send(JSON.stringify(message));
}
```

## Step 3: why close, not wait
<!-- bite: e929b244-4368-4849-959c-92f48c2c9749 -->

Three levels, from cheap to drastic:

1. **Drop what doesn't matter.** A typing indicator from a minute ago is useless. Skip it once the buffer is backing up.
2. **Keep what does.** Chat messages are always sent, until the hard limit.
3. **Close at the hard limit.** `1013` tells a well-behaved app "try again later". It reconnects with `after=last` and gets every stored message from Postgres, which is cheaper and safer than our memory holding them.

Closing feels harsh, but look at the alternative: one stuck phone holding a megabyte, then ten, then a hundred, until the server dies and *every* chat on it drops. Closing one slow phone protects all the others. And because messages live in Postgres, the closed phone loses nothing.

## Seeing backpressure
<!-- bite: a6a6cdeb-5ce3-45b0-a7c4-3d930436b0c4 -->

One phone that stopped reading, while typing updates keep coming.

![A phone that stops reading: the server keeps sending 10 small updates a second, 200 bytes each, and they pile up in that socket's buffer at 2,000 bytes a second; at the 1 MiB cap, after about 8.7 minutes, the server closes it with 1013 so memory can't grow without end; the phone reconnects and catches up](../../../images/ex-backpressure.svg)

## Step 4: a phone that sends too fast
<!-- bite: 1b5be8ff-0947-4b30-ade6-e754e7f59051 -->

The other direction needs limits too, and Security 1's rate limiter doesn't run here. Per connection, a small **token bucket**: the bucket holds 10 tokens and gains 5 a second, and each message spends one.

```ts
function createBucket(size = 10, perSecond = 5, now = () => Date.now()) {
  let tokens = size, last = now();
  return () => {
    const t = now();
    tokens = Math.min(size, tokens + ((t - last) / 1000) * perSecond);
    last = t;
    if (tokens < 1) return false;
    tokens -= 1;
    return true;
  };
}
```

Ten quick messages are fine (a burst of "ok" "ok" "coming"), then five a second. A message with no token gets `{ "type": "error", "code": "slow-down" }`; twenty refusals in a row close the socket with `1008`.

Two more counts, each a `Map` that goes up on connect and down on close:

1. **Sockets per user**: at most 5. One person rarely needs more, and a script opening thousands is refused at the upgrade with `429`.
2. **Sockets per server**: a number [[backend/frameworks/express/08-production/076-observability-2|Observability 2]] graphs. A line that only goes up is a leak.

## Step 5: closing politely on a deploy
<!-- bite: d3073084-069e-4e8c-8152-6c45b31a352b -->

When a server stops, its sockets would otherwise just break. Close them on purpose, with `1001`, "going away", so apps know to reconnect, to another server:

```ts
export async function closeChat(wss: WebSocketServer) {
  for (const ws of wss.clients) ws.close(1001, "server restarting");
  await new Promise<void>((resolve) => wss.close(() => resolve()));
}
```

[[backend/frameworks/express/08-production/085-production-config-and-docker-1|Production Config and Docker 1]]'s shutdown calls it beside ending the SSE streams.

Now picture a server with 3,000 phones going away at once. If every app reconnects immediately, 3,000 upgrades hit the remaining servers in the same second, each with a ticket request and a history read. So the app waits before reconnecting, longer after each failure, with **jitter**:

```js
// in the app: the wait before reconnect attempt n (0, 1, 2, ...)
const wait = Math.min(30_000, 1000 * 2 ** n) * (0.5 + Math.random() / 2);
```

1, 2, 4, 8 seconds, up to 30, each scaled by a random 50–100%. The 3,000 reconnects spread over a few seconds instead of landing together.

## Step 6: testing
<!-- bite: 8e9c98a5-2442-487e-841f-aa64f83a82b1 -->

Real sockets, real Redis, two copies of the app in one test:

1. **Refused upgrades**: start the app on port 0, connect with the `ws` client and no ticket, and check the `unexpected-response` event has status 401; with a bad `Origin`, 403.
2. **Two servers, one chat**: start two copies of the app sharing the test Redis and database. Connect Ada to one and Tunde to the other. Tunde sends; Ada receives the message with the right number.
3. **Gaps**: send three messages, connect a new socket with `after=1`, and check it receives exactly 2 and 3.
4. **Slow phone**: call `deliver` with a fake socket whose `bufferedAmount` is 2 MiB, and check it was closed with 1013; at 100 KB, check a typing message was dropped and a chat message sent.
5. **The bucket**, with a fake clock: 10 messages pass at once, the 11th doesn't, and one more passes 200 ms later.

## The TypeScript in this lesson
<!-- bite: f35950b0-2a88-4a14-8d4e-7cc4baa1e36e -->

1. **`new Map<string, Set<Listener>>()`**: A map from a channel name to the set of functions listening on it.
2. **`await new Promise<void>((resolve) => wss.close(() => resolve()))`**: Turns a function that takes a callback into one you can `await`.
3. **`let tokens = size, last = now();`**: Two variables declared in one statement, each with its own starting value.
4. **`return () => { ... }`**: `createBucket` returns a function that keeps its own `tokens` and `last` between calls: a **closure**.

## Your project so far
<!-- bite: 27b23a71-d845-46fc-98ea-7fc9c887d73d -->

```text
mama-put-api/
└── src/
    ├── server.ts                 ← builds the chat bus (queue Redis); closeChat joins the shutdown
    └── chat/
        ├── chat-bus.ts           ← NEW: one Redis channel per chat; subscribe on first, unsubscribe on last
        ├── chat-socket.ts        ← per-user socket limit (429 at the upgrade); socket count
        ├── deliver.ts            ← NEW: drop typing at 64 KB, close 1013 at 1 MiB
        ├── bucket.ts             ← NEW: 10 tokens, 5 a second; 20 refusals close with 1008
        ├── close-chat.ts         ← NEW: 1001 to every socket on shutdown
        ├── chat.protocol.ts      ← typing messages (relayed, never stored)
        └── *.test.ts             ← NEW: refused upgrades, two servers, gaps, slow phones, the bucket
```

Only the new and changed files are shown. `rooms.ts` from part 1 is gone; the bus does its job.

## Common mistakes
<!-- bite: f276b047-bf5e-4a8c-885b-ba977f81223a -->

1. **Delivering locally and through Redis.** The sender's server sends the message twice. Pick one path, and make it Redis.
2. **Treating Redis pub/sub as storage.** It keeps nothing. Store first, publish second, and let numbers find the gaps.
3. **Sending without looking at `bufferedAmount`.** One stuck phone can slowly use up the server's memory.
4. **Relying on Express's rate limiter.** It never sees WebSocket messages. Limit per connection yourself.
5. **Reconnecting at once, with no jitter.** After a deploy, every phone arrives together.

## Check your understanding
<!-- bite: 54347300-3a14-4c19-833d-cde366d92285 -->

Try each one before you open the answer.

1. <!-- q: open id="271476ba" -->
   Server 1 has sockets for orders 42 and 43. Server 2 has sockets for 42 and 44. Which `chat:` channels is each subscribed to? When Tunde, on server 2, sends a message in order 42, which servers receive it from Redis?

   <details><summary>Answer</summary>

   Server 1: `chat:42` and `chat:43`. Server 2: `chat:42` and `chat:44`. A message published on `chat:42` goes to both servers, and each passes it to its own sockets in order 42, including server 2's, which is how Tunde's own other devices hear it.

   </details>

2. <!-- q: mcq id="4694fe45" -->
   Server 2 stores Tunde's message as number 11, then the publish to Redis fails. What happens to the message?

   - [x] It's in Postgres; Ada's phone fetches it when it notices a gap or reconnects
   - [ ] It's lost, because pub/sub keeps nothing
   - [ ] Redis keeps it until the publish works
   - [ ] Tunde's phone sends it again with a new number

   <details><summary>Answer</summary>

   It was stored before publishing, so it's safe. When message 12 reaches Ada, her phone sees the gap after 10 and asks for history; or her next reconnect with `after=10` brings it.

   </details>

3. <!-- q: open id="a119cb47" -->
   A phone has shown up to message 9. It receives 12, then 10, then 11, then 11 again. What does it show, and when?

   <details><summary>Answer</summary>

   On 12 it shows nothing yet: it holds 12 and asks for history after 9. On 10 it shows 10. On 11 it shows 11 and then the held 12. The second 11 is ≤ `last` (now 12), so it's ignored.

   </details>

4. <!-- q: open id="c1a194e4" -->
   A phone stops reading while the server sends it 10 typing updates a second, 200 bytes each, and the typing limit is turned off. How long until its buffer passes 1 MiB (1,048,576 bytes)? What does the server do then?

   <details><summary>Answer</summary>

   It grows by 10 × 200 = 2,000 bytes a second, so 1,048,576 ÷ 2,000 ≈ 524 seconds, about 8.7 minutes. Then `deliver` closes the socket with `1013`, and the phone reconnects later and catches up from Postgres.

   </details>

5. <!-- q: mcq id="5747edb8" -->
   Does the load balancer need sticky sessions for the chat?

   - [x] No: a socket stays on one server anyway, and a reconnect can land anywhere because messages live in Postgres and travel through Redis
   - [ ] Yes, or messages would go to the wrong server
   - [ ] Yes, because tickets only work on the server that made them
   - [ ] No, because WebSockets don't go through load balancers

   <details><summary>Answer</summary>

   No. One connection never moves between servers. And no chat state lives in a server's memory: the ticket is in Redis, the messages are in Postgres, and delivery goes through Redis channels.

   </details>

6. <!-- q: open id="86febb9f" -->
   Why does the app add jitter to its reconnect wait, instead of waiting exactly 1, 2, 4, 8 seconds?

   <details><summary>Answer</summary>

   When a server restarts, all its phones disconnect at the same moment. With fixed waits they would all reconnect at the same moment too, every second, 2 seconds and so on, hitting the other servers in waves. Random extra waits spread them out.

   </details>

## Practice
<!-- bite: 754b0dbf-33ef-4ba9-8d0f-fb41f0024951 -->

1. Replace `rooms.ts` with the chat bus, and publish after storing.
2. Add `deliver`, the token bucket, the per-user socket limit and `closeChat`.
3. Run two copies of the API on ports 3000 and 3001 with the same `.env`, and connect `wscat` to each.

**Done when** a message sent on 3001 arrives on 3000; stopping Redis for a few seconds, sending, starting it again, then sending once more makes the other phone notice the gap and fetch the missing message; 30 messages pasted at once get `slow-down` after the 10th; and stopping one copy closes its sockets with `1001`.

## Before moving on
<!-- bite: 351855fb-7839-4fab-a94c-ced4599dc5a4 -->

The chat now works across any number of servers, recovers from every kind of gap, and protects the server from phones that are slow, stuck or too eager.

That's the end of Part 4. Mama Put API is a full product: accounts, payments with refunds and daily reconciliation, webhooks, jobs on a clock, caching, short links, live updates and a live chat, all over one style of API, REST. But not every client wants REST. The new phone app team says: "the order screen needs the order, its dish, the dish's photo and the customer's last three orders, and that's four REST calls on a slow network". They want to ask for exactly what they need, in one request. That's GraphQL, and it starts Part 5: other ways to talk.

**Next:** [[backend/frameworks/express/06-other-ways-to-talk/052-graphql-1|GraphQL 1]]. The same menu and orders as a GraphQL schema, served from the same Express app by the same services.

## Related
<!-- bite: e1c64e4a-499b-4f8c-9973-4940ec0fab3a -->

- [[backend/02-networking-and-protocols/14-real-time-5/index|Real-time 5: Scaling WebSockets Across Servers]]: the broken broadcast and the bus, in the core
- [[backend/02-networking-and-protocols/13-real-time-4/index|Real-time 4: Keeping Connections Alive]]: reconnecting with backoff and jitter, and catching up
- [[backend/16-build-real-systems/05-a-real-time-messaging-system/index|A Real-Time Messaging System]]: gaps and resends, built on Postgres alone
- [[backend/frameworks/express/05-what-real-products-need/050-websockets-1|Previous: WebSockets 1]]

## About this lesson
<!-- bite: ad5d2519-ae74-4e7c-aab4-3ea1c50b0a61 -->

**Level:** Advanced. Lesson 51, part 2 of 2 on WebSockets, in [[backend/frameworks/express/index|Express]]. Covers a Redis channel per chat with subscribe-on-first and unsubscribe-on-last, publishing after storing, why no sticky sessions are needed, gap detection by message number, backpressure with `bufferedAmount`, per-connection token buckets and socket limits, close codes, and reconnecting with backoff and jitter. Added on 2026-12-10 as one of the missing Mama Put steps (a stage-12 system from the core). Written against `ws` 8 and ioredis 5; not run yet (see the subject's live-run list).
