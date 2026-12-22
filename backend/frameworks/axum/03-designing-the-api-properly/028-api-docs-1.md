---
id: 53cfe39d-7090-4541-9091-d72408c63dd0
---

# API Docs with OpenAPI 1: Schemas That Describe Themselves

**API docs are the description of an API that other developers build against: every route, what it takes, what it sends back, and how it fails.**

## Before you start
<!-- bite: 819344a8-e074-4361-a1f3-3dca297a8fd1 -->

You should have:

1. Finished [[backend/frameworks/axum/03-designing-the-api-properly/026-versioning-2|Versioning 2]], so v1 and v2 are served side by side from generic handlers, and `cargo test` passes.
2. Seen a JSON Schema, or be ready to read one. An OpenAPI file uses JSON Schema to describe each body.

After this lesson you will be able to:

1. Say what OpenAPI is, and choose between writing the spec first and generating it from code.
2. Derive schemas from the real wire types with `#[derive(ToSchema)]`, including generic shapes like `Envelope<DishV2>`.

## What API docs and OpenAPI are
<!-- bite: 3c8479f0-907a-416a-9191-25ee3f3d013d -->

The phone team asks: "what exactly does v2 send and accept?" Right now the honest answer is "read the Rust" — and they can't read Rust. How do you write API docs that come from the code itself, so they can't drift from it? **The standard way to write them is OpenAPI, a JSON or YAML file that tools turn into web pages, client code and tests. In Rust, the usual tool is utoipa, which builds the OpenAPI file from your own Rust types, so the docs describe what the code really sends.**

This is part 1 of 2. Here the schemas learn to describe themselves, generated from the real wire types. Part 2 describes the routes, gathers everything into one document, serves it, and tests that the document and the app agree.

## What to install
<!-- bite: a086250c-e516-4b73-a025-7745c2cf8f9f -->

```bash
cargo add utoipa
cargo add utoipa-scalar --features axum
```

1. **`utoipa`** builds an OpenAPI description from Rust: a derive for schemas, an attribute for routes, and a derive that gathers them into one document.
2. **`utoipa-scalar`** serves **Scalar**, a docs page that reads the spec and lets you try each route from the browser.

## Where we stopped
<!-- bite: ba963154-3ab3-4ed4-9ae6-27aacd557dda -->

The phone team asked "what exactly does v2 send and accept?", and the honest answer is "read the Rust". They can't. They need to know that a price is `{"amount", "currency"}` in kobo, that `sort` takes `-price`, that a bad body gets a problem with an `errors` list, and that `POST /v2/menu` needs a staff key. Today, that knowledge is spread across `versions.rs`, `handlers.rs`, `extract.rs` and `deprecation.rs`.

## Think of it like this
<!-- bite: 6ea942eb-d0e1-4f09-8ffd-5add8e314bcd -->

Mama's regulars know the menu by heart. A new customer doesn't. So Mama paints a board: every dish, what's in it, the price, and "ask at the counter if you want extra pepper". A painted board is only useful if it's right, though. If Mama changes the price of jollof and forgets the board, customers are angrier than if there were no board at all.

The OpenAPI file is the board. utoipa paints it from the pots themselves, so a new price is on the board the moment it's in the pot.

**Where the picture stops working.** Part of our board can't be painted from the pots: the list of routes. So we paint that part by hand, and send someone round every morning to check each route on the board is a real counter (a test). If it isn't, the test fails before any customer sees the board.

## Terms used in this lesson
<!-- bite: 73cb5a9c-2615-429e-ab1c-1703a48936a3 -->

1. **OpenAPI**: This is a standard format for describing an HTTP API: its paths, parameters, bodies, responses and security. Version 3.1 uses JSON Schema for bodies.
2. **Spec**: This is short for specification, the OpenAPI file itself.
3. **Schema**: This is the description of one shape of JSON: its fields, their types, which are required, and their limits.
4. **Spec-first**: This means writing the spec by hand, then generating or checking code against it.
5. **Code-first**: This means writing the code, then generating the spec from it.
6. **Security scheme**: This is the part of a spec that says how a client proves who it is, like "send `X-Staff-Key` in a header".
7. **Contract test**: This is a test that checks the code and the spec agree.

## Code-first or spec-first?
<!-- bite: 52a995ab-2559-4ea4-98fc-a759ec4891e6 -->

The Go version of this lesson writes the spec first, in YAML, and generates Go types from it. Both ways are respectable:

1. **Spec-first** is best when the spec is agreed before the code exists, between teams, or for a public API. The YAML is the contract; the code follows.
2. **Code-first** is best when one team owns both, and the code is where the truth lives. The spec is generated, so it can't describe a field the code doesn't send.

Rust leans code-first, because its type system already says so much: serde's `rename_all`, `Option` for optional fields, enums for fixed sets of values. utoipa reads all of that. And our v2 wire types from [[backend/frameworks/axum/03-designing-the-api-properly/026-versioning-2|Versioning 2]] are already exactly the shapes clients see, kept apart from the domain types for this very reason.

## Step 1: schemas from the real types
<!-- bite: 0be275ba-3c8e-4eb3-b0ea-1b89e472acdd -->

Add `ToSchema` to every v2 wire type. In `src/menu/versions.rs`:

```rust
#[derive(Serialize, ToSchema)]
#[serde(rename_all = "camelCase")]
pub struct DishV2 {
    id: i64,
    name: String,
    price: Amount,
    available: bool,
    special: bool,
    portions_left: i32,
}
```

and the same on `NewDishV2` and `DishChangesV2`, with `use utoipa::ToSchema;` at the top. **`#[derive(ToSchema)]`** writes a JSON Schema for the struct at compile time, and it reads serde's attributes as it does: `rename_all = "camelCase"` makes the schema say `portionsLeft`, and `Option<String>` makes a field not required. Here's the schema it produced for `DishV2`:

```json
{"type": "object",
 "required": ["id", "name", "price", "available", "special", "portionsLeft"],
 "properties": {"id": {"type": "integer", "format": "int64"}, "name": {"type": "string"},
                "price": {"$ref": "#/components/schemas/Amount"}, "portionsLeft": {"type": "integer", "format": "int32"}, ...}}
```

`price` points at `Amount`'s own schema, because `Amount` derives `ToSchema` too. In `src/money.rs`:

```rust
#[derive(Clone, Copy, Debug, PartialEq, Serialize, Deserialize, Validate, ToSchema)]
#[serde(deny_unknown_fields)]
pub struct Amount {
    /// In kobo: ₦1 is 100.
    #[schema(minimum = 1, maximum = 100_000_000, example = 150000)]
    #[validate(range(min = 1, max = 100_000_000, message = "must be from 1 kobo to ₦1,000,000"))]
    pub amount: i64,
    pub currency: Currency,
}
```

1. **A `///` doc comment becomes the field's description** in the spec. Write it for the phone team.
2. **`#[schema(minimum = ..., maximum = ..., example = ...)]`** adds limits and an example. utoipa doesn't read validator's rules, so the limits are written twice, once for checking and once for telling. They sit on neighbouring lines, so a change to one stares at the other. (Practice 2 makes a test that catches them disagreeing.)
3. **`Currency`, an enum, becomes `{"type": "string", "enum": ["NGN"]}`**, from serde's `rename`.

`ToSchema` also goes on `OrderV2`, `NewOrder`, `Status` and `StatusChange` in the orders module, on `FieldError`, and on the response shapes in `src/http/error.rs`:

```rust
#[derive(Serialize, ToSchema)]
pub struct Envelope<T> {
    data: T,
}
```

```rust
#[derive(Serialize, ToSchema)]
#[serde(rename_all = "camelCase")]
pub struct Problem<'a> {
```

`Envelope` and `Problem` become `pub`, and are exported from `http/mod.rs`, so the docs can name them. `Envelope<T>` is generic, and utoipa handles that: the docs can say `Envelope<DishV2>`, and the schema becomes `{"data": DishV2}`. That's the real envelope type `Data` uses, not a copy, so the docs' envelope can't drift from the real one.

The two list `meta` types from [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-1|Listing 1]] and [[backend/frameworks/axum/03-designing-the-api-properly/022-listing-4|Listing 3]] move out of the handler files into `error.rs`, beside `Page`, with `ToSchema`, so the docs can name them too:

```rust
/// Where an offset page sits: `limit`, `offset`, and how many match in all.
#[derive(Serialize, ToSchema)]
pub struct OffsetMeta {
    pub limit: i64,
    pub offset: i64,
    pub total: i64,
}

/// Where a cursor page sits. No `nextCursor` means this is the last page.
#[derive(Serialize, ToSchema)]
#[serde(rename_all = "camelCase")]
pub struct CursorMeta {
    pub limit: i64,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub next_cursor: Option<String>,
}
```

## Seeing where the docs come from
<!-- bite: cdce902d-eedd-4624-abe1-78aa216137e7 -->

The wire type, the schema it produces, and the limits written twice.

![utoipa derives DishV2's JSON Schema from the real wire type: serde's rename_all camelCase makes portionsLeft (never portions_left), price points at Amount's own schema, and the limits are written twice — validator enforcing 1 to 100,000,000 kobo, #[schema] telling the same — so a change to one must be made to the other](../../../images/ax-utoipa-schemas.svg)

## The Rust in this lesson
<!-- bite: 0fed32d9-741c-4a82-9cac-6142103488e5 -->

1. **`#[derive(ToSchema)]`**: a JSON Schema for a type, built at compile time from its fields and serde attributes (`rename_all`, `Option` for not-required, doc comments for descriptions). No copy of the type is made for the docs.
2. **`#[schema(...)]` on fields, and `///` doc comments** as descriptions and examples. utoipa doesn't read validator's rules, so limits are written twice, on neighbouring lines.
3. **Generic schemas, `Envelope<DishV2>` and `Page<DishV2, OffsetMeta>`**: the real envelope type, so the docs' shape can't drift from the handlers'.

## Your project so far
<!-- bite: 56252821-3654-46dc-9df7-e6227889d15b -->

```text
mama-put/
├── Cargo.toml             ← + utoipa, utoipa-scalar (axum)
└── src/
    ├── money.rs           ← ToSchema on Amount and Currency
    ├── http/
    │   ├── error.rs       ← ToSchema on Problem, Envelope, Page, FieldError; OffsetMeta and CursorMeta moved here
    │   └── mod.rs         ← + exports Envelope, Problem, OffsetMeta, CursorMeta
    ├── menu/
    │   ├── versions.rs    ← ToSchema on DishV2, NewDishV2, DishChangesV2
    │   └── mod.rs         ← + exports the v2 wire types
    └── orders/
        ├── model.rs       ← ToSchema on NewOrder, Status, StatusChange
        └── versions.rs    ← ToSchema on OrderV2
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: e60af4ab-10ad-441b-9710-fab7f0fc6e78 -->

1. **Docs written beside the code by hand, in a wiki.** They're wrong within a month. Generate what you can; test what you can't.
2. **A copy of a type just for the docs.** It drifts from the real one. Derive `ToSchema` on the type the handler sends.
3. **Limits in the schema that disagree with validator's.** The docs promise one thing and the door enforces another. They are written twice; keep them side by side and test them.
4. **Deriving schemas on the domain types.** `Dish` has no serde and is never sent; its schema would describe the code's shape, not the clients'. The wire types are the contract.

## Check your understanding
<!-- bite: 00a90abe-1f06-4561-a4c5-5850b0be9176 -->

Try each one before you open the answer.

1. <!-- q: open id="82d8d9d5" -->
   When is spec-first the better choice, and why does this lesson choose code-first?

   <details><summary>Answer</summary>

   Spec-first is better when the spec must be agreed before the code exists, between teams, or for a public API where the document is the contract. This lesson chooses code-first because one team owns both, the Rust types already say most of what a spec needs, and generating the schemas from the real wire types means they can't describe a field the code doesn't send.

   </details>

2. <!-- q: open id="584a15d8" -->
   What does `#[derive(ToSchema)]` on `DishV2` read to know the field is called `portionsLeft` and not `portions_left`?

   <details><summary>Answer</summary>

   serde's `#[serde(rename_all = "camelCase")]` attribute on the struct. utoipa reads serde's attributes when it derives the schema.

   </details>

3. <!-- q: mcq id="af7d9170" -->
   Why derive `ToSchema` on `DishV2` itself instead of writing its schema by hand in the spec?

   - [x] The schema is generated from the type the handler sends, so it can't describe a field the code doesn't send
   - [ ] Hand-written schemas are always slower to read
   - [ ] utoipa forbids hand-written schemas
   - [ ] The compiler checks hand-written JSON

   <details><summary>Answer</summary>

   The derived schema comes from the real wire type, at compile time. Rename the field in `DishV2` and the docs change with it; a hand-written copy would quietly keep describing the old name.

   </details>

4. <!-- q: open id="250fe6bb" -->
   utoipa doesn't read validator's rules. What risk does that create for `Amount.amount`, and how does this lesson keep it small?

   <details><summary>Answer</summary>

   The limits are written twice — `#[validate(range(1, 100_000_000))]` to enforce and `#[schema(minimum = 1, maximum = 100_000_000)]` to tell — so they can drift apart and the docs can promise what the door refuses. Keeping them on neighbouring lines makes a change to one stare at the other, and practice 2 writes a test that catches them disagreeing.

   </details>

5. <!-- q: mcq id="68fd0558" -->
   The docs say a dish response is `Envelope<DishV2>`. What does utoipa do with that?

   - [x] It writes a schema whose `data` is `DishV2`'s schema, from the same generic type the handlers return
   - [ ] It copies the fields of `DishV2` into the envelope by hand
   - [ ] It refuses generic types
   - [ ] It describes the domain `Dish` instead

   <details><summary>Answer</summary>

   `Envelope<T>` is generic and utoipa handles that: the schema becomes `{"data": DishV2}`. That's the real envelope type `Data` uses, not a copy, so the docs' envelope can't drift from the real one.

   </details>

## Practice
<!-- bite: 6bd9b83d-c43a-4a9e-ae78-533b9b4f0b8b -->

1. Add a `///` description and an `example` to every field of `NewDishV2`, so the docs page can show a real dish. (Amounts in kobo: ₦1,500 is `150000`.)
2. Write a test that builds `Amount`'s schema (or the doc) and checks `minimum`/`maximum` match validator's range — by validating `Amount { amount: 0, .. }` and `Amount { amount: 100_000_001, .. }` and comparing with what the schema says.
3. In a test, derive `DishV2`'s schema and assert its properties contain `portionsLeft` and not `portions_left`, and that `price` points at the `Amount` schema.

**Done when** every v2 wire type derives `ToSchema`, `DishV2`'s schema says `portionsLeft` with `price` as an `Amount`, the schema limits and validator's range agree under test, and `cargo test` passes.

## Before moving on
<!-- bite: 648b0fd8-e488-40fd-8e64-d76d6b2728f0 -->

The bodies can now describe themselves: every v2 shape the handlers send has a schema generated from the very type that sends it.

But a schema with no routes around it describes nothing. The phone team still can't see *where* anything lives, what a route takes, how it fails, or which routes need the staff key.

**Next:** [[backend/frameworks/axum/03-designing-the-api-properly/029-api-docs-2|API Docs with OpenAPI 2: Building, Serving and Checking the Document]]. Describing the routes, gathering one document, serving the spec and the docs page, and a test that fails when the docs lie.

## Related
<!-- bite: ee700f64-363c-438d-b490-f24adc22f9e5 -->

- [[backend/frameworks/axum/03-designing-the-api-properly/026-versioning-2|Previous: Versioning 2]]
- [[backend/frameworks/express/03-designing-the-api-properly/023-api-docs-1|The same lesson in Express]] — zod schemas writing their own JSON Schema
- [[backend/03-api-engineering/index|API Design]] — what makes an API pleasant to build against

## About this lesson
<!-- bite: cf7739ad-3dfc-46d2-9686-fbd2a7c7726f -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, "What API docs and OpenAPI are" bite, outcomes trimmed to part 1, stale "lesson N" mentions now named links, its own Rust list, project tree, mistakes, tagged quiz and practice split from part 2, picture) without running the code again.
- **Level:** Intermediate. Lesson 28, part 1 of 2 on API docs, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.85 or later, Axum 0.8 and utoipa 6. Covers what OpenAPI is, spec-first versus code-first and why Rust leans code-first, `#[derive(ToSchema)]` on the real v2 wire types reading serde's attributes, `#[schema]` limits and examples written twice (validator's and the telling kind), and generic schemas for the envelope and pages. Routes, the document and serving it are in [[backend/frameworks/axum/03-designing-the-api-properly/029-api-docs-2|API Docs 2]].
- **Written:** split from the old lesson *API Docs* on 2026-12-10 into 2 parts; this is part 1. Brought to the standard on 2026-12-12.
