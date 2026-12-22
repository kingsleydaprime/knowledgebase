---
id: 82ca1def-5795-4f18-8e70-d0c5b71b6107
---

# WebSockets 1: A Chat Between Ada and Her Rider

**A WebSocket is an HTTP connection that upgrades, mid-request, into a bidirectional frame stream: after the handshake, either side can send at any time.**

## Before you start
<!-- bite: 27b8a353-0501-414b-a0b8-c6adcefa7be2 -->

You should have stream tickets and Redis pub/sub from [[backend/frameworks/flask/05-what-real-products-need/049-real-time-2|Real-time Updates 2: Logins, Many Servers and Customers]].

After this lesson you will be able to:

1. Choose flask-sock aloud, over the gevent alternatives, because its threaded sync sockets match this subject's server model.
2. Check Origin and a one-use ticket before serving a socket, knowing exactly what a refusal looks like in flask-sock (verified, not assumed).
3. Validate a typed message protocol per frame, store messages numbered once under a lock, and keep dead phones from squatting rooms with application ping/pong.

## What a WebSocket is
<!-- bite: b9a36771-af7d-4530-a1f8-729d80e03ff8 -->

Ada's order is on its way, and Tunde is at a gate that isn't on the map. So how do Ada and her rider talk inside the app — both directions, on one connection — without giving up auth, ordering, or the threaded server this whole subject runs on? The browser pays for it with a custom reconnect (no `EventSource`-style free ride), and the server pays by holding a handler thread per socket. In exchange, chat becomes possible: Ada sends, Tunde answers, neither polls.

This is part 1 of 2. Here: riders, chats, tickets, checks before serving, the protocol, storing in order once, rooms on one server, and heartbeats. Part 2 puts a Redis channel per chat between servers, fills gaps, applies backpressure, limits senders, and closes politely.

## Where we stopped
<!-- bite: 9f564a86-22be-4dc1-8c7e-cd50ac7fe3f1 -->

Real-time Updates 2 ended one-way: the kitchen and Ada hear order news, but Tunde — the rider Mama assigns when food is ready — has no way to say "I'm at the gate", and Ada cannot answer "the gate is on the left, house 4". A phone call works, badly, and leaves no record.

## Think of it like this
<!-- bite: 444a7792-6539-4bc7-bb7f-256b3dd9ea2a -->

SSE was a bell on the pass: the kitchen speaks, nobody answers. A WebSocket is picking up the phone line and leaving it open: either side can talk, but now someone must mind the line — check who's calling, write down what was said in order, and notice when the other end quietly puts the phone down in a tunnel.

**Where the picture stops working.** A phone line carries anything, including nonsense and shouting. Frames arrive as raw text from an untrusted app; every one is input, and the protocol below is the grammar that keeps the conversation parseable, numbered, and once-only.

## Terms used in this lesson
<!-- bite: 26401661-3a4d-4447-8eae-bb290ab0b8c6 -->

1. **Upgrade**: This is the HTTP request that asks to become a WebSocket (`101 Switching Protocols`). Until a server accepts, it's still HTTP and normal Flask machinery can refuse it.
2. **Frame**: This is one message on the socket. Text frames carry our JSON protocol; the socket itself knows nothing about our types.
3. **Chat ticket**: This is Real-time Updates 2's one-use ticket, carrying who may join which order's chat. Browsers can't send auth headers on sockets either.
4. **Sequence number (`seq`)**: This is each message's number within its chat, assigned under a row lock at store time. It is what makes ordering, dedupe, and gap-fill possible across servers.

## Step 0: choosing the socket library, aloud
<!-- bite: e861d90f-4558-4a87-a1a2-0e3b92c43c3f -->

Flask core has **no WebSocket support** — WSGI (our whole stack: sync psycopg, threaded handlers, `app.wsgi_app`) has no upgrade concept to build on. The real options:

1. **`flask-sock`** (on `simple-websocket`): a small WSGI-level extension. Handlers are ordinary Flask view functions receiving a socket object; they run in the request thread and block on `receive()`. The server model does not change: same gunicorn threads, same sync calls, same decorators thinking applies at the edges.
2. **`flask-sockets` / raw gevent**: requires a gevent server and greenlets throughout. That is not an extension choice here, it's a server-model transplant — every sync blocking call in this subject (psycopg, httpx, redis-py) would need re-auditing for gevent's monkey-patching, and async-in-disguise timeouts would replace honest blocking. Rejected: it trades the subject's whole, verified sync stack for one feature.

We choose **flask-sock**, and `uv add flask-sock` puts it in the composition root like every other dependency: `Sock(app)` created in `create_app`, routes registered on it explicitly, never a module-global. Its two behaviours that shape this lesson were verified against a live server while writing (Step 2), not taken from docs: the handshake completes *before* the handler runs, and there is no `ping()` and no frame-size limit — both gaps this lesson fills by hand.

## Step 1: riders and chats
<!-- bite: 96ab8afc-a0a3-4e32-9c2c-aed1adb1f300 -->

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

(in this subject's `can()` spelling: a handled case beside `order:read`, with `"rider"` granted an empty set in `PERMISSIONS` — the handled case, not the grants table, is what lets a rider in.)

Staff aren't in the chat. It's between Ada and Tunde; that's a privacy choice Mama made, and it's written in the policy where anyone can see it. (The role check constraint being dropped and re-added by name is migration 006's auto-named constraint; the live run verifies the name — see the About line. And one Python-side mirror: `AuthUser`'s `Role` literal gains `"rider"` in the same change — scratch caught the omission instantly, as a rider login 500ing on every request once the database happily returned a role the model didn't know.)

## Step 2: logging in before the upgrade
<!-- bite: 43c82a67-5acb-4be8-8e2c-50f4e20a911c -->

A browser's `WebSocket` can't send an `Authorization` header, just like `EventSource`. So the chat uses Real-time Updates 2's answer: a one-use ticket. The ticket route also takes the order, and checks the rule when the ticket is made:

```python
@chat_bp.post("/chat-tickets")
@login_required
def create_chat_ticket():
    body = parse_body(ChatTicketIn)
    order = orders_service.get_for_chat(g.current_user, body.order_id)   # 404 unless chat:join allows it
    ticket = secrets.token_urlsafe(24)
    tickets.set(f"chat-ticket:{ticket}",
                {"user_id": g.current_user.id, "order_id": order["id"]}, ttl_seconds=30)
    return ok({"ticket": ticket, "expires_in_seconds": 30}, status=201)
```

`get_for_chat` hides other people's orders as 404 exactly like `get`, so Bayo probing order ids learns nothing. The ticket and rider routes add two operations (contract pin 54 → **56** on regeneration). The WebSocket route itself adds **none**: it carries no `@swag_from`, so flasgger never documents it — which is itself a lesson: nothing generated guards this route's existence, so the tests must. (The route-audit from Authentication 3 extends to it by hand: socket endpoints appear in `app.url_map` *without* the `__mama_login_required__` markers, so the audit must classify `sock` endpoints explicitly rather than fail or, worse, silently skip them — Step 6's testing shows the inspection.)

## Step 2 (continued): the upgrade — checks before serving
<!-- bite: 231819fd-4b16-4d2a-bfdc-e51d649eb7f2 -->

In flask-sock the handler runs **after** the handshake completes: `simple-websocket` (underneath) finishes the `101` upgrade, then calls our view with a live socket. Verified against a live server while this lesson was written, with a real `websockets` client on the other end:

- a handler that closes immediately on a bad ticket → the client sees the connection closed before any message; in the full walk that surfaced as close code `1008`, in the minimal probe as an abnormal closure — so the honest contract is **"refused: closed before any message"**, tested for refusal, never for a specific HTTP status or even a guaranteed clean code.
- there is **no `ws.ping()`** on the socket object (Step 6 fills this at application level), and **no frame-size limit**: a 200 KB text frame arrived whole (Step 3 enforces 16 KB by hand).

So the ordering rule stands, translated: **every check runs at handler entry, before history is sent or any frame is read** — because after the first send, the client has a socket and a conversation.

`app/chat/routes.py`, mounted once at `/chat` in the factory (like the Paystack webhook and the redirect: a phone connects once, to one address, outside the version mounts):

```python
def register_chat_socket(sock, chat_repo, tickets, bus, registry, allowed_origins):
    @sock.route("/chat")
    def chat_socket(ws):
        # 1. Origin: WebSockets have no CORS, so refuse unknown pages first.
        origin = request.headers.get("Origin")
        if origin is not None and origin not in allowed_origins:
            ws.close(1008, "bad origin")
            return

        # 2. Ticket: GETDEL, 30 s, once — the frame's whole credential.
        ticket = request.args.get("ticket", "")
        claims = tickets.redeem(f"chat-ticket:{ticket}") if ticket else None
        if claims is None:
            ws.close(1008, "bad ticket")
            return

        # 3. Membership was decided at issuance (chat:join).
        user_id, order_id = claims["user_id"], claims["order_id"]
        writer = SocketWriter(ws)
        if not registry.try_add(user_id, writer):
            writer.close(code=1008, reason="too many sockets")
            return
        leave = bus.join(order_id, writer.deliver)
        try:
            after = int(request.args.get("after", "0") or 0)
        except ValueError:
            after = 0
        try:
            serve_chat(ws, writer, user_id, order_id, chat_repo, bus, leave, after=after)
        finally:
            registry.remove(user_id, writer)
            writer.close()
```

Three checks, in order, all before the first application frame:

1. **The `Origin`.** A browser always sends the page's origin with a WebSocket request, and, unlike `fetch`, the WebSocket protocol has no CORS: any website can *try* to open a socket to our server from Ada's browser. Refusing unknown origins stops that. A phone app sends no `Origin`, which is why a missing one is allowed; apps are held to the ticket instead.
2. **The ticket.** `GETDEL` reads and deletes in one step, so it works once, for 30 seconds, exactly as in Real-time Updates 2.
3. **Membership** was decided when the ticket was issued (`chat:join`), so the socket route trusts the ticket's claims rather than re-deriving them — one check, at the door that can answer 404 properly. (Per-user socket cap — 5 — is checked here too, as a refusal: there is no honest HTTP 429 to send from inside a socket handler. Part 2 gives it its full treatment.)

And the honest flask-sock wrinkle, verified: because the handshake already completed, a refusal is a socket closed immediately after connect, not an HTTP status line you chose. Design and test for "closed before any message", and don't assert a close code you don't control. (Contrast Express, where the upgrade never reaches middleware and you write the status bytes yourself; and FastAPI/Starlette, where pre-`accept()` closes surface as a 403-class rejected handshake.)

## Seeing the upgrade
<!-- bite: bdbdd2f7-c3e9-470a-9a6c-2872becaa46d -->

What happens between "connect" and the first message.

![A chat connection in Flask: the phone opens ws /chat with a one-use ticket; flask-sock completes the handshake first (verified), then the handler checks Origin and redeems the ticket and closes 1008 on refusal before any message flows; after that, frames are validated by the Pydantic discriminated union in the handler thread, and middleware no longer runs](../../../images/fl-ws-upgrade.svg)

## Step 3: a protocol, checked
<!-- bite: e88fbc8d-8642-4814-af19-2508e61af865 -->

Once connected, the phone can send anything. Every message is input, so it gets a schema, like every request body since Input Validation 2. `app/chat/protocol.py`:

```python
from typing import Annotated, Literal, Union

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter


class SendMessage(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="ignore")
    type: Literal["send"]
    client_id: str = Field(min_length=1, max_length=64, alias="clientId")
    body: str = Field(min_length=1, max_length=1000)


class HistoryRequest(BaseModel):
    model_config = ConfigDict(extra="ignore")
    type: Literal["history"]
    after: int = Field(ge=0)


class PongMessage(BaseModel):
    model_config = ConfigDict(extra="ignore")
    type: Literal["pong"]


ClientMessage = Annotated[
    Union[SendMessage, HistoryRequest, PongMessage],
    Field(discriminator="type"),
]

# A discriminated-union alias is not a model class: validation goes through an adapter.
CLIENT_ADAPTER: TypeAdapter = TypeAdapter(ClientMessage)
```

The discriminator looks at `type` first and then checks the fields for that type. A message that isn't JSON, or doesn't match, gets a `bad-message` error frame and the connection stays open. One bad message from a buggy app shouldn't hang up the call. And the frame-size limit is manual here (the library has none — a 200 KB frame arrived whole in scratch): if the raw text is over 16 KB, close with `1009` (message too big) before parsing anything.

One pydantic trap, scratch-caught: the union alias itself has no `model_validate_json` — calling it raises `AttributeError` from inside `typing`, which in a socket handler looks like a mysterious disconnect. `TypeAdapter(ClientMessage).validate_json(raw)` is the correct spelling; the adapter is built once at import.

`client_id` is made by the phone, a random id per message. It's how a resend is recognised in Step 4.

## Step 4: storing in order, once
<!-- bite: 5ef570ca-9e75-407f-8897-5eac54af4cde -->

Every message is stored before anyone sees it, numbered within its chat. Locking the chat's row makes the numbers 1, 2, 3 with no gaps, in the order they were stored — the `FOR UPDATE` shape from Transactions and Isolation 1, verbatim. `app/chat/pg_repository.py`:

```python
def store(self, order_id: int, sender_id: int, client_id: str, body: str) -> dict:
    with self._pool.connection() as conn:
        with conn.transaction():
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(
                    "SELECT last_seq FROM chats WHERE order_id = %s FOR UPDATE",
                    (order_id,),
                )
                chat = cur.fetchone()
            if chat is None:
                return {"kind": "no-chat"}

            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(
                    "SELECT seq, sender_id, body, sent_at FROM chat_messages "
                    "WHERE order_id = %s AND sender_id = %s AND client_id = %s",
                    (order_id, sender_id, client_id),
                )
                again = cur.fetchone()
            if again is not None:
                return {"kind": "repeat", "message": to_message(again)}

            seq = chat["last_seq"] + 1
            conn.execute(
                "UPDATE chats SET last_seq = %s WHERE order_id = %s", (seq, order_id)
            )
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(
                    "INSERT INTO chat_messages (order_id, seq, sender_id, client_id, body) "
                    "VALUES (%s, %s, %s, %s, %s) RETURNING seq, sender_id, body, sent_at",
                    (order_id, seq, sender_id, client_id, body),
                )
                row = cur.fetchone()
            return {"kind": "stored", "message": to_message(row)}
```

Phones resend. Ada taps send, the message is stored as number 7, and our ack is lost in a weak signal. Her phone waits a few seconds, hears nothing, and sends the same message again, with the **same** `client_id`.

The second try finds `(order, ada, client_id)` already stored, and gets message 7 back. The phone gets its ack, and the chat has the message once. It's Idempotency 1's idempotency key again, made by the phone for each message.

The `FOR UPDATE` lock is what keeps the numbers in order. If Ada and Tunde send at the same instant, one waits for the other's transaction, and they get 7 and 8, never both 7.

## Seeing a resend
<!-- bite: 4a676251-5158-4c79-a6a4-ccae2d02cd65 -->

A lost ack, a resend, and Tunde's reply.

![Ada sends "the gate is on the left" with her phone's id c1; it is stored as message 7 under a FOR UPDATE lock on the chat row and the ack is lost, so the phone sends it again; the second try finds (order, ada, c1) already stored and gets 7 back, so it is stored once; Tunde's "I'm outside" is message 8](../../../images/fl-chat-seq.svg)

## Step 5: rooms, on one server
<!-- bite: 945bc000-c274-4bc3-935a-8b6d159c892e -->

Each server keeps its connections grouped by order. In the threaded model every socket also gets a **writer**: sends can arrive from the handler thread, the heartbeat thread, and (part 2) the bus pump thread, and `simple-websocket`'s `send` is not something to call concurrently from three threads and hope. One pump thread per socket owns all sends; `deliver()` only enqueues (`app/chat/rooms.py`, the queue half grows teeth in part 2):

```python
class Rooms:
    def __init__(self):
        self._rooms: dict[int, set] = {}
        self._lock = threading.Lock()

    def join(self, order_id: int, writer):
        with self._lock:
            room = self._rooms.setdefault(order_id, set())
            room.add(writer)

        def leave() -> None:
            with self._lock:
                room.discard(writer)
                if not room:
                    self._rooms.pop(order_id, None)

        return leave

    def send(self, order_id: int, message: dict) -> None:
        with self._lock:
            writers = list(self._rooms.get(order_id, ()))
        for writer in writers:
            writer.deliver(message)
```

and `serve_chat` ties it together (`app/chat/socket.py`):

```python
def serve_chat(ws, writer, user_id: int, order_id: int, chat_repo, bus, leave, after: int = 0) -> None:
    bucket = TokenBucket(capacity=10, refill_per_second=5)
    refusals = 0
    last_pong = [time.monotonic()]
    stop_beat = threading.Event()

    def heartbeat():
        while not stop_beat.wait(30):
            if time.monotonic() - last_pong[0] > 60:
                writer.close(code=1008, reason="no pong")
                return
            writer.deliver({"type": "ping"})

    beat_thread = threading.Thread(target=heartbeat, daemon=True, name=f"beat-{user_id}")
    beat_thread.start()

    try:
        for message in chat_repo.history(order_id, after, 50):
            writer.deliver({"type": "message", **message})

        while True:
            raw = ws.receive()
            if raw is None:
                break
            if len(raw.encode()) > MAX_FRAME_BYTES:      # 16 * 1024, manual (Step 3)
                writer.close(code=1009, reason="message too big")
                return
            try:
                parsed = CLIENT_ADAPTER.validate_json(raw)
            except ValidationError:
                writer.deliver({"type": "error", "code": "bad-message",
                                "message": "That message didn't match the protocol."})
                continue
            if isinstance(parsed, PongMessage):
                last_pong[0] = time.monotonic()
                continue
            if isinstance(parsed, HistoryRequest):
                for message in chat_repo.history(order_id, parsed.after, 50):
                    writer.deliver({"type": "message", **message})
                continue

            result = chat_repo.store(order_id, user_id, parsed.client_id, parsed.body)
            if result["kind"] == "no-chat":
                writer.close(code=1008, reason="no chat for this order")
                return
            writer.deliver({"type": "ack", "clientId": parsed.client_id,
                            "seq": result["message"]["seq"]})
            if result["kind"] == "stored":
                rooms.send(order_id, {"type": "message", **result["message"]})
    finally:
        stop_beat.set()
        leave()
```

A connection starts with history, like the kitchen stream starts with a snapshot: up to 50 messages after the number the phone already has. A repeat is acked but not sent to the room again. (The send-side token bucket shown here is introduced in full in part 2 Step 4; the constructor line is placed now so the handler doesn't change shape later — bucket, refusals and all.)

## Step 6: noticing dead phones — application ping/pong
<!-- bite: 3f6de65b-4fb6-4b03-ad10-3f0d3ee9deaa -->

When Tunde's signal drops, his phone doesn't say goodbye. The TCP connection just goes quiet, and our server can keep the socket, and its room entry, for a long time. Mobile networks also drop connections that are idle for a while, often after a minute or less.

So, honestly about the tooling (verified in scratch, not assumed): `simple-websocket`'s socket object exposes **no `ping()`** — the method list is `accept/close/handshake/receive/send` and friends — and protocol-level ping frames, where the library answers them at all, are invisible to our code, so they can't tell *us* whether the app is alive. This subject therefore uses **application-level** heartbeat, in the protocol itself, exactly as the FastAPI sibling was driven to do: the heartbeat thread in Step 5 sends `{"type": "ping"}` every 30 seconds per connection, tracks last-pong time (updated by the handler loop when a `pong` message arrives), and closes sockets silent for over 60 seconds with `1008`. Closing from the heartbeat thread also unblocks the handler's `receive()`, which then returns `None` and unwinds into the same `finally`. A live phone answers `{"type": "pong"}` — a line of app code on its side. The ping also keeps the connection from looking idle, the job the heartbeat did for the kitchen stream. The loop's stop event is set in `serve_chat`'s `finally`, alongside leaving the room: every resource this connection opened is closed in the same place.

## The Python in this lesson
<!-- bite: c927d192-ddf0-4aab-b4a4-3266483b1dc3 -->

1. **`@sock.route("/chat")`**: flask-sock's route on a `Sock(app)` built in the composition root. The handler receives a live socket *after* the handshake — the upgrade is not a checkable act the way Starlette's `accept()` is, which is why refusals here are "closed before any message" rather than a chosen HTTP status.
2. **`ws.close(1008, ...)` before serving**: The refusal spelling. What the client observes (clean 1008 in the full walk, abnormal close in the minimal probe) depends on timing around the completed handshake — test for *refused*, not for the code.
3. **`TypeAdapter(ClientMessage).validate_json(raw)`**: Discriminated-union validation in pydantic v2. The annotated alias has no `model_validate_json` of its own (scratch: `AttributeError` from `typing`); the adapter, built once, is the validator.
4. **`ws.receive()` blocking in the handler thread**: The flask-sock model in one line — the handler *is* the loop, on its request thread, for the socket's whole life. Everything the handler calls must be thread-safe because heartbeat and (part 2) bus threads share the socket's writer beside it.
5. **`writer.deliver(...)`, never `ws.send` directly**: Sends from three threads converge on one pump thread. The handler thread, heartbeat thread and bus pump all enqueue; only the writer's pump touches the socket.

## Your project so far
<!-- bite: ac68ac3b-9f19-4e02-86fa-39fe3b4093bc -->

```text
mama-put/
├── migrations/
│   └── 018_riders_and_chat.sql   ← NEW: rider role, orders.rider_id, chats, chat_messages
├── openapi.json                  ← regenerated: 56 operations (rider + chat-ticket routes)
└── app/
    ├── main.py                   ← Sock(app) in the factory; socket registry; atexit close-all (part 2)
    ├── auth/
    │   ├── tokens.py             ← Role literal gains "rider"
    │   └── policy.py             ← chat:join handled case; rider granted empty set
    ├── orders/
    │   ├── pg_repository.py      ← rider_id in selects; set_rider creates the chats row
    │   └── routes.py             ← POST /orders/<id>/rider behind order:list-all
    └── chat/
        ├── protocol.py           ← NEW: discriminated union + CLIENT_ADAPTER
        ├── pg_repository.py      ← NEW: store (FOR UPDATE + dedupe) / history; in-memory fake
        ├── rooms.py              ← NEW: Rooms, SocketWriter (locked pump), SocketRegistry + caps
        ├── socket.py             ← NEW: serve_chat — history, typed loop, heartbeat, bucket hook
        └── routes.py             ← NEW: POST /chat-tickets; register_chat_socket (checks, then serve)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 228a436c-6d2a-4598-8da8-30d16a2fe8e0 -->

1. **Assuming a pre-upgrade refusal.** flask-sock completes the handshake before your handler runs (verified). A "403 before upgrade" design silently becomes "closed after connect" — test the real behaviour, assert refusal, not a status.
2. **Calling `validate_json` on the union alias.** It doesn't exist; the `TypeAdapter` does. The failure looks like random disconnects, which is the worst kind.
3. **No frame limit because the library "must" have one.** simple-websocket handed a 200 KB frame straight through in scratch. The 16 KB check is manual, before parsing.
4. **Sending from whichever thread has news.** Handler, heartbeat and bus threads calling `ws.send` concurrently corrupt each other's frames. One writer pump per socket owns the wire.
5. **Forgetting `"rider"` in the Python `Role` literal.** The database accepts it, `load_current_user` builds `AuthUser(role="rider")`, pydantic refuses, and every rider request 500s. Scratch caught it in one login; the model and the constraint move together.
6. **Letting a bad frame kill the connection.** Protocol errors get an error frame and the loop continues; only oversized frames and dead sockets close. A buggy app build shouldn't hang up on riders.

## Check your understanding
<!-- bite: 373632fb-95e3-475c-82f7-836fc3e2a6e9 -->

Try each one before you open the answer.

1. <!-- q: mcq id="39fc3802" -->
   A client connects with a bad ticket. In flask-sock, what does it actually observe?

   - [x] The handshake completed, then the socket closed before any message — a refused connection (observed as 1008 in the full walk; the minimal probe saw an abnormal close, so assert refusal, not the code)
   - [ ] An HTTP 401 with a problem+json body
   - [ ] A 403 rejected handshake, Starlette-style
   - [ ] A `bad-message` error frame, then an open socket

   <details><summary>Answer</summary>

   flask-sock/simple-websocket finishes the upgrade before invoking the handler (verified live), so pre-serving checks can only close immediately. The client-visible contract is "closed before any message"; the exact close presentation varies with timing and client library.

   </details>

2. <!-- q: open id="2b011e5c" -->
   Ada's send is stored as seq 7 but the ack dies in a tunnel. Her phone resends with the same `client_id`. Walk the server side, naming the lock and the unique key that each do their half.

   <details><summary>Answer</summary>

   `store` locks the `chats` row `FOR UPDATE` (so numbering is serial), finds `(order, ada, client_id)` already present via the unique key, and returns the original message as `repeat`: the handler acks seq 7 and does *not* broadcast again. The lock guarantees the resend's lookup-and-insert can't interleave with a concurrent store; the unique key is what makes "already stored" recognisable at all — idempotency-key thinking, per message.

   </details>

3. <!-- q: exact id="59635dd8" answer="1009" -->
   simple-websocket imposes no frame-size limit (a 200 KB frame arrived whole in scratch). Our handler closes oversized frames itself. With which close code?

   <details><summary>Answer</summary>

   1009 ("message too big"): the handler checks `len(raw.encode()) > 16 * 1024` before parsing and closes with 1009 — the manual check the library doesn't provide, using the code whose meaning every WebSocket client already understands.

   </details>

4. <!-- q: mcq id="70ef5399" -->
   Why flask-sock over flask-sockets/gevent, in this subject?

   - [x] flask-sock keeps the threaded sync model — same gunicorn threads, same blocking psycopg/httpx/redis calls — while gevent would transplant the server model and force a re-audit of every blocking call
   - [ ] flask-sock is faster than gevent
   - [ ] gevent cannot run under gunicorn
   - [ ] flask-sock supports async handlers

   <details><summary>Answer</summary>

   The subject's entire verified stack is sync and threaded. flask-sock's blocking handler threads fit it unchanged; gevent changes the concurrency model everywhere, not just at the socket — a transplant, not an upgrade.

   </details>

5. <!-- q: open id="78e16471" -->
   Tunde's phone dies in a tunnel without closing. Which mechanism notices, how long does it take, and what does noticing do to the handler thread blocked in `receive()`?

   <details><summary>Answer</summary>

   The per-socket heartbeat thread: it sends `{"type": "ping"}` every 30 s and watches `last_pong`; after 60 s without a `pong` it closes the writer with 1008. Closing the underlying socket unblocks the handler's `receive()` (returns `None`), which unwinds into the same `finally` that leaves the room and unregisters the writer.

   </details>

6. <!-- q: mcq id="ea69ae14" -->
   The socket route has no `@swag_from` and doesn't move the contract pin. What guards its existence and safety instead?

   - [x] Tests: real-socket walks (refusals, resend, oversized) plus a url_map audit that classifies sock endpoints explicitly — they appear in `app.url_map` without the login markers the HTTP audit expects
   - [ ] flasgger generates a stub for it
   - [ ] The WSGI idempotency middleware
   - [ ] Nothing; socket routes are exempt by design

   <details><summary>Answer</summary>

   Generated docs can't guard what they don't describe, so the audit and the socket tests carry it: inspect `url_map` for sock endpoints and assert they're exactly the intended set, and walk real connections for refusal/eplogue behaviour.

   </details>

## Practice
<!-- bite: 6483a0ad-5606-4dbc-9dcd-c4d038c9771c -->

1. Against a threaded dev server (or the scratch `make_server` walk): connect with no ticket and with a bad Origin, and record exactly what your client observes in each case — then write the test asserting *that*.
2. Send the same `clientId` twice with a pause, and a second message from the other party in between; confirm seqs 7-then-7-ack and 8, with one broadcast of the first.

**Done when** bad ticket and bad Origin both refuse before any message (asserted against a real socket client), a resend acks the original seq with no duplicate stored or broadcast, a 20 KB frame closes 1009, a non-JSON frame gets `bad-message` and the socket survives, and a silent phone is closed by the heartbeat within ~60s.

## Before moving on
<!-- bite: d2e9f99e-4525-41e2-9480-ba1b1a67304b -->

Ada and Tunde can talk — on one server. The moment Mama runs two web copies, Tunde's messages land on a server Ada isn't connected to, slow phones accumulate frames in memory, fast phones flood, and a deploy drops every socket at once.

**Next:** [[backend/frameworks/flask/05-what-real-products-need/051-websockets-2|WebSockets 2: Many Servers, Slow Phones and Missed Messages]]. A Redis channel per chat, gap-fill by seq, bounded per-socket queues with counted pending bytes, send limits, and polite 1001 closing.

## Related
<!-- bite: 8ffb035a-cff6-4eb8-a672-f8ff68d6bac6 -->

- [[backend/frameworks/flask/05-what-real-products-need/049-real-time-2|Previous: Real-time Updates 2]]
- [[backend/frameworks/flask/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]] — the `FOR UPDATE` lock that numbers the chat

## About this lesson
<!-- bite: 6515ebb5-2e10-42c0-a574-04d7a9b8091b -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/050-websockets-1|WebSockets 1]] in Flask idiom (flask-sock chosen aloud over flask-sockets/gevent for keeping the threaded sync model; handshake-before-handler and immediate-close refusal verified against a live server with a real `websockets` client — clean 1008 in the full walk, abnormal close in the minimal probe, both taught; no `ws.ping()` and no frame limit in simple-websocket, both verified, filled by application ping/pong and the manual 16 KB check; `TypeAdapter` for the discriminated union and the `"rider"` role-literal catch both found by scratch), and not run as a whole. Verified in scratch while writing: ticket/Origin refusals close before any message, send→ack→broadcast and resend-same-seq over a live socket pair, history gap-fill, typing relay shape, bad-message error frame with the socket surviving, and a 20 KB frame closing 1009. Scratch ran on locally-present `postgres:16-alpine` + `redis:7-alpine`; lessons pin `postgres:17` / `redis:7` (official runs queued in LIVE-RUNS). Migration added: `018_riders_and_chat.sql`. Contract pin 54 → 56 (rider + chat-ticket routes; the socket route is undocumented by design).
- **Level:** Advanced. Lesson 50, part 1 of 2 on WebSockets, in [[backend/frameworks/flask/index|Flask]]. Covers choosing flask-sock for the threaded model, rider assignment and the `chat:join` policy, one-use chat tickets, handler-entry checks with honestly-verified refusal behaviour, a discriminated-union protocol validated through a `TypeAdapter`, FOR UPDATE numbering with client-id dedupe, one-sender writer pumps and rooms, and application-level ping/pong for dead phones.
