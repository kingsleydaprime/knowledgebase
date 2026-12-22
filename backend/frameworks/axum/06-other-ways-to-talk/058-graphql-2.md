---
id: c04147c6-78fb-4fcd-be37-965e2534e254
---

# GraphQL 2: N+1, Errors and Limits

**The N+1 problem is fetching a list of N things with one query, then N more queries, one per item, for something each item needs.**

## Before you start
<!-- bite: 841d0f23-9a09-4d7e-8167-83ac3cbb6fc0 -->

You should have finished [[backend/frameworks/axum/06-other-ways-to-talk/057-graphql-1|GraphQL 1]]: the schema is built from Rust types, `POST /graphql` answers, and `Order.dish` already asks through a loader that does not exist yet.

After this lesson you will be able to:

1. Fix the N+1 problem with a per-request dataloader that answers by id, not by position.
2. Read GraphQL errors at status 200: partial data, REST's message and code, and a nullable field where a failure must not take the rest with it.
3. Refuse queries that are too deep or too complex before any resolver runs.
4. Publish the schema as a file a test checks against the code, and change it by adding and deprecating, not by versioning the URL.

## What the N+1 problem is
<!-- bite: 0e79ee24-2188-44e9-9c06-4609c4a767e4 -->

GraphQL 1 built the schema from Rust types and served Ada's order screen in one request. But a harmless-looking list query could run 21 queries, the errors arrive inside a 200, and nothing yet stops a client asking for a hundred of everything. How do we batch the work, keep REST's error words, and refuse queries that ask for too much? Twenty orders and their dishes are 21 queries for one small screen. A **dataloader** is the fix: it gathers every "load this dish" made at nearly the same moment and turns them into one query.

This is part 2 of 2 on GraphQL. Here: the dataloader, errors at 200, depth and complexity limits, the schema as a checked file, and testing through the app and below it.

## Where we stopped
<!-- bite: 27c936db-6c61-489c-9f48-b13a1c68709d -->

[[backend/frameworks/axum/06-other-ways-to-talk/057-graphql-1|GraphQL 1]] left `Order.dish` calling a `DishLoader` through the request, and `prepare` making a fresh loader for every request. The loader itself, the menu service's `many`, and the limits' teeth are still to come, and the tree below is only this part's files.

## Terms used in this part
<!-- bite: 62deaccf-0fbd-43e7-bc60-daef3172159e -->

1. **N+1 problem**: This is when fetching a list of N things runs one query for the list, then N more queries, one per item, for something each item needs.
2. **Dataloader**: This is a helper that collects every "load dish 1", "load dish 4", "load dish 1" made at nearly the same moment, and turns them into one query.
3. **Complexity**: This is a number worked out for each query before it runs, roughly "how much work could this be?". Queries over a limit are refused.

## Step 5: the N+1 problem, and a dataloader
<!-- bite: 575e5dde-a8a7-49a1-8201-83eb3281556a -->

Look at this harmless-looking query:

```graphql
{ me { orders(first: 20) { edges { node { id dish { name } } } } } }
```

Without care: one query for the 20 orders, then `Order.dish` runs 20 times, and that's 20 queries for dishes, many of them the same dish (half of Mama's orders are jollof). 21 queries for one small screen. That's the **N+1 problem**, and every GraphQL API meets it.

A dataloader fixes it. Each `load_one(id)` doesn't query at once: it waits a moment to see what else is asked for, then calls *your* load function **once** with every id collected. `src/graph/loaders.rs`:

```rust
use std::{collections::HashMap, sync::Arc};

use async_graphql::dataloader::Loader;

use crate::menu::{Dish, MenuError, MenuService};

/// Collects every "dish 1", "dish 4", "dish 1" asked for in the same moment, and fetches them in one query.
pub(super) struct DishLoader(pub MenuService);

impl Loader<i64> for DishLoader {
    type Value = Dish;
    type Error = Arc<MenuError>; // every caller in the batch gets the same error, so it must be shareable

    async fn load(&self, ids: &[i64]) -> Result<HashMap<i64, Dish>, Self::Error> {
        let dishes = self.0.many(ids).await.map_err(Arc::new)?;
        // A map, not a list: Postgres returns rows in any order, and each caller must get its own dish.
        Ok(dishes.into_iter().map(|dish| (dish.id, dish)).collect())
    }
}
```

and `MenuService::many`, which is one query: `SELECT ... FROM dishes WHERE id = ANY($1)`. `Order.dish`, from step 2, asks the loader instead of the service.

How does "waits a moment" work? async-graphql resolves the 20 `dish` fields of a list concurrently, as 20 futures. Each calls `load_one`, which puts its id in the loader's batch and waits. The loader starts its fetch on a task of its own (that's what `tokio::spawn` in `DataLoader::new` is for) after a tiny delay, 1 ms by default, long enough for all 20 to have joined. Then every caller gets its own dish out of the one answer.

Three rules the loader holds us to:

1. **Answer with a map.** Postgres returns rows in any order, so a plain list matched up by position is an easy bug: Ada's order shows Bayo's dish. A `HashMap` from id to dish can't get that wrong.
2. **One loader per request.** The loader also remembers what it loaded, so dish 1 asked for twice is fetched once. That memory is a cache, and a cache shared between requests would serve stale dishes, or, for anything personal, one customer's data to another. `prepare` makes a fresh one for every request.
3. **Errors are shared.** Every caller in a batch gets the same error, so the error type must be `Clone`. `MenuError` isn't, so it's wrapped in an `Arc`, which is.

The test counts the database calls: 20 orders, alternating two dishes, `dish { name }` on each, **one** query for dishes. Without the loader, it's twenty.

## Seeing one query for the dishes
<!-- bite: bef5b2b7-883d-4552-ae04-8f423a20f8fa -->

Twenty orders cost 21 queries without a loader and 2 with one: the batch waits about a millisecond, then asks once for every dish id.

![Twenty orders asking for their dish run 21 queries without a loader, and 2 with one, because the dataloader gathers the twenty load calls into a single WHERE id = ANY query answered by a map from id to dish](../../../images/ax-dataloader.svg)

## Step 6: errors
<!-- bite: e0ddabe0-5b12-4471-95b7-686430bd9c53 -->

GraphQL reports errors differently from REST. The HTTP status is **200**, and the body has `data` (what worked) and `errors` (what didn't), side by side. Ask for an order that isn't there, and `me`, in one query:

```bash
curl -s localhost:8080/graphql -H 'Content-Type: application/json' -H "Authorization: Bearer $TOKEN" \
  -d '{"query":"{ order(id: \"999\") { id } me { name orders(first: 2) { edges { node { id status dish { name } } } } } }"}'
```

```json
{
    "data": {
        "me": {
            "name": "Ada",
            "orders": {
                "edges": [
                    { "node": { "id": "6", "status": "PENDING", "dish": { "name": "Beans and plantain" } } },
                    { "node": { "id": "8", "status": "PENDING", "dish": { "name": "Beans and plantain" } } }
                ]
            }
        }
    },
    "errors": [
        {
            "message": "there's no order 999",
            "locations": [{ "line": 1, "column": 3 }],
            "path": ["order"],
            "extensions": { "code": "order-not-found" }
        }
    ]
}
```

`order` failed; `me` still worked, and the screen gets both. That's a feature, but it means clients must always read `errors`, not just the status.

Three details:

1. **The message and code are REST's.** `gql` turns any of our errors into an `ApiError` first, with [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors 1]]'s `From` impls, then into a GraphQL error with its `detail` as the message and its `code` in `extensions`. So `order-not-found` means the same in both doors, and an internal error is logged by `ApiError::internal` and says only "Something went wrong on our side." Nothing about our database ever reaches a client.
2. **`order` is nullable on purpose.** If a non-null field fails, GraphQL can't put `null` there, so it nulls its *parent* instead. For a top-level field, that's the whole `data`, and `me` would be lost with it. Return `Option` for fields that can fail on their own.
3. **async-graphql leaves the failed field out.** The GraphQL specification says a failed nullable field should be `null`; above, `order` simply isn't in `data`. I expected `"order": null`, and the test told me otherwise. Clients in JavaScript won't notice (`undefined` and `null` are both "nothing"), but a strict client should treat a missing field as `null`, and look at `errors` for why.

And one more kind of error, before anything runs: a query the schema doesn't allow. `quantity: 50` fails the input's validator, and the whole mutation is refused with `the value is 50, must be less than or equal to 20`. A query naming a field that doesn't exist is refused the same way, before any resolver is called.

## Step 7: refusing expensive queries
<!-- bite: 64efc5dc-3a78-4540-bd33-d6e68a9d3f79 -->

Remember the greedy customer. GraphQL lets a client nest as deep as the schema allows, and ask for a hundred of everything at each level. Two limits, set when the schema is built:

1. **`limit_depth(10)`**: no query nested more than ten levels.
2. **`limit_complexity(300)`**: every field costs 1, and a list costs `first` times what each of its items asks for. That's what `#[graphql(complexity = "first as usize * child_complexity")]` on `menu` and `orders` says.

So `menu(first: 20) { edges { node { id name } } }` costs about 20 × 2, fine. `menu(first: 100)` with five fields per dish is over 500, and it's refused **before anything runs**:

```json
{"data":null,"errors":[{"message":"Query is too complex."}]}
```

[[backend/frameworks/axum/02-the-core-backend/008-validation-2|Input Validation 2]]'s 16 KB body limit still applies too: no phone screen's query is anywhere near that.

These limits work on the query's *shape*, before it runs. They can't know how many orders a customer really has. For that, every list has a `maximum` on `first`, and [[backend/frameworks/axum/05-what-real-products-need/050-caching-2|Caching 2]]' rate limits can count GraphQL requests like any other.

## Seeing a query refused
<!-- bite: 933e36a4-9c4a-4070-8fa6-ebab78db3780 -->

The limits read the query's shape before anything runs: `menu(first: 20)` with two fields a dish is cheap, and `menu(first: 100)` with five is refused.

![A menu query costs first times the fields asked per dish, so first 20 with two fields costs 40 and runs, first 100 with five fields costs 500 over the limit of 300 and is refused, and depth is also limited to 10](../../../images/ax-complexity.svg)

## Step 8: the schema as a file, and changing it
<!-- bite: 121d2bbc-0324-4d76-94f0-8c7eb2142c31 -->

Code-first has one weakness: there's no schema file for the phone team to read, or to review when it changes. So we make one, and check it. `schema.sdl()` writes the schema as SDL; a test compares it with `schema.graphql` at the root of the project:

```rust
/// The schema is made from the Rust types, so the file clients read is checked against them.
#[sqlx::test]
async fn the_published_schema_is_the_real_one(pool: PgPool) {
    let app = TestApp::new(pool).await;
    let schema = graph::schema(app.menu(), app.orders(), PgAuthStore::new(app.pool.clone()), true);
    let path = concat!(env!("CARGO_MANIFEST_DIR"), "/schema.graphql");
    if std::env::var("UPDATE_SCHEMA").is_ok() {
        std::fs::write(path, schema.sdl()).unwrap();
    }
    let published = std::fs::read_to_string(path).expect("run once with UPDATE_SCHEMA=1 to write schema.graphql");
    assert_eq!(published, schema.sdl(), "the schema changed: check it's only additions, then run with UPDATE_SCHEMA=1");
}
```

```bash
UPDATE_SCHEMA=1 cargo test --test graphql the_published_schema
```

writes the file the first time. Here is part of it:

```graphql
type Query {
	"""
	The menu, a page at a time. Anyone may read it.
	"""
	menu(first: Int! = 20, after: String, search: String): DishConnection!
	"""
	One dish, or `null` if there's no such dish.
	"""
	dish(id: ID!): Dish
	"""
	Whoever is logged in, or `null` for nobody.
	"""
	me: User
	"""
	One of your orders.
	"""
	order(id: ID!): Order
}
```

From then on, any change to the types that changes the schema fails the test, and the diff of `schema.graphql` shows exactly what changed for clients. Commit it, and a reviewer sees "`Order` gained `createdAt`" without reading any Rust. That's the best of both: types are the truth, and the file is the readable copy.

**Why `/graphql` isn't under `/v2`.** GraphQL APIs usually don't version by URL. Clients ask for exactly the fields they use, so **adding** a field or a type breaks nobody: old clients don't ask for it. To change a field, add the new one, mark the old one with `#[graphql(deprecation = "use price")]`, which tools show to clients, and remove it only once your logs show nobody asks for it. The `schema.graphql` diff makes a removal impossible to miss. [[backend/frameworks/axum/03-designing-the-api-properly/025-versioning-1|Versioning 1]]' rule still holds, as a different practice: never change what an existing field means.

## Step 9: testing
<!-- bite: e2296d37-f824-45eb-80da-9b4f4c7ac948 -->

`tests/graphql.rs` has six tests. Most send real HTTP requests through the whole app with `TestApp`, using a small helper:

```rust
/// Sends a GraphQL query through the whole app, as a phone would.
async fn ask(app: &TestApp, token: Option<&str>, query: &str, variables: Value) -> Value {
    let mut call = app.post("/graphql").json(json!({"query": query, "variables": variables}));
    if let Some(token) = token {
        call = call.bearer(token);
    }
    let reply = call.send().await;
    assert_eq!(reply.status, StatusCode::OK, "GraphQL answers 200, with any errors in the body");
    reply.body
}
```

1. `one_request_for_the_whole_order_screen`: the phone team's query, and the whole answer compared at once: exactly the fields asked for, ids as strings.
2. `a_failed_field_is_null_and_the_rest_still_arrives`: step 6's answer, `unauthenticated` for nobody, and a forged token is a 401 before GraphQL runs at all.
3. `a_retried_mutation_is_the_same_order`: `placeOrder` twice with one key is one order; without a login it's `unauthenticated`; 50 plates is refused.
4. `a_query_that_could_be_too_much_work_is_refused`: `first: 100` refused, `first: 20` fine.
5. `twenty_orders_cost_one_query_for_their_dishes`, below HTTP.
6. `the_published_schema_is_the_real_one`, from step 8.

The dataloader test needs to count database calls, so it builds its own `MenuService` around a store that counts, and runs the schema directly:

```rust
#[sqlx::test]
async fn twenty_orders_cost_one_query_for_their_dishes(pool: PgPool) {
    let app = TestApp::new(pool).await;
    let ada = app.user("ada@example.com", "customer").await;
    let (jollof, beans) = (app.dish("Jollof rice", 1500, 40).await, app.dish("Beans", 1200, 40).await);
    for i in 0..20 {
        app.order(&ada, if i % 2 == 0 { jollof } else { beans }).await;
    }

    let queries = Arc::new(AtomicUsize::new(0));
    let menu = MenuService::new(Arc::new(Counting { inner: PgMenuStore::new(app.pool.clone()), queries: queries.clone() }), Cache::in_memory());
    let schema = graph::schema(menu.clone(), app.orders(), PgAuthStore::new(app.pool.clone()), true);
    let request = Request::new("{ me { orders(first: 20) { edges { node { dish { name } } } } } }");
    let who = Identity { user_id: 1, role: Role::Customer };
    let answer = schema.execute(graph::prepare(request, Some(who), menu)).await;

    assert!(answer.errors.is_empty(), "{:?}", answer.errors);
    assert_eq!(answer.data.into_json().unwrap()["me"]["orders"]["edges"].as_array().unwrap().len(), 20);
    assert_eq!(queries.load(Ordering::SeqCst), 1, "one query for every dish, not twenty");
}
```

`Counting` implements [[backend/frameworks/axum/02-the-core-backend/006-state-and-dependency-injection|State and Dependency Injection]]'s `MenuStore` trait by passing every call to the real `PgMenuStore`, adding one to a counter on `find` and `find_many`. That's that design paying off again: any store will do, including one that spies. `TestApp` gains `menu()` and `orders()`, for tests below HTTP.

```bash
cargo test
```

75 tests, all passing.

## The Rust in this lesson
<!-- bite: 0163a902-0288-4a4a-bcd8-6a808277787e -->

1. **`Arc<E>` to share an error**: Wrapping a value in `Arc` makes it cheap to clone, even when the value itself can't be cloned.
2. **`impl Trait for Type` with an `async fn`**: Traits can have async methods in Rust now (`Loader::load`), without `#[async_trait]`, when the trait is written for it.
3. **`concat!(env!("CARGO_MANIFEST_DIR"), "/schema.graphql")`**: The project's folder, known when compiling, joined to a file name: a path that works wherever the tests run from.

(The schema macros, `remote`, newtype wrappers and `OptionalFromRequestParts` are [[backend/frameworks/axum/06-other-ways-to-talk/057-graphql-1|GraphQL 1]]' list.)

## Your project so far
<!-- bite: bb89cd69-9faf-4d9e-ace4-f9c50d5fd859 -->

```text
mama-put/
├── schema.graphql                ← NEW: the published schema, checked against the code by a test
├── src/
│   ├── graph/
│   │   ├── loaders.rs            ← NEW: DishLoader: many dishes, one query
│   │   └── types.rs              ← Order.dish through the loader
│   └── menu/
│       ├── store.rs              ← find_many: WHERE id = ANY($1)
│       └── service.rs            ← many
└── tests/
    ├── common/mod.rs             ← menu() and orders(), for tests below HTTP
    └── graphql.rs                ← NEW: 6 tests
```

## Common mistakes
<!-- bite: 838e08e0-9cb0-4c9c-a424-7876a430d286 -->

1. **No dataloader.** Every list of N things costs N+1 queries. Batch with a loader.
2. **A loader shared between requests.** Its memory is a cache: stale data, or one customer's data to another. One per request.
3. **Matching batch results by position.** Rows come back in any order. Answer with a map.
4. **No depth or complexity limit.** One query can ask for millions of rows. Limit both, and cost lists by `first`.

(Rules in resolvers, non-null failures, raw errors, bad-token-as-nobody and doc-comment notes are [[backend/frameworks/axum/06-other-ways-to-talk/057-graphql-1|GraphQL 1]]' mistakes.)

## Check your understanding
<!-- bite: 73a584d2-d3b8-44c7-acab-27c9b7cb8236 -->

Try each one before you open the answer. (What GraphQL does better than REST, where the rules live, and a bad token are [[backend/frameworks/axum/06-other-ways-to-talk/057-graphql-1|GraphQL 1]]' quiz now.)

1. <!-- q: open id="4f3fa67a" -->
   Walk through what the dataloader does for `me { orders(first: 20) { edges { node { dish { name } } } } }`.

   <details><summary>Answer</summary>

   One query fetches the 20 orders. Then 20 `dish` resolvers each call `load_one` with a dish id, at nearly the same moment. The loader collects the ids, waits a millisecond, and makes one `WHERE id = ANY($1)` query for all of them, then gives each resolver its own dish from the answer.

   </details>

2. <!-- q: open id="75a760f9" -->
   Why must a dataloader's results be a map, and why must each request have its own?

   <details><summary>Answer</summary>

   A map because Postgres returns rows in any order, and matching by position would give orders the wrong dishes. Its own because the loader remembers what it loaded, and that memory shared between requests would be a cache with stale and possibly someone else's data.

   </details>

3. <!-- q: mcq id="e83ef6e2" -->
   Why is `order` nullable, and what does async-graphql do when it fails?

   - [x] A failed non-null field nulls its parent, which for a top-level field would take all of `data` with it; nullable, async-graphql leaves the failed field out and puts the error in `errors`
   - [ ] Nullable, so a failed order shows as `"order": null` and `me` is untouched that way too
   - [ ] Non-null would make the HTTP status a 500, which GraphQL forbids

   <details><summary>Answer</summary>

   Because if a non-null field fails, its parent becomes `null`, and for a top-level field that's all of `data`, so `me` would be lost too. When it fails, async-graphql leaves the field out of `data` (the spec says `null`) and puts the error in `errors`.

   </details>

4. <!-- q: exact id="ba600d28" answer="500" -->
   Every field costs 1, and `menu` costs `first` times the fields asked for per dish. A query asks `menu(first: 100)` with five fields per dish. What is its complexity?

   <details><summary>Answer</summary>

   500: 100 × 5. That is over the limit of 300, so the query is refused before any resolver runs, which is how `limit_complexity` knows from the query's shape alone.

   </details>

5. <!-- q: open id="1d863099" -->
   There's no schema file in code-first GraphQL. How does Mama Put still publish one, and keep it honest?

   <details><summary>Answer</summary>

   `schema.sdl()` writes the schema the code makes; a test compares it with `schema.graphql`, which is committed. Any change to the types that changes the schema fails the test until the file is updated, so the file always matches, and its diff shows clients exactly what changed.

   </details>

## Practice
<!-- bite: bc3c3fd4-c942-4233-bcaa-471b79647cd5 -->

1. Add `createdAt` to `Order` (you'll need it in the domain `Order` and the store's queries first), update `schema.graphql`, and look at the diff.
2. Add `orders` to `Dish`, for staff only: the orders for that dish today. Use `who` and [[backend/frameworks/axum/04-who-can-do-what/033-authorization-1|Authorization 1]]' policy, and give it a `complexity`.
3. Rename `Dish.price` to `Dish.cost` the safe way: add `cost`, deprecate `price`, and check both in a test.
4. Add a `dish` field to the test's `Counting` store count, and show that `{ a: dish(id: "1") { name } b: dish(id: "1") { name } }` asks the store at most twice.
5. Write a test that a query 11 levels deep is refused.

**Done when** twenty orders' dishes cost one query; a failed field leaves the rest of the answer; `menu(first: 100)` with five fields is refused; `schema.graphql` is committed and checked; and `cargo test` runs 75 tests and passes.

## Before moving on
<!-- bite: 8a0bd839-5c05-4ed7-b4f5-3803b6f03aa4 -->

Mama Put now has two doors for its clients: REST, for everything HTTP caches and integrations like, and GraphQL, for app screens that want exactly their fields in one trip. Both lead to the same services, with the same rules and the same error codes.

Both are for clients on the other side of the internet. Next, a different kind of client: another of our own programs, which wants to ask about dishes many times a second, with types agreed in advance and checked by the compiler on both sides. That's gRPC.

**Next:** [[backend/frameworks/axum/06-other-ways-to-talk/059-grpc-1|gRPC 1: A .proto and a Server]]. A contract both sides load, generated code checked by the compiler, and a third door onto the same services.

## Related
<!-- bite: 09f7d063-d561-4a30-9043-b88f160e99a5 -->

- [[backend/frameworks/axum/06-other-ways-to-talk/057-graphql-1|Previous: GraphQL 1]]
- [[backend/frameworks/axum/06-other-ways-to-talk/059-grpc-1|Next: gRPC 1]]
- [[backend/frameworks/net-http/06-other-ways-to-talk/053-graphql-1|The same lesson in net/http]] — schema-first with gqlgen, and the binding traps that brings
- [[backend/frameworks/axum/02-the-core-backend/006-state-and-dependency-injection|State and Dependency Injection]] — why a counting store slots straight in
- [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-1|Listing]] — the cursors GraphQL's connections build on

## About this lesson
<!-- bite: 78e7dec1-8634-487c-89de-31feb6a1fa3b -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, "What the N+1 problem is" bite, pictures, tagged quiz split from part 1, stale "lesson N" mentions now named links, `**Next:**` and Previous hand-offs, About corrected) without running the code again.
- **Level:** Advanced. Lesson 58, part 2 of 2 on GraphQL, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8 and async-graphql 7.2. Covers a per-request dataloader against N+1 answered by map, errors that reuse REST's codes at status 200 and what async-graphql does with a failed field, depth and complexity limits, a published `schema.graphql` checked by a test and evolving without versions, and testing through the app and below it with a counting store.
- **Written:** split from the old lesson *GraphQL* on 2026-12-10 into 2 parts; this is part 2. Brought to the standard on 2026-12-12.
