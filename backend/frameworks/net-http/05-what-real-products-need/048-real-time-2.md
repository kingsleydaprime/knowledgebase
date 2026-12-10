---
id: 322ab69c-acbe-434e-9c85-142f219b4572
---

# Real-time Updates 2: Logins, Many Servers and Customers

**This lesson carries on from [[backend/frameworks/net-http/05-what-real-products-need/047-real-time-1|Real-time Updates 1: A Stream for the Kitchen]].**

## Step 7: more than one server
<!-- bite: 79a7d5c5-1c9c-4a2f-b29f-0a7617a45a92 -->

So far, the hub knows only its own server's screens. Now think about two servers behind a load balancer:

1. The kitchen tablet is connected to **server A**.
2. Paystack's webhook for Ada's payment lands on **server B**.
3. Server B marks the order paid and tells *its* hub. It has no screens. The tablet, on A, hears nothing.

Each server only knows its own connections. So the news must go through something they all share, and that's Redis **pub/sub**: B **publishes** "order 42 paid" to a channel; A and B both **subscribe** to that channel; each passes it to its own hub. `internal/kitchen/events.go`:

```go
const channel = "kitchen"

// Events publishes kitchen events to Redis, and feeds everything published (by any server) into hub.
type Events struct {
	rdb *redis.Client
	hub *Hub
	log *slog.Logger
}

func NewEvents(rdb *redis.Client, hub *Hub, log *slog.Logger) *Events {
	return &Events{rdb: rdb, hub: hub, log: log}
}

func (e *Events) Publish(ctx context.Context, typ string, data any) error {
	b, err := json.Marshal(Event{ID: newEventID(), Type: typ, Data: data})
	if err != nil {
		return err
	}
	return e.rdb.Publish(ctx, channel, b).Err()
}

// Listen runs until ctx is cancelled. Start it once per server, in its own goroutine.
func (e *Events) Listen(ctx context.Context) {
	sub := e.rdb.Subscribe(ctx, channel)
	defer sub.Close()
	for {
		select {
		case <-ctx.Done():
			return
		case msg, ok := <-sub.Channel():
			if !ok {
				return
			}
			var ev Event
			if err := json.Unmarshal([]byte(msg.Payload), &ev); err != nil {
				e.log.Warn("bad kitchen event", "error", err)
				continue
			}
			e.hub.Deliver(ev)
		}
	}
}

func newEventID() string {
	return strconv.FormatInt(time.Now().UnixMilli(), 10) + "-" + rand.Text()[:4]
}
```

The design keeps Redis connections fixed: **one** subscription per server, however many screens are watching. Each screen is just a channel in the hub. A hundred screens don't mean a hundred Redis connections.

go-redis's `Subscribe` holds a connection of its own, because once a Redis connection subscribes, it can only receive messages. `sub.Channel()` is a Go channel that go-redis fills from a goroutine of its own, and it **reconnects and re-subscribes by itself** if the connection drops. (Messages published while it was disconnected are lost, which is exactly why step 5's snapshot exists.)

The `data` arrives as JSON and is decoded into `any`, so it becomes a `map[string]any`. That's fine: the stream only encodes it again, unchanged.

Which Redis? Pub/sub messages aren't stored, so eviction doesn't matter, but use the **queue** Redis anyway: the cache Redis is allowed to go down without harm (lesson 19), and the kitchen feed shouldn't.

In `run`:

```go
hub := kitchen.NewHub()
events := kitchen.NewEvents(queueRedis, hub, logger)
go events.Listen(ctx)
```

**Publishing.** In the payments service, where `Settle` gets `Paid`, through a small `Kitchen` interface declared in `payments`:

```go
if outcome == Paid {
	// ... queue the receipt, as in lesson 18
	if err := s.kitchen.OrderPaid(ctx, p.OrderID); err != nil {
		s.log.Warn("kitchen not told about payment", "order", p.OrderID, "error", err)
	}
}
```

and in the orders service after a status change, `OrderStatus(ctx, id, status)`. Both end in `events.Publish`. `Settle` also runs in the worker (lesson 18's hourly check), and that's fine: the worker publishes to the same Redis channel, and every API server passes it on. Anything that can publish to Redis can reach the kitchen.

If the publish fails, the order is still paid; the kitchen just doesn't hear about it until its next snapshot. That's why the snapshot matters: **the live feed is a convenience on top of the truth, never the truth itself.** (For extra safety, the screen can reconnect every few minutes on purpose, which gets a fresh snapshot.)

The kitchen's view of an order sends what the kitchen needs (order ID, dish name, quantity, when it was paid, the customer's first name for calling out) and nothing else. No phone numbers on a tablet hanging on a wall that anyone in the shop can read.

## Step 8: logging in a browser stream
<!-- bite: a3f07ff6-1005-4f6c-9122-ec5af88932ff -->

Here's a snag. Every route uses `Authorization: Bearer <token>`. The browser's `EventSource` **can't send custom headers**. Its only option is `new EventSource(url)`.

Three ways out:

1. **Put the access token in the URL**: `?token=eyJ...`. Don't. URLs end up in server logs, proxy logs and browser history, and the token is a 15-minute key to the account.
2. **Use a fetch-based SSE client** in the browser, which can send headers. It works, and some teams prefer it. You lose `EventSource`'s built-in reconnection unless the library rebuilds it.
3. **A short-lived, one-use stream ticket.** The screen asks for a ticket with its normal token, then opens the stream with the ticket.

We'll do 3, because it keeps `EventSource` and keeps tokens out of URLs. `internal/kitchen/tickets.go`:

```go
const ticketTTL = 30 * time.Second

type Tickets struct{ rdb *redis.Client }

func (t *Tickets) Issue(ctx context.Context, who auth.Identity) (string, error) {
	ticket := rand.Text()
	b, _ := json.Marshal(who)
	if err := t.rdb.Set(ctx, "ticket:"+ticket, b, ticketTTL).Err(); err != nil {
		return "", err
	}
	return ticket, nil
}

var ErrBadTicket = apperr.New(apperr.Unauthenticated, "bad-stream-ticket", "Ask for a new stream ticket.")

// RequireTicket turns a one-use ?ticket= into the caller's identity.
func (t *Tickets) RequireTicket(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		ticket := r.URL.Query().Get("ticket")
		b, err := t.rdb.GetDel(r.Context(), "ticket:"+ticket).Bytes()
		var who auth.Identity
		if ticket == "" || err != nil || json.Unmarshal(b, &who) != nil {
			httpx.WriteError(w, r, ErrBadTicket)
			return
		}
		next.ServeHTTP(w, r.WithContext(auth.WithIdentity(r.Context(), who)))
	})
}
```

and the routes, in the kitchen `Register`:

```go
mux.Handle("POST /v2/kitchen/stream-tickets",
	auth.RequirePermission(auth.KitchenWatch)(httpx.HandlerFunc(h.issueTicket)))
mux.Handle("GET /v2/kitchen/orders/stream",
	h.tickets.RequireTicket(auth.RequirePermission(auth.KitchenWatch)(httpx.HandlerFunc(h.stream))))
```

The ticket is still in a URL, so it might be logged, but look at what it's worth to anyone who finds it: it worked for 30 seconds, and only once. **`GETDEL`** reads and deletes in one command, so two requests can't both use it. The identity it carries is the one the access token proved, and `RequirePermission` checks it again on the stream. Store tickets in the **queue** Redis, the one that doesn't evict. And rate-limit the ticket route like login, so nobody can make thousands of them.

(`auth.Identity` has no `json` tags, so it's stored as `{"UserID":3,"Role":"staff"}`. It's our own internal copy, read back by our own code, so Go's field names are fine.)

When `EventSource` reconnects after a drop, it reuses the same URL, with the ticket that's already been used, and gets a 401. So the screen's code listens for the error, fetches a new ticket, and opens a new `EventSource`:

```js
// on the kitchen screen (browser JavaScript)
async function connect() {
  const { data } = await api.post("/v2/kitchen/stream-tickets");
  const source = new EventSource(`/v2/kitchen/orders/stream?ticket=${data.ticket}`);
  source.addEventListener("snapshot", (e) => drawAll(JSON.parse(e.data)));
  source.addEventListener("order.paid", (e) => upsertCard(JSON.parse(e.data)));
  source.addEventListener("order.status", (e) => upsertCard(JSON.parse(e.data)));
  source.onerror = () => {
    source.close();
    setTimeout(connect, 3000);
  };
}
connect();
```

`upsertCard` is step 5's rule in code: put the card in, replacing any with the same ID.

Try it from the terminal. `curl -N` turns off curl's own buffering, so events print as they arrive:

```bash
TICKET=$(curl -s -X POST localhost:8080/v2/kitchen/stream-tickets -H "Authorization: Bearer $STAFF" \
  | grep -o '"ticket":"[^"]*"' | cut -d'"' -f4)
curl -N "localhost:8080/v2/kitchen/orders/stream?ticket=$TICKET"
```

You'll see `retry: 3000` and the snapshot. In another terminal, pay for an order (send the signed webhook from lesson 17), and watch `order.paid` appear in the first. Run the same `curl` again with the same ticket: 401. Okay!!!!! The kitchen is live.

## Step 9: the rest of the app
<!-- bite: b25221c0-0102-4170-8969-f1b1358e4543 -->

A stream holds a connection open for hours. A few things to check:

1. **Timeouts.** `ReadTimeout` and `ReadHeaderTimeout` only limit how long the *request* takes to arrive. A GET has no body, so it arrives at once, and the long *response* is fine once `Open` has lifted the write deadline. A proxy in front may have its own response timeout; the heartbeat keeps most happy, and lesson 28 sets the proxy up properly.
2. **Compression.** Go's server doesn't compress responses by itself. If you ever add compression middleware, it buffers output to compress it, and events get held back: skip it for `text/event-stream`, or let the proxy compress.
3. **Connection count.** Each open stream is one socket and one goroutine. Go is happy with tens of thousands of both. `hub.Connected()` is the number to watch; lesson 27 graphs it.
4. **Shutting down.** When the server stops, `http.Server.Shutdown` waits for active requests to finish, and a stream never finishes by itself, so it would wait until its deadline. Lesson 28 uses `srv.RegisterOnShutdown` to tell every stream "end now", so screens reconnect to a healthy server straight away.

## Step 10: a stream for customers too
<!-- bite: 5f895a58-084b-41a4-93ab-f6fa9b1e63b0 -->

Ada would like to see "Your order is being cooked... Ready!" on her phone. Same building blocks:

1. `GET /v2/orders/{id}/stream`, with a ticket from `POST /v2/orders/{id}/stream-tickets`. Issuing the ticket calls `orders.Service.Get(ctx, actor, id)`, so lesson 13's ownership check runs: Ada can only watch her own order, and someone else's is a 404.
2. A snapshot first (the order's current status), then `order.status` events **for that order only**: the handler's loop skips events whose ID isn't this order's.
3. The server ends the stream itself when the order is `collected`. There's nothing more to say.

Filtering by order ID on each server is fine at Mama Put's size. A very large system would use a Redis channel per order (`order:42`) instead, so each server only receives what its listeners care about.

## Step 11: testing
<!-- bite: 73bb5979-2c39-4304-8f1a-e00761a411b1 -->

1. **The format** is a pure function of what's written: give `sse.Open` an `httptest.NewRecorder()`, `Send("order.paid", map[string]string{"id": "42"}, "1")`, and check the body ends with exactly `id: 1\nevent: order.paid\ndata: {"id":"42"}\n\n`. (`httptest.ResponseRecorder` supports `Flush`, and its `SetWriteDeadline` returns `ErrNotSupported`, so make `Open` tolerate that one error in tests, or test `Send` on a `Stream` built directly.)
2. **The hub**, with no Redis: subscribe, deliver, receive. Then the slow-screen test: subscribe and never read, deliver 33 events, and check the channel was closed and `Connected()` went down.
3. **The route**, through a real server. A recorder can't show events arriving over time, so use `httptest.NewServer(a.Handler)`, `http.Get` the stream URL with a ticket, and read it line by line with a `bufio.Scanner`: first `retry: 3000`, then the snapshot. Then publish through the hub, and check the event arrives. Then close the response body, and check `hub.Connected()` drops back to zero: the leak test.
4. **Tickets**: a ticket works once; the second use is 401; a customer's ticket can't open the kitchen stream (403); an expired ticket is 401 (use a 1-millisecond TTL in the test).

## The Go in this lesson
<!-- bite: 69d3556f-d440-403c-9b10-7d3e0526fbfb -->

1. **`http.NewResponseController(w)`** (Go 1.20): Reaches features of the real connection through any wrappers that have `Unwrap`. `Flush` sends buffered output now; `SetWriteDeadline` changes the write timeout for this response only.
2. **`time.Time{}`**: The zero time. As a deadline, it means "none".
3. **`Unwrap() http.ResponseWriter`** on a wrapper: The convention that lets `ResponseController` find the writer underneath. Write it on every `ResponseWriter` wrapper you make.
4. **One writer goroutine, many senders**: A `ResponseWriter` isn't safe for concurrent use, so other goroutines send on channels and only the handler writes.
5. **`select` with several cases**: Waits for whichever channel is ready first: cancellation, an event, or a tick.
6. **`e, ok := <-ch`**: `ok` is `false` once the channel is closed and empty. That's how a receiver learns "no more".
7. **`select` with `default`**: A send (or receive) that doesn't wait: if it can't happen right now, `default` runs instead.
8. **`map[chan Event]struct{}`**: A set, with channels as keys.
9. **`close(ch)`**: Tells receivers there will be no more values. Only the sender should close a channel, and only once; closing twice panics.
10. **`sync.Once`**: Runs a function at most once, however many times `Do` is called, from however many goroutines.
11. **`atomic.Int64`**: A number many goroutines can add to and read without a mutex.
12. **`rdb.Subscribe(ctx, channel)`** and **`sub.Channel()`**: go-redis's pub/sub. The Go channel delivers `*redis.Message` values; the client reconnects by itself.
13. **`rdb.GetDel(ctx, key)`**: Redis's `GETDEL`: read a key and delete it in one step, so it can only ever be read once.
14. **`curl -N`**: Not Go, but you'll use it: no buffering, so a stream prints as it arrives.

## Your project so far
<!-- bite: 7971834a-4866-4dc6-bd04-c9f3b667905e -->

```text
mama-put/
├── cmd/
│   └── api/main.go                ← hub, kitchen events (Listen goroutine), tickets
└── internal/
    ├── sse/
    │   └── sse.go                 ← NEW: Open (flush, lifted write deadline), Send, Ping
    ├── kitchen/                   ← NEW package
    │   ├── hub.go                 ← Subscribe (buffered, safe to unsubscribe twice), Deliver (drops slow screens)
    │   ├── events.go              ← Publish and Listen on Redis pub/sub
    │   ├── tickets.go             ← Issue, RequireTicket (GETDEL, 30 s)
    │   ├── stream.go              ← subscribe, snapshot, then select on done/events/heartbeat
    │   └── handlers.go            ← POST stream-tickets, GET orders/stream
    ├── auth/
    │   └── policy.go              ← kitchen:watch
    ├── orders/
    │   ├── service.go             ← OpenForKitchen; status changes tell the kitchen
    │   └── handlers.go            ← the customer's own-order stream
    └── payments/
        └── service.go             ← Settle tells the kitchen on Paid
```

## Common mistakes
<!-- bite: 26738310-4c70-4c0e-a497-db5358e8b897 -->

1. **Polling every few seconds "for now".** It becomes most of your traffic. Stream.
2. **Forgetting to flush.** Events sit in Go's buffer and arrive in clumps, or not at all.
3. **Raising the server's `WriteTimeout` for everyone because streams need it.** Lift it per stream with `SetWriteDeadline`.
4. **A `ResponseWriter` wrapper without `Unwrap`.** Flushing fails through it.
5. **Writing to `w` from more than one goroutine.** Events and pings interleave. One writer; everyone else sends on a channel.
6. **No cleanup when the client leaves.** Subscriptions pile up until memory runs out. `defer unsubscribe()` and watch `r.Context().Done()`.
7. **A blocking send to each screen.** One slow tablet freezes everyone. Buffer, and drop the slow.
8. **Trusting the live feed alone.** Pub/sub forgets. Start every connection with a snapshot, and subscribe before reading it.
9. **Access tokens in stream URLs.** Use a one-use, short ticket.
10. **No heartbeat.** Proxies close quiet connections.
11. **Personal details on a shared screen.** First names, not phone numbers.
12. **The idempotency middleware on a stream.** It waits for an end that never comes.

## Check your understanding
<!-- bite: fbe64af7-bcba-4d5c-939d-5d72b5fd8fde -->

1. Why SSE and not WebSockets for the kitchen screen?
2. What would happen to every kitchen screen without `rc.SetWriteDeadline(time.Time{})`, and why is that better than raising the server's `WriteTimeout`?
3. Why does the handler subscribe to the hub *before* reading the snapshot?
4. One tablet's Wi-Fi is so bad that it can't take events as fast as they come. What happens to it, and to the other screens?
5. The kitchen tablet is on server A; Paystack's webhook lands on server B. Follow the event from B to the tablet.
6. Why can't the stream use the access token like every other route, and why is a ticket in the URL acceptable when a token isn't?

<details>
<summary>Answers, after your attempt</summary>

1. The screen only listens; anything it does (marking an order ready) is an ordinary request. SSE is one-way, is plain HTTP so all our middleware and proxies work, needs nothing beyond the standard library, and `EventSource` reconnects by itself.
2. The server would end each stream after 30 seconds of writing, so every screen would disconnect, reconnect and disconnect again. Lifting the deadline for the stream's own connection leaves every other route with its 30-second protection; raising it for the whole server would take that protection away from everything.
3. So nothing falls into the gap. Events from the moment of subscribing wait in the channel while the snapshot is read; anything that happens before the subscription is in the snapshot. The worst case is an event for an order already in the snapshot, which the screen handles by replacing the card.
4. Its channel fills up (32 waiting events). `Deliver` can't send without waiting, so it takes the `default` branch: it removes and closes that channel. The handler sees the channel closed and ends the stream; the tablet reconnects and gets a fresh snapshot. The other screens never wait for it, because `Deliver` never blocks.
5. Server B's `Settle` gets `Paid` and publishes `order.paid` to the `kitchen` channel in Redis. Both servers' `Listen` goroutines receive it from their subscriptions; each calls its own hub's `Deliver`. Server A's hub sends it on the tablet's channel; the tablet's handler goroutine receives it in its `select`, writes it with `Send`, and flushes.
6. Because `EventSource` can't send headers. A token in a URL would be written into logs and history while it's still a 15-minute key to the account. A ticket works only once and only for 30 seconds, so by the time anyone reads it in a log, it's worthless.

</details>

## Practice
<!-- bite: 9f3c857f-c877-47fb-b7ab-b55f52a50100 -->

1. Write the hub tests from step 11, including the slow-screen test and the double-unsubscribe test.
2. Write the stream test through `httptest.NewServer`: the snapshot arrives, a delivered event arrives, and closing the body brings `Connected()` back to zero.
3. Build the customer stream from step 10, and make it end the stream from the server when the order is `collected`.
4. Make the kitchen screen reconnect on purpose every 10 minutes (the server can end the stream after 10 minutes, and `EventSource` reconnects), so even a missed publish is fixed by a fresh snapshot within 10 minutes.
5. Add `GET /v2/admin/streams` for admins, returning `hub.Connected()` for this server.

**Done when** a payment made with lesson 17's signed webhook appears on a `curl -N` kitchen stream within a second; the stream survives longer than 30 seconds (watch the pings); two API servers on different ports both deliver an event published by either; a used ticket gets 401; closing the stream leaves `Connected()` at zero; and `make test` passes.

## Before moving on
<!-- bite: a4244e59-0f75-476c-b020-0fd9419e6b1d -->

Mama Put API now talks first. The kitchen sees each paid order the moment it lands, on every server, through flaky Wi-Fi, with a snapshot so nothing is ever missed, a heartbeat so proxies leave it alone, and a hub that never lets one slow tablet freeze the rest. Ada can watch her own order cook.

That's the end of Part 4: payments, jobs, caching and real-time updates, the things real products need. Part 5 is about other ways to talk to the same app. The phone team says the menu screen makes four requests to draw one page (dishes, their photos, today's specials, the customer's last order) and asks: could they ask for exactly what the screen needs, in one request? That's GraphQL, the next lesson.

## Related
<!-- bite: 43e797f9-1c6d-4aca-9e94-7e7f19933641 -->

- [[backend/frameworks/net-http/06-other-ways-to-talk/051-graphql-1|Next: GraphQL]]
- [[backend/frameworks/express/05-what-real-products-need/047-real-time-1|The same lesson in Express]] — `res.write`, ioredis pub/sub, and `req.on("close")`
- [[backend/frameworks/net-http/02-the-core-backend/004-middleware|Middleware]] — where the status recorder got its `Unwrap`

## About this lesson
<!-- bite: be293f68-a012-4b15-aaf8-ae52ae0ca863 -->

**Level:** Advanced. Lesson 20 of the [[backend/frameworks/net-http/index|net/http]] subject. Written for Go 1.24 or later (`http.ResponseController` needs 1.20), go-redis v9 and Redis 7. Covers polling, SSE and WebSockets, the SSE format, flushing and per-response write deadlines with `ResponseController`, one writer goroutine with `select` over cancellation, events and heartbeats, a hub that drops slow listeners with non-blocking sends, subscribe-then-snapshot, Redis pub/sub across servers, one-use stream tickets with `GETDEL`, and testing streams through a real test server.

Split from the old lesson *Real-time Updates* on 2026-12-10 into 2 parts, without re-checking the content; this is part 2. Earlier parts: [[backend/frameworks/net-http/05-what-real-products-need/047-real-time-1|Real-time Updates 1: A Stream for the Kitchen]].
