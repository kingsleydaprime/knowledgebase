---
id: ac81b66b-5ba2-49cc-bf6b-46558c74f5a1
---

# GraphQL 1: A Schema on the Same Services

**GraphQL is one endpoint where the client writes the shape of the answer it wants — a query naming fields — and the server resolves exactly those fields from its services.**

## Before you start
<!-- bite: eab33083-d7f0-4cf9-a591-a498c04fdc6e -->

You should have the full REST API from [[backend/frameworks/flask/05-what-real-products-need/051-websockets-2|WebSockets 2: Many Servers, Slow Phones and Missed Messages]] — services that already take the actor and enforce every rule. GraphQL adds a door, not a kitchen.

After this lesson you will be able to:

1. Read a Strawberry schema as Python types, including nullability that protects screens from blown-up parents.
2. Mount sync Strawberry GraphQL in Flask — plain synchronous resolvers on request threads, context from `g.current_user`, fresh per-request loaders — stated plainly against the async execution path that does not apply here.
3. Call the same services from resolvers, so validation, ownership, transactions and idempotency are inherited, not reimplemented.

## What GraphQL is
<!-- bite: f49af8f8-ec57-49b8-85e2-09e5ee858888 -->

The phone screen needs one order, its dish, and your last three orders — in one round trip, shaped exactly to the screen. So how does a second API style mount beside REST without becoming a second copy of every rule? REST answers in fixed resource shapes; GraphQL answers in the client's shape, in one round trip. The schema is the contract, and the services underneath do not change.

This is part 1 of 2. Here we build the schema and mount it sync. Part 2 fixes the N+1 problem its flexibility creates, maps errors honestly, and caps expensive queries.

## What to install — and why Strawberry, sync
<!-- bite: 231a7ee8-bec2-4712-83f7-57f6c8c8f4d2 -->

```bash
uv add "strawberry-graphql[flask]"
```

Strawberry builds the schema from Python types — the same language our services already speak — and its Flask integration is a sync view: resolvers are plain `def`s running on the request thread, calling our sync repositories directly. There is no event loop in this subject's execution path, and none is smuggled in: Strawberry's async execution (`async def` resolvers, `await`ed on a loop) simply does not apply to a threaded WSGI app, so we use the synchronous execution Strawberry provides for exactly this case. (Verified against the installed `strawberry-graphql` 0.345: its Flask view class is `GraphQLView` — older docs call it `GraphQLHTTPView` — and its sync path runs resolvers to completion on the calling thread.)

## Where we stopped
<!-- bite: 8aa272db-47f3-4430-8f41-0e97987300e9 -->

Mama Put speaks REST to the world (versioned), SSE/WebSockets to screens, gRPC to itself soon, and will speak MCP to assistants. The phone team's order screen meanwhile makes its usual three trips: order, dish, my orders — each a fixed shape, most fields thrown away. GraphQL is the door built for that screen.

## Think of it like this
<!-- bite: ead0cb7d-ef7d-4608-b37b-42f632f3b2bc -->

REST is the printed menu: fixed plates, same for everyone, and you take the whole plate or nothing. GraphQL is Mama asking "what exactly do you feel like?", and cooking precisely that plate. The kitchen is the same kitchen; only the ordering ritual differs. Which is also the warning: a customer who can compose any plate can compose a *huge* one — part 2's limits.

**Where the picture stops working.** A cook refuses a ridiculous order at the counter. A GraphQL server executes whatever the query says unless you build the refusals (depth, cost, list caps) yourself — Step 2 of part 2.

## Terms used in GraphQL
<!-- bite: 0985877d-2b48-444b-a273-e1384668d15e -->

1. **Schema**: This is the typed map of what can be asked: types, fields, arguments. Strawberry generates it from Python classes.
2. **Resolver**: This is the function that produces one field's value. Field resolvers receive the parent object and the per-request `Info` (context included).
3. **Context**: This is the per-request dict (`info.context`): who is asking, which services, which loaders. Built once per request by the view's `get_context`.
4. **Introspection**: This is the schema querying itself. Tools (and GraphiQL) use it; production may disable it.

## Step 1: the schema, as Python types
<!-- bite: 4c7583e8-40d8-4d55-bc87-d15ccab0db27 -->

`app/graphql/schema.py`:

```python
import enum

import strawberry


class OrderStatus(enum.Enum):
    PENDING = "pending"
    READY = "ready"
    COLLECTED = "collected"
    CANCELLED = "cancelled"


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
    portions_left_value: strawberry.Private[int] = 0

    @strawberry.field
    def portions_left(self, info) -> int | None:
        user = info.context.get("user")
        return self.portions_left_value if user and can(user, "menu:write") else None
```

How to read it:

1. **`| None` means "may be null".** A plain field is never null. Be careful: if a resolver ever fails for a non-null field, GraphQL can't put `null` there, so it nulls the *parent* object instead, and that can wipe out a large part of the answer. Mark fields non-nullable when they truly can't be missing.
2. **`strawberry.Private[...]`** holds service data the schema must not publish: `portions_left_value` rides on the object but is not a GraphQL field (verified: it does not appear in the printed schema). Its public twin `portions_left` is a resolver, so the field-level rule can run — nullable precisely because customers legitimately get `null` there.
3. **Arguments can have defaults**: `first: int = 20` in a resolver signature.
4. **`@strawberry.input` types** are for arguments. Mutations take one `input` object; that keeps them easy to extend later without breaking anyone.
5. **Mutations return a payload type**, not the order directly, for the same reason: next year `PlaceOrderPayload` can gain a `checkout_url` field without changing anything existing.
6. **Enums** are published in capitals by convention, so `PENDING` here is our `"pending"` underneath.

The rest of the shape — `OrderType`, `UserType` — follows the same pattern (in the schema file with the resolvers below). Now the phone team's screen is **one** request:

```graphql
query OrderScreen($id: ID!) {
  order(id: $id) {
    id
    status
    total { amount currency }
    dish { name }
  }
  me {
    name
    orders(first: 3) { id status dish { name } }
  }
}
```

And the answer has exactly that shape. Nothing more.

## Step 2: Strawberry in Flask — sync, mounted once
<!-- bite: 8365e465-5848-40f0-953e-64cde14937e3 -->

`app/graphql/views.py`. Two installed-API facts, both verified in scratch because the commonly-copied snippets predate them: the view class is `GraphQLView` (not the older `GraphQLHTTPView` name), and per-request context comes from overriding `get_context(self, request, response)` on a subclass — there is no `get_context=` constructor argument in 0.345:

```python
import os

from flask import current_app, g
from strawberry.flask.views import GraphQLView

from app.graphql.loaders import create_loaders
from app.graphql.schema import create_schema


class MamaGraphQLView(GraphQLView):
    """The sync view: context from the Flask request (g.current_user already loaded)."""

    # flasgger resolves a class view's verbs as methods on the class; without
    # these it raises TypeError generating the REST spec (verified in scratch).
    def get(self, **kwargs):
        return self.dispatch_request(**kwargs)

    def post(self, **kwargs):
        return self.dispatch_request(**kwargs)

    def get_context(self, request, response):
        services = current_app.extensions["graphql_services"]
        return {
            "user": getattr(g, "current_user", None),
            "services": services,
            "loaders": create_loaders(services["menu_repository"]),
        }
```

Registered once in `create_app`, unversioned — this subject's mount-once precedent (payments in Payments and Webhooks 1, the redirect in Short Links 1): a GraphQL endpoint has no versions to mount under, because the schema evolves by addition (part 2). The synchronous resolvers run on the request thread beside your hooks: Authentication 3's `load_current_user` has already run, so `g.current_user` *is* the context's user — the same peek-free identity REST uses, no second token check.

Two honest notes on the contract pin. First, **`/graphql` contributes no operations to it**: the endpoint carries no `@swag_from`, so flasgger excludes it from the served spec — a deliberate choice, stated, with the counting consequence understood: the pin counts *documented REST operations*, and a GraphQL schema is documented by its own introspection, not by `openapi.json`. (One mechanical catch, scratch-found: flasgger walks class-view verbs as methods on the view class and raises `TypeError` on Strawberry's shipped `methods` list, 500ing `/apispec_1.json` itself; the `get`/`post` pair above plus a `{"GET", "POST"}` methods set is the verified fix, and the spec still does not list `/graphql`.) The pin therefore stays at **56**, and the guard for this surface is tests + the url_map, exactly like the socket route. Second, GraphiQL (the browser playground at `GET /graphql`) is on outside production and off in production (`FLASK_ENV=production`), like Swagger UI's dev-only presence.

Notice `create_loaders(...)` inside `get_context`: loaders are **fresh for every request** (part 2 says why). In sync execution there is no event-loop tick to batch loads in — part 2 builds the priming loader that is this execution model's honest equivalent.

## Seeing two doors
<!-- bite: 16c2f5eb-f76d-49cc-8ec2-f36595872b59 -->

GraphQL is a second door into the same kitchen.

![Two doors, one kitchen: REST routes with validation and presenters (flasgger, version mounts), and sync Strawberry GraphQL resolvers behind POST /graphql (GraphQLView subclass, loaders fresh per request, mounted once unversioned), both call the same menu, orders and payments services where every rule lives, and those call the repositories and Postgres](../../../images/fl-graphql-doors.svg)

## Step 3: resolvers call the same services
<!-- bite: dd0e4813-4cd5-48e0-8c22-29f08e750307 -->

`app/graphql/schema.py` (resolvers are plain `def`s — sync execution, no `async` anywhere):

```python
from graphql import GraphQLError
from strawberry.types import Info


def need_user(info: Info):
    user = info.context.get("user")
    if user is None:
        raise GraphQLError("Please log in first.", extensions={"code": "login-required", "kind": "unauthenticated"})
    return user


def _app_error(err) -> GraphQLError:
    return GraphQLError(err.message, extensions={"code": err.code, "kind": err.kind})


@strawberry.type
class Query:
    @strawberry.field
    def menu(self, info: Info, first: int = 20, search: str | None = None) -> list[DishType]:
        query = ListMenuQuery(limit=min(first, 50), q=search)
        items, _total = info.context["services"]["menu"].list(query)
        return [to_dish_type(d) for d in items]

    @strawberry.field
    def dish(self, info: Info, id: strawberry.ID) -> DishType | None:
        row = info.context["loaders"]["dish"].load(int(id))
        return to_dish_type(row) if row else None

    @strawberry.field
    def me(self, info: Info) -> UserType | None:
        user = info.context.get("user")
        if user is None:
            return None
        row = info.context["services"]["users"].find_by_id(user.id)
        return UserType(id=str(row["id"]), name=row["name"], email=row["email"]) if row else None

    @strawberry.field
    def order(self, info: Info, id: strawberry.ID) -> OrderType:
        try:
            row = info.context["services"]["orders"].get(need_user(info), int(id))
        except AppError as err:
            raise _app_error(err) from None
        return to_order_type(row)


@strawberry.type
class Mutation:
    @strawberry.field
    def place_order(self, info: Info, input: PlaceOrderInput) -> PlaceOrderPayload:
        try:
            order = info.context["services"]["orders"].place(
                need_user(info), input.dish_id, input.quantity,
                idempotency_key=input.idempotency_key, placed_via="graphql",
            )
        except AppError as err:
            raise _app_error(err) from None
        info.context["loaders"]["dish"].prime([order["dish_id"]])
        return PlaceOrderPayload(order=to_order_type(order))
```

Fields without a resolver just read the attribute of the same name from the parent, so `DishType.name` needs no code.

The thing to notice is what *isn't* here. No SQL. No permission rules. No "20 plates maximum". `place_order` calls `orders.place(actor, ...)`, the same function the REST route calls, so it gets the same rules (Input Validation 1 and 2), the same ownership checks (Authorization 2), the same last-plate transaction (Data with PostgreSQL 3), and the same idempotency constraint in the database (Idempotency 2). **A second API on top of the same services is a few hundred lines. A second API with its own copy of the rules is a second set of bugs.**

Two GraphQL-shaped decisions:

1. **Field-level permissions.** `portions_left` exists in the type, but its resolver returns `None` unless the user can `menu:write` (Step 1's snippet). In REST, Authorization 2 did this in the presenter; here, the field's resolver is the presenter. (It's why the field is nullable.)
2. **Limits on lists.** `min(first, 50)`. A client asking for `menu(first: 1000000)` gets 50. Every list argument in a GraphQL API needs a cap.

Idempotency arrives as a field of the input, `idempotency_key`, instead of a header. GraphQL clients usually can't set per-mutation headers easily, and it puts the key in the schema where everyone can see it's required. Idempotency 2's unique `(customer_id, idempotency_key)` constraint does the work: a retry returns the original order. (It travels to the service as the same keyword the REST route passes from its header — one mechanism, two spellings.)

## The Python in this lesson
<!-- bite: af4178c5-0a2c-4a46-93dc-cc8a65694bfc -->

1. **`@strawberry.type` on a plain class + `strawberry.Private[...]`**: Annotations are the schema; `Private` marks service-only state (`portions_left_value`) that resolvers read but the schema never publishes (verified absent from the printed schema).
2. **Plain `def` resolvers**: Strawberry's sync execution calls them on the request thread. No event loop exists in this subject's stack to await on — stated, and the reason the loader in part 2 primes instead of batching on a tick.
3. **`GraphQLView` subclass with `get_context(self, request, response)`**: The installed 0.345 shape (verified): context is a method you override, not a constructor argument. It reads `g.current_user` — Authentication 3's hook already ran — and builds fresh loaders per request.
4. **`get`/`post` delegating to `dispatch_request`**: The flasgger compatibility pair. Without verb methods on the class, flasgger's spec generation raises `TypeError` (verified: `/apispec_1.json` 500s); with them, and a methods set, the spec generates and simply omits `/graphql`.
5. **`raise GraphQLError(msg, extensions={"code": ..., "kind": ...})`**: GraphQL's error shape — message for people, `extensions` for machines, carrying the same stable codes REST uses (part 2 maps the rest through masking).

## Your project so far
<!-- bite: 19bc6cf5-82c1-4e59-9dad-050f264e0d78 -->

```text
mama-put/
└── app/
    ├── main.py                   ← /graphql registered once, unversioned; services for context in extensions
    └── graphql/
        ├── schema.py             ← NEW: types, Query/Mutation resolvers over the same services
        ├── loaders.py            ← NEW: per-request DishLoader (priming batch, part 2 detail)
        ├── limits.py             ← NEW: cost/depth/alias extension (part 2)
        └── views.py              ← NEW: MamaGraphQLView (sync, get_context) + register_graphql
```

Only the new and changed files are shown. No REST routes changed; the contract pin stays at **56** by the stated choice above.

## Common mistakes
<!-- bite: 1ec5d12c-5a25-42a0-89b8-3de5938b68bb -->

1. **Copying rules into resolvers.** A resolver that checks portions itself is a second bug farm. Resolvers call services; services own rules.
2. **Async resolvers out of habit.** `async def` in a threaded WSGI app buys an event loop you don't have (and Strawberry's async path to go with it). Plain `def`, blocking calls, request thread.
3. **Shared loaders across requests.** The loader's cache would serve one person's view to another and keep stale dishes forever. Fresh in `get_context`, every time.
4. **Non-null fields that can be null.** A failing non-null resolver nulls its parent — mark honestly nullable (as `portions_left` is, by design).
5. **Expecting the pin to move.** `/graphql` is deliberately undocumented in flasgger; guard it with tests and the url_map, and say so where the pin is stated.
6. **Publishing service internals.** Anything not `Private` is schema. If a field shouldn't be askable, it shouldn't be a field.

## Check your understanding
<!-- bite: 4421412b-ed5e-4c7f-bd3f-3075aedf6484 -->

Try each one before you open the answer.

1. <!-- q: open id="c18a6f6a" -->
   `place_order` is a five-line resolver. Where do the 20-plate limit, the ownership check and the idempotency retry behaviour actually live?

   <details><summary>Answer</summary>

   In `orders.place` and below it — the same service function the REST route calls: the limit and availability rules in the service, ownership via the actor the service receives, retry-safety in Idempotency 2's unique `(customer_id, idempotency_key)` constraint. The resolver only adapts input shape and converts errors; deleting the GraphQL door would not change any of those behaviours.

   </details>

2. <!-- q: mcq id="76cd8cde" -->
   Why are resolvers plain `def`s here, when the FastAPI sibling's are `async def`?

   - [x] This subject is threaded WSGI with sync repositories; Strawberry's sync execution calls plain functions on the request thread, and the async path (event loop, awaited resolvers) does not apply
   - [ ] Strawberry's Flask integration forbids async resolvers
   - [ ] Sync resolvers are faster in general
   - [ ] Flask views cannot be async

   <details><summary>Answer</summary>

   Execution model follows the host stack: threaded Flask + blocking psycopg means resolvers block on the request thread by design. The sibling's async resolvers await async services on its event loop — same services, different concurrency spelling.

   </details>

3. <!-- q: mcq id="f6a9823a" -->
   A customer asks for `portionsLeft` on a dish. What do they get, and what mechanism produces it?

   - [x] `null`: the field's resolver returns `None` unless the context user can `menu:write` — field-level permission in the resolver, the presenter role moved into the schema
   - [ ] The real count, because union types show everything
   - [ ] An error, because the field is staff-only
   - [ ] The cached menu value, unfiltered

   <details><summary>Answer</summary>

   `portions_left` is nullable by design, and its resolver checks `can(user, "menu:write")` against the context user (from `g.current_user`). Customers and anonymous callers get `null`; staff get the number. The raw value rides in a `Private` attribute the schema never publishes.

   </details>

4. <!-- q: mcq id="192471ed" -->
   After mounting `/graphql`, what happens to the OpenAPI contract pin, and what guards the new surface instead?

   - [x] Nothing changes (stays 56): the endpoint carries no `@swag_from`, so flasgger excludes it by stated choice; tests plus the url_map guard the surface
   - [ ] It rises by 2, like the sibling subject
   - [ ] flasgger starts failing, by design

   <details><summary>Answer</summary>

   The pin counts documented REST operations; `/graphql` is deliberately undocumented there (its documentation is the schema itself, via introspection), so it contributes zero. The guard is behavioural tests plus url_map inspection. (The `get`/`post` pair on the view class exists purely so flasgger stops raising `TypeError` while generating the REST spec — scratch-caught.)

   </details>

5. <!-- q: open id="47ae43e3" -->
   Where does the GraphQL context's user come from, and why is there no second token verification?

   <details><summary>Answer</summary>

   From `g.current_user`, set by Authentication 3's `load_current_user` before-request hook — the view is an ordinary Flask view inside the same app, so the hook already ran. `get_context` just reads it into the per-request context and adds services and fresh loaders. One identity pipeline for every door.

   </details>

## Practice
<!-- bite: dbc3a998-4d6e-47ec-9f39-4dd8e9519995 -->

1. Run the OrderScreen query from Step 1 against your orders; confirm the answer's shape matches the query exactly (rename a field in the query and watch the answer, not the server, change).
2. Place an order twice by mutation with the same `idempotencyKey` and confirm one order; then place it via REST with the same key in the header and confirm it's still the same order.

**Done when** `POST /graphql` answers the screen in one request, anonymous `portionsLeft` is `null` and staff's is a number, the mutation inherits the 20-plate rule and idempotent retry from the service, `/apispec_1.json` still generates at pin 56, and GraphiQL loads at `GET /graphql` outside production.

## Before moving on
<!-- bite: a7bf7313-0270-4034-8c1a-9d622b9ee68f -->

The phone screen now has its door: sync resolvers over the same services, identity from the same hook, loaders born per request.

But that harmless-looking nested query has a price the schema doesn't show — every order's dish is a separate question to the database. Part 2 counts it, fixes it honestly for sync execution, and builds the refusals a client-composed query demands.

**Next:** [[backend/frameworks/flask/06-other-ways-to-talk/053-graphql-2|GraphQL 2: N+1, Errors and Limits]]. The priming loader counted (21 → 2), masked errors with REST's codes, depth/alias/cost budgets, and when GraphQL wins.

## Related
<!-- bite: 12f3c03e-26db-4eb0-b8ad-2025495c207e -->

- [[backend/frameworks/flask/05-what-real-products-need/051-websockets-2|Previous: WebSockets 2]]
- [[backend/frameworks/flask/04-who-can-do-what/033-idempotency-2|Idempotency 2]] — the constraint the mutation's key rides on

## About this lesson
<!-- bite: 08a67953-075f-48c5-920c-4a19d281d586 -->

- **Not run yet:** written from [[backend/frameworks/express/06-other-ways-to-talk/052-graphql-1|GraphQL 1]] in Flask idiom (Strawberry sync execution — plain `def` resolvers on request threads, stated against the async path; installed 0.345's actual API verified in scratch: `GraphQLView` subclass with `get_context(self, request, response)` reading `g.current_user`, `strawberry.Private` for unpublished state, and the flasgger `TypeError` catch requiring `get`/`post` on the view class + a methods set, after which the spec generates at pin 56 with `/graphql` excluded by stated choice), and not run as a whole. Verified in scratch while writing with the real test client: menu/order/me queries, staff-only `portionsLeft` (null anonymous, number staff), the mutation inheriting the 20-plate rule and writing `placed_via="graphql"`, masked unexpected errors, and GraphiQL at `GET /graphql`. Scratch ran on locally-present `postgres:16-alpine` (nothing pulled); lessons pin `postgres:17` (official runs queued in LIVE-RUNS). No REST routes added; contract pin stays 56.
- **Level:** Intermediate → Advanced. Lesson 52, part 1 of 2 on GraphQL, in [[backend/frameworks/flask/index|Flask]]. Covers reading a Strawberry schema as Python types with honest nullability and `Private` state, mounting sync GraphQL once unversioned with per-request context and loaders from the existing auth hook, field-level permissions in resolvers, list caps, idempotency as an input field over the same services, and the documented choice that the endpoint stays out of the flasgger pin.
