---
id: ad77293c-5635-4be7-9029-6aed2c57963f
---

# Data with PostgreSQL 1: Tables and Migrations

**A database is where an app keeps its data so it survives restarts and is shared by every copy of the app, and PostgreSQL is the one most backends reach for first.** In Rust, the usual way to talk to it is **sqlx**: you write plain SQL, and sqlx checks every query against your real database **while the program compiles**. A misspelt column, a wrong type or a missing table is a compile error, not a 500 at lunchtime.

## Before you start
<!-- bite: e7978d08-85c4-44d3-890e-948e04807a65 -->

You should have:

1. Finished [[backend/frameworks/axum/02-the-core-backend/009-errors-1|lesson 7]], so every error is a problem response and every success is `{"data": ...}`.
2. Docker or Podman installed, so you can run Postgres without installing it on your computer.
3. Written a `SELECT`, an `INSERT` and an `UPDATE` before. If you haven't, [[databases/index|Databases]] starts from zero.

After this lesson you will be able to:

1. Run Postgres in a container and connect to it from Rust with a sized pool.
2. Write migrations as SQL files, run them with sqlx's tool, and have the program run them at start-up too.
3. Write queries that the compiler checks against the real schema, with `query_as!`.
4. Make the lesson 5 store traits async, with `async_trait`, and explain why it's needed.
5. Use a transaction and a guarded `UPDATE` so the last plate goes to one customer, however many order at once.
6. Test against a real database, with a fresh one for every test.

## What to install
<!-- bite: 192e6d2b-cf64-4d9a-977d-b19b4db4f7f4 -->

**Postgres**, in a container:

```bash
docker run --name mama-put-db -d -p 5432:5432 \
  -e POSTGRES_USER=mama -e POSTGRES_PASSWORD=mama-local -e POSTGRES_DB=mamaput \
  postgres:18
```

(`podman` takes exactly the same command.) That starts Postgres 18 in the background, listening on port 5432, with a user `mama` and an empty database `mamaput`. `docker stop mama-put-db` stops it; `docker start mama-put-db` starts it again, with your data still there.

**The crates**:

```bash
cargo add sqlx --features runtime-tokio,postgres,macros,migrate
cargo add async-trait dotenvy
```

1. **`sqlx`** talks to the database. `runtime-tokio` makes it use Tokio; `postgres` is the database; `macros` gives `query!` and `query_as!`, the compile-time checked queries; `migrate` gives the migration runner.
2. **`async-trait`** lets a trait with async methods be used as `dyn` (step 4).
3. **`dotenvy`** reads a `.env` file into the environment, for running on your laptop.

**sqlx's command-line tool**, once per computer:

```bash
cargo install sqlx-cli --no-default-features --features rustls,postgres
```

It runs migrations and creates databases. The flags build only the Postgres part, which makes it much quicker to install. This takes a few minutes; it's compiling a program.

## Where we stopped
<!-- bite: ffed1662-3668-4098-b989-0ff9c592a48c -->

Everything lives in memory. Stop the server and Mama's moi moi is gone, and so is every order. Run two copies behind a load balancer and each has its own menu: the kitchen marks jollof finished on one, and customers on the other keep ordering it.

There's a quieter problem too. Mama doesn't have endless jollof. She cooks 40 plates in the morning, and when they're gone, they're gone. The menu needs a `portionsLeft` count, and when two customers order the very last plate at the same moment, only one of them can get it.

## Think of it like this
<!-- bite: 2343f054-fcda-474d-bd62-af3418e8e2fc -->

Up to now, Mama has kept the day's orders in her head. When she goes home, they're gone. If her sister helps at a second table, the sister has no idea what Mama promised.

A database is the big notebook on the counter. Everyone writes in the same book, it's still there tomorrow, and when two people reach for the last plate at the same time, the notebook decides who wrote first.

**Where the picture stops working.** A real notebook is in one place. Your database is on another computer (or in a container), and every trip to it takes time and can fail. So your code keeps a few lines to it always open (the pool), and has to be ready for the day the notebook doesn't answer.

## Terms used in this lesson
<!-- bite: 0f80cd6f-8413-4c0e-80cb-e68d5fd31611 -->

1. **Connection string**: This is one line saying where the database is and how to log in: `postgres://user:password@host:5432/dbname`. It holds a password, so it's a secret.
2. **Connection pool**: This is a set of open connections to the database that requests borrow and give back. Opening a connection is slow, so a pool opens a few and reuses them.
3. **Migration**: This is a numbered file of SQL that changes the database's structure, like creating a table. Migrations run in order, once each, and are never edited after they've run anywhere.
4. **Bind parameter**: This is a marker in SQL, like `$1`, where a value goes. The value is sent separately from the SQL, so it can never be read as SQL.
5. **SQL injection**: This is an attack where someone sends text that becomes part of your SQL, so they can read or change data they shouldn't. Bind parameters stop it completely.
6. **Transaction**: This is a group of SQL statements that either all happen or none do. It starts with `BEGIN` and ends with `COMMIT` (keep everything) or `ROLLBACK` (undo everything).
7. **Race condition**: This is a bug where the result depends on which of two things happens first, like two requests both seeing "1 plate left".
8. **Compile-time checked query**: This is a query that sqlx sends to your database while compiling, to ask "is this valid, and what types come back?". If the answer is no, the program doesn't build.

## Step 1: keep the connection string out of the code
<!-- bite: b4e6eb76-d38b-4d39-9448-be59b4374770 -->

The program needs to know where the database is. That's a secret (it has the password), and it's different on your laptop, in CI and in production. So it comes from an environment variable, `DATABASE_URL`, like the staff key.

For your laptop, put both in a file called `.env` at the root of the project:

```text
DATABASE_URL=postgres://mama:mama-local@localhost:5432/mamaput
STAFF_KEY=sekret
```

and **keep it out of git**, in `.gitignore`:

```text
/target
.env
```

Two programs read `.env`: sqlx's macros, while compiling (step 3), and your program, with one line at the top of `main` (step 7). In production there's no `.env`; the real environment variables are set by whatever runs the server, and they win over the file.

## Step 2: the tables, as migrations
<!-- bite: fd971cb0-88b8-416c-9b1c-926d52b59970 -->

You could create tables by typing SQL into Postgres by hand. Then your laptop, your teammate's laptop and production would each end up slightly different, and nobody would know how. Migrations fix that: every change to the database's structure is a numbered SQL file in git, and every database runs the same files in the same order.

Make a folder `migrations/` in the project root. sqlx wants each file named `<number>_<what it does>.sql`. `migrations/0001_create_dishes.sql`:

```sql
CREATE TABLE dishes (
  id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name          text    NOT NULL CHECK (length(name) BETWEEN 1 AND 80),
  price_naira   bigint  NOT NULL CHECK (price_naira > 0),
  available     boolean NOT NULL DEFAULT true,
  special       boolean NOT NULL DEFAULT false,
  portions_left integer NOT NULL DEFAULT 0 CHECK (portions_left >= 0),
  created_at    timestamptz NOT NULL DEFAULT now()
);
```

`migrations/0002_create_orders.sql`:

```sql
CREATE TABLE orders (
  id          bigint  GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  dish_id     bigint  NOT NULL REFERENCES dishes (id),
  quantity    integer NOT NULL CHECK (quantity BETWEEN 1 AND 20),
  total_naira bigint  NOT NULL CHECK (total_naira > 0),
  status      text    NOT NULL DEFAULT 'pending'
              CHECK (status IN ('pending', 'ready', 'collected')),
  created_at  timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX orders_dish_id_idx ON orders (dish_id);
```

The same two tables as the [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|net/http]] and Express versions, so the same database could serve all three. A few choices worth seeing:

1. **`GENERATED ALWAYS AS IDENTITY`** makes Postgres choose each new `id`, counting up. No more `next_id` and mutex.
2. **`CHECK` constraints** repeat Mama's rules in the database itself: a price above 0, no negative portions, only three statuses. If a bug in our Rust ever tries to break them, Postgres refuses. The database is the last line of defence, and the only one that holds for every program that ever touches it.
3. **`REFERENCES dishes (id)`** is a **foreign key**: an order can't point at a dish that doesn't exist, and a dish with orders can't be deleted (step 6 turns that into a proper answer).
4. **`timestamptz`** stores a moment in time with the time zone handled properly. Always use it, not `timestamp`.
5. **The index on `dish_id`** makes "orders for this dish" fast. Postgres doesn't create indexes for foreign keys by itself.
6. **`bigint` for ids and money, `integer` for counts.** In Rust, `bigint` is `i64` and `integer` is `i32`. Postgres has no unsigned numbers, so the `u64` ids from earlier lessons become `i64`.

Run them:

```bash
sqlx migrate run
```

```text
Applied 1/migrate create dishes (5.368933ms)
Applied 2/migrate create orders (5.821026ms)
```

`sqlx migrate run` reads `DATABASE_URL` from `.env`, runs every migration that hasn't run yet, in order, and records each one in a table of its own, `_sqlx_migrations`. Run it again and it does nothing: they've all run.

**Never edit a migration after it has run anywhere.** sqlx stores a checksum of each file, and refuses to start if one has changed. To change a table, write a new migration (`0003_...sql`) that alters it.

Mama's starting dishes go in a separate file, `seed.sql`, because sample data isn't structure, and production should never get it:

```sql
-- Mama's starting menu. Run once, by hand: psql "$DATABASE_URL" -f seed.sql
INSERT INTO dishes (name, price_naira, available, special, portions_left) VALUES
  ('Jollof rice',           1500, true,  true,  40),
  ('Beans and plantain',    1200, true,  false, 25),
  ('Egusi and pounded yam', 2500, false, false, 0);
```

**Next:** [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2: The Pool and a Real Repository]].

## About this lesson
<!-- bite: 4c1ba5b4-8b01-4960-ad96-326f529f8227 -->

Part 1 of 3 of the old lesson *Data with PostgreSQL*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3: The Last Plate]] until it is brought to the standard.
