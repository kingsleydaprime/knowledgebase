---
id: cedfe1fe-34fd-416d-85f8-a62e1f4e0cd1
---

# Data with PostgreSQL 3: The Last Plate

The menu lives in Postgres now. But Mama has one plate of jollof left, and Ada and Bayo order it at the same moment. So who gets it, and how do we make sure it's never both?

## Before you start
<!-- bite: 5ff578df-1af8-40d9-93dd-fc1a2c3137d6 -->

You should have the pool in `DatabaseModule` and the Postgres menu feature from [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|Data with PostgreSQL 2]]: `PgMenuRepository` bound to the `MENU_REPOSITORY` token in `MenuModule`, `MenuService` and `MenuController` answering under `/v1/menu`.

After this lesson you will be able to:

1. Spot a check-then-act race, and fix it with a conditional `UPDATE`.
2. Use a transaction so "take the portions and create the order" either fully happens or doesn't happen at all.
3. Switch orders on with one line in the composition root (`AppModule`'s imports), beside the menu you already bound.

## What a transaction is
<!-- bite: 4d097416-0c18-452e-81df-e102f3ef6a3f -->

A transaction is a group of SQL statements that succeed or fail together: `BEGIN`, the statements, then `COMMIT` to keep them all or `ROLLBACK` to undo them all. Nothing in between is ever seen half-done.

This is part 3 of 3. We meet a race condition, fix it inside one statement, wrap the order in a transaction, build the orders feature on it, and then race two orders for real.

## Where we stopped
<!-- bite: 181e5109-b30f-4a0a-9244-c7ee1f12aa89 -->

Part 2 gave us a menu repository on Postgres, wired in `MenuModule`. One feature is still missing: orders, which must take portions from the pot and write the order. That job hides the hardest bug in this subject so far.

## Terms used in this lesson
<!-- bite: 6218489c-26a5-4432-aa80-42d096f271ba -->

1. **Transaction**: This is a group of SQL statements that succeed or fail together. You start with `BEGIN`, end with `COMMIT` to keep everything, or `ROLLBACK` to undo everything.
2. **Race condition**: This is a bug that appears only when two requests interleave at the wrong moment — each one sees yesterday's answer and acts on it. Checking a value and then acting on the check, in two separate steps, is the classic shape.

## Step 1: the last plate, with a transaction
<!-- bite: b37680e0-90e8-41c6-b0e2-8a70b2915ba8 -->

Now the hard problem. Mama has 1 plate of jollof left. Ada and Bayo order at the same moment.

The obvious code looks like this:

```ts
const dish = await menuRepository.findById(id);          // Ada sees 1 left. Bayo sees 1 left.
if (dish.portionsLeft < quantity) throw ...;             // both pass
await menuRepository.update(id, { portionsLeft: dish.portionsLeft - quantity }); // both set 0
await ordersRepository.create(...);                      // two orders, one plate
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

`src/shared/database/transaction.ts`:

```ts
import type { Pool, PoolClient } from "pg";

export async function inTransaction<T>(
  pool: Pool,
  work: (tx: PoolClient) => Promise<T>,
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

Where does the transaction live? It must see both the `dishes` and `orders` tables, so we give the orders repository one job that needs both: **place an order, taking the portions**. The orders contract becomes:

`src/modules/orders/orders.types.ts`:

```ts
export const ORDER_STATUSES = ["pending", "ready", "collected"] as const;
export type OrderStatus = (typeof ORDER_STATUSES)[number];

export interface Order {
  id: string;
  dishId: string;
  quantity: number;
  totalNaira: number;
  status: OrderStatus;
  createdAt: string;
}

export interface OrdersRepository {
  placeTakingPortions(dishId: string, quantity: number): Promise<Order | null>;
  findById(id: string): Promise<Order | null>;
  updateStatus(id: string, status: OrderStatus): Promise<Order | null>;
}

export const ORDERS_REPOSITORY = "ORDERS_REPOSITORY";
```

`src/modules/orders/pg-orders.repository.ts`:

```ts
import { Inject, Injectable } from "@nestjs/common";
import type { Pool } from "pg";
import { PG_POOL } from "../../shared/database/database.module";
import { inTransaction } from "../../shared/database/transaction";
import type { Order, OrdersRepository } from "./orders.types";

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

@Injectable()
export class PgOrdersRepository implements OrdersRepository {
  constructor(@Inject(PG_POOL) private readonly pool: Pool) {}

  placeTakingPortions(dishId: string, quantity: number): Promise<Order | null> {
    return inTransaction(this.pool, async (tx) => {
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
  }

  async findById(id: string): Promise<Order | null> {
    const { rows } = await this.pool.query<OrderRow>(
      "SELECT * FROM orders WHERE id = $1",
      [id],
    );
    return rows[0] ? toOrder(rows[0]) : null;
  }

  async updateStatus(id: string, status: Order["status"]): Promise<Order | null> {
    const { rows } = await this.pool.query<OrderRow>(
      "UPDATE orders SET status = $2 WHERE id = $1 RETURNING *",
      [id, status],
    );
    return rows[0] ? toOrder(rows[0]) : null;
  }
}
```

Notice the price comes from the `UPDATE ... RETURNING price_naira`, the price **at the moment of ordering**, read inside the transaction. If Mama changes the price a second later, this order keeps the price the customer saw. An ORM version of this method will meet exactly this point again in the optional lessons — hold onto it.

And the service? It keeps the business rules and gives the "too late" answer its business meaning. It needs the menu, so it asks for `MenuService` — the class `MenuModule` exports for exactly this (providers stay private to their module until exported, the Folder Structure lesson's rule):

```ts
// src/modules/orders/orders.service.ts
import {
  Inject,
  Injectable,
  NotFoundException,
  UnprocessableEntityException,
} from "@nestjs/common";
import { MenuService } from "../menu/menu.service";
import type { CreateOrderDto } from "./dto/create-order.dto";
import { ORDERS_REPOSITORY, type Order, type OrdersRepository, type OrderStatus } from "./orders.types";

@Injectable()
export class OrdersService {
  constructor(
    private readonly menuService: MenuService,
    @Inject(ORDERS_REPOSITORY) private readonly ordersRepository: OrdersRepository,
  ) {}

  async place(dto: CreateOrderDto): Promise<Order> {
    const dish = await this.menuService.get(dto.dishId); // throws 404 if missing
    if (!dish.available) {
      throw new UnprocessableEntityException(`${dish.name} is finished for today.`);
    }
    const order = await this.ordersRepository.placeTakingPortions(dish.id, dto.quantity);
    if (!order) {
      throw new UnprocessableEntityException(
        `There isn't enough ${dish.name} left for ${dto.quantity}.`,
      );
    }
    return order;
  }

  async get(id: string): Promise<Order> {
    const order = await this.ordersRepository.findById(id);
    if (!order) throw new NotFoundException(`Order ${id} not found`);
    return order;
  }

  async updateStatus(id: string, status: OrderStatus): Promise<Order> {
    const order = await this.ordersRepository.updateStatus(id, status);
    if (!order) throw new NotFoundException(`Order ${id} not found`);
    return order;
  }
}
```

Is it a bit odd that the *orders* repository updates the *dishes* table? A little, and it's a real trade-off. The alternative is a "unit of work": the service opens the transaction and passes it to both repositories. That's cleaner on paper, but then the service has to know about database connections. For one operation like this, keeping the transaction inside one repository method is simpler and very common. If you find yourself needing many cross-table transactions, that's when the unit of work earns its keep.

## Seeing the last plate
<!-- bite: 0f220866-af00-4f0b-805b-d841db7c93bb -->

Both ways side by side: looking then taking on the left, one conditional `UPDATE` on the right.

![The last plate: when Ada and Bayo both look then take, both see 1 left and two orders are made for one plate; with one conditional UPDATE, Ada takes it and gets 201, Bayo waits on the row lock, finds 0 left, updates nothing and gets 422](../../../images/ns-last-plate.svg)

## Step 2: the orders feature, switched on in one line
<!-- bite: f8456775-e7e9-43e1-a8a6-e27acfc6ca86 -->

The DTO and controller are the same shape as the menu's. `src/modules/orders/dto/create-order.dto.ts`:

```ts
import { IsInt, IsNumberString, Max, Min } from "class-validator";

export class CreateOrderDto {
  @IsNumberString()
  dishId: string;

  @IsInt()
  @Min(1)
  @Max(20)
  quantity: number;
}
```

`src/modules/orders/dto/update-order-status.dto.ts`:

```ts
import { IsIn } from "class-validator";
import { ORDER_STATUSES, type OrderStatus } from "../orders.types";

export class UpdateOrderStatusDto {
  @IsIn(ORDER_STATUSES)
  status: OrderStatus;
}
```

`src/modules/orders/orders.controller.ts`:

```ts
import { Body, Controller, Get, Param, Patch, Post } from "@nestjs/common";
import type { CreateOrderDto } from "./dto/create-order.dto";
import type { UpdateOrderStatusDto } from "./dto/update-order-status.dto";
import { OrdersService } from "./orders.service";

@Controller("orders")
export class OrdersController {
  constructor(private readonly ordersService: OrdersService) {}

  @Post()
  place(@Body() dto: CreateOrderDto) {
    return this.ordersService.place(dto);
  }

  @Get(":id")
  get(@Param("id") id: string) {
    return this.ordersService.get(id);
  }

  @Patch(":id/status")
  updateStatus(@Param("id") id: string, @Body() dto: UpdateOrderStatusDto) {
    return this.ordersService.updateStatus(id, dto.status);
  }
}
```

`src/modules/orders/orders.module.ts` — note the two wirings: the repository token binds to the Postgres class (the line the ORM lessons will move), and `MenuModule` is imported because `OrdersService` needs the exported `MenuService`:

```ts
import { Module } from "@nestjs/common";
import { MenuModule } from "../menu/menu.module";
import { ORDERS_REPOSITORY } from "./orders.types";
import { OrdersController } from "./orders.controller";
import { OrdersService } from "./orders.service";
import { PgOrdersRepository } from "./pg-orders.repository";

@Module({
  imports: [MenuModule],
  controllers: [OrdersController],
  providers: [
    OrdersService,
    { provide: ORDERS_REPOSITORY, useClass: PgOrdersRepository },
  ],
})
export class OrdersModule {}
```

That means `MenuModule` must export its service. One line there:

```ts
// src/modules/menu/menu.module.ts — add exports
exports: [MenuService],
```

And the composition root itself — `src/app.module.ts` gains exactly one import:

```ts
imports: [ConfigModule.forRoot(), DatabaseModule, MenuModule, OrdersModule],
```

Compare with part 2. The menu needed its module added the same way; orders now joins it, and nothing in `menu.service.ts`, `menu.controller.ts` or the exception filter changed to make room. The module/provider structure was paying for this moment.

## Trying the last plate
<!-- bite: 72426fa9-98ca-440a-953e-91e4e9b5dfbf -->

```bash
npm run start:dev

# Set jollof to exactly 1 portion
curl -s -X PATCH http://localhost:3000/v1/menu/1 -H "Content-Type: application/json" \
  -d '{"portionsLeft":1}'

# Two orders at the same moment (the & runs the first in the background)
curl -s -X POST http://localhost:3000/v1/orders -H "Content-Type: application/json" \
  -d '{"dishId":"1","quantity":1}' &
curl -s -X POST http://localhost:3000/v1/orders -H "Content-Type: application/json" \
  -d '{"dishId":"1","quantity":1}'
```

Predict before you run it: how many get `201`, and what does the other one get? Exactly one gets the order. The other gets `422` — "There isn't enough Jollof rice left for 1." Run it ten times; it's never two.

Then stop the app, start it again, and `curl http://localhost:3000/v1/orders/1`. The order is still there. Okay!!!!! Mama's notebook works.

## Do you need an ORM?
<!-- bite: 28c3b96f-0356-447e-b2a7-21a6f52f8fa1 -->

Nest gives you modules, providers and dependency injection — but no data layer. Everything you just built by hand (the pool provider, the repositories, the row mapping, the guarded `UPDATE`) is machinery a library could do for you: an **ORM** writes the SQL from your types and maps rows to objects. Production Nest apps very often add one — Prisma is the best known, and the setup notes this subject started from (now folded into the optional track) are Prisma-shaped: a `PrismaService` in a global `PrismaModule`, the way shared infrastructure is wired here. Drizzle is the lighter SQL-shaped alternative, and just as often kept beside hand-written SQL for the queries that matter, behind the same repository tokens you built in Services. The main track of this subject stays on `pg`, because you should feel both sides. But there are **optional lessons right after this one** that build both roads — Prisma (014b–014c) and Drizzle (014d–014e) — behind the same `MENU_REPOSITORY` and `ORDERS_REPOSITORY` tokens, last plate and all. [[backend/frameworks/nestjs/02-the-core-backend/014a-do-you-need-an-orm|Optional 014a: Do You Need an ORM?]] is the choosing lesson; the main track continues at 015 whenever you're ready (or never, if a detour convinces you).

## The NestJS and TypeScript in this lesson
<!-- bite: ebf1e3cd-8e67-4cb5-b509-e44ae30563bf -->

1. **`async function inTransaction<T>(..., work: (tx: PoolClient) => Promise<T>): Promise<T>`**: Generic again. `T` is whatever your `work` returns. Pass work that returns an `Order | null`, and `inTransaction` returns `Promise<Order | null>`. One helper, any result type.
2. **`try { } catch { } finally { }`**: `try` runs the code; `catch` runs only if something threw; `finally` runs **no matter what**, success or failure. That's why `client.release()` lives in `finally`.
3. **`Order["status"]`**: The type of the `status` field of `Order`, so the row type reuses the status union instead of repeating it.
4. **`exports: [MenuService]`**: Providers are private to their module until exported. `OrdersModule` imports `MenuModule` and can inject `MenuService`; it still cannot see `MENU_REPOSITORY`, and does not need to. Visibility is the module system's, not a convention.

## Your project so far
<!-- bite: 5794943a-8900-4390-a35f-164034abd0d6 -->

```text
mama-put-api/
├── migrations/   001 · 002 · 003 (from part 1's practice)
└── src/
    ├── app.module.ts             ← imports now end: ..., MenuModule, OrdersModule
    ├── main.ts                   (unchanged)
    ├── shared/
    │   └── database/
    │       ├── database.module.ts   (PG_POOL provider)
    │       ├── transaction.ts       ← NEW: inTransaction()
    │       ├── migrate.ts · seed.ts
    └── modules/
        ├── menu/
        │   ├── menu.module.ts    ← now also exports MenuService
        │   ├── pg-menu.repository.ts
        │   ├── menu.service.ts · menu.controller.ts · dto/
        │   └── menu.types.ts
        └── orders/
            ├── orders.types.ts          ← NEW: Order, OrdersRepository, ORDERS_REPOSITORY
            ├── pg-orders.repository.ts  ← NEW: the transaction that takes portions and writes the order
            ├── orders.service.ts        ← NEW: 404 / 422 rules over MenuService + the repository
            ├── orders.controller.ts     ← NEW: POST /v1/orders, GET, PATCH :id/status
            ├── orders.module.ts         ← NEW: imports MenuModule, binds the token to Postgres
            └── dto/
                ├── create-order.dto.ts        ← NEW
                └── update-order-status.dto.ts ← NEW
```

## Common mistakes
<!-- bite: 27717f65-22b9-46f6-b31a-febad548c074 -->

1. **Forgetting `client.release()`.** The pool runs dry and every request hangs. Always release in `finally`.
2. **Running a transaction on `pool.query`.** Each `pool.query` may use a *different* connection, so `BEGIN` on one and `COMMIT` on another does nothing useful. A transaction needs one borrowed client for all its statements.
3. **Check-then-act.** Reading a value, deciding in TypeScript, then writing it back is a race. Put the condition in the `UPDATE`'s `WHERE`.
4. **Injecting another module's provider without an export.** If Nest says it can't resolve `MenuService`, the module that owns it does not export it, or yours does not import that module. Both halves, every time.

## Check your understanding
<!-- bite: fa41ca1e-0a33-4fef-aaeb-3954c5009da5 -->

Try each one before you open the answer.

1. <!-- q: open id="a5228f58" -->
   An orders repository does the `UPDATE dishes ...` and the `INSERT INTO orders ...` with two separate `pool.query` calls, not inside `inTransaction`. What can go wrong?

   <details><summary>Answer</summary>

   The two statements may run on different connections with no transaction around them. If the insert fails after the update (a bug, a crash), a portion is taken and no order exists. They're no longer guaranteed to happen together.

   </details>

2. <!-- q: mcq id="7db8aede" -->
   Mama runs two copies of the app behind a load balancer, both using the same Postgres. Does the last-plate fix still work?

   - [x] Yes: the row lock and the condition are in the database both copies share
   - [ ] No: each copy needs its own lock
   - [ ] Only if the load balancer sends both orders to the same copy
   - [ ] Only with a Redis lock as well

   <details><summary>Answer</summary>

   The protection is in Postgres, which both copies share: the row lock and the `portions_left >= $2` condition. The copies don't need to know about each other.

   </details>

3. <!-- q: exact id="fd7fea01" answer="5" accept="five" -->
   A dish has 5 portions left. 20 customers each order 1 plate at the same moment, and the repository uses `UPDATE dishes SET portions_left = portions_left - 1 WHERE id = $1 AND portions_left >= 1`. How many orders succeed?

   <details><summary>Answer</summary>

   5. Each `UPDATE` waits its turn on the row; after five of them the condition `portions_left >= 1` is false, so the other fifteen update nothing and get 422.

   </details>

4. <!-- q: mcq id="bb9bb98c" -->
   Why does `inTransaction` call `client.release()` inside `finally`?

   - [x] So the connection goes back to the pool even when the work throws
   - [ ] Because `release` only works in `finally`
   - [ ] To commit the transaction
   - [ ] So the rollback runs first

   <details><summary>Answer</summary>

   `finally` runs whether the work succeeded or threw. Released only on success, every failed order would keep its connection forever, and the pool would run dry.

   </details>

5. <!-- q: open id="f32cb873" -->
   The obvious code reads the dish, checks `portionsLeft` in TypeScript, then writes the new number back. Why is that a race, and why does putting the condition in the `UPDATE`'s `WHERE` fix it?

   <details><summary>Answer</summary>

   Between the read and the write, another request can read the same old number, so both pass the check. In one `UPDATE`, Postgres locks the row, and the second request re-checks the condition after the first commits, so it sees the new number.

   </details>

## Practice
<!-- bite: c6721cb5-0d6e-4176-b331-0a49a0381b83 -->

1. Add a rule to `orders`' `updateStatus`: only move forward. Do it in SQL, with a `WHERE` that only matches allowed changes (pending → ready, ready → collected), so two kitchen staff clicking at once can't skip a step. Return `null` if nothing matched, and have the service throw `ConflictException`.
2. Try the race again with 20 parallel orders for 5 portions (`for i in $(seq 20); do curl ... & done; wait`). Count the 201s.

**Done when** a dish with a description survives a restart, the status can't go backwards even with two parallel requests, and the 20-for-5 test gives exactly five 201s.

## Before moving on
<!-- bite: 9d0a043e-ca36-4393-bd8a-c988555ef4bd -->

Mama Put API now keeps everything in Postgres. Data survives restarts, two copies of the app agree, and the last plate goes to exactly one customer.

But the last plate was one race, on one row, fixed by one `UPDATE`. Staff restocking the same pot, customers changing an order, and the kitchen reading several numbers at once are races too, and they need more than one statement.

**Next:** [[backend/frameworks/nestjs/02-the-core-backend/015-database-design-patterns|Database Design Patterns]]. Restocks that never get lost, a lock before deciding, and a summary whose numbers agree — after the optional ORM detour (014a–014e), if you take it.

## Related
<!-- bite: 60007775-6f40-432f-a50e-24031773cd47 -->

- [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|Previous: Data with PostgreSQL 2]]
- [[backend/05-database-internals/08-transactions-2/index|Transactions 2]]: the last plate sold twice, stepped through on two connections
- [[backend/05-database-internals/index|Database Internals]] — the ideas in any framework: indexes, plans, transactions, isolation, N+1, pools and migrations
- [[databases/index|Databases]] — how Postgres works inside: indexes, transactions and locks

## About this lesson
<!-- bite: abd6379f-d625-4034-a617-2462949a7ae3 -->

- **Not run yet:** written on 2026-12-12 without executing the code (the conditional-UPDATE race through the Nest orders feature, the 20-for-5 count and the restart walk are unverified). Listed in labs/README.md, "Labs not run yet", with live checks in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`: follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line and those rows.

**Level:** Intermediate. Lesson 014, part 3 of 3 on PostgreSQL, in [[backend/frameworks/nestjs/index|NestJS]]. Covers the check-then-act race, a conditional `UPDATE` to stop the last-plate race, a transaction helper, the orders feature wired through `OrdersModule`, and switching it on with one import in `AppModule`. Written against `pg` 8 and PostgreSQL 17. The main track continues at Database Design Patterns (015) with these `pg` repositories; the ORM versions are the optional track after this lesson.
