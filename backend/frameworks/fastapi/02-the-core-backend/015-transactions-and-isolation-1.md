---
id: 7f9ce1fc-994a-44c5-ba0a-5fce7df9f958
---

# Transactions and Isolation 1: Lost Updates and Consistent Reads

**Isolation is how much one transaction is allowed to see of the others running at the same time.**

## Before you start
<!-- bite: 54b9e695-ef53-4f68-931b-5b42833e729a -->

You should have Postgres, asyncpg transactions and the last-plate `UPDATE` from [[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]].

After this lesson you will be able to:

1. Spot a lost update, and fix it with an update that works from the current value.
2. Lock a row with `SELECT ... FOR UPDATE` when the code must read it before deciding.
3. Read several numbers from one consistent snapshot with Repeatable Read.

## What isolation is
<!-- bite: 0aaac06c-c225-46ff-b6fd-ff40c56ddae5 -->

The last plate now goes to exactly one customer. But that was one race, on one row, fixed with one `UPDATE`. What happens when two staff restock the same pot, or the kitchen reads two numbers that should agree? **Postgres lets you choose a level per transaction: Read Committed (the default), Repeatable Read, or Serializable. The higher the level, the more it behaves as if each transaction ran alone, and the more often Postgres has to refuse one and ask you to try again.** A transaction makes its own changes all-or-nothing. Isolation is about everyone else's changes, arriving in the middle of yours.

This is part 1 of 2. Here we fix two races that Read Committed allows, a lost restock and a double-edited order, and give the kitchen a summary whose numbers agree. Part 2 meets a rule no single row can protect, and Serializable.

## Where we stopped
<!-- bite: 655d9898-4b8a-4198-8482-d6baa0372aba -->

Data with PostgreSQL 1–3 made Mama Put's data last, and the last-plate `UPDATE` made "look and take" one step. Postgres ran every statement at its default level, **Read Committed**, and for that one statement it was enough.

But Mama Put now has three more jobs that read and then write: staff restocking the pot, customers changing a pending order, and the kitchen reading its numbers for the day.

## Think of it like this
<!-- bite: 66a41a0d-524c-4e9b-b6bc-7b4cf135feac -->

Mama has one notebook where she writes how many plates are left. Tunde cooks 10 more plates of jollof. He looks: "3 left". He goes to wash his hands. Meanwhile Kemi cooks 5 more, looks ("3 left"), and writes "8". Tunde comes back and writes "13". The pot holds 18 plates; the notebook says 13. Five plates vanished from the books, though nobody ate them.

The fix is to stop writing the answer and start writing the change: "add 10", "add 5". Whoever writes second adds to what's there *now*.

**Where the picture stops working.** In Mama's notebook, Kemi can see Tunde's pen hovering. A database transaction can't see another one's work until it commits, and at Read Committed each statement sees the latest committed value, not the value your earlier statement saw. That gap between two statements is where every race in this lesson lives.

## Terms used in this lesson
<!-- bite: fc0cb3df-27f7-4e4b-b681-0f0e6c97c9f1 -->

1. **Isolation level**: This is the setting that decides what a transaction sees of other transactions' committed changes while it runs.
2. **Read Committed**: This is Postgres's default level. Each statement sees everything committed before that statement started, so two statements in one transaction can see different data.
3. **Repeatable Read**: This is the level where the whole transaction sees one **snapshot**: the database as it was when the transaction's first statement ran.
4. **Lost update**: This is when two transactions read the same value, each computes a new one, and the second write silently replaces the first.
5. **Row lock**: This is a mark Postgres puts on a row being changed (or read with `FOR UPDATE`). Another transaction that wants to change or lock the same row waits until the first commits or rolls back.

## Step 1: the lost restock
<!-- bite: cbdcde5b-d3e9-40f9-a93f-efe27f0a8235 -->

Today staff restock with Data with PostgreSQL 2's `PATCH /menu/{dish_id}`, sending the new total: `{"portions_left": 13}`. The kitchen tablet works it out itself: read the dish, add what was cooked, send the result. That's the notebook story exactly. Two tablets, two reads of `3`, two writes, one lost.

Nothing is wrong with each request on its own. The problem is that **the client did the arithmetic on a value that was already stale when it arrived**. No isolation level on the server fixes that, because the read and the write are two separate requests.

The fix is a route that sends the *change*, and SQL that adds it to whatever is there at the moment of writing:

```sql
UPDATE dishes
   SET portions_left = portions_left + $2
 WHERE id = $1
RETURNING *
```

`portions_left + $2` is worked out by Postgres while it holds the row lock. If Tunde's update runs first, Kemi's waits for it, then adds 5 to 13. Nothing is lost.

In `app/menu/models.py`, the request model (a negative change is a correction; the `CHECK` from Data with PostgreSQL 1 is the floor):

```python
from pydantic import Field, field_validator

class RestockIn(BaseModel):
    add: int = Field(ge=-200, le=200)

    @field_validator("add")
    @classmethod
    def not_zero(cls, value: int) -> int:
        if value == 0:
            raise ValueError("add can't be 0")
        return value
```

In `app/menu/pg_repository.py`, `restock` joins the class (the protocol in `app/menu/repository.py` gains the matching signature, and the in-memory repository implements the same method in plain code):

```python
from asyncpg.exceptions import CheckViolationError

from app.shared.errors import not_found, rule_broken

async def restock(self, dish_id: int, add: int) -> Dish:
    try:
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow(
                "UPDATE dishes SET portions_left = portions_left + $2 WHERE id = $1 RETURNING *",
                dish_id, add,
            )
    except CheckViolationError:
        raise rule_broken(
            "not-enough-portions",
            f"That change would take dish {dish_id} below zero portions.",
        )
    if row is None:
        raise not_found("Dish", dish_id)
    return to_dish(row)
```

And the route, behind the staff key:

```python
@menu_router.post("/{dish_id}/restock", dependencies=[Depends(kitchen_only)])
async def restock_dish(dish_id: int, body: RestockIn):
    return {"data": await menu_service.restock(dish_id, body.add)}
```

A correction that would take the pot below zero is refused by the `CHECK (portions_left >= 0)` from Data with PostgreSQL 1; asyncpg raises it as `CheckViolationError`, and the repository turns it into our `not-enough-portions` rule error — the same code an order that asks for too much gets, because it is the same fact about the world. The service stays a pass-through here by design: the race lives below it, so the fix does too.

## Seeing the lost restock
<!-- bite: 427729d5-8426-4d3a-b424-2e48055151ef -->

Tunde's and Kemi's restocks, sent as totals and sent as changes.

![Two staff restock jollof, which has 3 portions: sent as totals, both read 3, Tunde writes 13 and Kemi writes 8, so the pot shows 8 instead of 18; sent as changes, Kemi's update waits for Tunde's row lock, then adds 5 to 13, giving 18](../../../images/fa-lost-restock.svg)

## Step 2: when the code has to read first
<!-- bite: 1913b0fa-23a5-4689-b7f6-c648e1d833be -->

Some changes can't be written as one `UPDATE`, because the code needs to look before it decides. Customers can now change a pending order: `PATCH /orders/{order_id}` with a new quantity. The steps are:

1. Read the order: its dish, its quantity, and whether it's still pending.
2. Work out the difference: from 2 plates to 3 means take 1 more portion; from 3 to 1 means give 2 back.
3. Take or give back that many portions, and save the new quantity.

Two edits at once, from a phone that sent twice or two family members on one account, both read "2 plates", both work out their difference from 2, and the pot ends up wrong. That's a lost update again, inside our own code.

The fix is to lock the order row when we read it, with `SELECT ... FOR UPDATE`. The second edit's `SELECT` then waits until the first edit commits, and reads the new quantity.

In `app/orders/pg_repository.py` (the protocol gains `change_quantity`, returning an outcome the service maps):

```python
async def change_quantity(self, order_id: int, quantity: int) -> tuple[Order | None, str | None]:
    async with self._pool.acquire() as conn:
        async with conn.transaction():
            row = await conn.fetchrow(
                "SELECT * FROM orders WHERE id = $1 FOR UPDATE", order_id
            )
            if row is None:
                return None, "not-found"
            if row["status"] != "pending":
                return None, "order-not-pending"

            difference = quantity - row["quantity"]        # +1 takes a portion, -2 gives two back
            taken = await conn.fetchrow(
                """UPDATE dishes SET portions_left = portions_left - $2
                    WHERE id = $1 AND portions_left >= $2 AND (available OR $2 <= 0)
                   RETURNING price_naira""",
                row["dish_id"], difference,
            )
            if taken is None:
                return None, "not-enough-portions"

            updated = await conn.fetchrow(
                "UPDATE orders SET quantity = $2, total_naira = $3 WHERE id = $1 RETURNING *",
                order_id, quantity, taken["price_naira"] * quantity,
            )
            return to_order(updated), None
```

## Step 2 (continued): what the lock does
<!-- bite: bdfda88a-fdd6-47f3-b9ff-acfe880f46eb -->

Three things in that code are worth slowing down for.

1. **`FOR UPDATE` locks only for this transaction.** The lock is released at `COMMIT` or `ROLLBACK`, which the `async with conn.transaction():` block ending always does. That's why the read and the writes must be inside one transaction: a lock taken outside one ends with its statement.
2. **The status check is inside the lock.** If the kitchen marks the order ready while the customer is editing, one of them waits for the other. The edit either sees `pending` and finishes, or sees `ready` and returns `order-not-pending`. Never both.
3. **Giving portions back uses the same statement.** When `difference` is negative, `portions_left - (-2)` adds 2, and `portions_left >= -2` is always true. One statement for both directions. `(available OR $2 <= 0)` means a finished dish can still take portions back, but can't give more out.

The order is charged at today's price, which may differ from the price when it was placed. That's a business choice; Mama has decided it's fair. The service turns `not-found` into 404, `order-not-pending` into `409 order-not-pending`, and `not-enough-portions` into the 422 rule error. The request model is a quantity with a shape limit (`Field(gt=0, le=20)`); whether the change is *allowed* is the transaction's business, not the door's.

## Seeing the order edit with a lock
<!-- bite: 94a5ab4a-6f6c-46e4-9720-42929e49f39a -->

Two edits of one order, at the same moment, without and with `FOR UPDATE`.

![An order for 2 plates is edited to 3 and to 4 at the same moment: without a lock both read 2, take 1 and 2 portions, 3 in all, while the order ends at 4 plates, which needed only 2 more; with FOR UPDATE the second edit waits, reads 3, takes 1 more, so 2 portions are taken in all and the books match](../../../images/fa-order-edit-lock.svg)

## Step 3: a summary whose numbers agree
<!-- bite: 80fe1218-a891-48cf-8dd3-49af358fca77 -->

The kitchen wants one screen at the start of each shift: how many orders are waiting, how many plates that is, and today's takings. `GET /orders/summary`, behind the staff key, needs three queries:

```sql
SELECT count(*)::int AS orders, coalesce(sum(quantity), 0)::int AS plates
  FROM orders WHERE status = 'pending';

SELECT coalesce(sum(total_naira), 0)::int AS takings
  FROM orders WHERE created_at >= date_trunc('day', now() AT TIME ZONE 'Africa/Lagos') AT TIME ZONE 'Africa/Lagos';

SELECT name, portions_left FROM dishes WHERE available ORDER BY name;
```

At Read Committed each statement gets its own fresh view. If an order is placed between the first and the second query, the screen shows "12 orders waiting" next to takings that already include a 13th, and a pot that's already one plate lower. Each number was true; together they never were.

At **Repeatable Read**, all three see the snapshot taken at the first statement. asyncpg takes the level as a transaction argument, so no helper needs extending — the choice sits at the call site, from our own fixed words, never from a request:

```python
async def kitchen_summary(self) -> KitchenSummary:
    async with self._pool.acquire() as conn:
        async with conn.transaction(isolation="repeatable_read", readonly=True):
            counts = await conn.fetchrow(
                """SELECT count(*)::int AS orders, coalesce(sum(quantity), 0)::int AS plates
                     FROM orders WHERE status = 'pending'"""
            )
            takings = await conn.fetchval(
                """SELECT coalesce(sum(total_naira), 0)::int FROM orders
                    WHERE created_at >= date_trunc('day', now() AT TIME ZONE 'Africa/Lagos')
                                       AT TIME ZONE 'Africa/Lagos'"""
            )
            dishes = await conn.fetch(
                "SELECT name, portions_left FROM dishes WHERE available ORDER BY name"
            )
            return KitchenSummary(
                orders_waiting=counts["orders"],
                plates_waiting=counts["plates"],
                takings_today=takings,
                available=[
                    DishPortions(name=row["name"], portions_left=row["portions_left"])
                    for row in dishes
                ],
            )
```

`KitchenSummary` and `DishPortions` are two small models in `app/orders/models.py`; the route pattern mirrors the others:

```python
@orders_router.get("/summary", dependencies=[Depends(kitchen_only)])
async def kitchen_summary():
    return {"data": await orders_service.kitchen_summary()}
```

Two registration notes. First, `/summary` is a fixed path beside `/orders/{order_id}`: here the `int` converter on `order_id` already refuses the text `"summary"`, so the routes work in either order — but register fixed paths first anyway, the habit from Routing, because converters change. Second, `readonly=True` makes Postgres refuse any write in the transaction, which documents the intent and catches a mistake. And a read-only Repeatable Read transaction is never refused: only transactions that *write* can hit the "could not serialize" error that part 2 deals with.

## Seeing one snapshot
<!-- bite: 57492e43-e640-4362-8682-aa822cc1b799 -->

The same three queries, with an order placed between the first and the second.

![The summary's three queries with order 13 committed after the first one: at Read Committed the first says 12 orders waiting, the second's takings include order 13, and the third shows the pot one plate lower, so the numbers disagree; at Repeatable Read all three see the snapshot from the first query, and order 13 appears in the next summary](../../../images/fa-snapshot.svg)

## The Python in this lesson
<!-- bite: ba78498a-7040-49c3-8468-81e83445c5c0 -->

1. **`@field_validator("add")` with `raise ValueError`**: A field-level rule Python-side: `0` restocks nothing, so the model refuses it with that message — a 422 at the door naming `add`, before any SQL.
2. **`except CheckViolationError:`**: asyncpg translates Postgres error codes into exception classes (23514 is the class here). Catching the class turns a database refusal into our domain error; catching by class, never by message text, is what survives version changes.
3. **`conn.transaction(isolation="repeatable_read", readonly=True)`**: asyncpg's transaction arguments become the `BEGIN` options. The isolation string is our code's fixed word at the call site — a request can never choose it, because no request data reaches this line.
4. **`return None, "order-not-pending"` inside the transaction block**: Returning from inside `async with conn.transaction():` still commits the (empty) transaction on the way out — but here nothing was written before the check, so there is nothing to commit. The outcome travels to the service, which owns the HTTP meaning.
5. **`tuple[Order | None, str | None]`**: The repository-to-service outcome shape from Structuring a FastAPI App, now with three reasons. Repositories report outcomes; services raise domain errors.

## Your project so far
<!-- bite: dbfb964b-0805-41d1-ac79-708388a72402 -->

```text
mama-put/
└── app/
    ├── menu/
    │   ├── models.py             ← NEW: RestockIn (add can't be 0)
    │   ├── pg_repository.py      ← restock(dish_id, add): relative UPDATE, CHECK -> rule error
    │   ├── repository.py         ← protocol gains restock; in-memory implements it too
    │   └── routes.py             ← POST /menu/{dish_id}/restock (staff)
    └── orders/
        ├── models.py             ← NEW: ChangeQuantityIn, KitchenSummary, DishPortions
        ├── pg_repository.py      ← change_quantity with SELECT ... FOR UPDATE;
        │                            kitchen_summary at Repeatable Read, read-only
        ├── service.py            ← 404, 409 order-not-pending, 422 not-enough-portions
        └── routes.py             ← PATCH /orders/{order_id}, GET /orders/summary (staff)
```

Only the changed files are shown.

## Common mistakes
<!-- bite: ce0e0f6f-9829-4a7e-a1f2-6ab32509974a -->

1. **Sending totals for things that are changed by adding.** Two clients, one lost. Send the change and add it in SQL.
2. **Reading, deciding, then writing without a lock.** Another transaction changes the row in between. `SELECT ... FOR UPDATE`, inside a transaction.
3. **Taking a lock outside a transaction.** Without `BEGIN`, the lock ends with its own statement and protects nothing.
4. **Reading related numbers in separate statements at Read Committed.** Each is true; together they may not be. Use one Repeatable Read, read-only transaction.
5. **Putting a request's text into an isolation argument.** Only ever the fixed levels, chosen by code at the call site (`isolation="repeatable_read"`), never by a client.

## Check your understanding
<!-- bite: 7a635fd7-68bb-43bc-b255-ae24da67b2f7 -->

Try each one before you open the answer.

1. <!-- q: open id="dd61f1c9" -->
   Jollof has 3 portions. Tunde's tablet sends `{"portions_left": 13}` and Kemi's sends `{"portions_left": 8}`, both worked out from 3. How many portions does the database show, and how many are really in the pot?

   <details><summary>Answer</summary>

   It shows whichever was written last, 8 or 13. The pot really holds 18 (3 + 10 + 5). Each tablet did its sum on a value that was already out of date, so one restock was lost.

   </details>

2. <!-- q: mcq id="3aa2d0f7" -->
   Which statement restocks safely, whatever other staff do at the same moment?

   - [x] `UPDATE dishes SET portions_left = portions_left + 5 WHERE id = 1`
   - [ ] `UPDATE dishes SET portions_left = 8 WHERE id = 1`
   - [ ] `SELECT portions_left FROM dishes WHERE id = 1`, then an `UPDATE` with the result plus 5
   - [ ] The same as the second, at Repeatable Read

   <details><summary>Answer</summary>

   The first: Postgres adds 5 to the value it finds while holding the row lock, so a second restock waits and adds to the new value. The others all write a number worked out from a value that may already be stale — and Repeatable Read on the *server* cannot fix a read that happened in an earlier *request*.

   </details>

3. <!-- q: mcq id="86ddcb12" -->
   Why does `change_quantity` read the order with `SELECT ... FOR UPDATE`?

   - [x] So a second edit of the same order waits, then reads the new quantity
   - [ ] So the order can't be read by the kitchen at all
   - [ ] Because `SELECT` can't run inside a transaction without it
   - [ ] So Postgres checks the quantity is between 1 and 20

   <details><summary>Answer</summary>

   The code works out the difference from the quantity it read. With the lock, a second edit's `SELECT` waits until the first commits, so it works from the new quantity. Ordinary reads by the kitchen aren't blocked.

   </details>

4. <!-- q: open id="1521ea06" -->
   An order for 2 plates is edited to 3 and to 4 at the same moment, with no lock. Both edits read 2. How many portions are taken in all, and how many should have been?

   <details><summary>Answer</summary>

   3 are taken: 1 for the edit to 3 (3 − 2) and 2 for the edit to 4 (4 − 2). The order ends at whichever wrote last, say 4 plates, which needed only 2 more portions than the original 2. One portion vanished from the pot.

   </details>

5. <!-- q: gap id="e47f2970" answers="Repeatable Read|repeatable read|REPEATABLE READ" -->
   For the kitchen summary, all three queries should see one snapshot of the database. The isolation level that gives that is ___.

   <details><summary>Answer</summary>

   Repeatable Read. Every statement in the transaction sees the database as it was at the transaction's first query.

   </details>

6. <!-- q: open id="ca0a9b47" -->
   The summary runs at Repeatable Read and `readonly=True`. Can Postgres refuse it with a "could not serialize" error? Why or why not?

   <details><summary>Answer</summary>

   No. That error is for transactions that write something conflicting with another transaction's writes. A read-only transaction only reads its snapshot, so there's nothing to conflict, and it always succeeds.

   </details>

## Practice
<!-- bite: 780eb038-cfdd-4a58-9c16-7b36d062e2b0 -->

1. Add `POST /menu/{dish_id}/restock` (above) and change the kitchen tablet's instructions to use it. Keep `PATCH` for name, price and availability.
2. Add `PATCH /orders/{order_id}` with `change_quantity`, and the summary route at Repeatable Read.
3. Run the lost-restock race by hand: two `curl` restocks of `+10` and `+5` started together with `&`, ten times. Then the same with two `PATCH` totals of `13` and `8`.

**Done when** ten runs of the two restocks always add exactly 15 portions; two parallel edits of one order (to 3 and to 4) leave the pot matching the final quantity; and editing an order the kitchen has marked ready gets `409 order-not-pending`.

## Before moving on
<!-- bite: f3798ed7-cc0f-4366-addd-46c667ebebd8 -->

Mama Put no longer loses restocks or miscounts edited orders, and the kitchen's summary shows numbers that were all true at the same moment.

Every fix so far locked a row that already existed. But Mama has a new rule: the kitchen can only have 30 plates waiting at once. "Is there room?" is a question about many orders, including ones that don't exist yet. There's no single row to lock.

**Next:** [[backend/frameworks/fastapi/02-the-core-backend/016-transactions-and-isolation-2|Transactions and Isolation 2: Write Skew, Serializable and Deadlocks]]. A rule across many rows, Serializable with a retry, and two transactions waiting for each other forever.

## Related
<!-- bite: db3c33ad-cadd-4154-8e8d-fd425d18807f -->

- [[backend/05-database-internals/09-isolation-levels-1/index|Isolation Levels 1]] — Read Committed and Repeatable Read, stepped through on two connections
- [[backend/05-database-internals/08-transactions-2/index|Transactions 2]] — atomic updates and `FOR UPDATE`, in any framework
- [[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|Previous: Data with PostgreSQL 3]]

## About this lesson
<!-- bite: 8e2ff621-6058-4589-b0e6-743b2c8f058b -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]] in asyncpg idiom, and not run. Differences pinned: asyncpg's `conn.transaction(isolation=..., readonly=...)` options replace Express's extended helper (call-site words, never request data), and `CheckViolationError` is the class that carries the below-zero correction refusal. Live-check risks: that exception class name in the installed asyncpg, `FOR UPDATE` row-lock behaviour as written, and the `/summary`-before-`/{order_id}` registration with the `int` converter.
- **Level:** Intermediate. Lesson 15, part 1 of 2 on transactions and isolation, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers isolation levels, lost updates from client-side arithmetic and the relative `UPDATE` that fixes them, `SELECT ... FOR UPDATE` for read-decide-write inside a transaction, editing a pending order safely, and a read-only Repeatable Read snapshot for a summary.
