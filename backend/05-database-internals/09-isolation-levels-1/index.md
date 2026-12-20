---
id: 231cfb03-84ce-4ea0-9696-977d6ebbeb09
---

# Isolation Levels 1: What Each Transaction Is Allowed to See

**An isolation level decides how much of other transactions' work your transaction can see while it runs: at Read Committed each statement sees the latest committed data, at Repeatable Read the whole transaction sees one fixed snapshot.**

## What an isolation level is
<!-- bite: fff6cfd8-01e5-4896-8595-b4bf8627ed2a -->

While Mama Put's end-of-day report runs, the till keeps taking payments. The report adds up the takings, then counts the payments, then divides for the average. If a payment lands between the sum and the count, the two numbers describe different moments, and the average is true at neither.

Whether that can happen is set by the transaction's **isolation level**. PostgreSQL has three you can use. This lesson compares the two most backends need, **Read Committed** (the default) and **Repeatable Read**, on the report. [[backend/05-database-internals/10-isolation-levels-2/index|Isolation Levels 2]] covers the third, **Serializable**.

## Before you start
<!-- bite: ba4d31b6-a6d2-48f7-ab42-8d03407bfee7 -->

You should have finished [[backend/05-database-internals/08-transactions-2/index|Transactions 2]]: you've seen two transactions on two connections interfere.

After this lesson you will be able to:

1. Say what a snapshot is, and when each level takes one.
2. Show a report mixing two moments at Read Committed, and not at Repeatable Read.
3. Explain why no PostgreSQL level shows another transaction's uncommitted changes.
4. Handle the `40001` error Repeatable Read can raise on an update.

## Where we stopped
<!-- bite: 59f1cfbd-8e29-4817-a884-e3b9f9e9564a -->

`store/` has the shop and four ways to sell a plate. Today's data is simpler: a `payments` table with today's 40 payments of ₦2,500 (250,000 kobo each), and `store/report.ts`, the end-of-day report, which takes the isolation level as an argument.

## Think of it like this
<!-- bite: 982e230e-07c1-4cdf-9b6c-6d9031d49f04 -->

You're counting the money in Mama's cash box: first you add up the notes, then you count how many customers paid. While you're counting, Mama drops in another customer's money and their receipt. Your total is from before; your count is from after. Your "average per customer" is nonsense.

Read Committed is counting while the box stays open. Repeatable Read is taking a photo of the box first and counting everything from the photo.

**Where the picture stops working.** A photo of a box goes out of date and you'd have to take a new one. A database snapshot costs almost nothing: PostgreSQL keeps old versions of rows anyway, and a snapshot is just a note of which versions you're allowed to see.

## Terms used in this lesson
<!-- bite: 66c7a403-0803-4bb6-88f6-bdce4545c742 -->

1. **Isolation level**: This is the setting that decides which other transactions' changes a transaction can see, and which clashes the database refuses.
2. **Snapshot**: This is a fixed view of the database as it was at one moment: every transaction committed before it is visible, nothing after.
3. **Read Committed**: This is PostgreSQL's default level. Each statement takes a fresh snapshot when it starts.
4. **Repeatable Read**: This is the level where the whole transaction uses one snapshot, taken at its first statement.
5. **Dirty read**: This is seeing another transaction's changes before it commits. PostgreSQL never allows it.
6. **Serialization failure**: This is the database refusing a transaction because it clashed with another, with error code `40001`. The fix is to run the transaction again.

## Step 1: the till and the report
<!-- bite: dc67c4da-09b4-41b6-b72f-36747718b9cc -->

Create `till.sql` in `store/` and run it:

```sql
-- Today's payments: 40 paid orders, 250,000 kobo (₦2,500) each.
CREATE TABLE payments (order_id bigint PRIMARY KEY, kobo int NOT NULL CHECK (kobo > 0));
INSERT INTO payments SELECT i, 250000 FROM generate_series(1, 40) AS i;
```

Then create `store/report.ts`:

```ts
import pg from "pg";

export type Level = "READ COMMITTED" | "REPEATABLE READ";

// The end-of-day report: total takings, then the number of payments, then their average, in one
// transaction at the given isolation level. Between the two queries, `meanwhile` runs, standing in for
// a customer paying on another connection at that very moment.
export async function dailyReport(db: pg.Client, level: Level, meanwhile: () => Promise<void>) {
  await db.query(`BEGIN ISOLATION LEVEL ${level}`);
  try {
    const total = Number((await db.query("SELECT sum(kobo) AS k FROM payments")).rows[0].k);
    await meanwhile();
    const count = Number((await db.query("SELECT count(*) AS n FROM payments")).rows[0].n);
    await db.query("COMMIT");
    return { total, count, average: total / count };
  } catch (err) {
    await db.query("ROLLBACK");
    throw err;
  }
}
```

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py isolation-levels-1/typescript` starts a throwaway PostgreSQL, runs both levels, and checks this page still shows the same code.

## Step 2: predict, then run at Read Committed
<!-- bite: 2f0e977c-9e27-44c2-b9e9-fae0588be2ea -->

Write `close.ts` with two clients, `report` and `till`. Call `dailyReport(report, "READ COMMITTED", meanwhile)`, where `meanwhile` makes `till` insert a ₦50,000 party order (5,000,000 kobo), committed at once.

Before running it, write down the total, count and average the report will print.

<details><summary>What you should see</summary>

`{ total: 10000000, count: 41, average: 243902.4... }`. The sum ran before the party order and saw 40 payments (10,000,000 kobo). The count ran after and saw 41. The average, 243,902 kobo, is wrong at both moments: before the party it was 250,000; after, it's 365,854.

</details>

![Read Committed: the report's sum and count each see what was committed when they ran, so a payment in between makes the average wrong](../../images/bd-read-committed.svg)

**Done when** you've printed the mixed-up report and can say which query saw the party order.

## Why Read Committed does that
<!-- bite: d62f8c04-da49-431b-ac99-bd73a6c0279d -->

At Read Committed, **each statement** takes its own snapshot when it starts. The sum's snapshot was taken before the till committed; the count's after. Each statement on its own is correct. Together they aren't, because nothing promised they'd see the same moment.

For most requests that's fine: a request that reads one order and updates it doesn't care what happened a millisecond earlier elsewhere. It matters when one transaction reads **several times and combines the answers**: reports, totals checked against details, exports, "read the balance, then read the history".

## Step 3: the same report at Repeatable Read
<!-- bite: 47cfc9cc-1061-4c51-ab7d-8762e949f829 -->

Reset `till.sql`, then call `dailyReport(report, "REPEATABLE READ", meanwhile)` with the same party order. Predict the three numbers, and how many payments are in the table afterwards.

<details><summary>What you should see</summary>

`{ total: 10000000, count: 40, average: 250000 }`, and the table holds **41** payments. The party order was saved; the report just didn't see it, because both of its queries used the snapshot taken at its first query. Tomorrow's report will include it.

</details>

**Done when** the report's numbers agree with each other, and a separate `SELECT count(*)` shows 41.

## No level shows uncommitted work
<!-- bite: 3f053725-b849-4c54-ab95-858420295503 -->

The SQL standard has a fourth level, **Read Uncommitted**, which may show other transactions' changes before they commit. PostgreSQL accepts the name but treats it as Read Committed. In the lab, `till` inserts a payment inside an open transaction, and the report, at Read Uncommitted, still counts 40.

So in PostgreSQL you never see work that might be rolled back. The levels differ only in **which committed work** you see, and in which clashes they refuse.

![PostgreSQL's three isolation levels and what each still lets through; none ever shows uncommitted changes](../../images/bd-levels-ladder.svg)

## Repeatable Read can refuse an update
<!-- bite: fb1a719a-299a-4773-8c11-d6b6b0fa890e -->

A snapshot raises a question: what if your transaction wants to **change** a row that someone else changed after your snapshot? Your snapshot shows the old value; updating it would silently throw away their change (the lost update from [[backend/05-database-internals/08-transactions-2/index|Transactions 2]]).

Repeatable Read refuses. In the lab, the report reads the payments (snapshot taken), the till updates payment 1 and commits, and then the report tries `UPDATE payments SET kobo = kobo + 1 WHERE order_id = 1`. PostgreSQL answers with error **`40001`**, "could not serialize access due to concurrent update". Your code must roll back and run the whole transaction again, from a fresh snapshot.

So at Repeatable Read, plain read-modify-write can't lose updates, but your code needs a retry for `40001`. [[backend/05-database-internals/10-isolation-levels-2/index|Isolation Levels 2]] writes that retry.

## Choosing a level per transaction
<!-- bite: bf5e76da-3e0f-4d90-a6ab-a6f6a66c9873 -->

1. **Leave the default, Read Committed,** for ordinary requests: read one thing, change one thing. Protect read-modify-write with the fixes from Transactions 2.
2. **Use Repeatable Read for reports and exports** that read several times and must add up, and for read-only work that needs a consistent picture. Read-only transactions never get `40001`.
3. **Set it per transaction**, with `BEGIN ISOLATION LEVEL REPEATABLE READ`, not for the whole database. Most ORMs take it as an option on their transaction function.

## Step 4: your turn
<!-- bite: e050c291-71a9-4191-a39d-0993120b87a6 -->

Mama Put's monthly export writes two files from one transaction: `orders.csv` (every order) and `totals.csv` (a count and sum per dish). The accountant complains the files sometimes disagree. On your own, explain why, then fix it and prove it: in the lab's style, insert a payment between the two queries and show both files agree.

<details><summary>What you should see</summary>

The export runs at Read Committed, so the orders query and the totals query each take their own snapshot, and orders placed between them appear in one file but not the other. Run the export as one transaction at `REPEATABLE READ` (`BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY`): both queries use the first snapshot, so the files always agree, and as a read-only transaction it never fails with `40001`.

</details>

**Done when** an insert between the two queries leaves the two files agreeing.

## Check your understanding
<!-- bite: 63737953-c5c4-4119-aba3-9c1bd9fe0c81 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3c9e71f2" -->
   At Read Committed, a transaction runs `SELECT count(*) FROM orders` twice. Between them, another transaction inserts 3 orders and commits. What does the second count show?

   - [ ] the same as the first
   - [x] 3 more than the first
   - [ ] an error
   - [ ] 3 fewer than the first

   <details><summary>Answer</summary>

   3 more. At Read Committed each statement takes a fresh snapshot, so the second count sees the newly committed orders.

   </details>

2. <!-- q: mcq id="b5a08d3e" -->
   The same two counts, but the transaction started with `BEGIN ISOLATION LEVEL REPEATABLE READ`. What does the second count show?

   - [x] the same as the first
   - [ ] 3 more than the first
   - [ ] an error, because the table changed
   - [ ] zero

   <details><summary>Answer</summary>

   The same. The whole transaction uses the snapshot taken at its first statement, so orders committed afterwards are invisible to it.

   </details>

3. <!-- q: mcq id="7f1d4a60" -->
   Transaction A inserts a payment and hasn't committed. Transaction B runs at `READ UNCOMMITTED` and counts payments. Does B count A's payment?

   - [ ] yes, that's what Read Uncommitted means
   - [x] no: PostgreSQL treats Read Uncommitted as Read Committed and never shows uncommitted rows
   - [ ] only if A commits within 1 second
   - [ ] B fails with 40001

   <details><summary>Answer</summary>

   No. PostgreSQL never allows dirty reads; Read Uncommitted behaves exactly like Read Committed.

   </details>

4. <!-- q: exact id="9a2c6e05" answer="40001" -->
   At Repeatable Read, your transaction updates a row that another transaction changed and committed after your snapshot was taken. What error code does PostgreSQL return?

   <details><summary>Answer</summary>

   `40001`, a serialization failure ("could not serialize access due to concurrent update"). Roll back and run the whole transaction again.

   </details>

5. <!-- q: open id="e6b39f14" -->
   A teammate wants to set the whole database to Repeatable Read "to be safe". What would you say?

   <details><summary>Answer</summary>

   It changes every transaction, including the ordinary ones that are fine at Read Committed, and any of them that updates a row changed since its snapshot will now fail with `40001`. Every write path would then need a retry loop. It's better to use Repeatable Read where it's needed (reports and exports, which can also be marked read-only so they never fail) and fix read-modify-write races with atomic updates, locks or version checks.

   </details>

## Before moving on
<!-- bite: 17261b11-2ebf-448d-a00f-c9d8d000271d -->

Repeatable Read gave the report one consistent snapshot and stopped lost updates on a single row. But it has a gap. Two cooks, Ada and Bayo, are on shift, and the rule is that one must stay. Each checks "is someone else on shift?", sees the other, and goes home. Different rows were changed, so nothing clashed, and nobody is cooking. [[backend/05-database-internals/10-isolation-levels-2/index|Isolation Levels 2]] makes that happen, and fixes it with Serializable.

## Related
<!-- bite: 7da7370f-5b88-4417-84af-b8cd100c1b8c -->

- [[databases/23-transactions-and-acid-1/index|Transactions and ACID]]: the anomalies and the four standard levels, in depth.
- [[databases/26-mvcc-and-concurrency-control-1/index|MVCC and concurrency control]]: how PostgreSQL keeps old row versions so a snapshot is cheap.

## About this lesson
<!-- bite: 9fa831dd-17dc-4171-9517-5483d76255fe -->

- **Level:** intermediate. Part 1 of 2 on isolation levels, in backend section 05.
- **Checked:** the lab runs the report on two connections to a throwaway PostgreSQL 18.6 and asserts, with a 5,000,000-kobo payment committed between the queries: 10,000,000, 41 and 243,902 (rounded) at Read Committed; 10,000,000, 40 and 250,000 at Repeatable Read, with 41 rows saved; a count of 40 at Read Uncommitted while another transaction holds an uncommitted insert; and `40001` with "could not serialize access due to concurrent update" when a Repeatable Read transaction updates a row changed after its snapshot. 365,854 is 15,000,000 ÷ 41, worked out, not run. Step 4 is the learner's own and isn't in the lab.
