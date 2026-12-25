---
id: 5e9603d1-e782-4ac2-8911-87fe9c48302c
---

# Optional 014d: Drizzle 2 — Orders, Joins and Raw SQL

**The Drizzle orders repository is the orders store rebuilt on Drizzle's query builder, in place of [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s hand-written `pg` transaction.**

## Before you start
<!-- bite: d759b48b-daa6-4ca7-ad72-8295a695e22b -->

You should have [[backend/frameworks/express/02-the-core-backend/014c-drizzle-1-the-menu-repository|Optional 014c: Drizzle 1]] done: `schema.ts` describing the tables, `createDb(pool)` wired, menu on Drizzle, orders still on the `pg` transaction from [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]].

After this lesson you will be able to:

1. Place an order in a Drizzle transaction whose guarded `UPDATE ... RETURNING` takes the portions and hands back the price in one statement.
2. Write the kitchen list as one explicit typed join, and count the single query it sends.
3. Use the relational `with` API knowing it batches — and keep counting either way.
4. Reach for the `sql` template when the builder cannot express a query, without reopening SQL injection.

## What the Drizzle orders repository is
<!-- bite: 578b3a10-de51-4324-bac2-37243a897036 -->

The menu is Drizzle's; orders still run on [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s transaction. Can the builder carry the last plate? This lesson swaps orders in. The menu repository is already Drizzle's (014c), and Drizzle's builder can say [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s guarded update almost word for word, price guarantee included, via `returning()`. Then the two things every ORM detour must answer: what a real join looks like (the kitchen list, one typed query), and where the raw-SQL door is (the `sql` template), for everything the builder cannot say.

## Where we stopped
<!-- bite: 28d108a1-db26-4ef5-8172-6c514aaacc44 -->

Mixed kitchen again, other ORM: `createDrizzleMenuRepository(db)` for the menu, [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s `createPgOrdersRepository(pool)` for orders, schema generated for inspection, migrations still owned by [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|lesson 011]]'s runner.

## Step 1: the orders repository
<!-- bite: ed621909-2157-4c4d-b288-5b3bbaa5f09a -->

`src/orders/orders.drizzle-repository.ts`:

```ts
import { and, eq, gte, sql } from "drizzle-orm";
import type { Db } from "../db/drizzle.ts";
import { dishes, orders } from "../db/schema.ts";
import type { Order, OrdersRepository, OrderStatus } from "./orders.types.ts";

function toOrder(row: typeof orders.$inferSelect): Order {
  return {
    id: row.id,
    dishId: row.dishId,
    quantity: row.quantity,
    totalNaira: row.totalNaira,
    status: row.status as OrderStatus,
    createdAt: row.createdAt.toISOString(),
  };
}

export function createDrizzleOrdersRepository(db: Db): OrdersRepository {
  return {
    placeTakingPortions(dishId, quantity) {
      return db.transaction(async (tx) => {
        const taken = await tx.update(dishes)
          .set({ portionsLeft: sql`${dishes.portionsLeft} - ${quantity}` })
          .where(and(
            eq(dishes.id, dishId),
            eq(dishes.available, true),
            gte(dishes.portionsLeft, quantity),
          ))
          .returning({ priceNaira: dishes.priceNaira });
        if (taken.length === 0) return null;

        const [row] = await tx.insert(orders)
          .values({ dishId, quantity, totalNaira: taken[0].priceNaira * quantity })
          .returning();
        return toOrder(row);
      });
    },

    async findById(id) {
      const rows = await db.select().from(orders).where(eq(orders.id, id)).limit(1);
      return rows[0] ? toOrder(rows[0]) : null;
    },

    async updateStatus(id, status) {
      const [row] = await db.update(orders)
        .set({ status })
        .where(eq(orders.id, id))
        .returning();
      return row ? toOrder(row) : null;
    },
  };
}
```

Swap the orders line in `server.ts` to `createDrizzleOrdersRepository(db)` and race two orders for one plate — then twenty for five. Same finish line as [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]] and [[backend/frameworks/express/02-the-core-backend/014b-prisma-2-orders-relations-and-raw-sql|lesson 014b]]: exactly five `201`s.

Read the transaction once more, because it is [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]] translated almost word for word. The `where(and(...))` is `WHERE id = $1 AND available AND portions_left >= $2`. `.returning({ priceNaira })` is `RETURNING price_naira` — the price comes back from the guarded statement itself, so there is no read-then-charge window to worry about, and no whole-statement raw SQL needed. The only raw piece is the arithmetic in `set`: `` sql`${dishes.portionsLeft} - ${quantity}` ``, a fragment template that parameterises `quantity` exactly like a placeholder. And if the insert throws, the transaction rolls the decrement back with it.

Notice what the guard is also protecting you from *here*: drop `gte(dishes.portionsLeft, quantity)` and the decrement doesn't fail politely — it drives `portions_left` negative, the `CHECK` from migration 001 refuses, and your customer gets a 500 instead of a clean "too late". The guard turns a database refusal into your own `null`, and `null` into the service's 422. That ordering — your condition first, the constraint as backstop — is the same one [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|lesson 011]] taught.

## Seeing it
<!-- bite: 748fc02d-ab88-42b8-9bcc-6a742e4ba53a -->

One transaction: the guarded update returns the price, the insert charges it, and no row back means the transaction gives up cleanly.

![Placing an order with Drizzle: one transaction runs a guarded UPDATE ... RETURNING that takes the portions and hands back the price in the same statement, then inserts the order; no row back means too late, and the transaction rolls back](../../../images/ex-drizzle-orders.svg)

## Step 2: the kitchen list, as one honest join
<!-- bite: 2acd41b2-b7fe-4fa2-ac51-58d5be291f9c -->

The kitchen screen wants order ids with dish names. Hand-written, that was a join plus assembly (the N+1 lesson's page). In Drizzle it is one typed `select` with an explicit join — and, with the logger on, visibly one query:

```ts
const rows = await db.select({
    orderId: orders.id,
    dishName: dishes.name,
    quantity: orders.quantity,
    status: orders.status,
  })
  .from(orders)
  .innerJoin(dishes, eq(orders.dishId, dishes.id))
  .orderBy(asc(orders.id))
  .limit(50);
```

The selected shape is yours to declare — `{ orderId, dishName, ... }` — so the result is already the kitchen's shape, no mapping function needed. One query in the log, fifty orders, whatever the page size. When the "one" side becomes "many" (customers with all their orders), a join repeats the parent on every row and you assemble in code — the trade the N+1 lesson walks through, and the case where its batched two-query fix beats one repeat-everything join. Drizzle doesn't remove that choice; it makes both spellings short.

## Step 3: the relational API, with the same counting rule
<!-- bite: acd61a99-b38a-43ba-967b-e0799167cdc9 -->

Drizzle also offers Prisma-style asking: declare relations in the schema —

```ts
import { relations } from "drizzle-orm";

export const dishesRelations = relations(dishes, ({ many }) => ({
  orders: many(orders),
}));

export const ordersRelations = relations(orders, ({ one }) => ({
  dish: one(dishes, { fields: [orders.dishId], references: [dishes.id] }),
}));
```

— and then ask directly:

```ts
const page = await db.query.orders.findMany({
  with: { dish: true },
  orderBy: asc(orders.id),
  limit: 50,
});
```

`page[0].dish.name` just works. It is genuinely more convenient for nested reads, and it is also the moment you leave the SQL-shaped surface: the generated SQL is Drizzle's choice (batched, in current versions — verify in the log, as always), and complex shapes (filtered relations, ordering inside the `with`) grow their own dialect quickly. The rule from 014 survives unchanged: convenient API, log on, count the queries. Teams differ on where they draw this line; that the line is a choice at all is Drizzle's design.

## Step 4: the `sql` template, and where the builder stops
<!-- bite: c883253f-ae31-4247-bb6a-477b4fac4e48 -->

Everything the builder cannot say — a window function for "each customer's last three orders" (the N+1 lesson's step 4), an `INSERT ... ON CONFLICT` upsert, a query with Postgres features the builder hasn't grown — goes through the `sql` template, as a fragment inside a builder call or as a whole statement:

```ts
const recent = await db.execute(sql`
  SELECT ... FROM orders WHERE dish_id = ${dishId} ORDER BY id DESC LIMIT 3`);
```

Every `${...}` is a bound parameter, the lesson-012 rule in template form. Drizzle also ships `sql.raw(...)` for text that must not be parameterised — table or column names chosen from an allow-list you wrote, never from the request. The moment user input reaches `sql.raw`, you have rebuilt the injection from [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|lesson 012]] inside the library that was supposed to prevent it; treat that function like the `☠ NEVER` example it replaces.

On migrations, the same one-owner rule as 014b: this detour leaves history with [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|lesson 011]]'s runner and uses `drizzle-kit generate` for inspection. Adopting Drizzle for real means the generated files (reviewed, and hand-edited where the schema can't express a `CHECK`) become the history, applied with `drizzle-kit migrate`. Notice the pattern by now: every ORM lesson ends at the same decision, because it is the decision that matters.

## The TypeScript in this lesson
<!-- bite: 19c01373-cf12-45e2-a2ca-890452011dbb -->

1. **`` sql`${dishes.portionsLeft} - ${quantity}` ``**: a fragment, not a string. The column reference stays typed, `quantity` is bound as a parameter, and the fragment composes into the `SET` clause. Raw fragments are parameterised by construction; raw *strings* are where injection lives.
2. **`.returning({ priceNaira: dishes.priceNaira })`**: partial returning — you name the columns you want back, and the result type follows. `taken[0].priceNaira` is exactly the prices the guarded statement returned.
3. **`db.transaction(async (tx) => ...)`**: the callback's `tx` types like `db` but is pinned to one connection until commit or rollback. Return `null` for "too late" and you still commit — nothing was written, so nothing to undo; throw, and everything written rolls back.
4. **The typed `select` shape**: declaring `{ orderId: orders.id, dishName: dishes.name }` makes the row type your shape, checked against both tables. Still no mapping function — the declaration *is* the mapping.

## Your project so far
<!-- bite: a38ca696-0a45-4105-a7cd-8e684f6f8e2c -->

```text
mama-put-api/
├── drizzle.config.ts · drizzle/            (from 014c — generated SQL still inspection-only)
├── src/
│   ├── db/schema.ts · drizzle.ts           (unchanged; relations added only if you took step 3)
│   ├── menu/menu.drizzle-repository.ts     (unchanged)
│   └── orders/
│       ├── orders.pg-repository.ts          (kept)
│       └── orders.drizzle-repository.ts    ← NEW: guarded update + returning, in one transaction
│   └── server.ts                           ← both repositories now Drizzle
└── migrations/001, 002                     ← history still owned here, by this detour's choice
```

## Common mistakes
<!-- bite: 5e5b3003-c3e0-46e7-b521-dc8c33e0c7ef -->

1. **Dropping the guard and leaning on the `CHECK`.** Without `gte(...)` in the `where`, too-late becomes a constraint violation and a 500 — the guard exists to turn refusal into your own clean `null`.
2. **Reaching for `sql.raw` with anything from the request.** The template parameterises; `sql.raw` does not. Input in `sql.raw` is [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|lesson 012]]'s injection, verbatim.
3. **Assuming the relational `with` is free.** Count its queries in the log like any other ORM call. Convenience and counting are not opposites; skipping the count is the only mistake.
4. **Joining when the shape wants a batch.** Customers-with-orders via one join repeats each customer per order row. Route shape decides: join for "one" relations (`order → dish`), batch or group-in-code for "many".
5. **Applying drizzle-kit migrations over [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|lesson 011]]'s tables, unreviewed.** Generated SQL is a proposal: review it, know what it omits, keep one history owner.

## Check your understanding
<!-- bite: ec83d4c0-790a-42ca-8f82-6850e9f3e6ce -->

Try each one before you open the answer.

1. <!-- q: mcq id="ae7d5fc7" -->
   In the Drizzle transaction, the price is charged at `taken[0].priceNaira`. Where did that number come from, and why does it matter?

   - [ ] From a dish read before the transaction, fastest
   - [x] From `.returning(...)` on the guarded update itself — the same statement that took the portions
   - [ ] From the client's request body, checked against the menu
   - [ ] From a second `SELECT` after the insert

   <details><summary>Answer</summary>

   The guarded `UPDATE ... RETURNING` hands the price back in the statement that took the portions, inside the transaction — [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]]'s guarantee, in builder form. A separate read would reopen the stale-price window from 014b.

   </details>

2. <!-- q: open id="8de1f769" -->
   Remove `gte(dishes.portionsLeft, quantity)` from the `where`, keeping everything else. Ada and Bayo order the last plate at once. What does Bayo get now, and from what?

   <details><summary>Answer</summary>

   Not a clean "too late". Bayo's decrement drives `portions_left` to −1, migration 001's `CHECK (portions_left >= 0)` refuses, and the error propagates out of the transaction — a 500 where [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|lesson 013]] answered 422 not-enough-portions. The guard in the `where` turns the refusal into zero rows, which the code reads as `null` → the service's 422.

   </details>

3. <!-- q: gap id="02ff87a3" answers="parameter" | "parameterised" | "parameterized" -->
   In `` sql`${dishes.portionsLeft} - ${quantity}` ``, `quantity` is sent as a bound ___ , never pasted into the SQL text — the same protection as [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|lesson 012]]'s placeholders.

   <details><summary>Answer</summary>

   A parameter(-ised value). The `sql` template binds every interpolation; `sql.raw` is the function that does not, which is why nothing from the request may ever reach it.

   </details>

4. <!-- q: mcq id="923cae7a" -->
   The kitchen list (50 orders with dish names) as one `innerJoin` select sends how many queries?

   - [ ] 51 — one per order, like a lazy load
   - [ ] 2 — orders, then dishes
   - [x] 1 — a single join statement, visible in the log
   - [ ] 0 — the builder caches joins

   <details><summary>Answer</summary>

   One. The typed join is a single SQL statement (the logger shows it), which is the N+1 lesson's one-query fix wearing builder clothes.

   </details>

5. <!-- q: open id="0a7c2ad0" -->
   When is the batched two-query shape better than the one-query join, in Drizzle or anywhere?

   <details><summary>Answer</summary>

   When the joined side is "many" — customers with all their orders. A join repeats the parent's columns on every child row (400 rows for 50 customers), which you then group back in code. Two queries (parents, then children `WHERE parent_id IN (...)`) send less repeated data and assemble simpler. Joins suit "one" relations like order → dish.

   </details>

## Practice
<!-- bite: 56c2736c-b9a3-4b39-8102-b51a43c703c0 -->

1. Build the kitchen list (50 orders with dish names) as the typed join, logger on. Count the statements in the log: it must be 1. Then fetch the same shape with `db.query.orders.findMany({ with: { dish: true } })` (add the relations from step 3) and count again — whatever your version sends, write the number down and explain it from the log, not from memory.
2. Write the "customer's last 3 orders" query from the N+1 lesson's step 4 as one `sql` template statement (window function or `LATERAL`), run it inside a scratch file, and confirm no value in it is pasted as text — every value a `${...}`.

**Done when** the race gives exactly five `201`s in twenty, the join logs exactly one statement, the relational version's count is written down with its log evidence, and the last-three query runs as a single parameterised statement.

## Before moving on
<!-- bite: e05c05d8-7221-4a00-aa20-b6b791ae1c99 -->

That completes both ORM detours. You have now run the same three repositories — hand-written `pg`, Prisma, Drizzle — behind one pair of interfaces, and watched the hardest query in the project survive translation twice, with its guarantee intact both times. That was the point of 014's spectrum: the choice is now yours to make with evidence, per project, and to revisit when the signals change.

**Next:** [[backend/frameworks/express/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1: Lost Updates and Consistent Reads]] — restocks sent as changes, `SELECT ... FOR UPDATE`, and a summary whose numbers agree, all on the `pg` repositories. The detours do not block it; come back to 014a–014d whenever a real project makes the choice urgent.

## Related
<!-- bite: e519e3c1-8fa8-48cf-b657-2f782a937dd3 -->

- [[backend/frameworks/express/02-the-core-backend/014c-drizzle-1-the-menu-repository|Optional 014c]]: the schema and menu repository this builds on
- [[backend/frameworks/express/02-the-core-backend/014b-prisma-2-orders-relations-and-raw-sql|Optional 014b]]: the same last plate through Prisma — compare where each ORM wanted raw SQL
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]: join versus batch, and counting the queries

## About this lesson
<!-- bite: 4bcb25fc-2edf-481f-b782-308308b45bd1 -->

- **Not run yet:** written on 2026-12-12 without executing the code (the transaction race, the join and relational query counts are unverified). Listed in labs/README.md, "Labs not run yet", with live checks in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`: follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line and those rows.

**Level:** Intermediate, optional. Optional lesson 014d in [[backend/frameworks/express/index|Express]], part 2 of 2 on Drizzle, completing the optional ORM track (014a–014d) after Data with PostgreSQL 3. Written against Drizzle ORM current releases (`db.transaction`, the `sql` template, relational queries) over the `pg` pool from [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|lesson 012]], PostgreSQL 17. If your Drizzle version spells the relational API or `sql.raw` differently, its docs for your version win; the transaction, guarded update and join are the load-bearing parts.
