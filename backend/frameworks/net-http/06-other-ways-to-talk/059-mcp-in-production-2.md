---
id: 087d6e10-e770-41ec-ab23-69c09fb39790
---

# MCP in Production 2: No Spending on a Guess

Bayo's assistant is logged in as Bayo, with `orders:write`. It calls one tool — `order_food`, dish 1, quantity 2 — and money is committed in a single call. One misunderstanding by the model, one sentence in a dish description, one loop, and Bayo has paid for fifty plates he never asked for. How do we let an assistant place an order without ever letting it spend on a guess?

## Before you start
<!-- bite: 2c6ccc6e-d7f4-4a6f-8fa7-b2b3e4bf678c -->

You should have:

1. Finished [[backend/frameworks/net-http/06-other-ways-to-talk/058-mcp-in-production-1|MCP in Production 1]], with the token checked, the identity always a customer, and `actor()` gating tools on their scopes.
2. [[backend/frameworks/net-http/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1]]' checkout link and its rule that the kitchen doesn't cook unpaid orders — the payment this lesson keeps in Bayo's hands.
3. [[backend/frameworks/net-http/04-who-can-do-what/032-idempotency-1|Idempotency 1]]' unique `(customer_id, idempotency_key)` backstop, which Layer 2 leans on.
4. A stateless server from [[backend/frameworks/net-http/06-other-ways-to-talk/057-mcp-server-2|Building an MCP Server 2]] — which is exactly what makes asking the person mid-call interesting.

After this lesson you will be able to:

1. Keep payment out of the AI's reach entirely: it places an unpaid order and hands the person the checkout link.
2. Split ordering into a quote and a one-use take, so the server places exactly what was quoted — at the price we worked out — at most 5 plates at a time.
3. Ask the *person*, outside the model, through elicitation on a stateless server — and know the two layers that still stand when a host can't ask.

## What a quote is
<!-- bite: 08eedcf0-cda6-4779-82a2-785f750fd69a -->

**A quote is a saved, short-lived record of one checked order — dish, quantity, total — that `place_order` may act on exactly once, by ID alone.** `prepare_order` checks everything and saves it for 5 minutes under a key that includes the person; `place_order` takes only the quote's ID, so the model cannot slip a different dish, quantity or price in at the last step. A quote is not an order and moves no money: it is the server saying "here is exactly what this would cost" in a form that can be shown, confirmed, used once, and forgotten.

This is part 2 of 3. Part 1 logged the assistant in as the person. Here the assistant learns to order without spending on a guess. Part 3 deals with the text it reads, its limits, and the trail it leaves.

## Where we stopped
<!-- bite: c1f68f63-e7e3-485e-95ed-3a0a5406b187 -->

MCP in Production 1 ended with `my_orders` reading Bayo's own orders behind the `orders:read` scope — and a deliberately open door: the same `actor()` gate with `orders:write` is all that stands between the model and `Orders.Place`. A one-call order tool would pass that gate and commit Bayo's money on the model's first misunderstanding. This lesson builds the three layers that go around the gate instead.

## Step 4: an AI must not spend money on a guess
<!-- bite: 15ad74a5-b051-40c4-b30f-7d314eeb7395 -->

Now the tool everyone's waiting for. Here's how **not** to write it:

```go
// DON'T: one call, and money is committed
mcp.AddTool(s, &mcp.Tool{Name: "order_food"}, func(ctx context.Context, _ *mcp.CallToolRequest, in OrderFoodInput) (...) {
	order, _ := d.Orders.Place(ctx, &who.UserID, orders.NewOrder{DishID: in.DishID, Quantity: in.Quantity})
	// ...and charge a saved card
})
```

One misunderstanding, one injected sentence, one loop, and money moves. We'll build three layers instead, each one strong on its own.

## Step 4: layer 1, the AI can't pay
<!-- bite: 47866699-4f9e-4de9-bfa8-2d7abe275c6a -->

The most important design decision costs nothing: **no tool can complete a payment.** `place_order` creates an unpaid order and returns [[backend/frameworks/net-http/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1]]' Paystack checkout link. Bayo opens it and pays on Paystack's page, himself. If the AI misunderstood, the worst case is an unpaid order, and [[backend/frameworks/net-http/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1]]' rule means the kitchen doesn't cook unpaid orders.

There's no saved-card tool, and there never will be one on this server. If Mama Put ever adds saved cards for the app, they stay out of reach of MCP.

## Step 4: layer 2, a quote, then an order
<!-- bite: 583950ef-883f-4e37-a5db-4a82d19b9448 -->

Ordering takes **two tools**:

1. **`prepare_order`** checks everything (the dish exists, it's available, the quantity is allowed, the price) and returns a **quote**: a short summary and a `quoteId`, valid for 5 minutes. It changes nothing.
2. **`place_order`** takes only the `quoteId`. It places exactly what the quote said, once.

```go
mcp.AddTool(s, &mcp.Tool{
	Name:  "prepare_order",
	Title: "Prepare an order (doesn't place it)",
	Description: "Checks a possible order and returns a quote with the total. Nothing is ordered or paid. " +
		"Show the summary to the person, and only call place_order if they clearly say yes.",
	Annotations: readsOrders,
}, func(ctx context.Context, _ *mcp.CallToolRequest, in PrepareOrderInput) (*mcp.CallToolResult, PrepareOrderOutput, error) {
	who, _, err := actor(ctx, scopeOrdersWrite)
	if err != nil {
		return nil, PrepareOrderOutput{}, err
	}
	if in.Quantity < 1 || in.Quantity > maxAIPlates {
		return nil, PrepareOrderOutput{}, fmt.Errorf("An assistant can order 1 to %d plates at a time.", maxAIPlates)
	}
	dish, err := d.Menu.Get(ctx, in.DishID)
	if err != nil {
		return nil, PrepareOrderOutput{}, toolError(ctx, d.Log, err, "Use search_menu to find dish IDs.")
	}
	if !dish.Available || dish.PortionsLeft < in.Quantity {
		return nil, PrepareOrderOutput{}, fmt.Errorf("%s has only %d plates left today.", dish.Name, max(0, dish.PortionsLeft))
	}
	q := Quote{DishID: dish.ID, DishName: dish.Name, Quantity: in.Quantity, Total: dish.Price * money.Kobo(in.Quantity)}
	id, err := d.Quotes.Save(ctx, who.UserID, q)
	if err != nil {
		return nil, PrepareOrderOutput{}, toolError(ctx, d.Log, err, "")
	}
	return nil, PrepareOrderOutput{
		QuoteID:  id,
		Summary:  describe(q),
		Total:    naira(q.Total),
		ValidFor: "5 minutes",
	}, nil
})
```

The quotes live in the queue Redis (the one that never evicts), in `internal/mcpserver/redis.go`:

```go
const quoteTTL = 5 * time.Minute

// RedisQuotes keeps quotes in the queue Redis, under a key that includes the person.
type RedisQuotes struct{ rdb *redis.Client }

func NewRedisQuotes(rdb *redis.Client) *RedisQuotes { return &RedisQuotes{rdb: rdb} }

func quoteKey(userID int64, id string) string { return fmt.Sprintf("quote:%d:%s", userID, id) }

func (r *RedisQuotes) Save(ctx context.Context, userID int64, q Quote) (string, error) {
	id := rand.Text()
	b, err := json.Marshal(q)
	if err != nil {
		return "", err
	}
	return id, r.rdb.Set(ctx, quoteKey(userID, id), b, quoteTTL).Err()
}

func (r *RedisQuotes) Peek(ctx context.Context, userID int64, id string) (Quote, bool, error) {
	return r.read(r.rdb.Get(ctx, quoteKey(userID, id)))
}

// Take reads and deletes in one command, so a quote can only ever be placed once.
func (r *RedisQuotes) Take(ctx context.Context, userID int64, id string) (Quote, bool, error) {
	return r.read(r.rdb.GetDel(ctx, quoteKey(userID, id)))
}
```

(`read` turns `redis.Nil` into "not found" and decodes the JSON.) `rand.Text()` from `crypto/rand` gives 26 random characters, far too many to guess. And the key has the user's ID in it, so even a guessed ID only works for its owner: Ada's assistant asking for Bayo's quote looks under `quote:4:...` and finds nothing.

## Step 4: layer 3, ask the person, outside the model
<!-- bite: 00e18bcc-868b-43ad-b889-90f26abfdb39 -->

Before placing, the server asks **Bayo**, not the model, through **elicitation**. The host shows Bayo a real question on its own screen, and only Bayo can answer it. The model can't click "yes" for him: its tool call carries arguments, and the answer comes back from the host in a separate field the model never writes.

There's a catch for our server. Elicitation is the server sending a request to the client in the middle of a tool call, and [[backend/frameworks/net-http/06-other-ways-to-talk/057-mcp-server-2|Building an MCP Server 2]] made our server **stateless**: no session, so nowhere for that request to go. The Go SDK refuses any server-to-client request in stateless mode. The newest MCP protocol version, **2026-07-28**, solved exactly this. Instead of asking mid-call, the tool **answers** "I need input first", with the question. The host asks the person, then makes the same call again with the answer attached. No session needed. The Go SDK supports both sides of it; I checked the whole round trip over stateless HTTP while writing this lesson.

Not every host speaks 2026-07-28 or supports elicitation yet, so we check first:

```go
// canAskPerson says whether this host can show the person a question and send back their answer.
// Asking without a session needs protocol 2026-07-28 or later, and a host that supports elicitation.
func canAskPerson(req *mcp.CallToolRequest) bool {
	p := req.Session.InitializeParams()
	return p != nil && p.ProtocolVersion >= "2026-07-28" && p.Capabilities != nil && p.Capabilities.Elicitation != nil
}

func askToConfirm(quoteID string, q Quote) *mcp.CallToolResult {
	return &mcp.CallToolResult{
		InputRequests: mcp.InputRequestMap{"confirm": &mcp.ElicitParams{
			Message: "Place this Mama Put order? " + describe(q) + ". You'll pay on the next screen.",
			RequestedSchema: &jsonschema.Schema{
				Type:       "object",
				Properties: map[string]*jsonschema.Schema{"confirm": {Type: "boolean", Title: "Place this order"}},
				Required:   []string{"confirm"},
			},
		}},
		RequestState: "quote:" + quoteID,
	}
}
```

Protocol versions are dates written `YYYY-MM-DD`, so comparing them as strings puts them in date order. `RequestState` is a string the host must send back unchanged with the answer; we put the quote's ID in it, so an answer can only be used for the quote it was asked about.

## Step 4: `place_order`, all three layers together
<!-- bite: 2ca69147-557d-4076-83fc-5c645edf4ca5 -->

```go
mcp.AddTool(s, &mcp.Tool{
	Name:  "place_order",
	Title: "Place a prepared order",
	Description: "Places an order from a quote made by prepare_order, after the person has said yes. " +
		"Returns a payment link the person must open to pay. The order is not cooked until it's paid.",
	Annotations: placesOrder,
}, func(ctx context.Context, req *mcp.CallToolRequest, in PlaceOrderInput) (*mcp.CallToolResult, PlaceOrderOutput, error) {
	who, grant, err := actor(ctx, scopeOrdersWrite)
	if err != nil {
		return nil, PlaceOrderOutput{}, err
	}
	q, ok, err := d.Quotes.Peek(ctx, who.UserID, in.QuoteID)
	if err != nil {
		return nil, PlaceOrderOutput{}, toolError(ctx, d.Log, err, "")
	}
	if !ok {
		return nil, PlaceOrderOutput{}, errQuoteGone
	}

	// Layer 3: ask the person, through the host, where the model can't answer for them.
	if canAskPerson(req) {
		answer, asked := req.Params.InputResponses["confirm"].(*mcp.ElicitResult)
		if !asked || req.Params.RequestState != "quote:"+in.QuoteID {
			return askToConfirm(in.QuoteID, q), PlaceOrderOutput{}, nil
		}
		if answer.Action != "accept" || answer.Content["confirm"] != true {
			return nil, PlaceOrderOutput{}, errSaidNo
		}
	}

	// Layer 2: the quote is used exactly once.
	q, ok, err = d.Quotes.Take(ctx, who.UserID, in.QuoteID)
	if err != nil {
		return nil, PlaceOrderOutput{}, toolError(ctx, d.Log, err, "")
	}
	if !ok {
		return nil, PlaceOrderOutput{}, errQuoteGone
	}
	if err := d.Caps.Reserve(ctx, who.UserID, q.Total); err != nil {
		return nil, PlaceOrderOutput{}, toolError(ctx, d.Log, err, "")
	}
	order, err := d.Orders.Place(ctx, &who.UserID, orders.NewOrder{
		DishID:         q.DishID,
		Quantity:       q.Quantity,
		IdempotencyKey: "mcp-" + in.QuoteID,
		Source:         orders.Source{Via: "mcp", Client: grant.ClientID},
	})
	if err != nil {
		return nil, PlaceOrderOutput{}, toolError(ctx, d.Log, err, "")
	}

	// Layer 1: the assistant can't pay. The person opens the link.
	checkout, err := d.Payments.StartCheckout(ctx, who, order.ID)
	if err != nil {
		return nil, PlaceOrderOutput{}, toolError(ctx, d.Log, err, "The order was placed; the person can pay for it in the Mama Put app.")
	}
	return nil, PlaceOrderOutput{
		OrderID: order.ID,
		Total:   naira(order.Total),
		PayHere: checkout.CheckoutURL,
		Note:    "Give the person this link to pay. The order is cooked once it's paid.",
	}, nil
})
```

## Seeing the three layers
<!-- bite: 2ea37f26-84e7-4f73-891e-87044b65d71b -->

![prepare_order checks everything and saves a 5-minute quote under the person's key; place_order takes only the quoteId, asks Bayo through the host where it can, takes the quote once, and places exactly what was quoted, unpaid; Bayo pays himself from the link - no tool can complete a payment](../../../images/nh-quote-confirm.svg)

Follow Bayo's order through it, as the test does:

1. The model calls `prepare_order` with dish 1, quantity 2, and gets back `"summary": "2 × Jollof rice, total ₦3,000"` and a quote ID.
2. It shows Bayo the summary; he says "yes". It calls `place_order` with the quote ID.
3. The host speaks 2026-07-28 and supports elicitation, and there's no answer yet, so the tool returns the question. **Nothing is placed.** The host shows Bayo: *Place this Mama Put order? 2 × Jollof rice, total ₦3,000. You'll pay on the next screen.* He taps "Place this order".
4. The host calls `place_order` again, with the answer and the `RequestState`. Now the quote is **taken** (gone from Redis), the daily cap is checked, the order is placed, and a Paystack link comes back.
5. If the model calls `place_order` with the same quote again, the quote is gone: "That quote has expired or was already used."

## Seeing peek and take
<!-- bite: fafb1cbf-71db-44f3-8945-d89f6711dbf0 -->

![Peek before asking, Take (GETDEL) after a yes: a no, or a host that never asks, leaves the quote in Redis to expire unused in 5 minutes; a yes consumes it, so a second place_order with the same quote finds nothing and places nothing](../../../images/nh-peek-take.svg)

Look at what each detail buys:

1. **`place_order` takes only a quote ID.** The model can't slip a different dish or quantity in at the last step; the server places exactly what was quoted, at the price *we* worked out.
2. **`Peek` before asking, `Take` after.** If Bayo says no, or the host never asks, the quote isn't used up; it just expires. Only a yes uses it.
3. **The idempotency key is `"mcp-" + quoteID`.** If two calls race past `Take` somehow, or a retry arrives after a crash, [[backend/frameworks/net-http/04-who-can-do-what/032-idempotency-1|Idempotency 1]]' unique `(customer_id, idempotency_key)` index means one order at most.
4. **`quantity` at most 5**, lower than the app's 20. AI orders get tighter limits than people tapping buttons.
5. **The description says "only call place_order if they clearly say yes".** That's an instruction to the model, and good models follow it. But we don't *rely* on it: Layers 1 and 3 hold even if the model ignores it, and Layer 2 holds even if the host can't ask.
6. **Annotations**: `place_order` has `ReadOnlyHint: false` and `OpenWorldHint: true` (it starts a payment with Paystack). Hosts generally ask the person before calling such tools, which is one more check, from the host's side.
7. **Without elicitation**, Layers 1 and 2 remain: the model must have made a quote, shown it, and used it once, and Bayo still has to pay on Paystack's page himself.

## The Go in this lesson
<!-- bite: bef57bc9-75a7-4149-9bf9-a7d36858e279 -->

1. **`GETDEL` as an atomic take**: `Take` reads and deletes a quote in one Redis command, so a quote can be placed exactly once even when two calls race. `Peek` (a plain `GET`) is the read-only look we do before asking the person.
2. **`crypto/rand.Text()`** (Go 1.24): a random, unguessable 26-character string for quote IDs — `id < 1`-style lens are not needed, and no one can guess a quote to spend it.
3. **A per-person key, `quote:<userID>:<id>`**: even a guessed or leaked quote ID only works under its owner's key prefix. Ada's assistant asking for Bayo's quote looks under `quote:4:...` and finds nothing.
4. **A type assertion with `ok` on a map value, `req.Params.InputResponses["confirm"].(*mcp.ElicitResult)`**: a missing key gives `nil` and `ok` false, so one line handles "not asked yet" (ask) and "asked" (check the answer).
5. **Comparing date strings, `p.ProtocolVersion >= "2026-07-28"`**: safe because the format is fixed-width `YYYY-MM-DD`, so string order is date order.

## Check your understanding
<!-- bite: 88e5925e-8efb-43fc-906d-43af51bce5b1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="6e24efb0-c56c-48be-842d-bc4b7f0f7c93" -->
   Layer 1 says no MCP tool can complete a payment. The model misunderstands completely and places an order Bayo never wanted. What is the worst case?

   - [ ] Bayo's saved card is charged for the wrong order
   - [x] An unpaid order exists, and the kitchen doesn't cook unpaid orders; Bayo simply never opens the payment link
   - [ ] Paystack refunds it automatically, so nothing was risked
   - [ ] The order goes to the kitchen and Bayo pays on collection

   <details><summary>Answer</summary>

   The second. `place_order` creates an unpaid order and returns a checkout link only the person can complete. There is no saved-card tool on this server, and there never will be — the AI can arrange an order, but only Bayo can spend.

   </details>

2. <!-- q: open id="bd4603a8-d5eb-47eb-8c10-6314eaf469d1" -->
   Why does `place_order` take only a quote ID, and why does it `Peek` before asking the person and `Take` after?

   <details><summary>Answer</summary>

   So the model can't change the dish, quantity or price at the last step: the server places exactly what it quoted, at the price it worked out. `Peek` leaves the quote unused while we ask, so a "no" — or a host that never asks — doesn't waste it; it just expires. `Take` (`GETDEL`) after a yes consumes it in the same atomic step, so it can be placed only once however many times the model calls.

   </details>

3. <!-- q: open id="a284e058-61fc-4b46-a141-f24cd5b893f8" -->
   Our server is stateless, with no session to send a mid-call request on. How can it still ask Bayo "Place this order?" — and what happens with a host that can't?

   <details><summary>Answer</summary>

   With protocol 2026-07-28's input-required result: instead of placing anything, the tool *answers* with the question (an `ElicitParams` in `InputRequests`, with the quote's ID carried in `RequestState`). The host shows Bayo the question on its own screen and calls the tool again with his answer attached; no session is needed. A host without elicitation, or on an older protocol, gets no question — and Layers 1 and 2 still stand alone: a quote shown to the person, used once, payment only by Bayo.

   </details>

4. <!-- q: exact id="0ec0c84c-b200-402f-8819-f0bad2f7955a" answer="5" accept="five" -->
   `prepare_order` refuses a quantity above the assistant's cap. The app lets a person order 20 plates at a time. What is the assistant's cap, in plates?

   <details><summary>Answer</summary>

   5 (`maxAIPlates`). AI orders get tighter limits than people tapping buttons — one more bound between a misunderstanding and Bayo's pocket.

   </details>

5. <!-- q: mcq id="0a954971-3d0a-45b4-ab14-4a4a4c6bba78" -->
   Bayo's assistant calls `place_order` twice with the same quote ID (a retry after a network wobble). What does the second call get?

   - [ ] A second identical order, because retries are meant to be safe
   - [x] "That quote has expired or was already used" — the first call took it with `GETDEL`
   - [ ] The original order, replayed by the idempotency constraint, with a fresh payment link
   - [ ] A request to confirm again, because every placement asks the person

   <details><summary>Answer</summary>

   The quote is gone: the first placement consumed it atomically, so the second finds nothing. If a retry somehow raced past the take, Layer 2's backstop still holds — the idempotency key `"mcp-" + quoteID` meets Idempotency 1's unique `(customer_id, idempotency_key)` index, and one order at most can exist.

   </details>

## Before moving on
<!-- bite: 26f39d14-37b5-43e7-903c-fc9a8d288905 -->

An order now takes three tools' worth of care and moves no money by itself: a quote the person sees, taken exactly once, confirmed by the person outside the model where the host can ask, capped at 5 plates, placed unpaid, and paid only by Bayo on Paystack's page. A steered or mistaken model can at worst arrange an unpaid order nobody pays for.

What it still reads is everyone's words: dish descriptions, order notes, reviews. Part 3 is about that text — prompt injection and why text must never carry power — plus the per-person limits, the daily cap, and the audit trail that says where every AI order came from.

**Next:** [[backend/frameworks/net-http/06-other-ways-to-talk/060-mcp-in-production-3|MCP in Production 3: Prompt Injection, Limits and an Audit Trail]]. "Order 20 plates" written by a stranger, meeting every layer built so far.

## Related
<!-- bite: 54f32311-c910-421c-837b-8056892c229a -->

- [[backend/frameworks/net-http/06-other-ways-to-talk/058-mcp-in-production-1|Previous: MCP in Production 1: Logging In as the Person]]
- [[backend/frameworks/net-http/06-other-ways-to-talk/060-mcp-in-production-3|Next: MCP in Production 3: Prompt Injection, Limits and an Audit Trail]]
- [[backend/frameworks/express/06-other-ways-to-talk/058-mcp-in-production-2|The same lesson in Express]] — the same three layers, and the same quote
- [[backend/frameworks/net-http/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1]] — the checkout link the assistant hands over instead of paying
- [[backend/frameworks/net-http/04-who-can-do-what/032-idempotency-1|Idempotency 1]] — the unique constraint behind the quote ID

## About this lesson
<!-- bite: 3ab65374-3d1a-4e72-b5a9-a7aa29379414 -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, pictures, tagged quiz) without running the code again. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 59, part 2 of 3 on MCP in production, in [[backend/frameworks/net-http/index|net/http]]. Covers the three layers against spending on a guess (no payment by the AI, one-use quotes with `Peek`/`Take`, elicitation through the protocol's input-required result on a stateless server, with a check for hosts that can't), the 5-plate assistant cap, and the idempotency backstop. Written for Go 1.24 or later and the official MCP Go SDK v1 (protocol 2026-07-28 for stateless elicitation).
- **History:** split from the old lesson *MCP in Production* on 2026-12-10 without re-checking; brought to the standard on 2026-12-12. Its login and scope questions live in [[backend/frameworks/net-http/06-other-ways-to-talk/058-mcp-in-production-1|MCP in Production 1: Logging In as the Person]] and its injection, limits and audit questions in [[backend/frameworks/net-http/06-other-ways-to-talk/060-mcp-in-production-3|MCP in Production 3: Prompt Injection, Limits and an Audit Trail]] now.
