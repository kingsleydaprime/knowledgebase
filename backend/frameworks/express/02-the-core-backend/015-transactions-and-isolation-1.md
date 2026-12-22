---
id: 059b8a37-bb6c-4887-b1d5-9d37675f828b
---

# Transactions and Isolation 1: Lost Updates and Consistent Reads

**Isolation is how much one transaction is allowed to see of the others running at the same time.**

## Before you start
<!-- bite: b2e59e07-b580-4111-8c58-158bd03c82f0 -->

You should have Postgres, `inTransaction` and the last-plate `UPDATE` from [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]].

After this lesson you will be able to:

1. Spot a lost update, and fix it with an update that works from the current value.
2. Lock a row with `SELECT ... FOR UPDATE` when the code must read it before deciding.
3. Read several numbers from one consistent snapshot with Repeatable Read.

## What isolation is
<!-- bite: 32973f44-9213-440f-a438-9375975fdfd7 -->

The last plate now goes to exactly one customer. But that was one race, on one row, fixed with one `UPDATE`. What happens when two staff restock the same pot, or the kitchen reads two numbers that should agree? **Postgres lets you choose a level per transaction: Read Committed (the default), Repeatable Read, or Serializable. The higher the level, the more it behaves as if each transaction ran alone, and the more often Postgres has to refuse one and ask you to try again.** A transaction makes its own changes all-or-nothing. Isolation is about everyone else's changes, arriving in the middle of yours.

This is part 1 of 2. Here we fix two races that Read Committed allows, a lost restock and a double-edited order, and give the kitchen a summary whose numbers agree. Part 2 meets a rule no single row can protect, and Serializable.

## Where we stopped
<!-- bite: 60a45ad0-df24-41d3-831e-8fa8b631be1d -->

Data with PostgreSQL 1–3 made Mama Put's data last, and the last-plate `UPDATE` made "look and take" one step. Postgres ran every statement at its default level, **Read Committed**, and for that one statement it was enough.

But Mama Put now has three more jobs that read and then write: staff restocking the pot, customers changing a pending order, and the kitchen reading its numbers for the day.

## Think of it like this
<!-- bite: 5feec32d-7db2-4f9f-a94a-c8fff95e03ee -->

Mama has one notebook where she writes how many plates are left. Tunde cooks 10 more plates of jollof. He looks: "3 left". He goes to wash his hands. Meanwhile Kemi cooks 5 more, looks ("3 left"), and writes "8". Tunde comes back and writes "13". The pot holds 18 plates; the notebook says 13. Five plates vanished from the books, though nobody ate them.

The fix is to stop writing the answer and start writing the change: "add 10", "add 5". Whoever writes second adds to what's there *now*.

**Where the picture stops working.** In Mama's notebook, Kemi can see Tunde's pen hovering. A database transaction can't see another one's work until it commits, and at Read Committed each statement sees the latest committed value, not the value your earlier statement saw. That gap between two statements is where every race in this lesson lives.

## Terms used in this lesson
<!-- bite: 5371f8dc-e553-452c-802b-87126f450281 -->

1. **Isolation level**: This is the setting that decides what a transaction sees of other transactions' committed changes while it runs.
2. **Read Committed**: This is Postgres's default level. Each statement sees everything committed before that statement started, so two statements in one transaction can see different data.
3. **Repeatable Read**: This is the level where the whole transaction sees one **snapshot**: the database as it was when the transaction's first statement ran.
4. **Lost update**: This is when two transactions read the same value, each computes a new one, and the second write silently replaces the first.
5. **Row lock**: This is a mark Postgres puts on a row being changed (or read with `FOR UPDATE`). Another transaction that wants to change or lock the same row waits until the first commits or rolls back.

## Step 1: the lost restock
<!-- bite: 663e69a5-af94-41c2-81f3-b834356113f2 -->

Today staff restock with Data with PostgreSQL 2's `PATCH /menu/:id`, sending the new total: `{"portionsLeft": 13}`. The kitchen tablet works it out itself: read the dish, add what was cooked, send the result. That's the notebook story exactly. Two tablets, two reads of `3`, two writes, one lost.

Nothing is wrong with each request on its own. The problem is that **the client did the arithmetic on a value that was already stale when it arrived**. No isolation level on the server fixes that, because the read and the write are two separate requests.

The fix is a route that sends the *change*, and SQL that adds it to whatever is there at the moment of writing:

```sql
UPDATE dishes
   SET portions_left = portions_left + $2
 WHERE id = $1
RETURNING *
```

`portions_left + $2` is worked out by Postgres while it holds the row lock. If Tunde's update runs first, Kemi's waits for it, then adds 5 to 13. Nothing is lost.

In `menu.pg-repository.ts`:

```ts
async restock(id, add) {
  const { rows } = await pool.query<DishRow>(
    "UPDATE dishes SET portions_left = portions_left + $2 WHERE id = $1 RETURNING *",
    [id, add],
  );
  return rows[0] ? toDish(rows[0]) : null;
},
```

The schema, in `menu.schemas.ts`. Up to 200 plates at a time, and a negative number is allowed, so staff can correct a miscount:

```ts
export const RestockSchema = z.object({
  add: z.number().int().min(-200).max(200).refine((n) => n !== 0, "add can't be 0"),
});
```

And the route, behind the staff key:

```ts
router.post("/:id/restock", kitchenOnly, async (req, res) => {
  const { add } = validate(RestockSchema, req.body);
  res.json(await menuService.restock(req.params.id, add));
});
```

The service throws `notFound` when the repository returns `null`. A correction that would take the pot below zero is refused by the `CHECK (portions_left >= 0)` from Data with PostgreSQL 1; turn that database error into `ruleBroken("not-enough-portions", ...)` in the service, the same as for orders.

## Seeing the lost restock
<!-- bite: d3437e2c-ed8c-4366-8b7e-b0ae59977b39 -->

Tunde's and Kemi's restocks, sent as totals and sent as changes.

![Two staff restock jollof, which has 3 portions: sent as totals, both read 3, Tunde writes 13 and Kemi writes 8, so the pot shows 8 instead of 18; sent as changes, Kemi's update waits for Tunde's row lock, then adds 5 to 13, giving 18](../../../images/ex-lost-restock.svg)

## Step 2: when the code has to read first
<!-- bite: 8cef3ef4-1113-4c7a-8b31-5c2937de317b -->

Some changes can't be written as one `UPDATE`, because the code needs to look before it decides. Customers can now change a pending order: `PATCH /orders/:id` with a new quantity. The steps are:

1. Read the order: its dish, its quantity, and whether it's still pending.
2. Work out the difference: from 2 plates to 3 means take 1 more portion; from 3 to 1 means give 2 back.
3. Take or give back that many portions, and save the new quantity.

Two edits at once, from a phone that sent twice or two family members on one account, both read "2 plates", both work out their difference from 2, and the pot ends up wrong. That's a lost update again, inside our own code.

The fix is to lock the order row when we read it, with `SELECT ... FOR UPDATE`. The second edit's `SELECT` then waits until the first edit commits, and reads the new quantity.

In `orders.pg-repository.ts`:

```ts
changeQuantity(orderId, quantity) {
  return inTransaction(pool, async (tx) => {
    const found = await tx.query<OrderRow>(
      "SELECT * FROM orders WHERE id = $1 FOR UPDATE",
      [orderId],
    );
    const order = found.rows[0];
    if (!order) return { kind: "not-found" } as const;
    if (order.status !== "pending") return { kind: "too-late" } as const;

    const difference = quantity - order.quantity;           // +1 takes a portion, -2 gives two back
    const taken = await tx.query<{ price_naira: number }>(
      `UPDATE dishes SET portions_left = portions_left - $2
        WHERE id = $1 AND portions_left >= $2 AND (available OR $2 <= 0)
       RETURNING price_naira`,
      [order.dish_id, difference],
    );
    if (taken.rowCount === 0) return { kind: "not-enough" } as const;

    const { rows } = await tx.query<OrderRow>(
      "UPDATE orders SET quantity = $2, total_naira = $3 WHERE id = $1 RETURNING *",
      [orderId, quantity, taken.rows[0].price_naira * quantity],
    );
    return { kind: "changed", order: toOrder(rows[0]) } as const;
  });
},
```

## Step 2: what the lock does
<!-- bite: 68a12f3a-7c0a-4c49-87cc-b1f0be68c6cf -->

Three things in that code are worth slowing down for.

1. **`FOR UPDATE` locks only for this transaction.** The lock is released at `COMMIT` or `ROLLBACK`, which `inTransaction` always does. That's why the read and the writes must be inside one transaction: a lock taken outside one ends with its statement.
2. **The status check is inside the lock.** If the kitchen marks the order ready while the customer is editing, one of them waits for the other. The edit either sees `pending` and finishes, or sees `ready` and returns `too-late`. Never both.
3. **Giving portions back uses the same statement.** When `difference` is negative, `portions_left - (-2)` adds 2, and `portions_left >= -2` is always true. One statement for both directions. `(available OR $2 <= 0)` means a finished dish can still take portions back, but can't give more out.

The order is charged at today's price, which may differ from the price when it was placed. That's a business choice; Mama has decided it's fair. The service turns `not-found` into 404, `too-late` into `409 order-not-pending`, and `not-enough` into `422 not-enough-portions`.

## Seeing the order edit with a lock
<!-- bite: 7f21d166-27d8-4d9d-a7c3-6bf6fadd2518 -->

Two edits of one order, at the same moment, without and with `FOR UPDATE`.

![An order for 2 plates is edited to 3 and to 4 at the same moment: without a lock both read 2, take 1 and 2 portions, 3 in all, while the order ends at 4 plates, which needed only 2 more; with FOR UPDATE the second edit waits, reads 3, takes 1 more, so 2 portions are taken in all and the books match](../../../images/ex-order-edit-lock.svg)

## Step 3: a summary whose numbers agree
<!-- bite: f6dfb933-c001-4090-894e-303cf42221fc -->

The kitchen wants one screen at the start of each shift: how many orders are waiting, how many plates that is, and today's takings. `GET /orders/summary`, behind the staff key, needs three queries:

```sql
SELECT count(*)::int AS orders, coalesce(sum(quantity), 0)::int AS plates
  FROM orders WHERE status = 'pending';

SELECT coalesce(sum(total_naira), 0)::int AS takings
  FROM orders WHERE created_at >= date_trunc('day', now() AT TIME ZONE 'Africa/Lagos') AT TIME ZONE 'Africa/Lagos';

SELECT name, portions_left FROM dishes WHERE available ORDER BY name;
```

At Read Committed each statement gets its own fresh view. If an order is placed between the first and the second query, the screen shows "12 orders waiting" next to takings that already include a 13th, and a pot that's already one plate lower. Each number was true; together they never were.

At **Repeatable Read**, all three see the snapshot taken at the first query. So `inTransaction` gets options, in `src/db/transaction.ts`:

```ts
export type TxOptions = {
  isolation?: "read committed" | "repeatable read" | "serializable";
  readOnly?: boolean;
};

export async function inTransaction<T>(
  pool: pg.Pool,
  work: (tx: pg.PoolClient) => Promise<T>,
  { isolation = "read committed", readOnly = false }: TxOptions = {},
): Promise<T> {
  const client = await pool.connect();
  try {
    await client.query(`BEGIN ISOLATION LEVEL ${isolation.toUpperCase()}${readOnly ? " READ ONLY" : ""}`);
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

The level goes into the SQL text, but only from that fixed list of three, which the type enforces. Never let a request choose it. The summary then runs its three queries inside `inTransaction(pool, ..., { isolation: "repeatable read", readOnly: true })`.

`READ ONLY` makes Postgres refuse any write in the transaction, which documents the intent and catches a mistake. And a read-only Repeatable Read transaction is never refused: only transactions that *write* can hit the "could not serialize" error that part 2 deals with.

## Seeing one snapshot
<!-- bite: b171dc2b-4ada-4106-868f-a72177ca9dad -->

The same three queries, with an order placed between the first and the second.

![The summary's three queries with order 13 committed after the first one: at Read Committed the first says 12 orders waiting, the second's takings include order 13, and the third shows the pot one plate lower, so the numbers disagree; at Repeatable Read all three see the snapshot from the first query, and order 13 appears in the next summary](../../../images/ex-snapshot.svg)

## The TypeScript in this lesson
<!-- bite: 1137004e-3b97-4447-bfab-39d3b767d441 -->

1. **`{ isolation = "read committed", readOnly = false }: TxOptions = {}`**: Destructuring an options object with a default for each field, and a default of `{}` for the whole object, so callers can leave it out.
2. **`isolation?: "read committed" | "repeatable read" | "serializable"`**: A union of exact texts. Anything else is a type error, which is what makes it safe to put into the SQL.
3. **`return { kind: "too-late" } as const`**: `as const` keeps `kind` as the exact text `"too-late"`, not just `string`, so the service can `switch (result.kind)` and TypeScript knows which fields each case has.
4. **`z.number().int().min(-200).max(200).refine(...)`**: `refine` adds a check of your own with its own message, after the built-in ones pass.

## Your project so far
<!-- bite: f0c5f3a0-ec6d-49d0-b807-aa24e99a5d7e -->

```text
mama-put-api/
└── src/
    ├── db/
    │   └── transaction.ts        ← inTransaction takes { isolation, readOnly }
    ├── menu/
    │   ├── menu.schemas.ts       ← NEW: RestockSchema
    │   ├── menu.pg-repository.ts ← restock(id, add): portions_left = portions_left + $2
    │   ├── menu.service.ts       ← restock, not-enough-portions on a bad correction
    │   └── menu.routes.ts        ← POST /menu/:id/restock (staff)
    └── orders/
        ├── orders.schemas.ts     ← NEW: ChangeQuantitySchema
        ├── orders.pg-repository.ts ← changeQuantity with SELECT ... FOR UPDATE; summary at Repeatable Read
        ├── orders.service.ts     ← 404, 409 order-not-pending, 422 not-enough-portions
        └── orders.routes.ts      ← PATCH /orders/:id, GET /orders/summary (staff)
```

Only the changed files are shown.

## Common mistakes
<!-- bite: e302e67c-c230-4c78-9d0e-e7da01427731 -->

1. **Sending totals for things that are changed by adding.** Two clients, one lost. Send the change and add it in SQL.
2. **Reading, deciding, then writing without a lock.** Another transaction changes the row in between. `SELECT ... FOR UPDATE`, inside a transaction.
3. **Taking a lock outside a transaction.** Without `BEGIN`, the lock ends with its own statement and protects nothing.
4. **Reading related numbers in separate statements at Read Committed.** Each is true; together they may not be. Use one Repeatable Read, read-only transaction.
5. **Putting a request's text into `BEGIN ISOLATION LEVEL ...`.** Only ever one of the three fixed levels, chosen by code.

## Check your understanding
<!-- bite: 5c387c0e-b4ca-492a-989f-396ad22e2f88 -->

Try each one before you open the answer.

1. <!-- q: open id="141746d8" -->
   Jollof has 3 portions. Tunde's tablet sends `{"portionsLeft": 13}` and Kemi's sends `{"portionsLeft": 8}`, both worked out from 3. How many portions does the database show, and how many are really in the pot?

   <details><summary>Answer</summary>

   It shows whichever was written last, 8 or 13. The pot really holds 18 (3 + 10 + 5). Each tablet did its sum on a value that was already out of date, so one restock was lost.

   </details>

2. <!-- q: mcq id="cf2b00fa" -->
   Which statement restocks safely, whatever other staff do at the same moment?

   - [x] `UPDATE dishes SET portions_left = portions_left + 5 WHERE id = 1`
   - [ ] `UPDATE dishes SET portions_left = 8 WHERE id = 1`
   - [ ] `SELECT portions_left FROM dishes WHERE id = 1`, then an `UPDATE` with the result plus 5
   - [ ] The same as the second, at Repeatable Read

   <details><summary>Answer</summary>

   The first: Postgres adds 5 to the value it finds while holding the row lock, so a second restock waits and adds to the new value. The others all write a number worked out from a value that may already be stale.

   </details>

3. <!-- q: mcq id="51cc1e81" -->
   Why does `changeQuantity` read the order with `SELECT ... FOR UPDATE`?

   - [x] So a second edit of the same order waits, then reads the new quantity
   - [ ] So the order can't be read by the kitchen at all
   - [ ] Because `SELECT` can't run inside a transaction without it
   - [ ] So Postgres checks the quantity is between 1 and 20

   <details><summary>Answer</summary>

   The code works out the difference from the quantity it read. With the lock, a second edit's `SELECT` waits until the first commits, so it works from the new quantity. Ordinary reads by the kitchen aren't blocked.

   </details>

4. <!-- q: open id="32566632" -->
   An order for 2 plates is edited to 3 and to 4 at the same moment, with no lock. Both edits read 2. How many portions are taken in all, and how many should have been?

   <details><summary>Answer</summary>

   3 are taken: 1 for the edit to 3 (3 − 2) and 2 for the edit to 4 (4 − 2). The order ends at whichever wrote last, say 4 plates, which needed only 2 more portions than the original 2. One portion vanished from the pot.

   </details>

5. <!-- q: gap id="7a7cb6e4" answers="Repeatable Read|repeatable read|REPEATABLE READ" -->
   For the kitchen summary, all three queries should see one snapshot of the database. The isolation level that gives that is ___.

   <details><summary>Answer</summary>

   Repeatable Read. Every statement in the transaction sees the database as it was at the transaction's first query.

   </details>

6. <!-- q: open id="a384f970" -->
   The summary runs at Repeatable Read and `READ ONLY`. Can Postgres refuse it with a "could not serialize" error? Why or why not?

   <details><summary>Answer</summary>

   No. That error is for transactions that write something conflicting with another transaction's writes. A read-only transaction only reads its snapshot, so there's nothing to conflict, and it always succeeds.

   </details>

## Practice
<!-- bite: 4a432d29-48c4-499c-8304-5fdc6828a1ab -->

1. Add `POST /menu/:id/restock` and change the kitchen tablet's instructions to use it. Keep `PATCH` for name, price and availability.
2. Add `PATCH /orders/:id` with `changeQuantity`, and the summary route at Repeatable Read.
3. Run the lost-restock race by hand: two `curl` restocks of `+10` and `+5` started together with `&`, ten times. Then the same with two `PATCH` totals of `13` and `8`.

**Done when** ten runs of the two restocks always add exactly 15 portions; two parallel edits of one order (to 3 and to 4) leave the pot matching the final quantity; and editing an order the kitchen has marked ready gets `409 order-not-pending`.

## Before moving on
<!-- bite: 9d6ba066-2d4c-403a-b8bf-2f64c55443da -->

Mama Put no longer loses restocks or miscounts edited orders, and the kitchen's summary shows numbers that were all true at the same moment.

Every fix so far locked a row that already existed. But Mama has a new rule: the kitchen can only have 30 plates waiting at once. "Is there room?" is a question about many orders, including ones that don't exist yet. There's no single row to lock.

**Next:** [[backend/frameworks/express/02-the-core-backend/016-transactions-and-isolation-2|Transactions and Isolation 2: Write Skew, Serializable and Deadlocks]]. A rule across many rows, Serializable with a retry, and two transactions waiting for each other forever.

## Related
<!-- bite: 2a410977-ff48-4399-839f-c9880e1660fa -->

- [[backend/05-database-internals/09-isolation-levels-1/index|Isolation Levels 1]]: Read Committed and Repeatable Read, stepped through on two connections
- [[backend/05-database-internals/08-transactions-2/index|Transactions 2]]: atomic updates and `FOR UPDATE`, in any framework
- [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|Previous: Data with PostgreSQL 3]]

## About this lesson
<!-- bite: ed2d04f7-ca1d-4579-bc97-ba926eb0fe67 -->

**Level:** Intermediate. Lesson 15, part 1 of 2 on transactions and isolation, in [[backend/frameworks/express/index|Express]]. Covers isolation levels, lost updates from client-side arithmetic and the relative `UPDATE` that fixes them, `SELECT ... FOR UPDATE` for read-decide-write inside a transaction, editing a pending order safely, and a read-only Repeatable Read snapshot for a summary. Added on 2026-12-10 as one of the missing Mama Put steps. Written against `pg` 8 and PostgreSQL 17; not run yet (see the subject's live-run list).
