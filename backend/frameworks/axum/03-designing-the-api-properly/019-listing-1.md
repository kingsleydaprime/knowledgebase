---
id: b7930326-92d6-4913-86d8-f10220dc0f3a
---

# Pagination, Filtering, Searching, Sorting and Field Selection 1: The Query Contract

**Listing means answering "show me some of these" well: a page at a time (pagination), only the ones that match (filtering and searching), in the order asked for (sorting), with only the fields wanted (field selection).**

## Before you start
<!-- bite: 732b0102-b787-41e4-8f92-47f7d145da95 -->

You should have:

1. Finished [[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]], [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] and [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]], so the menu and orders are in PostgreSQL and `cargo test` passes.
2. Finished [[backend/frameworks/axum/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]] through [[backend/frameworks/axum/02-the-core-backend/018-transactions-and-isolation-4|Transactions and Isolation 4]]; the kitchen limit they add uses this lesson's list next.
3. Read [[backend/03-api-engineering/index|API design]] for the idea of resources and query parameters, if you want it first. Not required.

After this lesson you will be able to:

1. Design a list's query parameters in the API's own words, and refuse unknown ones.
2. Validate a whole query string at once, with a `ValidatedQuery` extractor and custom rules.

## What listing is
<!-- bite: c002fa18-4b3d-4c6e-aaf1-dc30c92e1e60 -->

`GET /menu` still sends every dish, in one go. So how does a list answer "some of these, cheapest first, first page only" — agreed in the API's own words, and checked all at once, before any SQL exists? Every list in every API needs it, because a list that sends everything works with three dishes and falls over with three thousand orders. In Rust, the interesting part is building SQL whose *shape* changes with each request, safely, and that's sqlx's `QueryBuilder` — but first the request itself has to be designed and checked. This is part 1 of 4: the query contract. [[backend/frameworks/axum/03-designing-the-api-properly/020-listing-2|Listing 2]] turns it into filter SQL; [[backend/frameworks/axum/03-designing-the-api-properly/021-listing-3|Listing 3]] serves offset pages and picked fields; [[backend/frameworks/axum/03-designing-the-api-properly/022-listing-4|Listing 4]] pages the kitchen's orders with a cursor, where offset breaks.

## Where we stopped
<!-- bite: 36101e10-4753-44d8-8810-7ad519b45364 -->

`GET /menu` loads every dish from the database and sends them all. The only filter is `?available=`, done in Rust after loading everything. There's no way to ask for "dishes under ₦2,000, cheapest first", or "the ones with egusi in the name", or "just names and prices, for the phone's small screen".

And the kitchen has no list of orders at all. It can look one up by id, if it knows the id.

## Think of it like this
<!-- bite: 6b0faad1-11cc-47c5-ba78-e650fbd81433 -->

Mama's order notebook has hundreds of pages. When the kitchen asks "what's still waiting?", she doesn't read out the whole book. She flips to the waiting ones (filtering), starts from the oldest (sorting), reads twenty (a page), and puts her finger on the last one she read, so next time she carries on from there (a cursor).

**Where the picture stops working.** Mama's finger stays on the page while she's away. Our server keeps nothing between requests: the "finger" goes to the client, written on a slip (the cursor), and the client hands it back with the next request.

## Terms used in this lesson
<!-- bite: 02be2fbd-3c6d-4225-8cea-8296c03cd99e -->

1. **Allowlist**: This is a fixed list of accepted values. Anything not on it is refused. It's how a client's text can choose a field or a sort without ever becoming SQL.
2. **`ValidatedQuery`**: This is an extractor like `ValidatedJson`, for query strings. It reads only the head of the request (`FromRequestParts`), deserializes the query string into a struct, runs validator's rules, and refuses with every mistake found in one answer.
3. **Unknown fields**: These are query (or body) fields the struct does not have. With `deny_unknown_fields` they are refused by name, together with the fields that do exist — so a typo like `maxprice` is caught instead of silently ignored.
4. **Custom validator rule**: This is a function of ours, named in `#[validate(custom(function = "..."))]`, for rules the built-ins don't have — like "`sort` must name allowlisted fields". Its refusal reports in the same answer as the built-in rules'.

## Step 1: decide the query parameters
<!-- bite: bfc576d2-b472-47ac-a526-b82189033b0f -->

Before any code, the design. The same parameters as the Go and Express versions of Mama Put:

| Parameter | Example | Means | On |
|---|---|---|---|
| `limit` | `limit=20` | at most this many items (1 to 100, default 20) | both |
| `offset` | `offset=40` | skip this many first | menu |
| `cursor` | `cursor=eyJhZnRlciI6Mn0` | after this bookmark | orders |
| `available` | `available=true` | only dishes still available | menu |
| `special` | `special=true` | only today's specials | menu |
| `minPrice`, `maxPrice` | `maxPrice=2000` | a price range, in naira | menu |
| `q` | `q=egusi` | dish names containing this, any case | menu |
| `sort` | `sort=priceNaira,-name` | comma-separated, `-` for biggest first | menu |
| `fields` | `fields=name,priceNaira` | only these fields | menu |
| `status` | `status=pending` | only orders in this status | orders |

Three decisions hide in that table:

1. **Names use the API's words**, the same `priceNaira` the JSON uses, never the database's `price_naira`. Clients shouldn't know or care what the columns are called.
2. **`limit` has a maximum.** Without one, `limit=1000000` is the "send everything" request we're getting rid of.
3. **Every parameter is checked, and an unknown one is a 400.** `?maxprice=2000` with a small p would otherwise be silently ignored, and the customer would see dishes they can't afford and think the filter is broken. It's [[backend/frameworks/axum/02-the-core-backend/007-validation-1|Input Validation 1]]'s `deny_unknown_fields`, for the query.

And `GET /menu/specials` from [[backend/frameworks/axum/02-the-core-backend/003-routing-and-extractors|Routing and Extractors]] is now just `GET /menu?special=true&available=true`. Keep the old route for now (old clients use it); [[backend/frameworks/axum/03-designing-the-api-properly/025-versioning-1|Versioning 1]] is about retiring routes properly.

## Step 2: the filter, in Mama's words
<!-- bite: a780aa0e-461b-449f-bc1f-02902983d85c -->

The service and store shouldn't see a query string. They get a plain struct saying what to list. In `src/menu/model.rs`:

```rust
/// Which dishes to list, in what order, and which page. Plain data: no HTTP, no SQL.
#[derive(Clone, Debug)]
pub struct DishFilter {
    pub available: Option<bool>,
    pub special: Option<bool>,
    pub min_price: Option<i64>,
    pub max_price: Option<i64>,
    pub name_contains: Option<String>,
    pub sort: Vec<DishSort>,
    pub limit: i64,
    pub offset: i64,
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct DishSort {
    pub field: DishField,
    pub descending: bool,
}
```

And the allowlist: every field a client may sort by or ask for, as an enum, with its API name and its column:

```rust
/// Every field of a dish, by its API name and its column. The only names `sort` and `fields` accept.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum DishField {
    Id,
    Name,
    PriceNaira,
    Available,
    Special,
    PortionsLeft,
}

impl DishField {
    pub const ALL: [DishField; 6] = [
        DishField::Id,
        DishField::Name,
        DishField::PriceNaira,
        DishField::Available,
        DishField::Special,
        DishField::PortionsLeft,
    ];

    /// The name clients use, in the JSON and in `sort` and `fields`.
    pub fn api_name(self) -> &'static str {
        match self {
            DishField::Id => "id",
            DishField::Name => "name",
            DishField::PriceNaira => "priceNaira",
            DishField::Available => "available",
            DishField::Special => "special",
            DishField::PortionsLeft => "portionsLeft",
        }
    }

    /// The column in the `dishes` table. Only ever one of these fixed names reaches the SQL.
    pub fn column(self) -> &'static str {
        match self {
            DishField::Id => "id",
            DishField::Name => "name",
            DishField::PriceNaira => "price_naira",
            DishField::Available => "available",
            DishField::Special => "special",
            DishField::PortionsLeft => "portions_left",
        }
    }

    pub fn from_api_name(name: &str) -> Option<DishField> {
        DishField::ALL.into_iter().find(|f| f.api_name() == name)
    }
}
```

This enum is the security of the whole lesson. A column name can't be a bind parameter (SQL doesn't allow `ORDER BY $1` to mean a column), so the column has to be written into the SQL itself. If a client's `sort=` text went straight into the SQL, that would be SQL injection. Instead, the client's text is only ever *looked up* in this list (`from_api_name`), and what reaches the SQL is `column()`: one of six fixed strings written in our code, `&'static str`. A name that isn't on the list is refused before any SQL exists.

Both `match`es have to name every variant, so adding a field to the enum and forgetting its column is a compile error.

## Step 3: the query string, checked all at once
<!-- bite: ae6f76d3-aa14-49ad-b1c8-8995ce01a88f -->

The handler's view of the query string, in `src/menu/handlers.rs`:

```rust
/// `GET /menu`'s query string, in the API's own words.
#[derive(Deserialize, Validate)]
#[serde(rename_all = "camelCase", deny_unknown_fields)]
struct ListParams {
    #[serde(default = "twenty")]
    #[validate(range(min = 1, max = 100, message = "must be from 1 to 100"))]
    limit: i64,
    #[serde(default)]
    #[validate(range(min = 0, message = "can't be negative"))]
    offset: i64,
    available: Option<bool>,
    special: Option<bool>,
    #[validate(range(min = 1, message = "must be at least ₦1"))]
    min_price: Option<i64>,
    #[validate(range(min = 1, message = "must be at least ₦1"))]
    max_price: Option<i64>,
    #[validate(length(min = 1, max = 80, message = "must be 1 to 80 characters"))]
    q: Option<String>,
    #[validate(custom(function = "known_sort"))]
    sort: Option<String>,
    #[validate(custom(function = "known_fields"))]
    fields: Option<String>,
}

fn twenty() -> i64 {
    20
}
```

The same tools as [[backend/frameworks/axum/02-the-core-backend/007-validation-1|Input Validation 1]], for a query string: serde reads the types, `deny_unknown_fields` refuses `maxprice`, validator checks the values. Two rules are our own:

```rust
/// `sort=priceNaira,-name`: each name must be a dish field, with `-` in front for "biggest first".
fn known_sort(raw: &str) -> Result<(), ValidationError> {
    let all_known = raw.split(',').all(|part| DishField::from_api_name(part.strip_prefix('-').unwrap_or(part)).is_some());
    if all_known { Ok(()) } else { Err(unknown_field_message()) }
}

/// `fields=name,priceNaira`: each name must be a dish field.
fn known_fields(raw: &str) -> Result<(), ValidationError> {
    if raw.split(',').all(|name| DishField::from_api_name(name).is_some()) {
        Ok(())
    } else {
        Err(unknown_field_message())
    }
}

fn unknown_field_message() -> ValidationError {
    let names: Vec<&str> = DishField::ALL.iter().map(|f| f.api_name()).collect();
    ValidationError::new("unknown_field").with_message(format!("each name must be one of: {}", names.join(", ")).into())
}
```

1. **`#[validate(custom(function = "known_sort"))]`** calls our function with the field's value. On an `Option`, only when it was sent.
2. **`strip_prefix('-')`** gives `Some("name")` for `"-name"` and `None` for `"name"`; `.unwrap_or(part)` takes the whole part when there was no `-`.
3. **`.all(...)`** is `true` only if every name passes.
4. **The message lists the names that do work.** A client developer who sent `sort=price` learns, in one answer, that it's `priceNaira`.

Because the custom rules are validator rules, they're reported **with** the others, in one answer. A query with three mistakes hears about three.

### `ValidatedQuery`, the query's `ValidatedJson`

In `src/http/extract.rs`, beside `ValidatedJson`:

```rust
/// Like `Query<T>`, but the values have also passed `T`'s validation rules.
pub struct ValidatedQuery<T>(pub T);

impl<S, T> FromRequestParts<S> for ValidatedQuery<T>
where
    S: Send + Sync,
    T: DeserializeOwned + Validate,
{
    type Rejection = ApiError;

    async fn from_request_parts(parts: &mut Parts, state: &S) -> Result<Self, Self::Rejection> {
        let Query(value) = Query::<T>::from_request_parts(parts, state).await?;
        value.validate()?;
        Ok(ValidatedQuery(value))
    }
}
```

**`FromRequestParts`**, not `FromRequest`: the query is in the request's head, so this extractor never touches the body, and can sit anywhere in a handler's arguments. It gets the head as `&mut Parts`. **`Query::<T>`** is *our* `Query` from [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]], so a type error is already an `ApiError`. Add `ValidatedQuery` to the `pub use extract::{...}` line in `src/http/mod.rs`, and `http::request::Parts` to the file's imports.

## Seeing the filter words
<!-- bite: 2eeb597a-455b-4e3c-91c9-61d99311adfa -->

The query string in the API's own words, the door that checks it, and what comes out still innocent of SQL.

![A menu query in the API's own words (available=true, maxPrice=2000, q=egusi, sort=-priceNaira) checked all at once by ValidatedQuery before any SQL exists: unknown names like maxprice are refused by deny_unknown_fields, limit defaults to 20 and stops at 100, and the checked result is a DishFilter of typed values, still knowing nothing about column names](../../../images/ax-filter-words.svg)

## The Rust in this lesson
<!-- bite: 9ddd7b9b-80e3-4108-8791-532cd41ab676 -->

1. **An enum as an allowlist**, with `match` methods mapping each variant to API names — the only names `sort` can mean, long before any SQL is built from them in the next lesson.
2. **`#[validate(custom(function = "..."))]`** and **`ValidationError::new(...).with_message(...)`**: your own rule, reported with the others.
3. **`FromRequestParts`** and **`&mut Parts`**: an extractor that only reads the request's head — `ValidatedQuery`, the query's `ValidatedJson`.
4. **`str::split`, `strip_prefix`, `Iterator::all`, `filter_map`**: pulling a comma-separated list apart, and keeping only what parses.

## Your project so far
<!-- bite: 807347a1-5b8f-4ed4-aa6e-1e49ee46fc17 -->

```text
mama-put/
└── src/
    ├── http/
    │   └── extract.rs     ← + ValidatedQuery (FromRequestParts)
    └── menu/
        ├── model.rs       ← + DishFilter, DishSort, DishField (the allowlist)
        └── handlers.rs    ← ListParams with custom rules; parse_sort
```

Only the new and changed files are shown. (The store, the SQL and the `Page` envelope are in [[backend/frameworks/axum/03-designing-the-api-properly/020-listing-2|Listing 2]].)

## Common mistakes
<!-- bite: 4526cae2-db24-4fe8-8c97-d0b9d1288313 -->

1. **No maximum on `limit`.** `limit=1000000` is "send everything" again. Default 20, stop at 100.
2. **Silently ignoring an unknown parameter.** `?maxprice=` that does nothing looks like a broken filter. Refuse it with `deny_unknown_fields`, naming the fields that do exist.
3. **Database column names in the API.** `sort=price_naira` ties clients to your database forever. Use the API's names (`priceNaira`) and map them in code.
4. **Checking fields one at a time, stopping at the first mistake.** The client fixes one, retries, and meets the next. `ValidatedQuery` collects every mistake into one answer.

(Pushing client text into SQL, sorting without `id` last, and unescaped `ILIKE` are [[backend/frameworks/axum/03-designing-the-api-properly/020-listing-2|Listing 2]]'s mistakes.)

## Check your understanding
<!-- bite: 72b6bd44-3374-4098-87ab-fa3b1f3ac081 -->

Try each one before you open the answer. (The `QueryBuilder`, search and paging questions are [[backend/frameworks/axum/03-designing-the-api-properly/020-listing-2|Listing 2]]'s quiz now.)

1. <!-- q: mcq id="a7a01721" -->
   A client sends `GET /menu?maxprice=2000`. What should happen, and why is that better than ignoring it?

   - [x] A 400 refusing the unknown field and listing the real ones (`maxPrice`, …)
   - [ ] The filter is ignored and the whole menu comes back
   - [ ] A 500, because the handler crashed
   - [ ] The closest real parameter is used instead

   <details><summary>Answer</summary>

   A 400. `deny_unknown_fields` refuses `maxprice` and names the expected fields, so the client learns the right spelling from the refusal. Ignoring it would silently return unfiltered dishes and look like a broken filter.

   </details>

2. <!-- q: open id="7f9e1055" -->
   Why does `ValidatedQuery` check the whole query string at once instead of failing on the first mistake?

   <details><summary>Answer</summary>

   So one answer lists every mistake — the unknown name, the out-of-range `limit`, the unparsable `sort` — and the client can fix them all in one round trip instead of discovering them one retry at a time.

   </details>

3. <!-- q: open id="e9a82a47" -->
   In `DishFilter`, most fields are `Option<...>`. What does `None` mean, how is it different from a present-but-empty value, and what does `limit` do instead?

   <details><summary>Answer</summary>

   `None` means the client didn't ask — no condition on that field. A present value (even `available=false`) is a condition. `limit` is different: it always has a value, defaulting to 20 through `twenty()` when left out, and refused outside 1 to 100.

   </details>

4. <!-- q: mcq id="5537624a" -->
   How is `sort=-priceNaira` read?

   - [x] `strip_prefix('-')` marks it descending, and `priceNaira` is looked up in the `DishField` allowlist to `DishSort::Price`
   - [ ] The whole string, minus sign included, is passed to SQL as ordering text
   - [ ] `-` is ignored and any unknown field falls back to `id`
   - [ ] It is refused, because sort names cannot start with `-`

   <details><summary>Answer</summary>

   The leading `-` is syntax for "biggest first": it is stripped and remembered as descending, and the rest must be an allowlisted API name. Unknown names are refused by the custom rule before any SQL exists.

   </details>

5. <!-- q: open id="e0a86e54" -->
   Why does `limit` both default to 20 and refuse anything over 100?

   <details><summary>Answer</summary>

   The default keeps an ordinary request to one page. The maximum closes the hole where `limit=1000000` turns the list back into "send everything" — the exact problem pagination exists to stop.

   </details>

## Practice
<!-- bite: d7dcbdea-ec6c-45de-937e-07468776ef29 -->

1. Refuse `minPrice` bigger than `maxPrice`, with a struct-level validator rule: `#[validate(schema(function = "..."))]` on `ListParams`.
2. Write unit tests for `parse_sort`: every field name both ways (`priceNaira`, `-priceNaira`, `name,-priceNaira`), and an unknown name refused with a message listing the API's own names.

**Done when** the menu's query parameters are designed in the API's own words, unknown ones are refused by name, every mistake in a query string comes back in one answer, `limit` is bounded, and `cargo test` passes. (No SQL yet — the checked words become a query in the next lesson.)

## Before moving on
<!-- bite: cd65ac89-5a89-4e8d-b71e-da2270594ece -->

A menu query can now be asked for and checked — in the API's words, all at once, with nothing unknown let through and no page bigger than 100. What doesn't exist yet is the SQL: the store still loads everything and filters in Rust.

**Next:** [[backend/frameworks/axum/03-designing-the-api-properly/020-listing-2|Pagination, Filtering, Searching, Sorting and Field Selection 2: The Menu's List in SQL, Pages and Picked Fields]]. Dynamic SQL with `QueryBuilder`, safe search, offset pages and trimmed fields.

## Related
<!-- bite: 09c1e3f2-01d1-4a2e-b1d6-3ee75669181c -->

- [[backend/frameworks/axum/02-the-core-backend/018-transactions-and-isolation-4|Previous: Transactions and Isolation 4]]
- [[backend/frameworks/axum/03-designing-the-api-properly/020-listing-2|Next: Listing 2 — The Menu's List in SQL]]
- [[backend/frameworks/net-http/03-designing-the-api-properly/017-listing-1|The same lesson in net/http]] — a query reader that collects every mistake, and building SQL by hand
- [[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL]] — bind parameters, and the checked queries the next lesson sometimes gives up
- [[databases/index|Databases]] — indexes, and why `OFFSET` gets slow

## About this lesson
<!-- bite: f9af8978-3068-454d-8fd3-cb321f978988 -->

- **Not run yet:** brought to the standard on 2026-12-12 (its own Rust list, project tree, mistakes, tagged quiz and practice split from its old part 2; stale "lesson N" mentions now named links), then split again the same day (his call, over the ~3,300-word rule at 4,961): steps 4–5 moved to [[backend/frameworks/axum/03-designing-the-api-properly/020-listing-2|Listing 2]]. Without running the code again.
- **Level:** Intermediate. Lesson 19, part 1 of 3 on listing, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.85 or later, Axum 0.8, sqlx 0.9 and PostgreSQL 18. Covers designing list parameters in the API's words with a maximum `limit`, a `ValidatedQuery` extractor with `FromRequestParts` collecting every mistake into one answer, custom validator rules, `deny_unknown_fields`, and an enum allowlist mapping API names to fields (`DishFilter`, `DishSort`, `DishField`). Building the SQL, searching and paging are in [[backend/frameworks/axum/03-designing-the-api-properly/020-listing-2|Listing 2]]; cursor pagination is in [[backend/frameworks/axum/03-designing-the-api-properly/022-listing-4|Listing 3]].
- **Written:** split from the old lesson *Pagination, Filtering, Searching, Sorting and Field Selection* on 2026-12-10; this part (steps 1–3) split again on 2026-12-12 into parts 1–3 of 3 on listing.
