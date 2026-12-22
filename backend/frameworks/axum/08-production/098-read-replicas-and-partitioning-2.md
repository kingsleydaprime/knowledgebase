---
id: 1d8a0922-661f-49ed-97fc-5023e9340071
---

# Read Replicas and Partitioning 2: One Table a Month

**Partitioning splits one table into several smaller tables, called partitions, by the value of one column, the partition key.**

## Before you start
<!-- bite: 4a75c332-d643-4d59-baf4-3fabc52ad58f -->

You should have the replica from [[backend/frameworks/axum/08-production/097-read-replicas-and-partitioning-1|Read Replicas and Partitioning 1]], the outbox from [[backend/frameworks/axum/07-more-than-one-service/069-splitting-out-a-microservice-2|Splitting Out a Microservice 2]], its 90-day history and `event_archive` from [[backend/frameworks/axum/07-more-than-one-service/081-cqrs-2|CQRS 2]], the scheduler from [[backend/frameworks/axum/05-what-real-products-need/046-background-jobs-3|Background Jobs 3]], and sqlx's `-- no-transaction` marker from [[backend/frameworks/axum/03-designing-the-api-properly/024-indexes-and-query-plans-2|Indexes and Query Plans 2]].

The ideas are taught in the core's [[backend/06-data-modelling/05-partitioning-1/index|Partitioning 1]] and [[backend/06-data-modelling/06-partitioning-2/index|Partitioning 2]]; this lesson applies them to Mama Put.

After this lesson you will be able to:

1. Decide which tables are worth partitioning, and which aren't.
2. Turn a busy table into a partitioned one without copying its rows or stopping writes.
3. Move a whole month between tables by detaching and attaching it.
4. Keep partitions made ahead of time, and read query plans that skip the months they don't need.

## What partitioning is
<!-- bite: 2e2b296a-2638-400e-9a42-fa6cb8403cb3 -->

Every month, CQRS 2's job moves outbox events older than 90 days into `event_archive`: it copies each row across, deletes it from the outbox, and the replica copies both. That's tens of thousands of inserts and deletes, plus all the dead rows the deletes leave behind for Postgres to clean up. All of it is just to say "these events are old now". What if a month of events were its own table, and moving it was a change of label? **Here that's one partition per month of `occurred_at`. Queries still use the one table name; Postgres sends each row to the right partition, and skips the partitions a query can't need.**

The win isn't speed for ordinary queries; a good index on a few hundred thousand rows is already fast. The win is **moving and removing data by the month**: detaching a partition is a change to Postgres's catalogue, whatever its size, where deleting the same rows touches every one of them.

## Where we stopped
<!-- bite: 78b80489-53b4-4710-a525-cc9a9a7e775e -->

The outbox is one table. New events go in; the relay publishes them; CQRS 2's monthly job copies anything older than 90 days into `event_archive` and deletes it. Here's the shape after this lesson, as it will look in June 2027:

![The outbox split by month, as it looks in June 2027: on 30 June March's newest event is 91 days old, so the whole partition is detached from outbox and attached to event_archive, with no rows copied; April, May and June stay; July was made ahead of time on 20 June; the old table, attached as everything before January 2027, moved the same way on 1 April](../../../images/ax-outbox-partitions.svg)

## Think of it like this
<!-- bite: 8020d311-5a35-4650-b0b8-a150ad83f5d4 -->

Mama keeps every order slip in one big box. Clearing out old slips means going through the box, slip by slip. Then she starts a new envelope each month. Clearing out becomes: take March's envelope out of the box, put it on the archive shelf.

**Where the picture stops working.** Mama can drop a slip into the wrong envelope. Postgres can't: each partition has a range, and a row whose month has **no** envelope is refused, which is why step 5 makes them ahead of time.

## Terms used in this lesson
<!-- bite: 8bb31f5f-84fd-48ea-9f72-ae4a1394e4e7 -->

1. **Partition key**: This is the column that decides which partition a row goes in; here, `occurred_at`.
2. **Range partition**: This is a partition that holds rows whose key falls between two values, from the first up to but not including the second.
3. **Attach and detach**: These turn an ordinary table into a partition of a partitioned table, or back again, without moving its rows.
4. **Partition pruning**: This is Postgres skipping partitions a query's conditions rule out, before or while it runs.

## Step 1: which tables are worth it
<!-- bite: e479a234-c93b-455d-808c-1eb8141a682a -->

Partition a table when it is **large, shaped by time, and its old rows go cold** together. Mama Put's outbox is exactly that: append-only, read mostly by recent time, moved after 90 days. `event_archive` is the same.

`orders` isn't, even at 500,000 rows. Most of its queries ask by `id` or by customer, with no date, and every one of them would have to look in **every** partition. Payments, ledger entries and deliveries point at orders with foreign keys, and those get awkward when the key must include a date. [[backend/frameworks/axum/03-designing-the-api-properly/023-indexes-and-query-plans-1|Indexes and Query Plans 1]] and 2's indexes already make its queries fast. If `orders` ever needs splitting, it'll be by customer across servers (sharding, in the core's [[backend/06-data-modelling/09-sharding-1/index|Sharding 1]]), and that's a much bigger step.

## Step 2: the rules that come with it
<!-- bite: a2ce02b8-ac60-4016-a592-82e3837ae563 -->

Three rules come with partitioning in Postgres, and each changes something:

1. **Every unique key must include the partition key.** The outbox's primary key is `id`; a partitioned outbox can only promise `(id, occurred_at)` is unique. Ids are random UUIDs, so two the same is not a real risk, and consumers already deduplicate by `id` ([[backend/frameworks/axum/07-more-than-one-service/070-splitting-out-a-microservice-3|Splitting Out a Microservice 3]]).
2. **Every row needs a partition.** An event in a month with no partition is refused with an error, and the order that wrote it fails. So months are made ahead of time (step 5), and an alert fires if next month doesn't exist by the 25th. There's no catch-all **default** partition: it would hold rows from months that then can't be made, and it stops step 6's detach.
3. **Queries without the key read every partition.** The relay's `WHERE published_at IS NULL` is fine (each partition has its small partial index, and old ones are empty). Anything that looks an event up by `id` alone should also say roughly when.

## Step 3: getting ready, while writes continue
<!-- bite: 51e87056-e6f4-4b17-bf8a-e4357a4f9c6d -->

You can't turn an existing table into a partitioned one in place. But you can make a **new** partitioned table and attach the old one as its first partition, holding everything up to a date, with no copying. The date must be after every row now in the table and every row written until the switch: in December 2026, that's **1 January 2027**.

First the concurrent unique index, alone in its migration exactly as Indexes and Query Plans 2 taught (one statement per file, the same-line marker — sqlx builds it outside any transaction so writes carry on). `migrations/0017j_outbox_partition_prep.sql`:

```sql
-- no-transaction CREATE UNIQUE INDEX CONCURRENTLY outbox_id_occurred_idx ON outbox (id, occurred_at);
```

Then, in the next migration (`0017k_outbox_partitioned.sql`'s first statements):

```sql
ALTER TABLE outbox ADD CONSTRAINT outbox_id_occurred_key UNIQUE USING INDEX outbox_id_occurred_idx;
ALTER TABLE outbox ADD CONSTRAINT outbox_before_2027 CHECK (occurred_at < '2027-01-01 00:00+00') NOT VALID;
ALTER TABLE outbox VALIDATE CONSTRAINT outbox_before_2027;
```

1. **The unique index**, built without blocking writes (Indexes and Query Plans 2), becomes the `(id, occurred_at)` constraint the partitioned table will need.
2. **`NOT VALID` then `VALIDATE`**: adding the check is instant; validating reads every row but lets inserts carry on. Once it's valid, Postgres **knows** every row is before 2027, so attaching won't need to scan them again.
3. **Bounds in UTC** (`+00`): partitions are calendar months in UTC. Lagos is an hour ahead, which doesn't matter for keeping 90 days.

## Step 4: the switch, in one short transaction
<!-- bite: de188970-53d6-4a1e-a9cb-00b083e6553b -->

The rest of `0017k_outbox_partitioned.sql` (the check above travels in the same file, before these lines):

```sql
SET lock_timeout = '2s';

CREATE TABLE outbox_p (
  id            uuid        NOT NULL DEFAULT gen_random_uuid(),
  type          text        NOT NULL,
  version       integer     NOT NULL,
  data          jsonb       NOT NULL,
  occurred_at   timestamptz NOT NULL DEFAULT now(),
  published_at  timestamptz,
  traceparent   text,
  CONSTRAINT outbox_p_id_occurred_key UNIQUE (id, occurred_at)
) PARTITION BY RANGE (occurred_at);
CREATE INDEX outbox_p_unpublished_idx ON outbox_p (occurred_at) WHERE published_at IS NULL;
CREATE INDEX outbox_p_history_idx ON outbox_p (occurred_at, id);

ALTER TABLE outbox_p ATTACH PARTITION outbox FOR VALUES FROM (MINVALUE) TO ('2027-01-01 00:00+00');
CREATE TABLE outbox_2027_01 PARTITION OF outbox_p FOR VALUES FROM ('2027-01-01 00:00+00') TO ('2027-02-01 00:00+00');
CREATE TABLE outbox_2027_02 PARTITION OF outbox_p FOR VALUES FROM ('2027-02-01 00:00+00') TO ('2027-03-01 00:00+00');

ALTER TABLE outbox RENAME TO outbox_before_2027_01;
ALTER TABLE outbox_p RENAME TO outbox;
```

Note `traceparent` rides along: Observability 2 added that column to the outbox (migration `0017`), and the partitioned table must carry every column the relay reads.

Seeing the moves in order:

![Turning the outbox into a partitioned table in December without copying it: add a CHECK that every row is before 1 January 2027 (checked once, while writes continue), make a new partitioned table, attach the old table as the partition for everything before January (no scan, thanks to the CHECK), add the January and February partitions, then swap the names in one short transaction](../../../images/ax-attach-old.svg)

Why it's quick: the attach finds the validated check and skips the scan, and it finds indexes on the old table matching the new table's (Splitting Out a Microservice 2's partial index, CQRS 2's history index, and step 3's unique one) and reuses them instead of building new ones. The renames need a brief exclusive lock. **`lock_timeout`** is the safety: if the relay is holding a lock, the migration gives up after 2 seconds instead of queueing every new order behind it. Run it again a moment later.

Every piece of code says `outbox`, and after the renames `outbox` is the partitioned table, so nothing else changes — sqlx's checked queries included, since the name and columns are the same. `migrations/0017l_event_archive_partitioned.sql` gives `event_archive` the same treatment (the same columns including `traceparent`, the same unique `(id, occurred_at)`, `PARTITION BY RANGE (occurred_at)`). CQRS 2's archive is only weeks old and, by the 90-day rule, still empty, so there: confirm it's empty (`SELECT count(*)`), drop it, and create the partitioned one outright. If yours already holds rows, convert it with the same three moves as the outbox instead.

## Step 5: months made ahead, months moved on
<!-- bite: 2c12f8ee-2cfd-400b-ae15-e7dff9d10edb -->

CQRS 2's monthly copy job is replaced by one daily apalis job in Background Jobs 3's timetable, `OutboxMonths`, at 03:00 Lagos, keyed by the day (the timetable's keyed jobs deduplicate a rerun the same day). It does two things. In Rust the job is a small module in the worker, `src/jobs/outbox_months.rs`:

```rust
/// One calendar month's partition in the outbox. Labels and bounds are made here, never from input.
pub struct Month { pub label: String, pub start: String, pub end: String }

pub fn month_of(year: i32, month: u32) -> Month {
    let (ny, nm) = if month == 12 { (year + 1, 1) } else { (year, month + 1) };
    Month {
        label: format!("{year:04}_{month:02}"),
        start: format!("{year:04}-{month:02}-01 00:00+00"),
        end: format!("{ny:04}-{nm:02}-01 00:00+00"),
    }
}
```

**Make next month.** From the 20th, if next month's partition doesn't exist, create it (`CREATE TABLE IF NOT EXISTS outbox_2027_07 PARTITION OF outbox FOR VALUES FROM (...) TO (...)`, the names interpolated from `month_of` — the only place in this lesson SQL is built from strings, and the strings are ours). A gauge, `outbox_months_ahead`, says how many future months exist; an alert fires if it's 0 on the 25th. Running daily means a missed night is no problem.

**Move months older than 90 days.** A month moves once its **newest** possible event is more than 90 days old. March 2027 ends on 31 March, and 31 March + 90 days is 29 June, so March moves on 30 June:

```rust
async fn move_month(pool: &PgPool, month: &Month) -> Result<(), sqlx::Error> {
    let part = format!("outbox_{}", month.label);                    // outbox_2027_03
    let stuck: bool = sqlx::query_scalar!(
        "SELECT EXISTS (SELECT 1 FROM outbox WHERE tableoid = $1::regclass AND published_at IS NULL)",
        part)  // (in practice: query the partition by its own name, as below)
        .fetch_one(pool).await?;
    if stuck { return Err(…); }                                       // alert; don't hide them in the archive
    sqlx::query(&format!("ALTER TABLE outbox DETACH PARTITION {part} CONCURRENTLY")).execute(pool).await?;
    sqlx::query(&format!("ALTER TABLE event_archive ATTACH PARTITION {part} FOR VALUES FROM ('{}') TO ('{}')", month.start, month.end)).execute(pool).await?;
    sqlx::query(&format!("ALTER TABLE {part} RENAME TO event_archive_{}", month.label)).execute(pool).await?;
    Ok(())
}
```

(The `EXISTS` probe above is written against the partition by name in the real code — `SELECT 1 FROM outbox_2027_03 WHERE published_at IS NULL LIMIT 1` — since a partition you are about to detach is queried better directly than through the parent.)

1. **Unpublished events stop the move.** A 90-day-old event that was never published is a bug, and moving it would hide it from the relay for good.
2. **`DETACH ... CONCURRENTLY`** doesn't block inserts into the outbox. It can't run inside a transaction, so these are separate statements on the pool, not one `tx`. It also leaves a check constraint matching the month on the detached table, so the attach to `event_archive` doesn't scan it either.
3. **If the job dies between steps**, the next night finds the month in an in-between state. Before anything else, it finishes an interrupted detach with `ALTER TABLE outbox DETACH PARTITION ... FINALIZE`, and attaches any `outbox_` table that's no longer part of `outbox`.

**Old archive months** follow the same idea one level down: after two years (the number written in `DECISIONS.md`), the month is copied out with `COPY … TO STDOUT` (`psql -c "\copy (SELECT …) TO STDOUT"`) into a compressed file in object storage (Scaling Out 2's MinIO), checked, and the partition dropped.

## Step 6: plans that skip months
<!-- bite: 8a8c3693-9efb-4fa3-a0c3-871ea3e3a944 -->

CQRS 2's replay reads `WHERE (occurred_at, id) > ($1, $2) ORDER BY occurred_at, id`. With partitions, Postgres can rule whole months out from `occurred_at` alone:

![On 10 June 2027, a replay of the last 7 days reads only June's partition; the last 30 days read May and June; a query with no occurred_at condition must read every partition](../../../images/ax-partition-prune.svg)

Check it with `EXPLAIN` ([[backend/frameworks/axum/03-designing-the-api-properly/023-indexes-and-query-plans-1|Indexes and Query Plans 1]]): a replay from 3 June shows a scan of `outbox_2027_06` only. Run the same query with `WHERE id = $1` and no date, and the plan lists every partition, which is rule 3 from step 2, seen in a plan. Add `AND occurred_at > now() - interval '90 days'` to lookups by id, and only the recent months are read.

## The Rust in this lesson
<!-- bite: a06441e9-9084-41ce-8499-a6f17ef90d0c -->

1. **`format!` for table names, binds for values**: SQL parameters (`$1`) can only stand for values, never for identifiers, so partition names are built from the job's own `Month` list with `format!`, and discussed out loud anywhere that happens. No request ever reaches these strings.
2. **Statements on the pool, not in a transaction**: `DETACH … CONCURRENTLY` refuses to run inside one (and briefly takes locks a transaction would hold open). In sqlx that means `pool.execute(...)` per statement, each in autocommit — the job's safety comes from its resumable state checks, not from atomicity.
3. **A `Month` value made by a function and unit-tested**, including December → January (`month_of(2027, 12)` ends at `2028-01-01`): the calendar arithmetic that decides when money-moving DDL runs deserves tests, and gets them without a database.
4. **A gauge from the job**, `outbox_months_ahead`: the job sets it to how many future months exist after making next month, so the 25th-of-the-month alert is a one-liner.

## Your project so far
<!-- bite: 83481800-4235-4217-af04-1a75d83a2404 -->

```text
mama-put/
├── DECISIONS.md                         ← partitioned by month in UTC; move after 90 days; archive kept 2 years
├── migrations/
│   ├── 0017j_outbox_partition_prep.sql        ← NEW: concurrent unique (id, occurred_at) (-- no-transaction)
│   ├── 0017k_outbox_partitioned.sql           ← NEW: CHECK + partitioned outbox, old table attached, Jan and Feb
│   └── 0017l_event_archive_partitioned.sql    ← NEW: event_archive matches (drop + recreate while empty)
└── src/jobs/
    └── outbox_months.rs                 ← NEW: replaces the monthly copy; makes months ahead, moves old ones
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: acdca602-f06f-4903-83e7-20634b247746 -->

1. **Partitioning a table because it's big.** Partition when old rows leave together. `orders` would get slower, not faster.
2. **Forgetting to make next month.** Every insert in that month fails. Make them ahead, and alert when you haven't.
3. **A default partition "just in case".** It blocks making the months whose rows it holds, and stops a concurrent detach.
4. **Attaching without a validated check.** Postgres then scans the whole table under a lock to prove the rows fit.
5. **Moving a month that still has unpublished events.** They vanish from the relay. Check first, and alert.

## Check your understanding
<!-- bite: d5e9e8f0-8156-48f6-b13c-4002ae9271d3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="916e3c03" -->
   Mama Put keeps 90 days of events in the outbox, and a month moves once its newest possible event is more than 90 days old. On which date does the April 2027 partition (1–30 April) move to `event_archive`?

   - [x] 30 July 2027
   - [ ] 1 July 2027
   - [ ] 29 July 2027
   - [ ] 1 August 2027

   <details><summary>Answer</summary>

   30 July. April's newest event can be on 30 April; 30 April + 90 days is 29 July, so on the 29th it's exactly 90 days old, and on 30 July it's 91, more than 90.

   </details>

2. <!-- q: mcq id="32a4b07f" -->
   On 10 June 2027 the outbox has partitions for March, April, May and June. A replay asks for events since 15 May. Which partitions does Postgres read?

   - [x] May and June
   - [ ] June only
   - [ ] April, May and June
   - [ ] All four

   <details><summary>Answer</summary>

   May and June. Events since 15 May can only be in the May and June partitions, so pruning skips March and April.

   </details>

3. <!-- q: open id="683cd1d9" -->
   Why does migration `0017k` add the check `occurred_at < '2027-01-01 00:00+00'` and validate it, before attaching the old table?

   <details><summary>Answer</summary>

   Attaching a table as the partition "everything before 2027" requires every row to really be before 2027. Without a check Postgres proves that by scanning the whole table while holding a lock, so writes wait. With a validated check, it already knows, and the attach is instant. Validating reads the rows too, but `VALIDATE CONSTRAINT` lets inserts continue while it does.

   </details>

4. <!-- q: mcq id="e288bd34" -->
   It's 2 August and nobody made the August partition. What happens when Ada places an order?

   - [x] The order fails, because its `order.placed` event has no partition to go in
   - [ ] The event goes into July's partition
   - [ ] The event is dropped, but the order succeeds
   - [ ] Postgres makes the August partition automatically

   <details><summary>Answer</summary>

   The order fails. The event is written in the same transaction as the order (that's the outbox's whole point), and a row with no matching partition is an error, so the whole transaction rolls back. That's why months are made from the 20th, and an alert fires on the 25th.

   </details>

5. <!-- q: open id="262a5068" -->
   Why isn't `orders` partitioned by month, even with 500,000 rows?

   <details><summary>Answer</summary>

   Most order queries look up by `id` or by customer with no date, so every one would have to read every partition; unique keys and the foreign keys from payments, ledger entries and deliveries would have to include the date; and old orders don't leave the table together. The table's queries are already fast with Indexes and Query Plans 1 and 2's indexes. Partitioning pays off for tables like the outbox, where data is shaped by time and old months leave all at once.

   </details>

## Practice
<!-- bite: 134c3aa7-103f-487c-b2bb-8194a1b34704 -->

1. Write `0017j`, `0017k` and `0017l`, and run them against a copy of your database with the 500,000-order seed ([[backend/frameworks/axum/03-designing-the-api-properly/023-indexes-and-query-plans-1|Indexes and Query Plans 1]]) while k6's smoke test writes orders.
2. Check with `\d+ outbox` in `psql` that the partitions and their ranges are as expected.
3. Write `outbox_months.rs` with its `Month` helper and a unit test for the month and date arithmetic, including the year changing.
4. Make a fake old month to move: a partition for March 2026, with a few published events, then run the job and check they're in `event_archive`.
5. Compare `EXPLAIN` for a replay from a recent date with a lookup by `id` alone.

**Done when** the migrations run with no failed requests in the smoke test; `SELECT tableoid::regclass, count(*) FROM outbox GROUP BY 1` shows rows in the right partitions; the job moves an old month with no rows copied (its `pg_class.oid` is the same before and after) and refuses a month with an unpublished event; and the replay's plan lists only the partitions it needs.

## Before moving on
<!-- bite: 74082a3a-0519-4e51-bd61-b4ed7ff69955 -->

The outbox now grows month by month and lets go of months whole: made ahead, moved by detaching and attaching, checked before moving, and skipped by queries that say when. And you know why `orders` stays as it is.

That's the data side scaled: three API copies, a replica for reads, and tables that age well. Next, CI and deployment: getting all of this onto a real server, built and checked by a pipeline.

**Next:** [[backend/frameworks/axum/08-production/099-ci-and-deployment-1|CI and Deployment 1: A Pipeline That Checks Every Change]]. GitHub Actions with formatting, Clippy, the query-cache check and real-database tests, images tagged by commit, and a deploy key that can do one thing only.

## Related
<!-- bite: 88888eb5-8680-4bfe-a831-03314a6295a6 -->

- [[backend/06-data-modelling/05-partitioning-1/index|Partitioning 1]] in the core: one table a month
- [[backend/06-data-modelling/06-partitioning-2/index|Partitioning 2]] in the core: dropping a month, and the rules that come with it
- [[backend/06-data-modelling/09-sharding-1/index|Sharding 1]] in the core: when one server isn't enough
- [[backend/frameworks/axum/08-production/097-read-replicas-and-partitioning-1|Previous: Read Replicas and Partitioning 1]]

## About this lesson
<!-- bite: 273de272-9907-41bf-b14f-eec0b34639bf -->

- **Not run yet:** written from the [[backend/frameworks/express/08-production/091-read-replicas-and-partitioning-2|Express version]] in Rust on 2026-12-13, adapted to Axum's real state after [[backend/frameworks/axum/07-more-than-one-service/081-cqrs-2|CQRS 2]] (sqlx owns the migrations: the concurrent index is its own `-- no-transaction` file exactly as Indexes and Query Plans 2 taught, the rest rides one transactional migration that carries Observability 2's `traceparent` column into the partitioned DDL; the monthly copy job becomes a daily apalis timetable job whose statements run on the pool in autocommit because `DETACH CONCURRENTLY` refuses a transaction), without running the code. Migrations `0017j`–`0017l` sit after `0017i` until the subject's migrations are renumbered together. Listed in the live-runs checks for this batch.
- **Level:** Advanced. Lesson 98, part 2 of 2 on read replicas and partitioning, in [[backend/frameworks/axum/index|Axum]]. Covers what partitioning gives (moving data by the month) and when not to use it (`orders`), the three rules (unique keys include the partition key, every row needs a partition, queries without the key read all partitions), converting the outbox without copying (a concurrent unique index, a `NOT VALID` check validated while writes continue, attach with no scan, renames under `lock_timeout`), a partitioned `event_archive`, a daily job that makes next month from the 20th and moves months more than 90 days old with `DETACH … CONCURRENTLY` and `ATTACH` (refusing months with unpublished events, finishing interrupted detaches), archiving to object storage after two years, and partition pruning in plans. Written against sqlx 0.9 and Postgres 16; not run yet.
