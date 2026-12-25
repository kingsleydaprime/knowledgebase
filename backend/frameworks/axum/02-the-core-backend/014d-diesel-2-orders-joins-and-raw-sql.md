---
id: 86699de5-3031-4a3c-b05f-927e6828d654
---

# Optional 014d: Diesel 2 — Orders, Joins and Raw SQL

**The Diesel orders store is the orders store rebuilt on Diesel, in place of [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s hand-written sqlx transaction.**

## Before you start
<!-- bite: 5974d41e-83e7-4fef-9c13-705ca654f751 -->

You should have [[backend/frameworks/axum/02-the-core-backend/014c-diesel-1-the-menu-store|Optional 014c: Diesel 1]] done: `schema.rs` mirroring migrations 0001–0002, `DieselMenuStore` behind the `MenuStore` trait, orders still on sqlx. (The SeaORM detour, 014a–014b, is the same shape from the other side; either order works.)

After this lesson you will be able to:

1. Place an order in a diesel-async transaction with a guarded Diesel `update`, where 0 rows affected means "too late".
2. Spot the one guarantee that version loses — the price read — and restore it with `sql_query(...).bind(...)`, keeping the exact statement from [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]].
3. Load orders with their dishes in one join, and count statements to prove you have not built an N+1.
4. Say, again and on purpose, who owns migrations in this codebase.

## What the Diesel orders store is
<!-- bite: 942d25ef-f269-4133-ab1d-0e88b09ce697 -->

The menu runs on Diesel; orders still run on [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s transaction. Can Diesel carry the last plate? This lesson builds it twice. The menu store is already Diesel's (014c), and the sqlx version came from [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]. It is built honestly: first the idiomatic Diesel way (guarded `update(...).set(...)` inside a diesel-async transaction), then the version that keeps [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s price guarantee word for word (`sql_query` with binds). Along the way: the orders table joins `schema.rs`, the kitchen's join is counted, and migration ownership gets its final word.

## Where we stopped
<!-- bite: 8843a410-2842-4605-a238-c18d3dc8748e -->

`main` builds `DieselMenuStore` for the menu on its bb8 pool of `AsyncPgConnection`s, `PgOrderStore` for orders on sqlx's pool, migrations still sqlx's. The orders store still has [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s transaction.

## Step 1: orders join `schema.rs`
<!-- bite: c4fa970b-bc5a-4869-9107-0960607fd6f6 -->

Add the second table to `src/schema.rs` (still a mirror of migration 0002, still not a migration):

```rust
diesel::table! {
    orders (id) {
        id -> Int8,
        dish_id -> Int8,
        quantity -> Int4,
        total_naira -> Int8,
        status -> Text,
        created_at -> Timestamptz,
    }
}
```

And the row types and boundary mapping in `src/orders/diesel_store.rs` (declared as `pub mod diesel_store;` in `src/orders/mod.rs`), in the same pattern as 014c (`created_at` selected because the schema declares it, dropped at the boundary; `status` converted strictly):

```rust
#[derive(HasQuery)] // as in 014c: HasQuery provides Queryable filling and as_returning()
#[diesel(table_name = orders)]
pub struct OrderRow {
    pub id: i64,
    pub dish_id: i64,
    pub quantity: i32,
    pub total_naira: i64,
    pub status: String,
    pub created_at: DateTime<Utc>,
}

#[derive(Insertable)]
#[diesel(table_name = orders)]
struct NewOrderRow<'a> {
    dish_id: i64,
    quantity: i32,
    total_naira: i64,
    status: &'a str,
}

fn to_order(row: OrderRow) -> Result<Order, StoreError> {
    let status = match row.status.as_str() {
        "pending" => Status::Pending,
        "ready" => Status::Ready,
        "collected" => Status::Collected,
        other => {
            return Err(StoreError::from_diesel_pool(format!(
                "unknown order status {other:?} in the database"
            )))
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
```

## Step 2: the orders store, the Diesel way
<!-- bite: ef56693e-22c8-4798-9402-fcd28e3e7160 -->

One pooled connection per call, one async transaction on it. The transaction closure returns `Result<_, StoreError>`, which diesel-async accepts because step 3 of 014c gave `StoreError` a `From<diesel::result::Error>` — every `?` inside the closure converts Diesel errors for free, and `Err` rolls back:

```rust
#[async_trait]
impl OrderStore for DieselOrderStore {
    async fn place_taking_portions(
        &self,
        dish_id: i64,
        quantity: i32,
    ) -> Result<Option<Order>, StoreError> {
        let mut conn = self.conn().await?;
        let outcome: Result<Option<Order>, StoreError> = conn
            .transaction(|conn| {
                Box::pin(async move {
                    // The price, read first (step 3 is about this read).
                    let dish = dishes::table
                        .find(dish_id)
                        .first::<DishRow>(&mut *conn)
                        .await
                        .optional()?;
                    let Some(dish) = dish else { return Ok(None) };

                    // Look and take in one statement, so nobody can get between them.
                    let changed = diesel::update(
                        dishes::table
                            .filter(dishes::id.eq(dish_id))
                            .filter(dishes::available.eq(true))
                            .filter(dishes::portions_left.ge(quantity)),
                    )
                    .set(dishes::portions_left
                        .eq(dishes::portions_left - quantity))
                    .execute(&mut *conn)
                    .await?;
                    if changed == 0 {
                        return Ok(None); // too late: nothing was taken
                    }

                    let row = diesel::insert_into(orders::table)
                        .values(&NewOrderRow {
                            dish_id,
                            quantity,
                            total_naira: dish.price_naira * i64::from(quantity),
                            status: "pending",
                        })
                        .returning(OrderRow::as_returning())
                        .get_result(&mut *conn)
                        .await?;
                    Ok(Some(to_order(row)?))
                })
            })
            .await;
        outcome
    }
```

Swap the orders line in `main` — a `DieselOrderStore` on its own bb8 pool (created beside the menu's, same `max_size(10)` arithmetic as both detours: sqlx 10 is gone once both stores are Diesel, and the two Diesel pools are 20 per copy while this detour runs) — and run [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s race again: two orders, one plate. One gets `201`, the other `422 not-enough-portions`, every time. The guarded `update` *is* [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s conditional `UPDATE`: condition and change in one statement, row locked while it changes, loser re-checks and changes nothing. The transaction is the other half: a failed insert rolls the decrement back, exactly like [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s dropped `tx`.

`set_status` is the same trick in Diesel spelling — [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s `status = ANY($3)` rule as a guarded update:

```rust
    async fn set_status(
        &self,
        id: i64,
        to: Status,
        from: &[Status],
    ) -> Result<Option<Order>, StoreError> {
        let mut conn = self.conn().await?;
        let from: Vec<&str> = from.iter().map(|s| s.as_str()).collect();
        let changed = diesel::update(
            orders::table
                .filter(orders::id.eq(id))
                .filter(orders::status.eq_any(from)),
        )
        .set(orders::status.eq(to.as_str()))
        .execute(&mut conn)
        .await?;
        if changed == 0 {
            return Ok(None); // missing, or not in a status it may move from
        }
        let row = orders::table
            .find(id)
            .first::<OrderRow>(&mut conn)
            .await?;
        to_order(row).map(Some)
    }
```

## Seeing it
<!-- bite: 5ee81150-60ed-4c4b-aab8-1732f8562c18 -->

The guarded decrement and the insert, inside one transaction — plus the escape hatch for the version that follows.

![Placing an order with Diesel: one async transaction runs a guarded update that decrements portions_left only where available and enough remain (0 rows affected means too late), then inserts the order with insert_into; the sql_query version from Data with PostgreSQL 3 is the escape hatch that also returns the price in the same statement](../../../images/ax-diesel-orders.svg)

## Step 3: the one guarantee this version loses
<!-- bite: b0091df2-a128-4947-8e3a-ea96274e62d6 -->

Same fault line as SeaORM's version in 014b. `dish.price_naira` is read in one statement; the guarded decrement happens in a later one. Between them, Mama could change the price, and the order would be charged the earlier price. [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Lesson 013]]'s statement had no such window: `UPDATE ... RETURNING price_naira` returned the price from the very statement that took the portions. Keep the guarantee deliberately.

Diesel's escape hatch is `diesel::sql_query(...)` with `.bind::<Type>(value)` — same statement, values as binds. Replace the transaction body:

```rust
#[derive(QueryableByName)]
struct PriceRow {
    #[diesel(sql_type = diesel::sql_types::BigInt)]
    price_naira: i64,
}
```

```rust
        let outcome: Result<Option<Order>, StoreError> = conn
            .transaction(|conn| {
                Box::pin(async move {
                    // Binds are numbered in the order the ?s appear in the text:
                    // quantity (the decrement), dish_id, quantity (the guard).
                    let taken = diesel::sql_query(
                        "UPDATE dishes
                            SET portions_left = portions_left - ?
                          WHERE id = ?
                            AND available
                            AND portions_left >= ?
                          RETURNING price_naira",
                    )
                    .bind::<diesel::sql_types::Integer>(quantity)
                    .bind::<diesel::sql_types::BigInt>(dish_id)
                    .bind::<diesel::sql_types::Integer>(quantity)
                    .get_result::<PriceRow>(&mut *conn)
                    .await
                    .optional()?;
                    let Some(taken) = taken else { return Ok(None) };

                    let row = diesel::insert_into(orders::table)
                        .values(&NewOrderRow {
                            dish_id,
                            quantity,
                            total_naira: taken.price_naira * i64::from(quantity),
                            status: "pending",
                        })
                        .returning(OrderRow::as_returning())
                        .get_result(&mut *conn)
                        .await?;
                    Ok(Some(to_order(row)?))
                })
            })
            .await;
        outcome
```

Binds travel separately from the text, as in [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|lesson 012]] — paste a customer's string into the SQL text and you have rebuilt the injection. The names of the binds are Diesel types (`Integer` for the `integer` column, `BigInt` for `bigint`), the same column types `schema.rs` declared.

## Step 4: the kitchen's join, counted
<!-- bite: 53cec2e5-c56b-4641-904f-3a5f73a113ee -->

Orders with their dishes, one query — Diesel's join DSL over the two `table!` declarations:

```rust
/// Every order with its dish, for counting statements (014d, step 4).
async fn orders_with_dishes(
    pool: &Pool<AsyncPgConnection>,
) -> Result<Vec<(Order, Dish)>, StoreError> {
    let mut conn = pool.get().await.map_err(StoreError::from_diesel_pool)?;
    let rows = orders::table
        .inner_join(dishes::table.on(orders::dish_id.eq(dishes::id)))
        .select((OrderRow::as_select(), DishRow::as_select()))
        .load::<(OrderRow, DishRow)>(&mut conn)
        .await?;
    let mut out = Vec::new();
    for (order_row, dish_row) in rows {
        out.push((to_order(order_row)?, to_dish(dish_row)));
    }
    Ok(out)
}
```

Diesel has no query log to switch on in this detour, so count the honest way: run the same exercise against a *throwaway* database with statement logging on (`ALTER DATABASE mamaput_throwaway SET log_statement = 'all'` in the container, or `log_min_duration_statement = 0`). Seed 50 orders and count: the join sends **1** statement; the lazy loop (find all orders, then `find(dish_id)` per order, as in 014b) sends **51** and returns the same menus. Throwaway logging only — statement logs carry values, which is personal data in any real log. If your count differs, believe the count and fix the lesson. [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]] is the habit; this is its Diesel spelling.

## Step 5: who owns migrations? Still sqlx — final word
<!-- bite: 5da4d483-2163-450e-bbdf-aee2f9f20a1d -->

014c decided it: sqlx's runner owns the schema; `schema.rs` mirrors it by hand. Nothing in this lesson changes that — no `diesel setup`, no `__diesel_schema_migrations`, no second history. Adopting `diesel_migrations` later means baselining the existing database into Diesel's tracking table first, the same deliberate project as SeaORM's migrator in 014b step 5. A detour that quietly starts a second migration history has failed at the one thing it was supposed to demonstrate: that the swap stays inside the stores.

## The Rust in this lesson
<!-- bite: 918e0118-2f6c-4d0b-b317-ebee3cd35bcf -->

1. **`conn.transaction(|conn| Box::pin(async move { ... }))`**: diesel-async's closure transaction; `Ok` commits, `Err` rolls back, and the error type converts from Diesel's via 014c's `From` impl.
2. **`update(table.filter(...)).set(column.eq(column - qty)).execute(...)`**: a guarded arithmetic update — Diesel's spelling of [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s statement.
3. **`diesel::sql_query(...).bind::<Integer>(qty).bind::<BigInt>(id)`**: raw SQL with typed binds, in textual order.
4. **`#[derive(QueryableByName)]`**: reading raw SQL's result by column name (`RETURNING price_naira`).
5. **`inner_join(...).select((A::as_select(), B::as_select()))`**: one join statement returning both row types.
6. **`eq_any(...)`**: Diesel's `= ANY(...)` for the status guard, Postgres spelling included.

## Your project so far
<!-- bite: 0aa7e4f7-c83b-4266-9a8b-7b4de2c408b6 -->

```text
mama-put/
├── Cargo.toml             ← diesel + diesel-async (unchanged from 014c)
├── migrations/            ← still sqlx's, still the only owner
└── src/
    ├── schema.rs          ← + orders table! (mirror of 0002)
    ├── db.rs              ← detour conversions (014c, unchanged)
    ├── main.rs            ← DieselOrderStore for orders too (its own bb8 pool)
    └── orders/
        └── diesel_store.rs← NEW: DieselOrderStore — guarded transaction, sql_query version, set_status, join
```

## Common mistakes
<!-- bite: 703b73f1-f03c-4426-8018-6e9dbe6a43f6 -->

1. **Shipping the DSL version without noticing the price window.** Same trap as 014b, same fix: the statement that takes the portions must be the statement that reads the price.
2. **Bind order by wishful thinking.** `.bind()` calls line up with the `?`s *in the text*: decrement quantity first, then id, then the guard quantity here. Swap two and you decrement a dish by its id.
3. **Formatting values into `sql_query` text.** Binds exist so values never become SQL. [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|Lesson 012]]'s injection, Diesel spelling.
4. **Counting nothing.** Diesel will happily run the lazy loop 51 times with no log line to embarrass it. Count on a throwaway database, or the N+1 ships silently.
5. **Letting `diesel setup` happen by accident.** It writes a second migration history. The detour's proof is that nothing outside the stores changed — migrations included.

## Check your understanding
<!-- bite: 4575cdf6-1d73-4d40-bfaf-e60bb67f7248 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ffd610ea" -->
   In the DSL version, the guarded `update(...).execute(...)` returns 0. What does the caller see, and what is committed?

   - [ ] An error, `Err`, and a rolled-back transaction
   - [x] `Ok(None)` — the closure succeeded having written nothing (the guard matched no row), so committing is harmless
   - [ ] The order inserted with portions still to take
   - [ ] A retry of the whole transaction at a higher isolation level

   <details><summary>Answer</summary>

   `Ok(None)` → service `422 not-enough-portions`. No row was taken, no order inserted; the transaction commits empty. The `Err` path (insert fails after a successful decrement) is the one that rolls back — that is the transaction's job, unchanged from [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]].

   </details>

2. <!-- q: open id="13818bb9" -->
   Mama changes the price between the DSL version's dish read and its guarded update. Who is charged what, and what does the `sql_query` version charge instead?

   <details><summary>Answer</summary>

   DSL version: the price from the earlier read — the pre-change price, because read and decrement are two statements. `sql_query` version: `RETURNING price_naira` from the decrement statement itself, inside the transaction — the price at the moment the portions were taken, [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s guarantee.

   </details>

3. <!-- q: mcq id="bd9c85ed" -->
   The binds in step 3 are `Integer(quantity)`, `BigInt(dish_id)`, `Integer(quantity)`. Why that order, and what breaks if the first two swap?

   - [ ] Binds always go id first, then values by column order
   - [x] Binds fill the `?`s in textual order: the decrement's quantity is the first `?`, the id the second — swapped, you'd decrement dish `quantity`'s row by `dish_id` portions (and the guard would compare against the wrong number)
   - [ ] Diesel sorts binds by type before sending
   - [ ] Nothing: Diesel matches binds to columns by name

   <details><summary>Answer</summary>

   Textual order is the only contract `sql_query` has. Swapping bind 1 and 2 decrements `WHERE id = <quantity>` by `<dish_id>` — wrong row, wrong amount, almost certainly 0 rows affected and a bewildering "not enough portions" for a full pot.

   </details>

4. <!-- q: gap id="21dd8127" answers="sql_query" -->
   Diesel's raw-SQL escape hatch, with typed binds, is `diesel::___(...)`.

   <details><summary>Answer</summary>

   `diesel::sql_query(...)`, completed by `.bind::<Type>(value)` per placeholder, in textual order.

   </details>

5. <!-- q: open id="31a99dce" -->
   Both detours are done. State, in one breath each: who owns migrations, what the main track runs on, and what the detours proved.

   <details><summary>Answer</summary>

   Migrations: sqlx's runner from [[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1|lesson 011]] owns the schema in Mama Put, unchanged through both detours. Main track: sqlx stores, continuing at Transactions and Isolation 1 (015). Proved: SeaORM and Diesel both implement the same `MenuStore`/`OrderStore` traits with identical answers — including the last plate, the price guarantee (via each one's raw-SQL hatch), the foreign-key 409 and the join counts — changing nothing above the stores; the differences that remain are exactly the ones 014 listed: who writes the SQL, what it is checked against, who owns the pool, and what the log shows.

   </details>

## Practice
<!-- bite: e078e4fd-594c-4f65-9028-bc66169a4fc7 -->

1. Run the race against `DieselOrderStore` both ways (DSL, then `sql_query`): portions 1, two orders together, ten times. Exactly one `201` each run, both versions.
2. Demonstrate the price window in the DSL version (slow the transaction between read and update in a scratch copy, `PATCH` the price, record the charge), then verify the `sql_query` version charges the price at taking.
3. On a throwaway database with statement logging, count the join and the lazy loop over 50 orders. Record both counts; they should be 1 and 51.

**Done when** both stores run on Diesel behind the unchanged traits, the last plate goes to exactly one customer ten times out of ten in both versions, binds are in textual order with the right types, the counts are recorded from a real log, and migration ownership is unchanged and stated.

## Before moving on
<!-- bite: c8c70028-41a5-4e20-be5e-97a48bf82ad1 -->

Two detours, one lesson each time: the store traits from [[backend/frameworks/axum/02-the-core-backend/005-structuring-an-axum-service|Structuring an Axum Service]] carried sqlx, SeaORM and Diesel without a service noticing, and every detour hit the same fault line — the guarded statement and its price — in its own spelling. The main track now returns to sqlx for the races a single statement cannot settle: restocks sent as totals, edits that must read first, and a kitchen rule about many rows at once.

**Next:** [[backend/frameworks/axum/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]] (main track — the detours return to the sqlx stores).

## Related
<!-- bite: 2dfb6c74-ffdb-432d-8c2b-4ed05aef63e0 -->

- [[backend/frameworks/axum/02-the-core-backend/014c-diesel-1-the-menu-store|Diesel 1]]: `schema.rs`, the pool and the error bridges this lesson stands on
- [[backend/frameworks/axum/02-the-core-backend/014b-seaorm-2-orders-relations-and-raw-sql|SeaORM 2]]: the same loss-and-restore with `raw_sql!` — compare the two hatches
- [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]: the statements being preserved, in sqlx
- [[backend/frameworks/express/02-the-core-backend/014d-drizzle-2-orders-joins-and-raw-sql|Drizzle 2 in Express]]: the join-and-raw-SQL spelling in TypeScript

## About this lesson
<!-- bite: c77ececc-1729-4303-a11e-00f7d15bd0f2 -->

- **Not run yet:** written on 2026-12-12 without executing code (snippets checked against the Diesel 2.4 guides and diesel-async 0.10 docs — transaction closures, guarded updates, `sql_query` binds, joins — not compiled here). Listed with the live checks for this batch; follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line.
- **Level:** Intermediate, optional. Optional lesson 014d in [[backend/frameworks/axum/index|Axum]], after [[backend/frameworks/axum/02-the-core-backend/014c-diesel-1-the-menu-store|Optional 014c]]; the main track continues at 015 with the sqlx stores. Versions as in 014c (diesel 2.4, diesel-async 0.10); check your installed versions against their docs if a name has moved.
