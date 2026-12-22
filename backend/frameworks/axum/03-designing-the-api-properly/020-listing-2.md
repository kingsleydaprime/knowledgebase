---
id: ddb84fdb-c4b6-47f2-b39d-782ce20aa0ab
---

# Pagination, Filtering, Searching, Sorting and Field Selection 2: Dynamic SQL, Safely

**Dynamic SQL is SQL whose shape — which conditions, in which order — is put together while the program runs, one request at a time.**

## Before you start
<!-- bite: 0e633910-959a-4292-a9d9-5db5ccd05673 -->

You should have:

1. Finished [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-1|Listing 1]], so `ListParams` validates the query string through `ValidatedQuery`, `DishFilter`/`DishSort`/`DishField` exist, and `cargo test` passes.
2. The checked-query habit from [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] in mind: this lesson is where the shape stops being fixed, and what that costs is named out loud in step 4.

After this lesson you will be able to:

1. Build SQL whose filters and order change per request, with `QueryBuilder`, without ever pasting a client's text into it.
2. Search with `ILIKE` safely, and index it with trigrams.

## What dynamic SQL is
<!-- bite: bced2207-0cd0-4ea8-b2ac-dc539f085b78 -->

[[backend/frameworks/axum/03-designing-the-api-properly/019-listing-1|Listing 1]] agreed the menu's query in the API's own words and checked it all at once — a typed `DishFilter`, still knowing nothing about SQL. But the store still loads every dish and filters in Rust. How does a checked query become SQL whose shape changes with each request — safely? **sqlx's `QueryBuilder` builds it from fixed text pushed by our code and values bound separately, never from the client's text.**

This is part 2 of 4 on listing. Here the checked words become filter SQL — shared conditions, every value bound — and search learns to be safe. [[backend/frameworks/axum/03-designing-the-api-properly/021-listing-3|Listing 3]] assembles the count, the offset page and trimmed fields; [[backend/frameworks/axum/03-designing-the-api-properly/022-listing-4|Listing 4]] pages the kitchen's orders with a cursor, where offset breaks.

## Where we stopped
<!-- bite: eb8145eb-03a4-4f74-98ef-c25b6048d199 -->

[[backend/frameworks/axum/03-designing-the-api-properly/019-listing-1|Listing 1]] ended with a validated `DishFilter` in the API's words: available, price range, a search text, a sort, a bounded limit. The store's `list` still loads every dish and filters in Rust — fine for six dishes, and exactly the habit this lesson replaces, in SQL.

## Terms used in this lesson
<!-- bite: a9747000-1d6d-440c-a8d6-c280e25a6a98 -->

1. **Dynamic SQL**: This is SQL whose shape (which conditions, which order) is put together while the program runs, per request.
2. **Trigram index**: This is a Postgres index on every three-letter piece of a text, so a search for "gus" inside a name can be fast.

## Step 4: dynamic SQL, safely, with `QueryBuilder`
<!-- bite: cd1fea11-297a-4853-867b-b7732079ff16 -->

`query_as!` needs its SQL written out in full, fixed, at compile time. That's what lets it check the SQL. But this list's SQL has a different shape on every request: with or without `AND special = ...`, ordered by price or by name. So for this one query, we build the SQL at run time, with sqlx's **`QueryBuilder`**.

The store trait's `list` takes the filter, and returns the page and the total, in `src/menu/store.rs`:

```rust
    /// One page of dishes, and how many match the filter in all.
    async fn list(&self, filter: &DishFilter) -> Result<(Vec<Dish>, i64), StoreError>;
```

```rust
    async fn list(&self, filter: &DishFilter) -> Result<(Vec<Dish>, i64), StoreError> {
        let mut count = QueryBuilder::new("SELECT count(*) FROM dishes");
        push_filters(&mut count, filter);
        let total: i64 = count.build_query_scalar().fetch_one(&self.pool).await?;

        let mut select =
            QueryBuilder::new("SELECT id, name, price_naira, available, special, portions_left FROM dishes");
        push_filters(&mut select, filter);
        select.push(" ORDER BY ");
        for sort in &filter.sort {
            select.push(sort.field.column());
            select.push(if sort.descending { " DESC, " } else { " ASC, " });
        }
        select.push("id"); // always last, so dishes that tie come back in the same order every time
        select.push(" LIMIT ").push_bind(filter.limit);
        select.push(" OFFSET ").push_bind(filter.offset);

        let dishes = select.build_query_as::<Dish>().fetch_all(&self.pool).await?;
        Ok((dishes, total))
    }
```

with the filters in one function both queries share:

```rust
/// Adds the `WHERE` for a filter. Values go in as bind parameters; only fixed text is pushed as SQL.
fn push_filters(query: &mut QueryBuilder<Postgres>, filter: &DishFilter) {
    query.push(" WHERE true");
    if let Some(available) = filter.available {
        query.push(" AND available = ").push_bind(available);
    }
    if let Some(special) = filter.special {
        query.push(" AND special = ").push_bind(special);
    }
    if let Some(min) = filter.min_price {
        query.push(" AND price_naira >= ").push_bind(min);
    }
    if let Some(max) = filter.max_price {
        query.push(" AND price_naira <= ").push_bind(max);
    }
    if let Some(text) = &filter.name_contains {
        query.push(" AND name ILIKE ").push_bind(format!("%{}%", escape_like(text)));
    }
}
```

**`QueryBuilder` has exactly two ways to add to the SQL, and the difference is the whole point:**

1. **`.push(text)`** adds text to the SQL itself. We only ever push fixed text from our code: `" AND available = "`, or a `column()` from the allowlist.
2. **`.push_bind(value)`** adds a `$1`, `$2`, ... to the SQL, and sends the value separately, exactly like [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]]'s bind parameters. Every value from the client goes this way.

So `/menu?available=true&maxPrice=2000&sort=-priceNaira` builds:

```sql
SELECT id, name, price_naira, available, special, portions_left FROM dishes
 WHERE true AND available = $1 AND price_naira <= $2
 ORDER BY price_naira DESC, id LIMIT $3 OFFSET $4
```

with `true`, `2000`, `20` and `0` sent beside it. The client chose the shape, from a menu of shapes we wrote; it never wrote any SQL.

Some details:

1. **`WHERE true`** is a trick so every condition can start with `AND`, whether it's the first or not. Postgres ignores it.
2. **`id` is always last in `ORDER BY`.** Two dishes at ₦1,200 could otherwise come back in either order, and a page boundary between them could show one twice and the other never.
3. **Two queries: a count and a page.** `meta.total` says how many match in all, so a client can show "page 2 of 4". The count uses the same `push_filters`, so the two can never disagree about what matches.
4. **`build_query_as::<Dish>()`** turns each row into a `Dish`, by column name. That needs one more derive on `Dish`: `#[derive(..., sqlx::FromRow)]`.
5. **`QueryBuilder<Postgres>`** says which database's SQL this is. (In sqlx 0.9 it has no lifetime parameter; older guides write `QueryBuilder<'_, Postgres>`.)

## Seeing the menu's list built
<!-- bite: d7584018-cfcf-45e3-869f-122273f38166 -->

![The menu list built per request: the client text is only looked up in the DishField allowlist, so a column name reaching the SQL is one of six fixed strings pushed as text, while every value (available true, maxPrice 2000, limit 20, offset 0) goes in as a bind parameter; ORDER BY price_naira DESC always ends with id, so ties page in the same order](../../../images/ax-listing-menu.svg)

### What dynamic SQL costs

**This query isn't checked by the compiler.** `QueryBuilder` builds text while the program runs, so sqlx can't send it to the database at compile time. Misspell `price_naira` in `column()`, and you'll find out from a 500. That's the price of a query whose shape changes. Two things keep it small: the allowlist means there are only a few shapes, and a test of the list (practice 1) runs them. Everywhere the shape *is* fixed, keep `query_as!`. The kitchen's list, in step 6, stays checked.

### Searching, safely

`q=egusi` becomes `name ILIKE '%egusi%'`: **`ILIKE`** is Postgres's case-insensitive `LIKE`, and `%` means "anything". So `EGUSI`, `Egusi` and `egusi` all find "Egusi and pounded yam".

But `%` and `_` (any one character) are special inside the pattern. A customer searching for "50%" means the text "50%", not "50 followed by anything". So their text is escaped before the `%`s are put round it:

```rust
/// So a search for `50%` means the text "50%", not "50 followed by anything".
fn escape_like(text: &str) -> String {
    text.replace('\\', "\\\\").replace('%', "\\%").replace('_', "\\_")
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn like_wildcards_are_escaped() {
        assert_eq!(escape_like("50%_off"), "50\\%\\_off");
    }
}
```

This isn't about SQL injection (the text is still a bind parameter, so it can't become SQL). It's about the search meaning what the customer typed. The backslash is escaped first, so a customer's own `\` can't escape our escapes.

### An index the search can use

A normal index can't help `ILIKE '%gus%'`: the search can start anywhere in the name, so Postgres would read every row. A **trigram index** can. It indexes every three-letter piece of each name (`"egu"`, `"gus"`, `"usi"`, ...), so a search can find the rows that contain all of its pieces. And the kitchen's list (step 6) wants orders in one status, by id. A migration for both, `migrations/0003_listing_indexes.sql`:

```sql
-- The kitchen's list: orders in one status, oldest first.
CREATE INDEX orders_status_id_idx ON orders (status, id);

-- Searching dish names with ILIKE '%...%'. A normal index can't help a search
-- that starts with a wildcard; a trigram index can.
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE INDEX dishes_name_trgm_idx ON dishes USING gin (name gin_trgm_ops);
```

```bash
sqlx migrate run
```

`pg_trgm` comes with Postgres, and every managed Postgres (Supabase, Neon, RDS) allows it. With a few dishes, Postgres will ignore both indexes and just read the table, which is faster at that size. They're for when there are thousands.

## The Rust in this lesson
<!-- bite: c543eb97-392d-4a41-9c58-3e624c96199c -->

1. **`sqlx::QueryBuilder`, `.push()` and `.push_bind()`**: dynamic SQL, where only fixed text is pushed and every value is bound. What dynamic SQL costs (no compile-time check) is named in step 4.
2. **`build_query_scalar()`** for the count, and a shared `push_filters`: one filter function feeding every query shape the list needs, so they cannot disagree about what matches.

## Your project so far
<!-- bite: 0c7d6151-404f-4f3d-ae8e-2fb6f166265c -->

```text
mama-put/
├── migrations/
│   └── 0003_listing_indexes.sql   ← (status, id) on orders; pg_trgm on dish names
└── src/
    └── menu/
        ├── model.rs       ← Dish: FromRow (the name-based builder target)
        └── store.rs       ← push_filters split out of the list code; escape_like + test
```

Only the new and changed files are shown. (The list endpoint itself — count, page, fields — is in [[backend/frameworks/axum/03-designing-the-api-properly/021-listing-3|Listing 3]].)

## Common mistakes
<!-- bite: e0a4fdb3-d792-4de1-b460-10473417ca22 -->

1. **Pushing client text with `.push()`.** That's SQL injection with extra steps. Values go through `.push_bind()`; names go through an allowlist.
2. **`ILIKE` without escaping.** A search for "50%" matches everything starting "50".

(Sorting without an `id` tie-breaker is [[backend/frameworks/axum/03-designing-the-api-properly/021-listing-3|Listing 3]]'s mistake.)

## Check your understanding
<!-- bite: abac5596-f6cf-4463-b40c-cb60ffc7b6ff -->

Try each one before you open the answer. (The query-contract questions are [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-1|Listing 1]]'s quiz; the offset-page and field questions are [[backend/frameworks/axum/03-designing-the-api-properly/021-listing-3|Listing 3]]'s.)

1. <!-- q: open id="991c0ee8" -->
   What's the difference between `.push()` and `.push_bind()` on a `QueryBuilder`, and what may go into each?

   <details><summary>Answer</summary>

   `.push()` adds text to the SQL itself, so only fixed text from our code may go in: keywords, operators, allowlisted column names. `.push_bind()` adds a `$n` placeholder and sends the value separately, so every value from the client goes there.

   </details>

2. <!-- q: open id="d31b3f99" -->
   What does the menu's list lose by using `QueryBuilder` instead of `query_as!`, and how do we limit the damage?

   <details><summary>Answer</summary>

   The compile-time check: the SQL is built at run time, so a mistake (a misspelt column in `column()`) shows up as an error when the query runs, not when the program builds. The allowlist keeps the possible shapes few, a test of the list runs them, and the queries whose shape is fixed stay `query_as!`.

   </details>

3. <!-- q: open id="7cc4e6b1" -->
   A customer searches for `50%`. What does `escape_like` change, and is that about security?

   <details><summary>Answer</summary>

   It puts a backslash before `%`, `_` and `\`, so they mean themselves in the `ILIKE` pattern, and the search finds names containing the text "50%". It isn't about security — the text is a bind parameter either way — it's about the search meaning what was typed.

   </details>

4. <!-- q: open id="6aca45ba" -->
   Why can't an ordinary B-tree index on `name` help `name ILIKE '%egusi%'`, and what does the trigram index from migration `0003` store instead?

   <details><summary>Answer</summary>

   A B-tree is alphabetical order, and "contains egusi" can start anywhere in the alphabet — the pattern begins with `%`, so there is no starting point to jump to. The trigram index (`USING gin`) stores every three-character piece of each name, so a search can find rows containing all of the pattern's pieces at once. On six dishes Postgres will still seq-scan, rightly: the whole table is one page.

   </details>

## Practice
<!-- bite: d125a9aa-a348-43e0-92c8-22031bcc352d -->

1. Misspell a column on purpose: change `DishField::Price`'s `column()` to `"price_naria"` in a scratch run, trigger the list query, and read the runtime error. Put it back — that error arriving at runtime instead of compile time is the cost of dynamic SQL, felt once.
2. In `psql`, `EXPLAIN SELECT * FROM dishes WHERE name ILIKE '%egusi%';` and write down why it seq-scans despite the trigram index in `0003`.

**Done when** the shared filter builder binds every value and pushes only allowlisted names, a search for `50%` means the literal text, you have seen the runtime error a misspelt column gives (and reverted it), and `cargo test` passes. (The count, the page and the endpoint are next.)

## Before moving on
<!-- bite: 97561d56-156f-4253-baed-36df260f4aae -->

The menu's conditions now become SQL safely — fixed text pushed, values bound, names allowlisted — and search means what the customer typed. What doesn't exist yet is the list itself: no count, no page, no endpoint answering `GET /menu`.

**Next:** [[backend/frameworks/axum/03-designing-the-api-properly/021-listing-3|Pagination, Filtering, Searching, Sorting and Field Selection 3: Offset Pages and Picked Fields]]. The count and the page from one filter, offset paging, and trimmed fields.

## Related
<!-- bite: 2d545db0-94ce-4d62-ae27-83fcb54b88e2 -->

- [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-1|Previous: Listing 1 — The Query Contract]]
- [[backend/frameworks/axum/03-designing-the-api-properly/021-listing-3|Next: Listing 3 — Offset Pages and Picked Fields]]
- [[backend/frameworks/net-http/03-designing-the-api-properly/017-listing-1|The same lesson in net/http]] — a query reader that collects every mistake, and building SQL by hand
- [[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL]] — bind parameters, and the checked queries this lesson sometimes gives up
- [[databases/index|Databases]] — indexes, and why `OFFSET` gets slow

## About this lesson
<!-- bite: 1305af6e-fcb8-45a8-a5d6-dd44216de4ed -->

- **Not run yet:** brought to the standard on 2026-12-12 (its own Rust list, project tree, mistakes and tagged quiz, split from the old Listing 1), then split again the same day (his call, over the ~3,300-word rule): step 5 moved to [[backend/frameworks/axum/03-designing-the-api-properly/021-listing-3|Listing 3]]. Without running the code again.
- **Level:** Intermediate → Advanced. Lesson 20, part 2 of 4 on listing, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8, sqlx 0.9 and PostgreSQL 18. Covers dynamic SQL with `QueryBuilder`'s `push` and `push_bind`, a shared `push_filters`, what dynamic SQL loses (the compile-time check) and how to keep checked queries where the shape is fixed, and `ILIKE` search with escaped wildcards and a `pg_trgm` index. The count, offset page and field selection are in [[backend/frameworks/axum/03-designing-the-api-properly/021-listing-3|Listing 3]]; the query contract is in [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-1|Listing 1]].
- **Written:** split from the old lesson *Pagination, Filtering, Searching, Sorting and Field Selection* on 2026-12-10; this part split again on 2026-12-12 into parts 1–4 of 4 on listing.
