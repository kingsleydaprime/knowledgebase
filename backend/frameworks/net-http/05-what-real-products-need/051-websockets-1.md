---
id: 23669531-1f6d-40ce-925f-0187855dec42
---

# WebSockets 1: A Chat Between Ada and Her Rider

**A WebSocket is one connection that stays open, where either side can send a message at any moment.**

## Before you start
<!-- bite: 2e458177-00b1-4603-b013-71a5ba202320 -->

You should have:

1. The kitchen stream and its one-use tickets from [[backend/frameworks/net-http/05-what-real-products-need/050-real-time-2|Real-time Updates 2]] — the chat ticket is the same trick, with an order attached.
2. The policy with `Can` from [[backend/frameworks/net-http/04-who-can-do-what/030-authorization-2|Authorization 2]], which gains one row today.
3. `SELECT ... FOR UPDATE` from [[backend/frameworks/net-http/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]] — it numbers the messages.

After this lesson you will be able to:

1. Accept a WebSocket next to net/http, and decide who may connect before the upgrade.
2. Check every message a client sends, with a small protocol decoded by hand.
3. Store each message once, numbered in order, even when a phone sends it twice, and keep dead connections from piling up.

## What a WebSocket is
<!-- bite: d68f05ab-93ef-48be-91c0-f2dda08b3bb7 -->

Mama now has her own riders. Tunde is outside Ada's estate and can't find the gate. Ada wants to type "the gate is on the left", and see "I'm outside" come back a second later. The kitchen stream only talks one way. What does a conversation need? **A WebSocket starts as an ordinary HTTP request asking to "upgrade"; the server answers `101 Switching Protocols`, and from then on the connection carries small messages, called frames, in both directions, with no more requests and responses.** SSE is the server talking and the browser listening. A WebSocket is both talking.

This is part 1 of 2. Here we build the chat on one server: who may connect, the messages, storing them in order, and noticing dead phones. Part 2 spreads it over many servers and handles slow phones and missed messages.

## Where we stopped
<!-- bite: a8925b3c-e137-4fdd-946d-f5ccc74619b2 -->

Real-time Updates 1 compared the options and chose SSE for the kitchen, because the kitchen only listens. It said: choose WebSockets when you really need both directions, Ada chatting with her rider, say. That's now. (It also named the Go library: `github.com/coder/websocket`, the maintained, context-based one — `go get github.com/coder/websocket`.)

A chat sends many small messages both ways, and each one should arrive in well under a second. With SSE, every message from Ada would be a separate `POST`, with headers and a new request each time. With a WebSocket, it's a few bytes on a connection that's already open.

## Think of it like this
<!-- bite: ad4178f4-c9ea-4269-a494-46dd1c0d68a1 -->

SSE is the radio in Mama's kitchen. The station talks, everyone listens, and nobody can talk back through the radio. To ask something, you pick up the phone.

A WebSocket is the phone call itself. Once Tunde answers, either of them can speak whenever they like, until one hangs up.

**Where the picture stops working.** On a phone call, you know at once if the line goes dead. A WebSocket can die quietly: Tunde rides under a bridge, his phone loses signal, and our server may not find out for minutes. Step 6 is about noticing.

## Terms used in this lesson
<!-- bite: ac30cff5-878f-46ac-a58c-78d048fc76e8 -->

1. **Upgrade**: This is the HTTP request that asks to switch the connection to the WebSocket protocol. It carries `Upgrade: websocket`.
2. **Frame**: This is one WebSocket message on the wire, with a small header saying how long it is and what kind it is.
3. **Room**: This is the set of connections that should receive the same messages. Here, one room per order: the customer and the rider.
4. **Acknowledgement (ack)**: This is the server's reply "I stored your message, it's number 7", so the phone knows it doesn't need to send it again.
5. **Ping and pong**: These are tiny control frames. The server sends a ping; a live client answers pong automatically. No pong means the connection is dead.

## Step 1: riders and chats
<!-- bite: 048c9c05-0cc0-4dd7-a744-2d8a31744cc1 -->

`migrations/013d_riders_and_chat.sql`:

```sql
ALTER TABLE users DROP CONSTRAINT IF EXISTS users_role_check;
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
  body      text    NOT NULL CHECK (length(body) BETWEEN 1 AND 4000),
  sent_at   timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (order_id, seq),
  UNIQUE (order_id, sender_id, client_id)        -- a resend is recognised, never stored twice
);
```

(If your `006_create_users` migration named the role check differently, drop that name instead — the point is the constraint gains `rider`.)

`auth.RoleRider` joins the role constants in [[backend/frameworks/net-http/04-who-can-do-what/026-authentication-1|Authentication 1]] (and `Valid()` learns it), `Order` gains `RiderID *int64`, and staff assign a rider with `POST /v2/orders/{id}/rider`, body `{"riderId": 31}`, guarded by the existing `OrderUpdateStatus` action. The service sets `orders.rider_id` and creates the order's `chats` row (`INSERT ... ON CONFLICT DO NOTHING`).

And one new rule in [[backend/frameworks/net-http/04-who-can-do-what/029-authorization-1|Authorization 1]]'s policy, checked against the order. Lossily, the policy's `Resource` only knows an owner today, so it gains a second field:

```go
type Resource struct {
	OwnerID  *int64 // who it belongs to; nil when it belongs to nobody
	RiderID  *int64 // the order's rider; nil when unassigned
}

func isRider(actor Identity, res Resource) bool {
	return actor.UserID > 0 && res.RiderID != nil && *res.RiderID == actor.UserID
}

// in rules, beside OrderRead:
ChatJoin: func(a Identity, r Resource) bool { return owns(a, r) || isRider(a, r) },
```

Staff aren't in the chat. It's between Ada and Tunde; that's a privacy choice Mama made, and it's written in the policy where anyone can see it. (The policy's completeness test still passes: `ChatJoin` is added to `AllActions` with its rule.)

## Step 2: logging in before the upgrade
<!-- bite: 4bc9689e-e5af-4f0a-9c13-296b47f28a45 -->

A browser's `WebSocket` can't send an `Authorization` header, just like `EventSource`. So the chat uses Real-time Updates 2's answer: a one-use ticket, now carrying the order. The kitchen `Tickets` type grows a sibling, in `internal/kitchen/tickets.go` or the new chat package:

```go
type ChatTicket struct {
	Who     auth.Identity `json:"who"`
	OrderID int64         `json:"orderId"`
}

func (t *Tickets) IssueForChat(ctx context.Context, who auth.Identity, orderID int64) (string, error) {
	ticket := rand.Text()
	b, _ := json.Marshal(ChatTicket{Who: who, OrderID: orderID})
	if err := t.rdb.Set(ctx, "chat-ticket:"+ticket, b, ticketTTL).Err(); err != nil {
		return "", err
	}
	return ticket, nil
}

// Redeem reads a chat ticket once (GETDEL) and returns who it was issued to.
func (t *Tickets) Redeem(ctx context.Context, ticket string) (ChatTicket, error) {
	if ticket == "" {
		return ChatTicket{}, ErrBadTicket
	}
	b, err := t.rdb.GetDel(ctx, "chat-ticket:"+ticket).Bytes()
	var ct ChatTicket
	if err != nil || json.Unmarshal(b, &ct) != nil {
		return ChatTicket{}, ErrBadTicket
	}
	return ct, nil
}
```

The ticket route checks the rule when the ticket is *made*, so the upgrade handler never touches the policy:

```go
// POST /v2/chat-tickets  {"orderId": 42}   (RequireUser)
order, err := orders.GetForChat(ctx, who, body.OrderID) // 404 unless ChatJoin allows it
ticket, err := tickets.IssueForChat(ctx, who, order.ID)
```

`GetForChat` loads the order and asks the policy: `auth.Can(actor, auth.ChatJoin, auth.Resource{OwnerID: order.CustomerID, RiderID: order.RiderID})`. No rule, no chat: the same 404 as "no such order", so order IDs can't be probed.

## Step 2: the upgrade
<!-- bite: 296cead7-4303-457e-9f40-e996b3380b23 -->

In Go the upgrade is an ordinary handler — which feels like a gift after the Express version, where no middleware runs at all. It is still true that our chain's `Authenticate` expects a header this request hasn't got, so the checks are written by hand, in order, before `websocket.Accept`:

```go
// internal/chat/chat.go — GET /v2/chat?ticket=...&after=9
func (h *Handler) chat(w http.ResponseWriter, r *http.Request) error {
	// 1. The Origin. A browser always sends the page's origin with a WebSocket
	// request, and unlike fetch there is no CORS here: any website can try to
	// open a socket to our server from Ada's browser. (A phone app sends no
	// Origin; it is held to the ticket instead.)
	if origin := r.Header.Get("Origin"); origin != "" {
		u, err := url.Parse(origin)
		if err != nil || (u.Hostname() != r.Host && !h.allowedOrigins[u.Hostname()]) {
			w.WriteHeader(http.StatusForbidden)
			return nil
		}
	}

	// 2. The ticket, used exactly once. Nothing is checked after this that
	// the ticket didn't already establish.
	ct, err := h.tickets.Redeem(r.Context(), r.URL.Query().Get("ticket"))
	if errors.Is(err, kitchen.ErrBadTicket) {
		w.WriteHeader(http.StatusUnauthorized)
		return nil
	}
	if err != nil {
		return err
	}

	// 3. Upgrade. Accept also verifies Origin itself (the request host is
	// always allowed; OriginPatterns lists any others) — defence in depth.
	c, err := websocket.Accept(w, r, &websocket.AcceptOptions{
		OriginPatterns: h.originPatterns,
	})
	if err != nil {
		return nil // Accept wrote the refusal (bad handshake, bad origin)
	}
	c.SetReadLimit(16 << 10) // a chat message is never 16 KB of anything
	h.onConnection(c, ct, r.URL.Query().Get("after"))
	return nil
}
```

Two Go details matter. After `Accept`, the connection is hijacked: `r.Context()` can behave surprisingly, so the connection's context is `context.Background()`-derived, never the request's (the library's own docs warn about exactly this). And `SetReadLimit` is Security 2's body limit for sockets: a frame over 16 KB closes the connection before we've read it into memory.

## Step 2: what the upgrade checks
<!-- bite: 2b11b639-4ae3-4c65-891c-7d711963f611 -->

Three checks, in order, all before `101`:

1. **The path.** Only `GET /v2/chat` is registered as a WebSocket route. Anything else is an ordinary 404.
2. **The `Origin`.** As above: unknown origins are refused with 403 before the ticket is even looked at. The ticket being valid doesn't help a page that isn't Mama Put's — any site could try to open a socket from Ada's browser, ticket or stolen ticket in hand.
3. **The ticket.** `GETDEL` reads and deletes in one step: works once, for 30 seconds, exactly as in Real-time Updates 2. Bad or used is 401.

`Accept` then does the handshake itself and refuses cross-origin requests by default — our manual check plus `OriginPatterns` agree, so an unknown origin is refused twice over, by whichever runs first.

## Seeing the upgrade
<!-- bite: a56d913b-11ca-46d0-bc9e-64d917135343 -->

What happens between "connect" and the first message.

![A chat connection: the phone sends GET /v2/chat with Upgrade: websocket and a one-use ticket; the server checks the Origin, then the ticket (whose order's ChatJoin rule was checked when it was issued), and answers 101 Switching Protocols, or writes 403 or 401 and the upgrade never happens; after 101, frames flow both ways. coder/websocket allows concurrent writes, so rooms can write from any goroutine](../../../images/nh-ws-upgrade.svg)

## Step 3: a protocol, checked
<!-- bite: 109e5e53-b59d-446c-ae89-b4e0e531b3f8 -->

Once connected, the phone can send anything. Every message is input, so it gets a schema, like every request body since [[backend/frameworks/net-http/02-the-core-backend/008-validation-2|Input Validation 2]] — decoded by hand, since a message is not a request:

```go
// Client -> server. Type decides which other fields matter.
type ClientMessage struct {
	Type     string `json:"type"`               // "send" or "history"
	ClientID string `json:"clientId,omitempty"` // send: the phone's per-message id
	Body     string `json:"body,omitempty"`     // send: the text
	After    int    `json:"after,omitempty"`    // history: last seq the phone has seen
}

// Server -> client.
type ServerMessage struct {
	Type     string    `json:"type"` // "message", "ack" or "error"
	Seq      int       `json:"seq,omitempty"`
	SenderID int64     `json:"senderId,omitempty"`
	Body     string    `json:"body,omitempty"`
	SentAt   time.Time `json:"sentAt,omitempty"`
	ClientID string    `json:"clientId,omitempty"` // ack: which send this settles
	Code     string    `json:"code,omitempty"`     // error: machine-readable
	Message  string    `json:"message,omitempty"`  // error: for humans
}
```

A message that isn't JSON, has the wrong type, or fails its fields gets `{"type":"error","code":"bad-message"}` and the connection stays open. One bad message from a buggy app shouldn't hang up the call. Validation per type, in the read loop:

```go
func validSend(m ClientMessage) bool {
	body := strings.TrimSpace(m.Body)
	return m.ClientID != "" && len(m.ClientID) <= 64 &&
		body != "" && utf8.RuneCountInString(body) <= 1000
}
```

`clientId` is made by the phone, a random id per message. It's how a resend is recognised in Step 4.

## Step 4: storing in order, once
<!-- bite: 8fa3ad73-7dcd-4c0f-b8cb-af1979f00446 -->

Every message is stored before anyone sees it, numbered within its chat. Locking the chat's row makes the numbers 1, 2, 3 with no gaps, in the order they were stored. `internal/chat/postgres.go`:

```go
type Message struct {
	OrderID   int64
	Seq       int
	SenderID  int64
	ClientID  string
	Body      string
	SentAt    time.Time
}

type StoreResult struct {
	Stored  bool    // false on a resend: the message already existed
	Message Message
}

func (s *Postgres) Store(ctx context.Context, orderID, senderID int64, clientID, body string) (StoreResult, error) {
	var res StoreResult
	err := pgx.BeginFunc(ctx, s.pool, func(tx pgx.Tx) error {
		var lastSeq int
		err := tx.QueryRow(ctx, "SELECT last_seq FROM chats WHERE order_id = $1 FOR UPDATE", orderID).Scan(&lastSeq)
		if err != nil {
			return err // no chat row: the rider was never assigned
		}
		// A resend finds its own (order, sender, client) row and gets the
		// original back — stored once, numbered once.
		err = tx.QueryRow(ctx, `
			SELECT seq FROM chat_messages
			 WHERE order_id = $1 AND sender_id = $2 AND client_id = $3`,
			orderID, senderID, clientID).Scan(&res.Message.Seq)
		if err == nil {
			res.Stored = false
			return nil
		}
		if !errors.Is(err, pgx.ErrNoRows) {
			return err
		}
		res.Stored = true
		res.Message = Message{OrderID: orderID, Seq: lastSeq + 1, SenderID: senderID, ClientID: clientID, Body: body}
		if err := tx.Exec(ctx, "UPDATE chats SET last_seq = $1 WHERE order_id = $2",
			res.Message.Seq, orderID); err != nil {
			return err
		}
		return tx.QueryRow(ctx, `
			INSERT INTO chat_messages (order_id, seq, sender_id, client_id, body)
			VALUES ($1, $2, $3, $4, $5) RETURNING sent_at`,
			orderID, res.Message.Seq, senderID, clientID, body).Scan(&res.Message.SentAt)
	})
	return res, err
}
```

## Step 4: why a resend is safe
<!-- bite: e5f04fd0-4801-4e24-b495-2f3dffdca4f6 -->

Phones resend. Ada taps send, the message is stored as number 7, and our ack is lost in a weak signal. Her phone waits a few seconds, hears nothing, and sends the same message again, with the **same** `clientId`.

The second try finds `(order, ada, clientId)` already stored, and gets message 7 back. The phone gets its ack, and the chat has the message once. It's [[backend/frameworks/net-http/04-who-can-do-what/033-idempotency-1|Idempotency 1]]'s idempotency key again, made by the phone for each message.

The `FOR UPDATE` lock is what keeps the numbers in order. If Ada and Tunde send at the same instant, one waits for the other's transaction, and they get 7 and 8, never both 7.

## Seeing a resend
<!-- bite: 129b756f-a5b7-4866-bdd5-4eb525e70f70 -->

A lost ack, a resend, and Tunde's reply.

![Ada sends "the gate is on the left" with her phone's id c1; it is stored as message 7 and the ack is lost, so the phone sends it again; the second try finds (ada, c1) already stored and gets 7 back, so it is stored once; Tunde's "I'm outside" is message 8, under the FOR UPDATE lock](../../../images/nh-chat-seq.svg)

## Step 5: rooms, on one server
<!-- bite: 077f4af5-2cbb-442e-8d18-39a99911a281 -->

Each server keeps its connections grouped by order. coder/websocket allows concurrent writes to one connection, so a room can write from any goroutine — no writer queue needed yet (Part 2 adds one, for slow phones):

```go
type Rooms struct {
	mu    sync.Mutex
	rooms map[int64]map[*websocket.Conn]struct{}
}

func (r *Rooms) Join(orderID int64, c *websocket.Conn) (leave func()) {
	r.mu.Lock()
	room := r.rooms[orderID]
	if room == nil {
		room = map[*websocket.Conn]struct{}{}
		r.rooms[orderID] = room
	}
	room[c] = struct{}{}
	r.mu.Unlock()
	return func() {
		r.mu.Lock()
		delete(room, c)
		if len(room) == 0 {
			delete(r.rooms, orderID)
		}
		r.mu.Unlock()
	}
}

func (r *Rooms) Send(ctx context.Context, orderID int64, msg ServerMessage) {
	b, _ := json.Marshal(msg)
	r.mu.Lock()
	conns := make([]*websocket.Conn, 0, len(r.rooms[orderID]))
	for c := range r.rooms[orderID] {
		conns = append(conns, c)
	}
	r.mu.Unlock()
	for _, c := range conns {
		_ = c.Write(ctx, websocket.MessageText, b) // a dead conn errors; its read loop cleans up
	}
}
```

and `onConnection` ties it together:

```go
func (h *Handler) onConnection(c *websocket.Conn, ct kitchen.ChatTicket, afterParam string) {
	ctx := context.Background() // never r.Context() after Accept: the conn is hijacked
	defer c.CloseNow()
	leave := h.rooms.Join(ct.OrderID, c)
	defer leave()
	go h.heartbeat(c)

	after, _ := strconv.Atoi(afterParam)
	for _, m := range h.chat.History(ctx, ct.OrderID, after, 50) {
		_ = c.Write(ctx, websocket.MessageText, mustJSON(messageOf(m)))
	}

	for {
		typ, data, err := c.Read(ctx)
		if err != nil {
			return // closed, dead or too big: cleanup is in the defers
		}
		if typ != websocket.MessageText {
			h.writeError(c, ctx, "bad-message", "Messages are text JSON.")
			continue
		}
		var msg ClientMessage
		if json.Unmarshal(data, &msg) != nil {
			h.writeError(c, ctx, "bad-message", "That wasn't a chat message.")
			continue
		}
		switch msg.Type {
		case "history":
			if msg.After < 0 {
				h.writeError(c, ctx, "bad-message", "after must be 0 or more.")
				continue
			}
			for _, m := range h.chat.History(ctx, ct.OrderID, msg.After, 50) {
				_ = c.Write(ctx, websocket.MessageText, mustJSON(messageOf(m)))
			}
		case "send":
			if !validSend(msg) {
				h.writeError(c, ctx, "bad-message", "A message needs an id and 1 to 1000 characters.")
				continue
			}
			res, err := h.chat.Store(ctx, ct.OrderID, ct.Who.UserID, msg.ClientID, strings.TrimSpace(msg.Body))
			if err != nil {
				h.writeError(c, ctx, "store-failed", "We couldn't save that. Try again.")
				continue
			}
			_ = c.Write(ctx, websocket.MessageText, mustJSON(ServerMessage{
				Type: "ack", ClientID: msg.ClientID, Seq: res.Message.Seq}))
			if res.Stored {
				h.rooms.Send(ctx, ct.OrderID, messageOf(res.Message))
			}
		default:
			h.writeError(c, ctx, "bad-message", "That wasn't a chat message.")
		}
	}
}
```

A connection starts with history, like the kitchen stream starts with a snapshot: up to 50 messages after the number the phone already has. A repeat is acked but not sent to the room again.

## Step 6: noticing dead phones
<!-- bite: 3fe4fa5b-a702-43ff-b616-c5dcdef91db9 -->

When Tunde's signal drops, his phone doesn't say goodbye. The TCP connection just goes quiet, and our server can keep the socket, and its room entry, for a long time. Mobile networks also drop connections that are idle for a while, often after a minute or less.

So every 30 seconds, ping each socket with a deadline. A live phone answers pong without any code on its side; browsers and libraries do it automatically:

```go
func (h *Handler) heartbeat(c *websocket.Conn) {
	t := time.NewTicker(30 * time.Second)
	defer t.Stop()
	for range t.C {
		ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
		if err := c.Ping(ctx); err != nil {
			cancel()
			c.CloseNow() // no pong within 30 s: the phone is gone, however quiet
			return
		}
		cancel()
	}
}
```

A phone that loses signal just after answering a ping is found at the next one, at most about a minute later: the read loop errors or the ping times out, `CloseNow` ends it without a polite handshake a dead phone can't answer anyway, and the room entry goes with the defers. The ping also keeps the connection from looking idle, the job the heartbeat did for the kitchen stream.

## The Go in this lesson
<!-- bite: 87af269f-f317-4e6c-a059-f3d72558228a -->

1. **`websocket.Accept(w, r, &AcceptOptions{OriginPatterns: ...})`**: The upgrade as a function call, refusing cross-origin by default. Hijacked afterwards — derive contexts from `context.Background()`, never `r.Context()`.
2. **`c.SetReadLimit(16 << 10)`**: One line, and an oversized frame now closes the connection with a defined error instead of being read into memory. Our body limit, for sockets.
3. **`c.Read(ctx)` / `c.Write(ctx, websocket.MessageText, b)`**: Context-bounded, and writes may be called concurrently — the library serialises them. A reader exists per connection; control frames (ping/pong) are handled while reads run.
4. **`c.Ping(ctx)`**: Pings are a method call with a deadline, not a callback registration. No pong in time, an error, and you close.
5. **`r.PathValue` + manual checks before `Accept`**: The ticket/origin decisions happen in plain handler code you can test with `httptest`, before any hijacking. Order matters: origin, ticket, then upgrade.
6. **`CloseNow`**: Drops the connection at once, no handshake. For dead phones and finished handlers; the polite `Close(code, reason)` is Part 2's shutdown.

## Your project so far
<!-- bite: d9fa5015-7c48-4d55-a94a-3cd09c95ef64 -->

```text
mama-put/
├── go.mod                         ← NEW: github.com/coder/websocket
├── migrations/
│   └── 013d_riders_and_chat.sql   ← NEW: rider role, orders.rider_id, chats, chat_messages
└── internal/
    ├── chat/                      ← NEW package
    │   ├── chat.go                ← the upgrade: Origin, ticket, Accept, read limit
    │   ├── protocol.go            ← ClientMessage, ServerMessage, validSend
    │   ├── postgres.go            ← Store (FOR UPDATE, resend-safe), History
    │   ├── rooms.go               ← one set of connections per order, on this server
    │   └── handlers.go            ← POST /v2/chat-tickets
    ├── kitchen/
    │   └── tickets.go             ← IssueForChat, Redeem (GETDEL)
    ├── orders/
    │   ├── orders.go              ← Order.RiderID
    │   └── service.go             ← AssignRider, GetForChat (ChatJoin or 404)
    └── auth/
        ├── auth.go                ← RoleRider
        └── policy.go              ← NEW action: chat:join (customer or the order's rider); Resource.RiderID
```

Only the new and changed files are shown. The chat works on one server for now.

## Common mistakes
<!-- bite: 2f62cf73-28ca-4441-84eb-a389cb026252 -->

1. **Checking who someone is after the upgrade.** By then they have a socket. Check Origin and ticket before `Accept`.
2. **Using `r.Context()` after `Accept`.** The connection is hijacked; derive the connection's context from `Background` and manage its lifetime yourself.
3. **No read limit.** Unbounded frames are unbounded memory. `SetReadLimit` first.
4. **Not checking `Origin`.** WebSockets have no CORS, so any website can try to connect from your user's browser. Check it, and let the library check again.
5. **Trusting messages because the connection was checked.** A logged-in client can still send nonsense. Parse and validate every message, and keep the connection open on a bad one.
6. **No heartbeat.** Dead sockets pile up, and their rooms keep writing into nothing.

## Check your understanding
<!-- bite: 8f9d96ee-d0c4-4e7d-9def-0a0e71273a64 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7d62add5-bb09-45df-bdb9-9f947c29a596" -->
   Why does the chat use a WebSocket when the kitchen screen uses SSE?

   - [x] The chat needs many small messages in both directions; the kitchen only listens
   - [ ] SSE can't carry text
   - [ ] WebSockets work through more proxies than SSE
   - [ ] accept runs middleware but SSE doesn't

   <details><summary>Answer</summary>

   Both Ada and Tunde talk, often and briefly. Over SSE, every message they send would be a new HTTP request. A WebSocket carries both directions on one open connection. The kitchen only listens, so SSE, which is plain HTTP, is simpler there.

   </details>

2. <!-- q: open id="3054e21f-6c3a-42ee-9eb9-c0274d11b9d7" -->
   An upgrade request arrives with `Origin: https://evil.example` and a valid ticket. What does the server do, and why is the ticket not enough?

   <details><summary>Answer</summary>

   It writes 403 and returns, before redeeming the ticket. A page on evil.example running in Ada's browser could try to open the socket as her, with a ticket it somehow obtained; WebSockets have no CORS to stop it. The Origin check refuses any page that isn't Mama Put's, and `Accept`'s own origin verification backs it up.

   </details>

3. <!-- q: open id="73ab4350-4f89-4c90-82be-65499f302572" -->
   The chat's `last_seq` is 6. Ada sends a message with `clientId` c1, and the ack is lost, so her phone sends c1 again. Then Tunde sends his first message, also with `clientId` c1. What numbers do the three sends get, and how many rows are stored?

   <details><summary>Answer</summary>

   7, 7 and 8. Ada's resend finds `(order, Ada, c1)` already stored and gets 7 back. Tunde's c1 has a different sender, so it's new and gets 8. Two rows are stored.

   </details>

4. <!-- q: mcq id="ab78c366-249f-4186-884a-4fe67f001575" -->
   Ada and Tunde send messages at the same instant. What stops both getting number 9?

   - [x] `SELECT ... FOR UPDATE` on the chat's row, so one transaction waits for the other
   - [ ] The unique `client_id`
   - [ ] The heartbeat
   - [ ] The read limit

   <details><summary>Answer</summary>

   Each `Store` locks the chat's row before reading `last_seq`. The second waits until the first commits, then reads 9 and takes 10.

   </details>

5. <!-- q: mcq id="0ab729c3-c656-4459-b4ce-2274ac0b766a" -->
   The server pings every 30 seconds, with a 30-second pong deadline, and closes the socket on a failed ping. Tunde's phone loses signal just after a ping it answered. At most how long until the server ends his socket?

   - [x] About a minute
   - [ ] About 30 seconds
   - [ ] Never, until he reconnects
   - [ ] At once

   <details><summary>Answer</summary>

   About a minute. The next ping, 30 seconds later, goes unanswered and times out after its 30-second deadline — or the read loop errors on the dead connection first. Either way the socket is closed, the room entry removed, and Tunde's next connection starts with `?after=` history.

   </details>

## Practice
<!-- bite: dbf0e8d9-54ac-43e8-aeeb-33b499cfade1 -->

1. Add the migration, the rider role, `AssignRider`, `chat:join`, and the ticket route with its tests (rider yes, customer yes for own order, staff no, other customer 404).
2. Write the upgrade handler, the protocol validation, `Store` and `History`, the rooms and the heartbeat.
3. Connect two terminals with a small Go dialer (or `websocat`): one with Ada's ticket, one with Tunde's. Type in one, watch the other; send the same `{"type":"send","clientId":"c1","body":"hi"}` twice and check one stored message, two acks with the same seq.

**Done when** messages typed in one terminal appear in the other; a used or missing ticket is refused with 401; `-H "Origin: https://evil.example"` is refused with 403; sending the same message twice stores one row and acks the same number twice; a third user who isn't the customer or the rider can't get a ticket for that order; and killing a client without closing it (pull the network, not the app) frees its room entry within about a minute.

## Before moving on
<!-- bite: e349a58b-99e2-480f-9c2b-9014af700b48 -->

Ada and Tunde can talk. Every message is checked, stored once, numbered in order, and delivered to everyone in the chat, and dead phones are noticed within a minute.

But this is one server's chat: `rooms` knows only its own sockets, exactly like the kitchen hub before pub/sub. Ada on server 1 and Tunde on server 2 would talk to themselves. Part 2 spreads the conversation over every server — and deals with phones that stop reading, send too fast, or miss messages in between.

**Next:** [[backend/frameworks/net-http/05-what-real-products-need/052-websockets-2|WebSockets 2: Many Servers, Slow Phones and Missed Messages]]. One Redis channel per chat, gaps filled from Postgres, backpressure limits, and polite closing on a deploy.

## Related
<!-- bite: d6ae1c40-5e8d-4bab-a58e-71b6544c5a00 -->

- [[backend/frameworks/net-http/05-what-real-products-need/050-real-time-2|Previous: Real-time Updates 2: Logins, Many Servers and Customers]]
- [[backend/frameworks/net-http/05-what-real-products-need/052-websockets-2|Next: WebSockets 2: Many Servers, Slow Phones and Missed Messages]]
- [[backend/frameworks/net-http/04-who-can-do-what/030-authorization-2|Authorization 2]] — the policy `chat:join` joins
- [[backend/frameworks/express/05-what-real-products-need/050-websockets-1|The same lesson in Express]] — `ws` with `noServer`, where the upgrade never reaches middleware

## About this lesson
<!-- bite: 9086a02f-8f57-4b5b-9b8f-3ca77e9f4ba6 -->

- **Not run yet:** written on 2026-12-11 from the Express version, in Go with `coder/websocket`, without running the code. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 51, part 1 of 2 on WebSockets, in [[backend/frameworks/net-http/index|net/http]]. Covers riders and per-order chats, `chat:join` in the policy, one-use chat tickets checked before the upgrade, Origin checks and `Accept`, a checked message protocol, messages stored once and numbered under a row lock (resends recognised by the phone's client ID), single-server rooms, and ping heartbeats that find dead phones. Written for Go 1.24 or later, pgx v5 and `coder/websocket`. Migration `013d` sits between 013 and 014 until the subject's migrations are renumbered with the later sections.
- **History:** planned from the Express lesson list on 2026-12-10 as a stub; written on 2026-12-11.
