---
id: 56fc91f5-ec4b-44f3-b714-c3e594444a63
---

# Transactions and Isolation 2: Write Skew, Serializable and Deadlocks

Mama's kitchen can only have 30 plates waiting at once. Checking "is there room?" means adding up many orders, and the order that would break the rule doesn't exist yet. So what do you lock when there's nothing to lock?

## Before you start
<!-- bite: 58e8c65b-f903-4cbf-afd5-5a62c525a717 -->

You should have `begin_at` with isolation options, the restock route and `SELECT ... FOR UPDATE` from [[backend/frameworks/axum/02-the-core-backend/014-transactions-and-isolation-1|Transactions and Isolation 1]].

After this lesson you will be able to:

1. Recognise write skew: two transactions that each check a rule, both pass, and together break it.
2. Run a transaction at Serializable and retry it when Postgres refuses it — in Rust's loop-and-helper shape, not a closure helper.
3. Explain a deadlock, and avoid it by always locking rows in the same order.

## What write skew is
<!-- bite: 24aabb81-04fe-4f3c-a99b-8d0d66b990f6 -->

**Write skew is when two transactions read the same rows, each decides from what it read that its own change is allowed, and each writes something different. Neither overwrites the other, so no row lock notices, but together they break a rule that each one checked.** It's the race that Read Committed and even Repeatable Read let through.

This is part 2 of 2. We add Mama's kitchen limit, watch it break, fix it with Serializable and a retry, and then meet the other way two transactions can trip over each other: a deadlock.

## Where we stopped
<!-- bite: af2f214f-d102-4bf5-817e-95ca97e12772 -->

Part 1 fixed lost updates by writing changes instead of totals, and by locking a row with `FOR UPDATE` before deciding. Both worked because there was one row that everyone touched: the dish, or the order.

## Think of it like this
<!-- bite: c4769d16-57e8-4f8c-88c2-2cefad1a83ad -->

Mama's rule: no more than 30 plates on the pass at once, or food goes cold before anyone collects it. Two waiters each glance at the pass. Each counts 28 plates. Each thinks "2 more is fine" and puts down 2. Now there are 32.

Neither waiter moved the other's plates. Neither did anything wrong by their own count. The rule broke in the gap between counting and putting down, and it broke because they counted the same thing and added different things.

**Where the picture stops working.** In a kitchen, the second waiter would see the first one's plates land. Two transactions at Repeatable Read each see their own snapshot, taken before the other's plates landed, until both have committed. Only Serializable notices that their two counts can't both have been true.

## Terms used in this lesson
<!-- bite: 2374557b-1550-4f12-990e-5ffdb2c3a106 -->

1. **Write skew**: This is two transactions reading overlapping data, writing different rows, and together breaking a rule each one checked.
2. **Serializable**: This is the isolation level where Postgres guarantees the result is the same as if the transactions had run one after another, in some order. When it can't, it refuses one of them.
3. **Serialization failure**: This is the error Postgres gives the transaction it refuses, with code `40001`. It means "nothing was saved; run me again".
4. **Deadlock**: This is two transactions each holding a lock the other is waiting for. Neither can go on, so Postgres stops one with code `40P01`.

## Step 1: the kitchen limit, and how it breaks
<!-- bite: b41ec772-2db8-4562-b2cf-c9ea10185a0e -->

The rule goes into `place_taking_portions` from [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]], before taking the portions. In `src/orders/store.rs` the limit is one constant, and the store's answer becomes a small outcome enum in `src/orders/model.rs` beside part 1's `ChangeOutcome`:

```rust
/// What placing an order came to, decided inside the transaction.
#[derive(Clone, Debug, PartialEq)]
pub enum PlaceOutcome {
    Placed(Order),
    NotEnough,
    KitchenFull,
    Busy, // refused three times at Serializable: tell the customer to retry
}

pub const KITCHEN_LIMIT: i64 = 30;
```

The decision itself, as the first lines of the transaction body:

```rust
        let plates_waiting: i64 = sqlx::query_scalar!(
            "SELECT coalesce(sum(quantity), 0)::bigint FROM orders WHERE status = 'pending'"
        )
        .fetch_one(&mut **tx)
        .await?;
        if plates_waiting + i64::from(quantity) > KITCHEN_LIMIT {
            return Ok(PlaceOutcome::KitchenFull);
        }
        // ... then the last-plate UPDATE and the INSERT, as before ...
```

and the service turns the outcomes into answers (`KitchenFull` a new `OrderError`, 422 `kitchen-full`: "The kitchen is full right now. Try again in a few minutes.").

Now the lunch rush. 28 plates are waiting. Ada orders 2 jollof and Bayo orders 2 rice, at the same moment, in two transactions:

1. Ada's transaction sums the pending plates: 28. 28 + 2 is fine.
2. Bayo's transaction sums the pending plates: 28. Ada hasn't committed, so he can't see her order. Fine.
3. Ada's takes 2 jollof and inserts her order. Commits.
4. Bayo's takes 2 rice and inserts his order. Commits.

32 plates are waiting. The two transactions touched **different** dish rows and inserted **different** order rows, so no row lock ever made one wait for the other.

Can part 1's tools fix it? Not well. `FOR UPDATE` can lock the pending orders that exist, but the danger is the orders that *don't exist yet*: Ada's new row. (And Postgres doesn't allow `FOR UPDATE` with `sum()` anyway.) Repeatable Read gives each transaction a steadier snapshot, but both snapshots still say 28.

## Seeing write skew
<!-- bite: 0cd158a3-9281-4c00-9b56-fa7a99eeedab -->

Ada's and Bayo's orders against the 30-plate limit, at Read Committed and at Serializable.

![28 plates waiting and a limit of 30: at Read Committed, Ada and Bayo each count 28, each add 2 to different rows, both commit, and 32 plates are waiting; at Serializable, Ada commits, Bayo's commit is refused with 40001, his retry counts 30, and he is told the kitchen is full](../../../images/ax-write-skew.svg)

## Step 2: Serializable, and trying again
<!-- bite: 58940367-24ee-478c-b6c3-85fe0e2f5b7e -->

At **Serializable**, Postgres watches what each transaction read and what each one wrote. If Ada's writes change what Bayo read (his sum), and the two can't be put in an order that would give the same result, it refuses one of them with `40001`. Nothing of that transaction is saved.

That refusal is not a bug. It's Postgres saying "run me again". When Bayo's transaction runs again, Ada's order has committed, the sum says 30, and he gets `kitchen-full`. Correct.

So Serializable always comes with a retry. In languages with ergonomic async closures this is a helper that takes the work as a closure. In Rust, an async closure that borrows the pool and returns a future tied to a transaction's lifetime is genuinely painful — so the retry here is shaped the Rust way instead: **extract the transaction body into its own async method, and loop over `begin → body → commit` in the store method.** Two pieces, both in `src/orders/store.rs`.

First, recognise the refusals worth retrying, in `src/db.rs` beside the other `StoreError` helpers:

```rust
    /// True for the two refusals a Serializable (or deadlocked) transaction
    /// is expected to meet: 40001 serialization failure, 40P01 deadlock.
    /// "Nothing was saved; run me again."
    pub fn is_retryable(&self) -> bool {
        use sqlx::error::DatabaseError as _;
        matches!(&self.0, sqlx::Error::Database(e)
            if e.code() == Some("40001") || e.code() == Some("40P01"))
    }
```

(`use sqlx::error::DatabaseError as _;` brings `code()` into scope for the boxed database error — the `_` means "methods only, no name needed".)

Then the body moves into `place_in_tx` — lesson 013's transaction, unchanged inside, with the kitchen check from step 1 at its head:

```rust
    /// One try at placing an order, inside a transaction the caller began
    /// (and commits or drops). Anything outside the database must stay out:
    /// this may run more than once.
    async fn place_in_tx(
        &self,
        tx: &mut sqlx::Transaction<'_, sqlx::Postgres>,
        dish_id: i64,
        quantity: i32,
    ) -> Result<PlaceOutcome, StoreError> {
        let plates_waiting: i64 = sqlx::query_scalar!(
            "SELECT coalesce(sum(quantity), 0)::bigint FROM orders WHERE status = 'pending'"
        )
        .fetch_one(&mut **tx)
        .await?;
        if plates_waiting + i64::from(quantity) > KITCHEN_LIMIT {
            return Ok(PlaceOutcome::KitchenFull);
        }

        let price = sqlx::query_scalar!(
            "UPDATE dishes SET portions_left = portions_left - $2
              WHERE id = $1 AND available AND portions_left >= $2
              RETURNING price_naira",
            dish_id,
            quantity
        )
        .fetch_optional(&mut **tx)
        .await?;
        let Some(price) = price else { return Ok(PlaceOutcome::NotEnough) };

        let order = sqlx::query_as!(
            Order,
            r#"INSERT INTO orders (dish_id, quantity, total_naira, status) VALUES ($1, $2, $3, 'pending')
                RETURNING id, dish_id, quantity, total_naira, status AS "status: Status""#,
            dish_id,
            quantity,
            price * i64::from(quantity)
        )
        .fetch_one(&mut **tx)
        .await?;
        Ok(PlaceOutcome::Placed(order))
    }
```

(`&mut **tx`: `tx` is `&mut Transaction`; `*tx` is the transaction, `**tx` is the connection inside it — the same `&mut *tx` from lesson 013, one more star for the extra reference.)

And the trait method becomes the loop:

```rust
    async fn place_taking_portions(
        &self,
        dish_id: i64,
        quantity: i32,
    ) -> Result<PlaceOutcome, StoreError> {
        for attempt in 1..=3 {
            let mut tx = db::begin_at(&self.pool, db::Isolation::Serializable, false).await?;
            match self.place_in_tx(&mut tx, dish_id, quantity).await {
                Ok(outcome) => {
                    tx.commit().await?;
                    return Ok(outcome);
                }
                Err(e) if e.is_retryable() && attempt < 3 => {
                    // tx drops here: rolled back, nothing saved. Wait, then retry whole.
                    tokio::sleep(std::time::Duration::from_millis(20 * 2u64.pow(attempt))).await;
                }
                Err(e) if e.is_retryable() => return Ok(PlaceOutcome::Busy),
                Err(e) => return Err(e),
            }
        }
        unreachable!("the loop always returns by attempt 3")
    }
```

Attempts wait 40 ms, then 80 ms (`20 × 2^attempt` for attempts 1 and 2). If all three tries are refused, the outcome is `Busy`, and the service turns it into `409 busy-try-again`: "Lots of orders right now. Please try again." — a refusal the app can retry, instead of a 500.

## Step 2: rules for the retry
<!-- bite: 4219afce-c0ea-48f3-8d82-119605a7875c -->

The retry is simple, but it has rules, and breaking them brings the races back.

1. **The whole transaction runs again, from `BEGIN`.** Not just the last statement. The sum must be read again, or the retry decides from the old 28. The loop above guarantees it: `place_in_tx` starts at the sum.
2. **Nothing outside the database happens inside `place_in_tx`.** No email, no call to Paystack, no message to a queue. A retried transaction would do it twice. Do those after the commit (Background Jobs and Queues 1 and Splitting Out a Microservice 2 show the safe ways).
3. **Few tries, with a growing wait.** Like the retries in Calling Other Services Safely 1 later: two busy transactions that retry at the same instant just clash again. (That lesson adds random jitter; here the wait only grows — enough, because Serializable refusals at Mama Put's scale are rare.)
4. **Every transaction that can break the rule must be Serializable.** Postgres only checks Serializable transactions against each other. Part 1's `change_quantity`, which can add plates, gets the kitchen check and the same loop: extract `change_in_tx` the same way, run it under Serializable, and check `waiting - this order's old quantity + new quantity > 30 → KitchenFull` right after the `FOR UPDATE` read (the sum must not double-count the order being edited). Its outcome enum gains `KitchenFull` and `Busy` beside part 1's four. The kitchen marking orders ready only *lowers* the load, so it can stay at Read Committed.

There's a second way to protect this rule: keep one row with the number of pending plates, and change it with the last-plate trick (`UPDATE kitchen SET pending = pending + $1 WHERE pending + $1 <= 30`). Then the rule lives on one row, and plain row locks are enough. It's faster under heavy load, but every path that changes pending plates must remember to update that row. Serializable needs no extra bookkeeping. For Mama Put's traffic, Serializable is the simpler choice.

## Step 3: two transactions waiting for each other
<!-- bite: ac4d77c3-6f1d-40e5-9ca8-fcbe011d53de -->

The kitchen tablet now restocks several dishes at once at the start of a shift: `POST /menu/restock` with `[{"dishId": 1, "add": 10}, {"dishId": 2, "add": 5}]`, in one transaction, one `UPDATE` per dish.

Tunde's tablet sends jollof then rice. Kemi's sends rice then jollof. At the same moment:

1. Tunde's transaction updates jollof and holds its row lock.
2. Kemi's transaction updates rice and holds its row lock.
3. Tunde's now wants rice. Kemi holds it, so he waits.
4. Kemi's now wants jollof. Tunde holds it, so she waits.

Each waits for the other, forever. That's a **deadlock**. Postgres checks for one after a second of waiting (its `deadlock_timeout`), finds the circle, and stops one transaction with `40P01`. The other carries on.

The retry loop would cope, since `40P01` is in `is_retryable`. Better is never to deadlock. A deadlock needs two transactions taking the same locks **in different orders**, so the fix is to always take them in the same order — sorted by dish id, in the store, so no caller can forget:

```rust
    /// Restock many dishes in one transaction, locking in id order.
    async fn restock_many(&self, items: &[(i64, i32)]) -> Result<Vec<Dish>, StoreError> {
        let mut sorted: Vec<(i64, i32)> = items.to_vec();
        sorted.sort_by_key(|(id, _)| *id);
        let mut tx = self.pool.begin().await?;
        let mut dishes = Vec::new();
        for (id, add) in sorted {
            let dish = sqlx::query_as!(
                Dish,
                "UPDATE dishes SET portions_left = portions_left + $2 WHERE id = $1
                 RETURNING id, name, price_naira, available, special, portions_left",
                id,
                add
            )
            .fetch_optional(&mut *tx)
            .await?;
            if let Some(dish) = dish {
                dishes.push(dish);
            }
        }
        tx.commit().await?;
        Ok(dishes)
    }
```

on the `MenuStore` trait, behind `POST /menu/restock` on the kitchen router with a `Vec` of part 1's restock items (`#[validate(nested)]` on the `Vec` field, each item checked by the same rules). Note the route shape first: `POST /menu/restock` beside `POST /menu/{id}/restock` — the exact segment `restock` beats the `{id}` capture for this path, the precedence from Routing and Extractors, now load-bearing in the other direction. And a restock that would take a pot below zero is refused mid-batch by the `CHECK`, rolling the whole batch back — the `BadCorrection` answer from part 1, for the whole tablet load or none of it.

Now both tablets lock jollof (id 1) first. Kemi's transaction waits at jollof, *before* it holds rice, so Tunde can finish. Waiting, not deadlocking.

## Seeing the deadlock
<!-- bite: e0833301-f6ec-4b9b-a9d3-420bcc8fbef9 -->

Two batch restocks, in opposite orders and in the same order.

![Tunde's batch locks jollof then wants rice while Kemi's locks rice then wants jollof: each waits for the other in a circle until Postgres stops one with 40P01 after a second; sorted by dish id, both lock jollof first, so Kemi waits before holding anything and Tunde finishes](../../../images/ax-deadlock.svg)

## Step 4: testing a race
<!-- bite: 183776c4-9fdc-4459-a025-7d0c4d4fae60 -->

A race needs two connections and a pause in the middle, or it passes by luck. Testing 2 sets up the database tests properly; here is the test that proves Serializable earns its place, at the bottom of `src/orders/store.rs`:

```rust
#[cfg(test)]
mod race {
    use super::*;
    use sqlx::error::DatabaseError as _;

    fn code_of(err: &sqlx::Error) -> Option<String> {
        match err {
            sqlx::Error::Database(e) => e.code().map(str::to_owned),
            _ => None,
        }
    }

    #[sqlx::test]
    async fn serializable_refuses_the_second_of_two_orders_that_break_the_limit(pool: PgPool) {
        // Two dishes, so the two orders touch different rows (write skew needs that).
        sqlx::query("INSERT INTO dishes (name, price_naira, available, special, portions_left)
                     VALUES ('Jollof rice', 1500, true, false, 40), ('Beans and plantain', 1200, true, false, 40)")
            .execute(&pool).await.unwrap();

        let mut ada = pool.acquire().await.unwrap();
        let mut bayo = pool.acquire().await.unwrap();
        let sum = "SELECT coalesce(sum(quantity), 0)::bigint FROM orders WHERE status = 'pending'";

        sqlx::query("BEGIN ISOLATION LEVEL SERIALIZABLE").execute(&mut *ada).await.unwrap();
        sqlx::query("BEGIN ISOLATION LEVEL SERIALIZABLE").execute(&mut *bayo).await.unwrap();
        let _: i64 = sqlx::query_scalar(sum).fetch_one(&mut *ada).await.unwrap();
        let _: i64 = sqlx::query_scalar(sum).fetch_one(&mut *bayo).await.unwrap(); // both have now read the load

        sqlx::query("INSERT INTO orders (dish_id, quantity, total_naira) VALUES (1, 2, 3000)")
            .execute(&mut *ada).await.unwrap();
        sqlx::query("COMMIT").execute(&mut *ada).await.unwrap();

        // Bayo's insert or his commit is refused: Postgres may notice at either one.
        let refused = async {
            sqlx::query("INSERT INTO orders (dish_id, quantity, total_naira) VALUES (2, 2, 2400)")
                .execute(&mut *bayo).await?;
            sqlx::query("COMMIT").execute(&mut *bayo).await
        }.await;
        let err = refused.unwrap_err();
        assert_eq!(code_of(&err).as_deref(), Some("40001"));
    }
}
```

The two `BEGIN`s and the two sums happen before either insert, exactly the moment the race needs. The block wraps Bayo's two statements so the test passes whichever of them Postgres refuses. Run it at Read Committed (change both `BEGIN`s, and the limit check with them) and the assertion fails: both commit, 32 waiting. That failing version is worth seeing once. (`#[sqlx::test]` gives the test its own fresh database — the dishes come from the setup lines above, not from a seed.)

## The Rust in this lesson
<!-- bite: d08f0d6b-633e-4186-b73b-a28e4d8cd80c -->

1. **`e.code() == Some("40001")`** with `use sqlx::error::DatabaseError as _;`: asking a boxed database error for its SQLSTATE, for exactly two codes worth retrying.
2. **Extract-`_in_tx` + a `for attempt in 1..=3` loop**: the retry shape Rust prefers over an async-closure helper — the body is a plain async method, the loop owns `begin`, `commit` and the wait.
3. **`&mut **tx`**: transaction → connection, through an extra reference. One star per level of borrowing, nothing hidden.
4. **`20 * 2u64.pow(attempt)` with `tokio::sleep`**: the growing wait (40 ms, 80 ms), awaited so the worker is free while waiting.
5. **`sorted.sort_by_key(|(id, _)| *id)` on a cloned `Vec`**: lock order enforced in the store, whatever order the tablet sent.
6. **`pool.acquire()` + raw `BEGIN`/`COMMIT` SQL**: two named connections for a race test — a pool would happily lend the same connection twice in disguise.

## Your project so far
<!-- bite: f394fb04-d897-4ac0-a8d7-ad4e73b31aca -->

```text
mama-put/
└── src/
    ├── db.rs               ← + StoreError::is_retryable (40001, 40P01)
    ├── menu/
    │   ├── store.rs        ← + restock_many: locks dishes in id order, one transaction
    │   └── handlers.rs     ← POST /menu/restock (kitchen, a Vec of items)
    └── orders/
        ├── model.rs        ← + PlaceOutcome (Placed/NotEnough/KitchenFull/Busy); KITCHEN_LIMIT
        ├── store.rs        ← place_in_tx + Serializable loop; kitchen check in place and change_quantity;
        │                      race test at the bottom
        └── service.rs      ← 422 kitchen-full, 409 busy-try-again
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 01f4c028-da63-4a3d-a6ca-6eef127c60a8 -->

1. **Using Serializable without a retry.** Refusals are normal at Serializable. Without the loop, they reach customers as errors.
2. **Retrying only the last statement.** The decision was made from an earlier read. Run the whole transaction again — `place_in_tx` starts at the sum.
3. **Side effects inside `place_in_tx`.** The email goes out twice. Send after commit.
4. **Making only some of the rule's transactions Serializable.** Postgres only checks Serializable transactions against each other. Every path that can add plates — place and change — needs it.
5. **Locking the same rows in different orders.** That's how deadlocks are made. Sort first, in the store, where no caller can forget.

## Check your understanding
<!-- bite: c0684d2d-6e05-4a9d-a0e7-6e6640dfd7da -->

Try each one before you open the answer.

1. <!-- q: open id="87bcba9e" -->
   28 plates are waiting, and the limit is 30. Ada orders 2 jollof and Bayo orders 2 rice at the same moment, at Read Committed. Why doesn't a row lock stop them both getting through?

   <details><summary>Answer</summary>

   They lock different rows: Ada's takes the jollof row and inserts her own order, Bayo's takes the rice row and inserts his. Neither ever waits for the other. Each counted 28 before the other committed, so each check passed, and 32 plates end up waiting.

   </details>

2. <!-- q: mcq id="a04190a8" -->
   At Serializable, Bayo's transaction is refused with `40001`. What should the code do?

   - [x] Run the whole transaction again from `BEGIN`, a few times at most
   - [ ] Run only the failed `INSERT` again
   - [ ] Tell Bayo his order was placed
   - [ ] Switch to Read Committed and try again

   <details><summary>Answer</summary>

   Run the whole transaction again. Nothing was saved, and the retry must read the sum again: it will now see Ada's order, count 30, and answer `kitchen-full`. In this codebase that is the loop calling `place_in_tx` from its first line.

   </details>

3. <!-- q: open id="1786fb1e" -->
   Why must no email be sent inside `place_in_tx`?

   <details><summary>Answer</summary>

   Because that method can run more than once. If the first try sends an email and is then refused with `40001`, the retry sends it again, even though only one order was saved. Anything outside the database happens after the commit.

   </details>

4. <!-- q: mcq id="7f46064a" -->
   Tunde's batch locks jollof then rice. Kemi's locks rice then jollof. What stops them deadlocking?

   - [x] Sorting each batch by dish id, so both lock jollof first
   - [ ] Running both at Serializable
   - [ ] A longer `deadlock_timeout`
   - [ ] Using `FOR UPDATE` on both dishes

   <details><summary>Answer</summary>

   A deadlock needs the same locks taken in different orders. Sorted, both take jollof first, so Kemi waits before she holds anything, and Tunde can finish. Serializable or `FOR UPDATE` would still take the locks in opposite orders.

   </details>

5. <!-- q: gap id="45b0d93a" answers="40001" -->
   The Postgres error code for a serialization failure, which means "nothing was saved; run me again", is ___.

   <details><summary>Answer</summary>

   `40001`. A deadlock is `40P01`. `is_retryable` retries both.

   </details>

6. <!-- q: open id="36dce13c" -->
   Part 1's `change_quantity` can raise an order from 2 plates to 6. Does it need to be Serializable too? Why?

   <details><summary>Answer</summary>

   Yes. It adds plates to the kitchen, so it can break the 30-plate limit with a new order placed at the same moment. Postgres only checks Serializable transactions against each other, so every path that can add plates must check the limit and run at Serializable — with the edited order's own old quantity subtracted from the sum.

   </details>

## Practice
<!-- bite: 85785f12-c41d-440f-afb6-506a0356bc07 -->

1. Add the kitchen limit to `place_taking_portions` and `change_quantity`, both through the Serializable loop.
2. Add `POST /menu/restock` for a batch, sorted by id in the store.
3. Write the race test, run it, then change both `BEGIN`s to Read Committed and watch it fail.
4. With 28 plates waiting, send 10 orders of 2 plates at once with `curl ... &`.

**Done when** the race test passes at Serializable and fails at Read Committed; the 10 parallel orders leave exactly 30 plates waiting, with one `201` and the rest `kitchen-full` or `busy-try-again`; and two opposite batch restocks run together ten times without a `40P01` in the logs.

## Before moving on
<!-- bite: 85cae7af-beba-4656-bb83-ab515e4bc3ea -->

Mama Put now keeps rules that span many rows: the kitchen never has more than 30 plates waiting, even at the lunch rush, and batch restocks never deadlock.

Meanwhile the orders keep coming. Soon there are thousands, and the kitchen screen still asks for `GET /orders`, all of them at once.

**Next:** [[backend/frameworks/axum/03-designing-the-api-properly/016-listing-1|Pagination, Filtering, Searching, Sorting and Field Selection 1]]. Filters, search, sort, field selection and page numbers, built safely on top of SQL.

## Related
<!-- bite: 99914711-4486-47af-ab2d-99645af45cc4 -->

- [[backend/05-database-internals/10-isolation-levels-2/index|Isolation Levels 2]]: write skew and the retry, stepped through on two connections
- [[databases/index|Databases]]: how Postgres's Serializable works inside
- [[backend/frameworks/axum/02-the-core-backend/014-transactions-and-isolation-1|Previous: Transactions and Isolation 1]]

## About this lesson
<!-- bite: e4d4f408-9aaf-4a16-a1a0-d41e90404e93 -->

- **Not run yet:** written on 2026-12-12 without executing code. Listed with the live checks for this batch; follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line.
- **Level:** Intermediate → Advanced. Lesson 15, part 2 of 2 on transactions and isolation, in [[backend/frameworks/axum/index|Axum]]. Covers write skew on a rule across many rows (the 30-plate kitchen limit), Serializable with a whole-transaction retry in the Rust loop-and-extracted-method shape (`place_in_tx`, `is_retryable`, 40/80 ms waits, `Busy` after three refusals), the single-counter-row alternative, deadlocks and locking in a fixed order (`restock_many` sorted in the store), and testing a race with two connections under `#[sqlx::test]`. Written against sqlx 0.9 and PostgreSQL 18.
