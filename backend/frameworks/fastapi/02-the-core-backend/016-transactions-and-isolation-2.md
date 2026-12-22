---
id: 62a46c00-819b-4d16-8588-c750c97911f3
---

# Transactions and Isolation 2: Write Skew, Serializable and Deadlocks

**Write skew is when two transactions read the same rows, each decides from what it read that its own change is allowed, and each writes something different.**

## Before you start
<!-- bite: 925e8308-c7e7-4045-853d-e04c0f8a2dad -->

You should have asyncpg transaction options, the restock route and `SELECT ... FOR UPDATE` from [[backend/frameworks/fastapi/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]].

After this lesson you will be able to:

1. Recognise write skew: two transactions that each check a rule, both pass, and together break it.
2. Run a transaction at Serializable, and retry the whole thing when Postgres refuses it.
3. Explain a deadlock, and avoid it by always locking rows in the same order.

## What write skew is
<!-- bite: e359c3f0-27fc-498d-8542-c6bb7a5ddebf -->

Mama's kitchen can only have 30 plates waiting at once. Checking "is there room?" means adding up many orders, and the order that would break the rule doesn't exist yet. So what do you lock when there's nothing to lock? **Neither overwrites the other, so no row lock notices, but together they break a rule that each one checked.** It's the race that Read Committed and even Repeatable Read let through.

This is part 2 of 2. We add Mama's kitchen limit, watch it break, fix it with Serializable and a retry, and then meet the other way two transactions can trip over each other: a deadlock.

## Where we stopped
<!-- bite: 613e9915-46b0-4e2e-a164-690116722cb5 -->

Part 1 fixed lost updates by writing changes instead of totals, and by locking a row with `FOR UPDATE` before deciding. Both worked because there was one row that everyone touched: the dish, or the order.

## Think of it like this
<!-- bite: 0078224e-a3b2-42dc-b7e5-5ec48c34ca06 -->

Mama's rule: no more than 30 plates on the pass at once, or food goes cold before anyone collects it. Two waiters each glance at the pass. Each counts 28 plates. Each thinks "2 more is fine" and puts down 2. Now there are 32.

Neither waiter moved the other's plates. Neither did anything wrong by their own count. The rule broke in the gap between counting and putting down, and it broke because they counted the same thing and added different things.

**Where the picture stops working.** In a kitchen, the second waiter would see the first one's plates land. Two transactions at Repeatable Read each see their own snapshot, taken before the other's plates landed, until both have committed. Only Serializable notices that their two counts can't both have been true.

## Terms used in this lesson
<!-- bite: b136e565-a8c6-4cd8-ad1d-b0b23da7479c -->

1. **Write skew**: This is two transactions reading overlapping data, writing different rows, and together breaking a rule each one checked.
2. **Serializable**: This is the isolation level where Postgres guarantees the result is the same as if the transactions had run one after another, in some order. When it can't, it refuses one of them.
3. **Serialization failure**: This is the error Postgres gives the transaction it refuses, with code `40001`. It means "nothing was saved; run me again".
4. **Deadlock**: This is two transactions each holding a lock the other is waiting for. Neither can go on, so Postgres stops one with code `40P01`.

## Step 1: the kitchen limit, and how it breaks
<!-- bite: 403ba0aa-e6c8-465c-806e-0d3ab5268bfe -->

The rule goes into `place_taking_portions` from Data with PostgreSQL 3, before taking the portions. The repository's outcome grows a reason, and the check joins the guarded take inside one transaction:

```python
KITCHEN_LIMIT = 30

async def place_taking_portions(self, dish_id: int, quantity: int) -> tuple[Order | None, str | None]:
    async def take(conn) -> tuple[Order | None, str | None]:
        load = await conn.fetchval(
            "SELECT coalesce(sum(quantity), 0)::int FROM orders WHERE status = 'pending'"
        )
        if load + quantity > KITCHEN_LIMIT:
            return None, "kitchen-full"
        taken = await conn.fetchrow(
            """UPDATE dishes SET portions_left = portions_left - $2
                WHERE id = $1 AND available AND portions_left >= $2
               RETURNING price_naira""",
            dish_id, quantity,
        )
        if taken is None:
            return None, "not-enough-portions"
        row = await conn.fetchrow(
            """INSERT INTO orders (dish_id, quantity, total_naira)
               VALUES ($1, $2, $3) RETURNING *""",
            dish_id, quantity, taken["price_naira"] * quantity,
        )
        return to_order(row), None

    return await in_serializable_transaction(self._pool, take)
```

The service turns `kitchen-full` into `422 kitchen-full`: "The kitchen is full right now. Try again in a few minutes." (The in-memory repository learns the same check in plain code: sum its pending orders before taking.)

Now the lunch rush. 28 plates are waiting. Ada orders 2 jollof and Bayo orders 2 rice, at the same moment, in two transactions:

1. Ada's transaction sums the pending plates: 28. 28 + 2 is fine.
2. Bayo's transaction sums the pending plates: 28. Ada hasn't committed, so he can't see her order. Fine.
3. Ada's takes 2 jollof and inserts her order. Commits.
4. Bayo's takes 2 rice and inserts his order. Commits.

32 plates are waiting. The two transactions touched **different** dish rows and inserted **different** order rows, so no row lock ever made one wait for the other.

Can part 1's tools fix it? Not well. `FOR UPDATE` can lock the pending orders that exist, but the danger is the orders that *don't exist yet*: Ada's new row. (And Postgres doesn't allow `FOR UPDATE` with `sum()` anyway.) Repeatable Read gives each transaction a steadier snapshot, but both snapshots still say 28.

## Seeing write skew
<!-- bite: 4ff96a36-2a71-4562-9d30-477fa0d7e83e -->

Ada's and Bayo's orders against the 30-plate limit, at Read Committed and at Serializable.

![28 plates waiting and a limit of 30: at Read Committed, Ada and Bayo each count 28, each add 2 to different rows, both commit, and 32 plates are waiting; at Serializable, Ada commits, Bayo's commit is refused with 40001, his retry counts 30, and he is told the kitchen is full](../../../images/fa-write-skew.svg)

## Step 2: Serializable, and trying again
<!-- bite: fc98b3ce-e89e-44d1-ba03-65cf8e217725 -->

At **Serializable**, Postgres watches what each transaction read and what each one wrote. If Ada's writes change what Bayo read (his sum), and the two can't be put in an order that would give the same result, it refuses one of them with `40001`. Nothing of that transaction is saved.

That refusal is not a bug. It's Postgres saying "run me again". When Bayo's transaction runs again, Ada's order has committed, the sum says 30, and he gets `kitchen-full`. Correct.

So Serializable always comes with a retry. In asyncpg the retry's shape is a loop around the whole transaction, checking the error's `sqlstate` (the attribute every asyncpg Postgres error carries):

`app/db/transaction.py`:

```python
import asyncio
import random

import asyncpg

RETRYABLE = {"40001", "40P01"}      # serialization failure, deadlock

async def in_serializable_transaction(pool: asyncpg.Pool, work, tries: int = 3):
    for attempt in range(1, tries + 1):
        try:
            async with pool.acquire() as conn:
                async with conn.transaction(isolation="serializable"):
                    return await work(conn)
        except Exception as err:
            if getattr(err, "sqlstate", None) not in RETRYABLE or attempt == tries:
                raise
            wait = 0.02 * (2 ** attempt)                       # 40 ms, then 80 ms
            await asyncio.sleep(wait * (0.5 + random.random()))
```

`place_taking_portions` (Step 1) now calls this instead of a plain `conn.transaction()`. If all three tries are refused, the last error propagates, and the service — which knows what a refusal means for the customer — turns it into `conflict("busy-try-again", "Lots of orders right now. Please try again.")`, a 409 the app can retry. Checking `sqlstate` (not an exception class name) keeps the helper honest across asyncpg versions: the codes are Postgres's contract, the classes are asyncpg's spelling of them.

## Step 2 (continued): rules for the retry
<!-- bite: 5d4223e1-5472-4dd9-a425-4be8de6d014f -->

The retry is simple, but it has rules, and breaking them brings the races back.

1. **The whole transaction runs again, from `BEGIN`.** Not just the last statement. The sum must be read again, or the retry decides from the old 28. Structuring the work as one `work(conn)` callable is what makes "again" well-defined.
2. **Nothing outside the database happens inside `work`.** No email, no call to Paystack, no message to a queue. A retried transaction would do it twice. Do those after the commit ([[backend/frameworks/fastapi/05-what-real-products-need/039-background-jobs-1|Background Jobs 1]] and [[backend/frameworks/fastapi/07-more-than-one-service/062-splitting-out-a-microservice-2|Splitting Out a Microservice 2]] show the safe ways).
3. **Few tries, with a growing, random wait.** Like the retries in [[backend/frameworks/fastapi/07-more-than-one-service/067-calling-services-safely-1|Calling Other Services Safely 1]] later: two busy transactions that retry at the same instant just clash again.
4. **Every transaction that can break the rule must be Serializable.** Postgres only checks transactions running at Serializable against each other. Part 1's `change_quantity`, which can add plates, gets the kitchen check and the retry helper too. The kitchen marking orders ready only *lowers* the load, so it can stay at Read Committed.

There's a second way to protect this rule: keep one row with the number of pending plates, and change it with the last-plate trick (`UPDATE kitchen SET pending = pending + $1 WHERE pending + $1 <= 30`). Then the rule lives on one row, and plain row locks are enough. It's faster under heavy load, but every path that changes pending plates must remember to update that row. Serializable needs no extra bookkeeping. For Mama Put's traffic, Serializable is the simpler choice.

## Step 3: two transactions waiting for each other
<!-- bite: b46da4bb-a677-4ab1-8848-b0f26e985cde -->

The kitchen tablet now restocks several dishes at once at the start of a shift: `POST /menu/restock` with `[{"dish_id": 1, "add": 10}, {"dish_id": 2, "add": 5}]`, in one transaction, one `UPDATE` per dish.

Tunde's tablet sends jollof then rice. Kemi's sends rice then jollof. At the same moment:

1. Tunde's transaction updates jollof and holds its row lock.
2. Kemi's transaction updates rice and holds its row lock.
3. Tunde's now wants rice. Kemi holds it, so he waits.
4. Kemi's now wants jollof. Tunde holds it, so she waits.

Each waits for the other, forever. That's a **deadlock**. Postgres checks for one after a second of waiting (its `deadlock_timeout`), finds the circle, and stops one transaction with `40P01`. The other carries on.

The retry helper would cope, since `40P01` is in `RETRYABLE`. Better is never to deadlock. A deadlock needs two transactions taking the same locks **in different orders**, so the fix is to always take them in the same order. In `app/menu/pg_repository.py` (the protocol and in-memory repository gain the same method; the request items reuse the restock shape):

```python
async def restock_many(self, items: list[RestockItem]) -> list[Dish]:
    ordered = sorted(items, key=lambda item: item.dish_id)
    async with self._pool.acquire() as conn:
        async with conn.transaction():
            dishes = []
            for item in ordered:
                row = await conn.fetchrow(
                    "UPDATE dishes SET portions_left = portions_left + $2 WHERE id = $1 RETURNING *",
                    item.dish_id, item.add,
                )
                if row is None:
                    raise not_found("Dish", item.dish_id)
                dishes.append(to_dish(row))
            return dishes
```

Now both tablets lock jollof (id 1) first. Kemi's transaction waits at jollof, *before* it holds rice, so Tunde can finish. Waiting, not deadlocking. (A correction in the batch that would take one dish below zero raises the `CHECK` refusal from part 1 and rolls the whole batch back — all dishes or none, which is what a batch means.)

## Seeing the deadlock
<!-- bite: 769876d7-39e5-4283-8cb3-dd2f71c10604 -->

Two batch restocks, in opposite orders and in the same order.

![Tunde's batch locks jollof then wants rice while Kemi's locks rice then jollof: each waits for the other in a circle until Postgres stops one with 40P01 after a second; sorted by dish id, both lock jollof first, so Kemi waits before holding anything and Tunde finishes](../../../images/fa-deadlock.svg)

## Step 4: testing a race
<!-- bite: 5f9cf460-cd40-4d1d-b0fa-47a65b2b08cf -->

A race needs two connections and a pause in the middle, or it passes by luck. Testing 2 sets up the database tests properly; for now, a test that runs against your local database, `tests/test_kitchen_limit_race.py` (run as a module, like the orders test):

```python
import asyncio
import os

from dotenv import load_dotenv

from app.db.pool import create_pool

load_dotenv()

SUM = "SELECT coalesce(sum(quantity), 0)::int FROM orders WHERE status = 'pending'"
INSERT = "INSERT INTO orders (dish_id, quantity, total_naira) VALUES ($1, $2, $3)"

async def main():
    pool = await create_pool(os.environ["DATABASE_URL"], max_size=2)
    ada = await pool.acquire()
    bayo = await pool.acquire()
    ada_tx = ada.transaction(isolation="serializable")
    bayo_tx = bayo.transaction(isolation="serializable")
    try:
        await ada_tx.start()
        await bayo_tx.start()
        await ada.fetchval(SUM)
        await bayo.fetchval(SUM)                     # both have now read the load
        await ada.execute(INSERT, 1, 2, 3000)
        await ada_tx.commit()
        # Bayo's insert or his commit is refused: Postgres may notice at either one.
        try:
            await bayo.execute(INSERT, 2, 2, 2400)
            await bayo_tx.commit()
        except Exception as err:
            assert getattr(err, "sqlstate", None) == "40001", err
        else:
            raise AssertionError("second transaction should have been refused")
        print("kitchen-limit race test: ok (second refused with 40001)")
    finally:
        for conn, tx in ((ada, ada_tx), (bayo, bayo_tx)):
            try:
                await tx.rollback()
            except Exception:
                pass
            await pool.release(conn)
        await pool.close()

asyncio.run(main())
```

The two transactions start together and both sums happen before either insert, exactly the moment the race needs. The `try`/`except` around Bayo's insert-and-commit accepts a refusal at either statement, asserting only the code. Run it at Read Committed (change both `isolation=` arguments) and the assertion fails: both commit. That failing version is worth seeing once. (The test leaves Ada's order behind; Testing 2 gives each test a clean database.)

## The Python in this lesson
<!-- bite: a47a569b-0bbe-4b08-adbc-69e3573d2959 -->

1. **`getattr(err, "sqlstate", None)`**: asyncpg Postgres errors carry their SQLSTATE as an attribute. Reading it with a default keeps the retry check safe for non-Postgres errors (which then correctly re-raise: only `40001`/`40P01` are worth retrying).
2. **`async def take(conn)` passed as `work`**: The transaction body is a closure over `dish_id`/`quantity` that takes the borrowed connection as its argument. The helper owns acquire/begin/retry/release; the closure owns the statements. That split is what makes "run it all again" one line.
3. **`await asyncio.sleep(wait * (0.5 + random.random()))`**: Backoff with jitter: base wait doubling per attempt, scaled by a random factor between 0.5 and 1.5, so colliding retries spread out instead of re-colliding in lockstep.
4. **`sorted(items, key=lambda item: item.dish_id)`**: Sorts the batch by dish id before any lock is taken. The `lambda` names the sort key; sorting is the deadlock fix, and it happens before the transaction opens.
5. **`ada.transaction(isolation="serializable")` + `.start()`**: asyncpg transactions can be driven imperatively (start/commit/rollback as coroutines) instead of by `async with` — the shape a two-connection race test needs, where both transactions must be open at once on purpose.

## Your project so far
<!-- bite: cd2f4dc7-d0b3-41c2-a41b-147ab84766d3 -->

```text
mama-put/
└── app/
    ├── db/
    │   └── transaction.py          ← NEW: in_serializable_transaction (retries 40001 and 40P01)
    ├── menu/
    │   ├── models.py               ← RestockItem for batches (dish_id + add)
    │   ├── pg_repository.py        ← restock_many: locks dishes in id order, one transaction
    │   └── routes.py               ← POST /menu/restock (staff, a list)
    └── orders/
        ├── pg_repository.py        ← the 30-plate kitchen limit, at Serializable,
        │                              in place_taking_portions and change_quantity
        ├── service.py              ← 422 kitchen-full, 409 busy-try-again
        └── tests/test_kitchen_limit_race.py  ← (project root) two connections, one refused 40001
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: bfe0d866-91e5-4156-9a29-865d62a3b319 -->

1. **Using Serializable without a retry.** Refusals are normal at Serializable. Without a retry, they reach customers as errors.
2. **Retrying only the last statement.** The decision was made from an earlier read. Run the whole transaction again.
3. **Side effects inside a transaction that may be retried.** The email goes out twice. Send after commit.
4. **Making only some of the rule's transactions Serializable.** Postgres only checks Serializable transactions against each other. Every path that can break the rule needs it.
5. **Locking the same rows in different orders.** That's how deadlocks are made. Sort first.

## Check your understanding
<!-- bite: 630ad505-5e79-4de3-a390-c46c6eaeeda1 -->

Try each one before you open the answer.

1. <!-- q: open id="c664bbe8" -->
   28 plates are waiting, and the limit is 30. Ada orders 2 jollof and Bayo orders 2 rice at the same moment, at Read Committed. Why doesn't a row lock stop them both getting through?

   <details><summary>Answer</summary>

   They lock different rows: Ada's takes the jollof row and inserts her own order, Bayo's takes the rice row and inserts his. Neither ever waits for the other. Each counted 28 before the other committed, so each check passed, and 32 plates end up waiting.

   </details>

2. <!-- q: mcq id="1a11a621" -->
   At Serializable, Bayo's transaction is refused with `40001`. What should the code do?

   - [x] Run the whole transaction again from the start, a few times at most
   - [ ] Run only the failed `INSERT` again
   - [ ] Tell Bayo his order was placed
   - [ ] Switch to Read Committed and try again

   <details><summary>Answer</summary>

   Run the whole transaction again. Nothing was saved, and the retry must read the sum again: it will now see Ada's order, count 30, and answer `kitchen-full`.

   </details>

3. <!-- q: open id="aace0743" -->
   Why must no email be sent inside the `work` callable passed to `in_serializable_transaction`?

   <details><summary>Answer</summary>

   Because that callable can run more than once. If the first try sends an email and is then refused with `40001`, the retry sends it again, even though only one order was saved. Anything outside the database happens after the commit.

   </details>

4. <!-- q: mcq id="49055e31" -->
   Tunde's batch locks jollof then rice. Kemi's locks rice then jollof. What stops them deadlocking?

   - [x] Sorting each batch by dish id, so both lock jollof first
   - [ ] Running both at Serializable
   - [ ] A longer `deadlock_timeout`
   - [ ] Using `FOR UPDATE` on both dishes

   <details><summary>Answer</summary>

   A deadlock needs the same locks taken in different orders. Sorted, both take jollof first, so Kemi waits before she holds anything, and Tunde can finish. Serializable or `FOR UPDATE` would still take the locks in opposite orders.

   </details>

5. <!-- q: gap id="1a73afe3" answers="40001" -->
   The Postgres error code for a serialization failure, which means "nothing was saved; run me again", is ___.

   <details><summary>Answer</summary>

   `40001`. A deadlock is `40P01`. The retry helper retries both, checking the error's `sqlstate`.

   </details>

6. <!-- q: open id="7ef06db3" -->
   Part 1's `change_quantity` can raise an order from 2 plates to 6. Does it need to be Serializable too? Why?

   <details><summary>Answer</summary>

   Yes. It adds plates to the kitchen, so it can break the 30-plate limit with a new order placed at the same moment. Postgres only checks Serializable transactions against each other, so every path that can add plates must check the limit and run at Serializable.

   </details>

## Practice
<!-- bite: 830bad65-3c35-4ac5-91d2-ff4265cbd843 -->

1. Add the kitchen limit to `place_taking_portions` and `change_quantity`, both through `in_serializable_transaction`.
2. Add `POST /menu/restock` for a batch, sorted by id.
3. Write the race test, run it, then change both `isolation=` arguments to `"read_committed"` and watch it fail.
4. With 28 plates waiting, send 10 orders of 2 plates at once with `curl ... &`.

**Done when** the race test passes at Serializable and fails at Read Committed; the 10 parallel orders leave exactly 30 plates waiting, with one `201` and the rest `kitchen-full` or `busy-try-again`; and two opposite batch restocks run together ten times without a `40P01` in the logs.

## Before moving on
<!-- bite: 1d6ad93f-da29-4afb-b83f-b2d7eaaeaea2 -->

Mama Put now keeps rules that span many rows: the kitchen never has more than 30 plates waiting, even at the lunch rush, and batch restocks never deadlock.

Meanwhile the orders keep coming. Soon there are thousands, and the kitchen screen still asks for `GET /orders`, all of them at once.

**Next:** [[backend/frameworks/fastapi/03-designing-the-api-properly/017-listing-1|Pagination, Filtering, Searching, Sorting and Field Selection 1]]. Filters, search, sort, field selection and page numbers, built safely on top of SQL.

## Related
<!-- bite: ef4ac599-99bb-4f45-9dee-dcc68b3441de -->

- [[backend/05-database-internals/10-isolation-levels-2/index|Isolation Levels 2]] — write skew and the retry, stepped through on two connections
- [[databases/index|Databases]] — how Postgres's Serializable works inside
- [[backend/frameworks/fastapi/02-the-core-backend/015-transactions-and-isolation-1|Previous: Transactions and Isolation 1]]

## About this lesson
<!-- bite: cce5d691-aa2b-4d63-8970-f7ea587d6eeb -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/016-transactions-and-isolation-2|Transactions and Isolation 2]] in asyncpg idiom, and not run. The retry helper checks `sqlstate` on the caught error rather than asyncpg exception class names, deliberately; the race test drives transactions imperatively (`start()`/`commit()`/`rollback()`) so both can be open at once. Live-check risks: that imperative transaction API as written, `isolation="serializable"` string acceptance, refusal arriving at insert vs commit in the race test, and sorted-batch locking behaving as pictured under real concurrency.
- **Level:** Intermediate → Advanced. Lesson 16, part 2 of 2 on transactions and isolation, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers write skew on a rule across many rows (the 30-plate kitchen limit), Serializable with a whole-transaction retry and its rules, the single-counter-row alternative, deadlocks and locking in a fixed order, and testing a race with two connections.
