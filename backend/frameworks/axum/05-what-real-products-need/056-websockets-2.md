---
id: 215c40df-27f4-435f-bebb-9ff950f466ea
---

# WebSockets 2: Many Servers, Slow Phones and Missed Messages

**Backpressure is what happens when one side sends faster than the other can receive.**

## Before you start
<!-- bite: a480c5b2-88a0-4d62-b415-87fe08c985dd -->

You should have the chat from [[backend/frameworks/axum/05-what-real-products-need/055-websockets-1|WebSockets 1]], and Redis from [[backend/frameworks/axum/05-what-real-products-need/049-caching-1|Caching with Redis 1]].

After this lesson you will be able to:

1. Deliver chat messages across any number of servers with one Redis channel per chat.
2. Make a phone that missed messages notice the gap and fill it, from Postgres.
3. Protect the server from phones that stop reading or send too fast, and close every socket politely on a deploy.

## What backpressure is
<!-- bite: 39815ef6-347d-4a7e-a772-14071c32b727 -->

Ada's phone is connected to server 1. Tunde's is connected to server 2. Tunde types "I'm outside", server 2 stores it, and sends it to everyone in the room, on server 2. Ada hears nothing. How do two servers share one conversation? **The unsent data has to wait somewhere, and for a WebSocket that's in the server's memory, in a queue for that one connection. Handling backpressure means watching that queue and doing something before it grows without end.** A phone in a tunnel, or one whose app is frozen, stops reading but stays connected. Everything we send it waits in our memory. (Axum's WebSocket gives no `bufferedAmount` to peek at — step 3 counts the bytes itself.)

This is part 2 of 2. Part 1 built the chat on one server. Here we spread it across servers, recover from gaps, protect the server from slow and noisy phones, and close politely.

## Where we stopped
<!-- bite: 0e2f4d3a-9d2b-4a68-9ed8-bac59470757f -->

`Rooms::send` from part 1 only knows the sockets on its own server. The kitchen stream had the same problem in [[backend/frameworks/axum/05-what-real-products-need/054-real-time-2|Real-time Updates 2]], and solved it with one Postgres channel, `kitchen`, that every server listens to.

The chat is different in one way: there are hundreds of chats, and each server only has sockets for a few of them. If every server heard every chat message, each would throw most of them away. So each chat gets its own channel, and a server only listens to the chats it has sockets for.

Why Redis pub/sub here, when the kitchen uses `NOTIFY`? The kitchen's news must never precede the transaction that made it true, so `NOTIFY` inside the transaction is perfect. Chat messages are published *after* storing (step 1), so that ordering is already handled by the commit; what we need is cheap fan-out to whichever servers hold sockets, with dynamic per-chat channels. Redis pub/sub is exactly that, and the limits Redis from part 1 of caching is already running.

## Think of it like this
<!-- bite: cb6d3bc3-f6ef-454a-8f14-5331863a7655 -->

Mama's shop has two counters, one at the front and one at the back. Ada is at the front, Tunde is at the back. When Tunde says something for Ada, the back counter doesn't shout it to the whole shop. It writes it on the board for "order 42", and whoever is serving anyone in order 42 reads that board.

And the board has a number on each line. If Ada sees line 9 and then line 12, she knows she missed two, and asks for them.

**Where the picture stops working.** Mama's board keeps every line. Redis pub/sub keeps nothing: a message published while a server isn't listening is simply gone. That's why Postgres, not Redis, is where messages live, and the numbers let a phone ask Postgres for what it missed.

## Terms used in this lesson
<!-- bite: 21a547f7-8038-4713-9805-e2b9364f60c7 -->

1. **Channel**: This is a name in Redis pub/sub. Messages published to it go to whoever is subscribed at that moment, and are not kept.
2. **Gap**: This is when a phone receives message 12 but has only shown up to 9. Messages 10 and 11 are missing.
3. **Queued bytes**: This is how many bytes are waiting to be sent on one socket — counted by us, in an atomic counter, because Axum doesn't report it.
4. **Close code**: This is a number sent when a WebSocket closes, saying why. `1001` means "going away" (a server restarting), `1008` means "policy violation", and `1013` means "try again later".
5. **Jitter**: This is a random extra wait added to each retry, so thousands of phones don't all retry at the same moment.

## Step 1: one channel per chat
<!-- bite: 33f813f8-0770-40dc-b972-6b5297ec05dd -->

`src/chat/bus.rs`. Two connections to the limits Redis: a shared `ConnectionManager` for publishing (the same lazy connection style as caching), and one dedicated pub/sub connection, split in two — its sink for subscribing, its stream for the forwarder task:

```rust
//! The chat bus: one Redis channel per chat, subscribe on the first socket here, unsubscribe on the last.

struct BusRoom {
    sender: broadcast::Sender<ServerMessage>,
    listeners: usize,
}

pub struct ChatBus {
    publisher: ConnectionManager,
    /// The subscribing half, behind a lock `join`/`leave` can take without stopping the forwarder.
    sink: tokio::sync::Mutex<redis::aio::PubSubSink>,
    rooms: Arc<std::sync::Mutex<HashMap<i64, BusRoom>>>,
}

impl ChatBus {
    pub async fn new(url: &str) -> Result<Self, redis::RedisError> {
        let client = redis::Client::open(url)?;
        let publisher = crate::cache::connect_lazily(url)?;
        // Split once: the stream half goes to the forwarder task below, the sink half stays here
        // for subscribing. `on_message()` alone would borrow the whole PubSub for its lifetime.
        let (sink, stream) = client.get_async_pubsub().await?.split();
        let bus = ChatBus {
            publisher,
            sink: tokio::sync::Mutex::new(sink),
            rooms: Arc::default(),
        };
        bus.spawn_forwarder(stream);
        Ok(bus)
    }

    pub async fn publish(&self, order_id: i64, message: &ServerMessage) {
        let text = serde_json::to_string(message).expect("a chat message is always JSON");
        if let Err(e) = self.publisher.clone().publish(format!("chat:{order_id}"), text).await {
            // Not fatal: the message is in Postgres, and step 2's gap check will fetch it.
            tracing::warn!(order_id, cause = %e, "chat publish failed");
        }
    }

    pub async fn join(&self, order_id: i64) -> broadcast::Receiver<ServerMessage> {
        let (sender, first) = {
            let mut rooms = self.rooms.lock().unwrap();
            let room = rooms.entry(order_id).or_insert_with(|| BusRoom {
                sender: broadcast::channel(64).0,
                listeners: 0,
            });
            room.listeners += 1;
            (room.sender.clone(), room.listeners == 1)
        };
        if first {
            let mut sink = self.sink.lock().await;
            if let Err(e) = sink.subscribe(format!("chat:{order_id}")).await {
                tracing::warn!(order_id, cause = %e, "chat subscribe failed; gaps will be filled from Postgres");
            }
        }
        sender.subscribe()
    }

    pub async fn leave(&self, order_id: i64) {
        let last = {
            let mut rooms = self.rooms.lock().unwrap();
            match rooms.get_mut(&order_id) {
                Some(room) => {
                    room.listeners -= 1;
                    room.listeners == 0
                }
                None => false,
            }
        };
        if last {
            self.rooms.lock().unwrap().remove(&order_id);
            let mut sink = self.sink.lock().await;
            let _ = sink.unsubscribe(format!("chat:{order_id}")).await;
        }
    }
}
```

The forwarder is one task per server, turning pub/sub messages into the room's broadcast:

```rust
fn spawn_forwarder(&self, mut stream: redis::aio::PubSubStream) {
    let rooms = self.rooms.clone();
    tokio::spawn(async move {
        while let Some(message) = stream.next().await {
            let Some(order_id) = message
                .get_channel_name()
                .strip_prefix("chat:")
                .and_then(|n| n.parse::<i64>().ok())
            else {
                continue;
            };
            let Ok(parsed) = serde_json::from_slice::<ServerMessage>(message.get_payload_bytes()) else {
                continue;
            };
            let sender = rooms.lock().unwrap().get(&order_id).map(|room| room.sender.clone());
            if let Some(sender) = sender {
                let _ = sender.send(parsed);
            }
        }
    });
}
```

## Step 1: how the bus works
<!-- bite: fb021cab-cf3f-4061-94b0-440188bb83d9 -->

1. **Subscribe on the first, unsubscribe on the last.** A server subscribes to `chat:42` when its first socket for order 42 joins, and unsubscribes when the last one leaves. Redis only sends a server the chats it's serving.
2. **Still one subscriber connection per server.** A subscribing Redis connection can hold any number of channels. A thousand open chats are a thousand channels on one connection, not a thousand connections.
3. **Everything goes through Redis, even on the same server.** After `store`, the server doesn't call `rooms.send` itself; it publishes, and every subscribed server, its own included, passes the message to its sockets. One path means a message can't be delivered twice on the sender's server, or skipped on the other.

In `on_connection`, `rooms.join` becomes `bus.join(order_id).await`, the loop moves into a `pump` function so `bus.leave(order_id).await` runs once however the socket ended, and after a successful `store`:

```rust
chat.bus.publish(order_id, &ServerMessage::from(message)).await;
```

(`publish` logs its own failure and returns `()` — the caller has nothing sensible to do with a bus failure anyway.)

The message is published **after** it's stored. If the publish fails, the message isn't lost; it's in Postgres, and step 2's gap check will fetch it. Real-time Updates 1 said the same about the kitchen: the live feed is a convenience on top of the truth.

## Seeing two servers share a chat
<!-- bite: 5d23aa9e-1771-4fdc-9927-8d6654ca0bad -->

Tunde on server 2, Ada on server 1.

![Ada is connected to server 1 and her rider Tunde to server 2: server 2 stores Tunde's message, then publishes it on the Redis channel chat:42; each server subscribed to chat:42 when its first member of that chat joined, and passes the message to its own sockets in room 42](../../../images/ax-ws-servers.svg)

Does the load balancer need **sticky sessions**, always sending Ada to the same server? No. A WebSocket stays on the server it connected to for its whole life anyway. When it reconnects, it can land anywhere, because nothing about the chat lives in one server's memory: messages are in Postgres, and delivery is through Redis.

## Step 2: noticing a gap
<!-- bite: 8d4d7e31-811b-4a4c-b5c5-a5c96de1ba22 -->

Messages can still go missing on the way to a phone: a publish that failed, a moment when Redis restarted and a server was briefly unsubscribed, or a phone whose connection dropped and came back. Each message has a number, so the phone can tell.

The phone keeps `last`, the number of the last message it showed. When a message arrives:

1. **Number ≤ `last`**: a repeat. Ignore it.
2. **Number = `last` + 1**: show it, and add one to `last`.
3. **Number > `last` + 1**: a gap. Hold the message, and send `{ "type": "history", "after": last }`. Part 1's `history` answers with everything after `last`, and the phone shows them in order, then the one it was holding.

The same `after` is used when the phone reconnects: `wss://mamaput.example/v2/chat?ticket=...&after=9`. A rider back from a tunnel gets exactly what he missed, no more.

None of this is new server code. Part 1 already numbered messages and answered `history`. The numbers were the plan all along.

## Seeing a gap filled
<!-- bite: 1a634f4b-85e5-40c2-842a-161f94a5d24b -->

Tunde's phone, after a moment without signal.

![Tunde's phone has shown up to message 9 when message 12 arrives: 10 and 11 are missing, so it holds 12 and asks for history after 9; 10 and 11 come back, and the phone shows 10, 11, 12 in order; a repeat of 11 later is ignored](../../../images/ax-chat-gap.svg)

## Step 3: a phone that stops reading
<!-- bite: 5d90c9f7-9493-48bf-a79f-6a2b0115e16a -->

Sending to a WebSocket never waits for the phone in the way HTTP does: the frame joins whatever is queued for that socket, in our memory. A chat message is small, but a server with 2,000 sockets, a few of them stuck, can run out of memory slowly enough that nobody notices until it falls over.

Chat messages aren't the worry; something chattier is. Ada's app shows "Tunde is typing…", which means `{ "type": "typing" }` messages, several a second, relayed but never stored. So the protocol gains a variant — `ClientMessage::Typing` in, `ServerMessage::Typing { sender_id }` out — and every send goes through one function, with two limits. The socket is split in two: a writer task owns the sink and drains a queue; the reader (`pump`) only ever enqueues:

```rust
const DROP_TYPING_AT: usize = 64 * 1024; // 64 KB waiting: stop sending things that don't matter
const CLOSE_AT: usize = 1024 * 1024;     // 1 MiB waiting: this phone isn't reading

/// The outcome of handing one message to a socket's queue.
enum Deliver {
    Queued,
    Dropped,        // typing, while the queue is backed up: skip it, stay connected
    Close(u16),     // too far behind: close with this code
}

fn deliver(
    queue: &mpsc::UnboundedSender<String>,
    pending: &AtomicUsize,
    message: &ServerMessage,
) -> Deliver {
    let waiting = pending.load(Ordering::SeqCst);
    if waiting > CLOSE_AT {
        return Deliver::Close(1013);
    }
    if matches!(message, ServerMessage::Typing { .. }) && waiting > DROP_TYPING_AT {
        return Deliver::Dropped;
    }
    let text = serde_json::to_string(message).expect("a chat message is always JSON");
    let len = text.len();
    match queue.send(text) {
        Ok(()) => {
            pending.fetch_add(len, Ordering::SeqCst); // counted only once queued, so the writer can't subtract first
            Deliver::Queued
        }
        Err(_) => Deliver::Close(1001), // the writer is gone; ending the task is enough
    }
}
```

The writer task subtracts each frame's length once it's actually written, and watches a close signal (step 5) so a `Close` outcome becomes a real close frame instead of a dropped connection:

```rust
// in on_connection, after splitting the socket:
let (mut sink, mut incoming) = socket.split();
let (queue_tx, mut queue_rx) = mpsc::unbounded_channel::<String>();
let pending = Arc::new(AtomicUsize::new(0));
let (close_tx, mut close_rx) = watch::channel(None::<u16>);
let writer = tokio::spawn(async move {
    loop {
        tokio::select! {
            Some(text) = queue_rx.recv() => {
                let len = text.len();
                if sink.send(Message::Text(text.into())).await.is_err() {
                    break;
                }
                pending.fetch_sub(len, Ordering::SeqCst);
            }
            _ = close_rx.changed() => {
                if let Some(code) = *close_rx.borrow() {
                    let _ = sink.send(Message::Close(Some(CloseFrame {
                        code: code.into(),
                        reason: "see you in a moment".into(),
                    }))).await;
                }
                break;
            }
        }
    }
});
// pump: on Deliver::Close(code), close_tx.send(Some(code)) and return; the writer closes politely.
// On every other way out, pump sends Some(1000) — the writer breaks and drops the sink, ending the socket.
```

## Step 3: why close, not wait
<!-- bite: 67238d38-b6d9-4aa8-8442-4cbc96e86228 -->

Three levels, from cheap to drastic:

1. **Drop what doesn't matter.** A typing indicator from a minute ago is useless. Skip it once the queue is backing up past 64 KB.
2. **Keep what does.** Chat messages and acks are always queued, until the hard limit.
3. **Close at the hard limit.** `1013` tells a well-behaved app "try again later". It reconnects with `after=last` and gets every stored message from Postgres, which is cheaper and safer than our memory holding them.

Closing feels harsh, but look at the alternative: one stuck phone holding a megabyte, then ten, then a hundred, until the server dies and *every* chat on it drops. Closing one slow phone protects all the others. And because messages live in Postgres, the closed phone loses nothing.

## Seeing backpressure
<!-- bite: 2debe025-1b53-414b-a799-f4e8373b21e3 -->

One phone that stopped reading, while typing updates keep coming.

![A phone that stops reading: the server keeps sending 10 small updates a second, 200 bytes each, and they pile up in that socket's queue at 2,000 bytes a second because the writer is blocked on a phone that never reads; at the 1 MiB cap, after about 8.7 minutes, the server closes it with 1013 so memory can't grow without end; the phone reconnects and catches up](../../../images/ax-backpressure.svg)

## Step 4: a phone that sends too fast
<!-- bite: 1ab1a984-6123-4f0b-91ef-1226a66e8f6b -->

The other direction needs limits too, and [[backend/frameworks/axum/04-who-can-do-what/035-security-1|Security 1]]' rate limiter doesn't run here: frames aren't HTTP requests. Per connection, a small **token bucket**: the bucket holds 10 tokens and gains 5 a second, and each message spends one. `src/chat/bucket.rs`:

```rust
pub struct TokenBucket {
    tokens: f64,
    last: Instant,
}

impl TokenBucket {
    pub fn new(now: Instant) -> Self {
        TokenBucket { tokens: 10.0, last: now }
    }

    pub fn take(&mut self, now: Instant) -> bool {
        let refill = now.duration_since(self.last).as_secs_f64() * 5.0;
        self.tokens = (self.tokens + refill).min(10.0);
        self.last = now;
        if self.tokens < 1.0 {
            return false;
        }
        self.tokens -= 1.0;
        true
    }
}
```

Ten quick messages are fine (a burst of "ok" "ok" "coming"), then five a second. A message with no token gets `{ "type": "error", "code": "slow-down" }` through the queue; twenty refusals in a row close the socket with `1008`.

Two more counts, each a map or counter in `Chat` that goes up at the upgrade and down when the connection ends:

1. **Sockets per user**: at most 5. One person rarely needs more, and a script opening thousands is refused at the upgrade with a `429` problem — before `on_upgrade`, while refusal is still HTTP. (This is the one limit the upgrade handler *can* enforce for you.)
2. **Sockets per server**: an atomic count. A later lesson graphs it; a line that only goes up is a leak.

## Step 5: closing politely on a deploy
<!-- bite: c2dc281e-e08b-40a3-8206-ecbccb3225bd -->

When a server stops, its sockets would otherwise just break. Close them on purpose, with `1001`, "going away", so apps know to reconnect, to another server. Every writer task already watches a close signal; `Chat` keeps a sender per live socket (registered at spawn, removed when the writer ends):

```rust
impl Chat {
    /// Every live socket gets 1001 and closes itself; called from the server's shutdown.
    pub async fn close_all(&self) {
        for sender in self.closers.lock().unwrap().iter() {
            let _ = sender.send(Some(1001));
        }
    }
}
```

The graceful shutdown in `main` calls it beside ending the SSE streams.

Now picture a server with 3,000 phones going away at once. If every app reconnects immediately, 3,000 upgrades hit the remaining servers in the same second, each with a ticket request and a history read. So the app waits before reconnecting, longer after each failure, with **jitter**:

```js
// in the app: the wait before reconnect attempt n (0, 1, 2, ...)
const wait = Math.min(30_000, 1000 * 2 ** n) * (0.5 + Math.random() / 2);
```

1, 2, 4, 8 seconds, up to 30, each scaled by a random 50–100%. The 3,000 reconnects spread over a few seconds instead of landing together.

## Step 6: testing
<!-- bite: 3387dc80-5903-46d4-9208-1d0a5e71487f -->

Real sockets, real Redis, two copies of the app in one test:

1. **Refused upgrades**: start the app on port 0, connect with tokio-tungstenite and no ticket, and check the error contains 401; with a bad `Origin`, 403. (Part 1's tests.)
2. **Two servers, one chat**: start two copies of the app sharing the test database and Redis. Connect Ada to one and Tunde to the other. Tunde sends; Ada receives the message with the right number.
3. **Gaps**: send three messages, connect a new socket with `after=1`, and check it receives exactly 2 and 3.
4. **Slow phone**: call `deliver` with the pending counter preset above 1 MiB, and check it returns `Close(1013)`; with 100 KB pending, a typing message is `Dropped` and a chat message is `Queued`.
5. **The bucket**, with passed-in instants: 10 messages pass at once, the 11th doesn't, and one more passes 200 ms later (5 a second is one token each 200 ms).

## The Rust in this lesson
<!-- bite: 194fc42e-61e1-4fca-b7f7-7921e2abdac5 -->

1. **`PubSub::split()`**: One pub/sub connection becomes a sink (subscribe/unsubscribe, cloneable, behind a lock) and a stream (the forwarder's messages). `on_message()` alone would borrow the whole connection for as long as the stream lives.
2. **Subscribe after counting, outside the lock**: `join` increments under the `std` mutex, drops it, then awaits `SUBSCRIBE` on the sink. A message published in the gap is simply missed — step 2's numbers exist precisely for that.
3. **`mpsc::unbounded_channel` plus an `AtomicUsize`**: The queue is unbounded, so `pending` bytes — added on enqueue, subtracted by the writer — is the cap that matters. Counting bytes is what `bufferedAmount` would have told us.
4. **`watch::channel(Option<u16>)`** as a close signal: `None` means open; `Some(1013)` or `Some(1001)` tells the writer exactly which close frame to send.
5. **`socket.split()`**: A WebSocket as two halves — the writer task owns the sink, `pump` owns the stream — so sending never waits for receiving.
6. **`saturating` refill arithmetic in the bucket**: Passing `now` in makes the bucket testable with invented instants, no sleeping in tests.

## Your project so far
<!-- bite: a7e34140-5a65-4829-992d-3d69ce65151f -->

```text
mama-put/
├── src/
│   ├── main.rs                   ← ChatBus built from LIMITS_REDIS_URL; close_all joins the shutdown
│   └── chat/
│       ├── bus.rs                ← NEW: one Redis channel per chat; subscribe on first, unsubscribe on last
│       ├── socket.rs             ← the split writer queue; per-user socket limit (429 at the upgrade); socket count
│       ├── deliver.rs            ← NEW: drop typing at 64 KB queued, close 1013 at 1 MiB
│       ├── bucket.rs             ← NEW: 10 tokens, 5 a second; 20 refusals close with 1008
│       ├── protocol.rs           ← typing messages (relayed, never stored)
│       └── mod.rs                ← Chat::close_all — 1001 to every socket on shutdown
```

Only the new and changed files are shown. `rooms.rs` from part 1 is gone; the bus does its job.

## Common mistakes
<!-- bite: ecd89d5c-0210-4266-a6e9-3137672c44bf -->

1. **Delivering locally and through Redis.** The sender's server sends the message twice. Pick one path, and make it Redis.
2. **Treating Redis pub/sub as storage.** It keeps nothing. Store first, publish second, and let numbers find the gaps.
3. **Sending without counting queued bytes.** One stuck phone can slowly use up the server's memory. Axum won't warn you; count it yourself.
4. **Relying on the HTTP rate limiter.** It never sees WebSocket messages. Limit per connection yourself.
5. **Reconnecting at once, with no jitter.** After a deploy, every phone arrives together.
6. **Holding the rooms lock across `SUBSCRIBE`.** The lock is for moments; the await happens after it drops, and a racing publish is covered by the gap check.

## Check your understanding
<!-- bite: 4f7b28e6-4a12-4942-96a3-164f1e3f3012 -->

Try each one before you open the answer.

1. <!-- q: open id="b9cac249" -->
   Server 1 has sockets for orders 42 and 43. Server 2 has sockets for 42 and 44. Which `chat:` channels is each subscribed to? When Tunde, on server 2, sends a message in order 42, which servers receive it from Redis?

   <details><summary>Answer</summary>

   Server 1: `chat:42` and `chat:43`. Server 2: `chat:42` and `chat:44`. A message published on `chat:42` goes to both servers, and each passes it to its own sockets in order 42, including server 2's, which is how Tunde's own other devices hear it.

   </details>

2. <!-- q: mcq id="868dd96f" -->
   Server 2 stores Tunde's message as number 11, then the publish to Redis fails. What happens to the message?

   - [x] It's in Postgres; Ada's phone fetches it when it notices a gap or reconnects
   - [ ] It's lost, because pub/sub keeps nothing
   - [ ] Redis keeps it until the publish works
   - [ ] Tunde's phone sends it again with a new number

   <details><summary>Answer</summary>

   It was stored before publishing, so it's safe. When message 12 reaches Ada, her phone sees the gap after 10 and asks for history; or her next reconnect with `after=10` brings it.

   </details>

3. <!-- q: open id="154cecec" -->
   A phone has shown up to message 9. It receives 12, then 10, then 11, then 11 again. What does it show, and when?

   <details><summary>Answer</summary>

   On 12 it shows nothing yet: it holds 12 and asks for history after 9. On 10 it shows 10. On 11 it shows 11 and then the held 12. The second 11 is ≤ `last` (now 12), so it's ignored.

   </details>

4. <!-- q: open id="de945f9e" -->
   A phone stops reading while the server sends it 10 typing updates a second, 200 bytes each, and the typing limit is turned off. How long until its queue passes 1 MiB (1,048,576 bytes)? What does the server do then?

   <details><summary>Answer</summary>

   It grows by 10 × 200 = 2,000 bytes a second, so 1,048,576 ÷ 2,000 ≈ 524 seconds, about 8.7 minutes. Then `deliver` returns `Close(1013)`, the writer sends the close frame, and the phone reconnects later and catches up from Postgres.

   </details>

5. <!-- q: mcq id="ca82e98e" -->
   Does the load balancer need sticky sessions for the chat?

   - [x] No: a socket stays on one server anyway, and a reconnect can land anywhere because messages live in Postgres and travel through Redis
   - [ ] Yes, or messages would go to the wrong server
   - [ ] Yes, because tickets only work on the server that made them
   - [ ] No, because WebSockets don't go through load balancers

   <details><summary>Answer</summary>

   No. One connection never moves between servers. And no chat state lives in a server's memory: the ticket is used once from Postgres, the messages are in Postgres, and delivery goes through Redis channels.

   </details>

6. <!-- q: open id="adef3375" -->
   Why does the app add jitter to its reconnect wait, instead of waiting exactly 1, 2, 4, 8 seconds?

   <details><summary>Answer</summary>

   When a server restarts, all its phones disconnect at the same moment. With fixed waits they would all reconnect at the same moment too, every second, 2 seconds and so on, hitting the other servers in waves. Random extra waits spread them out.

   </details>

## Practice
<!-- bite: bb6299c3-40f3-47bb-8c38-7124d2b01d41 -->

1. Replace `rooms.rs` with the chat bus, and publish after storing.
2. Add `deliver`, the token bucket, the per-user socket limit and `close_all`.
3. Run two copies of the API on ports 8080 and 8081 with the same `.env`, and connect `websocat` to each.

**Done when** a message sent on 8081 arrives on 8080; stopping Redis for a few seconds, sending, starting it again, then sending once more makes the other phone notice the gap and fetch the missing message; 30 messages pasted at once get `slow-down` after the 10th; and stopping one copy closes its sockets with `1001`.

## Before moving on
<!-- bite: 49b5e29a-8839-4878-bb05-2f206ba76a96 -->

The chat now works across any number of servers, recovers from every kind of gap, and protects the server from phones that are slow, stuck or too eager.

That's the end of what real products need. Mama Put API is a full product: accounts, payments with refunds and daily reconciliation, webhooks, jobs on a clock, caching, short links, live updates and a live chat, all over one style of API, REST. But not every client wants REST. The new phone app team says: "the order screen needs the order, its dish, the dish's photo and the customer's last three orders, and that's four REST calls on a slow network". They want to ask for exactly what they need, in one request. That's GraphQL, and it starts the next part: other ways to talk.

**Next:** [[backend/frameworks/axum/06-other-ways-to-talk/057-graphql-1|GraphQL 1]]. The same menu and orders as a GraphQL schema, served from the same Axum app by the same services.

## Related
<!-- bite: caea3ae1-ed81-4021-89a8-b7d9ac6598c4 -->

- [[backend/02-networking-and-protocols/14-real-time-5/index|Real-time 5: Scaling WebSockets Across Servers]]: the broken broadcast and the bus, in the core
- [[backend/02-networking-and-protocols/13-real-time-4/index|Real-time 4: Keeping Connections Alive]]: reconnecting with backoff and jitter, and catching up
- [[backend/16-build-real-systems/05-a-real-time-messaging-system/index|A Real-Time Messaging System]]: gaps and resends, built on Postgres alone
- [[backend/frameworks/axum/05-what-real-products-need/055-websockets-1|Previous: WebSockets 1]]

## About this lesson
<!-- bite: fc5bae4b-1b26-4272-b2a1-37e5df0d7a3a -->

- **Not run yet:** written from the [[backend/frameworks/express/05-what-real-products-need/051-websockets-2|Express version]] in Rust on 2026-12-12, without running the code. Listed in the live-runs checks for this batch.
- **Level:** Advanced. Lesson 56, part 2 of 2 on WebSockets, in [[backend/frameworks/axum/index|Axum]]. Covers a Redis channel per chat with subscribe-on-first and unsubscribe-on-last, publishing after storing, why no sticky sessions are needed, gap detection by message number, backpressure counted in queued bytes through a split writer queue, per-connection token buckets and socket limits, close codes, and reconnecting with backoff and jitter.
