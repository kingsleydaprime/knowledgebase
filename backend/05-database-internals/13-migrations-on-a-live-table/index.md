---
id: c3145d54-3ad4-4ee9-a44c-e6c18065627c
---

# Migrations on a Live Table: Changing the Schema While Orders Keep Coming

**A migration is a change to the database's structure, and on a live table the danger isn't the change itself but the lock it waits for, which can line up every request behind it.**

## What a migration on a live table is
<!-- bite: 5303d882-5a87-414f-9344-a24fc284caca -->

Mama Put wants to store phone numbers in international form (`+2348000000042`) beside the local ones. On your laptop that's one line: `ALTER TABLE orders ADD COLUMN …`. On the live database, orders arrive every few seconds, a report has been running for a minute, and the app is reading `orders` constantly. The `ALTER` needs the table to itself for a moment, and how it gets that moment decides whether the site keeps working.

This lesson measures four things on a real PostgreSQL: which changes are instant and which rewrite the whole table, how a waiting `ALTER` blocks even simple reads, how `lock_timeout` prevents that, and why indexes on live tables are built `CONCURRENTLY`. Then it changes a column the safe way: expand, migrate, contract.

## Before you start
<!-- bite: c0eababd-c906-47b3-bbfb-64958ce9b0e2 -->

You should have finished [[backend/05-database-internals/12-the-connection-pool/index|The Connection Pool]].

After this lesson you will be able to:

1. Tell a schema change that only edits the catalogue from one that rewrites the table.
2. Explain the lock queue: how an `ALTER` waiting behind a long query blocks everything after it.
3. Run migrations with `lock_timeout`, and build indexes with `CREATE INDEX CONCURRENTLY`.
4. Change a column in expand, migrate, contract steps, with the backfill in small batches.

## Where we stopped
<!-- bite: 0eb0008f-75a6-4ec4-86a3-5d3e084b606b -->

`store/` has looked at every part of the database a backend touches. The last piece is changing its shape while it's in use. Today we go back to the 100,000 orders from `seed.sql`, and `store/migrate.ts` gets two tools: `safely`, which runs a schema change with a lock timeout, and `backfill`, which fills a new column in batches.

## Think of it like this
<!-- bite: 70d031fc-7eef-4512-a9cc-f124cc377bbc -->

The family is eating at one long table, and you want to add a leaf to make it longer. You can't do it while plates are on it, so you wait until everyone puts their spoons down. While you stand there waiting, holding the table leaf, nobody is allowed to start eating again, because you're about to lift the table. If your uncle is taking a very slow second helping, the whole family sits hungry behind you.

The fix: wait only a moment. If the table isn't clear, put the leaf down, let everyone eat, and try again later.

**Where the picture stops working.** In a house, people would tell you to stop. A database doesn't: the requests just wait silently, the pool fills, and the site looks down.

## Terms used in this lesson
<!-- bite: 883407b9-e04b-4a6a-9540-b297801fdf78 -->

1. **Migration**: This is a versioned change to the schema (a table, a column, an index), kept in files beside the code and run in order.
2. **Table lock**: This is a claim on a whole table, in one of several modes. Reads take a weak one; most `ALTER TABLE`s take the strongest, which conflicts with everything, reads included.
3. **Lock queue**: This is the line of transactions waiting for locks on a table. A request waits behind anything ahead of it that conflicts, even something that is itself waiting.
4. **`lock_timeout`**: This is a setting that makes a statement give up if it can't get its lock within the time given.
5. **Table rewrite**: This is a change that makes PostgreSQL copy every row into a new file, holding the strongest lock all the while.
6. **Expand, migrate, contract**: This is changing a column in steps: add the new one, move the data and the code over, then remove the old one, so old and new code both work at every step.

## Step 1: two tools
<!-- bite: 9ffda217-f14e-4c14-bb84-0c69f22470a4 -->

Create `store/migrate.ts`:

```ts
import pg from "pg";

// Run one schema change, but give up after `ms` milliseconds if it can't get its lock, instead of
// queueing in front of every other query on the table. Retry it later, when the table is quieter.
export async function safely(db: pg.ClientBase, ddl: string, ms = 2000): Promise<"done" | "gave up"> {
  await db.query("BEGIN");
  try {
    await db.query(`SET LOCAL lock_timeout = '${ms}ms'`);
    await db.query(ddl);
    await db.query("COMMIT");
    return "done";
  } catch (err: any) {
    await db.query("ROLLBACK");
    if (err.code === "55P03") return "gave up"; // lock_not_available
    throw err;
  }
}

// Fill a new column in small batches, each its own short transaction, so no batch holds row locks for long.
export async function backfill(db: pg.ClientBase, batch = 1000): Promise<number> {
  let batches = 0;
  for (;;) {
    const { rowCount } = await db.query(
      `UPDATE orders SET phone_e164 = '+234' || substr(phone, 2)
       WHERE id IN (SELECT id FROM orders WHERE phone_e164 IS NULL ORDER BY id LIMIT $1)`, [batch]);
    if (rowCount === 0) return batches;
    batches++;
  }
}
```

`SET LOCAL` applies only inside this transaction, so the timeout doesn't leak onto the pooled connection. `55P03` is PostgreSQL's code for "couldn't get the lock in time". `ddl` is pasted into the SQL, so it must be your migration's own text, never user input.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py migrations-on-a-live-table/typescript` starts a throwaway PostgreSQL, plays a report, a migration and a customer on three connections, and checks this page still shows the same code.

## Instant changes and rewrites
<!-- bite: 5272e0ba-3456-4106-b145-238119f420bf -->

PostgreSQL stores each table in a file; `pg_relation_filenode('orders')` names it. The lab looks at that name before and after a change.

1. **`ALTER TABLE orders ADD COLUMN channel text NOT NULL DEFAULT 'app'`**: same file. Since PostgreSQL 11, a new column with a fixed default is recorded only in the catalogue, and old rows report the default when read. Instant, even on 100 million rows.
2. **`ALTER TABLE orders ALTER COLUMN dish TYPE varchar(40)`**: a new file. Every row was copied, with the table locked against reads and writes the whole time. On a big table, that's minutes of downtime.

Changes that usually rewrite: changing a column's type (some widenings, such as `varchar(20)` to `varchar(40)`, don't), and adding a column whose default is different for every row (such as `DEFAULT gen_random_uuid()`). Check before you run, and on a copy of production data, not your laptop's 100 rows.

## Step 2: predict the lock queue
<!-- bite: b4d021eb-06d1-4c34-8ae5-09b76d7ccbc3 -->

This is the one that surprises everyone. Three connections:

1. **`app`**: a report runs `BEGIN; SELECT count(*) FROM orders;` and stays open, as a slow report would.
2. **`ops`**: the migration runs `ALTER TABLE orders ADD COLUMN note text`. Instant, normally.
3. **`web`**: a customer request runs `SELECT dish FROM orders WHERE id = 7`, a 1 ms read.

Before running it, predict: does `web`'s read wait? It doesn't conflict with the report at all.

<details><summary>What you should see</summary>

The `ALTER` waits for the report (it needs the table to itself). And `web`'s read **waits too**: `pg_stat_activity` shows it waiting for a lock. Nothing moves until the report commits; then the `ALTER` runs, then the read.

</details>

**Done when** you've seen `web`'s read waiting with no lock conflict of its own.

## Why the read waited
<!-- bite: 4137841b-7ef2-4e41-9106-47ae3338b99c -->

![The lock queue: an ALTER waiting behind a long report blocks every query that arrives after it; a lock timeout makes it give up instead](../../images/bd-lock-queue.svg)

The read would happily share the table with the report. But it arrived after the `ALTER`, which is waiting for the strongest lock, and PostgreSQL won't let newer requests jump ahead of a waiting one. So an instant `ALTER` stuck behind one slow query stops **every** query on the table. In production, the pool fills with waiting requests in seconds.

## Step 3: give up quickly instead
<!-- bite: 9000eaf8-ad8e-4aca-8a14-7291ee20d9ba -->

Do the same, but run the migration through `safely(ops, "ALTER TABLE orders ADD COLUMN note2 text", 300)`. Predict: how long does `web`'s read wait now, and what does `safely` return?

<details><summary>What you should see</summary>

`safely` returns `"gave up"` after 300 ms. `web`'s read waited only until then, not until the report ended. Run `safely` again once the report has committed, and it returns `"done"`.

</details>

So every migration on a live table should run with a short `lock_timeout` (a few seconds at most) and be retried if it gives up. A failed migration you rerun in a minute is far better than a site that stopped.

**Done when** the read finishes within the timeout and the retried migration succeeds.

## Indexes: CONCURRENTLY
<!-- bite: 53083d77-3ad5-44e3-92f6-3fe4fabc5055 -->

`CREATE INDEX` reads the whole table to build the index, and blocks every `INSERT`, `UPDATE` and `DELETE` on it until it finishes. In the lab, an `INSERT` waits behind an index build that hasn't committed. On a big table that's minutes of no new orders.

`CREATE INDEX CONCURRENTLY` builds the index without blocking writes. It takes longer, reads the table twice, and has two rules:

1. **It can't run inside a transaction.** The lab gets `CREATE INDEX CONCURRENTLY cannot run inside a transaction block`. Many migration tools wrap each migration in a transaction by default; you have to turn that off for this one.
2. **If it fails halfway, it leaves an invalid index** behind. Check `pg_index.indisvalid`; drop the invalid index and try again.

## Expand, migrate, contract
<!-- bite: 71f5ee01-5fd7-435a-87f0-028801d87c9f -->

Some changes can't be made in one step without breaking the code that's running: renaming a column, changing its meaning, splitting it in two. Old code still reads the old column for as long as it's deployed. So change it in steps, each one safe with both the old and the new code:

![Expand, migrate, contract: change a column in steps so the running code and the schema always agree](../../images/bd-expand-contract.svg)

## The five steps
<!-- bite: 5ee344dc-9abb-4542-afcc-6b67cbf0ef6a -->

1. **Expand**: add `phone_e164`, nullable. Old code ignores it.
2. **Write both**: deploy code that writes `phone` and `phone_e164` on every new order.
3. **Backfill**: fill the old rows in small batches. The lab's `backfill` does 100,001 orders in **101 batches** of up to 1,000, each its own short transaction, so no batch holds row locks long enough to block orders.
4. **Read the new one**: deploy code that reads `phone_e164`; then `SET NOT NULL` (on a big table, add a `CHECK … NOT VALID` constraint and `VALIDATE` it first, so the check doesn't lock the table).
5. **Contract**: stop writing `phone`, then drop it, in a later release.

Each step is its own deploy, and each can be rolled back on its own. That's slower than one `ALTER`, and it's how you change a table nobody can stop using.

## Step 4: your turn
<!-- bite: ed06a396-b56d-4753-8028-63908667acfc -->

Mama Put wants to rename `orders.dish` to `orders.menu_item`. On your own, write the steps as a numbered list of migrations and deploys, in expand-migrate-contract order, and say which steps need `lock_timeout`. Then run steps 1 and 3 on the lab's data with `safely` and `backfill` (change its `UPDATE` to copy `dish` into `menu_item`).

<details><summary>What you should see</summary>

1. Migration: `ADD COLUMN menu_item text` (with `lock_timeout`). 2. Deploy: write both columns. 3. Backfill in batches. 4. Deploy: read `menu_item`. 5. Migration: `SET NOT NULL` on `menu_item` (with `lock_timeout`, after a validated `CHECK` on a big table). 6. Deploy: stop writing `dish`. 7. Migration: `DROP COLUMN dish` (with `lock_timeout`). Every `ALTER` needs the timeout, however quick it is, because of the lock queue. A plain `RENAME COLUMN` is instant but breaks the running code the moment it commits.

</details>

**Done when** you have the list, `menu_item` exists, and every row has it filled.

## Check your understanding
<!-- bite: ec150e22-eee4-429e-a0da-c9dd46a17109 -->

Try each one before you open the answer.

1. <!-- q: mcq id="2c8f0e53" -->
   On PostgreSQL 18, which of these runs without rewriting a table of 50 million rows?

   - [x] `ALTER TABLE orders ADD COLUMN source text NOT NULL DEFAULT 'web'`
   - [ ] `ALTER TABLE orders ALTER COLUMN total TYPE numeric(12,2)` (from `integer`)
   - [ ] `ALTER TABLE orders ADD COLUMN ref uuid NOT NULL DEFAULT gen_random_uuid()`
   - [ ] all three rewrite the table

   <details><summary>Answer</summary>

   Adding a column with a fixed default. It's stored once in the catalogue, and old rows report it when read. Changing a type, or a default that's different per row, copies every row.

   </details>

2. <!-- q: mcq id="b6e41d07" -->
   A report has `orders` open in a long transaction. A migration starts `ALTER TABLE orders ADD COLUMN x text`. Then a customer's `SELECT … WHERE id = 7` arrives. What happens to the `SELECT`?

   - [ ] it runs at once, because it doesn't conflict with the report
   - [x] it waits behind the `ALTER`, which is waiting for the report
   - [ ] it fails with an error
   - [ ] it runs and the `ALTER` is cancelled

   <details><summary>Answer</summary>

   It waits. The `ALTER` is queued for the strongest lock, and later requests can't jump ahead of it, so the read waits until the report finishes and the `ALTER` has run.

   </details>

3. <!-- q: exact id="4e2a9c18" answer="250" -->
   A backfill updates 250,000 rows in batches of 1,000. How many batches does it run?

   <details><summary>Answer</summary>

   250: 250,000 ÷ 1,000.

   </details>

4. <!-- q: mcq id="f9d37a62" -->
   A migration tool runs every migration inside `BEGIN … COMMIT`. One migration is `CREATE INDEX CONCURRENTLY orders_phone_idx ON orders (phone)`. What happens?

   - [ ] it builds the index without blocking writes
   - [x] it fails: `CREATE INDEX CONCURRENTLY` cannot run inside a transaction block
   - [ ] it builds the index and blocks writes, since it's in a transaction
   - [ ] the tool silently removes `CONCURRENTLY`

   <details><summary>Answer</summary>

   It fails with "cannot run inside a transaction block". Turn off the tool's transaction for that migration.

   </details>

5. <!-- q: open id="6d0b8f41" -->
   Why rename a column with expand, migrate, contract instead of one `ALTER TABLE … RENAME COLUMN`, which is instant?

   <details><summary>Answer</summary>

   The rename is instant for the database, but the code that's running still uses the old name, so every query using it fails the moment the rename commits, until the new code is deployed everywhere. During a rolling deploy, old and new code run side by side, so neither name works for all of them. Expand, migrate, contract keeps both columns until no running code needs the old one, so every step works with both versions of the code.

   </details>

## Before moving on
<!-- bite: 684a1f39-aa7e-4cbb-9210-4aec1d3ecaca -->

That's the section: how the database finds rows (indexes, B-trees and LSM trees), how it decides to (plans and statistics), how it keeps requests from corrupting each other (transactions and isolation), and how the code around it can help or hurt (ORMs, pools, migrations). Next, section 06, Data Modelling, starting with [[backend/06-data-modelling/01-normalisation-1/index|Normalisation 1]], is about the shape of the data itself: normalising, denormalising, and splitting a table that has outgrown one machine.

## Related
<!-- bite: 9ebcc7ba-0244-4aaa-a0c0-7863b4a1df6c -->

- [[databases/26-mvcc-and-concurrency-control-1/index|MVCC and concurrency control]]: lock modes and "the migration that queues everything", in depth.
- [[databases/migrations-reference|Migrations reference]]: migration tools and patterns.
- [[databases/35-operating-a-database-1|Operating a database]]: changing a live database safely.

## About this lesson
<!-- bite: 3db372c6-91a2-4efd-bb15-a4d42497e99f -->

- **Level:** intermediate. The last lesson of backend section 05.
- **Checked:** the lab runs every scenario on connections to a throwaway PostgreSQL 18.6 with the 100,000 orders and asserts: `ADD COLUMN … DEFAULT 'app'` keeps the table's file and old rows read `'app'`; `ALTER COLUMN dish TYPE varchar(40)` gives a new file; with a report open, a waiting `ALTER` and a 1 ms read behind it both show as waiting for a lock; with `safely` and a 300 ms timeout the migration returns `"gave up"`, the read finishes in under 400 ms, and a retry after the report returns `"done"`; an `INSERT` waits behind an uncommitted `CREATE INDEX`; `CREATE INDEX CONCURRENTLY` fails inside a transaction and builds a valid index outside one; and `backfill` fills 100,001 orders in 101 batches (order 42: `+2348000000042`), after which `SET NOT NULL` succeeds. The rules on which type changes rewrite, and the `CHECK … NOT VALID` route to `NOT NULL`, are from PostgreSQL's documentation, not run here. Step 4 is the learner's own and isn't in the lab.
