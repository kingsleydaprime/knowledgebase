---
id: ac1c7535-3e50-4ca4-9562-fd1cba10fbf9
---

# Input Validation 1: Describing Good Input

The services still check a few rules by hand, and a typo in a field name sails through as a silent no-op. So how does a handler refuse a body with fields nobody asked for and bad values — every problem at once — before its first line runs?

## Before you start
<!-- bite: ebd7e660-d1e2-4b54-85a6-ebc921316d57 -->

You should have:

1. Finished [[backend/frameworks/axum/02-the-core-backend/006-state-and-dependency-injection|State and Dependency Injection]], so Mama Put has stores behind traits, one `AppState`, and `cargo test` passes.
2. Read [[backend/08-cross-cutting/01-validation-and-dtos-1/index|Validation and DTOs]] if you want the idea before the Rust version. It's not required.

After this lesson you will be able to:

1. Refuse JSON with fields the API doesn't know, with `deny_unknown_fields`.
2. Write value rules on a struct with `#[derive(Validate)]`, and report every bad field at once.
3. Write your own extractor, `ValidatedJson`, by implementing Axum's `FromRequest`, so a handler can't be reached with a bad body.
4. Say which checks belong at the door and which belong in the service.

## What input validation is
<!-- bite: feeab2cc-16fc-4f58-afd9-342fef1881fe -->

**Input validation means checking everything a request brings in (the body, the path, the query) at the door, before any of it reaches your rules or your data, and refusing it with a clear message if it's the wrong shape.** Axum's extractors already check that the JSON has the right fields with the right types. This lesson makes them strict about fields nobody asked for, adds one crate, `validator`, to check the values, and puts both checks in one extractor of our own. That is part 1 of 2; [[backend/frameworks/axum/02-the-core-backend/008-validation-2|Input Validation 2: Checking Every Request]] puts the extractor in every handler, caps the body, and draws the line between validation and Mama's rules.

## What to install
<!-- bite: 298d01fb-824e-48cc-b107-e09b7ac0afdb -->

```bash
cargo add validator --features derive
```

**`validator`** checks the values inside a struct: lengths, ranges, emails, URLs, patterns. You write the rules as attributes on each field, and its `derive` feature writes the checking code for you, the way serde's derive writes the JSON code.

## Where we stopped
<!-- bite: c643bab0-e573-49f1-9265-842c9fa7a60d -->

Here's what gets through today, all with `201 Created`:

```bash
# A field nobody asked for. serde ignores it without a word.
curl -X POST localhost:8080/orders -H 'content-type: application/json' -d '{"dishId":1,"quantity":2,"totalNaira":1}'

# A typo. "prise" is ignored, so this PATCH changes nothing, and says 200 OK.
curl -X PATCH localhost:8080/menu/1 -H 'x-staff-key: sekret' -H 'content-type: application/json' -d '{"prise":1800}'

# A 4,000-character name, and a price of ₦15,000,000.
```

And the refusals are uneven. The `Json` extractor answers a wrong shape with 422, the service answers a bad price with 422 too, and both send plain text. A body with three mistakes gets told about the first one only. And Axum will read a body of up to 2 MB, for an API whose biggest request is a few hundred bytes.

## Think of it like this
<!-- bite: 1dcbf430-2333-4100-a0f0-1aa35f2965d7 -->

Before an order reaches Mama, her nephew at the gate reads the slip. Is it really an order slip? Is the plate count a number between 1 and 20? Is the dish written in letters, not scribbled? Anything wrong, he hands it back at once, with every problem circled, not just the first.

Mama still checks the things only she can know: is there jollof left? Is it past 9pm? The nephew can't know that from the slip. That's the line in this lesson: the gate checks the slip, Mama checks the world.

**Where the picture stops working.** The nephew can be tired and let a bad slip through. In Axum, once `ValidatedJson` is the only way a handler gets its body, the compiler makes sure no handler is ever reached with a slip that skipped the gate.

## Terms used in this lesson
<!-- bite: 697b0143-8f9b-427c-93b5-0c1b8f29fcf6 -->

1. **Validation**: This is checking that input has the right shape and sensible values, using only the input itself.
2. **Business rule**: This is a check that needs to know how things are right now, like "is this dish available?". It belongs in the service, not at the door.
3. **`deny_unknown_fields`**: This is a serde setting that makes reading JSON fail if it has a field the struct doesn't.
4. **Extractor**: This is a type that can build itself from a request, like `Json`, `Path` and `State`. A handler's arguments are all extractors.
5. **`FromRequest`**: This is the trait an extractor implements when it needs the request's body. One that only needs the headers, path or query implements `FromRequestParts` instead.
6. **Rejection**: This is what an extractor answers with when it can't build itself. It must be something Axum can turn into a response.
7. **Body limit**: This is the most bytes the server will read from a request body before it gives up with `413 Payload Too Large`.

## Step 1: no fields nobody asked for
<!-- bite: 2f60d5fd-f7fe-43d1-ba2d-ad533472e9aa -->

Add one word to the `#[serde(...)]` line of every type a client sends. In `src/menu/model.rs`:

```rust
#[derive(Debug, Deserialize, Validate)]
#[serde(rename_all = "camelCase", deny_unknown_fields)]
pub struct NewDish {
```

and the same on `DishChanges`, and on `NewOrder` and `StatusChange` in `src/orders/model.rs`.

**`deny_unknown_fields`** turns "ignore anything extra" into "refuse anything extra". `{"prise":1800}` is now an error that names the field, instead of a `200 OK` that did nothing. That's the important case: a client developer's typo is caught the first time they try, not weeks later when someone asks why prices never change.

It also closes a door. `NewOrder` has no `totalNaira` field, so a client could never *set* the total, but they might believe they had. Now they're told.

There's one more struct the client fills in: the query string for `GET /menu`. In `src/menu/handlers.rs`:

```rust
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct ListParams {
    available: Option<bool>,
}
```

so `/menu?availble=true` (a typo) is refused instead of quietly showing every dish.

## Step 2: checking values with `validator`
<!-- bite: 5b859b5f-e139-438b-bd81-790783233b00 -->

serde guarantees the JSON has the right fields with the right types. It doesn't check the values: an empty name, a price of -500 and a name of 4,000 characters all read fine.

That's what `validator` is for. Here's all of `src/menu/model.rs`:

```rust
use serde::{Deserialize, Serialize};
use validator::Validate;

#[derive(Clone, Debug, PartialEq, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct Dish {
    pub id: u64,
    pub name: String,
    pub price_naira: i64,
    pub available: bool,
    pub special: bool,
}

#[derive(Debug, Deserialize, Validate)]
#[serde(rename_all = "camelCase", deny_unknown_fields)]
pub struct NewDish {
    #[validate(length(min = 1, max = 80, message = "must be 1 to 80 characters"))]
    pub name: String,
    #[validate(range(min = 1, max = 1_000_000, message = "must be from ₦1 to ₦1,000,000"))]
    pub price_naira: i64,
    #[serde(default = "yes")]
    pub available: bool,
    #[serde(default)]
    pub special: bool,
}

fn yes() -> bool {
    true
}

#[derive(Debug, Default, Deserialize, Validate)]
#[serde(rename_all = "camelCase", deny_unknown_fields)]
pub struct DishChanges {
    #[validate(length(min = 1, max = 80, message = "must be 1 to 80 characters"))]
    pub name: Option<String>,
    #[validate(range(min = 1, max = 1_000_000, message = "must be from ₦1 to ₦1,000,000"))]
    pub price_naira: Option<i64>,
    pub available: Option<bool>,
    pub special: Option<bool>,
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_new_dish_breaking_two_rules_reports_both() {
        let dish = NewDish { name: String::new(), price_naira: 0, available: true, special: false };
        let errors = dish.validate().unwrap_err();
        let fields = errors.field_errors();
        assert!(fields.contains_key("name"));
        assert!(fields.contains_key("price_naira"));
    }

    #[test]
    fn changes_only_check_what_was_sent() {
        let changes = DishChanges { available: Some(false), ..Default::default() };
        assert!(changes.validate().is_ok());
    }
}
```

Read the attributes like a sentence. A new dish's **name** has a **length** of at least 1 and at most 80 characters. Its **price** is in the **range** ₦1 to ₦1,000,000 (a typo guard: nobody's jollof costs ₦15,000,000). `message` is what the client will be told.

1. **`#[derive(Validate)]`** writes a method, `validate()`, that checks every rule and returns `Result<(), ValidationErrors>`.
2. **It checks every field, not just the first that fails.** The test shows it: a dish with no name *and* no price reports both. A client developer fixes everything in one go.
3. **On an `Option` field, the rule applies only when the field was sent.** `DishChanges { name: None, .. }` passes; `name: Some("")` fails. That's exactly what `PATCH` needs.
4. **`length` counts characters, not bytes.** `ọ` is one character but three bytes, so a limit in bytes would cut Yoruba dish names short.
5. **`1_000_000`**: Rust lets you put `_` in numbers, anywhere, to make them easier to read. The compiler ignores it.
6. **`..Default::default()`** in the test: "every other field from `DishChanges::default()`", all `None`. It's why `DishChanges` derives `Default`.

And in `src/orders/model.rs`:

```rust
#[derive(Debug, Deserialize, Validate)]
#[serde(rename_all = "camelCase", deny_unknown_fields)]
pub struct NewOrder {
    pub dish_id: u64,
    #[validate(range(min = 1, max = 20, message = "you can order 1 to 20 plates"))]
    pub quantity: u32,
}

#[derive(Debug, Deserialize, Validate)]
#[serde(deny_unknown_fields)]
pub struct StatusChange {
    pub status: Status,
}
```

with `use validator::Validate;` at the top. `StatusChange` has no rules (serde already refuses a status that isn't one of the three), but it derives `Validate` anyway, so it can go through the same extractor as everything else.

## Step 3: an extractor of our own
<!-- bite: 4554bf7b-f843-414c-b485-e9fe2bd64e12 -->

Now there are two checks: serde reading the body, then `validate()`. Every handler could call `validate()` itself. But then one day someone forgets, and a handler runs with a bad body. Better to make a type that *can't exist* unless both checks passed, and make handlers ask for it.

`src/http.rs` is getting full, so make it a folder: move it to `src/http/mod.rs` (same contents; Rust finds `http/mod.rs` the same way it found `http.rs`), and add at the top:

```rust
mod validation;

pub use validation::{BadInput, FieldError, ValidatedJson};
```

Then the new file, `src/http/validation.rs`:

```rust
//! Reading a JSON body strictly, and checking its values, before a handler sees it.

use axum::{
    Json,
    extract::{FromRequest, Request, rejection::JsonRejection},
    http::StatusCode,
    response::{IntoResponse, Response},
};
use serde::{Serialize, de::DeserializeOwned};
use validator::{Validate, ValidationErrors};

/// Like `Json<T>`, but the value has also passed `T`'s validation rules.
/// A handler that takes `ValidatedJson<NewDish>` can't be reached with a bad dish.
pub struct ValidatedJson<T>(pub T);

impl<S, T> FromRequest<S> for ValidatedJson<T>
where
    S: Send + Sync,
    T: DeserializeOwned + Validate,
{
    type Rejection = BadInput;

    async fn from_request(req: Request, state: &S) -> Result<Self, Self::Rejection> {
        let Json(value) = Json::<T>::from_request(req, state).await.map_err(BadInput::from_json)?;
        value.validate().map_err(BadInput::from_validation)?;
        Ok(ValidatedJson(value))
    }
}
```

Read it slowly; it's the first trait in this subject you've implemented for Axum itself.

1. **`pub struct ValidatedJson<T>(pub T);`**: a wrapper, like `Json<T>`. The field is `pub` so handlers can take it apart: `ValidatedJson(new): ValidatedJson<NewDish>`.
2. **`impl<S, T> FromRequest<S> for ValidatedJson<T>`**: "a `ValidatedJson<T>` can be built from a request, in an app whose state is `S`". We don't use the state, so any `S` will do.
3. **`T: DeserializeOwned + Validate`**: it works for any `T` that serde can read from JSON and that has rules. **`DeserializeOwned`** means the value owns its data and doesn't borrow from the body, which is gone by the time the handler runs.
4. **`type Rejection = BadInput;`**: when it can't build itself, it answers with a `BadInput`, our own type (below).
5. **`Json::<T>::from_request(req, state).await`**: we don't read JSON ourselves. We ask Axum's `Json` extractor to do it, then add our check on top. `::<T>` tells Rust which `Json` we mean.
6. **`.map_err(BadInput::from_json)?`**: if `Json` refused, turn its refusal into ours, and return it.
7. **`value.validate().map_err(BadInput::from_validation)?`**: if a rule failed, the same.
8. **`async fn` in a trait.** `from_request` is async because reading a body means waiting for the bytes to arrive.

The refusal, in the same file:

```rust
/// What a client gets back when its input is refused at the door.
#[derive(Debug, Serialize)]
pub struct BadInput {
    #[serde(skip)]
    status: StatusCode,
    error: String,
    #[serde(skip_serializing_if = "Vec::is_empty")]
    fields: Vec<FieldError>,
}

#[derive(Debug, Serialize, PartialEq)]
pub struct FieldError {
    pub field: String,
    pub message: String,
}

impl BadInput {
    fn from_json(rejection: JsonRejection) -> Self {
        let status = match rejection {
            // Axum says 422 for JSON of the wrong shape. To us, that's bad input like any other: 400.
            JsonRejection::JsonDataError(_) => StatusCode::BAD_REQUEST,
            _ => rejection.status(),
        };
        BadInput { status, error: rejection.body_text(), fields: Vec::new() }
    }

    fn from_validation(errors: ValidationErrors) -> Self {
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
        BadInput { status: StatusCode::BAD_REQUEST, error: "some fields aren't right".to_string(), fields }
    }
}

impl IntoResponse for BadInput {
    fn into_response(self) -> Response {
        (self.status, Json(self)).into_response()
    }
}
```

1. **`#[serde(skip)]`** leaves the status out of the JSON; it goes in the response's status line instead.
2. **`skip_serializing_if = "Vec::is_empty"`** leaves `fields` out when there are none, so a broken-JSON answer is just `{"error": "..."}`.
3. **`from_json` keeps Axum's status, except one.** A missing `content-type` stays 415, a body too big stays 413, broken JSON stays 400. But JSON of the wrong shape (a string where a number goes, an unknown field) is 422 in Axum, and 400 to us. Why: 422 is what our *service* says when a rule is broken ("I understood you, and the answer is no"). Keeping 400 for everything wrong at the door means a client can tell "fix your request" from "Mama said no" by the status alone.
4. **`rejection.body_text()`** is Axum's message, like "Failed to deserialize the JSON body into the target type: unknown field `prise`...". Good enough for a developer to act on. ([[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]] gives every refusal a short code, too.)
5. **`from_validation`** turns validator's errors into a list. `field_errors()` gives a map from each field's name to its errors; `flat_map` flattens "fields, each with errors" into one list of `FieldError`s; `move |e|` lets the inner closure keep `field`. `e.message.as_deref().unwrap_or(&e.code)` uses our `message` if we wrote one, else validator's code (`"length"`).
6. **`sort_by`**: the map has no order, so without sorting, the same bad request could list its fields in a different order each time. Tests and client developers both like stable answers.

### Field names the client recognises

validator reports fields by their **Rust** names: `price_naira`. The client sent `priceNaira`. A message about a field they never sent is confusing, so one small function at the bottom of the file converts:

```rust
/// `price_naira` → `priceNaira`, so field names match the JSON the client sent.
fn camel_case(snake: &str) -> String {
    let mut out = String::new();
    let mut upper = false;
    for c in snake.chars() {
        if c == '_' {
            upper = true;
        } else if upper {
            out.extend(c.to_uppercase());
            upper = false;
        } else {
            out.push(c);
        }
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn camel_case_matches_serde() {
        assert_eq!(camel_case("price_naira"), "priceNaira");
        assert_eq!(camel_case("name"), "name");
        assert_eq!(camel_case("dish_id"), "dishId");
    }
}
```

`c.to_uppercase()` gives an iterator, not a `char`, because some letters become two when made upper case (the German `ß` becomes `SS`). `out.extend(...)` adds all of them.

## Seeing the validation door
<!-- bite: 857a2a04-3ad7-46b3-8b2f-6719517716c9 -->

Here's the door that step 3 built:

![ValidatedJson at the door: serde with deny_unknown_fields refuses a field nobody asked for, then validator checks every value rule and reports every bad field at once in camel case; only a body that passes both reaches the handler](../../../images/ax-validation-door.svg)

## The Rust in this lesson
<!-- bite: e0874cbe-5f99-41bf-89e6-fcfd9ce17942 -->

1. **`#[serde(deny_unknown_fields)]`**: reading fails on a field the struct doesn't have.
2. **`#[derive(Validate)]` and `#[validate(length(...))]`, `#[validate(range(...))]`**: rules on fields, checked by a generated `validate()` method that reports every failure at once. On an `Option`, a rule applies only when the field was sent.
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
13. **`sort_by(|a, b| a.field.cmp(&b.field))`**: sort with your own comparison, so the same bad request always lists its fields in the same order.
14. **`char::to_uppercase()` and `String::extend`**: case changes can give more than one character.

## Your project so far
<!-- bite: 97c6619a-07b4-498e-9565-30bae6cf82ad -->

```text
mama-put/
├── Cargo.toml             ← + validator (derive)
└── src/
    ├── main.rs
    ├── lib.rs
    ├── clock.rs
    ├── http/
    │   ├── mod.rs         ← was http.rs; + mod validation, pub use ValidatedJson, BadInput, FieldError
    │   └── validation.rs  ← ValidatedJson (FromRequest), BadInput, camel_case, 1 test
    ├── menu/
    │   ├── model.rs       ← NewDish and DishChanges: deny_unknown_fields, Validate rules; 2 tests
    │   ├── handlers.rs    ← ListParams denies unknown fields (ValidatedJson not used yet)
    │   └── ...
    └── orders/
        ├── model.rs       ← NewOrder (quantity 1 to 20) and StatusChange: deny_unknown_fields, Validate
        └── ...
```

## Common mistakes
<!-- bite: b4967f7c-b280-4d24-99a6-f0e9f39e21b9 -->

1. **Leaving out `deny_unknown_fields`.** A typo in a field name turns into a request that silently does nothing, answered 200.
2. **Reporting only the first bad field.** `validate()` collects them all; send them all, so the client fixes everything in one go.
3. **Field names in Rust's spelling.** The client sent `priceNaira`; tell them about `priceNaira`, not `price_naira`.
4. **Limits in bytes for text people type.** `length` counts characters, which is what a person means by "80 characters" — `ọ` is one character, three bytes.
5. **Checking values by hand with `if`s scattered through handlers.** The rules belong on the struct, and the checking in the extractor, so no handler can forget.

## Check your understanding
<!-- bite: 615e8b82-72fe-4df1-8739-51a34c4287ea -->

Try each one before you open the answer.

1. <!-- q: open id="5725d566" -->
   What does `deny_unknown_fields` change for `{"prise":1800}` sent to `PATCH /menu/1`, and why is the old behaviour worse than an error?

   <details><summary>Answer</summary>

   Before, serde ignored the unknown field `prise`, the `PATCH` changed nothing, and the answer was 200 with the dish unchanged. Now it's a 400 naming the unknown field. The old way hides a client's bug until someone notices prices never change.

   </details>

2. <!-- q: mcq id="eedc97f3" -->
   A new dish arrives with an empty name and a price of 0. How many problems does the client hear about, and why?

   - [ ] One: `validate()` stops at the first bad field
   - [x] Both: `validate()` checks every rule on every field and collects all the failures
   - [ ] None, until the service checks it again

   <details><summary>Answer</summary>

   Both. `validate()` checks every rule on every field and collects all the failures, and `BadInput` lists them all, so the client can fix everything at once.

   </details>

3. <!-- q: open id="fb396a3e" -->
   Why is `ValidatedJson` an extractor instead of a `validate()` call at the top of each handler?

   <details><summary>Answer</summary>

   So it can't be forgotten. A handler that takes `ValidatedJson<NewDish>` can't run unless both serde and the rules passed; the check is the argument's type, not a line someone might delete.

   </details>

4. <!-- q: open id="6ac28116" -->
   In `impl<S, T> FromRequest<S> for ValidatedJson<T>`, what do `S` and `T` stand for, and what must `T` be able to do?

   <details><summary>Answer</summary>

   `S` is the app's state type (any, since the extractor doesn't use it) and `T` is the type being read. `T` must be readable from JSON into owned data (`DeserializeOwned`) and have validation rules (`Validate`).

   </details>

5. <!-- q: mcq id="df08ecad" -->
   Axum answers JSON of the wrong shape with 422. Why does `BadInput` change it to 400?

   - [ ] Because 422 is reserved for bodies that are too large
   - [x] So the status says who said no: 400 means "your request is wrong, fix it" at the door; 422 means a service rule refused a well-formed request
   - [ ] Because serde rejects 422 as a status code

   <details><summary>Answer</summary>

   So the status says who said no. 400 always means "your request is wrong, fix it", from the door. 422 means the request was fine but a rule in the service refused it.

   </details>

6. <!-- q: open id="6be3248b" -->
   `DishChanges { name: None, ..Default::default() }` passes validation, but `name: Some("")` fails. Why, and why is that exactly what `PATCH` needs?

   <details><summary>Answer</summary>

   On an `Option` field the rule applies only when the field was sent. `None` means "not sent, keep the old value", so it isn't checked; `Some("")` was sent and breaks `length(min = 1)`. That is `PATCH` in one rule: absent fields are left alone, present fields must be good.

   </details>

## Practice
<!-- bite: d48d7c10-6bae-4c84-98f2-248f7c09a0e7 -->

1. Add a rule that a dish name can't start or end with a space, using `validator`'s `regex` rule or a `custom` function. Decide whether it belongs at the door or in the service, and say why.
2. Write a test for `BadInput::from_validation` (it's private, but the test module can see it) that checks the fields come out sorted and in camel case.
3. Add `#[validate(length(max = 200))]` to a new optional field on `NewOrder`, `note: Option<String>` ("no pepper, please"), and check that orders without a note still work.

**Done when** `NewDish`, `DishChanges`, `NewOrder` and `StatusChange` all deny unknown fields and carry their rules, `ValidatedJson` exists and refuses with `BadInput` (400 at the door, every bad field named in camel case), unknown fields in bodies and in the menu's query are refused, and `cargo test` passes — handlers don't use the extractor yet; that is the next lesson.

## Before moving on
<!-- bite: a50eb811-29a6-42dd-9e90-1ca3214fa646 -->

The door is built: serde reads strictly, `validator` checks every value at once, and `ValidatedJson` makes "this body was checked" something the type system knows. But no handler uses it yet, Axum will still read a 2 MB body, and a bad path or query still refuses in plain text. Next lesson puts `ValidatedJson` in every handler, caps the body at 16 KB for this API, and draws the line between the door and Mama's rules.

**Next:** [[backend/frameworks/axum/02-the-core-backend/008-validation-2|Input Validation 2: Checking Every Request]]. Using the extractor in every handler, capping the body, and validation (400) against business rules (422).

## Related
<!-- bite: 02ac6919-8f44-457e-8668-4e3c0b2f4339 -->

- [[backend/frameworks/axum/02-the-core-backend/006-state-and-dependency-injection|Previous: State and Dependency Injection]]
- [[backend/frameworks/axum/02-the-core-backend/008-validation-2|Next: Input Validation 2: Checking Every Request]]
- [[backend/frameworks/net-http/02-the-core-backend/007-validation-1|The same lesson in net/http]] — a strict decoder by hand, and validator's struct tags
- [[backend/08-cross-cutting/01-validation-and-dtos-1/index|Validation and DTOs]] — the idea, and where each check belongs
- [[backend/frameworks/axum/02-the-core-backend/003-routing-and-extractors|Routing and Extractors]] — the extractors this lesson builds on

## About this lesson
<!-- bite: 058f8217-0fa4-44aa-be4b-ff096d6d53de -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, picture, tagged quiz split from part 2, named lesson links) without running the code again.
- **Level:** Intermediate. Lesson 7 of the [[backend/frameworks/axum/index|Axum]] subject. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8, serde and validator 0.21. Covers `deny_unknown_fields` on bodies and the menu's query, value rules with `#[derive(Validate)]` including `length` counting characters and rules on `Option` fields applying only when sent, an extractor of our own, `ValidatedJson<T>`, implementing `FromRequest` with its own `Rejection` (`BadInput`), keeping 400 for the door and 422 for the service, and every bad field reported at once in camel case and in a stable order. Putting it in the handlers, the body cap and the full door-versus-service line are in [[backend/frameworks/axum/02-the-core-backend/008-validation-2|Input Validation 2: Checking Every Request]].
- **Written:** split from the old lesson *Input Validation* into 2 parts on 2026-12-10; this is part 1. Brought to the standard on 2026-12-12.
