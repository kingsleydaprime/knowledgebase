---
id: 3b564ccb-4722-41c2-a912-7f4e5fd63968
---

# Isolation Levels 2: Write Skew, Serializable and Retrying

**Write skew is two transactions each checking a rule across several rows, each changing a different row, and together breaking the rule; Serializable catches it by refusing one of them, so your code must be ready to run it again.**

## What write skew is
<!-- bite: df9fb9b0-abad-4768-9db8-8c53ac3d2525 -->

Mama Put's kitchen has a rule: **at least one cook stays on shift** while it's open. Tonight Ada and Bayo are on. At 9 pm, both tap "go home" at the same moment. Each request checks "is anyone else on shift?", sees the other cook, and marks its own cook off. Both commit. Nobody is cooking.

Neither transaction overwrote the other: Ada's changed Ada's row, Bayo's changed Bayo's. That's why the fixes from [[backend/05-database-internals/08-transactions-2/index|Transactions 2]] don't apply, and why Repeatable Read lets it through. It's called **write skew**. This lesson makes it happen, shows Serializable refusing it, and writes the retry loop Serializable needs.

## Before you start
<!-- bite: 4081e9a7-66d6-4be1-bc9f-da81adfb707b -->

You should have finished [[backend/05-database-internals/09-isolation-levels-1/index|Isolation Levels 1]]: you know what a snapshot is and what `40001` means.

After this lesson you will be able to:

1. Recognise write skew: a check over several rows, then a write to one of them.
2. Show it happening at Repeatable Read and being refused at Serializable.
3. Write a retry loop for `40001` with a short random wait.
4. Fix write skew without Serializable, by locking the rows the check reads.

## Where we stopped
<!-- bite: ee6e99c2-d058-40d6-b071-4f0a5af133bd -->

`store/report.ts` ran the daily report at two levels. Today's table is the cooks on shift, and `store/shift.ts` has `goHome`, which checks the rule and changes one row, and `withRetry`, which runs a transaction again when Serializable refuses it.

## Think of it like this
<!-- bite: 78032411-5911-4c77-8307-48eefac559db -->

Two older sisters are minding the baby. The rule is "one of us stays in the room". Each peeks in, sees the other sister there, and slips out to play. Each was right when she looked. Both are gone now.

Serializable is a grown-up watching both of them: "You both looked at the same thing and acted on it. One of you, back in the room, and look again." The one sent back looks again, sees nobody else there, and stays.

**Where the picture stops working.** The grown-up doesn't decide who's right. PostgreSQL just picks one transaction to refuse; your code makes it run again, and on the second run it sees the true picture.

## Terms used in this lesson
<!-- bite: 89f13164-d2a2-409b-a613-a82a7ca16f21 -->

1. **Write skew**: This is two transactions that read an overlapping set of rows, each write a different row based on what it read, and together leave the data breaking a rule neither broke alone.
2. **Serializable**: This is the strictest level. The database promises the result is the same as if the transactions had run one after another, in some order, and refuses any transaction that would break that promise.
3. **Serialization failure**: This is that refusal, error code `40001`. Nothing the refused transaction did is kept.
4. **Retry with backoff**: This is running a refused transaction again after a short wait, longer each time, with some randomness so two refused transactions don't clash again in step.
5. **Predicate lock**: This is how Serializable remembers what a transaction *read* (such as "all cooks on shift"), so it can spot a later write that would have changed that answer.

## Step 1: the kitchen
<!-- bite: 0c45b71d-e11e-4671-b7eb-3ec024a0e71c -->

Create `kitchen.sql` in `store/`:

```sql
-- Tonight's cooks. The rule: at least one cook stays on shift while the kitchen is open.
CREATE TABLE cooks (name text PRIMARY KEY, on_shift boolean NOT NULL);
INSERT INTO cooks VALUES ('Ada', true), ('Bayo', true), ('Chika', false);
```

## Step 2: going home, and retrying
<!-- bite: c055e508-e716-46d1-af5e-0be1ab8827ed -->

Create `store/shift.ts`:

```ts
import pg from "pg";

export type Level = "REPEATABLE READ" | "SERIALIZABLE";

// A cook asks to go home. Allowed only if someone else is still on shift. `pause` lets a test hold the
// transaction between the check and the change, where a second request can slip in.
export async function goHome(db: pg.Client, cook: string, level: Level, pause = async () => {}): Promise<boolean> {
  await db.query(`BEGIN ISOLATION LEVEL ${level}`);
  try {
    const { rows } = await db.query("SELECT count(*)::int AS n FROM cooks WHERE on_shift AND name <> $1", [cook]);
    await pause();
    if (rows[0].n === 0) {
      await db.query("ROLLBACK");
      return false;
    }
    await db.query("UPDATE cooks SET on_shift = false WHERE name = $1", [cook]);
    await db.query("COMMIT");
    return true;
  } catch (err) {
    await db.query("ROLLBACK");
    throw err;
  }
}

// Serializable may refuse a transaction with code 40001 ("could not serialize access"). That isn't a bug:
// it means "run me again". Retry a few times, waiting a little longer and a little randomly each time.
export async function withRetry<T>(work: () => Promise<T>, tries = 5): Promise<{ result: T; attempts: number }> {
  for (let attempt = 1; ; attempt++) {
    try {
      return { result: await work(), attempts: attempt };
    } catch (err: any) {
      if (err.code !== "40001" || attempt === tries) throw err;
      await new Promise((r) => setTimeout(r, Math.random() * 20 * 2 ** attempt));
    }
  }
}
```

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py isolation-levels-2/typescript` starts a throwaway PostgreSQL, sends Ada and Bayo home at once, and checks this page still shows the same code.

## Step 2: what each piece does
<!-- bite: 093d6dfe-ac14-40ef-9060-7e0724a7614f -->

1. **`goHome`** is the check ("anyone else on shift?") and the change ("me off") in one transaction. It returns `false` if the cook must stay.
2. **`pause`** exists only for testing: the lab makes both cooks finish their check before either changes anything, so the race happens every run.
3. **`withRetry`** catches only `40001` and runs the *whole* transaction again: a fresh `BEGIN`, a fresh check. Any other error is a real error and is thrown straight away. The wait grows (40, 80, 160 ms at most) and is random, so two refused transactions don't retry in lockstep.

## Step 3: predict, then send both home
<!-- bite: e05a5bcb-7e98-442c-91cc-e81c6b019792 -->

Write `nine-pm.ts` with two clients, `ada` and `bayo`, that calls `goHome` for both at once at `REPEATABLE READ`, with a `pause` that waits until both have checked. Then print who's on shift.

Before running it, predict what each call returns and who's left.

<details><summary>What you should see</summary>

Both return `true`, and nobody is on shift. Each check saw the other cook on shift, in its own snapshot. Each updated a different row, so Repeatable Read saw no clash.

</details>

![Write skew: Ada and Bayo each check that someone else is on shift, each sees the other, and both go home](../../images/bd-write-skew.svg)

**Done when** you've made the kitchen empty and can say why no lost-update fix from Transactions 2 would have caught it.

## Step 4: the same at Serializable
<!-- bite: 6703a3fd-f85a-4847-a606-5332c17536a3 -->

Reset the table and run the same race at `SERIALIZABLE`. Predict: how many go home, and what does the other call do?

<details><summary>What you should see</summary>

One `goHome` returns `true`; the other **throws**, with error code `40001`. One cook is left on shift. Which one is refused can change from run to run.

</details>

Serializable tracked what each transaction *read* ("cooks on shift, other than me") as well as what it wrote. When Ada's write changed a row inside Bayo's read, and Bayo's write changed a row inside Ada's, it saw that no one-after-the-other order could give this result, and refused one.

**Done when** exactly one cook goes home and the other request ends with `40001`.

## Retrying is part of using Serializable
<!-- bite: b81db85b-5dd0-42ce-939c-d16004b545f6 -->

A `40001` is not a crash. It means "this ran at an unlucky moment; run it again". Wrapped in `withRetry`, the refused cook runs again from the top: a new snapshot, a new check. This time the other cook has gone, the check finds nobody else, and `goHome` returns `false`: "You're the last one, you have to stay."

The lab checks exactly that: one cook goes home on attempt 1; the other is refused once, retries on attempt 2, and stays.

![Serializable needs a retry loop: on 40001, wait a short random time and run the whole transaction again from the start](../../images/bd-retry-flow.svg)

## Rules for the retry
<!-- bite: 2d66b18f-9abf-498d-bc22-e71e22c75f76 -->


1. **Retry the whole transaction**, never just the failed statement. Its earlier reads are from a snapshot that's gone.
2. **Nothing outside the database inside it.** If the transaction sent an SMS before failing, the retry sends another. ([[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and retries]] covers this shape.)
3. **A small limit.** If it fails five times, something is badly contended: report it and look at why.

## Without Serializable: lock what the check reads
<!-- bite: 9b4302e2-e52c-4aff-91eb-7e64a29ad09f -->

If a transaction can't run at Serializable, make the check lock the rows it looks at, so the second request waits for the first:

```sql
SELECT name FROM cooks WHERE on_shift FOR UPDATE;
```

In the lab, Ada runs this, then marks herself off and commits. Bayo's same `SELECT … FOR UPDATE` waits until Ada commits, then returns only `Bayo`: he can see he's the last, and stays.

This works when the rows to lock exist. It can't lock rows that don't exist yet: "no two bookings for the same table at 8 pm" checks for bookings that aren't there, so there's nothing to lock. For those, use Serializable, or a database constraint (a unique index, or an exclusion constraint) that makes the rule impossible to break at all.

## Choosing
<!-- bite: 647243cf-ee97-4e63-b687-fb43146a6bb1 -->

1. **A rule on one row**: atomic `UPDATE … WHERE` or a `CHECK` constraint (Transactions 2).
2. **A rule across rows that a constraint can express** (unique, foreign key, no overlapping times): a constraint. The database enforces it at every level, with no retry.
3. **A rule across rows that exist**: `SELECT … FOR UPDATE` on them, at Read Committed.
4. **Anything else, or many such rules**: Serializable for those transactions, with `withRetry` around them.

## Step 5: your turn
<!-- bite: 118f5bbe-c6f6-4aef-ad2c-0c2bb9c7ff32 -->

Mama Put's rider app: a rider may hold at most **2** active deliveries. `assign(riderId, orderId)` counts the rider's active deliveries and inserts a new one if there are fewer than 2. Two orders are assigned to the same rider, who already has 1, at the same moment.

On your own: predict what happens at Read Committed, then make it safe with Serializable and `withRetry`, and prove it with the lab's `pause` trick.

<details><summary>What you should see</summary>

At Read Committed (or Repeatable Read), both counts see 1, both insert, and the rider has 3: write skew, through inserts instead of updates. `FOR UPDATE` can't help here, because the rows that matter are the new ones, which don't exist yet when the counts run. At Serializable, one insert commits and the other fails with `40001`; on retry, its count sees 2 and it refuses. The rider ends with 2.

</details>

**Done when** two assignments at once leave the rider with exactly 2 active deliveries.

## Check your understanding
<!-- bite: 8e356e08-5ce9-4545-8cc5-a2d5c8fcc9f9 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4d2b8e91" -->
   Two transactions each read "doctors on call" (2), and each takes a different doctor off call. Neither changes the same row. At Repeatable Read, what happens?

   - [ ] the second fails with 40001
   - [ ] the second waits for the first
   - [x] both commit, and no doctor is on call
   - [ ] the database keeps one doctor on call automatically

   <details><summary>Answer</summary>

   Both commit. They changed different rows, so Repeatable Read sees no clash, but together they broke the rule. That's write skew.

   </details>

2. <!-- q: mcq id="a71c3f06" -->
   At Serializable, one of two transactions fails with `40001`. What should the application do?

   - [ ] show the user a database error
   - [ ] retry only the statement that failed
   - [x] roll back and run the whole transaction again, after a short random wait
   - [ ] switch that transaction to Read Committed

   <details><summary>Answer</summary>

   Run the whole transaction again from the start, with a fresh snapshot. The failure means "unlucky timing", and the retry will usually succeed or correctly refuse.

   </details>

3. <!-- q: exact id="c0e58b27" answer="2" -->
   In the lab's retry test, Ada goes home on her first attempt. Bayo is refused once and then runs again. On which attempt does Bayo's transaction finish?

   <details><summary>Answer</summary>

   Attempt 2. On the retry, his check sees nobody else on shift, so `goHome` returns `false` and he stays.

   </details>

4. <!-- q: mcq id="68e2d4fa" -->
   The rule is "no two bookings for the same table and time". Why can't `SELECT … FOR UPDATE` on existing bookings enforce it?

   - [ ] `FOR UPDATE` only works on primary keys
   - [x] the clash is between two new bookings that don't exist yet, so there's nothing to lock
   - [ ] bookings can't be locked
   - [ ] it can, if run at Read Committed

   <details><summary>Answer</summary>

   Both transactions check for bookings that aren't there and insert new ones. Locks need existing rows. Use a unique constraint on (table, time), or Serializable.

   </details>

5. <!-- q: open id="1b97c5e3" -->
   A teammate's Serializable transaction sends the customer a "your rider is on the way" SMS, then inserts the delivery, and sometimes fails with `40001` and is retried. What goes wrong, and how would you fix it?

   <details><summary>Answer</summary>

   Each retry sends the SMS again, because the SMS isn't part of the database and isn't rolled back. Move the SMS out of the transaction: send it after a successful commit, or record "send SMS" in an outbox table inside the transaction and have a worker send it once.

   </details>

## Before moving on
<!-- bite: 20e5f7ae-733d-4781-9f3a-0391566bbb5d -->

That finishes what the database does when requests overlap. The next problems come from the code in front of it. An ORM that looks up each order's customer one at a time can turn one API request into 500 queries. [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]] counts them.

## Related
<!-- bite: e6081b7e-5e15-4370-8582-5ab71f11e993 -->

- [[databases/23-transactions-and-acid-1/index|Transactions and ACID]]: write skew and Serializable in depth.
- [[databases/26-mvcc-and-concurrency-control-1/index|MVCC and concurrency control]]: how PostgreSQL's Serializable tracks reads.
- [[backend/03-api-engineering/09-idempotency-and-retries-2/index|Idempotency and Retries 2]]: full jitter, the same random wait used here.

## About this lesson
<!-- bite: f1b2db76-3f21-499c-844e-1552ef68c94a -->

- **Level:** intermediate. Part 2 of 2 on isolation levels, in backend section 05.
- **Checked:** the lab sends Ada and Bayo home at once on two connections to a throwaway PostgreSQL 18.6 (both finish their check before either writes) and asserts: at Repeatable Read both return `true` and nobody is on shift; at Serializable one returns `true` and one is refused with `40001`, leaving one cook; with `withRetry`, one goes home on attempt 1 and the other stays after attempt 2; and at Read Committed, `SELECT … FOR UPDATE` makes Bayo wait until Ada commits and then see only himself. Lab 10 passed six runs in a row. "Predicate lock" is how PostgreSQL's documentation names what Serializable tracks; the lab doesn't inspect it. Step 5 is the learner's own and isn't in the lab.
