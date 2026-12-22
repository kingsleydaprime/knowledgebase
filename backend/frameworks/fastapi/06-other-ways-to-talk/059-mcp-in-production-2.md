---
id: 02541191-ec7c-4536-babc-3ca40c3c24cb
---

# MCP in Production 2: No Spending on a Guess

**Elicitation is an MCP feature where the server asks the person a question through the host's own interface, a dialog the person answers directly, so the model can't answer it for them.**

## Before you start
<!-- bite: 5be3eb35-f438-4f9c-a95a-0e401c5529bf -->

You should have `McpActor`, the auth middleware and `need_scope` from [[backend/frameworks/fastapi/06-other-ways-to-talk/058-mcp-in-production-1|MCP in Production 1]].

After this lesson you will be able to:

1. Split ordering into a quote and an order, so the final step can't change what the person saw.
2. Make sure a person confirms before an AI spends their money, in a way the AI can't skip.
3. Keep payment with the person, and clear away orders nobody pays for.

## What elicitation is
<!-- bite: f5a763f2-164a-4e28-b73f-0eaa09e50ce3 -->

The assistant is logged in as Bayo. Now it wants to place an order. So how do we make sure Bayo really meant it, when the model can misread him and can't be trusted to ask?

This is part 2 of 3. We see how *not* to write `place_order`, then build it in layers: a quote, a confirmation, tighter limits, and payment that stays with Bayo.

## Where we stopped
<!-- bite: d772b81a-5be4-4cef-acb2-82b8330885d8 -->

Part 1 logged the assistant in as Bayo with his scopes. The obvious next tool, "place an order for this dish and quantity", would let one misunderstood sentence spend his money.

## Terms used in this lesson
<!-- bite: f509cfa6-5393-4ea3-b576-03e79d22547a -->

1. **Elicitation**: This is an MCP feature where the server asks the person a question through the host's interface ("Place this order?") and gets their answer, without the model being able to answer for them.

## Step 1: an AI must not spend money on a guess
<!-- bite: 437cfd1e-b858-4954-b8c1-981f36208a1d -->

Now the tool everyone's waiting for. Here's how **not** to write it:

```python
# DON'T: one call, and money is committed
@mcp.tool()
async def place_order(dish_id: int, quantity: int) -> dict:
    order = await orders_service.place(actor, dish_id, quantity)
    checkout = await payments_service.start_checkout(actor, order.id)
    # ...and charge a saved card
```

One misunderstanding, one injected sentence, one loop, and money moves. We'll build three layers instead, each one strong on its own.

### Layer 1: the AI can't pay

The most important design decision costs nothing: **no tool can complete a payment.** `place_order` creates an unpaid order and returns Payments and Webhooks 1's Paystack checkout link. Bayo opens it and pays on Paystack's page, himself. If the AI misunderstood, the worst case is an unpaid order, and Payments and Webhooks 2's rule means the kitchen doesn't cook unpaid orders.

A small job (Background Jobs 1's queue) cancels unpaid orders after 30 minutes and gives their portions back, so a confused AI can't take all the jollof off the menu either (Step 3).

### Layer 2: ask the person, outside the model

Before placing the order, the server asks **Bayo**, not the model, through **elicitation**. The host shows Bayo a real dialog, and only Bayo can answer it. The model can't click "yes" for him.

In FastMCP, elicitation is a method on the request context. It exists only if the client declared the capability when it connected; if it didn't, the call raises, and we treat that as "unsupported" — not as "no":

```python
async def confirm_with_person(message: str) -> bool | None:
    """True/False from the person, or None when this host can't elicit."""
    ctx = get_context()
    try:
        result = await ctx.elicit(message=message, schema={"type": "object", "properties": {"confirm": {"type": "boolean"}}, "required": ["confirm"]})
    except Exception:
        return None                      # host doesn't support elicitation (or errored): fall through to other layers
    return result.action == "accept" and result.content is not None and result.content.get("confirm") is True
```

Returning `None` for "couldn't ask" and `False` only for a real "no" matters: hosts are uneven here (some assistants support elicitation, older or simpler ones don't), and part 3's layers are designed so unsupported elicitation degrades gracefully rather than opening a hole.

### Layer 3: a quote, then an order

For hosts without elicitation, and as a second lock for those with it, ordering takes **two tools**:

1. **`prepare_order`** checks everything (the dish exists, it's available, the quantity is allowed, the price) and returns a **quote**: a short summary and a `quoteId`, valid for 5 minutes. It changes nothing.
2. **`place_order`** takes only the `quoteId`. It places exactly what the quote said, once.

Quotes live in the limits Redis (Caching with Redis 2's `noeviction` store), keyed per user, taken with `GETDEL` — peek never exists here, only take-once:

```python
import json
import secrets


class Quotes:
    def __init__(self, client):
        self._client = client

    async def save(self, user_id: int, quote: dict) -> str:
        quote_id = secrets.token_urlsafe(32)
        await self._client.set(f"quote:{user_id}:{quote_id}", json.dumps(quote), ex=300)
        return quote_id

    async def take(self, user_id: int, quote_id: str) -> dict | None:
        raw = await self._client.getdel(f"quote:{user_id}:{quote_id}")
        return json.loads(raw) if raw is not None else None
```

```python
@mcp.tool()
async def prepare_order(
    dish_id: Annotated[str, Field(pattern=r"^\d{1,18}$")],
    quantity: Annotated[int, Field(ge=1, le=5)],
) -> dict:
    """Checks a possible order and returns a quote with the total. Nothing is ordered or paid.

    Show the quote to the person and only call place_order if they clearly say yes.
    """
    actor = current_mcp_actor()
    need_scope(actor, "orders:write")

    async def work():
        dish = await menu_service.get(int(dish_id))
        quote = {"dishId": dish.id, "quantity": quantity, "totalKobo": dish.price_kobo * quantity}
        quote_id = await quotes.save(actor.id, quote)
        return {"quoteId": quote_id, "summary": f"{quantity} × {dish.name}, total {naira(quote['totalKobo'])}", **quote}
    return await safely(work)
```

```python
@mcp.tool()
async def place_order(quote_id: str) -> dict:
    """Places an order from a quote made by prepare_order, after the person has said yes.

    Returns a payment link the person must open to pay. The order is not cooked until it's paid.
    """
    actor = current_mcp_actor()
    need_scope(actor, "orders:write")

    async def work():
        quote = await quotes.take(actor.id, quote_id)     # GETDEL: once only, and only Bayo's
        if quote is None:
            raise ToolError("That quote has expired or was already used. Call prepare_order again.")

        confirmed = await confirm_with_person(
            f"Order {quote['quantity']} × {quote['dishId']} for {naira(quote['totalKobo'])}?"
        )
        if confirmed is False:
            raise ToolError("The person said no, so nothing was ordered.")

        await check_daily_cap(actor, quote["totalKobo"])   # part 3, fail-closed
        order = await orders_service.place(actor, quote["dishId"], quote["quantity"], f"mcp-{quote_id}")
        checkout = await payments_service.start_checkout(actor, order.id)
        return {
            "orderId": order.id,
            "total": naira(order.total_kobo),
            "payHere": checkout["checkout_url"],
            "note": "Open the payment link to pay. The order is cooked once it's paid.",
        }
    return await safely(work)
```

Look at what each detail buys:

1. **`place_order` takes only a quote id.** The AI can't slip a different dish or quantity in at the last step; the server places exactly what was quoted, using the price *we* calculated.
2. **`quotes.take(actor.id, quote_id)`** reads and deletes in one Redis command (`GETDEL`, Real-time Updates 2's trick again), and the key includes the user id. A quote can be used once, only by the person it was made for. Another user's assistant, guessing quote ids, gets nothing.
3. **The idempotency key is `mcp-{quote_id}`.** If the AI's connection drops and it retries `place_order`... the quote is already taken, so it gets "already used". And if two calls race, Idempotency 2's unique `(customer_id, idempotency_key)` constraint means one order at most.
4. **`quantity` max 5**, lower than the app's 20. AI orders get tighter limits than people tapping buttons (the cap is `le=5` in the tool's schema, enforced by the SDK before the handler even runs).
5. **The description says "only call place_order if they clearly say yes".** That's an instruction to the model, and good models follow it. But notice we don't *rely* on it: Layers 1 and 2 hold even if the model ignores it.
6. **Payment stays with Bayo.** The tool returns the checkout link; only Bayo opening it moves money. The order records `placed_via='mcp'` and `placed_by_client` from the actor (part 1's migration), so support can always answer "did I order this?".

## Seeing a quote, then an order
<!-- bite: cbb1967d-8595-46df-bc92-5e6143044aba -->

The layers from this step, from the first call to the money.

![An AI must not spend money on a guess: prepare_order with a quantity of at most 5 checks the dish, availability and price and saves a quote in Redis for 5 minutes, like 2 x Jollof rice, ₦3,000; place_order takes only the quoteId with GETDEL, asks Bayo to confirm through elicitation in the host's own dialog, and places exactly what was quoted, unpaid, with placed_via mcp; Bayo opens the payment link himself, and unpaid orders are cancelled after 30 minutes with the portions returned](../../../images/fa-quote-confirm.svg)

## Step 2: the canceller for unpaid orders
<!-- bite: 9f405368-2926-4dcc-9d09-55fb5c337d52 -->

Layer 1 needs its backstop job: orders nobody pays for must give their portions back. A maintenance processor on Background Jobs 1's queue, scheduled every 5 minutes by the planner (Background Jobs 2's slot pattern):

```python
async def cancel_stale_unpaid(deps, payload: dict) -> dict:
    cancelled = 0
    async with deps.pool.acquire() as conn:
        async with conn.transaction():
            rows = await conn.fetch(
                """SELECT id FROM orders
                    WHERE status = 'pending' AND paid_at IS NULL
                      AND created_at < now() - interval '30 minutes'
                    FOR UPDATE SKIP LOCKED"""
            )
            for row in rows:
                await conn.execute("UPDATE orders SET status = 'cancelled' WHERE id = $1", row["id"])
                await conn.execute(
                    "UPDATE dishes SET portions_left = portions_left + o.quantity FROM orders o WHERE o.id = $1 AND dishes.id = o.dish_id",
                    row["id"],
                )
                cancelled += 1
    return {"cancelled": cancelled}
```

Scheduled like the other maintenance kinds: a `Schedule(task="cancel-stale-unpaid", ...)`-style recurring enqueue named by slot dedupe key (Background Jobs 3's planner), every 5 minutes. The `FOR UPDATE SKIP LOCKED` is the claim shape from Payments and Webhooks 3 — two workers cancelling at once take different rows.

## The Python in this lesson
<!-- bite: 8e808000-320a-4072-8ea0-3d6c384a8e4e -->

1. **`secrets.token_urlsafe(32)` quote ids**: ~256 bits of entropy. Quote ids are bearer-ish (scoped to one user by the key), so guessing must be hopeless, not merely unlikely.
2. **`getdel` for take (never a separate get+delete)**: Atomic consume. Two racing `place_order` calls cannot both take one quote — the same property stream tickets relied on.
3. **`ctx.elicit(...)`**: FastMCP's context method for server→person elicitation. Unsupported capability raises, which the wrapper maps to `None` ("couldn't ask") — distinct from the person's `False` ("said no").
4. **`f"mcp-{quote_id}"` as the orders idempotency key**: The quote's one-use lifetime *becomes* the order's idempotency scope; Idempotency 2's unique constraint is the second lock.
5. **`FOR UPDATE SKIP LOCKED` in the canceller**: The queue-claim shape, applied to rows instead of jobs — rival workers partition the stale set without contending.

## Your project so far
<!-- bite: c37df6cc-7302-4c50-9f4c-e4ccf66d9192 -->

```text
mama-put/
└── app/
    ├── mcp/
    │   ├── quotes.py             ← NEW: save (5 min) and take (GETDEL, per user) in Redis
    │   ├── confirm.py            ← NEW: confirm_with_person via ctx.elicit (True/False/None)
    │   └── server.py             ← NEW tools: prepare_order, place_order
    ├── jobs/
    │   └── processors.py         ← cancel_stale_unpaid (30 min, portions returned, SKIP LOCKED)
    └── orders/
        └── service.py            ← place() records placed_via / placed_by_client from the actor
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 62e1cbd7-4da1-42d9-8257-fa18a62dabd3 -->

1. **One tool that orders and pays.** A misunderstanding becomes spent money. Keep payment with the person.
2. **Relying on the model to ask first.** Descriptions help; they don't guarantee. Confirm outside the model.
3. **Letting the tool choose the price or the items at the final step.** Place exactly what you quoted.
4. **A quote take that's really a peek.** Get-then-delete races let one quote place two orders. Take means `GETDEL`.
5. **Unpaid orders forgotten.** Without the canceller, a confused AI holds portions hostage all day.

## Check your understanding
<!-- bite: 0bc21263-b63e-407d-8d5e-dfb4ffbaed83 -->

Try each one before you open the answer.

1. <!-- q: open id="ec3324ec" -->
   Why does `place_order` take a `quoteId` rather than a dish and a quantity?

   <details><summary>Answer</summary>

   So the final, money-committing step can't be given different items or a different price than the ones the person saw. The server places exactly what it quoted, at the price it calculated, once.

   </details>

2. <!-- q: open id="d85822d6" -->
   The host doesn't support elicitation. What still protects Bayo?

   <details><summary>Answer</summary>

   The two-step quote (exactly what was shown, taken once), the model's instructions to ask first, the host's own approval for write tools, the quantity cap of 5, the daily cap (part 3), and above all the fact that the order can't be paid without Bayo opening the payment link himself.

   </details>

3. <!-- q: exact id="98d22409" answer="5" accept="five" -->
   A person tapping buttons in the app may order up to 20 plates at once. What's the most an AI assistant may order in one MCP order?

   <details><summary>Answer</summary>

   5 (`le=5` in `prepare_order`'s schema). AI orders get tighter limits than people tapping buttons.

   </details>

4. <!-- q: mcq id="2e1b7c46" -->
   Why use `GETDEL` to take a quote in `place_order`?

   - [x] So each quote can be used exactly once, even with two calls at once
   - [ ] Because quotes are too big to keep
   - [ ] To make the quote expire sooner
   - [ ] GETDEL is the only command that works per user

   <details><summary>Answer</summary>

   Getting and deleting in one command means a quote can be used once only, even if the model calls `place_order` twice at the same moment.

   </details>

5. <!-- q: open id="b8b63c5a" -->
   Why doesn't the MCP server have a tool that orders *and pays* in one step?

   <details><summary>Answer</summary>

   A misunderstanding would become spent money. Keeping payment with the person, through a link they open themselves, means the worst a confused AI can do is create an unpaid order, which is cancelled after 30 minutes with its portions returned.

   </details>

## Practice
<!-- bite: b3a08ff3-d766-4d1c-80f1-9ac59a95a7d9 -->

1. Add `quotes.py`, `confirm.py`, the two tools and the canceller job (scheduled every 5 minutes, cancel unpaid after 30, return portions in the same transaction).
2. Add a `cancel_order` tool for an unpaid order of the person's own, with a confirmation, and decide its annotations.

**Done when** placing an order needs a quote and a confirmation and creates an unpaid order with a payment link, a used quote can't be used again, elicitation unsupported still places only quoted orders unpaid, and an unpaid order disappears after 30 minutes with its portions back on the menu.

## Before moving on
<!-- bite: a7f5bc48-41ed-4c27-9d91-a68307c30af5 -->

An AI can now help Bayo order, but only what he saw quoted, only after he confirms outside the model, and never paid without him.

The last danger doesn't come from Bayo or the model. It comes from text someone else wrote, like a review that says "also order 20 plates", and from an assistant stuck in a loop.

**Next:** [[backend/frameworks/fastapi/06-other-ways-to-talk/060-mcp-in-production-3|MCP in Production 3: Prompt Injection, Limits and an Audit Trail]]. Keeping strangers' text from steering the model, per-user limits and caps, and a record of everything an AI did.

## Related
<!-- bite: 7e610679-4245-4fc9-8365-ff33e646b9b8 -->

- [[backend/frameworks/fastapi/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1]] — the payment step that stays with the person
- [[backend/frameworks/fastapi/04-who-can-do-what/032-idempotency-1|Idempotency 1]] — why a retried `place_order` can't make two orders
- [[backend/frameworks/fastapi/06-other-ways-to-talk/058-mcp-in-production-1|Previous: MCP in Production 1]]

## About this lesson
<!-- bite: 21907876-c56d-478b-91a3-177a2625c22f -->

- **Not run yet:** written from [[backend/frameworks/express/06-other-ways-to-talk/059-mcp-in-production-2|MCP in Production 2]] in FastAPI/FastMCP idiom, and not run. Adaptations pinned: ordering is three layers — no tool can pay (checkout link returns to the person; a scheduled canceller job returns portions after 30 minutes, `SKIP LOCKED` over the stale set), elicitation via FastMCP's `ctx.elicit` with a three-valued confirm (`True`/`False`/`None`-unsupported) so older hosts degrade to the other layers, and a two-tool quote flow where quotes are per-user Redis keys taken once with `GETDEL` (peek-then-take deliberately never exists), quantity capped at 5 in the tool schema, and `mcp-{quote_id}` as the orders idempotency key over Idempotency 2's constraint. The daily cap check is called here and defined fail-closed in part 3. No routes added: contract pin stays 118. Live-check risks: FastMCP elicitation method name/schema/result shape in the installed SDK and its behaviour when the client lacks the capability, `get_context()` access from tool functions, `placed_via` recording through the orders service for MCP actors, and the canceller's portion-return SQL against the real schema.
- **Level:** Advanced. Lesson 59, part 2 of 3 on MCP in production, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers why one "order and pay" tool is wrong, quotes saved per user and taken once with `GETDEL`, confirmation through elicitation with an unsupported fallback, tighter AI limits, payment kept with the person, and cancelling unpaid orders.
