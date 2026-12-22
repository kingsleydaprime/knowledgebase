---
id: bf63e06a-e391-4c1a-948a-e0a900b71698
---

# Data with PostgreSQL 3: The Last Plate

**A transaction is a group of SQL statements that succeed or fail together: `BEGIN`, the statements, then `COMMIT` to keep them all or `ROLLBACK` to undo them all.**

## Before you start
<!-- bite: 1f71c7a5-79c5-4e49-9df0-59a822b888c2 -->

You should have `app/db/pool.py` and the Postgres menu repository from [[backend/frameworks/fastapi/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]], scratch-verified against the seeded tables.

After this lesson you will be able to:

1. Spot a check-then-act race, and fix it with a conditional `UPDATE`.
2. Use a transaction so "take the portions and create the order" either fully happens or doesn't happen at all.
3. Switch the whole app to Postgres in the composition root — which, for an async pool, lives in FastAPI's lifespan.

## What a transaction is
<!-- bite: 757fc0ed-e306-4418-9a19-7180f2db6b59 -->

The menu lives in Postgres now. But Mama has one plate of jollof left, and Ada and Bayo order it at the same moment. So who gets it, and how do we make sure it's never both? Nothing in between is ever seen half-done.

This is part 3 of 3. We meet a race condition, fix it inside one statement, wrap the order in asyncpg's transaction context manager, and then switch the app over through the lifespan and race two orders for real.

## Where we stopped
<!-- bite: e9b39fb9-bb4b-4533-9592-51d9902daf4f -->

Part 2 gave us a menu repository on Postgres. Two jobs are left: the orders repository, which must take portions from the pot and write the order, and the app's startup, which still builds in-memory lists. The first job hides the hardest bug in this subject so far.

## Terms used in this lesson
<!-- bite: 429530bc-bf6f-4e87-b71c-fa72ef49ad92 -->

1. **Transaction**: This is a group of SQL statements that succeed or fail together. You start with `BEGIN`, end with `COMMIT` to keep everything, or `ROLLBACK` to undo everything. asyncpg's `async with conn.transaction():` is that shape as a context manager.
2. **Race condition**: This is also called a **race**. It is a bug where the outcome depends on the timing of concurrent operations: two requests both check a condition, both pass, and both act on a world that changed in between.
3. **Row lock**: This is the lock Postgres holds on a row being updated. Other updates to that row wait, then re-check their `WHERE` against the committed new version. It is what makes the conditional `UPDATE` below safe.

## Step 1: the last plate, with a transaction
<!-- bite: 9fe4a691-db07-471d-9b81-b149fe0d936b -->

Now the hard problem. Mama has 1 plate of jollof left. Ada and Bayo order at the same moment.

The obvious code looks like this:

```python
dish = await menu_service.get(dish_id)                 # Ada sees 1 left. Bayo sees 1 left.
if dish.portions_left < quantity: raise ...            # both pass
await menu_repository.update(dish_id, {"portions_left": dish.portions_left - quantity})  # both write 0
await orders_repository.create(...)                    # two orders, one plate
```

Between "look" and "take", the other request slipped in. This is a race condition, and it's the kind of bug that never shows up when you test alone on your laptop, then shows up every Friday at lunch.

The fix has two parts.

**Part 1: look and take in one statement.**

```sql
UPDATE dishes
   SET portions_left = portions_left - $2
 WHERE id = $1 AND available AND portions_left >= $2
RETURNING price_naira
```

Postgres locks the row while it updates it. If Ada's update goes first, Bayo's update waits; then it checks `portions_left >= 1` again, finds 0, and updates **nothing**. No row comes back, so we know he was too late. No race.

**Part 2: take the plate and write the order together.** If we take the portion and then the order insert fails (a bug, the server crashes in between), Mama's pot shows one plate fewer and nobody has an order. A transaction makes both happen, or neither.

Where does the transaction live? It must see both the `dishes` and `orders` tables, so we give the orders repository one job that needs both: **place an order, taking the portions**. The orders protocol becomes:

```python
# app/orders/repository.py
from typing import Protocol

class OrdersRepository(Protocol):
    async def place_taking_portions(self, dish_id: int, quantity: int) -> Order | None: ...
    async def find_by_id(self, order_id: int) -> Order | None: ...
    async def update_status(self, order_id: int, status: OrderStatus) -> Order | None: ...
```

asyncpg needs no transaction helper of Express's `inTransaction` shape: a borrowed connection and its context manager *are* the helper. `app/orders/pg_repository.py`:

```python
import asyncpg

from app.orders.models import Order, OrderStatus
from app.orders.repository import OrdersRepository

def to_order(row) -> Order:
    return Order(
        id=row["id"],
        dish_id=row["dish_id"],
        quantity=row["quantity"],
        total_naira=row["total_naira"],
        status=row["status"],
        created_at=row["created_at"],
    )

class PgOrdersRepository:
    def __init__(self, pool: asyncpg.Pool):
        self._pool = pool

    async def place_taking_portions(self, dish_id: int, quantity: int) -> Order | None:
        async with self._pool.acquire() as conn:
            async with conn.transaction():
                taken = await conn.fetchrow(
                    """UPDATE dishes SET portions_left = portions_left - $2
                        WHERE id = $1 AND available AND portions_left >= $2
                       RETURNING price_naira""",
                    dish_id, quantity,
                )
                if taken is None:
                    return None
                row = await conn.fetchrow(
                    """INSERT INTO orders (dish_id, quantity, total_naira)
                       VALUES ($1, $2, $3)
                       RETURNING *""",
                    dish_id, quantity, taken["price_naira"] * quantity,
                )
                return to_order(row)

    async def find_by_id(self, order_id: int) -> Order | None:
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow("SELECT * FROM orders WHERE id = $1", order_id)
            return to_order(row) if row is not None else None

    async def update_status(self, order_id: int, status: OrderStatus) -> Order | None:
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow(
                "UPDATE orders SET status = $2 WHERE id = $1 RETURNING *",
                order_id, status,
            )
            return to_order(row) if row is not None else None

def create_pg_orders_repository(pool: asyncpg.Pool) -> PgOrdersRepository:
    return PgOrdersRepository(pool)
```

Two details to notice. First, returning `None` from inside `async with conn.transaction():` leaves the block normally, so the (empty) transaction commits — harmless, because the conditional `UPDATE` changed nothing when it matched no row. Second, the price comes from the `UPDATE ... RETURNING price_naira`, the price **at the moment of ordering**, read inside the transaction. If Mama changes the price a second later, this order keeps the price the customer saw.

(`Order` gains `created_at: datetime` in `app/orders/models.py` — the database fills it in via `DEFAULT now()`, asyncpg hands back a `datetime`, and the in-memory repository sets `datetime.now(timezone.utc)` when it creates one. We'll need it for sorting and paging in [[backend/frameworks/fastapi/03-designing-the-api-properly/018-listing-2|Pagination, Filtering, Searching, Sorting and Field Selection 2]].)

And the in-memory orders repository is updated to the new protocol: its constructor now takes the menu repository, and `place_taking_portions` does the same check-and-take in plain code (find the dish, check portions, decrement the shared `Dish` object, append the order). One honest difference: the in-memory version cannot promise the same atomicity under truly concurrent requests — it exists for tests, where requests are played one at a time. The PostgreSQL version is the one that races safely.

And the service? It keeps the business rules and gives the "too late" answer its business meaning:

```python
# app/orders/service.py (place only; the rest is unchanged)
async def place(self, new_order: NewOrder) -> Order:
    if new_order.quantity > 20:
        raise rule_broken("too-many-plates", "You can order at most 20 plates at once.")
    dish = await self._menu_service.get(new_order.dish_id)     # raises not_found
    if not dish.available:
        raise rule_broken("dish-unavailable", f"{dish.name} is finished for today.")
    order = await self._orders_repository.place_taking_portions(
        new_order.dish_id, new_order.quantity
    )
    if order is None:
        raise rule_broken(
            "not-enough-portions",
            f"There isn't enough {dish.name} left for {new_order.quantity}.",
        )
    return order
```

Is it a bit odd that the *orders* repository updates the *dishes* table? A little, and it's a real trade-off. The alternative is a "unit of work": the service opens the transaction and passes the connection to both repositories. That's cleaner on paper, but then the service has to know about database connections. For one operation like this, keeping the transaction inside one repository method is simpler and very common. If you find yourself needing many cross-table transactions, that's when the unit of work earns its keep.

## Seeing the last plate
<!-- bite: 4b994cbd-543b-4073-a3e3-bfdc06f43514 -->

Both ways side by side: looking then taking on the left (narrated above), one conditional `UPDATE` on the right.

![The last plate: Ada takes the final portion with one conditional UPDATE and gets 201; Bayo waits on the row lock, finds 0 left, updates nothing and gets 422 not-enough-portions; 20 orders for 5 portions give exactly five 201s](../../../images/fa-last-plate.svg)

## Step 2: switch the app over — in the lifespan
<!-- bite: 781605d8-6037-436e-acb1-e8c9218fc820 -->

Express switched in one line of its composition root, because its pool constructor is synchronous. Ours cannot be: `await asyncpg.create_pool(...)` is async work, and module import (where `app = create_app(...)` runs) is synchronous. FastAPI's answer is the **lifespan**: an async context manager uvicorn runs at startup, before the first request, and again at shutdown. Anything awaited belongs there, and the composition root moves with it.

In `app/factory.py`, `create_app` keeps everything synchronous (middleware, handlers) and gains the lifespan; the services are built inside it, from the pool:

```python
from contextlib import asynccontextmanager
import os

import asyncpg
from fastapi import FastAPI

from app.db.pool import create_pool
from app.menu.pg_repository import PgMenuRepository
from app.menu.service import MenuService, create_menu_service
from app.orders.pg_repository import PgOrdersRepository
from app.orders.service import OrdersService, create_orders_service
from app.shared.kitchen_only import create_kitchen_only
# ...routers factories, handlers and middleware as before...

def build_services(pool: asyncpg.Pool) -> tuple[MenuService, OrdersService]:
    menu_service = create_menu_service(PgMenuRepository(pool))
    orders_service = create_orders_service(PgOrdersRepository(pool), menu_service)
    return menu_service, orders_service

def create_app(staff_key: str) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        pool = await create_pool(os.environ["DATABASE_URL"])
        app.state.pool = pool
        menu_service, orders_service = build_services(pool)
        app.include_router(create_menu_router(menu_service, create_kitchen_only(staff_key)))
        app.include_router(create_orders_router(orders_service))
        yield
        await pool.close()

    app = FastAPI(title="Mama Put API", lifespan=lifespan)
    # ...middleware and handler registrations as before...
    return app
```

And `app/main.py` shrinks to environment + one call:

```python
import os

from dotenv import load_dotenv

from app.factory import create_app

load_dotenv()

app = create_app(staff_key=os.environ.get("STAFF_KEY", ""))
```

Read `build_services` top to bottom as before — repositories first, then the services that use them — but note where it lives now and why: it needs a pool, a pool needs awaiting, and awaiting at startup is the lifespan's job. `include_router` inside the lifespan is fine for the same reason: startup finishes before uvicorn serves anything, so every route is registered before the first request arrives. Compare with Wiring Dependencies: the in-memory factories became the Postgres ones in exactly one function. Nothing in the services or routes changed for the menu. Structuring a FastAPI App and Wiring Dependencies were paying for this moment.

(The in-memory repositories stay, updated to the new orders protocol as described in Step 1. Tests use them in [[backend/frameworks/fastapi/04-who-can-do-what/034-testing-1|Testing 1]] — including the orders-service test from Wiring Dependencies, whose fake menu now arrives as an in-memory menu repository seeded with the finished dish, built through the real `MenuService`.)

## Trying the last plate
<!-- bite: 80c7d2d3-ba6d-42cf-8932-d806884005bc -->

```bash
uv run uvicorn app.main:app --reload

# Set jollof to exactly 1 portion
curl -s -X PATCH http://127.0.0.1:8000/menu/1 -H "Content-Type: application/json" \
  -H "X-Staff-Key: jollof123" -d '{"portions_left":1}'

# Two orders at the same moment (the & runs the first in the background)
curl -s -X POST http://127.0.0.1:8000/orders -H "Content-Type: application/json" \
  -d '{"dish_id":1,"quantity":1}' &
curl -s -X POST http://127.0.0.1:8000/orders -H "Content-Type: application/json" \
  -d '{"dish_id":1,"quantity":1}'
```

Predict before you run it: how many get `201`, and what does the other one get? Exactly one gets `201 {"data": ...}`. The other gets a 422 problem, code `not-enough-portions`. Run it ten times; it's never two.

Then stop the app, start it again, and `curl http://127.0.0.1:8000/orders/1`. The order is still there. Okay!!!!! Mama's notebook works.

## Do you need an ORM?
<!-- bite: 0f230533-fc17-4fe7-9302-4383e097c34c -->

FastAPI gives you a router and nothing else — no database layer, no ORM. Everything you just built by hand (the pool, the repositories, the row mapping, the guarded `UPDATE`) is machinery a library could do for you: an **ORM** writes the SQL from your types and maps rows to objects. Production FastAPI apps very often add one — SQLAlchemy is the best known in Python — and just as often keep hand-written SQL for the queries that matter, behind the same repository protocols you built in Structuring a FastAPI App. The main track of this subject stays on asyncpg raw SQL, because you should feel both sides: nobody should meet an ORM before writing SQL by hand and seeing what it generates. There are **optional lessons after the next one** that build both roads — SQLAlchemy (014a–014b) and Tortoise (014c–014d) — behind the same `MenuRepository` and `OrdersRepository` protocols, last plate and all. [[backend/frameworks/fastapi/02-the-core-backend/014-do-you-need-an-orm|Do You Need an ORM?]] comes next and makes the choice; after it, the main track continues at [[backend/frameworks/fastapi/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]].

## The Python in this lesson
<!-- bite: d1c01bc6-c06f-4b7d-9e09-fc76270c282e -->

1. **`async with self._pool.acquire() as conn:`**: Borrows one connection for the whole block. A transaction exists on one connection, so the `UPDATE` and the `INSERT` inside must share this `conn` — two separate acquires would be two connections and no transaction.
2. **`async with conn.transaction():`**: Starts a transaction on that connection; clean exit commits, any exception rolls back. No explicit `BEGIN`/`COMMIT` lines — the context manager is the asyncpg idiom.
3. **`return None` inside the transaction block**: Leaving the block normally commits it. Here that is harmless (the conditional `UPDATE` already changed nothing), and it is worth knowing rather than fearing: the commit commits *nothing*, because there was nothing to commit.
4. **`@asynccontextmanager` + `yield`**: Defines an async context manager as a function: code before `yield` is startup, code after is shutdown. Passing it as `FastAPI(lifespan=...)` is FastAPI's startup/shutdown hook.
5. **`await pool.close()` after the `yield`**: Runs when uvicorn shuts the app down. Closing deliberately is what lets the process actually exit with connections returned.

## Your project so far
<!-- bite: 5a424b47-410b-4ecc-aaee-c7c311d8ea43 -->

```text
mama-put/
├── .env                          ← DATABASE_URL, STAFF_KEY (never committed)
├── .env.example
├── migrations/
│   ├── 001_create_dishes.sql
│   └── 002_create_orders.sql     ← (+ 003 from Data with PostgreSQL 1's practice)
├── scripts/
│   ├── migrate.py · seed.py
└── app/
    ├── main.py                   ← load_dotenv(), then app = create_app(staff_key)
    ├── factory.py                ← create_app(staff_key); lifespan builds the pool,
    │                                 the Postgres repositories and the services,
    │                                 includes the routers, closes the pool on shutdown
    ├── db/
    │   └── pool.py               ← create_pool()
    ├── menu/
    │   ├── models.py             ← Dish/NewDish carry portions_left
    │   ├── repository.py         ← in-memory, kept for tests
    │   ├── pg_repository.py      ← the app's menu storekeeper now
    │   ├── service.py
    │   └── routes.py
    ├── orders/
    │   ├── models.py             ← Order has created_at
    │   ├── repository.py         ← in-memory, updated to place_taking_portions
    │   ├── pg_repository.py      ← NEW: the transaction that takes portions and writes the order
    │   ├── service.py            ← "not-enough-portions" rule
    │   └── routes.py
    └── shared/                   ← errors, request_id, log_requests, kitchen_only
```

## Common mistakes
<!-- bite: 7311b585-51e1-4dbd-9d67-bac12d57628a -->

1. **Forgetting the `async with` around `acquire()`.** A borrowed connection that is never returned drains the pool: after ten leaked borrows, every request waits forever. The context manager is the release.
2. **Running a "transaction" across two acquires.** Each `acquire` may hand back a *different* connection, so statements in two blocks share no transaction. One borrow, one `async with conn.transaction():`, all its statements.
3. **Check-then-act.** Reading a value, deciding in Python, then writing it back is a race. Put the condition in the `UPDATE`'s `WHERE`.

## Check your understanding
<!-- bite: 568a3b9e-7b58-4386-8824-11dfdaa5f749 -->

Try each one before you open the answer.

1. <!-- q: open id="0cdb2c33" -->
   An orders repository does the `UPDATE dishes ...` and the `INSERT INTO orders ...` in two separate `pool.acquire()` blocks, not inside one transaction. What can go wrong?

   <details><summary>Answer</summary>

   The two blocks may borrow different connections with no transaction around them. If the insert fails after the update (a bug, a crash), a portion is taken and no order exists. They're no longer guaranteed to happen together.

   </details>

2. <!-- q: mcq id="46ae413b" -->
   Mama runs two copies of the app behind a load balancer, both using the same Postgres. Does the last-plate fix still work?

   - [x] Yes: the row lock and the condition are in the database both copies share
   - [ ] No: each copy needs its own lock
   - [ ] Only if the load balancer sends both orders to the same copy
   - [ ] Only with a Redis lock as well

   <details><summary>Answer</summary>

   The protection is in Postgres, which both copies share: the row lock and the `portions_left >= $2` condition. The copies don't need to know about each other.

   </details>

3. <!-- q: exact id="5c924a1e" answer="5" accept="five" -->
   A dish has 5 portions left. 20 customers each order 1 plate at the same moment, and the repository uses `UPDATE dishes SET portions_left = portions_left - 1 WHERE id = $1 AND portions_left >= 1`. How many orders succeed?

   <details><summary>Answer</summary>

   5. Each `UPDATE` waits its turn on the row; after five of them the condition `portions_left >= 1` is false, so the other fifteen update nothing and get 422.

   </details>

4. <!-- q: mcq id="c2893624" -->
   Why does `async with self._pool.acquire() as conn:` matter for correctness under failure?

   - [x] The connection returns to the pool even when the block raises, so failed orders don't drain it
   - [ ] Because `acquire` only works inside a context manager
   - [ ] It commits the transaction for you
   - [ ] So the rollback runs first

   <details><summary>Answer</summary>

   The context manager releases the connection on every exit path — clean, error, or early `return`. Released only on success, every failed order would keep its connection forever, and the pool would run dry.

   </details>

5. <!-- q: open id="b5f1186e" -->
   The obvious code reads the dish, checks `portions_left` in Python, then writes the new number back. Why is that a race, and why does putting the condition in the `UPDATE`'s `WHERE` fix it?

   <details><summary>Answer</summary>

   Between the read and the write, another request can read the same old number, so both pass the check. In one `UPDATE`, Postgres locks the row, and the second request re-checks the condition after the first commits, so it sees the new number.

   </details>

## Practice
<!-- bite: 548d130e-fe6c-49fe-aadc-b81baccc473e -->

1. Add a rule to `PgOrdersRepository.update_status`: only move forward, in SQL. The `WHERE` should only match allowed changes — `(status = 'pending' AND $2 = 'ready') OR (status = 'ready' AND $2 = 'collected')` — so two kitchen staff clicking at once can't skip a step. Return `None` if nothing matched, and have the service turn that into `conflict("bad-status-change", ...)` (reading the order first, with `get`, so a missing order still answers 404 `not_found`).
2. Try the race again with 20 parallel orders for 5 portions (`for i in $(seq 20); do curl -s -o /dev/null -w "%{http_code}\n" -X POST http://127.0.0.1:8000/orders -H "Content-Type: application/json" -d '{"dish_id":1,"quantity":1}' & done; wait`). Count the 201s.

**Done when** a dish survives a restart, the status can't go backwards even with two parallel requests, and the 20-for-5 test gives exactly five 201s.

## Before moving on
<!-- bite: 9ee8a211-1adb-4041-b54c-b9168ffdb00d -->

Mama Put API now keeps everything in Postgres. Data survives restarts, two copies of the app agree, and the last plate goes to exactly one customer.

But the last plate was one race, on one row, fixed by one `UPDATE`. Staff restocking the same pot, customers changing an order, and the kitchen reading several numbers at once are races too, and they need more than one statement.

**Next:** [[backend/frameworks/fastapi/02-the-core-backend/014-do-you-need-an-orm|Do You Need an ORM?]]. The choice between SQL you write and SQL a library writes, the signals for switching, and the hybrid most production teams run.

## Related
<!-- bite: 8f93509d-b8ff-4629-b979-02383ec527b6 -->

- [[backend/frameworks/fastapi/02-the-core-backend/012-data-with-postgres-2|Previous: Data with PostgreSQL 2]]
- [[backend/05-database-internals/08-transactions-2/index|Transactions 2]] — the last plate sold twice, stepped through on two connections
- [[backend/05-database-internals/index|Database Internals]] — the ideas in any framework: indexes, plans, transactions, isolation, N+1, pools and migrations
- [[databases/index|Databases]] — how Postgres works inside: indexes, transactions and locks

## About this lesson
<!-- bite: 6df0d372-168a-4e86-8912-63d4c37d902b -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] with asyncpg, and not run. The switch-over differs from Express's one line by necessity: pool creation is awaited work, so the composition root (`build_services(pool)`) runs in FastAPI's lifespan in `factory.py`, with routers included at startup. The optional ORM detour (014a–014d: SQLAlchemy, then Tortoise) follows this lesson, behind the same protocols, and keeps this subject's migration runner as schema owner. Live-check risks: `include_router` inside lifespan, `conn.transaction()` semantics on the early-`None` return, and the in-memory orders repository's updated protocol construction.
- **Level:** Intermediate. Lesson 13, part 3 of 3 on PostgreSQL, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers the check-then-act race, a conditional `UPDATE` to stop the last-plate race, asyncpg transactions, and switching the app to Postgres in the lifespan composition root. Written against asyncpg and PostgreSQL 17.
