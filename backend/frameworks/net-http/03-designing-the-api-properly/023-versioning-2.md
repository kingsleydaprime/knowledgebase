---
id: eff2690d-dfc5-4727-8dff-79e8c8529e92
---

# Versioning 2: Running Two Versions and Retiring One

**Running two versions means one service and one database answering in two shapes at once, each behind its own routes, while the old shape announces its retirement date in every response it gives.**

## Before you start
<!-- bite: e8ce66d6-e190-4a87-8751-daa80a565617 -->

You should have:

1. Finished [[backend/frameworks/net-http/03-designing-the-api-properly/022-versioning-1|Versioning 1: Breaking Changes and Presenters]], so `menu.V1` and `menu.V2` present and read dishes, and prices are stored in kobo.
2. Read [[backend/frameworks/net-http/02-the-core-backend/003-routing|Routing]] and the mux-in-a-mux trick from [[backend/frameworks/net-http/02-the-core-backend/004-middleware|Middleware]], if either is fuzzy.

After this lesson you will be able to:

1. Run v1 and v2 side by side in one app: v1 on its own mux behind `Deprecated`, v2 on the main mux.
2. Offer the header way instead, and say why it needs `Vary` when the path way doesn't.
3. Deprecate v1 with `Deprecation`, `Sunset` and `Link` headers, measure who's still on it, and answer 410 after the sunset.

## What running two versions is
<!-- bite: 623c0c4d-ef53-4a0c-97f5-b0deda307e74 -->

Part 1 built two presenters for one dish, but an app answering only one version still isn't versioning. So how do both versions run side by side in one app — and how do you switch the old one off kindly, at a moment nobody is hurt by it? The rules never fork — only the door does. This is part 2 of 2: part 1 built the presenters, this part wires both versions into the app and retires v1.

## Where we stopped
<!-- bite: 50454fb5-531d-4ead-bd00-ed35e02c9c3a -->

Versioning 1 ended with handlers that take a `Version` and a prefix, ready to register — but the app still registers only one set of routes, and there is no `Deprecated` middleware for v1 to hide behind. Two sets of routes, one service: that wiring is this lesson.

## Step 7: both versions in one app
<!-- bite: f6a63b38-5037-4bd7-a63a-33573a9045c4 -->

`internal/app/app.go` registers each version:

```go
func New(d Deps) http.Handler {
	staff := httpx.KitchenOnly(d.StaffKey)
	mux := http.NewServeMux()
	mux.HandleFunc("GET /{$}", func(w http.ResponseWriter, r *http.Request) {
		w.Write([]byte("Mama Put is open!\n"))
	})

	v1 := http.NewServeMux()
	menu.NewHandler(d.Menu, menu.V1, "/v1").Register(v1, staff)
	orders.NewHandler(d.Orders, orders.V1, "/v1").Register(v1, staff)
	mux.Handle("/v1/", httpx.Deprecated(d.V1Policy)(httpx.MuxProblems(v1)))

	menu.NewHandler(d.Menu, menu.V2, "/v2").Register(mux, staff)
	orders.NewHandler(d.Orders, orders.V2, "/v2").Register(mux, staff)

	return httpx.Chain(httpx.MuxProblems(mux), httpx.RequestID, httpx.LogRequests(d.Logger), httpx.RecoverPanic)
}
```

v1's routes go on a **mux of their own**, and that whole mux is registered under `/v1/`, wrapped in a `Deprecated` middleware (step 9). A pattern ending in `/` matches everything below it, the [[backend/frameworks/net-http/02-the-core-backend/002-what-net-http-is-and-a-first-server|lesson 002]] rule, so every `/v1/...` request goes through `Deprecated` and then into the v1 mux, which picks the route. It's the standard library's way of giving a group of routes shared middleware: a mux inside a mux. The v1 mux gets its own `MuxProblems` wrap. The outer one only checks the outer mux, where `/v1/` always matches, so without it a wrong v1 address would get the inner mux's plain-text 404.

What about the old paths with no version, `/menu` and `/orders`? Clients from before this lesson use them. Since they **are** v1, register them as v1 too, with an empty prefix, on the same deprecated v1 mux, plus `mux.Handle("/menu", ...)`-style entries pointing at it. The practice does it. A route clients use is a promise; you don't break it just because you've started numbering versions.

```bash
curl -s localhost:8080/v1/menu/1
# {"data":{"id":"1","name":"Jollof rice","priceNaira":1500,...}}

curl -s localhost:8080/v2/menu/1
# {"data":{"id":"1","name":"Jollof rice","price":{"amount":150000,"currency":"NGN"},...}}

curl -s -X POST localhost:8080/v2/menu -H "X-Staff-Key: mama-secret" -H "Content-Type: application/json" \
  -d '{"name":"Puff puff","price":{"amount":20050,"currency":"NGN"},"portionsLeft":60}'
# a ₦200.50 dish, which v1 shows as "priceNaira": 200
```

That last line is worth noticing. v1 can only show whole naira, so ₦200.50 shows as 200. That's v1's honest limit, and a good reason for its clients to move.

## Seeing both versions in one app
<!-- bite: d173165a-fb7c-4fc3-9c6f-683d52d59639 -->

How a request reaches v1's mux and v2's handlers, and why both land in the same service.

![Both versions in one app: v2's menu and orders handlers register on the main mux under /v2; v1's handlers register on a mux of their own, mounted at /v1/ behind the Deprecated middleware, so every /v1 request carries the deprecation headers; both sets call the same menu and orders services on the same database](../../../images/nh-version-routing.svg)

## Step 8: the header way
<!-- bite: 9598b212-12ea-4b0d-bc06-ee40ae9f3940 -->

If you'd rather keep URLs clean, here's the same app choosing the version from a header instead. A small middleware decides, and remembers its choice in the context:

```go
var versionPattern = regexp.MustCompile(`application/vnd\.mamaput\.v(\d+)\+json`)

func ChooseVersion(supported []string, fallback string) func(http.Handler) http.Handler {
	return func(next http.Handler) http.Handler {
		return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
			asked := r.Header.Get("Api-Version")
			if asked == "" {
				if m := versionPattern.FindStringSubmatch(r.Header.Get("Accept")); m != nil {
					asked = m[1]
				}
			}
			if asked == "" {
				asked = fallback
			}
			if !slices.Contains(supported, asked) {
				WriteError(w, r, apperr.New(apperr.Invalid, "unsupported-version",
					"API version "+asked+" is not supported. Use one of: "+strings.Join(supported, ", ")+"."))
				return
			}
			w.Header().Add("Vary", "Api-Version, Accept")
			next.ServeHTTP(w, r.WithContext(context.WithValue(r.Context(), versionKey, asked)))
		})
	}
}
```

It reads the `Api-Version` header, then the media type in `Accept`, and falls back to a default. A handler then picks its `Version` from the context instead of being given one.

`Vary` matters more than it looks. It tells any cache in between (a CDN, a proxy, the phone's own cache) "the answer depends on these request headers". Without it, a cache could store the v2 answer and hand it to a v1 client. With path versioning you don't need `Vary`, because the URLs differ. That's one of the quiet reasons path versioning is popular.

The default when a client sends no version should be **the oldest supported one**, so clients that never heard of versioning keep getting what they always got. Defaulting to "latest" means every new version breaks them.

## Step 9: deprecating v1
<!-- bite: b759275c-8a0d-4891-b574-0efdc5d0ec03 -->

A version you never retire is a version you maintain forever. Retiring one well is four things.

**1. Tell clients, in every response.** Two standard headers do it. `Deprecation` (RFC 9745) says when the version was deprecated, as `@` and a Unix time. `Sunset` (RFC 8594) says when it stops working, as an HTTP date. A `Link` points to the migration guide.

Add `Gone` to the kinds in `apperr` (and `apperr.Gone: http.StatusGone` to `statusFor`). Then `internal/httpx/deprecated.go`:

```go
package httpx

import (
	"net/http"
	"strconv"
	"time"

	"mamaput/internal/apperr"
)

type DeprecationPolicy struct {
	Version      string
	DeprecatedAt time.Time
	SunsetAt     time.Time
	Guide        string
	Now          func() time.Time
}

func Deprecated(p DeprecationPolicy) func(http.Handler) http.Handler {
	return func(next http.Handler) http.Handler {
		return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
			if !p.Now().Before(p.SunsetAt) {
				WriteError(w, r, apperr.New(apperr.Gone, "version-retired",
					"API "+p.Version+" stopped working on "+p.SunsetAt.Format("2 January 2006")+". See "+p.Guide))
				return
			}
			w.Header().Set("Deprecation", "@"+strconv.FormatInt(p.DeprecatedAt.Unix(), 10))
			w.Header().Set("Sunset", p.SunsetAt.UTC().Format(http.TimeFormat))
			w.Header().Set("Link", "<"+p.Guide+`>; rel="deprecation"`)
			LoggerFrom(r.Context()).Info("deprecated version used",
				"version", p.Version, "path", r.URL.Path, "client", r.UserAgent())
			next.ServeHTTP(w, r)
		})
	}
}
```

It takes `Now`, a clock, for the same reason the orders service does: so a test can check "after the sunset date, it answers 410" without waiting until June. The policy is built in `run` and passed through `app.Deps`:

```go
V1Policy: httpx.DeprecationPolicy{
	Version:      "v1",
	DeprecatedAt: time.Date(2026, 12, 1, 0, 0, 0, 0, time.UTC),
	SunsetAt:     time.Date(2027, 6, 1, 0, 0, 0, 0, time.UTC),
	Guide:        "https://mamaput.example/docs/moving-to-v2",
	Now:          time.Now,
},
```

```bash
curl -si localhost:8080/v1/menu/1 | grep -E "^(Deprecation|Link|Sunset)"
# Deprecation: @1796083200
# Link: <https://mamaput.example/docs/moving-to-v2>; rel="deprecation"
# Sunset: Tue, 01 Jun 2027 00:00:00 GMT
```

## Seeing the retirement
<!-- bite: c7010c57-246c-4d8a-bdb2-6ed171daeb87 -->

The two headers' dates, and what a client sees on each side of the sunset.

![From 1 December 2026 (@1796083200) every v1 response carries Deprecation, Sunset: Tue, 01 Jun 2027 and a Link to the moving-to-v2 guide — 182 days of warning; at and after the sunset the middleware answers 410 Gone with a version-retired problem instead of serving v1](../../../images/nh-deprecation-sunset.svg)
**2. Measure who's still on it.** That log line fires for every v1 request, with the client's user agent. In [[backend/frameworks/net-http/08-production/077-observability-2|Observability 2]] it becomes a proper metric, "v1 requests per day". You switch v1 off when that number is near zero, not just because the calendar says so.

**3. Tell people directly.** Headers are for programs. Humans need an email, a changelog entry, a note in the docs. If the phone app is yours, ship an update that moves to v2 **before** the sunset.

**4. Switch it off kindly.** After the sunset, the middleware answers **410 Gone** with a problem saying what happened and where to go. A clear 410 is far better than a confusing 404 or, worse, quietly sending v2 data to a v1 client.

## The same idea everywhere
<!-- bite: 3e17d217-71a4-4ca0-9248-f702e2749f9e -->

Versioning isn't only for REST routes. Anything other programs depend on has a shape, and shapes need versions:

1. **Webhooks you send** ([[backend/frameworks/net-http/05-what-real-products-need/039-payments-and-webhooks-3|Payments and Webhooks 3]]): partners' code reads your payloads, so they carry a version.
2. **Events between services** ([[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-2|Splitting Out a Microservice 2]]): the notifications service reads `order.placed`. Change its shape and you break it, so events carry a version number.
3. **gRPC** ([[backend/frameworks/net-http/06-other-ways-to-talk/055-grpc-1|gRPC 1]]): Protocol Buffers have their own rules for safe changes, and you'll find they're the same rules as step 1.

## The Go in this lesson
<!-- bite: b56586a0-ca48-4d68-ba3f-a169440201f1 -->

1. **`mux.Handle("/v1/", httpx.Deprecated(policy)(v1))`**: A mux is a handler, so it can be registered on another mux, wrapped in middleware like any handler.
2. **`versionPattern.FindStringSubmatch(...)`**: Returns the whole match and each bracketed group, or nil. `m[1]` is the first group, the version number.
3. **`w.Header().Add("Vary", ...)`**: `Add` appends a header value; `Set` replaces every existing value. `Vary` might already have values from other code, so add to it.
4. **`!p.Now().Before(p.SunsetAt)`**: "Now is not before the sunset", meaning now is at or after it. `time.Time` values are compared with methods (`Before`, `After`, `Equal`), never with `<`.
5. **`p.SunsetAt.UTC().Format(http.TimeFormat)`**: `http.TimeFormat` is the date layout HTTP headers use. Go formats dates by example: the layout is a picture of one fixed moment, `Mon, 02 Jan 2006 15:04:05 GMT`.
6. **`time.Date(2027, 6, 1, 0, 0, 0, 0, time.UTC)`**: Builds an exact moment: year, month, day, hour, minute, second, nanosecond, time zone.

## Your project so far
<!-- bite: 80c7dd33-ac64-49f9-a9f6-98e61a8d97d5 -->

```text
mama-put/
├── Makefile
├── go.mod
├── migrations/
│   ├── ...
│   └── 005_prices_in_kobo.sql         ← NEW: price_kobo and total_kobo, values times 100
├── cmd/
│   ├── api/
│   │   └── main.go                    ← builds the v1 deprecation policy
│   └── migrate/
│       └── main.go
└── internal/
    ├── apperr/
    │   └── apperr.go                  ← Gone kind
    ├── app/
    │   └── app.go                     ← v1 on its own mux under /v1/, behind Deprecated; v2 on the main mux
    ├── db/
    ├── httpx/
    │   ├── deprecated.go              ← NEW: DeprecationPolicy, Deprecated (headers, log, 410)
    │   ├── version.go                 ← NEW: ChooseVersion, the header way (not used by the app)
    │   ├── errors.go                  ← statusFor has Gone → 410
    │   └── ...
    ├── listing/
    ├── money/
    │   └── money.go                   ← NEW: Kobo, FromNaira, Naira, Amount, NGN
    ├── menu/
    │   ├── menu.go                    ← Dish, NewDish, DishChanges in kobo, no json tags
    │   ├── versions.go                ← NEW: Version; V1 and V2 with their wire types and readers
    │   ├── postgres.go                ← price_kobo
    │   ├── handlers.go                ← Handler holds a Version and a prefix
    │   └── ...
    └── orders/
        ├── orders.go                  ← Order.Total is money.Kobo
        ├── versions.go                ← NEW: V1 (totalNaira) and V2 (total)
        ├── postgres.go                ← total_kobo
        ├── handlers.go                ← takes a Version and a prefix
        └── ...
```

## Common mistakes
<!-- bite: c1610d1c-cf46-40c0-95e8-9fb0907b543b -->

1. **Changing a field's meaning without changing its name.** `price` from naira to kobo breaks every client silently. New meaning, new field or new version.
2. **Encoding domain types directly.** Then renaming a Go field renames an API field. Present through wire types.
3. **Versioning inside the service.** `if version == 2` in a rule means v1 and v2 can drift apart in behaviour. Versions translate at the door; rules stay one.
4. **Defaulting to the latest version.** Every new version then breaks clients that never asked for one.
5. **Header versioning without `Vary`.** A cache serves one version's answer to another version's client.
6. **Money as a float.** `0.1 + 0.2` isn't `0.3` in a computer. Keep whole kobo in an integer type.
7. **Retiring a version by date alone.** Measure who still uses it first.
8. **A 404 after the sunset.** Answer 410 with a problem that says where to go.

## Check your understanding
<!-- bite: b2b98f7d-3735-4f4a-9dce-a6a759e395e6 -->

Try each one before you open the answer.

1. <!-- q: open id="fc16a5ee-a820-437d-87ef-7a84fda61e07" -->
   A teammate wants to add `"spicy": true` to every dish in v1. Does that need v2?

   <details><summary>Answer</summary>

   No. Adding an optional field is safe; tolerant clients ignore fields they don't know. (If any v1 client is known to break on unknown fields, that client has a bug, but it's worth knowing before you ship.)

   </details>

2. <!-- q: open id="947d9c5f-d05f-40d4-bd91-79adf89fd570" -->
   Why does `newDishV1` translate `priceNaira` into a `NewDish` with kobo, instead of the service taking naira from v1 and kobo from v2?

   <details><summary>Answer</summary>

   So the service has one meaning of a price, and every rule (positive, at most a million naira, how totals are worked out) is written once. Each version's job is only to translate its own shape into that one meaning.

   </details>

3. <!-- q: open id="20dc28a5-edd0-411a-a542-d346af369f3b" -->
   A v1 client sends `GET /v1/menu?maxPrice=2000`, a v2 client `GET /v2/menu?maxPrice=2000`. Do they get the same dishes?

   <details><summary>Answer</summary>

   No. In v1, `maxPrice` is in naira, so it's ₦2,000. In v2, it's in kobo, like every v2 price, so it's ₦20, and probably nothing matches. Each version's filters use the same unit as its own prices.

   </details>

4. <!-- q: open id="de2a2573-5872-4eca-b04b-d5a521758620" -->
   With header versioning, a CDN caches `GET /menu` for 60 seconds. What goes wrong if the response has no `Vary` header?

   <details><summary>Answer</summary>

   The CDN stores whichever version's answer it saw first, and gives it to everyone for 60 seconds, whatever version they asked for. `Vary: Api-Version, Accept` tells it to keep a separate copy per value.

   </details>

5. <!-- q: open id="8c096070-783c-4369-82aa-8d203ab28702" -->
   Why does `Deprecated` take a clock?

   <details><summary>Answer</summary>

   So a test can check what happens after the sunset date by passing a clock set in June 2027, instead of waiting for it. The same reason the orders service takes one.

   </details>

## Practice
<!-- bite: e15d7a14-0afa-4501-94e3-02c04f215bb7 -->

1. Write `internal/orders/versions.go`: `orderV1` with `totalNaira`, `orderV2` with `total` as a `money.Amount`, and `V1`, `V2` with a `Present` function each. Make `GET /v1/orders/{id}` and `GET /v2/orders/{id}` both work.
2. Keep the old unversioned routes working: register v1's handlers a second time with prefix `""` on the deprecated v1 mux, and register that mux on the main mux for `/menu`, `/menu/`, `/orders` and `/orders/`. Check `curl -si localhost:8080/menu` shows v1's shape and a `Sunset` header.
3. Write `internal/httpx/deprecated_test.go` with a fake clock: before the sunset you get the next handler's answer and the three headers; at and after it, a 410 problem with `code: "version-retired"`.
4. Make `GET /menu/specials` from [[backend/frameworks/net-http/02-the-core-backend/003-routing|Routing]] a v1-only route, and leave it out of v2, since `?special=true` does the same job. Is removing it from v2 a breaking change? (Think about who uses v2 so far.)

**Done when** `make test` passes, v1 and v2 show the same dish in their own shapes, a ₦200.50 dish added through v2 shows as `"priceNaira": 200` in v1, and every v1 response carries `Deprecation`, `Sunset` and `Link`.

## Before moving on
<!-- bite: e790c79a-6d8a-4039-9137-a25c0ea57de3 -->

Mama Put API now speaks two versions from one service and one database. Prices are stored in kobo, each version translates its own shapes at the door, and v1 tells every client, in headers they can read, when it goes away.

But how does the phone team **know** what v2 looks like? Right now they'd read our Go structs, or guess from `curl`. They want a document: every route, every field, every error, for each version, that their tools can read to generate a client. And it must never drift from what the code really does. That's OpenAPI, and it's the next lesson.

**Next:** [[backend/frameworks/net-http/03-designing-the-api-properly/024-api-docs-1|API Docs with OpenAPI 1: Schemas That Describe Themselves]]. Schemas that describe themselves, so the document can be generated from the code instead of drifting away from it.

## Related
<!-- bite: abd88bf3-b42a-462a-847c-efa3c5df5c28 -->

- [[backend/frameworks/net-http/03-designing-the-api-properly/022-versioning-1|Previous: Versioning 1: Breaking Changes and Presenters]]
- [[backend/frameworks/net-http/03-designing-the-api-properly/024-api-docs-1|Next: API Docs with OpenAPI 1]]
- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] — resources and their shapes
- [[backend/frameworks/express/03-designing-the-api-properly/021-versioning-1|The same lesson in Express]] — presenters as objects of functions

## About this lesson
<!-- bite: 3010e411-36d4-441d-a119-e15a826729c5 -->

- **Not run yet:** brought to the standard on 2026-12-11 (question line, pictures, tagged quiz) without running the code again.
- **Level:** Intermediate. Part 2 of 2 on versioning, in [[backend/frameworks/net-http/index|net/http]]. Covers a mux inside a mux so v1 and v2 run side by side, the header way with `Vary`, deprecation with `Deprecation`/`Sunset`/`Link` headers and a 410 after the sunset, and keeping the old unversioned routes working. Written for Go 1.24 or later.
- **History:** split from the old lesson *Versioning* on 2026-12-10 without re-checking; brought to the standard on 2026-12-11. Its Go list's first eight items (money types, presenters) are taught in part 1 and live there now.
