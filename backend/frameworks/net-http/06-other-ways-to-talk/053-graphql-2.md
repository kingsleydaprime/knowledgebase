---
id: dd95bfbd-0904-4cf9-87ec-b1bddeffc01e
---

# GraphQL 2: N+1, Errors and Limits

The schema works, and one request brings the whole order screen. But a list of 20 orders asks for 20 dishes one by one — 21 SQL queries for one screen — and a client can write queries far more expensive than any screen we built. How do we batch the loads, keep our errors honest, and refuse the expensive questions?

## Before you start
<!-- bite: 5cf3a0ec-e55e-45f6-9008-6a95680734c1 -->

You should have:

1. Finished [[backend/frameworks/net-http/06-other-ways-to-talk/052-graphql-1|GraphQL 1]], with the schema, the bound types and thin resolvers calling the same services.
2. [[backend/frameworks/net-http/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]] — request IDs, `errors.As` through wrapped errors, and the show-ours/hide-the-rest split the error presenter repeats.
3. [[backend/frameworks/net-http/02-the-core-backend/004-middleware|Middleware]]'s `RecoverPanic`, to see exactly where it stops working.
4. [[backend/frameworks/net-http/04-who-can-do-what/034-testing-1|Testing 1]]'s `apptest`, which Step 9 uses unchanged over `/graphql`.

After this lesson you will be able to:

1. Fix the N+1 problem with a per-request, mapped dataloader — and say when a loader must never be shared.
2. Turn `apperr` errors into GraphQL errors with the same codes as REST, hide everything else, and recover panics inside resolvers.
3. Refuse expensive queries with a complexity limit that counts lists at what they could return, layered over caps, body limits and the rate limit.
4. Say where GraphQL stops: deprecation instead of versions, the schema as docs, and REST keeping uploads, webhooks and streams.

## What the N+1 problem is
<!-- bite: 2cd681d6-7585-4466-83b8-b69683586d86 -->

**The N+1 problem is when fetching a list of N things runs one query for the list and then N more queries, one per item, for something each item needs.** A screen asking for 20 orders and each order's dish costs 1 + 20 = 21 queries without help, and 51 for 50 orders. REST has the same shape hiding in it, but in GraphQL the client writes the list, so every GraphQL API meets this on its first day — and fixes it by collecting the per-item loads made in the same moment into one batched query.

This is part 2 of 2. Part 1 built the schema and the resolvers; here they learn to batch, to present errors honestly, and to refuse expensive questions.

## Where we stopped
<!-- bite: f98a8dba-f337-43a3-a780-fc831738e174 -->

GraphQL 1 ended with the order screen working in one request, and one named worry: the resolvers for a list's items run one after another, so `me { orders { dish } }` pays a dish query per order. It also left three hooks in `Register` — an error presenter, a recover function and a complexity limit — all named, none built. All three get built here.

## Step 5: the N+1 problem, and a dataloader
<!-- bite: bc8cacb9-2630-4263-84f2-b49f41471449 -->

Look at this harmless-looking query:

```graphql
{ me { orders(first: 20) { edges { node { id dish { name } } } } } }
```

Without care: 1 query for the 20 orders, then `Order.dish` runs 20 times, and that's 20 queries for dishes, many of them the same dish (half of Mama's orders are jollof). 21 queries for one small screen. With 50 orders, 51. That's the **N+1 problem**, and every GraphQL API meets it on its first day.

A dataloader fixes it. Each `Load(ctx, id)` call doesn't query at once: it waits a moment to see what else is asked for, then calls *your* fetch function **once** with every ID collected.

"Waits a moment" is where Go differs from JavaScript. Node's DataLoader waits for the end of the current event-loop tick. Go has no event loop: gqlgen runs the resolvers for a list's items **in parallel goroutines**, so 20 `Order.dish` resolvers all call `Load` at nearly the same instant. dataloadgen waits a short, fixed time (we choose 2 milliseconds) for the calls to gather, then runs one fetch with all the IDs. Every goroutine waiting on `Load` gets its own dish back.

`internal/graph/loaders.go`:

```go
package graph

import (
	"context"
	"errors"
	"net/http"
	"time"

	"github.com/vikstrous/dataloadgen"

	"mamaput/internal/menu"
)

// Loaders batch lookups made while one request is being answered.
type Loaders struct {
	Dish *dataloadgen.Loader[int64, menu.Dish]
}

func newLoaders(m Menu) *Loaders {
	return &Loaders{
		Dish: dataloadgen.NewMappedLoader(func(ctx context.Context, ids []int64) (map[int64]menu.Dish, error) {
			dishes, err := m.Many(ctx, ids)
			if err != nil {
				return nil, err
			}
			byID := make(map[int64]menu.Dish, len(dishes))
			for _, d := range dishes {
				byID[d.ID] = d
			}
			return byID, nil
		}, dataloadgen.WithWait(2*time.Millisecond)),
	}
}

type loadersKey struct{}

// WithLoaders gives every request its own, fresh set of loaders.
func WithLoaders(m Menu, next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		ctx := context.WithValue(r.Context(), loadersKey{}, newLoaders(m))
		next.ServeHTTP(w, r.WithContext(ctx))
	})
}

func loadersFrom(ctx context.Context) *Loaders {
	return ctx.Value(loadersKey{}).(*Loaders)
}

func loadDish(ctx context.Context, id int64) (*menu.Dish, error) {
	d, err := loadersFrom(ctx).Dish.Load(ctx, id)
	if errors.Is(err, dataloadgen.ErrNotFound) {
		return nil, menu.ErrDishNotFound
	}
	if err != nil {
		return nil, err
	}
	return &d, nil
}
```

## Seeing the batch
<!-- bite: 23c48448-db18-4853-ba8c-800af2dbb34f -->

![20 orders each asking for their dish: without a loader, 1 query for the orders and 20 for the dishes, 21 in all; with dataloadgen, the 20 parallel Load calls are gathered over a 2 ms wait and become one WHERE id = ANY($1) query, so 2 in all (30 orders: 31 without, 2 with)](../../../images/nh-dataloader.svg)

Now those 20 orders cost **two** queries: one for the orders, one `= ANY($1)` for all their dishes. Duplicate IDs are fetched once, because the loader also remembers what it already loaded *in this request*. Our test (step 9) counts the calls: 20 orders, alternating two dishes, one call to `Many`.

Three rules the loader is strict about:

1. **Results must match keys.** A plain batch function must return its results in the same order as the IDs, one for one. Postgres returns rows in any order, so that's an easy bug: Ada's order shows Bayo's dish. `NewMappedLoader` removes the bug: we return a **map** from ID to dish, and dataloadgen matches each caller to its own key. An ID missing from the map becomes `dataloadgen.ErrNotFound`, which `loadDish` turns into our `dish-not-found`.
2. **One set of loaders per request.** That memory of "already loaded" is a cache. Share loaders across requests and you'd serve stale dishes forever, and for anything personal, one customer's data to another. `WithLoaders` wraps the gqlgen handler and makes fresh ones in each request's context; they die when the request ends. It's [[backend/frameworks/net-http/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]]' request ID trick: a private key type (`loadersKey struct{}`), so no other package can collide with it.
3. **The fetch gets the context of the first caller in the batch.** Since every caller is part of the same request, that's fine here: it's the same request context either way.

Where does the menu cache from [[backend/frameworks/net-http/05-what-real-products-need/044-caching-1|Caching with Redis 1]] fit? `Many` could check Redis for each ID first. For a menu of thirty dishes that's not worth it yet; one indexed query for a few IDs takes about a millisecond. Measure first ([[backend/frameworks/net-http/08-production/076-observability-2|Metrics]]), then decide.

## Step 6: errors
<!-- bite: 037d4be1-9856-4b4d-b1b5-dccf0d4fdf95 -->

GraphQL reports errors differently from REST. The HTTP status is usually **200**, and the body has `data` (what worked) and `errors` (what didn't), side by side:

```json
{
  "errors": [
    {
      "message": "There's no such order.",
      "path": ["order"],
      "extensions": { "code": "order-not-found", "kind": "not_found" }
    }
  ],
  "data": { "order": null, "me": { "name": "Ada" } }
}
```

That's real output from our test: `order` failed, `me` still worked, and the screen gets both. This is a feature. But it means clients must look at `errors`, not just the status.

Our services return `*apperr.Error`s. Some errors are safe to show (a business rule, a bad cursor) and some aren't (a database that's down, whose message might include an internal address). gqlgen's **error presenter** decides, for every error a resolver returns. `internal/graph/errors.go`:

```go
package graph

import (
	"context"
	"errors"
	"log/slog"

	"github.com/99designs/gqlgen/graphql"
	"github.com/vektah/gqlparser/v2/gqlerror"

	"mamaput/internal/apperr"
)

// presentError decides what the client may see of an error.
func presentError(log *slog.Logger) graphql.ErrorPresenterFunc {
	return func(ctx context.Context, err error) *gqlerror.Error {
		var appErr *apperr.Error
		if errors.As(err, &appErr) && appErr.Kind != apperr.Internal {
			gqlErr := gqlerror.WrapPath(graphql.GetPath(ctx), err)
			gqlErr.Message = appErr.Message
			gqlErr.Extensions = map[string]any{"code": appErr.Code, "kind": appErr.Kind.String()}
			if len(appErr.Fields) > 0 {
				gqlErr.Extensions["fields"] = appErr.Fields
			}
			return gqlErr
		}

		var gqlErr *gqlerror.Error
		if errors.As(err, &gqlErr) && gqlErr.Unwrap() == nil {
			return gqlErr // GraphQL's own: a bad query, a wrong argument type
		}

		// Anything else is a bug or an outage: log all of it, show none of it.
		log.ErrorContext(ctx, "graphql resolver failed", "path", graphql.GetPath(ctx).String(), "error", err)
		return &gqlerror.Error{
			Message:    "Something went wrong on our side.",
			Path:       graphql.GetPath(ctx),
			Extensions: map[string]any{"code": "internal"},
		}
	}
}

func recoverPanic(log *slog.Logger) graphql.RecoverFunc {
	return func(ctx context.Context, p any) error {
		log.ErrorContext(ctx, "graphql resolver panicked", "panic", p)
		return errors.New("panic in resolver") // goes through presentError, so it's hidden
	}
}
```

Three cases, in order:

1. **One of ours**, an `*apperr.Error` that isn't `Internal`: show its message, with the same `code` and `kind` REST uses. The phone team handles `not-enough-portions` the same way in both APIs. `errors.As` finds it even when it's been wrapped with `%w` on the way up ([[backend/frameworks/net-http/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]]). `WrapPath` keeps `path`, so the client knows *which* field failed.
2. **GraphQL's own**: a query that asks for a field that doesn't exist, or the wrong type of argument. These come from gqlgen itself, wrap nothing, and are safe and useful to show.
3. **Anything else**, hidden. In the test, a fake store fails with `pq: connection refused at 10.0.0.3`. The client sees "Something went wrong on our side." with `code: internal`; the log gets the whole thing, with the request ID from [[backend/frameworks/net-http/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]], since `ErrorContext` is given the request's context.

## Seeing the three cases
<!-- bite: 911602b6-da73-4f36-9077-951812f97641 -->

![The error presenter: our apperr errors are shown with their message, code and kind at the field path, and data for fields that worked still arrives with 200; GraphQL's own validation errors are shown; anything else becomes a plain internal error to the client and the full error in our log](../../../images/nh-graphql-errors.svg)

## Step 6: a panic in a resolver
<!-- bite: d4d197e0-41ed-4773-a473-715a62da4953 -->

[[backend/frameworks/net-http/02-the-core-backend/004-middleware|Middleware]]'s `RecoverPanic` won't catch a resolver panic: gqlgen runs resolvers in goroutines of its own, and a panic can only be recovered in the goroutine where it happened. gqlgen catches them there and calls our **recover function**, which logs and returns an ordinary error, which the presenter then hides. Without `SetRecoverFunc`, gqlgen's default would print the panic to standard error, outside our structured logs.

A query gqlgen can't even read (a field that doesn't exist) is answered with HTTP **422** and `GRAPHQL_VALIDATION_FAILED`, before any resolver runs. Everything after that point is 200.

## Step 7: refusing expensive queries
<!-- bite: 8550be96-8506-4963-9500-fb470998b6f3 -->

In REST, each URL does a known amount of work. In GraphQL, the *client* writes the query, so the client chooses the work. A friendly client asks for one screen. A hostile one asks for the same list 500 times under different names (that's an **alias**: `a: menu(...) b: menu(...)`), or nests lists inside lists. Each is one small HTTP request, and each can make the server do enormous work.

gqlgen's answer is **complexity**. Before running a query, it adds up a cost for every field. By default each field costs 1, plus whatever's inside it. That's too kind to lists: `menu(first: 50) { ... }` can return 50 dishes, so it should cost 50 times what's inside. We tell it so, with functions it generated for us:

```go
// costs makes lists cost what they could return, not 1.
func costs() ComplexityRoot {
	var c ComplexityRoot
	c.Query.Menu = func(child int, first int, _ *string, _ *string) int {
		return 1 + clamp(first, 1, 50)*child
	}
	c.User.Orders = func(child int, first int, _ *string) int {
		return 1 + clamp(first, 1, 50)*child
	}
	return c
}
```

`child` is the cost of what's inside one item; gqlgen works it out and passes it in, along with the field's arguments. Then `FixedComplexityLimit(300)` refuses anything over 300 **before any resolver runs**. From the test:

```text
{ a: menu(first: 50) { edges { node { name price { amount } } } }
  b: menu(first: 50) { edges { node { name } } } }
```

```json
{"errors":[{"message":"operation has complexity 402, which exceeds the limit of 300","extensions":{"code":"COMPLEXITY_LIMIT_EXCEEDED"}}],"data":null}
```

## Seeing the cost
<!-- bite: 9ca40755-9465-4513-bca5-425be8dc8903 -->

![Complexity counts every alias: menu(first: 50) with price costs 1 + 50 x 5 = 251, the second alias costs 151, total 402, over the limit of 300, so the query is refused before any resolver runs; the phone app's real screens cost 20 to 80](../../../images/nh-complexity.svg)

## Step 7: the full set of defences
<!-- bite: dfc7ce84-3058-44ad-b9e3-35c3d4120d91 -->

Aliases don't help an attacker: every alias is counted. The phone app's real screens cost 20 to 80. Set the limit comfortably above your biggest real query, and log the cost of each operation ([[backend/frameworks/net-http/08-production/076-observability-2|Metrics ]]) so you know when a new screen gets close.

The full set of defences, from simplest:

1. **Caps on every list** (`clamp` in step 3), so nothing returns a million items.
2. **A complexity limit** that counts lists properly, as above. It also limits depth in practice: nesting multiplies cost.
3. **A body size limit** (`MaxBytesHandler`), so nobody sends a 10 MB query.
4. **The rate limit** from [[backend/frameworks/net-http/04-who-can-do-what/030-security-1|Security 1]], which already runs in front of `/graphql`.
5. **Trusted documents**: the phone app's queries are registered when the app is built, each under a hash, and the production server *only* runs registered ones. Nobody can send a new query at all. It's the strongest protection, for an API used only by your own apps. (gqlgen's `extension.AutomaticPersistedQuery` is a different thing, despite the similar name: it lets a client send a hash instead of a long query to save bandwidth, but it'll still accept any new query. It saves bytes, it doesn't protect you.)

And CSRF: since we use Bearer tokens, not cookies, a malicious website can't make Ada's browser send a logged-in GraphQL request, because the token isn't attached automatically. Accepting only `application/json` POSTs (all `transport.POST` does) blocks the simple-form trick too.

## Step 8: GraphQL and the rest of the API
<!-- bite: 808d482f-16ac-462b-bbfb-abc10b476353 -->

**Versioning.** GraphQL APIs usually don't have v1 and v2. Because clients name every field they use, you can **add** freely (old clients don't ask for new fields), and for changes you mark the old field deprecated:

```graphql
type Dish {
  priceNaira: Int @deprecated(reason: "Use price, which is in kobo.")
  price: Money!
}
```

The playground and editor tools show the warning. Then you measure which clients still ask for `priceNaira` ([[backend/frameworks/net-http/08-production/076-observability-2|Metrics ]] can log the fields each operation uses), and remove it when nobody does. It's [[backend/frameworks/net-http/03-designing-the-api-properly/021-versioning-1|Versioning 1]]' "add, don't change", built into the language.

**Docs.** The schema *is* the documentation. Clients with introspection can download it; in production, where introspection is off, give the phone team the `.graphqls` file itself, from the repository. Turning introspection off is a speed bump for strangers mapping your API, not real security: the rules are enforced in the services anyway.

**Caching.** REST GETs cache well with HTTP — the `ETag` and `Cache-Control` half of [[backend/frameworks/net-http/05-what-real-products-need/045-caching-2|Caching with Redis 2]] — because each URL is one resource. GraphQL queries are POSTs to one URL, so HTTP caching mostly doesn't apply. The Redis cache in the menu service still works for both, because it sits *below* the API layer. Another win for putting it there.

**Files, webhooks, streams.** Photo uploads, Paystack's webhooks and the kitchen's SSE stay REST. GraphQL is good at one thing: letting clients read and write a graph of data flexibly.

## Step 9: testing
<!-- bite: 8bdba269-13bf-43f4-b9e4-d619a49189f0 -->

GraphQL is just HTTP, so [[backend/frameworks/net-http/04-who-can-do-what/034-testing-1|Testing 1]]'s `apptest` works unchanged: `POST /graphql` with a JSON body, through the whole app. For the `graph` package on its own, build the handler with fake services and send queries to it with `httptest`:

```go
func gql(t *testing.T, h http.Handler, token, query string) map[string]any {
	t.Helper()
	body, _ := json.Marshal(map[string]any{"query": query})
	req := httptest.NewRequest("POST", "/graphql", bytes.NewReader(body))
	req.Header.Set("Content-Type", "application/json")
	if token != "" {
		req.Header.Set("Authorization", "Bearer "+token)
	}
	rec := httptest.NewRecorder()
	h.ServeHTTP(rec, req)
	var out map[string]any
	if err := json.Unmarshal(rec.Body.Bytes(), &out); err != nil {
		t.Fatalf("not JSON: %s", rec.Body)
	}
	return out
}

func TestOrdersLoadTheirDishesInOneBatch(t *testing.T) {
	x := apptest.New(t)
	ada := x.Login(t, "ada@example.com")
	x.PlaceOrders(t, ada, 20) // alternating jollof and ofada

	out := gql(t, x.Handler, ada, `{ me { orders(first: 20) { edges { node { dish { name } } } } } }`)

	if out["errors"] != nil {
		t.Fatalf("errors: %v", out["errors"])
	}
	if got := x.Menu.ManyCalls(); got != 1 {
		t.Errorf("Many was called %d times, want 1", got)
	}
}
```

(`PlaceOrders` and a counting `ManyCalls` on the in-memory menu store are small additions to [[backend/frameworks/net-http/04-who-can-do-what/034-testing-1|Testing 1]]'s `apptest`.)

What to test, each as its own test:

1. **The same rules as REST**: `placeOrder` with 21 plates gets `extensions.code == "too-many-plates"`, the same code as REST, with no GraphQL code mentioning 20.
2. **Ownership**: Ada asking for Bayo's order gets `order-not-found`, and `data.order` is `null`.
3. **Field permissions**: `portionsLeft` is `null` for a customer and a number for staff. This is the test that catches the binding trap from step 2.
4. **Hidden errors**: a fake store that fails with a message containing an address; the client sees `code: internal` and not the address.
5. **Bad input**: `dish(id: "abc")` gets `bad-id`.
6. **Cost**: the two-alias query from step 7 is refused with `COMPLEXITY_LIMIT_EXCEEDED`, and a real screen's query isn't.
7. **The batch**: the test above.

Run them with `-race`: gqlgen's parallel resolvers and the loader's shared batch are exactly where a data race would hide, and the race detector finds it.

One more check belongs in CI ([[backend/frameworks/net-http/08-production/092-ci-and-deployment-1|CI and Deployment 1]]): run `go generate ./...` and then `git diff --exit-code`. If someone changed the schema and forgot to regenerate, the diff isn't empty and the build fails.

## The Go in this lesson
<!-- bite: 3a2ade78-06dd-4728-a509-44240d595f99 -->

1. **`dataloadgen.Loader[int64, menu.Dish]`**: a generic type with two type parameters, the key and the value. `NewMappedLoader` infers them from the fetch function you pass, returns results as a map from key to value (so Postgres row order can never mismatch a caller), and `WithWait(2 * time.Millisecond)` is how long it gathers `Load` calls before fetching.
2. **`context.WithValue` with a private key type**: `type loadersKey struct{}` gives each request its own loaders, where no other package can reach or replace them. The loaders' memory — what they already loaded — lasts exactly one request.
3. **`errors.As(err, &appErr)`**: finds an `*apperr.Error` anywhere in a chain of wrapped errors, as in [[backend/frameworks/net-http/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]]. The presenter asks twice: first for our error, then for GraphQL's own `*gqlerror.Error` unwrapping to nothing.
4. **Complexity as functions**: `ComplexityRoot`'s fields are functions, `func(child int, first int, ...) int`, that gqlgen calls with the cost of what's inside one item already worked out. A list's cost is `1 + clamp(first, 1, 50) * child`, which is how the limit counts what a list *could* return.
5. **A recover function, `func(ctx context.Context, p any) error`**: the only place a resolver panic can be caught, because `recover` works only in the goroutine that panicked — and gqlgen's resolvers run in goroutines of its own. Returning an ordinary error sends it through the presenter, which hides it.


## Your project so far
<!-- bite: 216e3f9a-7391-42c6-a4e2-b669d55e2024 -->

```text
mama-put/
├── go.mod                         ← tool github.com/99designs/gqlgen; dataloadgen
├── gqlgen.yml                     ← NEW: bindings to menu.Dish, orders.Order, auth.User, orders.Status; ID scalar
└── internal/
    ├── app/
    │   └── app.go                 ← graph.Register on the api mux (full middleware chain)
    ├── graph/                     ← NEW package
    │   ├── schema.graphqls        ← the schema: Query, Mutation, Dish, Order, User, connections, inputs
    │   ├── resolver.go            ← Resolver with the services it needs, as interfaces; //go:generate
    │   ├── schema.resolvers.go    ← thin resolvers into the same services; portionsLeft for staff only
    │   ├── helpers.go             ← naira, clamp, cursors, orderConnection
    │   ├── loaders.go             ← per-request dish loader (mapped, 2 ms wait), WithLoaders
    │   ├── errors.go              ← presentError (apperr shown, GraphQL's own shown, the rest hidden), recoverPanic
    │   ├── server.go              ← Register: POST only, complexity costs and limit, introspection and playground outside production
    │   ├── graph_test.go          ← rules, ownership, field permissions, hidden errors, bad IDs, cost, one batch
    │   ├── generated.go           ← GENERATED: never edit
    │   ├── model/models_gen.go    ← GENERATED: Money, PageInfo, connections, input and payload
    │   └── scalar/id.go           ← NEW: MarshalID, UnmarshalID
    └── menu/
        ├── service.go             ← Many
        └── postgres.go            ← FindMany with = ANY($1)
```

## Common mistakes
<!-- bite: 1a97f8b0-5623-420d-b3b1-1e26db6ce505 -->

1. **No dataloader.** Every list of N items costs N+1 queries. Gather the loads made in the same moment and fetch once.
2. **Loaders shared between requests.** A loader remembers what it loaded: shared, it serves stale dishes forever, or one person's data to another. Make them per request, in the context.
3. **A batch function that returns results in the wrong order.** Postgres returns rows in any order. Use a mapped loader, or map back over the keys.
4. **Default complexity for lists.** A list that costs 1 lets one query fetch thousands of rows. Make lists cost what they could return, and count every alias.
5. **Showing raw errors.** A database message — address and all — reaching the phone. Present your own `apperr`s with their codes; hide the rest, and log them in full.
6. **No recover function.** Resolver panics happen in gqlgen's goroutines, out of reach of your panic middleware. `SetRecoverFunc` is the only catch.
7. **Checking only the HTTP status on the client.** GraphQL errors usually come with 200 and a `data` full of nulls beside them. Clients must read `errors`.


## Check your understanding
<!-- bite: 5fc5c053-99df-4efa-b295-e3617a88a454 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f0e02ecc-e458-4fa8-9d1a-bf4c8929be76" -->
   A query asks for 30 orders and each order's dish. How many SQL queries run with no loader, and how many with our dataloader?

   - [ ] 30 without, 1 with
   - [x] 31 without (1 for the orders, 30 for the dishes), 2 with
   - [ ] 31 without, 30 with (a loader only saves the duplicates)
   - [ ] 2 without, 2 with (Postgres is already batched)

   <details><summary>Answer</summary>

   Without: 1 + 30 = 31, many of them for the same dish twice. With: 2 — one for the orders and one `= ANY($1)` for all their dishes, duplicates fetched once. gqlgen runs the 30 `Order.dish` resolvers in parallel goroutines; the loader waits a fixed 2 milliseconds after the first `Load`, gathering every ID asked for in that window, then fetches them together.

   </details>

2. <!-- q: mcq id="f927f6e3-0a15-4f26-ade9-4b4c972adc0c" -->
   Why are the loaders made in `WithLoaders`, per request, and not once at start-up?

   - [x] A loader remembers what it loaded: shared, it would serve stale dishes forever, and for personal data, one person's to another
   - [ ] gqlgen refuses a loader made only once
   - [ ] Making them per request is faster, because start-up is slow
   - [ ] A shared loader's map is not safe for concurrent goroutines

   <details><summary>Answer</summary>

   The loader's "already loaded" memory is a per-request cache. Made once and shared, it keeps stale dishes forever and could hand one user's data to another. Made per request in the context, its memory lasts exactly one request — the same private-key trick as the request ID.

   </details>

3. <!-- q: open id="6abb251b-dfd5-4adc-91b8-e136abccf7a4" -->
   A resolver's database call fails with a message that includes the database's address. What does the client see, and what does the log get?

   <details><summary>Answer</summary>

   The client sees "Something went wrong on our side." with `code: internal`, at the right `path`, and usually HTTP 200 with the rest of `data` intact. The log gets the full error with the request ID, through `log.ErrorContext(ctx, ...)`. Only our own non-internal `apperr` messages are ever shown.

   </details>

4. <!-- q: open id="dd7a91a4-406f-4d87-8df2-c39e212e93f0" -->
   Why doesn't the `RecoverPanic` middleware catch a panic inside a resolver, and what does?

   <details><summary>Answer</summary>

   gqlgen runs resolvers in goroutines of its own, and `recover` only works in the goroutine that panicked — the middleware's goroutine never sees it. gqlgen catches it there and calls the function from `SetRecoverFunc`, which logs the panic and returns an ordinary error, which the presenter then hides.

   </details>

5. <!-- q: open id="c0a7f86d-130e-4d89-97f4-feda86733432" -->
   Give one reason Mama Put keeps REST as its main public API, even with GraphQL working.

   <details><summary>Answer</summary>

   Any of: HTTP caching and CDNs work naturally with REST GETs (GraphQL is POSTs to one URL); it's simpler for outside developers; each URL has a known cost, which is easier to rate-limit and secure; webhooks, uploads and streams are plain HTTP anyway. GraphQL is for our own apps' screens, where clients asking for exactly their shape wins.

   </details>


## Practice
<!-- bite: ede40324-8d8c-4fcb-91f3-517871a57f3b -->

1. Write the tests from step 9 in `internal/graph/graph_test.go`, with fake services, and run them with `-race`.
2. Add a `startPayment(orderId: ID!): Checkout!` mutation (with `reference` and `checkoutUrl`) that calls [[backend/frameworks/net-http/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1]]' `payments.Service.StartCheckout`. Regenerate, and watch gqlgen add the stub while keeping your other resolvers.
3. Add an `operation` log line: a gqlgen `extension` (or an `AroundOperations` function) that logs each operation's name (`OrderScreen`), its complexity and how long it took. [[backend/frameworks/net-http/08-production/076-observability-2|Metrics]] will turn it into one.
4. Add `specials: [Dish!]!` to `Query`, from the menu service's `Specials`, and give it a complexity of `10 * child`.
5. Add the CI check: `go generate ./... && git diff --exit-code`.

**Done when** the phone team's `OrderScreen` query returns everything in one request; a 20-order query runs exactly two SQL queries; `portionsLeft` is `null` for customers; every error `code` matches its REST twin; the two-alias query is refused before any resolver runs; and `make test` passes with `-race`.

## Before moving on
<!-- bite: 26aa5cda-3c6d-44ee-bbff-a7f5c76014db -->

Mama Put's API now speaks two languages to the outside world: REST for everyone, GraphQL for the phone app, both on the same services, so the rules can't drift apart. The dataloader keeps a list query at two SQL statements however long the list grows, the error presenter makes GraphQL codes match REST's, and the complexity limit refuses a greedy query before any resolver runs.

Both APIs are made for clients far away: phones, browsers, partners. But soon a different kind of client arrives: **our own services**. The notifications service will need to ask the main API things like "what's dish 1 called?" thousands of times a day. For that, JSON over HTTP is slow and loose. Services talking to services want a strict contract, small binary messages and built-in deadlines. That's gRPC, and Go is its home ground.

**Next:** [[backend/frameworks/net-http/06-other-ways-to-talk/054-grpc-1|gRPC 1: A .proto and a Server]]. One contract file both sides must agree to, typed code generated for each, and deadlines built into every call.


## Related
<!-- bite: 7967255b-441a-4af6-980e-7a7eb01f25bb -->

- [[backend/frameworks/net-http/06-other-ways-to-talk/052-graphql-1|Previous: GraphQL 1: A Schema on the Same Services]]
- [[backend/frameworks/net-http/06-other-ways-to-talk/054-grpc-1|Next: gRPC 1: A .proto and a Server]]
- [[backend/frameworks/express/06-other-ways-to-talk/052-graphql-2|The same lesson in Express]] — DataLoader in one event-loop tick, and Yoga's error handling
- [[backend/frameworks/net-http/03-designing-the-api-properly/023-api-docs-1|API Docs with OpenAPI 1]] — the other code generator, run the same way
- [[backend/frameworks/net-http/03-designing-the-api-properly/016-listing-1|Listing 1]] — the REST answer to "only the fields I need"
- [[backend/03-api-engineering/index|API Design]] — REST, GraphQL and gRPC side by side


## About this lesson
<!-- bite: 7ff94a4e-2ac0-4a5a-8ed5-fd1e9d609aff -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, pictures, tagged quiz) without running the code again. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Intermediate → Advanced. Lesson 53, part 2 of 2 on GraphQL, in [[backend/frameworks/net-http/index|net/http]]. Covers the N+1 problem and per-request mapped dataloaders that batch across goroutines, partial results and an error presenter with stable codes matching REST, recovering resolver panics, complexity limits that count lists and aliases, trusted documents versus automatic persisted queries, deprecation instead of versions, introspection, and testing GraphQL with `httptest` and the race detector. Written for Go 1.24 or later, gqlgen v0.17 and dataloadgen.
- **History:** split from the old lesson *GraphQL* on 2026-12-10 without re-checking; brought to the standard on 2026-12-12. Its schema, binding and resolver questions live in [[backend/frameworks/net-http/06-other-ways-to-talk/052-graphql-1|GraphQL 1: A Schema on the Same Services]] now, and its Go list was split the same way.
