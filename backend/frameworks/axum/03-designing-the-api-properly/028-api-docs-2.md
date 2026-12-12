---
id: 1bbbb89c-85ab-4c1c-80db-887944d12ff0
---

# API Docs with OpenAPI 2: Building, Serving and Checking the Document

[[backend/frameworks/axum/03-designing-the-api-properly/027-api-docs-1|API Docs 1]] gave every v2 body a schema derived from its real type. But a schema alone says nothing about where routes live, what they take, or how they fail. How do the routes join the document — and how do you know the document still tells the truth?

## Before you start
<!-- bite: 0e4c6edf-db7a-44e8-8164-9107bfb30a99 -->

You should have:

1. Finished [[backend/frameworks/axum/03-designing-the-api-properly/027-api-docs-1|API Docs 1]], so the v2 wire types derive `ToSchema` and `cargo test` passes.
2. [[backend/frameworks/axum/03-designing-the-api-properly/025-versioning-2|Versioning 2]]'s generic handlers in mind: `#[utoipa::path]` describes one concrete function, and ours are `get_one::<V>` — step 2 works around that.

After this lesson you will be able to:

1. Describe routes with `#[utoipa::path]`, including parameters, problem responses and security.
2. Gather paths and schemas into one document, define its security scheme, and serve the spec as JSON and as a Scalar docs page.
3. Write a contract test that fails when the docs describe a route the app doesn't have.

## What an OpenAPI document holds
<!-- bite: f31ef366-078b-4250-b096-93419e0b82db -->

**An OpenAPI document holds every operation of an API — its path and method, its parameters, its request and response bodies, its failures and its security — in one machine-readable file that serves people (a docs page) and programs (generated clients) from the same source.**

This is part 2 of 2. We describe the nine v2 operations, gather paths and schemas into one document, serve it at `/v2/openapi.json` and `/v2/docs`, and test that every documented operation is a real route.

## Where we stopped
<!-- bite: a7e51228-6924-4495-a184-b0e3ef036d16 -->

The schemas describe themselves now, derived from the real types. But nobody can see where anything lives: that a price is `{"amount", "currency"}` in kobo, that `sort` takes `-price`, that a bad body gets a problem with an `errors` list, and that `POST /v2/menu` needs a staff key — that knowledge is still spread across `versions.rs`, `handlers.rs`, `extract.rs` and `deprecation.rs`, in Rust only the team can read.

## Terms used in this lesson
<!-- bite: 2420083c-7fe7-4246-a79a-9eed317b58cd -->

1. **Operation**: This is one method on one path, like `GET /v2/menu/{id}`. The document below describes nine of them.
2. **`#[utoipa::path]`**: This is the attribute that describes one operation — its parameters, bodies, responses and security — on the function carrying it.
3. **Scalar**: This is the docs page we serve at `/v2/docs`: a web page that reads the spec and lets you try each operation from the browser.

## Step 2: the routes
<!-- bite: 978fd051-c6fc-4961-83f0-0afd07173dcf -->

Routes are described with **`#[utoipa::path(...)]`**, an attribute on a function. Normally it goes on the handler itself. Ours can't take it: our handlers are generic (`get_one::<V>`), and `#[utoipa::path]` describes one concrete function. So the routes are described in a module of their own, `src/docs.rs`, with one empty function per route, there only to carry the description. `pub mod docs;` in `lib.rs`.

```rust
//! The OpenAPI description of v2, served at `/v2/openapi.json` and drawn at `/v2/docs`.
//!
//! The schemas are derived from the real wire types, so they can't drift from what the handlers send.
//! The paths are described here, one empty function each, because the real handlers are generic over the
//! API version and `#[utoipa::path]` describes one concrete function. A test checks every path below is a
//! real route, so these can't drift either.
```

Getting one dish:

```rust
/// Get one dish
#[utoipa::path(
    get, path = "/v2/menu/{id}", tag = "menu",
    params(("id" = i64, Path, description = "the dish's id")),
    responses(
        (status = 200, description = "The dish", body = Envelope<DishV2>),
        (status = 404, description = "No such dish", body = Problem, content_type = "application/problem+json"),
    )
)]
pub fn get_dish() {}
```

1. **The doc comment's first line** becomes the route's summary; the rest, its description.
2. **`params`** lists each parameter: its name, Rust type, where it is (`Path` or `Query`) and a description.
3. **`responses`** lists every answer worth knowing about, including failures. The error responses say `content_type = "application/problem+json"`, [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors 1]]'s type, so a client knows to read them as problems.
4. **`body = Envelope<DishV2>`** names the real types. Rename a field in `DishV2` and the docs change with it.

The list shows query parameters, and the refusals [[backend/frameworks/axum/03-designing-the-api-properly/018-listing-1|Listing 1]] built:

```rust
/// List dishes
///
/// Filter, search, sort and page through the menu. Unknown parameters are refused.
#[utoipa::path(
    get, path = "/v2/menu", tag = "menu",
    params(
        ("limit" = Option<i64>, Query, description = "1 to 100; 20 if left out"),
        ("offset" = Option<i64>, Query, description = "skip this many first"),
        ("available" = Option<bool>, Query, description = "only dishes still available, or only finished ones"),
        ("special" = Option<bool>, Query, description = "only today's specials, or only the rest"),
        ("minPrice" = Option<i64>, Query, description = "in kobo"),
        ("maxPrice" = Option<i64>, Query, description = "in kobo"),
        ("q" = Option<String>, Query, description = "names containing this, any case"),
        ("sort" = Option<String>, Query, description = "comma-separated field names, `-` for biggest first: `-price,name`"),
        ("fields" = Option<String>, Query, description = "only these fields (and `id`): `name,price`"),
    ),
    responses(
        (status = 200, description = "A page of dishes", body = Page<DishV2, OffsetMeta>),
        (status = 400, description = "A parameter is unknown or out of range", body = Problem, content_type = "application/problem+json"),
    )
)]
pub fn list_dishes() {}
```

and the kitchen's routes say they need the staff key, with `security`:

```rust
/// Add a dish
#[utoipa::path(
    post, path = "/v2/menu", tag = "menu",
    request_body = NewDishV2,
    security(("staff_key" = [])),
    responses(
        (status = 201, description = "Added; `Location` says where it lives", body = Envelope<DishV2>),
        (status = 400, description = "The body isn't right; `errors` says which fields", body = Problem, content_type = "application/problem+json"),
        (status = 401, description = "No staff key, or the wrong one", body = Problem, content_type = "application/problem+json"),
    )
)]
pub fn add_dish() {}
```

The other six routes follow the same pattern: `change_dish`, `remove_dish`, `place_order`, `get_order`, `list_orders` and `set_order_status`. Each lists its real failures: `remove_dish` has the 409 for a dish with orders, `place_order` the 409 for a closed shop and the 422 for no plates left.

### Gathering it into one document

At the top of `docs.rs`:

```rust
#[derive(OpenApi)]
#[openapi(
    info(title = "Mama Put API", version = "2", description = "Order from Mama Put. Prices are in kobo: ₦1 is 100."),
    paths(list_dishes, get_dish, add_dish, change_dish, remove_dish, place_order, get_order, list_orders, set_order_status),
    components(schemas(DishV2, NewDishV2, DishChangesV2, Amount, Currency, OrderV2, NewOrder, Status, StatusChange, Problem, FieldError)),
    modifiers(&StaffKeyScheme),
    tags((name = "menu", description = "Mama's dishes"), (name = "orders", description = "Placing and cooking orders"))
)]
pub struct ApiDoc;

/// Says what the `staff_key` security in the paths below means: an `X-Staff-Key` header.
struct StaffKeyScheme;

impl Modify for StaffKeyScheme {
    fn modify(&self, openapi: &mut utoipa::openapi::OpenApi) {
        let components = openapi.components.get_or_insert_with(Default::default);
        components.add_security_scheme("staff_key", SecurityScheme::ApiKey(ApiKey::Header(ApiKeyValue::new("X-Staff-Key"))));
    }
}
```

1. **`#[derive(OpenApi)]`** on an empty struct builds the whole document. `ApiDoc::openapi()` returns it, ready to turn into JSON.
2. **`paths(...)`** lists the route functions; **`components(schemas(...))`** the types to describe.
3. **`modifiers(&StaffKeyScheme)`** runs our code on the document after it's built. The paths said `security(("staff_key" = []))`; this says what `staff_key` *is*. `get_or_insert_with(Default::default)` gets the document's components, making an empty set if there are none yet.

Only v2 is documented. v1 is deprecated, and the best docs for a deprecated version are a link to the next one. That's what its `Link` header already says.

## Step 3: serve the spec, and the docs page
<!-- bite: 828db471-8a29-424d-9724-ea3a9a9bd165 -->

In `app`, after the v2 router:

```rust
        .route("/v2/openapi.json", get(|| async { axum::Json(docs::ApiDoc::openapi()) }))
        .merge(Scalar::with_url("/v2/docs", docs::ApiDoc::openapi()))
```

with `use utoipa::OpenApi;` (the trait that gives `openapi()`) and `use utoipa_scalar::{Scalar, Servable};` at the top.

1. **`/v2/openapi.json`** sends the spec. Tools read this: the phone team's code generator, Postman, an AI assistant asked to write a client.
2. **`/v2/docs`** is a web page for people. **`Scalar::with_url`** returns a small router serving it; `merge` adds it to ours. The page itself is a little HTML that loads Scalar's script from a CDN and points it at the spec. ([[backend/frameworks/axum/04-who-can-do-what/034-security-1|Security 1]]'s security headers will need to allow that script.)

Open `http://localhost:8080/v2/docs` in a browser. Every route is there, grouped into "menu" and "orders", with the shapes, the limits, the examples, and a button to send a request. The phone team can try `POST /v2/menu` with a staff key from the page itself.

```bash
curl -s localhost:8080/v2/openapi.json | head -c 200
# {"openapi":"3.1.0","info":{"title":"Mama Put API","description":"Order from Mama Put. Prices are in kobo: ₦1 is 100.",...
```

## Step 4: what the phone team gets for free
<!-- bite: 746117bc-4417-4d2b-980c-80617198492e -->

With a spec, the phone team doesn't hand-write any of the networking code. A generator such as **openapi-generator** reads `/v2/openapi.json` and writes a typed client in Kotlin, Swift or TypeScript: a `Dish` class with an `Amount`, a `getDish(id)` method, the error type. When v2 gains a field, they regenerate. Testers point Postman or Bruno at the spec and get every request ready-made. And because the spec says which errors each route returns, the client knows that a 409 from `place_order` means "show 'the shop is closed'", not "something broke".

## Step 5: keep the spec honest
<!-- bite: 02aa49b7-225c-4ff6-8ed2-1a3eae25d4b9 -->

The schemas can't drift: they're derived from the types the handlers use. The paths can: they're written by hand in `docs.rs`. Rename a route in `handlers.rs`, forget `docs.rs`, and the docs send the phone team to an address that doesn't exist.

So a test checks every documented path is a real route. At the bottom of `docs.rs`:

```rust
    /// Every path and method in the docs must be a real route. It may refuse (no key, no such dish),
    /// but it must never be "no such route" or "wrong method".
    #[sqlx::test]
    async fn every_documented_route_is_real(pool: PgPool) {
        let app = app(pool);
        let spec = ApiDoc::openapi();
        let mut checked = 0;
        for (path, item) in &spec.paths.paths {
            let methods = [("GET", &item.get), ("POST", &item.post), ("PATCH", &item.patch), ("DELETE", &item.delete)];
            for (method, operation) in methods {
                if operation.is_none() {
                    continue;
                }
                let request = Request::builder().method(method).uri(path.replace("{id}", "1")).body(Body::empty()).unwrap();
                let response = app.clone().oneshot(request).await.unwrap();
                let body = to_bytes(response.into_body(), usize::MAX).await.unwrap();
                let code = serde_json::from_slice::<serde_json::Value>(&body).ok().and_then(|v| v["code"].as_str().map(String::from));
                assert!(
                    !matches!(code.as_deref(), Some("route-not-found" | "method-not-allowed")),
                    "{method} {path} is in the docs but isn't a route"
                );
                checked += 1;
            }
        }
        assert_eq!(checked, 9, "every documented operation was checked");
    }
```

(`app(pool)` at the top of the test module builds the real app with real Postgres stores, like `main` does.)

1. **It reads the spec it's testing.** For each path, it looks at which methods the spec documents.
2. **It sends each one to the whole app** with [[backend/frameworks/axum/03-designing-the-api-properly/025-versioning-2|Versioning 2]]'s `oneshot`: the real router, every layer, a fresh database. `{id}` becomes `1`.
3. **Any answer is fine except two.** A 401 (no staff key), a 404 for dish 1 (an empty database), a 400 (no body): all prove the route exists. Only [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors 1]]'s `route-not-found` and `method-not-allowed` codes mean the docs are wrong.
4. **`Some("route-not-found" | "method-not-allowed")`** is an **or-pattern**: either string matches.
5. **`assert_eq!(checked, 9)`** checks the test really checked something. A test that loops over nothing passes, and proves nothing.

I misspelt one path in the docs on purpose, `/v2/dishes/{id}`, and ran it:

```text
thread 'docs::tests::every_documented_route_is_real' panicked at src/docs.rs:224:17:
GET /v2/dishes/{id} is in the docs but isn't a route
```

It doesn't check the other way (a route that's missing from the docs), because Axum's `Router` can't list its routes. The `checked == 9` line is a nudge: add a route, and you'll update the number, and remember why.

## Seeing the document kept honest
<!-- bite: a131e930-2f5b-413c-848f-d0f9f7eb9126 -->

The two halves of the document, the page and the spec they feed, and the test that sends all nine operations to the real app.

![docs.rs describes nine v2 operations on empty functions, because the real handlers are generic; ApiDoc gathers them with schemas derived from the real wire types and serves /v2/openapi.json plus a Scalar page at /v2/docs; the contract test sends each documented operation to the real app and fails only on route-not-found or method-not-allowed — a 401 or a dish-missing 404 proves the route exists](../../../images/ax-openapi-docs.svg)

## The Rust in this lesson
<!-- bite: ff30a6a2-f018-4ff5-ade5-75e239d800fc -->

1. **`#[utoipa::path(...)]`**: an attribute describing a route, placed on a function. (Schemas — `#[derive(ToSchema)]`, `#[schema(...)]`, generic `Envelope<DishV2>` — are [[backend/frameworks/axum/03-designing-the-api-properly/027-api-docs-1|API Docs 1]]'s list.)
2. **`#[derive(OpenApi)]` with `#[openapi(...)]`**: gather paths and schemas into one document; `ApiDoc::openapi()` builds it.
3. **The `Modify` trait**: run your own code on the generated document.
4. **`Option::get_or_insert_with`**: get what's inside, putting a value in first if there's none.
5. **Bringing a trait into scope for its method, `use utoipa::OpenApi;`**, so `ApiDoc::openapi()` exists.
6. **Or-patterns, `Some("a" | "b")`**.
7. **`axum::body::to_bytes`**: read a whole response body in a test.

## Your project so far
<!-- bite: 561725ae-2926-4667-9459-c811c5501d35 -->

```text
mama-put/
└── src/
    ├── lib.rs             ← + pub mod docs; /v2/openapi.json and /v2/docs
    └── docs.rs            ← NEW: ApiDoc, StaffKeyScheme, nine #[utoipa::path] descriptions, 1 test
```

Only the new files are shown. (The `ToSchema` derives and exports are [[backend/frameworks/axum/03-designing-the-api-properly/027-api-docs-1|API Docs 1]]'s tree.)

## Common mistakes
<!-- bite: e89e3408-b44e-4a51-8386-49f75b6dbf1f -->

1. **Documenting only the happy path.** The phone team needs the 400s, 404s, 409s and 422s most of all.
2. **Leaving out `content_type` on error responses.** Then the docs say errors are `application/json`, and a strict client won't parse them as problems.
3. **A test that loops over an empty list.** It passes forever. Count what was checked.
4. **Documenting a deprecated version as if it were current.** Point to the new one instead.

(Hand-written wiki docs, a copy of a type just for the docs, and limits that disagree with validator's are [[backend/frameworks/axum/03-designing-the-api-properly/027-api-docs-1|API Docs 1]]'s mistakes.)

## Check your understanding
<!-- bite: 574c5d07-720a-4ad3-850b-88c0c645e0ed -->

Try each one before you open the answer. (The spec-first and `ToSchema` questions are [[backend/frameworks/axum/03-designing-the-api-properly/027-api-docs-1|API Docs 1]]'s quiz now.)

1. <!-- q: open id="5a9af8ee" -->
   Why are our routes described on empty functions in `docs.rs`, not on the handlers?

   <details><summary>Answer</summary>

   Because our handlers are generic over the API version, and `#[utoipa::path]` describes one concrete function. The empty functions carry the descriptions, and a test makes sure each one matches a real route.

   </details>

2. <!-- q: open id="15026c09" -->
   What does `modifiers(&StaffKeyScheme)` add that the paths' `security(...)` can't?

   <details><summary>Answer</summary>

   The definition of `staff_key`: that it's an API key sent in the `X-Staff-Key` header. The paths only say they need `staff_key`; the security scheme says what that is.

   </details>

3. <!-- q: open id="fa06bfda" -->
   Why does the error response say `content_type = "application/problem+json"`?

   <details><summary>Answer</summary>

   Because that's what [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors 1]]'s `write_problems` really sends for every error. A client generated from the spec needs to know error bodies are problem details, not ordinary JSON.

   </details>

4. <!-- q: open id="1779988d" -->
   The docs test accepts a 401 or a 404 as a pass. Why is that right?

   <details><summary>Answer</summary>

   Because the test only asks "is this a real route?". A 401 (no staff key) or a 404 for a dish that doesn't exist in an empty test database proves the route was found and ran. Only `route-not-found` and `method-not-allowed` mean the route itself doesn't exist.

   </details>

5. <!-- q: open id="86a216c8" -->
   What drift can the docs test not catch, and why?

   <details><summary>Answer</summary>

   A route that exists in the app but is missing from the docs. Axum's `Router` can't list its routes, so the test can only start from the spec.

   </details>

## Practice
<!-- bite: f3fce5ad-53a7-48a2-b74c-58266caa21cb -->

1. Describe `GET /v2/menu/specials` too, with `deprecated = true` in its `#[utoipa::path]`, and its description pointing to `GET /v2/menu?special=true&available=true`. Update the test's count.
2. Add `example`s to `NewDishV2`, so the docs page fills in a sensible body when you press "try it".
3. Generate a TypeScript client from `/v2/openapi.json` with `npx @openapitools/openapi-generator-cli generate -i http://localhost:8080/v2/openapi.json -g typescript-fetch -o client`, and read the `DishV2` it wrote.
4. Add the `Deprecation`, `Sunset` and `Link` headers to a hand-written note in the spec's `info.description`, explaining v1's retirement.

(The test that `Amount`'s schema limits match validator's range is [[backend/frameworks/axum/03-designing-the-api-properly/027-api-docs-1|API Docs 1]]'s practice now.)

**Done when** `/v2/openapi.json` serves an OpenAPI 3.1 document whose schemas come from the real v2 wire types, every v2 route is described with its parameters, failures and security, `/v2/docs` shows it in a browser, and a test fails when a documented route doesn't exist.

## Before moving on
<!-- bite: 714b799b-f1a8-4c40-863b-43723a1f0f63 -->

Mama Put describes itself now. The phone team reads the docs page, generates a client from the spec, and knows every way each route can fail. The shapes are derived from the code, and the routes are checked by a test, so the description stays true.

But the security it describes is a shared password. Every kitchen worker has the same staff key, and customers have no identity at all: anyone can read anyone's order, and there's no "my orders". Next lesson: authentication, with accounts, passwords stored properly, short-lived tokens, and an `AuthUser` extractor that makes "this handler needs a logged-in user" something the compiler checks.

**Next:** [[backend/frameworks/axum/04-who-can-do-what/029-authentication-1|Authentication 1]]. Accounts, passwords stored properly, and the staff key retired in favour of logins.

## Related
<!-- bite: d35d08d9-5e78-496b-ba0e-d2cd2e75ba4e -->

- [[backend/frameworks/axum/03-designing-the-api-properly/027-api-docs-1|Previous: API Docs 1]]
- [[backend/frameworks/axum/04-who-can-do-what/029-authentication-1|Next: Authentication]]
- [[backend/frameworks/net-http/03-designing-the-api-properly/023-api-docs-1|The same lesson in net/http]] — spec-first: YAML, generated types, and a contract test
- [[backend/03-api-engineering/index|API Design]] — what makes an API pleasant to build against
- [[backend/frameworks/axum/03-designing-the-api-properly/024-versioning-1|Versioning]] — the v2 wire types these schemas come from

## About this lesson
<!-- bite: 0f328851-967c-4a2c-98a2-bf9a937606a3 -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, Before/What/Where/Terms front matter, picture, tagged quiz split from part 1, stale "lesson N" mentions now named links, `**Next:**` and Previous hand-offs, About corrected) without running the code again.
- **Level:** Intermediate. Lesson 24, part 2 of 2 on API docs, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.85 or later, Axum 0.8, utoipa 6 and utoipa-scalar 0.4. Covers `#[utoipa::path]` with path and query parameters, problem-details error responses (`application/problem+json`) and security, describing generic handlers on empty functions in `docs.rs`, `#[derive(OpenApi)]` and a `Modify` for the staff-key security scheme, serving the spec at `/v2/openapi.json` and a Scalar docs page at `/v2/docs`, what a client generator gives the phone team, and a contract test that sends every documented operation (9) to the real app and fails on a route that doesn't exist. Schemas deriving themselves are in [[backend/frameworks/axum/03-designing-the-api-properly/027-api-docs-1|API Docs 1]].
- **Written:** split from the old lesson *API Docs* on 2026-12-10 into 2 parts; this is part 2. Brought to the standard on 2026-12-12.
