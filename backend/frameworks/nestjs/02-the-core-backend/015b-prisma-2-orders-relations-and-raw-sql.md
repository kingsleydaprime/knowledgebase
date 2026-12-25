---
id: 4879a739-3264-47de-a965-8e0160312691
---

# Optional 015b: Prisma 2 — Orders, Relations and Raw SQL

**The Prisma orders repository is the orders repository rewritten on Prisma, so it takes the last plate safely the way [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|lesson 014]]'s hand-written transaction did.**

## Before you start
<!-- bite: 3940e789-9dd4-4cf4-8d81-63bead836021 -->

You should have [[backend/frameworks/nestjs/02-the-core-backend/015a-prisma-1-the-menu-repository|Optional 015a: Prisma 1]] done: schema generated, `PrismaService` wired onto the pool in a global `PrismaModule`, menu bound to `PrismaMenuRepository`, orders still on `pg`, query log readable in development.

After this lesson you will be able to:

1. Place an order in an interactive Prisma transaction with a guarded `updateMany`, where a count of zero means "too late".
2. Spot the one guarantee that version loses — the price read — and restore it with `$queryRaw`, keeping the exact statement from [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|lesson 014]].
3. Load orders with their dishes using `include`, and count queries in the log to prove you have not built an N+1.
4. Decide who owns migrations now, and baseline an existing database into Prisma Migrate without dropping anything.

## What the Prisma orders repository is
<!-- bite: ee319363-da3d-46d1-a3a6-8395414806b6 -->

The menu runs on Prisma; orders still run on [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|lesson 014]]'s transaction. Can Prisma carry the last plate? [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|Lesson 014]]'s hand-written `pg` transaction holds the guarded `UPDATE`, the price read inside the transaction, the whole careful dance. It gets built twice: first the idiomatic Prisma way (a guarded `updateMany` inside an interactive transaction), then the version that keeps [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|lesson 014]]'s price guarantee word for word (`$queryRaw`). Along the way: relations with `include`, counted in the log, and who owns your migrations from now on.

## Where we stopped
<!-- bite: 3d70e8e8-bef0-4e6b-826a-09809f99a9c0 -->

`MenuModule` binds `MENU_REPOSITORY` to `PrismaMenuRepository`; `OrdersModule` still binds `ORDERS_REPOSITORY` to `PgOrdersRepository`. Both run over the same `PG_POOL` — the `pg` orders repository borrows connections directly, Prisma borrows them through its adapter. The orders repository still has [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|lesson 014]]'s transaction: conditional `UPDATE ... RETURNING price_naira`, then the insert, all on one borrowed connection through `inTransaction`.

## Step 1: the orders repository, the Prisma way
<!-- bite: 0df189d7-e3a3-4196-a732-ef423b2f8049 -->

`src/modules/orders/prisma-orders.repository.ts`:

```ts
import { Injectable } from "@nestjs/common";
import { Prisma, type Order as PrismaOrder } from "../../generated/prisma/client";
import type { PrismaService } from "../../shared/prisma/prisma.service";
import type { Order, OrdersRepository, OrderStatus } from "./orders.types";

function toOrder(row: PrismaOrder): Order {
  return {
    id: row.id.toString(),
    dishId: row.dishId.toString(),
    quantity: row.quantity,
    totalNaira: row.totalNaira,
    status: row.status as OrderStatus,
    createdAt: row.createdAt.toISOString(),
  };
}

function parseId(id: string): bigint | null {
  return /^\d+$/.test(id) ? BigInt(id) : null;
}

@Injectable()
export class PrismaOrdersRepository implements OrdersRepository {
  constructor(private readonly prisma: PrismaService) {}

  async placeTakingPortions(dishId: string, quantity: number): Promise<Order | null> {
    const pk = parseId(dishId);
    if (pk === null) return null;

    return this.prisma.$transaction(async (tx) => {
      const dish = await tx.dish.findUnique({ where: { id: pk } });
      if (!dish) return null;

      const taken = await tx.dish.updateMany({
        where: { id: pk, available: true, portionsLeft: { gte: quantity } },
        data: { portionsLeft: { decrement: quantity } },
      });
      if (taken.count === 0) return null;

      const row = await tx.order.create({
        data: { dishId: pk, quantity, totalNaira: dish.priceNaira * quantity, status: "pending" },
      });
      return toOrder(row);
    });
  }

  async findById(id: string): Promise<Order | null> {
    const pk = parseId(id);
    if (pk === null) return null;
    const row = await this.prisma.order.findUnique({ where: { id: pk } });
    return row ? toOrder(row) : null;
  }

  async updateStatus(id: string, status: OrderStatus): Promise<Order | null> {
    const pk = parseId(id);
    if (pk === null) return null;
    try {
      const row = await this.prisma.order.update({ where: { id: pk }, data: { status } });
      return toOrder(row);
    } catch (err) {
      if (err instanceof Prisma.PrismaClientKnownRequestError && err.code === "P2025") return null;
      throw err;
    }
  }
}
```

Swap the provider line in `OrdersModule` — `{ provide: ORDERS_REPOSITORY, useClass: PgOrdersRepository }` becomes `useClass: PrismaOrdersRepository` — restart, and run [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|lesson 014]]'s race again: two orders, one plate. One gets `201`, the other `422`, every time. Look at why: `updateMany` with `portionsLeft: { gte: quantity }` *is* [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|lesson 014]]'s conditional `UPDATE`, wearing Prisma clothes. The condition and the change are still one statement on one row, so Postgres still locks the row and re-checks for the loser. The interactive transaction (`prisma.$transaction(async (tx) => ...)`) is the other half: if the order insert throws, the decrement rolls back with it, exactly like `inTransaction`. And `OrdersService` never noticed: it asks the token, and both classes answer.

## Seeing it
<!-- bite: 5581e163-6b7b-4143-aad7-31d6e422ba71 -->

The guarded decrement and the insert, inside one transaction — plus the escape hatch for the version that follows.

![Placing an order with Prisma in NestJS: one interactive transaction runs a guarded updateMany that only decrements portions_left when enough remain (a count of zero means too late), then creates the order; the $queryRaw version keeps the exact UPDATE ... RETURNING from lesson 014 as the escape hatch, and include loads 50 orders with their dishes in 2 queries, not 51](../../../images/ns-prisma-orders.svg)

## Step 2: the one guarantee this version loses
<!-- bite: bba69b86-f263-46a4-bc8d-9af61e28f838 -->

Read the transaction again, slowly. `dish.priceNaira` is read in one statement; the guarded decrement happens in a later one. Between them, Mama could change the price — a `PATCH /v1/menu/1` committing in between — and this order would be charged the price from before the change. In [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|lesson 014]] that window did not exist: `UPDATE ... RETURNING price_naira` handed back the price from the very statement that took the portions, inside the transaction. It is a small window and a rare one, but "the customer is charged the price the plate was taken at" was a guarantee we chose deliberately. Keep it.

This is the escape hatch from 015, doing its job. Replace the body of `placeTakingPortions` with the exact statement from [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|lesson 014]], run through Prisma's tagged-template raw query:

```ts
return this.prisma.$transaction(async (tx) => {
  const taken = await tx.$queryRaw<{ price_naira: number }[]>`
    UPDATE dishes
       SET portions_left = portions_left - ${quantity}
     WHERE id = ${pk} AND available AND portions_left >= ${quantity}
    RETURNING price_naira`;
  if (taken.length === 0) return null;

  const row = await tx.order.create({
    data: { dishId: pk, quantity, totalNaira: taken[0].price_naira * quantity, status: "pending" },
  });
  return toOrder(row);
});
```

Two things make this safe rather than a step backwards. The tagged template **parameterises** — Prisma sends the values separately from the SQL text, so `quantity` can never become SQL, the same two locks as [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|lesson 013]]. And it sits *inside* the same interactive transaction, on the same connection Prisma is already using. The ORM carries the plain work (`findById`, `updateStatus`, the create); raw SQL carries the one statement where the guarantee lives. That is the hybrid pattern, in one method — and in Nest it cost no wiring at all, because the repository class never left its token.

Restart and race the two orders again — twenty parallel orders for five portions should still give exactly five `201`s, the [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|lesson 014]] finish line, now through Prisma.

## Step 3: relations, and counting what you send
<!-- bite: fb884d9b-c1e8-4cd8-89c2-f37916627996 -->

The kitchen screen wants orders with dish names. In Prisma that is one call:

```ts
const orders = await this.prisma.order.findMany({
  include: { dish: true },
  orderBy: { id: "asc" },
  take: 50,
});
for (const order of orders) console.log(order.id.toString(), order.dish.name);
```

With the query log on, count the lines. By default `include` loads the relation in a second, batched query (`WHERE id IN (...)` for all the dishes at once): **2 queries** for the page, whatever its size — the batch fix from [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]], without writing it. Now write the lazy version in a scratch file — load the orders, then `findUnique` the dish inside the loop — and count again: **51**. Same output, fifty times the round trips, and on a laptop you will *feel* nothing. That is why the count, not the feeling, is the test: add "this page sends at most 2 queries" to your testing habits while the log is cheap to read.

## Step 4: who owns migrations from now on
<!-- bite: f991f122-f607-45c4-ae7f-484f690efcdf -->

You now have two migration tools with opinions about one database: [[backend/frameworks/nestjs/02-the-core-backend/012-data-with-postgres-1|lesson 012]]'s runner (`migrations/001`, `002`, tracked in `schema_migrations`) and Prisma Migrate. Two owners is not a plan. If this Prisma project is real, Prisma Migrate takes over, and the existing tables are baselined — recorded as already applied, without recreating them:

```bash
# 1. Write the current schema as one baseline migration, by diffing against empty:
mkdir -p prisma/migrations/000_init
npx prisma migrate diff --from-empty --to-schema-datamodel prisma/schema.prisma --script > prisma/migrations/000_init/migration.sql

# 2. Tell Prisma this database already has it:
npx prisma migrate resolve --applied 000_init

# 3. From now on, schema changes are: edit schema.prisma, then
npx prisma migrate dev --name add_dish_description   # please read the SQL it writes
```

`migrate dev` is for development; production and CI apply finished migrations with `npx prisma migrate deploy`, which never invents new ones. And `prisma db push` — sync the schema straight into the database with no migration file — is a development shortcut that silently rewrites history; it has no place near a production database. Whatever you choose, choose one owner and write it down; the other tool comes out of the project.

(If you were only visiting Prisma for this detour, the honest move is the reverse: keep [[backend/frameworks/nestjs/02-the-core-backend/012-data-with-postgres-1|lesson 012]]'s runner as owner, treat `schema.prisma` as documentation, and delete the experiment — the `PrismaModule` import in `AppModule` and the two provider lines are all that would revert. Both are defensible. Drifting between them is not.)

## The NestJS and TypeScript in this lesson
<!-- bite: 9c8ff4b6-cbbb-48f1-85a1-35023cd10ad3 -->

1. **`prisma.$transaction(async (tx) => ...)`**: an *interactive* transaction — your function runs queries on `tx`, and Prisma commits if it returns, rolls back if it throws. The array form, `$transaction([query1, query2])`, cannot read a `count` between steps, which is why the interactive form is the one that can branch on "too late".
2. **`portionsLeft: { gte: quantity }`**: a filter object, not a value. `updateMany`'s `where` becomes the `WHERE` clause of a single `UPDATE`, which is the whole point.
3. **`tx.$queryRaw` with a generic type**: the generic says what rows come back; the tagged template (the SQL in backticks after the call) parameterises every interpolated value. Raw does not mean unparameterised — string concatenation would, and that is [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|lesson 013]]'s injection wearing a costume.
4. **`status as OrderStatus`**: the generated type says `string` (the database `CHECK` enforces the list); our type is the union. The cast lives in `toOrder`, one place, like every other promise to the database.
5. **The class never changed its address**: `PrismaOrdersRepository` is just another `@Injectable()` bound to `ORDERS_REPOSITORY`. Nest's container does not care which class answers a token — that indifference is the whole lesson.

## Your project so far
<!-- bite: 09651761-5884-4387-99e4-6f9d655f05d9 -->

```text
mama-put-api/
├── prisma/
│   ├── schema.prisma                 (unchanged)
│   └── migrations/                   ← NEW, if Prisma adopts the project (step 4)
│       └── 000_init/migration.sql    ← the baseline of tables 001/002 already created
├── prisma.config.ts                  (unchanged)
├── src/
│   ├── shared/prisma/                (unchanged)
│   ├── modules/
│   │   ├── menu/menu.prisma-repository.ts (unchanged)
│   │   └── orders/
│   │       ├── pg-orders.repository.ts       (kept, from lesson 014)
│   │       └── prisma-orders.repository.ts   ← NEW: guarded updateMany, then the $queryRaw version
│   │       └── orders.module.ts              ← ORDERS_REPOSITORY now bound to PrismaOrdersRepository
│   └── app.module.ts                     (unchanged: PrismaModule was already imported)
└── migrations/001, 002               ← still there; retired only if Prisma takes over (step 4)
```

## Common mistakes
<!-- bite: e9540b61-9740-464f-b05c-c40454865f8b -->

1. **Read-check-write without the guard.** Reading the dish, checking `portionsLeft` in TypeScript, then decrementing unconditionally is [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|lesson 014]]'s race coming back through the ORM. The condition must be in the `updateMany` `where` (or the raw `WHERE`).
2. **String-building inside `$queryRaw`.** `` $queryRaw`... ${quantity}` `` parameterises. `"..." + quantity` does not. The escape hatch reintroduces injection only if you hold it wrong.
3. **Using the array form of `$transaction` for branching work.** It runs a fixed list; it cannot see a `count` and decide. Interactive transactions are for logic between statements.
4. **Counting nothing.** `include` batches by default — but only because Prisma chose so. A loop with `findUnique` inside is an N+1 you wrote yourself; the log count is the difference.
5. **Running `prisma db push` to "fix" a production schema.** It rewrites the database with no migration, no review, no way back. Baseline, then migrate dev/deploy.

## Check your understanding
<!-- bite: 04e45725-93bd-4cb3-b70b-0441797d1abc -->

Try each one before you open the answer.

1. <!-- q: mcq id="cbb07633" -->
   Why can't the array form, `prisma.$transaction([dishUpdate, orderCreate])`, replace the interactive transaction in `placeTakingPortions`?

   - [ ] It runs on different connections, so the rollback misses
   - [x] It can't read the update count between statements and branch to "too late" (and it can't use the price the update returns)
   - [ ] Prisma only allows one query per transaction in array form
   - [ ] It doesn't parameterise its values

   <details><summary>Answer</summary>

   The array form is a fixed list sent together. Placing an order needs a decision between statements — count 0 means return `null` and roll back — so it needs the interactive callback where `tx` queries can be inspected one by one.

   </details>

2. <!-- q: open id="b1a16098" -->
   In the first version, `dish.priceNaira` is read, then `updateMany` runs. Exactly what can go wrong that [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|lesson 014]]'s `RETURNING` version prevented?

   <details><summary>Answer</summary>

   Between the read and the decrement, another request can change the dish's price and commit. The order is then created at the stale price. [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|Lesson 014]]'s `UPDATE ... RETURNING price_naira` returned the price from the same statement that took the portions, inside the transaction, so there was no window.

   </details>

3. <!-- q: gap id="232afa3d" answers="parameterises" -->
   `$queryRaw` used as a tagged template ___ every `${...}` value, sending values separately from the SQL text — so raw SQL here is not a return to string-built injection.

   <details><summary>Answer</summary>

   Parameterises. Concatenating values into the string instead would rebuild [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|lesson 013]]'s injection; that is the one way to hold the escape hatch wrong.

   </details>

4. <!-- q: mcq id="b2d3bc98" -->
   A page loads 50 orders, then fetches each order's dish with `findUnique` inside the loop. With the query log on, how many queries does the page send — and what does `include: { dish: true }` send instead?

   - [ ] 1, and 1
   - [ ] 50, and 2
   - [x] 51, and 2
   - [ ] 51, and 51

   <details><summary>Answer</summary>

   The loop sends 1 + 50 = 51 — the N+1. `include` batches by default (orders, then one `IN` query for all dishes): 2, whatever the page size.

   </details>

5. <!-- q: open id="b186b820" -->
   The project now has [[backend/frameworks/nestjs/02-the-core-backend/012-data-with-postgres-1|lesson 012]]'s migration runner and Prisma Migrate. What are the two honest endings, and what is not one?

   <details><summary>Answer</summary>

   Either Prisma takes over: baseline the existing tables (diff the schema against empty into `000_init`, `migrate resolve --applied`), then `migrate dev` in development and `migrate deploy` in production. Or the 012 runner stays owner and `schema.prisma` is documentation until the experiment ends. Drifting between both owners — sometimes pushing with `db push` — is not an ending; nobody can say which history describes the database.

   </details>

## Practice
<!-- bite: c63d1250-178a-4e8c-a0ec-4172fdc857e3 -->

1. In a scratch script (run it with `npx ts-node --transpile-only`, building a `PrismaService` by hand on a `pg` pool so no Nest app starts), build the kitchen list both ways over 50 orders with logging on: the loop with `findUnique` per order, and `include: { dish: true }`. Count the query lines in each log before you look at the output. Then look: the outputs must be identical.
2. Strengthen `updateStatus` the way [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|lesson 014]]'s practice asked: only allow the next step (`pending → ready → collected`). Do it in one statement — an interactive transaction that reads the current status, or a raw `UPDATE ... WHERE id = $1 AND status = $2 RETURNING ...` that matches nothing on a wrong step. Two kitchen staff tapping at once must not be able to skip a step.

**Done when** the counted logs show 51 versus 2, the lists print identically, the 20-for-5 race still gives exactly five `201`s through the `$queryRaw` version, and a double-tap status change cannot skip a step.

## Before moving on
<!-- bite: 61e58574-891e-44b9-9234-6654d6ae1eb3 -->

Prisma is now proven against the hardest query in the project, relations batch by default, and migration ownership has a written answer. One ORM down, one to go: Drizzle swaps the same repositories behind the same tokens, with the SQL much closer to the surface — and a schema written in TypeScript instead of its own language.

**Next:** [[backend/frameworks/nestjs/02-the-core-backend/015c-drizzle-1-the-menu-repository|Optional 015c: Drizzle 1]]. **Next (main track, anytime):** [[backend/frameworks/nestjs/02-the-core-backend/016-database-design-patterns|Database Design Patterns]].

## Related
<!-- bite: 388a906f-49df-4694-9725-ce602fd6a1b0 -->

- [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|Data with PostgreSQL 3]]: the guarded `UPDATE ... RETURNING` this lesson ends up keeping, verbatim
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]: the two fixes `include` is choosing between for you
- [[backend/frameworks/nestjs/02-the-core-backend/015a-prisma-1-the-menu-repository|Optional 015a]]: the schema, client and menu repository this builds on

## About this lesson
<!-- bite: 8c8b215c-33aa-4b38-806b-87594a26bb7d -->

- **Not run yet:** written on 2026-12-12 without executing the code (both `placeTakingPortions` versions, the 20-for-5 race, the 51-vs-2 counts and the migrate baseline commands are unverified). Listed in labs/README.md, "Labs not run yet", with live checks in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`: follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line and those rows.

**Level:** Intermediate, optional. Optional lesson 015b in [[backend/frameworks/nestjs/index|NestJS]], part 2 of 2 on Prisma. Written against Prisma 7 (`$transaction` interactive form, `$queryRaw`, `migrate dev`/`deploy`) over the `pg` adapter pool from 015a, PostgreSQL 17. The raw statement is [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|lesson 014]]'s, unchanged; if your Prisma version spells a raw method differently, its docs for your version win.
