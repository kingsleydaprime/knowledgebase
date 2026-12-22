---
id: 4395230c-ef72-4318-ade8-5bd7d2a178b0
---

# Data with PostgreSQL 1: Tables and Migrations

**A database is a program that stores your app's data safely on disk, so it survives restarts, and lets many requests read and change it at once without stepping on each other.**

## Before you start
<!-- bite: 072bad3e-7f67-4262-80d2-c517e6d49df5 -->

You should have the app from [[backend/frameworks/flask/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]]: one response shape, `AppError`, services that raise. You should have Docker and the `postgres:17` image from [[backend/frameworks/flask/01-getting-set-up/001-installing-and-setting-up-flask|Installing and Setting Up Flask]].

You should be able to read a simple SQL statement like `SELECT * FROM dishes WHERE id = 1`. If SQL is new, read the first lessons of [[databases/index|Databases]] alongside this one.

After this lesson you will be able to:

1. Start Postgres in a container and keep its password out of the code.
2. Write tables as numbered migrations, with constraints the database itself enforces.
3. Run each migration exactly once on each database, with a small runner you wrote in psycopg.

## What a database is
<!-- bite: c21d3bb1-560e-419b-bce2-72a58eccc831 -->

Mama Put API answers properly now, but everything lives in lists that vanish on every restart. So where should the menu and orders really live, and how do we build their tables the same way on every computer? In PostgreSQL, with migrations — driven by a sync driver chosen for how Flask actually runs. PostgreSQL (often just "Postgres") is one of the most trusted databases there is. Banks, governments and most of the startups you've heard of run on it.

This is part 1 of 3 on moving Mama Put API into Postgres. Here we start the database and build its tables. Part 2 connects the app and writes a real repository; part 3 solves the last-plate race with a transaction.

## Where we stopped
<!-- bite: 687b0bce-9afa-4187-9b0d-09892cfb7db8 -->

Errors and Structured Responses 2 ended with three problems:

1. **Everything vanishes on restart.** The lists live in memory. Mama's new ofada rice, every customer's order: gone.
2. **Only one copy of the app can run.** If we ran two copies of the app to handle more customers, each would have its own lists and they'd disagree.
3. **The last plate problem.** Mama only cooks so much. Two customers order the last plate of jollof at the same moment. Both requests check "is there jollof?", both see "yes", both orders go through. One customer pays for food that doesn't exist.

A database solves all three. And because we built the repositories behind protocols in Structuring a Flask App and Wiring Dependencies, the rest of the app barely notices the change.

## Think of it like this
<!-- bite: c0ed986d-9952-4974-9fd4-8ffc0143821a -->

Up to now, Mama has been keeping her orders in her head. It works until she sleeps (restart), or until her sister helps at a second stand (two copies) and neither knows what the other sold.

So Mama gets a big notebook that stays at the shop: the database. Everyone writes in it, everyone reads from it. And she adds a rule for the last plate: you don't just *look* in the pot and then serve. You take the plate out of the pot and write the order down **in one movement**, and nobody else can touch that pot while you're doing it.

**Where the picture stops working.** A notebook can only be used by one person at a time. Postgres lets thousands of requests read and write at once, and only makes them wait when they touch the *same* row at the same moment.

## Terms used in this lesson
<!-- bite: 0d242366-f2b5-4161-8089-9d22f578c13c -->

1. **Table**: This is a set of rows that all have the same columns, like a spreadsheet tab. We'll have a `dishes` table and an `orders` table.
2. **Migration**: This is a file that changes the database's structure: create a table, add a column. Migrations are numbered and run in order, and each runs exactly once on each database. They're how your laptop, your test database and production all end up with the same tables.
3. **Constraint**: This is a rule the database itself enforces, like "price must be positive" or "an order's dish must exist". It's the last line of defence if a bug gets past your code.
4. **Connection string**: This is the one-line address of a database — host, port, database name, user and password together, like `postgres://postgres:mamaput@localhost:5432/mama_put`. Because it contains the password, it lives in `.env`, never in code.

## Choosing the driver, out loud
<!-- bite: d1cc7bf4-c3e6-4fa1-811f-eabf6dbfe66b -->

Python has more than one way to talk to Postgres, and Flask's shape picks for us just as surely as FastAPI's picked `asyncpg` there. This subject's main track uses **psycopg 3, sync, plus its pool** (`psycopg[binary,pool]`). Argue it against the alternatives:

1. **Against SQLAlchemy now.** SQLAlchemy is a fine, battle-tested library — and using it as the *first* database layer would hide exactly what this arc teaches: the SQL, the placeholders, the transaction boundaries, the race. This subject is driver-first (raw SQL on the main track; an ORM is a later optional detour swapped in behind the same repository protocols, after you've written and seen the SQL by hand). SQLAlchemy sync would *work* in Flask's threaded workers — that's not the objection. The objection is pedagogical order.
2. **Against asyncpg in a threadpool.** `asyncpg` is async-only: every call must be awaited on an event loop. Flask views are plain functions on worker threads; hosting an event loop per request to satisfy an async driver is glue with real failure modes (loop per thread, cancellation semantics, "asyncio.run() cannot be called from a running event loop" and friends), bought for zero benefit — sync blocking on your own worker thread is the honest cost model here. FastAPI needed async because its handlers share one loop; Flask has no loop to protect.
3. **psycopg sync is the native shape.** A view calls `repository.list()`, the call blocks its worker thread for the duration of one query, returns a row. Threads are cheap concurrency in Flask; the pool (next lesson) bounds how many connections exist. No new mental model, no adapters.

One more Flask-specific convenience to know now: with `python-dotenv` installed (below), Flask's own command line (`flask run`) loads `.env` into the environment automatically, and our scripts call `load_dotenv()` themselves. Either way, settings come from the file, not the code.

## Step 1: start Postgres
<!-- bite: dd3ca2b3-2667-4d4f-aa58-172112aabba6 -->

```bash
docker run --name mama-put-db -d \
  -e POSTGRES_PASSWORD=mamaput -e POSTGRES_DB=mama_put \
  -p 5432:5432 postgres:17
```

(With Podman, write `podman` instead of `docker`; everything else is the same.) That starts Postgres in the background, with a database called `mama_put`, listening on port 5432. In [[backend/frameworks/flask/08-production/087-production-config-and-docker-3|Production Config and Docker 3]] the whole system starts with one Docker Compose command. For now, one container is enough.

Install the driver and the `.env` reader:

```bash
uv add "psycopg[binary,pool]" python-dotenv
```

`[binary,pool]` asks psycopg for its prebuilt binary wheel (no C compiler needed) and its connection-pool package. Everything installs into the project environment like Flask and pydantic did, and `uv.lock` records the exact versions.

## Step 2: keep the password out of the code
<!-- bite: 9bbce94e-fd71-4a1c-8ff2-30b64351fb49 -->

The app needs to know where the database is. That's a **connection string**, and it has a password in it, so it must never be written in the code or committed to git.

Create `.env` in the project root:

```text
DATABASE_URL=postgres://postgres:mamaput@localhost:5432/mama_put
```

Make sure `.env` is in `.gitignore` (uv's starter file may already have it; check). Then create `.env.example`, which *is* committed, so teammates know what to fill in:

```text
DATABASE_URL=postgres://user:password@localhost:5432/mama_put
```

Scripts load the file explicitly — `from dotenv import load_dotenv; load_dotenv()` near the top of `scripts/migrate.py` and `scripts/seed.py` below, after which `os.environ["DATABASE_URL"]` holds the string. The app gets it the same way from part 2 on (and `flask run` loads `.env` itself, per the driver section). In [[backend/frameworks/flask/08-production/085-production-config-and-docker-1|Production Config and Docker 1]] every setting gets checked properly when the app starts.

## Step 3: the tables, as migrations
<!-- bite: 7057aeb7-6152-4c51-a94c-4b625b5a9ad3 -->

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

1. **`GENERATED ALWAYS AS IDENTITY`**: Postgres picks the next `id` itself: 1, 2, 3. No more `next_id += 1` in a repository, and no two orders can ever get the same id, even from two copies of the app.
2. **`portions_left`** is new. It's the pot: how many plates Mama has left. It can never go below zero, because of the `CHECK`. (Our in-memory dishes don't carry it yet; the Postgres repository in part 2 is where the app's dishes gain the field.)
3. **The `CHECK`s repeat some rules from our models and services.** That's on purpose. The model gives the client a nice 400. The database is the guard of last resort: if a bug ever skips the service, the database still refuses a negative price.
4. **`REFERENCES dishes (id)`** is a **foreign key**: an order can't point at a dish that doesn't exist, and a dish with orders can't be deleted out from under them.
5. **Postgres returns `bigint` ids as Python ints**, exact at any size — unlike the JavaScript sibling subject, where they arrive as strings. Our ids were ints already (the `<int:dish_id>` converter), so nothing changes.

## Step 4: a small migration runner
<!-- bite: 417dcd22-a4c3-4b9a-aedc-481f79f57e28 -->

Tools like Alembic run migrations for you, and in a big project you'd use one. But a runner is only about 30 lines, and writing one shows you exactly what those tools do — and keeps this subject's main track on the machinery it already understands. `scripts/migrate.py`:

```python
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

load_dotenv()

MIGRATIONS = Path(__file__).resolve().parent.parent / "migrations"


def main():
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS schema_migrations (
              name       text PRIMARY KEY,
              applied_at timestamptz NOT NULL DEFAULT now()
            )
            """
        )
        conn.commit()

        applied = {
            row[0] for row in conn.execute("SELECT name FROM schema_migrations").fetchall()
        }

        for path in sorted(MIGRATIONS.glob("*.sql")):
            if path.name in applied:
                continue
            sql = path.read_text()
            with conn.transaction():
                conn.execute(sql)
                conn.execute(
                    "INSERT INTO schema_migrations (name) VALUES (%s)", (path.name,)
                )
            print(f"applied {path.name}")


if __name__ == "__main__":
    main()
```

1. It keeps a table, `schema_migrations`, listing every file already applied.
2. It reads the `.sql` files in name order. That's why they start with `001_`, `002_`.
3. Each new file runs **inside a transaction** (`with conn.transaction():`), together with recording its name. If the SQL fails halfway, both are undone, so a migration is never "half applied". One psycopg fact makes this simple: `conn.execute(sql)` happily runs a whole `.sql` file — several statements — as long as we're not also passing parameters, which a migration never does.
4. A second connect-level detail: psycopg connections are *not* autocommit, so the runner commits the bookkeeping table explicitly, then lets each `transaction()` block commit or roll back its own file.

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
import os

import psycopg
from dotenv import load_dotenv

load_dotenv()

with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
    count = conn.execute("SELECT count(*) FROM dishes").fetchone()[0]
    if count == 0:
        conn.execute(
            """
            INSERT INTO dishes (name, price_naira, available, portions_left) VALUES
              ('Jollof rice', 1500, true, 40),
              ('Beans and plantain', 1200, true, 25),
              ('Pounded yam and egusi', 2500, false, 0)
            """
        )
        conn.commit()
        print("seeded the menu")
```

```bash
uv run python scripts/seed.py
```

## Seeing the migration runner
<!-- bite: 3e1b44eb-3f88-4658-baa3-33f1cfce5aab -->

Here is what the runner does on a database that already has `001` and `002`, when you add `003`.

![The migration runner lists migrations/ in order, skips 001 and 002 because schema_migrations records them, runs 003 inside one transaction and records it in the same transaction, and a second run does nothing](../../../images/fl-migrations.svg)

## The Python in this lesson
<!-- bite: 7a6cc087-d4fe-4354-8af5-050c0657b5e4 -->

1. **`Path(__file__).resolve().parent.parent / "migrations"`**: `__file__` is this script's path; `resolve()` makes it absolute, two `parent`s climb from `scripts/migrate.py` to the project root, and `/ "migrations"` joins a folder name. The runner finds its files wherever you run it from.
2. **`sorted(MIGRATIONS.glob("*.sql"))`**: `glob` lists matching files; sorting the *paths* sorts the filenames, which is why the zero-padded `001_`, `002_` prefixes matter — `10_` must not sort before `2_`.
3. **`with conn.transaction():`**: A context manager that issues `BEGIN` on entry and `COMMIT` on clean exit, `ROLLBACK` if the block raises. The migration SQL and its `schema_migrations` insert are in the same block, so they stand or fall together.
4. **`conn.execute(sql)` with no parameters**: Runs the whole file. psycopg splits and sends multiple statements when no bound parameters are involved; with parameters it uses the extended protocol instead (part 2's `%s` queries — one statement at a time, which is all a repository ever sends).
5. **`row[0] for row in ...fetchall()`**: Rows come back as tuples by default. The runner only needs the names, so it takes the first column of each.

## Your project so far
<!-- bite: 5bfed456-5eeb-4229-be3b-6761522696a5 -->

```text
mama-put/
├── .env                          ← NEW: DATABASE_URL (never committed)
├── .env.example                  ← NEW: the same setting with fake values (committed)
├── .gitignore                    ← .venv/, .env, __pycache__/
├── pyproject.toml                ← now also depends on psycopg[binary,pool] and python-dotenv
├── uv.lock
├── migrations/
│   ├── 001_create_dishes.sql     ← NEW: the dishes table, with portions_left and CHECKs
│   └── 002_create_orders.sql     ← NEW: the orders table, with a foreign key to dishes
├── scripts/
│   ├── migrate.py                ← NEW: the migration runner (uv run python scripts/migrate.py)
│   └── seed.py                   ← NEW: Mama's starting menu (uv run python scripts/seed.py)
└── app/                          ← unchanged: the app still uses lists
```

The tables exist and hold Mama's menu, but the app doesn't read them yet. Part 2 connects it.

## Common mistakes
<!-- bite: 3fa636c5-a062-4ea0-81b1-b63278638f09 -->

1. **Editing an old migration.** Write a new one.
2. **Committing `.env`.** Passwords in git stay in git history forever, even after you delete the file. If it happens, change the password.
3. **Running migration SQL statement-by-statement with parameters.** Migration files carry no values to bind; splitting them by hand is how a stray semicolon in a string breaks your runner. Send the file whole, inside the transaction.

## Check your understanding
<!-- bite: af2f3420-6627-4bd1-9659-f6b89604dd07 -->

Try each one before you open the answer.

1. <!-- q: mcq id="339038fd" -->
   A migrations folder has `001`, `002` and `003`. The `schema_migrations` table records `001` and `002`. What does `uv run python scripts/migrate.py` do?

   - [x] Runs only 003, then records it
   - [ ] Runs all three again
   - [ ] Runs nothing, because 001 already exists
   - [ ] Deletes the tables and runs all three

   <details><summary>Answer</summary>

   Only `003` is new, so only `003` runs, and the runner records it in the same transaction. Run it again and nothing happens.

   </details>

2. <!-- q: open id="a0ba87aa" -->
   A teammate wants to add a `description` column. They edit `001_create_dishes.sql` instead of writing a new migration. What goes wrong?

   <details><summary>Answer</summary>

   `001` has already run on everyone's database, so the runner skips it: nobody gets the new column, and databases quietly differ with no record of why. Write `003_...` instead.

   </details>

3. <!-- q: mcq id="ea33b35b" -->
   `price_naira` has `CHECK (price_naira > 0)`, and the pydantic model also refuses a price of 0. Why keep both?

   - [x] The model gives a clear 400; the CHECK still holds if a bug skips the service
   - [ ] The CHECK is faster than the model
   - [ ] Pydantic can't check numbers
   - [ ] Postgres needs a CHECK before it accepts an INSERT

   <details><summary>Answer</summary>

   The model gives the client a clear 400. The `CHECK` is the last guard: if a bug or a script ever skips the service, the database still refuses a bad price.

   </details>

4. <!-- q: gap id="9b8397f9" answers="example" -->
   `.env` holds the database password, so it goes in `.gitignore`. The file that *is* committed, with fake values, so teammates know what to fill in, is called `.env.___`.

   <details><summary>Answer</summary>

   `.env.example`.

   </details>

5. <!-- q: exact id="cd45bd48" answer="0" accept="none|zero" -->
   `orders.dish_id` is `REFERENCES dishes (id)`. Dish 3 has two orders. Someone runs `DELETE FROM dishes WHERE id = 3`. How many rows does it delete?

   <details><summary>Answer</summary>

   0. The foreign key refuses to delete a dish that orders still point at, so the statement fails and nothing is removed.

   </details>

## Practice
<!-- bite: 1b4ed51a-a7ce-491b-8592-35996ca8d42c -->

1. Write `migrations/003_add_dish_description.sql`, which adds an optional `description text` column of at most 300 characters (a `CHECK` on `length(description)`).
2. Run `uv run python scripts/migrate.py` twice, predicting the output before each run.
3. In `psql` (`docker exec -it mama-put-db psql -U postgres -d mama_put`), run `\d dishes` and find your column.

**Done when** the first run applies only `003`, the second run applies nothing, and `\d dishes` shows `description`.

## Before moving on
<!-- bite: b76184ab-816d-46ef-82b2-42b416db23c2 -->

Postgres is running, its tables are built from migrations, and Mama's menu is seeded. The password stays out of git, and the driver choice for the whole arc is made: sync psycopg, because Flask's workers are threads, not an event loop.

But the app still reads its lists. Nothing in `app/menu/` knows the database exists.

**Next:** [[backend/frameworks/flask/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2: The Pool and a Real Repository]]. The app gets a connection pool sized for sync Flask, the menu repository moves onto Postgres, and we see why placeholders make SQL injection impossible.

## Related
<!-- bite: 340d097c-cfd4-470b-a57b-937b91aba987 -->

- [[backend/05-database-internals/13-migrations-on-a-live-table/index|Migrations on a Live Table]]: what changes when the table is big and busy
- [[databases/index|Databases]]: how Postgres works inside
- [[backend/frameworks/flask/02-the-core-backend/010-errors-2|Previous: Errors and Structured Responses 2]]

## About this lesson
<!-- bite: 3fe04033-b980-484f-9dd1-aedbce5097ce -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]] in Flask idiom (psycopg 3 sync + `python-dotenv`, hand-written runner), and not run against `postgres:17` as a whole. Verified while writing, on a scratch Postgres: psycopg executes a whole multi-statement `.sql` file inside `conn.transaction()`, and named/positional parameters behave as shown in part 2. The `uv add "psycopg[binary,pool]" python-dotenv` command, `docker run ... postgres:17`, and the two migration runs are first on this batch's live-check list.
- **Level:** Intermediate. Lesson 11, part 1 of 3 on PostgreSQL, in [[backend/frameworks/flask/index|Flask]]. Covers choosing the sync psycopg driver for threaded Flask workers, running Postgres in a container, `.env` settings, migrations with constraints and a foreign key, a small migration runner, and a seed script. Written against psycopg 3.3 and PostgreSQL 17.
