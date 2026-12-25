---
id: 049e3b13-dfe7-4d01-8ae2-722aba3da645
---

# Optional 014c: Drizzle 1 — The Menu Repository

**Drizzle ORM is a schema-plus-query-builder pair: the schema is TypeScript objects describing tables, and queries are a fluent builder that mirrors SQL.**

## Before you start
<!-- bite: 6bcbd289-58a1-40c0-8ec7-9fb7a2d26b8d -->

You should have the finished project from [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] (this detour starts from the `pg` version — if you took the Prisma detour first, your server.ts will say `createPrismaMenuRepository` where step 5 says `createPgMenuRepository`; the swap is identical). [[backend/frameworks/express/02-the-core-backend/014-do-you-need-an-orm|Lesson 014]]'s spectrum helps but is not required.

After this lesson you will be able to:

1. Describe the existing tables as a Drizzle schema in TypeScript (`pgTable`), with ids already strings.
2. Run `drizzle-kit generate` and read the SQL it proposes — and say why you are not applying it to this database.
3. Implement `MenuRepository` with Drizzle's query builder, mapping the foreign-key error back to your 409.
4. Swap the repository in `server.ts` and check the menu behaves exactly as before, query log included.

## What Drizzle is, in this lesson
<!-- bite: 1b0bf23b-dbda-4ac0-9660-b518f5df1977 -->

Prisma put a generated client between you and the SQL; Drizzle refuses that distance. This lesson builds the Drizzle menu repository. A query reads like the SQL it sends (`db.select().from(dishes).where(...)`), and `drizzle-kit` is its companion CLI, generating migration SQL files from schema changes. There is no generated client and no separate schema language to learn — the schema *is* code in your project, type-checked like any other. Its relational API (asking for an order "with" its dish) is an optional layer on top, which 014d visits after the hand-written joins.

## Where we stopped
<!-- bite: b41d1234-364b-4c93-8edd-cced81aa6df2 -->

Same place as the Prisma detour started: `pg.Pool`, hand-written repositories, tables from your migrations 001/002 with their `CHECK`s. Everything Drizzle needs already exists except the descriptions.

## Terms used in this lesson
<!-- bite: dab96614-b40a-4faf-a653-1d8e47612d1c -->

1. **Schema (Drizzle sense)**: This is a TypeScript object — calls like `pgTable("dishes", {...})` — describing your tables: column names, types, which columns are keys and references. It lives in `src/db/schema.ts` and is the thing drizzle-kit reads.
2. **Query builder**: This is the fluent API (`select`, `insert`, `update`, `delete`, `where`, `returning`) that assembles SQL from typed pieces. You still choose every query; Drizzle checks column names against the schema as you write.
3. **Migration (drizzle-kit sense)**: This is a `.sql` file `drizzle-kit generate` writes by diffing your schema against the last snapshot. You read it, then `drizzle-kit migrate` applies the files in order. Generation and applying are separate steps — on purpose.
4. **`mode: "string"`**: This is Drizzle's bigint option that hands ids back as strings instead of `BigInt` — matching Mama Put's `Dish.id: string` directly, no conversion.

## Step 1: install
<!-- bite: e3d9de40-a0cc-4d96-ab3e-2fdd2720d639 -->

```bash
npm i drizzle-orm
npm i -D drizzle-kit
```

The runtime is one package driving your existing `pg` pool (`drizzle-orm/node-postgres`); drizzle-kit is the dev-time CLI for migrations.

## Step 2: the schema, in TypeScript
<!-- bite: 04081697-8a0d-401e-a5d8-7d62fd85f511 -->

`src/db/schema.ts`:

```ts
import { bigint, boolean, integer, pgTable, text, timestamp } from "drizzle-orm/pg-core";

export const dishes = pgTable("dishes", {
  id: bigint("id", { mode: "string" }).primaryKey().generatedByDefaultAsIdentity(),
  name: text("name").notNull(),
  priceNaira: integer("price_naira").notNull(),
  available: boolean("available").notNull().default(true),
  portionsLeft: integer("portions_left").notNull().default(0),
  createdAt: timestamp("created_at", { withTimezone: true }).notNull().defaultNow(),
});

export const orders = pgTable("orders", {
  id: bigint("id", { mode: "string" }).primaryKey().generatedByDefaultAsIdentity(),
  dishId: bigint("dish_id", { mode: "string" }).notNull().references(() => dishes.id),
  quantity: integer("quantity").notNull(),
  totalNaira: integer("total_naira").notNull(),
  status: text("status").notNull().default("pending"),
  createdAt: timestamp("created_at", { withTimezone: true }).notNull().defaultNow(),
});
```

Hold it against migrations 001/002 and Prisma's `schema.prisma` from 014a:

1. **Ids need no mapping.** `mode: "string"` means Drizzle returns `"1"`, exactly our `Dish.id`. (Prisma's `BigInt` needed `toString()` at the boundary; here the boundary is thinner.)
2. **Defaults you write are Drizzle's echo of the database defaults** — `default(true)`, `defaultNow()`. The database still owns them; the schema describes them so the builder knows what you may omit on insert.
3. **The `CHECK`s are not restated.** Like Prisma's schema, a `pgTable` describes columns, keys and references. Your tables already carry `price_naira > 0` and the status list from 002, and they stay there whatever describes them.
4. **`references(() => dishes.id)`** is the foreign key, as a function because `orders` mentions `dishes` — order of declaration would otherwise fight you.

## Step 3: generate the SQL, and read it before anything runs
<!-- bite: f586e661-5cd1-48b3-b22c-682732420e02 -->

`drizzle.config.ts` in the project root points the kit at the schema and the database:

```ts
import { defineConfig } from "drizzle-kit";

export default defineConfig({
  schema: "./src/db/schema.ts",
  out: "./drizzle",
  dialect: "postgresql",
  dbCredentials: { url: process.env.DATABASE_URL! },
});
```

```bash
npx drizzle-kit generate
```

This writes numbered SQL files under `drizzle/`. **Read them.** Diff what it proposes against your migrations 001/002: you will find the tables, columns, defaults and the foreign key — and the `CHECK`s missing, because the schema never claimed to hold them. That diff *is* the lesson Drizzle wants you to learn early: generated migrations are only as complete as the schema you wrote, and reviewing them is not optional.

Do not run `npx drizzle-kit migrate` on this database. The tables exist (your 011 runner made them, with the checks), and applying freshly generated `CREATE TABLE`s over them would fail — or, on a emptier database, quietly create tables without your guards. On a fresh project the flow is generate → read → migrate. Here, generation is for inspection, and migration ownership stays with [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|lesson 011]]'s runner unless you deliberately hand it over, the way 014b step 4 weighed for Prisma.

## Seeing the shape of it
<!-- bite: fbf47e50-0706-43de-877a-1852c9d99269 -->

One schema file, two readings: drizzle-kit can turn it into migration SQL for you to approve, and the query builder turns it into typed queries at runtime.

![Drizzle in Mama Put: a schema in TypeScript describes the same tables as migrations 001 and 002, drizzle-kit can generate the SQL for it to read before it runs, and a Drizzle menu repository implements the same MenuRepository type, so services and routes never notice](../../../images/ex-drizzle-map.svg)

## Step 4: wire Drizzle onto your pool
<!-- bite: 3bd211c4-0211-4402-8749-fa79460f4462 -->

`src/db/drizzle.ts`:

```ts
import { drizzle } from "drizzle-orm/node-postgres";
import type pg from "pg";
import * as schema from "./schema.ts";

export function createDb(pool: pg.Pool) {
  return drizzle(pool, {
    schema,
    logger: process.env.NODE_ENV === "development",
  });
}

export type Db = ReturnType<typeof createDb>;
```

Same pool again — the `pg.Pool` threads through `pg`, Prisma and Drizzle without extra connection sets. The `logger` switch is the same development habit as Prisma's query log: Drizzle prints the SQL it sends, so you can read what the builder built.

## Step 5: the menu repository, made by Drizzle
<!-- bite: 0c0f31fd-1523-4992-9f12-76244c47f846 -->

`src/menu/menu.drizzle-repository.ts`:

```ts
import { asc, eq } from "drizzle-orm";
import type { Db } from "../db/drizzle.ts";
import { dishes } from "../db/schema.ts";
import type { Dish, MenuRepository, NewDish, DishChanges } from "./menu.types.ts";
import { conflict } from "../shared/errors.ts";

function toDish(row: typeof dishes.$inferSelect): Dish {
  return {
    id: row.id,
    name: row.name,
    priceNaira: row.priceNaira,
    available: row.available,
    portionsLeft: row.portionsLeft,
  };
}

export function createDrizzleMenuRepository(db: Db): MenuRepository {
  return {
    async list() {
      const rows = await db.select().from(dishes).orderBy(asc(dishes.id));
      return rows.map(toDish);
    },

    async findById(id) {
      const rows = await db.select().from(dishes).where(eq(dishes.id, id)).limit(1);
      return rows[0] ? toDish(rows[0]) : null;
    },

    async create(input: NewDish) {
      const [row] = await db.insert(dishes)
        .values({ name: input.name, priceNaira: input.priceNaira, portionsLeft: input.portionsLeft })
        .returning();
      return toDish(row);
    },

    async update(id, changes: DishChanges) {
      const set: Partial<{ name: string; priceNaira: number; available: boolean; portionsLeft: number }> = {};
      if (changes.name !== undefined) set.name = changes.name;
      if (changes.priceNaira !== undefined) set.priceNaira = changes.priceNaira;
      if (changes.available !== undefined) set.available = changes.available;
      if (changes.portionsLeft !== undefined) set.portionsLeft = changes.portionsLeft;

      const [row] = await db.update(dishes).set(set).where(eq(dishes.id, id)).returning();
      return row ? toDish(row) : null;
    },

    async remove(id) {
      try {
        const result = await db.delete(dishes).where(eq(dishes.id, id));
        return result.rowCount === 1;
      } catch (err) {
        const code = (err as { cause?: { code?: string } }).cause?.code;
        if (code === "23503") {
          throw conflict("dish-has-orders", "This dish has orders, so it can't be deleted. Mark it unavailable instead.");
        }
        throw err;
      }
    },
  };
}
```

Compare with both predecessors. Against the `pg` version: no placeholders to count, no SQL strings, `returning()` replaces `RETURNING *` + `rows[0]`, and the dynamic-`UPDATE` allow-list from [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|lesson 012]] becomes an explicitly built `set` object — same discipline (only sent fields, never client-supplied column names), expressed as typed assignments. Against Prisma: ids arrive as strings, errors arrive as the driver's own (note `err.cause.code` — Drizzle wraps the `pg` error rather than translating it, which is the SQL-near surface showing), and there is no generated client anywhere. The SQL in the log is the SQL you pictured writing.

One guard rail worth knowing: `.set({})` with nothing in it is an error, which is fine — your validation already refuses an empty patch with a 400 ([[backend/frameworks/express/02-the-core-backend/008-validation-2|lesson 008]]), so `set` is never empty by the time it gets here.

## Step 6: swap, then look at the log
<!-- bite: ea33f4a7-7f53-48c3-b828-705fbf161683 -->

In `server.ts` the menu line becomes:

```ts
const db = createDb(pool);
const menuRepository = createDrizzleMenuRepository(db);
```

`npm run check`, restart, and repeat 014a's walk: list, get, create, patch `available` off and on, delete an ordered dish for the `23503`-turned-409. With `NODE_ENV=development`, read the SQL lines — they should look like the statements you would have written by hand, placeholders and all. That legibility is Drizzle's whole pitch; enjoy it, and keep the log on while you verify it.

## The TypeScript in this lesson
<!-- bite: 19b1d5d0-0e61-42ed-87a6-33d2e9194927 -->

1. **`typeof dishes.$inferSelect`**: Drizzle derives the row type from the table definition. Change a column in `schema.ts` and `toDish`'s parameter changes with it — schema-checked, no generated files.
2. **`Partial<{...}>` for `set`**: the update builder wants exactly the fields being changed. Building the object field by field from `changes` keeps "not sent" (`undefined`) out of the statement, instead of relying on the builder to skip it.
3. **`(err as { cause?: { code?: string } }).cause?.code`**: the `23503` check from [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|lesson 012]], one wrapper deeper. Drizzle does not translate driver errors for you; you read the shape it actually throws.
4. **`result.rowCount`**: the node-postgres delete result carries the affected count, the same signal [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|lesson 012]] used to answer `true`/`false`.

## Your project so far
<!-- bite: 72f00294-4473-4dd8-baf6-56f054562aab -->

```text
mama-put-api/
├── drizzle.config.ts                 ← NEW: schema path, out folder, DATABASE_URL
├── drizzle/                          ← NEW: generated SQL from `drizzle-kit generate` (inspect, don't apply here)
├── src/
│   ├── db/
│   │   ├── pool.ts · migrate.ts · seed.ts · transaction.ts   (unchanged)
│   │   ├── schema.ts                 ← NEW: pgTable dishes and orders, mirroring 001/002
│   │   └── drizzle.ts                ← NEW: createDb(pool) + the Db type
│   ├── menu/
│   │   ├── menu.pg-repository.ts            (kept)
│   │   ├── menu.drizzle-repository.ts       ← NEW: the same MenuRepository, made by Drizzle
│   │   └── (services, routes, types unchanged)
│   ├── orders/                       (unchanged until 014d)
│   └── server.ts                     ← menu line now builds the Drizzle repository
└── migrations/001, 002               ← still the owners of this database's history
```

## Common mistakes
<!-- bite: c21fe42b-afbb-4597-b438-e095e2c3e2c1 -->

1. **Applying generated migrations over tables that already exist.** `drizzle-kit generate` proposes; you dispose. On this database the files are for reading — and the reading shows what your schema does *not* carry (the `CHECK`s).
2. **Believing the schema file restates the database.** It restates columns, keys, references and defaults. Constraints that live only in migrations live nowhere in `schema.ts`; generating a fresh database from it alone would build tables without your guards.
3. **Building `set` from the request object directly.** Keys must come from your code (the explicit `if` assignments), never from client input — [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|lesson 012]]'s allow-list rule, same as ever.
4. **Forgetting `.returning()`.** Without it, insert/update give you no row back and you are back to a second `SELECT` — [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|lesson 012]]'s `RETURNING *` lesson, in builder clothes.
5. **Losing the driver error.** Catching the foreign-key case means reading `cause.code`; a bare `err.code` check silently never matches, and the 409 becomes a 500.

## Check your understanding
<!-- bite: 1c6d12e1-7bd7-494a-bbd7-dcad18841a26 -->

Try each one before you open the answer.

1. <!-- q: gap id="b390806d" answers="string" -->
   `bigint("id", { mode: "___" })` makes Drizzle return ids as strings, matching Mama Put's `Dish.id` with no conversion — unlike Prisma's `BigInt`.

   <details><summary>Answer</summary>

   `"string"`. The builder still sends the id as a parameterised value; only the TypeScript (and runtime) shape coming back is a string.

   </details>

2. <!-- q: open id="2af82056" -->
   You run `drizzle-kit generate` and read the output. What do you compare it against, and what important thing will you *not* find in it?

   <details><summary>Answer</summary>

   Against migrations 001/002. The generated SQL has the tables, columns, defaults and foreign key — but not the `CHECK` constraints (name length, positive price, quantity range, status list), because `schema.ts` never stated them. That is why the files are inspected here, not applied: a database built from them alone would lose the guards.

   </details>

3. <!-- q: mcq id="124ee4ed" -->
   Where do the `CHECK` constraints like `price_naira > 0` live, in this detour?

   - [ ] In `schema.ts`, as `pgTable` options
   - [ ] In the generated client
   - [x] In the database, from migrations 001/002, exactly as before
   - [ ] In the repository's `create`, checked in TypeScript

   <details><summary>Answer</summary>

   In the database. Neither Prisma's schema nor Drizzle's `pgTable` restates them in this project; the tables were created with them and still enforce them. The service/schema validation gives friendly messages; the `CHECK` is the guard of last resort.

   </details>

4. <!-- q: mcq id="2c837099" -->
   In `update`, `set` is built field by field with explicit `if (changes.x !== undefined)` assignments. Why not pass the request's `changes` object straight to `.set(changes)`?

   - [ ] Drizzle errors if `set` has more than one key
   - [x] Column names must come from your code, never from client input — and unset (`undefined`) fields must stay out of the statement
   - [ ] `.set()` only accepts alphabetically ordered keys
   - [ ] TypeScript forbids extra keys in object literals

   <details><summary>Answer</summary>

   [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|Lesson 012]]'s allow-list rule in builder clothes: the keys in a `SET` clause are chosen by your code, one named field at a time, and a field the client didn't send (`undefined`) is omitted entirely rather than written.

   </details>

5. <!-- q: open id="fb71aaa9" -->
   Deleting a dish with orders through Drizzle: walk the error path from the database to the client's 409.

   <details><summary>Answer</summary>

   Postgres refuses with `23503`. Drizzle propagates it wrapped — the repository reads `(err as {cause?: {code?: string}}).cause?.code`, matches `"23503"`, and throws your `conflict("dish-has-orders", ...)` 409, the same answer the `pg` repository gave in [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|lesson 012]]. A bare `err.code` check would miss, because Drizzle kept the driver's code one level down, on `cause`.

   </details>

## Practice
<!-- bite: 7379a5c0-4dce-4817-b936-45993b56f401 -->

1. Run `npx drizzle-kit generate`, then diff its SQL against `migrations/001_create_dishes.sql` and `002_create_orders.sql` line by line. Write down every difference (checks, defaults, the index on `orders.dish_id`, identity flavour). Do not apply anything.
2. With logging on, patch a dish's price only, then its `available` only. Read the two `UPDATE` statements in the log and confirm each `SET` holds exactly one column.

**Done when** your difference list names at least the missing `CHECK`s and the missing index, the menu behaves identically through Drizzle (including the 409), and the logged patches each set one column.

## Before moving on
<!-- bite: af54b7ac-22d0-4897-9b74-8b3708072014 -->

The menu is Drizzle's, the SQL in the log is SQL you recognise, and generated migrations have been read without being obeyed. Now the hard one: orders, the transaction, the last plate through `returning()`, a hand-written join for the kitchen screen, and the `sql` template for everything the builder cannot say.

**Next:** [[backend/frameworks/express/02-the-core-backend/014d-drizzle-2-orders-joins-and-raw-sql|Optional 014d: Drizzle 2]]. **Next (main track, anytime):** [[backend/frameworks/express/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]].

## Related
<!-- bite: cbada30f-f9ff-4391-b620-3ab348ddb5c6 -->

- [[backend/frameworks/express/02-the-core-backend/014-do-you-need-an-orm|Do You Need an ORM?]]: where Drizzle sits on the spectrum, and the hybrid rule
- [[backend/frameworks/express/02-the-core-backend/014a-prisma-1-the-menu-repository|Optional 014a]]: the same repository behind Prisma, for contrast (BigInt, generated client, error codes)
- [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]]: the hand-written original

## About this lesson
<!-- bite: 70b25c30-352b-4c9d-ac9a-ba763b4e4d3c -->

- **Not run yet:** written on 2026-12-12 without executing the code (drizzle-kit generate output and its diff against 001/002, the menu swap and the logged patches are unverified). Listed in labs/README.md, "Labs not run yet", with live checks in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`: follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line and those rows.

**Level:** Intermediate, optional. Optional lesson 014c in [[backend/frameworks/express/index|Express]], part 1 of 2 on Drizzle, taken after Data with PostgreSQL 3 (013) or after the Prisma detour. Written against Drizzle ORM and drizzle-kit current releases over the `pg` 8 pool from [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|lesson 012]] (`drizzle-orm/node-postgres`), PostgreSQL 17. Migration files are generated for inspection only in this lesson; ownership is discussed in 014d.
