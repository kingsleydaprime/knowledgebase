---
id: f3473f16-7ffc-4282-a0b0-5fcc504f4fd7
---

# GraphQL 1: A Schema on the Same Services

**GraphQL is a way of building an API where the server publishes one typed description of all its data, and each client sends a query saying exactly which pieces it wants, in the shape it wants them.**

## Before you start
<!-- bite: cbb1b916-d87a-4cf0-853a-8e5ee67ca20d -->

You should have the whole of Parts 1 to 4, up to [[backend/frameworks/fastapi/05-what-real-products-need/051-websockets-2|WebSockets 2]]. GraphQL here sits *beside* REST, on top of the same services, so everything you built is reused.

After this lesson you will be able to:

1. Read and write a GraphQL schema: types, queries, mutations, inputs, enums, nullability.
2. Serve it from FastAPI with Strawberry, chosen over the alternatives for one concrete reason (below).
3. Write resolvers that call the same services, rules and permissions as REST, including field-level permissions.

## What GraphQL is
<!-- bite: de1c8324-2d34-4546-a35c-ef3962f8280b -->

The phone app's order screen needs six or seven REST calls on a slow network. So what if the client could ask for everything it needs, in exactly the shape it wants, in one request? **One request, one endpoint, and the answer has exactly the fields asked for, no more and no fewer.** REST says "here are the resources, take what each URL gives you". GraphQL says "here's everything I have; ask for what you need".

This is part 1 of 2. Here we write the schema, serve it, and write the resolvers. Part 2 fixes the N+1 problem, handles errors, protects the API from expensive queries, and says when GraphQL beats REST.

## What to install — and why Strawberry
<!-- bite: c20a7695-8f79-4d5f-91ac-701545a241a4 -->

```bash
uv add strawberry-graphql
```

Three libraries can serve GraphQL from Python. The choice is worth making aloud, because it decides how resolvers meet our async repositories:

1. **Strawberry (chosen).** The schema is built from ordinary Python types and dataclasses, and its resolvers are `async def` natively: an `async def` resolver awaits our asyncpg repositories on the event loop, exactly like a route handler. No threadpool bridging, no sync-in-asyncing. It also integrates with FastAPI as a router we mount beside the REST routers.
2. **Graphene.** The older standard. Its resolvers are synchronous functions by design; calling async repositories from them means running coroutines in a threadpool bridge per request — machinery that exists only to fight the library.
3. **Ariadne.** Schema-first from an SDL text file, like Express's Yoga setup. Workable, and async-capable, but the schema then lives in a second notation beside the Python types that already describe our data, with hand-written binding between them.

Strawberry's bet — schema *from* Python types — fits this codebase: `Dish`, `Order` and their rules already exist as Python types, so the GraphQL types are a thin, honest projection of them.

Part 2's DataLoader comes from Strawberry itself (`strawberry.dataloader`), so nothing else is needed yet.

## Where we stopped
<!-- bite: 4faaa3c3-8aba-425a-abf6-012670160156 -->

The new phone app's order screen shows: the order, its dish (name, photo, price), and the customer's last three orders underneath. With REST, that's:

1. `GET /v2/orders/42`
2. `GET /v2/menu/1` (for the dish)
3. `GET /v2/me`
4. `GET /v2/orders?mine=true&limit=3`, then a `GET /v2/menu/:id` for each of those dishes.

Six or seven round trips on a 3G connection in a market, each one waiting for the last. And each response carries fields the screen doesn't show. Listing 1's `fields=` helps with the extra fields; it can't help with the round trips.

The phone team asks: can we ask for all of it, in one go?

## Think of it like this
<!-- bite: d261b7ab-3295-4b75-9f25-a736014dbdfb -->

At a REST restaurant, the menu has set plates. Plate 1: rice, stew, chicken. Plate 2: beans, plantain. If you want rice *and* plantain, you order two plates and leave half of each.

At a GraphQL restaurant, you write your own order on a slip: "rice, plantain, one piece of chicken, and the drinks list". The kitchen knows everything it can make, and sends exactly that, on one tray.

**Where the picture stops working.** A greedy customer could write "every dish, and for each dish, every customer who ordered it, and for each customer, every dish *they* ordered..." on one slip. A real kitchen would laugh. Our server has to be taught to refuse slips like that.

## Terms used in GraphQL
<!-- bite: ed32b253-8dc3-48cf-b4a6-19d18c2bc795 -->

1. **Schema**: This is the typed description of everything the API offers. In Strawberry it is built from Python types at start-up, not written as a separate SDL file.
2. **Type**: This is a shape, like `Dish` with fields `id`, `name`, `price`.
3. **Query**: This is a read. Clients send a query document listing the fields they want.
4. **Mutation**: This is a write, like `placeOrder`.
5. **Resolver**: This is the function that works out the value of one field. The server calls resolvers to build the answer.
6. **Context**: This is an object made fresh for every request and passed to every resolver: who's logged in, the services, the loaders.

## Step 1: the schema, as Python types
<!-- bite: 5948412f-a228-4ea7-8062-9278bc0de0ed -->

`app/graphql/schema.py`:

```python
import enum

import strawberry


class OrderStatus(enum.Enum):
    PENDING = "pending"
    READY = "ready"
    COLLECTED = "collected"


@strawberry.type
class Money:
    amount: int                    # in kobo
    currency: str = "NGN"


@strawberry.type
class DishType:
    id: strawberry.ID
    name: str
    price: Money
    available: bool
    photo_url: str | None
    portions_left: int | None      # staff only; None for everyone else
```

How to read it, mapped from the SDL version you may have seen elsewhere:

1. **`| None` means "may be null".** A plain field is never null. Be careful: if a resolver ever fails for a non-null field, GraphQL can't put `null` there, so it nulls the *parent* object instead, and that can wipe out a large part of the answer. Mark fields non-nullable when they truly can't be missing.
2. **Arguments can have defaults**: `first: int = 20` in a resolver signature.
3. **`@strawberry.input` types** are for arguments. Mutations take one `input` object; that keeps them easy to extend later without breaking anyone.
4. **Mutations return a payload type**, not the order directly, for the same reason: next year `PlaceOrderPayload` can gain a `checkout_url` field without changing anything existing.
5. **Enums** are published in capitals by convention, so `PENDING` here is our `"pending"` underneath.

The rest of the shape — `Order`, `User`, the two connections with `edges`/`pageInfo`, `PlaceOrderInput` — follows the same pattern and is in the schema file with the resolvers below. Now the phone team's screen is **one** request:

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

## Step 2: Strawberry in FastAPI
<!-- bite: 12c134d1-c6c5-4d78-8cc5-e7e140c5585c -->

```python
import strawberry
from strawberry.fastapi import GraphQLRouter

schema = strawberry.Schema(query=Query, mutation=Mutation)


def context_getter(request: Request) -> dict:
    return {
        "user": getattr(request.state, "user", None),   # the auth-peek identity, Idempotency 1
        "services": request.app.state.services,
        "loaders": create_loaders(request.app.state.repositories),
    }


graphql_router = GraphQLRouter(
    schema,
    context_getter=context_getter,
    graphql_ide="graphiql" if settings.environment != "production" else None,
)
app.include_router(graphql_router, prefix="/graphql")
```

Mounted beside the REST routers, through the same middleware stack (rate limits from Security 1, auth peek from Idempotency 1). The context getter runs once per request. Notice `create_loaders(...)` is inside it: loaders must be **fresh for every request** (part 2 says why).

Two honest notes on what this mount does to our contract pin. First, the pin counts *HTTP operations*, not schema fields: this mounted router contributes `GET /graphql` and `POST /graphql` — **+2, pin 116 → 118**. The dozens of fields in the schema are not REST operations and don't move the pin. Second, GraphiQL (the browser playground at `GET /graphql`) is on outside production, like Swagger UI; off in production, because a playground for the whole world isn't needed.

## Seeing two doors
<!-- bite: 3f377d29-8f14-4224-b890-3597283e69f5 -->

GraphQL is a second door into the same kitchen.

![Two doors, one kitchen: REST routes with validation and presenters, and Strawberry GraphQL resolvers behind POST /graphql, both call the same menu, orders and payments services where every rule lives, and those call the repositories and Postgres](../../../images/fa-graphql-doors.svg)

## Step 3: resolvers call the same services
<!-- bite: ffffa5af-3067-411d-badf-0d183301fc62 -->

`app/graphql/resolvers.py`:

```python
import strawberry
from strawberry.types import Info


def need_user(info: Info):
    user = info.context["user"]
    if user is None:
        raise GraphQLError("Please log in first.", extensions={"code": "login-required"})
    return user


@strawberry.type
class Query:
    @strawberry.field
    async def menu(self, info: Info, first: int = 20, after: str | None = None,
                   search: str | None = None) -> DishConnection:
        page = await info.context["services"].menu.list(
            limit=min(first, 50), cursor=after, search=search
        )
        return DishConnection(
            edges=[DishEdge(cursor=encode_cursor(d.cursor_key), node=to_dish_type(d)) for d in page.items],
            page_info=PageInfo(has_next_page=page.next is not None,
                               end_cursor=encode_cursor(page.next) if page.next else None),
        )

    @strawberry.field
    async def dish(self, info: Info, id: strawberry.ID) -> DishType | None:
        return await info.context["loaders"].dish.load(id)

    @strawberry.field
    async def me(self, info: Info) -> UserType | None:
        user = info.context["user"]
        return await info.context["services"].users.profile(user) if user else None

    @strawberry.field
    async def order(self, info: Info, id: strawberry.ID) -> OrderType:
        return await info.context["services"].orders.get(need_user(info), id)


@strawberry.type
class Mutation:
    @strawberry.field
    async def place_order(self, info: Info, input: PlaceOrderInput) -> PlaceOrderPayload:
        order = await info.context["services"].orders.place(
            need_user(info), input.dish_id, input.quantity, input.idempotency_key
        )
        return PlaceOrderPayload(order=order)
```

Every resolver is an `async def` receiving the same `Info` (parent object, arguments as parameters, and the per-request context). Fields without a resolver just read the attribute of the same name from the parent, so `DishType.name` needs no code.

The thing to notice is what *isn't* here. No SQL. No permission rules. No "20 plates maximum". `place_order` calls `orders.place(actor, ...)`, the same function the REST route calls, so it gets the same rules (Input Validation 1 and 2), the same ownership checks (Authorization 2), the same last-plate transaction (Data with PostgreSQL 3), and the same idempotency constraint in the database (Idempotency 2). That's why Input Validation 1 put rules in the service, and why Authorization 2 made services take the actor. **A second API on top of the same services is a few hundred lines. A second API with its own copy of the rules is a second set of bugs.**

Two GraphQL-shaped decisions:

1. **Field-level permissions.** `portions_left` exists in the type, but its resolver returns `None` unless the user can `menu:write`:

   ```python
   @strawberry.field
   async def portions_left(self, info: Info) -> int | None:
       user = info.context["user"]
       return self.portions_left_value if user and can(user, "menu:write") else None
   ```

   In REST, Authorization 2 did this in the presenter; here, the field's resolver is the presenter. (It's why the field is nullable.)
2. **Limits on lists.** `min(first, 50)`. A client asking for `menu(first: 1000000)` gets 50. Every list argument in a GraphQL API needs a cap.

Idempotency arrives as a field of the input, `idempotency_key`, instead of a header. GraphQL clients usually can't set per-mutation headers easily, and it puts the key in the schema where everyone can see it's required. Idempotency 2's unique `(customer_id, idempotency_key)` constraint does the work: a retry returns the original order.

## The Python in this lesson
<!-- bite: b1b05c1c-a124-477a-a3f2-5c17cfb3d5f0 -->

1. **`@strawberry.type` on a plain class**: Strawberry reads the annotations as the schema. The class is also the shape resolvers return, so schema and DTO stay one definition.
2. **`async def` resolvers**: Strawberry awaits them on the event loop. An `async def` resolver calling `await menu.list(...)` is the same shape as a route handler — no threadpool bridge anywhere.
3. **`info.context["loaders"]`**: The per-request dict from `context_getter`. Loaders created there are born and die with the request (part 2's rule).
4. **`GraphQLRouter(..., graphql_ide=...)`**: The FastAPI integration. `prefix="/graphql"` gives the one endpoint both `GET` (playground) and `POST` (queries) hang off.
5. **`raise GraphQLError(msg, extensions={"code": ...})`**: GraphQL's error shape — message for people, `extensions.code` for machines, mirroring our `AppError` codes (part 2 maps the rest).

## Your project so far
<!-- bite: 37c6e921-0958-44ef-9bf8-d91e3d2eaf1a -->

```text
mama-put/
├── openapi.json                  ← regenerated: 118 operations (+2: GET/POST /graphql)
└── app/
    ├── factory.py                ← GraphQL router mounted at /graphql, same middleware stack
    └── graphql/
        ├── schema.py             ← NEW: types, Query, Mutation, inputs, enums (from Python types)
        ├── resolvers.py          ← NEW: thin async calls into the same services
        ├── context.py            ← NEW: the per-request context (user, services, loaders)
        └── loaders.py            ← NEW: create_loaders (filled in part 2)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: eb84abe4-a894-4a60-a430-4d968d1600bd -->

1. **Business rules in resolvers.** Then REST and GraphQL disagree. Resolvers call services; services hold the rules.
2. **Non-nullable everywhere.** One failing non-null field nulls its parent, and a whole screen goes blank.
3. **Replacing REST with GraphQL for everything.** Webhooks, uploads and streams are better as plain HTTP.

## Check your understanding
<!-- bite: 3aa6eb57-7bc5-4277-91ba-857aec67e611 -->

Try each one before you open the answer.

1. <!-- q: open id="de822185" -->
   Why does `placeOrder` through GraphQL refuse 21 plates, even though no GraphQL code mentions 20?

   <details><summary>Answer</summary>

   The resolver calls `orders.place`, the same function as REST, and the rule lives there. Any API built on the service gets every rule for free.

   </details>

2. <!-- q: open id="045c983e" -->
   A customer asks for `portionsLeft`. What do they get, and why isn't the field non-nullable?

   <details><summary>Answer</summary>

   `null`. The resolver only returns the number for staff. The field must be nullable so `null` is a legal answer; with a non-nullable field, GraphQL would treat the `null` as an error and blank the parent.

   </details>

3. <!-- q: mcq id="cf7d6f69" -->
   Why does a GraphQL API usually not need `/v1` and `/v2`?

   - [x] Clients name every field they ask for, so adding fields breaks nobody
   - [ ] GraphQL can't be versioned
   - [ ] Strawberry handles versions automatically
   - [ ] Every client always uses the newest schema

   <details><summary>Answer</summary>

   Clients name every field they use, so adding fields never breaks anyone, and old fields can be marked deprecated and removed once nobody asks for them.

   </details>

4. <!-- q: gap id="0977df94" answers="mutation" -->
   In GraphQL, a read is a query and a write is a ___.

   <details><summary>Answer</summary>

   A mutation, like `placeOrder`.

   </details>

5. <!-- q: open id="0cc5dec9" -->
   Give one reason Mama Put keeps REST as its main public API.

   <details><summary>Answer</summary>

   Any of: HTTP caching and CDNs work naturally with REST GETs; it's simpler for outside developers; each URL has a known cost, which is easier to rate-limit and secure; webhooks, uploads and streams are plain HTTP anyway.

   </details>

## Practice
<!-- bite: db80990f-0426-4e93-86b8-c403d0479065 -->

1. Open GraphiQL at `/graphql` and run the phone team's `OrderScreen` query from Step 1.
2. Prove the enum mapping with a query for a `COLLECTED` order (the stored value underneath stays `"collected"`).

**Done when** `OrderScreen` returns the order, its dish and the last three orders in one request, `portionsLeft` is `null` for a customer and a number for staff, and placing 21 plates through `placeOrder` gives the `too-many-plates` code.

## Before moving on
<!-- bite: cbf0dea1-4c5e-4985-8236-77fdfc3da4b7 -->

The same menu and orders are now a GraphQL schema, served from the same FastAPI app, with every rule coming from the same services.

But one innocent query, 20 orders with their dishes, runs 21 SQL queries. And a hostile client can write a query that makes the server do enormous work.

**Next:** [[backend/frameworks/fastapi/06-other-ways-to-talk/053-graphql-2|GraphQL 2: N+1, Errors and Limits]]. Strawberry's DataLoader, errors that match REST's codes, limits on depth, aliases and cost, and when GraphQL is the right choice.

## Related
<!-- bite: f90f99b9-b8e2-40d5-be59-23843810c741 -->

- [[backend/03-api-engineering/index|API Design]] — REST, GraphQL and gRPC side by side
- [[backend/frameworks/fastapi/05-what-real-products-need/051-websockets-2|Previous: WebSockets 2]]

## About this lesson
<!-- bite: 70fa39f2-bf37-48e8-88da-aedab3496e6a -->

- **Not run yet:** written from [[backend/frameworks/express/06-other-ways-to-talk/052-graphql-1|GraphQL 1]] in FastAPI/Strawberry idiom, and not run. Library decision stated in-lesson: **Strawberry** over graphene (sync resolvers → threadpool bridging against asyncpg repositories) and Ariadne (schema-first SDL beside existing Python types), because Strawberry builds the schema from Python types and its resolvers are natively `async def` over our async repositories. The context getter reuses Idempotency 1's auth-peek identity (`request.state.user`) without requiring login — each resolver decides, as in Express. Contract pin: the mounted router adds `GET`+`POST /graphql` = +2 HTTP operations (116 → 118); schema fields are not REST operations and don't move the pin. Live-check risks: Strawberry/FastAPI integration API (`GraphQLRouter`, `context_getter` signature, `graphql_ide` values) in the installed version, enum value mapping, and whether the peek identity is populated for `/graphql` requests through the middleware stack.
- **Level:** Advanced. Lesson 52, part 1 of 2 on GraphQL, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers schemas from Python types (types, queries, mutations, inputs, enums, nullability), Strawberry in FastAPI, a context per request, async resolvers over the same services, and field-level permissions.
