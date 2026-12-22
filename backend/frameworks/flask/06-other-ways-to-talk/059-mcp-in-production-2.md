---
id: f1971e07-ca9a-4faf-a55f-a59b3492d753
---

# MCP in Production 2: No Spending on a Guess

**Elicitation is an MCP feature where the server asks the person a question through the host's own interface, a dialog the person answers directly, so the model can't answer it for them.**

## Before you start
<!-- bite: b8432056-6c68-4d15-801b-9d8ccfe81e00 -->

You should have authenticated MCP actors from [[backend/frameworks/flask/06-other-ways-to-talk/058-mcp-in-production-1|MCP in Production 1: Logging In as the Person]], and quote storage can reuse Real-time Updates 2's ticket machinery (GETDEL) in Redis.

After this lesson you will be able to:

1. Refuse the one-shot `place_order`: build quote-then-place in two tools, the quote taken exactly once with GETDEL.
2. Confirm with the person through elicitation — three-valued (yes / no / unsupported) — with the sync/async bridge stated honestly.
3. Keep payment with the person, cap AI quantity at 5, and cancel unpaid orders after 30 minutes so a confused assistant can't hold the menu hostage.

## What elicitation is
<!-- bite: 073c374d-adb0-4c02-a4fe-4ac275e5f218 -->

Bayo's assistant can read his orders. Now it wants to place one — and one misunderstood sentence, one injected review, one retry loop could spend his money. So how do we let an AI order without letting it guess-spend?

This is part 2 of 3. We see how *not* to write `place_order`, then build it in layers: a quote, a confirmation, tighter limits, and payment that stays with Bayo. Part 3 shrinks what injected text can do and caps the whole thing per person per day.

## Where we stopped
<!-- bite: e4b8a5c3-e68e-4af6-a19b-cfb273781b35 -->

Part 1 logged the assistant in as Bayo with his scopes. The obvious next tool, "place an order for this dish and quantity", would let one misunderstood sentence spend his money.

## Terms used in this lesson
<!-- bite: 0355a74e-e08e-464d-b9a2-5e2366ffd649 -->

1. **Elicitation**: This is an MCP feature where the server asks the person a question through the host's interface ("Place this order?") and gets their answer, without the model being able to answer for them.
2. **Quote**: This is a server-side, short-lived record of exactly what was checked (dish, quantity, total) under an unguessable id. `place_order` spends quotes, not arguments.

## Step 1: an AI must not spend money on a guess
<!-- bite: 917fb161-cb1f-4709-8cf4-4e7379c554e4 -->

Now the tool everyone's waiting for. Here's how **not** to write it:

```python
# DON'T: one call, and money is committed
@mcp.tool()
def place_order(dish_id: int, quantity: int) -> dict:
    order = orders_service.place(actor, dish_id, quantity)
    checkout = payments_service.start_checkout(actor, order.id)
    # ...and charge a saved card
```

One misunderstanding, one injected sentence, one loop, and money moves. We'll build three layers instead, each one strong on its own.

### Layer 1: the AI can't pay

The most important design decision costs nothing: **no tool can complete a payment.** `place_order` creates an unpaid order and returns Payments and Webhooks 1's Paystack checkout link. Bayo opens it and pays on Paystack's page, himself. If the AI misunderstood, the worst case is an unpaid order, and Payments and Webhooks 2's rule means the kitchen doesn't cook unpaid orders.

A small job (Background Jobs 1's queue) cancels unpaid orders after 30 minutes and gives their portions back, so a confused AI can't take all the jollof off the menu either (Step 2).

### Layer 2: ask the person, outside the model

Before placing the order, the server asks **Bayo**, not the model, through **elicitation**. The host shows Bayo a real dialog, and only Bayo can answer it. The model can't click "yes" for him.

In FastMCP, elicitation lives on the request context and is a coroutine — in this threaded subject the one tool that elicits is therefore `async def`, running its sync service work through `anyio.to_thread` rather than blocking the SDK's loop (stated plainly, because mixing models silently is how deadlocks are born). It exists only if the client declared the capability when it connected; if it didn't, the call raises, and we treat that as "unsupported" — not as "no":

```python
from pydantic import BaseModel


class ConfirmSchema(BaseModel):
    confirm: bool


async def confirm_with_person(ctx, message: str) -> bool | None:
    """True/False from the person, or None when this host can't elicit."""
    try:
        result = await ctx.elicit(message=message, schema=ConfirmSchema)
    except Exception:
        return None                      # host doesn't support elicitation (or errored): fall through to other layers
    return result.action == "accept" and result.data is not None and result.data.confirm is True
```

Returning `None` for "couldn't ask" and `False` only for a real "no" matters: hosts are uneven here (some assistants support elicitation, older or simpler ones don't — verified in scratch with both fake hosts), and part 3's layers are designed so unsupported elicitation degrades gracefully rather than opening a hole. (Installed-SDK honesty: on `mcp` 1.30 the elicitation schema is a pydantic model class passed to `ctx.elicit`, and the result carries `.data` — the sibling subjects' dict-schema spelling predates this version's API.)

### Layer 3: a quote, then an order

For hosts without elicitation, and as a second lock for those with it, ordering takes **two tools**:

1. **`prepare_order`** checks everything (the dish exists, it's available, the quantity is allowed, the price) and returns a **quote**: a short summary and a `quoteId`, valid for 5 minutes. It changes nothing.
2. **`place_order`** takes only the `quoteId`. It places exactly what the quote said, once.

Quotes live in the limits Redis (Caching with Redis 2's `noeviction` store), keyed per user, taken with `GETDEL` — peek never exists here, only take-once. This subject already has the machinery: Real-time Updates 2's `RedisTicketStore` *is* a SET-with-EX / GETDEL store, so a quote is a ticket with a different payload:

```python
class Quotes:
    """Quote-then-place: save for 5 minutes, take exactly once (GETDEL), per user."""

    def __init__(self, tickets):
        self._tickets = tickets

    def save(self, user_id: int, quote: dict) -> str:
        quote_id = secrets.token_urlsafe(32)
        self._tickets.set(f"quote:{user_id}:{quote_id}", quote, ttl_seconds=300)
        return quote_id

    def take(self, user_id: int, quote_id: str) -> dict | None:
        return self._tickets.redeem(f"quote:{user_id}:{quote_id}")
```

```python
@mcp.tool()
def prepare_order(
    ctx: Context,
    dish_id: Annotated[str, Field(pattern=r"^\d{1,18}$")],
    quantity: Annotated[int, Field(ge=1, le=5)],
) -> dict:
    """Checks a possible order and returns a quote with the total. Nothing is ordered or paid.

    Show the quote to the person and only call place_order if they clearly say yes.
    """
    actor = current_actor(ctx)
    need_scope(actor, "orders:write")

    def work():
        dish = menu_service.get(int(dish_id))
        quote = {"dishId": dish["id"], "quantity": quantity,
                 "totalKobo": dish["price_naira"] * 100 * quantity}
        quote_id = quotes.save(actor.id, quote)
        return {"quoteId": quote_id,
                "summary": f"{quantity} x {dish['name']}, total {naira(quote['totalKobo'])}",
                **quote}

    return safely(work, actor=actor, tool="prepare_order")
```

```python
@mcp.tool()
async def place_order(ctx: Context, quote_id: str) -> dict:
    """Places an order from a quote made by prepare_order, after the person has said yes.

    Returns a payment link the person must open to pay. The order is not cooked until it's paid.
    """
    actor = current_actor(ctx)
    need_scope(actor, "orders:write")

    quote = await anyio.to_thread.run_sync(quotes.take, actor.id, quote_id)
    if quote is None:
        raise ToolError("That quote has expired or was already used. Call prepare_order again.")

    confirmed = await confirm_with_person(
        ctx, f"Order {quote['quantity']} x dish {quote['dishId']} for {naira(quote['totalKobo'])}?")
    if confirmed is False:
        raise ToolError("The person said no, so nothing was ordered.")

    def check_and_place():
        limits.check_daily_cap(actor, quote["totalKobo"])   # part 3, fails closed
        order = orders_service.place(
            actor, quote["dishId"], quote["quantity"],
            idempotency_key=f"mcp-{quote_id}", placed_via="mcp",
            placed_by_client=actor.client_id,
        )
        checkout = payments_service.start_checkout(actor, order["id"])
        limits.record_placed(actor, quote["totalKobo"])
        return {
            "orderId": order["id"],
            "total": naira(order["total_naira"] * 100),
            "payHere": checkout["checkout_url"],
            "note": "Open the payment link to pay. The order is cooked once it's paid.",
        }

    return await anyio.to_thread.run_sync(
        lambda: safely(check_and_place, actor=actor, tool="place_order"))
```

Look at what each detail buys:

1. **`place_order` takes only a quote id.** The AI can't slip a different dish or quantity in at the last step; the server places exactly what was quoted, using the price *we* calculated.
2. **`quotes.take(actor.id, quote_id)`** reads and deletes in one Redis command (`GETDEL`, Real-time Updates 2's trick again), and the key includes the user id. A quote can be used once, only by the person it was made for. Another user's assistant, guessing quote ids, gets nothing.
3. **The idempotency key is `mcp-{quote_id}`.** If the AI's connection drops and it retries `place_order`... the quote is already taken, so it gets "already used". And if two calls race, Idempotency 2's unique `(customer_id, idempotency_key)` constraint means one order at most.
4. **`quantity` max 5**, lower than the app's 20. AI orders get tighter limits than people tapping buttons (the cap is `le=5` in the tool's schema, enforced by the SDK before the handler even runs — verified: quantity 6 never reaches `work()`).
5. **The description says "only call place_order if they clearly say yes".** That's an instruction to the model, and good models follow it. But notice we don't *rely* on it: Layers 1 and 2 hold even if the model ignores it.
6. **Payment stays with Bayo.** The tool returns the checkout link; only Bayo opening it moves money. The order records `placed_via='mcp'` and `placed_by_client` from the actor (part 1's migration), so support can always answer "did I order this?".

## Seeing a quote, then an order
<!-- bite: 249239b3-b274-43fa-9d92-dbc8915111a1 -->

The layers from this step, from the first call to the money.

![An AI must not spend money on a guess: prepare_order with a quantity of at most 5 checks the dish, availability and price and saves a quote in Redis for 5 minutes, like 2 x Jollof rice, N3,000; place_order takes only the quoteId with GETDEL, asks Bayo to confirm through elicitation in the host's own dialog (accept, decline, or unsupported), and places exactly what was quoted, unpaid, with placed_via mcp; Bayo opens the payment link himself, and unpaid orders are cancelled after 30 minutes with portions returned](../../../images/fl-quote-confirm.svg)

## Step 2: the canceller for unpaid orders
<!-- bite: 26a10d68-db98-4c0e-89c2-549f8ff21e2a -->

Layer 1 needs its backstop job: orders nobody pays for must give their portions back. A maintenance processor on Background Jobs 1's queue, scheduled every 5 minutes by the planner (Background Jobs 2's slot pattern):

```python
def cancel_stale_unpaid(deps, payload: dict) -> dict:
    """30-minute backstop: unpaid pending orders give their portions back."""
    cancelled = 0
    with deps.pool.connection() as conn:
        with conn.transaction():
            rows = conn.execute(
                "SELECT id, dish_id, quantity FROM orders "
                "WHERE status = 'pending' AND paid_at IS NULL "
                "AND created_at < now() - interval '30 minutes' "
                "ORDER BY id FOR UPDATE SKIP LOCKED"
            ).fetchall()
            for order_id, dish_id, quantity in rows:
                conn.execute(
                    "UPDATE orders SET status = 'cancelled' WHERE id = %s", (order_id,))
                conn.execute(
                    "UPDATE dishes SET portions_left = portions_left + %s WHERE id = %s",
                    (quantity, dish_id),
                )
                cancelled += 1
    return {"cancelled": cancelled}
```

`FOR UPDATE SKIP LOCKED` is Payments and Webhooks 3's claim shape: two workers cancelling at once take different rows, and a row already settled by a late payment (status flipped, `paid_at` set in the same predicate) is never touched — the `WHERE` re-checks under the lock's protection. The planner enqueues it on a five-minute slot key alongside part 2's maintenance kinds (`cancel-stale-<slot>`), and the worker registry gains the kind. (Verified in scratch: a backdated unpaid order cancelled, its 3 portions restored, status `cancelled` — the status part 1's migration added.)

One ordering honesty: a payment landing *during* the canceller's transaction either commits first (the row's `paid_at` is set, the canceller's `SELECT … FOR UPDATE` under READ COMMITTED re-reads and skips it) or after (the canceller locks first; the payment's `UPDATE orders SET paid_at` waits, then applies to a `cancelled` order — the kitchen rule still refuses to cook it, and support refunds the duplicate pair through Payments and Webhooks 4's machinery). The window is small, named, and money-safe in both directions.

## The Python in this lesson
<!-- bite: bff816f9-3d2d-4a62-b609-3d15ea178c81 -->

1. **`anyio.to_thread.run_sync(...)` around sync service work in the one async tool**: Elicitation is a coroutine; our services are blocking calls. The bridge is explicit and local to `place_order` — everything else stays sync, and no handler half-blocks the SDK loop on a database call.
2. **`ctx.elicit(message=..., schema=ConfirmSchema)`**: In the pinned SDK the schema is a pydantic model class, and the result carries `.action` and `.data`. Unsupported hosts raise (`McpError: Elicitation not supported` — verified with a no-callback fake host), which the three-valued helper maps to `None`, never to `False`.
3. **`tickets.set/redeem` reused as the quote store**: Batch 8's `RedisTicketStore` (SET EX + GETDEL) needs no new client, no new Redis, no new code path — a quote is a ticket whose payload is a purchase summary, keyed per user.
4. **`Field(ge=1, le=5)` on quantity**: The schema cap runs in the SDK before the handler — a model asking for 6 gets a tool error and our code never executes (verified). Tighter limits for AI callers than for people (20 in the app), stated in the schema the model reads.
5. **`SKIP LOCKED` in the canceller**: The claim shape from webhook deliveries, now sweeping instead of sending: rival cancellers take disjoint rows, and the predicate (`pending AND paid_at IS NULL` AND old) is re-evaluated under the lock's serialization.

## Your project so far
<!-- bite: 458f15d1-01b7-46b8-881e-b114267d4f45 -->

```text
mama-put/
└── app/
    ├── jobs/
    │   ├── processors.py         ← gains cancel_stale_unpaid (30-min unpaid backstop)
    │   ├── schedules.py          ← five-minute cancel-stale slot in the planner tick
    │   └── worker_loop.py        ← cancel_stale_unpaid kind registered (concurrency 1)
    └── mcp/
        ├── quotes.py             ← NEW: save/take over the ticket store (GETDEL, per user, 5 min)
        ├── confirm.py            ← NEW: confirm_with_person — True / False / None
        ├── server.py             ← prepare_order + place_order (async eliciting tool, to_thread bridge)
        └── limits.py             ← McpLimits.check_daily_cap/record_placed (part 3 details)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: fa543d4c-5b6c-4c47-a9d8-60fab15193ce -->

1. **A one-shot `place_order(dish, quantity)`.** Arguments the model chooses at spend time are exactly what injections and misunderstandings exploit. Quote first; spend the quote.
2. **Peekable quotes.** A GET-then-DEL pair lets two calls both spend one quote in the gap. `GETDEL` is one command — take-once is atomic or it is nothing.
3. **Treating "unsupported" as "no" (or as "yes").** Elicitation absence is `None`: it must neither block honest hosts nor silently approve. The other layers carry those hosts.
4. **Blocking the event loop with sync calls in the async tool.** `place_order` bridges with `anyio.to_thread`; a bare sync call there stalls every other MCP request on every quote-take.
5. **Letting the AI pay.** Any tool path that completes payment removes the human from the money loop. Checkout link out, Bayo pays, kitchen rule protects the pot.
6. **Unpaid orders with no reaper.** Without the 30-minute canceller, a confused assistant is a denial-of-stock attack on the menu. Portions must come back.

## Check your understanding
<!-- bite: 5b1d10d6-2dde-44ce-89c1-3b94af4ad732 -->

Try each one before you open the answer.

1. <!-- q: open id="73f27aae" -->
   The model calls `place_order` twice, fast, with the same quote id (a retry loop). Walk both calls.

   <details><summary>Answer</summary>

   The first `quotes.take` GETDELs the quote (gone from Redis in the same command), elicits, and places exactly one order with idempotency key `mcp-<quote_id>`. The second take finds nothing and the model reads "That quote has expired or was already used. Call prepare_order again." Even if both raced past the take, Idempotency 2's unique `(customer_id, idempotency_key)` constraint admits one order — the quote is the lock, the constraint is the backstop.

   </details>

2. <!-- q: mcq id="5c1524b6" -->
   A host without elicitation support connects. `confirm_with_person` returns `None`. What should `place_order` do?

   - [x] Proceed on the other layers: the quote was taken once, quantity stayed ≤5, the daily cap checks fail-closed, and payment still needs Bayo — only a real "no" (False) blocks
   - [ ] Refuse, because consent couldn't be asked
   - [ ] Ask the model to confirm in text instead
   - [ ] Treat `None` as consent granted by the host

   <details><summary>Answer</summary>

   Three-valued on purpose: `False` blocks, `True` approves, `None` (unsupported/errored) falls through to the remaining layers. Collapsing `None` into either boolean either breaks honest older hosts or trusts the very party elicitation exists to bypass.

   </details>

3. <!-- q: exact id="a7f424e8" answer="5" -->
   What is the maximum quantity `prepare_order` accepts, and where is that cap enforced?

   <details><summary>Answer</summary>

   5 — enforced by the tool's input schema (`Field(ge=1, le=5)`), which the SDK validates before the handler runs. The app's own cap is 20; AI callers get the tighter one, and quantity 6 never reaches our code (verified in scratch).

   </details>

4. <!-- q: open id="84ecdcd3" -->
   Why does `place_order` being `async def` not force the whole MCP server async?

   <details><summary>Answer</summary>

   Only elicitation is a coroutine in this design. The async tool bridges its sync work with `anyio.to_thread.run_sync` (quote take, cap check, service calls), so the SDK loop never blocks on psycopg/Redis, while every other tool stays a plain sync function the SDK runs on its threadpool. One explicit bridge at the one place the protocol forces async — not a model-wide transplant.

   </details>

5. <!-- q: mcq id="04d5d8b6" -->
   An unpaid order sits 31 minutes. The canceller and a late payment race. What are the outcomes?

   - [x] Payment first: the canceller's locked re-read sees `paid_at` set and skips it. Canceller first: the order is `cancelled` with portions returned, the payment still settles its money, and the kitchen rule refuses to cook it — support refunds via the normal path
   - [ ] Both win: the order is paid and cancelled
   - [ ] Both lose: money taken, portions kept, order pending forever
   - [ ] The canceller always loses, because payments check first

   <details><summary>Answer</summary>

   The `FOR UPDATE` lock serialises the two: whoever commits first decides, and the predicate (`pending AND paid_at IS NULL`) is re-evaluated under the lock. Money is never stranded silently — the second case lands in the paid-twice/refund machinery that already exists.

   </details>

## Practice
<!-- bite: 6c42f6eb-dd21-4323-8873-673b3ae3410a -->

1. With both fake hosts (Step 6 of part 3 has the full matrix): modern-accept places, modern-decline refuses with nothing stored, older-host places unpaid — then confirm the quote cannot be spent twice in any of them.
2. Backdate an unpaid order 31 minutes, run the canceller processor directly, and verify status `cancelled` and portions restored; run it again and confirm `{"cancelled": 0}`.

**Done when** a quote spends exactly once (second take gets "already used"), quantity 6 never reaches the handler, decline stores nothing, unsupported-host still only places unpaid-as-quoted, the canceller reclaims a stale order's portions exactly once, and no tool path can complete a payment.

## Before moving on
<!-- bite: 58c56709-9d7d-4c1c-9295-020e0ac1b602 -->

An assistant can now order for Bayo only as quoted, only after he confirms (when his host can ask), never paying itself, and never holding portions past half an hour unpaid.

What's left is everything around that core: text the model reads that was written by strangers, assistants calling in loops, and a record of who did what. Part 3 shrinks the blast radius to fit.

**Next:** [[backend/frameworks/flask/06-other-ways-to-talk/060-mcp-in-production-3|MCP in Production 3: Prompt Injection, Limits and an Audit Trail]]. Blast radius by design, per-user limits, a fail-closed daily cap, and the audit trail that answers "did I order this?".

## Related
<!-- bite: c5d15769-7bc5-4609-90eb-65705ae3055a -->

- [[backend/frameworks/flask/06-other-ways-to-talk/058-mcp-in-production-1|Previous: MCP in Production 1]]
- [[backend/frameworks/flask/05-what-real-products-need/039-background-jobs-1|Background Jobs 1]] — the queue the canceller rides

## About this lesson
<!-- bite: bcbddd31-fb0c-489c-9cd5-d2f5089ad6a6 -->

- **Not run yet:** written from [[backend/frameworks/express/06-other-ways-to-talk/059-mcp-in-production-2|MCP in Production 2]] in Flask idiom (quote-then-place over batch 8's ticket store — SET EX + GETDEL reused verbatim, per-user keys; elicitation as the one `async def` tool bridging sync services via `anyio.to_thread`, three-valued True/False/None verified against modern (accept/decline) and older (unsupported) fake hosts in scratch; payment kept with the person; quantity cap 5 enforced by schema before the handler; the 30-minute canceller as a SKIP LOCKED maintenance processor on a five-minute planner slot), and not run as a whole. Verified in scratch while writing: quote → accepted place (placed_via mcp, pay link returned) → second spend refused; decline stores nothing; older host places unpaid-as-quoted; scope-less actor refused by name; cap outage refuses place while search still works. Scratch ran on locally-present `postgres:16-alpine` + `redis:7-alpine`; lessons pin `postgres:17` / `redis:7` (official runs queued in LIVE-RUNS). No new routes; pin stays 56.
- **Level:** Advanced. Lesson 59, part 2 of 3 on MCP in production, in [[backend/frameworks/flask/index|Flask]]. Covers refusing the one-shot spend, quote-then-place with GETDEL take-once over the ticket store, three-valued elicitation with the sync/async bridge stated, quantity caps in the tool schema, payment kept with the person, placed_via audit fields, and the SKIP LOCKED canceller that returns portions for unpaid orders.
