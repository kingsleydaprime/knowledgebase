---
id: d8109478-c139-4e80-a932-70c75a600056
---

# Data with PostgreSQL 2: The Pool and a Real Repository

**A repository on Postgres is the same storekeeper from Structuring a FastAPI App, with a real storeroom: it has exactly the methods the `MenuRepository` protocol promises (`list`, `find_by_id`, `create`, `update`, `remove`), but each one runs SQL through a shared pool of connections instead of touching a list.**

## Before you start
<!-- bite: 47870bd4-e974-46a1-909a-4968f91630f9 -->

You should have the `dishes` and `orders` tables from [[backend/frameworks/fastapi/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]], with Mama's menu seeded and `uv run python scripts/migrate.py` working.

After this lesson you will be able to:

1. Connect the app to Postgres with a connection pool, and say why a pool beats a connection per request.
2. Write a repository that meets the same `MenuRepository` protocol on Postgres, mapping rows to our own models.
3. Use placeholders for every value, and build a dynamic `UPDATE` from an allow-list, so SQL injection can't happen.

## What a repository on Postgres is
<!-- bite: db4cc34e-f636-4d6a-8076-6fd601e7f66e -->

In part 1 we built the tables, but the app still reads its lists. So how does a FastAPI app talk to Postgres, quickly and safely, without any other file noticing the change?

This is part 2 of 3. We open the pool, write the menu repository, and see why the way values reach the SQL matters so much. Part 3 wires everything in (through FastAPI's lifespan, the pool's natural home) and fixes the last-plate race.

## Where we stopped
<!-- bite: f4dc7fa8-ca7d-4558-92e8-3c191f892c52 -->

Part 1 left us with tables full of Mama's menu, and an app that ignores them. Opening a fresh connection for every request would work, slowly: each one takes tens of milliseconds, and Postgres struggles with hundreds open at once. And every query we write from now on takes values from the outside world, which is exactly where SQL injection comes from.

## Terms used in this lesson
<!-- bite: b30c55e1-2654-48b4-81f6-fb4c13fb5629 -->

1. **Connection**: This is an open line between your app and the database. Opening one takes time (tens of milliseconds), so you don't want to open a new one for every request.
2. **Connection pool**: This is a small set of connections the app opens once and reuses. A request borrows a connection, runs its queries, and gives it back. asyncpg's pool does this for us.
3. **Parameterised query**: This is a query where values are sent separately from the SQL text, as `$1`, `$2`. The database never mixes them into the SQL, so a value can never be run as SQL. This is what stops **SQL injection**.
4. **Row**: This is also called a **record**. It is one result row from Postgres, readable by column name like `row["price_naira"]`. Rows stay inside the repository; everything outside sees a `Dish`.

## Step 1: the pool
<!-- bite: 0bf5dd31-223d-4b5e-8bb3-fbafbe2b9c32 -->

`app/db/pool.py`:

```python
import asyncpg

async def create_pool(database_url: str, max_size: int = 10) -> asyncpg.Pool:
    return await asyncpg.create_pool(database_url, min_size=1, max_size=max_size)
```

Creating the pool is itself async work (`await asyncpg.create_pool(...)` opens the first connections), which is why the pool will live in FastAPI's **lifespan** when part 3 wires it in: startup is the one moment your app gets to await something before the first request. Hold that thought; this lesson writes the repository against a pool made in a scratch script.

`max_size=10` means at most ten connections at once. If eleven requests need the database at the same instant, the eleventh waits for one to be returned. That's a good thing: Postgres slows down badly with too many connections, and the pool protects it. ([[databases/index|Databases]] explains why.)

Repositories borrow with `async with pool.acquire() as conn:` — the connection comes back to the pool when the block exits, even if an exception escapes it. Part 3's transaction uses the same borrowed connection for all its statements.

## Seeing the pool
<!-- bite: ba9f3c9d-4a92-4dcb-b85e-1b3bdf3470cd -->

Here is what `max_size=10` means when the kitchen gets busy.

![A pool with max_size 10: eleven requests need the database at once, ten borrow a connection and give it back, and the eleventh waits for the first one returned](../../../images/fa-pool.svg)

## Step 2: the menu repository, for real
<!-- bite: 2d852750-b85b-4741-8643-0a3aafb1717c -->

First, the models learn about the pot. In `app/menu/models.py`, `Dish` gains `portions_left: int = 0`, and `NewDish` gains:

```python
portions_left: int = Field(default=0, ge=0, le=500)
```

so the kitchen can say how much it cooked when it adds a dish. (Adjust the in-memory repository's `create` in the same breath to pass `portions_left=new_dish.portions_left`, and give the `SEED` dishes their seeded counts — 40, 25, 0 — so both repositories describe the same menu.)

`app/menu/pg_repository.py`:

```python
import asyncpg
from asyncpg.exceptions import ForeignKeyViolationError

from app.menu.models import Dish, NewDish
from app.shared.errors import conflict

def to_dish(row) -> Dish:
    return Dish(
        id=row["id"],
        name=row["name"],
        price_naira=row["price_naira"],
        available=row["available"],
        portions_left=row["portions_left"],
    )

COLUMNS = {
    "name": "name",
    "price_naira": "price_naira",
    "available": "available",
    "portions_left": "portions_left",
}

class PgMenuRepository:
    def __init__(self, pool: asyncpg.Pool):
        self._pool = pool

    async def list(self) -> list[Dish]:
        async with self._pool.acquire() as conn:
            rows = await conn.fetch("SELECT * FROM dishes ORDER BY id")
            return [to_dish(row) for row in rows]

    async def find_by_id(self, dish_id: int) -> Dish | None:
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow("SELECT * FROM dishes WHERE id = $1", dish_id)
            return to_dish(row) if row is not None else None

    async def create(self, new_dish: NewDish) -> Dish:
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow(
                """INSERT INTO dishes (name, price_naira, portions_left)
                   VALUES ($1, $2, $3)
                   RETURNING *""",
                new_dish.name, new_dish.price_naira, new_dish.portions_left,
            )
            return to_dish(row)

    async def update(self, dish_id: int, changes: dict) -> Dish | None:
        sets = []
        values = []
        for field, column in COLUMNS.items():
            if field in changes:
                values.append(changes[field])
                sets.append(f"{column} = ${len(values)}")
        values.append(dish_id)
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow(
                f"UPDATE dishes SET {', '.join(sets)} WHERE id = ${len(values)} RETURNING *",
                *values,
            )
            return to_dish(row) if row is not None else None

    async def remove(self, dish_id: int) -> bool:
        try:
            async with self._pool.acquire() as conn:
                result = await conn.execute("DELETE FROM dishes WHERE id = $1", dish_id)
                return result == "DELETE 1"
        except ForeignKeyViolationError:
            raise conflict(
                "dish-has-orders",
                "This dish has orders, so it can't be deleted. Mark it unavailable instead.",
            )
```

Go through it slowly. Each method does the same thing the in-memory version did, and it satisfies the same `MenuRepository` protocol. That's the promise from Wiring Dependencies being kept.

1. **`$1`, `$2`, ...** are placeholders. The values travel as separate arguments beside the SQL (`conn.fetchrow(sql, dish_id)`). We **never** build SQL by pasting values in.
2. **`RETURNING *`** makes `INSERT` and `UPDATE` hand back the row they wrote, so we don't need a second query to read it.
3. **`to_dish`** translates a database row into our `Dish` model, field by field. The row's `created_at` stops here, deliberately: the API model doesn't carry it. The rest of the app never sees a database row.
4. **`id` is already an `int`.** asyncpg returns Postgres `bigint` as a Python integer — unlike JavaScript's `pg`, which hands back text because JS numbers can't hold every bigint exactly. Our IDs were integers from Routing onward, so nothing changes at all.
5. **`update`** builds `SET name = $1, price_naira = $2` from only the fields that were sent. Look where the column names come from: the `COLUMNS` dictionary **we** wrote, never from the request. The values still go through placeholders. That's the one safe way to build dynamic SQL. (Both sides are `snake_case` here, so the mapping looks identical — the allow-list is still the point.)
6. **`remove`** catches asyncpg's `ForeignKeyViolationError` (Postgres error 23503): the dish has orders pointing at it. We turn that into our `conflict` error — a clear 409 with advice — instead of a 500. And `conn.execute` answers with a command tag string like `"DELETE 1"`, which is how we know a row actually went.

## Why placeholders matter: SQL injection
<!-- bite: 3ea2df8b-1ab8-4ac7-a808-7e38bed1844e -->

Here's what you must never write:

```python
# ☠ NEVER
await conn.fetchrow(f"SELECT * FROM dishes WHERE id = {dish_id}")
```

Validation already checks that `dish_id` is an integer before it gets here. But imagine one route forgot. A request that puts `1; DROP TABLE orders` into the SQL text makes Postgres run both statements. Every order is gone.

With `WHERE id = $1` and the value as a separate argument, Postgres receives the SQL and the value **separately**. The value is only ever data — a strange id that matches nothing, or (for text columns) a name stored literally. There's no way for a value to become SQL. Validation and placeholders together: two locks on the same door.

## Seeing the two ways
<!-- bite: 964af1f8-e082-4c74-a8f7-bf0c094e0e9a -->

The same hostile value, sent the two ways.

![SQL injection: pasting the id 1; DROP TABLE dishes into the SQL text makes two statements and drops the table, while a $1 placeholder sends the SQL and the value separately and the value just matches no dish](../../../images/fa-injection.svg)

## Try the repository before wiring it in
<!-- bite: 455c3058-b9a7-4368-b7cd-724903d7e359 -->

The app still uses its in-memory repositories until part 3. Prove this one works from a scratch script at the project root, `check_menu_repo.py`:

```python
import asyncio
import os

from dotenv import load_dotenv

from app.db.pool import create_pool
from app.menu.models import NewDish
from app.menu.pg_repository import PgMenuRepository

load_dotenv()

async def main():
    pool = await create_pool(os.environ["DATABASE_URL"])
    try:
        repo = PgMenuRepository(pool)
        dish = await repo.create(NewDish(name="Ofada rice", price_naira=2000, portions_left=30))
        print("created:", dish)
        print("found:", await repo.find_by_id(dish.id))
        print("menu now:", [d.name for d in await repo.list()])
    finally:
        await pool.close()

asyncio.run(main())
```

```bash
uv run python check_menu_repo.py
```

If that prints your new dish twice (created, then found) and a four-name menu, the repository is real. Delete the scratch file afterwards; part 3 wires this class into the app properly.

## The Python in this lesson
<!-- bite: e423177e-d952-49c3-9c6b-6311ef6f6c35 -->

1. **`asyncpg.create_pool(...)` returns a coroutine**: opening a pool does network work, so it is awaited work. `create_pool` here is an `async def` wrapper around the await, which is why callers write `pool = await create_pool(...)`.
2. **`async with self._pool.acquire() as conn:`**: An **async context manager**: entering borrows a connection, leaving the block (normally or by exception) returns it. This is the asyncpg idiom everywhere a connection is needed, transactions in part 3 included.
3. **`conn.fetch` / `fetchrow` / `execute`**: Three result shapes: `fetch` gives a list of rows, `fetchrow` gives one row or `None`, `execute` gives a command tag string (`"INSERT 0 1"`, `"DELETE 1"`, `"UPDATE 1"`). Picking the right one is picking what the method needs to know.
4. **`row["price_naira"]`**: asyncpg rows are read by column name, like dictionaries. `to_dish` is the one place that knows the database's column names.
5. **Building SQL with an f-string — from the allow-list only**: `f"UPDATE dishes SET {', '.join(sets)} ..."` pastes *column names from our own `COLUMNS` dict* into the text, while every *value* travels as a `$n` argument (`*values` unpacks the list into positional arguments). The line between safe and unsafe dynamic SQL is exactly this: identifiers from code, values from placeholders.
6. **`except ForeignKeyViolationError:`**: asyncpg translates Postgres error codes into exception classes. Catching the class (not parsing message text) is the robust way to turn a database refusal into our own `conflict` error.

## Your project so far
<!-- bite: e0527bbc-1d77-45a4-a9eb-b8266fe00fa1 -->

```text
mama-put/
├── migrations/   001 · 002 · 003 (from part 1's practice)
├── scripts/
│   └── migrate.py · seed.py
└── app/
    ├── db/
    │   └── pool.py               ← NEW: create_pool() (awaited; used by the lifespan in part 3)
    ├── menu/
    │   ├── models.py             ← Dish and NewDish now carry portions_left
    │   ├── repository.py         ← the in-memory version, kept for tests
    │   ├── pg_repository.py      ← NEW: the same MenuRepository protocol, on Postgres
    │   └── service.py · routes.py
    └── app factory, orders/, shared/   (unchanged until part 3)
```

## Common mistakes
<!-- bite: bae61ade-592a-4bf2-9104-438a2f93b6c5 -->

1. **Pasting values into SQL.** `f"... WHERE id = {dish_id}"` is SQL injection waiting to happen. Always `$1` and a separate argument.
2. **A new connection per request.** Use the pool. Opening connections is slow, and Postgres falls over with too many. (`asyncpg.connect` per query works — slowly, and it is the tell of a missing pool.)
3. **Letting database rows leak out.** If a route answers with `created_at` nobody asked for, or a column name changed, a row escaped the repository. Map every row with `to_dish`.
4. **Forgetting to close the pool in scripts.** A script that ends with a live pool hangs on exit. `await pool.close()` in a `finally`, as the scratch script shows. (In the app, the lifespan closes it — part 3.)

## Check your understanding
<!-- bite: d8a2ee54-a258-47dc-b564-b165c569c6e4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="14a69a73" -->
   Postgres stores `id` as `bigint`. What type does asyncpg hand back in a row, and why doesn't that break Mama Put API?

   - [x] A Python `int` — Python integers are arbitrary precision, and our IDs were `int` from the first route
   - [ ] Text like `"1"`, because bigint is too big for numbers
   - [ ] A float, which can't hold every large integer exactly
   - [ ] A UUID object, which the repository must convert

   <details><summary>Answer</summary>

   asyncpg returns `bigint` as a Python `int`, which holds any size exactly. Since Routing, dish and order IDs have been annotated `int` everywhere, so rows map straight into our models with no conversion.

   </details>

2. <!-- q: mcq id="cef639aa" -->
   A pool has `max_size=10`. Fifteen requests need the database at the same moment. What happens?

   - [x] Ten run, five wait for a connection to be returned
   - [ ] All fifteen get their own connection
   - [ ] Five get a 500 error
   - [ ] The pool opens five more connections for them

   <details><summary>Answer</summary>

   Ten borrow a connection; the other five wait until connections are given back. The wait is short, and it protects Postgres from too many connections.

   </details>

3. <!-- q: mcq id="ac9b2cd8" -->
   Which of these is safe to send to Postgres?

   - [x] `await conn.fetchrow("SELECT * FROM dishes WHERE name = $1", name)`
   - [ ] `await conn.fetchrow(f"SELECT * FROM dishes WHERE name = '{name}'")`
   - [ ] `await conn.fetchrow("SELECT * FROM dishes WHERE name = '" + name + "'")`
   - [ ] `await conn.fetchrow(f"SELECT * FROM dishes WHERE name = {name!r}")`

   <details><summary>Answer</summary>

   Only the placeholder version keeps the value apart from the SQL text — the others paste the value (however quoted) into the statement Postgres parses.

   </details>

4. <!-- q: open id="2d08ecc1" -->
   A client sends `PATCH /menu/1` with the body `{"price_naira; DROP TABLE dishes": 1}`. What happens, and what are the two locks that stop it?

   <details><summary>Answer</summary>

   The unknown field never enters `DishPatch`, so the patch is empty and the at-least-one-field validator refuses it at the door (422). Even if it got through, the repository only takes column names from its own `COLUMNS` allow-list, so the strange key is never put into the SQL — and its value would travel as a `$n` placeholder besides.

   </details>

5. <!-- q: gap id="31a37b88" answers="row" -->
   A route answers with `created_at` in its JSON, a column the API model doesn't declare. That means a database ___ escaped the repository without being mapped to our own model.

   <details><summary>Answer</summary>

   A row. `to_dish` should turn every row into a `Dish` before it leaves the repository — and only the fields the model declares.

   </details>

## Practice
<!-- bite: ca151f87-02c5-41dd-ba2a-60b11de3ced2 -->

1. Carry part 1's `description` column all the way through: the `Dish`/`NewDish` models (optional, at most 300 characters), `to_dish`, `COLUMNS`, the insert, and the in-memory repository alongside.
2. In the scratch-script style above, create a dish named `x'; DROP TABLE dishes; --` through `PgMenuRepository`, then `list()` and print the menu.
3. Stop and start the app (`uv run uvicorn app.main:app --reload`): the in-memory menu is the seeded three again, but check the database with `psql` (`docker exec -it mama-put-db psql -U postgres -d mama_put -c "SELECT count(*) FROM dishes"`).

**Done when** the hostile-named dish comes back from `list()` with its name stored literally, the count in `psql` shows it survived, and the `dishes` table still exists.

## Before moving on
<!-- bite: a7e730b3-4a75-4a66-bf8f-c62843f292d6 -->

The menu has a real repository on Postgres, behind the same protocol the in-memory one had, and no value can ever become SQL.

But two things are still missing. The app doesn't use the new repository yet, because `main.py` still builds the lists. And the orders repository has the hardest job of all: two customers ordering the last plate at the same moment.

**Next:** [[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3: The Last Plate]]. A conditional `UPDATE` and a transaction make sure the last plate goes to exactly one customer, and the composition moves into FastAPI's lifespan.

## Related
<!-- bite: 4c3c1c2e-bc3c-4bde-9b88-0c271bf02587 -->

- [[backend/05-database-internals/12-the-connection-pool/index|The Connection Pool]] — pools measured, leaks and all
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]] — what a query library or ORM changes
- [[backend/frameworks/fastapi/02-the-core-backend/011-data-with-postgres-1|Previous: Data with PostgreSQL 1]]

## About this lesson
<!-- bite: 58cb3e4e-7751-4909-bb8b-42952a36631f -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] with asyncpg, and not run. Pinned differences from Express: asyncpg returns `bigint` as Python `int` (no text IDs), `execute` answers a command-tag string, and pool creation is awaited work deferred to the lifespan in part 3. Live-check risks: `ForeignKeyViolationError` class name/path in the installed asyncpg, command-tag strings as written, and `SELECT *` row column order assumptions in `to_dish` (by name, so order should not matter).
- **Level:** Intermediate. Part 2 of 3 on PostgreSQL, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers the asyncpg pool, a Postgres repository behind the same protocol as the in-memory one, row mapping, parameterised queries and SQL injection, safe dynamic `UPDATE`s, and foreign-key errors as conflicts. Written against asyncpg and PostgreSQL 17.
