---
id: ea76adb4-b2c2-47be-9c0c-aa2f5f9a0c46
---

# Data with PostgreSQL 3: The Last Plate

The menu lives in Postgres now. But Mama has one plate of jollof left, and Ada and Bayo order it at the same moment. So who gets it, and how do we make sure it's never both?

## Before you start
<!-- bite: 9a93dc11-de95-48f3-8abf-242fab615a6b -->

You should have `src/db/pool.ts` and the Postgres menu repository from [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]].

After this lesson you will be able to:

1. Spot a check-then-act race, and fix it with a conditional `UPDATE`.
2. Use a transaction so "take the portions and create the order" either fully happens or doesn't happen at all.
3. Switch the whole app to Postgres with one change in the composition root.

## What a transaction is
<!-- bite: c57d90f7-6ce4-44a6-8a47-e2c43de87c53 -->

A transaction is a group of SQL statements that succeed or fail together: `BEGIN`, the statements, then `COMMIT` to keep them all or `ROLLBACK` to undo them all. Nothing in between is ever seen half-done.

This is part 3 of 3. We meet a race condition, fix it inside one statement, wrap the order in a transaction, and then switch the app over and race two orders for real.

## Where we stopped
<!-- bite: 8d16e103-1da7-4722-8a30-d3286669d4de -->

Part 2 gave us a menu repository on Postgres. Two jobs are left: the orders repository, which must take portions from the pot and write the order, and `server.ts`, which still builds the arrays. The first job hides the hardest bug in this subject so far.

## Terms used in this lesson
<!-- bite: 84458a1f-6936-4594-8fad-21b5b5bd2d96 -->

1. **Transaction**: This is a group of SQL statements that succeed or fail together. You start with `BEGIN`, end with `COMMIT` to keep everything, or `ROLLBACK` to undo everything.

## Step 1: the last plate, with a transaction
<!-- bite: c7e71431-69f8-490b-96fd-69f4b7c46498 -->

Now the hard problem. Mama has 1 plate of jollof left. Ada and Bayo order at the same moment.

The obvious code looks like this:

```ts
const dish = await menu.findById(id);          // Ada sees 1 left. Bayo sees 1 left.
if (dish.portionsLeft < quantity) throw ...;   // both pass
await menu.update(id, { portionsLeft: dish.portionsLeft - quantity }); // both set 0
await orders.create(...);                      // two orders, one plate
```

Between "look" and "take", the other request slipped in. This is called a **race condition**, and it's the kind of bug that never shows up when you test alone on your laptop, then shows up every Friday at lunch.

The fix has two parts.

**Part 1: look and take in one statement.**

```sql
UPDATE dishes
   SET portions_left = portions_left - $2
 WHERE id = $1 AND available AND portions_left >= $2
RETURNING price_naira
```

Postgres locks the row while it updates it. If Ada's update goes first, Bayo's update waits; then it checks `portions_left >= 1` again, finds 0, and updates **nothing**. No row comes back, so we know he was too late. No race.

**Part 2: take the plate and write the order together.** If we take the portion and then the order insert fails (a bug, the server crashes in between), Mama's pot shows one plate fewer and nobody has an order. A transaction makes both happen, or neither.

`src/db/transaction.ts`:

```ts
import type pg from "pg";

export async function inTransaction<T>(
  pool: pg.Pool,
  work: (tx: pg.PoolClient) => Promise<T>,
): Promise<T> {
  const client = await pool.connect();
  try {
    await client.query("BEGIN");
    const result = await work(client);
    await client.query("COMMIT");
    return result;
  } catch (err) {
    await client.query("ROLLBACK");
    throw err;
  } finally {
    client.release();
  }
}
```

It borrows **one** connection (a transaction only exists on one connection), runs your work on it between `BEGIN` and `COMMIT`, rolls back if anything throws, and always gives the connection back. That `finally` matters: forget `release()` and after ten orders the pool is empty and the whole app freezes.

Where does the transaction live? It must see both the `dishes` and `orders` tables, so we give the orders repository one job that needs both: **place an order, taking the portions**. The orders repository type becomes:

```ts
// src/orders/orders.types.ts
export type OrdersRepository = {
  placeTakingPortions(dishId: string, quantity: number): Promise<Order | null>;
  findById(id: string): Promise<Order | null>;
  updateStatus(id: string, status: OrderStatus): Promise<Order | null>;
};
```

`src/orders/orders.pg-repository.ts`:

```ts
import type pg from "pg";
import type { Order, OrdersRepository } from "./orders.types.ts";
import { inTransaction } from "../db/transaction.ts";

type OrderRow = {
  id: string;
  dish_id: string;
  quantity: number;
  total_naira: number;
  status: Order["status"];
  created_at: Date;
};

function toOrder(row: OrderRow): Order {
  return {
    id: row.id,
    dishId: row.dish_id,
    quantity: row.quantity,
    totalNaira: row.total_naira,
    status: row.status,
    createdAt: row.created_at.toISOString(),
  };
}

export function createPgOrdersRepository(pool: pg.Pool): OrdersRepository {
  return {
    placeTakingPortions(dishId, quantity) {
      return inTransaction(pool, async (tx) => {
        const taken = await tx.query<{ price_naira: number }>(
          `UPDATE dishes SET portions_left = portions_left - $2
            WHERE id = $1 AND available AND portions_left >= $2
           RETURNING price_naira`,
          [dishId, quantity],
        );
        if (taken.rowCount === 0) return null;

        const { rows } = await tx.query<OrderRow>(
          `INSERT INTO orders (dish_id, quantity, total_naira)
           VALUES ($1, $2, $3)
           RETURNING *`,
          [dishId, quantity, taken.rows[0].price_naira * quantity],
        );
        return toOrder(rows[0]);
      });
    },

    async findById(id) {
      const { rows } = await pool.query<OrderRow>("SELECT * FROM orders WHERE id = $1", [id]);
      return rows[0] ? toOrder(rows[0]) : null;
    },

    async updateStatus(id, status) {
      const { rows } = await pool.query<OrderRow>(
        "UPDATE orders SET status = $2 WHERE id = $1 RETURNING *",
        [id, status],
      );
      return rows[0] ? toOrder(rows[0]) : null;
    },
  };
}
```

(Add `createdAt: string` to the `Order` type. The database fills it in, and we'll need it for sorting and paging in [[backend/frameworks/express/03-designing-the-api-properly/017-listing-2|Pagination, Filtering, Searching, Sorting and Field Selection 2]].)

Notice the price comes from the `UPDATE ... RETURNING price_naira`, the price **at the moment of ordering**, read inside the transaction. If Mama changes the price a second later, this order keeps the price the customer saw.

And the service? It keeps the business rules and gives the "too late" answer its business meaning:

```ts
// src/orders/orders.service.ts
async place(dishId: string, quantity: number): Promise<Order> {
  if (quantity > 20) {
    throw ruleBroken("too-many-plates", "You can order at most 20 plates at once.");
  }
  const dish = await menuService.get(dishId);           // throws notFound
  if (!dish.available) {
    throw ruleBroken("dish-unavailable", `${dish.name} is finished for today.`);
  }
  const order = await ordersRepository.placeTakingPortions(dishId, quantity);
  if (!order) {
    throw ruleBroken("not-enough-portions", `There isn't enough ${dish.name} left for ${quantity}.`);
  }
  return order;
}
```

Is it a bit odd that the *orders* repository updates the *dishes* table? A little, and it's a real trade-off. The alternative is a "unit of work": the service opens the transaction and passes it to both repositories. That's cleaner on paper, but then the service has to know about database connections. For one operation like this, keeping the transaction inside one repository method is simpler and very common. If you find yourself needing many cross-table transactions, that's when the unit of work earns its keep.

## Seeing the last plate
<!-- bite: 9716e84c-d5a7-4422-be0e-65edc6483174 -->

Both ways side by side: looking then taking on the left, one conditional `UPDATE` on the right.

![The last plate: when Ada and Bayo both look then take, both see 1 left and two orders are made for one plate; with one conditional UPDATE, Ada takes it and gets 201, Bayo waits on the row lock, finds 0 left, updates nothing and gets 422 not-enough-portions](../../../images/ex-last-plate.svg)

## Step 2: one line in the composition root
<!-- bite: e396f5b7-a9bc-4668-bf2f-76c03f977d9e -->

```ts
// src/server.ts
import { createApp } from "./app.ts";
import { createPool } from "./db/pool.ts";
import { createPgMenuRepository } from "./menu/menu.pg-repository.ts";
import { createPgOrdersRepository } from "./orders/orders.pg-repository.ts";
import { createMenuService } from "./menu/menu.service.ts";
import { createOrdersService } from "./orders/orders.service.ts";
import { createKitchenOnly } from "./shared/kitchen-only.ts";

const databaseUrl = process.env.DATABASE_URL;
if (!databaseUrl) throw new Error("DATABASE_URL is not set");

const pool = createPool(databaseUrl);
const menuRepository = createPgMenuRepository(pool);
const ordersRepository = createPgOrdersRepository(pool);
const menuService = createMenuService({ menuRepository });
const ordersService = createOrdersService({ ordersRepository, menuService });
const kitchenOnly = createKitchenOnly(process.env.STAFF_KEY ?? "");

createApp({ menuService, ordersService, kitchenOnly }).listen(3000, () =>
  console.log("Mama Put API on http://localhost:3000"),
);
```

Compare it with Wiring Dependencies. `createInMemoryMenuRepository` became `createPgMenuRepository(pool)`. Nothing in `menu.service.ts`, `menu.routes.ts` or `app.ts` changed for the menu. Structuring an Express App and Wiring Dependencies were paying for this moment.

(The in-memory repositories stay. Tests use them in [[backend/frameworks/express/04-who-can-do-what/033-testing-1|Testing 1]], so update `createInMemoryOrdersRepository` to match the new type: it takes the in-memory menu repository and does the same check-and-take in plain code.)

## Trying the last plate
<!-- bite: edea349a-4531-43c5-aace-0f71eab9fad0 -->

```bash
npm run dev

# Set jollof to exactly 1 portion
curl -s -X PATCH http://localhost:3000/menu/1 -H "Content-Type: application/json" \
  -H "X-Staff-Key: jollof123" -d '{"portionsLeft":1}'

# Two orders at the same moment (the & runs the first in the background)
curl -s -X POST http://localhost:3000/orders -H "Content-Type: application/json" \
  -d '{"dishId":"1","quantity":1}' &
curl -s -X POST http://localhost:3000/orders -H "Content-Type: application/json" \
  -d '{"dishId":"1","quantity":1}'
```

Predict before you run it: how many get `201`, and what does the other one get? Exactly one gets the order. The other gets `422 not-enough-portions`. Run it ten times; it's never two.

Then stop the app, start it again, and `curl http://localhost:3000/orders/1`. The order is still there. Okay!!!!! Mama's notebook works.

## Do you need an ORM?
<!-- bite: ae1a3424-20bc-4a93-ac84-2be1c10635ce -->

Express gives you a router and nothing else — no database layer, no ORM. Everything you just built by hand (the pool, the repositories, the row mapping, the guarded `UPDATE`) is machinery a library could do for you: an **ORM** writes the SQL from your types and maps rows to objects. Production Express apps very often add one — Prisma is the best known, Drizzle the lighter SQL-shaped alternative — and just as often keep hand-written SQL for the queries that matter, behind the same repository interfaces you built in Structuring an Express App. The main track of this subject stays on `pg`, because you should feel both sides. But there are **optional lessons right after this one** that build both roads — Prisma (013b–013c) and Drizzle (013d–013e) — behind the same `MenuRepository` and `OrdersRepository` types, last plate and all. [[backend/frameworks/express/02-the-core-backend/013a-do-you-need-an-orm|Optional 013a: Do You Need an ORM?]] is the choosing lesson; the main track continues at 014 with `pg` whenever you're ready (or never, if a detour convinces you).

## The TypeScript in this lesson
<!-- bite: 9df71d69-f997-4f74-81c1-45f295bc4c92 -->

1. **`async function inTransaction<T>(..., work: (tx: pg.PoolClient) => Promise<T>): Promise<T>`**: Generic again. `T` is whatever your `work` returns. Pass work that returns an `Order | null`, and `inTransaction` returns `Promise<Order | null>`. One helper, any result type.
2. **`try { } catch { } finally { }`**: `try` runs the code; `catch` runs only if something threw; `finally` runs **no matter what**, success or failure. That's why `client.release()` lives in `finally`.
3. **`Order["status"]`**: The type of the `status` field of `Order`, so the row type reuses `"pending" | "ready" | "collected"` instead of repeating it.
4. **`process.env.STAFF_KEY ?? ""`**: Use the setting, or an empty text if it's missing. (An empty key means nobody gets in, which is the safe direction. Production Config and Docker 1 refuses to start without it.)

## Your project so far
<!-- bite: 999bf21d-21fc-48a9-a3f4-3cba4600f878 -->

```text
mama-put-api/
├── .env                          ← NEW: DATABASE_URL, STAFF_KEY (never committed)
├── .env.example                  ← NEW: the same settings with fake values (committed)
├── .gitignore                    ← node_modules/ and .env
├── package.json                  ← pg added; dev, migrate, seed, check scripts
├── package-lock.json
├── tsconfig.json
├── migrations/
│   ├── 001_create_dishes.sql     ← NEW: the dishes table, with portions_left and CHECKs
│   └── 002_create_orders.sql     ← NEW: the orders table, with a foreign key to dishes
└── src/
    ├── server.ts                 ← builds the pool and the Postgres repositories
    ├── app.ts
    ├── db/
    │   ├── pool.ts               ← NEW: createPool(), the Queryable type
    │   ├── transaction.ts        ← NEW: inTransaction()
    │   ├── migrate.ts            ← NEW: the migration runner (npm run migrate)
    │   └── seed.ts               ← NEW: Mama's starting menu (npm run seed)
    ├── menu/
    │   ├── menu.schemas.ts       ← NewDish now includes portionsLeft
    │   ├── menu.types.ts         ← Dish now has portionsLeft
    │   ├── menu.repository.ts    ← the in-memory version, kept for tests
    │   ├── menu.pg-repository.ts ← NEW: the same MenuRepository, on Postgres
    │   ├── menu.service.ts
    │   └── menu.routes.ts
    ├── orders/
    │   ├── orders.schemas.ts
    │   ├── orders.types.ts       ← Order has createdAt; OrdersRepository has placeTakingPortions
    │   ├── orders.repository.ts  ← in-memory version, updated to the new type
    │   ├── orders.pg-repository.ts ← NEW: the transaction that takes portions and writes the order
    │   ├── orders.service.ts     ← "not-enough-portions" rule
    │   ├── orders.service.test.ts
    │   └── orders.routes.ts
    └── shared/
        ├── errors.ts
        ├── request-id.ts
        ├── validate.ts
        ├── log-requests.ts
        ├── kitchen-only.ts
        ├── not-found.ts
        └── error-handler.ts
```

## Common mistakes
<!-- bite: f18decec-1e4d-4ca1-9cc0-8f9b320083b6 -->

1. **Forgetting `client.release()`.** The pool runs dry and every request hangs. Always release in `finally`.
2. **Running a transaction on `pool.query`.** Each `pool.query` may use a *different* connection, so `BEGIN` on one and `COMMIT` on another does nothing useful. A transaction needs one borrowed client for all its statements.
3. **Check-then-act.** Reading a value, deciding in JavaScript, then writing it back is a race. Put the condition in the `UPDATE`'s `WHERE`.

## Check your understanding
<!-- bite: 37f1eafe-d7df-4bb1-8912-bd5bb747143b -->

Try each one before you open the answer.

1. <!-- q: open id="a29d66c9" -->
   An orders repository does the `UPDATE dishes ...` and the `INSERT INTO orders ...` with two separate `pool.query` calls, not inside `inTransaction`. What can go wrong?

   <details><summary>Answer</summary>

   The two statements may run on different connections with no transaction around them. If the insert fails after the update (a bug, a crash), a portion is taken and no order exists. They're no longer guaranteed to happen together.

   </details>

2. <!-- q: mcq id="0e5f4670" -->
   Mama runs two copies of the app behind a load balancer, both using the same Postgres. Does the last-plate fix still work?

   - [x] Yes: the row lock and the condition are in the database both copies share
   - [ ] No: each copy needs its own lock
   - [ ] Only if the load balancer sends both orders to the same copy
   - [ ] Only with a Redis lock as well

   <details><summary>Answer</summary>

   The protection is in Postgres, which both copies share: the row lock and the `portions_left >= $2` condition. The copies don't need to know about each other.

   </details>

3. <!-- q: exact id="75e3f847" answer="5" accept="five" -->
   A dish has 5 portions left. 20 customers each order 1 plate at the same moment, and the repository uses `UPDATE dishes SET portions_left = portions_left - 1 WHERE id = $1 AND portions_left >= 1`. How many orders succeed?

   <details><summary>Answer</summary>

   5. Each `UPDATE` waits its turn on the row; after five of them the condition `portions_left >= 1` is false, so the other fifteen update nothing and get 422.

   </details>

4. <!-- q: mcq id="84b23866" -->
   Why does `inTransaction` call `client.release()` inside `finally`?

   - [x] So the connection goes back to the pool even when the work throws
   - [ ] Because `release` only works in `finally`
   - [ ] To commit the transaction
   - [ ] So the rollback runs first

   <details><summary>Answer</summary>

   `finally` runs whether the work succeeded or threw. Released only on success, every failed order would keep its connection forever, and the pool would run dry.

   </details>

5. <!-- q: open id="6f9a7f6d" -->
   The obvious code reads the dish, checks `portionsLeft` in JavaScript, then writes the new number back. Why is that a race, and why does putting the condition in the `UPDATE`'s `WHERE` fix it?

   <details><summary>Answer</summary>

   Between the read and the write, another request can read the same old number, so both pass the check. In one `UPDATE`, Postgres locks the row, and the second request re-checks the condition after the first commits, so it sees the new number.

   </details>

## Practice
<!-- bite: ed3ecc59-aa2d-4d18-aa57-9f49d96c2871 -->

1. Add a rule to `orders.pg-repository.ts`'s `updateStatus`: only move forward. Do it in SQL, with a `WHERE` that only matches allowed changes (pending → ready, ready → collected), so two kitchen staff clicking at once can't skip a step. Return `null` if nothing matched, and have the service throw `conflict("bad-status-change", ...)`.
2. Try the race again with 20 parallel orders for 5 portions (`for i in $(seq 20); do curl ... & done; wait`). Count the 201s.

**Done when** a dish with a description survives a restart, the status can't go backwards even with two parallel requests, and the 20-for-5 test gives exactly five 201s.

## Before moving on
<!-- bite: 079c9f0e-affa-40db-bc2b-626656032a03 -->

Mama Put API now keeps everything in Postgres. Data survives restarts, two copies of the app agree, and the last plate goes to exactly one customer.

But the last plate was one race, on one row, fixed by one `UPDATE`. Staff restocking the same pot, customers changing an order, and the kitchen reading several numbers at once are races too, and they need more than one statement.

**Next:** [[backend/frameworks/express/02-the-core-backend/014-transactions-and-isolation-1|Transactions and Isolation 1: Lost Updates and Consistent Reads]]. Restocks that never get lost, a lock before deciding, and a summary whose numbers agree.

## Related
<!-- bite: eabce692-a667-4de6-b0e7-b3128a87b309 -->

- [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|Previous: Data with PostgreSQL 2]]
- [[backend/05-database-internals/08-transactions-2/index|Transactions 2]]: the last plate sold twice, stepped through on two connections
- [[backend/05-database-internals/index|Database Internals]] — the ideas in any framework: indexes, plans, transactions, isolation, N+1, pools and migrations
- [[databases/index|Databases]] — how Postgres works inside: indexes, transactions and locks
- [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries]] — the other half of "don't do it twice", which we build in Idempotency 1 and 2

## About this lesson
<!-- bite: 894ba8e7-aca8-488c-b568-17d395a23fbd -->

**Level:** Intermediate. Lesson 13, part 3 of 3 on PostgreSQL, in [[backend/frameworks/express/index|Express]]. Covers the check-then-act race, a conditional `UPDATE` to stop the last-plate race, a transaction helper, and switching the composition root to the Postgres repositories. Written against `pg` 8 and PostgreSQL 17. Split from the single "Data with PostgreSQL" lesson on 2026-12-09.
