---
id: 2d2f296e-d3f8-4182-856c-5f9cefffeeb0
---

# WebSockets 1: A Chat Between Ada and Her Rider

**A WebSocket is one connection that stays open, where either side can send a message at any moment.**

## Before you start
<!-- bite: b87a3eb5-e770-4518-a89b-07354a1a1fc3 -->

You should have the kitchen stream and its one-use tickets from [[backend/frameworks/fastapi/05-what-real-products-need/049-real-time-2|Real-time Updates 2]], and the policy with `can` from [[backend/frameworks/fastapi/04-who-can-do-what/029-authorization-2|Authorization 2]].

After this lesson you will be able to:

1. Accept a WebSocket next to FastAPI, and decide who may connect before the upgrade (`accept()`).
2. Check every message a client sends, with a small protocol written in Pydantic models.
3. Store each message once, numbered in order under a row lock, even when a phone sends it twice, and keep dead connections from piling up with application-level ping/pong.

## What a WebSocket is
<!-- bite: a354a5f1-9c74-4791-a7c7-39a53316106b -->

Mama now has her own riders. Tunde is outside Ada's estate and can't find the gate. Ada wants to type "the gate is on the left", and see "I'm outside" come back a second later. The kitchen stream only talks one way. What does a conversation need? **A WebSocket starts as an ordinary HTTP request asking to "upgrade"; the server answers `101 Switching Protocols`, and from then on the connection carries small messages, called frames, in both directions, with no more requests and responses.** SSE is the server talking and the browser listening. A WebSocket is both talking.

This is part 1 of 2. Here we build the chat on one server: who may connect, the messages, storing them in order, and noticing dead phones. Part 2 spreads it over many servers and handles slow phones and missed messages.

## Where we stopped
<!-- bite: c598a39c-295a-4e88-bcd1-0506f6c7bbf2 -->

Real-time Updates 1 compared the options and chose SSE for the kitchen, because the kitchen only listens. It said: choose WebSockets when you really need both directions, Ada chatting with her rider, say. That's now.

A chat sends many small messages both ways, and each one should arrive in well under a second. With SSE, every message from Ada would be a separate `POST`, with headers and a new request each time. With a WebSocket, it's a few bytes on a connection that's already open.

## Think of it like this
<!-- bite: f6404b60-c075-4bec-a50e-d092a11dbc4c -->

SSE is the radio in Mama's kitchen. The station talks, everyone listens, and nobody can talk back through the radio. To ask something, you pick up the phone.

A WebSocket is the phone call itself. Once Tunde answers, either of them can speak whenever they like, until one hangs up.

**Where the picture stops working.** On a phone call, you know at once if the line goes dead. A WebSocket can die quietly: Tunde rides under a bridge, his phone loses signal, and our server may not find out for minutes. Step 6 is about noticing.

## Terms used in this lesson
<!-- bite: 70b4ca73-27c9-4ccf-b41b-03b909311a17 -->

1. **Upgrade**: This is the HTTP request that asks to switch the connection to the WebSocket protocol. It carries `Upgrade: websocket`.
2. **Frame**: This is one WebSocket message on the wire, with a small header saying how long it is and what kind it is.
3. **Room**: This is the set of connections that should receive the same messages. Here, one room per order: the customer and the rider.
4. **Acknowledgement (ack)**: This is the server's reply "I stored your message, it's number 7", so the phone knows it doesn't need to send it again.
5. **Ping and pong**: These are tiny control frames. The server sends a ping; a live client answers pong automatically. No pong means the connection is dead.

## Step 1: riders and chats
<!-- bite: 421f1a25-827c-4918-8d7e-f96fca6b1e60 -->

`migrations/018_riders_and_chat.sql` (the next number after `017_links.sql`):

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

Staff assign a rider with `POST /orders/{order_id}/rider`, body `{ "rider_id": 31 }`, behind the staff gate (`require_permission("order:list-all")`, as in Background Jobs 2), which sets `orders.rider_id` and creates the order's `chats` row. And one new rule in Authorization 1's policy, checked against the order:

```python
"chat:join": lambda actor, order: order.customer_id == actor.id or order.rider_id == actor.id,
```

Staff aren't in the chat. It's between Ada and Tunde; that's a privacy choice Mama made, and it's written in the policy where anyone can see it. (The role check constraint being dropped and re-added by name is migration 006's auto-named constraint; the live run verifies the name — see the About line.)

## Step 2: logging in before the upgrade
<!-- bite: c027fb73-a8b3-420a-b47c-5a3bc7a535d8 -->

A browser's `WebSocket` can't send an `Authorization` header, just like `EventSource`. So the chat uses Real-time Updates 2's answer: a one-use ticket. The ticket route now also takes the order, and checks the rule when the ticket is made:

```python
@chat_router.post("/chat-tickets", status_code=201)
async def create_chat_ticket(body: ChatTicketIn, user: AuthUser = Depends(require_user)):
    order = await orders_service.get_for_chat(user, body.order_id)   # 404 unless chat:join allows it
    ticket = secrets.token_urlsafe(24)
    await limits_client.set(
        f"chat-ticket:{ticket}",
        json.dumps({"user_id": user.id, "order_id": order.id}),
        ex=30,
    )
    return {"data": {"ticket": ticket, "expires_in_seconds": 30}}
```

The ticket and rider routes add two operations per mount (contract pin 110 → **116** on regeneration). The WebSocket route itself adds **none**: Starlette websocket routes don't appear in the OpenAPI document, which is itself a lesson — nothing generated guards this route's existence, so the tests below must.

## Step 2 (continued): the upgrade — checks before `accept()`
<!-- bite: 66c7b9ab-b9b7-4734-9797-144a81f3a7c0 -->

In FastAPI the upgrade arrives as a `@router.websocket` handler, and the ordering rule is absolute: **every check runs before `websocket.accept()`**, because after it, the client has a socket. Starlette has no `maxPayload` knob the way `ws` does, so the frame-size limit is enforced by hand in Step 3.

`app/chat/chat_socket.py`, mounted once at `/v2/chat` in the factory (like the Paystack webhook, the socket route is not version-mounted ×3: a phone connects once, to one address):

```python
from fastapi import APIRouter, WebSocket

chat_ws_router = APIRouter(tags=["chat"])


@chat_ws_router.websocket("/v2/chat")
async def chat_socket(websocket: WebSocket):
    # 1. Origin: WebSockets have no CORS, so refuse unknown pages first.
    origin = websocket.headers.get("origin")
    if origin is not None and origin not in ALLOWED_ORIGINS:
        await websocket.close(code=1008)        # policy violation; upgrade never completes
        return

    # 2. Ticket: GETDEL, 30 s, once — the frame's whole credential.
    ticket = websocket.query_params.get("ticket", "")
    stored = await limits_client.getdel(f"chat-ticket:{ticket}") if ticket else None
    if stored is None:
        await websocket.close(code=1008)
        return

    # 3. The ticket says who and which order; chat:join was already checked at issuance.
    claims = json.loads(stored)
    await websocket.accept()                     # 101 Switching Protocols, only now

    await serve_chat(websocket, user_id=claims["user_id"], order_id=claims["order_id"])
```

Three checks, in order, all before `101`:

1. **The `Origin`.** A browser always sends the page's origin with a WebSocket request, and, unlike `fetch`, the WebSocket protocol has no CORS: any website can *try* to open a socket to our server from Ada's browser. Refusing unknown origins stops that. A phone app sends no `Origin`, which is why a missing one is allowed; apps are held to the ticket instead.
2. **The ticket.** `GETDEL` reads and deletes in one step, so it works once, for 30 seconds, exactly as in Real-time Updates 2.
3. **Membership** was decided when the ticket was issued (`chat:join`), so the socket route trusts the ticket's claims rather than re-deriving them — one check, at the door that can answer 404 properly.

And the honest Starlette wrinkle: closing *before* `accept()` doesn't write a bare HTTP status the way a raw-socket refusal can. The client sees a **rejected handshake** (a 403-class refusal from the server's upgrade handling), not your chosen status line. Design for "refused, with a close code if the upgrade got far enough to carry one", and test for refusal, not for a specific HTTP number. (Contrast Express, where the upgrade never reaches middleware and you write the status bytes yourself.)

## Seeing the upgrade
<!-- bite: d5d42415-f0fc-4c2c-a2b3-6c13976e490e -->

What happens between "connect" and the first message.

![A chat connection in FastAPI: the phone opens GET /v2/chat with a one-use ticket; the route checks the Origin and redeems the ticket before websocket.accept(), and refuses with close code 1008 before the upgrade completes; after accept, frames flow both ways and FastAPI middleware no longer runs, so every message is still validated by Pydantic models](../../../images/fa-ws-upgrade.svg)

## Step 3: a protocol, checked
<!-- bite: 0be3e594-2d1e-4b82-95cf-214db60bc54a -->

Once connected, the phone can send anything. Every message is input, so it gets a schema, like every request body since Input Validation 2. `app/chat/protocol.py`:

```python
from typing import Annotated, Literal, Union

from pydantic import BaseModel, Field


class SendMessage(BaseModel):
    type: Literal["send"]
    client_id: str = Field(min_length=1, max_length=64, alias="clientId")
    body: str = Field(min_length=1, max_length=1000)


class HistoryRequest(BaseModel):
    type: Literal["history"]
    after: int = Field(ge=0)


ClientMessage = Annotated[Union[SendMessage, HistoryRequest], Field(discriminator="type")]
```

The discriminator looks at `type` first and then checks the fields for that type. A message that isn't JSON, or doesn't match, gets a `bad-message` error frame and the connection stays open. One bad message from a buggy app shouldn't hang up the call. And the frame-size limit `ws` enforced for Express is manual here: if the raw text is over 16 KB, close with `1009` (message too big) before parsing anything.

`client_id` is made by the phone, a random id per message. It's how a resend is recognised in Step 4.

## Step 4: storing in order, once
<!-- bite: 06a8bf92-d90c-4e53-ab41-a129e8616730 -->

Every message is stored before anyone sees it, numbered within its chat. Locking the chat's row makes the numbers 1, 2, 3 with no gaps, in the order they were stored — the `FOR UPDATE` shape from Transactions and Isolation 1, verbatim. `app/chat/pg_repository.py`:

```python
async def store(self, order_id: int, sender_id: int, client_id: str, body: str) -> dict:
    async with self._pool.acquire() as conn:
        async with conn.transaction():
            chat = await conn.fetchrow(
                "SELECT last_seq FROM chats WHERE order_id = $1 FOR UPDATE", order_id
            )
            if chat is None:
                return {"kind": "no-chat"}

            again = await conn.fetchrow(
                """SELECT seq, sender_id, body, sent_at FROM chat_messages
                    WHERE order_id = $1 AND sender_id = $2 AND client_id = $3""",
                order_id, sender_id, client_id,
            )
            if again is not None:
                return {"kind": "repeat", "message": to_message(again)}

            seq = chat["last_seq"] + 1
            await conn.execute("UPDATE chats SET last_seq = $2 WHERE order_id = $1", order_id, seq)
            row = await conn.fetchrow(
                """INSERT INTO chat_messages (order_id, seq, sender_id, client_id, body)
                   VALUES ($1, $2, $3, $4, $5) RETURNING *""",
                order_id, seq, sender_id, client_id, body,
            )
            return {"kind": "stored", "message": to_message(row)}
```

Phones resend. Ada taps send, the message is stored as number 7, and our ack is lost in a weak signal. Her phone waits a few seconds, hears nothing, and sends the same message again, with the **same** `client_id`.

The second try finds `(order, ada, client_id)` already stored, and gets message 7 back. The phone gets its ack, and the chat has the message once. It's Idempotency 1's idempotency key again, made by the phone for each message.

The `FOR UPDATE` lock is what keeps the numbers in order. If Ada and Tunde send at the same instant, one waits for the other's transaction, and they get 7 and 8, never both 7.

## Seeing a resend
<!-- bite: 4acc56df-ce21-4d28-b556-84a5cd497776 -->

A lost ack, a resend, and Tunde's reply.

![Ada sends "the gate is on the left" with her phone's id c1; it is stored as message 7 under a FOR UPDATE lock on the chat row and the ack is lost, so the phone sends it again; the second try finds (order, ada, c1) already stored and gets 7 back, so it is stored once; Tunde's "I'm outside" is message 8](../../../images/fa-chat-seq.svg)

## Step 5: rooms, on one server
<!-- bite: 4338eb0e-2b9f-460a-bc33-4fb2f0b4e861 -->

Each server keeps its connections grouped by order. `app/chat/rooms.py`:

```python
class Rooms:
    def __init__(self):
        self._rooms: dict[int, set[WebSocket]] = {}

    def join(self, order_id: int, websocket: WebSocket):
        room = self._rooms.setdefault(order_id, set())
        room.add(websocket)

        def leave() -> None:
            room.discard(websocket)
            if not room:
                self._rooms.pop(order_id, None)

        return leave

    async def send(self, order_id: int, message: dict) -> None:
        text = json.dumps(message)
        for websocket in list(self._rooms.get(order_id, ())):
            try:
                await websocket.send_text(text)
            except RuntimeError:
                pass                      # already gone; its close handler will leave the room
```

and `serve_chat` ties it together:

```python
async def serve_chat(websocket: WebSocket, user_id: int, order_id: int) -> None:
    leave = rooms.join(order_id, websocket)
    heartbeat = asyncio.create_task(ping_loop(websocket))
    try:
        after = int(websocket.query_params.get("after", "0"))
        for message in await chat.history(order_id, after, 50):
            await websocket.send_json(message)

        while True:
            raw = await websocket.receive_text()
            if len(raw) > 16 * 1024:
                await websocket.close(code=1009)
                return
            try:
                parsed = ClientMessage.model_validate_json(raw)
            except ValidationError:
                await websocket.send_json({"type": "error", "code": "bad-message", "message": "That message didn't match the protocol."})
                continue
            if isinstance(parsed, HistoryRequest):
                for message in await chat.history(order_id, parsed.after, 50):
                    await websocket.send_json(message)
                continue

            result = await chat.store(order_id, user_id, parsed.client_id, parsed.body)
            if result["kind"] == "no-chat":
                await websocket.close(code=1008, reason="no chat for this order")
                return
            await websocket.send_json({"type": "ack", "clientId": parsed.client_id, "seq": result["message"]["seq"]})
            if result["kind"] == "stored":
                await rooms.send(order_id, {"type": "message", **result["message"]})
    except WebSocketDisconnect:
        pass                              # the phone went away; finally does the tidy-up
    finally:
        heartbeat.cancel()
        leave()
```

A connection starts with history, like the kitchen stream starts with a snapshot: up to 50 messages after the number the phone already has. A repeat is acked but not sent to the room again.

## Step 6: noticing dead phones — application ping/pong
<!-- bite: 9eb5f3eb-39a8-497f-a933-2a0bfdf42200 -->

When Tunde's signal drops, his phone doesn't say goodbye. The TCP connection just goes quiet, and our server can keep the socket, and its room entry, for a long time. Mobile networks also drop connections that are idle for a while, often after a minute or less.

So, honestly about the tooling: Starlette's `WebSocket` offers no `ping()` call the way the `ws` library does, and the protocol-level ping frames uvicorn does handle are answered automatically by the client stack — invisible to our code, so they can't tell *us* whether the app is alive. This subject therefore uses **application-level** heartbeat, in the protocol itself:

```python
class PongMessage(BaseModel):
    type: Literal["pong"]


async def ping_loop(websocket: WebSocket, interval: float = 30.0) -> None:
    while True:
        await asyncio.sleep(interval)
        await websocket.send_json({"type": "ping"})
```

with `serve_chat` sending that ping every 30 seconds per connection (the task in Step 5), tracking each socket's last pong time, and closing sockets silent for over 60 seconds with `1008`. A live phone answers `{"type": "pong"}` — a line of app code on its side, or the `ws` client library's automatic reply to a `ping` *message* pattern the app chooses. The ping also keeps the connection from looking idle, the job the heartbeat did for the kitchen stream. The loop's task is cancelled in `serve_chat`'s `finally`, alongside leaving the room: every resource this connection opened is closed in the same place.

## The Python in this lesson
<!-- bite: 6169d877-e710-4c77-866b-9292bceb4c2c -->

1. **`@router.websocket("/v2/chat")`**: Starlette's websocket route through FastAPI. The handler receives a `WebSocket` before any upgrade completes — `accept()` is a deliberate, checkable act, not a default.
2. **`await websocket.close(code=1008)` before `accept()`**: A refusal. After `accept()` the same call is a polite hang-up; before it, a rejected handshake. The distinction is the security model.
3. **`Field(discriminator="type")`**: Pydantic's discriminated union — `type` picks the model, then that model's fields are checked. The Python spelling of zod's `discriminatedUnion`.
4. **`ClientMessage.model_validate_json(raw)`**: Parses the frame's text straight into the protocol models; `ValidationError` becomes a `bad-message` frame, not a hang-up.
5. **`except WebSocketDisconnect`**: Starlette's exception for "the other side went away", raised by `receive_text()` — the disconnect clean-up hook, with room-leave and heartbeat-cancel in `finally`.

## Your project so far
<!-- bite: aef80266-9555-449e-92ca-6c007f45efb1 -->

```text
mama-put/
├── migrations/
│   └── 018_riders_and_chat.sql   ← NEW: rider role, orders.rider_id, chats, chat_messages
├── openapi.json                  ← regenerated: 116 operations (rider + chat-tickets x3; websocket adds none)
└── app/
    ├── factory.py                ← mounts the websocket route once at /v2/chat
    ├── auth/
    │   └── policy.py             ← NEW action: chat:join (the customer or the order's rider)
    ├── orders/
    │   ├── routes.py             ← POST /orders/{id}/rider (staff)
    │   └── service.py            ← get_for_chat (404 unless chat:join)
    └── chat/
        ├── chat_socket.py        ← NEW: Origin, ticket, then accept(); serve_chat loop
        ├── protocol.py           ← NEW: SendMessage, HistoryRequest (discriminated union)
        ├── pg_repository.py      ← NEW: store (FOR UPDATE, resend-safe), history
        ├── rooms.py              ← NEW: one set of sockets per order, join/leave
        └── routes.py             ← NEW: POST /chat-tickets
```

Only the new and changed files are shown. The chat works on one server for now.

## Common mistakes
<!-- bite: f0d2365e-c1e9-44ef-93e0-05b4e34ac80f -->

1. **Checking who someone is after `accept()`.** By then they have a socket. Check before it, and refuse before the upgrade completes.
2. **Forgetting that middleware doesn't run.** No rate limit, no body limit, no request id on frames. Enforce the frame-size limit by hand, and limit messages in part 2.
3. **Not checking `Origin`.** WebSockets have no CORS, so any website can try to connect from your user's browser.
4. **Trusting messages because the connection was checked.** A logged-in client can still send nonsense. Parse every message.
5. **No heartbeat.** Dead sockets pile up, and their rooms keep sending into nothing. (And don't reach for protocol ping APIs this stack doesn't expose — heartbeat at the application layer, where you can see it.)

## Check your understanding
<!-- bite: 58538ca1-16b9-4cce-b0f8-94566363c34f -->

Try each one before you open the answer.

1. <!-- q: mcq id="c81738c6" -->
   Why does the chat use a WebSocket when the kitchen screen uses SSE?

   - [x] The chat needs many small messages in both directions; the kitchen only listens
   - [ ] SSE can't carry text
   - [ ] WebSockets work through more proxies than SSE
   - [ ] FastAPI middleware runs on WebSockets but not on SSE

   <details><summary>Answer</summary>

   Both Ada and Tunde talk, often and briefly. Over SSE, every message they send would be a new HTTP request. A WebSocket carries both directions on one open connection. The kitchen only listens, so SSE, which is plain HTTP, is simpler there.

   </details>

2. <!-- q: open id="8b0313a0" -->
   An upgrade request arrives with `Origin: https://evil.example` and a valid ticket. What does the server do, and why is the ticket not enough?

   <details><summary>Answer</summary>

   It closes with `1008` before `accept()` — a rejected handshake — before looking at the ticket. A page on evil.example running in Ada's browser could try to open the socket as her; WebSockets have no CORS to stop it. The Origin check refuses any page that isn't Mama Put's.

   </details>

3. <!-- q: open id="fe81a1c7" -->
   The chat's `last_seq` is 6. Ada sends a message with `client_id` c1, and the ack is lost, so her phone sends c1 again. Then Tunde sends his first message, also with `client_id` c1. What numbers do the three sends get, and how many rows are stored?

   <details><summary>Answer</summary>

   7, 7 and 8. Ada's resend finds `(order, Ada, c1)` already stored and gets 7 back. Tunde's c1 has a different sender, so it's new and gets 8. Two rows are stored.

   </details>

4. <!-- q: mcq id="566116ef" -->
   Ada and Tunde send messages at the same instant. What stops both getting number 9?

   - [x] `SELECT ... FOR UPDATE` on the chat's row, so one transaction waits for the other
   - [ ] The unique `client_id`
   - [ ] The heartbeat
   - [ ] The frame-size limit

   <details><summary>Answer</summary>

   Each `store` locks the chat's row before reading `last_seq`. The second waits until the first commits, then reads 9 and takes 10.

   </details>

5. <!-- q: mcq id="3b94350d" -->
   The server pings every 30 seconds and ends sockets that didn't answer the last ping. Tunde's phone loses signal just after a ping it answered. At most how long until the server ends his socket?

   - [x] About 60 seconds
   - [ ] About 30 seconds
   - [ ] Never, until he reconnects
   - [ ] At once

   <details><summary>Answer</summary>

   About 60 seconds. The next ping, 30 seconds later, goes unanswered. The one after that, at about 60 seconds (30 + 30), finds no pong since the last ping and closes the socket.

   </details>

## Practice
<!-- bite: bc74a3c8-98f0-4934-82c3-7beef564421b -->

1. Add the migration, the rider route and `chat:join`, and the ticket route.
2. Write the socket route, the protocol, `store` and the rooms, and the application ping/pong heartbeat.
3. Connect two terminals with a small `websockets` client script (`uv run python` with a scratch client) or `websocat`, one as the customer and one as the rider.

**Done when** messages typed in one terminal appear in the other; a used or missing ticket is refused before `accept()`; a bad `Origin` is refused with `1008`; sending `{"type":"send","clientId":"c1","body":"hi"}` twice stores one message and acks the same number twice; and a third user who isn't the customer or the rider can't get a ticket for that order.

## Before moving on
<!-- bite: 4de140e0-5f1e-42d2-9d45-1c4b40d6da43 -->

Ada and Tunde can talk. Every message is checked, stored once, numbered in order, and delivered to everyone in the chat, and dead phones are noticed within a minute.

On one server. WebSockets 2's kitchen stream already had to work across several API servers, and so must the chat: Ada and Tunde may well be connected to different ones. And Tunde rides under bridges: what does his phone miss while it's gone?

**Next:** [[backend/frameworks/fastapi/05-what-real-products-need/051-websockets-2|WebSockets 2: Many Servers, Slow Phones and Missed Messages]]. Redis pub/sub per chat, catching up after a gap, and what to do with a phone that stops reading.

## Related
<!-- bite: ff7b60dd-4e36-4c4b-95b2-beb2b5650621 -->

- [[backend/02-networking-and-protocols/11-real-time-2/index|Real-time 2: The WebSocket Handshake by Hand]] — what `101` and the upgrade really are
- [[backend/02-networking-and-protocols/13-real-time-4/index|Real-time 4: Keeping Connections Alive]] — heartbeats, login on connect and catching up
- [[backend/16-build-real-systems/05-a-real-time-messaging-system/index|A Real-Time Messaging System]] — the same chat on Postgres alone
- [[backend/frameworks/fastapi/05-what-real-products-need/049-real-time-2|Previous: Real-time Updates 2]]

## About this lesson
<!-- bite: 01506623-1cf9-4266-8232-4d158cc5b034 -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/050-websockets-1|WebSockets 1]] in FastAPI/Starlette idiom, and not run. Adaptations pinned: checks (Origin allow-list, one-use ticket via redis-py `getdel`, with `chat:join` already enforced at ticket issuance) run **before** `websocket.accept()`, and pre-accept refusal is taught honestly — a rejected handshake, not a hand-written HTTP status line, since Starlette owns the raw socket Express exposed; the protocol is Pydantic discriminated-union models parsed per frame, with the 16 KB frame limit enforced by hand (`1009`) because Starlette has no `maxPayload`; numbering is the subject's `FOR UPDATE` chat-row lock with `(order_id, sender_id, client_id)` resend dedupe; heartbeat is **application-level** ping/pong messages tracked per connection, because Starlette exposes no ping API to call — protocol ping frames are uvicorn's business, invisible to app code. The websocket route is mounted once at `/v2/chat` and adds no OpenAPI operations (pin moves 110 → 116 from the two HTTP routes ×3 mounts). Migration added: `018_riders_and_chat.sql`. Live-check risks: pre-accept close behaviour clients actually observe, `WebSocketDisconnect` timing on abrupt drops, the auto-named `users_role_check` constraint name from migration 006, and OpenAPI invisibility of the socket route (asserted in tests, not generated).
- **Level:** Intermediate → Advanced. Lesson 50, part 1 of 2 on WebSockets, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers when a WebSocket beats SSE, Starlette's websocket route beside FastAPI, checking Origin and a one-use ticket before `accept()`, a Pydantic message protocol, numbering messages with a row lock, resends made harmless by a client id, rooms, and application-level ping/pong heartbeats.
