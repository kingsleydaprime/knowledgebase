---
id: 8e73623b-9b11-4df7-af1e-ef477e21023d
---

# Data with PostgreSQL 2: The Pool and a Real Repository

In part 1 we built the tables, but the app still reads its arrays. So how does an Express app talk to Postgres, quickly and safely, without any other file noticing the change?

## Before you start
<!-- bite: d1d7a42f-72df-4ad6-8b90-c6e0fa114075 -->

You should have the `dishes` and `orders` tables from [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]], with Mama's menu seeded and `npm run migrate` working.

After this lesson you will be able to:

1. Connect the app to Postgres with a connection pool, and say why a pool beats a connection per request.
2. Write a repository that meets the same `MenuRepository` type on Postgres, mapping rows to our own shape.
3. Use placeholders for every value, and build a dynamic `UPDATE` from an allow-list, so SQL injection can't happen.

## What a repository on Postgres is
<!-- bite: c726296c-4191-4d79-901a-e387996731b4 -->

A repository on Postgres is the same storekeeper from Structuring an Express App, with a real storeroom: it has exactly the functions `MenuRepository` promises (`list`, `findById`, `create`, `update`, `remove`), but each one runs SQL through a shared pool of connections instead of touching an array.

This is part 2 of 3. We open the pool, write the menu repository, and see why the way values reach the SQL matters so much. Part 3 wires everything in and fixes the last-plate race.

## Where we stopped
<!-- bite: 738792be-a64b-4d80-8fa8-b814710ac120 -->

Part 1 left us with tables full of Mama's menu, and an app that ignores them. Opening a fresh connection for every request would work, slowly: each one takes tens of milliseconds, and Postgres struggles with hundreds open at once. And every query we write from now on takes values from the outside world, which is exactly where SQL injection comes from.

## Terms used in this lesson
<!-- bite: f60f4c39-f655-41a3-8a07-0de420892dd8 -->

1. **Connection**: This is an open line between your app and the database. Opening one takes time (tens of milliseconds), so you don't want to open a new one for every request.
2. **Connection pool**: This is a small set of connections the app opens once and reuses. A request borrows a connection, runs its queries, and gives it back. `pg.Pool` does this for us.
3. **Parameterised query**: This is a query where values are sent separately from the SQL text, as `$1`, `$2`. The database never mixes them into the SQL, so a value can never be run as SQL. This is what stops **SQL injection**.

## Step 1: the pool
<!-- bite: 1aefc41a-2619-4bdf-ac5e-decf79fdc91b -->

`src/db/pool.ts`:

```ts
import pg from "pg";

export function createPool(connectionString: string) {
  const pool = new pg.Pool({ connectionString, max: 10 });
  pool.on("error", (err) => {
    console.error("idle database connection failed", err);
  });
  return pool;
}

export type Queryable = pg.Pool | pg.PoolClient;
```

`max: 10` means at most ten connections at once. If eleven requests need the database at the same instant, the eleventh waits a few milliseconds for one to be returned. That's a good thing: Postgres slows down badly with too many connections, and the pool protects it. ([[databases/index|Databases]] explains why.)

`Queryable` is "either the pool, or one borrowed connection". Both have a `.query()` method, and the repository will accept either. That matters for transactions.

## Seeing the pool
<!-- bite: 93d549e4-e0ed-4a5e-af45-dba22d668402 -->

Here is what `max: 10` means when the kitchen gets busy.

![A pool with max 10: eleven requests need the database at once, ten borrow a connection and give it back, and the eleventh waits a few milliseconds for the first one returned](../../../images/ex-pool.svg)

## Step 2: the menu repository, for real
<!-- bite: 3b14b33e-08b4-4b81-94c5-2a9446f52829 -->

The `Dish` type gets the new field:

```ts
// src/menu/menu.types.ts
export type Dish = {
  id: string;
  name: string;
  priceNaira: number;
  available: boolean;
  portionsLeft: number;
};
```

(Add `portionsLeft: z.number().int().min(0).max(500)` to `NewDishSchema` too, so the kitchen can say how much it cooked.)

`src/menu/menu.pg-repository.ts`:

```ts
import type pg from "pg";
import type { Dish, MenuRepository, NewDish, DishChanges } from "./menu.types.ts";
import { conflict } from "../shared/errors.ts";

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

export function createPgMenuRepository(pool: pg.Pool): MenuRepository {
  return {
    async list() {
      const { rows } = await pool.query<DishRow>("SELECT * FROM dishes ORDER BY id");
      return rows.map(toDish);
    },

    async findById(id) {
      const { rows } = await pool.query<DishRow>("SELECT * FROM dishes WHERE id = $1", [id]);
      return rows[0] ? toDish(rows[0]) : null;
    },

    async create(input: NewDish) {
      const { rows } = await pool.query<DishRow>(
        `INSERT INTO dishes (name, price_naira, portions_left)
         VALUES ($1, $2, $3)
         RETURNING *`,
        [input.name, input.priceNaira, input.portionsLeft],
      );
      return toDish(rows[0]);
    },

    async update(id, changes: DishChanges) {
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
      const { rows } = await pool.query<DishRow>(
        `UPDATE dishes SET ${sets.join(", ")} WHERE id = $${values.length} RETURNING *`,
        values,
      );
      return rows[0] ? toDish(rows[0]) : null;
    },

    async remove(id) {
      try {
        const result = await pool.query("DELETE FROM dishes WHERE id = $1", [id]);
        return result.rowCount === 1;
      } catch (err) {
        if ((err as { code?: string }).code === "23503") {
          throw conflict("dish-has-orders", "This dish has orders, so it can't be deleted. Mark it unavailable instead.");
        }
        throw err;
      }
    },
  };
}
```

Go through it slowly. Each method does the same thing the in-memory version did, and it satisfies the same `MenuRepository` type. That's the promise from Wiring Dependencies being kept.

1. **`$1`, `$2`, ...** are placeholders. The values travel in the array beside the SQL. We **never** build SQL by pasting values in.
2. **`RETURNING *`** makes `INSERT` and `UPDATE` hand back the row they wrote, so we don't need a second query to read it.
3. **`toDish`** translates a database row (`price_naira`) into our TypeScript shape (`priceNaira`). The rest of the app never sees a database row.
4. **`id` is already text.** Postgres's `bigint` can hold numbers bigger than JavaScript can safely store, so `pg` hands them over as strings. Our ids were text all along, so nothing changes.
5. **`update`** builds `SET name = $1, price_naira = $2` from only the fields that were sent. Look where the column names come from: the `COLUMNS` constant **we** wrote, never from the request. The values still go through placeholders. That's the one safe way to build dynamic SQL.
6. **`remove`** catches Postgres error `23503`, "foreign key violation": the dish has orders pointing at it. We turn that into a clear 409 conflict with advice, instead of a 500.

## Why placeholders matter: SQL injection
<!-- bite: f77db9dc-c778-449a-9f84-78ff26d2422b -->

Here's what you must never write:

```ts
// ☠ NEVER
pool.query(`SELECT * FROM dishes WHERE id = ${id}`);
```

Validation already checks that `id` is digits. But imagine one route forgot. A request for `/menu/1;DROP TABLE orders` puts that text straight into the SQL, and Postgres runs both statements. Every order is gone.

With `WHERE id = $1` and `[id]`, Postgres receives the SQL and the value **separately**. The value `1;DROP TABLE orders` is just a strange id that matches nothing. There's no way for a value to become SQL. Validation and placeholders together: two locks on the same door.

## Seeing the two ways
<!-- bite: 42297d86-7306-4c6d-a6c8-c09b9e76f222 -->

The same id, sent the two ways.

![SQL injection: pasting the id 1;DROP TABLE orders into the SQL text makes two statements and deletes every order, while a placeholder sends the SQL and the value separately and the value just matches no dish](../../../images/ex-injection.svg)

## The TypeScript in this lesson
<!-- bite: 84fe0204-d4a4-43df-ac74-a509e28d8f24 -->

1. **`` `UPDATE dishes SET ${sets.join(", ")} WHERE id = $${values.length}` ``**: Careful, two different `$` meanings in one line. `${...}` is the template string dropping in a value. The `$` just before it is a plain character. So `$${values.length}` produces text like `$3`, Postgres's placeholder.
2. **`pool.query<DishRow>(...)`**: The `<DishRow>` tells TypeScript what each row looks like, so `rows[0].price_naira` is known to be a number. TypeScript can't check the database really returns that; it's a promise you make, like `as`. That's why `toDish` is in one place: one promise to keep.
3. **`as const`**: On `COLUMNS`, it tells TypeScript "these values will never change", so the types are the exact words (`"price_naira"`), not just `string`.
4. **`Object.entries(COLUMNS)`**: Gives the object's fields as a list of `[key, value]` pairs, so we can loop over them: `["priceNaira", "price_naira"]`, and so on.
5. **`field as keyof DishChanges`**: `keyof DishChanges` means "one of the field names of DishChanges". `Object.entries` only promises text keys, so we assure TypeScript that `field` is one of those names.
6. **`(err as { code?: string }).code`**: Postgres errors carry a `code`, but a caught error is `unknown`. This assertion says "treat it as something that may have a `code`". The `?` keeps it honest: it might not.

## Your project so far
<!-- bite: 4dc5bb8e-a3c4-4548-a450-521bfc48889a -->

```text
mama-put-api/
├── migrations/   001 · 002 · 003 (from part 1's practice)
└── src/
    ├── db/
    │   ├── pool.ts               ← NEW: createPool(), the Queryable type
    │   └── migrate.ts · seed.ts
    ├── menu/
    │   ├── menu.schemas.ts       ← NewDish now includes portionsLeft
    │   ├── menu.types.ts         ← Dish now has portionsLeft
    │   ├── menu.repository.ts    ← the in-memory version, kept for tests
    │   ├── menu.pg-repository.ts ← NEW: the same MenuRepository, on Postgres
    │   └── menu.service.ts · menu.routes.ts
    └── server.ts, app.ts, orders/, shared/   (unchanged until part 3)
```

## Common mistakes
<!-- bite: b4abe710-c9f2-4526-a16d-5680f434b255 -->

1. **Pasting values into SQL.** `` `WHERE id = ${id}` `` is SQL injection waiting to happen. Always `$1` and an array.
2. **A new connection per request.** Use the pool. Opening connections is slow, and Postgres falls over with too many.
3. **Letting database rows leak out.** If a route sends `price_naira`, a row escaped the repository. Map every row.

## Check your understanding
<!-- bite: f5944ab0-041c-4f90-9fc5-687bd9a14106 -->

Try each one before you open the answer.

1. <!-- q: open id="64f94ac3" -->
   Postgres stores `id` as `bigint`, but `pg` hands it to us as text like `"1"`. Why, and why doesn't that break Mama Put API?

   <details><summary>Answer</summary>

   `bigint` can hold numbers bigger than JavaScript can store exactly, so `pg` returns them as strings to be safe. Our ids were already text everywhere (they arrive from the URL as text, and the types say `string`), so nothing changes.

   </details>

2. <!-- q: mcq id="123ef124" -->
   A pool has `max: 10`. Fifteen requests need the database at the same moment. What happens?

   - [x] Ten run, five wait for a connection to be returned
   - [ ] All fifteen get their own connection
   - [ ] Five get a 500 error
   - [ ] The pool opens five more connections for them

   <details><summary>Answer</summary>

   Ten borrow a connection; the other five wait until connections are given back. The wait is short, and it protects Postgres from too many connections.

   </details>

3. <!-- q: mcq id="3d5c8aff" -->
   Which of these is safe to send to Postgres?

   - [x] pool.query("SELECT * FROM dishes WHERE name = $1", [name])
   - [ ] pool.query(`SELECT * FROM dishes WHERE name = '${name}'`)
   - [ ] pool.query("SELECT * FROM dishes WHERE name = '" + name + "'")
   - [ ] pool.query(`SELECT * FROM dishes WHERE name = ${JSON.stringify(name)}`)

   <details><summary>Answer</summary>

   Only the placeholder version keeps the value apart from the SQL text.

   </details>

4. <!-- q: open id="3c45dea1" -->
   A client sends `PATCH /menu/1` with the body `{"price_naira; DROP TABLE dishes": 1}`. What happens, and what are the two locks that stop it?

   <details><summary>Answer</summary>

   Zod strips the unknown field, so `changes` is empty and the "send at least one field" rule answers 400. Even if it got through, the repository only takes column names from its own `COLUMNS` list, so the strange key is never put into the SQL.

   </details>

5. <!-- q: gap id="d878fd08" answers="row" -->
   A route answers with `price_naira` in its JSON. That means a database ___ escaped the repository without being mapped to our own shape.

   <details><summary>Answer</summary>

   A row. `toDish` should turn every row into a `Dish` before it leaves the repository.

   </details>

## Practice
<!-- bite: 7cf09e09-12b9-425f-814a-c5d8aed50b8b -->

1. Carry part 1's `description` column all the way through: the schema (optional, at most 300 characters), the `Dish` type, `toDish`, `COLUMNS` and the insert.
2. In a scratch file run with `node --env-file=.env scratch.ts`, build a pool and `createPgMenuRepository(pool)`, create a dish with a description, then `list()` and print it.
3. Call `findById("1;DROP TABLE orders")` from the same file and print the result.

**Done when** the new dish comes back with its description, the strange id gives `null`, and `SELECT count(*) FROM orders` in `psql` still works.

## Before moving on
<!-- bite: 30ec90ca-aacd-4a2e-8260-4707ec81f279 -->

The menu has a real repository on Postgres, behind the same type the in-memory one had, and no value can ever become SQL.

But two things are still missing. The app doesn't use the new repository yet, because `server.ts` still builds the arrays. And the orders repository has the hardest job of all: two customers ordering the last plate at the same moment.

**Next:** [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3: The Last Plate]]. A conditional `UPDATE` and a transaction make sure the last plate goes to one customer, and one line in the composition root switches the app over.

## Related
<!-- bite: 1d7f049a-3c58-485a-bf2f-3e7723739a31 -->

- [[backend/05-database-internals/12-the-connection-pool/index|The Connection Pool]]: pools measured, leaks and all
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]: what a query library or ORM changes
- [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|Previous: Data with PostgreSQL 1]]

## About this lesson
<!-- bite: 59ff40e8-fd8b-476e-920d-5ba39875b0c5 -->

**Level:** Intermediate. Lesson 12, part 2 of 3 on PostgreSQL, in [[backend/frameworks/express/index|Express]]. Covers `pg.Pool`, a Postgres repository behind the same interface as the in-memory one, row mapping, parameterised queries and SQL injection, safe dynamic `UPDATE`s, and foreign-key errors as conflicts. Written against `pg` 8 and PostgreSQL 17. Split from the single "Data with PostgreSQL" lesson on 2026-12-09.

