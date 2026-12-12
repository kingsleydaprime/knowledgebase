---
id: 14e20514-35eb-4bd9-90fd-66be9af2f774
---

# Input Validation 2: Checking Every Request

In part 1 we built the door — strict fields, value rules, and `ValidatedJson` — but no handler walks through it yet. So how does every handler check its body in its signature, how big a body should this API accept, and which checks belong at the door rather than in Mama's rules?

## Before you start
<!-- bite: dd674a0f-f8a0-4773-a367-ed9197d99b06 -->

You should have:

1. Finished [[backend/frameworks/axum/02-the-core-backend/007-validation-1|Input Validation 1: Describing Good Input]], so `ValidatedJson` and `BadInput` exist, the models deny unknown fields and carry their rules, and `cargo test` passes.
2. Read [[backend/08-cross-cutting/01-validation-and-dtos-1/index|Validation and DTOs]] if you want the idea before the Rust version. It's not required.

After this lesson you will be able to:

1. Take every body through `ValidatedJson` in the handler's signature, so no handler can be reached with a bad body.
2. Cap the body at a size sized for this API, with `DefaultBodyLimit`.
3. Say which checks belong at the door (400, 413) and which belong in the service (404, 409, 422) — and why the service still checks its own rules.

## What checking every request means
<!-- bite: aacb4bc5-9fed-43de-9a80-29ccb95e9721 -->

**Checking every request means each handler gets its body, path and query only through extractors that have already refused anything wrong, and stops before its first line if any of it is wrong.**

This is part 2 of 2 on validation. We put `ValidatedJson` into every handler, add the 16 KB body cap, look at the path and query extractors, and then draw the line between a request that's badly formed and one that's fine but breaks one of Mama's rules.

## Where we stopped
<!-- bite: 2a4eb04a-2f4a-4dcf-b1ca-b15f0d3a1059 -->

Part 1 ended with a door nobody uses. The handlers still take `Json(...)`, so this still gets a `201`:

```bash
curl -s -X POST localhost:8080/menu -H 'x-staff-key: sekret' -H 'content-type: application/json' -d '{"name":"","priceNaira":0}'
```

And Axum will still read a body of up to 2 MB, for an API whose biggest request is a few hundred bytes. By the end of this lesson that request is a 400 naming both fields, and a 20,000-byte body never gets parsed at all.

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

16 KB: dozens of times our biggest real body, and tiny for the server. A bigger body gets **413 Payload Too Large**, from the `Json` extractor, before any of it is parsed. ([[backend/frameworks/axum/04-who-can-do-what/030-security-2|Security 2]] adds the other kinds of limit: on uploads, and on how many requests one client can send.)

## Step 6: the path and the query are input too
<!-- bite: 6d845e17-ca3e-46fc-86f3-47eea4a21691 -->

They're already typed. `Path<u64>` refuses `/menu/abc` with a 400 before the handler runs, and `Query<ListParams>` refuses `?available=maybe`. With `deny_unknown_fields` on `ListParams`, a misspelt filter is refused too.

What isn't right yet is how they refuse: in plain text, in Axum's words, a different shape from `BadInput`. [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]] gives every refusal, from every extractor, one shape.

## The line between validation and rules
<!-- bite: e72155a8-2a58-4c68-8119-2af20c889474 -->

Now there are two layers of checks, and it matters which goes where.

**At the door (`ValidatedJson`, `Path`, `Query`):** anything you can check by looking at the request alone. Is it JSON? Are the fields known? Is the name present and short enough? Is the quantity between 1 and 20? Is the ID a number? These give **400 Bad Request**.

**In the service:** anything that needs to know the state of the world. Does dish 7 exist? Is it available? Is the shop open? Is this status change going forwards? These give 404, 409, or **422 Unprocessable Content**.

Should the service *still* check that a price is positive, now the door does? **Yes.** The service will be called from places that don't go through `ValidatedJson`: a background job, [[backend/frameworks/axum/06-other-ways-to-talk/051-graphql-1|the GraphQL API]], [[backend/frameworks/axum/06-other-ways-to-talk/055-mcp-server-1|the MCP server]], a test. "A dish's price is more than ₦0" is Mama's rule, and the service must hold it whoever calls. The door check is there to give HTTP clients a clear, early, field-by-field answer. It's a kindness and a first defence, not the only one.

And some checks only the service can do even for a request that passed the door. `"   "` (three spaces) has a length of 3, so it passes `length(min = 1)`. The service trims it first and refuses it with `NoName`, a 422. Both checks, each in its place.

## Seeing the door and the service
<!-- bite: d5546fd8-2909-4a69-9620-988ab8b6fd0f -->

Here's the line, drawn:

![The door checks the slip (ValidatedJson, Path, Query, the 16 KB limit: 400 or 413), the service checks the world (404, 409 or 422), and the service still holds its own rules because jobs and tests never pass through the door](../../../images/ax-door-vs-service.svg)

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

Every one of those is from a run of this lesson's code. The last one sends 20,000 bytes of the letter `a`, and it's refused before any of it is parsed. Notice the query error is still plain text, not JSON: that's [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]]'s job.

## The Rust in this lesson
<!-- bite: 48f1c771-a92c-48b4-818b-3e3ea160f427 -->

1. **An extractor in a handler signature**, `ValidatedJson(new): ValidatedJson<NewDish>`: destructuring the wrapper to get the checked value. The type is the proof the checks ran.
2. **A handler that won't compile until its input derives `Validate`**: `ValidatedJson<T>` needs `T: Validate`, so a new handler taking it is a compile error until the rules exist.
3. **`.layer(DefaultBodyLimit::max(16 * 1024))`**: a limit layer on the router. `16 * 1024` is 16,384 bytes, written as the multiplication so the unit is visible.
4. **Typed extractors refusing before the handler**, `Path<u64>` and `Query<ListParams>`: the path and query are parsed into real types at the door, the same place the body check lives.
5. **`Json(...)` for answers, `ValidatedJson` for input**: the wrapper is only for what comes in; what a handler sends back is still plain `Json`.

The Rust that built the door itself — `deny_unknown_fields`, `#[derive(Validate)]`, implementing `FromRequest` — is listed in [[backend/frameworks/axum/02-the-core-backend/007-validation-1|Input Validation 1]].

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
2. **Copying an old handler's `Json(...)` signature.** It compiles, and the new handler has no door at all. Every input goes through `ValidatedJson`.
3. **Only checking at the door.** Jobs, GraphQL and tests skip the door. Mama's rules live in the service.
4. **Business rules at the door.** "Is the dish available?" needs the store; it's the service's question.
5. **The framework's body limit.** 2 MB is a default for everyone; set yours for your API.

## Check your understanding
<!-- bite: dafe697b-e5ee-459a-af7e-5a954b7fa367 -->

Try each one before you open the answer.

1. <!-- q: open id="81250560" -->
   The door already refuses a price of 0. Why does `MenuService::add` still check it?

   <details><summary>Answer</summary>

   Because the service is called from places that don't go through `ValidatedJson`: background jobs, GraphQL, the MCP server, tests. The rule must hold for all of them.

   </details>

2. <!-- q: open id="72bab30c" -->
   `{"name":"   ","priceNaira":700}` passes the door. What refuses it, and with which status?

   <details><summary>Answer</summary>

   The service. It trims the name to `""` and returns `MenuError::NoName`, which is a 422.

   </details>

3. <!-- q: mcq id="62f053d6" -->
   Why cap the body at 16 KB when Axum already caps it at 2 MB?

   - [ ] Because JSON over 16 KB is always invalid
   - [x] Because every allowed byte is memory the server may have to hold for every request at once, and our biggest real body is a few hundred bytes
   - [ ] Because 413 is a better status than 400

   <details><summary>Answer</summary>

   Because every allowed byte is memory the server may have to hold, for every request at once. Our biggest real body is a few hundred bytes, so 16 KB is plenty and 2 MB is an invitation.

   </details>

4. <!-- q: open id="47e84902" -->
   A handler takes `ValidatedJson(new): ValidatedJson<NewDish>`. What does its signature alone guarantee, before its body runs?

   <details><summary>Answer</summary>

   That serde read the body strictly (no unknown fields) and every `validator` rule on `NewDish` passed. If those checks hadn't passed, the extractor would have refused and the handler would never have been called — and a handler whose input type doesn't derive `Validate` won't compile at all.

   </details>

5. <!-- q: exact id="d9234326" answer="413" -->
   A client sends a 20,000-byte body to `POST /menu`, with the 16 KB cap in place. What status does it get, and is any of it parsed?

   <details><summary>Answer</summary>

   413 Payload Too Large, and none of it is parsed. `DefaultBodyLimit::max(16 * 1024)` refuses the body while it is being buffered — 20,000 > 16,384 — before `Json` tries to read it.

   </details>

## Practice
<!-- bite: febbabf7-ad7e-46b5-aa8d-53a57953e50d -->

1. Make the `fields` messages for `NewOrder` mention the value sent: "you sent 21; you can order 1 to 20 plates". (`validator` puts the value in `e.params`.)
2. Lower the body limit to 100 bytes, and find out which of the curl requests above stops working. Then put it back to 16 KB.
3. Change one handler back to plain `Json(...)` and send it a bad body. It still parses and the handler runs — that is the hole `ValidatedJson` closes. Put it back, and check with `grep` that no handler takes `Json` for input any more (answers may still use it).

**Done when** every body is read through `ValidatedJson`, unknown fields in bodies and in the menu's query are refused with 400, bad values come back as a sorted list of camel-case fields, bodies over 16 KB get 413, the services still hold their own rules, and `cargo test` passes.

## Before moving on
<!-- bite: eb543af8-1b8e-4dd3-a2cb-8c232b8b9bb2 -->

Nothing reaches a handler now without passing the door: the shape is checked by serde, strictly, the values by validator, all at once, and the size by a limit sized for this API. And you've written your first extractor, which made "this body was checked" something the type system knows.

But look at the refusals. A bad field is `{"error", "fields"}`; a missing dish is plain text; a bad path is Axum's plain text; an unknown route is an empty 404; a panic is "Service panicked". Five shapes. Next lesson: errors and structured responses, with one `ApiError` for the whole app, the standard problem-details shape, request IDs in every answer and every log line, and `{"data": ...}` around every success.

**Next:** [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors and Structured Responses 1: One Shape, in Business Words]]. One error type for the whole app, so every refusal — handler, extractor, guard or fallback — has the same shape.

## Related
<!-- bite: c2517400-3f42-4184-a83a-d780d0fdda7a -->

- [[backend/frameworks/axum/02-the-core-backend/007-validation-1|Previous: Input Validation 1: Describing Good Input]]
- [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Next: Errors and Structured Responses 1: One Shape, in Business Words]]
- [[backend/frameworks/net-http/02-the-core-backend/007-validation-1|The same lesson in net/http]] — a strict decoder by hand, and validator's struct tags
- [[backend/08-cross-cutting/01-validation-and-dtos-1/index|Validation and DTOs]] — the idea, and where each check belongs
- [[backend/frameworks/axum/02-the-core-backend/003-routing-and-extractors|Routing and Extractors]] — the extractors this lesson builds on

## About this lesson
<!-- bite: c236c366-3e1c-4c91-8dc5-69b7d3353426 -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, picture, tagged quiz split from part 1, named lesson links) without running the code again.
- **Level:** Intermediate. Lesson 8 of the [[backend/frameworks/axum/index|Axum]] subject. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8, serde and validator 0.21. Covers taking every body through `ValidatedJson` in the handler's signature (the type as the proof, and a compile error until the input derives `Validate`), `DefaultBodyLimit::max(16 * 1024)` and why Axum's 2 MB default is too generous for this API, typed path and query values already refusing at the door, and the line between validation at the door (400, 413) and business rules in the service (404, 409, 422) — including why the service still checks its own rules for callers that never pass the door. Building the door itself is in [[backend/frameworks/axum/02-the-core-backend/007-validation-1|Input Validation 1: Describing Good Input]].
- **Written:** split from the old lesson *Input Validation* into 2 parts on 2026-12-10; this is part 2. Brought to the standard on 2026-12-12.
