---
id: 7454965e-3e03-431c-bbf9-97137f5bce43
---

# Real-time Updates 1: A Stream for the Kitchen

Ada pays at 12:40. The kitchen tablet is showing open orders — and nothing happens until somebody taps refresh. How does the screen learn about it within a second, without asking every two seconds?

## Before you start
<!-- bite: ad6c0656-a831-48b6-a93f-c44fafb39cfd -->

You should have:

1. Finished [[backend/frameworks/net-http/05-what-real-products-need/044-caching-1|Caching with Redis 1]], with both Redis servers running.
2. Met [[backend/frameworks/net-http/02-the-core-backend/004-middleware|Middleware]]' status recorder (and its `Unwrap` method), and [[backend/frameworks/net-http/02-the-core-backend/002-what-net-http-is-and-a-first-server|Your First net/http Server]]' server timeouts.

After this lesson you will be able to:

1. Choose between polling, server-sent events and WebSockets.
2. Write an SSE stream in Go: the format, flushing with `http.ResponseController`, heartbeats, and lifting the write timeout for this one response.
3. Keep every write to a `ResponseWriter` in one goroutine, with events arriving on a channel, and disconnect a screen that can't keep up.
4. Never miss an order: subscribe first, then send a snapshot, then changes.
5. Drop a screen that falls behind, instead of letting it freeze every other screen.

## What a server-sent event is
<!-- bite: cfeb3a0e-c49e-45dd-8269-86b9ab29bdb0 -->

**Real-time updates mean the server tells the screen the moment something changes, instead of the screen asking again and again "anything new?".** The kitchen's tablet opens one connection and keeps it open; when Ada's payment lands, a small message travels down that connection and her order appears on the wall within a second. The standard, simplest way to do it over plain HTTP is called **server-sent events** (SSE).

This is part 1 of 2 on real-time updates. Here we choose SSE, write the stream, and keep it from missing or double-telling anything. Part 2 logs browser screens in with one-use tickets and reaches every server's screens through Redis pub/sub. (Chat between Ada and her rider needs both directions — WebSockets 1 and 2 close this part.)

## Where we stopped
<!-- bite: 8067cfcc-39e2-4f95-99db-3da0f23fa4ef -->

The kitchen has a tablet on the wall showing open orders. It calls `GET /v2/orders?status=pending` when the cook taps refresh.

At 12:40, Ada pays. Her order is in the database, paid, ready to cook. And it sits there until someone wipes their hands and taps refresh. Maybe 30 seconds, maybe 3 minutes. Ada watches the clock.

The obvious fix, "refresh every 2 seconds by itself", is called polling. It works, but count it: one tablet, 30 requests a minute, 43,000 a day, nearly all answering "nothing new". Five branches, a "where's my order" screen on every phone... it adds up to most of your traffic, all saying nothing.

## Think of it like this
<!-- bite: d3c92264-05b7-4de1-a373-bdd6fbad2cd1 -->

Bayo is waiting for his food. He can walk up to the counter every minute and ask "is it ready?". Mama says "no" fifty times and gets annoyed.

Or Mama can say "sit down, I'll shout your name". Bayo sits. The moment it's ready, Mama shouts "Bayo!".

Asking every minute is polling. "I'll shout your name" is a server-sent event: Bayo keeps listening, and Mama speaks only when there's something to say.

**Where the picture stops working.** If Bayo steps outside to take a call, he misses the shout, and Mama doesn't shout twice. Our screens will step outside too (Wi-Fi drops), so when they come back, they must be able to find out what they missed.

## Terms used in this lesson
<!-- bite: c9e2f9ac-9b1e-4c34-8c31-6472a02d294a -->

1. **Polling**: This is the client asking again on a timer, "anything new?". Simple, wasteful.
2. **Server-sent events**: This is also written **SSE**. It's one long HTTP response that the server keeps writing small text events into. One direction: server to client.
3. **WebSocket**: This is a two-way connection that starts as HTTP and then switches to its own protocol. Both sides can send at any time.
4. **`EventSource`**: This is the browser's built-in SSE client. It connects, reads events, and reconnects by itself if the connection drops.
5. **Flush**: This means pushing what's been written so far out to the client now, instead of waiting for more.
6. **Heartbeat**: This is a tiny message sent every so often just to keep the connection alive, so proxies don't close it for being quiet.
7. **Publish/subscribe**: This is also written **pub/sub**. Publishers send messages to a named channel, and every subscriber to that channel receives them. Redis has it built in.
8. **Fan-out**: This is one event being sent to many listeners.
9. **Snapshot**: This is the full current state (every open order), sent first, so a screen that missed events still ends up right.

## Step 1: choosing
<!-- bite: acbb5343-b91e-47ce-ac90-1166f771488f -->

| | Direction | Works through ordinary HTTP | Reconnects by itself | Good for |
|---|---|---|---|---|
| Polling | client asks | yes | not needed | rare checks ("every 5 minutes") |
| **SSE** | server → client | **yes** | **yes** (`EventSource`) | feeds, dashboards, notifications, "your order is ready" |
| WebSocket | both ways | needs an upgrade | you write it | chat, games, editing together |

The kitchen screen only *listens*. When a cook taps "ready", that's a normal `PATCH` request, which we already have. So the stream is one-way: server to screen. That's exactly what SSE is for.

SSE is also just HTTP. Our middleware, logging, proxies and HTTPS all work on it unchanged, and Go's standard library is all it needs. A WebSocket switches away from HTTP after the first request, so middleware stops applying, proxies need extra setup, and Go needs a package for it (`github.com/coder/websocket` is the usual choice). Choose WebSockets when you really need both directions at high speed: Ada chatting with her rider, say.

## Step 2: what an SSE response looks like
<!-- bite: 1c8f0f84-95be-4632-82f9-99cbd1c92673 -->

An SSE response is plain text, with a special content type, and it doesn't end:

```text
HTTP/1.1 200 OK
Content-Type: text/event-stream
Cache-Control: no-store

retry: 3000

event: snapshot
data: [{"id":"41","dish":"Jollof rice","quantity":1,"paidAt":"2026-11-23T12:38:51Z","name":"Bayo"}]

: ping

id: 1795950003123-4f2a
event: order.paid
data: {"id":"42","dish":"Jollof rice","quantity":2,"paidAt":"2026-11-23T12:40:03Z","name":"Ada"}

```

Each event is a few lines, ended by a **blank line**:

1. **`event:`** names the kind of event. The browser can listen for each name separately.
2. **`data:`** is the content. We send JSON on one line.
3. **`id:`** is the event's ID. If the connection drops, `EventSource` reconnects and sends the last ID it saw in a `Last-Event-ID` header.
4. **`retry:`** tells the browser how many milliseconds to wait before reconnecting.
5. A line starting with **`:`** is a comment. The browser ignores it, which makes it the perfect heartbeat.

`json.Marshal` never writes a raw newline in its output (a newline inside a string becomes `\n`), so the `data:` is always one line, which keeps the format safe. If you ever send plain text, each of its lines needs its own `data:` prefix, or one newline in a dish name breaks the stream.

## Seeing the stream
<!-- bite: 220a28b8-8cdf-4620-bc74-b63b37c818c2 -->

One connection, a snapshot first, then events as they happen, and a heartbeat so proxies leave it alone.

![The kitchen stream: the tablet opens one GET /v2/orders/stream; it first gets a snapshot of every open paid order from Postgres, then each order.paid and order.status event as it happens, with a ': ping' heartbeat every 25 seconds. If the connection drops it reconnects after 3 seconds (the retry: 3000 line) and starts again from a fresh snapshot — subscribe first, then snapshot, so nothing in between is missed or doubled](../../../images/nh-sse.svg)

## Step 3: a stream in Go
<!-- bite: 1099595c-dcf3-4517-84d9-ae7ea511945e -->

`internal/sse/sse.go`, a small helper that knows the format:

```go
// Package sse writes server-sent events.
package sse

import (
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"time"
)

type Stream struct {
	w  http.ResponseWriter
	rc *http.ResponseController
}

// Open starts an event stream. After this, only the calling goroutine may use it.
func Open(w http.ResponseWriter) (*Stream, error) {
	rc := http.NewResponseController(w)
	// The server's WriteTimeout (Your First net/http Server) would end this response after 30 s. Lift it, for this one.
	if err := rc.SetWriteDeadline(time.Time{}); err != nil {
		return nil, fmt.Errorf("stream: can't lift write deadline: %w", err)
	}

	h := w.Header()
	h.Set("Content-Type", "text/event-stream")
	h.Set("Cache-Control", "no-store")
	h.Set("X-Accel-Buffering", "no") // tells nginx-style proxies not to hold events back
	w.WriteHeader(http.StatusOK)

	s := &Stream{w: w, rc: rc}
	io.WriteString(w, "retry: 3000\n\n")
	return s, s.flush()
}

func (s *Stream) Send(event string, data any, id string) error {
	b, err := json.Marshal(data)
	if err != nil {
		return err
	}
	if id != "" {
		fmt.Fprintf(s.w, "id: %s\n", id)
	}
	fmt.Fprintf(s.w, "event: %s\ndata: %s\n\n", event, b)
	return s.flush()
}

func (s *Stream) Ping() error {
	io.WriteString(s.w, ": ping\n\n")
	return s.flush()
}

func (s *Stream) flush() error { return s.rc.Flush() }
```

Three Go details do the real work here.

**1. Flushing.** Go's server collects what you write in a buffer and sends it in large pieces, which is efficient for normal responses. For a stream, an event sitting in a buffer is an event the kitchen doesn't see. `Flush` pushes it out now. `http.ResponseController` (Go 1.20) is the modern way to reach the flush, and every write is followed by one.

**2. Lifting the write deadline.** [[backend/frameworks/net-http/02-the-core-backend/002-what-net-http-is-and-a-first-server|Your First net/http Server]] gave the server `WriteTimeout: 30 * time.Second`, a promise that no response takes longer than 30 seconds to write. A stream *is* a response that takes hours. Without `SetWriteDeadline(time.Time{})` (the zero time means "no deadline"), every kitchen screen would be cut off after 30 seconds, reconnect, and be cut off again. The `ResponseController` changes the deadline **for this one connection**, so every other route keeps its protection. That's much better than raising the server-wide timeout for everyone because one route needs it.

**3. It works through our middleware because of `Unwrap`.** The `w` our handler gets isn't the server's own writer: [[backend/frameworks/net-http/02-the-core-backend/004-middleware|Middleware]]' status recorder is wrapped around it, so the logger can see the status. A wrapper doesn't have `Flush` or `SetWriteDeadline` itself. `NewResponseController` looks for an `Unwrap() http.ResponseWriter` method and follows it down to the real writer underneath. [[backend/frameworks/net-http/02-the-core-backend/004-middleware|Middleware]] added `Unwrap` for exactly this day. ([[backend/frameworks/net-http/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]]' `MuxProblems` wrapper has no `Unwrap`, and doesn't need one: it only wraps the writer when *no* route matched, so a stream's request passes it untouched.) A wrapper without it would make `Flush` fail with `http.ErrNotSupported`, which is why `Open` checks the error and refuses to start a stream it can't flush.

(One wrapper must never be on a stream route: [[backend/frameworks/net-http/04-who-can-do-what/032-idempotency-1|Idempotency 1]]' middleware, which collects the whole answer before sending any of it. A stream never finishes, so nothing would ever be sent. Idempotency 1 warned about this.)

## Step 4: one goroutine writes; everyone else sends on a channel
<!-- bite: 3971ffeb-6a31-4bb1-8dbe-b0e3be3f66a4 -->

An `http.ResponseWriter` is **not safe to use from more than one goroutine**. Events will come from Redis, on another goroutine; the heartbeat comes from a ticker. If each wrote to `w` directly, two writes could interleave and the browser would get half an event glued to half a ping.

The Go answer: the handler's own goroutine is the **only** one that writes. Everything else sends to it on a channel, and the handler loops, waiting on all of them at once with `select`. `internal/kitchen/stream.go`:

```go
func (h *Handler) stream(w http.ResponseWriter, r *http.Request) error {
	who, err := auth.Current(r.Context())
	if err != nil {
		return err
	}

	// 1. Listen first, so nothing that happens from now on is missed.
	events, unsubscribe := h.hub.Subscribe()
	defer unsubscribe()

	// 2. Then read the whole truth.
	open, err := h.orders.OpenForKitchen(r.Context(), who)
	if err != nil {
		return err // nothing written yet, so a normal problem response still works
	}

	s, err := sse.Open(w)
	if err != nil {
		return err
	}
	if err := s.Send("snapshot", presentAll(open), ""); err != nil {
		return nil
	}

	// 3. Then every change, as it happens, until the screen goes away.
	heartbeat := time.NewTicker(25 * time.Second)
	defer heartbeat.Stop()
	for {
		select {
		case <-r.Context().Done():
			return nil // the tablet went away
		case e, ok := <-events:
			if !ok {
				return nil // the hub dropped us for being slow; the screen will reconnect
			}
			if err := s.Send(e.Type, e.Data, e.ID); err != nil {
				return nil
			}
		case <-heartbeat.C:
			if err := s.Ping(); err != nil {
				return nil
			}
		}
	}
}
```

Read the `select` as "whichever happens first":

1. **`r.Context().Done()`** closes when the client goes away: the tab closes, the Wi-Fi drops, the cook pulls the plug. Go cancels a request's context the moment its connection closes. We return, and the `defer`s run: `unsubscribe()` and `heartbeat.Stop()`. **Every open has a close**, and `defer` makes it impossible to forget. Without it, every disconnected screen would leave a subscription behind, still being sent events nobody reads, and after a few days of tablets coming and going the server would run out of memory.
2. **An event** arrives from the hub: send it.
3. **The heartbeat** every 25 seconds. Proxies and load balancers close connections that have been quiet for a while (often 60 seconds). A quiet kitchen at 3pm would be cut off again and again; a comment line every 25 seconds keeps it awake.

When a write fails, we just return `nil`. The client is gone; there's nobody to send a problem response to, and the headers were sent long ago anyway. Once a stream has started, errors can only end it.

Notice the order of 1, 2 and 3, which is the next step.

## Step 5: never miss an order
<!-- bite: ce514c92-273f-4962-ad58-5059c14718d3 -->

The tablet's Wi-Fi drops for 20 seconds. In that time, two orders are paid. `EventSource` reconnects. Did the kitchen miss them?

Redis pub/sub (step 7) doesn't store messages: if you weren't listening when one was sent, it's gone. So every connection, including every reconnection, starts with a **snapshot**: the full list of open, paid orders, straight from Postgres. The screen throws away what it had and draws the snapshot. The two missed orders are in it. Nothing is lost, and we didn't need to keep every event in a replay log.

And there's a gap to close. If we read the snapshot first and subscribed second, an order paid in the instant between would be in neither. So the handler **subscribes first**. Any event in that instant waits in the subscription's channel while the snapshot is read and sent, and then it's sent right after. The screen may get an `order.paid` for an order that's already in the snapshot, so it must handle every event as "put this card in, replacing any with the same ID", never "add another card". Handling a duplicate is cheap; preventing one perfectly is not.

What about `Last-Event-ID`? A system that keeps every event (Redis Streams can, and we'll meet them in [[backend/frameworks/net-http/07-more-than-one-service/066-message-brokers-2|Message Brokers 2]]) can use it to send just what was missed. For a kitchen with maybe 30 open orders, a fresh snapshot is simpler and always right.

`OpenForKitchen` is a new orders service method: open, paid orders, oldest first, limited to 200, and only for an actor who may watch the kitchen. A new action in [[backend/frameworks/net-http/04-who-can-do-what/028-authorization-1|Authorization 1]]' policy, `kitchen:watch`, for staff and admins, with its row in `TestPermissions`.

## Step 6: the hub, and screens that can't keep up
<!-- bite: 525b2cc7-714b-4b05-8aa7-783b47c35252 -->

The hub keeps the list of who's listening on this server. `internal/kitchen/hub.go`:

```go
type Event struct {
	ID   string `json:"id"`
	Type string `json:"type"` // "order.paid", "order.status"
	Data any    `json:"data"`
}

// Hub passes events to every screen connected to this server.
type Hub struct {
	mu        sync.Mutex
	listeners map[chan Event]struct{}
	connected atomic.Int64
}

func NewHub() *Hub { return &Hub{listeners: map[chan Event]struct{}{}} }

func (h *Hub) Subscribe() (<-chan Event, func()) {
	ch := make(chan Event, 32)
	h.mu.Lock()
	h.listeners[ch] = struct{}{}
	h.mu.Unlock()
	h.connected.Add(1)

	var once sync.Once
	return ch, func() {
		once.Do(func() {
			h.mu.Lock()
			if _, ok := h.listeners[ch]; ok {
				delete(h.listeners, ch)
				close(ch)
			}
			h.mu.Unlock()
			h.connected.Add(-1)
		})
	}
}

// Deliver sends an event to every listener. A listener whose channel is full is
// too slow: it's dropped, and its screen reconnects and gets a fresh snapshot.
func (h *Hub) Deliver(e Event) {
	h.mu.Lock()
	defer h.mu.Unlock()
	for ch := range h.listeners {
		select {
		case ch <- e:
		default:
			delete(h.listeners, ch)
			close(ch)
		}
	}
}

func (h *Hub) Connected() int64 { return h.connected.Load() }
```

The interesting line is the `select` with a `default`. `ch <- e` would normally **wait** until there's room in the channel. With `default`, if there's no room *right now*, it takes the `default` branch instead of waiting. So `Deliver` never blocks.

Why it matters: picture one tablet on terrible Wi-Fi, its events piling up because they can't be written fast enough. If `Deliver` waited for that tablet, every other screen on the server would wait too, and one bad connection would freeze the whole kitchen feed. Instead, each listener has room for 32 waiting events. A screen that falls 32 behind is **dropped**: its channel is closed, the handler's `case e, ok := <-events` sees `ok == false` and returns, the connection ends, and `EventSource` reconnects in 3 seconds and gets a fresh snapshot. A slow screen loses nothing in the end, and nobody else waits for it.

Two smaller details:

1. **`map[chan Event]struct{}`** is a set of channels. Channels can be map keys, and `struct{}` takes no memory, so this is the standard Go way to write "a set of things".
2. **`sync.Once` in the unsubscribe function** makes it safe to call twice, and safe to call after the hub has already dropped and closed the channel. Closing a channel twice panics; the `if _, ok` check and the `Once` make sure it only ever happens once. `connected` counts open streams, for [[backend/frameworks/net-http/08-production/076-observability-2|Observability 2]] to graph: a line that only goes up is a leak.

**Next:** [[backend/frameworks/net-http/05-what-real-products-need/049-real-time-2|Real-time Updates 2: Logins, Many Servers and Customers]].

## The Go in this lesson
<!-- bite: 3171e893-de87-4288-a831-061f2d10fc7f -->

1. **`http.ResponseController`** with **`SetWriteDeadline(time.Time{})`**: Reaches through middleware wrappers to the real connection. The zero time lifts the deadline for *this* stream only — every other route keeps its `WriteTimeout` protection.
2. **`Unwrap() http.ResponseWriter`**: The method a wrapper offers so the controller can follow the chain down. Without it, `Flush` fails with `http.ErrNotSupported` — which is why `Open` checks and refuses a stream it can't flush.
3. **One writing goroutine, a `select`, and channels in**: `http.ResponseWriter` is not safe from two goroutines. The handler loop owns all writes; Redis events and the heartbeat arrive on channels, and `select` waits on whichever comes first. A closed channel (`e, ok`) means "drop and reconnect".
4. **`map[chan Event]struct{}`**: Channels are map keys and `struct{}` takes no memory — the standard Go set of listeners. A `select ... default` send means `Deliver` never blocks on one slow screen.
5. **`sync.Once`** in the unsubscribe function: Safe to call twice, and safe after the hub already closed the channel. Closing a channel twice panics; the `Once` plus the existence check make it happen exactly once.

## Check your understanding
<!-- bite: 88b24b2e-1429-450f-8523-9fb99e30ae79 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3d056f53-923f-4f06-9b3d-843b8f692a70" -->
   The kitchen screen only listens. Why SSE and not WebSockets — and not polling every two seconds?

   - [x] SSE is one-way like the need, plain HTTP so middleware and proxies just work, and `EventSource` reconnects by itself; polling costs 43,200 requests a day per tablet for the same news
   - [ ] WebSockets are only for chat, so they can't carry orders
   - [ ] Polling is impossible without WebSockets
   - [ ] SSE is faster than HTTP because it isn't HTTP

   <details><summary>Answer</summary>

   The direction is server-to-screen only (tapping "ready" is an ordinary `PATCH` we already have), so SSE fits exactly and stays ordinary HTTP — middleware, logging, proxies all still apply, and Go's standard library is the whole implementation. Polling every 2 seconds is 43,200 requests a day per tablet, most answering "nothing new". WebSockets are for both-directions conversations — Ada and her rider, in WebSockets 1.

   </details>

2. <!-- q: open id="0dd5b67a-05e5-4960-82d3-2c9febb4aeaa" -->
   Why does the stream lift its write deadline — and why only for this one connection?

   <details><summary>Answer</summary>

   The server's `WriteTimeout: 30 * time.Second` promises no response takes longer than 30 seconds to write; a stream takes hours, so without lifting it every screen is cut off at 30 seconds and reconnects forever. `SetWriteDeadline(time.Time{})` through the `ResponseController` lifts it for this connection alone, so every normal route keeps its protection against a handler that never finishes.

   </details>

3. <!-- q: open id="cd254587-1ac3-4b01-89a0-9912817b1dab" -->
   The handler subscribes to the hub *before* reading the snapshot. What goes wrong in the other order — and what duplicate must the screen still handle?

   <details><summary>Answer</summary>

   Snapshot-first leaves a gap: an order paid in the instant between reading the snapshot and subscribing is in neither. Subscribe-first closes the gap — the event waits in the channel — but the screen can then receive `order.paid` for an order already in the snapshot. So every event is handled as "put this card in, replacing any with the same ID", never "add another card".

   </details>

4. <!-- q: open id="6e77a4ad-c363-4fba-b561-1b0cc375c66c" -->
   One tablet's Wi-Fi dies mid-stream, but the connection stays half-open. Why doesn't it freeze every other screen — and how does it eventually recover?

   <details><summary>Answer</summary>

   `Deliver` sends with `select ... default`: a listener whose 32-place channel is full is dropped (channel closed) instead of waited for, so nobody blocks on the dead tablet. Its handler returns, `EventSource` reconnects after 3 seconds, and the fresh snapshot brings it exactly up to date. Slow screens lose their place in line, never their orders.

   </details>

5. <!-- q: open id="e187b756-c801-46ef-890c-59176e0884f7" -->
   The idempotency middleware from Idempotency 1 wraps a route. Why must it never wrap this one?

   <details><summary>Answer</summary>

   It buffers the *whole* answer before sending anything, so it can save and replay it. A stream never finishes, so nothing would ever be sent — and the buffer would grow without bound. Streams need the opposite: write each event now, flush, forget it.

   </details>

## Before moving on
<!-- bite: 97f469b1-872c-4361-89a1-6c4d4af254ce -->

The kitchen stream works on one server: SSE over plain HTTP, flushed per event, deadline lifted for this connection only, subscribed before the snapshot, written by one goroutine, and dropped rather than allowed to freeze the rest. Redis pub/sub messages aren't stored, so the reconnect snapshot is what makes loss impossible.

Two problems remain for real screens: a browser can't send the `Authorization` header on `EventSource`, and a second server's screens know nothing of the first server's hub. Part 2 solves both.

**Next:** [[backend/frameworks/net-http/05-what-real-products-need/049-real-time-2|Real-time Updates 2: Logins, Many Servers and Customers]]. One-use stream tickets, one Redis channel every server listens to, and a stream for customers too.

## Related
<!-- bite: 98da19a5-2008-47e0-84b6-36193164293b -->

- [[backend/frameworks/net-http/05-what-real-products-need/047-short-links-2|Previous: Short Links 2: Hot Links, Click Counts and Many Servers]]
- [[backend/frameworks/net-http/05-what-real-products-need/049-real-time-2|Next: Real-time Updates 2: Logins, Many Servers and Customers]]
- [[backend/frameworks/net-http/02-the-core-backend/004-middleware|Middleware]] — the status recorder and `Unwrap` this stream leans on
- [[backend/frameworks/express/05-what-real-products-need/047-real-time-1|The same lesson in Express]] — the same choices, with `res.write` by hand

## About this lesson
<!-- bite: 16bb4b8e-85f6-47fa-9ef0-76b6da49b257 -->

- **Not run yet:** brought to the standard on 2026-12-11 (question line, picture, tagged quiz) without running the code again.
- **Level:** Intermediate to Advanced. Lesson 48, part 1 of 2 on real-time updates, in [[backend/frameworks/net-http/index|net/http]]. Covers choosing SSE over polling and WebSockets, the SSE wire format, `http.ResponseController` flushing and lifted write deadlines through middleware wrappers, one writing goroutine fed by channels, subscribe-before-snapshot, and a hub that drops slow screens instead of blocking. Written for Go 1.24 or later.
- **History:** split from the old lesson *Real-time Updates* on 2026-12-10 without re-checking; brought to the standard on 2026-12-11. Its ticket and pub/sub halves of the Go list live in [[backend/frameworks/net-http/05-what-real-products-need/049-real-time-2|Real-time Updates 2]].
