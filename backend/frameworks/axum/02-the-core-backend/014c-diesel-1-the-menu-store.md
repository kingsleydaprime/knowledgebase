---
id: 44c7baff-295c-43d9-86fe-1900b9257773
---

# Optional 014c: Diesel 1 — The Menu Store

**Diesel is a query builder with a schema: `schema.rs` declares each table with the `table!` macro, and queries built in Rust are checked against that declaration at compile time.**

## Before you start
<!-- bite: f4ef3857-0c59-4e6d-a160-7b3e639be839 -->

You should have [[backend/frameworks/axum/02-the-core-backend/014-do-you-need-an-orm|Do You Need an ORM?]] done, and taken (or at least read) the SeaORM detour: pieces swap behind the store traits, and the interesting moments are where a library's way and [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s guarantees disagree. The main track continues at 015 with sqlx either way.

After this lesson you will be able to:

1. Describe the tables in `schema.rs` and say which direction Diesel checks — and what it does *not* check.
2. Run the menu store on Diesel + diesel-async behind the unchanged `MenuStore` trait, mapping `DishRow` to domain `Dish` at the boundary.
3. Explain why a synchronous-at-heart ORM needs a companion crate in a Tokio app, and what its pool costs in connections.
4. Keep the foreign-key 409 working through a Diesel error, and say who owns migrations while Diesel only reads the schema.

## What the Diesel menu store is
<!-- bite: 53a93866-105b-4965-92e0-5b7a8b651c7e -->

SeaORM writes the SQL; Diesel makes you write it in Rust. Can Diesel carry the same `MenuStore` trait, async, behind the same boundary? This lesson builds it and swaps one line in `main`. Queries look like `dishes.filter(id.eq(1))` and `update(...).set(...)`. You still decide every query; there are no models saving themselves and no generated client writing SQL behind your back. Diesel's heart is synchronous, so a Tokio service takes the **diesel-async** companion crate, which provides async connections (`AsyncPgConnection`) and async execution traits while reusing the same query DSL.

[[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]]'s sqlx store checked queries against the *live database* while compiling. Diesel checks them against `schema.rs` — a file you maintain. That one difference drives most of this lesson: when the two disagree, the compiler believes the file.

## Where we stopped
<!-- bite: 485eadd5-dc08-4365-a6a1-b145ca10c62a -->

`main` builds the sqlx stores on one cloned `PgPool` (or, if you took the SeaORM detour and left it in, `SeaMenuStore` beside them — this lesson swaps the menu line back to a fresh implementation either way). Migrations are sqlx's files, run by `sqlx::migrate!()`.

## Terms used in this lesson
<!-- bite: bc9ae411-11b2-41c1-9993-eeedf5e7d3be -->

1. **Schema declaration**: This is `src/schema.rs`, Diesel's view of your tables via `table!`: table names, column names and column types. It is not a migration; the database is still described by the SQL files that made it.
2. **Queryable row**: This is a struct like `DishRow` that Diesel fills from selected columns. With `#[derive(HasQuery)]` in Diesel 2.4 it can also say how to select itself (`DishRow::query()`, `as_returning()`).
3. **Changeset**: This is a struct describing an update — fields to set, with `Option` meaning "not sent, leave the column alone". Diesel skips `None` fields in an update.
4. **diesel-async**: This is the companion crate that makes Diesel safe to await in Tokio: `AsyncPgConnection`, async `RunQueryDsl` execution, and pooling over bb8.

## Step 1: install Diesel, diesel-async and a pool
<!-- bite: 90ac3cbb-7345-408e-96d8-a1d199c8a668 -->

```bash
cargo add diesel --features postgres,chrono
cargo add diesel-async --features postgres,bb8
```

1. **`diesel`** with `postgres` is the query builder and schema macros. **`chrono`** gives the `DateTime<Utc>` mapping for `timestamptz` columns (the sibling sqlx chapters met when reading timestamps; here it is for `created_at`).
2. **`diesel-async`** with `postgres` gives `AsyncPgConnection`; with `bb8` it gives a connection pool of async Diesel connections. No runtime feature is needed for Postgres: diesel-async's Postgres connection is built on Tokio's Postgres driver.

## Step 2: `schema.rs`, written by hand from the migrations
<!-- bite: 6e5f62dd-1b17-4446-aa0c-359e165416ac -->

`src/schema.rs`, declared as `pub mod schema;` in `src/lib.rs`:

```rust
//! Diesel's view of the tables. Hand-written from migrations 0001–0002;
//! the SQL files remain the only migrations (step 2, decision box below).
diesel::table! {
    dishes (id) {
        id -> Int8,
        name -> Text,
        price_naira -> Int8,
        available -> Bool,
        special -> Bool,
        portions_left -> Int4,
        created_at -> Timestamptz,
    }
}
```

Every column is listed, `created_at` included — unlike the SeaORM entity in 014a, the schema declaration aspires to be the table, not just the used part of it, because queries are checked against it. Two consequences to hold onto:

1. **Nothing checks this file against Postgres.** Rename `price_naira` in the database alone and Diesel code still compiles, then fails at run time. sqlx's `query_as!` fails the *build* in that situation ([[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|lesson 012]]). Diesel's bargain is different: no database needed to compile, and the schema file is a promise you maintain.
2. **`diesel_cli` would maintain this file for you** (`print-schema` rewrites it from the live database), and `diesel setup` would also create its own migrations directory and tracking table. Generating and diffing is a fine review habit; adopting that migrations history is the decision below, and this detour does not adopt it.

**The decision, said out loud:** sqlx's runner ([[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1|lesson 011]]) remains the only owner of migrations. `schema.rs` is a typed mirror of migrations 0001–0002, kept agreeing by hand in this detour. One owner, as in 014a–014b.

## Step 3: errors back into `StoreError`, in `db.rs`
<!-- bite: 8f67e7bd-5779-4f8d-a90d-4ee89c6cc792 -->

The trait returns `StoreError`; Diesel returns `diesel::result::Error`. Two conversions, both detour-only in `src/db.rs`:

```rust
/// Detour only (014c–014d): a Diesel error becomes a StoreError.
/// Only the foreign-key case needs precision (see remove() in the store);
/// everything else travels as its message, for the log.
impl From<diesel::result::Error> for StoreError {
    fn from(err: diesel::result::Error) -> Self {
        StoreError(sqlx::Error::Configuration(
            format!("diesel query failed: {err}").into(),
        ))
    }
}
```

And because [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]'s `MenuService::remove` recognises a *foreign-key* refusal through `is_foreign_key_violation()`, the Diesel store's `remove` (step 4) needs to hand that case back exactly. sqlx errors carry a typed database error; Diesel's arrives as `DatabaseErrorKind::ForeignKeyViolation`. The detour bridges them with a tiny `DatabaseError` of our own, so the existing recognition in `db.rs` fires unchanged:

```rust
/// Detour only: the foreign-key refusal, in the shape StoreError recognises.
#[derive(Debug)]
struct ForeignKeyViolation;

impl std::fmt::Display for ForeignKeyViolation {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "foreign key violation (23503)")
    }
}

impl std::error::Error for ForeignKeyViolation {}

impl sqlx::error::DatabaseError for ForeignKeyViolation {
    fn kind(&self) -> sqlx::error::ErrorKind {
        sqlx::error::ErrorKind::ForeignKeyViolation
    }
    fn code(&self) -> Option<&str> {
        Some("23503")
    }
    fn message(&self) -> &str {
        "foreign key violation"
    }
}

impl StoreError {
    pub fn foreign_key_violation() -> Self {
        StoreError(sqlx::Error::Database(Box::new(ForeignKeyViolation)))
    }

    /// Detour only: a bb8 pool failure (connecting, or no connection in time)
    /// as a StoreError, message preserved for the log.
    pub fn from_diesel_pool<E: std::fmt::Display>(err: E) -> Self {
        StoreError(sqlx::Error::Configuration(
            format!("diesel pool: {err}").into(),
        ))
    }
}
```

If your sqlx version reports a missing trait method here, the compiler error at the live run is the fix-list — this is detour scaffolding whose whole job is preserving one 409.

## Step 4: the menu store, made by Diesel
<!-- bite: b6a971b9-f011-4ff3-8967-53cfa61e970d -->

`src/menu/diesel_store.rs` (declared as `pub mod diesel_store;` in `src/menu/mod.rs`). First the row types and the boundary:

```rust
//! Dishes kept in PostgreSQL through Diesel (optional detour, 014c).
use async_trait::async_trait;
use chrono::{DateTime, Utc};
use diesel::prelude::*;
use diesel_async::pooled_connection::bb8::Pool;
use diesel_async::AsyncPgConnection;

use super::model::{Dish, DishChanges, NewDish};
use crate::schema::dishes;
use super::store::MenuStore;
use crate::db::StoreError;

#[derive(HasQuery)] // Diesel 2.4: HasQuery provides the Queryable filling and as_returning()/as_select() below
#[diesel(table_name = dishes)]
pub struct DishRow {
    pub id: i64,
    pub name: String,
    pub price_naira: i64,
    pub available: bool,
    pub special: bool,
    pub portions_left: i32,
    pub created_at: DateTime<Utc>,
}

#[derive(Insertable)]
#[diesel(table_name = dishes)]
struct NewDishRow<'a> {
    name: &'a str,
    price_naira: i64,
    available: bool,
    special: bool,
    portions_left: i32,
}

#[derive(AsChangeset)]
#[diesel(table_name = dishes)]
struct DishChangesRow {
    name: Option<String>,
    price_naira: Option<i64>,
    available: Option<bool>,
    special: Option<bool>,
    portions_left: Option<i32>,
}

fn to_dish(row: DishRow) -> Dish {
    Dish {
        id: row.id,
        name: row.name,
        price_naira: row.price_naira,
        available: row.available,
        special: row.special,
        portions_left: row.portions_left,
        // created_at is Diesel's column, not the domain's: dropped here.
    }
}
```

Then the store itself, holding a bb8 pool of async connections:

```rust
pub struct DieselMenuStore {
    pool: Pool<AsyncPgConnection>,
}

impl DieselMenuStore {
    pub async fn connect(database_url: &str) -> Result<Self, StoreError> {
        use diesel_async::pooled_connection::bb8::AsyncDieselConnectionManager;
        let manager = AsyncDieselConnectionManager::<AsyncPgConnection>::new(database_url);
        let pool = Pool::builder()
            .max_size(10)
            .build(manager)
            .await
            .map_err(|e| StoreError::from_diesel_pool(e))?;
        Ok(DieselMenuStore { pool })
    }

    async fn conn(&self) -> Result<diesel_async::pooled_connection::bb8::PooledConnection<AsyncPgConnection>, StoreError> {
        self.pool.get().await.map_err(StoreError::from_diesel_pool)
    }
}
```

(`StoreError::from_diesel_pool` is the same one-line message conversion as step 3's `From`, for bb8's error type — or fold it into a closure at each call site; detour glue either way.) The trait implementation:

```rust
#[async_trait]
impl MenuStore for DieselMenuStore {
    async fn list(&self) -> Result<Vec<Dish>, StoreError> {
        let mut conn = self.conn().await?;
        let rows = dishes::table
            .order(dishes::id.asc())
            .load::<DishRow>(&mut conn)
            .await?;
        Ok(rows.into_iter().map(to_dish).collect())
    }

    async fn find(&self, id: i64) -> Result<Option<Dish>, StoreError> {
        let mut conn = self.conn().await?;
        let row = dishes::table
            .find(id)
            .first::<DishRow>(&mut conn)
            .await
            .optional()?;
        Ok(row.map(to_dish))
    }

    async fn add(&self, new: NewDish) -> Result<Dish, StoreError> {
        let mut conn = self.conn().await?;
        let row = diesel::insert_into(dishes::table)
            .values(&NewDishRow {
                name: &new.name,
                price_naira: new.price_naira,
                available: new.available,
                special: new.special,
                portions_left: new.portions_left,
            })
            .returning(DishRow::as_returning())
            .get_result(&mut conn)
            .await?;
        Ok(to_dish(row))
    }

    async fn change(&self, id: i64, changes: DishChanges) -> Result<Option<Dish>, StoreError> {
        let mut conn = self.conn().await?;
        let row = diesel::update(dishes::table.find(id))
            .set(DishChangesRow {
                name: changes.name,
                price_naira: changes.price_naira,
                available: changes.available,
                special: changes.special,
                portions_left: changes.portions_left,
            })
            .returning(DishRow::as_returning())
            .get_result(&mut conn)
            .await
            .optional()?;
        Ok(row.map(to_dish))
    }

    async fn remove(&self, id: i64) -> Result<bool, StoreError> {
        let mut conn = self.conn().await?;
        match diesel::delete(dishes::table.find(id)).execute(&mut conn).await {
            Ok(1) => Ok(true),
            Ok(_) => Ok(false),
            Err(diesel::result::Error::DatabaseError(
                diesel::result::DatabaseErrorKind::ForeignKeyViolation,
                _,
            )) => Err(StoreError::foreign_key_violation()),
            Err(e) => Err(e.into()),
        }
    }
}
```

1. **Every query borrows a pooled async connection** (`self.conn().await?`), runs with `.await`, and the connection returns to the bb8 pool when the future ends. Ten is the pool size in `connect` — the same connection-budget arithmetic as [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|lesson 012]], now for a second pool beside sqlx's while the detour runs.
2. **The changeset's `Option`s are the PATCH.** `None` fields are skipped by the generated `UPDATE`; `Some(false)` writes `false`. The same no-zero-trap property as SeaORM's `NotSet`, arrived at from the other direction.
3. **`optional()`** turns Diesel's "record not found" error into `Ok(None)` — the store's way of saying "no such dish", which the service turns into its 404.
4. **`remove` intercepts the foreign key before the generic conversion.** Diesel tells you the kind (`ForeignKeyViolation`); step 3's bridge turns it into the `StoreError` shape `MenuService::remove` already recognises, so the 409 survives.

## Seeing the shape of it
<!-- bite: 21ef3315-1a5a-4fc5-bef2-7fbdd261d45c -->

![Diesel at the menu boundary: schema.rs declares the dishes table with every column including created_at, a DishRow loads the rows Diesel selects, and to_dish drops created_at so the domain Dish the service sees is unchanged](../../../images/ax-diesel-menu.svg)

## Step 5: swap one line, then break the mirror on purpose
<!-- bite: 7133c91f-9bbb-46da-826f-51a0dff6457b -->

In `main.rs`:

```rust
let menu = MenuService::new(Arc::new(DieselMenuStore::connect(&database_url).await?));
```

(the `PgPool` and sqlx migrations stay exactly as they are for orders and start-up.) Run the menu walk: identical answers, 409 included. Diesel has no built-in query log to switch on in this detour — `RUST_LOG=postgres=debug` through sqlx's sibling logging, or Postgres's own `log_min_duration_statement`, are the ways to watch its SQL; either way, watch it once.

Then the experiment that teaches the check direction: in a throwaway database, rename the column (`ALTER TABLE dishes RENAME COLUMN price_naira TO price_ngn`), rebuild, and run a menu request. It compiles — `schema.rs` still says `price_naira` — and fails at run time. Put the name back. That is the whole difference between Diesel's bargain and sqlx's, felt once.

## The Rust in this lesson
<!-- bite: 4b868ff1-f64d-4846-9f5b-15c5712bb19a -->

1. **`diesel::table!`**: generates the table module, column types and DSL names (`dishes::price_naira`) from one declaration.
2. **`#[derive(Queryable)]`, `#[derive(Insertable)]`, `#[derive(AsChangeset)]`**: row, insert and update structs, each generated against the schema declaration.
3. **`diesel_async` + bb8 pool**: `AsyncDieselConnectionManager`, `Pool::builder().max_size(10)`, pooled connections borrowed per query and returned on drop.
4. **`.load()`, `.first().optional()`, `.get_result()`, `.execute()`**: diesel-async's awaited execution verbs — every row, zero-or-one, the changed row back, or just the count.
5. **`DatabaseErrorKind::ForeignKeyViolation`**: Diesel's typed database errors, matched before a generic conversion can flatten them.
6. **A hand-written `sqlx::error::DatabaseError`**: building a typed error in another library's shape, at a boundary, for one recognised case (23503).

## Your project so far
<!-- bite: b89db677-e228-4eca-8c58-c118ad18328d -->

```text
mama-put/
├── Cargo.toml             ← + diesel (postgres, chrono), diesel-async (postgres, bb8)
├── migrations/            ← still sqlx's, still the only owner
└── src/
    ├── lib.rs             ← + pub mod schema
    ├── schema.rs          ← NEW: table! for dishes (mirror of 0001–0002, incl. created_at)
    ├── db.rs              ← detour: From<diesel::result::Error>, ForeignKeyViolation bridge
    ├── main.rs            ← DieselMenuStore::connect(...) for the menu line
    └── menu/
        └── diesel_store.rs← NEW: DieselMenuStore behind MenuStore; DishRow → to_dish at the boundary
```

## Common mistakes
<!-- bite: 1869d450-38ee-4234-96ea-ef23b3891121 -->

1. **Believing Diesel checked against the database.** It checked against `schema.rs`. Drift between the file and the tables compiles fine and fails in production — rename something in a throwaway database once to feel it.
2. **Running `diesel setup` without deciding.** It creates a Diesel migrations directory and tracking table beside sqlx's history. Generating a schema file to *compare* is review; adopting the history is a project.
3. **Flattening Diesel errors before matching the kind.** `remove`'s 409 lives in matching `ForeignKeyViolation` first. A blanket `e.into()` turns a rule into a 500.
4. **Blocking the runtime with sync Diesel.** The sync crate calls would stall Tokio workers; diesel-async is chosen precisely so every call is awaited. (The sync alternative — a blocking pool plus `spawn_blocking` per query — is a real design some services use; it is not this detour.)
5. **Forgetting the second pool.** bb8 `max_size(10)` beside sqlx's 10 is 20 per copy, again: budget it like [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|lesson 012]] taught you.

## Check your understanding
<!-- bite: a67b658a-5e26-4437-8954-f067b6be7090 -->

Try each one before you open the answer.

1. <!-- q: mcq id="e63876ad" -->
   You rename `price_naira` to `price_ngn` in Postgres only (throwaway database) and rebuild the Diesel store. What happens?

   - [ ] The build fails, naming `dishes::price_naira`
   - [x] It compiles — Diesel checked `schema.rs`, which still says `price_naira` — and the menu request fails at run time
   - [ ] Diesel regenerates `schema.rs` from the database on build
   - [ ] Postgres rejects the rename because an ORM is connected

   <details><summary>Answer</summary>

   It compiles and fails when run. Diesel's compile-time check is against your `schema.rs` declaration, not the live database — the opposite bargain from sqlx's `query_as!`, which would have failed the build. Keeping the file and the migrations agreeing is your job in this detour.

   </details>

2. <!-- q: open id="6fea9348" -->
   A PATCH sends `{"available":false}` and nothing else. Trace what the Diesel `change` sends, and why `false` is not lost.

   <details><summary>Answer</summary>

   `changes.available` is `Some(false)`; the changeset row carries `available: Some(false)` and `None` everywhere else. Diesel's update writes only the `Some` fields, so the generated `UPDATE` sets `available` (to false) and leaves the rest alone. The zero-value trap is avoided because "not sent" is `None`, distinct from any value sent.

   </details>

3. <!-- q: open id="670edbdd" -->
   Why does this detour use diesel-async instead of the main diesel crate in an Axum handler path?

   <details><summary>Answer</summary>

   Sync Diesel calls block the calling thread until Postgres answers. Axum handlers run on Tokio's worker threads, and one blocked worker stalls every task queued on it (the async-pitfalls lesson's home ground). diesel-async provides `AsyncPgConnection` and awaited execution, so a store call suspends the task instead of occupying the thread. The sync alternative would need `spawn_blocking` around every query.

   </details>

4. <!-- q: gap id="38bbb58b" answers="ForeignKeyViolation" -->
   In `remove`, the case that becomes `StoreError::foreign_key_violation()` is matched as Diesel's `DatabaseErrorKind::___`.

   <details><summary>Answer</summary>

   `ForeignKeyViolation` (Postgres `23503`). Matching the kind *before* the generic `From<diesel::result::Error>` conversion is what preserves the service's 409 `dish-has-orders`.

   </details>

5. <!-- q: open id="16b50249" -->
   Who owns migrations in this detour, and what two files must therefore be kept agreeing by hand?

   <details><summary>Answer</summary>

   sqlx's runner owns them ([[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1|lesson 011]]'s files, run by `sqlx::migrate!()`), exactly as in the SeaORM detour. The pair to keep agreeing by hand is the migration SQL and Diesel's `schema.rs` mirror of it — Diesel checks queries against the file, Postgres runs the files, and neither checks the other.

   </details>

## Practice
<!-- bite: d04e2e3c-7111-4649-b602-a9532e4706c1 -->

1. Run the menu walk against `DieselMenuStore` and watch the SQL once (Postgres statement logging or sqlx's log on the bb8 pool's connections). Write next to each statement what the sqlx store sent for the same job.
2. Do step 5's rename experiment in a throwaway database, record the compile + runtime behaviour, and restore the column name.
3. Add `created_at` handling the Diesel way instead: keep it out of `DishRow` (a schema with the column, a row without it, selecting explicit columns) — or keep it in, as here, and record which shape your version of Diesel accepts.

**Done when** the menu runs on Diesel behind the unchanged trait with identical answers (409 included), the schema-file-versus-database difference has been demonstrated once in a throwaway database, migration ownership is still one sentence (sqlx), and the connection budget names both pools.

## Before moving on
<!-- bite: 570ddfe4-2a42-408e-bd7c-ec3ea959ced9 -->

Diesel carries the menu too. The last plate is the real examination: a guarded decrement in async Diesel, the price guarantee at risk, the join to the kitchen's orders, and the same escape hatch in Diesel spelling (`sql_query` with binds).

**Next:** [[backend/frameworks/axum/02-the-core-backend/014d-diesel-2-orders-joins-and-raw-sql|Optional 014d: Diesel 2]]. **Next (main track, anytime):** [[backend/frameworks/axum/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]].

## Related
<!-- bite: 5d5113a0-a4f9-47d2-ab29-58324901632f -->

- [[backend/frameworks/axum/02-the-core-backend/014-do-you-need-an-orm|Do You Need an ORM?]]: the spectrum, and where Diesel sits on it
- [[backend/frameworks/axum/02-the-core-backend/014a-seaorm-1-the-menu-store|SeaORM 1]]: the same trait swap from the ORM side — compare the two boundaries
- [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]]: sqlx checking against the live database, the opposite bargain
- [[backend/frameworks/express/02-the-core-backend/014c-drizzle-1-the-menu-repository|Drizzle 1 in Express]]: the SQL-shaped-builder detour in TypeScript

## About this lesson
<!-- bite: 5ea50745-a15a-4781-9fc2-90bc0ae47cd1 -->

- **Not run yet:** written on 2026-12-12 without executing code (snippets checked against the Diesel 2.4 getting-started guide and the diesel-async 0.10 docs — `returning`/`as_returning`, bb8 pool, `optional()` — not compiled here; the `DatabaseError` bridge in step 3 is the first thing a live run should confirm). Listed with the live checks for this batch; follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line.
- **Level:** Intermediate, optional. Optional lesson 014c in [[backend/frameworks/axum/index|Axum]], after [[backend/frameworks/axum/02-the-core-backend/014-do-you-need-an-orm|Do You Need an ORM?]] (the SeaORM detour 014a–014b may be taken first, in any order); the main track continues at 015 with the sqlx stores. Written for diesel 2.4 (features `postgres`, `chrono`), diesel-async 0.10 (features `postgres`, `bb8`), sqlx 0.9 and PostgreSQL 18; check your installed versions against their docs if a name has moved.
