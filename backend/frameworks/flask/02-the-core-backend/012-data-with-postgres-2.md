---
id: 22cebe3a-c867-4661-851c-a7be9eea9469
---

# Data with PostgreSQL 2: The Pool and a Real Repository

**A repository on Postgres is the same storekeeper from Structuring a Flask App, with a real storeroom: it has exactly the methods `MenuRepository` promises (`list`, `find_by_id`, `create`, `update`, `remove`), but each one runs SQL through a shared pool of connections instead of touching a list.**

## Before you start
<!-- bite: a816f4bf-217b-4b1a-b95b-86fb5eac0f8b -->

You should have the `dishes` and `orders` tables from [[backend/frameworks/flask/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]], with Mama's menu seeded and `uv run python scripts/migrate.py` working.

After this lesson you will be able to:

1. Connect the app to Postgres with a psycopg connection pool, sized honestly for sync Flask workers.
2. Write a repository that meets the same `MenuRepository` protocol on Postgres, mapping rows to our own shape.
3. Use `%s` placeholders for every value, and build a dynamic `UPDATE` from an allow-list, so SQL injection can't happen.

## What a repository on Postgres is
<!-- bite: 2142a730-7b9f-4dc4-ac78-464da15d1d1f -->

In part 1 we built the tables, but the app still reads its lists. So how does a Flask app talk to Postgres, quickly and safely, without any other file noticing the change?

This is part 2 of 3. We open the pool, write the menu repository, and see why the way values reach the SQL matters so much. Part 3 wires everything in and fixes the last-plate race.

## Where we stopped
<!-- bite: ccc77d90-a295-4f7d-9525-bc8f9270c09f -->

Part 1 left us with tables full of Mama's menu, and an app that ignores them. Opening a fresh connection for every request would work, slowly: each one takes tens of milliseconds, and Postgres struggles with hundreds open at once. And every query we write from now on takes values from the outside world, which is exactly where SQL injection comes from.

## Terms used in this lesson
<!-- bite: f0c5b8f6-d959-4b78-a7cb-9c41c3dfc940 -->

1. **Connection**: This is an open line between your app and the database. Opening one takes time (tens of milliseconds), so you don't want to open a new one for every request.
2. **Connection pool**: This is a small set of connections the app opens once and reuses. A request borrows a connection, runs its queries, and gives it back. In Flask the pool lives per *process* — each gunicorn worker builds its own — which is why sizing is arithmetic, not vibes (Step 1).
3. **Parameterised query**: This is a query where values are sent separately from the SQL text, as `%s` placeholders in psycopg (it also accepts named `%(price)s` style). The database never mixes them into the SQL, so a value can never be run as SQL. This is what stops **SQL injection**.
4. **Row factory**: This is a psycopg setting that decides what each fetched row becomes: a tuple by default, or a dict with `row_factory=dict_row`. Our repository wants dicts — the same dicts the in-memory version returned — so it asks for dicts at the cursor.

## Step 1: the pool, sized for sync Flask
<!-- bite: 41c5f7ba-9681-458a-b204-126945bda544 -->

`app/db/pool.py` (new folder, with an empty `app/db/__init__.py` beside it):

```python
import atexit

from psycopg_pool import ConnectionPool


def create_pool(database_url: str) -> ConnectionPool:
    pool = ConnectionPool(database_url, min_size=2, max_size=10, open=True)
    atexit.register(pool.close)
    return pool
```

`max_size=10` means at most ten connections **in this process**. If eleven threads in one worker need the database at the same instant, the eleventh waits — psycopg's pool `timeout` (30 seconds by default) — for one to be returned. That's a good thing: Postgres slows down badly with too many connections, and the pool protects it.

Now the Flask-honest sizing, because it differs from the sibling subjects. psycopg's pool has `min_size` and `max_size` and **no `max_overflow`**: there is no "a few extra beyond the cap" knob like SQLAlchemy's QueuePool has. `max_size` is a hard ceiling per process, and the total your deployment can open is `workers × max_size`. The development server is one process: 10 connections. Production (gunicorn, from Your First Flask Server's WSGI section) starts the usual 4 workers: 4 × 10 = **40 connections**, comfortably under Postgres's default limit of 100, with headroom for the notification service's own pool and a human in `psql`. If you ever need more throughput, the honest levers are workers and `max_size` together — and past that, a dedicated pooler like PgBouncer, which Production gets to later. Sixty-four threads in one worker do *not* mean 64 connections; threads borrow, queries run, connections return.

`atexit.register(pool.close)` is the shutdown story in miniature: Flask has no lifespan hook to hang cleanup on, so process exit (Ctrl-C in dev, a worker retiring in production) closes the pool. Borrowed connections are returned by the context manager every repository uses (`with pool.connection() as conn:`) — there is no manual release to forget.

## Seeing the pool
<!-- bite: 2b750723-842a-4a6b-887b-a4cb4d66c7ac -->

Here is what `max_size=10` means when one worker gets busy, and what four workers add up to.

![A psycopg pool capped at max_size 10 in one process: eleven requests need the database at once, ten borrow connections and give them back, the eleventh waits for the first one returned; four gunicorn workers at 10 each use at most 40 of Postgres default 100 connections](../../../images/fl-pool.svg)

## Step 2: dishes gain portions_left everywhere
<!-- bite: da45ad15-fbba-4bad-a838-c4667fe2465c -->

The `dishes` table has had `portions_left` since part 1. Now the app's dish shape catches up, in three small edits:

1. `app/menu/schemas.py`: `NewDish` gains `portions_left: StrictInt = Field(ge=0, le=500)` — required, so the kitchen says how much it cooked. `DishChanges` gains the same field optional.
2. `app/menu/repository.py`: the `MenuRepository` protocol's `create` becomes `create(name, price_naira, portions_left)`, the in-memory class stores it, and `SEED` gains the same portions the database was seeded with (`40`, `25`, `0`) — both repositories must hand back identically-shaped dishes.
3. `app/menu/service.py`: `add(name, price_naira, portions_left)` passes it through.

From here on, `GET /menu` dishes carry `portions_left`. The field was in the database all along; the API catches up to the pot.

## Step 3: the menu repository, for real
<!-- bite: 35088b17-d3ed-45df-9e62-98fe1f9889e9 -->

`app/menu/pg_repository.py`:

```python
import psycopg
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app.shared.errors import conflict

COLUMNS = {
    "name": "name",
    "price_naira": "price_naira",
    "available": "available",
    "portions_left": "portions_left",
}

SELECT_DISH = (
    "SELECT id, name, price_naira, available, portions_left FROM dishes"
)


class PgMenuRepository:
    """The MenuRepository protocol, on Postgres. Dishes are dicts, as everywhere else."""

    def __init__(self, pool: ConnectionPool):
        self._pool = pool

    def list(self):
        with self._pool.connection() as conn:
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(SELECT_DISH + " ORDER BY id")
                return cur.fetchall()

    def find_by_id(self, dish_id):
        with self._pool.connection() as conn:
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(SELECT_DISH + " WHERE id = %s", (dish_id,))
                return cur.fetchone()

    def create(self, name, price_naira, portions_left):
        with self._pool.connection() as conn:
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(
                    """
                    INSERT INTO dishes (name, price_naira, portions_left)
                    VALUES (%s, %s, %s)
                    RETURNING id, name, price_naira, available, portions_left
                    """,
                    (name, price_naira, portions_left),
                )
                dish = cur.fetchone()
            conn.commit()
            return dish

    def update(self, dish_id, changes):
        sets = []
        values = []
        for field, column in COLUMNS.items():
            if field in changes:
                values.append(changes[field])
                sets.append(f"{column} = %s")
        values.append(dish_id)
        with self._pool.connection() as conn:
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(
                    f"UPDATE dishes SET {', '.join(sets)} WHERE id = %s "
                    "RETURNING id, name, price_naira, available, portions_left",
                    values,
                )
                dish = cur.fetchone()
            conn.commit()
            return dish

    def remove(self, dish_id):
        try:
            with self._pool.connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("DELETE FROM dishes WHERE id = %s", (dish_id,))
                    deleted = cur.rowcount == 1
                conn.commit()
                return deleted
        except psycopg.errors.ForeignKeyViolation:
            raise conflict(
                "dish-has-orders",
                "This dish has orders, so it can't be deleted. Mark it unavailable instead.",
            ) from None


def create_pg_menu_repository(pool: ConnectionPool) -> PgMenuRepository:
    return PgMenuRepository(pool)
```

Go through it slowly. Each method does the same thing the in-memory version did, and it satisfies the same protocol. That's the promise from Wiring Dependencies being kept.

1. **`%s` placeholders** (and `%(name)s` named ones, which psycopg also accepts — same safety, sometimes clearer in long queries). The values travel in the tuple beside the SQL. We **never** build SQL by pasting values in.
2. **`RETURNING ...`** makes `INSERT` and `UPDATE` hand back the row they wrote, so we don't need a second query to read it.
3. **`dict_row`** turns each row into a dict keyed by column name — which, in this subject, *is* our dish shape already. Note what `SELECT_DISH` leaves out: `created_at`. Explicit columns keep database-only fields out of API answers; the repository's select list is its mapping, always in one place.
4. **`conn.commit()`** after writes: psycopg connections are not autocommit, so an `INSERT` sits inside the connection's transaction until committed. Reads need no commit. (Part 3 puts a commit-critical write inside an explicit `transaction()` block instead.)
5. **`update`** builds `SET name = %s, price_naira = %s` from only the fields that were sent. Look where the column names come from: the `COLUMNS` constant **we** wrote, never from the request. The values still go through placeholders. That's the one safe way to build dynamic SQL — identifiers from an allow-list, values always bound.
6. **`remove`** catches psycopg's `ForeignKeyViolation`: the dish has orders pointing at it. We turn that into a clear 409 conflict with advice, instead of a 500. The exception class is precise; `err.sqlstate` (`"23503"`) is the same fact in code form, if you ever need to branch on it generically.

## Why placeholders matter: SQL injection
<!-- bite: 11eee6ce-7be8-4b1f-bf80-e671108985dd -->

Here's what you must never write:

```python
# ☠ NEVER
cur.execute(f"SELECT * FROM dishes WHERE id = {dish_id}")
```

Validation already checks that ids are ints. But imagine one route forgot. A request for `/menu/1;DROP TABLE orders` puts that text straight into the SQL, and Postgres runs both statements. Every order is gone.

With `WHERE id = %s` and `(dish_id,)`, Postgres receives the SQL and the value **separately**. The value `1;DROP TABLE orders` never becomes SQL at all: Postgres tries to read it as a `bigint`, refuses (`invalid input syntax`, SQLSTATE `22P02`), and the orders table is untouched. (In this subject that refusal surfaces to a direct repository caller as psycopg's `InvalidTextRepresentation` exception — routes never reach it, because the `<int:dish_id>` converter and the door models keep such values out long before. The Express sibling's driver lets the same call return "no row"; either way, nothing was executed.) Validation and placeholders together: two locks on the same door.

## Seeing the two ways
<!-- bite: e5c963b0-4b84-4cb6-abd9-eedbbaa20323 -->

The same id, sent the two ways.

![SQL injection: pasting the id 1; DROP TABLE orders into the SQL text makes a second statement that deletes every order, while a percent-s placeholder sends the SQL and the value separately and Postgres rejects the strange value with error 22P02 and the orders table untouched](../../../images/fl-injection.svg)

## The Python in this lesson
<!-- bite: 3e007fc3-5a41-43a8-bdc6-e69a71b0e01f -->

1. **`with self._pool.connection() as conn:`**: Borrows a connection for the block and returns it afterwards — on success *and* on error, which is the `finally` guarantee Express's manual `release()` has to arrange by hand. Every repository method is one such block.
2. **`conn.cursor(row_factory=dict_row)`**: The cursor factory decides row shape. `dict_row` keys each row by column name; without it you'd get tuples and index by number, which is how `row[3]` bugs are born.
3. **`cur.rowcount == 1`**: After a `DELETE`, psycopg reports how many rows the statement affected. `remove`'s boolean is exactly that count, in one round trip.
4. **`except psycopg.errors.ForeignKeyViolation:`**: psycopg maps Postgres SQLSTATEs to exception classes under `psycopg.errors`. Catching the class (rather than checking `sqlstate` strings everywhere) keeps the intent readable; the `from None` keeps the focused 409 from chaining the raw database error into client-facing logs as its cause.
5. **An f-string building the SET clause**: `` f"UPDATE dishes SET {', '.join(sets)} ..." `` interpolates only strings from our own `COLUMNS` dict — identifiers, never user input. The *values* still travel as `%s` parameters. If a column name ever came from a request, this line would be the injection. Allow-list or nothing.

## Your project so far
<!-- bite: f467013e-0b04-49f1-9b77-9ea6b629bca4 -->

```text
mama-put/
├── migrations/   001 · 002 · 003 (from part 1's practice)
├── scripts/      migrate.py · seed.py
└── app/
    ├── db/
    │   ├── __init__.py
    │   └── pool.py               ← NEW: create_pool(), psycopg ConnectionPool (max_size=10)
    ├── menu/
    │   ├── schemas.py            ← NewDish/DishChanges now include portions_left
    │   ├── repository.py         ← the in-memory version, kept for tests (now with portions)
    │   ├── pg_repository.py      ← NEW: the same protocol, on Postgres
    │   ├── service.py · routes.py
    └── main.py · orders/ · shared/   (unchanged until part 3)
```

## Common mistakes
<!-- bite: 316f513c-73e7-4a90-a9e7-6bce1d1185b8 -->

1. **Pasting values into SQL.** `f"... WHERE id = {dish_id}"` is SQL injection waiting to happen. Always `%s` and a tuple.
2. **A new connection per request.** Use the pool. Opening connections is slow, and Postgres falls over with too many. (In Flask the pool is per process: one pool in `create_app()`'s world, shared by every thread of that worker — never one per view call.)
3. **Forgetting `conn.commit()` after a write.** psycopg sleeps writes in an open transaction; without the commit the row rolls back when the connection returns to the pool, and the change silently undoes itself.
4. **Letting database rows leak out.** If a route sends `created_at` because `SELECT *` handed it over, a row escaped the repository unmapped. Select explicit columns; the select list is the mapping.

## Check your understanding
<!-- bite: bc86c024-fe96-47c9-acd1-8b20e49a7f15 -->

Try each one before you open the answer.

1. <!-- q: open id="f8ce6895" -->
   Postgres stores `id` as `bigint`, and psycopg hands it back as a Python `int`. Why doesn't that break anything here, the way it would in JavaScript?

   <details><summary>Answer</summary>

   Python's int is arbitrary-precision, so a 64-bit id survives the trip exactly — no string round-trip needed. Our ids were ints already (the `<int:dish_id>` converter, the strict door models), so nothing changes anywhere.

   </details>

2. <!-- q: mcq id="a75a9c7d" -->
   One worker process has a pool with `max_size=10`. Fifteen threads need the database at the same moment. What happens?

   - [x] Ten run, five wait (up to the pool timeout) for a connection to be returned
   - [ ] All fifteen get their own connection
   - [ ] Five get a 500 error immediately
   - [ ] The pool opens five more connections for them

   <details><summary>Answer</summary>

   Ten borrow a connection; the other five wait until connections are given back. There is no overflow beyond `max_size` in psycopg's pool — the cap is hard, per process. The wait protects Postgres from too many connections.

   </details>

3. <!-- q: mcq id="655043b4" -->
   Which of these is safe to send to Postgres?

   - [x] `cur.execute("SELECT * FROM dishes WHERE name = %s", (name,))`
   - [ ] `cur.execute(f"SELECT * FROM dishes WHERE name = '{name}'")`
   - [ ] `cur.execute("SELECT * FROM dishes WHERE name = '" + name + "'")`
   - [ ] `cur.execute(f"SELECT * FROM dishes WHERE name = '{json.dumps(name)}'")`

   <details><summary>Answer</summary>

   Only the placeholder version keeps the value apart from the SQL text. Quoting a value yourself — even carefully — is still pasting it into the statement.

   </details>

4. <!-- q: open id="0f742d1d" -->
   A client sends `PATCH /menu/1` with the body `{"price_naira; DROP TABLE dishes": 1}`. What happens, and what are the two locks that stop it?

   <details><summary>Answer</summary>

   The `DishChanges` model (extra="ignore") strips the unknown field, leaving an empty change set, so the at-least-one-field validator answers 400. Even if it got through, `update` only ever builds column names from its own `COLUMNS` allow-list, so the strange key is never put into the SQL — and its value would travel as a `%s` parameter besides.

   </details>

5. <!-- q: exact id="535ec518" answer="40" -->
   A worker has `max_size=10` and gunicorn runs `-w 4`. At most how many connections can the whole app hold open against Postgres at once?

   <details><summary>Answer</summary>

   40 — four processes times ten. Pools are per-process in Flask's deployment model, so the arithmetic is workers × `max_size`, kept under Postgres's default 100 with room for other clients.

   </details>

6. <!-- q: exact id="d4c546e2" answer="23503" -->
   Deleting a dish that has orders fails with a foreign-key violation. What SQLSTATE does psycopg report for it (`err.sqlstate`)?

   <details><summary>Answer</summary>

   `23503`. `PgMenuRepository.remove` catches the matching exception class, `psycopg.errors.ForeignKeyViolation`, and turns it into the 409 `dish-has-orders` conflict.

   </details>

## Practice
<!-- bite: 7beba86e-f80f-4dc2-b847-a5234cda5d31 -->

1. Carry part 1's `description` column all the way through: the schemas (optional, at most 300 characters), the dish dicts (in-memory seed `None`), `SELECT_DISH`, `COLUMNS` and the insert.
2. In a scratch file `scratch_pg_menu.py` at the project root, load `.env`, build the pool with `create_pool`, make `PgMenuRepository`, create a dish with a description, then `list()` and print it.
3. From the same file, call `find_by_id("1;DROP TABLE orders")` and print what happens; then count the `orders` rows with a second query.

**Done when** the new dish comes back with its description, the strange id raises psycopg's `InvalidTextRepresentation` (22P02) rather than returning anything, and `SELECT count(*) FROM orders` in `psql` still works. Delete the scratch file and close the pool when done.

## Before moving on
<!-- bite: 9bdf07b7-e6b5-4723-9a4b-43910b9815ff -->

The menu has a real repository on Postgres, behind the same protocol the in-memory one had, and no value can ever become SQL.

But two things are still missing. The app doesn't use the new repository yet, because `build_services()` still builds the lists. And the orders repository has the hardest job of all: two customers ordering the last plate at the same moment.

**Next:** [[backend/frameworks/flask/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3: The Last Plate]]. A conditional `UPDATE` and a transaction make sure the last plate goes to one customer, and one line in the composition root switches the app over.

## Related
<!-- bite: 985457dc-74f9-47df-81ed-374129bacc05 -->

- [[backend/05-database-internals/12-the-connection-pool/index|The Connection Pool]]: pools measured, leaks and all
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]: what a query library or ORM changes
- [[backend/frameworks/flask/02-the-core-backend/011-data-with-postgres-1|Previous: Data with PostgreSQL 1]]

## About this lesson
<!-- bite: 71edbbf2-b628-4cb6-9cd1-535b446aefae -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] in Flask idiom (psycopg sync pool behind the `MenuRepository` protocol, dict rows), and not run against `postgres:17` as a whole. Verified while writing, on a scratch Postgres with psycopg 3.3: `ConnectionPool` signature and hard `max_size` cap, `dict_row` mapping, `%s` and named parameters, the `22P02` refusal of a pasted-in id, and `ForeignKeyViolation` mapping. The pool arithmetic (4 × 10 = 40) is asserted in `scripts/diagrams/backend_flask.py`. Live risks on this batch's list: pool behaviour under `flask run`'s reloader (two processes), and `atexit` close on worker shutdown.
- **Level:** Intermediate. Part 2 of 3 on PostgreSQL, in [[backend/frameworks/flask/index|Flask]]. Covers the psycopg `ConnectionPool` sized per sync worker process, a Postgres repository behind the same protocol as the in-memory one, `dict_row` mapping with explicit columns, `%s`/named placeholders and SQL injection, safe dynamic `UPDATE`s from an allow-list, and foreign-key errors as conflicts. Written against psycopg 3.3 and PostgreSQL 17.
