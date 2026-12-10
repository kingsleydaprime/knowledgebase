---
id: 9673ba61-b715-44f5-b5d2-f7af9f448d8e
---

# Pagination, Filtering, Searching, Sorting and Field Selection 2: Cursors for the Kitchen

**This lesson carries on from [[backend/frameworks/axum/03-designing-the-api-properly/016-listing-1|Pagination, Filtering, Searching, Sorting and Field Selection 1: Filters, Sorting and Pages]].**

## Step 6: cursor pagination for the kitchen
<!-- bite: aadd4270-baa3-4002-a533-c2c9220b0d77 -->

### Where offset pagination breaks

The kitchen screen shows pending orders, oldest first, 20 per page. It loads page 1 (`offset=0`): orders 1 to 20. While the cook is reading, orders 3 and 7 are marked ready, so they're no longer pending. Now the cook taps "next" (`offset=20`). The list has shifted up by two, so items 21 and 22 slid into page 1's positions. Page 2 starts at what used to be item 23. **Orders 21 and 22 were never shown.** Two customers wait forever for food nobody started.

Offset means "skip N rows *as the list is now*", and the list changed. And it gets slow: `OFFSET 10000` makes Postgres find and throw away 10,000 rows first.

### After a bookmark, instead

A cursor says "after *this* order", not "after N orders". Order ids only go up (Postgres hands them out in order), so id order is the order they were placed in, and "after order 22" is `WHERE id > 22`. It doesn't matter what happened to the orders before it.

The filter, in `src/orders/model.rs`:

```rust
/// Which orders the kitchen wants, and where the page starts.
#[derive(Clone, Debug)]
pub struct OrderFilter {
    pub status: Option<Status>,
    /// Only orders with a bigger id than this: the cursor, unpacked.
    pub after: Option<i64>,
    pub limit: i64,
}
```

The store, in `src/orders/store.rs`. The shape of this query never changes, so it stays a **checked** query:

```rust
    async fn list(&self, filter: &OrderFilter) -> Result<Vec<Order>, StoreError> {
        // The shape never changes, only the values, so this one can stay a checked query.
        let orders = sqlx::query_as!(
            Order,
            r#"SELECT id, dish_id, quantity, total_naira, status AS "status: Status" FROM orders
               WHERE ($1::text IS NULL OR status = $1) AND id > $2
               ORDER BY id
               LIMIT $3"#,
            filter.status.map(Status::as_str),
            filter.after.unwrap_or(0),
            filter.limit
        )
        .fetch_all(&self.pool)
        .await?;
        Ok(orders)
    }
```

1. **`($1::text IS NULL OR status = $1)`** is an optional filter in fixed SQL: send `NULL` for "any status", and the first half is true for every row. `::text` tells Postgres the type of `$1`, which it can't guess from `IS NULL` alone.
2. **`filter.status.map(Status::as_str)`**: `Option<Status>` to `Option<&str>`, passing the function itself to `map`.
3. **`id > $2` with `ORDER BY id`** is the cursor. With the `(status, id)` index from step 4, Postgres jumps straight to the bookmark instead of counting rows, so page 500 is as fast as page 1.

The service asks for one more than a page:

```rust
    /// One page of the kitchen's list, and the id to carry on after, if there's more.
    pub async fn list(&self, filter: &OrderFilter) -> Result<(Vec<Order>, Option<i64>), OrderError> {
        // Ask for one more than a page. If it comes back, there's a next page.
        let mut orders = self.store.list(&OrderFilter { limit: filter.limit + 1, ..filter.clone() }).await?;
        let more = orders.len() as i64 > filter.limit;
        orders.truncate(filter.limit as usize);
        let next = if more { orders.last().map(|o| o.id) } else { None };
        Ok((orders, next))
    }
```

If the extra order comes back, there's a next page, so we drop it and point the cursor at the last order we kept. If not, this is the last page, and there's no cursor. One query, and no count.

### The cursor itself

The client shouldn't build cursors, or depend on what's inside them (we might change it to a time and an id one day). So the bookmark is packed into one opaque piece of text. In `src/orders/handlers.rs`:

```rust
/// What's inside a cursor. Clients never see this: they get it packed into an opaque string.
#[derive(Serialize, Deserialize)]
struct Bookmark {
    after: i64,
}

fn pack(bookmark: &Bookmark) -> String {
    URL_SAFE_NO_PAD.encode(serde_json::to_vec(bookmark).expect("a Bookmark always turns into JSON"))
}

fn unpack(cursor: &str) -> Result<Bookmark, ApiError> {
    let bytes = URL_SAFE_NO_PAD.decode(cursor).ok();
    bytes.and_then(|b| serde_json::from_slice(&b).ok()).ok_or_else(|| {
        ApiError::new(
            StatusCode::BAD_REQUEST,
            "bad-cursor",
            "Cursor can't be read",
            "Use the nextCursor from the last page, as it was.",
        )
    })
}
```

**`URL_SAFE_NO_PAD`** is base64 using only letters, digits, `-` and `_`, with no `=` at the end, so it goes in a URL without escaping. `{"after":2}` becomes `eyJhZnRlciI6Mn0`. It isn't secret (anyone can decode it), and it doesn't need to be: a client that forges one can only skip ahead in a list it was allowed to see. Lesson 13 decides who may see which orders.

The handler, and its query string:

```rust
/// `GET /orders`'s query string: the kitchen's list.
#[derive(Deserialize, Validate)]
#[serde(deny_unknown_fields)]
struct ListParams {
    status: Option<Status>,
    #[serde(default = "twenty")]
    #[validate(range(min = 1, max = 100, message = "must be from 1 to 100"))]
    limit: i64,
    cursor: Option<String>,
}

#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
struct CursorMeta {
    limit: i64,
    #[serde(skip_serializing_if = "Option::is_none")]
    next_cursor: Option<String>,
}

async fn list(
    State(orders): State<OrderService>,
    ValidatedQuery(params): ValidatedQuery<ListParams>,
) -> Result<Page<Order, CursorMeta>, ApiError> {
    let after = params.cursor.as_deref().map(unpack).transpose()?.map(|b| b.after);
    let filter = OrderFilter { status: params.status, after, limit: params.limit };
    let (data, next) = orders.list(&filter).await?;
    let next_cursor = next.map(|after| pack(&Bookmark { after }));
    Ok(Page { data, meta: CursorMeta { limit: params.limit, next_cursor } })
}
```

**`.map(unpack).transpose()?`**: `map` gives an `Option<Result<Bookmark, ApiError>>`. **`transpose`** swaps it into a `Result<Option<Bookmark>, ApiError>`, so `?` can return the error. No cursor is fine (`Ok(None)`, the first page); a bad cursor is a 400.

`status: Option<Status>` reads `?status=pending` with the same serde rules as the JSON, so `?status=cooked` is refused at the door. And the route goes in the kitchen router, behind the staff key:

```rust
    let kitchen = Router::new()
        .route("/orders", get(list))
        .route("/orders/{id}/status", patch(set_status))
```

`POST /orders` (public) and `GET /orders` (kitchen) share a path, merged as in lesson 3.

## Trying it
<!-- bite: af49782f-44e3-4f59-b901-c582aad9613c -->

```bash
cargo run
```

From a run of this lesson's code, with three more dishes added and a few orders placed:

```bash
curl -s 'localhost:8080/menu?limit=2'
# {"data":[{"id":1,"name":"Jollof rice",...},{"id":2,"name":"Beans and plantain",...}],
#  "meta":{"limit":2,"offset":0,"total":6}}

curl -s 'localhost:8080/menu?available=true&maxPrice=2000&sort=-priceNaira&fields=name,priceNaira'
# {"data":[{"id":1,"name":"Jollof rice","priceNaira":1500},{"id":2,"name":"Beans and plantain","priceNaira":1200},
#          {"id":6,"name":"50% off suya","priceNaira":900},{"id":4,"name":"Moi moi","priceNaira":700}],
#  "meta":{"limit":20,"offset":0,"total":4}}

curl -s 'localhost:8080/menu?q=EGUSI'
# {"data":[{"id":3,"name":"Egusi and pounded yam",...}],"meta":{"limit":20,"offset":0,"total":1}}

curl -s 'localhost:8080/menu?q=50%25'
# just "50% off suya": the % is the text, not "anything"

curl -s 'localhost:8080/menu?limit=500&sort=price&fields=colour'
# 400 {"code":"invalid-fields",...,"errors":[
#   {"field":"fields","message":"each name must be one of: id, name, priceNaira, available, special, portionsLeft"},
#   {"field":"limit","message":"must be from 1 to 100"},
#   {"field":"sort","message":"each name must be one of: id, name, priceNaira, available, special, portionsLeft"}]}

curl -s 'localhost:8080/menu?maxprice=2000'
# 400 {"code":"bad-query",...,"detail":"Failed to deserialize query string: maxprice: unknown field `maxprice`,
#   expected one of `limit`, `offset`, `available`, `special`, `minPrice`, `maxPrice`, `q`, `sort`, `fields`"}
```

And the kitchen's list, two at a time:

```bash
curl -s -H 'x-staff-key: sekret' 'localhost:8080/orders?status=pending&limit=2'
# {"data":[{"id":1,...},{"id":2,...}],"meta":{"limit":2,"nextCursor":"eyJhZnRlciI6Mn0"}}

curl -s -H 'x-staff-key: sekret' 'localhost:8080/orders?status=pending&limit=2&cursor=eyJhZnRlciI6Mn0'
# {"data":[{"id":3,...},{"id":4,...}],"meta":{"limit":2}}      ← no nextCursor: the last page

curl -s -H 'x-staff-key: sekret' 'localhost:8080/orders?cursor=nonsense'
# 400 {"code":"bad-cursor",...,"detail":"Use the nextCursor from the last page, as it was."}
```

Mark order 1 ready between the two pages, and page 2 still starts at order 3. Nothing is skipped.

There's no `total` and no "jump to page 9" on the kitchen's list. That's the trade: cursors give you correct, fast "next, next, next", which is what a kitchen screen or an infinite-scroll feed needs. Offsets give you "page 9 of 12", which suits a menu that rarely changes. Use each where it fits.

## The Rust in this lesson
<!-- bite: 37291163-3192-45ae-871a-960d9d90d51b -->

1. **An enum as an allowlist**, with `match` methods mapping each variant to fixed `&'static str`s.
2. **`sqlx::QueryBuilder`, `.push()` and `.push_bind()`**: dynamic SQL, where only fixed text is pushed and every value is bound.
3. **`build_query_as::<T>()` and `build_query_scalar()`**, with **`#[derive(sqlx::FromRow)]`**: run a built query into a struct or one value.
4. **`#[validate(custom(function = "..."))]`** and **`ValidationError::new(...).with_message(...)`**: your own rule, reported with the others.
5. **`FromRequestParts`** and **`&mut Parts`**: an extractor that only reads the request's head.
6. **`str::split`, `strip_prefix`, `Iterator::all`, `filter_map`**: pulling a comma-separated list apart.
7. **`serde_json::Value`** and **`Map::retain`**: JSON of any shape, and removing keys.
8. **Matching a tuple, `if let (Some(a), Value::Object(b)) = (x, &mut y)`**: two patterns at once.
9. **`Option::transpose`**: `Option<Result<T, E>>` into `Result<Option<T>, E>`, so `?` works.
10. **Passing a method as a function, `.map(Status::as_str)`**.
11. **Struct update with a clone, `OrderFilter { limit: ..., ..filter.clone() }`**.
12. **`Vec::truncate`**: keep the first N.
13. **A generic struct with two type parameters, `Page<T, M>`**, and its `IntoResponse` for any `T` and `M` that serialize.
14. **`base64::Engine` and `URL_SAFE_NO_PAD`**: a trait brought into scope so its `encode` and `decode` work on the engine.

## Your project so far
<!-- bite: 0929057e-1854-4691-88fd-0536ca997338 -->

```text
mama-put/
├── Cargo.toml             ← + base64; serde_json (preserve_order)
├── migrations/
│   ├── 0001_create_dishes.sql
│   ├── 0002_create_orders.sql
│   └── 0003_listing_indexes.sql   ← (status, id) on orders; pg_trgm on dish names
└── src/
    ├── http/
    │   ├── error.rs       ← + Page<T, M>
    │   └── extract.rs     ← + ValidatedQuery (FromRequestParts)
    ├── menu/
    │   ├── model.rs       ← + DishFilter, DishSort, DishField (the allowlist); Dish: FromRow
    │   ├── store.rs       ← list(filter) with QueryBuilder: count and page; push_filters; escape_like + test
    │   ├── service.rs     ← list(filter); specials as a filter
    │   └── handlers.rs    ← ListParams with custom rules; parse_sort; only_fields; OffsetMeta
    └── orders/
        ├── model.rs       ← + OrderFilter
        ├── store.rs       ← list(filter): a checked query, id > cursor
        ├── service.rs     ← list: one more than a page
        └── handlers.rs    ← GET /orders (kitchen); Bookmark, pack, unpack; CursorMeta
```

## Common mistakes
<!-- bite: 1f4aa0d6-12d4-476c-9e0c-8689481a46b1 -->

1. **Pushing client text with `.push()`.** That's SQL injection with extra steps. Values go through `.push_bind()`; names go through an allowlist.
2. **No maximum on `limit`.** `limit=1000000` is "send everything" again.
3. **Sorting without a tie-breaker.** Equal prices come back in any order, and pages overlap. Always end with `id`.
4. **Offset pagination on a list that changes.** Items get skipped or shown twice. Use a cursor.
5. **A cursor the client builds.** Then you can never change what's in it. Make it opaque.
6. **`ILIKE` without escaping.** A search for "50%" matches everything starting "50".
7. **Silently ignoring an unknown parameter.** `?maxprice=` that does nothing looks like a broken filter. Refuse it.
8. **Reaching for `QueryBuilder` when the shape is fixed.** You give up the compile-time check for nothing. `($1 IS NULL OR ...)` keeps optional filters in a checked query.
9. **Column names in the API.** `sort=price_naira` ties clients to your database forever. Use the API's names and map them.

## Check your understanding
<!-- bite: 42f3ddfd-7b0d-44c3-b042-dc44456c7e33 -->

1. Why can't a column name in `ORDER BY` be a bind parameter, and how does `DishField` keep `sort=` safe anyway?
2. What's the difference between `.push()` and `.push_bind()` on a `QueryBuilder`, and what may go into each?
3. What does the menu's list lose by using `QueryBuilder` instead of `query_as!`, and how do we limit the damage?
4. Why does every `ORDER BY` end with `id`?
5. A customer searches for `50%`. What does `escape_like` change, and is that about security?
6. Describe exactly how the kitchen screen skips orders with offset pagination.
7. How does the service know there's a next page without counting?
8. The kitchen's list has an optional status filter but stays a checked query. How?

<details>
<summary>Answers, after your attempt</summary>

1. Because a bind parameter is always a value, never a name in the SQL: `ORDER BY $1` sorts by a constant. So the column must be written into the SQL text. `DishField` makes the client's text only a lookup key: what's written into the SQL is `column()`, one of six fixed strings from our code, and any other name is refused before the SQL is built.
2. `.push()` adds text to the SQL itself, so only fixed text from our code may go in: keywords, operators, allowlisted column names. `.push_bind()` adds a `$n` placeholder and sends the value separately, so every value from the client goes there.
3. The compile-time check: the SQL is built at run time, so a mistake shows up as an error when the query runs. The allowlist keeps the possible shapes few, a test of the list runs them, and the queries whose shape is fixed stay `query_as!`.
4. So rows that tie on the requested sort always come back in the same order. Without it, two dishes at the same price can swap between requests, and a page boundary between them shows one twice and the other never.
5. It puts a backslash before `%`, `_` and `\`, so they mean themselves in the `ILIKE` pattern, and the search finds names containing the text "50%". It isn't about security, since the text is a bind parameter either way; it's about the search meaning what was typed.
6. Page 1 shows the first 20 pending orders. Two of them are marked ready, so the pending list shifts up by two. Page 2 asks to skip 20, which now skips two orders that page 1 never showed, so those two are never seen.
7. It asks the store for one more than the page size. If that extra order comes back, there's a next page: it's dropped, and the cursor points at the last order kept. If not, this is the last page.
8. With `($1::text IS NULL OR status = $1)`: the SQL is fixed, and sending `NULL` makes the condition true for every row. The shape never changes, so `query_as!` can check it.

</details>

## Practice
<!-- bite: 370cdb7c-33bf-40a3-a513-4bb910fef723 -->

1. Write a `#[sqlx::test]` for `PgMenuStore::list` that runs every sort field, both ways, so a typo in `column()` fails a test instead of a customer's request.
2. Refuse `minPrice` bigger than `maxPrice`, with a struct-level validator rule: `#[validate(schema(function = "..."))]` on `ListParams`.
3. Add `GET /orders?dishId=1` to the kitchen's list, keeping the query checked.
4. Change the cursor to carry the order's `created_at` and `id`, and sort by both. What would you need to change in the migration's index? (`sqlx` needs its `time` or `chrono` feature to read a `timestamptz`.)
5. Make `fields=` also choose the columns in the SQL. Is it worth it for six small columns?

**Done when** `GET /menu` filters, searches, sorts and pages in SQL with every value bound and every name allowlisted, all its query mistakes come back in one answer, unknown parameters are refused, a search for `50%` means the text, fields can be trimmed, the kitchen's `GET /orders` pages with a cursor that never skips an order, the indexes are in a migration, and `cargo test` passes.

## Before moving on
<!-- bite: 2a3a1ffc-7303-45d4-a782-7604229dc685 -->

Mama Put's lists now behave like a real API's: a page at a time, filtered and sorted in the database, searched safely, trimmed for small screens, and, for the kitchen, paged with a cursor that can't skip an order. And you've seen where Rust's compile-time SQL checks stop, at dynamic SQL, and how to keep that gap small.

Now Mama has a new problem, and it's a happy one. Paystack works in **kobo**, not naira, and the phone team wants prices as `{"amount": 150000, "currency": "NGN"}`. That changes the shape of every dish in every response. But last month's app, on thousands of phones, expects `priceNaira`. Next lesson: versioning, with v1 and v2 side by side, and retiring v1 properly.

## Related
<!-- bite: 6766d056-a113-42ad-a605-cf6d9b601f11 -->

- [[backend/frameworks/axum/03-designing-the-api-properly/020-versioning-1|Next: Versioning]]
- [[backend/frameworks/net-http/03-designing-the-api-properly/016-listing-1|The same lesson in net/http]] — a query reader that collects every mistake, and building SQL by hand
- [[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL]] — bind parameters, and the checked queries this lesson sometimes gives up
- [[databases/index|Databases]] — indexes, and why `OFFSET` gets slow

## About this lesson
<!-- bite: 73036952-1f13-47e1-8260-b64f0a9d6d18 -->

**Level:** Intermediate → Advanced. Lesson 9 of the [[backend/frameworks/axum/index|Axum]] subject. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8, sqlx 0.9 and PostgreSQL 18. Covers designing list parameters in the API's words with a maximum `limit`, a `ValidatedQuery` extractor with `FromRequestParts`, custom validator rules reported together, an enum allowlist mapping API names to columns, dynamic SQL with `QueryBuilder`'s `push` and `push_bind`, a count and a page sharing one filter function, `id` as the last sort key, what dynamic SQL loses and how to keep checked queries where the shape is fixed, `ILIKE` search with escaped wildcards and a `pg_trgm` index, field selection through `serde_json::Value` with `preserve_order`, a generic `Page<T, M>` envelope, why offset pagination skips items in a changing list, cursor pagination with one extra row, opaque base64 cursors, and `Option::transpose`.

Split from the old lesson *Pagination, Filtering, Searching, Sorting and Field Selection* on 2026-12-10 into 2 parts, without re-checking the content; this is part 2. Earlier parts: [[backend/frameworks/axum/03-designing-the-api-properly/016-listing-1|Pagination, Filtering, Searching, Sorting and Field Selection 1: Filters, Sorting and Pages]].
