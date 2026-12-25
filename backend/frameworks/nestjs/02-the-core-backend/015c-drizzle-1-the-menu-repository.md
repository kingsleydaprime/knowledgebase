---
id: 98700fbd-47cc-49a0-85df-f6a836ee713b
---

# Optional 015c: Drizzle 1 — The Menu Repository

**Drizzle lets you write SQL in TypeScript, and the compiler catches a misspelt column name.**

## Before you start
<!-- bite: 91e0fcdf-92d2-427d-85be-51fca7be723b -->

You should have the finished project from [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|Data with PostgreSQL 3]] (this detour starts from the `pg` version — if you took the Prisma detour first, your `MenuModule` will say `useClass: PrismaMenuRepository` where Step 6 says `PgMenuRepository`; the swap is identical). [[backend/frameworks/nestjs/02-the-core-backend/015-do-you-need-an-orm|Lesson 015]]'s spectrum helps but is not required.

After this lesson you will be able to:

1. Describe the existing tables as a Drizzle schema in TypeScript (`pgTable`), with ids already strings.
2. Run `drizzle-kit generate` and read the SQL it proposes — and say why you are not applying it to this database.
3. Implement `MenuRepository` with Drizzle's query builder, mapping the foreign-key error back to your 409.
4. Swap the provider line in `MenuModule` and check the menu behaves exactly as before, query log included.

## What Drizzle is, in this lesson
<!-- bite: 89ba68ee-46b5-4298-b30c-085c3d7006ee -->

Prisma put a generated client between you and the SQL; Drizzle refuses that distance. Drizzle ORM is a schema-plus-query-builder pair. The schema is TypeScript objects describing tables; queries are a fluent builder that mirrors SQL (`db.select().from(dishes).where(...)`); `drizzle-kit` is its companion CLI, generating migration SQL files from schema changes. There is no generated client and no separate schema language to learn — the schema *is* code in your project, type-checked like any other. Its relational API (asking for an order "with" its dish) is an optional layer on top, which 015d visits after the hand-written joins.

## Where we stopped
<!-- bite: 4180ab0f-94d8-4946-8bb8-d676226c0445 -->

Same place as the Prisma detour started: the `PG_POOL` provider, hand-written repositories bound to their tokens, tables from your migrations 001/002 with their `CHECK`s. Everything Drizzle needs already exists except the descriptions.

## Terms used in this lesson
<!-- bite: afdb5923-b78e-4aad-bd95-9033e20eeb30 -->

1. **Schema (Drizzle sense)**: This is a TypeScript object — calls like `pgTable("dishes", {...})` — describing your tables: column names, types, which columns are keys and references. It lives in `src/shared/database/schema.ts`, beside the pool it describes, and is the thing drizzle-kit reads.
2. **Query builder**: This is the fluent API (`select`, `insert`, `update`, `delete`, `where`, `returning`) that assembles SQL from typed pieces. You still choose every query; Drizzle checks column names against the schema as you write.
3. **Migration (drizzle-kit sense)**: This is a `.sql` file `drizzle-kit generate` writes by diffing your schema against the last snapshot. You read it, then `drizzle-kit migrate` applies the files in order. Generation and applying are separate steps — on purpose.
4. **`mode: "string"`**: This is Drizzle's bigint option that hands ids back as strings instead of `BigInt` — matching Mama Put's `Dish.id: string` directly, no conversion.

## Step 1: install
<!-- bite: 894228d7-942a-4adf-9f71-c4dc1e276f93 -->

```bash
npm install drizzle-orm
npm install --save-dev drizzle-kit
```

The runtime is one package driving your existing `pg` pool (`drizzle-orm/node-postgres`); drizzle-kit is the dev-time CLI for migrations.

## Step 2: the schema, in TypeScript
<!-- bite: 27952545-feda-4055-80fe-170fff682b29 -->

`src/shared/database/schema.ts`:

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

Hold it against migrations 001/002 and Prisma's `schema.prisma` from 015a:

1. **Ids need no mapping.** `mode: "string"` means Drizzle returns `"1"`, exactly our `Dish.id`. (Prisma's `BigInt` needed `toString()` at the boundary; here the boundary is thinner.)
2. **Defaults you write are Drizzle's echo of the database defaults** — `default(true)`, `defaultNow()`. The database still owns them; the schema describes them so the builder knows what you may omit on insert.
3. **The `CHECK`s are not restated.** Like Prisma's schema, a `pgTable` describes columns, keys and references. Your tables already carry `price_naira > 0` and the status list from 002, and they stay there whatever describes them.
4. **`references(() => dishes.id)`** is the foreign key, as a function because `orders` mentions `dishes` — order of declaration would otherwise fight you.

## Step 3: generate the SQL, and read it before anything runs
<!-- bite: 96a5d575-6bc0-47d1-afe7-9086e4e2fb20 -->

`drizzle.config.ts` in the project root points the kit at the schema and the database:

```ts
import { defineConfig } from "drizzle-kit";

export default defineConfig({
  schema: "./src/shared/database/schema.ts",
  out: "./drizzle",
  dialect: "postgresql",
  dbCredentials: { url: process.env.DATABASE_URL! },
});
```

```bash
npx drizzle-kit generate
```

This writes numbered SQL files under `drizzle/`. **Read them.** Diff what it proposes against your migrations 001/002: you will find the tables, columns, defaults and the foreign key — and the `CHECK`s missing, because the schema never claimed to hold them. That diff *is* the lesson Drizzle wants you to learn early: generated migrations are only as complete as the schema you wrote, and reviewing them is not optional.

Do not run `npx drizzle-kit migrate` on this database. The tables exist (your 012 runner made them, with the checks), and applying freshly generated `CREATE TABLE`s over them would fail — or, on an emptier database, quietly create tables without your guards. On a fresh project the flow is generate → read → migrate. Here, generation is for inspection, and migration ownership stays with [[backend/frameworks/nestjs/02-the-core-backend/012-data-with-postgres-1|lesson 012]]'s runner unless you deliberately hand it over, the way 015b Step 4 weighed for Prisma.

## Seeing the shape of it
<!-- bite: be11f979-d0bb-4846-9b61-df04297be430 -->

One schema file, two readings: drizzle-kit can turn it into migration SQL for you to approve, and the query builder turns it into typed queries at runtime.

![Drizzle in NestJS: a schema in TypeScript describes the same tables as migrations 001 and 002, drizzle-kit can generate the SQL for it to read before it runs, DrizzleService wraps drizzle(pool) from the lesson 013 pool, and a Drizzle menu repository implements the same MENU_REPOSITORY token, so one provider line in MenuModule is the whole swap](../../../images/ns-drizzle-map.svg)

## Step 4: DrizzleService, beside the pool it wraps
<!-- bite: 92ec8b8e-9a67-4441-9c6f-34e21a8986f4 -->

Prisma's client was held by `PrismaService`; Drizzle's db object gets the same treatment — a small `@Injectable()` in `shared/database/`, exported from a `@Global()` module of its own, so `DatabaseModule` (main track) never imports an optional package:

`src/shared/database/drizzle.service.ts`:

```ts
import { Inject, Injectable } from "@nestjs/common";
import { drizzle } from "drizzle-orm/node-postgres";
import type { Pool } from "pg";
import { PG_POOL } from "./database.module";
import * as schema from "./schema";

function createDb(pool: Pool) {
  return drizzle(pool, {
    schema,
    logger: process.env.NODE_ENV === "development",
  });
}

export type DrizzleDb = ReturnType<typeof createDb>;

@Injectable()
export class DrizzleService {
  readonly db: DrizzleDb;

  constructor(@Inject(PG_POOL) pool: Pool) {
    this.db = createDb(pool);
  }
}
```

`src/shared/database/drizzle.module.ts`:

```ts
import { Global, Module } from "@nestjs/common";
import { DrizzleService } from "./drizzle.service";

@Global()
@Module({
  providers: [DrizzleService],
  exports: [DrizzleService],
})
export class DrizzleModule {}
```

Import `DrizzleModule` once in `AppModule`, beside the other globals, when — and only when — you take this detour. Same pool again: the `PG_POOL` threads through `pg`, Prisma and Drizzle without extra connection sets. The `logger` switch is the same development habit as Prisma's query log: Drizzle prints the SQL it sends, so you can read what the builder built.

## Step 5: the menu repository, made by Drizzle
<!-- bite: 79e45c32-d3bb-42ca-bd18-46d89832b42c -->

`src/modules/menu/drizzle-menu.repository.ts`:

```ts
import { ConflictException, Injectable } from "@nestjs/common";
import { asc, eq } from "drizzle-orm";
import { dishes } from "../../shared/database/schema";
import type { DrizzleService } from "../../shared/database/drizzle.service";
import type { Dish, MenuRepository, NewDish, DishChanges } from "./menu.types";

function toDish(row: typeof dishes.$inferSelect): Dish {
  return {
    id: row.id,
    name: row.name,
    priceNaira: row.priceNaira,
    available: row.available,
    portionsLeft: row.portionsLeft,
  };
}

@Injectable()
export class DrizzleMenuRepository implements MenuRepository {
  constructor(private readonly drizzle: DrizzleService) {}

  async list(): Promise<Dish[]> {
    const rows = await this.drizzle.db.select().from(dishes).orderBy(asc(dishes.id));
    return rows.map(toDish);
  }

  async findById(id: string): Promise<Dish | null> {
    const rows = await this.drizzle.db.select().from(dishes).where(eq(dishes.id, id)).limit(1);
    return rows[0] ? toDish(rows[0]) : null;
  }

  async create(input: NewDish): Promise<Dish> {
    const [row] = await this.drizzle.db.insert(dishes)
      .values({ name: input.name, priceNaira: input.priceNaira, portionsLeft: input.portionsLeft })
      .returning();
    return toDish(row);
  }

  async update(id: string, changes: DishChanges): Promise<Dish | null> {
    const set: Partial<{ name: string; priceNaira: number; available: boolean; portionsLeft: number }> = {};
    if (changes.name !== undefined) set.name = changes.name;
    if (changes.priceNaira !== undefined) set.priceNaira = changes.priceNaira;
    if (changes.available !== undefined) set.available = changes.available;
    if (changes.portionsLeft !== undefined) set.portionsLeft = changes.portionsLeft;

    const [row] = await this.drizzle.db.update(dishes).set(set).where(eq(dishes.id, id)).returning();
    return row ? toDish(row) : null;
  }

  async remove(id: string): Promise<boolean> {
    try {
      const result = await this.drizzle.db.delete(dishes).where(eq(dishes.id, id));
      return result.rowCount === 1;
    } catch (err) {
      const code = (err as { cause?: { code?: string } }).cause?.code;
      if (code === "23503") {
        throw new ConflictException(
          "This dish has orders, so it can't be deleted. Mark it unavailable instead.",
        );
      }
      throw err;
    }
  }
}
```

Compare with both predecessors. Against the `pg` version: no placeholders to count, no SQL strings, `returning()` replaces `RETURNING *` + `rows[0]`, and the dynamic-`UPDATE` allow-list from [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|lesson 013]] becomes an explicitly built `set` object — same discipline (only sent fields, never client-supplied column names), expressed as typed assignments. Against Prisma: ids arrive as strings, errors arrive as the driver's own (note `err.cause.code` — Drizzle wraps the `pg` error rather than translating it, which is the SQL-near surface showing), and there is no generated client anywhere. The SQL in the log is the SQL you pictured writing.

One guard rail worth knowing: `.set({})` with nothing in it is an error, which is fine — your validation already refuses an empty patch with a 400 (the `ValidationPipe` and DTO rules), so `set` is never empty by the time it gets here.

## Step 6: one provider line, then look at the log
<!-- bite: 0bb38112-2f5f-47e1-8b71-1da3f5041758 -->

In `MenuModule`:

```ts
providers: [
  MenuService,
  { provide: MENU_REPOSITORY, useClass: DrizzleMenuRepository },
],
```

Restart with `npm run start:dev` and repeat 015a's walk: list, get, create, patch `available` off and on, delete an ordered dish for the `23503`-turned-409. With `NODE_ENV=development`, read the SQL lines — they should look like the statements you would have written by hand, placeholders and all. That legibility is Drizzle's whole pitch; enjoy it, and keep the log on while you verify it.

## The NestJS and TypeScript in this lesson
<!-- bite: c6e5c80c-9cb9-4604-8847-7ac713ccaeb6 -->

1. **`createDb(pool)` beside the service**: the same one-line factory from the Express-shaped version of this detour, kept as a plain function so `DrizzleDb = ReturnType<typeof createDb>` names the db type without a service class in the way. The service builds it once, in its constructor, from the injected pool.
2. **`typeof dishes.$inferSelect`**: Drizzle derives the row type from the table definition. Change a column in `schema.ts` and `toDish`'s parameter changes with it — schema-checked, no generated files.
3. **`Partial<{...}>` for `set`**: the update builder wants exactly the fields being changed. Building the object field by field from `changes` keeps "not sent" (`undefined`) out of the statement, instead of relying on the builder to skip it.
4. **`(err as { cause?: { code?: string } }).cause?.code`**: the `23503` check from [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|lesson 013]], one wrapper deeper. Drizzle does not translate driver errors for you; you read the shape it actually throws.
5. **`DrizzleModule` stays out of the main track**: `DatabaseModule` never imports Drizzle. The detour adds one global module to `AppModule` and one provider line — and removing the detour removes exactly those two lines.

## Your project so far
<!-- bite: 81675d78-e06f-43fc-8f9a-8250b0c0a496 -->

```text
mama-put-api/
├── drizzle.config.ts                 ← NEW: schema path, out folder, DATABASE_URL
├── drizzle/                          ← NEW: generated SQL from `drizzle-kit generate` (inspect, don't apply here)
├── src/
│   ├── shared/
│   │   └── database/
│   │       ├── database.module.ts · transaction.ts · migrate.ts · seed.ts (unchanged)
│   │       ├── schema.ts             ← NEW: pgTable dishes and orders, mirroring 001/002
│   │       ├── drizzle.service.ts    ← NEW: drizzle(pool) as an @Injectable()
│   │       └── drizzle.module.ts     ← NEW: @Global(), imported in AppModule for this detour
│   ├── modules/
│   │   ├── menu/
│   │   │   ├── pg-menu.repository.ts            (kept)
│   │   │   ├── drizzle-menu.repository.ts       ← NEW: the same MenuRepository, made by Drizzle
│   │   │   └── menu.module.ts                   ← MENU_REPOSITORY now bound to DrizzleMenuRepository
│   │   └── orders/                              (unchanged until 015d)
│   └── app.module.ts                            ← DrizzleModule added to imports
└── migrations/001, 002               ← still the owners of this database's history
```

## Common mistakes
<!-- bite: 3ba72744-eda2-4228-8670-535029876559 -->

1. **Applying generated migrations over tables that already exist.** `drizzle-kit generate` proposes; you dispose. On this database the files are for reading — and the reading shows what your schema does *not* carry (the `CHECK`s).
2. **Believing the schema file restates the database.** It restates columns, keys, references and defaults. Constraints that live only in migrations live nowhere in `schema.ts`; generating a fresh database from it alone would build tables without your guards.
3. **Building `set` from the request object directly.** Keys must come from your code (the explicit `if` assignments), never from client input — [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|lesson 013]]'s allow-list rule, same as ever.
4. **Forgetting `.returning()`.** Without it, insert/update give you no row back and you are back to a second `SELECT` — [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|lesson 013]]'s `RETURNING *` lesson, in builder clothes.
5. **Losing the driver error.** Catching the foreign-key case means reading `cause.code`; a bare `err.code` check silently never matches, and the 409 becomes a 500.

## Check your understanding
<!-- bite: e9e02669-57d2-4941-86e0-aca29e07bf1f -->

Try each one before you open the answer.

1. <!-- q: gap id="7d61466c" answers="string" -->
   `bigint("id", { mode: "___" })` makes Drizzle return ids as strings, matching Mama Put's `Dish.id` with no conversion — unlike Prisma's `BigInt`.

   <details><summary>Answer</summary>

   `"string"`. The builder still sends the id as a parameterised value; only the TypeScript (and runtime) shape coming back is a string.

   </details>

2. <!-- q: open id="4ca28e7a" -->
   You run `drizzle-kit generate` and read the output. What do you compare it against, and what important thing will you *not* find in it?

   <details><summary>Answer</summary>

   Against migrations 001/002. The generated SQL has the tables, columns, defaults and foreign key — but not the `CHECK` constraints (name length, positive price, quantity range, status list), because `schema.ts` never stated them. That is why the files are inspected here, not applied: a database built from them alone would lose the guards.

   </details>

3. <!-- q: mcq id="1bc36eea" -->
   Where do the `CHECK` constraints like `price_naira > 0` live, in this detour?

   - [ ] In `schema.ts`, as `pgTable` options
   - [ ] In the generated client
   - [x] In the database, from migrations 001/002, exactly as before
   - [ ] In the repository's `create`, checked in TypeScript

   <details><summary>Answer</summary>

   In the database. Neither Prisma's schema nor Drizzle's `pgTable` restates them in this project; the tables were created with them and still enforce them. The DTO validation gives friendly messages; the `CHECK` is the guard of last resort.

   </details>

4. <!-- q: mcq id="0e35f2ed" -->
   In `update`, `set` is built field by field with explicit `if (changes.x !== undefined)` assignments. Why not pass the request's `changes` object straight to `.set(changes)`?

   - [ ] Drizzle errors if `set` has more than one key
   - [x] Column names must come from your code, never from client input — and unset (`undefined`) fields must stay out of the statement
   - [ ] `.set()` only accepts alphabetically ordered keys
   - [ ] TypeScript forbids extra keys in object literals

   <details><summary>Answer</summary>

   [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|Lesson 013]]'s allow-list rule in builder clothes: the keys in a `SET` clause are chosen by your code, one named field at a time, and a field the client didn't send (`undefined`) is omitted entirely rather than written.

   </details>

5. <!-- q: open id="2f05d7a9" -->
   Deleting a dish with orders through Drizzle: walk the error path from the database to the client's 409.

   <details><summary>Answer</summary>

   Postgres refuses with `23503`. Drizzle propagates it wrapped — the repository reads `(err as {cause?: {code?: string}}).cause?.code`, matches `"23503"`, and throws your `ConflictException` 409, the same answer the `pg` repository gave in [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|lesson 013]]. A bare `err.code` check would miss, because Drizzle kept the driver's code one level down, on `cause`.

   </details>

## Practice
<!-- bite: 0fd8f1b1-32e2-493d-8a61-39c982149acb -->

1. Run `npx drizzle-kit generate`, then diff its SQL against `migrations/001_create_dishes.sql` and `002_create_orders.sql` line by line. Write down every difference (checks, defaults, the index on `orders.dish_id`, identity flavour). Do not apply anything.
2. With logging on, patch a dish's price only, then its `available` only. Read the two `UPDATE` statements in the log and confirm each `SET` holds exactly one column.

**Done when** your difference list names at least the missing `CHECK`s and the missing index, the menu behaves identically through Drizzle (including the 409), and the logged patches each set one column.

## Before moving on
<!-- bite: 87bc04b5-7596-4890-bc1e-329ddec3e358 -->

The menu is Drizzle's, the SQL in the log is SQL you recognise, and generated migrations have been read without being obeyed. Now the hard one: orders, the transaction, the last plate through `returning()`, a hand-written join for the kitchen screen, and the `sql` template for everything the builder cannot say.

**Next:** [[backend/frameworks/nestjs/02-the-core-backend/015d-drizzle-2-orders-joins-and-raw-sql|Optional 015d: Drizzle 2]]. **Next (main track, anytime):** [[backend/frameworks/nestjs/02-the-core-backend/016-database-design-patterns|Database Design Patterns]].

## Related
<!-- bite: 25cf9fd8-7964-450f-a7b0-e76ddf01d26a -->

- [[backend/frameworks/nestjs/02-the-core-backend/015-do-you-need-an-orm|Do You Need an ORM?]]: where Drizzle sits on the spectrum, and the hybrid rule
- [[backend/frameworks/nestjs/02-the-core-backend/015a-prisma-1-the-menu-repository|Optional 015a]]: the same repository behind Prisma, for contrast (BigInt, generated client, error codes)
- [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|Data with PostgreSQL 2]]: the hand-written original

## About this lesson
<!-- bite: efb17edd-57ea-4aab-85bc-6530b7345110 -->

- **Not run yet:** written on 2026-12-12 without executing the code (drizzle-kit generate output and its diff against 001/002, the `DrizzleService` wiring, the menu swap and the logged patches are unverified). Listed in labs/README.md, "Labs not run yet", with live checks in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`: follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line and those rows.

**Level:** Intermediate, optional. Optional lesson 015c in [[backend/frameworks/nestjs/index|NestJS]], part 1 of 2 on Drizzle, taken after Data with PostgreSQL 3 (014) or after the Prisma detour. Written against Drizzle ORM and drizzle-kit current releases over the `PG_POOL` from [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|lesson 013]] (`drizzle-orm/node-postgres`), PostgreSQL 17. Migration files are generated for inspection only in this lesson; ownership is discussed in 015d.
