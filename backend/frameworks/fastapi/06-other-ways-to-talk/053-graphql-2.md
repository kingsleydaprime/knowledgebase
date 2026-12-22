---
id: 177289dd-28bc-419a-aa8e-7af3a940bf31
---

# GraphQL 2: N+1, Errors and Limits

**The N+1 problem is when fetching a list of N things runs 1 query for the list and then N more queries, one per item, for something each item needs.**

## Before you start
<!-- bite: 89962871-a4c0-4fc1-a807-cb366d075960 -->

You should have the schema, Strawberry router and resolvers from [[backend/frameworks/fastapi/06-other-ways-to-talk/052-graphql-1|GraphQL 1]].

After this lesson you will be able to:

1. Fix the N+1 problem with Strawberry's DataLoader.
2. Paginate with connections, and turn `AppError`s into GraphQL errors with the same codes as REST.
3. Protect a GraphQL API from expensive queries with depth, alias and cost limits, and say when GraphQL beats REST and when it doesn't.

## What the N+1 problem is
<!-- bite: bf1754d2-38bf-4009-bbd3-540bff3f092a -->

The schema works and the resolvers call our services. So why does a 20-order query run 21 SQL queries, what happens to our errors, and how do we stop a client asking for the whole database? **GraphQL makes it easy to fall into, because each field's resolver runs on its own.**

This is part 2 of 2. We fix N+1, handle errors, add limits, fit GraphQL in with the rest of the API, and test it.

## Where we stopped
<!-- bite: 92297ead-4f54-40ea-94a5-50d9862baabc -->

Part 1 serves the schema over the same services. Each `Order.dish` resolver loads its own dish, errors come out however Strawberry likes, and nothing limits how deep or wide a query can go.

## Terms used in this lesson
<!-- bite: fcdae24d-87ac-4eba-a0b4-5d7292b2a16f -->

1. **N+1 problem**: This is when fetching a list of N things runs 1 query for the list and then N more queries, one per item, for something each item needs.
2. **DataLoader**: This is a small helper that collects all the "load dish 1", "load dish 4", "load dish 1" calls made during one moment and turns them into one batched query.
3. **Connection**: This is GraphQL's usual shape for a paginated list: `edges`, each with a `node` and a `cursor`, plus `pageInfo`.

## Step 1: the N+1 problem, and DataLoader
<!-- bite: 0ebf0a39-0836-4a79-8727-c27b8067d4fa -->

Look at this harmless-looking query:

```graphql
{ me { orders(first: 20) { edges { node { id dish { name } } } } } }
```

Without care: 1 query for the 20 orders, then `Order.dish` runs 20 times, and that's 20 queries for dishes, many of them the same dish (half of Mama's orders are jollof). 21 queries for one small screen. With 50 orders, 51. That's the **N+1 problem**, and every GraphQL API meets it on its first day.

Strawberry ships a DataLoader with the same contract as the JavaScript one: during one tick of the event loop, it collects every `load(id)` call, then calls *your* batch function once with all the keys.

`app/graphql/loaders.py`:

```python
from strawberry.dataloader import DataLoader


async def load_dishes(ids: list[int], repositories) -> list[Dish | None]:
    dishes = await repositories.menu.find_by_ids(ids)
    by_id = {dish.id: dish for dish in dishes}
    return [by_id.get(dish_id) for dish_id in ids]      # same order, same length — always


def create_loaders(repositories):
    return {"dish": DataLoader(load_fn=lambda ids: load_dishes(list(ids), repositories))}
```

and `find_by_ids` is one query:

```sql
SELECT * FROM dishes WHERE id = ANY($1::bigint[])
```

Now those 20 orders cost **two** queries: one for the orders, one for all their dishes. And duplicate ids are loaded once: the loader also remembers what it already loaded *in this request*.

Two rules DataLoader is strict about:

1. **Return results in the same order as the ids**, with the same length. Postgres returns rows in any order, which is why we build `by_id` and map over `ids`. Return them in the wrong order and Ada's order shows Bayo's dish.
2. **One set of loaders per request.** That memory of "already loaded" is a cache. Share loaders across requests and you'd serve one person's view to another, and keep stale dishes forever. Inside `context_getter`, they're born and die with each request.

## Seeing N+1 fixed
<!-- bite: a1adec58-6204-46f9-ad1e-79935bb7fa65 -->

The query from this step, counted both ways.

![The N+1 problem: 20 orders each asking for their dish run 1 query for the orders and 20 for the dishes, 21 in all (30 orders: 31); Strawberry's DataLoader collects every load(id) in one tick into one findByIds with WHERE id = ANY, so it is 2 queries; a cost budget of 300 also refuses the worked example costing 50 x 8 + 2 = 402 before any resolver runs](../../../images/fa-dataloader.svg)

## Step 2: errors
<!-- bite: c28008df-2cb2-4863-8b09-c851ef99537f -->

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

Our services throw `AppError`s. Strawberry can **mask** every error it doesn't recognise as safe, replacing the message with "Unexpected error.", which is right: a crashed SQL query shouldn't send its text to the phone. A small schema extension decides which errors are safe to show:

```python
from graphql import GraphQLError
from strawberry.extensions import MaskErrors
from strawberry.types.execution import ExecutionResult


class AppErrorMasking(MaskErrors):
    def should_mask_error(self, error: GraphQLError, original_error) -> bool:
        return not isinstance(original_error, (AppError, GraphQLError))
```

and the errors themselves are converted where they're raised — the services' `AppError` is caught by the extension's error handling and re-emitted with our stable code in `extensions` (the same promise as Errors and Structured Responses 1: business errors in plain words with a stable `code`; unexpected errors hidden from the client and logged in full on our side). The `code` values are the same ones REST uses, so the phone team handles `not-enough-portions` the same way in both.

## Step 3: protecting it from expensive queries
<!-- bite: 892d04e1-4b41-4882-9462-75444e815ef9 -->

In REST, each URL does a known amount of work. In GraphQL, the *client* writes the query, so the client chooses the work. A friendly client asks for one screen. A hostile one writes a query nested ten levels deep, or the same field 500 times under different names (aliases). Each is one small HTTP request, and each can make the server do enormous work.

Defences, from simplest:

1. **Caps on every list** (part 1), so nothing returns a million items.
2. **A maximum depth**, say 6 levels.
3. **A maximum number of aliases** (10) and of fields per query.
4. **A cost limit**: give fields a cost and refuse queries over a budget of 300.
5. **Rate limiting by cost**, not just by request, for a public API.
6. **Persisted operations**: the phone app's queries are registered when the app is built, and the server only runs those. Nobody can send a new query at all. It's the strongest protection, for an API used only by your own apps.

Items 2 to 4 are hand-built here as one Strawberry schema extension — no extra library exists in this ecosystem at parity, and the walk is thirty lines:

```python
GRAPHQL_MAX_DEPTH = 6
GRAPHQL_MAX_ALIASES = 10
GRAPHQL_MAX_COST = 300


def selection_cost(selection_set, first_args: dict) -> int:
    """Fields count 1 each; a list field multiplies its subtree by min(first, 50)."""
    total = 0
    for selection in selection_set.selections:
        if selection.kind == "fragment_spread":
            continue                                   # fragments: depth walks them in pass 2
        total += 1
        if selection.selection_set:
            sub = selection_cost(selection.selection_set, first_args)
            name = selection.name.value
            total += sub * first_args.get(name, 1)
    return total
```

The extension runs the walk before execution: depth of the selection tree, alias count, and cost (with `first:` read from each list field's arguments, capped at 50). A query like

```graphql
{ menu(first: 50) { edges { node { id name available price { amount currency } } } } me { name } }
```

costs: the menu subtree holds 8 fields (edges, node, id, name, available, price, amount, currency), multiplied by `first: 50` = 50 × 8 = 400, plus `me { name }` at 2 fields (me, name) = 2. Total 400 + 2 = **402 > 300**, refused before any resolver runs. A query nested 7 levels deep is refused the same way.

Also: Security 1's rate limit runs before `/graphql` (same middleware stack), and the body is small by nature. And since we use Bearer tokens, not cookies, a malicious website can't make Ada's browser send a logged-in GraphQL request: the token isn't attached automatically. If you ever switch to cookies, turn on CSRF protection for the endpoint.

## Step 4: GraphQL and the rest of the API
<!-- bite: d00c2ec9-ce8d-4858-a26b-8213d6abede1 -->

**Versioning.** GraphQL APIs usually don't have v1 and v2. Because clients name every field they use, you can **add** freely (old clients don't ask for new fields), and for changes you mark the old field deprecated:

```python
@strawberry.field(deprecation_reason="Use price, which is in kobo.")
async def price_naira(self) -> int: ...
```

Tools and GraphiQL show the warning. Then you measure which clients still ask for `price_naira` (Observability 1's logs can record the fields used), and remove it when nobody does. It's Versioning 1's "add, don't change", built into the language.

**Docs.** The schema *is* the documentation, and clients can download it (that's **introspection**). Some teams turn introspection off in production so strangers can't map the API; it's a small speed bump, not real security, since the rules are enforced in the services anyway.

**Caching.** REST GETs cache well with HTTP (Caching with Redis 2's `ETag`, `Cache-Control`), because each URL is one resource. GraphQL queries are usually POSTs to one URL, so HTTP caching mostly doesn't apply. The Redis cache in the menu service still works for both, because it sits *below* the API layer. Another win for putting it there.

**Files, webhooks, streams.** Uploads, Paystack's webhooks, and the kitchen's SSE stay REST. GraphQL is good at one thing: letting clients read and write a graph of data flexibly.

## Step 5: when GraphQL beats REST
<!-- bite: ee486917-54e2-4474-a48b-204d3330e564 -->

| GraphQL wins when... | REST wins when... |
|---|---|
| Many different clients (phone, web, partner) need different slices of the same data | The API is simple and the same for everyone |
| Screens need nested data from many resources at once | Responses map neatly to resources |
| Network round trips are expensive (mobile, far away) | You want HTTP caching and CDNs to do the work |
| The frontend team wants to move without waiting for new endpoints | Public, third-party users who need simple, predictable URLs and limits |
| You can afford the protection work (cost limits, persisted queries) | You want the least to secure and monitor |

For Mama Put, both: REST stays the main public API, and GraphQL serves the phone app's screens. Because both are thin layers over the same services, keeping two costs very little.

## Step 6: testing
<!-- bite: 7819f5bf-c9fd-4138-b89a-aab61ad84122 -->

GraphQL is just HTTP, so Testing 1's `ASGITransport` works:

```python
async def test_place_order_through_graphql_with_rest_rules(client, login):
    token = await login()
    response = await client.post(
        "/graphql",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "query": "mutation ($input: PlaceOrderInput!) { placeOrder(input: $input) { order { id total { amount } } } }",
            "variables": {"input": {"dishId": "1", "quantity": 21, "idempotencyKey": "gql-test-0001"}},
        },
    )
    assert response.status_code == 200
    assert response.json()["errors"][0]["extensions"]["code"] == "too-many-plates"
```

Also test: `portionsLeft` is `null` for a customer and a number for staff; `order` for someone else's order gives `order-not-found`; a query nested deeper than 6 is refused; the 402-cost query above is refused; and the N+1 fix, with a repository that counts calls, showing 20 orders' dishes load in **one** `find_by_ids`.

This lesson adds no routes, so the contract pin stays at **118**.

## The Python in this lesson
<!-- bite: 22075a14-180f-42c5-88e0-76f4b5bb6a3c -->

1. **`DataLoader(load_fn=...)`**: Strawberry's loader schedules the batch function on the next event-loop tick after the first `load()` — that's the collection window that makes 20 loads one query.
2. **`by_id.get(dish_id)` mapping over `ids`**: The order-preserving rebuild. The batch function must return a list the same length and order as its keys, or dishes land on the wrong orders silently.
3. **`MaskErrors.should_mask_error`**: Strawberry's masking hook. Returning `False` for our `AppError` lets its message and code reach the client; everything else becomes "Unexpected error.".
4. **Walking `selection_set.selections`**: The parsed query AST graphql-core hands the extension. Depth, aliases and cost are all properties of this tree, computed before any resolver runs.
5. **`extensions={"code": ..., "kind": ...}`**: Where our REST-stable codes live in a GraphQL error. Clients branch on `extensions.code`, never on message text.

## Your project so far
<!-- bite: 71cc0acc-5c37-4e92-aaef-35861b597de4 -->

```text
mama-put/
└── app/
    ├── factory.py                ← guard extension registered on the schema (depth/alias/cost)
    └── graphql/
        ├── loaders.py            ← DataLoader per request (find_by_ids, ANY($1))
        ├── errors.py             ← NEW: AppError masking extension (REST codes in extensions)
        └── guard.py              ← NEW: depth <= 6, aliases <= 10, cost <= 300
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: ad060726-b472-48b6-89cb-2eb6c3b577cc -->

1. **Loaders shared across requests.** One person's cached dishes leak to another, stale forever. Loaders are born per request, in the context getter.
2. **Returning batch results in database order.** Map back over the requested ids, every time.
3. **Unlimited depth, aliases or cost.** The client writes the work; refuse absurd work before resolvers run.
4. **Branching clients on error messages.** `extensions.code` is the contract; messages are for people.
5. **GraphQL everywhere.** Uploads, webhooks and streams are not queries. They stay REST.

## Check your understanding
<!-- bite: af155e1a-12ac-41f5-8842-215105e5d4b7 -->

Try each one before you open the answer.

1. <!-- q: exact id="e099af4a" answer="31" -->
   A query asks for 30 orders and each order's dish. Without a loader, how many SQL queries run?

   <details><summary>Answer</summary>

   31: 1 for the 30 orders + 30 for their dishes (30 + 1).

   </details>

2. <!-- q: exact id="a65beef8" answer="2" accept="two" -->
   The same 30-order query, with DataLoader. How many SQL queries run?

   <details><summary>Answer</summary>

   2: 1 for the orders + 1 batched `find_by_ids` for all their dishes.

   </details>

3. <!-- q: open id="37a85073" -->
   Why are loaders created inside `context_getter`, not once at start-up?

   <details><summary>Answer</summary>

   A loader remembers what it loaded, as a per-request cache. Shared across requests it would serve one person's view to another and keep stale dishes forever. Per request, its memory dies with the request.

   </details>

4. <!-- q: mcq id="f1cca8ce" -->
   Mama Put's GraphQL guard sets max depth 6. A client sends a query nested 7 levels deep. What happens?

   - [x] It's refused before any resolver runs
   - [ ] The deepest fields come back null
   - [ ] It runs, but slowly
   - [ ] Strawberry loads the rest lazily

   <details><summary>Answer</summary>

   The guard extension walks the selection tree first and refuses the whole query. Nothing runs.

   </details>

5. <!-- q: mcq id="919ce9a2" -->
   A GraphQL request fails one field with `dish-unavailable`. What HTTP status does the client usually see?

   - [x] 200, with an errors list beside data
   - [ ] 422, like REST
   - [ ] 500
   - [ ] 404

   <details><summary>Answer</summary>

   200 with `data` and `errors` side by side. That's GraphQL's shape: partial success is normal, and clients must read `errors` (and branch on `extensions.code`).

   </details>

## Practice
<!-- bite: e62e22b3-814a-413d-8a21-49daa10e2a7f -->

1. Add the loader, the masking extension and the guard, with the tests from Step 6.
2. Log which fields clients actually ask for (the guard's walk already visits them) and check GraphiQL still works with the guard on.

**Done when** the 30-order query runs 2 SQL queries (count them in the repository fake), the 402-cost and depth-7 queries are refused with a clear error and no resolver ran, a customer gets `portionsLeft: null` while staff get the number, and `placeOrder` with 21 plates fails with `too-many-plates` in `extensions.code`.

## Before moving on
<!-- bite: 3de1560c-5ff1-441a-a7f8-a82554f70db8 -->

GraphQL now batches its reads, speaks our error codes, and refuses absurd queries before they cost anything. Two doors, one kitchen.

Next door down the hall is a different conversation entirely: our own services, calling each other thousands of times a day, where loose JSON and hopeful timeouts are the problem.

**Next:** [[backend/frameworks/fastapi/06-other-ways-to-talk/054-grpc-1|gRPC 1: A .proto and a Server]]. What services gain from a strict binary contract, and a `grpc.aio` server running beside uvicorn in the same process.

## Related
<!-- bite: c9c1142f-b8d8-4c9b-a00b-04162ff0a756 -->

- [[backend/frameworks/fastapi/06-other-ways-to-talk/052-graphql-1|Previous: GraphQL 1]]
- [[backend/frameworks/fastapi/03-designing-the-api-properly/023-api-docs-1|API Docs 1]] — the OpenAPI document this endpoint's two HTTP operations joined

## About this lesson
<!-- bite: 08a2e8e5-0b32-4252-89f9-34cb709e9692 -->

- **Not run yet:** written from [[backend/frameworks/express/06-other-ways-to-talk/053-graphql-2|GraphQL 2]] in FastAPI/Strawberry idiom, and not run. Adaptations pinned: batching is Strawberry's own `strawberry.dataloader.DataLoader` (per-request, created in `context_getter`, batch function returning results in key order over one `find_by_ids`); error masking is a `MaskErrors` schema extension letting `AppError` codes through in `extensions` while unexpected errors stay hidden; depth/alias/cost protection is a hand-built schema extension walking the parsed selection tree (depth ≤ 6, aliases ≤ 10, cost ≤ 300 with list fields multiplying their subtree by `min(first, 50)` — the worked 402 > 300 example is asserted in the diagram script), since no Strawberry-native equivalent of GraphQL Armor exists at parity. No routes added: contract pin stays 118. Live-check risks: `strawberry.dataloader` import path and tick semantics in the installed version, `MaskErrors.should_mask_error` signature, schema-extension hook shape for pre-execution refusal, and fragment handling in the depth/cost walk.
- **Level:** Advanced. Lesson 53, part 2 of 2 on GraphQL, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers the N+1 problem and DataLoader, GraphQL error masking with REST codes in extensions, depth/alias/cost limits as a schema extension, GraphQL beside REST, and when GraphQL beats it.
