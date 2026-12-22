---
id: 48b0b4b7-2afc-4e19-9313-116c6a2b681f
---

# GraphQL 2: N+1, Errors and Limits

**The N+1 problem is a query shape where fetching N parent rows triggers one extra query per child — N+1 queries where 2 would do.**

## Before you start
<!-- bite: b1634098-19a8-4cd5-8012-f17900093581 -->

You should have sync Strawberry GraphQL from [[backend/frameworks/flask/06-other-ways-to-talk/052-graphql-1|GraphQL 1: A Schema on the Same Services]], mounted once at `/graphql` over the same services.

After this lesson you will be able to:

1. Count and fix the N+1 problem in sync execution — with a priming loader, because there is no event-loop tick to batch in — citing the shared 21 → 2 arithmetic.
2. Mask unexpected errors while our own `AppError`s keep REST's stable codes in `extensions`.
3. Refuse expensive queries before any resolver runs: depth, aliases, and a cost budget (the worked 403 > 300 case), with list caps as the first line.

## What the N+1 problem is
<!-- bite: 679d79d4-09f8-4b08-a456-ac17682fc622 -->

Part 1's screen query looks harmless. So why does it run 21 database queries — and how do errors, depth and cost get bounded when the client writes the query? GraphQL invites it structurally: every nested field is a resolver, and resolvers that fetch per parent multiply queries by list length. It is the first bug every GraphQL API ships, and the fix is batching loads per request.

This is part 2 of 2. The loader, errors, budgets, and an honest word on when GraphQL should not be the door at all.

## Where we stopped
<!-- bite: a300a99c-9bb0-4696-a6c7-9662bb87bf30 -->

Part 1 left the OrderScreen query working — and quietly expensive. `me { orders { dish { name } } }` resolves `dish` once per order. At 20 orders that's 21 queries for one screen; the database notices long before we do.

## Terms used in this lesson
<!-- bite: 85a2770a-2eb6-414d-b9e4-962fa0ba0843 -->

1. **DataLoader**: This is the batching pattern: collect individual `load(id)` calls made in one tick of work, fetch them with one `WHERE id = ANY(...)` query, and hand results back in request order. (Strawberry ships one for async execution; sync execution needs the priming variant below.)
2. **Masking**: This is replacing errors we don't recognise as safe with a generic message, so SQL text and stack traces never reach the client. Our own `AppError`s pass through unmasked with their stable codes.
3. **Cost budget**: This is a per-query price ceiling (300 here) where list fields multiply their subtree by `first`. Over budget: refused before execution.

## Step 1: the N+1 problem, and the priming loader
<!-- bite: da00fea0-eaea-4c59-8ad7-b0d4f6d6b4cb -->

Look at this harmless-looking query:

```graphql
{ me { orders(first: 20) { id dish { name } } } }
```

Without care: 1 query for the 20 orders, then `OrderType.dish` runs 20 times, and that's 20 queries for dishes, many of them the same dish (half of Mama's orders are jollof). 21 queries for one small screen. With 50 orders, 51. That's the **N+1 problem**, and every GraphQL API meets it on its first day.

The async subject leans on Strawberry's DataLoader: during one tick of the event loop it collects every `load(id)` call, then calls the batch function once. **Sync execution has no tick.** Resolvers run one at a time on the request thread, depth-first; by the time the second order's `dish` resolver runs, the first has long finished. Waiting for a batch window that never comes is not a design.

The sync twin is **priming**: the resolver that already knows the whole list primes the loader with every id it is about to need, in one `ANY` query, and per-dish resolvers then read the request cache. `app/graphql/loaders.py`:

```python
class DishLoader:
    """Per-request dish loader with priming — the sync twin of DataLoader."""

    def __init__(self, menu_repository):
        self._repo = menu_repository
        self._cache: dict[int, dict | None] = {}

    def prime(self, dish_ids) -> None:
        missing = [i for i in dict.fromkeys(dish_ids) if i not in self._cache]
        if not missing:
            return
        for dish in self._repo.find_by_ids(missing):
            self._cache[dish["id"]] = dish
        for dish_id in missing:
            self._cache.setdefault(dish_id, None)

    def load(self, dish_id: int) -> dict | None:
        if dish_id not in self._cache:
            self.prime([dish_id])
        return self._cache[dish_id]
```

and `find_by_ids` is one query (both repositories gain it; the in-memory one filters its list):

```sql
SELECT id, name, price_naira, available, portions_left, photo FROM dishes WHERE id = ANY(%s) ORDER BY id
```

The list resolver primes before constructing types:

```python
@strawberry.field
def orders(self, info: Info, first: int = 20) -> list[OrderType]:
    actor = need_user(info)
    rows = info.context["services"]["orders"].list_oldest_first(
        actor, None, min(first, 50), None)[0]
    info.context["loaders"]["dish"].prime([r["dish_id"] for r in rows])
    return [to_order_type(r) for r in rows]
```

Now those 20 orders cost **two** queries: one for the orders, one for all their dishes. And duplicate ids are loaded once: the loader also remembers what it already loaded *in this request*. (Verified in scratch with a counting repository: the primed screen ran exactly one `find_by_ids` and zero single loads.)

Two rules the loader is strict about:

1. **Return results keyed by id, never by position.** `prime` fills a dict keyed on dish id; `load` reads the key it was asked for. Postgres returns rows in any order — a positional mapping would show Ada's order with Bayo's dish.
2. **One set of loaders per request.** That cache is a per-request memory. Share loaders across requests and you'd serve one person's view to another, and keep stale dishes forever. Inside `get_context` (part 1), they're born and die with each request — which is also why a `load` for an unprimed id (the single-`dish` query) is still correct, just one small query.

## Seeing N+1 fixed
<!-- bite: c5b400ff-629b-4167-834a-0aed3b60585e -->

The query from this step, counted both ways.

![The N+1 problem: 20 orders each asking for their dish run 1 query for the orders and 20 for the dishes, 21 in all (30 orders: 31); the sync priming loader fills the per-request cache with one find_by_ids ANY query before the dish fields resolve, so it is 2 queries; a cost budget of 300 also refuses the worked example costing 1 + 8 x 50 + 2 = 403 before any resolver runs](../../../images/fl-dataloader.svg)

## Step 2: errors
<!-- bite: 6d662c63-786b-46c3-86a0-ab6f5856e7bd -->

GraphQL reports errors differently from REST. The HTTP status is usually **200**, and the body has `data` (what worked) and `errors` (what didn't), side by side:

```json
{
  "data": { "order": null },
  "errors": [
    {
      "message": "Order 99 was not found.",
      "path": ["order"],
      "extensions": { "code": "order-not-found", "kind": "not_found" }
    }
  ]
}
```

This is a feature: if `me` works and `order` fails, the screen still gets `me`. But it means clients must look at `errors`, not just the status.

Our services throw `AppError`s. Strawberry can **mask** every error it doesn't recognise as safe, replacing the message with "Unexpected error.", which is right: a crashed SQL query shouldn't send its text to the phone. The masking predicate receives the `GraphQLError` (whose `original_error` holds the cause), and our resolvers convert `AppError`s to `GraphQLError`s carrying the stable code — so only genuinely unexpected failures are masked:

```python
from graphql import GraphQLError
from strawberry.extensions import MaskErrors

from app.shared.errors import AppError


def _should_mask(error) -> bool:
    return not isinstance(error.original_error, (AppError, GraphQLError))


schema = strawberry.Schema(
    query=Query,
    mutation=Mutation,
    extensions=[
        CostLimitExtension,
        lambda: MaskErrors(should_mask_error=_should_mask),
    ],
)
```

(Installed-API honesty, scratch-verified: in `strawberry-graphql` 0.345 the predicate is a constructor *callable* receiving the error — not the older subclass-a-method shape — and conversions happen where errors are raised. A query with a non-numeric id raises `ValueError` in the resolver and answers `message: "Unexpected error."` with no detail leaked; an `AppError` from the service answers with its own message and `extensions.code` intact — the same promise as Errors 1: business errors in plain words with a stable `code`; unexpected errors hidden from the client and logged in full on our side. The `code` values are the same ones REST uses, so the phone team handles `not-enough-portions` the same way in both.)

## Step 3: protecting it from expensive queries
<!-- bite: 03688a9f-763b-476c-8a3f-58bc065189fe -->

In REST, each URL does a known amount of work. In GraphQL, the *client* writes the query, so the client chooses the work. A friendly client asks for one screen. A hostile one writes a query nested ten levels deep, or the same field 500 times under different names (aliases). Each is one small HTTP request, and each can make the server do enormous work.

Defences, from simplest:

1. **Caps on every list** (part 1), so nothing returns a million items.
2. **A maximum depth**, say 6 levels.
3. **A maximum number of aliases** (10) and of fields per query.
4. **A cost limit**: give fields a cost and refuse queries over a budget of 300.
5. **Rate limiting by cost**, not just by request, for a public API.
6. **Persisted operations**: the phone app's queries are registered when the app is built, and the server only runs those. Nobody can send a new query at all. It's the strongest protection, for an API used only by your own apps.

Items 2 to 4 are hand-built here as one Strawberry schema extension — no extra library exists in this ecosystem at parity, and the walk is thirty lines (`app/graphql/limits.py`, sync spelling):

```python
GRAPHQL_MAX_DEPTH = 6
GRAPHQL_MAX_ALIASES = 10
GRAPHQL_MAX_COST = 300
LIST_CAP = 50


def _first_arg(selection) -> int:
    for arg in selection.arguments or ():
        if arg.name.value == "first" and arg.value.kind == "int_value":
            return min(int(arg.value.value), LIST_CAP)
    return 1


def selection_cost(selection_set) -> int:
    """Fields count 1 each; a list field multiplies its subtree by min(first, 50)."""
    if selection_set is None:
        return 0
    total = 0
    for selection in selection_set.selections:
        if selection.kind == "fragment_spread":
            continue
        total += 1
        if selection.selection_set:
            total += selection_cost(selection.selection_set) * _first_arg(selection)
    return total
```

The extension runs the walk before execution. Two installed-API facts shaped it (both scratch-verified): in `strawberry-graphql` 0.345 the `on_operation` hook takes no argument and `execution_context.graphql_document` is still `None` at that stage — the extension parses `execution_context.query` itself; and `FieldNode.arguments` is `None` (not empty) when a field has no arguments, which the `_first_arg` guard above handles. A query like

```graphql
{ menu(first: 50) { id name available price { amount currency } portionsLeft photoUrl } me { name } }
```

costs: the menu subtree holds 8 fields (id, name, available, price, amount, currency, portionsLeft, photoUrl), multiplied by `first: 50` = 50 × 8 = 400, plus the `menu` field itself (1) and `me { name }` at 2 fields (me, name) = 2. Total 1 + 400 + 2 = **403 > 300**, refused before any resolver runs. A query nested 7 levels deep, or aliased 11 times, is refused the same way (`query-too-deep`, `query-too-many-aliases` in `extensions.code`). One honest undercount, inherited from the design: fragment spreads are skipped by the cost walker (depth and aliases *do* expand fragments), so a fragment-heavy query's true cost is higher than computed — the depth cap is what bounds that shape in practice.

Also: the general rate limit runs before `/graphql` (same before-request stack), and the body is small by nature. And since we use Bearer tokens, not cookies, a malicious website can't make Ada's browser send a logged-in GraphQL request: the token isn't attached automatically. If you ever switch to cookies, turn on CSRF protection for the endpoint.

## Seeing the cost refusal
<!-- bite: cc60125d-8086-4382-a4a5-e73e0b751503 -->

The worked example from this step, priced and refused.

![Cost limiting before execution: menu(first: 50) with an 8-field subtree costs 1 + 8 x 50 + 2 = 403 against a budget of 300, refused with query-too-expensive before any resolver runs; depth over 6 and aliases over 10 are refused the same way by the sync schema extension, which parses the query string itself because graphql_document is still None in on_operation](../../../images/fl-graphql-cost.svg)

## Step 4: GraphQL and the rest of the API
<!-- bite: f2c10615-805d-4acf-aaee-0063f4b69ff7 -->

**Versioning.** GraphQL APIs usually don't have v1 and v2. Because clients name every field they use, you can **add** freely (old clients don't ask for new fields), and for changes you mark the old field deprecated:

```python
@strawberry.field(deprecation_reason="Use price, which is in kobo.")
def price_naira(self) -> int: ...
```

Tools and GraphiQL show the warning. Then you measure which clients still ask for `price_naira` (Observability 1's logs can record the fields used), and remove it when nobody does. It's Versioning 1's "add, don't change", built into the language.

**Docs.** The schema *is* the documentation, and clients can download it (that's **introspection**). Some teams turn introspection off in production so strangers can't map the API; it's a small speed bump, not real security, since the rules are enforced in the services anyway.

**Caching.** REST GETs cache well with HTTP (Caching with Redis 2's `ETag`, `Cache-Control`), because each URL is one resource. GraphQL queries are usually POSTs to one URL, so HTTP caching mostly doesn't apply. The Redis cache in the menu service still works for both, because it sits *below* the API layer. Another win for putting it there.

**Files, webhooks, streams.** Uploads, Paystack's webhooks, and the kitchen's SSE stay REST. GraphQL is good at one thing: letting clients read and write a graph of data flexibly.

## Step 5: when GraphQL beats REST
<!-- bite: 6fe0e7a7-302a-488f-a244-f77373ad5fad -->

| GraphQL wins when... | REST wins when... |
|---|---|
| Many different clients (phone, web, partner) need different slices of the same data | The API is simple and the same for everyone |
| Screens need nested data from many resources at once | Responses map neatly to resources |
| Network round trips are expensive (mobile, far away) | You want HTTP caching and CDNs to do the work |
| The frontend team wants to move without waiting for new endpoints | Public, third-party users who need simple, predictable URLs and limits |
| You can afford the protection work (cost limits, persisted queries) | You want the least to secure and monitor |

For Mama Put, both: REST stays the main public API, and GraphQL serves the phone app's screens. Because both are thin layers over the same services, keeping two costs very little.

## Step 6: testing
<!-- bite: 8cf2f973-b872-42f3-bbf6-89917ae7832a -->

Through the test client, no network:

1. **The screen query**: one POST returns order + dish + me-orders in the asked shape, nothing extra.
2. **Priming counts**: wrap the menu repository in a counter; the primed screen costs 2 queries (orders + one `find_by_ids`), and a repeat `dish` load in the same request costs zero more.
3. **Errors**: unknown order → `extensions.code == "order-not-found"` with `data.order` null; a resolver crash (bad id type) → message `"Unexpected error."` and no internal detail in the body.
4. **Limits**: the 403-cost query refuses with `query-too-expensive` and runs zero resolvers (counter stays at zero); 11 aliases refuse; depth 7 refuses.
5. **Mutation rules inherited**: `placeOrder` with 21 plates refuses with the service's `too-many-plates`; with the same `idempotencyKey` twice, one order exists.

## The Python in this lesson
<!-- bite: 712bf6bf-6f2b-4886-84b0-5f5739292051 -->

1. **`prime(ids)` before constructing list types**: The sync batching move. List resolvers know every id upfront, so they fetch once with `ANY(%s)`; per-item resolvers read the per-request cache. The loader's `load` still works unprimed (one small query) for single-object queries.
2. **`dict.fromkeys` dedupe in `prime`**: Duplicate ids (half of Mama's orders are jollof) collapse before the query; the cache is keyed by id, so order of results never matters — the positional-mapping bug is impossible by construction.
3. **`MaskErrors(should_mask_error=callable)`**: In installed Strawberry the predicate is a constructor callable receiving the `GraphQLError`; `error.original_error` distinguishes our converted `GraphQLError`/`AppError` from the unexpected. Masking lives in the schema, so no resolver can forget it.
4. **`on_operation` parsing `execution_context.query`**: `graphql_document` is `None` at that stage in 0.345 (verified); the extension parses the string itself and lets Strawberry's own parser report syntax errors. Raising `GraphQLError` before `yield` refuses pre-execution with a clean error result.
5. **`selection.arguments or ()`**: graphql-core field nodes carry `arguments=None` when absent (verified — the unguarded loop crashed the extension silently inside execution). Small guards are the difference between a limit and a no-op.

## Your project so far
<!-- bite: 9b1c326d-2985-4bb0-a197-0e9ba5c7ecc0 -->

```text
mama-put/
└── app/
    ├── menu/
    │   ├── pg_repository.py      ← gains find_by_ids (one ANY query)
    │   ├── repository.py         ← in-memory find_by_ids
    │   └── service.py            ← get_many for batch loaders
    └── graphql/
        ├── loaders.py            ← DishLoader: prime/load, per-request cache
        ├── limits.py             ← cost/depth/alias walker + extension (parses query itself)
        └── schema.py             ← MaskErrors wired; AppError -> GraphQLError with codes
```

Only the new and changed files are shown. The contract pin stays at **56** (the endpoint remains undocumented in flasgger, by the part-1 choice).

## Common mistakes
<!-- bite: df98503e-179d-4d3d-878f-167518f98105 -->

1. **Per-order dish fetches.** A `dish` resolver that queries by itself is N+1 by construction. Prime in the list resolver; let single loads be the fallback, not the plan.
2. **Positional result mapping.** Batch results must be keyed back by id. `ANY` returns rows in database order; mapping by index shows Ada the wrong dish.
3. **Shared loaders.** A loader cache across requests serves one person's menu to another and never expires. Fresh per request, in `get_context`.
4. **Unmasked unexpected errors.** A resolver crash must answer "Unexpected error." — SQL text and paths are for your logs, never the phone.
5. **Limits only in documentation.** Depth/cost/alias caps must run *before* execution in an extension; checked after, the expensive query already ran.
6. **Forgetting the fragment undercount.** Cost skips fragment spreads while depth expands them; know which shapes your budget actually bounds.

## Check your understanding
<!-- bite: 12679f12-38e8-45cf-ae7c-561942c3ea49 -->

Try each one before you open the answer.

1. <!-- q: exact id="243b5e79" answer="2" -->
   The screen query asks for 20 orders and each order's dish. With priming, how many database queries does it cost in total?

   <details><summary>Answer</summary>

   2: one for the orders list, one `find_by_ids` ANY query priming every dish. Without priming it's 21 (30 orders: 31) — the N+1 the loader exists to collapse.

   </details>

2. <!-- q: open id="c74efbc0" -->
   Why can't sync execution borrow the async DataLoader's "collect loads in one tick" trick?

   <details><summary>Answer</summary>

   There is no tick. Sync resolvers run sequentially on the request thread, depth-first: the first order's `dish` resolver finishes before the second order's starts, so nothing ever accumulates to batch. Priming inverts the flow — the list resolver, which already holds every id, fetches once up front, and per-dish resolvers read the per-request cache.

   </details>

3. <!-- q: mcq id="ebf4096e" -->
   A query costs 403 against a budget of 300. What happens, and when?

   - [x] Refused before any resolver runs, with `query-too-expensive` in `extensions.code` — the extension walks the parsed document in `on_operation`
   - [ ] It runs, and the response is marked expensive in a header
   - [ ] It runs slower, with a warning in `extensions`
   - [ ] The list fields are silently truncated to fit

   <details><summary>Answer</summary>

   Cost is computed from the AST (list subtrees multiplied by `first`, capped at 50) before execution begins. 403 > 300 refuses the whole operation; no resolver, no query, no partial data — the client rewrites it smaller.

   </details>

4. <!-- q: mcq id="77c9343c" -->
   A resolver raises `ValueError` from a bad id conversion. What does the client see, and what does the log see?

   - [x] The client sees "Unexpected error." with no internal detail; the full `ValueError` with traceback goes only to our logs
   - [ ] The ValueError text, since all errors pass through
   - [ ] A 500 with a problem+json body

   <details><summary>Answer</summary>

   The client sees `{ "message": "Unexpected error." }` with no detail (the masking predicate only passes `AppError`/`GraphQLError` originals through, and the id crash is neither); the full error with traceback goes to our logs. Our own business errors, converted at the raise site, keep their messages and stable `extensions.code` — verified in scratch with both shapes.

   </details>

5. <!-- q: mcq id="0fdcc7ec" -->
   A client sends a query nested 7 levels deep (limit 6) built mostly from fragments. Which guard catches it?

   - [x] The depth walk, which expands fragment spreads when counting levels — even though the cost walker skips them
   - [ ] The cost walker, which expands fragments
   - [ ] Neither; fragments bypass both
   - [ ] The generic rate limiter

   <details><summary>Answer</summary>

   Depth and alias counting expand `...Frag` spreads into the tree they measure; cost deliberately skips spreads (an inherited simplification, stated in code). So a fragment-built deep query trips `query-too-deep` — the depth cap is what bounds the shape cost undercounts.

   </details>

## Practice
<!-- bite: 70a1d9fe-0147-4eab-a138-5419c42f8fa2 -->

1. Wrap the menu repository in a counting proxy: run the screen query primed and unprimed (disable the prime call in a scratch copy) and record both counts — 2 against 21 at 20 orders.
2. Send the 403-cost query, an 11-alias query, and a 7-deep query; confirm each refuses with its code and that the counting repository recorded zero queries for all three.

**Done when** the primed screen costs 2 queries, unknown orders answer with `order-not-found` in extensions while crashes answer "Unexpected error.", the 403-cost/11-alias/depth-7 queries all refuse pre-execution, and the mutation still inherits the service's rules.

## Before moving on
<!-- bite: 3553e615-9d28-48b7-aaad-1189ac81a598 -->

GraphQL is safe to leave open: batched, masked, and budgeted. It stays a thin second door over the same services — REST keeps the public API, GraphQL serves the phone.

Next door, for our own services only: a binary contract with deadlines in every call.

**Next:** [[backend/frameworks/flask/06-other-ways-to-talk/054-grpc-1|gRPC 1: A .proto and a Server]]. What gRPC is for, the `.proto` file, generated stubs committed, and a sync server started beside Flask from the composition root.

## Related
<!-- bite: 5ca4f2fb-c7b8-43e5-a4da-428ef990b896 -->

- [[backend/frameworks/flask/06-other-ways-to-talk/052-graphql-1|Previous: GraphQL 1]]
- [[backend/frameworks/flask/02-the-core-backend/009-errors-1|Errors 1]] — the codes the masked errors carry

## About this lesson
<!-- bite: 3a71646c-8282-47e2-a999-a2a1d2a2bc94 -->

- **Not run yet:** written from [[backend/frameworks/express/06-other-ways-to-talk/053-graphql-2|GraphQL 2]] in Flask idiom (sync priming loader replacing tick-batching DataLoader — verified with a counting repository: primed screen = 1 `find_by_ids` + 0 single loads; `MaskErrors` as constructor callable in installed Strawberry 0.345, with converted `AppError`s passing through codes and unexpected errors masked; cost/depth/alias extension parsing `execution_context.query` itself because `graphql_document` is `None` in `on_operation`, and guarding `arguments=None` — both scratch-caught), and not run as a whole. Scratch ran on locally-present `postgres:16-alpine`; lessons pin `postgres:17` (official runs queued in LIVE-RUNS). Contract pin stays 56 (endpoint undocumented by the part-1 choice).
- **Level:** Advanced. Lesson 53, part 2 of 2 on GraphQL, in [[backend/frameworks/flask/index|Flask]]. Covers the N+1 problem counted (21 → 2), batching-by-priming for sync execution with per-request loaders, masked errors carrying REST's stable codes, depth/alias/cost budgets enforced pre-execution with the worked 403 > 300 refusal, and when the GraphQL door is worth its protection work.
