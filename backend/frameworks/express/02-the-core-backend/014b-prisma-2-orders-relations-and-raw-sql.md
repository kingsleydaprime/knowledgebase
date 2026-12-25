---
id: dac1ca1a-aba4-44ae-9653-05eb56711303
---

# Optional 014b: Prisma 2 — Orders, Relations and Raw SQL

**The Prisma orders repository is the orders store rebuilt on Prisma, in place of [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s hand-written `pg` transaction.**

## Before you start
<!-- bite: 8f23fdc2-6cc9-4e87-99f1-0d51a69806ba -->

You should have [[backend/frameworks/express/02-the-core-backend/014a-prisma-1-the-menu-repository|Optional 014a: Prisma 1]] done: schema generated, client wired onto the pool, menu on Prisma, orders still on `pg`, query log readable in development.

After this lesson you will be able to:

1. Place an order in an interactive Prisma transaction with a guarded `updateMany`, where a count of zero means "too late".
2. Spot the one guarantee that version loses — the price read — and restore it with `$queryRaw`, keeping the exact statement from [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]].
3. Load orders with their dishes using `include`, and count queries in the log to prove you have not built an N+1.
4. Decide who owns migrations now, and baseline an existing database into Prisma Migrate without dropping anything.

## What the Prisma orders repository is
<!-- bite: ff5344e6-ec6b-4ded-9a4a-c32f4dfc24d5 -->

The menu runs on Prisma; orders still run on [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s transaction. Can Prisma carry the last plate? This lesson builds it twice. The menu repository is already Prisma's (014a), and the hand-written version carried the guarded `UPDATE`, the price read inside the transaction, the whole careful dance. It is built twice, honestly: first the idiomatic Prisma way (a guarded `updateMany` inside an interactive transaction), then the version that keeps [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s price guarantee word for word (`$queryRaw`). Along the way: relations with `include`, counted in the log, and who owns your migrations from now on.

## Where we stopped
<!-- bite: cf57227a-fb50-4014-80d4-d919ea427b34 -->

`server.ts` builds a mixed kitchen: `createPrismaMenuRepository(prisma)` for the menu, `createPgOrdersRepository(pool)` for orders, both over the same pool. The orders repository still has [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s transaction: conditional `UPDATE ... RETURNING price_naira`, then the insert, all on one borrowed connection through `inTransaction`.

## Step 1: the orders repository, the Prisma way
<!-- bite: 82ed6441-726e-47e1-8d08-9a2ceceb50c0 -->

`src/orders/orders.prisma-repository.ts`:

```ts
import { Prisma } from "../generated/prisma/client.ts";
import type { PrismaClient, Order as PrismaOrder } from "../generated/prisma/client.ts";
import type { Order, OrdersRepository, OrderStatus } from "./orders.types.ts";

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

export function createPrismaOrdersRepository(prisma: PrismaClient): OrdersRepository {
  return {
    async placeTakingPortions(dishId, quantity) {
      const pk = parseId(dishId);
      if (pk === null) return null;

      return prisma.$transaction(async (tx) => {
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
    },

    async findById(id) {
      const pk = parseId(id);
      if (pk === null) return null;
      const row = await prisma.order.findUnique({ where: { id: pk } });
      return row ? toOrder(row) : null;
    },

    async updateStatus(id, status) {
      const pk = parseId(id);
      if (pk === null) return null;
      try {
        const row = await prisma.order.update({ where: { id: pk }, data: { status } });
        return toOrder(row);
      } catch (err) {
        if (err instanceof Prisma.PrismaClientKnownRequestError && err.code === "P2025") return null;
        throw err;
      }
    },
  };
}
```

Swap the orders line in `server.ts` — `createPrismaOrdersRepository(prisma)` — and run [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s race again: two orders, one plate. One gets `201`, the other `422 not-enough-portions`, every time. Look at why: `updateMany` with `portionsLeft: { gte: quantity }` *is* [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s conditional `UPDATE`, wearing Prisma clothes. The condition and the change are still one statement on one row, so Postgres still locks the row and re-checks for the loser. The interactive transaction (`prisma.$transaction(async (tx) => ...)`) is the other half: if the order insert throws, the decrement rolls back with it, exactly like `inTransaction`.

## Seeing it
<!-- bite: 4af8ccba-9711-473b-a291-6dc642c9bc7f -->

The guarded decrement and the insert, inside one transaction — plus the escape hatch for the version that follows.

![Placing an order with Prisma: one interactive transaction reads the dish price, runs a guarded updateMany that only decrements portions_left when enough remain (a count of zero means too late), then creates the order; the raw SQL version from Data with PostgreSQL 3 is the escape hatch that also returns the price in the same statement](../../../images/ex-prisma-orders.svg)

## Step 2: the one guarantee this version loses
<!-- bite: ae009f4c-80da-416d-b173-a03cf8514dce -->

Read the transaction again, slowly. `dish.priceNaira` is read in one statement; the guarded decrement happens in a later one. Between them, Mama could change the price — a `PATCH /menu/1` committing in between — and this order would be charged the price from before the change. In [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]] that window did not exist: `UPDATE ... RETURNING price_naira` handed back the price from the very statement that took the portions, inside the transaction. It is a small window and a rare one, but "the customer is charged the price the plate was taken at" was a guarantee we chose deliberately. Keep it.

This is the escape hatch from 014, doing its job. Replace the body of `placeTakingPortions` with the exact statement from [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]], run through Prisma's tagged-template raw query:

```ts
return prisma.$transaction(async (tx) => {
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

Two things make this safe rather than a step backwards. The tagged template **parameterises** — Prisma sends the values separately from the SQL text, so `quantity` can never become SQL, the same two locks as [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|lesson 012]]. And it sits *inside* the same interactive transaction, on the same connection Prisma is already using. The ORM carry the plain work (`findById`, `updateStatus`, the create); raw SQL carries the one statement where the guarantee lives. That is the hybrid pattern, in one method.

Run `npm run check`, restart, and race the two orders again — twenty parallel orders for five portions should still give exactly five `201`s, the [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]] finish line, now through Prisma.

## Step 3: relations, and counting what you send
<!-- bite: f3a1d09d-4745-41a9-b064-51d3d082f351 -->

The kitchen screen wants orders with dish names. In Prisma that is one call:

```ts
const orders = await prisma.order.findMany({
  include: { dish: true },
  orderBy: { id: "asc" },
  take: 50,
});
for (const order of orders) console.log(order.id.toString(), order.dish.name);
```

With the query log on, count the lines. By default `include` loads the relation in a second, batched query (`WHERE id IN (...)` for all the dishes at once): **2 queries** for the page, whatever its size — the batch fix from [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]], without writing it. Now write the lazy version in a scratch file — load the orders, then `findUnique` the dish inside the loop — and count again: **51**. Same output, fifty times the round trips, and on a laptop you will *feel* nothing. That is why the count, not the feeling, is the test: add "this page sends at most 2 queries" to your testing habits while the log is cheap to read.

## Step 4: who owns migrations from now on
<!-- bite: fab6d271-7388-4e72-93f0-c81ab5eb829f -->

You now have two migration tools with opinions about one database: [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|lesson 011]]'s runner (`migrations/001`, `002`, tracked in `schema_migrations`) and Prisma Migrate. Two owners is not a plan. If this Prisma project is real, Prisma Migrate takes over, and the existing tables are baselined — recorded as already applied, without recreating them:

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

(If you were only visiting Prisma for this detour, the honest move is the reverse: keep [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|lesson 011]]'s runner as owner, treat `schema.prisma` as documentation, and delete the experiment. Both are defensible. Drifting between them is not.)

## The TypeScript in this lesson
<!-- bite: 3de0f021-5536-4893-9ac8-d56255780d11 -->

1. **`prisma.$transaction(async (tx) => ...)`**: an *interactive* transaction — your function runs queries on `tx`, and Prisma commits if it returns, rolls back if it throws. The array form, `$transaction([query1, query2])`, cannot read a `count` between steps, which is why the interactive form is the one that can branch on "too late".
2. **`portionsLeft: { gte: quantity }`**: a filter object, not a value. `updateMany`'s `where` becomes the `WHERE` clause of a single `UPDATE`, which is the whole point.
3. **`tx.$queryRaw<{ price_naira: number }[]`\`...\``**: the generic says what rows come back; the tagged template parameterises every `${...}`. Raw does not mean unparameterised — string concatenation would, and that is [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|lesson 012]]'s injection wearing a costume.
4. **`status as OrderStatus`**: the generated type says `string` (the database CHECK enforces the list); our type is the union. The cast lives in `toOrder`, one place, like every other promise to the database.

## Your project so far
<!-- bite: d03d8fbd-0c23-42d0-8f71-d0f12837c72b -->

```text
mama-put-api/
├── prisma/
│   ├── schema.prisma                 (unchanged)
│   └── migrations/                   ← NEW, if Prisma adopts the project (014b step 4)
│       └── 000_init/migration.sql    ← the baseline of tables 001/002 already created
├── prisma.config.ts                  (unchanged)
├── src/
│   ├── db/prisma.ts                  (unchanged)
│   ├── menu/menu.prisma-repository.ts (unchanged)
│   └── orders/
│       ├── orders.pg-repository.ts       (kept, from lesson 013)
│       └── orders.prisma-repository.ts   ← NEW: guarded updateMany, then the $queryRaw version
│   └── server.ts                     ← both repositories now Prisma; pool still shared
└── migrations/001, 002               ← still there; retired only if Prisma takes over (step 4)
```

## Common mistakes
<!-- bite: 0370dc5c-3f34-437c-8b7d-4a6483c4c4f7 -->

1. **Read-check-write without the guard.** Reading the dish, checking `portionsLeft` in TypeScript, then decrementing unconditionally is [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s race coming back through the ORM. The condition must be in the `updateMany` `where` (or the raw `WHERE`).
2. **String-building inside `$queryRaw`.** `` $queryRaw`... ${quantity}` `` parameterises. `"..." + quantity` does not. The escape hatch reintroduces injection only if you hold it wrong.
3. **Using the array form of `$transaction` for branching work.** It runs a fixed list; it cannot see a `count` and decide. Interactive transactions are for logic between statements.
4. **Counting nothing.** `include` batches by default — but only because Prisma chose so. A loop with `findUnique` inside is an N+1 you wrote yourself; the log count is the difference.
5. **Running `prisma db push` to "fix" a production schema.** It rewrites the database with no migration, no review, no way back. Baseline, then migrate dev/deploy.

## Check your understanding
<!-- bite: 9efd304b-a7d7-4b2f-8382-b389de4cc1c1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f4841f98" -->
   Why can't the array form, `prisma.$transaction([dishUpdate, orderCreate])`, replace the interactive transaction in `placeTakingPortions`?

   - [ ] It runs on different connections, so the rollback misses
   - [x] It can't read the update count between statements and branch to "too late" (and it can't use the price the update returns)
   - [ ] Prisma only allows one query per transaction in array form
   - [ ] It doesn't parameterise its values

   <details><summary>Answer</summary>

   The array form is a fixed list sent together. Placing an order needs a decision between statements — count 0 means return `null` and roll back — so it needs the interactive callback where `tx` queries can be inspected one by one.

   </details>

2. <!-- q: open id="0b702c15" -->
   In the first version, `dish.priceNaira` is read, then `updateMany` runs. Exactly what can go wrong that [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s `RETURNING` version prevented?

   <details><summary>Answer</summary>

   Between the read and the decrement, another request can change the dish's price and commit. The order is then created at the stale price. [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|Lesson 013]]'s `UPDATE ... RETURNING price_naira` returned the price from the same statement that took the portions, inside the transaction, so there was no window.

   </details>

3. <!-- q: gap id="fc7bd8d4" answers="parameterises" -->
   `$queryRaw` used as a tagged template ___ every `${...}` value, sending values separately from the SQL text — so raw SQL here is not a return to string-built injection.

   <details><summary>Answer</summary>

   Parameterises. Concatenating values into the string instead would rebuild [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|lesson 012]]'s injection; that is the one way to hold the escape hatch wrong.

   </details>

4. <!-- q: mcq id="fae9b1ec" -->
   A page loads 50 orders, then fetches each order's dish with `findUnique` inside the loop. With the query log on, how many queries does the page send — and what does `include: { dish: true }` send instead?

   - [ ] 1, and 1
   - [ ] 50, and 2
   - [x] 51, and 2
   - [ ] 51, and 51

   <details><summary>Answer</summary>

   The loop sends 1 + 50 = 51 — the N+1. `include` batches by default (orders, then one `IN` query for all dishes): 2, whatever the page size.

   </details>

5. <!-- q: open id="45c0f1c3" -->
   The project now has [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|lesson 011]]'s migration runner and Prisma Migrate. What are the two honest endings, and what is not one?

   <details><summary>Answer</summary>

   Either Prisma takes over: baseline the existing tables (diff the schema against empty into `000_init`, `migrate resolve --applied`), then `migrate dev` in development and `migrate deploy` in production. Or the 011 runner stays owner and `schema.prisma` is documentation until the experiment ends. Drifting between both owners — sometimes pushing with `db push` — is not an ending; nobody can say which history describes the database.

   </details>

## Practice
<!-- bite: d801015e-b270-4c1d-adaf-27a361208c23 -->

1. In a scratch file, build the kitchen list both ways over 50 orders with logging on: the loop with `findUnique` per order, and `include: { dish: true }`. Count the query lines in each log before you look at the output. Then look: the outputs must be identical.
2. Strengthen `updateStatus` the way [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s practice asked: only allow the next step (`pending → ready → collected`). Do it in one statement — an interactive transaction that reads the current status, or a raw `UPDATE ... WHERE id = $1 AND status = $2 RETURNING ...` that matches nothing on a wrong step. Two kitchen staff tapping at once must not be able to skip a step.

**Done when** the counted logs show 51 versus 2, the lists print identically, the 20-for-5 race still gives exactly five `201`s through the `$queryRaw` version, and a double-tap status change cannot skip a step.

## Before moving on
<!-- bite: 7f0da920-4554-4ddf-bc6d-2ef67c08399d -->

Prisma is now proven against the hardest query in the project, relations batch by default, and migration ownership has a written answer. One ORM down, one to go: Drizzle swaps the same repositories behind the same types, with the SQL much closer to the surface — and a schema written in TypeScript instead of its own language.

**Next:** [[backend/frameworks/express/02-the-core-backend/014c-drizzle-1-the-menu-repository|Optional 014c: Drizzle 1]]. **Next (main track, anytime):** [[backend/frameworks/express/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]].

## Related
<!-- bite: 890d3da0-2e26-40ce-a7fc-a35ce5ecef4c -->

- [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]: the guarded `UPDATE ... RETURNING` this lesson ends up keeping, verbatim
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]: the two fixes `include` is choosing between for you
- [[backend/frameworks/express/02-the-core-backend/014a-prisma-1-the-menu-repository|Optional 014a]]: the schema, client and menu repository this builds on

## About this lesson
<!-- bite: 5e2fe940-7511-451c-802c-153add502dc0 -->

- **Not run yet:** written on 2026-12-12 without executing the code (both `placeTakingPortions` versions, the 20-for-5 race, the 51-vs-2 counts and the migrate baseline commands are unverified). Listed in labs/README.md, "Labs not run yet", with live checks in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`: follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line and those rows.

**Level:** Intermediate, optional. Optional lesson 014b in [[backend/frameworks/express/index|Express]], part 2 of 2 on Prisma. Written against Prisma 7 (`$transaction` interactive form, `$queryRaw`, `migrate dev`/`deploy`) over the `pg` adapter pool from 014a, PostgreSQL 17. The raw statement is [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s, unchanged; if your Prisma version spells a raw method differently, its docs for your version win.
