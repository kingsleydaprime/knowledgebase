---
id: e7fdc99d-fb3f-4412-bc81-2d8b53cf3d38
---

# Data with PostgreSQL 2: The Pool and a Real Repository

Part 1 made the tables, but the app still runs on memory stores, and its store traits are synchronous. So how does Rust ask Postgres questions the compiler checks against the real schema — and how do those questions stay `dyn`, as [[backend/frameworks/axum/02-the-core-backend/006-state-and-dependency-injection|State and Dependency Injection]] set them up?

## Before you start
<!-- bite: 0fdb730c-7060-435e-a159-fb5d4baa7d15 -->

You should have:

1. Finished [[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1: Tables and Migrations]], so Postgres is running from the container, `DATABASE_URL` is in `.env`, and migrations `0001`–`0002` have run.
2. Met `Arc<dyn Trait>` and the "not dyn compatible" error in [[backend/frameworks/axum/02-the-core-backend/006-state-and-dependency-injection|State and Dependency Injection]]; this lesson leans on both.

After this lesson you will be able to:

1. Open a sized connection pool with an acquire timeout, and say what each number protects.
2. Make the store traits async while keeping them `dyn`, with `#[async_trait]`, and explain why plain `async fn` won't do.
3. Write queries with `query_as!` that the compiler checks against the migrated schema, values sent as bind parameters.
4. Say why pasting a value into SQL with `format!` is injection, and why `$1` stops it completely.

## What a connection pool is
<!-- bite: f3c6b055-06fe-4982-ba99-f4c30a96b6fe -->

**A connection pool is a set of open connections to the database that requests borrow and give back.** Opening a connection is slow, so a pool opens a few ahead of time and reuses them; every query borrows one, runs, and hands it back.

This is part 2 of 3 on data. Here we build the pool, make the menu store async and Postgres-backed with compiler-checked queries, and meet bind parameters. The guarded update for the last plate, the transaction that holds it, and the database tests are in [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]].

## Where we stopped
<!-- bite: 127992cc-03bd-49e3-a73f-459427a6b5a6 -->

The database has the tables and Mama's three dishes, and nothing in Rust knows they exist. The memory stores from [[backend/frameworks/axum/02-the-core-backend/006-state-and-dependency-injection|State and Dependency Injection]] are still what `main` builds, their trait methods return dishes directly, and a dish's `id` is still a `u64` where Postgres says `bigint`.

## Terms used in this lesson
<!-- bite: 14281d96-082b-435e-ab9d-939efeb5cf02 -->

1. **Connection pool**: This is a set of open connections to the database that requests borrow and give back. Opening a connection is slow, so a pool opens a few and reuses them.
2. **Bind parameter**: This is a marker in SQL, like `$1`, where a value goes. The value is sent separately from the SQL, so it can never be read as SQL.
3. **SQL injection**: This is an attack where someone sends text that becomes part of your SQL, so they can read or change data they shouldn't. Bind parameters stop it completely.
4. **Compile-time checked query**: This is a query that sqlx sends to your database while compiling, to ask "is this valid, and what types come back?". If the answer is no, the program doesn't build.

## Step 3: the pool, and one error for every store
<!-- bite: 4990a5f4-86f4-42b9-9a4b-ac6b2557b03d -->

A new module, `src/db.rs`, and `pub mod db;` in `lib.rs`:

```rust
//! The connection pool, and the one error type every Postgres store returns.

use std::time::Duration;

use sqlx::{PgPool, postgres::PgPoolOptions};

/// Opens a pool of connections. Call once, in `main`.
pub async fn connect(database_url: &str) -> Result<PgPool, sqlx::Error> {
    PgPoolOptions::new()
        .max_connections(10)
        .acquire_timeout(Duration::from_secs(3))
        .connect(database_url)
        .await
}

/// A store couldn't do its job: the database was down, a query failed, a constraint said no.
#[derive(Debug, thiserror::Error)]
#[error(transparent)]
pub struct StoreError(#[from] sqlx::Error);

impl StoreError {
    /// True when Postgres refused because a foreign key still points at the row.
    pub fn is_foreign_key_violation(&self) -> bool {
        matches!(&self.0, sqlx::Error::Database(e) if e.is_foreign_key_violation())
    }
}
```

1. **`PgPool`** is the pool. It's cheap to clone (an `Arc` inside), so every store gets its own clone of the same pool.
2. **`max_connections(10)`**: at most ten open connections from this copy of the app. Postgres allows about 100 in total by default, and every copy of the app, every worker and every admin tool shares them. Ten copies of the app with the default of ten each is already the whole database.
3. **`acquire_timeout(3s)`**: if all ten are busy and none is given back within three seconds, give up with an error instead of waiting forever. A request that waits forever holds memory, a socket and a customer's patience.
4. **`StoreError`** wraps `sqlx::Error`, so the services can say "the store failed" without naming sqlx. **`#[error(transparent)]`** means "print the error inside, as it is", and **`#[from]`** writes `From<sqlx::Error>`, so `?` in a store converts for us.
5. **`is_foreign_key_violation`** looks inside: is it an error *from the database* (`sqlx::Error::Database`), and is it the one where a foreign key said no? `matches!(value, pattern if condition)` is `true` if the value fits the pattern and the condition holds.

## Step 4: async store traits
<!-- bite: 7f0f9904-d5a1-4240-aebf-ecf93d0dbce4 -->

Every database call waits on the network, so every store method becomes `async`. Here's the menu's trait, in `src/menu/store.rs`:

```rust
/// What the menu needs from wherever dishes are kept.
#[async_trait]
pub trait MenuStore: Send + Sync {
    async fn list(&self) -> Result<Vec<Dish>, StoreError>;
    async fn find(&self, id: i64) -> Result<Option<Dish>, StoreError>;
    async fn add(&self, new: NewDish) -> Result<Dish, StoreError>;
    async fn change(&self, id: i64, changes: DishChanges) -> Result<Option<Dish>, StoreError>;
    /// `false` if there was no such dish.
    async fn remove(&self, id: i64) -> Result<bool, StoreError>;
}
```

Why **`#[async_trait]`**? Rust lets you write `async fn` in a trait without it. But then the trait isn't **dyn compatible**, the problem from [[backend/frameworks/axum/02-the-core-backend/006-state-and-dependency-injection|State and Dependency Injection]] again. Each `async fn` returns its own hidden future type, different for every implementation, and a vtable can't hold "a different return type per type". `MenuService` holds `Arc<dyn MenuStore>`, so it needs `dyn`.

`#[async_trait]` rewrites each `async fn` to return one type for everyone: `Pin<Box<dyn Future<Output = ...> + Send>>`, "a boxed future". One heap allocation per call, a few nanoseconds, next to a database round trip of a millisecond. Put it on the trait and on every `impl` of it.

Every method now returns a `Result`, because every trip to the database can fail. Notice what *isn't* an error: "no such dish" is `Ok(None)`. The store's job is to say what's there; deciding that a missing dish is a problem is the service's.

The memory stores from [[backend/frameworks/axum/02-the-core-backend/006-state-and-dependency-injection|State and Dependency Injection]] are gone. They can't do what Postgres does in step 6 of [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] (a guarded update across every copy of the app), and step 9 there shows that tests can use a real database just as easily.

## Step 5: the menu store, with checked queries
<!-- bite: 4c4385ab-4d28-4aec-98c4-51b19c9953a4 -->

The rest of `src/menu/store.rs`:

```rust
/// Dishes kept in PostgreSQL.
pub struct PgMenuStore {
    pool: PgPool,
}

impl PgMenuStore {
    pub fn new(pool: PgPool) -> Self {
        PgMenuStore { pool }
    }
}

#[async_trait]
impl MenuStore for PgMenuStore {
    async fn list(&self) -> Result<Vec<Dish>, StoreError> {
        let dishes = sqlx::query_as!(
            Dish,
            "SELECT id, name, price_naira, available, special, portions_left FROM dishes ORDER BY id"
        )
        .fetch_all(&self.pool)
        .await?;
        Ok(dishes)
    }

    async fn find(&self, id: i64) -> Result<Option<Dish>, StoreError> {
        let dish = sqlx::query_as!(
            Dish,
            "SELECT id, name, price_naira, available, special, portions_left FROM dishes WHERE id = $1",
            id
        )
        .fetch_optional(&self.pool)
        .await?;
        Ok(dish)
    }
```

**`sqlx::query_as!(Dish, "SELECT ...", id)`** does three things, and two of them happen while compiling:

1. **At compile time, it sends the SQL to the database** named by `DATABASE_URL` and asks Postgres to check it, without running it. A misspelt column or table is a compile error.
2. **At compile time, it checks the types.** Postgres says the query returns a `bigint`, a `text`, and so on; sqlx checks each matches the field of the same name in `Dish` (`i64`, `String`). Change `price_naira` to `i32` in `Dish` and it won't build. It checks the arguments too: `$1` is compared with a `bigint`, so `id` must be an `i64`.
3. **At run time**, it sends the query with `id` as a **bind parameter**, and builds a `Dish` from each row.

Then **`.fetch_all`** for every row, **`.fetch_optional`** for zero or one (`Option<Dish>`), **`.fetch_one`** for exactly one (an error if there's none).

## Seeing a checked query
<!-- bite: 2d8411b6-578f-440c-b1c2-21b055f8e0f7 -->

Here is the bargain sqlx offers, drawn:

![query_as! sends the SQL to the real database at compile time and checks the tables, column types against the struct and argument types; at run time the $1 value travels as data, so a hostile name is compared as data and can never become SQL; with no migrated table the build itself fails](../../../images/ax-checked-query.svg)

Here's what the compiler says if you build before running the migrations:

```text
error: error returned from database: relation "dishes" does not exist
  --> src/menu/store.rs:32:22
   |
32 |           let dishes = sqlx::query_as!(
   |  ______________________^
33 | |             Dish,
34 | |             "SELECT id, name, price_naira, available, special, portions_left FROM dishes ORDER BY id"
35 | |         )
   | |_________^
```

It's the database's own error, at the line of the query. That's the deal sqlx offers: **building needs a database.** On your laptop, that's the container. For CI, where there may not be one, `cargo sqlx prepare` saves every query's checked description into a `.sqlx/` folder you commit, and builds use that instead ([[backend/frameworks/axum/08-production/094-ci-and-deployment-1|CI and Deployment 1]] sets it up).

Adding, changing and removing:

```rust
    async fn add(&self, new: NewDish) -> Result<Dish, StoreError> {
        let dish = sqlx::query_as!(
            Dish,
            "INSERT INTO dishes (name, price_naira, available, special, portions_left)
             VALUES ($1, $2, $3, $4, $5)
             RETURNING id, name, price_naira, available, special, portions_left",
            new.name,
            new.price_naira,
            new.available,
            new.special,
            new.portions_left
        )
        .fetch_one(&self.pool)
        .await?;
        Ok(dish)
    }

    async fn change(&self, id: i64, changes: DishChanges) -> Result<Option<Dish>, StoreError> {
        // COALESCE($2, name): "the new value if one was sent, otherwise keep the old one".
        let dish = sqlx::query_as!(
            Dish,
            "UPDATE dishes SET
                name          = COALESCE($2, name),
                price_naira   = COALESCE($3, price_naira),
                available     = COALESCE($4, available),
                special       = COALESCE($5, special),
                portions_left = COALESCE($6, portions_left)
             WHERE id = $1
             RETURNING id, name, price_naira, available, special, portions_left",
            id,
            changes.name,
            changes.price_naira,
            changes.available,
            changes.special,
            changes.portions_left
        )
        .fetch_optional(&self.pool)
        .await?;
        Ok(dish)
    }

    async fn remove(&self, id: i64) -> Result<bool, StoreError> {
        let result = sqlx::query!("DELETE FROM dishes WHERE id = $1", id).execute(&self.pool).await?;
        Ok(result.rows_affected() == 1)
    }
}
```

1. **`RETURNING ...`** gives back the row as it is after the change, so one round trip both writes and reads. The new `id` comes from Postgres.
2. **`COALESCE($2, name)`** is how `PATCH` works in one statement. `changes.name` is an `Option<String>`; sqlx sends `None` as SQL `NULL`, and `COALESCE` picks the first value that isn't `NULL`. Sent a name? Use it. Didn't? Keep the old one.
3. **`fetch_optional` on the `UPDATE`**: no row matched the `id`, so nothing came back: `None`, and the service says "not found".
4. **`query!`** (no `_as`) when there's nothing to build. `.execute` returns how many rows were touched.

The models gain the new field, `portions_left: i32`, and the ids become `i64`. `Dish` keeps all its fields; `NewDish` and `DishChanges` get a rule:

```rust
    #[serde(default)]
    #[validate(range(min = 0, max = 1000, message = "must be from 0 to 1,000"))]
    pub portions_left: i32,
```

### Why bind parameters matter: SQL injection

You might be tempted to build SQL with `format!`:

```rust
let sql = format!("SELECT * FROM dishes WHERE name = '{name}'"); // never
```

Now a customer searches for the name `x' OR '1'='1`. The SQL becomes `... WHERE name = 'x' OR '1'='1'`, which is true for every row. With `'; DROP TABLE orders; --`, worse. The customer's text became part of your program.

With `$1`, that can't happen. The SQL goes to Postgres first, with a hole in it, and the value is sent separately, as data. However many quotes it has, it's only ever compared as a name. `query!` and `query_as!` make it hard to do anything else: the SQL must be a fixed string written in your code, so there's nowhere to paste a customer's text. ([[backend/frameworks/axum/03-designing-the-api-properly/016-listing-1|Listing 1]] builds SQL whose shape changes with the request, and still never pastes a value into it.)

## The Rust in this lesson
<!-- bite: 74c956b8-838d-4391-ab74-4fcb2440fdae -->

1. **`PgPool`** and **`PgPoolOptions`**: a cheap-to-clone pool (`max_connections(10)`, an acquire timeout), cloned into every store.
2. **`#[async_trait]`** on the trait *and* every impl, and **`Pin<Box<dyn Future + Send>>`**: what it returns — one boxed future type for everyone, so the trait stays dyn compatible. One heap allocation per call, next to a millisecond round trip.
3. **`#[error(transparent)]` and `#[from]`** in thiserror: wrap another error, print it as it is, and convert into it with `?` — the `StoreError` every store returns.
4. **`matches!(value, pattern if condition)`**: `true` if the value fits the pattern and the condition holds — how `is_foreign_key_violation` looks inside the wrapped error.
5. **`sqlx::query_as!(Type, "SQL", args...)` and `query!`**: queries checked against the database while compiling, building a struct or nothing. The SQL must be a fixed string in your code — there is nowhere to paste a customer's text.
6. **`.fetch_all`, `.fetch_optional`, `.fetch_one`, `.execute`**: every row, zero or one, exactly one, or just how many rows changed (`rows_affected()`).

## Your project so far
<!-- bite: d6c9b36c-62c9-4888-b42c-b863717a8bd8 -->

```text
mama-put/
├── .env, .gitignore, migrations/, seed.sql   ← from part 1
├── Cargo.toml             ← + sqlx (runtime-tokio, postgres, macros, migrate), async-trait, dotenvy
└── src/
    ├── db.rs              ← connect (10 connections, 3 s timeout), StoreError
    ├── lib.rs             ← + pub mod db
    ├── menu/
    │   ├── model.rs       ← i64 ids, portions_left
    │   └── store.rs       ← async MenuStore; PgMenuStore with checked queries
    └── ...                ← orders store and the main wiring are next, in part 3
```

## Common mistakes
<!-- bite: 7264f2ed-71e5-452e-b432-e80314c3c988 -->

1. **Building before migrating.** sqlx can't check queries against tables that don't exist. `sqlx migrate run` first.
2. **Pasting values into SQL with `format!`.** SQL injection: a customer's text becomes part of your program. Bind parameters (`$1`), always.
3. **Forgetting `#[async_trait]` on the `impl`.** It must be on the trait *and* every implementation, or the service stops seeing a `dyn` trait.
4. **A pool without a timeout, or one sized "big to be safe".** Requests wait forever, or the database runs out of its roughly 100 connections for everyone — ten copies of the app at ten each is already the whole database.
5. **Editing a struct field's type and not expecting the build to fail.** That failure is the point: `query_as!` checked `Dish` against the real columns, and now they disagree.

## Check your understanding
<!-- bite: d0a07b22-d6b4-4c70-b6ae-96060836112f -->

Try each one before you open the answer.

1. <!-- q: open id="6821c445" -->
   What does `query_as!` check at compile time, and what does it need to be able to?

   <details><summary>Answer</summary>

   That the SQL is valid against the real schema (tables and columns exist), that the columns' types match the struct's fields, and that the arguments' types match the parameters. It needs a running database at `DATABASE_URL`, with the migrations applied, or a `.sqlx/` folder from `cargo sqlx prepare`.

   </details>

2. <!-- q: open id="85eab4b1" -->
   Why does `MenuStore` need `#[async_trait]` when Rust allows `async fn` in traits?

   <details><summary>Answer</summary>

   Because a plain `async fn` in a trait returns a different hidden future type for each implementation, which makes the trait not dyn compatible, and `MenuService` holds `Arc<dyn MenuStore>`. `#[async_trait]` makes every method return the same boxed future type.

   </details>

3. <!-- q: open id="d469323b" -->
   How does `COALESCE($2, name)` let one `UPDATE` serve every kind of `PATCH`?

   <details><summary>Answer</summary>

   Each changeable field is sent as an `Option`; `None` arrives as `NULL`, and `COALESCE` picks the first non-`NULL` value, so the column keeps its old value unless a new one was sent.

   </details>

4. <!-- q: exact id="cde80a17" answer="3 seconds|3s|3" -->
   All ten pooled connections are busy and none is handed back. How long does the eleventh borrower wait before `db::connect`'s pool gives up, and why is there a limit at all?

   <details><summary>Answer</summary>

   Three seconds (`acquire_timeout(Duration::from_secs(3))`). Without a limit a request would wait forever, holding memory, a socket and a customer's patience — and if the database is down, fast honest 500s beat a queue that only grows.

   </details>

5. <!-- q: mcq id="770365bb" -->
   A customer searches for the name `x' OR '1'='1`. With `$1` bind parameters, what does Postgres do with that text?

   - [ ] It runs it as SQL, because quotes inside a value are still quotes
   - [x] Nothing special: it is sent as data and compared as a name, so it matches no dish (and changes no SQL)
   - [ ] It refuses the search with a syntax error

   <details><summary>Answer</summary>

   It compares it as a name. The SQL went to Postgres first, with a hole in it, and the value travels separately as data — however many quotes it has, it can never become part of the query itself. That is the whole of SQL injection, stopped.

   </details>

## Practice
<!-- bite: fa45dce4-acc0-445c-8e08-2edb1aac5446 -->

1. Before building, drop the migrations (`sqlx migrate reset` on a throwaway database, or a fresh container) and run `cargo check`. Predict the exact error you’ll get, then compare. Re-run the migrations and build again.
2. Change `price_naira` in `Dish` from `i64` to `i32` and build. Read the error sqlx gives you, then put `i64` back. (This is the check working as designed; say which columns it would catch and which it wouldn't.)
3. Write the injection attempt from step 5 as a `find` by name in a test or a `psql` session using a bind parameter, and confirm it returns no dish and `dishes` is intact. Then look at what `format!` would have built, without running it.

**Done when** the pool connects (10 connections, 3 s acquire timeout), `MenuStore` is async and still usable as `Arc<dyn MenuStore>`, every menu query is a fixed string checked by the compiler against the migrated schema with values as bind parameters, a `PATCH` works through one `COALESCE` update, and the build fails honestly when the tables aren't there.

## Before moving on
<!-- bite: d37959d6-25df-452b-bfc9-9902e0e346fe -->

The menu store is real now: checked queries, a pooled connection, and traits a service can still hold as `dyn`. But nothing in `main` builds it yet, and the hard question is still open — Mama has 1 plate left and two customers order at the same moment, on possibly two copies of this app. A memory lock can't answer that. Next lesson leaves the check and the taking to Postgres, in one guarded statement inside a transaction.

**Next:** [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3: The Last Plate]]. The last plate: a guarded `UPDATE`, a transaction that rolls back on its own, and tests against fresh databases.

## Related
<!-- bite: 274f14e8-db9c-467d-bd8a-d7aa26844ad3 -->

- [[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1|Previous: Data with PostgreSQL 1: Tables and Migrations]]
- [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Next: Data with PostgreSQL 3: The Last Plate]]
- [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|The same lesson in net/http]] — pgx, placeholders, and a hand-written migration runner
- [[backend/frameworks/axum/02-the-core-backend/006-state-and-dependency-injection|State and Dependency Injection]] — the store traits this lesson fills in

## About this lesson
<!-- bite: 138959eb-daaa-4431-8aa7-8df44ebfbedb -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, picture, its own quiz and practice split from part 3, named lesson links) without running the code again.
- **Level:** Intermediate → Advanced. Lesson 12 of the [[backend/frameworks/axum/index|Axum]] subject. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8, sqlx 0.9 and PostgreSQL 18. Covers a sized `PgPool` with an acquire timeout and what the numbers protect (roughly 100 connections for the whole database), one `StoreError` for every store with `#[error(transparent)]` and `#[from]`, async store traits with `#[async_trait]` and why plain `async fn` isn't dyn compatible (a boxed future per method), compile-time checked queries with `query_as!`/`query!` and what they need to build (a migrated database, or `cargo sqlx prepare`'s saved descriptions for CI), `RETURNING` and `COALESCE` for one-statement `PATCH`, and bind parameters against SQL injection. The last plate, transactions and tests are in [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]].
- **Written:** split from the old lesson *Data with PostgreSQL* into 3 parts on 2026-12-10; this is part 2. Brought to the standard on 2026-12-12.
