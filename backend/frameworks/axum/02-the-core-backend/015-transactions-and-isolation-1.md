---
id: 9d49bdb3-1b69-42f7-a486-bc3973bc04bb
---

# Transactions and Isolation 1: Lost Updates and Row Locks

**Isolation is how much one transaction is allowed to see of the others running at the same time.**

## Before you start
<!-- bite: 8d99d48d-d365-498a-8d9a-667cb8205d6b -->

You should have Postgres, a pooled transaction with rollback on `Drop`, and the last-plate `UPDATE` from [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]].

After this lesson you will be able to:

1. Spot a lost update, and fix it with an update that works from the current value.
2. Lock a row with `SELECT ... FOR UPDATE` when the code must read it before deciding.

## What isolation is
<!-- bite: b665b1ba-7283-45f0-a61c-5937cd9ac4bf -->

The last plate now goes to exactly one customer. But that was one race, on one row, fixed with one `UPDATE`. What happens when two staff restock the same pot at the same moment, or two customers edit the same pending order? **Postgres lets you choose a level per transaction: Read Committed (the default), Repeatable Read, or Serializable. The higher the level, the more it behaves as if each transaction ran alone, and the more often Postgres has to refuse one and ask you to try again.** A transaction makes its own changes all-or-nothing ([[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]). Isolation is about everyone else's changes, arriving in the middle of yours.

This is part 1 of 4. Here we fix two races that Read Committed allows — a lost restock and a double-edited order. [[backend/frameworks/axum/02-the-core-backend/016-transactions-and-isolation-2|Transactions and Isolation 2]] gives the kitchen a summary whose numbers agree, and parts 3–4 meet a rule no single row can protect, and Serializable.

## Where we stopped
<!-- bite: 18b06209-8987-4430-9892-165ab4071fa3 -->

Data with PostgreSQL 1–3 made Mama Put's data last, and the last-plate `UPDATE` made "look and take" one step. Every query ran through `pool.begin()` at the default level, **Read Committed**, and for that one statement it was enough.

But Mama Put now has three more jobs that read and then write: staff restocking the pot, customers changing a pending order, and the kitchen reading its numbers for the day.

## Think of it like this
<!-- bite: 3f84e6b0-1bc1-4f9b-85af-322bcc8a5b12 -->

Mama has one notebook where she writes how many plates are left. Tunde cooks 10 more plates of jollof. He looks: "3 left". He goes to wash his hands. Meanwhile Kemi cooks 5 more, looks ("3 left"), and writes "8". Tunde comes back and writes "13". The pot holds 18 plates; the notebook says 13. Five plates vanished from the books, though nobody ate them.

The fix is to stop writing the answer and start writing the change: "add 10", "add 5". Whoever writes second adds to what's there *now*.

**Where the picture stops working.** In Mama's notebook, Kemi can see Tunde's pen hovering. A database transaction can't see another one's work until it commits, and at Read Committed each statement sees the latest committed value, not the value your earlier statement saw. That gap between two statements is where every race in this lesson lives.

## Terms used in this lesson
<!-- bite: e9ab85ef-d46f-4577-a81a-21d7d6814d0f -->

1. **Isolation level**: This is the setting that decides what a transaction sees of other transactions' committed changes while it runs.
2. **Read Committed**: This is Postgres's default level. Each statement sees everything committed before that statement started, so two statements in one transaction can see different data.
3. **Lost update**: This is when two transactions read the same value, each computes a new one, and the second write silently replaces the first.
4. **Row lock**: This is a mark Postgres puts on a row being changed (or read with `FOR UPDATE`). Another transaction that wants to change or lock the same row waits until the first commits or rolls back.

## Step 1: the lost restock
<!-- bite: f8c72291-223c-4f11-b7d5-460b281a7cae -->

Today staff restock with the `PATCH /menu/{id}` from [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]], sending the new total: `{"portionsLeft": 13}`. The kitchen tablet works it out itself: read the dish, add what was cooked, send the result. That's the notebook story exactly. Two tablets, two reads of `3`, two writes, one lost.

Nothing is wrong with each request on its own. The problem is that **the client did the arithmetic on a value that was already stale when it arrived**. No isolation level on the server fixes that, because the read and the write are two separate requests.

The fix is a route that sends the *change*, and SQL that adds it to whatever is there at the moment of writing:

```sql
UPDATE dishes
   SET portions_left = portions_left + $2
 WHERE id = $1
RETURNING *
```

`portions_left + $2` is worked out by Postgres while it holds the row lock. If Tunde's update runs first, Kemi's waits for it, then adds 5 to 13. Nothing is lost.

On the trait, one new method in `src/menu/store.rs`:

```rust
    /// Add (or, with a negative number, remove) portions. `None` = no such dish.
    async fn restock(&self, id: i64, add: i32) -> Result<Option<Dish>, StoreError>;
```

and in `PgMenuStore` it is one checked statement:

```rust
    async fn restock(&self, id: i64, add: i32) -> Result<Option<Dish>, StoreError> {
        let dish = sqlx::query_as!(
            Dish,
            "UPDATE dishes SET portions_left = portions_left + $2 WHERE id = $1
             RETURNING id, name, price_naira, available, special, portions_left",
            id,
            add
        )
        .fetch_optional(&self.pool)
        .await?;
        Ok(dish)
    }
```

The request body, in `src/menu/handlers.rs`. Up to 200 plates at a time, and a negative number is allowed, so staff can correct a miscount — but never zero:

```rust
/// `POST /menu/{id}/restock`'s body: the change, never the new total.
#[derive(Deserialize, Validate)]
struct RestockBody {
    #[validate(
        range(min = -200, max = 200, message = "must be from -200 to 200"),
        custom(function = "not_zero")
    )]
    add: i32,
}

fn not_zero(value: &i32) -> Result<(), ValidationError> {
    if *value != 0 { Ok(()) } else { Err(ValidationError::new("zero")) }
}
```

`#[validate(custom(function = "not_zero"))]` is the same door from [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-1|Listing 1]]'s `known_sort`, on a number this time: our own rule, reported with the others in the one 400.

The service, in `src/menu/service.rs`, turns the two PostgreSQL answers into Mama Put answers. A correction that would take the pot below zero is refused by the `CHECK (portions_left >= 0)` from [[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]], so `StoreError` first learns to recognise that refusal, in `src/db.rs`:

```rust
    /// True when a CHECK constraint refused the row (Postgres 23514).
    pub fn is_check_violation(&self) -> bool {
        matches!(&self.0, sqlx::Error::Database(e) if e.is_check_violation())
    }
```

```rust
    pub async fn restock(&self, id: i64, add: i32) -> Result<Dish, MenuError> {
        match self.store.restock(id, add).await {
            Ok(Some(dish)) => Ok(dish),
            Ok(None) => Err(MenuError::NotFound(id)),
            Err(e) if e.is_check_violation() => Err(MenuError::BadCorrection),
            Err(e) => Err(e.into()),
        }
    }
```

with one new variant, `MenuError::BadCorrection` ("that correction would take portions below zero"), mapped in the handler's `From` to `(StatusCode::UNPROCESSABLE_ENTITY, "not-enough-portions", "That correction would empty the pot")` — the same code an order that asks too much gets, because it is the same fact.

The route goes on the kitchen router in `src/menu/mod.rs`, beside the other writes, behind the staff key:

```rust
.route("/menu/{id}/restock", post(restock))
```

```rust
async fn restock(
    State(menu): State<MenuService>,
    Path(id): Path<i64>,
    ValidatedJson(body): ValidatedJson<RestockBody>,
) -> Result<Data<Dish>, ApiError> {
    Ok(Data(menu.restock(id, body.add).await?))
}
```

(`post`, `Path` and `ValidatedJson` are the imports the menu handlers already have; `Json` stays last among the extractors, as Routing and Extractors taught.)

## Seeing the lost restock
<!-- bite: cbafe7ce-96ab-4d44-aacf-94ebc5f3b80a -->

Tunde's and Kemi's restocks, sent as totals and sent as changes.

![Two staff restock jollof, which has 3 portions: sent as totals, both read 3, Tunde writes 13 and Kemi writes 8, so the pot shows 8 instead of 18; sent as changes, Kemi's update waits for Tunde's row lock, then adds 5 to 13, giving 18](../../../images/ax-lost-restock.svg)

## Step 2: when the code has to read first
<!-- bite: bb75fa84-417c-42ff-bdec-8a30065224de -->

Some changes can't be written as one `UPDATE`, because the code needs to look before it decides. Customers can now change a pending order: `PATCH /orders/{id}` with a new quantity. The steps are:

1. Read the order: its dish, its quantity, and whether it's still pending.
2. Work out the difference: from 2 plates to 3 means take 1 more portion; from 3 to 1 means give 2 back.
3. Take or give back that many portions, and save the new quantity.

Two edits at once, from a phone that sent twice or two family members on one account, both read "2 plates", both work out their difference from 2, and the pot ends up wrong. That's a lost update again, inside our own code.

The fix is to lock the order row when we read it, with `SELECT ... FOR UPDATE`. The second edit's `SELECT` then waits until the first edit commits, and reads the new quantity.

The store's answer needs a shape a service can match on, so the outcome type lives in `src/orders/model.rs` beside `Order`:

```rust
/// What changing an order's quantity came to, decided inside the transaction.
#[derive(Clone, Debug, PartialEq)]
pub enum ChangeOutcome {
    Changed(Order),
    NotFound,
    TooLate,    // no longer pending
    NotEnough,  // the pot cannot cover the difference
}
```

and the method joins the `OrderStore` trait. In `PgOrderStore`, [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s transaction pattern carries it: begin, lock-read, guarded statement, write, commit — with every early return dropping `tx` into a rollback:

```rust
    async fn change_quantity(&self, id: i64, quantity: i32) -> Result<ChangeOutcome, StoreError> {
        let mut tx = self.pool.begin().await?;

        // The lock: a second edit waits here until this transaction ends.
        let order = sqlx::query_as!(
            Order,
            r#"SELECT id, dish_id, quantity, total_naira, status AS "status: Status"
                 FROM orders WHERE id = $1 FOR UPDATE"#,
            id
        )
        .fetch_optional(&mut *tx)
        .await?;
        let Some(order) = order else { return Ok(ChangeOutcome::NotFound) };
        if order.status != Status::Pending {
            return Ok(ChangeOutcome::TooLate);
        }

        let difference = quantity - order.quantity; // +1 takes a portion, -2 gives two back
        let price = sqlx::query_scalar!(
            "UPDATE dishes SET portions_left = portions_left - $2
              WHERE id = $1 AND portions_left >= $2 AND (available OR $2 <= 0)
              RETURNING price_naira",
            order.dish_id,
            difference
        )
        .fetch_optional(&mut *tx)
        .await?;
        let Some(price) = price else { return Ok(ChangeOutcome::NotEnough) };

        let order = sqlx::query_as!(
            Order,
            r#"UPDATE orders SET quantity = $2, total_naira = $3 WHERE id = $1
                RETURNING id, dish_id, quantity, total_naira, status AS "status: Status""#,
            id,
            quantity,
            price * i64::from(quantity)
        )
        .fetch_one(&mut *tx)
        .await?;

        tx.commit().await?;
        Ok(ChangeOutcome::Changed(order))
    }
```

Three things in that code are worth slowing down for.

1. **`FOR UPDATE` locks only for this transaction.** The lock is released at `COMMIT` or `ROLLBACK` — the `DROP` rollback from [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|lesson 013]] included. That's why the read and the writes must be inside one transaction: a lock taken outside one ends with its statement.
2. **The status check is inside the lock.** If the kitchen marks the order ready while the customer is editing, one of them waits for the other. The edit either sees `pending` and finishes, or sees `ready` and returns `TooLate`. Never both.
3. **Giving portions back uses the same statement.** When `difference` is negative, `portions_left - (-2)` adds 2, and `portions_left >= -2` is always true. One statement for both directions. `(available OR $2 <= 0)` means a finished dish can still take portions back, but can't give more out.

The order is charged at today's price, which may differ from the price when it was placed. That's a business choice; Mama has decided it's fair. The service turns the outcomes into errors, with one new variant, `OrderError::NotPending`:

```rust
        match self.store.change_quantity(id, body.quantity).await? {
            ChangeOutcome::Changed(order) => Ok(order),
            ChangeOutcome::NotFound => Err(OrderError::NotFound(id)),
            ChangeOutcome::TooLate => Err(OrderError::NotPending),
            ChangeOutcome::NotEnough => Err(OrderError::NotEnoughPortions),
        }
```

`NotPending` maps to `(StatusCode::CONFLICT, "order-not-pending", "Only a pending order can be changed")` in the handlers' `From`. The route is a customer action, so it joins the public orders routes beside `POST /orders` (whose-order-is-it checks arrive properly in Authorization 2):

```rust
.route("/orders/{id}", patch(change_quantity))
```

with `ChangeQuantityBody { quantity }` validated `1..=20` — the table's own `CHECK` range, refused at the door with a 400 instead of by Postgres with a 500.

## Seeing the order edit with a lock
<!-- bite: a827726b-ad6e-405c-b388-0debaf51d1db -->

Two edits of one order, at the same moment, without and with `FOR UPDATE`.

![An order for 2 plates is edited to 3 and to 4 at the same moment: without a lock both read 2, take 1 and 2 portions, 3 in all, while the order ends at 4 plates, which needed only 2 more; with FOR UPDATE the second edit waits, reads 3, takes 1 more, so 2 portions are taken in all and the books match](../../../images/ax-order-edit-lock.svg)

## The Rust in this lesson
<!-- bite: c95c6ac8-8d1f-45fa-b849-bc5e9adedcc2 -->

1. **`#[validate(custom(function = "not_zero"))]` on an `i32`**: a hand-written rule beside the built-in range, reported in the same 400.
2. **An outcome enum (`ChangeOutcome`) returned from a store**: the store reports everything it decided under the lock; the service alone turns outcomes into errors.
3. **`let Some(order) = order else { return ... }` inside a transaction**: every early return drops `tx`, so rollback stays the thing you cannot forget.

## Your project so far
<!-- bite: 955c3263-eb19-4fb4-a81a-017ae6f6113a -->

```text
mama-put/
└── src/
    ├── db.rs               ← + StoreError::is_check_violation
    ├── menu/
    │   ├── store.rs        ← + restock(id, add): portions_left = portions_left + $2
    │   ├── service.rs      ← + restock; BadCorrection on a CHECK refusal
    │   ├── handlers.rs     ← RestockBody (range + not_zero); BadCorrection → 422
    │   └── mod.rs          ← POST /menu/{id}/restock (kitchen)
    └── orders/
        ├── model.rs        ← + ChangeOutcome
        ├── store.rs        ← + change_quantity (SELECT ... FOR UPDATE)
        ├── service.rs      ← + change (404/409/422 by outcome)
        └── handlers.rs     ← ChangeQuantityBody; NotPending → 409 order-not-pending
```

Only the changed files are shown. (`begin_at` and the summary are in [[backend/frameworks/axum/02-the-core-backend/016-transactions-and-isolation-2|Transactions and Isolation 2]].)

## Common mistakes
<!-- bite: fc2c0256-5347-4880-862a-dd04b20c8a02 -->

1. **Sending totals for things that are changed by adding.** Two clients, one lost. Send the change and add it in SQL.
2. **Reading, deciding, then writing without a lock.** Another transaction changes the row in between. `SELECT ... FOR UPDATE`, inside a transaction.
3. **Taking a lock outside a transaction.** Without `BEGIN`, the lock ends with its own statement and protects nothing.

(Reading related numbers at Read Committed until they disagree, and putting request text into `BEGIN ISOLATION LEVEL ...`, are [[backend/frameworks/axum/02-the-core-backend/016-transactions-and-isolation-2|Transactions and Isolation 2]]'s mistakes.)

## Check your understanding
<!-- bite: a54038e5-54d4-4c1b-8400-1fbba1013178 -->

Try each one before you open the answer. (The snapshot questions are [[backend/frameworks/axum/02-the-core-backend/016-transactions-and-isolation-2|Transactions and Isolation 2]]'s quiz now.)

1. <!-- q: open id="889f7663" -->
   Jollof has 3 portions. Tunde's tablet sends `{"portionsLeft": 13}` and Kemi's sends `{"portionsLeft": 8}`, both worked out from 3. How many portions does the database show, and how many are really in the pot?

   <details><summary>Answer</summary>

   It shows whichever was written last, 8 or 13. The pot really holds 18 (3 + 10 + 5). Each tablet did its sum on a value that was already out of date, so one restock was lost.

   </details>

2. <!-- q: mcq id="4c8035df" -->
   Which statement restocks safely, whatever other staff do at the same moment?

   - [x] `UPDATE dishes SET portions_left = portions_left + 5 WHERE id = 1`
   - [ ] `UPDATE dishes SET portions_left = 8 WHERE id = 1`
   - [ ] `SELECT portions_left FROM dishes WHERE id = 1`, then an `UPDATE` with the result plus 5
   - [ ] The same as the second, at Repeatable Read

   <details><summary>Answer</summary>

   The first: Postgres adds 5 to the value it finds while holding the row lock, so a second restock waits and adds to the new value. The others all write a number worked out from a value that may already be stale.

   </details>

3. <!-- q: mcq id="9a151c53" -->
   Why does `change_quantity` read the order with `SELECT ... FOR UPDATE`?

   - [x] So a second edit of the same order waits, then reads the new quantity
   - [ ] So the order can't be read by the kitchen at all
   - [ ] Because `SELECT` can't run inside a transaction without it
   - [ ] So Postgres checks the quantity is between 1 and 20

   <details><summary>Answer</summary>

   The code works out the difference from the quantity it read. With the lock, a second edit's `SELECT` waits until the first commits, so it works from the new quantity. Ordinary reads by the kitchen aren't blocked.

   </details>

4. <!-- q: open id="6d092a42" -->
   An order for 2 plates is edited to 3 and to 4 at the same moment, with no lock. Both edits read 2. How many portions are taken in all, and how many should have been?

   <details><summary>Answer</summary>

   3 are taken: 1 for the edit to 3 (3 − 2) and 2 for the edit to 4 (4 − 2). The order ends at whichever wrote last, say 4 plates, which needed only 2 more portions than the original 2. One portion vanished from the pot.

   </details>

## Practice
<!-- bite: 717067a8-bb93-4c67-b108-edebe23f3411 -->

1. Add `POST /menu/{id}/restock`, and change the kitchen tablet's instructions to use it. Keep `PATCH` for name, price and availability.
2. Run the lost-restock race by hand: two `curl` restocks of `+10` and `+5` started together with `&`, ten times. Then the same with two `PATCH` totals of `13` and `8`.

**Done when** ten runs of the two restocks always add exactly 15 portions; two parallel edits of one order (to 3 and to 4) leave the pot matching the final quantity; and editing an order the kitchen has marked ready gets `409 order-not-pending`.

## Before moving on
<!-- bite: ae8c8863-5c56-42b1-b036-89cb5d3b6508 -->

Mama Put no longer loses restocks or miscounts edited orders: totals became changes added in SQL, and edits that must read before deciding now lock the row inside their transaction.

But the kitchen still reads its numbers for the day in separate statements, each seeing a different moment.

**Next:** [[backend/frameworks/axum/02-the-core-backend/016-transactions-and-isolation-2|Transactions and Isolation 2: A Summary Whose Numbers Agree]]. One snapshot for all three numbers, at Repeatable Read.

## Related
<!-- bite: 8f5db62a-95c8-4313-b16a-a98a613e8c93 -->

- [[backend/05-database-internals/09-isolation-levels-1/index|Isolation Levels 1]]: Read Committed and Repeatable Read, stepped through on two connections
- [[backend/05-database-internals/08-transactions-2/index|Transactions 2]]: atomic updates and `FOR UPDATE`, in any framework
- [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Previous: Data with PostgreSQL 3]]

## About this lesson
<!-- bite: f9f2dc56-6c56-475a-97ad-16c1d872b5d5 -->

- **Not run yet:** written on 2026-12-12 without executing code. Listed with the live checks for this batch; follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line.
- **Level:** Intermediate. Part 1 of 4 on transactions and isolation, in [[backend/frameworks/axum/index|Axum]]. Covers lost updates from client-side arithmetic and the relative `UPDATE` that fixes them, and `SELECT ... FOR UPDATE` for read-decide-write inside a transaction, editing a pending order safely with a `ChangeOutcome`. The read-only Repeatable Read snapshot is in [[backend/frameworks/axum/02-the-core-backend/016-transactions-and-isolation-2|Transactions and Isolation 2]]; the optional ORM detour (014a–014d) sits before this lesson and returns to these sqlx stores. Written against sqlx 0.9 and PostgreSQL 18.
- **Written:** split on 2026-12-12 (his call, over the ~3,300-word rule): step 3 moved to [[backend/frameworks/axum/02-the-core-backend/016-transactions-and-isolation-2|Transactions and Isolation 2]], and later lessons renumbered; brought to the standard with its batch the same day.
