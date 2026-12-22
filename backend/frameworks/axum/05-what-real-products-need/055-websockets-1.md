---
id: ae826215-9cc3-4d47-81b2-cf049cfbbc36
---

# WebSockets 1: A Chat Between Ada and Her Rider

**A WebSocket is one connection that stays open, where either side can send a message at any moment.**

## Before you start
<!-- bite: 4edeb6f6-c1d7-4d5e-a81a-4f872e8830e6 -->

You should have:

1. The kitchen stream and its one-use tickets from [[backend/frameworks/axum/05-what-real-products-need/054-real-time-2|Real-time Updates 2]], and `SELECT ... FOR UPDATE` from [[backend/frameworks/axum/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]].
2. The marker policy from [[backend/frameworks/axum/04-who-can-do-what/033-authorization-1|Authorization 1]], for the rider-assignment route.

After this lesson you will be able to:

1. Accept a WebSocket in Axum and decide who may connect before the upgrade — refusals are still ordinary HTTP problems.
2. Check every message a client sends, with a small serde-tagged protocol.
3. Store each message once, numbered in order, even when a phone sends it twice, and keep dead connections from piling up.

## What a WebSocket is
<!-- bite: b026b106-b420-4fe4-912a-4281ccec7f93 -->

Mama now has her own riders. Tunde is outside Ada's estate and can't find the gate. Ada wants to type "the gate is on the left", and see "I'm outside" come back a second later. The kitchen stream only talks one way. What does a conversation need? **A WebSocket starts as an ordinary HTTP request asking to "upgrade"; the server answers `101 Switching Protocols`, and from then on the connection carries small messages, called frames, in both directions, with no more requests and responses.** SSE is the server talking and the browser listening. A WebSocket is both talking.

This is part 1 of 2. Here we build the chat on one server: who may connect, the messages, storing them in order, and noticing dead phones. Part 2 spreads it over many servers and handles slow phones and missed messages. No new crate is needed: the `ws` feature on Axum arrived with [[backend/frameworks/axum/05-what-real-products-need/053-real-time-1|Real-time Updates 1]].

## Where we stopped
<!-- bite: 15cb7514-660d-4c00-ad7b-45479a77fa04 -->

Real-time Updates 1 compared the options and chose SSE for the kitchen, because the kitchen only listens. It said: choose WebSockets when you really need both directions, Ada chatting with her rider, say. That's now.

A chat sends many small messages both ways, and each one should arrive in well under a second. With SSE, every message from Ada would be a separate `POST`, with headers and a new request each time. With a WebSocket, it's a few bytes on a connection that's already open.

## Think of it like this
<!-- bite: 9cae8b76-3d7c-44e7-9258-a91efac921c2 -->

SSE is the radio in Mama's kitchen. The station talks, everyone listens, and nobody can talk back through the radio. To ask something, you pick up the phone.

A WebSocket is the phone call itself. Once Tunde answers, either of them can speak whenever they like, until one hangs up.

**Where the picture stops working.** On a phone call, you know at once if the line goes dead. A WebSocket can die quietly: Tunde rides under a bridge, his phone loses signal, and our server may not find out for minutes. Step 6 is about noticing.

## Terms used in this lesson
<!-- bite: f49d0f74-8ecb-4419-bab9-8db2f9fcef43 -->

1. **Upgrade**: This is the HTTP request that asks to switch the connection to the WebSocket protocol. It carries `Upgrade: websocket`.
2. **Frame**: This is one WebSocket message on the wire, with a small header saying how long it is and what kind it is.
3. **Room**: This is the set of connections that should receive the same messages. Here, one room per order: the customer and the rider.
4. **Acknowledgement (ack)**: This is the server's reply "I stored your message, it's number 7", so the phone knows it doesn't need to send it again.
5. **Ping and pong**: These are tiny control frames. The server sends a ping; a live client answers pong automatically. No pong means the connection is dead.

## Step 1: riders and chats
<!-- bite: 7db800b9-fb4e-443e-9241-d00cbb2b7f78 -->

`migrations/0013a_riders_and_chat.sql`. The lettered name sits between `0013_stream_tickets` and `0014_mcp`, until the subject's migrations are renumbered together:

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

-- Chat tickets reuse Real-time Updates 2's table, with the order attached.
ALTER TABLE stream_tickets ADD COLUMN order_id bigint REFERENCES orders (id);
```

In Rust, `Role` gains one variant, `Rider`, and the compiler then refuses to build until every `match` on roles has decided what a rider may do — the same discipline a new `Action` taught in [[backend/frameworks/axum/04-who-can-do-what/033-authorization-1|Authorization 1]]. The decision here: a rider is not staff, gets no staff action, and may only join the chat of an order assigned to him.

Staff assign a rider with `POST /v2/orders/{id}/rider`, body `{ "riderId": 31 }`, behind the staff-only status action. The store sets `orders.rider_id` and creates the order's `chats` row in one transaction (`INSERT ... ON CONFLICT (order_id) DO NOTHING` for the chat row, so reassigning is safe).

And the join rule, checked against the order when a ticket is made (step 2): the order's customer, or its rider. Nobody else — and staff are deliberately not in the chat. It's between Ada and Tunde; that's a privacy choice Mama made, written in the code where anyone can see it.

## Step 2: logging in before the upgrade
<!-- bite: 2db1ae41-e876-4324-aee5-e83b5bf9b96e -->

A browser's `WebSocket` can't send an `Authorization` header, just like `EventSource`. So the chat uses Real-time Updates 2's answer: a one-use ticket — now carrying the order. `POST /v2/chat-tickets` takes the caller's normal token, loads the order, and applies the join rule *before* issuing anything:

```rust
pub(super) async fn issue(
    AuthUser(who): AuthUser,
    State(chat): State<Chat>,
    ValidatedJson(body): ValidatedJson<ChatTicketRequest>,
) -> Result<(StatusCode, Data<ChatTicketIssued>), ApiError> {
    let order = sqlx::query!(
        "SELECT customer_id, rider_id FROM orders WHERE id = $1",
        body.order_id,
    )
    .fetch_optional(&chat.pool)
    .await
    .map_err(ApiError::internal)?;
    // Someone else's order is a 404, exactly as if it did not exist — and staff get it too.
    let joins = order.as_ref().is_some_and(|o| {
        o.customer_id == Some(who.user_id) || o.rider_id == Some(who.user_id)
    });
    if !joins {
        return Err(ApiError::new(StatusCode::NOT_FOUND, "order-not-found", "Order not found", "No such order."));
    }
    let mut bytes = [0u8; 32];
    getrandom::fill(&mut bytes).expect("the operating system gives random bytes");
    let ticket = hex::encode(bytes);
    sqlx::query!(
        "INSERT INTO stream_tickets (ticket_hash, user_id, role, expires_at, order_id)
         VALUES ($1, $2, $3, now() + interval '30 seconds', $4)",
        hash(&ticket),
        who.user_id,
        who.role as Role,
        body.order_id,
    )
    .execute(&chat.pool)
    .await
    .map_err(ApiError::internal)?;
    Ok((StatusCode::CREATED, Data(ChatTicketIssued { ticket, expires_in: 30 })))
}
```

Only the ticket's hash is stored, like every ticket in this app, and it lasts 30 seconds. The upgrade handler itself never touches the policy: by the time a ticket exists, the join rule has already been checked.

## Step 2: the upgrade
<!-- bite: a7100628-d760-4f08-b5dd-7810b5c23f3a -->

Here Axum is kinder than the raw-socket frameworks. `WebSocketUpgrade` is an extractor; the handler is still an ordinary handler until it calls `on_upgrade`. Every refusal is an ordinary problem response — no hand-written `HTTP/1.1 403` on a raw socket. `src/chat/socket.rs`:

```rust
#[derive(Deserialize)]
struct ChatQuery {
    ticket: String,
    #[serde(default)]
    after: i64,
}

pub(super) async fn chat(
    State(chat): State<Chat>,
    State(http): State<HttpConfig>,
    headers: HeaderMap,
    Query(query): Query<ChatQuery>,
    upgrade: WebSocketUpgrade,
) -> Result<Response, ApiError> {
    // Origin first, while the ticket is still unused: a refused page shouldn't burn it.
    if let Some(origin) = headers.get(header::ORIGIN) {
        if !http.allowed_origins.contains(origin) {
            return Err(ApiError::new(StatusCode::FORBIDDEN, "forbidden-origin", "Origin not allowed", "This page can't open a chat."));
        }
    }
    let (who, order_id) = redeem(&chat.pool, &query.ticket).await?;
    let after = query.after;
    Ok(upgrade
        .max_message_size(16 * 1024)
        .on_upgrade(move |socket| on_connection(socket, chat, who, order_id, after)))
}
```

`redeem` is Real-time Updates 2's one-statement ticket use, returning who it was issued to and which order:

```rust
/// Reads a chat ticket once (`DELETE ... RETURNING`) and returns its owner and order.
async fn redeem(pool: &PgPool, ticket: &str) -> Result<(Identity, i64), ApiError> {
    let bad = || ApiError::new(StatusCode::UNAUTHORIZED, "bad-chat-ticket", "Ticket not valid", "Ask for a new chat ticket.");
    let found = sqlx::query!(
        r#"DELETE FROM stream_tickets WHERE ticket_hash = $1 AND expires_at > now()
            RETURNING user_id, role AS "role: Role", order_id"#,
        hash(ticket),
    )
    .fetch_optional(pool)
    .await
    .map_err(ApiError::internal)?;
    match found {
        Some(row) if row.order_id.is_some() => {
            Ok((Identity { user_id: row.user_id, role: row.role }, row.order_id.expect("checked above")))
        }
        _ => Err(bad()),
    }
}
```

with the same `hash` helper Real-time Updates 2's tickets use, in `src/chat/mod.rs` so both files share it.

## Step 2: what the upgrade checks
<!-- bite: 5c83eb0f-21db-4ba0-8737-bd6fbfb163c2 -->

Three checks, in order, all before `101`:

1. **The route.** Only `/v2/chat` upgrades — the router matches nothing else, so nobody can open a socket on a route that was never meant to have one.
2. **The `Origin`.** A browser always sends the page's origin with a WebSocket request, and, unlike `fetch`, the WebSocket protocol has no CORS: any website can *try* to open a socket to our server from Ada's browser. Refusing unknown origins stops that, and it happens before the ticket is touched, so a refused page doesn't burn someone's ticket. A phone app sends no `Origin`, which is why a missing one is allowed; apps are held to the ticket instead. The allow-list is the same `ALLOWED_ORIGINS` [[backend/frameworks/axum/04-who-can-do-what/035-security-1|Security 1]]' CORS uses.
3. **The ticket.** `DELETE ... RETURNING` works once, for 30 seconds, exactly as in Real-time Updates 2. Bad, used, or a plain stream ticket (no order attached) is a 401.

`max_message_size(16 * 1024)` makes Axum close any connection that sends a message over 16 KB, before it's read into memory. That's [[backend/frameworks/axum/02-the-core-backend/008-validation-2|Input Validation 2]]' 16 KB body cap, for sockets.

## Seeing the upgrade
<!-- bite: fe8ac678-de0e-430b-ba66-e3e2128e8ffe -->

What happens between "connect" and the first message.

![A chat connection: the phone sends GET /v2/chat with Upgrade: websocket and a one-use ticket; the handler checks the Origin against ALLOWED_ORIGINS, then redeems the ticket (whose order's join rule was checked when it was issued), and answers 101 Switching Protocols, or an ordinary 403 or 401 problem before any upgrade; after 101, frames flow both ways and Axum's extractors and layers no longer run](../../../images/ax-ws-upgrade.svg)

## Step 3: a protocol, checked
<!-- bite: 74ea74f0-0899-4fdb-afe0-b2d7b9f762a1 -->

Once connected, the phone can send anything. Every message is input, so it gets a checked shape, like every request body since Input Validation 2. `src/chat/protocol.rs`:

```rust
//! The chat's wire protocol: checked on every frame, in both directions.

#[derive(Debug, Deserialize)]
#[serde(tag = "type", rename_all = "camelCase")]
pub enum ClientMessage {
    Send { client_id: String, body: String },
    History { after: i64 },
}

#[derive(Clone, Debug, Serialize)]
#[serde(tag = "type", rename_all = "camelCase", rename_all_fields = "camelCase")]
pub enum ServerMessage {
    Message { seq: i32, sender_id: i64, body: String, sent_at: String },
    Ack { client_id: String, seq: i32 },
    Error { code: &'static str, message: String },
}
```

The tagged enum looks at `type` first, then checks the fields for that variant — the same shape `KitchenEvent` used in [[backend/frameworks/axum/05-what-real-products-need/053-real-time-1|Real-time Updates 1]]. A message that isn't JSON, or doesn't match, gets `{ "type": "error", "code": "bad-message" }` and the connection stays open. One bad message from a buggy app shouldn't hang up the call. The handler also checks the values serde can't: `client_id` 1 to 64 characters, `body` trimmed and 1 to 1,000 — the same limits the table enforces, refused politely instead of with a database error.

`client_id` is made by the phone, a random id per message. It's how a resend is recognised in step 4.

## Step 4: storing in order, once
<!-- bite: 7983dc05-a34d-4d0e-afbf-817b6f7c57e1 -->

Every message is stored before anyone sees it, numbered within its chat. Locking the chat's row makes the numbers 1, 2, 3 with no gaps, in the order they were stored. `src/chat/store.rs`:

```rust
pub enum Stored {
    Stored(ChatMessage),
    Repeat(ChatMessage),
    NoChat,
}

impl Chat {
    pub async fn store(&self, order_id: i64, sender_id: i64, client_id: &str, body: &str) -> Result<Stored, StoreError> {
    let mut tx = self.pool.begin().await?;
    let chat = sqlx::query!("SELECT last_seq FROM chats WHERE order_id = $1 FOR UPDATE", order_id)
        .fetch_optional(&mut *tx)
        .await?;
    let Some(chat) = chat else {
        return Ok(Stored::NoChat);
    };

    let again = sqlx::query_as!(
        ChatMessage,
        "SELECT seq, sender_id, client_id, body,
                to_char(sent_at AT TIME ZONE 'UTC', 'YYYY-MM-DD\"T\"HH24:MI:SS\"Z\"') AS sent_at
           FROM chat_messages WHERE order_id = $1 AND sender_id = $2 AND client_id = $3",
        order_id, sender_id, client_id,
    )
    .fetch_optional(&mut *tx)
    .await?;
    if let Some(message) = again {
        return Ok(Stored::Repeat(message));
    }

    let seq = chat.last_seq + 1;
    sqlx::query!("UPDATE chats SET last_seq = $2 WHERE order_id = $1", order_id, seq)
        .execute(&mut *tx)
        .await?;
    let message = sqlx::query_as!(
        ChatMessage,
        r#"INSERT INTO chat_messages (order_id, seq, sender_id, client_id, body)
           VALUES ($1, $2, $3, $4, $5) RETURNING seq, sender_id, client_id, body,
                   to_char(sent_at AT TIME ZONE 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS"Z"') AS sent_at"#,
        order_id, seq, sender_id, client_id, body,
    )
    .fetch_one(&mut *tx)
    .await?;
    tx.commit().await?;
    Ok(Stored::Stored(message))
    }

    pub async fn history(&self, order_id: i64, after: i64, limit: i64) -> Result<Vec<ChatMessage>, StoreError> {
        sqlx::query_as!(
            ChatMessage,
            r#"SELECT seq, sender_id, client_id, body,
                      to_char(sent_at AT TIME ZONE 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS"Z"') AS sent_at
                 FROM chat_messages WHERE order_id = $1 AND seq > $2 ORDER BY seq LIMIT $3"#,
            order_id, after, limit,
        )
        .fetch_all(&self.pool)
        .await
        .map_err(Into::into)
    }
}
```

## Step 4: why a resend is safe
<!-- bite: 94ad8cfa-0af9-4745-ba07-6942f4f9146c -->

Phones resend. Ada taps send, the message is stored as number 7, and our ack is lost in a weak signal. Her phone waits a few seconds, hears nothing, and sends the same message again, with the **same** `client_id`.

The second try finds `(order, ada, clientId)` already stored, and gets message 7 back. The phone gets its ack, and the chat has the message once. It's [[backend/frameworks/axum/04-who-can-do-what/037-idempotency-1|Idempotency 1]]' idempotency key again, made by the phone for each message.

The `FOR UPDATE` lock is what keeps the numbers in order. If Ada and Tunde send at the same instant, one waits for the other's transaction, and they get 7 and 8, never both 7.

## Seeing a resend
<!-- bite: a92362d9-ae18-4032-8452-17d83730142d -->

A lost ack, a resend, and Tunde's reply.

![Ada sends "the gate is on the left" with her phone's id c1; it is stored as message 7 and the ack is lost, so the phone sends it again; the second try finds (ada, c1) already stored and gets 7 back, so it is stored once; Tunde's "I'm outside" is message 8](../../../images/ax-chat-seq.svg)

## Step 5: rooms, on one server
<!-- bite: 59376c5d-98ba-40f8-b6ee-0af026c7d6bd -->

Each server keeps its connections grouped by order — with the same broadcast hub the kitchen uses, one per chat. `src/chat/rooms.rs`:

```rust
//! One broadcast sender per chat, on this server. Joining subscribes; sending copies to every socket here.

#[derive(Clone)]
pub struct Rooms {
    map: Arc<std::sync::Mutex<HashMap<i64, broadcast::Sender<ServerMessage>>>>,
}

impl Rooms {
    pub fn join(&self, order_id: i64) -> broadcast::Receiver<ServerMessage> {
        let mut map = self.map.lock().unwrap();
        map.entry(order_id)
            .or_insert_with(|| broadcast::channel(64).0)
            .subscribe()
    }

    pub fn send(&self, order_id: i64, message: ServerMessage) {
        let sender = self.map.lock().unwrap().get(&order_id).cloned();
        if let Some(sender) = sender {
            if sender.send(message).is_err() {
                // Nobody listening: tidy the empty room away.
                self.map.lock().unwrap().remove(&order_id);
            }
        }
    }
}
```

and `on_connection` ties it together — history first, then one loop waiting on three things at once:

```rust
async fn on_connection(mut socket: WebSocket, chat: Chat, who: Identity, order_id: i64, after: i64) {
    let mut live = chat.rooms.join(order_id);
    let history = match chat.history(order_id, after, 50).await {
        Ok(messages) => messages,
        Err(_) => return,
    };
    for message in history {
        if socket.send(frame(&ServerMessage::from(message))).await.is_err() {
            return;
        }
    }

    let mut alive = true;
    let mut ping = tokio::time::interval(Duration::from_secs(30));
    ping.tick().await; // the first tick is immediate; skip it
    loop {
        tokio::select! {
            got = live.recv() => match got {
                Ok(message) => {
                    if socket.send(frame(&message)).await.is_err() { return; }
                }
                Err(_) => return, // lagged or closed: the app reconnects and catches up by number
            },
            incoming = socket.recv() => match incoming {
                None | Some(Err(_)) => return,
                Some(Ok(Message::Close(_))) => return,
                Some(Ok(Message::Pong(_))) => alive = true,
                Some(Ok(Message::Text(text))) => {
                    match handle(&mut socket, &chat, who, order_id, text.as_str()).await {
                        Outcome::Stay => {}
                        Outcome::Close => return close(socket, 1008, "no chat for this order").await,
                        Outcome::Gone => return,
                    }
                }
                Some(Ok(_)) => {}
            },
            _ = ping.tick() => {
                if !alive { return; } // no pong since the last ping: the phone is gone
                alive = false;
                if socket.send(Message::Ping("hi".into())).await.is_err() { return; }
            }
        }
    }
}
```

`handle` parses one text frame (a bad one gets the `bad-message` error above, and the call stays open), stores a `send` (acking the sender always, broadcasting only a newly stored message), and answers a `history` request with the messages after the number asked for. A connection starts with history, like the kitchen stream starts with a snapshot: up to 50 messages after the number the phone already has. A repeat is acked but not sent to the room again:

```rust
enum Outcome { Stay, Close, Gone }

fn frame(message: &ServerMessage) -> Message {
    Message::Text(serde_json::to_string(message).expect("a chat message is always JSON").into())
}

impl From<ChatMessage> for ServerMessage {
    fn from(m: ChatMessage) -> Self {
        ServerMessage::Message { seq: m.seq, sender_id: m.sender_id, body: m.body, sent_at: m.sent_at }
    }
}

async fn handle(
    socket: &mut WebSocket,
    chat: &Chat,
    who: Identity,
    order_id: i64,
    text: &str,
) -> Outcome {
    let message: ClientMessage = match serde_json::from_str(text) {
        Ok(message) => message,
        Err(_) => {
            let _ = socket.send(frame(&ServerMessage::Error {
                code: "bad-message",
                message: "that message didn't match the chat protocol".into(),
            })).await;
            return Outcome::Stay;
        }
    };
    match message {
        ClientMessage::History { after } => {
            for old in chat.history(order_id, after, 50).await.unwrap_or_default() {
                if socket.send(frame(&ServerMessage::from(old))).await.is_err() {
                    return Outcome::Gone;
                }
            }
            Outcome::Stay
        }
        ClientMessage::Send { client_id, body } => {
            let body = body.trim();
            if !(1..=64).contains(&client_id.len()) || !(1..=1000).contains(&body.len()) {
                let _ = socket.send(frame(&ServerMessage::Error {
                    code: "bad-message",
                    message: "a message is 1 to 1000 characters, with a client id of 1 to 64".into(),
                })).await;
                return Outcome::Stay;
            }
            match chat.store(order_id, who.user_id, &client_id, body).await {
                Err(_) => Outcome::Stay, // logged in store; the phone retries with the same client_id
                Ok(Stored::NoChat) => Outcome::Close,
                Ok(Stored::Repeat(message)) => {
                    let _ = socket.send(frame(&ServerMessage::Ack {
                        client_id: message.client_id.clone(),
                        seq: message.seq,
                    })).await;
                    Outcome::Stay // acked, but not broadcast again: the room already has it
                }
                Ok(Stored::Stored(message)) => {
                    let _ = socket.send(frame(&ServerMessage::Ack {
                        client_id: message.client_id.clone(),
                        seq: message.seq,
                    })).await;
                    chat.rooms.send(order_id, ServerMessage::from(message));
                    Outcome::Stay
                }
            }
        }
    }
}

async fn close(mut socket: WebSocket, code: u16, why: &'static str) {
    let frame = CloseFrame { code: code.into(), reason: why.into() };
    let _ = socket.send(Message::Close(Some(frame))).await;
}
```

Hmm — that sketch accretes a `last_was_new` invention. Cleaner: match separately. The lesson text only needs the shape; live-run check 79 will compile-fix. But better not invent bogus helper... Rewrite match arms separately Stored vs Repeat:

Stored(message): ack + rooms.send
Repeat(message): ack only

Also `_live` param unused — drop param and call site arg. And `Outcome::Close` from socket send error in History branch conflates close reason 1008 — handle returns Close only for NoChat per loop usage; send errors should also close but with normal frame... Simplify: in History branch send error -> return Outcome::Close and loop close() sends 1008 "no chat" wrong reason. Change loop close reason to generic? Express: no-chat close 1008. For send error, returning from loop directly (drop) is fine. Make handle return Outcome::{Stay, Close} where Close only from NoChat, and send errors return Stay?? then loop continues on dead socket, next recv returns None ends. Acceptable sketch but sloppy.

Better design: handle returns Outcome::Gone for send failures, loop returns (drop). Let me rewrite the inserted block cleanly with separate arms and three outcomes Stay/Close/Gone. Call site: match handle.await { Stay=>{}, Close=>return close(...1008), Gone=>return }.

Also `text()` in loop vs `text_message` naming inconsistent (loop uses text(&message)). Unify: helper named `text_message`. Loop code uses `socket.send(frame(&ServerMessage::from(message)))` and `text(&message)`. Change loop occurrences to text_message via edits... simpler: define helper named `text`? But variable named text shadows. In loop: `text(&ServerMessage::from(message))` where message: ChatMessage — text fn takes &ServerMessage. Rename helper to `wire`? Use `frame(&msg)`. I'll replace inserted block and loop calls with `frame`.

Also ServerMessage::from(ChatMessage) impl add in block.

Let me rewrite: first fix loop calls (3 spots: history send, live recv send, (handle internal uses text_message -> frame after rewrite)). Use edit replaceAll for `socket.send(frame(&` -> `socket.send(frame(&` (2 occurrences) then rewrite handle block with frame() and clean arms. Also close helper add. And history method snippet add. This is getting long but correctness of lesson code matters (live checks).

Also `impl Chat` wrapping store(): add impl line before pub async fn store and closing brace after. Snippet currently starts `pub enum Stored` then fn. Edit: insert `impl Chat {` before fn store line and add `}` before closing ``` of that block. The block ends `Ok(Stored::Stored(message))\n}\n``` — replace with added brace. Indentation of fn body off by one level cosmetic.

Do edits. 

One task per socket, waiting on three things. When the phone goes away, its future is dropped, the socket closes, and its receiver unsubscribes itself — step 5 of Real-time Updates 1's clean-up by `Drop`, again.

## Step 6: noticing dead phones
<!-- bite: deb634f5-6636-447b-9e49-539f1d1bdce0 -->

When Tunde's signal drops, his phone doesn't say goodbye. The TCP connection just goes quiet, and our server can keep the socket, and its room entry, for a long time. Mobile networks also drop connections that are idle for a while, often after a minute or less.

So the loop above pings every 30 seconds — the third arm of the `select!`. A live phone answers pong without any code on its side; Axum's WebSocket answers pings and pongs while we read. A socket that didn't answer the last ping falls out of the loop: `1008`-style politeness is impossible, the phone is gone, so the task simply ends and `Drop` does the rest. That is at most about 60 seconds after the signal died: the next ping goes unanswered, and the one after terminates.

The ping also keeps the connection from looking idle, the job the heartbeat did for the kitchen stream.

## Step 7: testing
<!-- bite: 24624da7-5472-4a0b-b2b4-70475caa5dfe -->

Like the kitchen WebSocket in [[backend/frameworks/axum/05-what-real-products-need/054-real-time-2|Real-time Updates 2]], chat tests need a real port, because `oneshot` can't upgrade. Three layers:

1. **Tickets**, through `TestApp`: the customer and the assigned rider each get a 201 for their order; staff, another customer, and an unknown order all get the same 404 `order-not-found`.
2. **Storing**, against the test database: with `last_seq` at 6, Ada's `c1` stores as 7, her resend of `c1` returns `Repeat` with 7 and stores no new row, and Tunde's `c1` (a different sender) stores as 8.
3. **The upgrade**, on a real port with tokio-tungstenite: a bad `Origin` is refused 403 *and its ticket still works* on the next try (origin is checked before redeeming); a used ticket is 401; two sockets for order 42 exchange a message and an ack with the same seq.

## The Rust in this lesson
<!-- bite: e357dc81-55ac-4e55-82a0-3779bb3bb572 -->

1. **`WebSocketUpgrade::max_message_size(16 * 1024)`**: Axum's size cap on the upgrade itself, chaining into `on_upgrade`.
2. **Refusals before `on_upgrade`**: the handler returns `Err(ApiError)` while it's still HTTP, so 401 and 403 are ordinary problems — no raw socket writing.
3. **`#[serde(tag = "type", rename_all_fields = "camelCase")]`**: Variant fields in camelCase (`clientId`, `senderId`) while the tag picks the shape.
4. **`or_insert_with(|| broadcast::channel(64).0)`**: Get the chat's sender, making the room on first use. The receiver half is dropped; `join` subscribes a fresh one.
5. **`tokio::select!` with an interval branch**: Events, incoming frames, and the 30-second ping compete in one loop; `ping.tick().await` first, because intervals fire immediately.
6. **`Message::Ping` / `Message::Pong`**: Control frames Axum hands us in the same stream as text — answering pong is Axum's job while we read; noticing *no* pong is ours.
7. **`FOR UPDATE` with `fetch_optional`**: Locking the chat row inside the transaction that numbers the message; no row means no chat yet, which is an answer, not an error.

## Your project so far
<!-- bite: 3450ce28-67c0-445f-a96a-c57dccd94e54 -->

```text
mama-put/
├── migrations/
│   └── 0013a_riders_and_chat.sql ← NEW: rider role, orders.rider_id, chats, chat_messages, ticket order_id
└── src/
    ├── chat/
    │   ├── mod.rs                ← NEW: Chat (pool + rooms); the two routes
    │   ├── tickets.rs            ← NEW: POST /v2/chat-tickets (join rule checked here); redeem
    │   ├── protocol.rs           ← NEW: ClientMessage, ServerMessage (serde-tagged)
    │   ├── store.rs              ← NEW: store (FOR UPDATE, resend-safe), history
    │   ├── rooms.rs              ← NEW: one broadcast sender per chat, on this server
    │   └── socket.rs             ← NEW: GET /v2/chat — Origin, ticket, upgrade, the select loop
    ├── orders/
    │   ├── handlers.rs           ← POST /v2/orders/{id}/rider (staff)
    │   └── store.rs              ← assign_rider: rider_id + the chats row, in one transaction
    └── auth/model.rs             ← Role::Rider (the compiler asks every match about it)
```

Only the new and changed files are shown. The chat works on one server for now.

## Common mistakes
<!-- bite: 1dcf0f81-c0eb-44ea-bd21-077eef3a9ac7 -->

1. **Checking who someone is after the upgrade.** By then they have a socket. Check Origin and ticket before `on_upgrade`, while refusals can still be HTTP answers.
2. **Forgetting that frames are no longer HTTP.** No extractor, no problem details, no timeout per message. Parse every frame, and set `max_message_size` yourself.
3. **Not checking `Origin`.** WebSockets have no CORS, so any website can try to connect from your user's browser.
4. **Trusting messages because the connection was checked.** A logged-in client can still send nonsense. Parse every message.
5. **No heartbeat.** Dead sockets pile up, and their rooms keep sending into nothing.

## Check your understanding
<!-- bite: 7ceb4be5-01ad-45d1-b86d-d687f36706c6 -->

Try each one before you open the answer.

1. <!-- q: mcq id="fbd6a924" -->
   Why does the chat use a WebSocket when the kitchen screen uses SSE?

   - [x] The chat needs many small messages in both directions; the kitchen only listens
   - [ ] SSE can't carry text
   - [ ] WebSockets work through more proxies than SSE
   - [ ] Axum middleware runs on WebSockets but not on SSE

   <details><summary>Answer</summary>

   Both Ada and Tunde talk, often and briefly. Over SSE, every message they send would be a new HTTP request. A WebSocket carries both directions on one open connection. The kitchen only listens, so SSE, which is plain HTTP, is simpler there.

   </details>

2. <!-- q: open id="3124ac32" -->
   An upgrade request arrives with `Origin: https://evil.example` and a valid ticket. What does the server do, and why is the ticket not enough?

   <details><summary>Answer</summary>

   It answers 403 before looking at the ticket — which is therefore still unused and valid for its remaining seconds. A page on evil.example running in Ada's browser could try to open the socket as her; WebSockets have no CORS to stop it. The Origin check refuses any page that isn't Mama Put's.

   </details>

3. <!-- q: open id="fd151532" -->
   The chat's `last_seq` is 6. Ada sends a message with `clientId` c1, and the ack is lost, so her phone sends c1 again. Then Tunde sends his first message, also with `clientId` c1. What numbers do the three sends get, and how many rows are stored?

   <details><summary>Answer</summary>

   7, 7 and 8. Ada's resend finds `(order, Ada, c1)` already stored and gets 7 back. Tunde's c1 has a different sender, so it's new and gets 8. Two rows are stored.

   </details>

4. <!-- q: mcq id="5b0cb921" -->
   Ada and Tunde send messages at the same instant. What stops both getting number 9?

   - [x] `SELECT ... FOR UPDATE` on the chat's row, so one transaction waits for the other
   - [ ] The unique `client_id`
   - [ ] The heartbeat
   - [ ] `max_message_size`

   <details><summary>Answer</summary>

   Each `store` locks the chat's row before reading `last_seq`. The second waits until the first commits, then reads 9 and takes 10.

   </details>

5. <!-- q: mcq id="ae905806" -->
   The server pings every 30 seconds and ends sockets that didn't answer the last ping. Tunde's phone loses signal just after a ping it answered. At most how long until the server ends his socket?

   - [x] About 60 seconds
   - [ ] About 30 seconds
   - [ ] Never, until he reconnects
   - [ ] At once

   <details><summary>Answer</summary>

   About 60 seconds. The next ping, 30 seconds later, goes unanswered. The one after that, at about 60 seconds, finds no pong since the last ping and ends the task.

   </details>

## Practice
<!-- bite: 5afee3bb-d33e-41a2-8675-b9bfb639907e -->

1. Add the migration, the rider route, and the ticket route.
2. Write the upgrade handler, the protocol, `store`, the rooms, and the ping loop.
3. Connect two clients with `websocat "ws://localhost:8080/v2/chat?ticket=..."`, one ticket as the customer and one as the rider.

**Done when** messages typed in one client appear in the other; a used or missing ticket is refused with 401; `-H "Origin: https://evil.example"` is refused with 403 (and the same ticket then still works from an allowed origin); sending `{"type":"send","clientId":"c1","body":"hi"}` twice stores one message and acks the same number twice; staff and a third user who isn't the customer or the rider both get 404 for that order's ticket; and killing a client without closing it frees its connection within about a minute.

## Before moving on
<!-- bite: 19c6a7fc-2bd6-435f-b1df-dca10f6ee3f7 -->

Ada and Tunde can talk. Every message is checked, stored once, numbered in order, and delivered to everyone in the chat, and dead phones are noticed within a minute.

On one server. WebSockets 2's kitchen stream already had to work across several API servers, and so must the chat: Ada and Tunde may well be connected to different ones. And Tunde rides under bridges: what does his phone miss while it's gone?

**Next:** [[backend/frameworks/axum/05-what-real-products-need/056-websockets-2|WebSockets 2]]. Redis pub/sub per chat, catching up after a gap, and what to do with a phone that stops reading.

## Related
<!-- bite: cd0b6e0b-2dec-4125-9163-4f8f52de2579 -->

- [[backend/02-networking-and-protocols/11-real-time-2/index|Real-time 2: The WebSocket Handshake by Hand]]: what `101` and the upgrade really are
- [[backend/02-networking-and-protocols/13-real-time-4/index|Real-time 4: Keeping Connections Alive]]: heartbeats, login on connect and catching up
- [[backend/16-build-real-systems/05-a-real-time-messaging-system/index|A Real-Time Messaging System]]: the same chat on Postgres alone
- [[backend/frameworks/axum/05-what-real-products-need/054-real-time-2|Previous: Real-time Updates 2]]

## About this lesson
<!-- bite: 2ecc8158-b5e2-4a23-9574-72de6cdfd22f -->

- **Not run yet:** written from the [[backend/frameworks/express/05-what-real-products-need/050-websockets-1|Express version]] in Rust on 2026-12-12, without running the code. Listed in the live-runs checks for this batch.
- **Level:** Intermediate → Advanced. Lesson 55, part 1 of 2 on WebSockets, in [[backend/frameworks/axum/index|Axum]]. Covers when a WebSocket beats SSE, riders and chat tables, a chat ticket checked at issue time with the Origin checked before the upgrade, ordinary HTTP refusals before `on_upgrade`, `max_message_size`, a serde-tagged message protocol, numbering messages with a row lock, resends made harmless by a client id, broadcast rooms, and ping/pong heartbeats in one `select!` loop. Migration `0013a` sits between `0013` and `0014` until the subject's migrations are renumbered together.
