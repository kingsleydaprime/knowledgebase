---
id: 586d91d6-0076-4bff-b8a9-4b32a26e3855
---

# GraphQL 1: A Schema on the Same Services

**GraphQL is a way of building an API where the server publishes one typed description of all its data, and each client sends a query saying exactly which pieces it wants, in the shape it wants them.**

## Before you start
<!-- bite: a3aa71ae-d55e-4a61-aae6-416a5a1dce95 -->

You should have:

1. The finished app from [[backend/frameworks/net-http/05-what-real-products-need/052-websockets-2|WebSockets 2]] — REST for everyone, services holding every rule underneath. GraphQL here sits *beside* REST, on those same services, so everything you built is reused.
2. [[backend/frameworks/net-http/03-designing-the-api-properly/024-api-docs-1|API Docs with OpenAPI 1]], where oapi-codegen wrote Go types from a spec: gqlgen does the same job for GraphQL.
3. The REST answer to "only the fields I need" from [[backend/frameworks/net-http/03-designing-the-api-properly/017-listing-1|Listing 1]] — GraphQL is the stronger form of the same idea.

After this lesson you will be able to:

1. Read and write a GraphQL schema: types, queries, mutations, inputs, enums, nullability and connections.
2. Generate a type-safe GraphQL server with gqlgen, bound to the domain types you already have — and know the one binding trap that leaks a private field.
3. Write resolvers that call the same services as REST, so the rules and permissions can't drift, with field-level permissions, caps on lists and the idempotency key as an input field.
4. Serve it at `POST /graphql` beside REST, with the playground and introspection outside production only.

## What GraphQL is
<!-- bite: f74b8dc1-6601-4051-a462-615532acd31c -->

The phone team's order screen needs the order, its dish and the customer's last three orders. With REST that's six or seven round trips on a 3G connection in a market, each waiting for the last, each carrying fields the screen never shows. What if the screen could ask for all of it, in one go, in exactly its own shape? **One request, one endpoint, and the answer has exactly the fields asked for, no more and no fewer.** REST says "here are the resources, take what each URL gives you". GraphQL says "here's everything I have; ask for what you need".

This is part 1 of 2. Here we write the schema, generate the server with gqlgen, and write thin resolvers over the same services. Part 2 fixes the N+1 problem the schema creates, turns errors into GraphQL errors, and teaches the server to refuse queries that ask for too much.

## What to install
<!-- bite: 685c3536-72dd-40d2-bedb-1311a7560887 -->

Nothing outside Go. GraphQL is a language and some libraries; there's no separate server program to run. In the `mama-put` folder:

```bash
go get -tool github.com/99designs/gqlgen@latest
go get github.com/vikstrous/dataloadgen@latest
```

1. **gqlgen** is the most used GraphQL server for Go. It's a **code generator**: you write the schema, it writes the Go that reads queries, checks them and calls your functions. `go get -tool` records it in `go.mod` at an exact version, the same way [[backend/frameworks/net-http/03-designing-the-api-properly/024-api-docs-1|API Docs with OpenAPI 1]] added oapi-codegen, so everyone runs `go tool gqlgen` and gets the same generated code.
2. **dataloadgen** batches database lookups (step 5). It's the dataloader gqlgen's own documentation recommends.

For syntax colours in your editor, install a GraphQL extension (VS Code has an official one, "GraphQL: Language Feature Support").

## Where we stopped
<!-- bite: 7e9085bc-1eab-4b4b-ad9a-6538846cd05e -->

The new phone app's order screen shows the order, its dish (name, photo, price), and the customer's last three orders underneath. With REST, that's:

1. `GET /v2/orders/42`
2. `GET /v2/menu/1` for the dish
3. `GET /v2/me`
4. `GET /v2/orders?limit=3`, then a `GET /v2/menu/{id}` for each of those dishes.

Six or seven round trips on a 3G connection in a market, each one waiting for the last. And each response carries fields the screen doesn't show. [[backend/frameworks/net-http/03-designing-the-api-properly/017-listing-1|Listing 1]]'s `fields=` helps with the extra fields; it can't help with the round trips.

The phone team asks: can we ask for all of it, in one go?

## Think of it like this
<!-- bite: 0b4b7a98-caa4-4f41-9a3d-2fd795418dcc -->

At a REST restaurant, the menu has set plates. Plate 1: rice, stew, chicken. Plate 2: beans, plantain. If you want rice *and* plantain, you order two plates and leave half of each.

At a GraphQL restaurant, you write your own order on a slip: "rice, plantain, one piece of chicken, and the drinks list". The kitchen knows everything it can make, and sends exactly that, on one tray.

**Where the picture stops working.** A greedy customer could write "every dish, and for each dish, every customer who ordered it, and for each customer, every dish *they* ordered..." on one slip. A real kitchen would laugh. Our server has to be taught to refuse slips like that.

## Terms used in this lesson
<!-- bite: 1aacdd20-2567-400b-b538-7e92c65f70bb -->

1. **Schema**: This is the typed description of everything the API offers, written in GraphQL's own language, SDL (the schema definition language).
2. **Type**: This is a shape, like `Dish` with fields `id`, `name` and `price`.
3. **Query**: This is a read. The client sends a query document listing the fields it wants.
4. **Mutation**: This is a write, like `placeOrder`.
5. **Resolver**: This is the function that works out the value of one field. The server calls resolvers to build the answer.
6. **Binding**: This is gqlgen's word for "this GraphQL type is this Go type". A bound field with the same name as a struct field is read straight from the struct, with no resolver.
7. **N+1 problem**: This is when fetching a list of N things runs 1 query for the list and then N more queries, one per item, for something each item needs.
8. **Dataloader**: This is a small helper that collects all the "load dish 1", "load dish 4", "load dish 1" calls made in the same moment and turns them into one batched query.
9. **Connection**: This is GraphQL's usual shape for a paginated list: `edges`, each with a `node` and a `cursor`, plus `pageInfo`.
10. **Complexity**: This is a number gqlgen works out for each query before running it, roughly "how much work could this be?". Queries over a limit are refused.

## Step 1: the schema
<!-- bite: 48f93c4c-8b89-4e69-b84a-65c2773d16c1 -->

`internal/graph/schema.graphqls` (gqlgen's convention is the `.graphqls` ending, with an `s` for schema):

```graphql
scalar Time

type Query {
  menu(first: Int! = 20, after: String, search: String): DishConnection!
  dish(id: ID!): Dish
  me: User
  order(id: ID!): Order
}

type Mutation {
  placeOrder(input: PlaceOrderInput!): PlaceOrderPayload!
}

type Money {
  amount: Int! # in kobo
  currency: String!
}

type Dish {
  id: ID!
  name: String!
  price: Money!
  available: Boolean!
  special: Boolean!
  description: String!
  thumbnailUrl: String
  portionsLeft: Int # staff only; null for everyone else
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
  paidAt: Time
  createdAt: Time!
}

type User {
  id: ID!
  name: String!
  orders(first: Int! = 10, after: String): OrderConnection!
}

type PageInfo {
  hasNextPage: Boolean!
  endCursor: String
}

type DishConnection {
  edges: [DishEdge!]!
  pageInfo: PageInfo!
}

type DishEdge {
  cursor: String!
  node: Dish!
}

type OrderConnection {
  edges: [OrderEdge!]!
  pageInfo: PageInfo!
}

type OrderEdge {
  cursor: String!
  node: Order!
}

input PlaceOrderInput {
  dishId: ID!
  quantity: Int!
  idempotencyKey: String!
}

type PlaceOrderPayload {
  order: Order!
}
```

## Step 1: reading it
<!-- bite: fb09618a-0f50-45e6-847c-c6c029573f0c -->

1. **`!` means "never null".** `name: String!` always has a value. `thumbnailUrl: String` may be `null`. Be careful with `!`: if a resolver fails for a non-null field, GraphQL can't put `null` there, so it nulls the *parent* object instead, and that can blank out a large part of the answer. Mark fields `!` only when they truly can't be missing.
2. **Arguments can have defaults**: `first: Int! = 20`. Because of the default, a client can leave `first` out, but the resolver always gets a number.
3. **`input` types** are for arguments. A mutation takes one `input` object, so it can gain fields later without breaking anyone.
4. **Mutations return a payload type**, not the order directly, for the same reason: next year `PlaceOrderPayload` can gain a `checkoutUrl` without changing anything existing.
5. **`enum`** is a fixed set of words. GraphQL enums are written in capitals by convention, so `PENDING` here is our `"pending"`.
6. **`scalar Time`** declares a type GraphQL doesn't have built in. gqlgen knows this one, and maps it to Go's `time.Time`, sent as RFC 3339 text.
7. **`ID`** is GraphQL's type for identifiers. On the wire it's always a string (`"42"`), even when it's a number underneath, so clients never do maths on it.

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

## Step 2: telling gqlgen about our types
<!-- bite: 51f2bdb2-f8f9-46a0-a332-830a1f52452b -->

gqlgen reads the schema and writes Go. Left alone, it would invent a new Go struct for every GraphQL type: a `model.Dish` next to our `menu.Dish`, and we'd copy between them all day. Instead we **bind** the GraphQL types to the domain types we already have. `gqlgen.yml`, at the root of the module:

```yaml
schema:
  - internal/graph/schema.graphqls

exec:
  filename: internal/graph/generated.go
  package: graph

model:
  filename: internal/graph/model/models_gen.go
  package: model

resolver:
  layout: follow-schema
  dir: internal/graph
  package: graph
  filename_template: "{name}.resolvers.go"

models:
  ID:
    model: mamaput/internal/graph/scalar.ID # our int64 IDs, written as strings
  Dish:
    model: mamaput/internal/menu.Dish
    fields:
      portionsLeft:
        resolver: true # staff only: never read straight off the struct
  Order:
    model: mamaput/internal/orders.Order
  User:
    model: mamaput/internal/auth.User
  OrderStatus:
    model: mamaput/internal/orders.Status
    enum_values:
      PENDING:
        value: mamaput/internal/orders.StatusPending
      READY:
        value: mamaput/internal/orders.StatusReady
      COLLECTED:
        value: mamaput/internal/orders.StatusCollected
```

Then generate:

```bash
go tool gqlgen generate
```

and it writes three things:

1. **`internal/graph/generated.go`**: about 4,500 lines that parse queries, check them against the schema, and call resolvers. Never edit it; it's rewritten every time.
2. **`internal/graph/model/models_gen.go`**: Go structs for the GraphQL types we *didn't* bind: `Money`, `PageInfo`, the connections and edges, `PlaceOrderInput`, `PlaceOrderPayload`.
3. **`internal/graph/schema.resolvers.go`**: one empty function for every field that needs code, each with a `panic("not implemented")` inside. This one is yours. When you change the schema and generate again, gqlgen **keeps your function bodies** and adds stubs for the new fields.

Put `//go:generate go tool gqlgen generate` at the top of `internal/graph/resolver.go`, so `go generate ./...` regenerates GraphQL and [[backend/frameworks/net-http/03-designing-the-api-properly/024-api-docs-1|API Docs with OpenAPI 1]]'s types together.

## Step 2: binding, field by field
<!-- bite: 0ba2c6c1-5cc1-4b7d-a39e-43dec90e203b -->

For each field of a bound type, gqlgen looks for a struct field or method with the same name (ignoring case). Look at `Dish`:

1. `name`, `available`, `special`, `description`: found on `menu.Dish`, same names, same types. **Read straight from the struct; no code to write.**
2. `price`: `menu.Dish` has `Price money.Kobo`, but the schema says `Money` (an object with `amount` and `currency`). The types don't match, so gqlgen asks for a **resolver**: `Price(ctx, obj *menu.Dish) (*model.Money, error)`.
3. `thumbnailUrl`: no such field (ours is `PhotoThumb`), so a resolver.
4. `id`: `ID int64`, through our own `ID` scalar (below).

The same goes for `Order`: `quantity`, `status`, `paidAt` and `createdAt` bind straight on; `dish` and `total` need resolvers. And the `enum_values` lines bind `OrderStatus` to our own `orders.Status` constants, so `PENDING` arrives in Go as `orders.StatusPending`, with no `strings.ToUpper` anywhere.

Now the line with the comment. The first time I generated this schema without it, gqlgen found `PortionsLeft int` on `menu.Dish`, saw the types matched, and bound it **straight to the struct**. No resolver. Every customer could read how many plates were left of everything, which [[backend/frameworks/net-http/04-who-can-do-what/030-authorization-2|Authorization 2]] hid from them on purpose.

That's the trap of automatic binding: **gqlgen binds by name, not by permission.** `resolver: true` forces a resolver for that one field, so the permission check has somewhere to live. Any field whose answer depends on who's asking needs it.

The flip side is reassuring. `auth.User` has `Email` and `PasswordHash` on it. Neither is in the schema, so neither can ever be sent: **the schema is the allow-list.** A field that isn't written in the schema doesn't exist as far as any client can tell, whatever the Go struct holds. (Compare REST in Go, where a struct with the wrong `json` tags sends everything. That's why [[backend/frameworks/net-http/03-designing-the-api-properly/022-versioning-1|Versioning 1]] made separate wire types.)

## Seeing the binding
<!-- bite: 2b3581c8-0e30-49a3-82c3-86439d18006d -->

![gqlgen reads name, available, special and description straight off menu.Dish; price (a Money object, not kobo) and thumbnailUrl (our field is PhotoThumb) need resolvers; portionsLeft matches the struct but resolver: true forces a resolver so the staff check has somewhere to live; PasswordHash sits on auth.User but is not in the schema, so it can never be sent](../../../images/nh-binding.svg)

## Step 2: an ID that's an int64 inside, a string outside
<!-- bite: e292d8c0-18df-46aa-9545-23e8c5d99c04 -->

Our IDs are `int64`. GraphQL's `ID` is a string on the wire. gqlgen's own `graphql.Int64` would bind them, but it writes them as JSON *numbers* (`"id": 1`), which breaks the `ID` promise. So we write our own scalar. `internal/graph/scalar/id.go`:

```go
// Package scalar maps GraphQL's ID to our int64 IDs.
package scalar

import (
	"encoding/json"
	"io"
	"strconv"

	"github.com/99designs/gqlgen/graphql"

	"mamaput/internal/apperr"
)

var ErrBadID = apperr.New(apperr.Invalid, "bad-id", "IDs are whole numbers, like \"42\".")

// MarshalID writes an ID the way GraphQL expects: as a string.
func MarshalID(id int64) graphql.Marshaler {
	return graphql.WriterFunc(func(w io.Writer) {
		io.WriteString(w, strconv.Quote(strconv.FormatInt(id, 10)))
	})
}

// UnmarshalID accepts "42" or 42, and refuses anything else.
func UnmarshalID(v any) (int64, error) {
	var s string
	switch v := v.(type) {
	case string:
		s = v
	case json.Number:
		s = v.String()
	case int64:
		s = strconv.FormatInt(v, 10)
	case int:
		s = strconv.Itoa(v)
	default:
		return 0, ErrBadID
	}
	id, err := strconv.ParseInt(s, 10, 64)
	if err != nil || id < 1 {
		return 0, ErrBadID
	}
	return id, nil
}
```

`model: mamaput/internal/graph/scalar.ID` in the config means "a package with functions called `MarshalID` and `UnmarshalID`". gqlgen finds them by name and uses them for every `ID` in the schema. Now `dish(id: ID!)` arrives in our resolver as an `int64`, already checked, and `dish(id: "abc")` is answered with `bad-id` before any resolver runs. It's [[backend/frameworks/net-http/02-the-core-backend/008-validation-2|Input Validation 2]]'s `PathID`, for GraphQL.

## Step 3: resolvers call the same services
<!-- bite: 8f66afba-cdee-414d-9920-ab1f56ce154b -->

First, the struct every resolver hangs off. `internal/graph/resolver.go`:

```go
// Package graph serves the GraphQL API. Resolvers are thin: every rule lives in the services.
package graph

//go:generate go tool gqlgen generate

import (
	"context"

	"mamaput/internal/auth"
	"mamaput/internal/menu"
	"mamaput/internal/orders"
)

// The services GraphQL needs, declared here by their user (Wiring Dependencies).
type Menu interface {
	List(ctx context.Context, q menu.ListQuery) (menu.Page, error)
	Many(ctx context.Context, ids []int64) ([]menu.Dish, error)
}

type Orders interface {
	Get(ctx context.Context, actor auth.Identity, id int64) (orders.Order, error)
	List(ctx context.Context, actor auth.Identity, q orders.ListQuery) ([]orders.Order, error)
	Place(ctx context.Context, customerID *int64, in orders.NewOrder) (orders.Order, error)
}

type Users interface {
	Me(ctx context.Context, id auth.Identity) (auth.User, error)
}

// Resolver holds what every resolver needs. The fields can't be called Menu or
// Orders: gqlgen's resolvers have methods with those names, which would hide them.
type Resolver struct {
	MenuService  Menu
	OrderService Orders
	UserService  Users
}
```

The same pattern as [[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]]: the `graph` package says what it needs, as interfaces, and `run` hands it the real services. The comment on the field names is from experience: gqlgen makes a `queryResolver` type that embeds `*Resolver` and has a method called `Menu` (for the `menu` query). If the struct also had a field called `Menu`, the method would hide it, and `r.Menu.List` would fail to compile with a confusing message.

`Many` is new: the menu service passes it straight to a new store method, one query for many dishes:

```go
func (s *PostgresStore) FindMany(ctx context.Context, ids []int64) ([]Dish, error) {
	rows, err := s.pool.Query(ctx, "SELECT "+dishColumns+" FROM dishes WHERE id = ANY($1)", ids)
	if err != nil {
		return nil, err
	}
	return pgx.CollectRows(rows, scanDishRow)
}
```

pgx sends a Go `[]int64` as a Postgres `bigint[]`, and `= ANY($1)` means "id is any of these". One placeholder, however many IDs, so it's still safe from SQL injection ([[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]]).

Now the resolvers. `internal/graph/schema.resolvers.go` (the parts we write; gqlgen wrote the function headers):

```go
func (r *queryResolver) Menu(ctx context.Context, first int, after *string, search *string) (*model.DishConnection, error) {
	offset, err := offsetFrom(after)
	if err != nil {
		return nil, err
	}
	q := menu.ListQuery{OnlyAvailable: true, Limit: clamp(first, 1, 50), Offset: offset}
	if search != nil {
		q.Search = *search
	}
	page, err := r.MenuService.List(ctx, q)
	if err != nil {
		return nil, err
	}
	conn := &model.DishConnection{PageInfo: &model.PageInfo{}}
	for i := range page.Dishes {
		conn.Edges = append(conn.Edges, &model.DishEdge{
			Cursor: offsetCursor(offset + i + 1),
			Node:   &page.Dishes[i],
		})
	}
	if n := len(conn.Edges); n > 0 {
		conn.PageInfo.EndCursor = &conn.Edges[n-1].Cursor
		conn.PageInfo.HasNextPage = offset+n < page.Total
	}
	return conn, nil
}

func (r *queryResolver) Dish(ctx context.Context, id int64) (*menu.Dish, error) {
	return loadDish(ctx, id)
}

func (r *queryResolver) Me(ctx context.Context) (*auth.User, error) {
	who, ok := auth.IdentityFrom(ctx)
	if !ok {
		return nil, nil // nobody logged in: me is null
	}
	u, err := r.UserService.Me(ctx, who)
	if err != nil {
		return nil, err
	}
	return &u, nil
}

func (r *queryResolver) Order(ctx context.Context, id int64) (*orders.Order, error) {
	who, err := auth.Current(ctx)
	if err != nil {
		return nil, err
	}
	o, err := r.OrderService.Get(ctx, who, id)
	if err != nil {
		return nil, err
	}
	return &o, nil
}

func (r *mutationResolver) PlaceOrder(ctx context.Context, input model.PlaceOrderInput) (*model.PlaceOrderPayload, error) {
	who, err := auth.Current(ctx)
	if err != nil {
		return nil, err
	}
	key := strings.TrimSpace(input.IdempotencyKey)
	if len(key) < 8 || len(key) > 100 {
		return nil, errBadKey
	}
	o, err := r.OrderService.Place(ctx, &who.UserID, orders.NewOrder{
		DishID:         input.DishID,
		Quantity:       input.Quantity,
		IdempotencyKey: key,
	})
	if err != nil {
		return nil, err
	}
	return &model.PlaceOrderPayload{Order: &o}, nil
}

func (r *dishResolver) Price(ctx context.Context, obj *menu.Dish) (*model.Money, error) {
	return naira(obj.Price), nil
}

func (r *dishResolver) ThumbnailURL(ctx context.Context, obj *menu.Dish) (*string, error) {
	if obj.PhotoThumb == "" {
		return nil, nil
	}
	url := "/photos/" + obj.PhotoThumb
	return &url, nil
}

func (r *dishResolver) PortionsLeft(ctx context.Context, obj *menu.Dish) (*int, error) {
	who, ok := auth.IdentityFrom(ctx)
	if !ok || !auth.Can(who, auth.MenuWrite, auth.Resource{}) {
		return nil, nil // not staff: the field is null, not an error
	}
	return &obj.PortionsLeft, nil
}

func (r *orderResolver) Dish(ctx context.Context, obj *orders.Order) (*menu.Dish, error) {
	return loadDish(ctx, obj.DishID)
}

func (r *orderResolver) Total(ctx context.Context, obj *orders.Order) (*model.Money, error) {
	return naira(obj.Total), nil
}

func (r *userResolver) Orders(ctx context.Context, obj *auth.User, first int, after *string) (*model.OrderConnection, error) {
	who, err := auth.Current(ctx)
	if err != nil {
		return nil, err
	}
	q := orders.ListQuery{Limit: clamp(first, 1, 50)}
	if after != nil {
		c, err := decodeOrderCursor(*after)
		if err != nil {
			return nil, err
		}
		q.After = &c
	}
	list, err := r.OrderService.List(ctx, who, q) // the service scopes a customer to their own orders
	if err != nil {
		return nil, err
	}
	return orderConnection(list, q.Limit), nil
}
```

Every resolver gets a `context.Context` first. That's the **same request context** that came through our middleware, so `auth.IdentityFrom(ctx)` finds what [[backend/frameworks/net-http/04-who-can-do-what/028-authentication-3|Authentication 3]]'s `Authenticate` put there, `httpx.LoggerFrom(ctx)` finds the request's logger, and a client hanging up cancels the database queries underneath. Nothing new to learn; it's the context we've been passing to every database query since [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]].

The thing to notice is what *isn't* here. No SQL. No permission rules. No "20 plates maximum". `PlaceOrder` calls `r.OrderService.Place`, the same function the REST handler calls, so it gets the same quantity rules ([[backend/frameworks/net-http/02-the-core-backend/007-validation-1|Input Validation 1]]), the same last-plate transaction ([[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]), and the same idempotency constraint in the database ([[backend/frameworks/net-http/04-who-can-do-what/033-idempotency-1|Idempotency 1]]). `Order` calls `Get(ctx, who, id)`, so Ada asking for Bayo's order gets `order-not-found`, exactly as in REST ([[backend/frameworks/net-http/04-who-can-do-what/030-authorization-2|Authorization 2]]). That's why [[backend/frameworks/net-http/02-the-core-backend/005-structuring-a-go-service|Structuring a Go Service]] put rules in the service, and why [[backend/frameworks/net-http/04-who-can-do-what/029-authorization-1|Authorization 1]] made services take the actor. **A second API on top of the same services is a few hundred lines. A second API with its own copy of the rules is a second set of bugs.**

## Seeing two doors, one kitchen
<!-- bite: 163a0180-2f1a-4b7f-b458-ab821ba1fc08 -->

![REST's routes and GraphQL's resolvers are both thin, and both call the same menu, orders and auth services, so every rule — the 20-plate limit, ownership, paid before ready — holds in both](../../../images/nh-graphql-doors.svg)

## Step 3: the GraphQL-shaped decisions
<!-- bite: fb2b5652-61b3-4027-bd87-46da0c7cef04 -->

1. **Optional login.** `me` returns `null` when nobody's logged in, but `order` needs a login (`auth.Current` gives `login-required`). One request can mix public fields (`menu`) and private ones (`me`), so each resolver decides, not a middleware in front of the whole endpoint. [[backend/frameworks/net-http/04-who-can-do-what/028-authentication-3|Authentication 3]]'s `Authenticate` already reads a token *if there is one*, so that's all we need in front.
2. **Field-level permissions.** `portionsLeft` returns `nil` unless the caller is staff. In REST, [[backend/frameworks/net-http/04-who-can-do-what/030-authorization-2|Authorization 2]] did this in the presenter; here the field's resolver *is* the presenter. That's why the field is `Int`, not `Int!`: `null` has to be a legal answer.
3. **Limits on lists.** `clamp(first, 1, 50)`. A client asking for `menu(first: 1000000)` gets 50. Every list argument in a GraphQL API needs a cap.
4. **Idempotency arrives as a field of the input**, not a header. GraphQL clients usually can't set a header per mutation easily, and it puts the key in the schema where everyone can see it's required. [[backend/frameworks/net-http/04-who-can-do-what/033-idempotency-1|Idempotency 1]]'s unique `(customer_id, idempotency_key)` constraint does the work: a retry with the same key gets the original order back. ([[backend/frameworks/net-http/04-who-can-do-what/034-idempotency-2|Idempotency 2]]'s middleware isn't in front of `/graphql`, so its "same key, different body" check doesn't run here. The store still promises one order per key, and that's the promise that matters for money.)
5. **Pointers mean "maybe absent".** `after *string` is `nil` when the client didn't send it, and a resolver returns `*menu.Dish` so `nil` can mean `null`.

The small helpers (`naira`, `clamp`, the cursors, and `orderConnection`, which uses [[backend/frameworks/net-http/03-designing-the-api-properly/019-listing-3|Listing 3]]'s "fetch one more than the page" trick to set `hasNextPage`) live in `internal/graph/helpers.go`. The menu's cursor is honest about what it is: [[backend/frameworks/net-http/03-designing-the-api-properly/018-listing-2|Listing 2]] pages the menu by offset, so the cursor is an offset, base64-encoded so clients treat it as an opaque string and we can change it later.

## Step 4: serving it
<!-- bite: d35ce641-f170-4c61-96a4-aa8cd0bf0060 -->

`internal/graph/server.go`:

```go
package graph

import (
	"log/slog"
	"net/http"

	"github.com/99designs/gqlgen/graphql/handler"
	"github.com/99designs/gqlgen/graphql/handler/extension"
	"github.com/99designs/gqlgen/graphql/handler/transport"
	"github.com/99designs/gqlgen/graphql/playground"
)

type Options struct {
	Production bool
	MaxCost    int // the most work one query may ask for
}

// Register adds POST /graphql (and, outside production, a playground at GET /graphql).
func Register(mux *http.ServeMux, r *Resolver, log *slog.Logger, opt Options) {
	srv := handler.New(NewExecutableSchema(Config{Resolvers: r, Complexity: costs()}))
	srv.AddTransport(transport.POST{})
	srv.SetErrorPresenter(presentError(log))
	srv.SetRecoverFunc(recoverPanic(log))
	srv.Use(extension.FixedComplexityLimit(opt.MaxCost))
	if !opt.Production {
		srv.Use(extension.Introspection{})
		mux.Handle("GET /graphql", playground.Handler("Mama Put", "/graphql"))
	}

	mux.Handle("POST /graphql", http.MaxBytesHandler(WithLoaders(r.MenuService, srv), 64<<10))
}
```

Line by line:

1. **`handler.New(...)`** makes the gqlgen server, which is an ordinary `http.Handler`. `NewExecutableSchema` and `Config` were generated in step 2. (You'll see `handler.NewDefaultServer` in older tutorials. It's deprecated, because it switches on every transport and extension whether you want them or not. `New` starts with nothing, and we add what we choose.)
2. **`transport.POST{}`**: accept queries as a JSON body on POST. That's all the phone app needs. No GET queries, no WebSockets, no file uploads: every transport you don't add is one less thing to secure.
3. **The error presenter and recover function** are step 6.
4. **`FixedComplexityLimit`** is step 7.
5. **`extension.Introspection{}`**: introspection lets a client download the whole schema, which is how the playground and editor tools know what fields exist. With `handler.New` it's **off** unless added, so we add it only outside production. The playground at `GET /graphql` is a web page where you can type queries and see the schema; also not in production.
6. **`http.MaxBytesHandler(..., 64<<10)`**: the standard library's way to cap a body's size, the same idea as [[backend/frameworks/net-http/02-the-core-backend/008-validation-2|Input Validation 2]]'s `MaxBytesReader`. No phone screen's query is anywhere near 64 KB.
7. **`WithLoaders`** gives every request its own dataloaders: step 5.

In `app.New`, on the `api` mux, next to REST:

```go
graph.Register(api, &graph.Resolver{
	MenuService:  d.Menu,
	OrderService: d.Orders,
	UserService:  d.Users,
}, d.Logger, graph.Options{Production: d.Production, MaxCost: 300})
```

Because it's on `api`, `/graphql` gets the whole chain we built for REST: request IDs, logging, panic recovery, security headers, CORS, the rate limit and `Authenticate`. Not under `/v1` or `/v2`: step 8 explains why GraphQL doesn't version that way.

## Step 4: trying it
<!-- bite: c1dffb91-4f8c-4be9-bf6b-b1a7c339ed06 -->

Try it. Start the API, open `http://localhost:8080/graphql` in a browser, and type the `OrderScreen` query from step 1 into the playground (put a token in its headers panel as `{"Authorization": "Bearer ..."}`). Or from the terminal:

```bash
curl -s localhost:8080/graphql -H 'Content-Type: application/json' \
  -d '{"query":"{ menu(first: 2) { edges { node { id name price { amount } } } } }"}'
```

```json
{"data":{"menu":{"edges":[{"node":{"id":"1","name":"Jollof rice","price":{"amount":150000}}},{"node":{"id":"2","name":"Ofada stew","price":{"amount":200000}}}]}}}
```

Okay!!!!! One request, exactly the fields asked for, and `"id":"1"` is a string, as `ID` promises.

## The Go in this lesson
<!-- bite: 35723233-9dd0-456f-925b-938c2da83185 -->

1. **`go get -tool` and `go tool gqlgen generate`**: the generator is recorded in `go.mod` at an exact version and run through `go tool`, so everyone generates the same code.
2. **Binding a GraphQL type to a Go struct**: fields with matching names and types are read straight from the struct; the rest get a resolver, and `resolver: true` in `gqlgen.yml` forces one where matching by name would be wrong.
3. **A custom scalar as two functions**: `MarshalID(int64) graphql.Marshaler` and `UnmarshalID(any) (int64, error)`, found by name; a type switch, `switch v := v.(type)`, handles the string or `json.Number` an ID can arrive as.
4. **An embedded pointer, `type queryResolver struct{ *Resolver }`**: `queryResolver` gets all of `Resolver`'s fields and methods as its own — which is why our fields are called `MenuService`, not `Menu`: a method named `Menu` would hide a field of the same name.
5. **Pointer results as `null`**: a resolver returning `(*menu.Dish)(nil), nil` sends `null` with no error; `return nil, nil` is how `me` says "nobody's logged in", and `portionsLeft` says "not staff".
6. **`= ANY($1)` with a `[]int64`**: pgx turns a Go slice into a Postgres array, so one placeholder carries any number of IDs — `FindMany`, the one-query fetch the dataloader in Part 2 will use.
7. **`http.MaxBytesHandler(h, n)`**: wraps a handler so the request body can't be longer than `n` bytes — 64 KiB here.
8. **`max(lo, min(n, hi))`**: the built-in `min` and `max` make the one-line clamp we use on every list size.

## Your project so far
<!-- bite: 8747db1d-8b44-44a4-a5f1-bae38e7bcc1d -->

```text
mama-put/
├── go.mod                         ← tool github.com/99designs/gqlgen; dataloadgen
├── gqlgen.yml                     ← NEW: bindings to menu.Dish, orders.Order, auth.User, orders.Status; ID scalar
└── internal/
    ├── app/
    │   └── app.go                 ← graph.Register on the api mux (the full REST chain)
    ├── graph/                     ← NEW package
    │   ├── schema.graphqls        ← the schema: Query, Mutation, Dish, Order, User, connections, inputs
    │   ├── resolver.go            ← Resolver with the services it needs, as interfaces; //go:generate
    │   ├── schema.resolvers.go    ← thin resolvers into the same services; portionsLeft for staff only
    │   ├── helpers.go             ← naira, clamp, cursors, orderConnection
    │   ├── server.go              ← Register: POST only, playground and introspection outside production
    │   ├── generated.go           ← GENERATED: never edit
    │   ├── model/models_gen.go    ← GENERATED: Money, PageInfo, connections, input and payload
    │   └── scalar/id.go           ← NEW: MarshalID, UnmarshalID
    └── menu/
        ├── service.go             ← Many
        └── postgres.go            ← FindMany with = ANY($1)
```

Only the new and changed files are shown. The loaders, the error presenter and the complexity costs come in Part 2 — `server.go` already names where they will plug in.

## Common mistakes
<!-- bite: 241fa93a-657c-4bd8-8492-e90ebec9261e -->

1. **Business rules in resolvers.** Then REST and GraphQL disagree. Resolvers call services; services hold the rules.
2. **Trusting automatic binding with private fields.** gqlgen binds by name, not by permission. A field only some people may see needs `resolver: true`, and a test.
3. **`!` everywhere.** One failing non-null field nulls its parent, and a whole screen goes blank. Mark `!` only what truly can't be missing.
4. **Editing `generated.go`.** The next `go generate` throws your change away. Your code lives in `schema.resolvers.go`.
5. **A `Resolver` field called `Menu`.** gqlgen's own `Menu` method hides it, and the compile error points nowhere useful. Name the fields `MenuService` and friends.
6. **No cap on `first`.** `menu(first: 1000000)` must get 50. Every list argument needs one.
7. **`handler.NewDefaultServer` in production.** It switches on transports and introspection you didn't choose. `handler.New` starts with nothing; you add what you want.

## Check your understanding
<!-- bite: 32b64f4e-685b-49d8-ae70-7163dad3fcf0 -->

Try each one before you open the answer.

1. <!-- q: open id="1158b5c1-e5dc-48ff-9021-9916090e0634" -->
   Why does `placeOrder` refuse 21 plates, when no code in the `graph` package mentions 20?

   <details><summary>Answer</summary>

   The resolver calls `OrderService.Place`, the same function as REST, and the quantity rule lives there. Any API built on the service gets every rule for free, which is the whole point of putting resolvers on top of services instead of writing a second implementation.

   </details>

2. <!-- q: open id="38f55fdc-20d6-42b5-9856-7ff226b6923e" -->
   What would have happened if we had left `resolver: true` off `portionsLeft`? And why can't the same mistake leak a customer's password hash?

   <details><summary>Answer</summary>

   gqlgen would have bound `portionsLeft` straight to `menu.Dish.PortionsLeft`, with no resolver, so every customer would have seen it — binding matches by name, not by permission. `PasswordHash` can't leak that way because it isn't in the schema at all, and gqlgen only ever sends fields the schema declares: the schema is the allow-list.

   </details>

3. <!-- q: exact id="2576ea74-d38f-4986-b324-03cdab75f1fc" answer="50" accept="fifty" -->
   The menu resolver passes `Limit: clamp(first, 1, 50)` to the menu service. A client asks for `menu(first: 1000000)`. What limit does the resolver pass?

   <details><summary>Answer</summary>

   50. The clamp caps every list argument, so no client can ask for a million dishes in one field.

   </details>

4. <!-- q: mcq id="bd76626e-17d2-44a4-a8c0-851e4d1b9ab4" -->
   Which `Dish` fields does gqlgen read straight off `menu.Dish`, with no resolver written? Choose all that apply.

   - [x] `name`
   - [ ] `price`
   - [ ] `thumbnailUrl`
   - [ ] `portionsLeft`
   - [x] `description`

   <details><summary>Answer</summary>

   `name` and `description`: same name, same type on the struct. `price` needs a resolver because the schema's type is the `Money` object, not kobo; `thumbnailUrl` because our field is called `PhotoThumb`; and `portionsLeft` matches the struct but `resolver: true` forces a resolver, so the staff check has somewhere to live.

   </details>

5. <!-- q: mcq id="5de1bca1-5cfa-4306-af41-724146f6b1b0" -->
   A client sends `dish(id: "abc")`. What happens?

   - [ ] The `Dish` resolver runs with `id` 0 and asks the menu service for dish 0
   - [x] Our `ID` scalar refuses it with `bad-id` before any resolver runs
   - [ ] Postgres returns an error, which the error presenter hides as `internal`
   - [ ] The field comes back `null` with no error at all

   <details><summary>Answer</summary>

   `UnmarshalID` parses the string as an `int64`, fails, and returns `ErrBadID` (`bad-id`). The resolver never runs — the scalar is the bouncer at the door, like `PathID` in REST.

   </details>

## Practice
<!-- bite: 4acf74b6-6067-4190-81de-64e5597e7197 -->

1. Start the API and run the phone team's `OrderScreen` query from Step 1 in the playground, with Ada's token. Check the answer has exactly the fields asked for, and `"id"` is a string.
2. Write the two field-permission tests: `portionsLeft` is `null` for a customer and a number for staff; `dish(id: "abc")` gets `bad-id`. The first is the test that catches the binding trap.
3. Table-test the `ID` scalar: `"42"` and `42` parse to 42; `0`, `-1` and `"abc"` are refused.
4. Add a `searchDishes(term: String!): [Dish!]!` query that reuses the menu service's search. Regenerate and watch gqlgen add the stub while keeping your resolver bodies.
5. From a terminal, curl the menu query from Step 4 and check the JSON has only the fields asked for, with `"amount": 150000` for a ₦1,500 dish.

**Done when** the `OrderScreen` query returns the order, its dish, `me` and the last three orders in one request; `portionsLeft` is `null` for a customer and a number for staff; a bad ID is refused before any resolver runs; and `make test` passes.

## Before moving on
<!-- bite: 07e98711-c4ee-4e02-ac9f-60b885fb2e42 -->

The phone app now has its door: one schema describing everything, gqlgen writing the boring half, our own types underneath, and resolvers thin enough that REST's rules — the 20-plate limit, ownership, staff-only fields — hold exactly as they do in REST. One request, exactly the fields asked for.

But look at the list query hiding inside it: 20 orders, each asking for its dish, is 21 SQL queries, and Ada's last three orders already cost more. Part 2 gathers those loads into one batched query, turns our errors into GraphQL errors clients can act on, and refuses queries that ask for too much.

**Next:** [[backend/frameworks/net-http/06-other-ways-to-talk/054-graphql-2|GraphQL 2: N+1, Errors and Limits]]. The dataloader, the error presenter, and a complexity limit that counts lists properly.

## Related
<!-- bite: f8edfea7-b44b-4343-afd2-e0960d17d4cd -->

- [[backend/frameworks/net-http/05-what-real-products-need/052-websockets-2|Previous: WebSockets 2: Many Servers, Slow Phones and Missed Messages]]
- [[backend/frameworks/net-http/06-other-ways-to-talk/054-graphql-2|Next: GraphQL 2: N+1, Errors and Limits]]
- [[backend/frameworks/express/06-other-ways-to-talk/052-graphql-1|The same lesson in Express]] — GraphQL Yoga and DataLoader, schema first without code generation
- [[backend/frameworks/net-http/03-designing-the-api-properly/024-api-docs-1|API Docs with OpenAPI 1]] — the other code generator, run the same way
- [[backend/frameworks/net-http/03-designing-the-api-properly/017-listing-1|Listing 1]] — the REST answer to "only the fields I need"

## About this lesson
<!-- bite: a179cafb-b58c-45aa-bab0-f7295019d480 -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, pictures, tagged quiz) without running the code again. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Intermediate → Advanced. Lesson 53, part 1 of 2 on GraphQL, in [[backend/frameworks/net-http/index|net/http]]. Covers the GraphQL schema language (types, nullability, enums, inputs, payload types, connections, a custom `ID` scalar over `int64`), schema-first code generation with gqlgen as a Go tool, binding GraphQL types to existing domain types and the trap of automatic binding for private fields, resolvers as thin calls into the same services with the actor from the request context, optional login and field-level permissions, caps on list sizes, idempotency keys as input fields, and serving `POST /graphql` with the playground and introspection outside production only. Written for Go 1.24 or later, gqlgen v0.17 and dataloadgen.
- **History:** split from the old lesson *GraphQL* on 2026-12-10 without re-checking; brought to the standard on 2026-12-12. Its dataloader, error and limit questions live in [[backend/frameworks/net-http/06-other-ways-to-talk/054-graphql-2|GraphQL 2: N+1, Errors and Limits]] now.
