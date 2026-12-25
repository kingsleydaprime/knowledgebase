---
id: 75d2ed4c-7e1e-4e16-80d1-a491a091ee19
---

# Data with PostgreSQL 2: The Pool and a Real Repository

**A repository on Postgres is a class with the same functions the menu repository already promises, but each one runs SQL against PostgreSQL instead of touching memory.**

## Before you start
<!-- bite: 7dca1000-1a9b-415d-9e99-d8f71ead3b86 -->

You should have the `dishes` and `orders` tables from [[backend/frameworks/nestjs/02-the-core-backend/012-data-with-postgres-1|Data with PostgreSQL 1]], with Mama's menu seeded and `npm run migrate` working.

You should have met the pieces this lesson wires by hand: feature modules and providers in [[backend/frameworks/nestjs/02-the-core-backend/006-folder-structure-and-modules|Folder Structure and Modules]], services that Nest injects in [[backend/frameworks/nestjs/02-the-core-backend/007-services|Services]], and DTO classes checked by the global `ValidationPipe` in [[backend/frameworks/nestjs/02-the-core-backend/008-dtos-and-pipes|DTOs and Pipes]].

After this lesson you will be able to:

1. Connect the app to Postgres with a connection pool that Nest provides once, and say why a pool beats a connection per request.
2. Write a repository class that meets the same `MenuRepository` interface on Postgres, mapping rows to our own shape.
3. Use placeholders for every value, and build a dynamic `UPDATE` from an allow-list, so SQL injection can't happen.

## What a repository on Postgres is
<!-- bite: 9dd62b0b-fe89-40d4-a422-8c37e6a9f334 -->

In part 1 we built the tables, but the app still ignores them. So how does a NestJS app talk to Postgres, quickly and safely, without the controllers and services noticing the change underneath? It is the same storekeeper the Services lesson described, with a real storeroom: `list`, `findById`, `create`, `update` and `remove` all stay, and each one now borrows a connection from a shared pool. Here the storekeeper becomes a class Nest manages: `@Injectable()`, handed the pool by the container, bound to its interface token in `MenuModule`.

This is part 2 of 3. We open the pool, write the menu repository, wire the menu feature to it, and see why the way values reach the SQL matters so much. Part 3 adds orders and fixes the last-plate race.

## Where we stopped
<!-- bite: ea18cbbd-c73b-4c00-8b28-bafac7be0506 -->

Part 1 left us with tables full of Mama's menu, and an app that ignores them. Opening a fresh connection for every request would work, slowly: each one takes tens of milliseconds, and Postgres struggles with hundreds open at once. And every query we write from now on takes values from the outside world, which is exactly where SQL injection comes from.

## Terms used in this lesson
<!-- bite: d762595b-798a-4e14-8f2c-fa9e170850e7 -->

1. **Connection**: This is an open line between your app and the database. Opening one takes time (tens of milliseconds), so you don't want to open a new one for every request.
2. **Connection pool**: This is a small set of connections the app opens once and reuses. A request borrows a connection, runs its queries, and gives it back. `pg.Pool` does this for us.
3. **Provider token**: This is the name Nest uses to look a thing up in its container when the thing to inject is an interface. Interfaces disappear when TypeScript compiles, so Nest cannot inject by interface type alone; a token string like `MENU_REPOSITORY` survives, and the module says which class provides it.
4. **Parameterised query**: This is a query where values are sent separately from the SQL text, as `$1`, `$2`. The database never mixes them into the SQL, so a value can never be run as SQL. This is what stops **SQL injection**.

## Step 1: the pool, as a Nest provider
<!-- bite: e5566dc2-1030-4bd8-8369-ad987e6ee734 -->

In Express the pool was a factory function called once. In Nest the same idea wears the container's clothes: a provider created by a factory, exported from a `@Global()` module in `shared/`, so every feature module can inject it without importing anything (the Folder Structure lesson's rule for infrastructure).

`src/shared/database/database.module.ts`:

```ts
import { Global, Logger, Module } from "@nestjs/common";
import { ConfigService } from "@nestjs/config";
import { Pool } from "pg";

export const PG_POOL = "PG_POOL";

@Global()
@Module({
  providers: [
    {
      provide: PG_POOL,
      useFactory: (config: ConfigService) => {
        const connectionString = config.get<string>("DATABASE_URL");
        if (!connectionString) throw new Error("DATABASE_URL is not set");
        const pool = new Pool({ connectionString, max: 10 });
        pool.on("error", (err) => {
          new Logger("DatabasePool").error("idle database connection failed", err);
        });
        return pool;
      },
      inject: [ConfigService],
    },
  ],
  exports: [PG_POOL],
})
export class DatabaseModule {}
```

`max: 10` means at most ten connections at once. If eleven requests need the database at the same instant, the eleventh waits a few milliseconds for one to be returned. That's a good thing: Postgres slows down badly with too many connections, and the pool protects it. ([[databases/index|Databases]] explains why.)

Import it once, in the composition root. `src/app.module.ts` (trimmed to the imports this subject has built so far):

```ts
@Module({
  imports: [ConfigModule.forRoot(), DatabaseModule, MenuModule],
})
export class AppModule {}
```

`DatabaseModule` is `@Global()`, so `MenuModule` and every later feature module inject `PG_POOL` without importing `DatabaseModule` again. The `pool.on("error", ...)` line matters more than it looks: a connection can die while it sits idle in the pool, and without a listener that error has nowhere to go.

## Seeing the pool
<!-- bite: 9da21b72-df13-407e-a424-e8afba8898f6 -->

Here is what `max: 10` means when the kitchen gets busy.

![A pool with max 10, provided once by NestJS in DatabaseModule: eleven requests need the database at once, ten borrow a connection and give it back, and the eleventh waits a few milliseconds for the first one returned](../../../images/ns-pool.svg)

## Step 2: the menu types, the DTOs and the token
<!-- bite: 54cdc9df-03c7-457d-81bf-0e8c14b47236 -->

First the contract the repository implements. `src/modules/menu/menu.types.ts`:

```ts
export interface Dish {
  id: string;
  name: string;
  priceNaira: number;
  available: boolean;
  portionsLeft: number;
}

export interface NewDish {
  name: string;
  priceNaira: number;
  portionsLeft: number;
}

export interface DishChanges {
  name?: string;
  priceNaira?: number;
  available?: boolean;
  portionsLeft?: number;
}

export interface MenuRepository {
  list(): Promise<Dish[]>;
  findById(id: string): Promise<Dish | null>;
  create(input: NewDish): Promise<Dish>;
  update(id: string, changes: DishChanges): Promise<Dish | null>;
  remove(id: string): Promise<boolean>;
}

export const MENU_REPOSITORY = "MENU_REPOSITORY";
```

The token deserves its sentence: `MenuRepository` is an interface, and interfaces are erased at compile time, so at runtime there is nothing for Nest to inject *by*. `MENU_REPOSITORY` is the runtime name. The service asks for the token; `MenuModule` decides which class answers it. That decision is the one line we will move in the optional ORM lessons.

The request shapes are DTO classes, checked by the global `ValidationPipe` from DTOs and Pipes (set once in `main.ts` in Project Setup, with `whitelist`, `forbidNonWhitelisted` and `transform`). `src/modules/menu/dto/create-dish.dto.ts`:

```ts
import { IsInt, IsNotEmpty, IsString, Length, Min } from "class-validator";

export class CreateDishDto {
  @IsString()
  @IsNotEmpty()
  @Length(1, 80)
  name: string;

  @IsInt()
  @Min(1)
  priceNaira: number;

  @IsInt()
  @Min(0)
  portionsLeft: number;
}
```

`src/modules/menu/dto/update-dish.dto.ts` — every field optional, so a PATCH sends only what changed:

```ts
import { IsBoolean, IsInt, IsOptional, IsString, Length, Min } from "class-validator";

export class UpdateDishDto {
  @IsOptional()
  @IsString()
  @IsNotEmpty()
  @Length(1, 80)
  name?: string;

  @IsOptional()
  @IsInt()
  @Min(1)
  priceNaira?: number;

  @IsOptional()
  @IsBoolean()
  available?: boolean;

  @IsOptional()
  @IsInt()
  @Min(0)
  portionsLeft?: number;
}
```

## Step 3: the menu repository, for real
<!-- bite: e907b3e2-72e6-4c3c-bb80-4675b18deb3a -->

`src/modules/menu/pg-menu.repository.ts`:

```ts
import { ConflictException, Inject, Injectable } from "@nestjs/common";
import type { Pool } from "pg";
import { PG_POOL } from "../../shared/database/database.module";
import type { Dish, DishChanges, MenuRepository, NewDish } from "./menu.types";

type DishRow = {
  id: string;
  name: string;
  price_naira: number;
  available: boolean;
  portions_left: number;
};

function toDish(row: DishRow): Dish {
  return {
    id: row.id,
    name: row.name,
    priceNaira: row.price_naira,
    available: row.available,
    portionsLeft: row.portions_left,
  };
}

const COLUMNS = {
  name: "name",
  priceNaira: "price_naira",
  available: "available",
  portionsLeft: "portions_left",
} as const;

@Injectable()
export class PgMenuRepository implements MenuRepository {
  constructor(@Inject(PG_POOL) private readonly pool: Pool) {}

  async list(): Promise<Dish[]> {
    const { rows } = await this.pool.query<DishRow>("SELECT * FROM dishes ORDER BY id");
    return rows.map(toDish);
  }

  async findById(id: string): Promise<Dish | null> {
    const { rows } = await this.pool.query<DishRow>(
      "SELECT * FROM dishes WHERE id = $1",
      [id],
    );
    return rows[0] ? toDish(rows[0]) : null;
  }

  async create(input: NewDish): Promise<Dish> {
    const { rows } = await this.pool.query<DishRow>(
      `INSERT INTO dishes (name, price_naira, portions_left)
       VALUES ($1, $2, $3)
       RETURNING *`,
      [input.name, input.priceNaira, input.portionsLeft],
    );
    return toDish(rows[0]);
  }

  async update(id: string, changes: DishChanges): Promise<Dish | null> {
    const sets: string[] = [];
    const values: unknown[] = [];
    for (const [field, column] of Object.entries(COLUMNS)) {
      const value = changes[field as keyof DishChanges];
      if (value !== undefined) {
        values.push(value);
        sets.push(`${column} = $${values.length}`);
      }
    }
    values.push(id);
    const { rows } = await this.pool.query<DishRow>(
      `UPDATE dishes SET ${sets.join(", ")} WHERE id = $${values.length} RETURNING *`,
      values,
    );
    return rows[0] ? toDish(rows[0]) : null;
  }

  async remove(id: string): Promise<boolean> {
    try {
      const result = await this.pool.query("DELETE FROM dishes WHERE id = $1", [id]);
      return result.rowCount === 1;
    } catch (err) {
      if ((err as { code?: string }).code === "23503") {
        throw new ConflictException(
          "This dish has orders, so it can't be deleted. Mark it unavailable instead.",
        );
      }
      throw err;
    }
  }
}
```

Go through it slowly. Each method does the same thing the in-memory version did, and the class satisfies the same `MenuRepository` interface. That's the promise from Services being kept — this time as a class Nest builds, with the pool handed to its constructor.

1. **`$1`, `$2`, ...** are placeholders. The values travel in the array beside the SQL. We **never** build SQL by pasting values in.
2. **`RETURNING *`** makes `INSERT` and `UPDATE` hand back the row they wrote, so we don't need a second query to read it.
3. **`toDish`** translates a database row (`price_naira`) into our TypeScript shape (`priceNaira`). The rest of the app never sees a database row.
4. **`id` is already text.** Postgres's `bigint` can hold numbers bigger than JavaScript can safely store, so `pg` hands them over as strings. Our ids were text all along, so nothing changes.
5. **`update`** builds `SET name = $1, price_naira = $2` from only the fields that were sent. Look where the column names come from: the `COLUMNS` constant **we** wrote, never from the request. The values still go through placeholders. That's the one safe way to build dynamic SQL.
6. **`remove`** catches Postgres error `23503`, "foreign key violation": the dish has orders pointing at it. We turn that into a clear 409 conflict with advice, instead of a 500.

One honest seam: throwing `ConflictException` from a repository couples it to HTTP. For this one translation — a database refusal the client must act on — it is the pragmatic choice, and the service layer still owns every other refusal. When repositories grow, the seam to revisit is translating codes into your own error types here and letting services throw.

## Why placeholders matter: SQL injection
<!-- bite: 9d7819ad-65ea-49b1-b924-80ca5d8d7a43 -->

Here's what you must never write:

```ts
// ☠ NEVER
this.pool.query(`SELECT * FROM dishes WHERE id = ${id}`);
```

Validation already checks that `id` is digits — well, in this lesson the DTOs check bodies, and the `:id` route parameter arrives as text. Imagine one route forgot. A request for `/v1/menu/1;DROP TABLE orders` puts that text straight into the SQL, and Postgres runs both statements. Every order is gone.

With `WHERE id = $1` and `[id]`, Postgres receives the SQL and the value **separately**. The value `1;DROP TABLE orders` is just a strange id that matches nothing. There's no way for a value to become SQL. Validation and placeholders together: two locks on the same door.

## Seeing the two ways
<!-- bite: c77a9093-de1b-4c4b-8d38-472e7b292449 -->

The same id, sent the two ways.

![SQL injection: pasting the id 1;drop table orders into the SQL text makes two statements and deletes every order, while a placeholder sends the SQL and the value separately and the value just matches no dish](../../../images/ns-injection.svg)

## Step 4: service, controller and the module binding
<!-- bite: de695ddc-0124-48d6-b59f-d3eba3fb9cb0 -->

The service keeps the business rules and asks the repository through the token — it never names `PgMenuRepository`, which is why swapping implementations later is one provider line. `src/modules/menu/menu.service.ts`:

```ts
import { Inject, Injectable, NotFoundException } from "@nestjs/common";
import type { CreateDishDto } from "./dto/create-dish.dto";
import type { UpdateDishDto } from "./dto/update-dish.dto";
import { MENU_REPOSITORY, type Dish, type MenuRepository } from "./menu.types";

@Injectable()
export class MenuService {
  constructor(
    @Inject(MENU_REPOSITORY) private readonly menuRepository: MenuRepository,
  ) {}

  list(): Promise<Dish[]> {
    return this.menuRepository.list();
  }

  async get(id: string): Promise<Dish> {
    const dish = await this.menuRepository.findById(id);
    if (!dish) throw new NotFoundException(`Dish ${id} not found`);
    return dish;
  }

  create(dto: CreateDishDto): Promise<Dish> {
    return this.menuRepository.create({
      name: dto.name,
      priceNaira: dto.priceNaira,
      portionsLeft: dto.portionsLeft,
    });
  }

  async update(id: string, dto: UpdateDishDto): Promise<Dish> {
    const dish = await this.menuRepository.update(id, dto);
    if (!dish) throw new NotFoundException(`Dish ${id} not found`);
    return dish;
  }

  async remove(id: string): Promise<void> {
    const removed = await this.menuRepository.remove(id);
    if (!removed) throw new NotFoundException(`Dish ${id} not found`);
  }
}
```

The controller only translates HTTP to service calls — zero business logic, as Controllers taught. Routes sit under the global `v1` prefix from Project Setup's `main.ts`. `src/modules/menu/menu.controller.ts`:

```ts
import { Body, Controller, Delete, Get, HttpCode, HttpStatus, Param, Patch, Post } from "@nestjs/common";
import type { CreateDishDto } from "./dto/create-dish.dto";
import type { UpdateDishDto } from "./dto/update-dish.dto";
import { MenuService } from "./menu.service";

@Controller("menu")
export class MenuController {
  constructor(private readonly menuService: MenuService) {}

  @Get()
  list() {
    return this.menuService.list();
  }

  @Get(":id")
  get(@Param("id") id: string) {
    return this.menuService.get(id);
  }

  @Post()
  create(@Body() dto: CreateDishDto) {
    return this.menuService.create(dto);
  }

  @Patch(":id")
  update(@Param("id") id: string, @Body() dto: UpdateDishDto) {
    return this.menuService.update(id, dto);
  }

  @Delete(":id")
  @HttpCode(HttpStatus.NO_CONTENT)
  remove(@Param("id") id: string) {
    return this.menuService.remove(id);
  }
}
```

And the binding — the one line this whole architecture exists for. `src/modules/menu/menu.module.ts`:

```ts
import { Module } from "@nestjs/common";
import { MENU_REPOSITORY } from "./menu.types";
import { MenuController } from "./menu.controller";
import { MenuService } from "./menu.service";
import { PgMenuRepository } from "./pg-menu.repository";

@Module({
  controllers: [MenuController],
  providers: [
    MenuService,
    { provide: MENU_REPOSITORY, useClass: PgMenuRepository },
  ],
})
export class MenuModule {}
```

Add `MenuModule` to `AppModule`'s imports (Step 1 showed it) and start the app: `npm run start:dev`, then `curl http://localhost:3000/v1/menu`. You should see Mama's seeded dishes, with `priceNaira` — never `price_naira`. That is `toDish` keeping its promise. Nothing in the service or controller knows Postgres exists.

## The NestJS and TypeScript in this lesson
<!-- bite: 8a4a606c-ce8f-4bb5-abf1-0adc6a139449 -->

1. **`@Inject(PG_POOL)` and `@Inject(MENU_REPOSITORY)`**: The constructor parameter's *type* (`Pool`, `MenuRepository`) is not enough, because Nest resolves injections at runtime and `MenuRepository` is an erased interface. The decorator names the token explicitly; the module's `providers` say what answers it.
2. **`useFactory` with `inject: [ConfigService]`**: A factory provider runs once, when Nest first needs the token. `inject` lists what to hand it. This is how a `pg.Pool` — not a Nest class at all — becomes a provider.
3. **`pool.query<DishRow>(...)`**: The `<DishRow>` tells TypeScript what each row looks like, so `rows[0].price_naira` is known to be a number. TypeScript can't check the database really returns that; it's a promise you make, like `as`. That's why `toDish` is in one place: one promise to keep.
4. **`as const`**: On `COLUMNS`, it tells TypeScript "these values will never change", so the types are the exact words (`"price_naira"`), not just `string`.
5. **`Object.entries(COLUMNS)`**: Gives the object's fields as a list of `[key, value]` pairs, so we can loop over them: `["priceNaira", "price_naira"]`, and so on.
6. **`(err as { code?: string }).code`**: Postgres errors carry a `code`, but a caught error is `unknown`. This assertion says "treat it as something that may have a `code`". The `?` keeps it honest: it might not.

## Your project so far
<!-- bite: bc3c757b-83f9-45ff-9ad6-12d8e9e7bc3e -->

```text
mama-put-api/
├── migrations/   001 · 002 · 003 (from part 1's practice)
└── src/
    ├── app.module.ts             ← imports ConfigModule.forRoot(), DatabaseModule, MenuModule
    ├── main.ts                   (unchanged: global prefix v1, ValidationPipe, exception filter)
    ├── shared/
    │   └── database/
    │       ├── database.module.ts   ← NEW: PG_POOL provider (max 10), @Global()
    │       ├── migrate.ts · seed.ts (from part 1)
    │       └── transaction.ts       (part 3)
    └── modules/
        └── menu/
            ├── menu.types.ts       ← NEW: Dish, MenuRepository, MENU_REPOSITORY token
            ├── pg-menu.repository.ts  ← NEW: the MenuRepository, on Postgres
            ├── menu.service.ts     ← NEW: business rules, asks by token
            ├── menu.controller.ts  ← NEW: /v1/menu routes, HTTP only
            ├── menu.module.ts      ← NEW: binds MENU_REPOSITORY to PgMenuRepository
            └── dto/
                ├── create-dish.dto.ts   ← NEW
                └── update-dish.dto.ts   ← NEW
```

## Common mistakes
<!-- bite: 3c55a366-8334-4f87-bc8f-b8b61b86d2ed -->

1. **Pasting values into SQL.** `` `WHERE id = ${id}` `` is SQL injection waiting to happen. Always `$1` and an array.
2. **A new connection per request.** Use the pool. Opening connections is slow, and Postgres falls over with too many.
3. **Letting database rows leak out.** If a route sends `price_naira`, a row escaped the repository. Map every row.
4. **Injecting the interface by type alone.** `constructor(private repo: MenuRepository)` fails at startup with a container error — interfaces are erased. Inject the token: `@Inject(MENU_REPOSITORY)`.

## Check your understanding
<!-- bite: 34a74cd4-bc6d-4cbf-bf7a-442edcbb3113 -->

Try each one before you open the answer.

1. <!-- q: open id="edaa844b" -->
   Postgres stores `id` as `bigint`, but `pg` hands it to us as text like `"1"`. Why, and why doesn't that break Mama Put API?

   <details><summary>Answer</summary>

   `bigint` can hold numbers bigger than JavaScript can store exactly, so `pg` returns them as strings to be safe. Our ids were already text everywhere (they arrive from the URL as text, and the types say `string`), so nothing changes.

   </details>

2. <!-- q: mcq id="700d622c" -->
   A pool has `max: 10`. Fifteen requests need the database at the same moment. What happens?

   - [x] Ten run, five wait for a connection to be returned
   - [ ] All fifteen get their own connection
   - [ ] Five get a 500 error
   - [ ] The pool opens five more connections for them

   <details><summary>Answer</summary>

   Ten borrow a connection; the other five wait until connections are given back. The wait is short, and it protects Postgres from too many connections.

   </details>

3. <!-- q: mcq id="bd05411c" -->
   Which of these is safe to send to Postgres?

   - [x] `this.pool.query("SELECT * FROM dishes WHERE name = $1", [name])`
   - [ ] a template string that pastes `name` between quotes in the SQL text
   - [ ] `this.pool.query("SELECT * FROM dishes WHERE name = '" + name + "'")`
   - [ ] `JSON.stringify(name)` pasted into the SQL text

   <details><summary>Answer</summary>

   Only the placeholder version keeps the value apart from the SQL text.

   </details>

4. <!-- q: open id="2a1a527b" -->
   A client sends `PATCH /v1/menu/1` with the body `{"price_naira; DROP TABLE dishes": 1}`. What happens, and what are the two locks that stop it?

   <details><summary>Answer</summary>

   The global `ValidationPipe` (with `forbidNonWhitelisted`) refuses the unknown field with a 400 before the service runs. Even if it got through, the repository only takes column names from its own `COLUMNS` list, so the strange key is never put into the SQL.

   </details>

5. <!-- q: gap id="8a27eb18" answers="row" -->
   A route answers with `price_naira` in its JSON. That means a database ___ escaped the repository without being mapped to our own shape.

   <details><summary>Answer</summary>

   A row. `toDish` should turn every row into a `Dish` before it leaves the repository.

   </details>

## Practice
<!-- bite: f1c976b3-3b67-4362-9ab8-3048cf86b04a -->

1. Carry part 1's `description` column all the way through: the DTOs (optional, at most 300 characters), the `Dish`/`NewDish` types, `toDish`, `COLUMNS` and the insert.
2. With the app running (`npm run start:dev`), create a dish with a description by `POST /v1/menu`, then `GET /v1/menu` and find it.
3. Request `GET /v1/menu/1;DROP%20TABLE%20orders` (URL-encoded) and note the status.

**Done when** the new dish comes back with its description, the strange id answers 404, and `SELECT count(*) FROM orders` in `psql` still works.

## Before moving on
<!-- bite: 3c3d0725-0b6d-4fba-9481-b9fdde1b56ac -->

The menu has a real repository on Postgres, behind the same interface a memory storekeeper would implement, wired by one provider line in `MenuModule`, and no value can ever become SQL.

One job is left, and it hides the hardest bug in this subject so far: orders. Two customers ordering the last plate at the same moment must not both succeed. The menu feature also still has no protection on its write routes — that comes with auth and guards in Part 3, who can do what.

**Next:** [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|Data with PostgreSQL 3: The Last Plate]]. A conditional `UPDATE` and a transaction make sure the last plate goes to one customer, and one line in `AppModule`'s imports switches orders on.

## Related
<!-- bite: bb04b7f5-562b-414b-b878-4b87cd71f4ef -->

- [[backend/05-database-internals/12-the-connection-pool/index|The Connection Pool]]: pools measured, leaks and all
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]: what a query library or ORM changes
- [[backend/frameworks/nestjs/02-the-core-backend/012-data-with-postgres-1|Previous: Data with PostgreSQL 1]]

## About this lesson
<!-- bite: 3a343814-78cc-4c41-bc9e-41b4e6b90bee -->

- **Not run yet:** written on 2026-12-12 without executing the code (the `DatabaseModule` factory, the menu feature wiring and the curl walks are unverified). Listed in labs/README.md, "Labs not run yet", with live checks in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`: follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line and those rows.

**Level:** Intermediate. Part 2 of 3 on PostgreSQL, in [[backend/frameworks/nestjs/index|NestJS]]. Covers the `PG_POOL` provider in a global `DatabaseModule`, a Postgres repository class behind the `MENU_REPOSITORY` token, DTO validation, row mapping, parameterised queries and SQL injection, safe dynamic `UPDATE`s, and foreign-key errors as conflicts. Written against `pg` 8 and PostgreSQL 17.
