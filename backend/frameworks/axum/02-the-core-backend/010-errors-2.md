---
id: 2182a858-cfc1-4876-9291-7f1194085124
---

# Errors and Structured Responses 2: One Error Handler

Part 1 gave every error one type and one written shape — but the body still can't name the request, an unknown route answers empty, and a panic says "Service panicked" in plain text. So how does the request ID reach the response, the error body and every log line, and how do the answers nobody wrote a handler for get the same shape?

## Before you start
<!-- bite: 60d17feb-2a40-441b-b7f7-380890b4eed8 -->

You should have:

1. Finished [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors and Structured Responses 1: One Shape, in Business Words]], so every handler and extractor refuses with `ApiError` and `write_problems` writes the body.
2. Met layers and their order in [[backend/frameworks/axum/02-the-core-backend/004-middleware|Middleware]]; this lesson rebuilds the whole stack.

After this lesson you will be able to:

1. Give every request an ID that's in the response header, the error body and — through a tracing span — every log line about it.
2. Answer unknown routes, wrong methods, panics and timeouts in the same problem shape.
3. Wrap every success in `{"data": ...}`.
4. Read a stack of layers written with `ServiceBuilder`, outermost first, and say why each layer sits where it does.

## What one error handler means
<!-- bite: ea7b8f04-e2f1-437d-a627-4a28f3b19c6a -->

**One error handler means there is exactly one place where an error becomes a response body, and every path that can fail — handler, extractor, guard, fallback, panic catcher, timeout — goes through it.**

This is part 2 of 2 on structured responses. Part 1 built the error type and the writer; here we give requests IDs and spans, catch the answers nobody wrote, envelope the successes, and put the whole stack in one readable list.

## Where we stopped
<!-- bite: 7ef50ce7-6915-4472-85c1-ce0ac0e53346 -->

Part 1 ended with shapes but no thread between them. A missing dish is a proper problem body, but it has no `requestId` to quote. An unknown route is an empty 404, a panic is plain text, a timeout is a bare 408, and successes are still bare JSON. And the log lines about a request carry nothing that ties them together.

## Terms used in this lesson
<!-- bite: 033ef90f-5524-4dcd-b70c-0e25cf9b660a -->

1. **Request ID**: This is a unique label given to each request when it arrives, sent back in the `X-Request-Id` header and written on every log line about it.
2. **Span**: This is `tracing`'s name for a piece of work with a start and an end, like one request. Fields on a span (the request ID) appear on every log line recorded inside it.
3. **Envelope**: This is a fixed wrapper around every success, here `{"data": ...}`, so successes and errors are told apart by shape, and there's room to add things later (paging links, in [[backend/frameworks/axum/03-designing-the-api-properly/018-listing-1|Listing 1]]).
4. **Fallback**: This is the handler a router calls when no route matches.

## Step 5: request IDs, and `TraceLayer`
<!-- bite: ff361184-53ca-4f11-8394-68c8fd00488b -->

Two layers from tower-http handle the ID:

1. **`SetRequestIdLayer::x_request_id(MakeRequestUuid)`**, outermost: if the request has no `X-Request-Id` header, it makes one, a random **UUID**, a 128-bit number written as 36 characters that's unique for all practical purposes, and puts it on the request. If the request already has one (a phone app that makes its own, or another of our services in [[backend/frameworks/axum/07-more-than-one-service/073-calling-services-safely-1|Calling Other Services Safely 1]]), it keeps it, so one ID can follow a request across systems.
2. **`PropagateRequestIdLayer::x_request_id()`**: copies the ID onto the response's headers, so the client can see it.

And the logger. [[backend/frameworks/axum/02-the-core-backend/004-middleware|Middleware]] wrote `log_requests` by hand; now **`TraceLayer`** takes over. Delete `log_requests` from `src/http/mod.rs`. In `src/lib.rs`:

```rust
        .layer(
            TraceLayer::new_for_http()
                .make_span_with(request_span)
                .on_response(DefaultOnResponse::new().level(Level::INFO)),
        )
```

with a small function at the bottom of `lib.rs`:

```rust
/// One span per request, so every log line inside it carries the request ID.
fn request_span<B>(req: &Request<B>) -> tracing::Span {
    let request_id = req.headers().get("x-request-id").and_then(|v| v.to_str().ok()).unwrap_or("");
    info_span!("request", method = %req.method(), path = req.uri().path(), request_id)
}
```

1. **`TraceLayer` opens a span for each request**, made by `request_span`, and closes it when the response is sent. The span has the method, path and request ID as fields.
2. **Every log line recorded inside the span carries those fields**, without anyone passing the ID around. `ApiError::internal`'s `tracing::error!` runs inside a handler, inside the span, so its line has the request ID on it. That's the whole point: the customer quotes the ID from the error, you search the log for it, and you have every line about that request.
3. **`on_response(...level(Level::INFO))`** logs one line when each response goes out, with its status and how long it took, the same job `log_requests` did. (tower-http's default level is `DEBUG`, which our filter, `mama_put=info,tower_http=info`, would hide.)
4. **`fn request_span<B>`** is generic over the body type, because `TraceLayer` calls it with whatever body the request has. We only read the head.

## Step 6: unknown routes, wrong methods, panics and timeouts
<!-- bite: 384e51c5-4799-4d56-8bcd-5681841cfe7a -->

Four answers that our handlers never wrote. Each one becomes an `ApiError`, so `write_problems` gives it the same shape.

**Unknown routes and wrong methods**, in `src/http/error.rs`:

```rust
/// For routes that don't exist.
pub async fn route_not_found() -> ApiError {
    ApiError::new(StatusCode::NOT_FOUND, "route-not-found", "Route not found", "There's nothing at this address.")
}

/// For routes that exist, called with a method they don't answer.
pub async fn method_not_allowed() -> ApiError {
    ApiError::new(
        StatusCode::METHOD_NOT_ALLOWED,
        "method-not-allowed",
        "Method not allowed",
        "This address doesn't answer that method.",
    )
}
```

They're handlers like any other: async functions that return something that can be a response. In `app`, after the merges:

```rust
        .fallback(http::route_not_found)
        .method_not_allowed_fallback(http::method_not_allowed)
```

`method_not_allowed_fallback` applies to every route registered *before* it, so it goes after the `merge` calls.

**Panics.** [[backend/frameworks/axum/02-the-core-backend/004-middleware|Middleware]]'s `CatchPanicLayer::new()` answers "Service panicked" in plain text. `CatchPanicLayer::custom(...)` takes a function that makes the response instead:

```rust
/// For `CatchPanicLayer`: a panic is a bug, so it's an internal error, and its message is logged.
pub fn panic_response(panic: Box<dyn std::any::Any + Send>) -> Response {
    let message = panic
        .downcast_ref::<&str>()
        .map(|s| s.to_string())
        .or_else(|| panic.downcast_ref::<String>().cloned())
        .unwrap_or_else(|| "a panic with no message".to_string());
    ApiError::internal(format!("handler panicked: {message}")).into_response()
}
```

1. **`Box<dyn std::any::Any + Send>`**: a panic can carry any value at all, so Rust hands it over as "something; find out what". **`Any`** is the trait for "a value whose type you can ask about at run time".
2. **`downcast_ref::<&str>()`** asks "is it a `&str`?" and gives `Some(&the_str)` if so. `panic!("literal")` carries a `&str`; `panic!("{x}")` and an index out of bounds carry a `String`. So we try one, `or_else` the other, and give up politely.
3. **`ApiError::internal(...)`** logs the message and gives the client the fixed sentence. A panic is a bug, and a bug's details are ours.

**Timeouts** you've seen: `write_problems` turns the bare 408 into a problem.

## Step 7: every success in an envelope
<!-- bite: 8ec615d4-f0b8-4f93-ac4c-0bcbc1cf18f2 -->

Errors have one shape; successes should too. In `src/http/error.rs` (it's the "what a response looks like" module now):

```rust
/// Every success has the same shape: `{"data": ...}`.
pub struct Data<T>(pub T);

#[derive(Serialize)]
struct Envelope<T> {
    data: T,
}

impl<T: Serialize> IntoResponse for Data<T> {
    fn into_response(self) -> Response {
        Json(Envelope { data: self.0 }).into_response()
    }
}
```

Handlers return `Data(...)` where they returned `Json(...)`:

```rust
async fn list(State(menu): State<MenuService>, Query(params): Query<ListParams>) -> Data<Vec<Dish>> {
    Data(menu.list(params.available))
}
```

and `(StatusCode::CREATED, location, Data(dish))` for the two that create something. `remove` still returns a bare `204 No Content`: no body, so no envelope.

Why bother? Three reasons. A client can tell success from failure by shape, not just status. There's room beside `data` for things that aren't the data: [[backend/frameworks/axum/03-designing-the-api-properly/018-listing-1|Listing 1]] adds paging links there. And it's the same on every route, so a client's code to unwrap it is written once.

## Step 8: the whole stack, with `ServiceBuilder`
<!-- bite: 8e8995ed-304f-4c62-97d6-712fccc79a3e -->

Here's all of `src/lib.rs`:

```rust
//! Mama Put API: the menu and orders for a roadside food seller.

pub mod clock;
pub mod http;
pub mod menu;
pub mod orders;

use std::time::Duration;

use axum::{
    Router,
    extract::{DefaultBodyLimit, FromRef},
    http::{Request, StatusCode},
    middleware,
    routing::get,
};
use tower::ServiceBuilder;
use tower_http::{
    catch_panic::CatchPanicLayer,
    request_id::{MakeRequestUuid, PropagateRequestIdLayer, SetRequestIdLayer},
    timeout::TimeoutLayer,
    trace::{DefaultOnResponse, TraceLayer},
};
use tracing::{Level, info_span};

/// Everything the handlers need, built once in `main` (or in a test).
#[derive(Clone, FromRef)]
pub struct AppState {
    pub menu: menu::MenuService,
    pub orders: orders::OrderService,
    pub staff_key: http::StaffKey,
}

/// Builds the whole app from what it's given. Builds nothing real itself.
pub fn app(state: AppState) -> Router {
    let layers = ServiceBuilder::new()
        // Outermost first: each line wraps everything below it.
        .layer(SetRequestIdLayer::x_request_id(MakeRequestUuid))
        .layer(
            TraceLayer::new_for_http()
                .make_span_with(request_span)
                .on_response(DefaultOnResponse::new().level(Level::INFO)),
        )
        .layer(PropagateRequestIdLayer::x_request_id())
        .layer(middleware::from_fn(http::write_problems))
        .layer(CatchPanicLayer::custom(http::panic_response))
        .layer(TimeoutLayer::with_status_code(StatusCode::REQUEST_TIMEOUT, Duration::from_secs(10)))
        .layer(DefaultBodyLimit::max(16 * 1024));

    Router::new()
        .route("/", get(|| async { "Mama Put is open!" }))
        .merge(menu::router(state.staff_key.clone()))
        .merge(orders::router(state.staff_key.clone()))
        .fallback(http::route_not_found)
        .method_not_allowed_fallback(http::method_not_allowed)
        .with_state(state)
        .layer(layers)
}
```

(with `request_span` from step 5 at the bottom).

[[backend/frameworks/axum/02-the-core-backend/004-middleware|Middleware]] warned that a chain of `router.layer(...)` calls reads **bottom up**: the last one added is the outermost. **`ServiceBuilder` reads top down**: the first `.layer` is the outermost, and each line wraps everything below it. With seven layers, top down is much easier to check. Then `.layer(layers)` puts the whole stack on the router at once.

Read it as a request travelling in:

1. **Set the request ID** first, so everything after can see it.
2. **`TraceLayer`** opens the span, with the ID in it. Everything inside is logged under that ID, and it logs every response, whatever made it.
3. **Propagate the ID** onto the response on the way out.
4. **`write_problems`** turns any `ApiError` from inside into a body. It's outside the panic catcher and the timeout, so their answers get the shape too.
5. **Catch panics**, turning them into `ApiError::internal`.
6. **Time out** after ten seconds.
7. **Limit bodies** to 16 KB.

Then the router, then (for writes) `kitchen_only`, then the handler.

Every position has a reason. Move `write_problems` inside `CatchPanicLayer`, and panics come out as an empty 500, because the panic flies straight out through `write_problems` (its "after" code never runs, [[backend/frameworks/axum/02-the-core-backend/004-middleware|Middleware]]). Move `TraceLayer` above `SetRequestIdLayer`, and the span is made before there's an ID to put in it.

## Seeing the whole stack
<!-- bite: ce08f553-6ebd-419e-82fc-24f2cff43f3b -->

Here is the stack the way a request meets it:

![The ServiceBuilder stack, outermost first: SetRequestIdLayer makes the ID, TraceLayer opens a span carrying it, PropagateRequestId copies it to the response, write_problems writes every error body, then the panic catcher, the timeout and the 16 KB body limit, and only then the router and handler](../../../images/ax-layer-stack.svg)

## Trying it
<!-- bite: 30f757e5-21a1-49d6-b440-21ef4b26a7d5 -->

```bash
STAFF_KEY=sekret cargo run
```

```bash
curl -s localhost:8080/menu/2
# {"data":{"id":2,"name":"Beans and plantain","priceNaira":1200,"available":true,"special":false}}

curl -si localhost:8080/menu/99
# HTTP/1.1 404 Not Found
# content-type: application/problem+json
# x-request-id: 1f6c2b0e-...
# {"type":"https://mamaput.example/problems/dish-not-found","title":"Dish not found","status":404,
#  "detail":"there's no dish 99","code":"dish-not-found","requestId":"1f6c2b0e-..."}

curl -s localhost:8080/menu/abc
# {"type":".../problems/bad-path","title":"Address can't be read","status":400,"detail":"Invalid URL: Cannot parse `abc` to a `u64`",...}

curl -s localhost:8080/suya
# {"type":".../problems/route-not-found","title":"Route not found","status":404,...}

curl -si -X PUT localhost:8080/menu
# HTTP/1.1 405 Method Not Allowed
# content-type: application/problem+json
# allow: GET,HEAD,POST
# {"type":".../problems/method-not-allowed",...}

curl -s -X POST localhost:8080/menu -H 'x-staff-key: sekret' -H 'content-type: application/json' -d '{"name":"","priceNaira":0}'
# {"type":".../problems/invalid-fields","title":"Some fields aren't right","status":400,
#  "detail":"See `errors` for each field.","code":"invalid-fields","requestId":"...",
#  "errors":[{"field":"name","message":"must be 1 to 80 characters"},
#            {"field":"priceNaira","message":"must be from ₦1 to ₦1,000,000"}]}

curl -s -H 'x-request-id: from-the-app-123' localhost:8080/orders/7
# {..."code":"order-not-found","requestId":"from-the-app-123"}
```

And in the server's log, each line about a request is inside its span:

```text
INFO request{method=GET path="/menu/99" request_id="1f6c2b0e-..."}: tower_http::trace::on_response: finished processing request latency=0 ms status=404
```

Ask the customer for the request ID on their error, search the log for it, and you have the whole story. (All of the above is from a run of this lesson's code.)

One answer changed from [[backend/frameworks/axum/02-the-core-backend/004-middleware|Middleware]]. `PUT /menu/1` with no staff key used to be a 401, because the kitchen guard ran first. Now it's a **405**, with `allow: GET,HEAD,PATCH,DELETE`: `method_not_allowed_fallback` answers before any route's layers run. That tells a stranger which methods exist on the path, and that's fine. The [[backend/frameworks/axum/03-designing-the-api-properly/027-api-docs-1|API Docs]] publish exactly that to everyone. What matters is that `PATCH` and `DELETE` still need the key.

## The Rust in this lesson
<!-- bite: c5200e92-b28c-4809-9bc3-93429f8b56a3 -->

1. **`#[derive(FromRequestParts)]` with `#[from_request(via(...), rejection(...))]`**: Axum's derive for wrapping an existing extractor with your own rejection.
2. **Types with the same name as another crate's**: `crate::http::Path` beside `axum::extract::Path`; what you `use` decides which you mean.
3. **`Box<dyn Any + Send>` and `downcast_ref::<T>()`**: a value of unknown type, and asking at run time whether it's a `T`.
4. **`Option::or_else` and `unwrap_or_else`**: try another way only if the first gave nothing; build a default only if needed.
5. **Generic functions, `fn request_span<B>(req: &Request<B>)`**: work for any body type.
6. **`tracing::info_span!` with fields**, and spans: every event inside a span carries its fields.
7. **`tower::ServiceBuilder`**: layers listed outermost first, the opposite of a `.layer` chain.
8. **`fallback(...)` and `method_not_allowed_fallback(...)`**: handlers for the routes that aren't there, and for the methods a route doesn't answer — registered after the routes they cover.

The conversion machinery from part 1 — `From` with `?`, response extensions, a borrowing `Problem<'a>` — is listed in [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]].

## Your project so far
<!-- bite: 05e2e826-5eee-4011-8c4f-7eb32ec7d7b1 -->

```text
mama-put/
├── Cargo.toml             ← + tower; tower-http + trace, request-id
└── src/
    ├── main.rs
    ├── lib.rs             ← ServiceBuilder stack: request ID, TraceLayer, write_problems, panics, timeout, body limit;
    │                         fallback and method_not_allowed_fallback; request_span
    ├── clock.rs
    ├── http/
    │   ├── mod.rs         ← mod error, extract; StaffKey; kitchen_only answers with ApiError; log_requests gone
    │   ├── error.rs       ← ApiError, FieldError, write_problems, Problem, Data, the fallbacks, panic_response
    │   └── extract.rs     ← was validation.rs: ValidatedJson, Path, Query, From<…Rejection> for ApiError
    ├── menu/
    │   ├── handlers.rs    ← From<MenuError> for ApiError; handlers return Data and Result<_, ApiError>
    │   └── ...
    └── orders/
        ├── handlers.rs    ← From<OrderError> for ApiError; the same
        └── ...
```

## Common mistakes
<!-- bite: 789eb5a8-4d23-4a5f-a8ab-1073b86688e7 -->

1. **`write_problems` inside the panic catcher.** Panics fly out through it and come back as empty 500s.
2. **Mixing Axum's `Path` with ours.** One `use` of `axum::extract::Path` in a handler file, and that handler refuses in plain text again. Import `Path` and `Query` from `crate::http` only.
3. **A request ID only in the response.** It has to be on the log lines too, or it can't be looked up. A span does that.
4. **Reading a `ServiceBuilder` bottom up.** It's the other way round from `.layer` chains: first is outermost.
5. **Registering the fallbacks before the routes.** `method_not_allowed_fallback` covers only routes registered before it, so it goes after the merges.

## Check your understanding
<!-- bite: 0202212d-cfea-4f81-97b3-2c8d4a14614d -->

Try each one before you open the answer.

1. <!-- q: open id="2a0658ae" -->
   How does the request ID get onto a log line written deep inside a handler, when nobody passes it there?

   <details><summary>Answer</summary>

   `TraceLayer` opens a span for each request with the ID as a field, and every log event recorded while that request's code runs is inside the span, so it carries the field.

   </details>

2. <!-- q: open id="42286499" -->
   What would change if `write_problems` sat inside `CatchPanicLayer`?

   <details><summary>Answer</summary>

   A panic would fly out through `write_problems` before being caught, so its "after" code wouldn't run, and the client would get the 500 with an empty body instead of a problem.

   </details>

3. <!-- q: open id="f7409d92" -->
   Give two reasons for wrapping successes in `{"data": ...}`.

   <details><summary>Answer</summary>

   A client can tell success from failure by shape; there's room beside `data` for things like paging links; and the shape is the same on every route, so unwrapping it is written once.

   </details>

4. <!-- q: mcq id="9a12d9a7" -->
   A phone app sends its own `X-Request-Id: from-the-app-123`. What happens to that ID?

   - [ ] It is replaced by a fresh UUID, so IDs are always ours
   - [x] It is kept, and appears in the response header, the error body and the log lines for that request
   - [ ] The request is refused, because clients must not set IDs

   <details><summary>Answer</summary>

   It is kept. `SetRequestIdLayer` only makes an ID when the request has none, so one ID can follow a request across the app and whoever called it — which is why `curl -H 'x-request-id: from-the-app-123' /orders/7` answers with that same ID in the body.

   </details>

5. <!-- q: exact id="d968c655" answer="route-not-found" -->
   `GET /suya` matches no route. What `code` does the problem body carry, and what status?

   <details><summary>Answer</summary>

   `route-not-found` with status 404. The router's `fallback` is `route_not_found`, an ordinary handler returning an `ApiError`, so `write_problems` gives it the same shape as every other error.

   </details>

## Practice
<!-- bite: c2c70be7-bf88-4084-bbb8-10b1444697bf -->

1. Make the `type` URLs lead somewhere: add `GET /problems/{code}`, returning a short plain-text explanation of each code.
2. Put `/boom` back from [[backend/frameworks/axum/02-the-core-backend/004-middleware|Middleware]], request it, and find its log line by the request ID in the response.
3. Make the timeout five seconds, add a route that sleeps for six (`tokio::time::sleep`), and check its 408 comes back as a problem.

**Done when** every error, from every handler, extractor, guard, fallback, panic and timeout, is `application/problem+json` with a code and the request ID; internal causes appear only in the log; every response has `X-Request-Id`; every log line about a request carries its ID; every success is `{"data": ...}`; and `cargo test` passes.

## Before moving on
<!-- bite: a7e2563f-4cd7-44c7-92e0-35af22632326 -->

Mama Put now speaks with one voice. One error type, converted into from every feature with `From` and `?`. One function that writes every error body. One envelope for every success. And a request ID that ties what the customer saw to every log line about it.

Everything is still in memory, though, and gone when the server stops. Next lesson: data, with PostgreSQL and sqlx, SQL the compiler checks against a real schema, migrations, and transactions that roll back on their own when something fails.

**Next:** [[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1: Tables and Migrations]]. Postgres in a container, and tables that survive a restart.

## Related
<!-- bite: 86b668bf-b5f9-4e58-9cca-82b9b086a47c -->

- [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Previous: Errors and Structured Responses 1: One Shape, in Business Words]]
- [[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1|Next: Data with PostgreSQL 1: Tables and Migrations]]
- [[backend/frameworks/net-http/02-the-core-backend/009-errors-1|The same lesson in net/http]] — wrapped errors, `errors.As`, and handlers that return errors
- [[backend/08-cross-cutting/04-error-handling/index|Error Handling]] — the idea, across languages
- [[backend/frameworks/axum/02-the-core-backend/004-middleware|Middleware]] — why the order of layers decides what each sees

## About this lesson
<!-- bite: cef8f345-9563-431a-9811-b9c321eb2078 -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, picture, tagged quiz split from part 1, named lesson links) without running the code again.
- **Level:** Intermediate → Advanced. Lesson 10 of the [[backend/frameworks/axum/index|Axum]] subject. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8, tower 0.5 and tower-http 0.7. Covers request IDs with `SetRequestIdLayer` (keeping a client's own ID) and `PropagateRequestIdLayer`, `TraceLayer` with a span per request so every log line carries the ID, problem answers for unknown routes and wrong methods (`fallback`, `method_not_allowed_fallback`, keeping `Allow`), panics through `CatchPanicLayer::custom` with `Any` and `downcast_ref`, timeouts turned into problems by `write_problems`, a `{"data": ...}` envelope with `Data<T>` (and no envelope on a bare 204), and a seven-layer stack read top down with `ServiceBuilder` — why each layer sits where it does, and what breaks if two swap. The error type, the `From` conversions and the problem writer are in [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors and Structured Responses 1: One Shape, in Business Words]].
- **Written:** split from the old lesson *Errors and Structured Responses* into 2 parts on 2026-12-10; this is part 2. Brought to the standard on 2026-12-12.
