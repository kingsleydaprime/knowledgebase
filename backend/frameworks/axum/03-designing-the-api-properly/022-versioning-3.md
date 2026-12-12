---
id: 6ca4a4f5-fa7b-45b0-a0e8-79a52e7f2f9c
---

# Versioning 3: Running Two Versions and Retiring One

[[backend/frameworks/axum/03-designing-the-api-properly/021-versioning-2|Versioning 2]] made the handlers generic over a version trait, so one set of handler code serves both shapes. But nothing in the URL says which version a request wants, the old unversioned paths still have to work, and one day v1 must stop. How do both versions run — and how does v1 leave?

## Before you start
<!-- bite: 87147537-dd7b-445c-887e-2d5ca15f71a9 -->

You should have:

1. Finished [[backend/frameworks/axum/03-designing-the-api-properly/021-versioning-2|Versioning 2]], so every handler is generic over `V1`/`V2`, the wire types exist, nested errors report as `price.amount`, and `cargo test` passes.
2. Read its router builder: `menu::router::<_, V>` already makes either version's routes. This lesson only chooses between them in `lib.rs`.

After this lesson you will be able to:

1. Serve v1 at `/v1` *and* at the old unversioned paths, and v2 at `/v2`, from nested routers over one service.
2. Say what header versioning would need instead (`Vary`, defaulting to the oldest version).
3. Deprecate v1 with `Deprecation`, `Sunset` and `Link` headers, count who is still on it, and answer 410 Gone after the sunset — tested with a fixed clock.

## What running two versions means
<!-- bite: beee477e-24b8-4671-a365-7de27aaba3a8 -->

**Running two versions means serving v1 and v2 from the same code at the same time: one service, one store, one database — only the shapes at the door differ, so no client is forced to upgrade on your schedule.**

This is part 3 of 3. We nest the two routers so both run side by side, note the header way in a sentence, and retire v1 properly.

## Where we stopped
<!-- bite: 3207c9fb-d4bc-4dbf-966b-9ba87edbc43c -->

[[backend/frameworks/axum/03-designing-the-api-properly/021-versioning-2|Versioning 2]] ended with generic handlers, per-version wire types, and a router builder that can already make either version's routes. But `lib.rs` still serves one unversioned app: there is no `/v1` or `/v2` anywhere to choose a shape by, and no date on which anything stops. Step 6 wires the routers in; step 7 retires v1.

## Terms used in this lesson
<!-- bite: af311fbb-c7de-47d9-beb0-d38ef9867f51 -->

1. **Nest**: This is `Router::nest("/v1", v1)`, which puts every route of the inner router under the prefix — `/menu/{id}` becomes `/v1/menu/{id}`. Inside it, `req.uri()` has lost the prefix; Axum keeps the full URI in the request's extensions as `OriginalUri`.
2. **Unversioned paths**: These are the old paths with no prefix, `/menu` and `/orders`, which clients from before versioning still call. They are v1, served by merging the same v1 router at the root as well as nesting it.
3. **Deprecation header**: This is the `Deprecation` response header announcing a version was deprecated, written `@` plus a Unix time, like `Deprecation: @1796083200`.
4. **Sunset header**: This is the `Sunset` response header giving the HTTP date a version stops working, like `Sunset: Tue, 01 Jun 2027 00:00:00 GMT`.
5. **410 Gone**: This is the HTTP status meaning the resource is deliberately gone. After the sunset, v1 routes answer it (with a link to the guide) instead of a confusing 404.
6. **`oneshot`**: This is `tower::ServiceExt::oneshot`, which sends one request through a router and hands back the response, with no network and no port. In tests.

## Step 6: both versions in one app
<!-- bite: 1abb399d-3bfb-4e93-bec1-a43d740b4a2f -->

In `src/lib.rs`'s `app`:

```rust
    let key = &state.staff_key;
    let v1 = Router::new()
        .merge(menu::router::<_, menu::V1>(key.clone()))
        .merge(orders::router::<_, menu::V1>(key.clone()))
        .layer(middleware::from_fn_with_state(state.v1.clone(), http::deprecated));
    let v2 = Router::new()
        .merge(menu::router::<_, menu::V2>(key.clone()))
        .merge(orders::router::<_, menu::V2>(key.clone()));

    Router::new()
        .route("/", get(|| async { "Mama Put is open!" }))
        .nest("/v1", v1.clone())
        .merge(v1) // the old paths with no version, /menu and /orders, are v1 too
        .nest("/v2", v2)
        .fallback(http::route_not_found)
        .method_not_allowed_fallback(http::method_not_allowed)
        .with_state(state)
        .layer(layers)
```

1. **`menu::router::<_, menu::V1>(...)`**: the `_` lets the compiler work out the state type (it's `AppState`, from `with_state` below); `menu::V1` picks the version.
2. **`v1` gets a layer of its own**, the deprecation middleware (step 7), so every v1 route carries it and no v2 route does.
3. **`.nest("/v1", v1.clone())`** puts every v1 route under `/v1`: `/menu/{id}` becomes `/v1/menu/{id}`.
4. **`.merge(v1)` as well.** Clients from before this lesson call `/menu` and `/orders`, with no version. Those *are* v1, so the same v1 router is merged in at the root too. A route clients use is a promise; you don't break it because you've started numbering versions. (A `Router` is cheap to clone: its routes are shared, not copied.)

From a run of this lesson's code:

```bash
curl -s localhost:8080/v1/menu/2
# {"data":{"id":2,"name":"Beans and plantain","priceNaira":1200,"available":true,"special":false,"portionsLeft":22}}
curl -s localhost:8080/v2/menu/2
# {"data":{"id":2,"name":"Beans and plantain","price":{"amount":120000,"currency":"NGN"},"available":true,...}}
curl -s localhost:8080/menu/2
# the v1 answer: the old path still works

curl -s -X POST localhost:8080/v2/menu -H 'x-staff-key: sekret' -H 'content-type: application/json' \
  -d '{"name":"Puff puff","price":{"amount":20050,"currency":"NGN"},"portionsLeft":60}'
# 201 {"data":{"id":7,"name":"Puff puff","price":{"amount":20050,"currency":"NGN"},...}}
curl -s localhost:8080/v1/menu/7
# {"data":{"id":7,"name":"Puff puff","priceNaira":200,...}}
```

That last one is worth noticing. v1 can only show whole naira, so ₦200.50 shows as 200. That's v1's honest limit, and a good reason for its clients to move. A unit test in `versions.rs` pins it down:

```rust
    #[test]
    fn v1_can_only_show_whole_naira() {
        let dish = Dish {
            id: 1,
            name: "Puff puff".into(),
            price: Kobo(20050),
            available: true,
            special: false,
            portions_left: 60,
        };
        assert_eq!(DishV1::from(dish.clone()).price_naira, 200);
        assert_eq!(DishV2::from(dish).price.amount, 20050);
    }
```

The lists speak each version's language:

```bash
curl -s 'localhost:8080/v2/menu?sort=-price&fields=name,price&limit=2&maxPrice=200000'
# {"data":[{"id":1,"name":"Jollof rice","price":{"amount":150000,"currency":"NGN"}},...],"meta":{...}}
curl -s 'localhost:8080/v2/menu?sort=priceNaira'
# 400 ..."errors":[{"field":"sort","message":"each name must be one of: id, name, price, available, special, portionsLeft"}]
curl -s 'localhost:8080/v1/menu?sort=-priceNaira&fields=name,priceNaira&limit=2&maxPrice=2000'
# {"data":[{"id":1,"name":"Jollof rice","priceNaira":1500},{"id":2,"name":"Beans and plantain","priceNaira":1200}],...}
```

`maxPrice=200000` on v2 and `maxPrice=2000` on v1 are the same ₦2,000.

## Seeing two versions, one service
<!-- bite: 0c873584-359e-430b-80a5-fc339cb1de83 -->

One service and one set of handlers, two routers, and the old unversioned paths kept as v1.

![One MenuService, one store and one database: each handler is generic over a version trait, so serving v1 makes one copy with v1 wire types and v2 another with v2 wire types; the v1 router is nested under /v1 and also merged at the old unversioned paths (/menu, /orders) with its deprecation layer, the v2 router under /v2](../../../images/ax-version-routers.svg)

### The header way, in a sentence

To choose the version from an `Api-Version` header instead of the path, you'd keep the two routers exactly as they are, and put a small middleware in front that reads the header and sends the request to one or the other (the practice below). Two things to get right if you do: send **`Vary: Api-Version`**, so caches know the answer depends on that header, and default to **the oldest supported version** when there's none, so clients that never heard of versioning keep getting what they always got. With path versioning, you need neither: the URLs differ. That's one of the quiet reasons it's popular.

## Step 7: deprecating v1
<!-- bite: 79200e39-9665-4fd1-bdae-e1a1af09bbe3 -->

A version you never retire is a version you maintain forever. Retiring one well is four things.

**1. Tell clients, in every response.** Two standard headers do it. `Deprecation` (RFC 9745) says when the version was deprecated, as `@` and a Unix time. `Sunset` (RFC 8594) says when it stops working, as an HTTP date. A `Link` points to the migration guide. `src/http/deprecation.rs`:

```rust
/// When a version was deprecated, when it stops, and where to read about moving on.
#[derive(Clone)]
pub struct Deprecation {
    pub version: &'static str,
    pub deprecated_at: Timestamp,
    pub sunset_at: Timestamp,
    pub guide: &'static str,
    pub clock: Clock,
}

/// Wraps a whole version. Before the sunset: answers as usual, with headers saying it's going.
/// After: 410 Gone, saying where to go instead.
pub async fn deprecated(State(policy): State<Deprecation>, req: Request, next: Next) -> Response {
    if policy.clock.now() >= policy.sunset_at {
        let detail = format!(
            "API {} stopped working on {}. See {}",
            policy.version,
            policy.sunset_at.strftime("%-d %B %Y"),
            policy.guide
        );
        return ApiError::new(StatusCode::GONE, "version-retired", "This API version has been retired", detail)
            .into_response();
    }

    // Who's still on it? This line becomes a metric in Observability 3.
    let client = req.headers().get(header::USER_AGENT).and_then(|v| v.to_str().ok()).unwrap_or("").to_owned();
    // Inside `nest("/v1", ...)` the path has lost its `/v1`; the original is kept for us.
    let path = req.extensions().get::<OriginalUri>().map_or(req.uri().path(), |uri| uri.path()).to_owned();
    tracing::info!(version = policy.version, path, client, "deprecated version used");

    let mut response = next.run(req).await;
    let headers = response.headers_mut();
    let deprecation = format!("@{}", policy.deprecated_at.as_second());
    let sunset = policy.sunset_at.strftime("%a, %d %b %Y %H:%M:%S GMT").to_string();
    let link = format!("<{}>; rel=\"deprecation\"", policy.guide);
    for (name, value) in [("deprecation", deprecation), ("sunset", sunset), ("link", link)] {
        headers.insert(name, HeaderValue::from_str(&value).expect("these headers are plain text"));
    }
    response
}
```

1. **It takes a `Clock`**, for the same reason the orders service does: so a test can check "after the sunset it answers 410" without waiting until June.
2. **`strftime`** formats a moment as text. `%a, %d %b %Y %H:%M:%S GMT` is the date format HTTP headers use; a `Timestamp` is always formatted in UTC, which is what `GMT` means here. `as_second()` is the Unix time.
3. **`OriginalUri`**: inside a nested router, Axum strips the prefix, so `req.uri().path()` is `/menu/2` for a call to `/v1/menu/2`. The first run of this lesson's code logged exactly that, and couldn't tell `/v1/menu/2` from the old `/menu/2`. Axum keeps the full URI in the request's extensions as `OriginalUri`; `map_or` falls back to the plain path if it's not there.

The policy is built in `main` and carried in `AppState`, in a new field `v1: http::Deprecation`:

```rust
    let v1 = Deprecation {
        version: "v1",
        deprecated_at: "2026-12-01T00:00:00Z".parse()?,
        sunset_at: "2027-06-01T00:00:00Z".parse()?,
        guide: "https://mamaput.example/docs/moving-to-v2",
        clock: Clock::system(),
    };
    let state = AppState { menu, orders, staff_key: StaffKey::from_env()?, v1 };
```

```bash
curl -si localhost:8080/v1/menu/1 | grep -iE "^(deprecation|sunset|link)"
# deprecation: @1796083200
# sunset: Tue, 01 Jun 2027 00:00:00 GMT
# link: <https://mamaput.example/docs/moving-to-v2>; rel="deprecation"
```

and v2's responses have none of them.

**2. Measure who's still on it.** That log line fires for every v1 request, with the client's user agent:

```text
INFO request{method=GET path="/v1/menu/2" ...}: mama_put::http::deprecation: deprecated version used version="v1" path="/v1/menu/2" client="curl/8.18.0"
```

In [[backend/frameworks/axum/08-production/079-observability-3|Observability 3]] it becomes a proper metric, "v1 requests per day". You switch v1 off when that number is near zero, not just because the calendar says so.

**3. Tell people directly.** Headers are for programs. Humans need an email, a changelog entry, a note in the docs. If the phone app is yours, ship an update that moves to v2 *before* the sunset.

**4. Switch it off kindly.** From the sunset, the middleware answers **410 Gone** with a problem saying what happened and where to go. A clear 410 is far better than a confusing 404 or, worse, quietly sending v2 data to a v1 client. Two tests check both sides of the date, at the bottom of `deprecation.rs`:

```rust
    async fn ask_at(now: &str) -> Response {
        let app = Router::new()
            .route("/menu", get(|| async { "the menu" }))
            .layer(middleware::from_fn_with_state(policy_at(now), deprecated));
        app.oneshot(Request::get("/menu").body(Body::empty()).unwrap()).await.unwrap()
    }

    #[tokio::test]
    async fn before_the_sunset_it_works_and_warns() {
        let response = ask_at("2027-01-15T12:00:00Z").await;
        assert_eq!(response.status(), StatusCode::OK);
        assert_eq!(response.headers()["sunset"], "Tue, 01 Jun 2027 00:00:00 GMT");
    }

    #[tokio::test]
    async fn from_the_sunset_it_is_gone() {
        let response = ask_at("2027-06-01T00:00:00Z").await;
        assert_eq!(response.status(), StatusCode::GONE);
    }
```

(`policy_at(now)` builds v1's policy with `Clock::fixed` stopped at `now`.) **`oneshot`** sends one request through a router and gives back the response, with no network and no port: a `Router` is a Tower `Service`, and `tower::ServiceExt::oneshot` calls it once. It needs tower's `util` feature: `cargo add tower --features util`. [[backend/frameworks/axum/04-who-can-do-what/034-testing-1|Testing 1]] builds the whole-app tests on it.

`cargo test` now runs 11: the database tests from the data lessons, the unit tests, and these two.

## Seeing v1 retired
<!-- bite: 97cfb619-a627-4cc8-a512-d1177b6b63ae -->

The deprecation, the warning headers, and the day the sunset passes.

![Retiring v1: deprecated 1 December 2026, every v1 answer carries Deprecation @1796083200, Sunset Tue 01 Jun 2027 (182 days later) and a Link to the moving-to-v2 guide, and who still calls v1 is counted from the log line; on 1 June 2027 the same routes answer 410 Gone, while v2 answers as usual with no deprecation headers](../../../images/ax-sunset.svg)

## The Rust in this lesson
<!-- bite: e3c2c9ba-e52b-425f-a75a-071070d44084 -->

1. **`Router::nest` and `Router::merge`**: nest a version under its prefix, and merge the same router at the root too, so the old unversioned paths keep serving v1. Inside a nest, **`OriginalUri`** for the full path.
2. **`Timestamp::strftime`, `as_second`, and parsing a `Timestamp` from text with `.parse()?`**: the `Deprecation`/`Sunset` header values, and a policy built from two fixed dates. (Traits, associated types, `PhantomData` and the recursive error walk are [[backend/frameworks/axum/03-designing-the-api-properly/021-versioning-2|Versioning 2]]'s list.)
3. **`tower::ServiceExt::oneshot`**: one request through a router, in a test. Needs tower's `util` feature.

## Your project so far
<!-- bite: 2a301c8d-0364-4102-8dce-c86ab69982dc -->

```text
mama-put/
├── Cargo.toml             ← tower + util
└── src/
    ├── main.rs            ← + the v1 Deprecation policy (1 Dec 2026 → 1 Jun 2027)
    ├── lib.rs             ← AppState.v1; v1 nested /v1 (deprecated, also at the root) and /v2
    └── http/
        └── deprecation.rs ← NEW: Deprecation, deprecated (headers, then 410), 2 oneshot tests
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 334d8956-b35d-4ced-8d23-b36f4d8a82bd -->

1. **Breaking the unversioned paths.** Clients use `/menu`. Keep serving it, as v1.
2. **Defaulting to the newest version** when a client doesn't say. Every new version then breaks every old client.
3. **Header versioning without `Vary`.** A cache hands the v2 answer to a v1 client.
4. **Switching a version off by date alone.** Measure who's still using it.
5. **A 404 after the sunset.** Say 410 Gone, and where to go.
6. **Trusting `req.uri()` inside a nested router.** The prefix is gone; use `OriginalUri`.

(A `match version` inside handlers, pasted per-version handlers, and silently vanishing nested errors are [[backend/frameworks/axum/03-designing-the-api-properly/021-versioning-2|Versioning 2]]'s mistakes.)

## Check your understanding
<!-- bite: 97df16f0-f21f-4423-8c74-b0fb35f0c3ba -->

Try each one before you open the answer. (The trait, turbofish, `PhantomData` and nested-error questions are [[backend/frameworks/axum/03-designing-the-api-properly/021-versioning-2|Versioning 2]]'s quiz now.)

1. <!-- q: open id="d267d8a6" -->
   Why is the v1 router both nested under `/v1` and merged at the root?

   <details><summary>Answer</summary>

   Nested under `/v1` for clients that ask for v1 by name, and merged at the root because clients from before versioning call `/menu` and `/orders`, and those are v1. Both go through v1's deprecation layer.

   </details>

2. <!-- q: open id="45700849" -->
   What does `deprecated` log, and why is that line important for retiring v1?

   <details><summary>Answer</summary>

   The version, the full path and the client's user agent, for every v1 request. Counting those lines ([[backend/frameworks/axum/08-production/079-observability-3|Observability 3]] makes it a metric) tells you who still uses v1, so you can switch it off when almost nobody does, not just when the date comes.

   </details>

3. <!-- q: mcq id="012ce20c" -->
   After this lesson, a client calls `GET /menu/2` — no version anywhere in the path. What does it get?

   - [x] The v1 shape (`priceNaira`), because the v1 router is also merged at the root
   - [ ] The v2 shape, because new clients are the default
   - [ ] A 404, because unversioned paths were retired
   - [ ] Whichever version it asked for last time, from a cookie

   <details><summary>Answer</summary>

   The v1 shape. Clients from before versioning call `/menu` and `/orders`; those paths *are* v1, so the same v1 router (deprecation layer included) is merged at the root as well as nested under `/v1`. A route clients use is a promise.

   </details>

4. <!-- q: open id="06e48fbf" -->
   The sunset tests run the middleware against a fixed `Clock`. Why fixed, rather than the system clock?

   <details><summary>Answer</summary>

   So both sides of the date can be checked now: ask at 15 January 2027 and it works and warns; ask at 1 June 2027 and it answers 410. With the system clock you'd have to wait for the sunset to test the sunset — or never test it at all.

   </details>

5. <!-- q: mcq id="6fb0f2a6" -->
   If you chose the version from an `Api-Version` header instead of the path, what must responses also carry?

   - [x] `Vary: Api-Version`, so caches know the answer depends on that header
   - [ ] `Deprecation: @1796083200`, on every newer version too
   - [ ] `Sunset` with next year's date
   - [ ] A `Link` header to the guide

   <details><summary>Answer</summary>

   `Vary: Api-Version`. Without it a cache can hand a cached v2 answer to a v1 client (or the reverse), because nothing in the URL differs. With path versioning the URLs differ, so no `Vary` is needed — one of the quiet reasons it's popular.

   </details>

## Practice
<!-- bite: 9d6a123e-d981-42ed-acb7-43d14d62c2e8 -->

1. Add a `description: Option<String>` to dishes, in **both** versions, without a new version. Which kind of change from [[backend/frameworks/axum/03-designing-the-api-properly/020-versioning-1|Versioning 1]] step 1 is it, and what does `deny_unknown_fields` mean for clients that send it to an old server?
2. Make the `Deprecation` log line skip the user agent when it's empty, and add `version` to the request's span instead of each line.
3. Choose the version from an `Api-Version` header instead: a `from_fn` middleware that reads it (default `1`), and calls one of two routers, built from the same `menu::router::<_, V1>` and `::<_, V2>`. Send `Vary: Api-Version`. What's harder to see in the logs now?
4. Set the sunset to yesterday in `main`, and check every v1 path, including `/menu`, now answers 410 with the guide's link, while v2 is untouched.

**Done when** v1 and v2 are served side by side by the same generic handlers — v1 under `/v1` and at the old unversioned paths, v2 under `/v2` — every v1 response carries `Deprecation`, `Sunset` and `Link`, v1 answers 410 after its sunset, and `cargo test` passes.

## Before moving on
<!-- bite: 595245ac-5160-42ce-8480-e2a4e912ac2b -->

Mama Put can now change without breaking anyone. The code has its own types, each version has its shapes, the handlers are written once with the compiler making one copy per version, and both versions run side by side. v1 tells every client when it's going, logs who still uses it, and leaves politely on the date.

The phone team has a new question, though: "what exactly does v2 send and accept?" Right now the honest answer is "read the Rust". Next lesson: API docs, with an OpenAPI description generated from the same types the handlers use, so the docs can't drift from the code.

**Next:** [[backend/frameworks/axum/03-designing-the-api-properly/023-api-docs-1|API Docs with OpenAPI 1: Schemas That Describe Themselves]]. Schemas derived from the real wire types, so they can't describe a field the code doesn't send.

## Related
<!-- bite: 55189913-64a1-4115-9f25-7d296325bc6c -->

- [[backend/frameworks/axum/03-designing-the-api-properly/021-versioning-2|Previous: Versioning 2]]
- [[backend/frameworks/axum/03-designing-the-api-properly/023-api-docs-1|Next: API Docs]]
- [[backend/frameworks/net-http/03-designing-the-api-properly/021-versioning-1|The same lesson in net/http]] — a `Version` value passed to handlers, and a mux inside a mux
- [[backend/03-api-engineering/index|API Design]] — resources, and what makes a change breaking

## About this lesson
<!-- bite: 60d4bc48-9d9b-4963-8679-4554b985249b -->

- **Not run yet:** split from [[backend/frameworks/axum/03-designing-the-api-properly/021-versioning-2|Versioning 2]] on 2026-12-12 (his call, as it had grown past the ~3,300-word rule at 4,983 words): steps 6–7 and their pictures moved here verbatim, with new front matter and split endings; 022–098 renumbered +1 in the same change. Brought to the standard with [[backend/frameworks/axum/03-designing-the-api-properly/021-versioning-2|Versioning 2]] the same day, without running the code again.
- **Level:** Advanced. Lesson 22, part 3 of 3 on versioning, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.85 or later, Axum 0.8, validator 0.21 and jiff 1.0. Covers v1 nested under `/v1` and merged at the root (the old unversioned paths stay v1), v2 under `/v2`, `OriginalUri` inside nested routers, what header versioning would need (`Vary`, defaulting to the oldest), and a deprecation middleware with `Deprecation`, `Sunset` and `Link` headers, a per-request log line to count v1's users, and a 410 after the sunset tested with a fixed clock and `oneshot`. The version trait and generic handlers are in [[backend/frameworks/axum/03-designing-the-api-properly/021-versioning-2|Versioning 2]].
- **Written:** split from the old lesson *Versioning* on 2026-12-10 into 2 parts; this part (steps 6–7) split again on 2026-12-12 into parts 2 and 3 of 3.