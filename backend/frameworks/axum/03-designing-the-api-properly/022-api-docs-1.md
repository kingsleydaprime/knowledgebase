---
id: 53cfe39d-7090-4541-9091-d72408c63dd0
---

# API Docs with OpenAPI 1: Schemas That Describe Themselves

**API docs are the description of an API that other developers build against: every route, what it takes, what it sends back, and how it fails.** The standard way to write them is **OpenAPI**, a JSON or YAML file that tools turn into web pages, client code and tests. In Rust, the usual tool is **utoipa**, which builds the OpenAPI file from your own Rust types, so the docs describe what the code really sends.

## Before you start
<!-- bite: 819344a8-e074-4361-a1f3-3dca297a8fd1 -->

You should have:

1. Finished [[backend/frameworks/axum/03-designing-the-api-properly/020-versioning-1|lesson 10]], so v1 and v2 are served side by side from generic handlers, and `cargo test` passes.
2. Seen a JSON Schema, or be ready to read one. An OpenAPI file uses JSON Schema to describe each body.

After this lesson you will be able to:

1. Say what OpenAPI is, and choose between writing the spec first and generating it from code.
2. Derive schemas from the real wire types with `#[derive(ToSchema)]`.
3. Describe routes with `#[utoipa::path]`, including query parameters, error responses and security.
4. Serve the spec as JSON and as an interactive docs page.
5. Write a test that fails when the docs describe a route the app doesn't have.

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

Rust leans code-first, because its type system already says so much: serde's `rename_all`, `Option` for optional fields, enums for fixed sets of values. utoipa reads all of that. And our v2 wire types from lesson 10 are already exactly the shapes clients see, kept apart from the domain types for this very reason.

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

The two list `meta` types from lesson 9 move out of the handler files into `error.rs`, beside `Page`, with `ToSchema`, so the docs can name them too:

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

**Next:** [[backend/frameworks/axum/03-designing-the-api-properly/023-api-docs-2|API Docs with OpenAPI 2: Building, Serving and Checking the Document]].

## About this lesson
<!-- bite: f5e0860a-b52d-4b15-8500-7429be1ddf5c -->

Part 1 of 2 of the old lesson *API Docs*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/axum/03-designing-the-api-properly/023-api-docs-2|API Docs with OpenAPI 2: Building, Serving and Checking the Document]] until it is brought to the standard.
