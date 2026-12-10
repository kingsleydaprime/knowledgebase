---
id: 087d6e10-e770-41ec-ab23-69c09fb39790
---

# MCP in Production 2: No Spending on a Guess

**This lesson carries on from [[backend/frameworks/net-http/06-other-ways-to-talk/057-mcp-in-production-1|MCP in Production 1: Logging In as the Person]].**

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

### Layer 1: the AI can't pay

The most important design decision costs nothing: **no tool can complete a payment.** `place_order` creates an unpaid order and returns lesson 17's Paystack checkout link. Bayo opens it and pays on Paystack's page, himself. If the AI misunderstood, the worst case is an unpaid order, and lesson 17's rule means the kitchen doesn't cook unpaid orders.

There's no saved-card tool, and there never will be one on this server. If Mama Put ever adds saved cards for the app, they stay out of reach of MCP.

### Layer 2: a quote, then an order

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

### Layer 3: ask the person, outside the model

Before placing, the server asks **Bayo**, not the model, through **elicitation**. The host shows Bayo a real question on its own screen, and only Bayo can answer it. The model can't click "yes" for him: its tool call carries arguments, and the answer comes back from the host in a separate field the model never writes.

There's a catch for our server. Elicitation is the server sending a request to the client in the middle of a tool call, and lesson 23 made our server **stateless**: no session, so nowhere for that request to go. The Go SDK refuses any server-to-client request in stateless mode. The newest MCP protocol version, **2026-07-28**, solved exactly this. Instead of asking mid-call, the tool **answers** "I need input first", with the question. The host asks the person, then makes the same call again with the answer attached. No session needed. The Go SDK supports both sides of it; I checked the whole round trip over stateless HTTP while writing this lesson.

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

### `place_order`, all three layers together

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

Follow Bayo's order through it, as the test does:

1. The model calls `prepare_order` with dish 1, quantity 2, and gets back `"summary": "2 × Jollof rice, total ₦3,000"` and a quote ID.
2. It shows Bayo the summary; he says "yes". It calls `place_order` with the quote ID.
3. The host speaks 2026-07-28 and supports elicitation, and there's no answer yet, so the tool returns the question. **Nothing is placed.** The host shows Bayo: *Place this Mama Put order? 2 × Jollof rice, total ₦3,000. You'll pay on the next screen.* He taps "Place this order".
4. The host calls `place_order` again, with the answer and the `RequestState`. Now the quote is **taken** (gone from Redis), the daily cap is checked, the order is placed, and a Paystack link comes back.
5. If the model calls `place_order` with the same quote again, the quote is gone: "That quote has expired or was already used."

Look at what each detail buys:

1. **`place_order` takes only a quote ID.** The model can't slip a different dish or quantity in at the last step; the server places exactly what was quoted, at the price *we* worked out.
2. **`Peek` before asking, `Take` after.** If Bayo says no, or the host never asks, the quote isn't used up; it just expires. Only a yes uses it.
3. **The idempotency key is `"mcp-" + quoteID`.** If two calls race past `Take` somehow, or a retry arrives after a crash, lesson 15's unique `(customer_id, idempotency_key)` index means one order at most.
4. **`quantity` at most 5**, lower than the app's 20. AI orders get tighter limits than people tapping buttons.
5. **The description says "only call place_order if they clearly say yes".** That's an instruction to the model, and good models follow it. But we don't *rely* on it: Layers 1 and 3 hold even if the model ignores it, and Layer 2 holds even if the host can't ask.
6. **Annotations**: `place_order` has `ReadOnlyHint: false` and `OpenWorldHint: true` (it starts a payment with Paystack). Hosts generally ask the person before calling such tools, which is one more check, from the host's side.
7. **Without elicitation**, Layers 1 and 2 remain: the model must have made a quote, shown it, and used it once, and Bayo still has to pay on Paystack's page himself.

**Next:** [[backend/frameworks/net-http/06-other-ways-to-talk/059-mcp-in-production-3|MCP in Production 3: Prompt Injection, Limits and an Audit Trail]].

## About this lesson
<!-- bite: 3ab65374-3d1a-4e72-b5a9-a7aa29379414 -->

Part 2 of 3 of the old lesson *MCP in Production*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/net-http/06-other-ways-to-talk/059-mcp-in-production-3|MCP in Production 3: Prompt Injection, Limits and an Audit Trail]] until it is brought to the standard.
