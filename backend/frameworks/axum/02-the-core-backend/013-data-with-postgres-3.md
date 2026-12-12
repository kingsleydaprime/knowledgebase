---
id: dc1ab61b-5f3f-4c5a-80cb-abc4f3f9e066
---

# Data with PostgreSQL 3: The Last Plate

Part 2 gave the menu a real Postgres store. Now the hard question: Mama has 1 plate left, Ada and Bayo order at the same moment — possibly on two copies of this app — and only one of them can have it. So how does Postgres decide, so that neither a stale look nor a failed insert ever sells the same plate twice?

## Before you start
<!-- bite: dbb94353-9a40-4e28-89dd-11ba3e00bcfb -->

You should have:

1. Finished [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2: The Pool and a Real Repository]], so the pool exists, the menu store is async and checked, and the schema matches the structs.
2. Finished [[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1: Tables and Migrations]] if part 2's migrations are a blur; the tables are the starting point here.

After this lesson you will be able to:

1. Take the last plate with a guarded `UPDATE` — look and take in one statement no other request can slip between.
2. Hold "take the plate" and "write the order" in one transaction, and say why a dropped transaction rolling back is a feature, not a thing to code around.
3. Turn a foreign-key refusal into a business answer (`dish-has-orders`, 409) instead of a 500.
4. Move a status rule into SQL with `ANY`, and test it all against a fresh real database per test.

## What a transaction is, here
<!-- bite: e8d6c9a6-084d-4855-ab86-8fe13e3cfd60 -->

**A transaction is a group of SQL statements that either all happen or none do. It starts with `BEGIN` and ends with `COMMIT` (keep everything) or `ROLLBACK` (undo everything).**

This is part 3 of 3 on data. The services learn to await and to speak `StoreError`, the orders store takes the last plate safely, status changes move into the `WHERE`, `main` swaps two lines for the Postgres stores, and the tests move onto databases of their own.

## Where we stopped
<!-- bite: 1e414178-64b8-4f73-a4a5-496c1e8c7fe5 -->

The menu reads and writes Postgres, but orders still can't be placed against it: `place` would look at the dish, decide, and only then write — and between the look and the write, another customer (or another copy of the app, with its own memory and its own locks) can take the plate first.

## Terms used in this lesson
<!-- bite: d9567ea0-25af-4ddb-8c2f-f6ba8cd097b2 -->

1. **Transaction**: This is a group of SQL statements that either all happen or none do. It starts with `BEGIN` and ends with `COMMIT` (keep everything) or `ROLLBACK` (undo everything).
2. **Race condition**: This is a bug where the result depends on which of two things happens first, like two requests both seeing "1 plate left".

## Step 6: services that await, and the last plate
<!-- bite: f66ea948-4c4e-4ef4-839e-cf027062de8a -->

The services await their stores, and their errors gain two variants. `MenuError`, in `src/menu/service.rs`:

```rust
/// Everything that can go wrong with the menu, as far as Mama's rules are concerned.
#[derive(Debug, thiserror::Error)]
pub enum MenuError {
    #[error("there's no dish {0}")]
    NotFound(i64),
    #[error("a dish needs a name")]
    NoName,
    #[error("a price must be more than ₦0")]
    BadPrice,
    #[error("dish {0} has orders, so it can't be removed; mark it unavailable instead")]
    HasOrders(i64),
    #[error(transparent)]
    Store(#[from] StoreError),
}
```

1. **`Store(#[from] StoreError)`**: "the store failed". `#[from]` means `?` on a store call converts a `StoreError` into `MenuError::Store`, so the service code stays short.
2. **`PartialEq` is gone** from the derive, because `sqlx::Error` can't be compared. Tests now use `matches!` (step 9).

Each method gains `async` and `.await`. Two are worth a look:

```rust
    pub async fn get(&self, id: i64) -> Result<Dish, MenuError> {
        self.store.find(id).await?.ok_or(MenuError::NotFound(id))
    }
```

Read it left to right: ask the store, wait for it, return early if the store failed (`?`), then turn "nothing there" into `NotFound`.

```rust
    pub async fn remove(&self, id: i64) -> Result<(), MenuError> {
        match self.store.remove(id).await {
            Ok(true) => Ok(()),
            Ok(false) => Err(MenuError::NotFound(id)),
            Err(e) if e.is_foreign_key_violation() => Err(MenuError::HasOrders(id)),
            Err(e) => Err(e.into()),
        }
    }
```

A dish with orders can't be deleted: the foreign key says no. That's not a bug, it's a rule, so it gets its own variant, and the client gets a 409 telling them what to do instead. Every other store error is passed up as it is (`e.into()` uses the same `From`).

In each `handlers.rs`, the `From` for `ApiError` sends store errors to [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]]'s `internal`:

```rust
            MenuError::HasOrders(_) => (StatusCode::CONFLICT, "dish-has-orders", "Dish has orders"),
            MenuError::Store(e) => return ApiError::internal(e),
```

And every handler awaits: `Ok(Data(menu.get(id).await?))`.

### The last plate

Now the hard problem. Mama has 1 plate of jollof left. Ada and Bayo order at the same moment.

The obvious code looks like this:

```rust
let dish = menu.get(id).await?;               // Ada sees 1 left. Bayo sees 1 left.
if dish.portions_left < quantity { ... }      // both pass
menu.change(id, one_fewer).await?;            // both set it to 0
orders.insert(...).await?;                    // two orders, one plate
```

Between "look" and "take", the other request slipped in. That's a **race condition**, and it's the kind of bug that never shows up when you test alone, then shows up every Friday at lunch. The `Mutex` from [[backend/frameworks/axum/02-the-core-backend/003-routing-and-extractors|Routing and Extractors]] can't help now: two copies of the app have two mutexes, and the plates are in the database.

The fix has two parts. **Look and take in one statement**, and **take the plate and write the order together.** `src/orders/store.rs`:

```rust
#[async_trait]
impl OrderStore for PgOrderStore {
    async fn place_taking_portions(&self, dish_id: i64, quantity: i32) -> Result<Option<Order>, StoreError> {
        let mut tx = self.pool.begin().await?;

        // Look and take in one statement, so nobody can get between them.
        let price = sqlx::query_scalar!(
            "UPDATE dishes SET portions_left = portions_left - $2
             WHERE id = $1 AND available AND portions_left >= $2
             RETURNING price_naira",
            dish_id,
            quantity
        )
        .fetch_optional(&mut *tx)
        .await?;

        let Some(price) = price else {
            return Ok(None); // `tx` is dropped here, so the transaction rolls back
        };

        let order = sqlx::query_as!(
            Order,
            r#"INSERT INTO orders (dish_id, quantity, total_naira) VALUES ($1, $2, $3)
               RETURNING id, dish_id, quantity, total_naira, status AS "status: Status""#,
            dish_id,
            quantity,
            price * i64::from(quantity)
        )
        .fetch_one(&mut *tx)
        .await?;

        tx.commit().await?;
        Ok(Some(order))
    }
```

**The guarded `UPDATE`.** `WHERE ... AND portions_left >= $2` means the row is only changed if there are enough plates. Postgres locks the row while it changes it. If Ada's update goes first, Bayo's **waits**; then Postgres checks `portions_left >= 1` again, finds 0, and changes **nothing**. No row comes back (`None`), so we know he was too late. The check and the change are one step nobody can get between.

**The transaction.** If we took the plate and then the order insert failed, Mama's pot would show one plate fewer and nobody would have an order. So:

1. **`self.pool.begin()`** starts a transaction, on one connection borrowed from the pool.
2. **`&mut *tx`** runs each query inside it. (`tx` is a `Transaction`; `*tx` is the connection inside it; `&mut` lends it to the query. The query needs the connection to itself while it runs.)
3. **`tx.commit()`** keeps everything.
4. **Any early return rolls back.** If either `?` returns an error, or the `let ... else` returns `Ok(None)`, `tx` goes out of scope, and its `Drop` sends `ROLLBACK`. No `defer`, no `finally`, no rollback to forget. It's the same RAII that unlocked the mutex guard in [[backend/frameworks/axum/02-the-core-backend/003-routing-and-extractors|Routing and Extractors]].

## Seeing the last plate
<!-- bite: 5a01edcc-a586-4249-a446-526e3b90edbf -->

Here is the race, and the guard that ends it:

![Ada and Bayo both run the guarded UPDATE in a transaction; Postgres locks the dish row for the first, the second waits then re-checks the WHERE and finds 0 left, so exactly one order commits and the other rolls back with 422](../../../images/ax-last-plate.svg)

Three more things in there:

1. **`query_scalar!`** returns one column of one row, here the price, as a plain `i64`.
2. **`let Some(price) = price else { ... };`** is **let-else**: "if it's `Some`, name what's inside `price`; otherwise run the block, which must leave the function".
3. **`status AS "status: Status"`** tells sqlx to read the `status` column as our `Status` enum. The enum learns how with one derive, in `src/orders/model.rs`:

```rust
#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize, sqlx::Type)]
#[serde(rename_all = "lowercase")]
#[sqlx(type_name = "text", rename_all = "lowercase")]
pub enum Status {
    Pending,
    Ready,
    Collected,
}

impl Status {
    pub const ALL: [Status; 3] = [Status::Pending, Status::Ready, Status::Collected];

    /// How the status is spelt in JSON and in the database.
    pub fn as_str(self) -> &'static str {
        match self {
            Status::Pending => "pending",
            Status::Ready => "ready",
            Status::Collected => "collected",
        }
    }
}
```

`#[sqlx(type_name = "text", rename_all = "lowercase")]` says "stored as `text`, spelt in lower case": `Status::Ready` is `'ready'`. (`r#"..."#` is a **raw string**: it can hold `"` without escaping, which the `AS "status: Status"` needs.)

The order service checks the dish first, for clear answers, then leaves the real decision to the store:

```rust
        // For a clear answer: does the dish exist, and is it on today?
        let dish = self.menu.get(new.dish_id).await.map_err(|e| match e {
            MenuError::Store(e) => OrderError::Store(e),
            _ => OrderError::NoSuchDish(new.dish_id),
        })?;
        if !dish.available {
            return Err(OrderError::DishUnavailable);
        }
        // The real check happens here, in one guarded statement, whoever else is ordering.
        self.store.place_taking_portions(dish.id, new.quantity).await?.ok_or(OrderError::NotEnoughPortions)
```

The first checks can go stale between the `get` and the store call (the kitchen could mark the dish unavailable in between). That's fine: they only exist to give a precise message. The guarded `UPDATE` repeats `AND available`, and it's the one that can't be raced. `NotEnoughPortions` is a 422 with the code `not-enough-portions`.

### Status changes, in SQL

[[backend/frameworks/axum/02-the-core-backend/006-state-and-dependency-injection|State and Dependency Injection]]'s `set_status` took a closure that the store ran under its lock. A closure can't run inside Postgres, so the rule moves into the `WHERE`:

```rust
    async fn set_status(&self, id: i64, to: Status, from: &[Status]) -> Result<Option<Order>, StoreError> {
        let from: Vec<&str> = from.iter().map(|s| s.as_str()).collect();
        let order = sqlx::query_as!(
            Order,
            r#"UPDATE orders SET status = $2 WHERE id = $1 AND status = ANY($3)
               RETURNING id, dish_id, quantity, total_naira, status AS "status: Status""#,
            id,
            to.as_str(),
            &from as &[&str]
        )
        .fetch_optional(&self.pool)
        .await?;
        Ok(order)
    }
```

and the service says which statuses may move to `to`, the ones before it:

```rust
    pub async fn set_status(&self, id: i64, to: Status) -> Result<Order, OrderError> {
        let earlier: Vec<Status> = Status::ALL.into_iter().filter(|s| *s < to).collect();
        if let Some(order) = self.store.set_status(id, to, &earlier).await? {
            return Ok(order);
        }
        // Nothing changed. Find out why, to give the right answer.
        match self.store.find(id).await? {
            None => Err(OrderError::NotFound(id)),
            Some(order) => Err(OrderError::BadStatusChange { from: order.status, to }),
        }
    }
```

`status = ANY($3)` is "the status is one of these", with `$3` a Postgres array of text (`&from as &[&str]` tells sqlx which type to send). Same idea as the last plate: check and change in one guarded statement. Two kitchen staff tapping "ready" and "collected" at once can't tangle an order.

## Step 7: one change in the composition root
<!-- bite: af9f72d8-0191-48c2-9764-7d51305abe39 -->

```rust
#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    dotenvy::dotenv().ok(); // reads .env if there is one; real environment variables win
    tracing_subscriber::fmt().with_env_filter("mama_put=info,tower_http=info").init();

    let database_url = std::env::var("DATABASE_URL").map_err(|_| "set DATABASE_URL to the Postgres connection string")?;
    let pool = db::connect(&database_url).await?;
    sqlx::migrate!().run(&pool).await?;
    info!("database ready");

    // The one place that decides which store, which clock and which key are real.
    let menu = MenuService::new(Arc::new(PgMenuStore::new(pool.clone())));
    let orders = OrderService::new(Arc::new(PgOrderStore::new(pool)), menu.clone(), Clock::system())?;
    let state = AppState { menu, orders, staff_key: StaffKey::from_env()? };
```

(the rest of `main` is as before; `sample_dishes` is gone, replaced by `seed.sql`).

1. **`dotenvy::dotenv().ok()`** loads `.env` if there is one. `.ok()` throws away the error, because "no `.env` file" is normal in production.
2. **`sqlx::migrate!()`** copies every file in `migrations/` **into the program**, at compile time. `.run(&pool)` runs any that haven't run on this database. So the program can never be started against a database that's missing a table it needs. ([[backend/frameworks/axum/08-production/093-ci-and-deployment-1|CI and Deployment 1]] moves this to a separate step of the deploy, so two copies starting at once don't race.)
3. **Two lines changed in the wiring**, exactly as [[backend/frameworks/axum/02-the-core-backend/006-state-and-dependency-injection|State and Dependency Injection]] promised: `PgMenuStore` and `PgOrderStore` instead of the memory stores. Nothing above the stores knew.

## Step 8: trying the last plate
<!-- bite: b2a30566-d141-4090-bb78-ac8296324855 -->

```bash
psql "postgres://mama:mama-local@localhost:5432/mamaput" -f seed.sql
cargo run
```

Set jollof to exactly 1 portion, then send two orders at the same moment. The `&` runs the first in the background:

```bash
curl -s -X PATCH localhost:8080/menu/1 -H 'x-staff-key: sekret' -H 'content-type: application/json' -d '{"portionsLeft":1}'

curl -s -X POST localhost:8080/orders -H 'content-type: application/json' -d '{"dishId":1,"quantity":1}' &
curl -s -X POST localhost:8080/orders -H 'content-type: application/json' -d '{"dishId":1,"quantity":1}'
wait
```

Predict before you run it: how many get a `201`? From a run of this code:

```text
{"data":{"id":1,"dishId":1,"quantity":1,"totalNaira":1500,"status":"pending"}}
{"type":"https://mamaput.example/problems/not-enough-portions","title":"Not enough left","status":422,
 "detail":"there isn't enough of that dish left for your order","code":"not-enough-portions",...}
```

Exactly one. Run it ten times; it's never two.

Then try to delete jollof, which now has an order:

```text
{"type":"https://mamaput.example/problems/dish-has-orders","title":"Dish has orders","status":409,
 "detail":"dish 1 has orders, so it can't be removed; mark it unavailable instead",...}
```

Stop the server, start it again, and `curl localhost:8080/orders/1`. The order is still there. Mama's notebook works.

And the day the notebook doesn't answer: I stopped Postgres with the server running and asked for a dish. Three seconds later (the pool's `acquire_timeout`):

```text
{"type":"https://mamaput.example/problems/internal","title":"Something went wrong","status":500,
 "detail":"Something went wrong on our side. Quote the request ID if you contact us.","code":"internal",
 "requestId":"ee4d8ec4-f6e0-4cc7-961d-4c7881d56340"}
```

and in the log, under the same request ID:

```text
ERROR request{method=GET path="/menu/2" request_id="ee4d8ec4-..."}: mama_put::http::error: unexpected error cause=pool timed out while waiting for an open connection
```

[[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]]'s design, doing its job: the client learns nothing about our database, and we learn everything.

## Step 9: tests against a real database
<!-- bite: b1268b59-6adb-4e0b-9630-347ba31b05e3 -->

The memory stores are gone, so the tests from [[backend/frameworks/axum/02-the-core-backend/006-state-and-dependency-injection|State and Dependency Injection]] use Postgres too. sqlx makes that easy. At the bottom of `src/orders/service.rs`:

```rust
    /// Real stores on the test's own database, with two dishes: beans (5 left) and ofada (sold out).
    async fn service_at(pool: &PgPool, hour: i8) -> OrderService {
        let menu = MenuService::new(Arc::new(PgMenuStore::new(pool.clone())));
        let dish = |name: &str, price_naira, available, portions_left| NewDish {
            name: name.to_string(),
            price_naira,
            available,
            special: false,
            portions_left,
        };
        menu.add(dish("Beans and plantain", 1200, true, 5)).await.unwrap(); // id 1
        menu.add(dish("Ofada stew", 3000, false, 10)).await.unwrap(); // id 2
        OrderService::new(Arc::new(PgOrderStore::new(pool.clone())), menu, clock_at(hour)).unwrap()
    }

    #[sqlx::test]
    async fn place_works_out_the_total_and_takes_the_plates(pool: PgPool) {
        let orders = service_at(&pool, 12).await;
        let order = orders.place(NewOrder { dish_id: 1, quantity: 3 }).await.unwrap();
        assert_eq!(order.total_naira, 3600);
        assert_eq!(order.status, Status::Pending);

        let left = sqlx::query_scalar!("SELECT portions_left FROM dishes WHERE id = 1").fetch_one(&pool).await.unwrap();
        assert_eq!(left, 2);
    }
```

**`#[sqlx::test]`** does a lot for one line. For each test, it creates a **brand-new database**, runs every migration on it, hands the test a pool for it, and deletes the database afterwards. Tests can run at the same time without seeing each other's dishes, and each starts from empty tables. It needs `DATABASE_URL` (from `.env`) to know where Postgres is, and permission to create databases.

The test that matters most:

```rust
    #[sqlx::test]
    async fn the_last_plate_goes_to_one_customer(pool: PgPool) {
        let orders = service_at(&pool, 12).await;
        sqlx::query!("UPDATE dishes SET portions_left = 1 WHERE id = 1").execute(&pool).await.unwrap();

        // Ten customers order the last plate at the same moment.
        let attempts = (0..10).map(|_| {
            let orders = orders.clone();
            tokio::spawn(async move { orders.place(NewOrder { dish_id: 1, quantity: 1 }).await })
        });
        let mut won = 0;
        for attempt in attempts.collect::<Vec<_>>() {
            if attempt.await.unwrap().is_ok() {
                won += 1;
            }
        }
        assert_eq!(won, 1);
    }
```

1. **`tokio::spawn`** starts each order as its own task, so all ten really run at once, on different connections from the pool.
2. **`async move`** makes each task own its clone of the service; a spawned task may outlive the code that started it, so it can't borrow.
3. **`.collect::<Vec<_>>()` before the loop**: the `map` is lazy, so without collecting first, each task would be spawned only when the loop reached it, one at a time, and there'd be no race at all.
4. **`attempt.await`** waits for a task and gives `Result<Result<Order, OrderError>, JoinError>`: the outer one fails only if the task panicked.

The error tests use **`matches!`**, because errors can't be compared with `==` any more:

```rust
        assert!(matches!(back, Err(OrderError::BadStatusChange { from: Status::Ready, to: Status::Pending })));
```

```bash
cargo test
```

```text
test orders::service::tests::status_only_moves_forward ... ok
test orders::service::tests::place_works_out_the_total_and_takes_the_plates ... ok
test orders::service::tests::the_last_plate_goes_to_one_customer ... ok
test orders::service::tests::place_refuses ... ok
test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.71s
```

Seven with [[backend/frameworks/axum/02-the-core-backend/007-validation-1|Input Validation 1]]'s three. Under two seconds, with four fresh databases.

## Do you need an ORM?
<!-- bite: 64ef9ac9-a563-46a4-9e6b-d39ec25b4a89 -->

Rust has ORMs: **Diesel** (types generated from your schema, queries written in Rust) and **SeaORM** (async, closer to the ORMs of other languages). They're good. Many Rust teams still choose sqlx, for the same reason as Go teams choose plain SQL: the queries that matter most (the guarded `UPDATE`, a careful `JOIN`, a query that must use an index) are the ones an ORM makes harder to see and to write. sqlx gives you most of an ORM's safety, the types checked against the real schema, without hiding the SQL.

The five optional lessons after this one build that argument instead of making it: [[backend/frameworks/axum/02-the-core-backend/013a-do-you-need-an-orm|Optional 013a: Do You Need an ORM?]] through [[backend/frameworks/axum/02-the-core-backend/013e-diesel-2-orders-joins-and-raw-sql|Optional 013e: Diesel 2]] swap SeaORM, then Diesel, behind these same store traits — each forced to face the last plate, and each handing the price guarantee back through its raw-SQL escape hatch. The main track continues at 014 with sqlx either way.

## The Rust in this lesson
<!-- bite: d059abd9-3d3c-4135-a74f-a298e3b4af24 -->

1. **Transactions, `pool.begin()`, `&mut *tx`, `tx.commit()`**, and **rollback on `Drop`**: the transaction holds one pooled connection until it commits or is dropped without committing.
2. **let-else, `let Some(x) = y else { return ...; };`**: name what's inside, or leave the function.
3. **`sqlx::query_scalar!`**: a checked query that returns one column of one row as a plain value — here, the price.
4. **`#[derive(sqlx::Type)]` with `#[sqlx(type_name = "text", rename_all = "lowercase")]`**: a Rust enum stored as text, `Status::Ready` as `'ready'`.
5. **`AS "status: Status"`**: tell a query macro the Rust type of a column.
6. **Raw strings, `r#"..."#`**: text that can hold `"` without escaping.
7. **`pub const ALL: [Status; 3]`**: a constant array on a type — every status, for "the ones before `to`".
8. **`tokio::spawn` and `async move`**: run a task on its own; it owns what it uses, so it needs a clone of the service.
9. **`.collect::<Vec<_>>()`**: run a lazy iterator to the end, now — without it, the race test spawns its tasks one at a time.
10. **`sqlx::migrate!()`**: embed the migrations in the program at compile time, and run whatever hasn't run at start-up.
11. **`#[sqlx::test]`**: a fresh, migrated database per test, deleted afterwards.

The query macros, the pool and `#[async_trait]` are listed in [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]].

## Your project so far
<!-- bite: 98e810c5-aaa0-40bd-bce7-221157a401d1 -->

```text
mama-put/
├── .env                   ← DATABASE_URL, STAFF_KEY (not in git)
├── .gitignore             ← /target, .env
├── Cargo.toml             ← + sqlx (runtime-tokio, postgres, macros, migrate), async-trait, dotenvy
├── migrations/
│   ├── 0001_create_dishes.sql
│   └── 0002_create_orders.sql
├── seed.sql               ← Mama's three starting dishes, run by hand
└── src/
    ├── main.rs            ← .env, pool, migrate!, Pg stores into the services
    ├── lib.rs             ← + pub mod db
    ├── db.rs              ← connect (10 connections, 3 s timeout), StoreError
    ├── clock.rs
    ├── http/ ...
    ├── menu/
    │   ├── model.rs       ← i64 ids, portions_left
    │   ├── store.rs       ← async MenuStore; PgMenuStore with checked queries
    │   ├── service.rs     ← async; HasOrders and Store errors
    │   └── handlers.rs    ← await; Store → ApiError::internal, HasOrders → 409
    └── orders/
        ├── model.rs       ← Status: sqlx::Type, ALL, as_str
        ├── store.rs       ← PgOrderStore: the last plate in a transaction; status change in SQL
        ├── service.rs     ← async; NotEnoughPortions; 4 database tests
        └── handlers.rs    ← await; NotEnoughPortions → 422
```

## Common mistakes
<!-- bite: b9535a0c-3e67-45e2-af0b-fc98cfaeeecb -->

1. **Look, then take.** Two requests both see one plate. Look and take in one guarded statement.
2. **Trusting the friendly pre-checks for the decision.** The service's first `get` and availability check can go stale between there and the store call; they exist for a precise message. The guarded `UPDATE` repeats the checks, and it's the one that can't be raced.
3. **A transaction without `commit`.** It rolls back when `tx` is dropped, silently. Every path that should keep its changes must reach `tx.commit()`.
4. **Sending database errors to the client.** `ApiError::internal`; the details go to the log.

## Check your understanding
<!-- bite: 69d4503b-e269-4c41-8cb5-41f43bd221ab -->

Try each one before you open the answer.

1. <!-- q: open id="d9e1fded" -->
   Ada and Bayo order the last plate at once. Walk through what Postgres does with the two guarded `UPDATE`s.

   <details><summary>Answer</summary>

   Both try to update the jollof row. Postgres lets one go first and makes the other wait for its row lock. The first finds `portions_left >= 1`, sets it to 0, and returns the price. When the second gets the row, Postgres checks the `WHERE` again, finds 0, and updates nothing, so no row is returned and Bayo gets `NotEnoughPortions`.

   </details>

2. <!-- q: mcq id="6fd1830f" -->
   In `place_taking_portions`, the plate is taken and then the `INSERT` fails. What happens to the transaction, and why is there no written rollback?

   - [ ] The plate stays taken, and the failed order is simply missing
   - [x] The `?` returns, `tx` is dropped, and its `Drop` rolls everything back, plate included — Rust's ownership does the rollback, so there's nothing to forget
   - [ ] The transaction retries the insert until it succeeds

   <details><summary>Answer</summary>

   The `?` returns the error from the function, `tx` goes out of scope, and its `Drop` rolls the transaction back, including the plate taken by the `UPDATE`. Rust's ownership does the rollback, so there's nothing to forget.

   </details>

3. <!-- q: open id="2a14b485" -->
   Why is "a dish with orders can't be deleted" a `MenuError` variant, when it starts as a database error?

   <details><summary>Answer</summary>

   Because to the customer it's a rule with a clear answer ("mark it unavailable instead"), not a failure. The service recognises the foreign-key violation and turns it into `HasOrders`, a 409, instead of passing up a store error that would become a 500.

   </details>

4. <!-- q: open id="ef5f51b9" -->
   What does `#[sqlx::test]` give each test, and why does it matter for the last-plate test?

   <details><summary>Answer</summary>

   A new, empty database with every migration applied, and a pool to it, deleted afterwards. The last-plate test changes portions and races ten orders; with its own database, no other test's dishes or orders can change the result.

   </details>

5. <!-- q: open id="dd9d933d" -->
   In the last-plate test, why collect the spawned tasks into a `Vec` before awaiting them?

   <details><summary>Answer</summary>

   Because `map` is lazy. Without collecting, each task would be spawned only when the loop got to it, and the loop awaits each one before reaching the next, so the orders would run one after another and never race.

   </details>

## Practice
<!-- bite: 46d60e5c-80a8-4c0e-98e2-7c7807d8d720 -->

1. Add a migration, `0003_dish_description.sql`, adding an optional `description text` column. Run it, then try to build: which queries does the compiler now want you to change, and why only those?
2. Make `GET /menu?available=true` filter in SQL instead of in Rust. ([[backend/frameworks/axum/03-designing-the-api-properly/016-listing-1|Listing 1]] does this properly; try it yourself first.)
3. Write a `#[sqlx::test]` for `MenuService::remove`: a dish with an order gives `HasOrders`, one without is removed.
4. Set `max_connections(1)` in `db::connect`, start the server, and fire twenty orders at once with a `for` loop of `curl ... &`. They all still get an answer. Why, and what would that feel like for customers at lunchtime? (The tests don't use `db::connect`; `#[sqlx::test]` makes its own pool.)
5. Make `PATCH /menu/{id}` with `{"portionsLeft": -1}` get past the door (remove the `validate` rule for a moment) and see what Postgres's `CHECK` does. What does the client get, and is that the right answer?

**Done when** the server runs against Postgres in a container, migrations run at start-up, every query is checked by the compiler, data survives a restart, two orders for the last plate never both succeed, a dish with orders can't be deleted and the client is told why, a database outage is a 500 with the cause only in the log, and `cargo test` passes against fresh databases.

## Before moving on
<!-- bite: 1bcd987c-d1af-4fdd-96f4-03a8b91ae83e -->

Mama Put remembers now. The menu and orders live in PostgreSQL, the compiler checks every query against the real tables, the last plate goes to exactly one customer however many copies of the app are running, and the tests run against real databases of their own.

But there are bigger races still open — restocks sent as totals, edits that must read before they decide — and `GET /menu` still sends every dish, in one go, filtered in Rust after loading them all. With three dishes, that's fine. With the kitchen's order history, it isn't.

**Next:** [[backend/frameworks/axum/02-the-core-backend/014-transactions-and-isolation-1|Transactions and Isolation 1: Lost Updates and Consistent Reads]] — restocks sent as changes, rows locked before deciding, and a summary from one snapshot. **Next (optional detour, anytime):** [[backend/frameworks/axum/02-the-core-backend/013a-do-you-need-an-orm|Optional 013a: Do You Need an ORM?]] — SeaORM and Diesel behind these same store traits, before or after Transactions.

## Related
<!-- bite: a386159d-8d89-47c3-8872-86f1954dd1aa -->

- [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|Previous: Data with PostgreSQL 2: The Pool and a Real Repository]]
- [[backend/frameworks/axum/02-the-core-backend/014-transactions-and-isolation-1|Next: Transactions and Isolation 1]]
- [[backend/frameworks/axum/02-the-core-backend/013a-do-you-need-an-orm|Optional: Do You Need an ORM? (013a–013e)]] — SeaORM and Diesel behind these stores
- [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|The same lesson in net/http]] — pgx, a migration runner by hand, and `BeginFunc`
- [[databases/index|Databases]] — SQL, indexes and transactions from zero
- [[backend/frameworks/axum/02-the-core-backend/006-state-and-dependency-injection|State and Dependency Injection]] — the store traits this lesson fills in

## About this lesson
<!-- bite: 6b52151f-22ff-4b68-959e-6233fddb7259 -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, picture, tagged quiz split from parts 1–2, named lesson links) without running the code again.
- **Level:** Intermediate → Advanced. Lesson 13 of the [[backend/frameworks/axum/index|Axum]] subject. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8, sqlx 0.9 and PostgreSQL 18. Covers services that await their stores, with `StoreError` and a foreign-key violation recognised as the `HasOrders` rule (409, "mark it unavailable instead") and every other store error sent to `ApiError::internal`; the last plate with a guarded `UPDATE` (`portions_left >= quantity`, the row lock, the loser re-checking an empty pot) inside a transaction that rolls back on `Drop`; friendly pre-checks giving precise messages while the guarded statement makes the real decision (`NotEnoughPortions`, 422); status changes guarded in SQL with `ANY`; enums stored as text with `sqlx::Type` and read back with `AS "status: Status"`; two lines changed in the composition root, with `sqlx::migrate!()` running migrations at start-up; a database outage as a 500 whose cause lives only in the log; and `#[sqlx::test]` with a fresh database per test, including a ten-way race for one plate. Tables and migrations are in [[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]]; the pool and checked queries are in [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]].
- **Written:** split from the old lesson *Data with PostgreSQL* into 3 parts on 2026-12-10; this is part 3. Brought to the standard on 2026-12-12.
