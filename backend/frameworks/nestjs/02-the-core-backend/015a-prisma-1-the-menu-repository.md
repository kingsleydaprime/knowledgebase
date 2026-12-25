---
id: 81c30995-7061-4320-aa26-49df61d560bf
---

# Optional 015a: Prisma 1 — The Menu Repository

**Prisma is a schema-first ORM: you describe your models in a schema file, and it generates a typed client and the SQL migrations from it.**

## Before you start
<!-- bite: 000416a4-1955-42ff-9726-b3173270d270 -->

You should have [[backend/frameworks/nestjs/02-the-core-backend/015-do-you-need-an-orm|Do You Need an ORM?]] and the finished project from [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|Data with PostgreSQL 3]]: the `PG_POOL` provider in `DatabaseModule`, `PgMenuRepository` bound to `MENU_REPOSITORY` in `MenuModule`, tables created by your own migrations in `migrations/001` and `002`.

After this lesson you will be able to:

1. Describe the existing tables in `prisma/schema.prisma` — models that match migrations 001/002, not new ones.
2. Generate a Prisma 7 client with `prisma.config.ts`, and wire it as a `PrismaService` in a global `PrismaModule`, reusing the pool you already have.
3. Implement `MenuRepository` with Prisma, mapping `BigInt` ids and Prisma error codes back into your own shapes and errors.
4. Swap the provider line in `MenuModule` and prove the API behaves exactly as before.

## What Prisma is, in this lesson
<!-- bite: e9558d57-eea1-4999-b73b-8881b4e7efa3 -->

[[backend/frameworks/nestjs/02-the-core-backend/015-do-you-need-an-orm|Lesson 015]] put Prisma at the far end of the spectrum. What does that look like inside Mama Put's Nest modules? There are three moving parts you will touch: a **schema file** describing your models, a **generated client** built from that schema (typed methods like `prisma.dish.findMany`), and **Prisma Migrate** for turning schema changes into SQL migrations. Our tables already exist, created by [[backend/frameworks/nestjs/02-the-core-backend/012-data-with-postgres-1|lesson 012]]'s runner. So in this detour the schema file is a *description* of migrations 001/002, the client is generated from it, and Migrate stays in its box until the last section of 015b, where we decide who owns the table history from now on.

## Where we stopped
<!-- bite: 306461f9-4706-4229-b5b3-f8e0d1b12d51 -->

The app runs on `pg`: `DatabaseModule` provides `PG_POOL` once (max 10), `PgMenuRepository` and `PgOrdersRepository` are bound to their tokens in `MenuModule` and `OrdersModule`. The pool is about to do double duty — Prisma's Postgres adapter runs on a `pg.Pool`, so the same ten connections serve both repositories while you compare them.

## Terms used in this lesson
<!-- bite: 6ea71ecd-294f-409f-bf95-6e745a113d6a -->

1. **Model**: This is Prisma's word for one table described in the schema — `Dish`, `Order`. A model becomes generated client methods (`dish.findMany`, `order.create`) and a generated row type.
2. **Generated client**: This is the TypeScript client `prisma generate` writes from your schema into `src/generated/prisma/`. It is regenerated on every schema change and never edited by hand; it is gitignored.
3. **Adapter**: This is Prisma 7's connection layer. `PrismaPg` from `@prisma/adapter-pg` runs Prisma over an ordinary `pg.Pool` — the pool from [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|lesson 013]], not a second set of connections.
4. **Known request error**: This is Prisma's error class for database answers it understands, carrying a code like `P2003` (foreign key failed) or `P2025` (record not found). Your repository translates these into your own errors, exactly as [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|lesson 013]] translated Postgres `23503`.

## Step 1: install, and the Prisma 7 setup notes
<!-- bite: 45388024-3703-4fd8-bf40-b4c64d56ef61 -->

```bash
npm install @prisma/client @prisma/adapter-pg
npm install --save-dev prisma
```

Prisma 7 changed how configuration works, and the next three steps are the setup this subject's author collected from real projects — kept here, where they belong, instead of in the main track:

1. The connection URL no longer goes in the schema file; it lives in `prisma.config.ts` (Step 2).
2. The generated client lands in your source tree, and for Nest's CommonJS build it needs `moduleFormat = "cjs"` or you get `exports is not defined` at runtime (Step 3).
3. The client is held by a `PrismaService extends PrismaClient` in a `@Global()` `PrismaModule` — shared infrastructure, imported once in `AppModule` (Step 4).

Add `src/generated/` and `.env` to `.gitignore` — generated code is build output, like `node_modules`.

The commands you will reach for, now and in 015b:

```bash
npx prisma validate                      # check the schema for errors before migrating
npx prisma generate                      # regenerate the client after any schema change
npx prisma migrate dev --name init       # create + apply a migration (development only)
npx prisma migrate deploy                # apply finished migrations (production/CI, creates none)
npx prisma studio                        # a visual database browser at localhost:5555
```

`migrate dev` creates a new migration file from your schema changes and applies it — development only. `migrate deploy` only applies migration files that already exist; it never invents one, which is what production runs. And after any schema change: generate, or your TypeScript types are stale. (If you run `npx prisma init` on a fresh project it creates the `prisma/` folder and writes `DATABASE_URL` into `.env`; our `.env` already has one, so skip that step here.)

## Step 2: tell Prisma where the schema and database are
<!-- bite: 60e1a96c-4d47-4c72-9364-3291895ec716 -->

Prisma 7 reads its configuration from `prisma.config.ts` in the project root:

```ts
// prisma.config.ts
import * as path from "node:path";
import { defineConfig } from "prisma/config";

export default defineConfig({
  schema: path.join("prisma", "schema.prisma"),
  datasource: { url: process.env.DATABASE_URL },
});
```

Two things to notice. There is **no datasource block in the schema file** — Prisma 7 rejects one; the URL lives here. And the Prisma CLI reads `.env` itself, so `npx prisma generate` finds `DATABASE_URL` without any flag.

## Step 3: describe the tables you already have
<!-- bite: 64ddf537-15c0-4493-a060-1383a66df24a -->

`prisma/schema.prisma`:

```prisma
generator client {
  provider     = "prisma-client-js"
  output       = "../src/generated/prisma"
  moduleFormat = "cjs"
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
2. **`moduleFormat = "cjs"`** — the critical line for Nest. Prisma 7 defaults to ESM output; Nest's starter compiles to CommonJS, and without this line the generated client dies at runtime with `exports is not defined`. It costs one line to keep and a confusing evening to rediscover.
3. **Ids are `BigInt`.** [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|Lesson 013]] met this: `bigint` can outgrow JavaScript's safe integers, so `pg` handed them over as strings and Prisma hands them over as `BigInt`. Mapping them to our `string` ids is `toDish`'s job, in about ten lines.
4. **`autoincrement()`** tells Prisma "the database generates this id; I will not send one" — which is how [[backend/frameworks/nestjs/02-the-core-backend/012-data-with-postgres-1|lesson 012]]'s `GENERATED ALWAYS AS IDENTITY` wants it anyway.
5. **The `CHECK`s stay behind.** `price_naira > 0`, `status IN (...)`, the name length — Prisma's schema has no way to say those, and the tables already have them from 002. The database remains the guard of last resort; the schema file simply doesn't restate every guard.
6. **`onDelete: Restrict`** mirrors the foreign key: a dish with orders cannot be deleted. In [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|lesson 013]] that surfaced as Postgres error `23503`; in Prisma it surfaces as code `P2003`. Same fact, new accent.

Generate the client — and *only* generate it:

```bash
npx prisma generate
```

Do not run `prisma migrate dev` here. On a fresh project that command creates the tables from the schema. Our tables exist, with a history your runner owns; right now we are describing them, not creating them. Who owns the history from now on is a decision for 015b.

## Seeing the shape of it
<!-- bite: d4cc60b4-1331-42ec-a142-eeff5e576438 -->

The schema becomes a client, the client becomes a repository, and the repository is the same token the services already use.

![Prisma in NestJS: schema.prisma describes the same dishes and orders tables as migrations 001 and 002, prisma generate builds a typed client, PrismaService in the global PrismaModule runs it on your pool, and a Prisma menu repository implements the same MENU_REPOSITORY token, so one provider line in MenuModule is the whole swap](../../../images/ns-prisma-map.svg)

## Step 4: PrismaService, in a global PrismaModule
<!-- bite: ca171392-f72f-44c6-ae24-89e52a77a9ef -->

The held-client pattern, adapted to the pool you already built. `src/shared/prisma/prisma.service.ts`:

```ts
import { Inject, Injectable, type OnModuleDestroy, type OnModuleInit } from "@nestjs/common";
import { PrismaPg } from "@prisma/adapter-pg";
import type { Pool } from "pg";
import { PrismaClient } from "../../generated/prisma/client";
import { PG_POOL } from "../database/database.module";

@Injectable()
export class PrismaService extends PrismaClient implements OnModuleInit, OnModuleDestroy {
  constructor(@Inject(PG_POOL) pool: Pool) {
    const adapter = new PrismaPg(pool);
    super({
      adapter,
      log: process.env.NODE_ENV === "development" ? ["query"] : [],
    });
  }

  async onModuleInit() {
    await this.$connect();
  }

  async onModuleDestroy() {
    await this.$disconnect();
  }
}
```

`src/shared/prisma/prisma.module.ts`:

```ts
import { Global, Module } from "@nestjs/common";
import { PrismaService } from "./prisma.service";

@Global()
@Module({
  providers: [PrismaService],
  exports: [PrismaService],
})
export class PrismaModule {}
```

Import it once in `AppModule` — `@Global()` makes `PrismaService` injectable everywhere, exactly like `DatabaseModule`. Two adaptations from the original setup notes, both because [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|lesson 013]] now exists: the pool is *injected* (`PG_POOL`) instead of built inside the constructor, so Prisma and the `pg` repositories share one set of ten connections; and the log line is the habit from 015 — in development, a page printing hundreds of query lines is your N+1 warning, read from the console.

One inheritance from those notes worth keeping visible: if your database is a *managed* one that demands SSL (Aiven and similar), the pool itself needs SSL options — build them where `PG_POOL` is created in `DatabaseModule`, e.g. `ssl: { rejectUnauthorized: false }`. That flag disables certificate checking, so it belongs only where your provider truly requires it; our local Docker Postgres needs neither.

## Step 5: the menu repository, made by Prisma
<!-- bite: dd1cce9a-5791-41ee-a382-ad885572865f -->

`src/modules/menu/prisma-menu.repository.ts`:

```ts
import { ConflictException, Injectable } from "@nestjs/common";
import { Prisma, type Dish as PrismaDish } from "../../generated/prisma/client";
import type { PrismaService } from "../../shared/prisma/prisma.service";
import type { Dish, MenuRepository, NewDish, DishChanges } from "./menu.types";

function toDish(row: PrismaDish): Dish {
  return {
    id: row.id.toString(),
    name: row.name,
    priceNaira: row.priceNaira,
    available: row.available,
    portionsLeft: row.portionsLeft,
  };
}

// Route params arrive as text; a repository should not throw a SyntaxError on
// junk: BigInt("abc") throws, so guard here.
function parseId(id: string): bigint | null {
  return /^\d+$/.test(id) ? BigInt(id) : null;
}

@Injectable()
export class PrismaMenuRepository implements MenuRepository {
  constructor(private readonly prisma: PrismaService) {}

  async list(): Promise<Dish[]> {
    const rows = await this.prisma.dish.findMany({ orderBy: { id: "asc" } });
    return rows.map(toDish);
  }

  async findById(id: string): Promise<Dish | null> {
    const pk = parseId(id);
    if (pk === null) return null;
    const row = await this.prisma.dish.findUnique({ where: { id: pk } });
    return row ? toDish(row) : null;
  }

  async create(input: NewDish): Promise<Dish> {
    const row = await this.prisma.dish.create({
      data: { name: input.name, priceNaira: input.priceNaira, portionsLeft: input.portionsLeft },
    });
    return toDish(row);
  }

  async update(id: string, changes: DishChanges): Promise<Dish | null> {
    const pk = parseId(id);
    if (pk === null) return null;
    try {
      const row = await this.prisma.dish.update({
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
  }

  async remove(id: string): Promise<boolean> {
    const pk = parseId(id);
    if (pk === null) return false;
    try {
      await this.prisma.dish.delete({ where: { id: pk } });
      return true;
    } catch (err) {
      if (err instanceof Prisma.PrismaClientKnownRequestError) {
        if (err.code === "P2003") {
          throw new ConflictException(
            "This dish has orders, so it can't be deleted. Mark it unavailable instead.",
          );
        }
        if (err.code === "P2025") return false;
      }
      throw err;
    }
  }
}
```

Stand back and compare with [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|lesson 013]]'s `pg` version. Gone: the pool queries, the `COLUMNS` allow-list, the hand-built `SET` list. New: mapping errors instead of rows (`P2025` → "no such dish", `P2003` → the same 409 you built from `23503`), and `BigInt` in place of string ids at the boundary. The class is `@Injectable()` and asks for `PrismaService` by type — a concrete class, exported by a global module, so type injection works and no `@Inject` token is needed for it.

One subtle delight in `update`: fields left `undefined` in `changes` are simply not updated — Prisma ignores `undefined` in `data`. Compare the `pg` version, which had to build its `SET` list field by field. `available: false` works here, because `false` is a value and `undefined` is the absence of one. Remember that distinction; every ORM draws it somewhere.

## Step 6: one provider line in MenuModule
<!-- bite: ccbc0864-0718-4c62-8731-147b023995df -->

`src/modules/menu/menu.module.ts` — the class behind the token changes; the token, the service and the controller do not:

```ts
providers: [
  MenuService,
  { provide: MENU_REPOSITORY, useClass: PrismaMenuRepository },
],
```

Mixed repositories are fine and normal: the menu can run on Prisma while orders still run on the hand-written transaction from [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|lesson 014]], both over the same pool. Restart with `npm run start:dev` and walk the menu routes under `/v1/menu`: list, get one, create, patch `available` to `false`, try to delete a dish that has orders and enjoy the same 409, now arriving via `P2003`.

With `NODE_ENV=development` (the `.env` from Project Setup already sets it) the console fills with the SQL Prisma sent. Read a few lines. That log is your window into the dishwasher from 015 — keep it on while you learn, in every ORM.

## The NestJS and TypeScript in this lesson
<!-- bite: 0c843a90-6df7-4584-aebf-700f50cdc57c -->

1. **`PrismaService extends PrismaClient`**: The service *is* the client — `this.prisma.dish` in the repository is inherited. Nest manages its lifecycle (`onModuleInit` connects, `onModuleDestroy` disconnects) because the class is a provider, not a loose instance.
2. **`type Dish as PrismaDish`**: The generated client exports a `Dish` type per model. We alias it on import so it never collides with our own `Dish`, and `toDish` keeps the boundary: Prisma rows in, our `Dish` out.
3. **`row.id.toString()`**: A Prisma `BigInt` cannot be JSON-serialised — if a raw Prisma row ever reached a controller's return value, the response would die. Mapping at the repository edge is what makes that impossible.
4. **`err instanceof Prisma.PrismaClientKnownRequestError`**: Prisma errors are values with codes, like Postgres's. `instanceof` narrows the caught `unknown` to the class that has `.code`.

## Your project so far
<!-- bite: 20890793-9227-4810-9837-1367e93e83a6 -->

```text
mama-put-api/
├── prisma/
│   └── schema.prisma            ← NEW: Dish and Order, describing migrations 001/002
├── prisma.config.ts             ← NEW: schema path + DATABASE_URL (Prisma 7)
├── src/
│   ├── generated/prisma/        ← NEW (gitignored): the generated client — never edit
│   ├── shared/
│   │   ├── database/            (unchanged: pool, transaction, migrate, seed)
│   │   └── prisma/
│   │       ├── prisma.service.ts   ← NEW: PrismaClient on the PG_POOL, log in development
│   │       └── prisma.module.ts    ← NEW: @Global(), imported once in AppModule
│   ├── modules/
│   │   ├── menu/
│   │   │   ├── pg-menu.repository.ts        (kept)
│   │   │   ├── prisma-menu.repository.ts    ← NEW: the same MenuRepository, made by Prisma
│   │   │   └── menu.module.ts               ← MENU_REPOSITORY now bound to PrismaMenuRepository
│   │   └── orders/                          (unchanged until 015b)
│   └── app.module.ts                ← PrismaModule added to imports
```

## Common mistakes
<!-- bite: 6a02c5d7-7104-4aa9-8319-959b24c5ade7 -->

1. **Running `prisma migrate dev` against this database.** It wants to create tables that exist, under a history that isn't yours. Generate only, here; migrations are decided in 015b.
2. **Putting the datasource URL in `schema.prisma`.** Prisma 7 moved it to `prisma.config.ts` and errors if you don't.
3. **Forgetting `moduleFormat = "cjs"`.** Nest's CommonJS build plus Prisma's ESM default output is the `exports is not defined` crash from the setup notes. One line, kept forever.
4. **Leaking Prisma rows or `BigInt`s.** A controller returning a raw Prisma object dies on JSON serialisation, and `price_naira` leaking means the boundary broke. `toDish`, always.
5. **Editing `src/generated/`.** It is regenerated. Change the schema, run `prisma generate`, repeat.
6. **Leaving `log: ["query"]` on in production.** You will flood your logs with every SQL statement — and possibly values you would rather not store.

## Check your understanding
<!-- bite: ab0f5cd2-5c67-4ebd-9d29-65e043d7d766 -->

Try each one before you open the answer.

1. <!-- q: mcq id="d3188184" -->
   A client asks to delete a dish that has orders. The `pg` repository caught Postgres error `23503`. The Prisma repository catches:

   - [ ] `P2025`
   - [x] `P2003`
   - [ ] `23503`, unchanged
   - [ ] A thrown `SyntaxError` from `BigInt(id)`

   <details><summary>Answer</summary>

   `P2003` — Prisma's code for a failed foreign key constraint, the same fact as Postgres `23503` in a Prisma accent. `P2025` is "record not found" (updating or deleting a missing dish).

   </details>

2. <!-- q: open id="458e806d" -->
   Why does this lesson run `prisma generate` but never `prisma migrate dev`?

   <details><summary>Answer</summary>

   The tables already exist, created by [[backend/frameworks/nestjs/02-the-core-backend/012-data-with-postgres-1|lesson 012]]'s own migration runner. The schema file describes them so Prisma can generate a client; running migrate dev would try to create those tables again under a competing history. On a fresh project, migrate dev is how the tables would be created in the first place.

   </details>

3. <!-- q: mcq id="94f6cb9c" -->
   In `update`, `changes.available` is `undefined` (the client didn't send it). What does Prisma do?

   - [ ] Sets the column to NULL and fails on NOT NULL
   - [ ] Sets it to `false`, the default
   - [x] Ignores it and leaves the column unchanged
   - [ ] Throws, because every field must be sent

   <details><summary>Answer</summary>

   Prisma ignores `undefined` values in `data`. `false` is a real sent value and works; `undefined` means "not sent". That is what replaces [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|lesson 013]]'s hand-built `SET` list.

   </details>

4. <!-- q: gap id="c0db68b5" answers="BigInt" -->
   Prisma hands `bigint` ids to TypeScript as ___, so `toDish` must convert them back to the strings the rest of the app has always used.

   <details><summary>Answer</summary>

   `BigInt`. It also protects you: a leaked Prisma row would crash JSON serialisation on the `BigInt`, where `pg`'s string ids failed silently into the wrong shape.

   </details>

5. <!-- q: open id="af8437f9" -->
   `GET /v1/menu/1;DROP%20TABLE%20dishes` reaches the Prisma menu repository (imagine the route had a hole). Walk through what each layer does.

   <details><summary>Answer</summary>

   The controller passes the text to `MenuService.get`, which calls `findById`. `parseId` tests `/^\d+$/`, fails, and the repository returns `null` before any query is built; the service throws 404. Same outcome as the `pg` version's parameterised query matching nothing. No string reaches SQL at all, let alone as SQL.

   </details>

## Practice
<!-- bite: 05329a9f-d02c-4fd9-af1c-cdbfab71f726 -->

1. With query logging on, create a dish, patch its price, then patch only its `available` to `false`. Read the three SQL statements Prisma sent from the log. Write down, for the patch, which columns appear in the `SET` each time — and why the second patch's statement is shorter.
2. Request `GET /v1/menu/abc` and `GET /v1/menu/999999`. Both answer 404, by two different paths inside the repository. Say which path each took, from the code.

**Done when** the created dish comes back with a string `"id"`, the `available: false` patch sticks, deleting an ordered dish gives the same 409 as [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|lesson 013]], and you can read Prisma's SQL in the log like a newspaper.

## Before moving on
<!-- bite: 33ea0302-223b-4df7-ae13-b61aaaf58cd6 -->

The menu runs on Prisma; orders still run on the hand-written `pg` transaction from [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|lesson 014]]. The hard question 015 promised is next: the last plate, inside Prisma — plus relations, the N+1 count, and who owns migrations from now on.

**Next:** [[backend/frameworks/nestjs/02-the-core-backend/015b-prisma-2-orders-relations-and-raw-sql|Optional 015b: Prisma 2]]. **Next (main track, anytime):** [[backend/frameworks/nestjs/02-the-core-backend/016-database-design-patterns|Database Design Patterns]] — it continues from the `pg` repositories, so take the detour first or come back to it after.

## Related
<!-- bite: 3627afcd-9dfc-4bbd-a693-a285f4a9b22f -->

- [[backend/frameworks/nestjs/02-the-core-backend/015-do-you-need-an-orm|Do You Need an ORM?]]: the spectrum and the switch/stay signals
- [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|Data with PostgreSQL 2]]: the `pg` repository this one replaces, line for line
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]: counting the queries `include` saves you from

## About this lesson
<!-- bite: bfaf8672-0f13-43de-91d8-be5f2bf72725 -->

- **Not run yet:** written on 2026-12-12 without executing the code (Prisma generate, the `PrismaService` wiring on the shared pool, the menu swap walk and the logged SQL are unverified). Listed in labs/README.md, "Labs not run yet", with live checks in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`: follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line and those rows.

**Level:** Intermediate, optional. Optional lesson 015a in [[backend/frameworks/nestjs/index|NestJS]], part 1 of 2 on Prisma, taken after [[backend/frameworks/nestjs/02-the-core-backend/015-do-you-need-an-orm|lesson 015]]. Written against Prisma 7 (`prisma.config.ts`, `@prisma/adapter-pg` over the `PG_POOL` from [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|lesson 013]], `moduleFormat = "cjs"` for Nest's CommonJS build) and PostgreSQL 17, on the tables from migrations 001/002. This lesson keeps the old *Prisma Setup* lesson's id and its setup content (Prisma 7 config, the CJS generator line, `PrismaService`/`PrismaModule`, `migrate dev` versus `migrate deploy`), folded to the standard; the older Nest lessons that still inject `PrismaService` as if Prisma were the main track are backlog, recorded in `mentor.md`. The orders repository, the last plate inside a Prisma transaction, and migration ownership are in 015b.
