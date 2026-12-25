---
id: 7134fe36-3c08-4182-b2ee-d78456168367
---

# Distributed Transactions: Two-Phase Commit and Why It's Avoided

**Two-phase commit makes a change in two databases one transaction: each first promises it can commit, then both commit; it works, but a coordinator that dies between the promise and the commit leaves both databases holding locks until someone decides, which is why services usually use sagas instead.**

## What a distributed transaction is
<!-- bite: c7c8db0d-a40c-4a5e-83dd-858b55b7b3a0 -->

Placing an order and paying for it from the customer's Mama Put wallet are now changes in two databases: `orders` in the orders service, `wallets` in payments. We want the old guarantee back: both happen, or neither. A **distributed transaction** is one transaction across several databases.

The classic way to do it is **two-phase commit** (2PC). A **coordinator** asks each database to do its part and then **prepare**: write everything to disk and promise "if you tell me to commit, I will, even after a crash". Once every database has promised, the coordinator tells them all to commit. If any refuses to promise, it tells them all to roll back.

PostgreSQL supports this with `PREPARE TRANSACTION` and `COMMIT PREPARED`. This lesson uses them across two databases, then kills the coordinator at the worst moment.

## Before you start
<!-- bite: e7bfdffc-77ca-4584-8337-d318584d77b7 -->

You should have finished [[backend/12-microservices/04-the-outbox-2/index|The Outbox 2]], and know row locks from [[backend/05-database-internals/08-transactions-2/index|Transactions 2]].

After this lesson you will be able to:

1. Explain the two phases, and what a prepared transaction has promised.
2. Run two-phase commit across two PostgreSQL databases.
3. Show what a coordinator crash between the phases leaves behind, and resolve it.
4. Say why services rarely use 2PC, and what they use instead.

## Where we stopped
<!-- bite: 384cb173-76a0-41f7-87fd-65110085a88e -->

The outbox delivered an order's event reliably, but couldn't make the order and its payment one change. Today we add `tpc.sql`, an `orders` database and a `payments` database with wallets, and `tpc.ts`, a coordinator that places and pays an order with two-phase commit. This lab's PostgreSQL has `max_prepared_transactions` turned on; it's 0, off, by default.

## Think of it like this
<!-- bite: a0cac915-7b9d-4f91-934c-c34b0fddc0e3 -->

A customer orders and pays from her wallet. The order counter and the cashier must both do their part, or neither.

So the manager goes to the counter: "write the order in pencil and promise you'll ink it when I say". Then to the cashier: "take the money out, put it in an envelope, and promise you'll bank it when I say". Both promise. The manager says "go", and both make it final. If the cashier says "not enough money", the manager tells the counter to rub out the pencil.

One day the manager faints after both promises and before saying "go". The counter can't rub out the order, because she promised. The cashier can't give the money back. And while they wait, nobody else can touch that customer's wallet.

**Where the picture stops working.** In the database, "nobody else can touch it" is a row lock, and it lasts until someone with the right access runs the right command. It can be hours.

## Terms used in this lesson
<!-- bite: 7d4ccd8d-7bea-4aba-916e-f56dceb9a2ad -->

1. **Distributed transaction**: This is one transaction across more than one database or system.
2. **Two-phase commit (2PC)**: This is a protocol where every participant first prepares, then all commit, or all roll back.
3. **Coordinator**: This is the process that runs the two phases. Here it's `placeAndPay`.
4. **Prepared transaction**: This is a transaction that has done its work and promised to commit if told to. In PostgreSQL it survives a restart and keeps its locks.
5. **In doubt**: A prepared transaction is in doubt when its coordinator never said commit or roll back. `pg_prepared_xacts` lists them.
6. **Global id**: This is the name given to a prepared transaction, here `order-3-orders`, used to commit or roll it back from any session.

## Step 1: two databases
<!-- bite: ba479823-1811-4e9a-b99d-404d33ce6ea6 -->

Create `tpc.sql`; the lab runs the part above `-- @payments` in `orders` and the rest in `payments`:

```sql
-- orders database
CREATE TABLE orders (id bigint PRIMARY KEY, phone text NOT NULL, total_kobo int NOT NULL);
-- @payments
-- payments database: each customer's Mama Put wallet.
CREATE TABLE wallets (phone text PRIMARY KEY, balance_kobo int NOT NULL CHECK (balance_kobo >= 0));
INSERT INTO wallets VALUES ('08011111111', 10000), ('08022222222', 1000);
```

**Done when** `tpc.sql` exists.

## Step 2: the coordinator
<!-- bite: 999e1315-2008-4533-a913-d858885a7d22 -->

Create `tpc.ts`:

```ts
import type pg from "pg";

export type Order = { id: number; phone: string; totalKobo: number };

// Two-phase commit across two databases, with this code as the coordinator.
// Phase 1 (prepare): each database does its part and promises it can commit, writing that promise to disk.
//                    A prepared transaction survives restarts and keeps its row locks until it's resolved.
// Phase 2 (commit):  only once both have promised does the coordinator tell both to commit.
// `crashAfterPrepare` stops between the phases, as a coordinator that dies there would.
export async function placeAndPay(orders: pg.Pool, payments: pg.Pool, o: Order, opt: { crashAfterPrepare?: boolean } = {}) {
  const a = await orders.connect(), b = await payments.connect();
  const gid = `order-${o.id}`;
  const prepared: string[] = [];
  try {
    await a.query("BEGIN");
    await a.query("INSERT INTO orders VALUES ($1, $2, $3)", [o.id, o.phone, o.totalKobo]);
    await b.query("BEGIN");
    await b.query("UPDATE wallets SET balance_kobo = balance_kobo - $2 WHERE phone = $1", [o.phone, o.totalKobo]);

    await a.query(`PREPARE TRANSACTION '${gid}-orders'`);
    prepared.push(`${gid}-orders`);
    await b.query(`PREPARE TRANSACTION '${gid}-payments'`);
    prepared.push(`${gid}-payments`);
    if (opt.crashAfterPrepare) return "coordinator died";

    await a.query(`COMMIT PREPARED '${gid}-orders'`);
    await b.query(`COMMIT PREPARED '${gid}-payments'`);
    return "committed";
  } catch (e) {
    // A database that hadn't prepared is rolled back as usual; one that had is rolled back by its global id.
    for (const [c, name] of [[a, `${gid}-orders`], [b, `${gid}-payments`]] as const) {
      if (prepared.includes(name)) await c.query(`ROLLBACK PREPARED '${name}'`);
      else await c.query("ROLLBACK").catch(() => {});
    }
    throw e;
  } finally {
    a.release();
    b.release();
  }
}

// What an operator, or a recovering coordinator, sees: transactions prepared and never resolved.
// The view lists every database on the server, so ask only for this one.
export async function inDoubt(db: pg.Pool) {
  const { rows } = await db.query("SELECT gid, prepared FROM pg_prepared_xacts WHERE database = current_database() ORDER BY gid");
  return rows.map((r) => r.gid as string);
}

// The same two changes as two ordinary transactions, one after the other: no promise between them.
export async function placeAndPayTwoCommits(orders: pg.Pool, payments: pg.Pool, o: Order) {
  await orders.query("INSERT INTO orders VALUES ($1, $2, $3)", [o.id, o.phone, o.totalKobo]);
  await payments.query("UPDATE wallets SET balance_kobo = balance_kobo - $2 WHERE phone = $1", [o.phone, o.totalKobo]);
}
```

1. **Phase 1** runs each database's change and then `PREPARE TRANSACTION`. The session is free afterwards; the transaction lives on, named by its global id.
2. **Phase 2** runs `COMMIT PREPARED` for each.
3. **The `catch`** rolls back both: an unprepared one with `ROLLBACK`, a prepared one with `ROLLBACK PREPARED`.

**Done when** `tpc.ts` exists.

## Step 3: all or nothing
<!-- bite: fb31d006-0025-42cb-acc6-9d01f9acd3f5 -->

Place and pay a ₦30 order from a ₦100 wallet, then a ₦30 order from a ₦10 wallet.

<details><summary>What you should see</summary>

The first commits in both: the order exists and the wallet has ₦70. The second fails at the wallet's `CHECK`, before anything was prepared, so both roll back: still 1 order, and the small wallet still has ₦10. This is the guarantee one database used to give, across two.

</details>

![Two-phase commit: the coordinator asks both databases to prepare, both promise, and only then does it tell both to commit](../../images/bm-2pc.svg)

**Done when** the failed payment left no order.

## Step 4: the coordinator dies
<!-- bite: cf289c8b-3aba-42e1-8bb0-fbc071439597 -->

Place and pay an order with `crashAfterPrepare`. List the in-doubt transactions, count the orders, and try to top up the same wallet with a 500 ms lock timeout.

<details><summary>What you should see</summary>

Two in doubt: `order-3-orders` and `order-3-payments`. The order isn't visible, and the top-up is blocked until its lock timeout: the prepared transaction still holds that wallet row's lock. Without the timeout it would wait for ever, and so would every payment, top-up and refund for that customer, and every request holding a connection while it waits.

Then commit both by hand, since both promised: the order appears and the wallet is debited.

</details>

![The coordinator dies between the phases: both transactions are prepared and in doubt, and the wallet row stays locked, blocking every other change to it, until someone commits or rolls them back](../../images/bm-in-doubt.svg)

In a real system the coordinator writes its decision to its own log before phase 2, so that when it restarts it can finish the job. Until it restarts, everything those transactions touched is stuck, and if its log is lost, a person has to decide.

**Done when** you've seen the top-up blocked and resolved it.

## Step 5: what it costs every order
<!-- bite: 7bf16524-c7e3-452a-ac05-8079b97685ea -->

Place 100 orders with 2PC and 100 with two plain commits, and compare the time each.

<details><summary>What you should see</summary>

2PC is slower per order, by the extra round trips: a prepare and a commit to each database instead of one commit each. Here, on one machine with durability off, we measured 0.87 ms against 0.26: about three times as long, but still under a millisecond. On real servers, each prepare is also a write to disk that must finish before the promise counts, and every participant waits for the slowest.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py distributed-transactions/typescript` starts a throwaway PostgreSQL with prepared transactions on, runs the checks, and checks this page still shows the same code.

**Done when** you have both times.

## Step 6: why services avoid it
<!-- bite: dd5d1a48-d800-47d2-92d6-afefb2919aef -->

Two-phase commit is the right tool inside one system that's built for it: a database cluster, or two databases run by one team, with a coordinator that keeps a durable log. Between microservices, it's rarely used:

1. **It ties services together.** Every participant must support prepared transactions and be up for an order to go through, so the payments service being down stops orders, which splitting was meant to prevent.
2. **It holds locks across the network.** Between prepare and commit, rows are locked while messages travel, and a slow participant slows everyone.
3. **Most things can't prepare.** A card provider's API, an SMS gateway or a broker has no `PREPARE TRANSACTION`.
4. **A lost coordinator blocks.** Step 4 is what that looks like.

The usual alternative is a **saga**: each service commits its own step as an ordinary transaction, and if a later step fails, earlier ones are undone by new transactions that compensate. Nothing is ever in doubt; instead, for a while, the order is half done, on purpose.

**Done when** you can give two reasons 2PC doesn't suit services.

## Step 7: your turn
<!-- bite: 11efde32-8861-4bb2-89b9-469b2b56f5d7 -->

On your own, without the lab: write the SQL an operator would run to find in-doubt transactions older than 5 minutes, and decide, for each of these, whether to commit or roll back: both of an order's halves prepared; only the orders half prepared (the coordinator died during phase 1); the orders half committed and the payments half still prepared.

<details><summary>What you should see</summary>

`SELECT gid, prepared, database FROM pg_prepared_xacts WHERE prepared < now() - interval '5 minutes';` run on each server: the view lists every database on it. Both prepared: commit both, since every participant promised and the coordinator might have decided to commit. Only orders prepared: roll it back, since payments never promised, so the coordinator can't have decided to commit. Orders committed and payments prepared: commit payments, since a commit was clearly decided. The rule is the protocol's own: if any half committed, commit the rest; if any half didn't prepare, roll back the rest; if all prepared and none decided, the coordinator's log says, and without it, committing is the usual choice.

</details>

**Done when** you have a decision for each case.

## Check your understanding
<!-- bite: ab382a18-1fa0-42d8-9e1a-accdb00f406f -->

Try each one before you open the answer.

1. <!-- q: mcq id="11ac10b1" -->
   What has a database promised once a transaction is prepared?

   - [ ] that it has committed
   - [x] that it will commit if told to, even after a crash, and won't decide on its own
   - [ ] that it will roll back after a timeout
   - [ ] nothing until phase 2 starts

   <details><summary>Answer</summary>

   A prepared transaction has given up the right to decide. That's what lets the coordinator make one decision for all participants, and also why a missing coordinator leaves it stuck.

   </details>

2. <!-- q: mcq id="d3f57a8d" -->
   The coordinator dies after both databases prepared. What happens to other transactions that need the same wallet row?

   - [ ] they go through, since nothing committed
   - [x] they wait for the row lock until the prepared transaction is committed or rolled back
   - [ ] PostgreSQL rolls the prepared transaction back after a minute
   - [ ] they read the old balance and carry on

   <details><summary>Answer</summary>

   Prepared transactions keep their locks indefinitely. Writers to those rows block; set a `lock_timeout` so they at least fail instead of hanging.

   </details>

3. <!-- q: exact id="dfb2fc33" answer="4" -->
   A coordinator runs two-phase commit across 2 databases and everything succeeds. How many messages does it send to the databases for the two phases (prepare and commit)?

   <details><summary>Answer</summary>

   One prepare and one commit to each: 2 × 2 = 4. A single database's transaction needs one commit.

   </details>

4. <!-- q: mcq id="f256df44" -->
   Why can't Mama Put use two-phase commit to charge a card through a payment provider's API and save the order?

   - [ ] it's too slow
   - [x] the provider's API can't prepare: it has no way to promise a charge and wait for a commit
   - [ ] PostgreSQL can't prepare an order
   - [ ] the order and the charge are in the same database

   <details><summary>Answer</summary>

   Every participant must support the prepare phase. Most outside systems only do things, they don't promise to.

   </details>

5. <!-- q: open id="ec286df4" -->
   A teammate says: "Sagas are complicated. Let's use two-phase commit between orders and payments so we can't get half an order." Give the case against it for Mama Put, and say what a saga gives up in return.

   <details><summary>Answer</summary>

   With 2PC, orders can only be placed while both services and the coordinator are up, which undoes the point of splitting payments out; every order holds row locks across a network round trip; and a coordinator crash between phases locks customers' wallets until someone fixes it by hand, as Step 4 showed. It also can't cover the card provider, which is where most payments actually go, so it doesn't even remove half-done orders. A saga avoids all that by committing each step on its own and undoing completed steps with compensations if a later one fails. What it gives up is isolation: for a moment, other readers can see an order that exists but isn't paid yet, so screens and rules must allow for "pending", and every step and compensation must be safe to retry.

   </details>

## Before moving on
<!-- bite: 2b13a8e0-3af1-4f50-9620-f39fd8555861 -->

[[backend/12-microservices/06-sagas-1/index|Sagas 1]] builds that saga: an order, a payment and the kitchen, each its own transaction, with a compensation for every step, and runs it through a payment that fails and a kitchen that has run out of jollof.

## Related
<!-- bite: 0c0b03be-d92e-4441-a8fb-01633f286b38 -->

- [[architecture/04-distributed-systems/10-distributed-transactions|Distributed Transactions]]: two-phase commit in theory, and three-phase commit.
- [[backend/05-database-internals/08-transactions-2/index|Transactions 2]]: row locks.
- [[backend/12-microservices/06-sagas-1/index|Sagas 1]]: the alternative.

## About this lesson
<!-- bite: 0877eb86-6c41-4cb7-a6fc-8356cc834358 -->

- **Level:** intermediate. Backend section 12.
- **Checked:** the lab runs against a throwaway PostgreSQL with `max_prepared_transactions = 10` and `pg` 8.23.1, with an `orders` and a `payments` database, and asserts: a ₦30 order from a ₦100 wallet commits in both, and a ₦30 order from a ₦10 wallet leaves no order and the wallet unchanged; with the coordinator stopped after both prepares, `pg_prepared_xacts` lists `order-3-orders` and `order-3-payments`, the order isn't visible, and an update to the same wallet fails on a 500 ms lock timeout, and committing both prepared transactions makes the order visible and the wallet ₦80; 100 orders take longer each with 2PC than with two plain commits. Step 7 is the learner's own and isn't in the lab.
