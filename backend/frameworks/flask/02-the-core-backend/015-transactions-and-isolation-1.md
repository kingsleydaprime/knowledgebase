---
id: cac5c837-50d9-40b5-a54a-2ffd89c7d7d7
---

# Transactions and Isolation 1: Lost Updates and Consistent Reads

**Isolation is how much one transaction is allowed to see of the others running at the same time.**

## Before you start
<!-- bite: 3926ec08-9a34-4fd2-a1f1-4c2b4ddaf9f4 -->

You should have Postgres, the psycopg transaction shape (`with conn.transaction():`) and the last-plate `UPDATE` from [[backend/frameworks/flask/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]].

After this lesson you will be able to:

1. Spot a lost update, and fix it with an update that works from the current value.
2. Lock a row with `SELECT ... FOR UPDATE` when the code must read it before deciding.
3. Read several numbers from one consistent snapshot with Repeatable Read.

## What isolation is
<!-- bite: 759c485d-c164-40e2-89b5-6773b476a4d4 -->

The last plate now goes to exactly one customer. But that was one race, on one row, fixed with one `UPDATE`. What happens when two staff restock the same pot, or the kitchen reads two numbers that should agree? **Postgres lets you choose a level per transaction: Read Committed (the default), Repeatable Read, or Serializable. The higher the level, the more it behaves as if each transaction ran alone, and the more often Postgres has to refuse one and ask you to try again.** A transaction makes its own changes all-or-nothing. Isolation is about everyone else's changes, arriving in the middle of yours.

This is part 1 of 2. Here we fix two races that Read Committed allows — a lost restock and a double-edited order — and give the kitchen a summary whose numbers agree. Part 2 meets a rule no single row can protect, and Serializable.

## Where we stopped
<!-- bite: 3967e16d-6c4a-427c-8dad-bc26e09ead3c -->

Data with PostgreSQL 1–3 made Mama Put's data last, and the last-plate `UPDATE` made "look and take" one step. Postgres ran every statement at its default level, **Read Committed**, and for that one statement it was enough.

But Mama Put now has three more jobs that read and then write: staff restocking the pot, customers changing a pending order, and the kitchen reading its numbers for the day.

## Think of it like this
<!-- bite: 6b8bf3a0-fe86-4216-87d1-35362c32f19e -->

Mama has one notebook where she writes how many plates are left. Tunde cooks 10 more plates of jollof. He looks: "3 left". He goes to wash his hands. Meanwhile Kemi cooks 5 more, looks ("3 left"), and writes "8". Tunde comes back and writes "13". The pot holds 18 plates; the notebook says 13. Five plates vanished from the books, though nobody ate them.

The fix is to stop writing the answer and start writing the change: "add 10", "add 5". Whoever writes second adds to what's there *now*.

**Where the picture stops working.** In Mama's notebook, Kemi can see Tunde's pen hovering. A database transaction can't see another one's work until it commits, and at Read Committed each statement sees the latest committed value, not the value your earlier statement saw. That gap between two statements is where every race in this lesson lives.

## Terms used in this lesson
<!-- bite: b180c1f2-ef93-4e2e-967b-c90e3550cacd -->

1. **Isolation level**: This is the setting that decides what a transaction sees of other transactions' committed changes while it runs. In psycopg you set it with a `SET TRANSACTION` statement as the first thing inside the transaction (below).
2. **Read Committed**: This is Postgres's default level. Each statement sees everything committed before that statement started, so two statements in one transaction can see different data.
3. **Repeatable Read**: This is the level where the whole transaction sees one **snapshot**: the database as it was when the transaction's first statement ran.
4. **Lost update**: This is when two transactions read the same value, each computes a new one, and the second write silently replaces the first.
5. **Row lock**: This is a mark Postgres puts on a row being changed (or read with `FOR UPDATE`). Another transaction that wants to change or lock the same row waits until the first commits or rolls back.

## Step 1: the lost restock
<!-- bite: f7bde326-4546-4411-a916-1e77a5a2da1f -->

Today staff restock with Data with PostgreSQL 2's `PATCH /menu/<int:dish_id>`, sending the new total: `{"portions_left": 13}`. The kitchen tablet works it out itself: read the dish, add what was cooked, send the result. That's the notebook story exactly. Two tablets, two reads of `3`, two writes, one lost.

Nothing is wrong with each request on its own. The problem is that **the client did the arithmetic on a value that was already stale when it arrived**. No isolation level on the server fixes that, because the read and the write are two separate requests.

The fix is a route that sends the *change*, and SQL that adds it to whatever is there at the moment of writing:

```sql
UPDATE dishes
   SET portions_left = portions_left + %s
 WHERE id = %s
RETURNING id, name, price_naira, available, portions_left
```

`portions_left + %s` is worked out by Postgres while it holds the row lock. If Tunde's update runs first, Kemi's waits for it, then adds 5 to 13. Nothing is lost.

The schema, in `app/menu/schemas.py`. Up to 200 plates at a time, and a negative number is allowed, so staff can correct a miscount:

```python
from pydantic import Field, StrictInt, model_validator


class Restock(BaseModel):
    model_config = ConfigDict(extra="ignore")

    add: StrictInt = Field(ge=-200, le=200)

    @model_validator(mode="after")
    def not_zero(self):
        if self.add == 0:
            raise ValueError("add can't be 0")
        return self
```

And the repository method — the protocol gains `restock(dish_id, add)`, the in-memory class does the same arithmetic in plain code, and the Postgres one is one statement:

```python
    def restock(self, dish_id, add):
        try:
            with self._pool.connection() as conn:
                with conn.cursor(row_factory=dict_row) as cur:
                    cur.execute(
                        "UPDATE dishes SET portions_left = portions_left + %s "
                        "WHERE id = %s RETURNING id, name, price_naira, available, portions_left",
                        (add, dish_id),
                    )
                    return cur.fetchone()
        except psycopg.errors.CheckViolation:
            raise rule_broken(
                "not-enough-portions",
                "That correction would take the pot below zero.",
            ) from None
```

The route, behind the staff key — and the service turns a `None` (no such dish) into `not_found`, as usual:

```python
    @menu_bp.post("/<int:dish_id>/restock")
    @kitchen_only
    def restock_dish(dish_id):
        restock = parse_body(Restock)
        return ok(menu_service.restock(dish_id, restock.add))
```

A correction that would take the pot below zero is refused by the `CHECK (portions_left >= 0)` from Data with PostgreSQL 1; the repository turns that database error into `rule_broken("not-enough-portions", ...)`, the same code orders already use.

## Seeing the lost restock
<!-- bite: 08b21313-75a7-4e07-9ac0-f4a56a5351fd -->

Tunde's and Kemi's restocks, sent as totals and sent as changes.

![Two staff restock jollof, which has 3 portions: sent as totals, both read 3, Tunde writes 13 and Kemi writes 8, so the pot shows 8 instead of 18; sent as changes, Kemi's update waits for Tunde's row lock, then adds 5 to 13, giving 18](../../../images/fl-lost-restock.svg)

## Step 2: when the code has to read first
<!-- bite: 45f287c1-50bf-436f-ab83-09a362fdcdd9 -->

Some changes can't be written as one `UPDATE`, because the code needs to look before it decides. Customers can now change a pending order: `PATCH /orders/<int:order_id>` with a new quantity. The steps are:

1. Read the order: its dish, its quantity, and whether it's still pending.
2. Work out the difference: from 2 plates to 3 means take 1 more portion; from 3 to 1 means give 2 back.
3. Take or give back that many portions, and save the new quantity.

Two edits at once, from a phone that sent twice or two family members on one account, both read "2 plates", both work out their difference from 2, and the pot ends up wrong. That's a lost update again, inside our own code.

The fix is to lock the order row when we read it, with `SELECT ... FOR UPDATE`. The second edit's `SELECT` then waits until the first edit commits, and reads the new quantity.

In `app/orders/pg_repository.py`, behind the protocol's new `change_quantity(order_id, quantity)`:

```python
    def change_quantity(self, order_id, quantity):
        with self._pool.connection() as conn:
            with conn.transaction():
                with conn.cursor(row_factory=dict_row) as cur:
                    cur.execute(
                        SELECT_ORDER + " WHERE id = %s FOR UPDATE", (order_id,)
                    )
                    order = cur.fetchone()
                    if order is None:
                        return {"kind": "not-found"}
                    if order["status"] != "pending":
                        return {"kind": "too-late"}

                    difference = quantity - order["quantity"]
                    cur.execute(
                        """
                        UPDATE dishes
                           SET portions_left = portions_left - %s
                         WHERE id = %s AND portions_left >= %s AND (available OR %s <= 0)
                        RETURNING price_naira
                        """,
                        (difference, order["dish_id"], difference, difference),
                    )
                    taken = cur.fetchone()
                    if taken is None:
                        return {"kind": "not-enough"}

                    cur.execute(
                        "UPDATE orders SET quantity = %s, total_naira = %s "
                        "WHERE id = %s RETURNING id, dish_id, quantity, total_naira, status, created_at",
                        (quantity, taken[0] * quantity, order_id),
                    )
                    return {"kind": "changed", "order": cur.fetchone()}
```

## Step 2: what the lock does
<!-- bite: 030cafac-da64-423c-9825-f81f7a3bbe76 -->

Three things in that code are worth slowing down for.

1. **`FOR UPDATE` locks only for this transaction.** The lock is released at `COMMIT` or `ROLLBACK`, which the `transaction()` block always does. That's why the read and the writes must be inside one transaction: a lock taken outside one ends with its statement.
2. **The status check is inside the lock.** If the kitchen marks the order ready while the customer is editing, one of them waits for the other. The edit either sees `pending` and finishes, or sees `ready` and returns `too-late`. Never both.
3. **Giving portions back uses the same statement.** When `difference` is negative, `portions_left - (-2)` adds 2, and `portions_left >= -2` is always true. One statement for both directions. `(available OR %s <= 0)` means a finished dish can still take portions back, but can't give more out.

The order is charged at today's price, which may differ from the price when it was placed. That's a business choice; Mama has decided it's fair. The service turns `not-found` into 404 (`not_found("Order", id)`), `too-late` into `409 order-not-pending`, and `not-enough` into `422 not-enough-portions`. The schema is one strict field: `quantity: StrictInt = Field(gt=0)` in `app/orders/schemas.py`. (The in-memory repository does the same steps in plain code for tests; the lock there is a single-threaded fiction and the lesson doesn't pretend otherwise.)

## Seeing the order edit with a lock
<!-- bite: cd879794-3f70-4596-9ab6-072272cffe0e -->

Two edits of one order, at the same moment, without and with `FOR UPDATE`.

![An order for 2 plates is edited to 3 and to 4 at the same moment: without a lock both read 2, take 1 and 2 portions (3 in all) while the order ends at 4 plates needing only 2 more; with FOR UPDATE the second edit waits, reads 3, takes 1 more, so 2 portions are taken in all and the books match](../../../images/fl-order-edit-lock.svg)

## Step 3: a summary whose numbers agree
<!-- bite: b22aab1e-9b15-46e9-ad0d-ec8f29bab339 -->

The kitchen wants one screen at the start of each shift: how many orders are waiting, how many plates that is, and today's takings. `GET /orders/summary`, behind the staff key, needs three queries:

```sql
SELECT count(*)::int AS orders, coalesce(sum(quantity), 0)::int AS plates
  FROM orders WHERE status = 'pending';

SELECT coalesce(sum(total_naira), 0)::int AS takings
  FROM orders WHERE created_at >= date_trunc('day', now() AT TIME ZONE 'Africa/Lagos') AT TIME ZONE 'Africa/Lagos';

SELECT name, portions_left FROM dishes WHERE available ORDER BY name;
```

At Read Committed each statement gets its own fresh view. If an order is placed between the first and the second query, the screen shows "12 orders waiting" next to takings that already include a 13th, and a pot that's already one plate lower. Each number was true; together they never were.

At **Repeatable Read**, all three see the snapshot taken at the first query. In psycopg the whole choice is two arguments on the transaction you already open:

```python
    def summary(self):
        with self._pool.connection() as conn:
            with conn.transaction():
                conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
                with conn.cursor(row_factory=dict_row) as cur:
                    cur.execute(
                        "SELECT count(*)::int AS orders, "
                        "coalesce(sum(quantity), 0)::int AS plates "
                        "FROM orders WHERE status = 'pending'"
                    )
                    counts = cur.fetchone()
                    cur.execute(
                        "SELECT coalesce(sum(total_naira), 0)::int AS takings FROM orders "
                        "WHERE created_at >= date_trunc('day', now() AT TIME ZONE 'Africa/Lagos') "
                        "AT TIME ZONE 'Africa/Lagos'"
                    )
                    takings = cur.fetchone()["takings"]
                    cur.execute(
                        "SELECT name, portions_left FROM dishes "
                        "WHERE available ORDER BY name"
                    )
                    dishes = cur.fetchall()
        return {**counts, "takings": takings, "dishes": dishes}
```

The level is written into the SQL by our code from a fixed list of three strings — never from a request parameter (a client-supplied isolation level would be one more injection surface). `READ ONLY` makes Postgres refuse any write in the transaction, which documents the intent and catches a mistake. One psycopg fact to know: `conn.transaction()` itself accepts only a savepoint name and `force_rollback` — the level is *not* its argument. Setting it with `SET TRANSACTION` as the first statement inside the block keeps it transaction-local, so a pooled connection handed back afterwards is back at the default for the next borrower. (The alternative, assigning `conn.isolation_level = psycopg.IsolationLevel.REPEATABLE_READ` before opening, sticks to the pooled connection until someone resets it — a leak of intent between unrelated borrowers.) And a read-only Repeatable Read transaction is never refused: only transactions that *write* can hit the "could not serialize" error that part 2 deals with.

## Seeing one snapshot
<!-- bite: a16e80e9-9345-42d0-a3e9-4341afcf5372 -->

The same three queries, with an order placed between the first and the second.

![The summary three queries with order 13 committed after the first one: at Read Committed the first says 12 orders waiting, the second takings include order 13, and the third shows the pot one plate lower, so the numbers disagree; at Repeatable Read all three see the snapshot from the first query, and order 13 appears in the next summary](../../../images/fl-snapshot.svg)

## The Python in this lesson
<!-- bite: 7b0c00a2-eebb-44b2-b21f-9e4b60fcc750 -->

1. **`conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")`**: The level-setting statement, issued first inside `conn.transaction()` (whose own arguments are only a savepoint name and `force_rollback`). Transaction-local by construction: at commit the connection is back to Read Committed for its next borrower. It is the same fixed-words-only rule as Express's interpolated `BEGIN` — the words are ours, never the client's.
2. **`SELECT ... FOR UPDATE`**: The lock is SQL, not a psycopg feature — psycopg just sends the statement inside the transaction you opened. Outside `transaction()`, the same statement locks for one statement only and protects nothing.
3. **Returning outcome dicts from the repository** (`{"kind": "too-late"}`): The repository reports *what happened* in business-neutral words; the service translates kinds into `AppError`s. (This is the pre-Errors-1 result pattern, kept here because the outcomes branch on database state the lock just read — the service never sees rows.)
4. **`date_trunc('day', now() AT TIME ZONE 'Africa/Lagos') AT TIME ZONE 'Africa/Lagos'`**: "Today" in Lagos time, computed by Postgres. The inner expression produces the Lagos midnight as a local timestamp; the outer `AT TIME ZONE` converts it back to an absolute instant. One source of "today" for the whole app lives in SQL, not in each server's clock settings.
5. **`except psycopg.errors.CheckViolation`**: psycopg maps SQLSTATE classes to exception types (`23514` here). Catching the class is the restock's bridge from a database refusal to our `not-enough-portions` rule error.

## Your project so far
<!-- bite: 3fd9a105-b8d1-4801-ab16-cc916c5ccfa0 -->

```text
mama-put/
└── app/
    ├── menu/
    │   ├── schemas.py            ← NEW: Restock (add -200..200, not 0)
    │   ├── repository.py         ← protocol gains restock(); in-memory does the arithmetic
    │   ├── pg_repository.py      ← restock: portions_left = portions_left + %s (CheckViolation -> 422)
    │   ├── service.py            ← restock, not_found on a missing dish
    │   └── routes.py             ← POST /menu/<int:dish_id>/restock (staff)
    └── orders/
        ├── schemas.py            ← ChangeQuantity (quantity strict int > 0)
        ├── pg_repository.py      ← change_quantity with SELECT ... FOR UPDATE; summary() at Repeatable Read
        ├── service.py            ← 404, 409 order-not-pending, 422 not-enough-portions
        └── routes.py             ← PATCH /orders/<int:order_id>, GET /orders/summary (staff)
```

Only the changed files are shown.

## Common mistakes
<!-- bite: bf5f4d95-ac63-4553-9143-be5dc316083c -->

1. **Sending totals for things that are changed by adding.** Two clients, one lost. Send the change and add it in SQL.
2. **Reading, deciding, then writing without a lock.** Another transaction changes the row in between. `SELECT ... FOR UPDATE`, inside a transaction.
3. **Taking a lock outside a transaction.** Without `transaction()`, the lock ends with its own statement and protects nothing.
4. **Reading related numbers in separate statements at Read Committed.** Each is true; together they may not be. Use one Repeatable Read, read-only transaction.
5. **Letting a request choose the isolation level.** Only ever the fixed levels, chosen by code — psycopg's argument set, never client text.

## Check your understanding
<!-- bite: e110e3ff-9f4f-4451-a279-0b2588cba3dc -->

Try each one before you open the answer.

1. <!-- q: open id="602a8670" -->
   Jollof has 3 portions. Tunde's tablet sends `{"portions_left": 13}` and Kemi's sends `{"portions_left": 8}`, both worked out from 3. How many portions does the database show, and how many are really in the pot?

   <details><summary>Answer</summary>

   It shows whichever was written last, 8 or 13. The pot really holds 18 (3 + 10 + 5). Each tablet did its sum on a value that was already out of date, so one restock was lost.

   </details>

2. <!-- q: mcq id="3165d4db" -->
   Which statement restocks safely, whatever other staff do at the same moment?

   - [x] `UPDATE dishes SET portions_left = portions_left + 5 WHERE id = 1`
   - [ ] `UPDATE dishes SET portions_left = 8 WHERE id = 1`
   - [ ] `SELECT portions_left FROM dishes WHERE id = 1`, then an `UPDATE` with the result plus 5
   - [ ] The same as the second, at Repeatable Read

   <details><summary>Answer</summary>

   The first: Postgres adds 5 to the value it finds while holding the row lock, so a second restock waits and adds to the new value. The others all write a number worked out from a value that may already be stale — and Repeatable Read doesn't help, because the stale value came from a *different request*.

   </details>

3. <!-- q: mcq id="c1fa7617" -->
   Why does `change_quantity` read the order with `SELECT ... FOR UPDATE`?

   - [x] So a second edit of the same order waits, then reads the new quantity
   - [ ] So the order can't be read by the kitchen at all
   - [ ] Because `SELECT` can't run inside a psycopg transaction without it
   - [ ] So Postgres checks the quantity is between 1 and 20

   <details><summary>Answer</summary>

   The code works out the difference from the quantity it read. With the lock, a second edit's `SELECT` waits until the first commits, so it works from the new quantity. Ordinary reads by the kitchen aren't blocked.

   </details>

4. <!-- q: open id="de6d64d9" -->
   An order for 2 plates is edited to 3 and to 4 at the same moment, with no lock. Both edits read 2. How many portions are taken in all, and how many should have been?

   <details><summary>Answer</summary>

   3 are taken: 1 for the edit to 3 (3 − 2) and 2 for the edit to 4 (4 − 2). The order ends at whichever wrote last, say 4 plates, which needed only 2 more portions than the original 2. One portion vanished from the pot.

   </details>

5. <!-- q: gap id="67d85244" answers="Repeatable Read|repeatable read|REPEATABLE READ" -->
   For the kitchen summary, all three queries should see one snapshot of the database. The isolation level that gives that is ___.

   <details><summary>Answer</summary>

   Repeatable Read. Every statement in the transaction sees the database as it was at the transaction's first query — psycopg issues it as `SET TRANSACTION ISOLATION LEVEL REPEATABLE READ` inside the transaction.

   </details>

6. <!-- q: open id="80d3deca" -->
   The summary runs at Repeatable Read and read-only. Can Postgres refuse it with a "could not serialize" error? Why or why not?

   <details><summary>Answer</summary>

   No. That error is for transactions that write something conflicting with another transaction's writes. A read-only transaction only reads its snapshot, so there's nothing to conflict, and it always succeeds.

   </details>

## Practice
<!-- bite: f0875ab2-1267-49bd-9cf9-33e8c916f20c -->

1. Add `POST /menu/<int:dish_id>/restock` (done above — wire the kitchen tablet's instructions to use it). Keep `PATCH` for name, price and availability.
2. Add `PATCH /orders/<int:order_id>` with `change_quantity`, and the summary route at Repeatable Read.
3. Run the lost-restock race by hand: two `curl` restocks of `+10` and `+5` started together with `&`, ten times. Then the same with two `PATCH` totals of `13` and `8`.

**Done when** ten runs of the two restocks always add exactly 15 portions; two parallel edits of one order (to 3 and to 4) leave the pot matching the final quantity; and editing an order the kitchen has marked ready gets `409 order-not-pending`.

## Before moving on
<!-- bite: 2a1d5c68-c1cb-4e38-bcb9-65b530a88ce9 -->

Mama Put no longer loses restocks or miscounts edited orders, and the kitchen's summary shows numbers that were all true at the same moment.

Every fix so far locked a row that already existed. But Mama has a new rule: the kitchen can only have 30 plates waiting at once. "Is there room?" is a question about many orders, including ones that don't exist yet. There's no single row to lock.

**Next:** [[backend/frameworks/flask/02-the-core-backend/016-transactions-and-isolation-2|Transactions and Isolation 2: Write Skew, Serializable and Deadlocks]]. A rule across many rows, Serializable with a retry, and two transactions waiting for each other forever.

## Related
<!-- bite: 8ae8c285-b117-43a5-a859-e01abb7bb5fc -->

- [[backend/05-database-internals/09-isolation-levels-1/index|Isolation Levels 1]]: Read Committed and Repeatable Read, stepped through on two connections
- [[backend/05-database-internals/08-transactions-2/index|Transactions 2]]: atomic updates and `FOR UPDATE`, in any framework
- [[backend/frameworks/flask/02-the-core-backend/013-data-with-postgres-3|Previous: Data with PostgreSQL 3]]

## About this lesson
<!-- bite: c3960efb-e95d-48ed-a26c-89282d1f8e79 -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]] in psycopg sync idiom (`SET TRANSACTION ISOLATION LEVEL ...` as the first statement inside `conn.transaction()`, where Express interpolates a fixed level list into `BEGIN`), and not run as a whole. Verified in scratch while writing on a scratch Postgres: relative restock arithmetic under threaded updates, `SELECT ... FOR UPDATE` edit serialisation, and the Repeatable Read snapshot counts. Scratch ran on `postgres:16-alpine`; lessons pin `postgres:17` (official run queued in LIVE-RUNS).
- **Level:** Intermediate. Lesson 15, part 1 of 2 on transactions and isolation, in [[backend/frameworks/flask/index|Flask]]. Covers isolation levels, lost updates from client-side arithmetic and the relative `UPDATE` that fixes them, `SELECT ... FOR UPDATE` for read-decide-write inside a transaction, editing a pending order safely, and a read-only Repeatable Read snapshot for a summary.
