---
id: 4694d596-edca-41d5-acdf-20ef58ae3e81
---

# Transactions and Isolation 2: Write Skew, Serializable and Deadlocks

**Write skew is when two transactions read the same rows, each decides from what it read that its own change is allowed, and each writes something different.**

## Before you start
<!-- bite: dbb17914-c992-4c8b-9586-7a754e683225 -->

You should have psycopg transactions with isolation options, the restock route and `SELECT ... FOR UPDATE` from [[backend/frameworks/flask/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]].

After this lesson you will be able to:

1. Recognise write skew: two transactions that each check a rule, both pass, and together break it.
2. Run a transaction at Serializable and retry it when Postgres refuses it.
3. Explain a deadlock, and avoid it by always locking rows in the same order.

## What write skew is
<!-- bite: 98629d9b-7fc8-4e11-9646-0b621ea497aa -->

Mama's kitchen can only have 30 plates waiting at once. Checking "is there room?" means adding up many orders, and the order that would break the rule doesn't exist yet. So what do you lock when there's nothing to lock? **Neither overwrites the other, so no row lock notices, but together they break a rule that each one checked.** It's the race that Read Committed and even Repeatable Read let through.

This is part 2 of 2. We add Mama's kitchen limit, watch it break, fix it with Serializable and a retry, and then meet the other way two transactions can trip over each other: a deadlock.

## Where we stopped
<!-- bite: 99cb144e-fee7-4903-ae50-55a5973803e7 -->

Part 1 fixed lost updates by writing changes instead of totals, and by locking a row with `FOR UPDATE` before deciding. Both worked because there was one row that everyone touched: the dish, or the order.

## Think of it like this
<!-- bite: eb01f681-667a-4399-9906-076abe62f95a -->

Mama's rule: no more than 30 plates on the pass at once, or food goes cold before anyone collects it. Two waiters each glance at the pass. Each counts 28 plates. Each thinks "2 more is fine" and puts down 2. Now there are 32.

Neither waiter moved the other's plates. Neither did anything wrong by their own count. The rule broke in the gap between counting and putting down, and it broke because they counted the same thing and added different things.

**Where the picture stops working.** In a kitchen, the second waiter would see the first one's plates land. Two transactions at Repeatable Read each see their own snapshot, taken before the other's plates landed, until both have committed. Only Serializable notices that their two counts can't both have been true.

## Terms used in this lesson
<!-- bite: c2d3d290-7557-40f9-aa31-28e1a545fdfd -->

1. **Write skew**: This is two transactions reading overlapping data, writing different rows, and together breaking a rule each one checked.
2. **Serializable**: This is the isolation level where Postgres guarantees the result is the same as if the transactions had run one after another, in some order. When it can't, it refuses one of them.
3. **Serialization failure**: This is the error Postgres gives the transaction it refuses, with code `40001` (psycopg class `SerializationFailure`). It means "nothing was saved; run me again".
4. **Deadlock**: This is two transactions each holding a lock the other is waiting for. Neither can go on, so Postgres stops one with code `40P01` (psycopg class `DeadlockDetected`).

## Step 1: the kitchen limit, and how it breaks
<!-- bite: e8c34e1a-4555-40a4-9550-7fcd5b7e8d85 -->

The rule goes into `place_taking_portions` from Data with PostgreSQL 3, before taking the portions:

```python
KITCHEN_LIMIT = 30

load = cur.execute(
    "SELECT coalesce(sum(quantity), 0)::int AS plates "
    "FROM orders WHERE status = 'pending'"
).fetchone()[0]
if load + quantity > KITCHEN_LIMIT:
    return {"kind": "kitchen-full"}
# ... then the last-plate UPDATE and the INSERT, as before
```

The repository now returns a small outcome like part 1's `change_quantity` (`placed` with the order, `not-enough`, or `kitchen-full`), and the service turns `kitchen-full` into `422 kitchen-full`: "The kitchen is full right now. Try again in a few minutes."

Now the lunch rush. 28 plates are waiting. Ada orders 2 jollof and Bayo orders 2 rice, at the same moment, in two transactions:

1. Ada's transaction sums the pending plates: 28. 28 + 2 is fine.
2. Bayo's transaction sums the pending plates: 28. Ada hasn't committed, so he can't see her order. Fine.
3. Ada's takes 2 jollof and inserts her order. Commits.
4. Bayo's takes 2 rice and inserts his order. Commits.

32 plates are waiting. The two transactions touched **different** dish rows and inserted **different** order rows, so no row lock ever made one wait for the other.

Can part 1's tools fix it? Not well. `FOR UPDATE` can lock the pending orders that exist, but the danger is the orders that *don't exist yet*: Ada's new row. (And Postgres doesn't allow `FOR UPDATE` with `sum()` anyway.) Repeatable Read gives each transaction a steadier snapshot, but both snapshots still say 28.

## Seeing write skew
<!-- bite: 7f6d402c-9a61-4450-aa4c-b7c91b7fe0fd -->

Ada's and Bayo's orders against the 30-plate limit, at Read Committed and at Serializable.

![28 plates waiting and a limit of 30: at Read Committed, Ada and Bayo each count 28, each add 2 to different rows, both commit, and 32 plates are waiting; at Serializable, Ada commits, Bayo's commit is refused with 40001, his retry counts 30, and he is told the kitchen is full](../../../images/fl-write-skew.svg)

## Step 2: Serializable, and trying again
<!-- bite: d4a25d4d-778b-48b3-a356-946a0155bccc -->

At **Serializable**, Postgres watches what each transaction read and what each one wrote. If Ada's writes change what Bayo read (his sum), and the two can't be put in an order that would give the same result, it refuses one of them with `40001`. Nothing of that transaction is saved.

That refusal is not a bug. It's Postgres saying "run me again". When Bayo's transaction runs again, Ada's order has committed, the sum says 30, and he gets `kitchen-full`. Correct.

So Serializable always comes with a retry. In this subject the retry is a small helper in `app/db/transaction.py` that re-runs a whole function — the sync shape of the helper, with thread `sleep` where async code would await:

```python
import random
import time

import psycopg

KITCHEN_LIMIT = 30
RETRYABLE_SQLSTATES = {"40001", "40P01"}  # serialization failure, deadlock


def in_serializable_transaction(pool, work, tries=3):
    for attempt in range(1, tries + 1):
        try:
            with pool.connection() as conn:
                with conn.transaction():
                    conn.execute("SET TRANSACTION ISOLATION LEVEL SERIALIZABLE")
                    return work(conn)
        except psycopg.Error as err:
            if err.sqlstate not in RETRYABLE_SQLSTATES or attempt == tries:
                raise
            wait_ms = 20 * 2**attempt
            time.sleep((wait_ms / 2 + random.random() * wait_ms) / 1000)
```

and `place_taking_portions` uses it, passing a function that does the sum-check, the guarded update and the insert on the connection it is handed:

```python
    def place_taking_portions(self, dish_id, quantity):
        def work(conn):
            with conn.cursor(row_factory=dict_row) as cur:
                load = cur.execute(SUM_PENDING).fetchone()["plates"]
                if load + quantity > KITCHEN_LIMIT:
                    return {"kind": "kitchen-full"}
                # ...guarded UPDATE ... RETURNING price, then INSERT, as in 013...
                return {"kind": "placed", "order": order}

        return in_serializable_transaction(self._pool, work)
```

If all three tries are refused, the error reaches the caller; the service turns an exhausted retry into `conflict("busy-try-again", "Lots of orders right now. Please try again.")`, a 409 the app can retry.

## Step 2: rules for the retry
<!-- bite: f8877bb0-0447-4f95-a044-0341580aba0e -->

The retry is simple, but it has rules, and breaking them brings the races back.

1. **The whole transaction runs again, from `BEGIN`.** Not just the last statement. The sum must be read again, or the retry decides from the old 28. That is why the helper takes a *function* and calls it fresh each attempt — in sync Python the temptation is to catch around one `execute`, which would retry the insert against a stale sum and lose exactly what Serializable protected.
2. **Nothing outside the database happens inside `work`.** No email, no call to Paystack, no message to a queue. A retried transaction would do it twice. Do those after the commit (Background Jobs and Queues 1 and Splitting Out a Microservice 2 show the safe ways).
3. **Few tries, with a growing, random wait.** Like the retries in Calling Other Services Safely 1 later: two busy transactions that retry at the same instant just clash again. In sync code the wait is `time.sleep` on the worker thread — bounded (tens of milliseconds, three tries), which is the honest cost here.
4. **Every transaction that can break the rule must be Serializable.** Postgres only checks transactions running at Serializable against each other. Part 1's `change_quantity`, which can add plates, gets the kitchen check and `in_serializable_transaction` too. The kitchen marking orders ready only *lowers* the load, so it can stay at Read Committed.

There's a second way to protect this rule: keep one row with the number of pending plates, and change it with the last-plate trick (`UPDATE kitchen SET pending = pending + %s WHERE pending + %s <= 30`). Then the rule lives on one row, and plain row locks are enough. It's faster under heavy load, but every path that changes pending plates must remember to update that row. Serializable needs no extra bookkeeping. For Mama Put's traffic, Serializable is the simpler choice.

## Step 3: two transactions waiting for each other
<!-- bite: 35653329-15c7-43cb-8504-3c09c33a83e4 -->

The kitchen tablet now restocks several dishes at once at the start of a shift: `POST /menu/restock` with `[{"dish_id": 1, "add": 10}, {"dish_id": 2, "add": 5}]`, in one transaction, one `UPDATE` per dish.

Tunde's tablet sends jollof then rice. Kemi's sends rice then jollof. At the same moment:

1. Tunde's transaction updates jollof and holds its row lock.
2. Kemi's transaction updates rice and holds its row lock.
3. Tunde's now wants rice. Kemi holds it, so he waits.
4. Kemi's now wants jollof. Tunde holds it, so she waits.

Each waits for the other, forever. That's a **deadlock**. Postgres checks for one after a second of waiting (its `deadlock_timeout`), finds the circle, and stops one transaction with `40P01`. The other carries on.

The retry helper would cope, since `40P01` is in `RETRYABLE_SQLSTATES`. Better is never to deadlock. A deadlock needs two transactions taking the same locks **in different orders**, so the fix is to always take them in the same order. In `app/menu/pg_repository.py`:

```python
    def restock_many(self, items):
        ordered = sorted(items, key=lambda item: item["dish_id"])
        with self._pool.connection() as conn:
            with conn.transaction():
                dishes = []
                with conn.cursor(row_factory=dict_row) as cur:
                    for item in ordered:
                        cur.execute(
                            "UPDATE dishes SET portions_left = portions_left + %s "
                            "WHERE id = %s RETURNING id, name, price_naira, available, portions_left",
                            (item["add"], item["dish_id"]),
                        )
                        dish = cur.fetchone()
                        if dish is not None:
                            dishes.append(dish)
                return dishes
```

Now both tablets lock jollof (id 1) first. Kemi's transaction waits at jollof, *before* it holds rice, so Tunde can finish. Waiting, not deadlocking.

## Seeing the deadlock
<!-- bite: 28385109-2a94-4085-a1e6-c6de7bceda78 -->

Two batch restocks, in opposite orders and in the same order.

![Tunde batch locks jollof then wants rice while Kemi batch locks rice then jollof: each waits for the other in a circle until Postgres stops one with 40P01 after a second; sorted by dish id, both lock jollof first, so Kemi waits before holding anything and Tunde finishes](../../../images/fl-deadlock.svg)

## Step 4: testing a race
<!-- bite: 5b9500c6-cc46-4ce9-b434-80653867c22d -->

A race needs two connections and a pause in the middle, or it passes by luck. Testing 2 sets up the database tests properly; for now, a test that runs against your local database, `tests/test_kitchen_race.py`, run as a module like the orders service test:

```python
import os

import psycopg
from dotenv import load_dotenv

load_dotenv()

SUM_PENDING = (
    "SELECT coalesce(sum(quantity), 0)::int AS plates "
    "FROM orders WHERE status = 'pending'"
)

with psycopg.connect(
    os.environ["DATABASE_URL"], autocommit=True
) as ada, psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as bayo:
    ada.execute("BEGIN ISOLATION LEVEL SERIALIZABLE")
    bayo.execute("BEGIN ISOLATION LEVEL SERIALIZABLE")
    ada.execute(SUM_PENDING).fetchone()   # both have now read the load
    bayo.execute(SUM_PENDING).fetchone()
    ada.execute(
        "INSERT INTO orders (dish_id, quantity, total_naira) VALUES (1, 2, 3000)"
    )
    ada.execute("COMMIT")                  # Ada commits first
    try:
        bayo.execute(
            "INSERT INTO orders (dish_id, quantity, total_naira) VALUES (2, 2, 2400)"
        )
        bayo.execute("COMMIT")
        raise AssertionError("Bayo should have been refused with 40001")
    except psycopg.errors.SerializationFailure:
        bayo.execute("ROLLBACK")
        print("kitchen race test: ok (second Serializable writer refused)")

# (The test leaves Ada's order behind; Testing 2 gives each test a clean database.)
```

The two `BEGIN`s and the two sums happen before either insert, exactly the moment the race needs. Run it at Read Committed (change both `BEGIN` lines) and the `AssertionError` fires: both commit. That failing version is worth seeing once. (Two psycopg details make the test honest: `autocommit=True` connections with explicit `BEGIN`/`COMMIT`, because nesting two `transaction()` context managers would commit Bayo's *empty* transaction at the inner block's exit — before Ada even inserts — and the race would evaporate. And pooled production code uses `SET TRANSACTION` inside its block, as the helper above does; the manual form is the test's scalpel, not the app's pattern.)

## The Python in this lesson
<!-- bite: 3886ef5c-b63e-452b-8f57-2e64f00e090c -->

1. **`for attempt in range(1, tries + 1)` with `return work(conn)` inside**: The retry re-invokes the *function*, so every statement — sum included — re-runs from a fresh `BEGIN`. Retrying one `execute` call would preserve the stale decision Serializable exists to catch.
2. **`err.sqlstate`**: psycopg errors carry the five-character SQLSTATE. `40001` (serialization failure) and `40P01` (deadlock) are the two worth retrying; anything else (a constraint violation, a syntax error) would fail identically on retry and is re-raised at once.
3. **`random.random() * wait_ms`**: Jitter — a random slice added to an exponentially growing wait, so two refused transactions don't wake in lockstep and collide again.
4. **`sorted(items, key=lambda item: item["dish_id"])`**: Sorts the batch by dish id *before* opening the transaction, so lock order is identical for every caller. `sorted` copies; the caller's list order is untouched.
5. **`psycopg.errors.SerializationFailure`**: The named class for SQLSTATE 40001. Branching on classes reads better than strings; branching on `err.sqlstate` (as the helper does) keeps both retryable codes in one set.

## Your project so far
<!-- bite: 8c889e5b-2a92-46ac-bada-9db565ea6d77 -->

```text
mama-put/
└── app/
    ├── db/
    │   └── transaction.py        ← NEW: in_serializable_transaction (retries 40001 and 40P01)
    ├── menu/
    │   ├── pg_repository.py      ← restock_many: locks dishes in id order
    │   ├── schemas.py            ← RestockBatch: items of dish_id + add
    │   └── routes.py             ← POST /menu/restock (staff, a list)
    └── orders/
        ├── pg_repository.py      ← the 30-plate kitchen limit, at Serializable, in place and change_quantity
        ├── service.py            ← 422 kitchen-full, 409 busy-try-again
        └── tests/test_kitchen_race.py ← NEW: two connections, one refused with 40001
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 692d951f-697c-47ba-bfaf-787fea39adfe -->

1. **Using Serializable without a retry.** Refusals are normal at Serializable. Without a retry, they reach customers as errors.
2. **Retrying only the last statement.** The decision was made from an earlier read. Run the whole transaction again.
3. **Side effects inside a function that may be retried.** The email goes out twice. Send after commit.
4. **Making only some of the rule's transactions Serializable.** Postgres only checks Serializable transactions against each other. Every path that can break the rule needs it.
5. **Locking the same rows in different orders.** That's how deadlocks are made. Sort first.

## Check your understanding
<!-- bite: 755482da-b3b7-41c3-a4d8-8c8a6548a9c4 -->

Try each one before you open the answer.

1. <!-- q: open id="ebea9871" -->
   28 plates are waiting, and the limit is 30. Ada orders 2 jollof and Bayo orders 2 rice at the same moment, at Read Committed. Why doesn't a row lock stop them both getting through?

   <details><summary>Answer</summary>

   They lock different rows: Ada's takes the jollof row and inserts her own order, Bayo's takes the rice row and inserts his. Neither ever waits for the other. Each counted 28 before the other committed, so each check passed, and 32 plates end up waiting.

   </details>

2. <!-- q: mcq id="2577c7d9" -->
   At Serializable, Bayo's transaction is refused with `40001`. What should the code do?

   - [x] Run the whole transaction again from `BEGIN`, a few times at most
   - [ ] Run only the failed `INSERT` again
   - [ ] Tell Bayo his order was placed
   - [ ] Switch to Read Committed and try again

   <details><summary>Answer</summary>

   Run the whole transaction again. Nothing was saved, and the retry must read the sum again: it will now see Ada's order, count 30, and answer `kitchen-full`.

   </details>

3. <!-- q: open id="741b1664" -->
   Why must no email be sent inside the function passed to `in_serializable_transaction`?

   <details><summary>Answer</summary>

   Because that function can run more than once. If the first try sends an email and is then refused with `40001`, the retry sends it again, even though only one order was saved. Anything outside the database happens after the commit.

   </details>

4. <!-- q: mcq id="3359ec38" -->
   Tunde's batch locks jollof then rice. Kemi's locks rice then jollof. What stops them deadlocking?

   - [x] Sorting each batch by dish id, so both lock jollof first
   - [ ] Running both at Serializable
   - [ ] A longer `deadlock_timeout`
   - [ ] Using `FOR UPDATE` on both dishes

   <details><summary>Answer</summary>

   A deadlock needs the same locks taken in different orders. Sorted, both take jollof first, so Kemi waits before she holds anything, and Tunde can finish. Serializable or `FOR UPDATE` would still take the locks in opposite orders.

   </details>

5. <!-- q: gap id="1699c7bc" answers="40001" -->
   The Postgres error code for a serialization failure, which means "nothing was saved; run me again", is ___.

   <details><summary>Answer</summary>

   `40001`. A deadlock is `40P01`. The retry helper retries both.

   </details>

6. <!-- q: open id="7b146b7f" -->
   Part 1's `change_quantity` can raise an order from 2 plates to 6. Does it need to be Serializable too? Why?

   <details><summary>Answer</summary>

   Yes. It adds plates to the kitchen, so it can break the 30-plate limit with a new order placed at the same moment. Postgres only checks Serializable transactions against each other, so every path that can add plates must check the limit and run at Serializable.

   </details>

## Practice
<!-- bite: d4ea1769-ba80-4553-8e22-164a4c67921f -->

1. Add the kitchen limit to `place_taking_portions` and `change_quantity`, both through `in_serializable_transaction`.
2. Add `POST /menu/restock` for a batch, sorted by id.
3. Write the race test, run it, then drop the isolation lines and watch it fail.
4. With 28 plates waiting, send 10 orders of 2 plates at once with `curl ... &`.

**Done when** the race test passes at Serializable and fails at Read Committed; the 10 parallel orders leave exactly 30 plates waiting, with one `201` and the rest `kitchen-full` or `busy-try-again`; and two opposite batch restocks run together ten times without a `40P01` in the logs.

## Before moving on
<!-- bite: 23bb560e-e827-4bae-9a8e-0f82eebcedb7 -->

Mama Put now keeps rules that span many rows: the kitchen never has more than 30 plates waiting, even at the lunch rush, and batch restocks never deadlock.

Meanwhile the orders keep coming. Soon there are thousands, and the kitchen screen still asks for `GET /orders`, all of them at once.

**Next:** [[backend/frameworks/flask/03-designing-the-api-properly/017-listing-1|Pagination, Filtering, Searching, Sorting and Field Selection 1]]. Filters, search, sort, field selection and page numbers, built safely on top of SQL.

## Related
<!-- bite: 7970c22b-ef3a-4d8e-b143-aca0dec82e0a -->

- [[backend/05-database-internals/10-isolation-levels-2/index|Isolation Levels 2]]: write skew and the retry, stepped through on two connections
- [[databases/index|Databases]]: how Postgres's Serializable works inside
- [[backend/frameworks/flask/02-the-core-backend/015-transactions-and-isolation-1|Previous: Transactions and Isolation 1]]

## About this lesson
<!-- bite: 5e0cba5f-be48-47ac-a349-32b67957c954 -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/016-transactions-and-isolation-2|Transactions and Isolation 2]] in psycopg sync idiom (a retrying helper that re-runs a whole function, `SET TRANSACTION ISOLATION LEVEL SERIALIZABLE` inside `conn.transaction()`), and not run as a whole. Verified in scratch while writing on a scratch Postgres: the two-connection write-skew refusal (40001 at Serializable, both commit at Read Committed), sorted batch locking completing without deadlock, and the retry helper's whole-function re-run. Scratch ran on `postgres:16-alpine`; lessons pin `postgres:17` (official run queued in LIVE-RUNS).
- **Level:** Intermediate → Advanced. Lesson 16, part 2 of 2 on transactions and isolation, in [[backend/frameworks/flask/index|Flask]]. Covers write skew on a rule across many rows (the 30-plate kitchen limit), Serializable with a whole-transaction retry and its rules, the single-counter-row alternative, deadlocks and locking in a fixed order, and testing a race with two connections.
