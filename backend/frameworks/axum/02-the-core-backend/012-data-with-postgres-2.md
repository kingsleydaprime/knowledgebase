---
id: e7fdc99d-fb3f-4412-bc81-2d8b53cf3d38
---

# Data with PostgreSQL 2: The Pool and a Real Repository

**This lesson carries on from [[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1: Tables and Migrations]].**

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

Why **`#[async_trait]`**? Rust lets you write `async fn` in a trait without it. But then the trait isn't **dyn compatible**, the problem from lesson 5 again. Each `async fn` returns its own hidden future type, different for every implementation, and a vtable can't hold "a different return type per type". `MenuService` holds `Arc<dyn MenuStore>`, so it needs `dyn`.

`#[async_trait]` rewrites each `async fn` to return one type for everyone: `Pin<Box<dyn Future<Output = ...> + Send>>`, "a boxed future". One heap allocation per call, a few nanoseconds, next to a database round trip of a millisecond. Put it on the trait and on every `impl` of it.

Every method now returns a `Result`, because every trip to the database can fail. Notice what *isn't* an error: "no such dish" is `Ok(None)`. The store's job is to say what's there; deciding that a missing dish is a problem is the service's.

The memory stores from lesson 5 are gone. They can't do what Postgres does in step 6 (a guarded update across every copy of the app), and step 9 shows that tests can use a real database just as easily.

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

It's the database's own error, at the line of the query. That's the deal sqlx offers: **building needs a database.** On your laptop, that's the container. For CI, where there may not be one, `cargo sqlx prepare` saves every query's checked description into a `.sqlx/` folder you commit, and builds use that instead (lesson 39 sets it up).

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

With `$1`, that can't happen. The SQL goes to Postgres first, with a hole in it, and the value is sent separately, as data. However many quotes it has, it's only ever compared as a name. `query!` and `query_as!` make it hard to do anything else: the SQL must be a fixed string written in your code, so there's nowhere to paste a customer's text. (Lesson 9 builds SQL whose shape changes with the request, and still never pastes a value into it.)

**Next:** [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3: The Last Plate]].

## About this lesson
<!-- bite: 138959eb-daaa-4431-8aa7-8df44ebfbedb -->

Part 2 of 3 of the old lesson *Data with PostgreSQL*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3: The Last Plate]] until it is brought to the standard.
