---
id: ad77293c-5635-4be7-9029-6aed2c57963f
---

# Data with PostgreSQL 1: Tables and Migrations

Everything still lives in memory: stop the server and the menu is gone, run two copies and each has its own. So how does Mama Put get tables that every copy shares, that survive a restart, and that every laptop and production build the same way?

## Before you start
<!-- bite: e7978d08-85c4-44d3-890e-948e04807a65 -->

You should have:

1. Finished [[backend/frameworks/axum/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]], so every error is a problem response and every success is `{"data": ...}`.
2. Docker or Podman installed, so you can run Postgres without installing it on your computer.
3. Written a `SELECT`, an `INSERT` and an `UPDATE` before. If you haven't, [[databases/index|Databases]] starts from zero.

After this lesson you will be able to:

1. Run Postgres 18 in a container, with its connection string in `.env` and out of git.
2. Write migrations as numbered SQL files, run them with sqlx's tool, and say why a file that has run is never edited.
3. Read the two tables — identity ids, `CHECK` constraints, a foreign key, an index — and run Mama's starting menu from a separate seed file.

The pool, the checked queries and the last plate are in parts 2 and 3.

## What a database is, here
<!-- bite: 087ec8ed-dcaf-45bc-9df8-b75107fb348f -->

**A database is where an app keeps its data so it survives restarts and is shared by every copy of the app, and PostgreSQL is the one most backends reach for first.** In Rust, the usual way to talk to it is **sqlx**: you write plain SQL, and sqlx checks every query against your real database **while the program compiles**. A misspelt column, a wrong type or a missing table is a compile error, not a 500 at lunchtime.

This is part 1 of 3 on data. Here we only make the tables: Postgres in a container, migrations, and seed data. [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] connects Rust to them, and part 3 takes the last plate safely.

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
2. **Migration**: This is a numbered file of SQL that changes the database's structure, like creating a table. Migrations run in order, once each, and are never edited after they've run anywhere.
3. **Foreign key**: This is a column that points at another table's key — `orders.dish_id` points at `dishes.id` — so an order can never name a dish that doesn't exist, and a dish with orders can't be deleted out from under them.
4. **Check constraint**: This is a rule written in the table itself, like `CHECK (price_naira > 0)`. Postgres refuses any row that breaks it, whoever is writing — your Rust, a seed file, or an admin at a prompt.
5. **Seed data**: This is sample rows loaded by hand once, in a file of its own. It is not structure, so it never goes in a migration — production must not get Mama's starting menu with the tables.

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

## Seeing the migrations
<!-- bite: f76904bd-3f49-4563-942c-3144aa673ee3 -->

Here is how the files, the runner and the seed fit together:

![Numbered migration files (0001 dishes, 0002 orders) run in order and are recorded in _sqlx_migrations with a checksum, so a second run does nothing and editing a file that has run makes sqlx refuse; seed.sql (40 + 25 + 0 portions) is run by hand once, never as a migration](../../../images/ax-migrations.svg)

## The SQL in this lesson
<!-- bite: 66f5afac-b436-45de-ae11-a88e9fefca67 -->

1. **`<number>_<what it does>.sql`**: sqlx's naming for a migration file, so running them in filename order is running them in the order you wrote them.
2. **`GENERATED ALWAYS AS IDENTITY`** on a `bigint`: Postgres chooses each new `id`, counting up. In Rust that's an `i64` — Postgres has no unsigned numbers, so earlier `u64` ids become `i64`.
3. **`CHECK (...)`**: Mama's rules repeated in the database — a price above 0, no negative portions, only three statuses. The database is the last line of defence, and the only one that holds for every program that touches it.
4. **`REFERENCES dishes (id)`**: a foreign key. An order can't point at a dish that doesn't exist, and a dish with orders can't be deleted (part 3 turns that into a proper answer).
5. **`timestamptz`**: a moment in time with the time zone handled properly. Always this, not `timestamp`.
6. **`CREATE INDEX orders_dish_id_idx ON orders (dish_id)`**: makes "orders for this dish" fast. Postgres doesn't create indexes for foreign keys by itself.
7. **`DEFAULT now()`** on `created_at`: the row stamps itself when it's written.

## Your project so far
<!-- bite: 87fb6201-1c91-42c1-836d-aa711d05a170 -->

```text
mama-put/
├── .env                   ← DATABASE_URL, STAFF_KEY (not in git)
├── .gitignore             ← /target, .env
├── Cargo.toml             ← + sqlx (runtime-tokio, postgres, macros, migrate), async-trait, dotenvy
├── migrations/
│   ├── 0001_create_dishes.sql
│   └── 0002_create_orders.sql
├── seed.sql               ← Mama's three starting dishes, run by hand
└── src/                   ← unchanged so far: still the memory stores
```

## Common mistakes
<!-- bite: 01cc9993-54f2-4543-a64d-10094ff2f890 -->

1. **Editing a migration that has run.** sqlx stores a checksum and refuses to start. Write a new migration (`0003_...sql`) that alters the table.
2. **Seed data in a migration.** Production gets Mama's sample jollof. Keep sample rows in `seed.sql`, run by hand.
3. **The connection string in code, or `.env` in git.** It holds a password. It lives in the environment, and `.env` is gitignored on your laptop only.
4. **Creating tables by typing into Postgres by hand.** Then every database ends up slightly different, and nobody knows how. Migrations in git, run everywhere in the same order.
5. **A `timestamp` where a moment belongs.** Use `timestamptz`, so the time zone is handled properly instead of assumed.

## Check your understanding
<!-- bite: 40a8ee3f-6047-452f-9f78-dc0763e90b39 -->

Try each one before you open the answer.

1. <!-- q: open id="464c706d" -->
   Why does `DATABASE_URL` live in `.env` (and the real environment in production) instead of in the code?

   <details><summary>Answer</summary>

   Because it holds a password, and it is different on your laptop, in CI and in production. In code it would be committed with the project; in `.env` it stays on your machine, gitignored, and production sets it through the environment instead.

   </details>

2. <!-- q: exact id="236b945b" answer="nothing" -->
   You run `sqlx migrate run` a second time, with no new files. What happens?

   <details><summary>Answer</summary>

   Nothing. Every migration is recorded in `_sqlx_migrations` once it has run, so the runner skips files that have already run and applies only what is new.

   </details>

3. <!-- q: open id="0423954e" -->
   The dishes table needs a new column, and `0001_create_dishes.sql` has already run on your laptop and in production. What do you do about `0001`, and why?

   <details><summary>Answer</summary>

   Leave `0001` exactly as it is, and write a new migration, `0003_...sql`, that adds the column. sqlx stores a checksum of each file that has run and refuses to start if one has changed — and two databases that ran different versions of `0001` would no longer be the same database.

   </details>

4. <!-- q: mcq id="4c009123" -->
   Which part of the `dishes` table stops a negative portion count, whoever writes the row?

   - [ ] The `portions_left` column default of 0
   - [x] `CHECK (portions_left >= 0)` on the column
   - [ ] The foreign key from `orders`
   - [ ] The `orders_dish_id_idx` index

   <details><summary>Answer</summary>

   The `CHECK` constraint. It is Mama's rule written in the table itself, so Postgres refuses any row with negative portions — from our Rust, from a seed file, or from anyone else writing to the table.

   </details>

5. <!-- q: open id="399ebb9f" -->
   Why is Mama's starting menu in `seed.sql`, run by hand, instead of inside `0001_create_dishes.sql`?

   <details><summary>Answer</summary>

   Because sample data is not structure. A migration runs on every database, including production, and production should never get Mama's three sample dishes. `seed.sql` is run once, by hand, where you want the samples.

   </details>

## Practice
<!-- bite: 8b40defb-1b12-45a2-89f6-62beafa60710 -->

1. Run `sqlx migrate run` twice and confirm the second run applies nothing. Then load `seed.sql` and check the three dishes and their portions (40, 25, 0) with `psql`.
2. Try to insert a dish with `price_naira` 0, and one with `portions_left` −1, straight into Postgres. Read both errors: which `CHECK` spoke, in each case?
3. Add a migration, `0003_dish_description.sql`, adding an optional `description text` column. Run it, then run it again. (Part 2's checked queries will want the new column before nothing notices — watch for that.)

**Done when** Postgres is running in a container, `.env` holds `DATABASE_URL` and is gitignored, migrations `0001` and `0002` have run and a second run does nothing, the seed dishes are in the table, and stopping and starting the container keeps them.

## Before moving on
<!-- bite: 82096982-ae64-43cb-8b32-5d5c561eac81 -->

The tables exist, and every database you make from here gets them the same way. But no Rust code talks to them yet: the app still runs on memory stores, and the store traits from [[backend/frameworks/axum/02-the-core-backend/006-state-and-dependency-injection|State and Dependency Injection]] are still synchronous. Next lesson connects them: a sized pool, async traits with `#[async_trait]`, and queries the compiler checks against these tables.

**Next:** [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2: The Pool and a Real Repository]]. The pool, and the menu store on Postgres with compiler-checked queries.

## Related
<!-- bite: c5cd6d24-809e-4738-8150-d06fdc556ebe -->

- [[backend/frameworks/axum/02-the-core-backend/010-errors-2|Previous: Errors and Structured Responses 2: One Error Handler]]
- [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|Next: Data with PostgreSQL 2: The Pool and a Real Repository]]
- [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|The same lesson in net/http]] — pgx, a migration runner by hand
- [[databases/index|Databases]] — SQL, indexes and transactions from zero

## About this lesson
<!-- bite: 4c1ba5b4-8b01-4960-ad96-326f529f8227 -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, picture, its own quiz and practice split from part 3, named lesson links) without running the code again.
- **Level:** Intermediate → Advanced. Lesson 11 of the [[backend/frameworks/axum/index|Axum]] subject. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8, sqlx 0.9 and PostgreSQL 18. Covers running Postgres in a container (or Podman, same command), `DATABASE_URL` in `.env` kept out of git, the two tables as migrations — identity `bigint` ids, `CHECK` constraints repeating Mama's rules in the database, a foreign key, `timestamptz`, and an index Postgres doesn't make for you — running them with `sqlx migrate run` and the `_sqlx_migrations` record that makes a second run a no-op and an edited file a refusal, and seed data kept out of migrations. The pool, checked queries and async traits are in [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]]; the last plate, transactions and database tests are in [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]].
- **Written:** split from the old lesson *Data with PostgreSQL* into 3 parts on 2026-12-10; this is part 1. Brought to the standard on 2026-12-12.
