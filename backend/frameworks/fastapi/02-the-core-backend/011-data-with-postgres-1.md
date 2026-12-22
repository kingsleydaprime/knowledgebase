---
id: 702fbfbe-8e4b-4166-96c1-9e1e84ab6f48
---

# Data with PostgreSQL 1: Tables and Migrations

**A database is a program that stores your app's data safely on disk, so it survives restarts, and lets many requests read and change it at once without stepping on each other.**

## Before you start
<!-- bite: a8560ee6-2154-436b-a9f2-ab908b21cd79 -->

You should have the app from [[backend/frameworks/fastapi/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]]: one response shape, `AppError`, and services that raise. You should have Docker and the `postgres:17` image from [[backend/frameworks/fastapi/01-getting-set-up/001-installing-and-setting-up-fastapi|Installing and Setting Up FastAPI]].

You should be able to read a simple SQL statement like `SELECT * FROM dishes WHERE id = 1`. If SQL is new, read the first lessons of [[databases/index|Databases]] alongside this one.

After this lesson you will be able to:

1. Start Postgres in a container and keep its password out of the code.
2. Choose and justify a Python driver for the main track.
3. Write tables as numbered migrations, with constraints the database itself enforces.
4. Run each migration exactly once on each database, with a small runner you wrote.

## What a database is
<!-- bite: c7e17779-d642-4785-917e-68d76bb7d877 -->

Mama Put API answers properly now, but everything lives in lists that vanish on every restart. So where should the menu and orders really live, and how do we build their tables the same way on every computer? In PostgreSQL, with migrations. PostgreSQL (often just "Postgres") is one of the most trusted databases there is. Banks, governments and most of the startups you've heard of run on it.

This is part 1 of 3 on moving Mama Put API into Postgres. Here we start the database and build its tables. Part 2 connects the app and writes a real repository; part 3 solves the last-plate race with a transaction.

## Choosing the driver: asyncpg
<!-- bite: a6d7ab15-e83d-4a9b-bbb8-4be7f7d99d90 -->

Python talks to Postgres through a **driver** library. FastAPI moves the choice to you — there is no built-in database layer at all — and the two serious candidates are `asyncpg` and `psycopg` (v3, used async). Mama Put's main track uses **asyncpg**, for three reasons worth stating once:

1. **It is async-native.** asyncpg was built for asyncio from the first line: `await conn.fetchrow(...)` inside an `async def` handler is the natural shape of the code, with no synchronous core being bridged through a thread pool. psycopg also offers a good async API, but its centre of gravity is a sync/async pair; here there is only one way our code ever runs, so we take the library that only does that.
2. **Its pool is built in.** `asyncpg.create_pool(dsn, max_size=10)` is the pool Data with PostgreSQL 2 uses — no separate pool package, no second install.
3. **Its placeholders are Postgres's own.** Values travel as `$1`, `$2`, sent to the server separately from the SQL text. psycopg binds client-side with `%s` (and `%` needs escaping inside `LIKE` patterns) — correct, but one more text-level step between your value and the wire. With `$1`, the SQL your repository reads is character-for-character the SQL Postgres parses.

The honest trade-off: psycopg is the more general tool (its sync API serves scripts and non-async apps, and type adaptation for exotic Postgres types is deeper). For a purely async FastAPI app storing ints, text, booleans and timestamps, asyncpg's narrower surface is a feature. Picking it is a deliberate, reversible choice: repositories hide it behind the `MenuRepository` protocol either way.

Install both packages this arc needs:

```bash
uv add asyncpg python-dotenv
```

## Where we stopped
<!-- bite: 9db275ef-ecaf-4fbd-9f64-17a95105a522 -->

Errors and Structured Responses 2 ended with three problems:

1. **Everything vanishes on restart.** The lists live in memory. Mama's new ofada rice, every customer's order: gone.
2. **Only one copy of the app can run.** If we ran two copies of the app to handle more customers, each would have its own lists and they'd disagree.
3. **The last plate problem.** Mama only cooks so much. Two customers order the last plate of jollof at the same moment. Both requests check "is there jollof?", both see "yes", both orders go through. One customer pays for food that doesn't exist.

A database solves all three. And because we built the repositories as async factories behind protocols in Structuring a FastAPI App and Wiring Dependencies, the rest of the app barely notices the change.

## Think of it like this
<!-- bite: 9192ee74-fb7c-403c-856e-7d6c6ebf99f2 -->

Up to now, Mama has been keeping her orders in her head. It works until she sleeps (restart), or until her sister helps at a second stand (two copies) and neither knows what the other sold.

So Mama gets a big notebook that stays at the shop: the database. Everyone writes in it, everyone reads from it. And she adds a rule for the last plate: you don't just *look* in the pot and then serve. You take the plate out of the pot and write the order down **in one movement**, and nobody else can touch that pot while you're doing it.

**Where the picture stops working.** A notebook can only be used by one person at a time. Postgres lets thousands of requests read and write at once, and only makes them wait when they touch the *same* row at the same moment.

## Terms used in this lesson
<!-- bite: 456cdc99-417d-46dc-9e6c-dab60281230c -->

1. **Table**: This is a set of rows that all have the same columns, like a spreadsheet tab. We'll have a `dishes` table and an `orders` table.
2. **Migration**: This is a file that changes the database's structure: create a table, add a column. Migrations are numbered and run in order, and each runs exactly once on each database. They're how your laptop, your test database and production all end up with the same tables.
3. **Constraint**: This is a rule the database itself enforces, like "price must be positive" or "an order's dish must exist". It's the last line of defence if a bug gets past your code.
4. **Connection string**: This is also called a **DSN**. It is the one line that says where the database is and how to log in: `postgres://user:password@localhost:5432/mama_put`. Because it contains a password, it lives in `.env`, never in code.
5. **Foreign key**: This is a column that points at another table's row, like `orders.dish_id` pointing at `dishes.id`. The database refuses rows that point at nothing, and refuses to delete a row that is still pointed at.
6. **Driver**: This is the library that speaks between your Python code and Postgres: it sends SQL, carries values separately as placeholders, and turns result rows into Python values. This subject's choice is asyncpg (see "Choosing the driver: asyncpg").

## Step 1: start Postgres
<!-- bite: 16344d9a-cf53-48e7-9712-50dc0579de79 -->

```bash
docker run --name mama-put-db -d \
  -e POSTGRES_PASSWORD=mamaput -e POSTGRES_DB=mama_put \
  -p 5432:5432 postgres:17
```

(With Podman, write `podman` instead of `docker`; everything else is the same.) That starts Postgres in the background, with a database called `mama_put`, listening on port 5432. In [[backend/frameworks/fastapi/08-production/087-production-config-and-docker-3|Production Config and Docker 3]] the whole system starts with one Docker Compose command. For now, one container is enough.

## Step 2: keep the password out of the code
<!-- bite: 06993c3b-8f9a-4c4d-bf80-989d981dc345 -->

The app needs to know where the database is. That connection string has a password in it, so it must never be written in the code or committed to git.

Create `.env` in the project root:

```text
DATABASE_URL=postgres://postgres:mamaput@localhost:5432/mama_put
STAFF_KEY=jollof123
```

Add `.env` to `.gitignore` (uv's starter `.gitignore` may not include it — check). Then create `.env.example`, which *is* committed, so teammates know what to fill in:

```text
DATABASE_URL=postgres://user:password@localhost:5432/mama_put
STAFF_KEY=change-me
```

`python-dotenv` loads `.env` into `os.environ` with one call, `load_dotenv()`, which the scripts below (and `app/main.py` at startup, for the staff key) make before reading any setting. A missing `DATABASE_URL` then fails loudly with a `KeyError` on `os.environ["DATABASE_URL"]` — the right kind of failure at startup. In [[backend/frameworks/fastapi/08-production/085-production-config-and-docker-1|Production Config and Docker 1]] we check every setting properly when the app starts.

## Step 3: the tables, as migrations
<!-- bite: 4fe63497-2589-4147-9e3c-4ffcb00e3db4 -->

Make a `migrations/` folder in the project root (not in `app/`, because it's SQL, not app code).

`migrations/001_create_dishes.sql`:

```sql
CREATE TABLE dishes (
  id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name          text    NOT NULL CHECK (length(name) BETWEEN 1 AND 80),
  price_naira   integer NOT NULL CHECK (price_naira > 0),
  available     boolean NOT NULL DEFAULT true,
  portions_left integer NOT NULL DEFAULT 0 CHECK (portions_left >= 0),
  created_at    timestamptz NOT NULL DEFAULT now()
);
```

`migrations/002_create_orders.sql`:

```sql
CREATE TABLE orders (
  id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  dish_id     bigint  NOT NULL REFERENCES dishes (id),
  quantity    integer NOT NULL CHECK (quantity BETWEEN 1 AND 20),
  total_naira integer NOT NULL CHECK (total_naira > 0),
  status      text    NOT NULL DEFAULT 'pending'
              CHECK (status IN ('pending', 'ready', 'collected')),
  created_at  timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX orders_dish_id_idx ON orders (dish_id);
```

A few things worth slowing down for:

1. **`GENERATED ALWAYS AS IDENTITY`**: Postgres picks the next `id` itself: 1, 2, 3. No more `next_id += 1`, and no two orders can ever get the same id, even from two copies of the app.
2. **`portions_left`** is new. It's the pot: how many plates Mama has left. It can never go below zero, because of the `CHECK`.
3. **The `CHECK`s repeat some rules from our Pydantic models and services.** That's on purpose. Pydantic gives the client a clear 422. The database is the guard of last resort: if a bug ever skips the service, the database still refuses a negative price.
4. **`REFERENCES dishes (id)`** is the foreign key from Terms: an order can't point at a dish that doesn't exist, and a dish with orders can't be deleted out from under them.
5. **Names are `snake_case` on both sides now** (`price_naira` in SQL and in Python models alike). Express translated between SQL and camelCase; Python's convention matches the database's, so the repository's row mapping in part 2 is about types and extra columns, not spelling.

## Step 4: a small migration runner
<!-- bite: 1ea031dd-a36a-4be2-829a-f72dfe6b1c86 -->

Tools like Alembic run migrations for you, and in many FastAPI projects you'd use one. But a runner is only about 25 lines, and writing one shows you exactly what those tools do — and keeps this subject's main track on raw SQL, which has to be understood before any tool that automates it. (An ORM detour with its own migration story comes later in this subject, as an optional track.)

`scripts/migrate.py` in the project root:

```python
import asyncio
import os
from pathlib import Path

import asyncpg
from dotenv import load_dotenv

load_dotenv()

MIGRATIONS = Path(__file__).resolve().parent.parent / "migrations"

async def main():
    conn = await asyncpg.connect(os.environ["DATABASE_URL"])
    try:
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS schema_migrations (
                name       text PRIMARY KEY,
                applied_at timestamptz NOT NULL DEFAULT now()
            )""")
        applied = {
            row["name"]
            for row in await conn.fetch("SELECT name FROM schema_migrations")
        }
        for path in sorted(MIGRATIONS.glob("*.sql")):
            if path.name in applied:
                continue
            sql = path.read_text()
            async with conn.transaction():
                await conn.execute(sql)
                await conn.execute(
                    "INSERT INTO schema_migrations (name) VALUES ($1)", path.name
                )
            print(f"applied {path.name}")
    finally:
        await conn.close()

asyncio.run(main())
```

1. It keeps a table, `schema_migrations`, listing every file already applied.
2. It reads the `.sql` files in name order (`sorted` on the glob). That's why they start with `001_`, `002_`.
3. Each new file runs **inside a transaction**, together with recording its name (`async with conn.transaction()` commits on clean exit, rolls back on any error). If the SQL fails halfway, both are undone, so a migration is never "half applied".

```bash
uv run python scripts/migrate.py
# applied 001_create_dishes.sql
# applied 002_create_orders.sql

uv run python scripts/migrate.py
# (nothing: both already applied)
```

Run it twice and predict the second output before you look. The golden rule: **never edit a migration that has already run anywhere else.** To change a table, write `003_...`. Editing `001` would leave your database and your teammate's different, with no record of why.

The seed script puts Mama's starting menu in, so you have something to look at. `scripts/seed.py`:

```python
import asyncio
import os

import asyncpg
from dotenv import load_dotenv

load_dotenv()

async def main():
    conn = await asyncpg.connect(os.environ["DATABASE_URL"])
    try:
        count = await conn.fetchval("SELECT count(*) FROM dishes")
        if count == 0:
            await conn.execute("""
                INSERT INTO dishes (name, price_naira, available, portions_left) VALUES
                  ('Jollof rice', 1500, true, 40),
                  ('Beans and plantain', 1200, true, 25),
                  ('Pounded yam and egusi', 2500, false, 0)""")
            print("seeded the menu")
    finally:
        await conn.close()

asyncio.run(main())
```

Three dishes, portions 40, 25 and 0, egusi unavailable — the same starting menu the in-memory repository seeded, so part 2's switch changes where data lives, not what it is.

```bash
uv run python scripts/seed.py
```

## Seeing the migration runner
<!-- bite: 993e73cb-3f61-4488-a483-3e758dc9e74a -->

Here is what the runner does on a database that already has `001` and `002`, when you add `003`.

![The migration runner lists migrations/ in order, skips 001 and 002 because schema_migrations records them, runs 003 inside a transaction and records it, and a second run does nothing](../../../images/fa-migrations.svg)

## The Python in this lesson
<!-- bite: 983d8129-090f-4af7-a022-719c0e099c29 -->

1. **`async def main()` + `asyncio.run(main())`**: A script is not inside any event loop yet, so the script creates one and runs its async `main()` to completion. The `if __name__ == "__main__":` guard would serve the same purpose; at this size the bare call is clearer.
2. **`Path(__file__).resolve().parent.parent / "migrations"`**: `__file__` is this script's path; `parent.parent` walks from `scripts/` up to the project root, wherever you ran the command from. `pathlib` paths work with `/` like folder names.
3. **`async with conn.transaction():`**: An async context manager: entering starts the transaction, leaving the block cleanly commits, leaving by exception rolls back. The SQL and the `schema_migrations` insert inside the block are therefore one atomic unit.
4. **`{row["name"] for row in await conn.fetch(...)}`**: A **set comprehension**: collect the `name` column from every returned row into a set, for the `in` checks below. asyncpg rows support `row["name"]` by column name.
5. **`os.environ["DATABASE_URL"]`**: Square brackets, not `.get(...)`: a missing setting raises `KeyError` immediately, naming the missing variable, instead of connecting to a wrong default later.

## Your project so far
<!-- bite: 75024238-eb40-438a-937d-610abb4144bb -->

```text
mama-put/
├── .env                          ← NEW: DATABASE_URL, STAFF_KEY (never committed)
├── .env.example                  ← NEW: the same settings with fake values (committed)
├── .gitignore                    ← now also keeps .env out
├── pyproject.toml                ← now depends on asyncpg and python-dotenv
├── uv.lock
├── migrations/
│   ├── 001_create_dishes.sql     ← NEW: the dishes table, with portions_left and CHECKs
│   └── 002_create_orders.sql     ← NEW: the orders table, with a foreign key to dishes
├── scripts/
│   ├── migrate.py                ← NEW: the migration runner (uv run python scripts/migrate.py)
│   └── seed.py                   ← NEW: Mama's starting menu (uv run python scripts/seed.py)
└── app/                          ← unchanged: the app still uses in-memory lists
```

The tables exist and hold Mama's menu, but the app doesn't read them yet. Part 2 connects it.

## Common mistakes
<!-- bite: 2862b0a9-8414-47f5-97e0-98a57b2606a6 -->

1. **Editing an old migration.** Write a new one.
2. **Committing `.env`.** Passwords in git stay in git history forever, even after you delete the file. If it happens, change the password.
3. **Reading settings before `load_dotenv()`.** `os.environ` only holds `.env` values after the load runs. In scripts it is the first lines; in the app it happens at startup in `main.py`.

## Check your understanding
<!-- bite: 120bfde8-95dc-45ff-b281-d73d51fcd81b -->

Try each one before you open the answer.

1. <!-- q: mcq id="77c4cb62" -->
   A migrations folder has `001`, `002` and `003`. The `schema_migrations` table records `001` and `002`. What does `uv run python scripts/migrate.py` do?

   - [x] Runs only 003, then records it
   - [ ] Runs all three again
   - [ ] Runs nothing, because 001 already exists
   - [ ] Deletes the tables and runs all three

   <details><summary>Answer</summary>

   Only `003` is new, so only `003` runs, inside a transaction together with recording its name. Run it again and nothing happens.

   </details>

2. <!-- q: open id="d9d79063" -->
   A teammate wants to add a `description` column. They edit `001_create_dishes.sql` instead of writing a new migration. What goes wrong?

   <details><summary>Answer</summary>

   `001` has already run on everyone's database, so the runner skips it: nobody gets the new column, and databases quietly differ with no record of why. Write `003_...` instead.

   </details>

3. <!-- q: mcq id="3c56c399" -->
   `price_naira` has `CHECK (price_naira > 0)`, and the `NewDish` model also refuses a price of 0. Why keep both?

   - [x] The model gives a clear 422; the `CHECK` still holds if a bug skips the service
   - [ ] The `CHECK` is faster than the model
   - [ ] Pydantic can't check numbers
   - [ ] Postgres needs a `CHECK` before it accepts an `INSERT`

   <details><summary>Answer</summary>

   The model gives the client a clear 422. The `CHECK` is the last guard: if a bug or a script ever skips the service, the database still refuses a bad price.

   </details>

4. <!-- q: gap id="94cafd5d" answers="example" -->
   `.env` holds the database password, so it goes in `.gitignore`. The file that *is* committed, with fake values, so teammates know what to fill in, is called `.env.___`.

   <details><summary>Answer</summary>

   `.env.example`.

   </details>

5. <!-- q: exact id="2c1525fd" answer="0" accept="none|zero" -->
   `orders.dish_id` is `REFERENCES dishes (id)`. Dish 3 has two orders. Someone runs `DELETE FROM dishes WHERE id = 3`. How many rows does it delete?

   <details><summary>Answer</summary>

   0. The foreign key refuses to delete a dish that orders still point at, so the statement fails and nothing is removed.

   </details>

## Practice
<!-- bite: f0689e5c-8be0-4a31-8ca8-588074bb1d70 -->

1. Write `migrations/003_add_dish_description.sql`, which adds an optional `description text` column of at most 300 characters (a `CHECK` that allows `NULL` or a length between 1 and 300).
2. Run `uv run python scripts/migrate.py` twice, predicting the output before each run.
3. In `psql` (`docker exec -it mama-put-db psql -U postgres -d mama_put`), run `\d dishes` and find your column.

**Done when** the first run applies only `003`, the second run applies nothing, and `\d dishes` shows `description`.

## Before moving on
<!-- bite: f2bc2522-ce55-4cee-9a7c-99189ab9e598 -->

Postgres is running, its tables are built from migrations, and Mama's menu is seeded. The password stays out of git, and the driver choice — asyncpg, for its async-native pool and `$1` placeholders — is written down where it was made.

But the app still reads its lists. Nothing in `app/menu/` knows the database exists.

**Next:** [[backend/frameworks/fastapi/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2: The Pool and a Real Repository]]. The app gets a connection pool, the menu repository moves onto Postgres, and we see why placeholders make SQL injection impossible.

## Related
<!-- bite: cd00ac87-08cb-44f7-9e41-6c1b81ac4314 -->

- [[backend/05-database-internals/13-migrations-on-a-live-table/index|Migrations on a Live Table]] — what changes when the table is big and busy
- [[databases/index|Databases]] — how Postgres works inside
- [[backend/frameworks/fastapi/02-the-core-backend/010-errors-2|Previous: Errors and Structured Responses 2]]

## About this lesson
<!-- bite: 603ea303-a014-4674-98aa-383b1e8192e9 -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]] with asyncpg as the chosen driver, and not run. The migration runner is a small hand-written script (no Alembic in the main track, by design); seed counts (3 dishes, portions 40/25/0) are asserted in `scripts/diagrams/backend_fastapi.py`. Live-check risks: `conn.execute()` running a multi-statement migration file with no parameters, and `asyncpg.connect` accepting the `postgres://` DSN form as written.
- **Level:** Intermediate. Lesson 11, part 1 of 3 on PostgreSQL, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers the asyncpg driver choice and its reasons, running Postgres in a container, `.env` with `python-dotenv`, migrations with constraints and a foreign key, a small migration runner, and a seed script. Written against asyncpg and PostgreSQL 17.
