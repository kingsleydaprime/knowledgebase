---
id: d090062f-7c68-421d-9798-799fc2f2aca7
---

# Data with PostgreSQL 3: The Last Plate

**A transaction is a group of SQL statements that succeed or fail together: `BEGIN`, the statements, then `COMMIT` to keep them all or `ROLLBACK` to undo them all.**

## Before you start
<!-- bite: 70f1c2f8-a1f8-4440-a1d5-ab71175f65af -->

You should have `app/db/pool.py` and the Postgres menu repository from [[backend/frameworks/flask/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]].

After this lesson you will be able to:

1. Spot a check-then-act race, and fix it with a conditional `UPDATE`.
2. Use a transaction so "take the portions and create the order" either fully happens or doesn't happen at all.
3. Switch the whole app to Postgres with one change in the composition root.

## What a transaction is
<!-- bite: e9715e1f-ce09-4e20-8b0c-b2ca99ece13b -->

The menu lives in Postgres now. But Mama has one plate of jollof left, and Ada and Bayo order it at the same moment. So who gets it, and how do we make sure it's never both? Nothing in between is ever seen half-done.

This is part 3 of 3. We meet a race condition, fix it inside one statement, wrap the order in a transaction, and then switch the app over and race two orders for real.

## Where we stopped
<!-- bite: 2c97f653-0465-47de-af90-cb6d06d48844 -->

Part 2 gave us a menu repository on Postgres. Two jobs are left: the orders repository, which must take portions from the pot and write the order, and `build_services()` in `app/main.py`, which still builds the lists. The first job hides the hardest bug in this subject so far.

## Terms used in this lesson
<!-- bite: e5cc9ac0-58ed-445e-8086-633c492386b1 -->

1. **Transaction**: This is a group of SQL statements that succeed or fail together. You start with `BEGIN`, end with `COMMIT` to keep everything, or `ROLLBACK` to undo everything.
2. **Race condition**: This is a bug that needs two things happening at once: the answer to a check changes between checking it and acting on it, so both actors act on the stale answer.

## Step 1: the last plate, with a transaction
<!-- bite: e18c80f1-0bd7-42f1-9176-ed9ccce48a95 -->

Now the hard problem. Mama has 1 plate of jollof left. Ada and Bayo order at the same moment.

The obvious code looks like this:

```python
dish = menu_repository.find_by_id(dish_id)       # Ada sees 1 left. Bayo sees 1 left.
if dish["portions_left"] < quantity:             # both pass
    raise ...
menu_repository.update(dish_id, {"portions_left": dish["portions_left"] - quantity})
orders_repository.create(...)                    # two orders, one plate
```

Between "look" and "take", the other request slipped in. This is called a **race condition**, and it's the kind of bug that never shows up when you test alone on your laptop, then shows up every Friday at lunch.

The fix has two parts.

**Part 1: look and take in one statement.**

```sql
UPDATE dishes
   SET portions_left = portions_left - %s
 WHERE id = %s AND available AND portions_left >= %s
RETURNING price_naira
```

Postgres locks the row while it updates it. If Ada's update goes first, Bayo's update waits; then it checks `portions_left >= 1` again, finds 0, and updates **nothing**. No row comes back, so we know he was too late. No race.

**Part 2: take the plate and write the order together.** If we take the portion and then the order insert fails (a bug, the server crashes in between), Mama's pot shows one plate fewer and nobody has an order. A transaction makes both happen, or neither.

In psycopg the transaction is a context manager on one borrowed connection — note the shape, because Flask's sync world makes it simpler than the async siblings:

```python
with pool.connection() as conn:
    with conn.transaction():
        pass  # both statements go here, on this one connection
    # COMMIT here on clean exit; ROLLBACK if anything raised
# connection returned to the pool here, whatever happened
```

The `with pool.connection()` block *is* the release guarantee: the connection goes back to the pool when the block exits, exception or not. There is no manual release to forget in a `finally` — the context manager is the finally.

Where does the transaction live? It must see both the `dishes` and `orders` tables, so we give the orders repository one job that needs both: **place an order, taking the portions**. The orders protocol becomes:

```python
# app/orders/repository.py (protocol changes; the in-memory class follows below)
class OrdersRepository(Protocol):
    def place_taking_portions(self, dish_id: int, quantity: int) -> dict | None: ...
    def find_by_id(self, order_id: int) -> dict | None: ...
    def update_status(self, order_id: int, status: str) -> dict | None: ...
```

`create` and `list_all` leave the protocol: placing an order now *means* taking portions atomically, and a bare `create` that skips the pot is exactly the bug we're removing. (The in-memory class needs the menu store to take portions from, so its factory gains an argument: `create_in_memory_orders_repository(menu_repository)`. In plain code it does the same check-and-take the SQL does — look, decide, decrement, append — which is safe here only because this lesson's in-memory version is for tests, not for two racing workers.)

`app/orders/pg_repository.py`:

```python
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

SELECT_ORDER = "SELECT id, dish_id, quantity, total_naira, status, created_at FROM orders"


class PgOrdersRepository:
    def __init__(self, pool: ConnectionPool):
        self._pool = pool

    def place_taking_portions(self, dish_id, quantity):
        with self._pool.connection() as conn:
            with conn.transaction():
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        UPDATE dishes
                           SET portions_left = portions_left - %s
                         WHERE id = %s AND available AND portions_left >= %s
                        RETURNING price_naira
                        """,
                        (quantity, dish_id, quantity),
                    )
                    taken = cur.fetchone()
                    if taken is None:
                        return None

                    with conn.cursor(row_factory=dict_row) as order_cur:
                        order_cur.execute(
                            """
                            INSERT INTO orders (dish_id, quantity, total_naira)
                            VALUES (%s, %s, %s)
                            RETURNING id, dish_id, quantity, total_naira, status, created_at
                            """,
                            (dish_id, quantity, taken[0] * quantity),
                        )
                        return order_cur.fetchone()

    def find_by_id(self, order_id):
        with self._pool.connection() as conn:
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(SELECT_ORDER + " WHERE id = %s", (order_id,))
                return cur.fetchone()

    def update_status(self, order_id, status):
        with self._pool.connection() as conn:
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(
                    "UPDATE orders SET status = %s WHERE id = %s RETURNING "
                    "id, dish_id, quantity, total_naira, status, created_at",
                    (status, order_id),
                )
                order = cur.fetchone()
            conn.commit()
            return order


def create_pg_orders_repository(pool: ConnectionPool) -> PgOrdersRepository:
    return PgOrdersRepository(pool)
```

Two psycopg details worth slowing down for. Returning `None` from inside the `transaction()` block when the `UPDATE` matched nothing commits an empty transaction — harmless, since nothing was written. And the price comes from the `UPDATE ... RETURNING price_naira`, the price **at the moment of ordering**, read inside the transaction. If Mama changes the price a second later, this order keeps the price the customer saw. (`created_at` rides along in the order dict as a `datetime`; serialising it for JSON is the presenters' job in Pagination, Filtering, Searching, Sorting and Field Selection 2 — Flask's `jsonify` will not invent a format for you.)

And the service? It keeps the business rules and gives the "too late" answer its business meaning:

```python
# app/orders/service.py
def place(self, dish_id, quantity):
    if quantity > 20:
        raise rule_broken("too-many-plates", "You can order at most 20 plates at once.")
    dish = self._menu_service.get(dish_id)              # raises not_found itself
    if not dish["available"]:
        raise rule_broken("dish-unavailable", f"{dish['name']} is finished for today.")
    order = self._orders_repository.place_taking_portions(dish_id, quantity)
    if order is None:
        raise rule_broken(
            "not-enough-portions",
            f"There isn't enough {dish['name']} left for {quantity}.",
        )
    return order
```

Is it a bit odd that the *orders* repository updates the *dishes* table? A little, and it's a real trade-off. The alternative is a "unit of work": the service opens the transaction and passes the connection to both repositories. That's cleaner on paper, but then the service has to know about database connections. For one operation like this, keeping the transaction inside one repository method is simpler and very common. If you find yourself needing many cross-table transactions, that's when the unit of work earns its keep.

One honest edge: the `available` check above is advisory — it produces the friendly `dish-unavailable` message in the common case. The authoritative guard is inside the `UPDATE`'s `WHERE`. If a dish is marked unavailable between the service check and the update, no row is taken, and the customer hears `not-enough-portions` — slightly wrong words, correct outcome (no order, no portions taken). Transactions and Isolation 2 revisits exactly this class of seam.

## Seeing the last plate
<!-- bite: a4f5c2a4-3309-4227-b575-77200d34cf08 -->

Both ways side by side: looking then taking on the left, one conditional `UPDATE` on the right.

![The last plate: when Ada and Bayo both look then take, both see 1 left and two orders are made for one plate; with one conditional UPDATE inside a transaction, Ada takes it and gets 201, Bayo waits on the row lock, finds 0 left, updates nothing and gets 422 not-enough-portions](../../../images/fl-last-plate.svg)

## Step 2: one line in the composition root
<!-- bite: 7be1b435-ab28-4578-9b1c-fa6fb89726d9 -->

`build_services()` in `app/main.py` — the factories swap, the pool is born here, and it is anchored on the app beside the services:

```python
import os

from dotenv import load_dotenv

from app.db.pool import create_pool
from app.menu.pg_repository import create_pg_menu_repository
from app.orders.pg_repository import create_pg_orders_repository


def build_services():
    load_dotenv()
    pool = create_pool(os.environ["DATABASE_URL"])
    menu_repository = create_pg_menu_repository(pool)
    orders_repository = create_pg_orders_repository(pool)
    menu_service = create_menu_service(menu_repository)
    orders_service = create_orders_service(orders_repository, menu_service)
    return pool, menu_service, orders_service
```

```python
def create_app(menu_service=None, orders_service=None):
    pool = None
    if menu_service is None or orders_service is None:
        pool, menu_service, orders_service = build_services()

    app = Flask(__name__)
    if pool is not None:
        app.extensions["pg_pool"] = pool
    app.extensions["menu_service"] = menu_service
    app.extensions["orders_service"] = orders_service
    # ...hooks, blueprints, handlers as before...
    return app
```

Compare it with Wiring Dependencies. `create_in_memory_menu_repository(SEED)` became `create_pg_menu_repository(pool)`. Nothing in `menu/service.py`, `menu/routes.py` or the blueprints changed for the menu. Structuring a Flask App and Wiring Dependencies were paying for this moment. (Tests that pass fake services to `create_app(menu_service=..., orders_service=...)` skip `build_services()` entirely and never touch a database — the `pool is not None` guard is what keeps that true.)

(The in-memory repositories stay. Tests use them in [[backend/frameworks/flask/04-who-can-do-what/034-testing-1|Testing 1]], so update `create_in_memory_orders_repository` to the new protocol as described above: it takes the in-memory menu repository and does the same check-and-take in plain code.)

## Trying the last plate
<!-- bite: 2363d853-4ddf-43b0-9202-36b253d54a97 -->

```bash
uv run flask --app app.main run

# Set jollof to exactly 1 portion
curl -s -X PATCH http://127.0.0.1:5000/menu/1 -H "Content-Type: application/json" \
  -H "X-Staff-Key: jollof123" -d '{"portions_left":1}'

# Two orders at the same moment (the & runs the first in the background)
curl -s -X POST http://127.0.0.1:5000/orders -H "Content-Type: application/json" \
  -d '{"dish_id":1,"quantity":1}' &
curl -s -X POST http://127.0.0.1:5000/orders -H "Content-Type: application/json" \
  -d '{"dish_id":1,"quantity":1}'
```

Predict before you run it: how many get `201`, and what does the other one get? Exactly one gets the order. The other gets `422 not-enough-portions`. Run it ten times; it's never two.

Then stop the app, start it again, and `curl http://127.0.0.1:5000/orders/1`. The order is still there. Okay!!!!! Mama's notebook works.

## Do you need an ORM?
<!-- bite: 4b70c8a0-cd85-4718-bb74-c6192b671b12 -->

Flask gives you a router and nothing else — no database layer, no ORM. Everything you just built by hand (the pool, the repositories, the row mapping, the guarded `UPDATE`) is machinery a library could do for you: an **ORM** writes the SQL from your models and maps rows to objects. Production Flask apps very often add one — SQLAlchemy is the best known, and Flask-SQLAlchemy its Flask-shaped wrapper — and just as often keep hand-written SQL for the queries that matter, behind the same repository protocols you built in Structuring a Flask App. The main track of this subject stays on raw psycopg, because you should feel both sides: this batch has now written the SQL by hand, seen its locks and its transactions, and can judge what an ORM would add or hide. There are **optional lessons after the next one** that build both roads — Flask-SQLAlchemy (014a–014b) and Peewee (014c–014d) — behind the same `MenuRepository` and `OrdersRepository` protocols, last plate and all. [[backend/frameworks/flask/02-the-core-backend/014-do-you-need-an-orm|Do You Need an ORM?]] comes next and makes the choice; after it, the main track continues at [[backend/frameworks/flask/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]].

## The Python in this lesson
<!-- bite: 0bf57a70-53d5-4204-abba-5b68ad5e9538 -->

1. **`with conn.transaction():`**: Issues `BEGIN` on entry; on clean exit commits; if the block raises, rolls back and re-raises. Returning `None` from inside it (the no-row case) is a clean exit — an empty transaction commits, having written nothing.
2. **`with self._pool.connection() as conn:`**: The borrow. Exiting the block returns the connection to the pool *whatever happened inside* — that context manager is this subject's `finally`, and it is why there is no release call to forget.
3. **`taken[0] * quantity`**: The `UPDATE` cursor returns plain tuples, so the price is item 0. The insert cursor asks for `dict_row` instead, because an order dict is what callers want. Two cursors, two row shapes, chosen per job.
4. **`atexit.register(pool.close)`** (from part 2): Process exit closes the pool. In-sync-Flask terms: when a gunicorn worker retires or the dev server stops, the connections are closed cleanly instead of the OS reaping them mid-query.
5. **`load_dotenv()` inside `build_services()`**: Settings load at the one place that builds real infrastructure, so tests calling `create_app` with fakes never need a `.env` at all. (And `flask run` has usually loaded it already; loading twice is harmless.)

## Your project so far
<!-- bite: 53dbf67f-fc05-4128-b572-e85973ccaecd -->

```text
mama-put/
├── .env · .env.example · .gitignore
├── pyproject.toml                ← now also depends on psycopg[binary,pool], python-dotenv
├── uv.lock
├── migrations/
│   ├── 001_create_dishes.sql
│   ├── 002_create_orders.sql
│   └── 003_add_dish_description.sql   (from part 1's practice)
├── scripts/
│   ├── migrate.py
│   └── seed.py
└── app/
    ├── main.py                   ← build_services(): the pool and the Postgres repositories
    ├── db/
    │   ├── __init__.py
    │   └── pool.py               ← create_pool()
    ├── menu/
    │   ├── schemas.py            ← portions_left in NewDish and DishChanges
    │   ├── repository.py         ← the in-memory version, kept for tests
    │   ├── pg_repository.py      ← the same protocol, on Postgres
    │   └── service.py · routes.py
    ├── orders/
    │   ├── schemas.py
    │   ├── repository.py         ← in-memory version, updated to place_taking_portions
    │   ├── pg_repository.py      ← NEW: the transaction that takes portions and writes the order
    │   ├── service.py            ← "not-enough-portions" rule
    │   └── routes.py
    └── shared/
        ├── errors.py · responses.py · validate.py · hooks.py · kitchen_only.py
    └── tests/test_orders_service.py
```

## Common mistakes
<!-- bite: 0932c973-beed-44b8-9343-b3f75692e53e -->

1. **Forgetting the connection comes back only via the `with` block.** The pool version of the leak: holding `conn = pool.getconn()` by hand and never `putconn`-ing it. Use `with pool.connection()` and let the block end.
2. **Running a transaction across two pooled connections.** Each `pool.connection()` borrow may be a *different* connection, so a `BEGIN` on one and a `COMMIT` on another does nothing useful. A transaction needs one borrowed connection for all its statements — which is why both statements above live inside one `with` block.
3. **Check-then-act.** Reading a value, deciding in Python, then writing it back is a race. Put the condition in the `UPDATE`'s `WHERE`.

## Check your understanding
<!-- bite: ebf692fb-838a-42cc-b18c-2b32f6570e54 -->

Try each one before you open the answer.

1. <!-- q: open id="b56997aa" -->
   An orders repository does the `UPDATE dishes ...` and the `INSERT INTO orders ...` with two separate `pool.connection()` borrows, not inside one `transaction()` block. What can go wrong?

   <details><summary>Answer</summary>

   The two statements may run on different connections with no transaction around them. If the insert fails after the update (a bug, a crash), a portion is taken and no order exists. They're no longer guaranteed to happen together.

   </details>

2. <!-- q: mcq id="5512ae45" -->
   Mama runs two copies of the app behind a load balancer, both using the same Postgres. Does the last-plate fix still work?

   - [x] Yes: the row lock and the condition are in the database both copies share
   - [ ] No: each copy needs its own lock
   - [ ] Only if the load balancer sends both orders to the same copy
   - [ ] Only with a Redis lock as well

   <details><summary>Answer</summary>

   The protection is in Postgres, which both copies share: the row lock and the `portions_left >= %s` condition. The copies don't need to know about each other.

   </details>

3. <!-- q: exact id="c8ee054b" answer="5" accept="five" -->
   A dish has 5 portions left. 20 customers each order 1 plate at the same moment, and the repository uses `UPDATE dishes SET portions_left = portions_left - 1 WHERE id = %s AND portions_left >= 1`. How many orders succeed?

   <details><summary>Answer</summary>

   5. Each `UPDATE` waits its turn on the row; after five of them the condition `portions_left >= 1` is false, so the other fifteen update nothing and their services raise `not-enough-portions` (422).

   </details>

4. <!-- q: mcq id="81cd42e5" -->
   Why does the code use `with pool.connection() as conn:` around the whole transaction instead of borrowing a connection and returning it by hand?

   - [x] So the connection goes back to the pool when the block ends, even if the work raised — the context manager is the cleanup guarantee
   - [ ] Because `pool.connection()` commits automatically
   - [ ] To start the transaction
   - [ ] So the rollback runs first

   <details><summary>Answer</summary>

   The `with` block returns the connection on every exit path — success, business-rule return, or exception. Borrowed by hand and only returned on success, every failed order would keep its connection forever, and the pool would run dry.

   </details>

5. <!-- q: open id="cde02c49" -->
   The obvious code reads the dish, checks `portions_left` in Python, then writes the new number back. Why is that a race, and why does putting the condition in the `UPDATE`'s `WHERE` fix it?

   <details><summary>Answer</summary>

   Between the read and the write, another request can read the same old number, so both pass the check. In one `UPDATE`, Postgres locks the row, and the second request re-checks the condition after the first commits, so it sees the new number.

   </details>

6. <!-- q: exact id="f32a9f13" answer="1" accept="one" -->
   A dish has exactly 1 portion left. Ten customers order 1 plate each at the same moment, through `place_taking_portions`. How many orders are created?

   <details><summary>Answer</summary>

   One. The conditional update succeeds once; the other nine match no row (`portions_left >= 1` is false after the first commit), return `None`, and their services raise `not-enough-portions`.

   </details>

## Practice
<!-- bite: ae62fcd5-c450-43c9-99af-6f778f84db72 -->

1. Add a rule to `PgOrdersRepository.update_status`: only move forward. Do it in SQL, with a `WHERE` that only matches allowed changes (pending → ready, ready → collected), so two kitchen staff clicking at once can't skip a step. Return `None` if nothing matched, and have the service raise `conflict("bad-status-change", ...)`.
2. Try the race again with 20 parallel orders for 5 portions (`for i in $(seq 20); do curl ... & done; wait`). Count the 201s.

**Done when** a dish with a description survives a restart, the status can't go backwards even with two parallel requests, and the 20-for-5 test gives exactly five 201s.

## Before moving on
<!-- bite: e086aab8-8a01-4891-8d98-84fa8404afe5 -->

Mama Put API now keeps everything in Postgres. Data survives restarts, two copies of the app agree, and the last plate goes to exactly one customer.

But the last plate was one race, on one row, fixed by one `UPDATE`. Staff restocking the same pot, customers changing an order, and the kitchen reading several numbers at once are races too, and they need more than one statement.

**Next:** [[backend/frameworks/flask/02-the-core-backend/014-do-you-need-an-orm|Do You Need an ORM?]]. The choice between SQL you write and SQL a library writes, the signals for switching, and the hybrid most production teams run.

## Related
<!-- bite: bc32376b-552e-40ae-ac61-9525c720fe76 -->

- [[backend/frameworks/flask/02-the-core-backend/012-data-with-postgres-2|Previous: Data with PostgreSQL 2]]
- [[backend/05-database-internals/08-transactions-2/index|Transactions 2]]: the last plate sold twice, stepped through on two connections
- [[backend/05-database-internals/index|Database Internals]] — the ideas in any framework: indexes, plans, transactions, isolation, N+1, pools and migrations
- [[databases/index|Databases]] — how Postgres works inside: indexes, transactions and locks
- [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries]] — the other half of "don't do it twice", which we build in Idempotency 1 and 2

## About this lesson
<!-- bite: a965be05-d342-4650-9c0f-7814b2f54c0c -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] in Flask idiom (psycopg `transaction()` context manager on one borrowed connection, where Express hand-rolls `inTransaction`), and not run against `postgres:17` as a whole. The conditional-UPDATE race shape is asserted in `scripts/diagrams/backend_flask.py` (ten attempts on one portion succeed exactly once; twenty on five succeed exactly five times). Live risks on this batch's list, risks first: restoring portions on cancelled orders is *not* handled here (a later lesson's job — `place_taking_portions` only ever takes), the `created_at` datetime reaching `jsonify` (presenters fix its format in the listing arc), and the parallel-curl race walk against `postgres:17`.
- **Level:** Intermediate. Lesson 13, part 3 of 3 on PostgreSQL, in [[backend/frameworks/flask/index|Flask]]. Covers the check-then-act race, a conditional `UPDATE` to stop the last-plate race, a transaction on one borrowed psycopg connection, and switching the composition root to the Postgres repositories. Written against psycopg 3.3 and PostgreSQL 17. The optional ORM detour after this lesson (014a–014d: Flask-SQLAlchemy, then Peewee) swaps these repositories behind the same protocols; the main track continues at 015 on raw psycopg.
