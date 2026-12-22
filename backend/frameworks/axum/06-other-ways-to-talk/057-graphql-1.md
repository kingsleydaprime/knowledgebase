---
id: 2067d878-5908-4df1-a4fd-f0eef8eba075
---

# GraphQL 1: A Schema on the Same Services

**GraphQL is a way of asking an API for data where the client writes down exactly which fields it wants, across several related things, and gets back exactly that, in one request.**

## Before you start
<!-- bite: 0fff609d-5b61-4394-856a-dcbfcd9b38d6 -->

You should have:

1. Finished [[backend/frameworks/axum/05-what-real-products-need/056-websockets-2|WebSockets 2]], so `cargo test` runs 69 tests.

After this lesson you will be able to:

1. Say when GraphQL helps, and when REST is simpler.
2. Build a GraphQL schema from Rust types with async-graphql, and publish it as a file that's checked against the code.
3. Write resolvers that call the same services as REST, with the same rules and the same error codes.

## What GraphQL is
<!-- bite: 1c121889-5b22-40ee-95f7-2d114289cb6a -->

The rider chat runs over WebSockets now. But Ada's phone app wants an order, its dish, and her last few orders, each with its dish, all shaped exactly for one screen. How does she ask for just those fields, in one request, instead of six trips to REST? A REST API has fixed answers at fixed addresses; a GraphQL API has one address and a typed description of everything it can answer, called the **schema**. In Rust, `async-graphql` builds that schema from ordinary Rust types, so the schema can't disagree with the code that answers it.

This is part 1 of 2 on GraphQL. Here: when it helps, the schema built from Rust types, resolvers on the same services as REST, and serving it at `POST /graphql`. [[backend/frameworks/axum/06-other-ways-to-talk/058-graphql-2|GraphQL 2]] fixes the N+1 problem with a dataloader, shapes errors, refuses expensive queries, publishes the schema as a checked file, and tests it all.

## What to install
<!-- bite: 3dbc1ed1-8c99-4555-ac46-1f1d9a166b2d -->

```bash
cargo add async-graphql --no-default-features --features dataloader
cargo add async-graphql-axum
```

1. **`async-graphql`** is the GraphQL server library most Rust projects use. Its default features include a file-upload type, an email checker and two in-browser playgrounds, none of which we need, so we turn them off and add only `dataloader` (step 5). Every feature you don't turn on is code you don't have to trust.
2. **`async-graphql-axum`** connects it to Axum: an extractor for GraphQL requests and a response type.

## Where we stopped
<!-- bite: 196929d4-d347-4fba-8bea-4a3ea7b2e3e7 -->

The new phone app's order screen shows an order, its dish, and the customer's last few orders underneath, each with its dish. With REST, that's:

1. `GET /v2/orders/42`
2. `GET /v2/menu/1` for the dish
3. `GET /v2/auth/me`
4. `GET /v2/orders?limit=3`, then a `GET /v2/menu/{id}` for each of those dishes.

Six or seven round trips on a 3G connection in a market, each one waiting for the last. And each answer carries fields the screen doesn't show. [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-1|Listing 1]]'s `fields=` helps with the extra fields; it can't help with the round trips.

The phone team asks: can we ask for all of it, in one go?

## Think of it like this
<!-- bite: 5db3aa50-74a2-46b5-9917-3808171d62ae -->

At a REST restaurant, the menu has set plates. Plate 1: rice, stew, chicken. Plate 2: beans, plantain. If you want rice *and* plantain, you order two plates and leave half of each.

At a GraphQL restaurant, you write your own order on a slip: "rice, plantain, one piece of chicken, and the drinks list". The kitchen knows everything it can make, and sends exactly that, on one tray.

**Where the picture stops working.** A greedy customer could write "every dish, and for each dish, every customer who ordered it, and for each customer, every dish *they* ordered..." on one slip. A real kitchen would laugh. Our server has to be taught to refuse, and step 7 is how.

## Terms used in this lesson
<!-- bite: 3fe2c437-0f17-40de-86a7-442009a29c6f -->

1. **Schema**: This is the typed description of everything the API offers, written in GraphQL's own language, called **SDL** (schema definition language).
2. **Type**: This is a shape, like `Dish`, with fields `id`, `name` and `price`.
3. **Query**: This is a read. The client sends a query document listing the fields it wants.
4. **Mutation**: This is a write, like `placeOrder`.
5. **Resolver**: This is the code that works out one field's value. The server calls resolvers to build the answer.
6. **Code-first** and **schema-first**: Code-first means writing Rust types and letting the library produce the schema, as async-graphql does. Schema-first means writing the SDL by hand and generating code from it, as Go's gqlgen does.
7. **Connection**: This is GraphQL's usual shape for a page of a list: `edges`, each with a `node` and a `cursor`, and `pageInfo`.

(N+1, the dataloader and complexity are [[backend/frameworks/axum/06-other-ways-to-talk/058-graphql-2|GraphQL 2]]' Terms.)

## Step 1: when GraphQL helps
<!-- bite: 9def4d8e-1315-4831-b061-1bcd7b58705b -->

GraphQL is good at one thing: **a client that needs many related things, shaped its own way**. A phone screen that shows an order, its dish and five other orders is exactly that. So are dashboards, and apps with many different screens built by a separate team.

It's not free. Every request can be different, so HTTP caching ([[backend/frameworks/axum/05-what-real-products-need/050-caching-2|Caching 2]]'s `ETag` and `Cache-Control`) mostly stops working; a GraphQL `POST` isn't cached by anything in between. Errors come back with status 200 (step 6), so monitoring needs to look inside responses. And clients can ask for expensive combinations you never planned for (step 7).

So Mama Put keeps REST for what REST is good at (the cached public menu, webhooks, file uploads, simple integrations) and adds GraphQL for the phone app's screens. Both call the same services, so a rule lives in one place and both doors obey it.

## Step 2: the types
<!-- bite: ea286c37-01ad-4705-9c93-62b8e5ce6bd3 -->

async-graphql is **code-first**: we write Rust, and it writes the schema. Each GraphQL type wraps one of our domain types and says, field by field, what clients see. `src/graph/types.rs` starts:

```rust
//! The GraphQL types. Each wraps a domain type and says, field by field, what clients may see.

use async_graphql::{Context, Enum, Error, InputObject, Object, SimpleObject, ID, connection::{Connection, Edge}, dataloader::DataLoader};
use axum::http::StatusCode;

use super::{
    errors::{gql, number},
    loaders::DishLoader,
};
use crate::{
    auth::User,
    http::ApiError,
    menu::Dish,
    money::Kobo,
    orders::{Order, OrderFilter, OrderService},
};

/// Money in kobo, as in v2: ₦1 is 100.
#[derive(SimpleObject)]
pub struct Money {
    amount: i64,
    currency: &'static str,
}

impl From<Kobo> for Money {
    fn from(kobo: Kobo) -> Self {
        Money { amount: kobo.0, currency: "NGN" }
    }
}

pub struct DishNode(pub Dish);

#[Object(name = "Dish")]
impl DishNode {
    async fn id(&self) -> ID {
        ID(self.0.id.to_string())
    }
    async fn name(&self) -> &str {
        &self.0.name
    }
    async fn price(&self) -> Money {
        self.0.price.into()
    }
    async fn available(&self) -> bool {
        self.0.available
    }
    async fn special(&self) -> bool {
        self.0.special
    }
    async fn portions_left(&self) -> i32 {
        self.0.portions_left
    }
    async fn photo_url(&self) -> Option<String> {
        self.0.photo.as_ref().map(|name| format!("/uploads/{name}"))
    }
    async fn thumbnail_url(&self) -> Option<String> {
        self.0.thumb.as_ref().map(|name| format!("/uploads/{name}"))
    }
}

/// Where an order has got to.
// `remote` makes this our own `orders::Status`, so `.into()` converts between them.
#[derive(Enum, Clone, Copy, PartialEq, Eq)]
#[graphql(name = "OrderStatus", remote = "crate::orders::Status")]
pub enum OrderStatus {
    Pending,
    Ready,
    Collected,
}
```

1. **`#[derive(SimpleObject)]`** turns a struct into a GraphQL type, one field each. Good for plain data like `Money`.
2. **`#[Object]` on an `impl`** is for types whose fields need code. Each `async fn` is a field, and its body is the resolver. `DishNode` wraps our `Dish`, so the domain type stays free of GraphQL, the way [[backend/frameworks/axum/03-designing-the-api-properly/025-versioning-1|Versioning 1]] kept it free of JSON. Field names become camelCase on their own: `portions_left` is `portionsLeft`.
3. **`ID`** is GraphQL's type for identifiers. On the wire it's always a string, `"42"`, even though ours are numbers inside, so clients never do maths on an id. `ID(self.0.id.to_string())` builds one.
4. **`#[derive(Enum)]` with `remote`** makes a GraphQL enum that converts to and from our own `orders::Status`, so `self.0.status.into()` just works. GraphQL enum values are written in capitals by convention: `PENDING`.
5. **Doc comments become the schema's descriptions**, which every GraphQL tool shows to clients. So `///` is for them ("Where an order has got to") and `//` is for us. I learned that from reading the first schema it wrote, which told clients about "Idempotency 1's key".

Then orders, users and the mutation's input and output:

```rust
pub struct OrderNode(pub Order);

#[Object(name = "Order")]
impl OrderNode {
    async fn id(&self) -> ID {
        ID(self.0.id.to_string())
    }
    async fn quantity(&self) -> i32 {
        self.0.quantity
    }
    async fn total(&self) -> Money {
        self.0.total.into()
    }
    async fn status(&self) -> OrderStatus {
        self.0.status.into()
    }
    async fn paid(&self) -> bool {
        self.0.paid
    }
    /// The dish ordered.
    // Through the request's loader: twenty orders cost one query for their dishes, not twenty.
    async fn dish(&self, ctx: &Context<'_>) -> Result<DishNode, Error> {
        let loader = ctx.data_unchecked::<DataLoader<DishLoader>>();
        match loader.load_one(self.0.dish_id).await {
            Ok(Some(dish)) => Ok(DishNode(dish)),
            Ok(None) => Err(gql(ApiError::internal(format!("order {} points at no dish", self.0.id)))),
            Err(e) => Err(gql(ApiError::internal(e))),
        }
    }
}

pub struct UserNode(pub User);

#[Object(name = "User")]
impl UserNode {
    async fn id(&self) -> ID {
        ID(self.0.id.to_string())
    }
    async fn name(&self) -> &str {
        &self.0.name
    }
    /// This user's orders, oldest first.
    // A list costs `first` times what each item asks for.
    #[graphql(complexity = "first as usize * child_complexity")]
    async fn orders(
        &self,
        ctx: &Context<'_>,
        #[graphql(default = 10, validator(minimum = 1, maximum = 50))] first: i32,
        after: Option<String>,
    ) -> Result<Connection<i64, OrderNode>, Error> {
        let after = after.as_ref().map(|cursor| number(&ID(cursor.clone()))).transpose()?;
        let filter = OrderFilter { status: None, customer_id: Some(self.0.id), after, limit: first.into() };
        let (orders, next) = ctx.data_unchecked::<OrderService>().list(&filter).await.map_err(gql)?;
        let mut page = Connection::new(after.is_some(), next.is_some());
        page.edges.extend(orders.into_iter().map(|order| Edge::new(order.id, OrderNode(order))));
        Ok(page)
    }
}

#[derive(InputObject)]
pub struct PlaceOrderInput {
    pub dish_id: ID,
    #[graphql(validator(minimum = 1, maximum = 20))]
    pub quantity: i32,
    /// A name you choose for this attempt. Send the same key again (after a timeout, say) and you get
    /// the same order back, not a second one.
    #[graphql(validator(min_length = 1, max_length = 255))]
    pub idempotency_key: String,
}

/// What placing an order returns.
// A payload, not the order itself, so it can gain fields without breaking anyone.
#[derive(SimpleObject)]
pub struct PlaceOrderPayload {
    pub order: OrderNode,
}
```

Four things to notice:

1. **`Option<String>` is nullable, everything else isn't.** `photoUrl: String` may be `null`; `name: String!` never is. The Rust type decides, so the schema can't promise a non-null field the code might leave empty.
2. **`orders` takes arguments.** `#[graphql(default = 10, validator(minimum = 1, maximum = 50))]` gives `first` a default and limits, checked before the resolver runs, like [[backend/frameworks/axum/02-the-core-backend/007-validation-1|Input Validation 1]]'s `validator`.
3. **`Connection<i64, OrderNode>`** builds the standard page shape: `edges` with `node` and `cursor`, `pageInfo` with `hasNextPage` and `endCursor`. The cursor is the order's id, the same "after this id" as [[backend/frameworks/axum/03-designing-the-api-properly/022-listing-4|Listing 4]]'s kitchen pages. (Clients must still treat it as an opaque string.)
4. **The mutation takes one `input` and returns a payload.** `placeOrder(input: PlaceOrderInput!)` can gain input fields later without breaking anyone, and `PlaceOrderPayload` can gain, say, a `checkoutUrl` next to `order`. [[backend/frameworks/axum/04-who-can-do-what/037-idempotency-1|Idempotency 1]]'s idempotency key is part of the input: GraphQL has one address for everything, so there's no route for [[backend/frameworks/axum/04-who-can-do-what/038-idempotency-2|Idempotency 2]]' middleware to sit on, and the key goes where the data goes.

## Step 3: resolvers call the same services
<!-- bite: 79153131-c2b9-4cd1-b183-8b5cae674763 -->

`src/graph/query.rs`:

```rust
use async_graphql::{Context, Error, ID, Object, connection::{Connection, CursorType, Edge}};

use super::{
    errors::{gql, number, who},
    types::{DishNode, OrderNode, PlaceOrderInput, PlaceOrderPayload, UserNode, bad_cursor},
};
use crate::{
    auth::PgAuthStore,
    http::ApiError,
    menu::{DishFilter, MenuError, MenuService},
    orders::{NewOrder, OrderService},
};

pub struct Query;

#[Object]
impl Query {
    /// The menu, a page at a time. Anyone may read it.
    #[graphql(complexity = "first as usize * child_complexity")]
    async fn menu(
        &self,
        ctx: &Context<'_>,
        #[graphql(default = 20, validator(minimum = 1, maximum = 100))] first: i32,
        after: Option<String>,
        #[graphql(validator(min_length = 1, max_length = 80))] search: Option<String>,
    ) -> Result<Connection<usize, DishNode>, Error> {
        // The cursor is the position of the last dish seen, so the page starts just after it.
        let start = match after {
            Some(cursor) => usize::decode_cursor(&cursor).map_err(|_| bad_cursor())? + 1,
            None => 0,
        };
        let filter = DishFilter {
            available: None,
            special: None,
            min_price: None,
            max_price: None,
            name_contains: search,
            sort: Vec::new(),
            limit: first.into(),
            offset: start as i64,
        };
        let (dishes, total) = ctx.data_unchecked::<MenuService>().list(&filter).await.map_err(gql)?;
        let mut page = Connection::new(start > 0, start + dishes.len() < total as usize);
        page.edges.extend(dishes.into_iter().enumerate().map(|(i, dish)| Edge::new(start + i, DishNode(dish))));
        Ok(page)
    }

    /// One dish, or `null` if there's no such dish.
    async fn dish(&self, ctx: &Context<'_>, id: ID) -> Result<Option<DishNode>, Error> {
        match ctx.data_unchecked::<MenuService>().get(number(&id)?).await {
            Ok(dish) => Ok(Some(DishNode(dish))),
            Err(MenuError::NotFound(_)) => Ok(None),
            Err(e) => Err(gql(e)),
        }
    }

    /// Whoever is logged in, or `null` for nobody.
    async fn me(&self, ctx: &Context<'_>) -> Result<Option<UserNode>, Error> {
        let Ok(who) = who(ctx) else { return Ok(None) };
        let user = ctx.data_unchecked::<PgAuthStore>().find(who.user_id).await.map_err(ApiError::internal).map_err(gql)?;
        Ok(user.map(UserNode))
    }

    /// One of your orders.
    // Someone else's is "not found", as in REST. Nullable on purpose: if it fails, only this field
    // is lost, and the rest of the answer survives.
    async fn order(&self, ctx: &Context<'_>, id: ID) -> Result<Option<OrderNode>, Error> {
        let order = ctx.data_unchecked::<OrderService>().get(number(&id)?, who(ctx)?).await.map_err(gql)?;
        Ok(Some(OrderNode(order)))
    }
}

pub struct Mutation;

#[Object]
impl Mutation {
    /// Places an order for whoever is logged in.
    // The same rules as `POST /v2/orders`: they're in the service.
    async fn place_order(&self, ctx: &Context<'_>, input: PlaceOrderInput) -> Result<PlaceOrderPayload, Error> {
        let who = who(ctx)?;
        let new = NewOrder { dish_id: number(&input.dish_id)?, quantity: input.quantity };
        let orders = ctx.data_unchecked::<OrderService>();
        let order = orders.place(new, Some(who.user_id), Some(&input.idempotency_key)).await.map_err(gql)?;
        Ok(PlaceOrderPayload { order: OrderNode(order) })
    }
}
```

Read what isn't there: no SQL, no rules. `menu` calls `MenuService::list`, cached by [[backend/frameworks/axum/05-what-real-products-need/049-caching-1|Caching 1]]. `order` calls `OrderService::get`, which hides other customers' orders as "not found" ([[backend/frameworks/axum/04-who-can-do-what/034-authorization-2|Authorization 2]]). `placeOrder` calls `OrderService::place`, with the shop hours, the guarded `UPDATE` for the last plate, and [[backend/frameworks/axum/04-who-can-do-what/037-idempotency-1|Idempotency 1]]'s database key. **GraphQL is another door into the same house.** A rule added to a service reaches both doors at once.

`ctx.data_unchecked::<MenuService>()` takes a service out of the schema's data (step 4 puts it there). "Unchecked" means "panic if it's missing", which is fine for things the schema is always built with; a test catches it the first time.

And the small helpers, `src/graph/errors.rs`:

```rust
use async_graphql::{Context, Error, ErrorExtensions, ID};
use axum::http::StatusCode;

use crate::{auth::Identity, http::ApiError};

/// Any of our errors, as GraphQL shows it: the same calm words and the same stable `code` as REST's
/// problem details. An internal error was already logged by `ApiError::internal`, and says nothing more.
pub(super) fn gql(err: impl Into<ApiError>) -> Error {
    let err: ApiError = err.into();
    Error::new(err.detail).extend_with(|_, extensions| extensions.set("code", err.code))
}

/// Who's asking, for fields that need a login.
pub(super) fn who(ctx: &Context<'_>) -> Result<Identity, Error> {
    ctx.data_opt::<Identity>().copied().ok_or_else(|| {
        gql(ApiError::new(StatusCode::UNAUTHORIZED, "unauthenticated", "Log in first", "This needs a login: send `Authorization: Bearer <token>`."))
    })
}

/// GraphQL's `ID` is always a string on the wire. Ours are numbers inside.
pub(super) fn number(id: &ID) -> Result<i64, Error> {
    id.parse().map_err(|_| gql(ApiError::new(StatusCode::BAD_REQUEST, "bad-id", "Not an id", format!("{:?} isn't one of our ids.", id.as_str()))))
}
```

`who` is how a resolver asks for a login; step 4 puts the `Identity` in each request. `number` turns an `ID` back into our number, refusing anything else with a clear `bad-id`.

## Seeing two doors, one kitchen
<!-- bite: 8300855a-488a-4b0c-83ab-cd8c009a141e -->

Resolvers look like a second API, but they call the same services as REST, so a rule added to a service reaches both doors at once.

![REST routes and GraphQL resolvers both call the same menu, order and auth services, so every rule holds through both doors](../../../images/ax-graphql-doors.svg)

## Step 4: serving it
<!-- bite: b790cf1e-a709-49c4-b5e5-910621c5d3ff -->

`src/graph/mod.rs`:

```rust
pub type MamaPutSchema = Schema<Query, Mutation, EmptySubscription>;

/// Builds the schema once, at start-up, with the services every resolver may use.
/// `introspection`: whether clients may download the schema (yes while developing; no in production).
pub fn schema(menu: MenuService, orders: OrderService, users: PgAuthStore, introspection: bool) -> MamaPutSchema {
    let builder = Schema::build(Query, Mutation, EmptySubscription)
        .data(menu)
        .data(orders)
        .data(users)
        .limit_depth(10) // no `dish { orders { dish { orders ... } } }` ten levels down
        .limit_complexity(300); // and no query that could be too much work: see `complexity` on lists
    if introspection { builder.finish() } else { builder.disable_introspection().finish() }
}

/// `POST /graphql`. POST only: no queries in URLs, and no GET that changes anything.
pub fn router<S>() -> Router<S>
where
    S: Clone + Send + Sync + 'static,
    MamaPutSchema: FromRef<S>,
    MenuService: FromRef<S>,
    Keys: FromRef<S>,
{
    Router::new().route("/graphql", post(graphql))
}

async fn graphql(
    State(schema): State<MamaPutSchema>,
    State(menu): State<MenuService>,
    who: Option<AuthUser>,
    request: GraphQLRequest,
) -> GraphQLResponse {
    let request = prepare(request.into_inner(), who.map(|AuthUser(who)| who), menu);
    schema.execute(request).await.into()
}

/// What every request carries for its resolvers: who's asking, if anyone, and its own dataloader.
pub fn prepare(request: Request, who: Option<Identity>, menu: MenuService) -> Request {
    let request = match who {
        Some(who) => request.data(who), // resolvers that need a login find it here
        None => request,
    };
    // A fresh loader for every request: what it remembers must never outlive the request.
    request.data(DataLoader::new(loaders::DishLoader(menu), tokio::spawn))
}
```

1. **The schema is built once**, at start-up, with the services as its data. `MamaPutSchema` is cheap to clone (it's an `Arc` inside), so it goes in `AppState` like everything else.
2. **`POST` only.** async-graphql can also read queries from a `GET` with the query in the URL. We don't route `GET` at all: queries in URLs end up in logs, and a `GET` must never change anything, while GraphQL mutations would happily run.
3. **`Option<AuthUser>`.** Anyone may read the menu, so a missing token isn't an error here. But a token that *was* sent must be valid: [[backend/frameworks/axum/04-who-can-do-what/032-authentication-3|Authentication 3]]'s `AuthUser` gets an `OptionalFromRequestParts` impl, in `src/auth/extract.rs`, which is how Axum 0.8 lets an extractor be optional:

```rust
/// `Option<AuthUser>`: `None` when no token was sent at all. A token that *was* sent must still be valid:
/// a bad one is a 401, never quietly treated as nobody.
impl<S> OptionalFromRequestParts<S> for AuthUser
where
    S: Send + Sync,
    Keys: FromRef<S>,
{
    type Rejection = ApiError;

    async fn from_request_parts(parts: &mut Parts, state: &S) -> Result<Option<Self>, Self::Rejection> {
        if !parts.headers.contains_key(header::AUTHORIZATION) {
            return Ok(None);
        }
        <AuthUser as FromRequestParts<S>>::from_request_parts(parts, state).await.map(Some)
    }
}
```

   No `Authorization` header: `None`. A bad one: 401, never quietly "nobody". Otherwise a client with an expired token would see the menu, then be told it isn't logged in, with no idea why.
4. **`prepare`** puts the identity and a fresh dataloader (step 5) into each request. Tests use it too, so they build requests exactly as the app does.
5. **Introspection**, a client asking the server for its whole schema, is how GraphQL tools learn what fields exist. It's on while developing and off in production, where clients use the published schema file (step 8).
6. **No playground page.** async-graphql can serve GraphiQL, a GraphQL editor that runs in the browser. Its page loads unpinned scripts from a public CDN and runs inline scripts, which [[backend/frameworks/axum/04-who-can-do-what/035-security-1|Security 1]]'s content security policy rightly forbids. Use a desktop GraphQL client against your laptop instead.

In `src/lib.rs`, next to the webhooks, outside `/v1` and `/v2`:

```rust
        // Outside the versions: GraphQL changes by adding fields and deprecating old ones (see the lesson).
        .merge(graph::router().layer(http::no_store()))
```

`no_store`, because `me` is personal. And `main` builds the schema:

```rust
    // Clients may download the GraphQL schema while we develop; in production, they use the published file.
    let introspection = std::env::var("APP_ENV").as_deref() != Ok("production");
    let graph = graph::schema(menu.clone(), orders.clone(), PgAuthStore::new(pool.clone()), introspection);
```

Try it:

```bash
curl -s localhost:8080/graphql -H 'Content-Type: application/json' \
  -d '{"query":"{ menu(first: 2) { edges { cursor node { id name price { amount } } } pageInfo { hasNextPage endCursor } } }"}'
```

```json
{"data":{"menu":{"edges":[{"cursor":"0","node":{"id":"1","name":"Jollof rice","price":{"amount":150000}}},{"cursor":"1","node":{"id":"2","name":"Beans and plantain","price":{"amount":120000}}}],"pageInfo":{"hasNextPage":true,"endCursor":"1"}}}}
```

One request, exactly the fields asked for, and `"id":"1"` is a string, as `ID` promises. The next page is `menu(first: 2, after: "1")`.


## The Rust in this lesson
<!-- bite: 8b4f3304-bc1b-490d-b2fa-6be9b2efafd6 -->

1. **`#[derive(SimpleObject)]`**, **`#[Object]`**, **`#[derive(InputObject)]`**, **`#[derive(Enum)]`**: async-graphql's macros, which turn Rust types into GraphQL types and an `impl` into resolvers.
2. **Procedural macros reading doc comments**: `///` comments are attributes the macro can read, and async-graphql copies them into the schema.
3. **`#[graphql(remote = "...")]`**: An enum that mirrors another crate's or module's enum, with conversions both ways made for you.
4. **Newtype wrappers**, `pub struct DishNode(pub Dish)`: A new type around an existing one, to give it different behaviour (here, GraphQL) without touching the original.
5. **`ctx.data_unchecked::<T>()`** and **`data_opt::<T>()`**: Values looked up by their type, the way Axum's `Extension` works.
6. **`OptionalFromRequestParts`**: Axum 0.8's way of making an extractor usable as `Option<T>`, deciding for itself what counts as "absent" and what's an error.
7. **`.transpose()`**: Turns an `Option<Result<T, E>>` into a `Result<Option<T>, E>`, so `?` can be used on an optional value that might fail to parse.

(`Arc<E>` to share a loader's error, an async `Loader` trait and the `concat!` schema path are [[backend/frameworks/axum/06-other-ways-to-talk/058-graphql-2|GraphQL 2]]' list.)

## Your project so far
<!-- bite: 9a6045d5-8fc7-4cc5-85f3-40e49e05edc5 -->

```text
mama-put/
├── Cargo.toml                    ← async-graphql (dataloader feature named here; used in GraphQL 2), async-graphql-axum
├── src/
│   ├── main.rs                   ← builds the schema; introspection off when APP_ENV=production
│   ├── lib.rs                    ← POST /graphql, outside the versions, with no_store
│   ├── graph/
│   │   ├── mod.rs                ← schema (depth and complexity limits), router, handler, prepare
│   │   ├── types.rs              ← Money, Dish, OrderStatus, Order, User, input, payload
│   │   ├── query.rs              ← Query (menu, dish, me, order) and Mutation (placeOrder)
│   │   └── errors.rs             ← gql (REST's words and codes), who, number
│   └── auth/extract.rs           ← Option<AuthUser>: no token is nobody; a bad token is a 401
```

Only the new or changed files are shown. The loader, `MenuService::many`, the published schema file and the GraphQL tests are [[backend/frameworks/axum/06-other-ways-to-talk/058-graphql-2|GraphQL 2]]' tree.

## Common mistakes
<!-- bite: 24af3baa-f706-4e66-9c3d-fd7fee492b8e -->

1. **Rules in resolvers.** Two doors, two copies of a rule, and one day they disagree. Resolvers call services.
2. **Non-null fields that can fail.** One failure nulls the parent, and can take the whole answer with it. Make them nullable.
3. **Raw error messages to clients.** They can show internal details. Go through `ApiError`.
4. **A bad token treated as nobody.** The client can't tell why it's suddenly logged out. A bad token is a 401.
5. **Introspection and a playground in production.** Both are for developers. Publish the schema file instead (next part).
6. **Notes for yourself in doc comments.** They're the public descriptions. Use `//` for notes.

(No-dataloader, shared-loader, position-matching and missing-limit mistakes are [[backend/frameworks/axum/06-other-ways-to-talk/058-graphql-2|GraphQL 2]]'.)

## Check your understanding
<!-- bite: ac541f9d-b3a5-453e-93a2-c8eee7a8397b -->

Try each one before you open the answer. (The dataloader, nullable-field, complexity and schema-file questions are [[backend/frameworks/axum/06-other-ways-to-talk/058-graphql-2|GraphQL 2]]' quiz now.)

1. <!-- q: open id="b9150e0c" -->
   What does GraphQL do better than REST, and what does it make harder?

   <details><summary>Answer</summary>

   A client can get many related things, shaped its own way, in one request, with exactly the fields it needs. It makes HTTP caching mostly useless, errors come back as 200 so monitoring must read bodies, and clients can ask for expensive combinations, so limits are needed.

   </details>

2. <!-- q: open id="067d6d6d" -->
   Why does Mama Put keep REST and add GraphQL, instead of replacing one with the other?

   <details><summary>Answer</summary>

   Each is better at different things: REST for the cached public menu, webhooks, uploads and simple integrations; GraphQL for app screens that need many related things. Both call the same services, so having two costs little.

   </details>

3. <!-- q: open id="b59fb8e7" -->
   Where do the rules for placing an order live, and why does that matter with two doors?

   <details><summary>Answer</summary>

   In the services: `OrderService::place` checks the shop hours, the dish, the quantity, and takes plates with the guarded `UPDATE`. Both REST and GraphQL call it, so a rule can't be in one door and missing from the other.

   </details>

4. <!-- q: mcq id="237a422e" -->
   A client sends an expired token with a menu query, which anyone may read without logging in. What happens?

   - [ ] The menu answers as if nobody was logged in, because the menu is public
   - [x] The request is refused with a 401 before GraphQL runs, because a token that was sent must be valid
   - [ ] The menu answers, with an `unauthenticated` error only on the `me` field

   <details><summary>Answer</summary>

   A 401 before GraphQL runs. `Option<AuthUser>` means "no header is nobody", never "a bad header is nobody": otherwise a client with an expired token would see the menu and then be told it isn't logged in, with no idea why.

   </details>

5. <!-- q: mcq id="5578eac5" -->
   A client asks `dish(id: "abc")`. What happens, and where?

   - [x] `number()` refuses it as `bad-id` before any service is called, because GraphQL `ID` values are strings but ours are numbers inside
   - [ ] The menu service looks up dish "abc" and answers `dish-not-found`
   - [ ] GraphQL itself refuses the query, because an `ID` must parse as a number

   <details><summary>Answer</summary>

   `bad-id`, from `number()` in the resolver, before the service runs. The `ID` arrives as the string `"abc"`; turning it back into our number is the resolver's job, and anything that isn't a number is refused there.

   </details>

## Practice
<!-- bite: 06a201d9-e0ec-4b1d-9c99-7849e5459f6b -->

1. Run the menu curl from step 4, then ask for the next page with the cursor it gave back. Check that only the fields asked for come back, and that `"id"` is a string.
2. Write a test through the whole app: no token answers the menu, and a made-up token gets a 401, the way step 4's `Option<AuthUser>` promises.
3. Add a search test: `menu(search: "rice")` through `POST /graphql` answers only dishes whose name contains "rice".

**Done when** the step 4 curl answers exactly the fields asked for, with string ids and a cursor for page two; a missing token still reads the menu while a bad one gets a 401; and `placeOrder` through GraphQL places by the same service rules as REST.

## Before moving on
<!-- bite: 8a4adcac-6bfd-4c80-87d3-a97b38e27d8a -->

The schema is built from Rust types, the resolvers call the same services as REST, and `POST /graphql` answers the phone team's screen in one request. But `Order.dish` as written would ask the menu service once per order, and nothing yet stops a client asking for a hundred of everything at every level.

**Next:** [[backend/frameworks/axum/06-other-ways-to-talk/058-graphql-2|GraphQL 2: N+1, Errors and Limits]]. The dataloader, errors with REST's codes at 200, depth and complexity limits, the published schema file, and the tests.

## Related
<!-- bite: be394340-8f66-4af7-93c8-0bb0c071c2d2 -->

- [[backend/frameworks/axum/05-what-real-products-need/056-websockets-2|Previous: WebSockets 2]]
- [[backend/frameworks/axum/06-other-ways-to-talk/058-graphql-2|Next: GraphQL 2: N+1, Errors and Limits]]
- [[backend/frameworks/axum/04-who-can-do-what/037-idempotency-1|Idempotency 1]] — why the key travels inside the mutation input

## About this lesson
<!-- bite: e9caf483-877a-4372-960f-6790acb59865 -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, "What GraphQL is" bite, picture, tagged quiz split from part 2, stale "lesson N" mentions now named links, `**Next:**` and Previous hand-offs, About corrected) without running the code again.
- **Level:** Advanced. Lesson 57, part 1 of 2 on GraphQL, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8 and async-graphql 7.2. Covers when GraphQL helps and what it costs, code-first types with `SimpleObject`, `Object`, `Enum` with `remote` and `InputObject`, doc comments as public descriptions, connections, an input and payload for mutations with the idempotency key inside, resolvers that call the same services as REST, and serving on `POST` only with an optional `AuthUser`, no playground and introspection off in production.
- **Written:** split from the old lesson *GraphQL* on 2026-12-10 into 2 parts; this is part 1. Brought to the standard on 2026-12-12.

