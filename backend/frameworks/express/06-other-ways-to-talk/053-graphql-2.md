---
id: 2674bb94-8d7c-468a-81b2-d4b90d0cd1b3
---

# GraphQL 2: N+1, Errors and Limits

**The N+1 problem is when fetching a list of N things runs 1 query for the list and then N more queries, one per item, for something each item needs.**

## Before you start
<!-- bite: 513ec814-c90b-40a4-9fc4-712875aad47d -->

You should have the schema, Yoga and resolvers from [[backend/frameworks/express/06-other-ways-to-talk/052-graphql-1|GraphQL 1]].

After this lesson you will be able to:

1. Fix the N+1 problem with DataLoader.
2. Paginate with connections, and turn `AppError`s into GraphQL errors with the same codes as REST.
3. Protect a GraphQL API from expensive queries, and say when GraphQL beats REST and when it doesn't.

## What the N+1 problem is
<!-- bite: 02378b3b-3f23-4308-98ef-e3774e516faf -->

The schema works and the resolvers call our services. So why does a 20-order query run 21 SQL queries, what happens to our errors, and how do we stop a client asking for the whole database? GraphQL makes it easy to fall into, because each field's resolver runs on its own.

This is part 2 of 2. We fix N+1, handle errors, add limits, fit GraphQL in with the rest of the API, and test it.

## Where we stopped
<!-- bite: c7446afb-b067-45fa-98ae-d17a7814ea39 -->

Part 1 serves the schema over the same services. Each `Order.dish` resolver loads its own dish, errors come out however Yoga likes, and nothing limits how deep or wide a query can go.

## Terms used in this lesson
<!-- bite: e5f39ad4-cf64-4d6e-9061-f9f4c47b0e5a -->

1. **N+1 problem**: This is when fetching a list of N things runs 1 query for the list and then N more queries, one per item, for something each item needs.
2. **DataLoader**: This is a small library that collects all the "load dish 1", "load dish 4", "load dish 1" calls made during one moment and turns them into one batched query.
3. **Connection**: This is GraphQL's usual shape for a paginated list: `edges`, each with a `node` and a `cursor`, plus `pageInfo`.

## Step 1: the N+1 problem, and DataLoader
<!-- bite: 925c10c3-577f-476b-ab85-c403d48e4366 -->

Look at this harmless-looking query:

```graphql
{ me { orders(first: 20) { edges { node { id dish { name } } } } } }
```

Without care: 1 query for the 20 orders, then `Order.dish` runs 20 times, and that's 20 queries for dishes, many of them the same dish (half of Mama's orders are jollof). 21 queries for one small screen. With 50 orders, 51. That's the **N+1 problem**, and every GraphQL API meets it on its first day.

DataLoader fixes it. During one tick of the event loop, it collects every `load(id)` call, then calls *your* batch function once with all the ids.

`src/graphql/loaders.ts`:

```ts
import DataLoader from "dataloader";
import type { Dish } from "../menu/menu.types.ts";
import type { MenuRepository } from "../menu/menu.types.ts";

export function createLoaders(repositories: { menu: MenuRepository }) {
  return {
    dish: new DataLoader<string, Dish | null>(async (ids) => {
      const dishes = await repositories.menu.findByIds([...ids]);
      const byId = new Map(dishes.map((dish) => [dish.id, dish]));
      return ids.map((id) => byId.get(id) ?? null);
    }),
  };
}

export type Loaders = ReturnType<typeof createLoaders>;
```

and `findByIds` is one query:

```sql
SELECT * FROM dishes WHERE id = ANY($1::bigint[])
```

Now those 20 orders cost **two** queries: one for the orders, one for all their dishes. And duplicate ids are loaded once: DataLoader also remembers what it already loaded *in this request*.

Two rules DataLoader is strict about:

1. **Return results in the same order as the ids**, with the same length. Postgres returns rows in any order, which is why we build `byId` and map over `ids`. Return them in the wrong order and Ada's order shows Bayo's dish.
2. **One set of loaders per request.** That memory of "already loaded" is a cache. Share loaders across requests and you'd serve one person's view to another, and keep stale dishes forever. Inside `context`, they're born and die with each request.

## Seeing N+1 fixed
<!-- bite: 39fefd2f-48f8-42f3-aeef-5ab72d72d304 -->

The query from this step, counted both ways.

![The N+1 problem: 20 orders each asking for their dish run 1 query for the orders and 20 for the dishes, 21 in all; with DataLoader every load(id) in one tick is collected into one findByIds with WHERE id = ANY, so it is 2 queries](../../../images/ex-dataloader.svg)

## Step 2: errors
<!-- bite: fd90ea31-8974-4bef-80f3-8355c418970b -->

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

Our services throw `AppError`s. By default Yoga **masks** every error it doesn't recognise as safe, replacing the message with "Unexpected error.", which is right: a crashed SQL query shouldn't send its text to the phone. We tell it which errors are safe to show.

`src/graphql/errors.ts`:

```ts
import { GraphQLError } from "graphql";
import { AppError } from "../shared/errors.ts";

export function maskError(error: unknown, message: string) {
  const original = error instanceof GraphQLError ? error.originalError : error;
  if (original instanceof AppError) {
    return new GraphQLError(original.message, {
      extensions: { code: original.code, kind: original.kind, details: original.details },
    });
  }
  if (error instanceof GraphQLError && !error.originalError) return error;   // validation errors from GraphQL itself
  return new GraphQLError(message);                                        // anything else: hidden
}
```

The same promise as Errors and Structured Responses 1: business errors in plain words with a stable `code`; unexpected errors hidden from the client and logged in full on our side. The `code` values are the same ones REST uses, so the phone team handles `not-enough-portions` the same way in both.

## Step 3: protecting it from expensive queries
<!-- bite: 966fe413-6c20-415d-b4c4-0a3aec9c25a3 -->

In REST, each URL does a known amount of work. In GraphQL, the *client* writes the query, so the client chooses the work. A friendly client asks for one screen. A hostile one writes:

```graphql
{ menu(first: 50) { edges { node { name
    # imagine Dish had "orders", and Order had "dish"...
} } } }
```

nested ten levels deep, or the same field 500 times under different names (aliases). Each is one small HTTP request, and each can make the server do enormous work.

Defences, from simplest:

1. **Caps on every list** (step 3), so nothing returns a million items.
2. **A maximum depth**, say 6 levels.
3. **A maximum number of aliases** and of fields per query.
4. **A cost limit**: give each field a cost (a list costs more than a number) and refuse queries over a budget.
5. **Rate limiting by cost**, not just by request, for a public API.
6. **Persisted operations**: the phone app's queries are registered when the app is built, and the server only runs those. Nobody can send a new query at all. It's the strongest protection, for an API used only by your own apps.

Items 2 to 4 come ready-made in GraphQL Armor:

```bash
npm install @escape.tech/graphql-armor
```

```ts
import { EnvelopArmorPlugin } from "@escape.tech/graphql-armor";

createYoga({
  // ...
  plugins: [
    EnvelopArmorPlugin({
      maxDepth: { n: 6 },
      maxAliases: { n: 10 },
      costLimit: { maxCost: 3000 },
    }),
  ],
});
```

(Check the library's README for the current option names; they've changed between versions.)

Also: our `generalLimit` rate limit runs before `/graphql`, and the body is small by nature. And since we use Bearer tokens, not cookies, a malicious website can't make Ada's browser send a logged-in GraphQL request: the token isn't attached automatically. If you ever switch to cookies, turn on Yoga's CSRF protection.

## Step 4: GraphQL and the rest of the API
<!-- bite: 795ce2a3-7f6e-4e9d-bb2b-76b09f45b35b -->

**Versioning.** GraphQL APIs usually don't have v1 and v2. Because clients name every field they use, you can **add** freely (old clients don't ask for new fields), and for changes you mark the old field deprecated:

```graphql
type Dish {
  priceNaira: Int @deprecated(reason: "Use price, which is in kobo.")
  price: Money!
}
```

Tools and GraphiQL show the warning. Then you measure which clients still ask for `priceNaira` (Observability 1's logs can record the fields used), and remove it when nobody does. It's Versioning 1's "add, don't change", built into the language.

**Docs.** The schema *is* the documentation, and clients can download it (that's **introspection**). Some teams turn introspection off in production so strangers can't map the API; it's a small speed bump, not real security, since the rules are enforced in the services anyway.

**Caching.** REST GETs cache well with HTTP (Caching with Redis 2's `ETag`, `Cache-Control`), because each URL is one resource. GraphQL queries are usually POSTs to one URL, so HTTP caching mostly doesn't apply. The Redis cache in the menu service still works for both, because it sits *below* the API layer. Another win for putting it there.

**Files, webhooks, streams.** Uploads, Paystack's webhooks, and the kitchen's SSE stay REST. GraphQL is good at one thing: letting clients read and write a graph of data flexibly.

## Step 5: when GraphQL beats REST
<!-- bite: 8e3f8103-440e-4e5b-a08b-9c7175705bf3 -->

| GraphQL wins when... | REST wins when... |
|---|---|
| Many different clients (phone, web, partner) need different slices of the same data | The API is simple and the same for everyone |
| Screens need nested data from many resources at once | Responses map neatly to resources |
| Network round trips are expensive (mobile, far away) | You want HTTP caching and CDNs to do the work |
| The frontend team wants to move without waiting for new endpoints | Public, third-party users who need simple, predictable URLs and limits |
| You can afford the protection work (cost limits, persisted queries) | You want the least to secure and monitor |

For Mama Put, both: REST stays the main public API, and GraphQL serves the phone app's screens. Because both are thin layers over the same services, keeping two costs very little.

## Step 6: testing
<!-- bite: 511ed8a6-c561-49bf-9a0b-3ee971c73c6d -->

GraphQL is just HTTP, so Testing 1's supertest works:

```ts
it("places an order through GraphQL with the same rules as REST", async () => {
  const { app, login } = await buildTestApp();
  const { token } = await login();
  const query = `mutation ($input: PlaceOrderInput!) { placeOrder(input: $input) { order { id total { amount } } } }`;

  const res = await request(app)
    .post("/graphql")
    .set("Authorization", `Bearer ${token}`)
    .send({ query, variables: { input: { dishId: "1", quantity: 21, idempotencyKey: "gql-test-0001" } } });

  assert.equal(res.status, 200);
  assert.equal(res.body.errors[0].extensions.code, "too-many-plates");
});
```

Also test: `portionsLeft` is `null` for a customer and a number for staff; `order` for someone else's order gives `order-not-found`; a query nested deeper than 6 is refused; and the N+1 fix, with a repository that counts calls, showing 20 orders' dishes load in **one** `findByIds`.

## The TypeScript in this lesson
<!-- bite: 665b7105-c418-4059-aabe-415fdcef39d9 -->

1. **`new DataLoader<string, Dish | null>(...)`**: The first type is the key (an id), the second is what each key loads. `load("1")` then returns `Promise<Dish | null>`.
2. **`[...ids]`**: DataLoader gives a read-only array. Spreading it into `[...]` makes an ordinary array, which our repository expects.
3. **`new Map(dishes.map((dish) => [dish.id, dish]))`**: Builds a map from an array of `[key, value]` pairs, for fast lookups by id.
4. **`byId.get(id) ?? null`**: A missing id gives `undefined` from the map; DataLoader wants `null` (or an error) for "not found".
5. **`error instanceof GraphQLError ? error.originalError : error`**: GraphQL wraps errors thrown by resolvers in a `GraphQLError`; `originalError` is the one we threw. `instanceof` checks the class and narrows the type.
6. **`ReturnType<typeof createLoaders>`**: As always, the type comes from the factory, so adding a loader updates the type by itself.

## Your project so far
<!-- bite: 59f80036-e9c3-475d-97fb-a71d51bd3422 -->

```text
mama-put-api/
├── package.json                  ← NEW: graphql, graphql-yoga, dataloader, @escape.tech/graphql-armor
└── src/
    ├── app.ts                    ← /graphql mounted before express.json, with the rate limit and authenticate
    ├── graphql/
    │   ├── schema.graphql        ← NEW: Query, Mutation, Dish, Order, User, connections, inputs
    │   ├── yoga.ts               ← NEW: createGraphql: schema, context per request, GraphiQL outside production
    │   ├── context.ts            ← NEW: the GraphqlContext type: user, services, loaders
    │   ├── resolvers.ts          ← NEW: thin calls into the same services; field-level portionsLeft
    │   ├── loaders.ts            ← NEW: DataLoader for dishes, fresh per request
    │   ├── errors.ts             ← NEW: maskError: AppError codes shown, everything else hidden
    │   └── graphql.test.ts       ← NEW: same rules as REST, field permissions, depth limit, one batched query
    ├── menu/
    │   └── menu.pg-repository.ts ← NEW: findByIds with = ANY($1::bigint[])
    └── kitchen/ · jobs/ · payments/ · orders/ · auth/ · shared/ · webhooks/ · admin/ · docs/ · db/ · types/
```

## Common mistakes
<!-- bite: 8454e07b-93e4-4797-acbe-0d59c7904579 -->

1. **No DataLoader.** Every list of N items costs N+1 queries.
2. **Loaders shared between requests.** One person's data, or stale data, served to another.
3. **Batch results in the wrong order.** DataLoader matches by position. Map back over the ids.
4. **No limits.** Unlimited `first`, unlimited depth, unlimited aliases: one request can take the server down.
5. **Showing raw errors.** A SQL error's text reaching the phone. Mask everything except your own `AppError`s.
6. **Checking only the HTTP status on the client.** GraphQL errors usually come with 200.

## Check your understanding
<!-- bite: 9c87c71e-37a9-4b6b-a795-6365c28b1cda -->

Try each one before you open the answer.

1. <!-- q: exact id="9e449487" answer="31" -->
   A query asks for 30 orders and each order's dish. Without DataLoader, how many SQL queries run?

   <details><summary>Answer</summary>

   1 for the orders plus 30 for the dishes: 31.

   </details>

2. <!-- q: exact id="fab3a596" answer="2" accept="two" -->
   The same 30-order query, with DataLoader. How many SQL queries run?

   <details><summary>Answer</summary>

   2: one for the orders and one `findByIds` for all their dishes, with duplicates loaded once.

   </details>

3. <!-- q: open id="2e62b1dd" -->
   Why are loaders created inside `context`, not once at start-up?

   <details><summary>Answer</summary>

   Each loader remembers what it loaded. Shared, it would keep stale dishes forever and could hand one user's view of data to another. Made per request, its memory lasts exactly one request.

   </details>

4. <!-- q: mcq id="e16762c4" -->
   Mama Put's GraphQL server sets `maxDepth: 6`. A client sends a query nested 7 levels deep. What happens?

   - [x] It's refused before any resolver runs
   - [ ] It runs the first 6 levels and drops the 7th
   - [ ] It runs, but slowly
   - [ ] It's rate-limited after it finishes

   <details><summary>Answer</summary>

   GraphQL Armor checks the query before any resolver runs and refuses it.

   </details>

5. <!-- q: mcq id="0b25adc1" -->
   A GraphQL request fails one field with `dish-unavailable`. What HTTP status does the client usually see?

   - [x] 200, with an errors list beside data
   - [ ] 422
   - [ ] 400
   - [ ] 500

   <details><summary>Answer</summary>

   GraphQL errors usually come with 200, with `data` and `errors` side by side, so clients must check `errors`, not just the status.

   </details>

## Practice
<!-- bite: fcb00f28-894c-42cd-94eb-1fef48b84397 -->

1. Turn `User.orders` into a proper `OrderConnection`, like `menu`. Pull the "page into a connection" code into one helper used by both.
2. Add a `startPayment(orderId: ID!): Checkout!` mutation (with `reference` and `checkoutUrl`), calling Payments and Webhooks 1's `paymentsService.startCheckout`.
3. Add a log line per GraphQL operation with its name (`OrderScreen`) and how long it took, ready for Observability 1.
4. Write the tests from step 6, including the counting repository for the N+1 test.

**Done when** the phone team's `OrderScreen` query returns everything in one request, a 20-order query runs exactly two SQL queries, `portionsLeft` is `null` for customers, every error `code` matches its REST twin, and a 7-deep query is refused before any resolver runs.

## Before moving on
<!-- bite: d6aad275-d884-4a83-8d54-8f4004633c63 -->

Mama Put API now speaks two languages to the outside world: REST for everyone, GraphQL for the phone app, both on the same services, so the rules can't drift apart.

Both are made for clients far away: phones, browsers, partners. But soon a different kind of client arrives: **our own services**. In Part 6 we split out a notifications service, and it will need to ask the main API things like "what's dish 1 called?" thousands of times a day. For that, JSON over HTTP is slow and loose. Services talking to services want a strict contract, small binary messages, and built-in deadlines. That's gRPC.

**Next:** [[backend/frameworks/express/06-other-ways-to-talk/054-grpc-1|gRPC 1]]. A `.proto` file, a gRPC server next to Express, and why services talk differently from phones.

## Related
<!-- bite: 362c83ce-383e-4d11-9c52-4b2f7afe664e -->

- [[backend/frameworks/express/06-other-ways-to-talk/052-graphql-1|Previous: GraphQL 1]]
- [[backend/frameworks/express/03-designing-the-api-properly/017-listing-1|Pagination, Filtering, Searching, Sorting and Field Selection]] — the REST answer to "only the fields I need"
- [[backend/frameworks/express/03-designing-the-api-properly/021-versioning-1|Versioning]] — "add, don't change", which GraphQL builds in
- [[backend/03-api-engineering/index|API Design]] — REST, GraphQL and gRPC side by side

## About this lesson
<!-- bite: 1444458d-1b6c-4604-b26f-877fd4cbdd92 -->

**Level:** Advanced. Lesson 53, part 2 of 2 on GraphQL, in [[backend/frameworks/express/index|Express]]. Covers the N+1 problem and DataLoader per request, connections, masking errors while keeping REST's codes, depth, alias and cost limits with GraphQL Armor, versioning by deprecation, when GraphQL beats REST, and testing with supertest. Split from the single "GraphQL" lesson on 2026-12-09.
