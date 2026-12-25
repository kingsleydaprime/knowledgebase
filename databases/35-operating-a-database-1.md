---
id: 08afbaa9-89d6-47e9-8a4f-1844807fdf3f
---

# Operating a Database 1: Migrations on a Live Database

**Operating a database is the everyday work of keeping a real database healthy once people depend on it.**

## Before you start
<!-- bite: a85beb7d-59e9-412d-8d7a-485d61b313e5 -->

You can already:

- explain WAL shipping, replication lag and connection pooling → [[databases/32-replication-and-scaling-1|Replication and Scaling]];
- say why an `ALTER TABLE` waits for locks → [[databases/26-mvcc-and-concurrency-control-1/index|MVCC and Concurrency Control]].

After this lesson you will be able to:

1. run a schema change on a live table with expand–contract, backfilling in counted batches;
2. count an N+1 page's queries and milliseconds, and cut them with eager loading;
3. rank queries by total time from `pg_stat_statements` output, and say why the mean misleads;
4. name the lockout a migration without `lock_timeout` causes, on a timeline.

## What operating a database is
<!-- bite: 634bd989-d73f-4347-a424-0368a99d9c2d -->

[[databases/32-replication-and-scaling-1|Lesson 32]] grew the database across machines — so what does running the result look like, day after day, without an outage? The work covers changing tables safely, watching performance, keeping data secure and choosing the right database in the first place. It is the difference between building an app and keeping it running for its users every day.

![The expand-contract pattern for changing a live schema: add the new column, backfill it in batches while writing both, switch reads over, and only then drop the old column in a later deploy.](images/db-12-expand-contract.svg)

## Think of it like this
<!-- bite: 1a514045-6681-41bf-a0a8-86feb11caf03 -->

Think of repainting a bridge while traffic still crosses it. You do not close the bridge: you add a new lane beside the old, move traffic across in stages, and only demolish the old lane once nobody is driving on it. Operating a database is bridge work at table scale — migrations, backfills and monitoring are the cones, barriers and inspection walks that keep the crossing open.

**Where the analogy stops working.** Bridge paint does not queue. A schema change waiting for a lock makes every new query queue behind it, so the traffic management (timeouts, retries, batch sizes) is most of the discipline.

## Terms used in this lesson
<!-- bite: 385378dd-562c-4c6c-bd84-d964af02ec81 -->

1. **Migration**: This is a scripted change to the database structure, such as adding a column. It is versioned, tested against a production-sized copy, and run against the live system.
2. **Expand–contract**: This is the safe shape of a live schema change: add the new thing, backfill and dual-write, switch reads, and drop the old thing in a later deploy.
3. **Backfill**: This is filling a new column's values for existing rows, in batches with pauses so locks and log volume stay survivable.
4. **N+1**: This is one query for a list plus one query per row in it, named after its 1 + N shape — 51 queries for a 50-row page.

## More terms used in this lesson
<!-- bite: 1f55590c-12e1-47d0-9436-1a7b7b941199 -->

5. **Total time**: This is mean time multiplied by call count for one query shape in `pg_stat_statements`. A fast query called constantly can cost more per day than a slow rare one.
6. **Lock queue**: This is the line of sessions waiting for a lock. A migration waiting for an exclusive lock makes later plain reads queue behind it.

## Migrations
<!-- bite: b87b431a-d589-4796-8b20-007bf9777310 -->

**Schema changes on a live system**, and the commonest self-inflicted outage.

**The rule that governs everything here:**

> **`ALTER TABLE` takes an `ACCESS EXCLUSIVE` lock, and it must wait for existing queries to finish — while every new query queues behind it.** One slow `SELECT` turns a millisecond migration into a full table stall. → [[databases/26-mvcc-and-concurrency-control-1/index|Locking]]

**Always:**

```sql
SET lock_timeout = '3s';
ALTER TABLE ...;
```

**Fail fast and retry rather than accumulating a queue.**

## Which schema changes are cheap
<!-- bite: c11c026b-3353-4993-a6c1-cfbb40d2d4b0 -->

The table below is the price list for live schema changes in PostgreSQL 11 and later. Metadata-only changes are instant; rewrites are the ones that take the table hostage.

**What's cheap and what isn't** (Postgres 11+):

| Operation | Cost |
|---|---|
| `ADD COLUMN` with no default | **instant** — metadata only |
| `ADD COLUMN` with a **constant** default | **instant** (11+) |
| `ADD COLUMN` with a **volatile** default | **rewrites the whole table** |
| `DROP COLUMN` | instant (space reclaimed by vacuum) |
| `ALTER TYPE` widening (`int`→`bigint`) | **full rewrite** |
| `ADD CONSTRAINT ... NOT VALID` then `VALIDATE` | **two cheap steps** |
| `CREATE INDEX` | **blocks writes** |
| `CREATE INDEX CONCURRENTLY` | **no write lock**, slower, can fail and leave an invalid index |

## Expand–contract, step by step
<!-- bite: a1db084c-288b-414a-91ac-dfeeaccea21d -->

Anything that cannot be done in one instant step goes through the pictured sequence. Every intermediate state is deployable and reversible, and the last step waits for a later release.

**The expand–contract pattern** for anything that would otherwise require downtime:

1. **EXPAND** — add the new column/table, nullable
2. **BACKFILL** — in batches, with pauses
3. **DUAL WRITE** — application writes both old and new
4. **MIGRATE** — switch reads to the new
5. **CONTRACT** — drop the old, in a LATER deploy

**The point: every intermediate state is deployable and reversible.** And **step 5 must be a separate release**, because during a rolling deploy both old and new application versions are running simultaneously — **dropping a column the old version still reads breaks it mid-rollout.**

## Backfill in batches
<!-- bite: e17e237f-dcaf-40a9-919a-75787d3754d7 -->

One giant update holds locks, generates enormous log volume and bloats the table. Batch it, pause between batches, and let vacuum keep up — counted in worked example 1.

**Backfill in batches:**

```sql
UPDATE big_table SET new_col = old_col
WHERE id BETWEEN :lo AND :hi;   -- 10k rows, then sleep
```

**One giant `UPDATE` holds locks, generates enormous WAL, and bloats the table.** Batch it, pause between batches, and let vacuum keep up.

## Online schema change tools
<!-- bite: 441204f7-2da5-4116-b601-694067379242 -->

For the changes that must rewrite, dedicated tools build the new table beside the old and cut over. They differ in how they track the changes made meanwhile.

**Tools:** `pt-online-schema-change` and `gh-ost` (MySQL), `pg_repack` (Postgres). **`gh-ost` is notable for using the binlog rather than triggers**, so it doesn't add write overhead to the original table.

**Keep migrations in version control, forward-only, and tested against a production-sized copy.** A migration that takes 200ms on 10,000 rows may take 40 minutes on 100 million.

## Worked example 1: backfilling two million rows in batches
<!-- bite: b8b1ca95-dcf4-4320-9594-1cc846255253 -->

**Formula.** Batches $= \text{rows} / \text{rows per batch}$; elapsed $\approx$ batches $\times$ (update time + pause) per batch.

**Knowns:** 2,000,000 rows to backfill, 10,000 rows per batch. Each batch update takes 0.4 seconds and pauses 0.6 seconds.

**Want:** batch count and elapsed backfill time $= ?$

## Worked example 1 continued: backfilling two million rows in batches
<!-- bite: 14712a03-649e-43d6-adfa-0167b7dedeb6 -->

**Put in the values:** $2{,}000{,}000 / 10{,}000 = \mathbf{200}$ **batches**. At $0.4 + 0.6 = 1.0$ second per batch, elapsed time is about **200 seconds** — spread out so no single statement holds locks or bloats the table for long. One giant update would instead hold its locks for the whole job and write the same bytes in one uninterruptible burst.

![Two boxes showing batched backfill: batch 1 of 200 updates rows 1 to 10,000 then pauses with locks held briefly, and batches 2 to 200 repeat the same shape for about 200 seconds total.](images/db-12-backfill.svg)

## Worked example 2: the queue behind one waiting migration
<!-- bite: a5329c44-df01-4e18-94b9-ce7be4961b2b -->

**Formula.** A waiting `ALTER TABLE` holds its place in the lock queue; new queries whose locks conflict with the awaited lock wait behind it, however friendly they are to current holders.

**Knowns:** a long SELECT runs from t=0 to t=30 seconds. At t=5 seconds a migration requests its exclusive lock. At t=10 seconds a new plain SELECT arrives.

**Want:** the migration's wait, and whether the new SELECT runs at t=10 $= ?$

## Worked example 2 continued: the queue behind one waiting migration
<!-- bite: b9d7c444-d174-491d-8b16-9e4e365e0d49 -->

**Put in the values:** the migration waits $30 - 5 = \mathbf{25}$ **seconds** for the long SELECT. The new SELECT at t=10 does **not** run: its weak lock conflicts with the exclusive lock the migration is queued for, and PostgreSQL grants in queue order, so it waits behind the migration until t=30 and the queue drains. One slow query plus one migration has stalled the table — the `lock_timeout` in the section above is what turns this into a retry instead of an outage.

![A timeline of the lock queue: a long SELECT runs from t=0 to t=30 seconds, an ALTER waits for its lock from t=5 seconds, a new SELECT at t=10 seconds queues behind the ALTER, and the queue drains at t=30 seconds.](images/db-12-lock-queue.svg)

## Check your understanding
<!-- bite: 0fdc6f13-2348-482b-8ba8-94b66618a846 -->

Try each one before you open the answer.

1. <!-- q: mcq id="5904c2fa" -->
   On Postgres 11 or later, which of these schema changes is instant on a 100-million-row table?

   - [x] `ALTER TABLE orders ADD COLUMN note text;`
   - [ ] `ALTER TABLE orders ALTER COLUMN id TYPE bigint;`
   - [ ] `ALTER TABLE orders ADD COLUMN token uuid DEFAULT gen_random_uuid();`
   - [ ] `CREATE INDEX ON orders (customer_id);`

   <details><summary>Answer</summary>

   Adding a column with no default changes only metadata. Widening a type rewrites the table, a volatile default like `gen_random_uuid()` rewrites it to fill each row, and a plain `CREATE INDEX` blocks writes while it builds (use `CONCURRENTLY`).

   </details>

2. <!-- q: open id="fa4f851d" -->
   A migration renames a column using expand–contract. Why must the "contract" step, dropping the old column, go out in a later deploy rather than the same one?

   <details><summary>Answer</summary>

   During a rolling deploy, old and new versions of the application run at the same time. The old version still reads the old column, so dropping it in the same release breaks the servers that haven't been updated yet. Drop it once no running version uses it.

   </details>

3. <!-- q: open id="1424d3ea" -->
   Why set `lock_timeout = '3s'` before running an `ALTER TABLE` on a busy table?

   <details><summary>Answer</summary>

   `ALTER TABLE` needs an `ACCESS EXCLUSIVE` lock and must wait for running queries to finish, while every new query queues behind it. One slow `SELECT` can stall the whole table. With a lock timeout, the migration gives up after 3 seconds, the queue drains, and you retry later.

   </details>

## Check your understanding: worked problems
<!-- bite: 573e095f-41b4-4403-8f29-79135600e85d -->

Work each one on paper first, then open the answer. Fresh numbers, same formulas.

1. <!-- q: exact id="cc35ca01" answer="120" -->
   A backfill must fill 3,000,000 rows in batches of 25,000. How many batches is that?

   <details><summary>Answer</summary>

   120 batches. $3{,}000{,}000 / 25{,}000 = \mathbf{120}$ — worked example 1's division, with the pause between batches deciding the elapsed time.

   </details>

2. <!-- q: open id="4c8a76fb" -->
   A migration waits behind a 30-second SELECT; a plain SELECT arriving 10 seconds in also stops responding, although it conflicts with nothing currently running. Explain the queue in three or four sentences, and name the one setting that prevents the outage shape.

   <details><summary>Answer</summary>

   The migration needs an exclusive lock and waits for the running SELECT. Locks are granted in queue order, and the new SELECT's lock conflicts with the awaited exclusive lock, so it queues behind the migration even though it conflicts with nothing running — worked example 2's timeline. `SET lock_timeout = '3s'` (then retry) makes the migration fail fast instead of building the queue.

   </details>

## Before moving on
<!-- bite: c29e977c-6094-4642-84ad-0a8499cded64 -->

You can plan an expand–contract migration and count a backfill's batches. **Next:** [[databases/36-operating-a-database-2|36 — Operating a Database 2: ORMs, N+1 and Monitoring]], which covers the N+1 problem and monitoring.

## Related
<!-- bite: 7ae0b1e8-db61-4ef3-ba11-cf18a24a6473 -->

- Previous: [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]] — the copies this lesson keeps healthy.

- [[databases/32-replication-and-scaling-1|Replication and Scaling]] — when one machine isn't enough
- [[databases/interview/01-sql-modelling-and-internals|Databases interview]] — what gets asked about all this
- [[devops/07-observability/index|Observability]] — the monitoring layer
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: 736d116b-b290-4aa3-8806-846d70d497a8 -->

**Level:** Intermediate → Advanced. **Covers:** Changing a live database safely: cheap and costly schema changes, expand–contract, and batched backfills.
