---
id: 86d93fb0-b2e8-47cc-adbb-de9eb69f5298
---

# Optional 014a: Prisma 1 — The Menu Repository

**Prisma is a schema-first ORM with three moving parts: a schema file describing your models, a generated client built from that schema, and Prisma Migrate for turning schema changes into SQL migrations.**

## Before you start
<!-- bite: ea5574a4-f5fd-4368-aa08-f4e9cf20d0eb -->

You should have [[backend/frameworks/express/02-the-core-backend/014-do-you-need-an-orm|Do You Need an ORM?]] and the finished project from [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]: `pg.Pool` in `src/db/pool.ts`, `menu.pg-repository.ts` working, tables created by your own migrations in `migrations/001` and `002`.

After this lesson you will be able to:

1. Describe the existing tables in `prisma/schema.prisma` — models that match migrations 001/002, not new ones.
2. Generate a Prisma 7 client with `prisma.config.ts` and the `pg` adapter, reusing the pool you already have.
3. Implement `MenuRepository` with Prisma, mapping `BigInt` ids and Prisma error codes back into your own shapes and errors.
4. Swap the menu repository in `server.ts` and prove the API behaves exactly as before.

## What Prisma is, in this lesson
<!-- bite: 914ee77c-9d0d-4c2b-a2eb-8d5d5e50d47c -->

[[backend/frameworks/express/02-the-core-backend/014-do-you-need-an-orm|Lesson 014]] put Prisma at the far end of the spectrum. What does that look like inside Mama Put? This lesson builds it. The generated client gives you typed methods like `prisma.dish.findMany`. Our tables already exist, created by [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|lesson 011]]'s runner. So in this detour the schema file is a *description* of migrations 001/002, the client is generated from it, and Migrate stays in its box until the last section of 014b, where we decide who owns the table history from now on.

## Where we stopped
<!-- bite: 1893d5e2-ce7d-4ca0-86be-7731b1c216df -->

The app runs on `pg`: `createPool` in `src/db/pool.ts`, `createPgMenuRepository(pool)` and `createPgOrdersRepository(pool)` wired in `server.ts`. The pool is about to do double duty — Prisma's Postgres adapter runs on a `pg.Pool`, so the same ten connections serve both repositories while you compare them.

## Terms used in this lesson
<!-- bite: 360b0be5-bd8f-485d-b172-23aced35cc35 -->

1. **Model**: This is Prisma's word for one table described in the schema — `Dish`, `Order`. A model becomes generated client methods (`dish.findMany`, `order.create`) and a generated row type.
2. **Generated client**: This is the TypeScript client `prisma generate` writes from your schema into `src/generated/prisma/`. It is regenerated on every schema change and never edited by hand; it is gitignored.
3. **Adapter**: This is Prisma 7's connection layer. `PrismaPg` from `@prisma/adapter-pg` runs Prisma over an ordinary `pg.Pool` — the pool from [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|lesson 012]], not a second set of connections.
4. **Known request error**: This is Prisma's error class for database answers it understands, carrying a code like `P2003` (foreign key failed) or `P2025` (record not found). Your repository translates these into your own errors, exactly as [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|lesson 012]] translated Postgres `23503`.

## Step 1: install
<!-- bite: 86ceb85e-36c6-47e8-b1fa-a8cdddea68c4 -->

```bash
npm i @prisma/client @prisma/adapter-pg
npm i -D prisma
```

Prisma 7 changed a few things the older tutorials will miss — the NestJS setup notes in [[backend/frameworks/nestjs/02-the-core-backend/015a-prisma-1-the-menu-repository|Prisma 1 (NestJS)]] collect them: the connection URL no longer lives in the schema file, and the client is generated into your source tree. We follow the same shape here, minus Nest's modules.

Add `src/generated/` to `.gitignore` — it is build output, like `node_modules`.

## Step 2: tell Prisma where the schema and database are
<!-- bite: db7634be-5916-4625-8ebd-065300e78c26 -->

Prisma 7 reads its configuration from `prisma.config.ts` in the project root:

```ts
// prisma.config.ts
import path from "node:path";
import { defineConfig } from "prisma/config";

export default defineConfig({
  schema: path.join("prisma", "schema.prisma"),
  datasource: { url: process.env.DATABASE_URL },
});
```

Two things to notice. There is **no datasource block in the schema file** — Prisma 7 rejects one; the URL lives here. And the Prisma CLI reads `.env` itself, so `npx prisma generate` finds `DATABASE_URL` without `--env-file`.

## Step 3: describe the tables you already have
<!-- bite: 12f19fdd-3561-4f63-98a7-c52c6bc7b97c -->

`prisma/schema.prisma`:

```prisma
generator client {
  provider = "prisma-client-js"
  output   = "../src/generated/prisma"
}

model Dish {
  id           BigInt   @id @default(autoincrement())
  name         String
  priceNaira   Int      @map("price_naira")
  available    Boolean  @default(true)
  portionsLeft Int      @map("portions_left")
  createdAt    DateTime @default(now()) @map("created_at")
  orders       Order[]

  @@map("dishes")
}

model Order {
  id          BigInt   @id @default(autoincrement())
  dishId      BigInt   @map("dish_id")
  dish        Dish     @relation(fields: [dishId], references: [id], onDelete: Restrict)
  quantity    Int
  totalNaira  Int      @map("total_naira")
  status      String   @default("pending")
  createdAt   DateTime @default(now()) @map("created_at")

  @@map("orders")
}
```

Read it against migrations 001/002:

1. **Names.** TypeScript fields are `camelCase` (`priceNaira`), `@map` gives the column (`price_naira`), `@@map` gives the table. The database never changed; only the description did.
2. **Ids are `BigInt`.** [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|Lesson 012]] met this: `bigint` can outgrow JavaScript's safe integers, so `pg` handed them over as strings and Prisma hands them over as `BigInt`. Mapping them to our `string` ids is `toDish`'s job, in about ten lines.
3. **`autoincrement()`** tells Prisma "the database generates this id; I will not send one" — which is how [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|lesson 011]]'s `GENERATED ALWAYS AS IDENTITY` wants it anyway.
4. **The `CHECK`s stay behind.** `price_naira > 0`, `status IN (...)`, the name length — Prisma's schema has no way to say those, and the tables already have them from 002. The database remains the guard of last resort; the schema file simply doesn't restate every guard.
5. **`onDelete: Restrict`** mirrors the foreign key: a dish with orders cannot be deleted. In [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|lesson 012]] that surfaced as Postgres error `23503`; in Prisma it surfaces as code `P2003`. Same fact, new accent.

Generate the client — and *only* generate it:

```bash
npx prisma generate
```

Do not run `prisma migrate dev` here. On a fresh project that command creates the tables from the schema. Our tables exist, with a history your runner owns; right now we are describing them, not creating them. Who owns the history from now on is a decision for 014b.

## Seeing the shape of it
<!-- bite: 991356bb-1d4b-4cf9-b504-180524f1eb6a -->

The schema becomes a client, the client becomes a repository, and the repository is the same type the services already use.

![Prisma in Mama Put: schema.prisma describes the same dishes and orders tables as migrations 001 and 002, prisma generate builds a typed client, and a Prisma menu repository implements the same MenuRepository type, so services and routes never notice; the pg repository stays in the project for comparison](../../../images/ex-prisma-map.svg)

## Step 4: wire the client onto your pool
<!-- bite: 2200e681-2f8c-40ac-b285-37220c2cce95 -->

`src/db/prisma.ts`, beside `pool.ts` (not inside it — the pool stays a plain `pg` thing):

```ts
import { PrismaPg } from "@prisma/adapter-pg";
import type pg from "pg";
import { PrismaClient } from "../generated/prisma/client.ts";

export function createPrismaClient(pool: pg.Pool) {
  const adapter = new PrismaPg(pool);
  return new PrismaClient({
    adapter,
    log: process.env.NODE_ENV === "development" ? ["query"] : [],
  });
}
```

The adapter wraps the pool you already built in [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|lesson 012]] — one set of ten connections, shared by the `pg` orders repository and Prisma. The `log` line is the habit from 014: in development Prisma prints every query it sends, so you can read the SQL the ORM wrote. Off in production, where it would flood the logs.

## Step 5: the menu repository, made by Prisma
<!-- bite: 933c29be-24f9-45c6-81ea-ccce68b10873 -->

`src/menu/menu.prisma-repository.ts`:

```ts
import { Prisma, type Dish as PrismaDish } from "../generated/prisma/client.ts";
import type { PrismaClient } from "../generated/prisma/client.ts";
import type { Dish, MenuRepository, NewDish, DishChanges } from "./menu.types.ts";
import { conflict } from "../shared/errors.ts";

function toDish(row: PrismaDish): Dish {
  return {
    id: row.id.toString(),
    name: row.name,
    priceNaira: row.priceNaira,
    available: row.available,
    portionsLeft: row.portionsLeft,
  };
}

// Route validation already checks ids are digits (lesson 012), but a repository
// should not throw a SyntaxError on junk: BigInt("abc") throws, so guard here.
function parseId(id: string): bigint | null {
  return /^\d+$/.test(id) ? BigInt(id) : null;
}

export function createPrismaMenuRepository(prisma: PrismaClient): MenuRepository {
  return {
    async list() {
      const rows = await prisma.dish.findMany({ orderBy: { id: "asc" } });
      return rows.map(toDish);
    },

    async findById(id) {
      const pk = parseId(id);
      if (pk === null) return null;
      const row = await prisma.dish.findUnique({ where: { id: pk } });
      return row ? toDish(row) : null;
    },

    async create(input: NewDish) {
      const row = await prisma.dish.create({
        data: { name: input.name, priceNaira: input.priceNaira, portionsLeft: input.portionsLeft },
      });
      return toDish(row);
    },

    async update(id, changes: DishChanges) {
      const pk = parseId(id);
      if (pk === null) return null;
      try {
        const row = await prisma.dish.update({
          where: { id: pk },
          data: {
            name: changes.name,
            priceNaira: changes.priceNaira,
            available: changes.available,
            portionsLeft: changes.portionsLeft,
          },
        });
        return toDish(row);
      } catch (err) {
        if (err instanceof Prisma.PrismaClientKnownRequestError && err.code === "P2025") return null;
        throw err;
      }
    },

    async remove(id) {
      const pk = parseId(id);
      if (pk === null) return false;
      try {
        await prisma.dish.delete({ where: { id: pk } });
        return true;
      } catch (err) {
        if (err instanceof Prisma.PrismaClientKnownRequestError) {
          if (err.code === "P2003") {
            throw conflict("dish-has-orders", "This dish has orders, so it can't be deleted. Mark it unavailable instead.");
          }
          if (err.code === "P2025") return false;
        }
        throw err;
      }
    },
  };
}
```

Stand back and compare with [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|lesson 012]]'s `pg` version. Gone: the pool queries, the `COLUMNS` allow-list, the hand-built `SET` list. New: mapping errors instead of rows (`P2025` → "no such dish", `P2003` → the same 409 you built from `23503`), and `BigInt` in place of string ids at the boundary.

One subtle delight in `update`: fields left `undefined` in `changes` are simply not updated — Prisma ignores `undefined` in `data`. Compare the `pg` version, which had to build its `SET` list field by field, and the Go version you will meet in the Go subject, where a struct update quietly *cannot* set `false` or `0`. The `available: false` case works here, because `false` is a value and `undefined` is the absence of one. Remember that distinction; every ORM draws it somewhere.

## Step 6: one line in the composition root
<!-- bite: e0a9553f-c84b-44a5-a8cd-258e64f7f132 -->

`src/server.ts` — the menu line changes, the orders line does not (yet):

```ts
const pool = createPool(databaseUrl);
const prisma = createPrismaClient(pool);
const menuRepository = createPrismaMenuRepository(prisma);
const ordersRepository = createPgOrdersRepository(pool); // still pg, for now
```

Mixed repositories are fine and normal: each one is just a `MenuRepository`/`OrdersRepository` to the layer above. Run `npm run check` (the generated client is TypeScript, and it will be checked like any other), start the app, and walk the menu routes: list, get one, create, patch `available` to `false`, try to delete a dish that has orders and enjoy the same 409, now arriving via `P2003`.

With `NODE_ENV=development` the console fills with the SQL Prisma sent. Read a few lines. That log is your window into the dishwasher from 014 — keep it on while you learn, in every ORM.

## The TypeScript in this lesson
<!-- bite: cada14ea-3d82-43c5-b9d4-26f3944e4d12 -->

1. **`type Dish as PrismaDish`**: The generated client exports a `Dish` type per model. We alias it on import so it never collides with our own `Dish`, and `toDish` keeps the boundary: Prisma rows in, our `Dish` out.
2. **`row.id.toString()`**: A Prisma `BigInt` cannot be JSON-serialised — if a raw Prisma row ever reached `res.json`, the request would die. Mapping at the repository edge is what makes that impossible.
3. **`err instanceof Prisma.PrismaClientKnownRequestError`**: Prisma errors are values with codes, like Postgres's. `instanceof` narrows the caught `unknown` to the class that has `.code`.
4. **`data: { name: changes.name, ... }`**: Passing `undefined` explicitly is safe in Prisma — it means "leave it". Passing `null` would mean "set NULL" and fail on a `NOT NULL` column, which is its own protection.

## Your project so far
<!-- bite: 1fc6d8e0-134e-4c32-92b7-77caa010863a -->

```text
mama-put-api/
├── prisma/
│   └── schema.prisma            ← NEW: Dish and Order, describing migrations 001/002
├── prisma.config.ts             ← NEW: schema path + DATABASE_URL (Prisma 7)
├── src/
│   ├── generated/prisma/        ← NEW (gitignored): the generated client — never edit
│   ├── db/
│   │   ├── pool.ts              · migrate.ts · seed.ts · transaction.ts (unchanged)
│   │   └── prisma.ts            ← NEW: createPrismaClient(pool), the PrismaPg adapter
│   ├── menu/
│   │   ├── menu.pg-repository.ts        (kept)
│   │   ├── menu.prisma-repository.ts    ← NEW: the same MenuRepository, made by Prisma
│   │   └── menu.service.ts · menu.routes.ts · menu.types.ts · menu.schemas.ts (unchanged)
│   ├── orders/                  (unchanged until 014b)
│   └── server.ts                ← menu line now builds the Prisma repository
```

## Common mistakes
<!-- bite: fab2a5eb-b2fe-4438-aad0-a0076806469f -->

1. **Running `prisma migrate dev` against this database.** It wants to create tables that exist, under a history that isn't yours. Generate only, here; migrations are decided in 014b.
2. **Putting the datasource URL in `schema.prisma`.** Prisma 7 moved it to `prisma.config.ts` and errors if you don't.
3. **Leaking Prisma rows or `BigInt`s.** A route answering with a raw Prisma object dies on JSON serialisation, and `price_naira` leaking means the boundary broke. `toDish`, always.
4. **Editing `src/generated/`.** It is regenerated. Change the schema, run `prisma generate`, repeat.
5. **Leaving `log: ["query"]` on in production.** You will flood your logs with every SQL statement — and possibly values you would rather not store.

## Check your understanding
<!-- bite: ec6e6f4e-1b39-4d77-a99b-7e1fb99833a7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="b94fd0b5" -->
   A client asks to delete a dish that has orders. The `pg` repository caught Postgres error `23503`. The Prisma repository catches:

   - [ ] `P2025`
   - [x] `P2003`
   - [ ] `23503`, unchanged
   - [ ] A thrown `SyntaxError` from `BigInt(id)`

   <details><summary>Answer</summary>

   `P2003` — Prisma's code for a failed foreign key constraint, the same fact as Postgres `23503` in a Prisma accent. `P2025` is "record not found" (updating or deleting a missing dish).

   </details>

2. <!-- q: open id="e4907124" -->
   Why does this lesson run `prisma generate` but never `prisma migrate dev`?

   <details><summary>Answer</summary>

   The tables already exist, created by [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|lesson 011]]'s own migration runner. The schema file describes them so Prisma can generate a client; running migrate dev would try to create those tables again under a competing history. On a fresh project, migrate dev is how the tables would be created in the first place.

   </details>

3. <!-- q: mcq id="f3d28379" -->
   In `update`, `changes.available` is `undefined` (the client didn't send it). What does Prisma do?

   - [ ] Sets the column to NULL and fails on NOT NULL
   - [ ] Sets it to `false`, the default
   - [x] Ignores it and leaves the column unchanged
   - [ ] Throws, because every field must be sent

   <details><summary>Answer</summary>

   Prisma ignores `undefined` values in `data`. `false` is a real sent value and works; `undefined` means "not sent". That is what replaces [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|lesson 012]]'s hand-built `SET` list.

   </details>

4. <!-- q: gap id="a7aa913b" answers="BigInt" -->
   Prisma hands `bigint` ids to TypeScript as ___, so `toDish` must convert them back to the strings the rest of the app has always used.

   <details><summary>Answer</summary>

   `BigInt`. It also protects you: a leaked Prisma row would crash JSON serialisation on the `BigInt`, where `pg`'s string ids failed silently into the wrong type.

   </details>

5. <!-- q: open id="f1294225" -->
   `findById("1;DROP TABLE dishes")` reaches the Prisma menu repository (imagine route validation had a hole). Walk through what each line does.

   <details><summary>Answer</summary>

   The service's friendly checks may pass it along, but `parseId` tests `/^\d+$/`, fails, and `findById` returns `null` before any query is built — same outcome as the `pg` version's parameterised query matching nothing. No string reaches SQL at all, let alone as SQL.

   </details>

## Practice
<!-- bite: d1100516-e55b-485b-8bb2-58ac9f498570 -->

1. With query logging on, create a dish, patch its price, then patch only its `available` to `false`. Read the three SQL statements Prisma sent from the log. Write down, for the patch, which columns appear in the `SET` each time — and why the second patch's statement is shorter.
2. Call `findById("abc")` and `findById("999999")` from a scratch file through `createPrismaMenuRepository`. Both should give `null`, by two different paths. Say which path each took.

**Done when** the created dish comes back with a string `"id"`, the `available: false` patch sticks, deleting an ordered dish gives the same 409 as [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|lesson 012]], and you can read Prisma's SQL in the log like a newspaper.

## Before moving on
<!-- bite: a850b06c-307f-4da8-9cd4-46a386206a12 -->

The menu runs on Prisma; orders still run on the hand-written `pg` transaction from [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]]. The hard question 014 promised is next: the last plate, inside Prisma — plus relations, the N+1 count, and who owns migrations from now on.

**Next:** [[backend/frameworks/express/02-the-core-backend/014b-prisma-2-orders-relations-and-raw-sql|Optional 014b: Prisma 2]]. **Next (main track, anytime):** [[backend/frameworks/express/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]] — it continues from the `pg` repositories, so take the detour first or come back to it after.

## Related
<!-- bite: 1de07348-8a3c-4a88-80be-05f087b9d8da -->

- [[backend/frameworks/express/02-the-core-backend/014-do-you-need-an-orm|Do You Need an ORM?]]: the spectrum and the switch/stay signals
- [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]]: the `pg` repository this one replaces, line for line
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]: counting the queries `include` saves you from

## About this lesson
<!-- bite: 00de615d-d547-42fd-8dc8-8f28de0ea3c5 -->

- **Not run yet:** written on 2026-12-12 without executing the code (Prisma generate, the menu swap walk and the logged SQL are unverified). Listed in labs/README.md, "Labs not run yet", with live checks in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`: follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line and those rows.

**Level:** Intermediate, optional. Optional lesson 014a in [[backend/frameworks/express/index|Express]], part 1 of 2 on Prisma, taken after [[backend/frameworks/express/02-the-core-backend/014-do-you-need-an-orm|lesson 014]]. Written against Prisma 7 (`prisma.config.ts`, `@prisma/adapter-pg` over the `pg` 8 pool from [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|lesson 012]]) and PostgreSQL 17, on the tables from migrations 001/002. The orders repository, the last plate inside a Prisma transaction, and migration ownership are in 014b.
