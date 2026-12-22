---
id: e132bab6-e297-47a2-88a4-e1600229cf88
---

# WebSockets 1: A Chat Between Ada and Her Rider

**A WebSocket is one connection that stays open, where either side can send a message at any moment.**

## Before you start
<!-- bite: 39c5103f-63c4-4aeb-946b-3e2ad00ae60e -->

You should have the kitchen stream and its one-use tickets from [[backend/frameworks/express/05-what-real-products-need/049-real-time-2|Real-time Updates 2]], and the policy with `can` from [[backend/frameworks/express/04-who-can-do-what/029-authorization-2|Authorization 2]].

After this lesson you will be able to:

1. Accept a WebSocket next to Express, and decide who may connect before the upgrade.
2. Check every message a client sends, with a small protocol written in zod.
3. Store each message once, numbered in order, even when a phone sends it twice, and keep dead connections from piling up.

## What a WebSocket is
<!-- bite: 035dd200-9c6a-4b68-9012-b9152ca809f8 -->

Mama now has her own riders. Tunde is outside Ada's estate and can't find the gate. Ada wants to type "the gate is on the left", and see "I'm outside" come back a second later. The kitchen stream only talks one way. What does a conversation need? **A WebSocket starts as an ordinary HTTP request asking to "upgrade"; the server answers `101 Switching Protocols`, and from then on the connection carries small messages, called frames, in both directions, with no more requests and responses.** SSE is the server talking and the browser listening. A WebSocket is both talking.

This is part 1 of 2. Here we build the chat on one server: who may connect, the messages, storing them in order, and noticing dead phones. Part 2 spreads it over many servers and handles slow phones and missed messages.

## Where we stopped
<!-- bite: f9b4cc1f-4198-4013-8c59-f96fa784a90a -->

Real-time Updates 1 compared the options and chose SSE for the kitchen, because the kitchen only listens. It said: choose WebSockets when you really need both directions, Ada chatting with her rider, say. That's now.

A chat sends many small messages both ways, and each one should arrive in well under a second. With SSE, every message from Ada would be a separate `POST`, with headers and a new request each time. With a WebSocket, it's a few bytes on a connection that's already open.

## Think of it like this
<!-- bite: 9a5e6a8a-f58b-4d9a-89a1-1f71cfc204a2 -->

SSE is the radio in Mama's kitchen. The station talks, everyone listens, and nobody can talk back through the radio. To ask something, you pick up the phone.

A WebSocket is the phone call itself. Once Tunde answers, either of them can speak whenever they like, until one hangs up.

**Where the picture stops working.** On a phone call, you know at once if the line goes dead. A WebSocket can die quietly: Tunde rides under a bridge, his phone loses signal, and our server may not find out for minutes. Step 6 is about noticing.

## Terms used in this lesson
<!-- bite: 99ce9cd8-30d6-477d-b7d9-db22e3f53919 -->

1. **Upgrade**: This is the HTTP request that asks to switch the connection to the WebSocket protocol. It carries `Upgrade: websocket`.
2. **Frame**: This is one WebSocket message on the wire, with a small header saying how long it is and what kind it is.
3. **Room**: This is the set of connections that should receive the same messages. Here, one room per order: the customer and the rider.
4. **Acknowledgement (ack)**: This is the server's reply "I stored your message, it's number 7", so the phone knows it doesn't need to send it again.
5. **Ping and pong**: These are tiny control frames. The server sends a ping; a live client answers pong automatically. No pong means the connection is dead.

## Step 1: riders and chats
<!-- bite: a29ff4f9-a1fb-40aa-991d-eec4e5517073 -->

`migrations/020_riders_and_chat.sql`:

```sql
ALTER TABLE users DROP CONSTRAINT users_role_check;
ALTER TABLE users ADD CONSTRAINT users_role_check
  CHECK (role IN ('customer', 'staff', 'admin', 'rider'));

ALTER TABLE orders ADD COLUMN rider_id bigint REFERENCES users (id);

CREATE TABLE chats (
  order_id bigint  PRIMARY KEY REFERENCES orders (id),
  last_seq integer NOT NULL DEFAULT 0            -- locking this row puts the chat's messages in order
);

CREATE TABLE chat_messages (
  order_id  bigint  NOT NULL REFERENCES chats (order_id),
  seq       integer NOT NULL,
  sender_id bigint  NOT NULL REFERENCES users (id),
  client_id text    NOT NULL CHECK (length(client_id) BETWEEN 1 AND 64),
  body      text    NOT NULL CHECK (length(body) BETWEEN 1 AND 1000),
  sent_at   timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (order_id, seq),
  UNIQUE (order_id, sender_id, client_id)        -- a resend is recognised, never stored twice
);
```

Staff assign a rider with `POST /v2/orders/:id/rider`, body `{ "riderId": "31" }`, which sets `orders.rider_id` and creates the order's `chats` row. And one new rule in Authorization 1's policy, checked against the order:

```ts
"chat:join": (actor, order) => order.customerId === actor.id || order.riderId === actor.id,
```

Staff aren't in the chat. It's between Ada and Tunde; that's a privacy choice Mama made, and it's written in the policy where anyone can see it.

## Step 2: logging in before the upgrade
<!-- bite: 6394c469-01ba-4679-ab64-3d3cdf2701d5 -->

A browser's `WebSocket` can't send an `Authorization` header, just like `EventSource`. So the chat uses Real-time Updates 2's answer: a one-use ticket. The ticket route now also takes the order, and checks the rule when the ticket is made:

```ts
router.post("/chat-tickets", requireUser, async (req, res) => {
  const { orderId } = validate(ChatTicketSchema, req.body);
  const order = await ordersService.getForChat(req.user!, orderId);   // 404 unless chat:join allows it
  const ticket = randomBytes(24).toString("base64url");
  await redis.set(`chat-ticket:${ticket}`, JSON.stringify({ user: req.user, orderId: order.id }), "EX", 30);
  res.status(201).json({ data: { ticket, expiresInSeconds: 30 } });
});
```

The upgrade itself never reaches Express. Node's HTTP server raises an `upgrade` event, and none of our middleware runs for it: no `helmet`, no rate limit, no request id, no error handler. Whatever checks we need, we write there by hand.

## Step 2: the upgrade
<!-- bite: 51d06586-a0e5-48cf-802a-a36a1185ae46 -->

`src/chat/chat-socket.ts`:

```ts
import http from "node:http";
import type { Duplex } from "node:stream";
import { WebSocketServer } from "ws";

export function attachChat(server: http.Server, deps: ChatDeps) {
  const wss = new WebSocketServer({ noServer: true, maxPayload: 16 * 1024 });

  server.on("upgrade", async (req, socket, head) => {
    try {
      const url = new URL(req.url ?? "/", "http://placeholder");
      if (url.pathname !== "/v2/chat") return refuse(socket, 404);

      const origin = req.headers.origin;
      if (origin !== undefined && !deps.allowedOrigins.has(origin)) return refuse(socket, 403);

      const stored = await deps.redis.getdel(`chat-ticket:${url.searchParams.get("ticket") ?? ""}`);
      if (!stored) return refuse(socket, 401);

      const { user, orderId } = JSON.parse(stored) as ChatTicket;
      wss.handleUpgrade(req, socket, head, (ws) => deps.onConnection(ws, user, orderId, url));
    } catch (err) {
      deps.log.error({ error: (err as Error).message }, "chat upgrade failed");
      refuse(socket, 500);
    }
  });
  return wss;
}

function refuse(socket: Duplex, status: number) {
  socket.write(`HTTP/1.1 ${status} ${http.STATUS_CODES[status]}\r\nConnection: close\r\n\r\n`);
  socket.destroy();
}
```

In `server.ts`, `const server = createApp(deps).listen(3000)` already gives us Node's server (Security 2 set its timeouts). Add `attachChat(server, chatDeps)`.

## Step 2: what the upgrade checks
<!-- bite: bf8656ae-c168-4fef-a5dd-5d0b306aac59 -->

Three checks, in order, all before `101`:

1. **The path.** Only `/v2/chat` upgrades. Anything else is refused, so nobody can open a socket on a route that was never meant to have one.
2. **The `Origin`.** A browser always sends the page's origin with a WebSocket request, and, unlike `fetch`, the WebSocket protocol has no CORS: any website can *try* to open a socket to our server from Ada's browser. Refusing unknown origins stops that. A phone app sends no `Origin`, which is why a missing one is allowed; apps are held to the ticket instead.
3. **The ticket.** `GETDEL` reads and deletes in one step, so it works once, for 30 seconds, exactly as in Real-time Updates 2.

`refuse` writes a bare HTTP answer onto the socket, because there's no `res` here, only the raw connection. And `maxPayload: 16 * 1024` makes `ws` close any connection that sends a frame over 16 KB, before it's read into memory. That's Security 2's body limit, for sockets.

## Seeing the upgrade
<!-- bite: e129ceb3-3c3a-41ef-954b-f14166428ee2 -->

What happens between "connect" and the first message.

![A chat connection: the phone sends GET /v2/chat with Upgrade: websocket and a one-use ticket; the server checks the Origin, then the ticket, then that this person is in this order's chat, and answers 101 Switching Protocols, or writes 401 or 403 on the raw socket and closes it; after 101, frames flow both ways and Express middleware no longer runs](../../../images/ex-ws-upgrade.svg)

## Step 3: a protocol, checked
<!-- bite: 879ee4f6-1e8f-4289-a9c1-9161adebd313 -->

Once connected, the phone can send anything. Every message is input, so it gets a schema, like every request body since Input Validation 2. `src/chat/chat.protocol.ts`:

```ts
export const ClientMessage = z.discriminatedUnion("type", [
  z.object({ type: z.literal("send"), clientId: z.string().min(1).max(64), body: z.string().trim().min(1).max(1000) }),
  z.object({ type: z.literal("history"), after: z.number().int().min(0) }),
]);

export type ServerMessage =
  | { type: "message"; seq: number; senderId: string; body: string; sentAt: string }
  | { type: "ack"; clientId: string; seq: number }
  | { type: "error"; code: string; message: string };
```

`discriminatedUnion` looks at `type` first and then checks the fields for that type. A message that isn't JSON, or doesn't match, gets `{ "type": "error", "code": "bad-message" }` and the connection stays open. One bad message from a buggy app shouldn't hang up the call.

`clientId` is made by the phone, a random id per message. It's how a resend is recognised in step 4.

## Step 4: storing in order, once
<!-- bite: 7c7ce0f4-f417-4e76-83ad-33889da0811c -->

Every message is stored before anyone sees it, numbered within its chat. Locking the chat's row makes the numbers 1, 2, 3 with no gaps, in the order they were stored. `chat.pg-repository.ts`:

```ts
store(orderId: string, senderId: string, clientId: string, body: string) {
  return inTransaction(pool, async (tx) => {
    const chat = await tx.query<{ last_seq: number }>(
      "SELECT last_seq FROM chats WHERE order_id = $1 FOR UPDATE", [orderId]);
    if (!chat.rows[0]) return { kind: "no-chat" } as const;

    const again = await tx.query<MessageRow>(
      "SELECT * FROM chat_messages WHERE order_id = $1 AND sender_id = $2 AND client_id = $3",
      [orderId, senderId, clientId]);
    if (again.rows[0]) return { kind: "repeat", message: toMessage(again.rows[0]) } as const;

    const seq = chat.rows[0].last_seq + 1;
    await tx.query("UPDATE chats SET last_seq = $2 WHERE order_id = $1", [orderId, seq]);
    const { rows } = await tx.query<MessageRow>(
      `INSERT INTO chat_messages (order_id, seq, sender_id, client_id, body)
       VALUES ($1, $2, $3, $4, $5) RETURNING *`,
      [orderId, seq, senderId, clientId, body]);
    return { kind: "stored", message: toMessage(rows[0]) } as const;
  });
},
```

## Step 4: why a resend is safe
<!-- bite: bcd13e59-b0ef-4960-9ccd-0b785b68df81 -->

Phones resend. Ada taps send, the message is stored as number 7, and our ack is lost in a weak signal. Her phone waits a few seconds, hears nothing, and sends the same message again, with the **same** `clientId`.

The second try finds `(order, ada, clientId)` already stored, and gets message 7 back. The phone gets its ack, and the chat has the message once. It's Idempotency 1's idempotency key again, made by the phone for each message.

The `FOR UPDATE` lock is what keeps the numbers in order. If Ada and Tunde send at the same instant, one waits for the other's transaction, and they get 7 and 8, never both 7.

## Seeing a resend
<!-- bite: 95b56e8f-94cd-41ec-a28f-9d3ade40a880 -->

A lost ack, a resend, and Tunde's reply.

![Ada sends "the gate is on the left" with her phone's id c1; it is stored as message 7 and the ack is lost, so the phone sends it again; the second try finds (ada, c1) already stored and gets 7 back, so it is stored once; Tunde's "I'm outside" is message 8](../../../images/ex-chat-seq.svg)

## Step 5: rooms, on one server
<!-- bite: 193011c3-42ba-4523-a9cf-705aad19f0ff -->

Each server keeps its connections grouped by order. `src/chat/rooms.ts`:

```ts
export function createRooms() {
  const rooms = new Map<string, Set<WebSocket>>();
  return {
    join(orderId: string, ws: WebSocket) {
      const room = rooms.get(orderId) ?? new Set();
      room.add(ws);
      rooms.set(orderId, room);
      return () => { room.delete(ws); if (room.size === 0) rooms.delete(orderId); };
    },
    send(orderId: string, message: ServerMessage) {
      const text = JSON.stringify(message);
      for (const ws of rooms.get(orderId) ?? []) if (ws.readyState === ws.OPEN) ws.send(text);
    },
  };
}
```

and `onConnection` ties it together:

```ts
async function onConnection(ws: WebSocket, user: AuthUser, orderId: string, url: URL) {
  const leave = rooms.join(orderId, ws);
  ws.on("close", leave);

  const after = Number(url.searchParams.get("after") ?? 0);
  for (const m of await chat.history(orderId, after, 50)) ws.send(JSON.stringify({ type: "message", ...m }));

  ws.on("message", async (data) => {
    const parsed = ClientMessage.safeParse(safeJson(data.toString()));
    if (!parsed.success) return ws.send(JSON.stringify({ type: "error", code: "bad-message", message: "..." }));
    const msg = parsed.data;
    if (msg.type === "history") { /* send chat.history(orderId, msg.after, 50) */ return; }

    const result = await chat.store(orderId, user.id, msg.clientId, msg.body);
    if (result.kind === "no-chat") return ws.close(1008, "no chat for this order");
    ws.send(JSON.stringify({ type: "ack", clientId: msg.clientId, seq: result.message.seq }));
    if (result.kind === "stored") rooms.send(orderId, { type: "message", ...presentMessage(result.message) });
  });
}
```

A connection starts with history, like the kitchen stream starts with a snapshot: up to 50 messages after the number the phone already has. A repeat is acked but not sent to the room again.

## Step 6: noticing dead phones
<!-- bite: 69ab101b-c054-4aca-9743-c9a48c8d2733 -->

When Tunde's signal drops, his phone doesn't say goodbye. The TCP connection just goes quiet, and our server can keep the socket, and its room entry, for a long time. Mobile networks also drop connections that are idle for a while, often after a minute or less.

So every 30 seconds the server pings every socket. A live phone answers pong without any code on its side; `ws` and browsers do it automatically. A socket that didn't answer the last ping is ended:

```ts
const alive = new WeakSet<WebSocket>();
wss.on("connection", (ws) => { alive.add(ws); ws.on("pong", () => alive.add(ws)); });

const timer = setInterval(() => {
  for (const ws of wss.clients) {
    if (!alive.has(ws)) { ws.terminate(); continue; }   // no pong since the last ping
    alive.delete(ws);
    ws.ping();
  }
}, 30_000);
wss.on("close", () => clearInterval(timer));
```

`terminate()` drops the connection at once, without the polite closing handshake, which a dead phone can't answer anyway. The ping also keeps the connection from looking idle, the job the heartbeat did for the kitchen stream.

## The TypeScript in this lesson
<!-- bite: a8dcbcfc-9d1f-4a0f-a4ef-21cb310ca826 -->

1. **`z.discriminatedUnion("type", [...])`**: A union where one field (`type`) decides which shape applies. After `if (msg.type === "history")`, TypeScript knows `msg.after` exists.
2. **`new WeakSet<WebSocket>()`**: A set that doesn't keep its members alive. When a socket is gone, it disappears from the set by itself, so no cleanup is needed.
3. **`rooms.get(orderId) ?? []`**: If there's no room, loop over an empty array instead of `undefined`.
4. **`for (const ws of wss.clients)`**: `wss.clients` is a `Set` of every open socket; `for ... of` loops over it.

## Your project so far
<!-- bite: 48c476aa-c8e2-49dc-9fc7-2b31171d0991 -->

```text
mama-put-api/
├── package.json                  ← NEW: ws, @types/ws
├── migrations/
│   └── 020_riders_and_chat.sql  ← NEW: rider role, orders.rider_id, chats, chat_messages
└── src/
    ├── server.ts                 ← attachChat(server, ...)
    ├── chat/
    │   ├── chat-socket.ts        ← NEW: the upgrade: path, Origin, ticket, then 101
    │   ├── chat.protocol.ts      ← NEW: ClientMessage (zod), ServerMessage
    │   ├── chat.pg-repository.ts ← NEW: store (FOR UPDATE, resend-safe), history
    │   ├── rooms.ts              ← NEW: one Set of sockets per order
    │   └── chat.routes.ts        ← NEW: POST /v2/chat-tickets
    ├── orders/                   ← POST /v2/orders/:id/rider (staff), getForChat
    └── auth/policy.ts            ← NEW action: chat:join (the customer or the order's rider)
```

Only the new and changed files are shown. The chat works on one server for now.

## Common mistakes
<!-- bite: 63fc90c3-123e-46a6-9ba4-4e80e1ac0596 -->

1. **Checking who someone is after the upgrade.** By then they have a socket. Check before `handleUpgrade`, and refuse on the raw socket.
2. **Forgetting that Express middleware doesn't run.** No `helmet`, no rate limits, no body limit. Set `maxPayload` and add your own limits.
3. **Not checking `Origin`.** WebSockets have no CORS, so any website can try to connect from your user's browser.
4. **Trusting messages because the connection was checked.** A logged-in client can still send nonsense. Parse every message.
5. **No heartbeat.** Dead sockets pile up, and their rooms keep sending into nothing.

## Check your understanding
<!-- bite: 8a67c4e9-57ca-4884-98d9-9e1cb65e4b11 -->

Try each one before you open the answer.

1. <!-- q: mcq id="65ea90e8" -->
   Why does the chat use a WebSocket when the kitchen screen uses SSE?

   - [x] The chat needs many small messages in both directions; the kitchen only listens
   - [ ] SSE can't carry text
   - [ ] WebSockets work through more proxies than SSE
   - [ ] Express middleware runs on WebSockets but not on SSE

   <details><summary>Answer</summary>

   Both Ada and Tunde talk, often and briefly. Over SSE, every message they send would be a new HTTP request. A WebSocket carries both directions on one open connection. The kitchen only listens, so SSE, which is plain HTTP, is simpler there.

   </details>

2. <!-- q: open id="9858b41b" -->
   An upgrade request arrives with `Origin: https://evil.example` and a valid ticket. What does the server do, and why is the ticket not enough?

   <details><summary>Answer</summary>

   It writes `403` on the socket and closes it, before looking at the ticket. A page on evil.example running in Ada's browser could try to open the socket as her; WebSockets have no CORS to stop it. The Origin check refuses any page that isn't Mama Put's.

   </details>

3. <!-- q: open id="4fa58cd4" -->
   The chat's `last_seq` is 6. Ada sends a message with `clientId` c1, and the ack is lost, so her phone sends c1 again. Then Tunde sends his first message, also with `clientId` c1. What numbers do the three sends get, and how many rows are stored?

   <details><summary>Answer</summary>

   7, 7 and 8. Ada's resend finds `(order, Ada, c1)` already stored and gets 7 back. Tunde's c1 has a different sender, so it's new and gets 8. Two rows are stored.

   </details>

4. <!-- q: mcq id="69e95a6e" -->
   Ada and Tunde send messages at the same instant. What stops both getting number 9?

   - [x] `SELECT ... FOR UPDATE` on the chat's row, so one transaction waits for the other
   - [ ] The unique `client_id`
   - [ ] The heartbeat
   - [ ] `maxPayload`

   <details><summary>Answer</summary>

   Each `store` locks the chat's row before reading `last_seq`. The second waits until the first commits, then reads 9 and takes 10.

   </details>

5. <!-- q: mcq id="90bd4ce9" -->
   The server pings every 30 seconds and ends sockets that didn't answer the last ping. Tunde's phone loses signal just after a ping it answered. At most how long until the server ends his socket?

   - [x] About 60 seconds
   - [ ] About 30 seconds
   - [ ] Never, until he reconnects
   - [ ] At once

   <details><summary>Answer</summary>

   About 60 seconds. The next ping, 30 seconds later, goes unanswered. The one after that, at about 60 seconds, finds no pong since the last ping and terminates the socket.

   </details>

## Practice
<!-- bite: fcbac702-8d8b-4d63-873f-b826d21e5059 -->

1. Add the migration, the rider route and `chat:join`, and the ticket route.
2. Write `attachChat`, the protocol, `store` and the rooms, and the heartbeat.
3. Connect two terminals with `npx wscat -c "ws://localhost:3000/v2/chat?ticket=..."`, one as the customer and one as the rider.

**Done when** messages typed in one terminal appear in the other; a used or missing ticket is refused with 401; `-H "Origin: https://evil.example"` is refused with 403; sending `{"type":"send","clientId":"c1","body":"hi"}` twice stores one message and acks the same number twice; and a third user who isn't the customer or the rider can't get a ticket for that order.

## Before moving on
<!-- bite: 1932ec1e-c8dc-4e34-8380-939079c1b261 -->

Ada and Tunde can talk. Every message is checked, stored once, numbered in order, and delivered to everyone in the chat, and dead phones are noticed within a minute.

On one server. WebSockets 2's kitchen stream already had to work across several API servers, and so must the chat: Ada and Tunde may well be connected to different ones. And Tunde rides under bridges: what does his phone miss while it's gone?

**Next:** [[backend/frameworks/express/05-what-real-products-need/051-websockets-2|WebSockets 2: Many Servers, Slow Phones and Missed Messages]]. Redis pub/sub per chat, catching up after a gap, and what to do with a phone that stops reading.

## Related
<!-- bite: 87548cec-a950-4ec8-8b44-8efbee0c7f49 -->

- [[backend/02-networking-and-protocols/11-real-time-2/index|Real-time 2: The WebSocket Handshake by Hand]]: what `101` and the upgrade really are
- [[backend/02-networking-and-protocols/13-real-time-4/index|Real-time 4: Keeping Connections Alive]]: heartbeats, login on connect and catching up
- [[backend/16-build-real-systems/05-a-real-time-messaging-system/index|A Real-Time Messaging System]]: the same chat on Postgres alone
- [[backend/frameworks/express/05-what-real-products-need/049-real-time-2|Previous: Real-time Updates 2]]

## About this lesson
<!-- bite: 289c3124-d7c2-41f4-843e-e5cc7d3b5b56 -->

**Level:** Intermediate → Advanced. Lesson 50, part 1 of 2 on WebSockets, in [[backend/frameworks/express/index|Express]]. Covers when a WebSocket beats SSE, the `ws` package beside Express, checking path, Origin and a one-use ticket before the upgrade, a zod message protocol, numbering messages with a row lock, resends made harmless by a client id, rooms, and ping/pong heartbeats. Added on 2026-12-10 as one of the missing Mama Put steps (a stage-12 system from the core). Written against `ws` 8 and Express 5; not run yet (see the subject's live-run list).
