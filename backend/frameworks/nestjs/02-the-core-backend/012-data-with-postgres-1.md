---
id: fb510504-794b-458d-82ae-07b933c49926
---

# Data with PostgreSQL 1: Tables and Migrations

Mama Put API answers properly now, but everything lives in memory that vanishes on every restart. So where should the menu and orders really live, and how do we build their tables the same way on every computer? In PostgreSQL, with migrations.

## Before you start
<!-- bite: 4bdfa692-26db-4f6f-a462-419b8073cc61 -->

You should have the app from [[backend/frameworks/nestjs/02-the-core-backend/011-exception-filters|Exception Filters]]: one error shape, thrown from services. You should have the project and `.env` file from [[backend/frameworks/nestjs/01-getting-set-up/001-project-setup|Project Setup]], with `@nestjs/config` installed.

You should be able to read a simple SQL statement like `SELECT * FROM dishes WHERE id = 1`. If SQL is new, read the first lessons of [[databases/index|Databases]] alongside this one.

After this lesson you will be able to:

1. Start Postgres in a container and keep its password out of the code.
2. Write tables as numbered migrations, with constraints the database itself enforces.
3. Run each migration exactly once on each database, with a small runner you wrote.

## What a database is
<!-- bite: cf24d18a-930b-4556-afcf-6542cef9566d -->

**A database is a program that stores your app's data safely on disk, so it survives restarts, and lets many requests read and change it at once without stepping on each other.** PostgreSQL (often just "Postgres") is one of the most trusted databases there is. Banks, governments and most of the startups you've heard of run on it.

This is part 1 of 3 on moving Mama Put API into Postgres. Here we start the database and build its tables. Part 2 connects the app and writes a real repository; part 3 solves the last-plate race with a transaction.

## Where we stopped
<!-- bite: 7b3fa1bf-d284-4dd2-97aa-086344e13233 -->

Exception Filters ended with the app answering nicely, and three problems hiding underneath:

1. **Everything vanishes on restart.** The data lives in memory. Mama's new ofada rice, every customer's order: gone.
2. **Only one copy of the app can run.** If we ran two copies of the app to handle more customers, each would have its own memory and they'd disagree.
3. **The last plate problem.** Mama only cooks so much. Two customers order the last plate of jollof at the same moment. Both requests check "is there jollof?", both see "yes", both orders go through. One customer pays for food that doesn't exist.

A database solves all three. And because the menu and orders features will talk to the database through repositories — the storekeeper layer from [[backend/frameworks/nestjs/02-the-core-backend/006-folder-structure-and-modules|Folder Structure and Modules]] and [[backend/frameworks/nestjs/02-the-core-backend/007-services|Services]] — the rest of the app barely notices the change.

## Think of it like this
<!-- bite: f3dae902-daaf-4cbf-8434-88a71307d5e0 -->

Up to now, Mama has been keeping her orders in her head. It works until she sleeps (restart), or until her sister helps at a second stand (two copies) and neither knows what the other sold.

So Mama gets a big notebook that stays at the shop: the database. Everyone writes in it, everyone reads from it. And she adds a rule for the last plate: you don't just *look* in the pot and then serve. You take the plate out of the pot and write the order down **in one movement**, and nobody else can touch that pot while you're doing it.

**Where the picture stops working.** A notebook can only be used by one person at a time. Postgres lets thousands of requests read and write at once, and only makes them wait when they touch the *same* row at the same moment.

## Terms used in this lesson
<!-- bite: 0fec8cd8-de06-4cdb-ac16-bc84fe7928ab -->

1. **Table**: This is a set of rows that all have the same columns, like a spreadsheet tab. We'll have a `dishes` table and an `orders` table.
2. **Migration**: This is a file that changes the database's structure: create a table, add a column. Migrations are numbered and run in order, and each runs exactly once on each database. They're how your laptop, your test database and production all end up with the same tables.
3. **Constraint**: This is a rule the database itself enforces, like "price must be positive" or "an order's dish must exist". It's the last line of defence if a bug gets past your code.

## Step 1: start Postgres
<!-- bite: eec06b2d-d335-4af7-9fc6-5ca6d0487cd9 -->

If Docker is not installed yet, install it first (Docker Desktop on macOS and Windows, Docker Engine on Linux — see the [[backend/frameworks/express/01-getting-set-up/001-installing-and-setting-up-express|Express setup lesson]] for the same check). Then:

```bash
docker run --name mama-put-db -d \
  -e POSTGRES_PASSWORD=mamaput -e POSTGRES_DB=mama_put \
  -p 5432:5432 postgres:17
```

(With Podman, write `podman` instead of `docker`; everything else is the same.) That starts Postgres in the background, with a database called `mama_put`, listening on port 5432. In the production lessons the whole system starts with one Docker Compose command. For now, one container is enough.

Install the Postgres client library for Node, and its types:

```bash
npm install pg
npm install --save-dev @types/pg
```

## Step 2: keep the password out of the code
<!-- bite: e3f0c510-dc6b-4f7b-9166-4b361ed8a733 -->

The app needs to know where the database is. That's a **connection string**, and it has a password in it, so it must never be written in the code or committed to git.

Project Setup already created `.env`. Update its database line to this container:

```text
DATABASE_URL=postgresql://postgres:mamaput@localhost:5432/mama_put
```

Make sure `.env` is in `.gitignore`. Then create `.env.example`, which *is* committed, so teammates know what to fill in:

```text
DATABASE_URL=postgresql://user:password@localhost:5432/mama_put
```

The running Nest app reads `.env` through `@nestjs/config` (`ConfigModule.forRoot()` in `AppModule` — add that one line if Project Setup left it out). The migration and seed scripts in the next steps are *not* Nest providers, so Nest never starts for them; they load `.env` themselves with `dotenv`, which `@nestjs/config` already depends on.

Add the database scripts to `package.json`. Nest's starter already carries `ts-node` in its dev dependencies; if yours doesn't, add it with `npm install --save-dev ts-node`:

```json
"scripts": {
  "start:dev": "nest start --watch",
  "migrate": "ts-node --transpile-only src/shared/database/migrate.ts",
  "seed": "ts-node --transpile-only src/shared/database/seed.ts",
  "check": "tsc --noEmit"
}
```

Keep the starter's own scripts (`start`, `start:dev`, `build`, `test`) beside these. `tsc --noEmit` is our type check: it compiles nothing, it only tells us if the TypeScript is wrong.

## Step 3: the tables, as migrations
<!-- bite: 0f4e3cb9-b9db-4589-a801-b78fe91f3f18 -->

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
3. **The `CHECK`s repeat some rules from our DTOs and services.** That's on purpose. The DTO gives the client a nice message. The database is the guard of last resort: if a bug ever skips the service, the database still refuses a negative price.
4. **`REFERENCES dishes (id)`** is a **foreign key**: an order can't point at a dish that doesn't exist, and a dish with orders can't be deleted out from under them.
5. **Names are `snake_case`** in the database (`price_naira`) and `camelCase` in TypeScript (`priceNaira`). That's normal. The repository translates between them.

## Step 4: a small migration runner
<!-- bite: 43c7cef7-543f-4abb-b1a1-f6b48e715a2b -->

Tools like `node-pg-migrate`, Prisma Migrate and drizzle-kit run migrations for you, and in a big project you'd use one. But a runner is only about 30 lines, and writing one shows you exactly what those tools do.

`src/shared/database/migrate.ts` — in `shared/`, beside the database module part 2 will add, because it is infrastructure, not a feature:

```ts
import "dotenv/config";
import { readdir, readFile } from "node:fs/promises";
import * as path from "node:path";
import pg from "pg";

async function main() {
  const pool = new pg.Pool({ connectionString: process.env.DATABASE_URL });
  const folder = path.join(__dirname, "..", "..", "..", "migrations");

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
    const sql = await readFile(path.join(folder, file), "utf8");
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
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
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

The seed script puts Mama's starting menu in, so you have something to look at. `src/shared/database/seed.ts`:

```ts
import "dotenv/config";
import pg from "pg";

async function main() {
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
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
```

```bash
npm run seed
```

## Seeing the migration runner
<!-- bite: feb169a9-3d50-402d-8f4b-a6eaeb6eb067 -->

Here is what the runner does on a database that already has `001` and `002`, when you add `003`.

![The migration runner lists migrations/ in order, skips 001 and 002 because schema_migrations records them, runs 003 inside a transaction and records it, and a second run does nothing](../../../images/ns-migrations.svg)

## The NestJS and TypeScript in this lesson
<!-- bite: d596c7da-9cfa-4ec5-b6ea-1cfbbdd48ad1 -->

1. **`async function main() { ... }` and `main().catch(...)`**: Nest's starter compiles to CommonJS, and CommonJS modules cannot use top-level `await`. So a standalone script wraps its work in `main()` and handles rejection itself — logging the error and exiting with code 1, so CI and `npm run` can tell it failed.
2. **`import "dotenv/config"`**: a side-effect import. It runs dotenv's setup, which reads `.env` into `process.env`, before the rest of the file. The Nest app does not need this line — `ConfigModule` loads `.env` for it — but a script that runs with no Nest app at all does.
3. **`path.join(__dirname, "..", "..", "..", "migrations")`**: `__dirname` is the folder of the *running file* (in ts-node, `src/shared/database/`). Three folders up is the project root, where `migrations/` lives. That is why run these scripts from the project root, as `npm run` does.
4. **`new Set(...)` and `applied.has(file)`**: A `Set` is a collection with no duplicates and a fast "is this in it?" check.

## Your project so far
<!-- bite: bfaf7a30-da8c-41ef-848d-cfc79bd0c6d3 -->

```text
mama-put-api/
├── .env                          ← DATABASE_URL points at the mama_put container (never committed)
├── .env.example                  ← the same settings with fake values (committed)
├── .gitignore                    ← node_modules/, .env, dist/
├── package.json                  ← pg added; migrate, seed and check scripts added to the starter's
├── migrations/
│   ├── 001_create_dishes.sql     ← NEW: the dishes table, with portions_left and CHECKs
│   └── 002_create_orders.sql     ← NEW: the orders table, with a foreign key to dishes
└── src/
    ├── main.ts, app.module.ts    (unchanged: the app does not read the database yet)
    ├── modules/                  (unchanged)
    ├── shared/
    │   └── database/
    │       ├── migrate.ts        ← NEW: the migration runner (npm run migrate)
    │       └── seed.ts           ← NEW: Mama's starting menu (npm run seed)
    └── common/ · config/ · workers/   (unchanged)
```

The tables exist and hold Mama's menu, but the app doesn't read them yet. Part 2 connects it.

## Common mistakes
<!-- bite: ce785f37-319e-4a64-ada9-085720d544a6 -->

1. **Editing an old migration.** Write a new one.
2. **Committing `.env`.** Passwords in git stay in git history forever, even after you delete the file. If it happens, change the password.

## Check your understanding
<!-- bite: acf8e01a-ed6c-405d-b96e-02bb1ebba709 -->

Try each one before you open the answer.

1. <!-- q: mcq id="5b62ad81" -->
   A migrations folder has `001`, `002` and `003`. The `schema_migrations` table records `001` and `002`. What does `npm run migrate` do?

   - [x] Runs only 003, then records it
   - [ ] Runs all three again
   - [ ] Runs nothing, because 001 already exists
   - [ ] Deletes the tables and runs all three

   <details><summary>Answer</summary>

   Only `003` is new, so only `003` runs, and the runner records it. Run it again and nothing happens.

   </details>

2. <!-- q: open id="c7d29243" -->
   A teammate wants to add a `description` column. They edit `001_create_dishes.sql` instead of writing a new migration. What goes wrong?

   <details><summary>Answer</summary>

   `001` has already run on everyone's database, so the runner skips it: nobody gets the new column, and databases quietly differ with no record of why. Write `003_...` instead.

   </details>

3. <!-- q: mcq id="3c4e4692" -->
   `price_naira` has `CHECK (price_naira > 0)`, and the DTO also refuses a price of 0. Why keep both?

   - [x] The DTO gives a clear message; the `CHECK` still holds if a bug skips the service
   - [ ] The `CHECK` is faster than the DTO
   - [ ] DTOs can't check numbers
   - [ ] Postgres needs a `CHECK` before it accepts an INSERT

   <details><summary>Answer</summary>

   The DTO gives the client a clear 400. The `CHECK` is the last guard: if a bug or a script ever skips the service, the database still refuses a bad price.

   </details>

4. <!-- q: gap id="754896e4" answers="example" -->
   `.env` holds the database password, so it goes in `.gitignore`. The file that *is* committed, with fake values, so teammates know what to fill in, is called `.env.___`.

   <details><summary>Answer</summary>

   `.env.example`.

   </details>

5. <!-- q: exact id="103f4dc2" answer="0" accept="none|zero" -->
   `orders.dish_id` is `REFERENCES dishes (id)`. Dish 3 has two orders. Someone runs `DELETE FROM dishes WHERE id = 3`. How many rows does it delete?

   <details><summary>Answer</summary>

   0. The foreign key refuses to delete a dish that orders still point at, so the statement fails and nothing is removed.

   </details>

## Practice
<!-- bite: ffc38d42-7fa9-4d2c-8d4b-4dbe323b24f7 -->

1. Write `migrations/003_add_dish_description.sql`, which adds an optional `description text` column of at most 300 characters (a `CHECK` on `length(description)`).
2. Run `npm run migrate` twice, predicting the output before each run.
3. In `psql` (`docker exec -it mama-put-db psql -U postgres -d mama_put`), run `\d dishes` and find your column.

**Done when** the first run applies only `003`, the second run applies nothing, and `\d dishes` shows `description`.

## Before moving on
<!-- bite: 9132f599-c6fb-48cd-8ab5-c989f8d6ab10 -->

Postgres is running, its tables are built from migrations, and Mama's menu is seeded. The password stays out of git.

But the app still reads its memory. Nothing in `src/modules/` knows the database exists.

**Next:** [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|Data with PostgreSQL 2: The Pool and a Real Repository]]. The app gets a connection pool from Nest's container, the menu repository moves onto Postgres, and we see why placeholders make SQL injection impossible.

## Related
<!-- bite: 9eecec38-877c-478b-991d-cd253b870670 -->

- [[backend/05-database-internals/13-migrations-on-a-live-table/index|Migrations on a Live Table]]: what changes when the table is big and busy
- [[databases/index|Databases]]: how Postgres works inside
- [[backend/frameworks/nestjs/02-the-core-backend/011-exception-filters|Previous: Exception Filters]]

## About this lesson
<!-- bite: 378a885e-0044-41e5-98f8-34fb6166aeb8 -->

- **Not run yet:** written on 2026-12-12 without executing the code (the ts-node runner and seed commands are unverified against a Nest starter). Listed in labs/README.md, "Labs not run yet", with live checks in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`: follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line and those rows.

**Level:** Intermediate. Lesson 012, part 1 of 3 on PostgreSQL, in [[backend/frameworks/nestjs/index|NestJS]]. Covers running Postgres in a container, `.env` through `@nestjs/config` and dotenv for scripts, migrations with constraints and a foreign key, a small migration runner, and a seed script. Written against `pg` 8 and PostgreSQL 17.
