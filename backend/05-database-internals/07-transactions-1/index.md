---
id: 17c58e4e-4e09-4f03-a43b-d1ee366412ce
---

# Transactions 1: All or Nothing

**A transaction groups several changes so they all happen or none do, and in a backend it only works if every one of those changes goes through the same database connection.**

## What a transaction is
<!-- bite: 34f2c9aa-aafa-4771-a6de-3fa74bd2913c -->

Placing a Mama Put order is three writes: take 2 plates from the jollof pot, record the order, record the payment. If the payment write fails (the card was declined, the amount was wrong, the server crashed), the first two must not stay. Otherwise the pot says 8 plates when 10 are there, and the kitchen cooks an order nobody paid for.

A **transaction** wraps the three writes: `BEGIN`, the writes, then `COMMIT` to keep them all, or `ROLLBACK` to undo them all. This lesson builds that, shows what happens without it, and shows the one mistake with connection pools that quietly turns a transaction back into three separate writes.

## Before you start
<!-- bite: 34e1de50-a487-46a0-a452-14694d0e05bb -->

You should have finished [[backend/05-database-internals/06-query-plans-2/index|Query Plans 2]].

After this lesson you will be able to:

1. Say what `BEGIN`, `COMMIT` and `ROLLBACK` do.
2. Show a half-finished order without a transaction, and none with one.
3. Explain why `pool.query("BEGIN")` is not a transaction, and write a `withTransaction` helper that is.
4. Decide where a transaction starts and ends in an API request, and what must never happen inside one.

## Where we stopped
<!-- bite: 169a5a6b-5010-44b1-9cfd-a69055a94ca1 -->

`store/` has looked at reads so far: indexes, plans, statistics. From today it writes. A fresh, small schema, `shop.sql`, holds what's left in the pots, the orders and the payments, and `store/tx.ts` places orders.

## The kid version
<!-- bite: c86bdade-d823-48d0-addf-7d62f8b292e1 -->

You're sending your little brother to the market with a list: rice, oil, pepper. The rule is "bring all three or bring nothing, because I can't cook with half of them". If the pepper seller has run out, he brings the rice and oil back to their sellers and gets the money back.

A transaction is that rule: the list is done completely, or it's as if he never went.

**Where the picture stops working.** Your brother really did carry the rice home and back. A database doesn't let anyone else see the rice until he says "done" (`COMMIT`). If he gives up (`ROLLBACK`), nobody ever saw it was bought.

## Terms used in transactions
<!-- bite: 885b6308-828e-4f05-abbb-041d105af708 -->

1. **Transaction**: This is a group of statements the database treats as one: all of them take effect, or none do.
2. **`BEGIN`**: This starts a transaction on the connection it's sent on.
3. **`COMMIT`**: This makes every change since `BEGIN` permanent and visible to everyone.
4. **`ROLLBACK`**: This undoes every change since `BEGIN`, as if they never happened.
5. **Autocommit**: This is what happens to a statement sent outside any transaction: it's its own one-statement transaction, committed straight away.
6. **Connection pool**: This is a set of open database connections that requests borrow and give back, so each request doesn't pay to open a new one. In `pg`, it's `pg.Pool`.

## Step 1: the shop
<!-- bite: 69ec7e11-4518-4734-ba4c-cc2122e192fb -->

In `store/`, create `shop.sql`. The payment's `CHECK` stands in for any failure on the third write:

```sql
-- A small shop: what's left in the pots, orders, and payments. A payment must be for more than 0 kobo.
CREATE TABLE stock (dish text PRIMARY KEY, portions int NOT NULL CHECK (portions >= 0));
CREATE TABLE orders (id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, dish text NOT NULL, plates int NOT NULL);
CREATE TABLE payments (order_id bigint PRIMARY KEY REFERENCES orders, kobo int NOT NULL CHECK (kobo > 0));
INSERT INTO stock VALUES ('jollof', 10), ('suya', 4);
```

Run it in a new database: `createdb shop && psql -d shop -f shop.sql`.

## Step 2: placing an order, and a transaction helper
<!-- bite: f4a844ca-7930-454e-b526-ed9fd20c8339 -->

Create `store/tx.ts`:

```ts
import pg from "pg";

// Runs `work` inside one transaction on one client from the pool: COMMIT if it finishes, ROLLBACK if it
// throws. The client goes back to the pool either way.
export async function withTransaction<T>(pool: pg.Pool, work: (db: pg.PoolClient) => Promise<T>): Promise<T> {
  const db = await pool.connect();
  try {
    await db.query("BEGIN");
    const result = await work(db);
    await db.query("COMMIT");
    return result;
  } catch (err) {
    await db.query("ROLLBACK");
    throw err;
  } finally {
    db.release();
  }
}

// Placing an order is three writes that must all happen or none: take the plates from the pot, record the
// order, record the payment.
export async function placeOrder(db: pg.ClientBase, dish: string, plates: number, kobo: number): Promise<number> {
  await db.query("UPDATE stock SET portions = portions - $2 WHERE dish = $1", [dish, plates]);
  const { rows } = await db.query("INSERT INTO orders (dish, plates) VALUES ($1, $2) RETURNING id", [dish, plates]);
  await db.query("INSERT INTO payments (order_id, kobo) VALUES ($1, $2)", [rows[0].id, kobo]);
  return Number(rows[0].id);
}
```

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py transactions-1/typescript` starts a throwaway PostgreSQL, runs the checks, and checks this page still shows the same code.

## Step 2: what each piece does
<!-- bite: ffa2c81b-acb0-487e-bf50-36f0b6542a13 -->

1. **`pool.connect()`** borrows one client and keeps it. Every statement in the transaction goes through that same client, which is the whole point.
2. **`BEGIN` … `COMMIT`** wraps `work`. If `work` throws, `ROLLBACK` undoes everything it did, and the error is passed on so the API can answer with an error.
3. **`finally { db.release() }`** gives the client back whatever happened. Forget it, and the pool slowly runs out of clients ([[backend/05-database-internals/12-the-connection-pool/index|The Connection Pool]] shows how fast).
4. **`placeOrder`** takes any client (`pg.ClientBase`), so it works inside a transaction or, as in the next step, outside one.

## Step 3: predict, then break it
<!-- bite: 7e1b9a71-34a6-4e2e-a5c0-c802ec9539a1 -->

Write `place.ts` that makes a `pg.Pool` and calls `placeOrder(pool, "jollof", 2, 0)` with no transaction. A payment of 0 kobo fails the check. Then print the jollof portions and the count of orders and payments.

Before running it, write down the three numbers you expect. Then run `psql -d shop -f shop.sql` again (drop the tables first) and do the same inside `withTransaction(pool, (db) => placeOrder(db, "jollof", 2, 0))`.

<details><summary>What you should see</summary>

Without a transaction: jollof **8**, orders **1**, payments **0**. The first two writes each committed on their own before the third failed. With `withTransaction`: jollof **10**, orders **0**, payments **0**. The failure rolled back all three.

</details>

## Half an order
<!-- bite: c855234e-1898-45e9-a0ac-c1ef2edf78ee -->

![Placing an order whose payment fails: without a transaction the first two writes stay; in one transaction all three are undone](../../images/bd-half-order.svg)

**Done when** you've seen both results, and a good order (500,000 kobo) through `withTransaction` leaves jollof 8, one order and one payment.

## The pool trap
<!-- bite: 88162ead-1641-486f-bd6f-3b757f00820e -->

Here is the version many backends write first:

```ts
await pool.query("BEGIN");
await placeOrder(pool, "jollof", 2, 500000);
await pool.query("COMMIT");
```

It looks like a transaction. It isn't. A pool holds several connections, and **each `pool.query` borrows whichever one is free, runs one statement, and gives it back**. `BEGIN` starts a transaction on connection A. The `UPDATE` may run on connection B, outside any transaction, and commit at once. `COMMIT` may land on C.

## How the pool splits it
<!-- bite: d992de1b-cfc0-450b-a5ee-3e8dc8baafae -->

![pool.query sends each statement on whichever connection is free, so BEGIN and the INSERT can land on different connections](../../images/bd-pool-begin.svg)

The lab sends `BEGIN` and an `INSERT` through a fresh pool at the same moment, as two requests would in production. They land on two connections with different process ids; the `ROLLBACK` that follows leaves the `INSERT` saved. And whichever connection got `BEGIN` may go back into the pool still inside an open transaction, so the *next* request that borrows it runs inside someone else's transaction.

## Why it hides on your laptop
<!-- bite: ee45e026-9389-41b7-8624-528f771336a1 -->

On your laptop, one request at a time, the pool usually hands the same connection back each time and the bug hides. It appears under load. **A transaction needs one client, held from `BEGIN` to `COMMIT`**: `pool.connect()`, or your ORM's transaction function, which does the same.

## Where the transaction goes
<!-- bite: 30dc7867-c603-4e61-86f4-9248ede226e3 -->

1. **Around one unit of business work**, in the service layer, not in each repository function. "Place an order" knows that stock, order and payment belong together; `insertPayment` doesn't. [[backend/04-structuring-a-backend/01-layers-controllers-services-repositories/index|Layers]] shows where that layer sits.
2. **As short as possible.** While a transaction is open, the rows it changed are locked, and other requests that want them wait. [[backend/05-database-internals/08-transactions-2/index|Transactions 2]] measures that wait.
3. **Never around a call to another service.** Don't call the payment provider, send an email or upload a file between `BEGIN` and `COMMIT`. If the provider takes 30 seconds, your rows are locked for 30 seconds; and if you roll back, the email has still gone. Do the outside call before or after, and use the [[architecture/04-distributed-systems/10-distributed-transactions|outbox pattern]] for "save this and tell someone" when both must happen.

## Step 4: your turn
<!-- bite: 858651aa-3a73-4851-a0d3-d15982b02af6 -->

Mama Put adds tips: after a customer pays, they can add a tip, which updates the payment and adds a row to a new `tips (order_id, kobo)` table. Write `addTip(db, orderId, kobo)` and call it through `withTransaction`. Then make the `tips` insert fail (a tip of 0 kobo, with a `CHECK (kobo > 0)` on `tips`) and prove the payment wasn't changed.

Predict first: if the payment `UPDATE` succeeds and the `tips` `INSERT` fails, what is the payment's amount afterwards?

<details><summary>What you should see</summary>

The payment is unchanged: the `UPDATE` ran inside the transaction, and the failed `INSERT` made `withTransaction` roll back both. Without `withTransaction`, the payment would show the tip and the `tips` table wouldn't have it.

</details>

**Done when** a failed tip leaves the payment exactly as it was, and a good tip changes both tables.

## Check your understanding
<!-- bite: 30160b00-215d-456b-89c9-3a1b22f01af2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1d6f0a83" -->
   Outside any transaction, a request runs `UPDATE stock …`, then `INSERT INTO orders …`, then an `INSERT INTO payments …` that fails. What's saved?

   - [ ] nothing
   - [x] the stock change and the order
   - [ ] only the stock change
   - [ ] all three, with the payment marked failed

   <details><summary>Answer</summary>

   The stock change and the order. Outside a transaction each statement commits on its own (autocommit), so the first two were saved before the third failed.

   </details>

2. <!-- q: mcq id="c8b2e540" -->
   Code runs `await pool.query("BEGIN")`, two `await pool.query(...)` writes, then `await pool.query("ROLLBACK")`. On a busy server, what can happen?

   - [ ] both writes are always rolled back
   - [ ] the pool refuses to run `BEGIN`
   - [x] the writes may run on other connections, outside the transaction, and stay saved
   - [ ] the database merges the connections into one

   <details><summary>Answer</summary>

   Each `pool.query` borrows any free connection, so the writes can land on connections that aren't in the transaction and commit at once. Use one client from `pool.connect()` for the whole transaction.

   </details>

3. <!-- q: mcq id="7e3a91c4" -->
   Inside a transaction, the code charges a card through the payment provider's API, which sometimes takes 20 seconds, then commits. What's the main problem?

   - [ ] the card can't be charged inside a transaction
   - [x] the rows the transaction changed stay locked for those 20 seconds, and a rollback can't undo the charge
   - [ ] `COMMIT` will time out after 10 seconds
   - [ ] nothing, transactions can last as long as needed

   <details><summary>Answer</summary>

   The transaction holds its row locks while it waits, so other requests for those rows wait too; and if it rolls back afterwards, the card has still been charged. Call the provider outside the transaction.

   </details>

4. <!-- q: exact id="5a0d7e19" answer="10" -->
   The jollof pot has 10 portions. Inside one transaction, the code takes 3 portions, records the order, then the payment fails and the transaction rolls back. How many portions does the pot show afterwards?

   <details><summary>Answer</summary>

   10. The rollback undid the stock change along with everything else.

   </details>

5. <!-- q: open id="3f86c2b7" -->
   A teammate puts `BEGIN` and `COMMIT` inside each repository function (`insertOrder`, `insertPayment`). Why doesn't that protect "place an order", and where should the transaction go?

   <details><summary>Answer</summary>

   Each function commits its own write, so if `insertPayment` fails, `insertOrder` has already committed: you get the half-finished order anyway. The transaction belongs one level up, in the service function that places the order, so all three writes share one `BEGIN` and one `COMMIT`; the repository functions take the transaction's client as an argument.

   </details>

## Before moving on
<!-- bite: 1a6b3ba0-6ae2-4d16-9600-2770b27d3f52 -->

A transaction makes three writes one. It doesn't stop two transactions from getting in each other's way. With one plate of jollof left and two customers ordering at the same moment, both transactions can read "1 left", both can sell it, and both commit happily. [[backend/05-database-internals/08-transactions-2/index|Transactions 2]] makes that happen on purpose, then fixes it three ways.

## Related
<!-- bite: 53ec73a3-b66d-4f18-bb4c-d2a76fb0ffbb -->

- [[databases/08-transactions-and-acid/index|Transactions and ACID]]: what each of the four promises means, in depth.
- [[backend/04-structuring-a-backend/01-layers-controllers-services-repositories/index|Layers]]: why the service layer owns the transaction.
- [[architecture/04-distributed-systems/10-distributed-transactions|Distributed transactions]]: when the work spans more than one database.

## About this lesson
<!-- bite: 25719207-5c12-461b-b32b-5692d7af11b7 -->

- **Level:** intermediate. Part 1 of 2 on transactions, in backend section 05.
- **Checked:** the lab runs `placeOrder` against a throwaway PostgreSQL 18.6 and asserts jollof 8, 1 order and 0 payments without a transaction; 10, 0 and 0 when the payment fails inside `withTransaction`; 8, 1 and 1 for a good order; and, with a fresh pool, `BEGIN` and an `INSERT` sent together landing on two connections with different process ids and the `INSERT` surviving the `ROLLBACK`. "The pool usually hands the same connection back" describes `pg`'s pool reusing the most recently released idle client; the lab doesn't assert it. Step 4 is the learner's own and isn't in the lab.
