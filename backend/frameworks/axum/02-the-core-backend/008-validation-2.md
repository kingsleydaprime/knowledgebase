---
id: 14e20514-35eb-4bd9-90fd-66be9af2f774
---

# Input Validation 2: Checking Every Request

**This lesson carries on from [[backend/frameworks/axum/02-the-core-backend/007-validation-1|Input Validation 1: Describing Good Input]].**

## Step 4: handlers that use it
<!-- bite: 58fc3e2d-4179-403c-9b08-bf9e3a5a7342 -->

In both `handlers.rs` files, add `ValidatedJson` to the `use crate::http::{...}` line, and change every `Json(...)` argument:

```rust
async fn add(State(menu): State<MenuService>, ValidatedJson(new): ValidatedJson<NewDish>) -> Result<impl IntoResponse, MenuError> {
```

Do the same for `change` (`ValidatedJson<DishChanges>`), `place` (`ValidatedJson<NewOrder>`) and `set_status` (`ValidatedJson<StatusChange>`). The handlers' bodies don't change at all.

That's the payoff of an extractor. The check isn't a line inside the handler that someone could delete; it's the *type* of the argument. If `ValidatedJson<NewDish>` exists, the dish passed every rule. And a new handler that takes `ValidatedJson<Something>` won't compile until `Something` derives `Validate`.

Keep `Json(...)` for what handlers *send back*. `ValidatedJson` is only for what comes in.

## Step 5: a cap on the body
<!-- bite: 6a4f784b-b91d-4128-a337-49cfb3a64e29 -->

Axum's `Json` extractor already refuses bodies over **2 MB**. That's a sensible default for a framework that doesn't know your API, and far too much for ours: the biggest thing a client sends Mama Put is a dish, a few hundred bytes. Every request that's allowed 2 MB is a request that can make the server hold 2 MB in memory. A few thousand at once is a lot of memory for nothing.

In `src/lib.rs`, add `DefaultBodyLimit` to the `extract::{...}` import and one layer:

```rust
        .with_state(state)
        .layer(DefaultBodyLimit::max(16 * 1024))
```

16 KB: dozens of times our biggest real body, and tiny for the server. A bigger body gets **413 Payload Too Large**, from the `Json` extractor, before any of it is parsed. (Lesson 14 adds the other kinds of limit: on uploads, and on how many requests one client can send.)

## Step 6: the path and the query are input too
<!-- bite: 6d845e17-ca3e-46fc-86f3-47eea4a21691 -->

They're already typed. `Path<u64>` refuses `/menu/abc` with a 400 before the handler runs, and `Query<ListParams>` refuses `?available=maybe`. With `deny_unknown_fields` on `ListParams`, a misspelt filter is refused too.

What isn't right yet is how they refuse: in plain text, in Axum's words, a different shape from `BadInput`. Lesson 7 gives every refusal, from every extractor, one shape.

## The line between validation and rules
<!-- bite: e72155a8-2a58-4c68-8119-2af20c889474 -->

Now there are two layers of checks, and it matters which goes where.

**At the door (`ValidatedJson`, `Path`, `Query`):** anything you can check by looking at the request alone. Is it JSON? Are the fields known? Is the name present and short enough? Is the quantity between 1 and 20? Is the ID a number? These give **400 Bad Request**.

**In the service:** anything that needs to know the state of the world. Does dish 7 exist? Is it available? Is the shop open? Is this status change going forwards? These give 404, 409, or **422 Unprocessable Content**.

Should the service *still* check that a price is positive, now the door does? **Yes.** The service will be called from places that don't go through `ValidatedJson`: a background job, the GraphQL API in lesson 21, the MCP server in lesson 23, a test. "A dish's price is more than ₦0" is Mama's rule, and the service must hold it whoever calls. The door check is there to give HTTP clients a clear, early, field-by-field answer. It's a kindness and a first defence, not the only one.

And some checks only the service can do even for a request that passed the door. `"   "` (three spaces) has a length of 3, so it passes `length(min = 1)`. The service trims it first and refuses it with `NoName`, a 422. Both checks, each in its place.

## Trying it
<!-- bite: 002f4e21-a96a-4019-8399-7f08c8ea9547 -->

```bash
STAFF_KEY=sekret cargo run
```

```bash
curl -s -X POST localhost:8080/orders -H 'content-type: application/json' -d '{"dishId":1,"quantity":2,"totalNaira":1}'
# 400 {"error":"Failed to deserialize the JSON body into the target type: totalNaira: unknown field `totalNaira`, expected `dishId` or `quantity` at line 1 column 37"}

curl -s -X POST localhost:8080/menu -H 'x-staff-key: sekret' -H 'content-type: application/json' -d '{"name":"","priceNaira":0}'
# 400 {"error":"some fields aren't right","fields":[
#   {"field":"name","message":"must be 1 to 80 characters"},
#   {"field":"priceNaira","message":"must be from ₦1 to ₦1,000,000"}]}

curl -s -X POST localhost:8080/menu -H 'x-staff-key: sekret' -H 'content-type: application/json' -d '{"name":"   ","priceNaira":700}'
# 422 a dish needs a name          ← passed the door, refused by the service

curl -s -X POST localhost:8080/orders -H 'content-type: application/json' -d '{"dishId":1,"quantity":21}'
# 400 {"error":"some fields aren't right","fields":[{"field":"quantity","message":"you can order 1 to 20 plates"}]}

curl -s 'localhost:8080/menu?availble=true'
# 400 Failed to deserialize query string: availble: unknown field `availble`, expected `available`

head -c 20000 /dev/zero | tr '\0' 'a' | curl -s -X POST localhost:8080/menu -H 'x-staff-key: sekret' -H 'content-type: application/json' --data-binary @-
# 413 {"error":"Failed to buffer the request body: length limit exceeded"}
```

Every one of those is from a run of this lesson's code. The last one sends 20,000 bytes of the letter `a`, and it's refused before any of it is parsed. Notice the query error is still plain text, not JSON: that's lesson 7's job.

## The Rust in this lesson
<!-- bite: 48f1c771-a92c-48b4-818b-3e3ea160f427 -->

1. **`#[serde(deny_unknown_fields)]`**: reading fails on a field the struct doesn't have.
2. **`#[derive(Validate)]` and `#[validate(length(...))]`, `#[validate(range(...))]`**: rules on fields, checked by a generated `validate()` method.
3. **`1_000_000`**: underscores in number literals, for reading.
4. **`..Default::default()`**: struct update syntax; every field not written comes from another value.
5. **`src/http/mod.rs`**: a module that's a file can become a folder without anything outside it changing.
6. **Implementing an Axum trait, `impl<S, T> FromRequest<S> for ValidatedJson<T>`**: generic over two types, with bounds in a `where`.
7. **`type Rejection = BadInput;`**: an **associated type**, a type each implementation of a trait chooses for itself.
8. **`DeserializeOwned`**: serde's bound for "can be read, and owns its data".
9. **`Json::<T>::from_request(...)`**: the **turbofish**, `::<T>`, naming a generic type where Rust can't work it out.
10. **`async fn` in a trait implementation**.
11. **`#[serde(skip)]` and `skip_serializing_if`**: leave a field out of the JSON, always or sometimes.
12. **`flat_map`, and `move` closures inside closures**: flatten a list of lists; let the inner closure keep a value from the outer one.
13. **`sort_by(|a, b| a.field.cmp(&b.field))`**: sort with your own comparison.
14. **`char::to_uppercase()` and `String::extend`**: case changes can give more than one character.

## Your project so far
<!-- bite: 9be88ffb-ab6c-4134-972b-2e35d3bb7adb -->

```text
mama-put/
├── Cargo.toml             ← + validator (derive)
└── src/
    ├── main.rs
    ├── lib.rs             ← + DefaultBodyLimit::max(16 KB)
    ├── clock.rs
    ├── http/
    │   ├── mod.rs         ← was http.rs; + mod validation, pub use ValidatedJson, BadInput, FieldError
    │   └── validation.rs  ← ValidatedJson (FromRequest), BadInput, camel_case, 1 test
    ├── menu/
    │   ├── model.rs       ← NewDish and DishChanges: deny_unknown_fields, Validate rules; 2 tests
    │   ├── handlers.rs    ← ValidatedJson in add and change; ListParams denies unknown fields
    │   └── ...
    └── orders/
        ├── model.rs       ← NewOrder (quantity 1 to 20) and StatusChange: deny_unknown_fields, Validate
        ├── handlers.rs    ← ValidatedJson in place and set_status
        └── ...
```

## Common mistakes
<!-- bite: a0561fd7-95be-4b46-8594-30bd94dc7a4a -->

1. **Calling `validate()` inside handlers.** One day a handler forgets. Put it in the extractor, and make the type the proof.
2. **Leaving out `deny_unknown_fields`.** A typo in a field name turns into a request that silently does nothing.
3. **Only checking at the door.** Jobs, GraphQL and tests skip the door. Mama's rules live in the service.
4. **Business rules at the door.** "Is the dish available?" needs the store; it's the service's question.
5. **Reporting only the first bad field.** `validate()` collects them all; send them all.
6. **Field names in Rust's spelling.** The client sent `priceNaira`; tell them about `priceNaira`.
7. **Limits in bytes for text people type.** `length` counts characters, which is what a person means by "80 characters".
8. **The framework's body limit.** 2 MB is a default for everyone; set yours for your API.

## Check your understanding
<!-- bite: dafe697b-e5ee-459a-af7e-5a954b7fa367 -->

1. What does `deny_unknown_fields` change for `{"prise":1800}` sent to `PATCH /menu/1`, and why is the old behaviour worse than an error?
2. A new dish arrives with an empty name and a price of 0. How many problems does the client hear about, and why?
3. Why is `ValidatedJson` an extractor instead of a `validate()` call at the top of each handler?
4. In `impl<S, T> FromRequest<S> for ValidatedJson<T>`, what do `S` and `T` stand for, and what must `T` be able to do?
5. Axum answers JSON of the wrong shape with 422. Why does `BadInput` change it to 400?
6. The door already refuses a price of 0. Why does `MenuService::add` still check it?
7. `{"name":"   ","priceNaira":700}` passes the door. What refuses it, and with which status?
8. Why cap the body at 16 KB when Axum already caps it at 2 MB?

<details>
<summary>Answers, after your attempt</summary>

1. Before, serde ignored the unknown field `prise`, the `PATCH` changed nothing, and the answer was 200 with the dish unchanged. Now it's a 400 naming the unknown field. The old way hides a client's bug until someone notices prices never change.
2. Both. `validate()` checks every rule on every field and collects all the failures, and `BadInput` lists them all, so the client can fix everything at once.
3. So it can't be forgotten. A handler that takes `ValidatedJson<NewDish>` can't run unless both serde and the rules passed; the check is the argument's type, not a line someone might delete.
4. `S` is the app's state type (any, since the extractor doesn't use it) and `T` is the type being read. `T` must be readable from JSON into owned data (`DeserializeOwned`) and have validation rules (`Validate`).
5. So the status says who said no. 400 always means "your request is wrong, fix it", from the door. 422 means the request was fine but a rule in the service refused it.
6. Because the service is called from places that don't go through `ValidatedJson`: background jobs, GraphQL, the MCP server, tests. The rule must hold for all of them.
7. The service. It trims the name to `""` and returns `MenuError::NoName`, which is a 422.
8. Because every allowed byte is memory the server may have to hold, for every request at once. Our biggest real body is a few hundred bytes, so 16 KB is plenty and 2 MB is an invitation.

</details>

## Practice
<!-- bite: febbabf7-ad7e-46b5-aa8d-53a57953e50d -->

1. Add a rule that a dish name can't start or end with a space, using validator's `regex` rule or a `custom` function. Decide whether it belongs at the door or in the service, and say why.
2. Write a test for `BadInput::from_validation` (it's private, but the test module can see it) that checks the fields come out sorted and in camel case.
3. Make the `fields` messages for `NewOrder` mention the value sent: "you sent 21; you can order 1 to 20 plates". (validator puts the value in `e.params`.)
4. Lower the body limit to 100 bytes, and find out which of the curl requests above stops working. Then put it back.
5. Add `#[validate(length(max = 200))]` to a new optional field on `NewOrder`, `note: Option<String>` ("no pepper, please"), and check that orders without a note still work.

**Done when** every body is read through `ValidatedJson`, unknown fields in bodies and in the menu's query are refused with 400, bad values come back as a sorted list of camel-case fields, bodies over 16 KB get 413, the services still hold their own rules, and `cargo test` passes.

## Before moving on
<!-- bite: eb543af8-1b8e-4dd3-a2cb-8c232b8b9bb2 -->

Nothing reaches a handler now without passing the door: the shape is checked by serde, strictly, the values by validator, all at once, and the size by a limit sized for this API. And you've written your first extractor, which made "this body was checked" something the type system knows.

But look at the refusals. A bad field is `{"error", "fields"}`; a missing dish is plain text; a bad path is Axum's plain text; an unknown route is an empty 404; a panic is "Service panicked". Five shapes. Next lesson: errors and structured responses, with one `ApiError` for the whole app, the standard problem-details shape, request IDs in every answer and every log line, and `{"data": ...}` around every success.

## Related
<!-- bite: c2517400-3f42-4184-a83a-d780d0fdda7a -->

- [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Next: Errors and Structured Responses]]
- [[backend/frameworks/net-http/02-the-core-backend/007-validation-1|The same lesson in net/http]] — a strict decoder by hand, and validator's struct tags
- [[backend/08-cross-cutting/01-validation-and-dtos-1/index|Validation and DTOs]] — the idea, and where each check belongs
- [[backend/frameworks/axum/02-the-core-backend/003-routing-and-extractors|Routing and Extractors]] — the extractors this lesson builds on

## About this lesson
<!-- bite: c236c366-3e1c-4c91-8dc5-69b7d3353426 -->

**Level:** Intermediate. Lesson 6 of the [[backend/frameworks/axum/index|Axum]] subject. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8, serde and validator 0.21. Covers `deny_unknown_fields` on bodies and queries, value rules with `#[derive(Validate)]` including `length` counting characters and rules on `Option` fields, a `ValidatedJson<T>` extractor implementing `FromRequest` with its own `Rejection`, keeping 400 for the door and 422 for the service, every bad field reported at once in camel case and in a stable order, `DefaultBodyLimit` and why the 2 MB default is too generous, typed path and query values, and the line between validation at the door and business rules in the service.

Split from the old lesson *Input Validation* on 2026-12-10 into 2 parts, without re-checking the content; this is part 2. Earlier parts: [[backend/frameworks/axum/02-the-core-backend/007-validation-1|Input Validation 1: Describing Good Input]].
