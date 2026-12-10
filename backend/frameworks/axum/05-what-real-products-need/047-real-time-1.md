---
id: be009213-6a51-4800-b9b7-918c354907a0
---

# Real-time Updates 1: A Stream for the Kitchen

**Real-time updates means the server tells the client the moment something changes, instead of the client asking again and again.** The kitchen screen at Mama Put shouldn't ask "any new orders?" every few seconds all day; it should be *told* when an order is paid. The usual tools are **server-sent events (SSE)**, one long HTTP response that the server keeps adding to, and **WebSockets**, a connection both sides can talk on. Axum has both built in.

## Before you start
<!-- bite: e015e14a-69c5-4733-bdb8-90f481d82056 -->

You should have:

1. Finished [[backend/frameworks/axum/05-what-real-products-need/043-caching-1|lesson 19]], so `cargo test` runs 65 tests.
2. A browser, if you want to watch the stream with a few lines of JavaScript (step 9). `curl` is enough otherwise.

After this lesson you will be able to:

1. Choose between polling, SSE and WebSockets for a feature.
2. Stream server-sent events from Axum, with a snapshot first and a heartbeat.
3. Pass events to many screens with a broadcast channel, and cut off a screen that can't keep up.
4. Tell every copy of the app about an event with Postgres's `NOTIFY`, sent in the same transaction as the change.
5. Let a browser open a stream without putting its token in the URL.
6. Write a WebSocket handler, and test both kinds of stream.

## Where we stopped
<!-- bite: 06ed329c-d40f-4c41-8523-94198367b82d -->

The kitchen has a tablet on the wall. Right now its page would have to ask `GET /v2/orders?status=pending` every few seconds: hundreds of requests an hour, nearly all answering "nothing new", and still up to a few seconds late. And Ada, waiting at home, keeps opening her order to see if it's ready yet.

Mama wants the screen to show each paid order the moment it's paid, and Ada's app to change to "ready" the moment the cook taps it.

## Think of it like this
<!-- bite: a0cdd442-58f5-45bd-9512-094a5c454738 -->

At a busy buka, there are two ways to know when your food is ready. You can keep walking up to the counter: "is mine ready? is mine ready?" That's polling. Or Mama can call out your name when it's done. That's real-time.

Calling out works because everyone waiting is in the room, listening. On the internet, "in the room" means a connection kept open: the screen connects once, and stays connected, and the server speaks down it whenever there's news.

**Where the picture stops working.** In the buka, everyone hears Mama at once. A server with three copies has three rooms, and a payment that lands in one room must be heard in all three. Step 6 is how.

## Terms used in this lesson
<!-- bite: 2ec64f2f-41c8-47a9-83e1-78addabdeb7e -->

1. **Polling**: This is the client asking again and again on a timer. Simple, wasteful, and always a little late.
2. **Server-sent events (SSE)**: This is one HTTP response that never finishes. The server writes a small text **event** into it whenever there's news, and the browser's `EventSource` reads each one as it comes, and reconnects by itself if the connection drops.
3. **WebSocket**: This is a connection that starts as an HTTP request, then **upgrades** into a two-way channel where both sides can send messages at any time.
4. **Heartbeat** (or **keep-alive**): This is a tiny message sent now and then on a quiet connection, so proxies along the way don't decide it's dead and close it.
5. **Snapshot**: This is the full current state, sent first when a screen connects, so it never depends on having heard every event before.
6. **Broadcast channel**: This is a Tokio channel where every message sent is copied to every receiver.
7. **`NOTIFY` and `LISTEN`**: These are Postgres's messages. `NOTIFY` sends one on a named channel when its transaction commits; every connection that ran `LISTEN` on that channel receives it.
8. **Stream ticket**: This is a short-lived, one-use code that lets a browser open a stream without putting its access token in the URL.

## Step 1: choosing
<!-- bite: f54e2f0c-ff2c-4ba8-9528-b098df315dee -->

| | Direction | Plain HTTP all the way | Reconnects by itself | Good for |
|---|---|---|---|---|
| Polling | client asks | yes | not needed | rare checks ("every 5 minutes") |
| **SSE** | server → client | **yes** | **yes** (`EventSource`) | feeds, dashboards, "your order is ready" |
| **WebSocket** | both ways | upgrades after the first request | you write it | chat, games, editing together, and phones that want one connection for everything |

The kitchen screen only *listens*. When a cook taps "ready", that's an ordinary `PATCH`, which we already have. So the kitchen feed is one-way: server to screen, and that's exactly what SSE is for. It's also just HTTP, so our layers, logging, proxies and HTTPS all work on it unchanged.

For Ada's order, we'll use a WebSocket, to see the other tool too. Mobile apps often prefer WebSockets: one connection that can carry more kinds of message later, in both directions. Both are in Axum: SSE in `axum::response::sse`, WebSockets behind the `ws` feature.

## What to install
<!-- bite: a9869c93-b7f5-4eda-b5ea-10315a49056f -->

```bash
cargo add axum --features ws
cargo add tokio-stream --features sync
cargo add futures
cargo add --dev tokio-tungstenite
```

1. **`ws`** turns on Axum's WebSocket support.
2. **`tokio-stream`** has `BroadcastStream`, which turns a broadcast channel into a stream; `sync` is the feature that includes it.
3. **`futures`** moves from `[dev-dependencies]` to the real ones, for `StreamExt` in tests and handlers.
4. **`tokio-tungstenite`** is a WebSocket *client*, for tests. Axum's own WebSockets are built on the same tungstenite underneath.

No new server. Step 6 says why.

## Step 2: what an SSE response looks like
<!-- bite: 0c11638d-d1d5-4f31-ac7c-e7dc1ed549b3 -->

An SSE response is plain text, with its own content type, and it doesn't end. Here is the real kitchen stream, from `curl -N`:

```text
HTTP/1.1 200 OK
content-type: text/event-stream
cache-control: no-cache

event: snapshot
retry: 3000
data: [{"id":6,"dish":"Beans and plantain","quantity":1,"paidAt":"2026-11-22T20:24:11Z","name":"Ada"},{"id":8,"dish":"Beans and plantain","quantity":2,"paidAt":"2026-11-22T20:25:50Z","name":"Ada"}]

event: order.paid
data: {"id":9,"dish":"Beans and plantain","quantity":1,"paidAt":"2026-11-22T21:08:25Z","name":"Ada"}

:
```

Each event is a few lines, ended by a **blank line**:

1. **`event:`** names the kind of event. The browser can listen for each name separately.
2. **`data:`** is the content. We send JSON on one line.
3. **`retry:`** tells the browser how many milliseconds to wait before reconnecting after a drop.
4. A line starting with **`:`** is a comment. The browser ignores it, which makes it the perfect heartbeat. The `:` at the end is Axum's, 25 seconds after the last event.

`serde_json` never writes a raw newline in its output (a newline inside a string becomes `\n`), so each `data:` is always one line. If you ever send plain text, Axum's `Event::data` splits it into several `data:` lines for you; writing the format by hand, one newline in a dish name would break the stream.

## Step 3: the kitchen's events
<!-- bite: e147f572-ec5f-4e5b-86c9-71fc9bd105be -->

What can happen that the kitchen cares about? An order is paid, or an order's status changes. `src/kitchen/events.rs` starts:

```rust
//! Kitchen events: announced with Postgres's `NOTIFY` inside the transaction that made them true, heard by
//! every server with `LISTEN`, and passed to that server's screens through a broadcast channel.

use std::time::Duration;

use serde::{Deserialize, Serialize};
use sqlx::{PgConnection, PgPool, postgres::PgListener};
use tokio::sync::broadcast;

use crate::{db::StoreError, orders::Status};

const CHANNEL: &str = "kitchen";

/// An order as the kitchen screen shows it: what to cook, and whose name to call. Nothing else:
/// no phone number, no email, on a tablet anyone in the shop can read.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct KitchenOrder {
    pub id: i64,
    pub dish: String,
    pub quantity: i32,
    pub paid_at: String,
    /// The customer's first name, to call out. `None` for orders without an account.
    pub name: Option<String>,
}

#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
#[serde(tag = "type", rename_all = "camelCase")]
pub enum KitchenEvent {
    /// Paid, online or in cash: time to cook.
    #[serde(rename = "order.paid")]
    Paid { order: KitchenOrder },
    #[serde(rename = "order.status")]
    Status { id: i64, status: Status },
    /// Events may have been missed: every screen should start again from a snapshot.
    Resync,
}
```

`KitchenOrder` is the kitchen's own view of an order: what to cook, and the customer's first name to call out. No phone numbers, no emails: this is on a tablet on the wall, where anyone in the shop can read it.

`KitchenEvent` is tagged with a `type` field in its JSON: `{"type":"order.paid","order":{...}}`. (Lesson 17 found that serde's tagged enums can't skip a variant they don't know. That was Paystack's JSON, which we don't control. This is our own, both written and read by this program, so every variant is known.)

`Resync` isn't news about an order. It means "you may have missed something", and step 6 shows when it's sent.

## Step 4: the stream
<!-- bite: 3ef40b82-b177-424c-a895-6b6cc09e2a64 -->

`src/kitchen/stream.rs`:

```rust
//! `GET /v2/kitchen/stream`: server-sent events for the kitchen screen.

use std::{convert::Infallible, time::Duration};

use axum::{
    extract::State,
    http::StatusCode,
    response::sse::{Event, KeepAlive, Sse},
};
use tokio::sync::broadcast;
use tokio_stream::{Stream, StreamExt, wrappers::BroadcastStream};

use super::{Kitchen, KitchenEvent, events::open_orders, tickets::StreamTicket};
use crate::{
    auth::{Action, allows},
    http::ApiError,
};

pub(super) async fn stream(
    StreamTicket(who): StreamTicket,
    State(kitchen): State<Kitchen>,
) -> Result<Sse<impl Stream<Item = Result<Event, Infallible>>>, ApiError> {
    if !allows(who, Action::KitchenWatch, None) {
        return Err(ApiError::new(StatusCode::FORBIDDEN, "forbidden", "Not allowed", "Only the kitchen sees this."));
    }
    // Listen first, then read the snapshot: an order paid in between waits in `live` instead of being missed.
    let live = kitchen.hub.subscribe();
    let open = open_orders(&kitchen.pool).await.map_err(ApiError::internal)?;
    let snapshot = Event::default()
        .event("snapshot")
        .retry(Duration::from_secs(3)) // after a drop, the browser tries again in 3 seconds
        .json_data(&open)
        .expect("orders are always JSON");

    let events = tokio_stream::once(snapshot).chain(live_events(live)).map(Ok);
    // A comment line every 25 seconds, so proxies don't close a quiet stream.
    Ok(Sse::new(events).keep_alive(KeepAlive::new().interval(Duration::from_secs(25))))
}

/// The kitchen's events as SSE, until this screen falls behind or a resync is called for. Then the
/// stream ends, the browser reconnects by itself, and the new connection starts with a fresh snapshot.
pub(super) fn live_events(live: broadcast::Receiver<KitchenEvent>) -> impl Stream<Item = Event> {
    BroadcastStream::new(live).map_while(|got| match got {
        Ok(KitchenEvent::Paid { order }) => Some(Event::default().event("order.paid").json_data(order).expect("JSON")),
        Ok(KitchenEvent::Status { id, status }) => {
            Some(Event::default().event("order.status").json_data(serde_json::json!({"id": id, "status": status})).expect("JSON"))
        }
        Ok(KitchenEvent::Resync) => None,
        Err(lagged) => {
            tracing::warn!(%lagged, "a kitchen screen fell behind; it will reconnect");
            None
        }
    })
}
```

Read it top to bottom.

1. **`StreamTicket(who)`** is who's asking (step 7), and `KitchenWatch` is a new row in lesson 13's policy, for staff and admins only.
2. **Subscribe first, then read the snapshot.** If we read the snapshot first and subscribed second, an order paid in the instant between would be in neither. Subscribed first, any event in that instant waits in `live` until the snapshot has been sent.
3. **The snapshot comes first, on every connection.** Including every *reconnection*: the tablet's Wi-Fi drops for 20 seconds, two orders are paid, `EventSource` reconnects, and the snapshot has them. The screen throws away what it had and draws the snapshot. It never has to have heard every event.
4. **`Sse::new(events)`** takes any stream of events, and writes each one as it comes. **`KeepAlive`** sends the `:` comment when nothing else has been sent for 25 seconds. Proxies and load balancers close connections that have been quiet for a while (often 60 seconds); a quiet kitchen at 3pm would be cut off again and again without it.
5. **`tokio_stream::once(snapshot).chain(...)`**: one event, then all the live ones. `.map(Ok)` wraps each in `Ok`, because `Sse` takes a stream of `Result`s. Ours never fail, so the error type is `Infallible`, the type with no values.

There's nothing to do when the screen goes away. When the tablet closes the connection, hyper drops the response body, which drops the stream, which drops the `BroadcastStream`, which drops the receiver and unsubscribes it. Go's version needed a `select` loop and a deferred unsubscribe; here, the whole clean-up is `Drop`.

And nothing to change in our layers. Lesson 7's 10-second timeout covers the time until a response *starts*, not how long its body takes, so it doesn't cut streams. I checked by holding one open for 30 seconds:

```text
event: order.paid
data: {"id":9,...}

:
```

the `:` arriving at 25 seconds, and the stream still open. (Lesson 15's idempotency layer must never be on a stream, because it collects the whole answer before sending any. It isn't: it's only on v2's order and payment routes.)

## Step 5: the hub, and screens that can't keep up
<!-- bite: 1102b07f-555a-4de7-9a69-bfa48a0afcd4 -->

Every screen connected to this server needs every event. That's a **broadcast channel**: `tokio::sync::broadcast`, where each message sent is copied to every receiver. In `events.rs`:

```rust
/// This server's screens. Each one subscribes; every event is copied to all of them.
#[derive(Clone)]
pub struct Hub(broadcast::Sender<KitchenEvent>);

impl Hub {
    /// Room for 64 events per screen. A screen that falls further behind is cut off (it reconnects).
    pub fn new() -> Self {
        Hub(broadcast::channel(64).0)
    }

    pub fn subscribe(&self) -> broadcast::Receiver<KitchenEvent> {
        self.0.subscribe()
    }

    /// Passes an event to every screen on this server. Nobody listening is fine.
    pub fn send(&self, event: KitchenEvent) {
        let _ = self.0.send(event);
    }

    /// How many screens are connected to this server.
    pub fn screens(&self) -> usize {
        self.0.receiver_count()
    }
}

impl Default for Hub {
    fn default() -> Self {
        Hub::new()
    }
}
```

`broadcast::channel(64)` keeps the last 64 events. A screen that reads slower than events arrive falls behind, and when it's more than 64 behind, its next read gets `Err(Lagged(n))`: "you missed `n` events". The sender never waits for anyone: one tablet on terrible Wi-Fi can't hold up the others.

What should a lagging screen do? It has missed events, so its picture is wrong. `live_events` ends its stream:

```rust
/// The kitchen's events as SSE, until this screen falls behind or a resync is called for. Then the
/// stream ends, the browser reconnects by itself, and the new connection starts with a fresh snapshot.
pub(super) fn live_events(live: broadcast::Receiver<KitchenEvent>) -> impl Stream<Item = Event> {
    BroadcastStream::new(live).map_while(|got| match got {
        Ok(KitchenEvent::Paid { order }) => Some(Event::default().event("order.paid").json_data(order).expect("JSON")),
        Ok(KitchenEvent::Status { id, status }) => {
            Some(Event::default().event("order.status").json_data(serde_json::json!({"id": id, "status": status})).expect("JSON"))
        }
        Ok(KitchenEvent::Resync) => None,
        Err(lagged) => {
            tracing::warn!(%lagged, "a kitchen screen fell behind; it will reconnect");
            None
        }
    })
}
```

`map_while` passes items on until its closure returns `None`, and then the stream ends. For `Lagged` and for `Resync`, the stream ends, the connection closes, `EventSource` reconnects after the 3 seconds `retry` asked for, and the new connection starts with a fresh snapshot. A screen that falls behind gets cut off and catches up; it never shows a wrong picture.

**Next:** [[backend/frameworks/axum/05-what-real-products-need/048-real-time-2|Real-time Updates 2: Logins, Many Servers and Customers]].

## About this lesson
<!-- bite: 1253fd11-b621-41cd-88de-7a339b5a6175 -->

Part 1 of 2 of the old lesson *Real-time Updates*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/axum/05-what-real-products-need/048-real-time-2|Real-time Updates 2: Logins, Many Servers and Customers]] until it is brought to the standard.
