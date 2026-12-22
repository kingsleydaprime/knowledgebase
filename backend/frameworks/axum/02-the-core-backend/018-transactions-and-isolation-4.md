---
id: 166cad4c-05dd-471e-8b41-a65812453f44
---

# Transactions and Isolation 4: Deadlocks and Testing a Race

**A deadlock is two transactions each holding a lock the other is waiting for, in a circle: neither can go on, so Postgres stops one of them (error `40P01`) and its whole transaction rolls back.**

## Before you start
<!-- bite: 5f3cf866-4b46-4d45-8f81-aed3beb81335 -->

You should have write skew, Serializable with the whole-transaction retry, and the kitchen limit from [[backend/frameworks/axum/02-the-core-backend/017-transactions-and-isolation-3|Transactions and Isolation 3]].

After this lesson you will be able to:

1. Explain a deadlock, and avoid it by always locking rows in the same order — sorted in the store, whatever the caller sent.
2. Test a race on two named connections under `#[sqlx::test]`, and watch the same test fail at Read Committed.

## What a deadlock is
<!-- bite: 2eb750cb-9ab4-4574-a429-e6d4498d3b72 -->

Serializable and its retry now keep Mama's 30-plate rule, even at the lunch rush. But restocking a batch locks two dishes at once — and two staff can lock them in opposite orders, each waiting for a lock the other holds. What happens then, and how do you test a race like this without waiting for lunch? **Given one ordering everywhere, the circle can never form.**

This is part 4 of 4 on transactions and isolation. Here batch restocks lock in a fixed order so they cannot circle, and a two-connection test proves the Serializable fix from [[backend/frameworks/axum/02-the-core-backend/017-transactions-and-isolation-3|Transactions and Isolation 3]] actually races.

## Where we stopped
<!-- bite: 7358ffa5-daa0-4afc-b80e-43a9034b038a -->

[[backend/frameworks/axum/02-the-core-backend/017-transactions-and-isolation-3|Transactions and Isolation 3]] ended with the retry loop: at Serializable one of two conflicting transactions is refused with `40001`, runs again from the top, and the kitchen limit holds. Everything in it locked at most one dish at a time. Batch restock locks several — and with several locks, *order* becomes a new way to wait forever.

## Terms used in this lesson
<!-- bite: afd9d48a-1359-490a-b072-d25c24a8824c -->

1. **Deadlock**: This is two transactions each holding a lock the other is waiting for. Neither can go on, so Postgres stops one with code `40P01`.
2. **Lock ordering**: This is one agreed order for taking locks — here, dish id ascending — followed by every transaction, every time. Two transactions taking locks in the same order cannot form a wait circle.
3. **Two-connection race test**: This is a `#[sqlx::test]` that acquires two named connections from the pool and drives two transactions step by step by hand (`pool.acquire()` plus raw `BEGIN`/`COMMIT`), instead of hoping two pooled calls interleave kindly.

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
<!-- bite: 9e194737-3cb1-4ce3-81df-61b80befc22d -->

1. **`sorted.sort_by_key(|(id, _)| *id)` on a cloned `Vec`**: lock order enforced in the store, whatever order the tablet sent.
2. **`pool.acquire()` + raw `BEGIN`/`COMMIT` SQL**: two named connections for a race test — a pool would happily lend the same connection twice in disguise.

## Your project so far
<!-- bite: 30e7138d-3ebe-41e0-821a-406342061dba -->

```text
mama-put/
└── src/
    ├── db.rs               ← is_retryable now also covers 40P01
    ├── menu/
    │   ├── store.rs        ← + restock_many: locks dishes in id order, one transaction
    │   └── handlers.rs     ← POST /menu/restock (kitchen, a Vec of items)
    └── orders/
        └── store.rs        ← + two-connection race test at the bottom
```

Only the changed files are shown.

## Common mistakes
<!-- bite: e52f6fd1-b984-4430-bab2-4c32cb356db7 -->

1. **Locking the same rows in different orders.** That's how deadlocks are made. Sort first, in the store, where no caller can forget.
2. **Trusting the caller to send items sorted.** The next caller won't. The store sorts its clone before locking anything.
3. **Testing a race with two `pool.begin()` calls.** The pool may hand back the same connection in disguise, and you'd be testing one transaction against itself. Acquire two named connections.

## Check your understanding
<!-- bite: 78c581ea-14f5-4f9d-81e6-55c74af5170e -->

Try each one before you open the answer. (The write-skew and retry questions are [[backend/frameworks/axum/02-the-core-backend/017-transactions-and-isolation-3|Transactions and Isolation 3]]'s quiz now.)

1. <!-- q: mcq id="7f46064a" -->
   Tunde's batch locks jollof then rice. Kemi's locks rice then jollof. What stops them deadlocking?

   - [x] Sorting each batch by dish id, so both lock jollof first
   - [ ] Running both at Serializable
   - [ ] A longer `deadlock_timeout`
   - [ ] Using `FOR UPDATE` on both dishes

   <details><summary>Answer</summary>

   A deadlock needs the same locks taken in different orders. Sorted, both take jollof first, so Kemi waits before she holds anything, and Tunde can finish. Serializable or `FOR UPDATE` would still take the locks in opposite orders.

   </details>

2. <!-- q: gap id="84aeb4a8" answers="40P01" -->
   The Postgres error code for a deadlock — a transaction stopped because it waited in a circle — is ___.

   <details><summary>Answer</summary>

   `40P01`. A serialization failure is `40001`. `is_retryable` retries both, because in each case nothing was saved and running the whole transaction again is safe.

   </details>

3. <!-- q: open id="c443cd57" -->
   Why sort the batch in `restock_many` (the store) instead of asking tablets to send items in id order?

   <details><summary>Answer</summary>

   Because the ordering is a correctness rule of the locking, not a courtesy. A caller that forgets — a new tablet, a script, a tired developer — reintroduces opposite lock orders and deadlocks. Sorting a clone in the store makes the rule hold whatever arrives.

   </details>

4. <!-- q: open id="ce765471" -->
   The race test acquires two connections with `pool.acquire()` and raw `BEGIN` instead of two `pool.begin()` calls. Why?

   <details><summary>Answer</summary>

   A pool lends connections by availability, not by identity you control step by step, and anything it already lent you it simply won't lend again — but the test needs two specific, simultaneously open transactions driven in an exact order. Named acquired connections plus raw `BEGIN`/`COMMIT` make the interleaving the test's, not the pool's.

   </details>

5. <!-- q: open id="d4267cec" -->
   The race test passes at Serializable and fails when both `BEGIN`s are changed to Read Committed. What exactly does each result prove?

   <details><summary>Answer</summary>

   At Read Committed both transactions count under 30 and both commit — 32 waiting — so the rule breaks: that's write skew, reproduced on demand. At Serializable the same steps refuse one transaction with `40001`, its retry counts the other's plates, and the limit holds. The pair proves Serializable (not luck, not timing) is what keeps the rule.

   </details>

## Practice
<!-- bite: c7279178-09cc-46a6-ab50-de55de6a23a7 -->

1. Add `POST /menu/restock` for a batch, sorted by id in the store.
2. Write the race test, run it, then change both `BEGIN`s to Read Committed and watch it fail.

**Done when** the race test passes at Serializable and fails at Read Committed; and two opposite batch restocks run together ten times without a `40P01` in the logs.

## Before moving on
<!-- bite: 7c7b0a73-e06c-493f-8187-ae226ad389ad -->

Mama Put now keeps rules that span many rows: the kitchen never has more than 30 plates waiting, even at the lunch rush, batch restocks never deadlock because they lock in one order, and a two-connection test stands guard over the race.

Meanwhile the orders keep coming. Soon there are thousands, and the kitchen screen still asks for `GET /orders`, all of them at once.

**Next:** [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-1|Pagination, Filtering, Searching, Sorting and Field Selection 1: The Query Contract]]. One careful list at a time: filters, search, sort, field selection and page numbers, built safely on top of SQL.

## Related
<!-- bite: bbddca63-b3d1-42e9-bdc1-b7a85ad9cc00 -->

- [[backend/05-database-internals/10-isolation-levels-2/index|Isolation Levels 2]]: write skew and the retry, stepped through on two connections
- [[databases/index|Databases]]: how Postgres's Serializable works inside
- [[backend/frameworks/axum/02-the-core-backend/017-transactions-and-isolation-3|Previous: Transactions and Isolation 3]]

## About this lesson
<!-- bite: 1a72dfac-d798-412e-9a93-948afb841b56 -->

- **Not run yet:** written on 2026-12-12 without executing code. Listed with the live checks for the transactions batch; follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line.
- **Level:** Intermediate → Advanced. Lesson 18, part 4 of 4 on transactions and isolation, in [[backend/frameworks/axum/index|Axum]]. Covers deadlocks and locking in a fixed order (`restock_many` sorted in the store, `40P01` retried beside `40001`), and testing a race with two connections under `#[sqlx::test]` — passing at Serializable, failing at Read Committed. Write skew and the retry loop are in [[backend/frameworks/axum/02-the-core-backend/017-transactions-and-isolation-3|Transactions and Isolation 3]]. Written against sqlx 0.9 and PostgreSQL 18.
- **Written:** split from the old Transactions and Isolation 2 on 2026-12-12 (his call, over the ~3,300-word rule): its steps 3–4 became this lesson, as part 4 of 4.
