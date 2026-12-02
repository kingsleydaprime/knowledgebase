---
id: 0464cd8e-3dc5-482a-ae1a-682eb3bc0820
---

# Sagas 2: Surviving a Crash Halfway

**A saga must survive its own orchestrator dying between steps, so it saves its position after every step and a recovery job resumes any saga that has stopped moving; because a step may then run twice, every step and every compensation must be idempotent.**

## What changes when the orchestrator can crash
<!-- bite: f6aa8403-9670-436a-81bc-cf33f89f75c1 -->

[[backend/12-microservices/06-sagas-1/index|Sagas 1]]'s orchestrator kept its progress in memory. If it crashed after taking payment, the order would stay `pending` with the money taken, for ever.

So the saga's state goes into a table: which step is next, and whether it's going forward or undoing. After each step, the orchestrator saves the new position. A **recovery job** looks for sagas still running whose position hasn't changed for a while, and resumes them.

That creates a new problem. If the process dies after a step commits but before its new position is saved, the saga resumes and runs that step again. Running "take payment" twice must not charge twice. Every step and every compensation must be **idempotent**, safe to run any number of times. This lesson crashes at exactly those moments.

## Before you start
<!-- bite: e5a02743-cdd6-45c6-96a8-a16573cd1856 -->

You should have finished [[backend/12-microservices/06-sagas-1/index|Sagas 1]], and idempotent subscribers from [[backend/11-system-design/09-event-driven-architecture-2/index|Event-Driven Architecture 2]].

After this lesson you will be able to:

1. Save a saga's position so it survives a crash.
2. Resume stuck sagas, forward or back.
3. Make steps and compensations idempotent by recording what each did.
4. Choose between an orchestrated saga and one driven by events (choreography).

## Where we stopped
<!-- bite: e014e70b-bf50-41b8-aa0c-690877b9675d -->

`runSaga` ran steps in memory. Today `saga.sql` adds a `sagas` table to the orders database, a `payments` row per order, and a `reservations` table in the kitchen. `saga.ts` has the same four steps made idempotent, `advance`, which runs and saves one step at a time, and `resumeStuck`.

## Think of it like this
<!-- bite: 63ad996e-5eb7-4e1a-9e01-4b701e9fba9f -->

The manager now carries a clipboard: "order 1: next, take payment". After each step she ticks it and writes the next one. If she faints, the next manager reads the clipboard and carries on.

But she might faint just after the cashier took the money and before she ticked "take payment". The next manager sees "next: take payment" and asks the cashier to take it again. So the cashier keeps a list: "order 1: paid". When asked again, she checks the list and says "already done".

**Where the picture stops working.** The cashier's list and the money have to change together, in one go. If she writes "paid" and then faints before taking the money, the list lies. That's why each step records itself in the same transaction as its effect.

## Terms used in this lesson
<!-- bite: 6dc32046-919b-49c2-a83d-3876c702957c -->

1. **Saga log**: This is the saved state of each saga: its data, next step, direction and status. Here, the `sagas` table.
2. **Recovery**: This is finding sagas that stopped moving and resuming them.
3. **Idempotent step**: This is a step that does nothing if it has already been done, so it can be retried safely.
4. **Choreography**: This is a saga with no orchestrator: each service reacts to the previous step's event and announces its own.
5. **Orchestration**: This is a saga run by one piece of code that calls each step and keeps the saga log.

## Step 1: tables
<!-- bite: 653dac00-d9ac-4796-b4c0-6e6451a11e72 -->

Create `saga.sql`:

```sql
-- orders database: the orders, and the orchestrator's record of every saga, saved after each step.
CREATE TABLE orders (id bigint PRIMARY KEY, phone text NOT NULL, dish text NOT NULL, portions int NOT NULL,
                     total_kobo int NOT NULL, status text NOT NULL);
CREATE TABLE sagas (
  id         bigint PRIMARY KEY,                  -- the order id
  data       jsonb NOT NULL,                      -- what every step needs
  step       int NOT NULL DEFAULT 0,              -- the next step to run (forward) or undo (back)
  direction  text NOT NULL DEFAULT 'forward' CHECK (direction IN ('forward', 'back')),
  status     text NOT NULL DEFAULT 'running' CHECK (status IN ('running', 'done', 'undone')),
  updated_at timestamptz NOT NULL DEFAULT now()
);
-- @payments
CREATE TABLE wallets (phone text PRIMARY KEY, balance_kobo int NOT NULL CHECK (balance_kobo >= 0));
CREATE TABLE payments (order_id bigint PRIMARY KEY, amount_kobo int NOT NULL, status text NOT NULL);
INSERT INTO wallets VALUES ('08011111111', 10000);
-- @kitchen
CREATE TABLE stock (dish text PRIMARY KEY, portions int NOT NULL CHECK (portions >= 0));
CREATE TABLE reservations (order_id bigint PRIMARY KEY, dish text NOT NULL, portions int NOT NULL);
INSERT INTO stock VALUES ('jollof', 5), ('egusi', 0);
```

`payments.order_id` and `reservations.order_id` are primary keys, so each order can be paid for and reserved at most once, whatever retries happen.

**Done when** `saga.sql` exists.

## Step 2: idempotent steps and a saga that remembers
<!-- bite: 143e0e9b-793b-4aff-a86c-b683b63a1a66 -->

Create `saga.ts`:

```ts
import type pg from "pg";

export type Dbs = { orders: pg.Pool; payments: pg.Pool; kitchen: pg.Pool };
export type Order = { id: number; phone: string; dish: string; portions: number; totalKobo: number };
type Step = { name: string; run: (o: Order) => Promise<void>; undo: (o: Order) => Promise<void> };
export class Crash extends Error {}

async function tx(db: pg.Pool, f: (c: pg.PoolClient) => Promise<void>) {
  const c = await db.connect();
  try { await c.query("BEGIN"); await f(c); await c.query("COMMIT"); }
  catch (e) { await c.query("ROLLBACK"); throw e; }
  finally { c.release(); }
}

// The steps from Sagas 1, now each safe to run more than once, because after a crash the orchestrator can't
// know whether a step it started had committed. Each step records what it did, keyed by the order id, and
// does nothing if the record is already there. `idempotent: false` gives the Sagas 1 payment, for comparison.
export function steps(db: Dbs, opt: { idempotent: boolean }): Step[] {
  return [
    {
      name: "create order",
      run: (o) => tx(db.orders, async (c) => { await c.query(
        "INSERT INTO orders VALUES ($1, $2, $3, $4, $5, 'pending') ON CONFLICT (id) DO NOTHING",
        [o.id, o.phone, o.dish, o.portions, o.totalKobo]); }),
      undo: (o) => tx(db.orders, async (c) => { await c.query("UPDATE orders SET status = 'cancelled' WHERE id = $1", [o.id]); }),
    },
    {
      name: "take payment",
      run: (o) => tx(db.payments, async (c) => {
        if (opt.idempotent) {
          const r = await c.query("INSERT INTO payments VALUES ($1, $2, 'taken') ON CONFLICT DO NOTHING", [o.id, o.totalKobo]);
          if (r.rowCount === 0) return;                                  // already taken: nothing to do
        }
        await c.query("UPDATE wallets SET balance_kobo = balance_kobo - $2 WHERE phone = $1", [o.phone, o.totalKobo]);
      }),
      undo: (o) => tx(db.payments, async (c) => {
        const r = await c.query("UPDATE payments SET status = 'refunded' WHERE order_id = $1 AND status = 'taken'", [o.id]);
        if (r.rowCount === 1) {                                          // only refund what was taken, once
          await c.query("UPDATE wallets SET balance_kobo = balance_kobo + $2 WHERE phone = $1", [o.phone, o.totalKobo]);
        }
      }),
    },
    {
      name: "reserve portions",
      run: (o) => tx(db.kitchen, async (c) => {
        const r = await c.query("INSERT INTO reservations VALUES ($1, $2, $3) ON CONFLICT DO NOTHING", [o.id, o.dish, o.portions]);
        if (r.rowCount === 0) return;
        const s = await c.query("UPDATE stock SET portions = portions - $2 WHERE dish = $1 AND portions >= $2", [o.dish, o.portions]);
        if (s.rowCount === 0) throw new Error(`${o.dish} sold out`);   // rolls back the reservation too
      }),
      undo: (o) => tx(db.kitchen, async (c) => {
        const r = await c.query("DELETE FROM reservations WHERE order_id = $1 RETURNING portions", [o.id]);
        if (r.rowCount === 1) await c.query("UPDATE stock SET portions = portions + $2 WHERE dish = $1", [o.dish, r.rows[0].portions]);
      }),
    },
    {
      name: "confirm order",
      run: (o) => tx(db.orders, async (c) => { await c.query("UPDATE orders SET status = 'confirmed' WHERE id = $1", [o.id]); }),
      undo: async () => {},
    },
  ];
}

export async function startSaga(db: Dbs, o: Order) {
  await db.orders.query("INSERT INTO sagas (id, data) VALUES ($1, $2)", [o.id, o]);
}

// Move a saga on until it's done or undone, saving its position after every step. `crashAfter` stops the
// process right after a step's transaction committed and before its progress was saved: the worst moment.
export async function advance(db: Dbs, sagaId: number, s: Step[], crashAfter?: string) {
  for (;;) {
    const { rows: [g] } = await db.orders.query("SELECT * FROM sagas WHERE id = $1", [sagaId]);
    if (g.status !== "running") return g.status as string;
    const o: Order = g.data;
    if (g.direction === "forward") {
      if (g.step === s.length) { await save(db, sagaId, g.step, "forward", "done"); continue; }
      try {
        await s[g.step].run(o);
      } catch (e) {
        if (e instanceof Crash) throw e;
        await save(db, sagaId, g.step - 1, "back", "running");          // start undoing what was done
        continue;
      }
      if (crashAfter === s[g.step].name) throw new Crash();
      await save(db, sagaId, g.step + 1, "forward", "running");
    } else {
      if (g.step < 0) { await save(db, sagaId, g.step, "back", "undone"); continue; }
      await s[g.step].undo(o);                                          // a compensation must not give up: retry it
      if (crashAfter === `undo ${s[g.step].name}`) throw new Crash();
      await save(db, sagaId, g.step - 1, "back", "running");
    }
  }
}
async function save(db: Dbs, id: number, step: number, direction: string, status: string) {
  await db.orders.query("UPDATE sagas SET step = $2, direction = $3, status = $4, updated_at = now() WHERE id = $1",
                        [id, step, direction, status]);
}

// After a restart: find every saga still running whose last progress is older than `stale`, and resume it.
export async function resumeStuck(db: Dbs, s: Step[], stale: string) {
  const { rows } = await db.orders.query(
    "SELECT id FROM sagas WHERE status = 'running' AND updated_at < now() - $1::interval ORDER BY id", [stale]);
  for (const r of rows) await advance(db, Number(r.id), s);
  return rows.length;
}
```

1. **Each step** first inserts its record with `ON CONFLICT DO NOTHING`. If nothing was inserted, the step already happened, and it returns without doing it again, in the same transaction as the effect.
2. **The refund** only refunds a payment still `taken`, so a second refund does nothing.
3. **`advance`** reads the saga, runs one step or one compensation, saves the new position, and loops. A step that fails turns the saga around; a compensation that fails throws, and the saga is retried later, because compensations mustn't give up.
4. **`resumeStuck`** picks up sagas still `running` whose last save is older than `stale`.

**Done when** `saga.ts` exists.

## Step 3: a crash after taking payment
<!-- bite: b78fad71-53f7-49c2-bc9c-e65daab9d9ec -->

Start a saga for 2 jollof at ₦30 and crash right after "take payment" commits, before its progress is saved. Look at the saga, then run `resumeStuck`.

<details><summary>What you should see</summary>

The saga's step is still 1, "take payment", although the money is gone. Recovery runs "take payment" again: its insert finds the payment row already there and does nothing. The saga finishes `done`, and the wallet shows ₦70, charged once.

</details>

![A crash right after the payment commits: the saga log still says take payment is next, so recovery runs it again; the idempotent step finds its record and does nothing](../../images/bm-saga-resume.svg)

**Done when** the wallet was charged once.

## Step 4: the same crash, not idempotent
<!-- bite: f84ae198-ed56-4751-bed0-ada6ec661333 -->

Do the same with `idempotent: false`, the payment step from Sagas 1.

<details><summary>What you should see</summary>

The saga finishes `done` and the wallet shows ₦40: charged twice. Nothing errored. The customer finds out from their bank statement.

</details>

**Done when** you've seen the double charge.

## Step 5: a crash while compensating
<!-- bite: 2ff713c4-ad91-4ea5-b74d-00a778186fbf -->

Order egusi, which is sold out, and crash right after the refund commits. Then resume.

<details><summary>What you should see</summary>

The saga was going `back` at step 1. Recovery runs the refund again, which finds the payment already `refunded` and does nothing, then cancels the order. The saga ends `undone`, with the wallet at ₦100 and the payment `refunded`.

</details>

**Done when** the refund happened once.

## Step 6: only sagas that have stopped
<!-- bite: 1ad9eae0-6d1f-454e-aca8-0b582ada729b -->

Crash a saga after its first step and run `resumeStuck` with a 1-minute threshold straight away, then again once the saga's last save is 2 minutes old.

<details><summary>What you should see</summary>

0, then 1, and the saga finishes. A saga saved a moment ago may still be running in another process; resuming it too would run its steps at the same time from two places. Choose the threshold well above a step's normal time, and for extra safety lock the saga row (`FOR UPDATE SKIP LOCKED`) while advancing it, as section 10's workers did.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py sagas-2/typescript` starts a throwaway PostgreSQL with three databases, runs the checks, and checks this page still shows the same code.

**Done when** a fresh saga wasn't resumed and a stale one was.

## Step 7: orchestration or choreography
<!-- bite: cc3b6a38-1041-4a7f-a049-5160ae17e486 -->

The same saga can be run with no orchestrator at all: orders announces "order created", payments reacts by taking money and announces "payment taken" or "payment declined", the kitchen reacts to "payment taken", and each service reacts to failures by compensating. That's choreography, built from [[backend/11-system-design/08-event-driven-architecture-1/index|Event-Driven Architecture 1]] and the outbox.

![The order saga two ways: an orchestrator that calls each step and keeps the saga log, against services that each react to the previous step's event](../../images/bm-orchestration.svg)

Choreography suits short sagas of two or three steps: no extra service, and each team owns its reaction. Orchestration suits longer ones: the whole flow is in one place, the saga log answers "where is order 512?", and changing the order of steps is one edit, not a change to three services' subscriptions. Tools like Temporal are orchestrators with the saga log, retries and timeouts built in.

**Done when** you can say which you'd use for Mama Put's four-step order, and why.

## Step 8: your turn
<!-- bite: 05da132f-3f92-4a24-99bc-dcb308ad6268 -->

On your own, without the lab: the payment provider sometimes takes 30 seconds to answer, and sometimes never does. Add a timeout to "take payment" and work out what the saga should do when it times out, given that the charge may have gone through after all.

<details><summary>What you should see</summary>

A timeout doesn't mean the charge failed; it means you don't know. Treating it as failed and compensating would refund a charge that may not exist (harmless if the refund is idempotent and finds nothing) but also leave a charge that might go through a moment later with no order. The safer path: send the charge with the order id as the provider's idempotency key, and on timeout don't move on; mark the step "unknown" and ask the provider for that key's status, retrying until it answers. Then go forward if it succeeded or back if it failed. Only after a long limit, say an hour, hand it to a person. The saga's position makes this possible: it can wait as long as it needs without holding anything locked.

</details>

**Done when** your timeout never leaves a charge without an order.

## Check your understanding
<!-- bite: 424d699a-3aa7-4afa-8ee1-73686c372a65 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8818f038" -->
   The orchestrator crashes after a step's transaction commits and before it saves its new position. What happens on recovery?

   - [ ] the step is skipped
   - [x] the step runs again, so it must be idempotent
   - [ ] the saga is undone
   - [ ] nothing, until a person looks

   <details><summary>Answer</summary>

   The saga log still says that step is next. Recovery can't tell "not run" from "run but not saved", so it runs it again.

   </details>

2. <!-- q: mcq id="497a8497" -->
   How does the payment step know it has already run?

   - [ ] it checks the wallet balance
   - [x] it inserts a payment row keyed by order id in the same transaction as the debit; if the row is already there, it does nothing
   - [ ] the saga log tells it
   - [ ] PostgreSQL rejects the second debit

   <details><summary>Answer</summary>

   The record and the effect commit together, so the record's existence proves the effect happened. The saga log can't prove it, because it's saved separately.

   </details>

3. <!-- q: exact id="6bdc1ad3" answer="10000" -->
   A wallet has 10,000 kobo. A saga takes a 3,000-kobo payment, then fails at the kitchen, and the orchestrator crashes twice during the refund, each time after the refund committed. With an idempotent refund, how many kobo are in the wallet at the end?

   <details><summary>Answer</summary>

   The refund runs three times but only the first finds the payment `taken`; the others do nothing. 10,000 − 3,000 + 3,000 = 10,000.

   </details>

4. <!-- q: mcq id="89adb66a" -->
   Why must a failing compensation be retried rather than abandoned?

   - [ ] to keep the saga log short
   - [x] giving up leaves the saga half done for good, such as money taken for a cancelled order
   - [ ] compensations can't fail
   - [ ] the broker requires it

   <details><summary>Answer</summary>

   A saga's promise is "all done or all undone". A compensation that gives up breaks it. Retry it, alert if it keeps failing, and hand it to a person in the end.

   </details>

5. <!-- q: open id="c1ede406" -->
   Mama Put's order saga is choreographed: five services react to each other's events. Support asks "why was order 512 cancelled?", and nobody can answer quickly. Explain why choreography makes this hard, and two ways to fix it.

   <details><summary>Answer</summary>

   With choreography, the saga's state is spread over five services' tables and the events between them; no single place says which steps ran, which failed and why. To answer, you'd read five logs and line them up by order id. Fixes: move to orchestration, so one saga log holds each order's steps, direction and the failure that turned it around; or keep choreography and add tracing, as in [[backend/14-production-engineering/index|section 14]], with the order id and a trace id on every event and log line, plus a read model fed by all the saga's events that shows each order's timeline. For a five-service flow, the orchestrator is usually the better design.

   </details>

## Before moving on
<!-- bite: ab53405a-6c56-4342-ae6e-cf05dabd15d2 -->

The services can now change data together without a shared transaction. Clients still have to find them: the app calls orders, menu, payments and customers at four addresses, checks the login four times, and makes four round trips from a phone. [[backend/12-microservices/08-api-gateways/index|API Gateways]] puts one front door in front of them all.

## Related
<!-- bite: 128705f2-5de5-4832-a0aa-0324f6d89c70 -->

- [[backend/12-microservices/06-sagas-1/index|Sagas 1]]: steps and compensations.
- [[backend/10-messaging-and-async/02-queues-and-workers-2/index|Queues and Workers 2]]: leases and retries, the same ideas for jobs.
- [[backend/11-system-design/09-event-driven-architecture-2/index|Event-Driven Architecture 2]]: idempotent subscribers.

## About this lesson
<!-- bite: 1b7939db-69eb-4159-a68e-8212bc33ad7d -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 2 of 2 on sagas, backend section 12.
- **Checked (once run):** the lab runs against a throwaway PostgreSQL with `pg` 8.23.1 and three databases, and asserts: a crash after "take payment" commits leaves the saga at step 1, and after `resumeStuck` it's `done` with the ₦100 wallet at ₦70; the same with the non-idempotent step ends `done` at ₦40; an egusi saga crashing after its refund commits is going back, and after recovery is `undone` with the wallet at ₦100, the payment `refunded` and the order `cancelled`; a crashed saga isn't resumed with a 1-minute threshold straight away, and is once its last save is 2 minutes old, ending `done`. Step 8 is the learner's own and isn't in the lab.
