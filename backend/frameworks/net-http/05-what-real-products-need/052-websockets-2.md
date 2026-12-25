---
id: f68254d1-b764-4332-a4fa-4a970a8075d9
---

# WebSockets 2: Many Servers, Slow Phones and Missed Messages

**Backpressure is what happens when one side sends faster than the other can receive.**

## Before you start
<!-- bite: dea32f04-edeb-4671-8aae-b5fe370c3bef -->

You should have:

1. The chat from [[backend/frameworks/net-http/05-what-real-products-need/051-websockets-1|WebSockets 1]]: upgrade checks, the protocol, stored-and-numbered messages, rooms on one server.
2. Redis pub/sub from [[backend/frameworks/net-http/05-what-real-products-need/050-real-time-2|Real-time Updates 2]] — one shared channel there; here, one channel per chat.

After this lesson you will be able to:

1. Deliver chat messages across any number of servers with one Redis channel per chat.
2. Make a phone that missed messages notice the gap and fill it, from Postgres.
3. Protect the server from phones that stop reading or send too fast, and close every socket politely on a deploy.

## What backpressure is
<!-- bite: 44d1ad7b-4c56-45b4-84bb-45344a4af905 -->

Ada's phone is connected to server 1. Tunde's is connected to server 2. Tunde types "I'm outside", server 2 stores it, and sends it to everyone in the room, on server 2. Ada hears nothing. How do two servers share one conversation? **The unsent data has to wait somewhere, and for a WebSocket that's in the server's memory, in a buffer for that one connection. Handling backpressure means watching that buffer and doing something before it grows without end.** A phone in a tunnel, or one whose app is frozen, stops reading but stays connected. Everything we send it waits in our memory.

This is part 2 of 2. Part 1 built the chat on one server. Here we spread it across servers, recover from gaps, protect the server from slow and noisy phones, and close politely.

## Where we stopped
<!-- bite: 7b41697a-4734-4af1-9b90-5e264b7a008e -->

`rooms.Send` from Part 1 only knows the sockets on its own server. The kitchen stream had the same problem in Real-time Updates 2, and solved it with one Redis channel, `kitchen`, that every server listens to.

The chat is different in one way: there are hundreds of chats, and each server only has sockets for a few of them. If every server heard every chat message, each would throw most of them away. So each chat gets its own channel, and a server only listens to the chats it has sockets for.

## Think of it like this
<!-- bite: 782897eb-ba9f-4a91-b14d-68153cd1369b -->

Mama's shop has two counters, one at the front and one at the back. Ada is at the front, Tunde is at the back. When Tunde says something for Ada, the back counter doesn't shout it to the whole shop. It writes it on the board for "order 42", and whoever is serving anyone in order 42 reads that board.

And the board has a number on each line. If Ada sees line 9 and then line 12, she knows she missed two, and asks for them.

**Where the picture stops working.** Mama's board keeps every line. Redis pub/sub keeps nothing: a message published while a server isn't listening is simply gone. That's why Postgres, not Redis, is where messages live, and the numbers let a phone ask Postgres for what it missed.

## Terms used in this lesson
<!-- bite: d74d2f08-d74d-4795-bcdf-3399c1361884 -->

1. **Channel**: This is a name in Redis pub/sub. Messages published to it go to whoever is subscribed at that moment, and are not kept.
2. **Gap**: This is when a phone receives message 12 but has only shown up to 9. Messages 10 and 11 are missing.
3. **Pending bytes**: This is how many bytes are waiting to be sent on one socket — queued in our writer goroutine, in our memory, counted as we enqueue.
4. **Close code**: This is a number sent when a WebSocket closes, saying why. `1001` means "going away" (a server restarting), `1008` means "policy violation", and `1013` means "try again later".
5. **Jitter**: This is a random extra wait added to each retry, so thousands of phones don't all retry at the same moment.

## Step 1: one channel per chat
<!-- bite: 7bf30ebe-866e-4689-a926-4675edce7a56 -->

`internal/chat/bus.go`, on the queue Redis (the one that must not evict, already carrying tickets):

```go
package chat

// Bus carries chat messages between servers: one Redis channel per chat,
// subscribed only while this server has sockets in that chat.
type Bus struct {
	pub    *redis.Client // publishes
	sub    *redis.Client // the subscribing connection (go-redis multiplexes it)
	log    *slog.Logger
	mu     sync.Mutex
	ByChat map[int64]map[uint64]func(ServerMessage) // orderID -> listenerID -> deliver
	nextID uint64
	pubsub *redis.PubSub
}

func NewBus(pub, sub *redis.Client, log *slog.Logger) *Bus {
	b := &Bus{pub: pub, sub: sub, log: log, ByChat: map[int64]map[uint64]func(ServerMessage){}}
	b.pubsub = sub.Subscribe(context.Background())
	go b.listen()
	return b
}

func channelOf(orderID int64) string { return fmt.Sprintf("chat:%d", orderID) }

// Publish puts a stored message on its chat's channel.
func (b *Bus) Publish(ctx context.Context, orderID int64, msg ServerMessage) error {
	raw, err := json.Marshal(msg)
	if err != nil {
		return err
	}
	return b.pub.Publish(ctx, channelOf(orderID), raw).Err()
}

// Join registers this socket's deliver function for one chat, subscribing
// to its channel if this server wasn't listening yet. The returned leave
// unsubscribes when the last socket for the chat goes.
func (b *Bus) Join(ctx context.Context, orderID int64, deliver func(ServerMessage)) (func(), error) {
	b.mu.Lock()
	b.nextID++
	id := b.nextID
	room := b.ByChat[orderID]
	if room == nil {
		room = map[uint64]func(ServerMessage){}
		b.ByChat[orderID] = room
	}
	first := len(room) == 0
	room[id] = deliver
	b.mu.Unlock()

	if first {
		if err := b.pubsub.Subscribe(ctx, channelOf(orderID)); err != nil {
			return nil, err
		}
	}
	return func() {
		b.mu.Lock()
		delete(room, id)
		last := len(room) == 0
		if last {
			delete(b.ByChat, orderID)
		}
		b.mu.Unlock()
		if last {
			_ = b.pubsub.Unsubscribe(context.Background(), channelOf(orderID))
		}
	}, nil
}

func (b *Bus) listen() {
	for m := range b.pubsub.Channel() {
		orderID, err := strconv.ParseInt(strings.TrimPrefix(m.Channel, "chat:"), 10, 64)
		if err != nil {
			continue
		}
		var msg ServerMessage
		if json.Unmarshal([]byte(m.Payload), &msg) != nil {
			continue
		}
		b.mu.Lock()
		listeners := make([]func(ServerMessage), 0, len(b.ByChat[orderID]))
		for _, fn := range b.ByChat[orderID] {
			listeners = append(listeners, fn)
		}
		b.mu.Unlock()
		for _, fn := range listeners {
			fn(msg)
		}
	}
}
```

## Step 1: how the bus works
<!-- bite: 81f7da08-7fc5-404d-8ef2-160cb46aa81e -->

1. **Subscribe on the first, unsubscribe on the last.** A server subscribes to `chat:42` when its first socket for order 42 joins, and unsubscribes when the last one leaves. Redis only sends a server the chats it's serving.
2. **Still one subscribing connection per server.** go-redis's `PubSub` multiplexes any number of channels over one connection. A thousand open chats are a thousand channels on one connection, not a thousand connections.
3. **Everything goes through Redis, even on the same server.** After `Store`, the server doesn't call its own rooms directly; it publishes, and every subscribed server, its own included, passes the message to its sockets. One path means a message can't be delivered twice on the sender's server, or skipped on the other.

In `onConnection`, `rooms.Join` becomes `bus.Join(orderID, func(m ServerMessage) { deliver(state, m) })` — `deliver` is Step 3's bounded writer — and after a successful `Store`:

```go
// ack goes straight to the sender's socket (through its writer queue)
state.enqueue(ServerMessage{Type: "ack", ClientID: msg.ClientID, Seq: res.Message.Seq})
if res.Stored {
	if err := h.bus.Publish(ctx, ct.OrderID, messageOf(res.Message)); err != nil {
		h.log.Warn("chat publish failed; gaps will heal it", "order", ct.OrderID, "error", err)
	}
}
```

The message is published **after** it's stored. If the publish fails, the message isn't lost; it's in Postgres, and Step 2's gap check will fetch it. Real-time Updates 1 said the same about the kitchen: the live feed is a convenience on top of the truth.

## Seeing two servers share a chat
<!-- bite: 305fac8f-8d1f-45f9-9fa1-68a01b378e38 -->

Tunde on server 2, Ada on server 1.

![Ada is connected to server 1 and her rider Tunde to server 2: server 2 stores Tunde's message, then publishes it on the Redis channel chat:42; each server subscribed to chat:42 when its first member of that chat joined, and passes the message to its own sockets in room 42](../../../images/nh-ws-servers.svg)

Does the load balancer need **sticky sessions**, always sending Ada to the same server? No. A WebSocket stays on the server it connected to for its whole life anyway. When it reconnects, it can land anywhere, because nothing about the chat lives in one server's memory: messages are in Postgres, delivery is through Redis, and the ticket is in Redis too.

## Step 2: noticing a gap
<!-- bite: 07bd0482-6a3b-41ec-955e-93dc163c0122 -->

Messages can still go missing on the way to a phone: a publish that failed, a moment when Redis restarted and a server was briefly unsubscribed, or a phone whose connection dropped and came back. Each message has a number, so the phone can tell.

The phone keeps `last`, the number of the last message it showed. When a message arrives:

1. **Number ≤ `last`**: a repeat. Ignore it.
2. **Number = `last` + 1**: show it, and add one to `last`.
3. **Number > `last` + 1**: a gap. Hold the message, and send `{ "type": "history", "after": last }`. Part 1's `history` answers with everything after `last`, and the phone shows them in order, then the one it was holding.

The same `after` is used when the phone reconnects: `wss://mamaput.example/v2/chat?ticket=...&after=9`. A rider back from a tunnel gets exactly what he missed, no more.

None of this is new server code. Part 1 already numbered messages and answered `history`. The numbers were the plan all along.

## Seeing a gap filled
<!-- bite: b498b355-d7ec-4cb9-bcbc-0a4138a146a0 -->

Tunde's phone, after a moment without signal.

![Tunde's phone has shown up to message 9 when message 12 arrives: 10 and 11 are missing, so it holds 12 and asks for history after 9; 10 and 11 come back, and the phone shows 10, 11, 12 in order; a repeat of 11 later is ignored](../../../images/nh-chat-gap.svg)

## Step 3: a phone that stops reading
<!-- bite: d169ddb8-0c7f-405c-95e6-cd49c06bb659 -->

Part 1 wrote straight to the socket, because coder/websocket makes concurrent writes safe. That stops being safe enough the moment a phone stops reading: writes block in the library's buffers, in our memory, and nobody is counting. So from here, every socket gets its own writer goroutine and a queue we can measure:

```go
// connState is one socket's outbound side: a queue and the bytes in it.
type connState struct {
	c       *websocket.Conn
	pending atomic.Int64 // bytes queued but not yet written
	out     chan []byte
	done    chan struct{}
}

func newConnState(c *websocket.Conn) *connState {
	st := &connState{c: c, out: make(chan []byte, 64), done: make(chan struct{})}
	go st.writeLoop()
	return st
}

func (s *connState) writeLoop() {
	for {
		select {
		case <-s.done:
			return
		case b := <-s.out:
			s.pending.Add(-int64(len(b)))
			if err := s.c.Write(context.Background(), websocket.MessageText, b); err != nil {
				return
			}
		}
	}
}

func (s *connState) enqueueMsg(m ServerMessage, typing bool) {
	raw, _ := json.Marshal(m)
	if s.pending.Load() > closeAtBytes {
		_ = s.c.Close(websocket.StatusTryAgainLater, "too slow")
		return
	}
	if typing && s.pending.Load() > dropTypingBytes {
		return // a minute-old "typing..." is worthless; skip it
	}
	s.pending.Add(int64(len(raw)))
	select {
	case s.out <- raw:
	default: // queue full: same medicine as the kitchen hub — drop, the phone resyncs
		s.pending.Add(-int64(len(raw)))
		s.c.CloseNow()
	}
}

const (
	dropTypingBytes = 64 << 10  // 64 KiB waiting: stop sending things that don't matter
	closeAtBytes    = 1 << 20   // 1 MiB waiting: this phone isn't reading
)
```

The pending count is incremented on enqueue and decremented when the writer picks the message up — bytes *waiting*, which is exactly the buffer that grows when a phone stops reading. (Messages already in the library's hands are a bounded, small number by comparison.)

The protocol gains a third type, relayed but never stored — Ada's app showing "Tunde is typing…":

```go
case "typing":
	h.bus.Publish(ctx, ct.OrderID, ServerMessage{Type: "typing", SenderID: ct.Who.UserID})
```

## Step 3: why close, not wait
<!-- bite: a91e03b2-43dd-4d60-bcd4-f11234878c06 -->

Three levels, from cheap to drastic:

1. **Drop what doesn't matter.** A typing indicator from a minute ago is useless. Skip it once the buffer is backing up (past 64 KiB).
2. **Keep what does.** Chat messages are always queued, until the hard limit.
3. **Close at the hard limit.** `1013` tells a well-behaved app "try again later". It reconnects with `after=last` and gets every stored message from Postgres, which is cheaper and safer than our memory holding them.

Closing feels harsh, but look at the alternative: one stuck phone holding a megabyte, then ten, then a hundred, until the server dies and *every* chat on it drops. Closing one slow phone protects all the others. And because messages live in Postgres, the closed phone loses nothing.

## Seeing backpressure
<!-- bite: 28ba4109-41c8-442f-bcaa-f1bb7e694d6f -->

One phone that stopped reading, while typing updates keep coming.

![A phone that stops reading: the server keeps sending 10 small updates a second, 200 bytes each, and they pile up in that socket's queue at 2,000 bytes a second; at the 1 MiB cap, after about 8.7 minutes (about 524 seconds), the server closes it with 1013 so memory can't grow without end; the phone reconnects with after=last and catches up](../../../images/nh-backpressure.svg)

## Step 4: a phone that sends too fast
<!-- bite: 5a841a48-baf2-4fb7-b45b-aafb7a7dd5ab -->

The other direction needs limits too, and Security 1's rate limiter doesn't run here — it wraps HTTP handlers, and there is no handler in a read loop. Per connection, a small **token bucket**: the bucket holds 10 tokens and gains 5 a second, and each message spends one:

```go
type bucket struct {
	mu     sync.Mutex
	tokens float64
	last   time.Time
	now    func() time.Time
}

func newBucket(now func() time.Time) *bucket {
	return &bucket{tokens: 10, last: now(), now: now}
}

func (b *bucket) take() bool {
	b.mu.Lock()
	defer b.mu.Unlock()
	t := b.now()
	b.tokens = min(10, b.tokens+t.Sub(b.last).Seconds()*5)
	b.last = t
	if b.tokens < 1 {
		return false
	}
	b.tokens--
	return true
}
```

Ten quick messages are fine (a burst of "ok" "ok" "coming"), then five a second. A message with no token gets `{ "type": "error", "code": "slow-down" }` through its writer queue; twenty refusals in a row close the socket with `1008` (`websocket.StatusPolicyViolation`).

Two more counts, each a map or counter that goes up on connect and down on close:

1. **Sockets per user**: at most 5. One person rarely needs more, and a script opening thousands is refused at the upgrade with `429` — checked *before* the ticket is redeemed, so a refused script doesn't burn one.
2. **Sockets per server**: an `atomic.Int64` like the kitchen hub's `Connected()`, which [[backend/frameworks/net-http/08-production/077-observability-2|Observability 2]] graphs. A line that only goes up is a leak.

## Step 5: closing politely on a deploy
<!-- bite: 9acff3dc-e689-4f9a-896f-061e2852f34f -->

When a server stops, its sockets would otherwise just break. Close them on purpose, with `1001`, "going away", so apps know to reconnect, to another server. The chat server keeps a set of live states (added and removed with the room join/leave), and shutdown walks it:

```go
// CloseAll closes every socket on this server with 1001.
func (h *Handler) CloseAll() {
	for _, st := range h.liveStates() {
		close(st.done)
		_ = st.c.Close(websocket.StatusGoingAway, "server restarting")
	}
}
```

[[backend/frameworks/net-http/08-production/086-production-config-and-docker-1|Production Config and Docker 1]]'s shutdown calls it beside ending the SSE streams — registered with `RegisterOnShutdown`, so it runs while HTTP is draining, not after.

Now picture a server with 3,000 phones going away at once. If every app reconnects immediately, 3,000 upgrades hit the remaining servers in the same second, each with a ticket request and a history read. So the app waits before reconnecting, longer after each failure, with **jitter**:

```js
// in the app: the wait before reconnect attempt n (0, 1, 2, ...)
const wait = Math.min(30_000, 1000 * 2 ** n) * (0.5 + Math.random() / 2);
```

1, 2, 4, 8 seconds, up to 30, each scaled by a random 50–100%. The 3,000 reconnects spread over a few seconds instead of landing together.

## Step 6: testing
<!-- bite: 6727519b-bb79-45f1-b552-152dd68bc39a -->

Real sockets, real Redis, two copies of the app in one test:

1. **Refused upgrades**: start the app on `httptest.NewServer`, dial with no ticket and check 401; with a bad `Origin`, 403; a sixth socket for one user, 429.
2. **Two servers, one chat**: start two copies of the app sharing the test Redis and database. Connect Ada to one and Tunde to the other (`websocket.Dial`). Tunde sends; Ada receives the message with the right number.
3. **Gaps**: send three messages, connect a new socket with `after=1`, and check it receives exactly 2 and 3.
4. **Slow phone**: call `enqueueMsg` on a state whose writer is blocked, with pending over 1 MiB, and check the socket was closed with 1013; at 100 KiB pending, check a typing message was dropped and a chat message queued.
5. **The bucket**, with a fake clock: 10 messages pass at once, the 11th doesn't, and one more passes 200 ms later (5 a second is one token every 200 ms).

## The Go in this lesson
<!-- bite: 13bf0848-6d9b-4d15-8fe9-d50398da2797 -->

1. **One `PubSub`, many channels**: go-redis multiplexes subscriptions over a single connection; `Subscribe`/`Unsubscribe` add and remove channels on it at runtime. Listener bookkeeping (first/last) is ours.
2. **A writer goroutine owns writes once backpressure matters**: even with a concurrent-write-safe library, the queue is where counting, dropping and closing can happen. `atomic.Int64` carries the pending byte count between goroutines.
3. **`min(10, ...)`**: Go 1.21's builtin `min` for the token bucket's cap — no helper needed.
4. **`websocket.StatusGoingAway` / `StatusTryAgainLater` / `StatusPolicyViolation`**: Close codes as named constants. The phone's reconnect logic keys off them, so they are part of the protocol.
5. **Parse the channel back to an order**: `chat:42` → 42 with `TrimPrefix` + `ParseInt`. Channel names are ours; treating them as data, not config, keeps the dispatch one line.

## Your project so far
<!-- bite: a562eb83-c2de-4a66-a4fd-187384b394ca -->

```text
mama-put/
├── cmd/worker or api run         ← builds the chat bus (queue Redis); CloseAll joins the shutdown
└── internal/
    └── chat/
        ├── bus.go                 ← NEW: one Redis channel per chat; subscribe on first, unsubscribe on last
        ├── chat.go                ← per-user socket limit (429 at the upgrade, before redeeming); socket count
        ├── deliver.go             ← NEW: writer queue; drop typing at 64 KiB, close 1013 at 1 MiB
        ├── bucket.go              ← NEW: 10 tokens, 5 a second; 20 refusals close with 1008
        ├── close.go               ← NEW: 1001 to every socket on shutdown
        ├── protocol.go            ← typing messages (relayed, never stored)
        └── *_test.go              ← NEW: refused upgrades, two servers, gaps, slow phones, the bucket
```

Only the new and changed files are shown. Part 1's `rooms.go` is gone; the bus does its job, and `deliver` does the writing.

## Common mistakes
<!-- bite: cf77e5f6-777a-4c94-826a-ba934e213824 -->

1. **Delivering locally and through Redis.** The sender's server sends the message twice. Pick one path, and make it Redis.
2. **Treating Redis pub/sub as storage.** It keeps nothing. Store first, publish second, and let numbers find the gaps.
3. **Writing without counting the queue.** One stuck phone can slowly use up the server's memory. Measure pending bytes; drop typing, then close.
4. **Relying on the HTTP rate limiter.** It never sees WebSocket messages. Limit per connection yourself.
5. **Reconnecting at once, with no jitter.** After a deploy, every phone arrives together.

## Check your understanding
<!-- bite: 0a157567-6cec-45ab-a255-cecb4fd57f76 -->

Try each one before you open the answer.

1. <!-- q: open id="2b170bf7-358e-4f49-80ac-6762a0e14e49" -->
   Server 1 has sockets for orders 42 and 43. Server 2 has sockets for 42 and 44. Which `chat:` channels is each subscribed to? When Tunde, on server 2, sends a message in order 42, which servers receive it from Redis?

   <details><summary>Answer</summary>

   Server 1: `chat:42` and `chat:43`. Server 2: `chat:42` and `chat:44`. A message published on `chat:42` goes to both servers, and each passes it to its own sockets in order 42, including server 2's, which is how Tunde's own other devices hear it.

   </details>

2. <!-- q: mcq id="a630925e-51bf-41fa-9dc6-7601dd3e0770" -->
   Server 2 stores Tunde's message as number 11, then the publish to Redis fails. What happens to the message?

   - [x] It's in Postgres; Ada's phone fetches it when it notices a gap or reconnects
   - [ ] It's lost, because pub/sub keeps nothing
   - [ ] Redis keeps it until the publish works
   - [ ] Tunde's phone sends it again with a new number

   <details><summary>Answer</summary>

   It was stored before publishing, so it's safe. When message 12 reaches Ada, her phone sees the gap after 10 and asks for history; or her next reconnect with `after=10` brings it.

   </details>

3. <!-- q: open id="602f9e0b-8db3-4563-afee-5a051cbf712c" -->
   A phone has shown up to message 9. It receives 12, then 10, then 11, then 11 again. What does it show, and when?

   <details><summary>Answer</summary>

   On 12 it shows nothing yet: it holds 12 and asks for history after 9. On 10 it shows 10. On 11 it shows 11 and then the held 12. The second 11 is ≤ `last` (now 12), so it's ignored.

   </details>

4. <!-- q: exact id="6b1fd77b-3d1f-4f89-bc90-a0faec65c5c3" answer="524" accept="525|524s|about 524" -->
   A phone stops reading while the server sends it 10 typing updates a second, 200 bytes each, and the typing limit is turned off. How long, in seconds, until its buffer passes 1 MiB (1,048,576 bytes)? What does the server do then?

   <details><summary>Answer</summary>

   It grows by 10 × 200 = 2,000 bytes a second, so 1,048,576 ÷ 2,000 ≈ 524 seconds, about 8.7 minutes. Then `deliver` closes the socket with `1013`, and the phone reconnects later and catches up from Postgres.

   </details>

5. <!-- q: mcq id="0477f3e1-ec1f-424d-bf4b-22f7ee848a8c" -->
   Does the load balancer need sticky sessions for the chat?

   - [x] No: a socket stays on one server anyway, and a reconnect can land anywhere because messages live in Postgres and travel through Redis
   - [ ] Yes, or messages would go to the wrong server
   - [ ] Yes, because tickets only work on the server that made them
   - [ ] No, because WebSockets don't go through load balancers

   <details><summary>Answer</summary>

   No. One connection never moves between servers. And no chat state lives in a server's memory: the ticket is in Redis, the messages are in Postgres, and delivery goes through Redis channels.

   </details>

## Practice
<!-- bite: 355ad50d-c7f2-405d-93cf-bbf8eb03af65 -->

1. Write the bus tests against a test Redis: join two listeners on one server for order 42 and one for 43, publish to 42, check only the two 42 listeners fire; leave both 42s and check the server unsubscribed (a publish then reaches nobody, and `PUBSUB CHANNELS` is empty for it).
2. Write the two-server test from Step 6, including the failed-publish case (stop the subscriber's Redis briefly, or publish nothing for one stored message, then send the next and check the phone's history request fills the gap).
3. Build the phone-side gap logic from Step 2 in the test client: hold, request, show in order, ignore repeats — with the exact 12, 10, 11, 11 sequence from the quiz.
4. Add typing-indicator plumbing end to end (client sends at most one `typing` per 2 seconds; server relays, never stores) and check a database query counter sees no writes for typing.
5. Wire `CloseAll` into shutdown and test it: connect three sockets, call it, check each sees close code 1001, then reconnects land on a fresh server.

**Done when** Ada on one server and Tunde on another chat seamlessly; a message whose publish failed still arrives via the gap fill; a socket that stops reading is closed at 1 MiB and resyncs clean; a flooding socket is slowed, then closed at twenty refusals; a deploy closes every socket with 1001 and the phones return with jitter instead of a stampede; and `make test` passes.

## Before moving on
<!-- bite: 199136fb-4a3c-4ce0-a90a-6b29baa6ed77 -->

The chat works everywhere real products need it to: across servers over per-chat channels, healed by sequence numbers when anything is missed, bounded in both directions so one bad phone can't hurt the rest, and closed politely when the server goes away. Ada and her rider can find the gate.

That closes Part 4's real-time pair — SSE for listening, WebSockets for talking — and with short links, the whole of what real products need, lesson by lesson. Part 5 is about other ways to talk to the same app, starting with GraphQL.

**Next:** [[backend/frameworks/net-http/06-other-ways-to-talk/053-graphql-1|GraphQL 1: A Schema on the Same Services]]. One endpoint, ask for exactly what the screen needs — and the N+1 problem that brings with it.

## Related
<!-- bite: 7e51e245-6e8f-4595-bf2c-f57bcdda3ae3 -->

- [[backend/frameworks/net-http/05-what-real-products-need/051-websockets-1|Previous: WebSockets 1: A Chat Between Ada and Her Rider]]
- [[backend/frameworks/net-http/06-other-ways-to-talk/053-graphql-1|Next: GraphQL 1: A Schema on the Same Services]]
- [[backend/frameworks/net-http/05-what-real-products-need/050-real-time-2|Real-time Updates 2]] — the one-channel version of this bus
- [[backend/frameworks/express/05-what-real-products-need/051-websockets-2|The same lesson in Express]] — `bufferedAmount` instead of a counted queue

## About this lesson
<!-- bite: 7d0f7450-8743-4886-a1b2-3c4e5d6f7a8b -->

- **Not run yet:** written on 2026-12-11 from the Express version, in Go with `coder/websocket`, without running the code. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 52, part 2 of 2 on WebSockets, in [[backend/frameworks/net-http/index|net/http]]. Covers one Redis channel per chat (subscribe on first socket, unsubscribe on last), store-then-publish with sequence-number gap filling, a counted writer queue per socket (drop typing at 64 KiB, close 1013 at 1 MiB), per-connection token buckets and socket limits, and 1001 shutdowns with jittered reconnects. Written for Go 1.24 or later, go-redis v9 and `coder/websocket`.
- **History:** planned from the Express lesson list on 2026-12-10 as a stub; written on 2026-12-11.
