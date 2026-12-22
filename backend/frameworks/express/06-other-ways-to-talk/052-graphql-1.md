---
id: baf58e28-bf2d-4ee3-8bc7-9ce889173504
---

# GraphQL 1: A Schema on the Same Services

**GraphQL is a way of building an API where the server publishes one typed description of all its data, and each client sends a query saying exactly which pieces it wants, in the shape it wants them.**

## Before you start
<!-- bite: 416b8ce8-ae95-4249-85d3-6d2085ae6795 -->

You should have the whole of Parts 1 to 4, up to [[backend/frameworks/express/05-what-real-products-need/049-real-time-2|Real-time Updates 2]]. GraphQL here sits *beside* REST, on top of the same services, so everything you built is reused.

After this lesson you will be able to:

1. Read and write a GraphQL schema: types, queries, mutations, inputs, enums, nullability.
2. Serve it from Express with GraphQL Yoga.
3. Write resolvers that call the same services, rules and permissions as REST, including field-level permissions.

## What GraphQL is
<!-- bite: 27f7fee4-2d90-4793-83c5-d63039e350bd -->

The phone app's order screen needs six or seven REST calls on a slow network. So what if the client could ask for everything it needs, in exactly the shape it wants, in one request? **One request, one endpoint, and the answer has exactly the fields asked for, no more and no fewer.** REST says "here are the resources, take what each URL gives you". GraphQL says "here's everything I have; ask for what you need".

This is part 1 of 2. Here we write the schema, serve it, and write the resolvers. Part 2 fixes the N+1 problem, handles errors, protects the API from expensive queries, and says when GraphQL beats REST.

## What to install
<!-- bite: c9ea857c-cd00-4a53-a9f5-9250564b846e -->

Nothing outside npm. GraphQL is a language and a set of libraries; there's no separate server program or compiler to set up. In the `api` folder:

```bash
npm install graphql graphql-yoga dataloader
```

1. **`graphql`** is the reference GraphQL engine for JavaScript: it reads schemas, checks queries and runs resolvers.
2. **`graphql-yoga`** is the GraphQL server that plugs into Express.
3. **`dataloader`** batches database lookups (step 4).

Step 6 adds one more, `@escape.tech/graphql-armor`, for query limits. The schema in step 1 is just a text file you create, `src/graphql/schema.graphql`; Yoga reads it when the app starts. For syntax colours in your editor, install a GraphQL extension (VS Code has an official one, "GraphQL: Language Feature Support").

## Where we stopped
<!-- bite: 72db6839-0753-41c3-9eec-167164bea0cb -->

The new phone app's order screen shows: the order, its dish (name, photo, price), and the customer's last three orders underneath. With REST, that's:

1. `GET /v2/orders/42`
2. `GET /v2/menu/1` (for the dish)
3. `GET /v2/me`
4. `GET /v2/orders?mine=true&limit=3`, then a `GET /v2/menu/:id` for each of those dishes.

Six or seven round trips on a 3G connection in a market, each one waiting for the last. And each response carries fields the screen doesn't show. Pagination, Filtering, Searching, Sorting and Field Selection 1's `fields=` helps with the extra fields; it can't help with the round trips.

The phone team asks: can we ask for all of it, in one go?

## Think of it like this
<!-- bite: 1f803762-197e-4eea-b757-4567f4405212 -->

At a REST restaurant, the menu has set plates. Plate 1: rice, stew, chicken. Plate 2: beans, plantain. If you want rice *and* plantain, you order two plates and leave half of each.

At a GraphQL restaurant, you write your own order on a slip: "rice, plantain, one piece of chicken, and the drinks list". The kitchen knows everything it can make, and sends exactly that, on one tray.

**Where the picture stops working.** A greedy customer could write "every dish, and for each dish, every customer who ordered it, and for each customer, every dish *they* ordered..." on one slip. A real kitchen would laugh. Our server has to be taught to refuse slips like that.

## Terms used in GraphQL
<!-- bite: b1aef1d7-7e93-4faa-9f9c-d905e0fa0519 -->

1. **Schema**: This is the typed description of everything the API offers, written in GraphQL's own language (SDL, the schema definition language).
2. **Type**: This is a shape, like `Dish` with fields `id`, `name`, `price`.
3. **Query**: This is a read. Clients send a query document listing the fields they want.
4. **Mutation**: This is a write, like `placeOrder`.
5. **Resolver**: This is the function that works out the value of one field. The server calls resolvers to build the answer.
6. **Context**: This is an object made fresh for every request and passed to every resolver: who's logged in, the services, the loaders.

## Step 1: the schema
<!-- bite: dc26245a-72b2-4de2-94ef-ae29e824446e -->

`src/graphql/schema.graphql`:

```graphql
type Query {
  menu(first: Int = 20, after: String, search: String): DishConnection!
  dish(id: ID!): Dish
  me: User
  order(id: ID!): Order
}

type Mutation {
  placeOrder(input: PlaceOrderInput!): PlaceOrderPayload!
}

type Money {
  amount: Int!        # in kobo
  currency: String!
}

type Dish {
  id: ID!
  name: String!
  price: Money!
  available: Boolean!
  photoUrl: String
  thumbnailUrl: String
  portionsLeft: Int   # staff only; null for everyone else
}

enum OrderStatus {
  PENDING
  READY
  COLLECTED
}

type Order {
  id: ID!
  dish: Dish!
  quantity: Int!
  total: Money!
  status: OrderStatus!
  paidAt: String
  createdAt: String!
}

type User {
  id: ID!
  name: String!
  orders(first: Int = 10, after: String): OrderConnection!
}

type DishConnection { edges: [DishEdge!]!  pageInfo: PageInfo! }
type DishEdge       { cursor: String!      node: Dish! }
type OrderConnection { edges: [OrderEdge!]! pageInfo: PageInfo! }
type OrderEdge       { cursor: String!      node: Order! }
type PageInfo       { hasNextPage: Boolean! endCursor: String }

input PlaceOrderInput {
  dishId: ID!
  quantity: Int!
  idempotencyKey: String!
}

type PlaceOrderPayload {
  order: Order!
}
```

How to read it:

1. **`!` means "never null".** `name: String!` always has a value. `photoUrl: String` may be `null`. Be careful with `!`: if a resolver ever fails for a non-null field, GraphQL can't put `null` there, so it nulls the *parent* object instead, and that can wipe out a large part of the answer. Mark fields `!` when they truly can't be missing.
2. **Arguments can have defaults**: `first: Int = 20`.
3. **`input` types** are for arguments. Mutations take one `input` object; that keeps them easy to extend later without breaking anyone.
4. **Mutations return a payload type**, not the order directly, for the same reason: next year `PlaceOrderPayload` can gain a `checkoutUrl` field without changing anything existing.
5. **`enum`** is a fixed set of words. GraphQL enums are written in capitals by convention, so `PENDING` here is our `"pending"`.

Now the phone team's screen is **one** request:

```graphql
query OrderScreen($id: ID!) {
  order(id: $id) {
    id
    status
    total { amount currency }
    dish { name thumbnailUrl }
  }
  me {
    name
    orders(first: 3) {
      edges { node { id status dish { name } } }
    }
  }
}
```

And the answer has exactly that shape. Nothing more.

## Step 2: GraphQL Yoga in Express
<!-- bite: 272311b6-4f96-4407-9dc1-c10231653a91 -->

You installed `graphql`, `graphql-yoga` and `dataloader` in "What to install". Now `src/graphql/yoga.ts`:

```ts
import { readFileSync } from "node:fs";
import { createYoga, createSchema } from "graphql-yoga";
import type { Request, Response } from "express";
import { resolvers } from "./resolvers.ts";
import { createLoaders } from "./loaders.ts";
import { maskError } from "./errors.ts";
import type { AppDeps } from "../app.ts";

const typeDefs = readFileSync(new URL("./schema.graphql", import.meta.url), "utf8");

export function createGraphql(deps: AppDeps) {
  return createYoga<{ req: Request; res: Response }>({
    schema: createSchema({ typeDefs, resolvers }),
    graphqlEndpoint: "/graphql",
    graphiql: deps.environment !== "production",
    maskedErrors: { maskError },
    context: ({ req }) => ({
      user: req.user ?? null,
      services: deps.services,
      loaders: createLoaders(deps.repositories),
    }),
  });
}
```

and in `app.ts`, next to the REST API:

```ts
const graphql = createGraphql(deps);
app.use(graphql.graphqlEndpoint, generalLimit, authenticate, graphql);
```

Mounted before `express.json()`, because Yoga reads the request body itself. `authenticate` from Authentication 3 reads the Bearer token if there is one and sets `req.user`, without *requiring* it: in GraphQL, one request can mix public fields (`menu`) and private ones (`me`), so each resolver decides.

`context` runs once per request. Notice `createLoaders(...)` is inside it: loaders must be **fresh for every request** (step 4 says why).

`graphiql` turns on a web page at `/graphql` where you can type queries and explore the schema. Open `http://localhost:3000/graphql` in the browser and try the query above. Off in production; a playground for the whole world isn't needed.

## Seeing two doors
<!-- bite: fefa434c-017c-4f19-bec7-9ceccc51bb39 -->

GraphQL is a second door into the same kitchen.

![Two doors, one kitchen: REST routes with validation and presenters, and GraphQL resolvers behind POST /graphql, both call the same menu, orders and payments services where every rule lives, and those call the repositories and Postgres](../../../images/ex-graphql-doors.svg)

## Step 3: resolvers call the same services
<!-- bite: 8b14c669-e614-4ca8-ae37-90199592538c -->

`src/graphql/resolvers.ts`:

```ts
import { GraphQLError } from "graphql";
import type { GraphqlContext } from "./context.ts";
import { encodeCursor } from "../shared/cursor.ts";
import { can } from "../auth/policy.ts";
import type { Dish } from "../menu/menu.types.ts";
import type { Order } from "../orders/orders.types.ts";

const money = (amountKobo: number) => ({ amount: amountKobo, currency: "NGN" });

function needUser(ctx: GraphqlContext) {
  if (!ctx.user) {
    throw new GraphQLError("Please log in first.", { extensions: { code: "login-required" } });
  }
  return ctx.user;
}

export const resolvers = {
  Query: {
    async menu(_: unknown, args: { first: number; after?: string; search?: string }, ctx: GraphqlContext) {
      const page = await ctx.services.menu.list({
        limit: Math.min(args.first, 50),
        cursor: args.after,
        search: args.search,
      });
      return {
        edges: page.items.map((dish) => ({ cursor: encodeCursor(dish.cursorKey), node: dish })),
        pageInfo: { hasNextPage: page.next !== null, endCursor: page.next ? encodeCursor(page.next) : null },
      };
    },
    dish: (_: unknown, { id }: { id: string }, ctx: GraphqlContext) => ctx.loaders.dish.load(id),
    me: (_: unknown, __: unknown, ctx: GraphqlContext) => (ctx.user ? ctx.services.users.profile(ctx.user) : null),
    order: (_: unknown, { id }: { id: string }, ctx: GraphqlContext) => ctx.services.orders.get(needUser(ctx), id),
  },

  Mutation: {
    async placeOrder(_: unknown, { input }: { input: { dishId: string; quantity: number; idempotencyKey: string } }, ctx: GraphqlContext) {
      const order = await ctx.services.orders.place(needUser(ctx), input.dishId, input.quantity, input.idempotencyKey);
      return { order };
    },
  },

  Dish: {
    price: (dish: Dish) => money(dish.priceKobo),
    portionsLeft: (dish: Dish, _: unknown, ctx: GraphqlContext) =>
      ctx.user && can(ctx.user, "menu:write") ? dish.portionsLeft : null,
  },

  Order: {
    dish: (order: Order, _: unknown, ctx: GraphqlContext) => ctx.loaders.dish.load(order.dishId),
    total: (order: Order) => money(order.totalKobo),
    status: (order: Order) => order.status.toUpperCase(),
  },

  User: {
    orders: (user: { id: string }, args: { first: number; after?: string }, ctx: GraphqlContext) =>
      ctx.services.orders.listMine(needUser(ctx), { limit: Math.min(args.first, 50), cursor: args.after }),
      // (turned into a connection the same way as menu; see the practice)
  },
};
```

Every resolver gets the same four arguments: the **parent** object (the `Order` when resolving `Order.dish`), the field's **arguments**, the **context**, and some info we won't need. Fields without a resolver just read the property of the same name from the parent, so `Dish.name` needs no code.

The thing to notice is what *isn't* here. No SQL. No permission rules. No "20 plates maximum". `placeOrder` calls `ctx.services.orders.place(actor, ...)`, the same function the REST route calls, so it gets the same rules (Input Validation 1 and 2), the same ownership checks (Authorization 2), the same last-plate transaction (Data with PostgreSQL 3), and the same idempotency constraint in the database (Idempotency 2). That's why Input Validation 1 put rules in the service, and why Authorization 2 made services take the actor. **A second API on top of the same services is a few hundred lines. A second API with its own copy of the rules is a second set of bugs.**

Two GraphQL-shaped decisions:

1. **Field-level permissions.** `portionsLeft` exists in the type, but its resolver returns `null` unless the user is staff. In REST, Authorization 2 did this in the presenter; here, the field's resolver is the presenter. (It's why the field isn't `Int!`.)
2. **Limits on lists.** `Math.min(args.first, 50)`. A client asking for `menu(first: 1000000)` gets 50. Every list argument in a GraphQL API needs a cap.

Idempotency arrives as a field of the input, `idempotencyKey`, instead of a header. GraphQL clients usually can't set per-mutation headers easily, and it puts the key in the schema where everyone can see it's required. Idempotency 2's unique `(customer_id, idempotency_key)` constraint does the work: a retry returns the original order.

## The TypeScript in this lesson
<!-- bite: 1e34bf17-378d-4d18-b06e-fd92d4159b44 -->

1. **`createYoga<{ req: Request; res: Response }>(...)`**: The `<...>` tells Yoga what extra objects the server gives it on each request. Because we say Express's `req` and `res`, `context: ({ req }) => ...` knows `req.user` exists (Authentication 3's declaration merging).
2. **`readFileSync(new URL("./schema.graphql", import.meta.url), "utf8")`**: Reads a file next to this one. `import.meta.url` is this file's own address, so the path works wherever you run the program from.
3. **`(_: unknown, args: {...}, ctx: GraphqlContext)`**: Resolver arguments. `_` is the usual name for a parameter you must accept but don't use (the parent, for top-level queries); `__` when there are two unused ones.
4. **`order.status.toUpperCase()`**: Our status is `"pending"`; the GraphQL enum value is `PENDING`. (Yoga can also map enum values for you through an `OrderStatus` resolver object, `{ PENDING: "pending", ... }`. That's tidier for bigger enums.)

## Your project so far
<!-- bite: 154c79db-e305-4c19-8da8-6ba3376a2244 -->

```text
mama-put-api/
├── package.json                  ← NEW: graphql, graphql-yoga, dataloader
└── src/
    ├── app.ts                    ← /graphql mounted before express.json, with the rate limit and authenticate
    └── graphql/
        ├── schema.graphql        ← NEW: Query, Mutation, Dish, Order, User, connections, inputs
        ├── yoga.ts               ← NEW: createGraphql: schema, context per request, GraphiQL outside production
        ├── context.ts            ← NEW: the GraphqlContext type: user, services
        └── resolvers.ts          ← NEW: thin calls into the same services; field-level portionsLeft
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 12790b5e-87db-4dbb-a154-48c4e91cd04e -->

1. **Business rules in resolvers.** Then REST and GraphQL disagree. Resolvers call services; services hold the rules.
2. **`!` everywhere.** One failing non-null field nulls its parent, and a whole screen goes blank.
3. **Replacing REST with GraphQL for everything.** Webhooks, uploads and streams are better as plain HTTP.

## Check your understanding
<!-- bite: de2c9408-fbe4-477d-8f89-9b043ef685e6 -->

Try each one before you open the answer.

1. <!-- q: open id="70d22a2d" -->
   Why does `placeOrder` through GraphQL refuse 21 plates, even though no GraphQL code mentions 20?

   <details><summary>Answer</summary>

   The resolver calls `ordersService.place`, the same function as REST, and the rule lives there. Any API built on the service gets every rule for free.

   </details>

2. <!-- q: open id="bdbbe3c5" -->
   A customer asks for `portionsLeft`. What do they get, and why isn't the field `Int!`?

   <details><summary>Answer</summary>

   `null`. The resolver only returns the number for staff. The field must be nullable (`Int`, not `Int!`) so `null` is a legal answer; with `Int!`, GraphQL would treat the `null` as an error and blank the parent.

   </details>

3. <!-- q: mcq id="867499c1" -->
   Why does a GraphQL API usually not need `/v1` and `/v2`?

   - [x] Clients name every field they ask for, so adding fields breaks nobody
   - [ ] GraphQL can't be versioned
   - [ ] Yoga handles versions automatically
   - [ ] Every client always uses the newest schema

   <details><summary>Answer</summary>

   Clients name every field they use, so adding fields never breaks anyone, and old fields can be marked `@deprecated` and removed once nobody asks for them.

   </details>

4. <!-- q: gap id="282aed2d" answers="mutation" -->
   In GraphQL, a read is a query and a write is a ___.

   <details><summary>Answer</summary>

   A mutation, like `placeOrder`.

   </details>

5. <!-- q: open id="8c4e5f8f" -->
   Give one reason Mama Put keeps REST as its main public API.

   <details><summary>Answer</summary>

   Any of: HTTP caching and CDNs work naturally with REST GETs; it's simpler for outside developers; each URL has a known cost, which is easier to rate-limit and secure; webhooks, uploads and streams are plain HTTP anyway.

   </details>

## Practice
<!-- bite: aadc845d-3c4c-4304-ad95-f0ff55c72257 -->

1. Open GraphiQL at `/graphql` and run the phone team's `OrderScreen` query from step 1.
2. Map the `OrderStatus` enum with a resolver object instead of `toUpperCase()`.

**Done when** `OrderScreen` returns the order, its dish and the last three orders in one request, `portionsLeft` is `null` for a customer and a number for staff, and placing 21 plates through `placeOrder` gives the `too-many-plates` code.

## Before moving on
<!-- bite: 194a4455-afdd-4093-9d84-e8674d66408f -->

The same menu and orders are now a GraphQL schema, served from the same Express app, with every rule coming from the same services.

But one innocent query, 20 orders with their dishes, runs 21 SQL queries. And a hostile client can write a query that makes the server do enormous work.

**Next:** [[backend/frameworks/express/06-other-ways-to-talk/053-graphql-2|GraphQL 2: N+1, Errors and Limits]]. DataLoader, errors that match REST's codes, limits on depth, aliases and cost, and when GraphQL is the right choice.

## Related
<!-- bite: 1288298b-9841-4c64-99e9-ef5e871b8804 -->

- [[backend/03-api-engineering/index|API Design]]: REST, GraphQL and gRPC side by side
- [[backend/frameworks/express/05-what-real-products-need/051-websockets-2|Previous: WebSockets 2]]

## About this lesson
<!-- bite: bace5ea3-bf43-44aa-9c4a-3ba73a7f94bc -->

**Level:** Advanced. Lesson 52, part 1 of 2 on GraphQL, in [[backend/frameworks/express/index|Express]]. Covers schemas, queries, mutations, inputs, enums and nullability, GraphQL Yoga in Express, a context per request, resolvers over the same services, and field-level permissions. Split from the single "GraphQL" lesson on 2026-12-09.

