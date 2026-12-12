---
id: 6aa271be-5a4a-46f1-958e-a94b2ca0023d
---

# Errors and Structured Responses 1: One Shape, in Business Words

Mama Put answers in five different shapes, and a customer who quotes an error at 12:40 leaves nothing to search in the logs. So how does every refusal — a missing dish, a bad body, a bad path — become one error type with one written shape, and the real cause kept only in the log?

## Before you start
<!-- bite: 494a1e51-cb3f-4ee1-87d5-c6f4c1114755 -->

You should have:

1. Finished [[backend/frameworks/axum/02-the-core-backend/008-validation-2|Input Validation 2: Checking Every Request]], so every body goes through `ValidatedJson` and `cargo test` passes.
2. Read [[backend/08-cross-cutting/04-error-handling/index|Error Handling]] if you want the idea first. It's not required.

After this lesson you will be able to:

1. Give the app one error type, `ApiError`, and turn each feature's errors into it with `From`, so `?` does the converting.
2. Make every extractor — `ValidatedJson`, `Path`, `Query` — refuse with that same type.
3. Write every error in one place, as RFC 9457 problem details, carried out of the handler in the response extensions.
4. Keep internal causes out of the response: the client gets a fixed sentence, the log gets the truth.

Request IDs, tracing and the envelope are in part 2.

## What a structured response is
<!-- bite: 829385f2-0b40-43f4-b304-31f678b34f92 -->

**A structured response means every answer your API gives has the same, predictable shape: successes look one way, errors look another, and every error says what went wrong in words a program can check and a person can read.** In Rust, errors are ordinary values that functions return, and Axum lets any value become a response. So the design is: every handler and extractor returns one error type, and a single piece of code decides how every error looks on the wire. This is part 1 of 2; the request ID, the tracing span, the fallbacks and the success envelope are in part 2.

## What to install
<!-- bite: dcd82048-b4d5-461b-8f95-c273f352e77c -->

```bash
cargo add tower
cargo add tower-http --features timeout,catch-panic,trace,request-id
```

1. **`tower`** gives us `ServiceBuilder`, a neater way to list many layers (step 8). Axum already uses it underneath; now we use it directly.
2. **`trace`** adds tower-http's `TraceLayer`, which logs every request and opens a `tracing` *span* for it. [[backend/frameworks/axum/02-the-core-backend/004-middleware|Middleware]] promised we'd switch to it once there were request IDs.
3. **`request-id`** adds the layers that give each request an ID and copy it into the response.

## Where we stopped
<!-- bite: e203d0fa-1725-4a00-a3bd-2f7d4a8e8230 -->

Mama Put answers in five different shapes:

| What happened | What the client gets today |
|---|---|
| Success | bare JSON: `{"id":2,"name":"Beans and plantain",...}` |
| Bad body | `{"error": "...", "fields": [...]}` from `BadInput` |
| Dish not found | plain text: `there's no dish 99` |
| Bad path or query | Axum's plain text: ``Invalid URL: Cannot parse `abc` to a `u64` `` |
| Unknown route | `404` with an empty body |
| Panic | plain text: `Service panicked` |

A client developer has to handle every one. And when a customer says "the app showed an error at 12:40", there's nothing tying what they saw to a line in our logs.

## Think of it like this
<!-- bite: 550eb44d-383d-4f0d-9287-2d6d566f6f55 -->

Mama used to answer complaints however she felt: a shout, a shrug, a note on the back of a receipt. Now every complaint, about anything, gets the same small printed form: what kind of problem (a short word you can tick), a sentence saying what went wrong, and a number. She keeps a copy of every form, filed by number.

When a customer comes back angry, she asks for the number, finds her copy, and knows exactly what happened.

The form is the problem-details response. The short word is the `code`. The number is the request ID, and her copies are the logs.

**Where the picture stops working.** Mama's copy and the customer's copy say the same thing. Ours don't, on purpose: when the problem is ours (the database fell over), the customer's copy only says "something went wrong, quote this number", and the details stay on Mama's copy. A database error can contain table names and customer data, and it must never leave the server.

## Terms used in this lesson
<!-- bite: e2c4d8ea-0a84-4152-b7a9-6ec0b6a86590 -->

1. **Problem details**: This is a standard shape for HTTP error bodies, from RFC 9457: `type`, `title`, `status` and `detail`, sent as `application/problem+json`. Clients and tools may already know how to read it.
2. **Error code**: This is a short, fixed word for a kind of error, like `dish-not-found`, for programs to check. Messages can change; codes don't.
3. **Response extensions**: This is a place on a response to keep any typed value, for code further out to find. The client never sees it.
4. **Internal error**: This is a failure nobody planned for — the database is down, a file is missing. The client gets a fixed sentence; the real cause goes only to the log, through `ApiError::internal`.

## Step 1: one error type for the app
<!-- bite: d625cdd9-aea5-4e81-91fc-19c32e78885f -->

Each feature has its own error enum, and they should stay as they are: `MenuError` and `OrderError` know Mama's rules and nothing about HTTP. What's missing is one type on the **HTTP side** that every refusal turns into. Make `src/http/error.rs`, and `mod error;` in `src/http/mod.rs`:

```rust
//! One error type for every HTTP answer that isn't a success, and the one place it's written out.

use axum::{
    Json,
    extract::Request,
    http::{StatusCode, header},
    middleware::Next,
    response::{IntoResponse, Response},
};
use serde::Serialize;

/// Something went wrong, said in words a client can act on.
/// Handlers return it; `write_problems` turns it into the response body.
#[derive(Clone, Debug, PartialEq)]
pub struct ApiError {
    pub status: StatusCode,
    /// Short and stable, for programs: `dish-not-found`.
    pub code: &'static str,
    /// The same every time for this code: "Dish not found".
    pub title: &'static str,
    /// This case, for people: "there's no dish 99".
    pub detail: String,
    /// For bad input: which fields, and what's wrong with each.
    pub fields: Vec<FieldError>,
}

#[derive(Clone, Debug, PartialEq, Serialize)]
pub struct FieldError {
    pub field: String,
    pub message: String,
}

impl ApiError {
    pub fn new(status: StatusCode, code: &'static str, title: &'static str, detail: impl Into<String>) -> Self {
        ApiError { status, code, title, detail: detail.into(), fields: Vec::new() }
    }

    /// For anything nobody planned for. The cause goes to the log, never to the client.
    pub fn internal(cause: impl std::fmt::Display) -> Self {
        tracing::error!(%cause, "unexpected error");
        ApiError::new(
            StatusCode::INTERNAL_SERVER_ERROR,
            "internal",
            "Something went wrong",
            "Something went wrong on our side. Quote the request ID if you contact us.",
        )
    }
}
```

1. **It holds a `StatusCode` directly.** In the Go version of this lesson, the app-wide error has a "kind" that isn't HTTP, because Go services return it. Ours don't: the services return `MenuError` and `OrderError`, which are already free of HTTP. `ApiError` lives in the `http` module and is only ever made by HTTP code, so a status code is exactly what it should hold.
2. **`code` and `title` are `&'static str`**: fixed text written into the program. A code is never made up at run time; it's one of a list you could print.
3. **`detail: impl Into<String>`** in `new` lets callers pass a `&str` or a `String`. `.into()` turns either into a `String`.
4. **`ApiError::internal(cause)` is the most important function here.** It takes the real cause, logs it at `error` level, and throws it away. What the client gets is a fixed sentence. Use it for every failure nobody planned for: a database down, a file missing. In [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]], every sqlx error goes through it.
5. **`FieldError` moved here** from `validation.rs`, because `ApiError` needs it. [[backend/frameworks/axum/02-the-core-backend/007-validation-1|Input Validation 1]]'s `BadInput` is gone; `ApiError` with `fields` does its job.

## Step 2: feature errors become `ApiError`, with `From`
<!-- bite: 65bdb409-ae09-48b9-87b0-fa71184cc726 -->

In [[backend/frameworks/axum/02-the-core-backend/005-structuring-an-axum-service|Structuring an Axum Service]], each feature had `impl IntoResponse for MenuError`. Replace that with **`From`**. In `src/menu/handlers.rs`:

```rust
impl From<MenuError> for ApiError {
    fn from(err: MenuError) -> Self {
        let (status, code, title) = match err {
            MenuError::NotFound(_) => (StatusCode::NOT_FOUND, "dish-not-found", "Dish not found"),
            MenuError::NoName => (StatusCode::UNPROCESSABLE_ENTITY, "dish-needs-name", "A dish needs a name"),
            MenuError::BadPrice => (StatusCode::UNPROCESSABLE_ENTITY, "bad-price", "Price not allowed"),
        };
        ApiError::new(status, code, title, err.to_string())
    }
}
```

and the handlers return `Result<_, ApiError>`:

```rust
async fn get_one(State(menu): State<MenuService>, Path(id): Path<u64>) -> Result<Data<Dish>, ApiError> {
    Ok(Data(menu.get(id)?))
}
```

Here's the trick. `menu.get(id)` returns `Result<Dish, MenuError>`, but the handler returns `Result<_, ApiError>`. **`?` converts the error with `From` on the way out.** If the types don't match, `?` looks for `impl From<MenuError> for ApiError`, finds it, and calls it. Nothing at the call site says so, and nothing needs to.

Still one `match`, still in `handlers.rs`, still the only place a menu error meets a status code. And because it's a `match` on an enum, adding a variant to `MenuError` is a compile error here until you decide its code and status.

`src/orders/handlers.rs` gets the same:

```rust
impl From<OrderError> for ApiError {
    fn from(err: OrderError) -> Self {
        let (status, code, title) = match err {
            OrderError::ShopClosed => (StatusCode::CONFLICT, "shop-closed", "The shop is closed"),
            OrderError::BadQuantity => (StatusCode::UNPROCESSABLE_ENTITY, "bad-quantity", "Quantity not allowed"),
            OrderError::NoSuchDish(_) => (StatusCode::UNPROCESSABLE_ENTITY, "no-such-dish", "No such dish"),
            OrderError::DishUnavailable => (StatusCode::CONFLICT, "dish-unavailable", "Dish not available"),
            OrderError::NotFound(_) => (StatusCode::NOT_FOUND, "order-not-found", "Order not found"),
            OrderError::BadStatusChange { .. } => {
                (StatusCode::CONFLICT, "bad-status-change", "Status can't go back")
            }
        };
        ApiError::new(status, code, title, err.to_string())
    }
}
```

And the kitchen's guard in `src/http/mod.rs` answers with one too:

```rust
        ApiError::new(StatusCode::UNAUTHORIZED, "staff-only", "Kitchen staff only", "Send the staff key in X-Staff-Key.")
            .into_response()
```

## Step 3: extractors refuse with `ApiError` too
<!-- bite: 022889b1-2b8e-4277-a116-659e6eb0b4c2 -->

[[backend/frameworks/axum/02-the-core-backend/007-validation-1|Input Validation 1]]'s `ValidatedJson` refused with `BadInput`. Rename `src/http/validation.rs` to `src/http/extract.rs` (and `mod validation;` to `mod extract;`), and make it refuse with `ApiError`:

```rust
impl<S, T> FromRequest<S> for ValidatedJson<T>
where
    S: Send + Sync,
    T: DeserializeOwned + Validate,
{
    type Rejection = ApiError;

    async fn from_request(req: Request, state: &S) -> Result<Self, Self::Rejection> {
        let Json(value) = Json::<T>::from_request(req, state).await?;
        value.validate()?;
        Ok(ValidatedJson(value))
    }
}
```

The `.map_err(...)` calls are gone. `?` does the converting, because the same file now says how each kind of refusal becomes an `ApiError`:

```rust
impl From<JsonRejection> for ApiError {
    fn from(rejection: JsonRejection) -> Self {
        let (status, code, title) = match rejection {
            JsonRejection::MissingJsonContentType(_) => {
                (StatusCode::UNSUPPORTED_MEDIA_TYPE, "not-json", "Body must be JSON")
            }
            JsonRejection::BytesRejection(_) => (StatusCode::PAYLOAD_TOO_LARGE, "body-too-large", "Body too large"),
            _ => (StatusCode::BAD_REQUEST, "bad-json", "Body can't be read"),
        };
        ApiError::new(status, code, title, rejection.body_text())
    }
}

impl From<ValidationErrors> for ApiError {
    fn from(errors: ValidationErrors) -> Self {
        let mut fields: Vec<FieldError> = errors
            .field_errors()
            .into_iter()
            .flat_map(|(field, errors)| {
                errors.iter().map(move |e| FieldError {
                    field: camel_case(&field),
                    message: e.message.as_deref().unwrap_or(&e.code).to_string(),
                })
            })
            .collect();
        fields.sort_by(|a, b| a.field.cmp(&b.field));
        ApiError {
            fields,
            ..ApiError::new(StatusCode::BAD_REQUEST, "invalid-fields", "Some fields aren't right", "See `errors` for each field.")
        }
    }
}
```

`JsonRejection::BytesRejection` is what reading the body fails with when it's over the limit from [[backend/frameworks/axum/02-the-core-backend/008-validation-2|Input Validation 2]], so it gets 413. Everything else wrong with the body is a 400, as [[backend/frameworks/axum/02-the-core-backend/007-validation-1|Input Validation 1]] decided. (`camel_case` and its test stay as they were.)

### `Path` and `Query`, with our refusal

Axum's own `Path` and `Query` refuse in plain text. We can't change that, but we can wrap them, and Axum's `macros` feature writes the wrapper for us. In the same file:

```rust
/// Axum's `Path`, refusing with an `ApiError`.
#[derive(FromRequestParts)]
#[from_request(via(axum::extract::Path), rejection(ApiError))]
pub struct Path<T>(pub T);

/// Axum's `Query`, refusing with an `ApiError`.
#[derive(FromRequestParts)]
#[from_request(via(axum::extract::Query), rejection(ApiError))]
pub struct Query<T>(pub T);

impl From<PathRejection> for ApiError {
    fn from(rejection: PathRejection) -> Self {
        ApiError::new(StatusCode::BAD_REQUEST, "bad-path", "Address can't be read", rejection.body_text())
    }
}

impl From<QueryRejection> for ApiError {
    fn from(rejection: QueryRejection) -> Self {
        ApiError::new(StatusCode::BAD_REQUEST, "bad-query", "Query can't be read", rejection.body_text())
    }
}
```

1. **`#[derive(FromRequestParts)]`** writes the extractor: "build this the way `axum::extract::Path` builds itself (`via`), and if it refuses, turn the refusal into an `ApiError` (`rejection`)", using the `From` below it.
2. **The same names as Axum's.** Our `Path` and `Query` are `crate::http::Path` and `crate::http::Query`. In each `handlers.rs`, take `Path` and `Query` out of the `axum::extract::{...}` import and add them to `use crate::http::{...}`. The handlers don't change by a character, because they're used the same way: `Path(id): Path<u64>`.

That's the rule this lesson follows everywhere: **a handler only ever meets one error type.** Whether the body was broken, the path wasn't a number, the dish didn't exist or the shop was closed, it's an `ApiError`.

The new `src/http/mod.rs` puts the module's front counter together:

```rust
//! What every feature's HTTP code shares: errors, extractors, the staff key. Knows nothing about dishes or orders.

mod error;
mod extract;

use std::sync::Arc;

use axum::{
    extract::{Request, State},
    http::StatusCode,
    middleware::Next,
    response::{IntoResponse, Response},
};
use subtle::ConstantTimeEq;

pub use error::{ApiError, Data, FieldError, method_not_allowed, panic_response, route_not_found, write_problems};
pub use extract::{Path, Query, ValidatedJson};
```

with `StaffKey` and `kitchen_only` below, as before. `log_requests` is gone: `TraceLayer` replaces it in step 5.

## Step 4: the problem response, written in one place
<!-- bite: 8b9b1179-1898-4cc2-80ea-b4c3ecec25ea -->

Here's the shape every error will have. A missing dish:

```http
HTTP/1.1 404 Not Found
content-type: application/problem+json
x-request-id: 1f6c2b0e-5a7d-4c7e-9f0a-3b8e2d4c6a11

{
  "type": "https://mamaput.example/problems/dish-not-found",
  "title": "Dish not found",
  "status": 404,
  "detail": "there's no dish 99",
  "code": "dish-not-found",
  "requestId": "1f6c2b0e-5a7d-4c7e-9f0a-3b8e2d4c6a11"
}
```

The same shape, field for field, as the [[backend/frameworks/net-http/02-the-core-backend/009-errors-1|net/http]] and Express versions of Mama Put. The first four fields are the standard's. `type` is a URL naming this kind of problem, `title` is a short summary that's the same every time, `status` repeats the HTTP status, and `detail` explains this case. We add `code` for programs, `requestId`, and `errors` for bad fields.

Now, where to write it. The obvious place is `impl IntoResponse for ApiError`. But `into_response` gets only the error, not the request, so it can't know the **request ID**. So we split the job in two.

**First, `into_response` writes nothing.** It makes a response with the right status, and tucks the error inside it, in the response's **extensions**:

```rust
impl IntoResponse for ApiError {
    /// Just the status, with the error tucked inside. `write_problems` writes the body.
    fn into_response(self) -> Response {
        let mut response = self.status.into_response();
        response.extensions_mut().insert(self);
        response
    }
}
```

Extensions are a typed box on every request and response: put in any value, and code further out can ask "is there an `ApiError` in here?". The client never sees them. (That's why `ApiError` derives `Clone`: extensions need it.)

**Second, one middleware, outside everything that can fail, writes the body:**

```rust
const PROBLEMS: &str = "https://mamaput.example/problems/";

/// RFC 9457 problem details, plus our `code`, `requestId` and `errors`.
#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
struct Problem<'a> {
    r#type: String,
    title: &'a str,
    status: u16,
    detail: &'a str,
    code: &'a str,
    request_id: &'a str,
    #[serde(skip_serializing_if = "<[_]>::is_empty")]
    errors: &'a [FieldError],
}

/// The one place an error becomes a response body. Sits outside everything that can fail.
pub async fn write_problems(req: Request, next: Next) -> Response {
    let request_id = req.headers().get("x-request-id").cloned();
    let response = next.run(req).await;

    let error = match response.extensions().get::<ApiError>() {
        Some(error) => error.clone(),
        // The timeout layer answers with a bare 408. Give it the same shape as everything else.
        None if response.status() == StatusCode::REQUEST_TIMEOUT => ApiError::new(
            StatusCode::REQUEST_TIMEOUT,
            "timeout",
            "Request took too long",
            "We gave up waiting. Try again.",
        ),
        None => return response,
    };

    let request_id = request_id.as_ref().and_then(|v| v.to_str().ok()).unwrap_or("");
    let problem = Problem {
        r#type: format!("{PROBLEMS}{}", error.code),
        title: error.title,
        status: error.status.as_u16(),
        detail: &error.detail,
        code: error.code,
        request_id,
        errors: &error.fields,
    };

    let mut body = (error.status, [(header::CONTENT_TYPE, "application/problem+json")], Json(problem)).into_response();
    // Keep any other headers set further in, like `Allow` on a 405.
    for (name, value) in response.headers() {
        if name != header::CONTENT_TYPE && name != header::CONTENT_LENGTH {
            body.headers_mut().entry(name).or_insert_with(|| value.clone());
        }
    }
    body
}
```

1. **The request ID is copied before `next.run(req)`**, because `req` is moved inside and gone afterwards ([[backend/frameworks/axum/02-the-core-backend/003-routing-and-extractors|Routing and Extractors]]). It's the ID the layer in step 5 of part 2 put on the request.
2. **`response.extensions().get::<ApiError>()`**: "is there an `ApiError` in this response?". If not, and it isn't a timeout, it's a success or something we don't touch, and it goes out unchanged.
3. **`None if ... =>`**: a match guard ([[backend/frameworks/axum/02-the-core-backend/006-state-and-dependency-injection|State and Dependency Injection]]). The timeout layer is tower-http's and doesn't know `ApiError`; it answers with a bare 408. This arm gives it the same shape as everything else.
4. **`struct Problem<'a>` borrows**: `&'a str` fields point into the `ApiError` instead of copying its text. `'a` is a **lifetime**: "these borrowed fields live no longer than the error they point into". The struct only exists for the length of this function, so that's easy for the compiler to check.
5. **`r#type`**: `type` is a Rust keyword. `r#` makes it a plain name, and serde writes it as `"type"`.
6. **`"<[_]>::is_empty"`**: `errors` is a borrowed slice, `&[FieldError]`, and that's how you name a slice's `is_empty` in an attribute.
7. **The tuple `(status, [(header, value)], Json(...))`** builds the response; the header in the tuple replaces the `application/json` that `Json` set.
8. **The loop keeps headers set further in**, except the two that described the old body. Axum's router adds an `Allow` header to a 405, listing methods that do work on that path, and the client should still get it.

Why is this the right shape? **Every error in the app becomes a body in exactly one function.** A handler's `ApiError`, an extractor's refusal, the kitchen guard, the fallbacks and the panic catcher (step 6) all produce an `ApiError` in a response, and they all pass through `write_problems` on the way out. Change the shape here, and every error changes.

## Seeing the error chain
<!-- bite: c21f265d-d515-4b8f-9c74-bdbde5692478 -->

Here's the whole journey, from a rule in a service to the body on the wire:

![Feature errors and extractor refusals become one ApiError with From, so ? converts; ApiError tucks itself into the response extensions and the one write_problems middleware writes the problem body; an internal error logs its real cause and shows the client only a fixed sentence](../../../images/ax-error-chain.svg)

## The Rust in this lesson
<!-- bite: 518b9595-0a0f-47ec-841e-b45cca92e0b9 -->

1. **`impl From<MenuError> for ApiError`**, and **`?` converting with `From`**: when the error types differ, `?` calls `From::from` on the way out, so handlers stay one line.
2. **`impl Into<String>` as a parameter**, and `.into()`: accept anything that can become a `String`.
3. **`&'static str` fields**: text fixed in the program, for codes and titles that are never made at run time.
4. **Response extensions**, `extensions_mut().insert(x)` and `extensions().get::<T>()`: a typed box on a response, keyed by type — how the error reaches the middleware that writes it.
5. **A struct that borrows, `struct Problem<'a>`**: fields of type `&'a str` point into another value; the lifetime `'a` says they can't outlive it.
6. **Raw identifiers, `r#type`**: use a Rust keyword as a name.
7. **`"<[_]>::is_empty"`** in an attribute: how you name a slice's `is_empty` when the field is a borrowed slice.
8. **The tuple `(status, [(header, value)], Json(...))`**: build a response with its status and a header that replaces the one `Json` set.
9. **`HeaderMap::entry(...).or_insert_with(...)`**: add a header only if it isn't there already — how `Allow` on a 405 survives the rewrite.

## Your project so far
<!-- bite: 0f7779e5-3e1b-403a-a31b-640cee74980f -->

```text
mama-put/
├── Cargo.toml             ← + tower; tower-http + trace, request-id (used in part 2)
└── src/
    ├── main.rs
    ├── lib.rs             ← unchanged in this part (the stack is rebuilt in part 2)
    ├── clock.rs
    ├── http/
    │   ├── mod.rs         ← mod error, extract; pub use ApiError, Data, Path, Query, ValidatedJson...
    │   ├── error.rs       ← ApiError, FieldError, write_problems, Problem
    │   └── extract.rs     ← was validation.rs: ValidatedJson, Path, Query, From<…Rejection> for ApiError
    ├── menu/
    │   ├── handlers.rs    ← From<MenuError> for ApiError; handlers return Result<_, ApiError>
    │   └── ...
    └── orders/
        ├── handlers.rs    ← From<OrderError> for ApiError; the same
        └── ...
```

## Common mistakes
<!-- bite: 1e49cb7c-bce5-48d3-a2d3-1507363fc3cb -->

1. **Sending an internal error's message to the client.** Database errors hold table names and customer data. `ApiError::internal`: log it, hide it.
2. **Writing error bodies in more than one place.** Then the shapes drift. One `write_problems`, outside everything that can fail.
3. **Codes made from messages.** Messages get reworded; clients break. Codes are fixed words, chosen once.
4. **`map_err` everywhere.** Write the `From` once; `?` uses it.
5. **Bodies written by `into_response`.** It can't see the request ID. Tuck the error in the extensions, and let the one middleware that has the request write the body.

## Check your understanding
<!-- bite: f7a9a792-1e70-4a94-ab87-9fe1c6b08e5f -->

Try each one before you open the answer.

1. <!-- q: open id="c4170ee5" -->
   `menu.get(id)?` is inside a handler that returns `Result<_, ApiError>`, and `get` returns `Result<_, MenuError>`. What makes that compile?

   <details><summary>Answer</summary>

   `impl From<MenuError> for ApiError`. When `?` returns an error whose type differs from the function's, it calls `From::from` to convert it.

   </details>

2. <!-- q: open id="67405f01" -->
   Why does `ApiError` hold a `StatusCode`, when the Go version's app-wide error deliberately doesn't know HTTP?

   <details><summary>Answer</summary>

   Because our services already return their own HTTP-free enums (`MenuError`, `OrderError`). `ApiError` is only made by HTTP code (handlers, extractors, middleware), so a status code is exactly what it should hold.

   </details>

3. <!-- q: open id="1f6ec3be" -->
   Why doesn't `impl IntoResponse for ApiError` write the JSON body itself?

   <details><summary>Answer</summary>

   Because `into_response` gets only the error, not the request, so it can't know the request ID. It puts the error in the response's extensions, and `write_problems`, which has the request, writes the body.

   </details>

4. <!-- q: mcq id="f841a809" -->
   What does the client see when a database error goes through `ApiError::internal`, and where do the details go?

   - [ ] The database's own message, so they can report it precisely
   - [x] A 500 with the code `internal` and a fixed sentence asking them to quote the request ID; the real cause is logged at `error` level
   - [ ] Nothing: the connection is dropped without a response

   <details><summary>Answer</summary>

   A 500 with the code `internal` and a fixed sentence asking them to quote the request ID. The real cause is logged at `error` level, inside the request's span, so it's under the same ID.

   </details>

5. <!-- q: open id="d4210e13" -->
   Why do our `Path` and `Query` exist, and what happens if a handler imports Axum's instead?

   <details><summary>Answer</summary>

   So that a bad path or query is refused with an `ApiError`, the same shape as every other error. A handler that imports Axum's `Path` gets Axum's plain-text refusal back.

   </details>

## Practice
<!-- bite: f5e4df08-a2f5-42b4-9f73-67eff6d9b400 -->

1. Check that `DELETE /menu/99` says *which* dish was missing, in `detail`. Then make `OrderError::BadStatusChange`'s detail use lower case (`ready`, not `Ready`), the way the JSON spells statuses.
2. Write a unit test for `From<OrderError> for ApiError` that checks every variant gets a code that's lower case with dashes, and no two variants share a code.

**Done when** every handler and extractor returns `ApiError`, feature errors convert with `From` and `?`, every error body is `application/problem+json` written by the one `write_problems`, internal causes appear only in the log, and `cargo test` passes. Request IDs, the tracing span, the fallbacks and the envelope are next.

## Before moving on
<!-- bite: 35f1bac8-1017-46c6-820f-c455ae3d200f -->

Every refusal now has one type and one written shape. But the problem body can't carry the request ID yet (part 2 fixes that with the ID layers), unknown routes still answer empty, panics still say "Service panicked" in plain text, and successes are still bare JSON. Next lesson: request IDs and `TraceLayer`, the fallbacks and the panic catcher in the same shape, `{"data": ...}` around every success, and the whole stack read top down with `ServiceBuilder`.

**Next:** [[backend/frameworks/axum/02-the-core-backend/010-errors-2|Errors and Structured Responses 2: One Error Handler]]. Request IDs on every answer and log line, and one shape for the answers nobody wrote a handler for.

## Related
<!-- bite: 35b27ec6-e37f-4914-8244-597f751bc10e -->

- [[backend/frameworks/axum/02-the-core-backend/008-validation-2|Previous: Input Validation 2: Checking Every Request]]
- [[backend/frameworks/axum/02-the-core-backend/010-errors-2|Next: Errors and Structured Responses 2: One Error Handler]]
- [[backend/frameworks/net-http/02-the-core-backend/009-errors-1|The same lesson in net/http]] — wrapped errors, `errors.As`, and handlers that return errors
- [[backend/08-cross-cutting/04-error-handling/index|Error Handling]] — the idea, across languages
- [[backend/frameworks/axum/02-the-core-backend/004-middleware|Middleware]] — why the order of layers decides what each sees

## About this lesson
<!-- bite: 51d30ebc-5230-4c48-a61f-0e966c8e4e93 -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, picture, tagged quiz split from part 2, named lesson links) without running the code again.
- **Level:** Intermediate → Advanced. Lesson 9 of the [[backend/frameworks/axum/index|Axum]] subject. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8 and tower-http 0.7. Covers one `ApiError` on the HTTP side while services keep their own enums, `From` impls so `?` converts feature errors, extractors refusing with `ApiError` including the `#[derive(FromRequestParts)]` wrappers for `Path` and `Query`, RFC 9457 problem details written in one middleware from response extensions (`write_problems`, `Problem<'a>` borrowing from the error), hiding internal causes with `ApiError::internal`, and keeping headers like `Allow` when the body is rewritten. Request IDs, `TraceLayer`, the fallbacks, panics, the envelope and `ServiceBuilder` are in [[backend/frameworks/axum/02-the-core-backend/010-errors-2|Errors and Structured Responses 2: One Error Handler]].
- **Written:** split from the old lesson *Errors and Structured Responses* into 2 parts on 2026-12-10; this is part 1. Brought to the standard on 2026-12-12.
