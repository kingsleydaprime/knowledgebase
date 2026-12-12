---
id: 9673ba61-b715-44f5-b5d2-f7af9f448d8e
---

# Pagination, Filtering, Searching, Sorting and Field Selection 4: Cursors for the Kitchen

The menu pages by offset, and it works — the menu changes slowly. The kitchen's pending list changes *while the cook pages through it*. So how does page 2 not skip an order?

**This lesson carries on from [[backend/frameworks/axum/03-designing-the-api-properly/018-listing-1|Listing 1]] and [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-2|Listing 2]]**, which designed and checked the menu's query, built its list in SQL with `QueryBuilder`, and made the `Page<T, M>` envelope and `ValidatedQuery` this lesson reuses.

## Before you start
<!-- bite: df95ba4b-d518-4b7f-b3ec-9379940afd12 -->

You should have:

1. Finished [[backend/frameworks/axum/03-designing-the-api-properly/018-listing-1|Listing 1]] and [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-2|Listing 2]], so `GET /menu` pages in SQL, `ValidatedQuery` checks query strings, and migration `0003_listing_indexes` (with its `(status, id)` index) has run.
2. Orders you can place and mark ready by hand (`POST /orders`, the kitchen status route), to feel the skip yourself in step 6.

After this lesson you will be able to:

1. Say exactly how offset pagination skips orders on a list that changes between pages.
2. Page the kitchen's list with a cursor over a *checked* query, in fixed SQL with optional filters.
3. Pack and unpack an opaque cursor, and say what a forged one can and cannot do.
4. Know there is a next page without counting — one extra row, dropped.

## What cursor pagination is
<!-- bite: ec37dcde-f53d-43bc-bc12-a087ce16e376 -->

**Cursor pagination means each page ends by handing back a bookmark — a cursor — meaning "the last item you saw", and the next request asks for items after it, instead of counting rows from the top.** "After order 22" does not move when orders 3 and 7 leave the pending list; "skip 20" does. This is part 4 of 4 on listing: offset where the list is calm, a cursor where it is not.

## What to install
<!-- bite: 5c48b045-4679-4051-99ae-c436f2a4e43d -->

```bash
cargo add base64
```

**`base64`** turns bytes into text that's safe in a URL, for the cursor in step 6. (`URL_SAFE_NO_PAD` — letters, digits, `-` and `_`, no `=` padding.)

## Where we stopped
<!-- bite: 91255a35-0f76-4858-9f25-e4d8c97e67bd -->

The menu lists beautifully and the kitchen has no list at all: it can look one order up by id if it knows the id, and the summary from [[backend/frameworks/axum/02-the-core-backend/014-transactions-and-isolation-1|Transactions and Isolation 1]] counts the queue but cannot page through it. Step 6 builds that list — and first shows why the menu's own trick would lose orders on it.

## Step 6: cursor pagination for the kitchen
<!-- bite: aadd4270-baa3-4002-a533-c2c9220b0d77 -->

### Where offset pagination breaks

The kitchen screen shows pending orders, oldest first, 20 per page. It loads page 1 (`offset=0`): orders 1 to 20. While the cook is reading, orders 3 and 7 are marked ready, so they're no longer pending. Now the cook taps "next" (`offset=20`). The list has shifted up by two, so items 21 and 22 slid into page 1's positions. Page 2 starts at what used to be item 23. **Orders 21 and 22 were never shown.** Two customers wait forever for food nobody started.

Offset means "skip N rows *as the list is now*", and the list changed. And it gets slow: `OFFSET 10000` makes Postgres find and throw away 10,000 rows first.

## Seeing the skip
<!-- bite: 1f4ab664-b8c0-4a8e-a0d2-21760f43012f -->

![Why offset pagination skips kitchen orders: page 1 shows pending orders 1 to 20; orders 3 and 7 are marked ready, so the pending list shifts up by two and offset 20 now starts past orders 21 and 22, which were never shown; a cursor asks for id greater than 20, so page 2 starts at 21 whatever happened before it](../../../images/ax-cursor-skip.svg)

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

**`URL_SAFE_NO_PAD`** is base64 using only letters, digits, `-` and `_`, with no `=` at the end, so it goes in a URL without escaping. `{"after":2}` becomes `eyJhZnRlciI6Mn0`. It isn't secret (anyone can decode it), and it doesn't need to be: a client that forges one can only skip ahead in a list it was allowed to see. [[backend/frameworks/axum/04-who-can-do-what/033-authorization-2|Authorization 2]] decides who may see which orders — the cursor is a bookmark, never a permission.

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

`POST /orders` (public) and `GET /orders` (kitchen) share a path, merged as in [[backend/frameworks/axum/02-the-core-backend/003-routing-and-extractors|Routing and Extractors]].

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

1. **An optional filter in fixed SQL, `($1::text IS NULL OR status = $1)`**: the shape never changes, only the value — so this list stays a compile-time *checked* query where [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-2|Listing 2]] had to build SQL at run time.
2. **`Option::transpose`**: `Option<Result<T, E>>` into `Result<Option<T>, E>`, so `?` works on "a cursor may be absent, and filtering it is one `map` away".
3. **Passing a method as a function, `.map(Status::as_str)`**: `Option<Status>` to `Option<&str>` without a closure.
4. **Struct update with a clone, `OrderFilter { limit: ..., ..filter.clone() }`** and **`Vec::truncate`**: ask for one more than a page, then keep the first N — how "is there a next page?" is answered without a count.
5. **`base64::Engine` and `URL_SAFE_NO_PAD`**: a trait brought into scope so its `encode` and `decode` work on the engine; the packed bookmark stays opaque to clients.

(The allowlist enum, custom validator rules and `FromRequestParts` are [[backend/frameworks/axum/03-designing-the-api-properly/018-listing-1|Listing 1]]'s Rust list; `QueryBuilder`, `serde_json::Value` field selection and the generic `Page<T, M>` are [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-2|Listing 2]]'s; this lesson reuses them all, unchanged.)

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

1. **Offset pagination on a list that changes.** Items get skipped or shown twice. Use a cursor — and say which list is which, out loud, in the design.
2. **A cursor the client builds.** Then you can never change what's in it. Make it opaque: pack it server-side, unpack it at the door, refuse what does not unpack.
3. **Reaching for `QueryBuilder` when the shape is fixed.** You give up the compile-time check for nothing. `($1 IS NULL OR ...)` keeps optional filters in a checked query.

## Check your understanding
<!-- bite: 42f3ddfd-7b0d-44c3-b042-dc44456c7e33 -->

Try each one before you open the answer. (The menu-list questions — allowlists, `push`/`push_bind`, `escape_like` — are [[backend/frameworks/axum/03-designing-the-api-properly/018-listing-1|Listing 1]]'s and [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-2|Listing 2]]'s quizzes now.)

1. <!-- q: mcq id="e1e26304" -->
   The kitchen pages pending orders 20 at a time by offset. Orders 3 and 7 are marked ready after page 1. What does page 2 (`offset=20`) show?

   - [ ] Orders 21 to 40, as page 1 promised
   - [x] It starts past orders 21 and 22 — they slid into page 1's positions and were never shown
   - [ ] Orders 19 and 20 again, then 21 onwards
   - [ ] An error, because the list changed length

   <details><summary>Answer</summary>

   Page 1 shows the first 20 pending orders. Two are marked ready, so the pending list shifts up by two. Page 2 asks to skip 20 *of the list as it is now*, which skips two orders page 1 never showed. Offset means "skip N rows now"; a cursor means "after this order", which does not move.

   </details>

2. <!-- q: open id="b2383421" -->
   How does the service know there's a next page without counting?

   <details><summary>Answer</summary>

   It asks the store for one more than the page size (`limit + 1`). If that extra order comes back, there's a next page: it's dropped (`truncate`), and the cursor points at the last order kept. If not, this is the last page and no cursor is sent. One query, and no count.

   </details>

3. <!-- q: open id="dfbeec65" -->
   The kitchen's list has an optional status filter but stays a checked query. How?

   <details><summary>Answer</summary>

   With `($1::text IS NULL OR status = $1)`: the SQL is fixed, and sending `NULL` (no status asked for) makes the condition true for every row. The shape never changes, so `query_as!` can check it at compile time — no `QueryBuilder` needed.

   </details>

4. <!-- q: mcq id="df299599" -->
   A client forges a cursor — decodes `eyJhZnRlciI6Mn0`, changes the id to 10, re-encodes it, and sends it. What can they achieve?

   - [ ] Anything in the database: the cursor is trusted as instructions
   - [x] Only skip ahead in the kitchen's pending list — the cursor is a bookmark in a list they were allowed to see, never a permission
   - [ ] Read orders in other statuses, because the cursor carries the filter
   - [ ] Nothing: the server signature-checks every cursor

   <details><summary>Answer</summary>

   Skipping ahead is all a forged bookmark can do. It carries no rights: who may see which orders is decided by the staff key and [[backend/frameworks/axum/04-who-can-do-what/033-authorization-2|Authorization 2]]'s ownership checks, on every request, cursor or not. That is why the cursor need not be secret — and why it must stay opaque (clients must not depend on its insides) rather than signed-and-trusted.

   </details>

5. <!-- q: open id="7d3c2539" -->
   Why must the client never build its own cursor (say, send `?after=22` instead)?

   <details><summary>Answer</summary>

   Because then the inside of the bookmark becomes part of the API contract, forever. Ours is opaque — base64 of `{"after":22}` today; it could become a timestamp-and-id tomorrow — and only this server packs and unpacks it. A client-built cursor also smuggles a database detail (`id`) into the API's own words.

   </details>

## Practice
<!-- bite: 370cdb7c-33bf-40a3-a513-4bb910fef723 -->

1. Add `GET /orders?dishId=1` to the kitchen's list, keeping the query checked.
2. Change the cursor to carry the order's `created_at` and `id`, and sort by both. What would you need to change in the migration's index? (`sqlx` needs its `time` or `chrono` feature to read a `timestamptz`.)

(The menu-list practice — refusing `minPrice > maxPrice` in [[backend/frameworks/axum/03-designing-the-api-properly/018-listing-1|Listing 1]], testing every sort field and choosing columns in SQL for `fields=` in [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-2|Listing 2]].)

**Done when** `GET /menu` filters, searches, sorts and pages in SQL with every value bound and every name allowlisted, all its query mistakes come back in one answer, unknown parameters are refused, a search for `50%` means the text, fields can be trimmed, the kitchen's `GET /orders` pages with a cursor that never skips an order, the indexes are in a migration, and `cargo test` passes.

## Before moving on
<!-- bite: 2a3a1ffc-7303-45d4-a782-7604229dc685 -->

Mama Put's lists now behave like a real API's: a page at a time, filtered and sorted in the database, searched safely, trimmed for small screens, and, for the kitchen, paged with a cursor that can't skip an order. And you've seen where Rust's compile-time SQL checks stop, at dynamic SQL, and how to keep that gap small.

But the indexes under all this were added on trust: `0003_listing_indexes` was written when the menu had six dishes and the kitchen forty orders. Do those indexes actually get used? What does the kitchen's page cost at half a million orders? Nobody has looked.

**Next:** [[backend/frameworks/axum/03-designing-the-api-properly/022-indexes-and-query-plans-1|Indexes and Query Plans 1: Reading Mama Put's Plans]]. Half a million test orders, `EXPLAIN ANALYZE` read from the bottom, and the rule for column order.

## Related
<!-- bite: 6766d056-a113-42ad-a605-cf6d9b601f11 -->

- [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-2|Previous: Listing 2 — The Menu's List in SQL]]
- [[backend/frameworks/axum/03-designing-the-api-properly/022-indexes-and-query-plans-1|Next: Indexes and Query Plans 1]]
- [[backend/frameworks/net-http/03-designing-the-api-properly/016-listing-1|The same lesson in net/http]] — a query reader that collects every mistake, and building SQL by hand
- [[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL]] — bind parameters, and the checked queries this lesson sometimes gives up
- [[databases/index|Databases]] — indexes, and why `OFFSET` gets slow

## About this lesson
<!-- bite: 73036952-1f13-47e1-8260-b64f0a9d6d18 -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, Before/Where front matter, picture, tagged quiz and practice split from part 1, stale "lesson N" mentions now named links, `base64` install moved here from Listing 1) without running the code again.
- **Level:** Intermediate → Advanced. Lesson 21, part 4 of 4 on listing, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8, sqlx 0.9 and PostgreSQL 18. Covers why offset pagination skips items in a changing list, cursor pagination with one extra row and no count, an optional status filter kept in *checked* SQL (`($1::text IS NULL OR ...)`), opaque base64 cursors (packed server-side, unpacked at the door, worthless as a permission), and `Option::transpose`. The menu's query contract is in [[backend/frameworks/axum/03-designing-the-api-properly/018-listing-1|Listing 1]] its dynamic SQL and search in [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-2|Listing 2]], and its count, offset page, field selection and the `Page<T, M>` envelope in [[backend/frameworks/axum/03-designing-the-api-properly/020-listing-3|Listing 3]].
- **Written:** split from the old lesson *Pagination, Filtering, Searching, Sorting and Field Selection* on 2026-12-10 into 2 parts; this is part 2. Brought to the standard on 2026-12-12.
