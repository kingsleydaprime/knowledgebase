---
id: 3e09c93c-3147-4187-a3c8-60f740b2e973
---

# Transactions 2: Two Requests, One Row

**When two requests read the same row, decide in code, and write it back, the second write can quietly undo the first; the fix is to make the check and the change one step, lock the row, or check that nobody changed it.**

## What a lost update is
<!-- bite: d0dff2b3-25e8-4989-9e0c-5ecdde9f06c8 -->

It's closing time. The jollof pot has **one** plate left. Two customers tap "order" at the same moment. Each request reads the pot: 1 plate. Each decides "there's enough", writes 0, takes the payment, and commits. The pot says 0, and two people have paid for one plate.

That's a **lost update**: one request's change is overwritten by another that was based on the same old value. Both were in transactions. Transactions keep each request's writes together; on their own they don't stop two requests from deciding on the same stale reading. This lesson makes the race happen every time, then fixes it three ways.

## Before you start
<!-- bite: 732bf123-b51d-4cb3-94eb-90c4950fc951 -->

You should have finished [[backend/05-database-internals/07-transactions-1/index|Transactions 1]]: `store/` has `shop.sql` and `withTransaction`.

After this lesson you will be able to:

1. Reproduce a lost update with two connections, step by step.
2. Fix it with one atomic `UPDATE … WHERE`.
3. Fix it with `SELECT … FOR UPDATE`, and say what the second request does meanwhile.
4. Fix it with a version column, and say when that's the better choice.

## Where we stopped
<!-- bite: eeb8ff9c-5c4a-4d9f-be91-5b4d339debdc -->

`store/tx.ts` places orders inside a transaction. Today `store/sell.ts` gets four ways to sell one plate, and the tests play two requests against each other on two connections, `a` and `b`, stepping them in a fixed order so the race happens every run instead of once a month.

## Think of it like this
<!-- bite: 29c3279c-745c-4916-b558-ab4b2cd1e44d -->

You and your cousin both see one puff-puff left on the plate. You each think, "I'll have it," and you each tell Mama, "Take it off the list, I've had the last one." Mama writes "0 left" twice. But only one of you can eat it.

The fixes are the household rules: "Whoever picks up the plate first holds it until they've eaten" (a lock), or "Grab it in one go: if the plate's empty when your hand gets there, you get nothing" (an atomic step), or "Before you tell Mama, check the plate is still how you saw it" (a version check).

**Where the picture stops working.** At home you'd notice the empty plate. Two requests on two servers can't see each other at all; only the database sees both.

## Terms used in this lesson
<!-- bite: 6b5ec45b-75b7-40c5-bf70-deecfca3c568 -->

1. **Race condition**: This is a bug that happens only when two things run at overlapping times, in an unlucky order.
2. **Lost update**: This is one transaction's write overwriting another's, because both started from the same old value.
3. **Read-modify-write**: This is reading a value, working out a new one in code, and writing it back. It's the shape that loses updates.
4. **Atomic**: This means done as one indivisible step that nobody can see half of or get in the middle of.
5. **Row lock**: This is a mark on a row that makes other transactions wanting to change (or lock) it wait until the holder commits or rolls back.
6. **Optimistic concurrency**: This is not locking at all, but checking at write time that the row hasn't changed since you read it, usually with a version number.

## Step 1: one plate left
<!-- bite: 281bc955-af16-425d-8449-390d954d9851 -->

Change the last line of `shop.sql` to leave one plate of jollof, and give `stock` a version column for the third fix:

```sql
CREATE TABLE stock (dish text PRIMARY KEY, portions int NOT NULL CHECK (portions >= 0), version int NOT NULL DEFAULT 1);
INSERT INTO stock VALUES ('jollof', 1), ('suya', 4);
```

## Step 2: four ways to sell a plate
<!-- bite: af747fb2-bbcb-4431-a594-0136fd7a9c2f -->

Create `store/sell.ts`:

```ts
import pg from "pg";

// Four ways to sell one plate. Each runs inside a transaction the caller has started on `db`,
// and returns true if a plate was sold.

// 1. Read, decide in code, write back. Two requests at once can both read 1 and both sell.
export async function sellReadThenWrite(db: pg.ClientBase, dish: string): Promise<boolean> {
  const { rows } = await db.query("SELECT portions FROM stock WHERE dish = $1", [dish]);
  if (rows[0].portions < 1) return false;
  await db.query("UPDATE stock SET portions = $2 WHERE dish = $1", [dish, rows[0].portions - 1]);
  return true;
}

// 2. One atomic statement: the check and the change happen together, on the row as it is now.
export async function sellAtomic(db: pg.ClientBase, dish: string): Promise<boolean> {
  const { rowCount } = await db.query(
    "UPDATE stock SET portions = portions - 1 WHERE dish = $1 AND portions >= 1", [dish]);
  return rowCount === 1;
}

// 3. Lock the row while reading it: a second request waits here until the first commits.
export async function sellLocked(db: pg.ClientBase, dish: string): Promise<boolean> {
  const { rows } = await db.query("SELECT portions FROM stock WHERE dish = $1 FOR UPDATE", [dish]);
  if (rows[0].portions < 1) return false;
  await db.query("UPDATE stock SET portions = portions - 1 WHERE dish = $1", [dish]);
  return true;
}

// 4. Optimistic: remember the version you read; the write only counts if nobody changed it since.
export async function readStock(db: pg.ClientBase, dish: string): Promise<{ portions: number; version: number }> {
  const { rows } = await db.query("SELECT portions, version FROM stock WHERE dish = $1", [dish]);
  return rows[0];
}

export async function sellIfUnchanged(db: pg.ClientBase, dish: string, seen: { portions: number; version: number }) {
  if (seen.portions < 1) return "sold out";
  const { rowCount } = await db.query(
    "UPDATE stock SET portions = portions - 1, version = version + 1 WHERE dish = $1 AND version = $2",
    [dish, seen.version]);
  return rowCount === 1 ? "sold" : "changed: read again and retry";
}
```

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py transactions-2/typescript` starts a throwaway PostgreSQL, plays each race, and checks this page still shows the same code.

## Step 3: make the race happen
<!-- bite: 13c517ed-11bc-4e26-9385-9b4748440a9b -->

Write `race.ts` with two `pg.Client`s, `a` and `b`. In this exact order: `BEGIN` on both; `a` reads the jollof portions; `b` reads them; `a` writes `portions = 0` and commits; `b` writes `portions = 0` and commits.

Before running it, write down what `a` and `b` each read, and how many plates were sold.

<details><summary>What you should see</summary>

Both read **1**. Both write 0. Both commit. The pot shows 0, and **two** plates were sold: in the real API, both requests would go on to take payment. No error anywhere.

</details>

## Two plates from one
<!-- bite: 6738bc05-c4c3-418e-ae52-6acd5a5ae690 -->

![Two requests read 1 plate left, both decide to sell, both write 0: two plates sold from one](../../images/bd-lost-update.svg)

The lab does the same through `sellReadThenWrite`: both calls return `true`. PostgreSQL even made `b`'s `UPDATE` wait until `a` committed, because `a` held the row. But `b` had already decided, from its stale reading, what to write, and it wrote it.

**Done when** your script shows two sales from one plate.

## Fix 1: one atomic UPDATE
<!-- bite: 89bde2c3-8053-48e1-b7ee-4ce7bc69078b -->

Put the check inside the write:

```sql
UPDATE stock SET portions = portions - 1 WHERE dish = 'jollof' AND portions >= 1;
```

Now the database does both on the row as it is at that moment. In the lab, `a` runs it and gets 1 row changed. `b` runs the same statement while `a`'s transaction is still open: `b` **waits** (the lab checks `pg_stat_activity` and sees it waiting for a lock). When `a` commits, PostgreSQL re-checks `b`'s `WHERE` against the new row: `portions >= 1` is now false, so `b` changes **0 rows**. `rowCount` tells your code "sold out".

This is the first fix to reach for. It needs no extra locking code, holds the lock for one statement, and works for any change you can write as one statement: counters, balances, stock.

## Fix 2: lock the row when you read it
<!-- bite: 57574b66-4dd5-4e36-81aa-a24dc02d29fb -->

Sometimes the decision needs more than one statement can hold: check the stock, check the customer's allowance, work out a discount. Then lock the row at the read:

```sql
SELECT portions FROM stock WHERE dish = 'jollof' FOR UPDATE;
```

`FOR UPDATE` takes the row lock now, at the read, instead of at the write. In the lab, `a` reads and locks; `b`'s read **waits** right there. When `a` commits, `b`'s read returns the new value, **0**, and `sellLocked` answers `false`. `b` never decides anything from a stale value.

The cost is waiting: every request for that row queues behind the one holding it, for as long as its transaction lasts. Keep these transactions short, and always lock rows in the same order (say, by id) so two requests can't each hold one row and wait for the other's: a **deadlock**, which PostgreSQL detects and breaks by failing one of them.

## Three fixes, side by side
<!-- bite: 8d0fc044-afb8-4027-82a9-6448752bb2c9 -->

![Three ways to stop the lost update: one atomic statement, a row lock taken at the read, or a version check at the write](../../images/bd-three-fixes.svg)

The first two make the second request wait; the third lets it go ahead and notice afterwards.

## Fix 3: a version number
<!-- bite: 7407707b-137c-4693-9e3f-170d8365ab36 -->

The third fix takes no lock while you decide. Read the row with its `version`; when you write, add `AND version = <the one you read>` and bump it. In the lab, `a` and `b` both read version 1. `a`'s write matches and makes it version 2. `b`'s write matches **nothing**: "changed: read again and retry". `b` reads again, sees 0 portions, and answers "sold out".

This suits changes where a person reads, thinks and then saves, such as editing a menu item in an admin screen: you can't hold a database lock while someone has lunch with the edit form open. ORMs often have it built in (`@Version` in JPA, `version` columns in many others). The client must be ready to re-read and retry, or to tell the user "someone else changed this".

## Which fix to choose
<!-- bite: 88c5558b-1eb1-431b-9cd8-bed550aba34f -->

1. **The change fits one statement**: atomic `UPDATE … WHERE … RETURNING`. Use this whenever you can.
2. **The decision needs several reads, all within one short request**: `SELECT … FOR UPDATE` on the rows you'll change, in a consistent order.
3. **The read and the write are far apart in time** (a form, a long job, a client that sends back what it saw): a version column, and a retry or a "changed by someone else" message.

All three make the database the referee. Checking in your Node code alone can never work, because two servers each check their own reading.

## Step 4: your turn
<!-- bite: 372607b1-9e97-4610-aa5c-a6a0b62de9df -->

Mama Put's wallet: customers top up and pay from a balance, in `wallets (customer_id, kobo)`. Write `pay(db, customerId, kobo)` that takes money only if the balance covers it, so that two payments arriving together can never take the balance below zero. Choose the fix and justify it. Then test it with two clients the way the lab does: balance 5,000, two payments of 4,000 at once.

<details><summary>What you should see</summary>

The atomic update fits in one statement: `UPDATE wallets SET kobo = kobo - $2 WHERE customer_id = $1 AND kobo >= $2`, and `rowCount === 1` means paid. With two payments of 4,000 against 5,000, the first changes 1 row (balance 1,000); the second waits, re-checks `kobo >= 4000` on the new balance, changes 0 rows, and is refused. A `CHECK (kobo >= 0)` on the column is a good second line of defence.

</details>

**Done when** two simultaneous payments of 4,000 from 5,000 give exactly one success, and the balance ends at 1,000.

## Check your understanding
<!-- bite: 4ece6f78-a8ea-4e59-8ff2-6ac521ade17d -->

Try each one before you open the answer.

1. <!-- q: mcq id="8a5c2e01" -->
   Two requests each run, in a transaction, `SELECT seats FROM trips WHERE id = 3` (both get 1), then `UPDATE trips SET seats = 0 WHERE id = 3`, then commit. How many seats were sold?

   - [ ] 0
   - [ ] 1
   - [x] 2
   - [ ] the second request fails with an error

   <details><summary>Answer</summary>

   2. Both read 1 before either wrote, and both wrote 0 from that stale reading. That's a lost update, and at PostgreSQL's default level no error is raised.

   </details>

2. <!-- q: mcq id="d47f9b36" -->
   Request A runs `UPDATE stock SET portions = portions - 1 WHERE dish = 'suya' AND portions >= 1` in an open transaction, leaving 0. Request B runs the same statement before A commits. What happens to B?

   - [ ] it changes the row to -1
   - [ ] it fails at once with an error
   - [x] it waits until A commits, re-checks the WHERE on the new row, and changes 0 rows
   - [ ] it changes the row from the value it read before A started

   <details><summary>Answer</summary>

   It waits for A's row lock. After A commits, PostgreSQL re-evaluates B's condition on the updated row: `portions >= 1` is false, so B changes nothing, and its row count tells the code the dish is sold out.

   </details>

3. <!-- q: exact id="e1c08a74" answer="0" -->
   With a version column, A and B both read `version = 4`. A runs `UPDATE … SET version = 5 … WHERE id = 1 AND version = 4` and commits. Then B runs the same statement. How many rows does B change?

   <details><summary>Answer</summary>

   0. The row's version is now 5, so B's `version = 4` matches nothing. B must re-read and retry, or report a conflict.

   </details>

4. <!-- q: mcq id="2b96d4f8" -->
   An admin screen loads a menu item, the manager edits the price for a few minutes, then saves. Which fix suits it best?

   - [ ] `SELECT … FOR UPDATE` when the screen loads, released when they save
   - [x] a version column checked when they save
   - [ ] an atomic `UPDATE` with no checks
   - [ ] no fix is needed for admin screens

   <details><summary>Answer</summary>

   A version column. Holding a row lock for minutes while a person edits would block every other request for that row. The version check takes no lock and catches the case where someone else saved first.

   </details>

5. <!-- q: open id="7c3e05a9" -->
   A teammate adds `if (stock.portions < plates) throw new Error("sold out")` in the Node service before the `UPDATE`, and says the race is fixed. Is it? Explain.

   <details><summary>Answer</summary>

   No. The check runs on a value each request read separately, and two requests (or two servers) can both read enough stock, both pass the check, and both write. The check must happen in the database at the moment of the write: an atomic `UPDATE … WHERE portions >= $1`, a row locked with `FOR UPDATE` before reading, or a version check on the write.

   </details>

## Before moving on
<!-- bite: 15f9edcb-cfeb-447f-bd38-0c1a197e195c -->

Every fix here was about two transactions changing **the same row**. Some problems involve different rows: a report that reads payments while new ones arrive, or two cooks each checking that the other is still on shift before going home. Whether those go wrong depends on the transaction's **isolation level**: what it's allowed to see of other transactions' work. [[backend/05-database-internals/09-isolation-levels-1/index|Isolation Levels 1]] compares the two levels most backends use.

## Related
<!-- bite: ab143ef3-0ab2-4536-9af8-2479a1d8668d -->

- [[databases/23-transactions-and-acid-1/index|Transactions and ACID]]: the lost update and four ways to fix it, in depth.
- [[databases/26-mvcc-and-concurrency-control-1/index|MVCC and concurrency control]]: locks and deadlocks inside PostgreSQL.
- [[backend/03-api-engineering/07-rate-limiting-2/index|Rate Limiting 2]]: the same read-then-write race in a token bucket, fixed with one atomic step.

## About this lesson
<!-- bite: a17ca634-f1f5-46ff-888c-a7588a2acc44 -->

- **Level:** intermediate. Part 2 of 2 on transactions, in backend section 05.
- **Checked:** the lab plays each race on two connections to a throwaway PostgreSQL 18.6, in a fixed order, and asserts: both read 1 and both sell with read-then-write (pot at 0); with the atomic `UPDATE`, B shows as waiting for a lock in `pg_stat_activity` and then changes 0 rows; with `FOR UPDATE`, B waits at the read and then sees 0; with a version column, B's write reports "changed" and a re-read says "sold out". Deadlock detection is described from PostgreSQL's documentation, not measured here. Step 4's wallet is the learner's own and isn't in the lab.
