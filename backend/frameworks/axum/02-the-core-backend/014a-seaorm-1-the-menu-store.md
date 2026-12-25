---
id: 17c89297-04c1-4915-b3ad-2fcdb1d40d83
---

# Optional 014a: SeaORM 1 — The Menu Store

**The SeaORM menu store is the menu's `MenuStore` rebuilt on SeaORM: entity calls in place of hand-written `query_as!` queries, behind the same async trait.**

## Before you start
<!-- bite: c31c6627-dc54-4c12-952a-13b770efbfff -->

You should have [[backend/frameworks/axum/02-the-core-backend/014-do-you-need-an-orm|Do You Need an ORM?]] done: the spectrum, the signals, and your audit of the sqlx stores. The main track continues at 015 with sqlx either way — this detour changes nothing above the stores.

After this lesson you will be able to:

1. Describe a table as a SeaORM entity by hand, and say what `sea-orm-cli` would generate instead.
2. Run the menu store on SeaORM behind the unchanged `MenuStore` trait, mapping entity models to domain `Dish` at the boundary.
3. Say where SeaORM's errors are converted back into `StoreError`, and why the service's foreign-key answer survives the swap.
4. Read the generated SQL in the query log, and say what the connection budget becomes while two pools run side by side.

## What the SeaORM menu store is
<!-- bite: d268a8f8-ddbc-47ea-9de9-747f16923801 -->

The menu runs on hand-written sqlx. Can SeaORM carry the same `MenuStore` trait without the service noticing? This lesson builds it and swaps one line in `main`. [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] gave the menu a `PgMenuStore`: a pool clone, five `query_as!` queries, a row-mapping bargain with the compiler. SeaORM replaces the inside of that store — the pool becomes a `DatabaseConnection` (a sqlx pool SeaORM owns), the queries become entity calls, and the mapping becomes `to_dish` — behind the same async `MenuStore` trait from [[backend/frameworks/axum/02-the-core-backend/006-state-and-dependency-injection|State and Dependency Injection]]. The service, handlers and their tests should not be able to tell. That is the claim this detour exists to prove, twice.

SeaORM 2.0 is the version written against here: `Database::connect` underneath still creates a sqlx pool, entities come in the classic expanded format below (`Model`, `Column`, `Relation`, `ActiveModel`) or the newer `#[sea_orm::model]` compact form that generates the same traits, and queries run async on Tokio.

## Where we stopped
<!-- bite: 45907a4f-9940-4f6b-8025-fbafa4181a59 -->

`main` builds `PgMenuStore` and `PgOrderStore` on one cloned `PgPool` (10 connections, 3-second acquire timeout), runs `sqlx::migrate!()` at start-up, and the menu walk — create, patch, delete-with-orders as a 409 — passes against real Postgres.

## Terms used in this lesson
<!-- bite: 93293e81-2c5d-406e-b45f-7d422aa86b47 -->

1. **Entity**: This is SeaORM's description of the `dishes` table: a `Model` (one row as a struct), a `Column` enum (one variant per column it knows), and a `Relation` enum (empty here; orders join in 014b).
2. **ActiveModel**: This is one row you are about to insert or change. Each field is `Set(value)` — "write this" — or `NotSet` — "leave it alone". An update built from an untouched model therefore only writes what you set.
3. **DatabaseConnection**: This is SeaORM's handle on the database. Underneath, SeaORM creates and owns a sqlx pool for it, sized through `ConnectOptions` — which is why this detour, while it runs beside the sqlx stores, is a *second* pool.
4. **Boundary mapping**: This is `to_dish`, converting an entity `Model` into the domain `Dish` inside the store, so no SeaORM type ever reaches a service.

## Step 1: install, with the query log on
<!-- bite: 36bd87e7-4b42-4993-bb1c-87b88ad6c5fa -->

```bash
cargo add sea-orm --features sqlx-postgres,runtime-tokio-rustls,macros,debug-print
```

1. **`sqlx-postgres`** picks the driver: SeaORM's `DatabaseConnection` wraps a sqlx pool, as the connection docs put it. (MySQL and SQLite drivers are sibling features — the other-databases question, not this lesson's.)
2. **`runtime-tokio-rustls`** wires it to Tokio with rustls TLS. The sibling is `runtime-tokio-native-tls` if your system prefers OpenSSL.
3. **`macros`** gives the derive macros (`DeriveEntityModel` and friends).
4. **`debug-print`** makes SeaORM log every generated SQL statement through `tracing`, with values filled in for readability. That last part is why it is a development feature: a log line showing `WHERE name = 'Ada...'` is personal data in your logs. Turn it on to learn, count with it in 014b, and take it off (or filter it out) before anything real runs.

## Step 2: the entity, written by hand
<!-- bite: a8ac4a79-3194-4bd8-a200-bb68292bfba8 -->

`src/menu/entity.rs`, declared as `pub mod entity;` in `src/menu/mod.rs`:

```rust
//! The dishes table as SeaORM sees it. Hand-written from migrations 0001;
//! sea-orm-cli could generate this from the live database (Practice).
use sea_orm::entity::prelude::*;

#[derive(Clone, Debug, PartialEq, Eq, DeriveEntityModel)]
#[sea_orm(table_name = "dishes")]
pub struct Model {
    #[sea_orm(primary_key)]
    pub id: i64,
    pub name: String,
    pub price_naira: i64,
    pub available: bool,
    pub special: bool,
    pub portions_left: i32,
}

#[derive(Copy, Clone, Debug, EnumIter, DeriveRelation)]
pub enum Relation {}

impl ActiveModelBehavior for ActiveModel {}
```

Read it as a list of decisions:

1. **One field per column the app uses.** `created_at` is deliberately absent: nothing reads it (the domain `Dish` never had it either), inserts get it from the table's `DEFAULT now()`, and a narrower entity selects fewer columns. A generated entity would include it; including or excluding it is your choice, made here on purpose.
2. **`#[sea_orm(primary_key)]`** on `id` is how `find_by_id` and `delete_by_id` below know the key. Auto-increment is implied for a primary key.
3. **`Relation` is empty** — for now. Menu knows nothing about orders in this lesson; 014b adds the relation from the orders side.
4. **`impl ActiveModelBehavior for ActiveModel {}`** must stay even when empty. It is the hook for before/after-save logic you do not need today.

The migrations stay exactly where they were: sqlx's files in `migrations/`, run by `sqlx::migrate!()` in `main`. SeaORM's own migration tool (`sea-orm-migration`) is a different owner for the same tables; adopting it is a decision for a codebase that starts on SeaORM, not a side effect of a detour. One owner, said out loud: **sqlx's runner owns this schema in Mama Put**, in this detour and on the main track.

## Step 3: one error conversion, in `db.rs`
<!-- bite: 525b533d-30da-486d-8a6c-c7d684e0462e -->

The store trait returns `StoreError`, which wraps `sqlx::Error`. SeaORM returns its own `DbErr`. So the detour adds one conversion next to the pool code in `src/db.rs` — detour scaffolding, thrown away with the detour:

```rust
/// Detour only (014a–014d): let a SeaORM call fail as a StoreError, so services
/// keep seeing one error type. A SeaORM SqlxError unwraps to the sqlx error
/// inside it, which is what makes is_foreign_key_violation keep working.
impl From<sea_orm::DbErr> for StoreError {
    fn from(err: sea_orm::DbErr) -> Self {
        match err {
            sea_orm::DbErr::SqlxError(e) => StoreError(e),
            other => StoreError(sqlx::Error::Configuration(
                format!("seaorm query failed: {other}").into(),
            )),
        }
    }
}
```

Why this shape matters: [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] taught `MenuService::remove` to recognise a foreign-key refusal (`is_foreign_key_violation`, a Postgres `23503` inside a sqlx error) and turn it into `HasOrders`, the 409. SeaORM's error carries that same sqlx error inside `DbErr::SqlxError`, so unwrapping it here means the service's rule fires unchanged. Miss this conversion and the detour silently downgrades a 409 to a 500.

## Step 4: the menu store, made by SeaORM
<!-- bite: cb9f3e64-c6db-4acf-867c-18f2c00c6f0a -->

`src/menu/seaorm_store.rs` (declared as `pub mod seaorm_store;` in `src/menu/mod.rs`, beside `pub mod entity;` from step 2):

```rust
//! Dishes kept in PostgreSQL through SeaORM (optional detour, 014a).
use async_trait::async_trait;
use sea_orm::{
    ActiveModelTrait, ColumnTrait, EntityTrait, QueryOrder, Set,
};
use sea_orm::entity::prelude::ModelTrait;

use super::entity;
use super::model::{Dish, DishChanges, NewDish};
use super::store::MenuStore;
use crate::db::StoreError;

pub(crate) fn to_dish(row: entity::Model) -> Dish {
    Dish {
        id: row.id,
        name: row.name,
        price_naira: row.price_naira,
        available: row.available,
        special: row.special,
        portions_left: row.portions_left,
    }
}

pub struct SeaMenuStore {
    db: sea_orm::DatabaseConnection,
}

impl SeaMenuStore {
    pub fn new(db: sea_orm::DatabaseConnection) -> Self {
        SeaMenuStore { db }
    }
}

#[async_trait]
impl MenuStore for SeaMenuStore {
    async fn list(&self) -> Result<Vec<Dish>, StoreError> {
        let rows = entity::Entity::find()
            .order_by_asc(entity::Column::Id)
            .all(&self.db)
            .await?;
        Ok(rows.into_iter().map(to_dish).collect())
    }

    async fn find(&self, id: i64) -> Result<Option<Dish>, StoreError> {
        let row = entity::Entity::find_by_id(id).one(&self.db).await?;
        Ok(row.map(to_dish))
    }

    async fn add(&self, new: NewDish) -> Result<Dish, StoreError> {
        let active = entity::ActiveModel {
            name: Set(new.name),
            price_naira: Set(new.price_naira),
            available: Set(new.available),
            special: Set(new.special),
            portions_left: Set(new.portions_left),
            ..Default::default()
        };
        let row = active.insert(&self.db).await?;
        Ok(to_dish(row))
    }

    async fn change(&self, id: i64, changes: DishChanges) -> Result<Option<Dish>, StoreError> {
        let found = entity::Entity::find_by_id(id).one(&self.db).await?;
        let Some(row) = found else { return Ok(None) };
        let mut active: entity::ActiveModel = row.into();
        if let Some(name) = changes.name { active.name = Set(name); }
        if let Some(price) = changes.price_naira { active.price_naira = Set(price); }
        if let Some(available) = changes.available { active.available = Set(available); }
        if let Some(special) = changes.special { active.special = Set(special); }
        if let Some(portions) = changes.portions_left { active.portions_left = Set(portions); }
        let row = active.update(&self.db).await?;
        Ok(Some(to_dish(row)))
    }

    async fn remove(&self, id: i64) -> Result<bool, StoreError> {
        let result = entity::Entity::delete_by_id(id).exec(&self.db).await?;
        Ok(result.rows_affected == 1)
    }
}
```

Three things to see clearly:

1. **The `Option` fields do the PATCH work.** A `DishChanges` field that was not sent is `None`, the `if let` skips it, and the field stays `NotSet` in the `ActiveModel` — so the generated `UPDATE` does not mention that column at all. That replaces [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|lesson 012]]'s `COALESCE` statement, and it has no zero-value trap: `available: false` *was* sent (it is `Some(false)`), so it is `Set(false)` and sticks.
2. **Insert returns a fresh model.** `active.insert(&db).await?` hands back the row as the database holds it — generated `id` included. `..Default::default()` leaves `id` as `NotSet`, which is what lets Postgres generate it.
3. **`change` reads, then writes — two statements.** [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|Lesson 012]]'s `COALESCE` did a patch in one. Read-modify-write is fine for a menu edit (the service already re-reads to decide errors), but it is a real difference to notice: the ORM's everyday shape is find-modify-save (`Model` into `ActiveModel`, set fields, `update`), and every shortcut away from it is a choice you should be able to defend. The race-critical writes never take this shape — that is 014b's whole point.

## Seeing the shape of it
<!-- bite: 640d5ef4-c384-4bb5-8514-a50b44093794 -->

![SeaORM at the menu boundary: the dish entity Model maps field for field onto the domain Dish in to_dish, so no SeaORM type crosses into the service; an insert builds an ActiveModel with Set on the fields it fills and NotSet elsewhere, and gets a fresh Model back](../../../images/ax-seaorm-menu.svg)

## Step 5: connect it, swap one line, watch the log
<!-- bite: a167659e-e55a-4b0c-a167-a87276ae5bdc -->

In `src/db.rs`, beside `connect`:

```rust
/// Detour only (014a): SeaORM's connection, on its own sqlx pool.
pub async fn connect_seaorm(database_url: &str) -> Result<sea_orm::DatabaseConnection, StoreError> {
    let mut opt = sea_orm::ConnectOptions::new(database_url.to_owned());
    opt.max_connections(10)
        .acquire_timeout(std::time::Duration::from_secs(3))
        .sqlx_logging(false); // debug-print is doing the logging in this detour
    let db = sea_orm::Database::connect(opt).await?;
    Ok(db)
}
```

**Count the pools while you read that.** `connect` (sqlx, [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|lesson 012]]) opens 10 connections; this opens 10 more inside SeaORM's `DatabaseConnection`. While the detour runs beside the sqlx orders store, Mama Put holds 20 — fine against Postgres's roughly 100 for the whole database, and exactly the kind of arithmetic the pool lesson trained you to do before, say, five copies of the app each run both detours against production.

In `main.rs`, the composition root gains the second connection and swaps the menu line:

```rust
let pool = db::connect(&database_url).await?;
sqlx::migrate!().run(&pool).await?;
let sea_db = db::connect_seaorm(&database_url).await?;
let menu = MenuService::new(Arc::new(SeaMenuStore::new(sea_db)));
let orders = OrderService::new(Arc::new(PgOrderStore::new(pool)), menu.clone(), Clock::system())?;
```

To watch the generated SQL, run with SeaORM's log included for the detour — change the tracing filter in `main` while you learn:

```rust
tracing_subscriber::fmt().with_env_filter("mama_put=info,sea_orm=debug,tower_http=info").init();
```

Then run the menu walk from [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] again: create a dish, patch only its price, patch `available` to `false`, try to delete a dish with orders. Same answers as sqlx gave — including the 409 — and a log full of the SQL SeaORM sent, values filled in. That log is the point of `debug-print`: never learn an ORM with its eyes closed.

## The Rust in this lesson
<!-- bite: 841b1f5d-b477-4d83-9304-cf6ecf98540b -->

1. **`DeriveEntityModel`, `DeriveRelation`, `EnumIter`**: derives that generate the `Entity`, `Model`, `Column` and `PrimaryKey` types from one struct, and the relation machinery from one enum.
2. **`ActiveModel` with `Set(value)` / `NotSet`**: "write this" versus "leave it alone", per field — the unit of an insert or update.
3. **`find_by_id(id).one(&db)`, `find().order_by_asc(...).all(&db)`, `delete_by_id(id).exec(&db)`**: the query methods return builders; `one`/`all`/`exec` run them.
4. **`active.insert(&db).await?` returns a fresh `Model`; `row.into()` turns a `Model` into its `ActiveModel`**: find-modify-save, in types.
5. **`ConnectOptions`**: SeaORM's pool settings (`max_connections`, `acquire_timeout`, `sqlx_logging`) before `Database::connect` consumes them.
6. **`impl From<sea_orm::DbErr> for StoreError`**: one conversion at the store boundary, so services keep one error type — and the foreign-key rule in `MenuService::remove` survives.

## Your project so far
<!-- bite: 14773492-e9d1-431d-8d4b-7a95cd61799d -->

```text
mama-put/
├── Cargo.toml             ← + sea-orm (sqlx-postgres, runtime-tokio-rustls, macros, debug-print)
├── migrations/            ← unchanged, still sqlx's (0001, 0002, 0003)
└── src/
    ├── db.rs              ← + connect_seaorm (second pool, 10 connections); From<DbErr> for StoreError
    ├── main.rs            ← SeaMenuStore for the menu; PgOrderStore still on sqlx; tracing filter + sea_orm=debug (detour)
    └── menu/
        ├── entity.rs      ← NEW: the dishes entity, by hand (no created_at, empty Relation for now)
        ├── seaorm_store.rs← NEW: SeaMenuStore behind the MenuStore trait; to_dish at the boundary
        └── ...            ← services, handlers, orders store: untouched
```

## Common mistakes
<!-- bite: d0421fe0-176c-4e3e-80eb-fd570674d3c4 -->

1. **Letting `entity::Model` leak past the store.** If a service can see `price_naira` as an entity field type or hold an `ActiveModel`, the trait stopped protecting you. `to_dish` maps at the boundary; nothing SeaORM-shaped crosses it.
2. **Leaving `debug-print` on outside development.** It fills parameter values into the SQL it logs — readable, and personal data in your log lines. Development and counting only.
3. **Forgetting the second pool in the budget.** Ten sqlx + ten SeaORM connections per copy is twenty; two lessons ago that arithmetic was the whole point.
4. **Expecting SeaORM to own migrations because it can.** It can also generate entities from the live database. Neither happens by importing the crate: sqlx's runner still owns this schema until somebody decides, in writing, otherwise.
5. **Treating find-modify-save as free.** `change` above is two round trips where `COALESCE` was one. For a menu edit, fine; notice it, because 014b is where that shape would lose a race.

## Check your understanding
<!-- bite: 7d186cb5-ef7d-4eca-8722-724d4fe9d56f -->

Try each one before you open the answer.

1. <!-- q: mcq id="b17b1e98" -->
   In the SeaORM `change` above, a PATCH sends only `{"priceNaira":1800}`. What does the generated `UPDATE` set?

   - [ ] Every column, with the other values re-sent as they were read
   - [x] Only `price_naira` — the other fields stay `NotSet` and are not mentioned
   - [ ] Every column, with unsent fields written as their zero values
   - [ ] Nothing: an `ActiveModel` built from a model cannot update

   <details><summary>Answer</summary>

   Only `price_naira`. `row.into()` makes an `ActiveModel` with every field `NotSet`; the `if let Some(...)` blocks `Set` only the fields that were sent, and `update` writes only the `Set` ones. `available: false` would still stick, because a sent `false` is `Some(false)`.

   </details>

2. <!-- q: open id="61fbf9cb" -->
   Why does `MenuService::remove` still answer 409 `dish-has-orders` on the SeaORM store, when the code never changed?

   <details><summary>Answer</summary>

   The foreign-key refusal (`23503`) arrives inside SeaORM's `DbErr::SqlxError`, carrying the same sqlx error the sqlx store produced. The `From<DbErr> for StoreError` conversion in `db.rs` unwraps it back into `StoreError`, so `is_foreign_key_violation()` still recognises it and the service still turns it into `HasOrders`.

   </details>

3. <!-- q: mcq id="18bae3af" -->
   The `dishes` entity has no `created_at` field, yet inserts work. Why?

   - [ ] SeaORM refuses entities that omit a column, so this cannot compile
   - [x] The entity only describes the columns the app uses; the column's `DEFAULT now()` fills it, and nothing reads it back
   - [ ] `cargo sqlx prepare` adds the missing field at build time
   - [ ] Postgres ignores columns no entity mentions and sets them to NULL

   <details><summary>Answer</summary>

   The third choice with the reason fixed: the table's `DEFAULT now()` stamps the row, and since no query selects `created_at` (the domain `Dish` never had it), the entity can honestly omit it. `sea-orm-cli` generation would include it; omitting it by hand is a deliberate, visible choice.

   </details>

4. <!-- q: open id="70d14b8b" -->
   During the detour, `main` holds two pools of 10 connections. A teammate proposes five copies of the app in production *during the detour*. Do the arithmetic and say what you would check first.

   <details><summary>Answer</summary>

   Five copies × 20 connections (10 sqlx + 10 inside SeaORM's `DatabaseConnection`) = 100 — Postgres's roughly-100 default for the whole database, before workers, migrations or admin tools borrow any. First check `max_connections` on the server and the real per-copy usage; the detour's two pools are a learning convenience, not a production shape.

   </details>

5. <!-- q: gap id="f3e3c23f" answers="Set|NotSet" -->
   In an `ActiveModel`, a field holding ___ means "write this value", and `NotSet` means "leave the column alone".

   <details><summary>Answer</summary>

   `Set(value)`. Inserts `Set` the fields they fill and leave the rest `NotSet` (the generated `id` included); updates from a found model start all `NotSet` and `Set` only what changed.

   </details>

## Practice
<!-- bite: e5d814a0-716e-47db-ba68-54f115ee9e2c -->

1. Run the full menu walk against `SeaMenuStore` with the query log on: create, patch price only, patch `available:false`, delete a dish with orders (expect the same 409), delete a dish without (expect it gone). Read every SQL statement SeaORM sent and write next to each what the sqlx store sent for the same job.
2. Turn `debug-print` off in the log (filter `sea_orm` out) and then on again, and note exactly which log lines carry customer data when it is on.
3. Generate the entities with `sea-orm-cli` against your migrated database into a scratch folder. Diff against the hand-written `entity.rs`: what did it include that you omitted, and what did it name differently?

**Done when** the menu runs on SeaORM behind the unchanged `MenuStore` trait with identical answers (including the 409), `to_dish` is the only place entity types are converted, the query log has been read statement by statement, and you can say which pool owns your connections and who owns your migrations.

## Before moving on
<!-- bite: 8ee7f714-d015-45f9-a38c-0cb2b7336050 -->

The menu is SeaORM's now, orders still sqlx's — a mixed kitchen, deliberately. The hard half is still ahead: can SeaORM carry the last plate? That means a guarded decrement inside a transaction, the price guarantee from [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] put at risk and then restored with raw SQL, orders loaded with their dishes without an N+1, and the migration-ownership decision written down.

**Next:** [[backend/frameworks/axum/02-the-core-backend/014b-seaorm-2-orders-relations-and-raw-sql|Optional 014b: SeaORM 2]]. **Next (main track, anytime):** [[backend/frameworks/axum/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]] — it continues from the sqlx stores, so take the detour first or come back to it after.

## Related
<!-- bite: 91b1c6f5-1562-47af-9256-0226372b6d7d -->

- [[backend/frameworks/axum/02-the-core-backend/014-do-you-need-an-orm|Do You Need an ORM?]]: the spectrum this detour is built on
- [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]]: the sqlx store and `COALESCE` patch this one replaces, inside the trait
- [[backend/frameworks/express/02-the-core-backend/014a-prisma-1-the-menu-repository|Prisma 1 in Express]]: the same swap, in TypeScript
- [[backend/frameworks/net-http/02-the-core-backend/014a-gorm-1-the-menu-store|GORM 1 in net/http]]: the same swap, in Go

## About this lesson
<!-- bite: c2c8b4d4-fa5b-4c97-947e-221d27de8d4e -->

- **Not run yet:** written on 2026-12-12 without executing code (illustrative snippets checked against the SeaORM 2.0.4 docs, not compiled here). Listed with the live checks for this batch; follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line.
- **Level:** Intermediate, optional. Optional lesson 014a in [[backend/frameworks/axum/index|Axum]], after [[backend/frameworks/axum/02-the-core-backend/014-do-you-need-an-orm|Do You Need an ORM?]]; the main track continues at 015 with the sqlx stores. Written for Rust 1.85 or later, Axum 0.8, sqlx 0.9, PostgreSQL 18, and sea-orm 2.0 (features `sqlx-postgres`, `runtime-tokio-rustls`, `macros`, `debug-print`); check your installed version against its docs if a name has moved.
