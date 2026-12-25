---
id: ef13add3-49ae-41f8-b79c-e35e5b1b766d
---

# Optional 014b: SeaORM 2 — Orders, Relations and Raw SQL

**The SeaORM orders store is the orders store rebuilt on SeaORM, in place of [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s hand-written sqlx transaction.**

## Before you start
<!-- bite: f59cb973-2c4e-4e7a-930e-7d9a63e61c60 -->

You should have [[backend/frameworks/axum/02-the-core-backend/014a-seaorm-1-the-menu-store|Optional 014a: SeaORM 1]] done: the dish entity hand-written, `SeaMenuStore` behind the `MenuStore` trait, orders still on sqlx, query log readable in development.

After this lesson you will be able to:

1. Place an order in a SeaORM transaction with a guarded `update_many`, where 0 rows affected means "too late".
2. Spot the one guarantee that version loses — the price read — and restore it with raw SQL, keeping the exact statement from [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]].
3. Load orders with their dishes in one eager query, and count queries in the log to prove you have not built an N+1.
4. Say who owns migrations in this codebase, and what adopting SeaORM's migrator on an existing database would take.

## What the SeaORM orders store is
<!-- bite: 59335994-aeab-4dff-beb6-b1c5a080b348 -->

The menu runs on SeaORM; orders still run on [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s transaction. Can SeaORM carry the last plate? This lesson builds it twice. The menu store is already SeaORM's (014a), and the sqlx version from [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] carried the guarded `UPDATE`, the price read inside the transaction, the whole careful dance. It is built honestly: first the idiomatic SeaORM way (a guarded `update_many` inside `db.transaction`), then the version that keeps [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s price guarantee word for word (raw SQL `RETURNING`). Along the way: the orders entity and its relation to dishes, counted in the log, and who owns your migrations from now on.

## Where we stopped
<!-- bite: 46e884ad-830e-491c-8913-23b456e442d7 -->

`main` builds a mixed kitchen: `SeaMenuStore` for the menu on its SeaORM `DatabaseConnection`, `PgOrderStore` for orders on the cloned `PgPool`, migrations still sqlx's. The orders store still has [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s transaction: conditional `UPDATE ... RETURNING price_naira`, then the insert, all on one borrowed connection.

## Step 1: the orders entity, with its relation
<!-- bite: f30ad50c-fa06-4567-9c2d-eacfdb8ea710 -->

`src/orders/entity.rs`, declared in `src/orders/mod.rs` like the menu's:

```rust
//! The orders table as SeaORM sees it, and how it points at dishes.
use sea_orm::entity::prelude::*;
use crate::menu::entity as dish_entity;

#[derive(Clone, Debug, PartialEq, Eq, DeriveEntityModel)]
#[sea_orm(table_name = "orders")]
pub struct Model {
    #[sea_orm(primary_key)]
    pub id: i64,
    pub dish_id: i64,
    pub quantity: i32,
    pub total_naira: i64,
    pub status: String, // the text column; converted to domain Status at the boundary
}

#[derive(Copy, Clone, Debug, EnumIter, DeriveRelation)]
pub enum Relation {
    #[sea_orm(
        belongs_to,
        from = "dish_id",
        to = "id",
        on_update = "NoAction",
        on_delete = "NoAction"
    )]
    Dish(dish_entity::Entity),
}

impl Related<dish_entity::Entity> for Entity {
    fn to() -> RelationHolder<Entity, dish_entity::Entity> {
        Relation::Dish.def()
    }
}

impl ActiveModelBehavior for ActiveModel {}
```

`status` stays a `String` in the entity: the table stores text with a `CHECK`, and the conversion to the domain `Status` enum happens once, in `to_order` below — an unknown status then fails loudly at the boundary instead of being guessed at.

## Step 2: the orders store, the SeaORM way
<!-- bite: 9b70b6c5-6cd1-4d3a-a43e-572962cb3a4e -->

`src/orders/seaorm_store.rs` (declared as `pub mod seaorm_store;` in `src/orders/mod.rs`, beside `pub mod entity;` from step 1):

```rust
//! Orders kept in PostgreSQL through SeaORM (optional detour, 014b).
use async_trait::async_trait;
use sea_orm::{
    ActiveModelTrait, ColumnTrait, ConnectionTrait, EntityTrait, Expr,
    QueryFilter, Set,
};

use super::entity;
use super::model::{Order, Status};
use super::store::OrderStore;
use crate::db::StoreError;
use crate::menu::entity as dish_entity;

pub struct SeaOrderStore {
    db: sea_orm::DatabaseConnection,
}

impl SeaOrderStore {
    pub fn new(db: sea_orm::DatabaseConnection) -> Self {
        SeaOrderStore { db }
    }
}
```

Still squarely in the type system, this says nothing about money or HTTP. Then the boundary mapping and the guarded transaction:

```rust
fn to_order(row: entity::Model) -> Result<Order, StoreError> {
    let status = match row.status.as_str() {
        "pending" => Status::Pending,
        "ready" => Status::Ready,
        "collected" => Status::Collected,
        other => {
            return Err(sqlx::Error::Configuration(
                format!("unknown order status {other:?} in the database").into(),
            )
            .into())
        }
    };
    Ok(Order {
        id: row.id,
        dish_id: row.dish_id,
        quantity: row.quantity,
        total_naira: row.total_naira,
        status,
    })
}

#[async_trait]
impl OrderStore for SeaOrderStore {
    async fn place_taking_portions(
        &self,
        dish_id: i64,
        quantity: i32,
    ) -> Result<Option<Order>, StoreError> {
        self.db
            .transaction::<_, Option<Order>, sea_orm::DbErr>(|txn| {
                Box::pin(async move {
                    // The price, read first (step 3 is about this read).
                    let Some(dish) = dish_entity::Entity::find_by_id(dish_id)
                        .one(&txn)
                        .await?
                    else {
                        return Ok(None);
                    };

                    // Look and take in one statement, so nobody can get between them.
                    let updated = dish_entity::Entity::update_many()
                        .col_expr(
                            dish_entity::Column::PortionsLeft,
                            Expr::col(dish_entity::Column::PortionsLeft).sub(quantity),
                        )
                        .filter(dish_entity::Column::Id.eq(dish_id))
                        .filter(dish_entity::Column::Available.eq(true))
                        .filter(dish_entity::Column::PortionsLeft.gte(quantity))
                        .exec(&txn)
                        .await?;
                    if updated.rows_affected == 0 {
                        return Ok(None); // too late: nothing was taken
                    }

                    let active = entity::ActiveModel {
                        dish_id: Set(dish_id),
                        quantity: Set(quantity),
                        total_naira: Set(dish.price_naira * i64::from(quantity)),
                        status: Set("pending".to_owned()),
                        ..Default::default()
                    };
                    let row = active.insert(&txn).await?;
                    Ok(Some(to_order(row)?))
                })
            })
            .await?
    }
```

Swap the orders line in `main` — `SeaOrderStore::new(sea_db.clone())` beside the menu's — and run [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s race again: two orders, one plate. One gets `201`, the other `422 not-enough-portions`, every time. Look at why: `update_many` with `portions_left >= quantity`, available, decrementing `portions_left`, *is* [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s conditional `UPDATE`, wearing SeaORM clothes. The condition and the change are still one statement on one row, so Postgres still locks the row and re-checks for the loser. The transaction closure (`db.transaction(...)`, committed when the closure returns `Ok`, rolled back on `Err`) is the other half: if the order insert throws, the decrement rolls back with it, exactly like [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s dropped `tx`.

The other two trait methods come over the same way. `find` is `find_by_id(...).one(&db)` mapped through `to_order`. `set_status` is the status rule from [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]] as a guarded `update_many`:

```rust
    async fn set_status(
        &self,
        id: i64,
        to: Status,
        from: &[Status],
    ) -> Result<Option<Order>, StoreError> {
        let from: Vec<String> = from.iter().map(|s| s.as_str().to_owned()).collect();
        let updated = entity::Entity::update_many()
            .col_expr(entity::Column::Status, Expr::value(to.as_str()))
            .filter(entity::Column::Id.eq(id))
            .filter(entity::Column::Status.is_in(from))
            .exec(&self.db)
            .await?;
        if updated.rows_affected == 0 {
            return Ok(None); // missing, or not in a status it may move from
        }
        let row = entity::Entity::find_by_id(id).one(&self.db).await?
            .ok_or_else(|| sqlx::Error::Configuration("order vanished after update".into()))?;
        Ok(Some(to_order(row)?))
    }
```

`status IN (...)` in the `WHERE` is [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s `status = ANY($3)` with SeaORM spelling. Same idea: check and change in one guarded statement, so two kitchen taps cannot tangle an order.

## Seeing it
<!-- bite: 06ca4778-e08c-427a-80b2-9a60b9b50254 -->

The guarded decrement and the insert, inside one transaction — plus the escape hatch for the version that follows.

![Placing an order with SeaORM: one transaction reads the dish price, runs a guarded update_many that only decrements portions_left when enough remain (0 rows affected means too late), then inserts the order; the raw SQL version from Data with PostgreSQL 3 is the escape hatch that also returns the price in the same statement](../../../images/ax-seaorm-orders.svg)

## Step 3: the one guarantee this version loses
<!-- bite: 7b099764-3a2b-45cd-a24a-fa8f5646e34e -->

Read the transaction again, slowly. `dish.price_naira` is read in one statement; the guarded decrement happens in a later one. Between them, Mama could change the price — a `PATCH /menu/1` committing in between — and this order would be charged the price from before the change. In [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]] that window did not exist: `UPDATE ... RETURNING price_naira` handed back the price from the very statement that took the portions, inside the transaction. It is a small window and a rare one, but "the customer is charged the price the plate was taken at" was a guarantee we chose deliberately. Keep it.

This is the escape hatch from 014, doing its job. Replace the body of the transaction closure with the exact statement from [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]], run as raw SQL with its values sent as binds:

```rust
        self.db
            .transaction::<_, Option<Order>, sea_orm::DbErr>(|txn| {
                Box::pin(async move {
                    let taken = txn
                        .query_one_raw(sea_orm::raw_sql!(
                            sea_orm::DbBackend::Postgres,
                            r#"UPDATE dishes
                                 SET portions_left = portions_left - {quantity}
                                 WHERE id = {dish_id}
                                   AND available
                                   AND portions_left >= {quantity}
                                 RETURNING price_naira"#
                        ))
                        .await?;
                    let Some(taken) = taken else { return Ok(None) };
                    let price: i64 = taken.try_get("", "price_naira")?;

                    let active = entity::ActiveModel {
                        dish_id: Set(dish_id),
                        quantity: Set(quantity),
                        total_naira: Set(price * i64::from(quantity)),
                        status: Set("pending".to_owned()),
                        ..Default::default()
                    };
                    let row = active.insert(&txn).await?;
                    Ok(Some(to_order(row)?))
                })
            })
            .await?
```

`raw_sql!` (SeaORM 2.0) puts `{quantity}` and `{dish_id}` into the statement as bind parameters — the values travel separately, exactly as in [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|lesson 012]], and [[backend/frameworks/axum/02-the-core-backend/014-do-you-need-an-orm|lesson 014]]'s warning applies in full: interpolating *text you formatted yourself* into that string would rebuild the injection. The names in braces are variables; the SQL text stays fixed in your code.

## Step 4: orders with their dishes, counted
<!-- bite: 25571cf5-a2eb-4d20-9449-84b212e4ad23 -->

Now the relation earns its keep. A scratch function (not on the trait — a measuring instrument, like the ORM lessons in other subjects put beside the store):

```rust
/// Every order with its dish, for counting queries in the log (014b, step 4).
async fn orders_with_dishes(db: &sea_orm::DatabaseConnection) -> Result<Vec<(Order, Dish)>, StoreError> {
    use sea_orm::QueryFilter as _;
    let rows = entity::Entity::find()
        .find_with_related(dish_entity::Entity)
        .all(db)
        .await?;
    let mut out = Vec::new();
    for (order_row, dishes) in rows {
        // belongs_to: exactly one dish per order, grouped as a one-element Vec.
        if let Some(dish) = dishes.into_iter().next() {
            out.push((to_order(order_row)?, crate::menu::seaorm_store::to_dish(dish)));
        }
    }
    Ok(out)
}
```

(`to_dish` is `pub(crate)` in 014a's store for exactly this reuse; the lazy version below is the warning.) The lazy shape — the one that reads so well and costs so much:

```rust
    // The scratch version nobody ships: one query per order.
    let orders = entity::Entity::find().all(db).await?;
    for order in &orders {
        let dish = dish_entity::Entity::find_by_id(order.dish_id).one(db).await?;
        let _ = dish;
    }
```

Seed 50 orders, run both with `sea_orm=debug` in the filter, and count the statement lines in the log. The eager version sends **1** statement (the join); the lazy loop sends **51** (1 + 50) and returns the same menus. If your log says otherwise, believe the log and fix the lesson — that is what the count is for. This is [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]] with the number attached, and it is the habit, not the `find_with_related` call, that production teams actually need.

## Step 5: who owns migrations now? Still sqlx — on purpose
<!-- bite: 9d0c4bbe-e225-4e98-b995-ba665efdeb2d -->

014a decided it in one line: **sqlx's runner owns this schema.** The entities describe the tables migrations 0001–0003 already made; nothing in this detour creates, alters or drops a table. That is a defensible production shape (one migration history, reviewed SQL), and it is the shape both detours in this arc keep.

Adopting SeaORM's migrator (`sea-orm-migration`) later is a deliberate project of its own: you would baseline the existing database (teach the new tool that 0001–0003 have already run, so it does not try to recreate `dishes`), move future changes into migrator files, and retire the sqlx runner in the same change. Generating entities from the live database with `sea-orm-cli` is the safe first step in that direction — it only reads. What you must never do is let two tools both believe they own the schema: that is how a table gets created twice, or migrated by neither.

## The Rust in this lesson
<!-- bite: 8e9c6e49-9df5-49f4-b812-26ba5bec59ec -->

1. **`Relation::Dish.def()` with `belongs_to`**: the foreign key, declared once, that `find_with_related` and `load_many` build on.
2. **`db.transaction(|txn| Box::pin(async move { ... }))`**: a transaction as a closure; `Ok` commits, `Err` rolls back. The `Box::pin` is there because async closures are not stable yet — SeaORM's docs say so, and the compiler will too.
3. **`update_many().col_expr(Column, Expr::col(...).sub(qty))` with `.filter(...)`**: a guarded bulk update; `rows_affected == 0` is the whole "too late" signal.
4. **`raw_sql!(DbBackend::Postgres, "... {var} ...")`**: raw SQL with named variables as bind parameters, run through `query_one_raw`; `try_get("", "price_naira")` reads the returned column.
5. **`find_with_related(Entity)`**: eager loading as grouped tuples `(Model, Vec<RelatedModel>)` — one join, counted in the log.
6. **`Expr::value(...)` / `Expr::col(...)`**: SeaORM expressions for values and columns, where a plain value would not be accepted.

## Your project so far
<!-- bite: 55244d4f-8b27-4457-86a8-ae0d9f7be880 -->

```text
mama-put/
├── Cargo.toml             ← sea-orm (unchanged from 014a)
├── migrations/            ← still sqlx's, still the only owner
└── src/
    ├── db.rs              ← From<DbErr> (014a, unchanged)
    ├── main.rs            ← SeaOrderStore::new(sea_db.clone()) for orders too; PgOrderStore gone in the detour
    ├── menu/
    │   └── seaorm_store.rs← to_dish now pub(crate) (reused by step 4)
    └── orders/
        ├── entity.rs      ← NEW: orders entity + belongs_to dishes Relation
        ├── seaorm_store.rs← NEW: SeaOrderStore — guarded transaction, raw-SQL version, set_status
        └── ...            ← service, handlers: untouched
```

## Common mistakes
<!-- bite: 40896864-8b71-4f7c-b226-764e92f0c35a -->

1. **Shipping the SeaORM-way version without noticing the price window.** It passes every ordinary test; only a concurrent price change exposes it. Step 3 exists because [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]] chose that guarantee deliberately.
2. **Formatting values into the raw SQL string.** `raw_sql!` binds `{variables}` for you. A hand-built string with a customer's text in it is [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|lesson 012]]'s injection wearing a new coat.
3. **N+1 by habit.** `find_by_id` inside a loop over orders is 51 statements wearing a friendly face. Count in the log, eagerly load, move on.
4. **Two migration owners.** Entities describing existing tables is fine; two tools applying changes to them is not. Baseline deliberately or not at all.
5. **Guessing at unknown status text.** `to_order` refuses an unrecognised status at the boundary. A silent default would turn corrupt data into a plausible-looking order.

## Check your understanding
<!-- bite: df29a35a-b55c-43eb-bd51-0f6b506360e7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0982980b" -->
   In the SeaORM-way version, `update_many` affects 0 rows. What does the transaction do, and why is that safe?

   - [ ] It inserts the order anyway, with portions taken later
   - [x] It returns `None`; the closure returns `Ok(None)` and commits an empty transaction — nothing was written, so there is nothing to undo
   - [ ] It retries the update until a row is affected
   - [ ] It locks the whole `dishes` table and tries again

   <details><summary>Answer</summary>

   `None`. The guard matched no row, so no portions were taken and no order is inserted; committing an unchanged transaction is harmless, and the service turns `None` into `422 not-enough-portions` exactly as with sqlx. (On the `Err` path — say the insert failed — the closure rolls back, decrement included.)

   </details>

2. <!-- q: open id="d3529006" -->
   Mama changes jollof's price while an order transaction is between its price read and its guarded update. What is the customer charged in each version, and which version do you ship?

   <details><summary>Answer</summary>

   SeaORM-way: the price read *before* the change — the earlier, stale price, because the read and the decrement are two statements. Raw-SQL version: the price from the very `UPDATE ... RETURNING price_naira` statement that took the portions, inside the transaction — [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s guarantee. Ship the raw version for this method; the ORM still carries everything else.

   </details>

3. <!-- q: open id="3005a4ce" -->
   50 orders, each shown with its dish. The log shows 51 statements for the lazy loop and 1 for `find_with_related`. Where did the other 50 go, and what habit removes them?

   <details><summary>Answer</summary>

   Each `find_by_id(order.dish_id)` in the loop is one more round trip: 1 query for the orders + 50 for their dishes. Eager loading (`find_with_related`, or `load_many` batching) asks for the dishes in the same join, so the count collapses to 1. The habit is counting statements in the development log whenever a list crosses a relation.

   </details>

4. <!-- q: gap id="76fe7485" answers="raw SQL|raw_sql!" -->
   The return of `RETURNING price_naira` from the guarded update itself is obtained through the escape hatch: ___ with named variables as bind parameters.

   <details><summary>Answer</summary>

   Raw SQL — SeaORM 2.0's `raw_sql!(DbBackend::Postgres, "... {quantity} ...")`, run with `query_one_raw`. The variables become bind parameters; the SQL text stays fixed in code.

   </details>

5. <!-- q: open id="66f0d6ce" -->
   A teammate proposes switching this project to `sea-orm-migration` "while we're in here". What is the safe order of operations, and what must never happen?

   <details><summary>Answer</summary>

   Baseline first: teach the new migrator that migrations 0001–0003 have already run on this database, so it does not try to recreate `dishes` and `orders`; move future changes into migrator files; retire the sqlx runner in the same deliberate change. What must never happen is both tools applying changes concurrently — two owners of one schema, each believing the other made its changes.

   </details>

## Practice
<!-- bite: 8e924cb2-328c-4dd1-83c7-36b27eb79a51 -->

1. Run the race from [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]] against `SeaOrderStore` (SeaORM-way version): set portions to 1, fire two orders together ten times. Then run the raw-SQL version the same way. Both should give exactly one `201` every time — check the logs for what each sent.
2. Demonstrate the price window: start an order transaction (or add a `tokio::sleep` between the read and the update in a scratch copy), `PATCH` the price mid-flight, and record what the SeaORM-way version charged. Then remove the sleep and use the raw version.
3. Seed 50 orders and count statements for both versions in step 4. Write the two counts in your notes; if they are not 1 and 51, write down what you actually saw.

**Done when** both stores run on SeaORM behind the unchanged traits, the last plate still goes to exactly one customer ten times out of ten in both versions, the shipped version charges the price at taking, the eager-vs-lazy counts are recorded from the log, and migration ownership is one sentence you can defend.

## Before moving on
<!-- bite: 2280a301-c361-4656-a0cd-7374960ee3ac -->

SeaORM has passed the same two tests sqlx passed: the menu walk and the last plate. One question remains hanging from 014: is the ORM buying enough, over a query builder that keeps your SQL visible, to pay for its magic? Diesel is the other answer — typed queries you still write yourself, over a `schema.rs` you maintain, with the same stores and the same race waiting for it.

**Next:** [[backend/frameworks/axum/02-the-core-backend/014c-diesel-1-the-menu-store|Optional 014c: Diesel 1]]. **Next (main track, anytime):** [[backend/frameworks/axum/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]].

## Related
<!-- bite: 484e12da-4aa3-444a-90dc-178fb5429762 -->

- [[backend/frameworks/axum/02-the-core-backend/014a-seaorm-1-the-menu-store|SeaORM 1]]: the entity, the connection and the error conversion this lesson stands on
- [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]: the guarded statement and price guarantee being preserved
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]: the count from step 4, in the core subject
- [[backend/frameworks/express/02-the-core-backend/014b-prisma-2-orders-relations-and-raw-sql|Prisma 2 in Express]]: the same loss-and-restore, with `$queryRaw`

## About this lesson
<!-- bite: 85413d43-604f-458a-819d-44a59c3a823d -->

- **Not run yet:** written on 2026-12-12 without executing code (snippets checked against the SeaORM 2.0 docs — transaction closure, `update_many`, `raw_sql!`, `find_with_related` — not compiled here). Listed with the live checks for this batch; follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line.
- **Level:** Intermediate, optional. Optional lesson 014b in [[backend/frameworks/axum/index|Axum]], after [[backend/frameworks/axum/02-the-core-backend/014a-seaorm-1-the-menu-store|Optional 014a]]; the main track continues at 015 with the sqlx stores. Versions as in 014a (sea-orm 2.0); check your installed version against its docs if a name has moved.
