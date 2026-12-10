---
id: 48e7bf25-c673-4ae2-9b19-b29da607abe2
---

# Data with PostgreSQL 1: Tables and Migrations

Mama Put API answers properly now, but everything lives in arrays that vanish on every restart. So where should the menu and orders really live, and how do we build their tables the same way on every computer? In PostgreSQL, with migrations.

## Before you start
<!-- bite: 6fae7de0-4a0a-43dc-9c6f-a7bf45d87bec -->

You should have the app from [[backend/frameworks/express/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]]: one response shape, `AppError`, and services that throw. You should have Docker and the `postgres:17` image from [[backend/frameworks/express/01-getting-set-up/001-installing-and-setting-up-express|Installing and Setting Up Express]].

You should be able to read a simple SQL statement like `SELECT * FROM dishes WHERE id = 1`. If SQL is new, read the first lessons of [[databases/index|Databases]] alongside this one.

After this lesson you will be able to:

1. Start Postgres in a container and keep its password out of the code.
2. Write tables as numbered migrations, with constraints the database itself enforces.
3. Run each migration exactly once on each database, with a small runner you wrote.

## What a database is
<!-- bite: 8dd871a1-0a40-49a4-afd5-6519b55023d5 -->

**A database is a program that stores your app's data safely on disk, so it survives restarts, and lets many requests read and change it at once without stepping on each other.** PostgreSQL (often just "Postgres") is one of the most trusted databases there is. Banks, governments and most of the startups you've heard of run on it.

This is part 1 of 3 on moving Mama Put API into Postgres. Here we start the database and build its tables. Part 2 connects the app and writes a real repository; part 3 solves the last-plate race with a transaction.

## Where we stopped
<!-- bite: f07031d1-b033-457b-9439-78df63357b8a -->

Errors and Structured Responses 2 ended with three problems:

1. **Everything vanishes on restart.** The arrays live in memory. Mama's new ofada rice, every customer's order: gone.
2. **Only one copy of the app can run.** If we ran two copies of the app to handle more customers, each would have its own arrays and they'd disagree.
3. **The last plate problem.** Mama only cooks so much. Two customers order the last plate of jollof at the same moment. Both requests check "is there jollof?", both see "yes", both orders go through. One customer pays for food that doesn't exist.

A database solves all three. And because we built the repositories as async factories in Structuring an Express App and Wiring Dependencies, the rest of the app barely notices the change.

## Think of it like this
<!-- bite: 962466e6-9763-4f44-8abe-cb803c952a8d -->

Up to now, Mama has been keeping her orders in her head. It works until she sleeps (restart), or until her sister helps at a second stand (two copies) and neither knows what the other sold.

So Mama gets a big notebook that stays at the shop: the database. Everyone writes in it, everyone reads from it. And she adds a rule for the last plate: you don't just *look* in the pot and then serve. You take the plate out of the pot and write the order down **in one movement**, and nobody else can touch that pot while you're doing it.

**Where the picture stops working.** A notebook can only be used by one person at a time. Postgres lets thousands of requests read and write at once, and only makes them wait when they touch the *same* row at the same moment.

## Terms used in this lesson
<!-- bite: c96ac88f-810f-4a5d-a057-e312a6096c78 -->

1. **Table**: This is a set of rows that all have the same columns, like a spreadsheet tab. We'll have a `dishes` table and an `orders` table.
2. **Migration**: This is a file that changes the database's structure: create a table, add a column. Migrations are numbered and run in order, and each runs exactly once on each database. They're how your laptop, your test database and production all end up with the same tables.
3. **Constraint**: This is a rule the database itself enforces, like "price must be positive" or "an order's dish must exist". It's the last line of defence if a bug gets past your code.

## Step 1: start Postgres
<!-- bite: 5810ded9-4637-4ca3-abce-5796937c71eb -->

```bash
docker run --name mama-put-db -d \
  -e POSTGRES_PASSWORD=mamaput -e POSTGRES_DB=mama_put \
  -p 5432:5432 postgres:17
```

(With Podman, write `podman` instead of `docker`; everything else is the same.) That starts Postgres in the background, with a database called `mama_put`, listening on port 5432. In [[backend/frameworks/express/08-production/086-production-config-and-docker-3|Production Config and Docker 3]] the whole system starts with one Docker Compose command. For now, one container is enough.

Install the Postgres client library for Node, and its types:

```bash
npm install pg
npm install --save-dev @types/pg
```

## Step 2: keep the password out of the code
<!-- bite: 95a65b1e-5945-41c9-9087-b4e038f4873f -->

The app needs to know where the database is. That's a **connection string**, and it has a password in it, so it must never be written in the code or committed to git.

Create `.env` in the project root:

```text
DATABASE_URL=postgres://postgres:mamaput@localhost:5432/mama_put
STAFF_KEY=jollof123
```

Add `.env` to `.gitignore`. Then create `.env.example`, which *is* committed, so teammates know what to fill in:

```text
DATABASE_URL=postgres://user:password@localhost:5432/mama_put
STAFF_KEY=change-me
```

Node can read `.env` files itself. Update the scripts in `package.json`:

```json
"scripts": {
  "dev": "node --env-file=.env --watch src/server.ts",
  "migrate": "node --env-file=.env src/db/migrate.ts",
  "seed": "node --env-file=.env src/db/seed.ts",
  "check": "tsc --noEmit"
}
```

`--env-file=.env` loads the file into `process.env` before your code runs, so `process.env.DATABASE_URL` holds the string. In [[backend/frameworks/express/08-production/084-production-config-and-docker-1|Production Config and Docker 1]] we check every setting properly when the app starts.

## Step 3: the tables, as migrations
<!-- bite: 0d3cd574-d14f-462f-ba4a-afbade31bfca -->

Make a `migrations/` folder in the project root (not in `src/`, because it's SQL, not app code).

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

1. **`GENERATED ALWAYS AS IDENTITY`**: Postgres picks the next `id` itself: 1, 2, 3. No more `nextId++`, and no two orders can ever get the same id, even from two copies of the app.
2. **`portions_left`** is new. It's the pot: how many plates Mama has left. It can never go below zero, because of the `CHECK`.
3. **The `CHECK`s repeat some rules from our zod schemas and services.** That's on purpose. Zod gives the client a nice message. The database is the guard of last resort: if a bug ever skips the service, the database still refuses a negative price.
4. **`REFERENCES dishes (id)`** is a **foreign key**: an order can't point at a dish that doesn't exist, and a dish with orders can't be deleted out from under them.
5. **Names are `snake_case`** in the database (`price_naira`) and `camelCase` in TypeScript (`priceNaira`). That's normal. The repository translates between them.

## Step 4: a small migration runner
<!-- bite: 9b72dae2-dad6-4bca-b4a7-f0b9ce2c527b -->

Tools like `node-pg-migrate`, Prisma Migrate and drizzle-kit run migrations for you, and in a big project you'd use one. But a runner is only about 30 lines, and writing one shows you exactly what those tools do.

`src/db/migrate.ts`:

```ts
import { readdir, readFile } from "node:fs/promises";
import pg from "pg";

const pool = new pg.Pool({ connectionString: process.env.DATABASE_URL });
const folder = new URL("../../migrations/", import.meta.url);

await pool.query(`
  CREATE TABLE IF NOT EXISTS schema_migrations (
    name       text PRIMARY KEY,
    applied_at timestamptz NOT NULL DEFAULT now()
  )`);

const applied = new Set(
  (await pool.query("SELECT name FROM schema_migrations")).rows.map((row) => row.name),
);
const files = (await readdir(folder)).filter((f) => f.endsWith(".sql")).sort();

for (const file of files) {
  if (applied.has(file)) continue;
  const sql = await readFile(new URL(file, folder), "utf8");
  const client = await pool.connect();
  try {
    await client.query("BEGIN");
    await client.query(sql);
    await client.query("INSERT INTO schema_migrations (name) VALUES ($1)", [file]);
    await client.query("COMMIT");
    console.log(`applied ${file}`);
  } catch (err) {
    await client.query("ROLLBACK");
    throw err;
  } finally {
    client.release();
  }
}

await pool.end();
```

1. It keeps a table, `schema_migrations`, listing every file already applied.
2. It reads the `.sql` files in name order. That's why they start with `001_`, `002_`.
3. Each new file runs **inside a transaction**, together with recording its name. If the SQL fails halfway, both are undone, so a migration is never "half applied".

```bash
npm run migrate
# applied 001_create_dishes.sql
# applied 002_create_orders.sql

npm run migrate
# (nothing: both already applied)
```

Run it twice and predict the second output before you look. The golden rule: **never edit a migration that has already run anywhere else.** To change a table, write `003_...`. Editing `001` would leave your database and your teammate's different, with no record of why.

The seed script puts Mama's starting menu in, so you have something to look at. `src/db/seed.ts`:

```ts
import pg from "pg";

const pool = new pg.Pool({ connectionString: process.env.DATABASE_URL });
const { rows } = await pool.query("SELECT count(*)::int AS n FROM dishes");
if (rows[0].n === 0) {
  await pool.query(`
    INSERT INTO dishes (name, price_naira, available, portions_left) VALUES
      ('Jollof rice', 1500, true, 40),
      ('Beans and plantain', 1200, true, 25),
      ('Pounded yam and egusi', 2500, false, 0)`);
  console.log("seeded the menu");
}
await pool.end();
```

```bash
npm run seed
```

## Seeing the migration runner
<!-- bite: ece1515a-d41b-4361-b630-98d19b08bb7d -->

Here is what the runner does on a database that already has `001` and `002`, when you add `003`.

![The migration runner lists migrations/ in order, skips 001 and 002 because schema_migrations records them, runs 003 inside a transaction and records it, and a second run does nothing](../../../images/ex-migrations.svg)

## The TypeScript in this lesson
<!-- bite: c3b7e96b-ab26-48e2-b6fa-b511c09de320 -->

1. **`import type pg from "pg"` and `import pg from "pg"`**: In the repositories we only need pg's *types* (`pg.Pool`, `pg.PoolClient`), so `import type` is enough. In `pool.ts` and `migrate.ts` we actually create a pool with `new pg.Pool(...)`, so we need the real import.
2. **`await` at the top of a file (`migrate.ts`)**: In a module (`"type": "module"`), you can use `await` outside any function. The script simply waits at that line. This is called **top-level await**, and it's perfect for small scripts.
3. **`new URL("../../migrations/", import.meta.url)`**: `import.meta.url` is the address of the current file. Building a `URL` from it finds the `migrations` folder relative to *this file*, whatever folder you ran the command from.
4. **`new Set(...)` and `applied.has(file)`**: A `Set` is a collection with no duplicates and a fast "is this in it?" check.

## Your project so far
<!-- bite: f14aef43-0b06-4c99-a6dd-159ed180e5fe -->

```text
mama-put-api/
├── .env                          ← NEW: DATABASE_URL, STAFF_KEY (never committed)
├── .env.example                  ← NEW: the same settings with fake values (committed)
├── .gitignore                    ← node_modules/ and .env
├── package.json                  ← pg added; dev, migrate, seed, check scripts with --env-file
├── migrations/
│   ├── 001_create_dishes.sql     ← NEW: the dishes table, with portions_left and CHECKs
│   └── 002_create_orders.sql     ← NEW: the orders table, with a foreign key to dishes
└── src/
    ├── db/
    │   ├── migrate.ts            ← NEW: the migration runner (npm run migrate)
    │   └── seed.ts               ← NEW: Mama's starting menu (npm run seed)
    └── server.ts, app.ts, menu/, orders/, shared/   (unchanged: the app still uses arrays)
```

The tables exist and hold Mama's menu, but the app doesn't read them yet. Part 2 connects it.

## Common mistakes
<!-- bite: 0d79f39d-f733-4ed7-bfaf-4f99a352f60c -->

1. **Editing an old migration.** Write a new one.
2. **Committing `.env`.** Passwords in git stay in git history forever, even after you delete the file. If it happens, change the password.

## Check your understanding
<!-- bite: 442ed07b-3fcb-475d-a196-4cd3c5140621 -->

Try each one before you open the answer.

1. <!-- q: mcq id="e727687d" -->
   A migrations folder has `001`, `002` and `003`. The `schema_migrations` table records `001` and `002`. What does `npm run migrate` do?

   - [x] Runs only 003, then records it
   - [ ] Runs all three again
   - [ ] Runs nothing, because 001 already exists
   - [ ] Deletes the tables and runs all three

   <details><summary>Answer</summary>

   Only `003` is new, so only `003` runs, and the runner records it. Run it again and nothing happens.

   </details>

2. <!-- q: open id="a068aa92" -->
   A teammate wants to add a `description` column. They edit `001_create_dishes.sql` instead of writing a new migration. What goes wrong?

   <details><summary>Answer</summary>

   `001` has already run on everyone's database, so the runner skips it: nobody gets the new column, and databases quietly differ with no record of why. Write `003_...` instead.

   </details>

3. <!-- q: mcq id="27b894d3" -->
   `price_naira` has `CHECK (price_naira > 0)`, and zod also refuses a price of 0. Why keep both?

   - [x] Zod gives a clear message; the CHECK still holds if a bug skips the service
   - [ ] The CHECK is faster than zod
   - [ ] Zod can't check numbers
   - [ ] Postgres needs a CHECK before it accepts an INSERT

   <details><summary>Answer</summary>

   Zod gives the client a clear 400. The `CHECK` is the last guard: if a bug or a script ever skips the service, the database still refuses a bad price.

   </details>

4. <!-- q: gap id="75d4508e" answers="example" -->
   `.env` holds the database password, so it goes in `.gitignore`. The file that *is* committed, with fake values, so teammates know what to fill in, is called `.env.___`.

   <details><summary>Answer</summary>

   `.env.example`.

   </details>

5. <!-- q: exact id="fbf1311d" answer="0" accept="none|zero" -->
   `orders.dish_id` is `REFERENCES dishes (id)`. Dish 3 has two orders. Someone runs `DELETE FROM dishes WHERE id = 3`. How many rows does it delete?

   <details><summary>Answer</summary>

   0. The foreign key refuses to delete a dish that orders still point at, so the statement fails and nothing is removed.

   </details>

## Practice
<!-- bite: 30ed2e28-6f89-4d31-b630-7652f6640ae0 -->

1. Write `migrations/003_add_dish_description.sql`, which adds an optional `description text` column of at most 300 characters (a `CHECK` on `length(description)`).
2. Run `npm run migrate` twice, predicting the output before each run.
3. In `psql` (`docker exec -it mama-put-db psql -U postgres -d mama_put`), run `\d dishes` and find your column.

**Done when** the first run applies only `003`, the second run applies nothing, and `\d dishes` shows `description`.

## Before moving on
<!-- bite: faf44f08-7f33-4974-8177-cf07a31ed207 -->

Postgres is running, its tables are built from migrations, and Mama's menu is seeded. The password stays out of git.

But the app still reads its arrays. Nothing in `src/menu/` knows the database exists.

**Next:** [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2: The Pool and a Real Repository]]. The app gets a connection pool, the menu repository moves onto Postgres, and we see why placeholders make SQL injection impossible.

## Related
<!-- bite: 13180f11-5925-4fe0-b141-821853fec584 -->

- [[backend/05-database-internals/13-migrations-on-a-live-table/index|Migrations on a Live Table]]: what changes when the table is big and busy
- [[databases/index|Databases]]: how Postgres works inside
- [[backend/frameworks/express/02-the-core-backend/010-errors-2|Previous: Errors and Structured Responses 2]]

## About this lesson
<!-- bite: 0389e37c-4845-4470-8a44-201e47b0467f -->

**Level:** Intermediate. Lesson 11, part 1 of 3 on PostgreSQL, in [[backend/frameworks/express/index|Express]]. Covers running Postgres in a container, `.env` files with `node --env-file`, migrations with constraints and a foreign key, a small migration runner, and a seed script. Written against `pg` 8 and PostgreSQL 17. Split from the single "Data with PostgreSQL" lesson on 2026-12-09.

