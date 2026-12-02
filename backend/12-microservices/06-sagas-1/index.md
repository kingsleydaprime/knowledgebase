---
id: d7917f06-3153-4818-9564-51a88695d00a
---

# Sagas 1: Steps and Compensations

**A saga does a change that spans several services as a series of ordinary transactions, one per service, and gives every step a compensation, a new transaction that undoes its effect, so that when a later step fails, the earlier ones are undone in reverse order.**

## What a saga is
<!-- bite: 55ddcc62-23f7-4fd4-8e3b-e4ebd65d37b7 -->

[[backend/12-microservices/05-distributed-transactions/index|Distributed Transactions]] showed why services don't share one big transaction. But placing an order still touches three of them: orders creates the order, payments takes the money, the kitchen reserves the portions. If the kitchen has run out, the money has to go back and the order has to be cancelled.

A **saga** does each step as its own transaction in its own service, committed straight away. Each step has a **compensation**: a refund for a payment, a cancellation for an order, putting portions back for a reservation. If any step fails, the saga runs the compensations for the steps already done, newest first. The end state is always one of two: everything done, or everything undone.

What a saga gives up is isolation: between steps, everyone can see the half-done state. This lesson writes an **orchestrator**, one piece of code that runs the steps in order, and puts it through a declined payment, a sold-out dish, and a look halfway.

## Before you start
<!-- bite: 60cb57d2-744c-42a4-ba86-1969cac7d935 -->

You should have finished [[backend/12-microservices/05-distributed-transactions/index|Distributed Transactions]].

After this lesson you will be able to:

1. Break a change across services into steps, each with a compensation.
2. Write an orchestrator that undoes completed steps when one fails.
3. Explain why a compensation is a new transaction, not a rollback.
4. Design for the half-done state that other code can see while a saga runs.

## Where we stopped
<!-- bite: 62b79347-20fd-4057-b462-169e65862aa7 -->

The coordinator in `tpc.ts` made two databases one transaction, and locked them when it died. Today we add `saga.sql`, three databases (orders, payments with wallets, the kitchen with stock), and `saga.ts`: `runSaga`, the orchestrator, and `placeOrderSaga`, the four steps of placing an order.

## Think of it like this
<!-- bite: bd982d52-ef13-43d0-9791-1b11038bfb2c -->

A customer orders two jollof and pays from her wallet. The counter writes "order 3: pending". The cashier takes ₦30 from her wallet. The kitchen goes to reserve two portions and finds the pot empty.

Nobody can un-write the order or un-take the money; those happened. So Mama Put does the opposite of each, newest first: the cashier gives back ₦30 and writes "refunded", and the counter crosses out "pending" and writes "cancelled". The customer has her money, and the book shows exactly what happened.

**Where the picture stops working.** While the kitchen was looking in the pot, anyone reading the book saw a pending order and money taken. If the customer checked her wallet just then, she'd see ₦30 gone for an order that never happened.

## Terms used in this lesson
<!-- bite: 0f59fae4-66b0-4303-a5d1-9f81aeda84bc -->

1. **Saga**: This is a change across services done as a sequence of local transactions, with a compensation for each.
2. **Local transaction**: This is an ordinary transaction inside one service's database.
3. **Compensation**: This is a transaction that undoes the effect of an earlier step, such as a refund for a payment.
4. **Orchestrator**: This is the code that runs a saga's steps in order and decides when to compensate.
5. **Pending state**: This is a status, here `pending`, that marks data a saga hasn't finished with, so other code doesn't treat it as final.
6. **Pivot step**: This is the step after which a saga can only go forward, because what comes after can't fail or can't be undone.

## Step 1: three databases
<!-- bite: b5324146-58e4-4e97-9c4b-3f1eb645a189 -->

Create `saga.sql`; the lab runs each part in its own database:

```sql
-- orders database. 'pending' is visible to everyone while the saga runs: other code must treat it as
-- "not yet", not as a real order.
CREATE TABLE orders (id bigint PRIMARY KEY, phone text NOT NULL, dish text NOT NULL, portions int NOT NULL,
                     total_kobo int NOT NULL, status text NOT NULL CHECK (status IN ('pending', 'confirmed', 'cancelled')));
-- @payments
CREATE TABLE wallets (phone text PRIMARY KEY, balance_kobo int NOT NULL CHECK (balance_kobo >= 0));
CREATE TABLE payments (order_id bigint PRIMARY KEY, amount_kobo int NOT NULL, status text NOT NULL);
INSERT INTO wallets VALUES ('08011111111', 10000), ('08022222222', 1000);
-- @kitchen
CREATE TABLE stock (dish text PRIMARY KEY, portions int NOT NULL CHECK (portions >= 0));
INSERT INTO stock VALUES ('jollof', 5), ('egusi', 0);
```

**Done when** `saga.sql` exists.

## Step 2: the orchestrator and the steps
<!-- bite: 1ac345df-65c5-4d25-b1c7-cbe07c5a29a4 -->

Create `saga.ts`:

```ts
import type pg from "pg";

// One step of a saga: an ordinary transaction in one service, and the transaction that undoes it.
export type Step = { name: string; run: () => Promise<void>; undo: () => Promise<void> };

// The orchestrator: run each step in turn. If one fails, undo the steps already done, newest first, and stop.
// `after` is called after each step that succeeds, so a test can look at the world halfway through.
export async function runSaga(steps: Step[], after?: (step: string) => Promise<void>) {
  const done: Step[] = [];
  const log: string[] = [];
  for (const s of steps) {
    try {
      await s.run();
    } catch (e) {
      log.push(`${s.name} failed: ${(e as Error).message}`);
      for (const d of done.reverse()) { await d.undo(); log.push(`${d.name} undone`); }
      return { ok: false, log };
    }
    done.push(s);
    log.push(`${s.name} done`);
    await after?.(s.name);
  }
  return { ok: true, log };
}

export type Dbs = { orders: pg.Pool; payments: pg.Pool; kitchen: pg.Pool };
export type Order = { id: number; phone: string; dish: string; portions: number; totalKobo: number };

// Placing an order is four steps in three services. Each run and each undo is one transaction in one database.
export function placeOrderSaga(db: Dbs, o: Order): Step[] {
  return [
    {
      name: "create order",
      run: async () => { await db.orders.query("INSERT INTO orders VALUES ($1, $2, $3, $4, $5, 'pending')",
                                               [o.id, o.phone, o.dish, o.portions, o.totalKobo]); },
      undo: async () => { await db.orders.query("UPDATE orders SET status = 'cancelled' WHERE id = $1", [o.id]); },
    },
    {
      name: "take payment",
      run: async () => {
        const c = await db.payments.connect();
        try {
          await c.query("BEGIN");
          await c.query("UPDATE wallets SET balance_kobo = balance_kobo - $2 WHERE phone = $1", [o.phone, o.totalKobo]);
          await c.query("INSERT INTO payments VALUES ($1, $2, 'taken')", [o.id, o.totalKobo]);
          await c.query("COMMIT");
        } catch (e) {
          await c.query("ROLLBACK");
          throw new Error("payment declined");
        } finally {
          c.release();
        }
      },
      // A refund is a new transaction, not an undo of the old one: the payment happened, and the record says so.
      undo: async () => {
        const c = await db.payments.connect();
        try {
          await c.query("BEGIN");
          await c.query("UPDATE wallets SET balance_kobo = balance_kobo + $2 WHERE phone = $1", [o.phone, o.totalKobo]);
          await c.query("UPDATE payments SET status = 'refunded' WHERE order_id = $1", [o.id]);
          await c.query("COMMIT");
        } finally {
          c.release();
        }
      },
    },
    {
      name: "reserve portions",
      run: async () => {
        const r = await db.kitchen.query("UPDATE stock SET portions = portions - $2 WHERE dish = $1 AND portions >= $2",
                                         [o.dish, o.portions]);
        if (r.rowCount === 0) throw new Error(`${o.dish} sold out`);
      },
      undo: async () => { await db.kitchen.query("UPDATE stock SET portions = portions + $2 WHERE dish = $1", [o.dish, o.portions]); },
    },
    {
      name: "confirm order",
      run: async () => { await db.orders.query("UPDATE orders SET status = 'confirmed' WHERE id = $1", [o.id]); },
      undo: async () => {},
    },
  ];
}
```

1. **`runSaga`** keeps the steps that succeeded, and on a failure undoes them newest first.
2. **Each `run`** is one committed transaction in one service. Nothing waits for anything else, and nothing is locked between steps.
3. **The refund** adds the money back and marks the payment `refunded`. The record of the payment stays: compensating is adding history, not erasing it.
4. **"confirm order"** comes last and can't fail in any way the saga could do anything about, so its undo is empty.

**Done when** `saga.ts` exists.

## Step 3: everything succeeds
<!-- bite: 67ed675a-70be-4c23-ba82-637307efd3e5 -->

Place an order for 2 jollof at ₦30 from a ₦100 wallet.

<details><summary>What you should see</summary>

Four steps done; the order is `confirmed`, the wallet ₦70, jollof stock 3 of 5.

</details>

**Done when** the order is confirmed.

## Step 4: the payment is declined
<!-- bite: dea4e8e9-a1cf-42be-968d-edc8a3ae223a -->

The same order from a ₦10 wallet.

<details><summary>What you should see</summary>

`create order done → take payment failed: payment declined → create order undone`. The order is `cancelled`, the wallet still ₦10, the stock still 5. Only the one completed step needed undoing.

</details>

![A declined payment: the saga created the order, failed to take payment, and undid the order by cancelling it](../../images/bm-saga-declined.svg)

**Done when** only the order was undone.

## Step 5: sold out after paying
<!-- bite: 579ae60b-815e-4903-83b9-da38db07b8dc -->

An order for egusi, which has 0 portions.

<details><summary>What you should see</summary>

`create order done → take payment done → reserve portions failed: egusi sold out → take payment undone → create order undone`. The wallet is back to ₦100, the payment row says `refunded`, and the order is `cancelled`. Compensations ran in reverse order of the steps.

</details>

![Sold out after payment: the saga created the order and took payment, failed to reserve portions, then refunded the payment and cancelled the order, newest first](../../images/bm-saga-sold-out.svg)

Order the steps to make this rare. Checking stock before taking money means the common failure costs nothing to undo. Put steps that are most likely to fail, or hardest to undo, as late as you can make them, and the step that can't be undone at all (texting the customer "it's coming", handing food to a rider) after every step that can fail.

**Done when** the payment was refunded.

## Step 6: halfway
<!-- bite: 9f4e5adc-2628-4ede-b47c-8f8061f0ef4c -->

Run a saga and look at the world right after "take payment".

<details><summary>What you should see</summary>

The order is `pending`, the wallet shows ₦85, the stock is still 5. That's real and visible to every other request. The kitchen screen must not show pending orders; the wallet page should list "₦15 held for order 4". A saga trades isolation for availability, so the half-done state has to be part of the design, and `pending` is how other code knows.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py sagas-1/typescript` starts a throwaway PostgreSQL with three databases, runs the checks, and checks this page still shows the same code.

**Done when** you've seen the pending order with the money taken.

## Step 7: your turn
<!-- bite: 4ba253e8-4c25-48f6-ad67-dba25e45b87f -->

On your own, without the lab: add a fifth step, "book a rider", to `placeOrderSaga`, using a rider service that can say "no riders free". Decide where it goes in the order, what its compensation is, and what it means if its compensation (cancelling the booking) fails.

<details><summary>What you should see</summary>

It goes after "reserve portions" and before "confirm order": it can fail, so before the point of no return, but there's no point booking a rider for food that can't be cooked. Its compensation cancels the booking. A compensation can fail too, if the rider service is down when you try to cancel, and the saga can't simply give up, or a rider turns up for a cancelled order. So compensations have to be retried until they succeed, and safe to run twice, which is the next lesson's job. If one can never succeed, it goes to a person, like a dead letter.

</details>

**Done when** the new step has a place, a compensation and a plan for its compensation failing.

## Check your understanding
<!-- bite: e04cc6b5-4236-4ed0-8522-d2556ba7d343 -->

Try each one before you open the answer.

1. <!-- q: mcq id="097c7c67" -->
   A saga has done steps A, B and C, and step D fails. In what order do compensations run?

   - [ ] A, B, C
   - [x] C, B, A
   - [ ] only C
   - [ ] D, C, B, A

   <details><summary>Answer</summary>

   Newest first, each step undone after anything that came after it. D failed, so it did nothing to undo.

   </details>

2. <!-- q: mcq id="d6f29cdc" -->
   Why is a refund a new transaction instead of a rollback of the payment?

   - [ ] rollbacks are slower
   - [x] the payment committed long ago, possibly in another service; it can only be counteracted, and the record of both should stay
   - [ ] PostgreSQL can't roll back an `UPDATE`
   - [ ] to save disk space

   <details><summary>Answer</summary>

   Once a transaction commits, there's nothing to roll back. The compensation is new work that reverses the effect, and keeping both records is how you can later explain what happened.

   </details>

3. <!-- q: exact id="ef528719" answer="3" -->
   A saga's steps are: create order, take payment, reserve portions, book rider, confirm. Booking a rider fails. How many compensations run?

   <details><summary>Answer</summary>

   Three steps had succeeded before it, create order, take payment and reserve portions, so three compensations run. The failed step did nothing, and confirm never ran.

   </details>

4. <!-- q: mcq id="5290f44a" -->
   While a saga is between "take payment" and "reserve portions", the kitchen screen shows the order. What's wrong?

   - [ ] nothing
   - [x] the kitchen screen should only show confirmed orders; a pending one might still be cancelled
   - [ ] the saga should lock the order row
   - [ ] the kitchen should run the saga

   <details><summary>Answer</summary>

   A saga's middle is visible by design. Readers must respect the pending status and act only on final ones.

   </details>

5. <!-- q: open id="947d0a12" -->
   The orchestrator process crashes right after "take payment" commits. Using only this lesson's `runSaga`, what state is the system left in, and what's missing to recover?

   <details><summary>Answer</summary>

   The order is `pending` and the money is taken, and nothing will ever move it forward or back, because the saga's progress existed only in the crashed process's memory. Recovery needs the saga's state saved in a database as it goes (which steps have run, and whether it's going forward or compensating), a process that finds sagas left unfinished and resumes them, and steps and compensations that are safe to run again in case the crash came after a step committed but before its progress was saved. That's [[backend/12-microservices/07-sagas-2/index|Sagas 2]].

   </details>

## Before moving on
<!-- bite: 721f7ae7-c154-411f-b176-73c394dba705 -->

`runSaga` kept the saga's progress in memory, so a crash in the middle leaves an order pending and money taken for ever. [[backend/12-microservices/07-sagas-2/index|Sagas 2]] saves the saga's state as it goes, resumes it after a crash, retries steps safely, and compares this orchestrator with sagas run by events alone.

## Related
<!-- bite: 08f3ec58-46d4-49ed-859d-28ad20482b30 -->

- [[backend/12-microservices/05-distributed-transactions/index|Distributed Transactions]]: what sagas replace.
- [[backend/12-microservices/07-sagas-2/index|Sagas 2]]: surviving crashes.
- [[architecture/04-distributed-systems/11-modern-distributed-transactions|Modern Distributed Transactions]]: sagas in the Architecture subject.

## About this lesson
<!-- bite: 00454772-dcbd-4843-a4cc-9aae7fdb487b -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 1 of 2 on sagas, backend section 12.
- **Checked (once run):** the lab runs against a throwaway PostgreSQL with `pg` 8.23.1 and three databases, and asserts: a 2-jollof order from a ₦100 wallet ends confirmed, the wallet at ₦70 and stock at 3; from a ₦10 wallet, the log is "create order done, take payment failed, create order undone" and nothing else changes; an egusi order with 0 portions logs the payment's and the order's compensations in that order, ends with the wallet back at ₦100, the payment `refunded` and the order `cancelled`; right after "take payment", the order is `pending`, the wallet ₦85 and the stock 5. Step 7 is the learner's own and isn't in the lab.
