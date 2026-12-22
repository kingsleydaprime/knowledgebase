---
id: 12c8e85b-3421-49b2-908a-d11e644aa15f
---

# Pagination, Filtering, Searching, Sorting and Field Selection 3: Offset Pages and Picked Fields

**Offset pagination is "skip the first N, then give me this page", counting from the top of the matching list every time.**

## Before you start
<!-- bite: c7a3a1e2-d220-43a8-af99-307a2cb0e157 -->

You should have:

1. Finished [[backend/frameworks/axum/03-designing-the-api-properly/020-listing-2|Listing 2]], so `push_filters` builds the shared conditions, `escape_like` makes search literal, and `cargo test` passes.
2. [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-1|Listing 1]]'s contract fresh: `limit`/`offset`, `sort`, `fields` — step 5 finally spends them.

After this lesson you will be able to:

1. Run a count query and a page query from one shared filter, so `meta.total` always agrees with the page.
2. Page the menu with an offset where that's right, in a stable order, and say where offset stops being right.
3. Send only the fields a client asked for, with `id` always kept.

## What offset pagination is
<!-- bite: 61cfc4da-e46a-40b5-a733-f5d87a6f078c -->

[[backend/frameworks/axum/03-designing-the-api-properly/020-listing-2|Listing 2]] built the menu's conditions as dynamic SQL — bound values, allowlisted names, a safe search — but fragments are not a list. Nothing counts the matches, pages them, or trims fields yet. How does the checked query become the menu's answer? **Offset pagination is simple, random access works ("page 9 of 12"), and on a list that changes slowly — like a menu — nothing goes wrong.**

This is part 3 of 4 on listing. Here the fragments become a count, a page and trimmed fields, served as `GET /menu`. [[backend/frameworks/axum/03-designing-the-api-properly/022-listing-4|Listing 4]] pages the kitchen with a cursor, where offset's counting-from-the-top breaks.

## What to install
<!-- bite: 91c4f4d5-d05a-4903-9e4a-ffb40d1db7c7 -->

```bash
cargo add serde_json --features preserve_order
```

**`serde_json`** you've had all along, through Axum. Now we use it directly, to trim fields from a dish (step 5). `preserve_order` keeps a JSON object's keys in the order they were added, so a trimmed dish's fields still come out in the same order as a whole one's. (`base64`, for the cursor, is installed in [[backend/frameworks/axum/03-designing-the-api-properly/022-listing-4|Listing 4]], where it is first used.)

## Where we stopped
<!-- bite: 68bf2a32-2aa4-42a3-996b-fcd1547a673c -->

[[backend/frameworks/axum/03-designing-the-api-properly/020-listing-2|Listing 2]] ended with `push_filters`: the menu's conditions as bound SQL fragments, and a search that means what was typed. The store can build conditions now, but it has no `list` — no count, no page, no service rule, no handler answering with them. Step 5 assembles all four.

## Terms used in this lesson
<!-- bite: 68e1531f-2f53-4bf6-8b53-2eb62b2480ab -->

1. **Offset pagination**: This is "skip the first N, then give me 20". Simple, and it allows "page 9 of 12", but it can skip or repeat items when the list changes between pages.
2. **Field selection**: This is sending only the fields a client asked for (`fields=name,price`), trimmed from the JSON before it leaves — `id` always kept, so the client can still address the row.
3. **`Page<T, M>` envelope**: This is our generic list answer — `data` plus a `meta` whose shape depends on the paging (`OffsetMeta` here, a cursor meta in [[backend/frameworks/axum/03-designing-the-api-properly/022-listing-4|Listing 4]]).

## Step 5: the menu's list, with offset pages and field selection
<!-- bite: 041b1e24-a56f-424b-bae5-f8faeaf5e691 -->

The service passes the filter straight through:

```rust
    /// One page of dishes, and how many match in all.
    pub async fn list(&self, filter: &DishFilter) -> Result<(Vec<Dish>, i64), MenuError> {
        Ok(self.store.list(filter).await?)
    }
```

A list response needs somewhere to say where the page sits. In `src/http/error.rs`, beside `Data`:

```rust
/// A page of a list: `{"data": [...], "meta": {...}}`, with `meta` saying where this page sits.
#[derive(Serialize)]
pub struct Page<T, M> {
    pub data: Vec<T>,
    pub meta: M,
}

impl<T: Serialize, M: Serialize> IntoResponse for Page<T, M> {
    fn into_response(self) -> Response {
        Json(self).into_response()
    }
}
```

`M` is generic because the two kinds of page say different things: an offset page has a total, a cursor page has a next cursor. (This is the room beside `data` that [[backend/frameworks/axum/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]] promised.)

The handler:

```rust
#[derive(Serialize)]
struct OffsetMeta {
    limit: i64,
    offset: i64,
    total: i64,
}

async fn list(
    State(menu): State<MenuService>,
    ValidatedQuery(params): ValidatedQuery<ListParams>,
) -> Result<Page<Value, OffsetMeta>, ApiError> {
    // The rules above have passed, so every name in `sort` and `fields` is known.
    let sort = params.sort.as_deref().map(parse_sort).unwrap_or_default();
    let fields: Option<Vec<DishField>> = params.fields.as_deref().map(|raw| raw.split(',').filter_map(DishField::from_api_name).collect());

    let filter = DishFilter {
        available: params.available,
        special: params.special,
        min_price: params.min_price,
        max_price: params.max_price,
        name_contains: params.q,
        sort,
        limit: params.limit,
        offset: params.offset,
    };
    let (dishes, total) = menu.list(&filter).await?;

    let data = dishes.iter().map(|dish| only_fields(dish, fields.as_deref())).collect();
    Ok(Page { data, meta: OffsetMeta { limit: filter.limit, offset: filter.offset, total } })
}

fn parse_sort(raw: &str) -> Vec<DishSort> {
    raw.split(',')
        .filter_map(|part| {
            let (descending, name) = match part.strip_prefix('-') {
                Some(name) => (true, name),
                None => (false, part),
            };
            DishField::from_api_name(name).map(|field| DishSort { field, descending })
        })
        .collect()
}
```

1. **`params.sort.as_deref().map(parse_sort).unwrap_or_default()`**: `Option<String>` to `Option<&str>`, then parse it if it's there, else an empty `Vec` (no sorting asked for; just `id`).
2. **`filter_map`** keeps only the names that parse. They all will, because `known_sort` already passed, but the code doesn't have to trust that.

### Field selection

`fields=name,priceNaira` should send `{"id":1,"name":"Jollof rice","priceNaira":1500}` for each dish. A `Dish` is a struct, with all its fields, always. So for this, we turn each dish into JSON and remove the keys not asked for:

```rust
/// The dish as JSON, keeping only the fields asked for (and always its id).
fn only_fields(dish: &Dish, fields: Option<&[DishField]>) -> Value {
    let mut json = serde_json::to_value(dish).expect("a Dish always turns into JSON");
    if let (Some(fields), Value::Object(map)) = (fields, &mut json) {
        map.retain(|key, _| key == "id" || fields.iter().any(|f| f.api_name() == key));
    }
    json
}
```

1. **`serde_json::Value`** is "any JSON at all": an object, array, string, number, `true`/`false` or `null`, as an enum. `to_value` turns a `Dish` into a `Value::Object`.
2. **`if let (Some(fields), Value::Object(map)) = (fields, &mut json)`** matches two things at once: fields were asked for, *and* the JSON is an object. Only then do we trim.
3. **`map.retain(...)`** keeps the `id` (a client always needs to know which dish it is) and the fields asked for.
4. **`.expect(...)`**: turning a `Dish` into JSON can't fail (it has no maps with non-text keys, nothing exotic), so if it ever does, that's a bug, and a panic is right.

Field selection doesn't make the *database* do less (it still reads every column). It makes the response smaller, which matters for a phone on a slow connection. If a list's rows were wide (a long description, a photo URL list), you'd also choose the columns in the SQL.

## The Rust in this lesson
<!-- bite: fd41e048-02da-4e66-8894-83d54235a5d2 -->

1. **`build_query_as::<T>()` and `build_query_scalar()`**, with **`#[derive(sqlx::FromRow)]`**: run a built query into a struct or one value.
2. **`serde_json::Value`** and **`Map::retain`**: JSON of any shape, and removing the keys nobody asked for (field selection), `id` always kept.
3. **Matching a tuple, `if let (Some(a), Value::Object(b)) = (x, &mut y)`**: two patterns at once.
4. **A generic struct with two type parameters, `Page<T, M>`**, and its `IntoResponse` for any `T` and `M` that serialize — the envelope [[backend/frameworks/axum/03-designing-the-api-properly/022-listing-4|Listing 4]]'s cursor page reuses.

## Your project so far
<!-- bite: b170e53f-cd7d-45ff-a0f3-d4fe59336e72 -->

```text
mama-put/
├── Cargo.toml             ← + serde_json (preserve_order); base64 arrives in Listing 4
└── src/
    ├── http/
    │   └── error.rs       ← + Page<T, M>
    └── menu/
        ├── store.rs       ← list(filter) with QueryBuilder: count and page sharing push_filters
        ├── service.rs     ← list(filter); specials as a filter
        └── handlers.rs    ← only_fields; OffsetMeta
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: babd1154-82d5-44fd-8ee2-cb4371ce1650 -->

1. **Sorting without a tie-breaker.** Equal prices come back in any order, and pages overlap. Always end with `id`.
2. **Counting with different conditions than paging.** `meta.total` then describes a different list than the page under it. One `push_filters` feeds both queries.
3. **Trimming fields and dropping `id`.** The client gets a dish it cannot address. `id` is always kept, whatever `fields=` says.

## Check your understanding
<!-- bite: e525bf58-8da8-4e55-95ca-019548099ca5 -->

Try each one before you open the answer. (The contract questions are [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-1|Listing 1]]'s quiz; the dynamic-SQL and search questions are [[backend/frameworks/axum/03-designing-the-api-properly/020-listing-2|Listing 2]]'s.)

1. <!-- q: mcq id="8878cddc" -->
   Why can't a column name in `ORDER BY` be a bind parameter, and how does `DishField` keep `sort=` safe anyway?

   - [ ] Bind parameters cannot be used in an `ORDER BY` clause at all
   - [x] A bind parameter is always a value, never a name in the SQL, so the column must be written into the text — and `DishField` makes the client's text only a lookup key: what is written is `column()`, one of six fixed strings from our code, anything else refused before SQL exists
   - [ ] `QueryBuilder` checks column names against the database at run time
   - [ ] Postgres forbids parameters after `ORDER BY`

   <details><summary>Answer</summary>

   `ORDER BY $1` sorts by a *constant* — the parameter is a value, so it can never name a column. The column therefore has to be written into the SQL text, and `DishField` is what makes that safe: the client's `sort=priceNaira` is only looked up (`from_api_name`), and `column()` — one of six fixed `&'static str`s written in our code — is what gets pushed. Unknown names are refused by the validator before any SQL is built.

   </details>

2. <!-- q: open id="91ff1dba" -->
   Why does every `ORDER BY` end with `id`?

   <details><summary>Answer</summary>

   So rows that tie on the requested sort always come back in the same order. Without it, two dishes at the same price can swap between requests, and a page boundary between them shows one twice and the other never.

   </details>

3. <!-- q: mcq id="cb8bdcd1" -->
   The count query and the page query both call `push_filters`. Why insist on one shared function?

   - [x] So `meta.total` always counts exactly the list the page is drawn from
   - [ ] To save one function definition
   - [ ] Because sqlx requires it
   - [ ] So the count runs faster

   <details><summary>Answer</summary>

   The page says "2 of 4 match"; if the count used different conditions it would total a different list, and clients would page into emptiness or stop early. Sharing the one filter builder makes disagreement impossible by construction.

   </details>

4. <!-- q: open id="ba861d6b" -->
   `fields=name,price` trims each dish with `Map::retain`. Why is `id` kept even though nobody asked for it, and what does `preserve_order` buy?

   <details><summary>Answer</summary>

   `id` is how the client addresses that dish afterwards (its URL, its order form); a trimmed dish without it is a dead end, so `only_fields` always keeps it. `preserve_order` keeps the JSON keys in the order they were added, so a trimmed dish's remaining fields come out in the same order as a whole dish's, instead of shuffled by the map.

   </details>

5. <!-- q: open id="134dc8c9" -->
   Offset paging lets a client ask for "page 9 of 12" directly. What does that cost on the last pages of a big list, and which list in Mama Put would it actually break?

   <details><summary>Answer</summary>

   Postgres must find and throw away the skipped rows first — `OFFSET 10000` reads and discards 10,000 matches to return the next 20. On the menu (slow-changing, small) that's fine. On the kitchen's pending list it breaks twice over: slow at depth, and items slide between pages as orders complete — which is why [[backend/frameworks/axum/03-designing-the-api-properly/022-listing-4|Listing 4]] pages it with a cursor instead.

   </details>

## Practice
<!-- bite: 08e3ecdf-50d7-40d5-8eea-cf2369a459bd -->

1. Write a `#[sqlx::test]` for `PgMenuStore::list` that runs every sort field, both ways, so a typo in `column()` fails a test instead of a customer's request.
2. Make `fields=` also choose the columns in the SQL. Is it worth it for six small columns?

**Done when** `GET /menu` filters, searches, sorts and pages in SQL with every value bound and every name allowlisted, `meta.total` counts the same list the page draws from, fields can be trimmed with `id` kept, and `cargo test` passes.

## Before moving on
<!-- bite: ee3419f0-16ef-4300-b00f-2a673c9b1239 -->

The menu's list behaves like a real API's: a page at a time, filtered and sorted in the database, searched safely, trimmed for small screens. And you've seen where Rust's compile-time SQL checks stop — at dynamic SQL — and how to keep that gap small.

The kitchen's list is a harder problem: it changes while you page through it. That is next.

**Next:** [[backend/frameworks/axum/03-designing-the-api-properly/022-listing-4|Pagination, Filtering, Searching, Sorting and Field Selection 4: Cursors for the Kitchen]]. Offset pages for the menu, a cursor for the kitchen — and why each belongs where it does.

## Related
<!-- bite: 189680bf-32eb-46a2-b017-b9f7ce748a40 -->

- [[backend/frameworks/axum/03-designing-the-api-properly/020-listing-2|Previous: Listing 2 — Dynamic SQL, Safely]]
- [[backend/frameworks/axum/03-designing-the-api-properly/022-listing-4|Next: Listing 4 — Cursors for the Kitchen]]
- [[backend/frameworks/net-http/03-designing-the-api-properly/017-listing-1|The same lesson in net/http]] — a query reader that collects every mistake, and building SQL by hand
- [[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL]] — bind parameters, and the checked queries [[backend/frameworks/axum/03-designing-the-api-properly/020-listing-2|Listing 2]] sometimes gives up
- [[databases/index|Databases]] — indexes, and why `OFFSET` gets slow

## About this lesson
<!-- bite: b1caacbd-df10-4585-9b8b-eaf49406264b -->

- **Not run yet:** brought to the standard on 2026-12-12 (its own Rust list, project tree, mistakes and tagged quiz, split from the old Listing 1), then split again the same day (his call, over the ~3,300-word rule): step 5 landed here as part 3 of 4. Without running the code again.
- **Level:** Intermediate → Advanced. Lesson 21, part 3 of 4 on listing, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8, sqlx 0.9 and PostgreSQL 18. Covers the menu's list assembled end to end: a count and a page sharing one `push_filters`, `id` as the last sort key, offset paging with `meta.total`, field selection through `serde_json::Value` with `preserve_order`, and a generic `Page<T, M>` envelope. The contract is in [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-1|Listing 1]], the dynamic SQL and search in [[backend/frameworks/axum/03-designing-the-api-properly/020-listing-2|Listing 2]], and cursor pagination in [[backend/frameworks/axum/03-designing-the-api-properly/022-listing-4|Listing 4]].
- **Written:** split from the old lesson *Pagination, Filtering, Searching, Sorting and Field Selection* on 2026-12-10; this part (step 5) split again on 2026-12-12 into parts 1–4 of 4 on listing.
