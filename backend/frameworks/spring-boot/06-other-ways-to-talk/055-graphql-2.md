---
id: cc1b2434-0515-4dce-88ee-2b26895c6e2d
---

# GraphQL 2: N+1, Errors and Limits

**The N+1 problem is when fetching a list of N things runs 1 query for the list and then N more queries, one per item, for something each item needs.**

## Before you start
<!-- bite: 2dc6a9de-4f30-4180-b8f0-f5a2153f2791 -->

You should have the schema, the starter wiring and the resolvers from [[backend/frameworks/spring-boot/06-other-ways-to-talk/054-graphql-1|GraphQL 1]].

After this lesson you will be able to:

1. Fix the N+1 problem with Spring for GraphQL's batch mapping — one query for all the dishes, results matched back by id.
2. Read GraphQL's error shape (HTTP 200, `data` beside `errors`) and keep REST's codes in the extensions.
3. Bound a query's depth and cost before any resolver runs, and say when GraphQL beats REST and when it doesn't.

## What the N+1 problem is
<!-- bite: cf0a558c-0ae4-4520-bf72-da0cb8a0cfcd -->

The schema works and the resolvers call our services. So why does a 20-order query run 21 SQL queries, what happens to our errors, and how do we stop a client asking for the whole database inside one POST? GraphQL makes it easy to fall into, because each field's resolver runs on its own — Part 1's innocent `dish(Order)` method is the whole trap in one line.

This is part 2 of 2. We fix N+1, harden the errors under test, add depth and cost limits, fit GraphQL in with the rest of the API, and say when it earns its place.

## Where we stopped
<!-- bite: c2d5ece4-1325-416e-8245-05b32991c1ee -->

Part 1 serves the schema over the same services. `Order.dish` loads its own dish per order, errors come out through `ApiGraphQlErrors`, and nothing limits how deep, wide or alias-twisted a single document may go — the `first` caps bound lists, but nesting multiplies lists, and nobody has counted that yet.

## Think of it like this
<!-- bite: b252305f-6dc9-4a3a-963b-0c7be95baf93 -->

Mama sends her apprentice to the market with a list of twenty ingredients. He can go stall by stall asking "have you seen pepper?" twenty times — or he can read the whole list at the first stall and collect everything in one walk, ticking items off.

And when a greedy uncle hands the apprentice a slip asking for the whole market, stall by stall, nested three counters deep, the apprentice just reads the slip, shakes his head, and refuses it *before* walking anywhere. The refusing is cheap; the walking would not be.

**Where the picture stops working.** Mama's apprentice can explain himself and negotiate. Our server refuses the whole document in one error and never starts cooking — there is no friendly counter conversation, which is why the limits are arithmetic a client can predict, not arguments it can win.

## Terms used in this lesson
<!-- bite: d55e7506-ce1a-435d-a612-04faa776c6b3 -->

1. **N+1 problem**: This is when fetching a list of N things runs 1 query for the list and then N more queries, one per item, for something each item needs.
2. **Batch mapping**: This is Spring for GraphQL's DataLoader-shaped answer: the engine collects every parent's key for one field in one tick, calls one method with all the keys, and matches results back per parent. It replaces the sibling subjects' hand-rolled `DataLoader` + batch function.
3. **Connection**: This is GraphQL's usual shape for a paginated list: `edges`, each with a `node` and a `cursor`, plus `pageInfo` (Part 1's `Connections`).
4. **Depth**: This is how deeply fields nest in one document: `menu { edges { node { name } } }` is depth 4.
5. **Cost**: This is a price charged per field occurrence before execution, with list fields (`menu`, `orders`) multiplying their subtree by the capped `first`. Part 2's limits refuse documents over budget.

## Step 1: the N+1 problem, and batch mapping
<!-- bite: 6b0bfda8-ee3f-4cd3-b17d-80218b42462f -->

Look at this harmless-looking query:

```graphql
{ me { orders(first: 20) { edges { node { id dish { name } } } } } }
```

Without care: 1 query for the 20 orders, then `Order.dish` runs 20 times — 20 queries for dishes, many of them the same dish (half of Mama's orders are jollof). 21 queries for one small screen. With 50 orders, 51. That is the **N+1 problem**, and every GraphQL API meets it on its first day. Part 1 planted it deliberately; today it gets fixed *without* touching the services — the fix lives at the GraphQL edge, which is the only place it can live, because the N+1 is a property of how the engine calls resolvers, not of any service method.

The Spring divergence, pinned: Express reached for the `dataloader` library — collect every `load(id)` in one tick, call your batch function once, and *you* map results back in key order. Spring for GraphQL builds the collection into the framework: **`@BatchMapping`** on the field resolver makes the engine do the collecting, and our method receives all the keys and returns a map keyed by dish id. The hand-rolled parts that remain are exactly two: deduplicating the keys, and building the map (Postgres returns rows in any order; returning them in database order would show Ada's order wearing Bayo's dish). `OrderGraphQl`'s `dish` method is replaced wholesale, and the controller gains `MenuRepository` appended — a read-only batch lookup at the presentation edge, the same repository `MenuService` reads through (no rule lives in this read; `getOrThrow`'s refusal semantics are deliberately *not* reproduced per-order — see the missing-dish note below):

```java
    @BatchMapping(typeName = "Order", field = "dish")
    public Map<String, Dish> dish(@BatchKeys List<String> dishIds) {
        Map<String, Dish> byId = new HashMap<>();
        List<Long> distinctIds = dishIds.stream()
                .map(GraphQlSupport::parseId)
                .distinct()
                .toList();
        for (Dish dish : menuRepository.findByIds(distinctIds)) {
            byId.put(String.valueOf(dish.id()), dish);
        }
        return byId;
    }
```

(`import org.springframework.graphql.data.method.annotation.BatchMapping;` and `...BatchKeys;`, plus `java.util.HashMap` and `java.util.Map`, join `OrderGraphQl`; the old per-order `dish(Order)` method is deleted in this change — one field, one resolver, no fallback path.) And the one batch query it needs, added to the menu repository — the named-template spelling of the siblings' `= ANY($1::bigint[])`, which in this subject's idiom is a collection bind the template expands:

```java
    // in menu/MenuRepository.java
    List<Dish> findByIds(List<Long> ids);
```

```java
    @Override
    public List<Dish> findByIds(List<Long> ids) {
        if (ids.isEmpty()) {
            return List.of();
        }
        return jdbc.query(
                "SELECT " + COLUMNS + " FROM dishes WHERE id IN (:ids)",
                Map.of("ids", ids), ROW_MAPPER);
    }
```

(in `PgMenuRepository`, `COLUMNS` and `ROW_MAPPER` its existing constants; the empty-guard matters because an empty `IN ()` is a SQL syntax error, not an empty result — the named template refuses to expand nothing. The in-memory twin is a synchronized loop over its list collecting matches, same contract.) Now those 20 orders cost **two** queries: one for the orders, one `findByIds` for all their dishes — with duplicate ids deduplicated before the query, where the siblings' DataLoader deduplicated the loads themselves (same saving, framework-side bookkeeping instead of library state to scope per request — which also deletes Part 2's Express-era worry about loaders leaking between requests: there is no loader instance to leak, because the engine's batch is built per execution from the document).

One honest edge, carried from Part 1's `!` warning: if a dish row vanished while its orders remained, the map misses its key, the framework resolves `Order.dish` to `null` against a `Dish!` field, and the parent order nulls with an error. With a foreign key from orders to dishes that state is unreachable in Mama Put; in a system without one, the field would be nullable `Dish` and the null would be data, not an error — stated so the choice is visible.

## Worked example 1: 21 queries become 2
<!-- bite: 743592a8-8bbe-4296-8a4d-42794faa5fd8 -->

The 20 orders' dish ids are `[1×10, 4×6, 7×4]` — jollof (dish 1) is half the list, as always.

| | Queries | Dish queries carry |
|---|---|---|
| Naive (Part 1's `dish(Order)`) | 1 (orders) + 20 (dishes) = **21** | one id each, dish 1 fetched 10 times |
| Batch mapping (this lesson) | 1 (orders) + 1 (`findByIds`) = **2** | `IN` list of the **3** distinct ids |

Same answer shape, a tenth of the database trips. The saving scales the wrong way for free: at 50 orders the naive count is 51 and the batch count is still 2.

## Seeing N+1 fixed
<!-- bite: 4db18d29-3e7b-44d5-94b5-47ae57e7234e -->

The query from this step, counted both ways.

![The N+1 problem fixed by batching: 20 orders each asking for their dish run 1 query for the orders and 20 for the dishes, 21 in all; with batch mapping every key in one tick is collected, deduplicated to 3 distinct dishes, and loaded with one IN query, 2 queries in all.](../../../images/sb9-dataloader.svg)

## Step 2: errors at HTTP 200 — codes kept, unknowns masked, under test
<!-- bite: 4f1db8d7-b856-473e-b074-304482a8c22f -->

GraphQL reports errors differently from REST. The HTTP status is usually **200**, and the body has `data` (what worked) and `errors` (what didn't), side by side:

```json
{
  "data": { "order": null, "me": { "name": "Adaeze" } },
  "errors": [
    {
      "message": "Order 99 was not found.",
      "path": ["order"],
      "extensions": { "code": "order-not-found", "kind": "NOT_FOUND", "status": 404 }
    }
  ]
}
```

This is a feature: if `me` works and `order` fails, the screen still gets `me`. But it means clients must look at `errors`, not just the status.

Part 1's `ApiGraphQlErrors` already does the translation — our `ApiException`s surface with their message, REST `code`, `kind` name and numeric `status` as extensions, and everything else is masked behind the engine's generic internal error while the full exception is logged server-side with its class name. This lesson adds the tests that pin that promise (Step 5) and one clarification worth stating in the open: **the `status` extension is information, not transport** — the HTTP status stays 200 for execution errors, always. A client that branches on the HTTP status alone will render `null` fields as data (Pitfall 6 from Part 1, now with the test to prove the shape). Validation failures (unknown field, wrong argument type) never reach resolvers at all; the engine refuses the document first, which is the bridge to Step 3's limits — refusal-before-resolvers is already how GraphQL validates, and depth/cost refusals ride the same rails.

## Step 3: protecting it from expensive queries — depth and cost, counted
<!-- bite: 8d216462-797f-44a1-b80e-edc4e8d6ac85 -->

In REST, each URL does a known amount of work. In GraphQL, the *client* writes the query, so the client chooses the work. A friendly client asks for one screen. A hostile one nests `menu → orders → dish → …` ten levels deep, or repeats one field 500 times under different names (aliases). Each is one small POST — counted once by the rate-limit filter — and each can make the server do enormous work. Defences, from simplest:

1. **Caps on every list** (Part 1's `first` ≤ 50), so nothing returns a million items.
2. **A maximum depth**, say 6 levels.
3. **A cost budget**: every field occurrence charged, list fields multiplying by their capped `first`, documents over budget refused. Aliases pay per occurrence, so an alias flood is a cost flood and one budget covers it.
4. **Persisted operations**: the phone app's queries registered when the app is built, the server running only those. Strongest defence, for an API used only by your own apps — named here as the future shape, not built, because Mama Put's GraphQL also serves ad-hoc clients today.

Items 2 and 3 have no ready-made Spring equivalent of GraphQL Armor (the Express lesson's library) — pinned divergence: **graphql-java, which the starter already brings, ships `MaxQueryDepthInstrumentation` and `MaxQueryComplexityInstrumentation`**; we supply the cost *calculator* that knows our list fields, instead of adopting a second query-governance dependency with its own release rhythm to track. The cost model, defined once and used identically in Worked example 2 and in code:

- A scalar field costs **1**.
- An ordinary object field costs **1 + the sum of its children's costs**.
- A connection field (`menu`, `orders`) costs **its children's sum × its capped `first`** (default 20 when omitted, cap 50 — the same cap the resolvers apply).
- Every occurrence counts separately: two aliases of one field pay twice.

Registered as engine instrumentations via the starter's source customizer (instrumentations run before any data fetcher — refusal happens before resolvers, which is the property that matters):

```java
package com.mamaput.mamaput.graphql;

import graphql.analysis.MaxQueryComplexityInstrumentation;
import graphql.analysis.MaxQueryDepthInstrumentation;
import java.util.List;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.graphql.core.GraphQlSourceCustomizer;

@Configuration
public class GraphQlLimitsConfig {

    static final int MAX_DEPTH = 6;
    static final int MAX_COST = 1000;

    @Bean
    GraphQlSourceCustomizer graphQlLimits() {
        return builder -> builder.instrumentations(List.of(
                new MaxQueryDepthInstrumentation(MAX_DEPTH),
                new MaxQueryComplexityInstrumentation(MAX_COST, (environment, childComplexity) -> {
                    String field = environment.getField().getName();
                    if (field.equals("menu") || field.equals("orders")) {
                        Object first = environment.getArguments().get("first");
                        int wanted = first instanceof Number number ? number.intValue() : 20;
                        int capped = Math.max(1, Math.min(wanted, 50));
                        return childComplexity * capped;
                    }
                    return 1 + childComplexity;
                })));
    }
}
```

Read the calculator against the model: for `menu`/`orders` it returns the child sum times the capped `first`; for everything else, one plus the child sum; scalars arrive with child sum 0 and cost 1. The hand counts below use exactly this arithmetic, which is why they can be checked with a pencil.

Two honest residuals. (a) The HTTP rate limit still counts `/graphql` as *one* request — the cost budget is the real bound (1,000 units per document), and a public deployment would additionally rate-limit by charged cost; Mama Put's phone app is a first-party client, so depth+cost+the general bucket is the proportionate set, stated rather than oversold. (b) Because requests carry Bearer tokens (not cookies), a malicious website cannot ride Ada's browser into a logged-in GraphQL call — the token is never attached automatically; that CSRF reasoning from the sibling subjects carries over unchanged, and would need revisiting the day cookies arrive.

## Worked example 2: three documents, priced
<!-- bite: 241ff983-119d-4da1-88e7-68e8e890acd2 -->

Depth counts the longest field chain. Cost follows Step 3's model. Budget: depth ≤ 6, cost ≤ 1,000.

**The phone screen** (`OrderScreen` from Part 1, `orders(first: 3)`):

| Field | Working | Cost |
|---|---|---|
| `order` | 1 + id 1 + status 1 + total (1+1+1) + dish (1+1+1) | **9** |
| `me` | 1 + name 1 + `orders` ((edges (1 + node (1 + id + status + dish (1+name)))) = 6, plus pageInfo (1+1) = 2; sum 8 × 3 = 24) | **26** |
| **Total** | 9 + 26 | **35** — inside budget |

**A plain menu page** (`menu(first: 50)` with name, price/amount+currency, portionsLeft per dish): node = 1 + 1 + 3 + 1 = 6; edges = 1 + 6 = 7; menu = 7 × 50 = **350** — inside budget, deliberately near a third of it: one honest list page should cost real money but not the treasury.

**The hostile nesting**: `menu(first: 50) { edges { node { orders(first: 50) { edges { node { dish { name } } } } } } }`

| Level | Working | Running cost of the field |
|---|---|---|
| `dish` | 1 + name 1 | 2 |
| inner `node`, `edges` | 1 + 2; 1 + 3 | 3; 4 |
| `orders` | 4 × 50 | 200 |
| outer `node`, `edges` | 1 + 200; 1 + 201 | 201; 202 |
| `menu` | 202 × 50 | **10,100** |
| Depth | menu→edges→node→orders→edges→node→dish→name | **8** |

10,100 > 1,000 **and** depth 8 > 6: refused twice over, before any resolver runs — the server spends a document parse, not 2,500 orders' worth of work. An alias flood (`d1: dish {…} d2: dish {…}` × 500) needs no separate rule either: each alias occurrence is charged its field cost (dish subtree = 3), so 500 aliases price at 1,500 and trip the same budget.

## Seeing the limits
<!-- bite: 2fd4f934-7969-4e33-8506-28e71ac0dd25 -->

The three documents, priced against the budget.

![Refusing expensive queries before any resolver runs: the phone screen costs 35 and a plain 50-dish menu 350 against a budget of 1000, while the nested hostile query costs 10100 at depth 8 against limits of 1000 and 6, and is refused before execution.](../../../images/sb9-cost-limit.svg)

## Step 4: GraphQL and the rest of the API
<!-- bite: a87c3cd3-e46c-4ade-ab8e-713c0e0d6bf5 -->

**Versioning.** Still no `/v1` and `/v2`: clients name every field they use, so you can *add* freely (old clients don't ask for new fields), and for changes you mark the old field deprecated:

```graphql
type Dish {
  priceNaira: Int @deprecated(reason: "Use price, which is in kobo.")
  price: Money!
}
```

(with the one-line `@SchemaMapping` resolver returning `dish.priceNaira()` added in the same change — shown as the pattern, to be written when the first deprecation actually happens, not preemptively here). Tools show the warning; then you measure who still asks for it and remove it when nobody does. It is Versioning 1's "add, don't change", built into the language.

**Docs.** The schema *is* the documentation, and clients can download it by introspection (still env-gated from Part 1). Some teams turn introspection off in production so strangers can't map the API; a small speed bump, not real security, since the rules are enforced in the services anyway.

**Caching.** REST GETs cache well with HTTP (Caching 2's ETag, `Cache-Control`), because each URL is one resource. GraphQL queries are POSTs to one URL, so HTTP caching mostly doesn't apply. The Redis cache in the menu service still works for both doors, because it sits *below* the API layer — another win for putting it there, and the reason `findByIds` batch reads and cached menu reads compose without either knowing about the other.

**Files, webhooks, streams.** Uploads, Paystack's webhooks, the SSE streams and the chat stay exactly where they are. GraphQL is good at one thing: letting clients read and write a graph of data flexibly.

## Step 5: when GraphQL beats REST
<!-- bite: 5c16ed48-8f0a-44d9-84b9-1696b2fe48ad -->

| GraphQL wins when... | REST wins when... |
|---|---|
| Many different clients (phone, web, partner) need different slices of the same data | The API is simple and the same for everyone |
| Screens need nested data from many resources at once | Responses map neatly to resources |
| Network round trips are expensive (mobile, far away) | You want HTTP caching and CDNs to do the work |
| The frontend team wants to move without waiting for new endpoints | Public, third-party users who need predictable URLs and per-URL limits |
| You can afford the protection work (this lesson) | You want the least to secure and monitor |

For Mama Put, both: REST stays the main public API, and GraphQL serves the phone app's screens. Because both are thin layers over the same services, keeping two costs very little — this whole arc was three resolver controllers, a schema file and two configuration classes.

## Step 6: testing
<!-- bite: ba395928-0b0b-4b51-b603-a5c524cbe480 -->

1. **The batch, counted**: a counting `MenuRepository` fake (records calls and the id lists it received) under the real `OrderGraphQl`: call the batch method with 20 parent ids `[1×10, 4×6, 7×4]` and assert one `findByIds` call carrying `[1, 4, 7]`, and a result map answering all 20 keys correctly. This is the N+1 test — it fails loudly if anyone reintroduces a per-order resolver.
2. **Error codes over HTTP**: the Part 1 cases (`too-many-plates`, `portionsLeft` null/staff, `order-not-found`) plus one masked unknown: a resolver forced to throw `RuntimeException` answers a generic error with no leaked message and a warning-level log line.
3. **Limits over HTTP**: the Worked example 2 hostile document (depth 8) and a 7-deep benign one (`menu{edges{node{orders{edges{node{id}}}}}}`) both refused with GraphQL errors and *zero* repository calls recorded; a 500-alias document refused on cost.

## The Java in this lesson
<!-- bite: f9d1ffcc-11d4-455f-839a-d09f2f566e4c -->

1. **`@BatchMapping(typeName = "Order", field = "dish")` + `@BatchKeys`**: The engine collects keys from every parent in the current level, calls the method once, and distributes the map's values back per parent. The method replaces the `@SchemaMapping` for that field entirely — both annotations on one field would be two resolvers for one field, which the framework refuses.
2. **Results mapped back through a `HashMap` keyed by id**: Database order is not key order; the map re-establishes the correspondence the engine needs. (Returning rows in query order — the classic DataLoader bug — is impossible here precisely because the map is built by lookup, the same discipline the npm DataLoader imposed by position.)
3. **`MaxQueryDepthInstrumentation` / `MaxQueryComplexityInstrumentation`**: graphql-java instrumentations registered through the starter's `GraphQlSourceCustomizer` — the engine runs them before data fetchers, which is what "refused before any resolver runs" means mechanically.
4. **The calculator lambda**: `childComplexity` is the pre-summed cost of the field's selection set; multiplying it for `menu`/`orders` is exactly where list expansion enters the price. The `first` argument may be absent (schema default) or a variable already resolved into the arguments map — both handled by the `instanceof Number` fallback to 20.
5. **`IN (:ids)` collection binding**: `NamedParameterJdbcTemplate` expands a `Collection` parameter into the placeholder list — the named-spelling equivalent of the siblings' `= ANY($1::bigint[])`, with the empty-list guard kept outside the SQL because expanding nothing is invalid SQL, not an empty result.

## Your project so far
<!-- bite: 7e43ea6b-f68f-49d8-99be-c481c5a31fc8 -->

```text
mama-put/
└── src/main/java/com/mamaput/mamaput/
    ├── graphql/
    │   ├── OrderGraphQl.java       ← dish becomes @BatchMapping (per-order resolver deleted)
    │   └── GraphQlLimitsConfig.java← NEW: depth 6 + cost 1000 instrumentations, list-aware calculator
    └── menu/
        ├── MenuRepository.java     ← + findByIds(ids) — one IN query for a whole batch
        ├── PgMenuRepository.java   ← findByIds: WHERE id IN (:ids), empty-guarded
        └── InMemoryMenuRepository.java ← + findByIds loop twin
```

Only the new and changed files are shown. No route moves: the operations pin stays **58** (15 public + 10 login + 33 permission) and the audit inventory stays **59** mappings — the batch mapping is a resolver-behind-the-same-endpoint change, and a cost calculator is configuration. No migration either: `findByIds` reads the existing dishes primary key.

## Common pitfalls
<!-- bite: afa7baf2-b5fe-4315-8573-ac2b22b5561f -->

1. **No batch mapping.** Every list of N items costs N+1 queries the moment a nested field is added. Count queries in the test, like Step 6 does.
2. **Returning batch results in database order.** Match back by key (here, a map), or Ada's order shows Bayo's dish.
3. **No limits.** Unlimited `first` was capped in Part 1; unlimited *nesting* multiplies caps together — 50 × 50 in one document. Depth and cost are the bounds that compose.
4. **Showing raw errors.** A SQL error's text reaching the phone. Translate your own exceptions; mask everything else and log it.
5. **Checking only the HTTP status on the client.** GraphQL errors usually come with 200 beside partial `data`. The extensions carry REST's codes; read them.
6. **Limits that only count requests.** `/graphql` is one POST for a screen or for a hostile nesting alike. Price the document (cost), not just the arrival (rate).

## Check your understanding
<!-- bite: e1a07ed3-d955-45c7-a097-6ee9ddb981f3 -->

Try each one before you open the answer.

1. <!-- q: open id="535e502b" -->
   A query asks for 30 orders and each order's dish, before this lesson's fix. How many SQL queries run? After it?

   <details><summary>Answer</summary>

   Before: 1 + 30 = **31**. After: 1 + 1 = **2** — one for the orders, one `findByIds` for all their dishes, duplicates deduplicated.

   </details>

2. <!-- q: open id="84e1d19b" -->
   Why is there no per-request loader object to leak between requests in the Spring shape, when the Express shape had to be careful?

   <details><summary>Answer</summary>

   Express's DataLoader instance carries a cache, so it had to be built fresh per request in the context. `@BatchMapping` holds no such instance: the engine builds each execution's batch from the document and discards it, so request isolation is the framework's, not a scoping rule ours to forget.

   </details>

3. <!-- q: mcq id="3b9dea41" -->
   A query nested 7 fields deep arrives. Maximum depth is 6. What happens?

   - [x] It's refused before any resolver runs
   - [ ] It runs the first 6 levels and drops the seventh
   - [ ] It runs, but more slowly
   - [ ] It's rate-limited after it finishes

   <details><summary>Answer</summary>

   `MaxQueryDepthInstrumentation` refuses the document during execution setup, before data fetchers run. No partial answer, no resolver work spent.

   </details>

4. <!-- q: mcq id="552b376b" -->
   A GraphQL request fails one field with `dish-unavailable`. What HTTP status does the client usually see?

   - [x] 200, with an errors list beside data
   - [ ] 422
   - [ ] 400
   - [ ] 500

   <details><summary>Answer</summary>

   200, with `data` (possibly partial, that field null) beside `errors` carrying `extensions.code = "dish-unavailable"`. Clients must branch on `errors`, not the status line.

   </details>

5. <!-- q: open id="db003a94" -->
   The batch method returns the map built from `findByIds` rows. Why build a map instead of returning the rows in the order the keys were passed in?

   <details><summary>Answer</summary>

   Postgres returns `IN (...)` rows in an order of its own choosing — often primary-key or heap order, not the order ids were listed. The engine matches results to parents by key, so the map (built by lookup) is the only correct correspondence; positional return would misassign dishes whenever the orders' dish sequence is not sorted.

   </details>

6. <!-- q: open id="6f7a291e" -->
   Mama Put's GraphQL has depth and cost limits but its rate limiter counts `/graphql` as one request per POST. Name the residual risk that combination leaves, and the proportionate next step if the API went public.

   <details><summary>Answer</summary>

   A client can send many *maximally priced* documents (each just under the 1,000 cost budget) at the general bucket's rate, multiplying work per request. Public-facing, the next step is rate-limiting by charged cost (or persisted operations for first-party apps only) — named in Step 3 as deliberately deferred for a first-party phone app.

   </details>

## Check your understanding: worked problems
<!-- bite: 3eb13773-4b0d-4690-b515-2707f48548f2 -->

Work each one before you open the answer. Fresh numbers; the method is the lesson's.

1. <!-- q: exact id="5f9120a9" answer="51" -->
   A query fetches 50 orders with their dishes, still on the naive per-order resolver. How many SQL queries run?

   <details><summary>Answer</summary>

   1 for the orders + 50 for the dishes = **51**. (With this lesson's batch mapping: 2.)

   </details>

2. <!-- q: exact id="228140e7" answer="2" -->
   The same 50-order query after the fix: how many SQL queries run, however many distinct dishes?

   <details><summary>Answer</summary>

   **2**: one for the orders, one `findByIds` whose `IN` list holds the distinct dish ids (duplicates removed before the query).

   </details>

3. <!-- q: exact id="bd1fad4f" answer="30" -->
   Price this document with the lesson's model: `menu(first: 10) { edges { node { name } } }`. (Node = 1 + name; edges = 1 + node; menu = edges × capped first.)

   <details><summary>Answer</summary>

   node = 1 + 1 = 2; edges = 1 + 2 = 3; menu = 3 × 10 = **30**. Inside the 1,000 budget by a wide margin, as a ten-dish page should be.

   </details>

4. <!-- q: mcq id="710d1a3e" -->
   Price check by hand: `menu(first: 50)` where each dish asks only `name` (depth 4, allowed). What is its cost against the 1,000 budget?

   - [x] 150 — allowed
   - [ ] 100 — allowed
   - [ ] 2,500 — refused
   - [ ] 50 — allowed, but only just

   <details><summary>Answer</summary>

   node = 1 + name 1 = 2; edges = 1 + 2 = 3; menu = 3 × 50 = **150**. Allowed — and note how far a minimal 50-dish page sits from the ceiling: the budget is sized for honest pages with room, not for minimal ones.

   </details>

## Practice
<!-- bite: b936d774-49cb-4627-9f6c-16abc47d8207 -->

1. Replace `Order.dish` with the batch mapping and add `findByIds` (both twins).
2. Add `GraphQlLimitsConfig` with depth 6 and cost 1,000.
3. Write the counting-repository batch test and the HTTP limits/error tests from Step 6.

**Done when** the `OrderScreen` query runs exactly 2 SQL queries for its dishes however many orders it lists, the depth-8 hostile document and a 500-alias document are refused with zero repository calls, `too-many-plates` arrives in `errors[0].extensions.code` at HTTP 200, and an unknown field is refused before resolvers run.

## Tradeoffs and limits
<!-- bite: ed5ea032-1b9d-4e64-b03e-c95d2a4d79a5 -->

- **The calculator is a model, priced in field occurrences.** True work also depends on cache hits, index presence and resolver warmth; the budget's job is bounding *shape*, not predicting milliseconds. 1,000 was set so the most expensive honest page (50 dishes, several fields each ≈ 350) sits at a third of budget with headroom for growth — revisit when honest pages start tripping it.
- **Depth 6 is a product choice wearing a technical costume.** Deep-but-honest documents (partner integrations) feel it first; the number belongs in the same review as the 50-list cap, not in tribal knowledge.
- **Batch mapping moves the N+1, it doesn't repeal it.** A *new* nested list field (say `Dish.orders`) reintroduces counting at the next level (menu 50 × orders 50 is Worked example 2's hostile shape as an honest query). The defence is the counting test habit: every new list field gets its query count asserted.
- **Persisted operations remain the unbuilt stronger door.** For a first-party app they convert this whole lesson into one registration step. Deferred deliberately while ad-hoc GraphQL clients (GraphiQL, partners) are users; named so the trade is a decision on record.

## Before moving on
<!-- bite: 6410de73-d41c-4f86-8b51-965917862e80 -->

Mama Put API now speaks two languages to the outside world: REST for everyone, GraphQL for the phone app, both on the same services, so the rules can't drift apart.

Both are made for clients far away: phones, browsers, partners. But soon a different kind of client arrives: **our own services**. In a later part we split out a notifications service, and it will need to ask the main API things like "what's dish 1 called?" thousands of times a day. For that, JSON over HTTP is slow and loose. Services talking to services want a strict contract, small binary messages, and built-in deadlines. That's gRPC.

**Next:** [[backend/frameworks/spring-boot/06-other-ways-to-talk/056-grpc-1|gRPC 1]]. A `.proto` contract, a gRPC server beside the web app, and why services talk differently from phones.

## Related
<!-- bite: 5e38c64e-07dd-4aef-ab9f-5aecd5a00f6b -->

- [[backend/frameworks/spring-boot/06-other-ways-to-talk/054-graphql-1|Previous: GraphQL 1]]
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/018-listing-1|Listing 1]] — the REST answer to "only the fields I need", and the offset paging `menu` translates from
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/022-versioning-1|Versioning 1]] — "add, don't change", which GraphQL's deprecation builds in
- [[backend/03-api-engineering/index|API Design]] — REST, GraphQL and gRPC side by side

## About this lesson
<!-- bite: febab87a-c2a4-4699-8348-b8c0f1a34a32 -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/06-other-ways-to-talk/053-graphql-2|GraphQL 2: N+1, Errors and Limits]]. Written from that lesson in Spring idiom (`@BatchMapping` + `@BatchKeys` as the DataLoader shape — the engine collects and scopes the batch, retiring the per-request loader lifetime problem rather than solving it; `IN (:ids)` collection binding for the one batch query, where the sibling spelled `= ANY($1::bigint[])`; graphql-java's own depth/complexity instrumentations with a list-aware calculator replacing the Armor library, the cost model defined in-lesson and mirrored exactly in the printed calculator), against the post-GraphQL-1 state (pin stays 58 = 15 public + 10 login + 33 permission and inventory 59 — no route moves; no migration — `findByIds` reads the existing dishes key), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring/graphql-java stubs with the local Java 21, and the counts were modelled in the batch diagram script (`scripts/diagrams/spring_batch9.py`, asserted before drawing): naive 21 → batch 2 over 3 distinct dishes, depth 8 and cost 10,100 for the hostile document against the phone screen's 35 and a plain 50-dish menu's 350 — but no Maven resolution, no GraphQL execution and no HTTP answer was observed, there being no Spring jars locally and no network installs; the `@BatchMapping` key-selection contract (parents vs `@BatchKeys`, any `keySelection` attribute spelling), `GraphQlSourceCustomizer`'s builder instrumentation registration, `FieldComplexityEnvironment` accessors, and instrumentation refusal-before-resolvers behaviour head this batch's live-check list (LIVE 166). Lessons pin `postgres:17`.
- **Level:** Advanced. Lesson 55, part 2 of 2 on GraphQL, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers the N+1 problem and batch mapping, connections, masking errors while keeping REST's codes, depth and cost limits with graphql-java instrumentations, versioning by deprecation, and when GraphQL beats REST.
