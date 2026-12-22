---
id: cc7ce74f-9ea1-4d3a-a4d4-d2182133d26a
---

# Read Replicas and Partitioning 2: One Table a Month

**Partitioning splits one table into several smaller tables, called partitions, by the value of one column, the partition key.**

## Before you start
<!-- bite: 53bcc242-5185-4be4-934b-078cbc3a6b5a -->

You should have the replica from [[backend/frameworks/net-http/08-production/091-read-replicas-and-partitioning-1|Read Replicas and Partitioning 1]], the outbox from [[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-2|Splitting Out a Microservice 2]], its 90-day history and `event_archive` from [[backend/frameworks/net-http/07-more-than-one-service/075-cqrs-2|CQRS 2]], the scheduler from [[backend/frameworks/net-http/05-what-real-products-need/042-background-jobs-3|Background Jobs 3]], and `-- migrate: no-transaction` from [[backend/frameworks/net-http/03-designing-the-api-properly/021-indexes-and-query-plans-2|Indexes and Query Plans 2]].

The ideas are taught in the core's [[backend/06-data-modelling/05-partitioning-1/index|Partitioning 1]] and [[backend/06-data-modelling/06-partitioning-2/index|Partitioning 2]]; this lesson applies them to Mama Put.

After this lesson you will be able to:

1. Decide which tables are worth partitioning, and which aren't.
2. Turn a busy table into a partitioned one without copying its rows or stopping writes.
3. Move a whole month between tables by detaching and attaching it.
4. Keep partitions made ahead of time, and read query plans that skip the months they don't need.

## What partitioning is
<!-- bite: 55fd24d3-7c85-47b2-917d-207237d4e280 -->

Every month, CQRS 2's job moves outbox events older than 90 days into `event_archive`: it copies each row across, deletes it from the outbox, and the replica copies both. That's tens of thousands of inserts and deletes, plus all the dead rows the deletes leave behind for Postgres to clean up. All of it is just to say "these events are old now". What if a month of events were its own table, and moving it was a change of label? **Here that's one partition per month of `occurred_at`. Queries still use the one table name; Postgres sends each row to the right partition, and skips the partitions a query can't need.**

The win isn't speed for ordinary queries; a good index on a few hundred thousand rows is already fast. The win is **moving and removing data by the month**: detaching a partition is a change to Postgres's catalogue, whatever its size, where deleting the same rows touches every one of them.

## Where we stopped
<!-- bite: ea05b70c-3d00-4142-a192-d8e16a26abb3 -->

The outbox is one table. New events go in; the relay publishes them; CQRS 2's monthly job copies anything older than 90 days into `event_archive` and deletes it. Here's the shape after this lesson, as it will look in June 2027:

![The outbox split by month, as it looks in June 2027: on 30 June March's newest event is 91 days old, so the whole partition is detached from outbox and attached to event_archive, with no rows copied; April, May and June stay; July was made ahead of time on 20 June; the old table, attached as everything before January 2027, moved the same way on 1 April](../../../images/nh-outbox-partitions.svg)

## Think of it like this
<!-- bite: d902f09d-cc6d-4318-abc1-a0eadc6eac2f -->

Mama keeps every order slip in one big box. Clearing out old slips means going through the box, slip by slip. Then she starts a new envelope each month. Clearing out becomes: take March's envelope out of the box, put it on the archive shelf.

**Where the picture stops working.** Mama can drop a slip into the wrong envelope. Postgres can't: each partition has a range, and a row whose month has **no** envelope is refused, which is why step 5 makes them ahead of time.

## Terms used in this lesson
<!-- bite: 07ab860d-9225-463f-94f6-a1121ac4305e -->

1. **Partition key**: This is the column that decides which partition a row goes in; here, `occurred_at`.
2. **Range partition**: This is a partition that holds rows whose key falls between two values, from the first up to but not including the second.
3. **Attach and detach**: These turn an ordinary table into a partition of a partitioned table, or back again, without moving its rows.
4. **Partition pruning**: This is Postgres skipping partitions a query's conditions rule out, before or while it runs.

## Step 1: which tables are worth it
<!-- bite: d1f3aa01-f4bc-4d4e-a9b9-569ec11089bb -->

Partition a table when it is **large, shaped by time, and its old rows go cold** together. Mama Put's outbox is exactly that: append-only, read mostly by recent time, moved after 90 days. `event_archive` is the same.

`orders` isn't, even at 500,000 rows. Most of its queries ask by `id` or by customer, with no date, and every one of them would have to look in **every** partition. Payments, ledger entries and deliveries point at orders with foreign keys, and those get awkward when the key must include a date. Indexes and Query Plans 1 and 2's indexes already make its queries fast. If `orders` ever needs splitting, it'll be by customer across servers (sharding, in the core's [[backend/06-data-modelling/09-sharding-1/index|Sharding 1]]), and that's a much bigger step.

## Step 2: the rules that come with it
<!-- bite: 600a94c8-efd7-421b-a3de-201f1d9ee3f6 -->

Three rules come with partitioning in Postgres, and each changes something:

1. **Every unique key must include the partition key.** The outbox's primary key is `id`; a partitioned outbox can only promise `(id, occurred_at)` is unique. Ids are random UUIDs, so two the same is not a real risk, and consumers already deduplicate by `id` ([[backend/frameworks/net-http/07-more-than-one-service/064-splitting-out-a-microservice-3|Splitting Out a Microservice 3]]).
2. **Every row needs a partition.** An event in a month with no partition is refused with an error, and the order that wrote it fails. So months are made ahead of time (step 5), and an alert fires if next month doesn't exist by the 25th. There's no catch-all **default** partition: it would hold rows from months that then can't be made, and it stops step 6's detach.
3. **Queries without the key read every partition.** The relay's `WHERE published_at IS NULL` is fine (each partition has its small partial index, and old ones are empty). Anything that looks an event up by `id` alone should also say roughly when.

## Step 3: getting ready, while writes continue
<!-- bite: 303084bf-0e55-49d6-94a1-ddb35b09c1fd -->

You can't turn an existing table into a partitioned one in place. But you can make a **new** partitioned table and attach the old one as its first partition, holding everything up to a date, with no copying. The date must be after every row now in the table and every row written until the switch: in December 2026, that's **1 January 2027**.

`migrations/017j_outbox_partition_prep.sql` (the `017` numbers continue from `017_outbox_trace`; the lettered files sit after it until the migrations are renumbered):

```sql
-- migrate: no-transaction
CREATE UNIQUE INDEX CONCURRENTLY outbox_id_occurred_idx ON outbox (id, occurred_at);
ALTER TABLE outbox ADD CONSTRAINT outbox_id_occurred_key UNIQUE USING INDEX outbox_id_occurred_idx;
ALTER TABLE outbox ADD CONSTRAINT outbox_before_2027 CHECK (occurred_at < '2027-01-01 00:00+00') NOT VALID;
ALTER TABLE outbox VALIDATE CONSTRAINT outbox_before_2027;
```

1. **The unique index**, built without blocking writes (Indexes and Query Plans 2), becomes the `(id, occurred_at)` constraint the partitioned table will need.
2. **`NOT VALID` then `VALIDATE`**: adding the check is instant; validating reads every row but lets inserts carry on. Once it's valid, Postgres **knows** every row is before 2027, so attaching won't need to scan them again.
3. **Bounds in UTC** (`+00`): partitions are calendar months in UTC. Lagos is an hour ahead, which doesn't matter for keeping 90 days.

## Step 4: the switch, in one short transaction
<!-- bite: 32007343-5eaf-44f8-9014-daa52a641b29 -->

`migrations/017k_outbox_partitioned.sql`:

```sql
SET lock_timeout = '2s';

CREATE TABLE outbox_p (
  id            uuid        NOT NULL DEFAULT gen_random_uuid(),
  type          text        NOT NULL,
  version       integer     NOT NULL,
  data          jsonb       NOT NULL,
  occurred_at   timestamptz NOT NULL DEFAULT now(),
  published_at  timestamptz,
  trace_parent  text,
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

Seeing the moves in order:

![Turning the outbox into a partitioned table in December without copying it: add a CHECK that every row is before 1 January 2027 (checked once, while writes continue), make a new partitioned table, attach the old table as the partition for everything before January (no scan, thanks to the CHECK), add the January and February partitions, then swap the names in one short transaction](../../../images/nh-attach-old.svg)

Why it's quick: the attach finds the validated check and skips the scan, and it finds indexes on the old table matching the new table's (Splitting Out a Microservice 2's partial index, CQRS 2's history index, and step 3's unique one) and reuses them instead of building new ones. The renames need a brief exclusive lock. **`lock_timeout`** is the safety: if the relay is holding a lock, the migration gives up after 2 seconds instead of queueing every new order behind it. Run it again a moment later.

Every piece of code says `outbox`, and after the renames `outbox` is the partitioned table, so nothing else changes. `017l_event_archive_partitioned.sql` gives `event_archive` the same columns, the same unique `(id, occurred_at)` and `PARTITION BY RANGE (occurred_at)`. If yours already holds rows, convert it with the same three moves.

## Step 5: months made ahead, months moved on
<!-- bite: 077f3b76-82e9-45c9-8056-b72d91c94d4c -->

CQRS 2's monthly copy job is replaced by one daily entry in [[backend/frameworks/net-http/05-what-real-products-need/042-background-jobs-3|Background Jobs 3]]' scheduler — cron `0 3 * * *`, type `outbox-months`, in the scheduler's Lagos location. It does two things. (No slot lease is needed: the work is safe to run twice, which is that lesson's rule for scheduled jobs — making an existing month is a no-op, and a move that already happened is found already moved.)

**Make next month.** From the 20th, if next month's partition doesn't exist, create it (`CREATE TABLE IF NOT EXISTS outbox_2027_07 PARTITION OF outbox FOR VALUES FROM (...) TO (...)`). A gauge, `outbox_months_ahead`, says how many future months exist; an alert fires if it's 0 on the 25th. Running daily means a missed night is no problem.

**Move months older than 90 days.** A month moves once its **newest** possible event is more than 90 days old. March 2027 ends on 31 March, and 31 March + 90 days is 29 June, so March moves on 30 June:

```go
// internal/outbox/months.go
type Month struct {
	Label string // "2027_03"
	Start string // "2027-03-01 00:00+00"
	End   string // "2027-04-01 00:00+00"
}

func monthOf(t time.Time) Month {
	first := time.Date(t.Year(), t.Month(), 1, 0, 0, 0, 0, time.UTC)
	next := first.AddDate(0, 1, 0)
	return Month{
		Label: first.Format("2006_01"),
		Start: first.Format("'2006-01-02 15:04:05-07'"),
		End:   next.Format("'2006-01-02 15:04:05-07'"),
	}
}

func moveMonth(ctx context.Context, pool *pgxpool.Pool, m Month) error {
	part := "outbox_" + m.Label // outbox_2027_03, from the job's own month list
	var stuck bool
	err := pool.QueryRow(ctx,
		fmt.Sprintf("SELECT EXISTS(SELECT 1 FROM %s WHERE published_at IS NULL)", part)).Scan(&stuck)
	if err != nil {
		return fmt.Errorf("check %s: %w", part, err)
	}
	if stuck {
		return fmt.Errorf("%s still has unpublished events", part) // alert; don't hide them in the archive
	}
	if _, err := pool.Exec(ctx, "ALTER TABLE outbox DETACH PARTITION "+part+" CONCURRENTLY"); err != nil {
		return fmt.Errorf("detach %s: %w", part, err)
	}
	if _, err := pool.Exec(ctx, fmt.Sprintf(
		"ALTER TABLE event_archive ATTACH PARTITION %s FOR VALUES FROM (%s) TO (%s)", part, m.Start, m.End)); err != nil {
		return fmt.Errorf("attach %s: %w", part, err)
	}
	_, err = pool.Exec(ctx, fmt.Sprintf("ALTER TABLE %s RENAME TO event_archive_%s", part, m.Label))
	return err
}
```

1. **Unpublished events stop the move.** A 90-day-old event that was never published is a bug, and moving it would hide it from the relay for good.
2. **`DETACH ... CONCURRENTLY`** doesn't block inserts into the outbox. It can't run inside a transaction, so these are separate statements. It also leaves a check constraint matching the month on the detached table, so the attach to `event_archive` doesn't scan it either.
3. **If the job dies between steps**, the next night finds the month in an in-between state. Before anything else, it finishes an interrupted detach with `ALTER TABLE outbox DETACH PARTITION ... FINALIZE`, and attaches any `outbox_` table that's no longer part of `outbox`.

The table names come from the job's own month list, never from input, which is why building SQL from strings is safe here.

**Old archive months** follow the same idea one level down: after two years (the number written in `DECISIONS.md`), the month is copied out with `COPY ... TO STDOUT` into a compressed file in object storage ([[backend/frameworks/net-http/08-production/090-scaling-out-2|Scaling Out 2]]' MinIO), checked, and the partition dropped.

## Step 6: plans that skip months
<!-- bite: 2eeb3ad0-dad5-4bfc-8a13-68a7e4e4f85d -->

CQRS 2's replay reads `WHERE (occurred_at, id) > ($1, $2) ORDER BY occurred_at, id`. With partitions, Postgres can rule whole months out from `occurred_at` alone:

![On 10 June 2027, a replay of the last 7 days reads only June's partition; the last 30 days read May and June; a query with no occurred_at condition must read every partition](../../../images/nh-partition-prune.svg)

Check it with `EXPLAIN` (Indexes and Query Plans 1): a replay from 3 June shows a scan of `outbox_2027_06` only. Run the same query with `WHERE id = $1` and no date, and the plan lists every partition, which is rule 3 from step 2, seen in a plan. Add `AND occurred_at > now() - interval '90 days'` to lookups by id, and only the recent months are read.

## The Go in this lesson
<!-- bite: d59a1b4b-b3a3-44fb-9e94-de9a66a80dc0 -->

1. **`fmt.Sprintf` for names, `$1` for values**: SQL parameters can only stand for values, never for table names, so the partition name is built with `Sprintf` — safe here only because every piece comes from the job's own month list, never from input.
2. **`SELECT EXISTS(...)` scanned into a bool**: one row, true or false, instead of counting rows in Go.
3. **`type Month struct` from `time.Date` and `AddDate(0, 1, 0)`**: one month's label and bounds, made by a small function from a date and tested on its own for December → January (`2006_01` formats the label).

## Your project so far
<!-- bite: 57e15042-cb67-4115-b254-f2c3d640a905 -->

```text
mama-put/
├── DECISIONS.md                         ← partitioned by month in UTC; move after 90 days; archive kept 2 years
├── migrations/
│   ├── 017j_outbox_partition_prep.sql   ← NEW: unique (id, occurred_at), CHECK before 2027 (no transaction)
│   ├── 017k_outbox_partitioned.sql      ← NEW: partitioned outbox, old table attached, Jan and Feb
│   └── 017l_event_archive_partitioned.sql ← NEW: event_archive matches
└── internal/outbox/
    └── months.go                        ← NEW: Month, moveMonth (the daily outbox-months handler in cmd/worker calls it)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 03f2971c-6a90-4525-ad32-55b00aab4ce7 -->

1. **Partitioning a table because it's big.** Partition when old rows leave together. `orders` would get slower, not faster.
2. **Forgetting to make next month.** Every insert in that month fails. Make them ahead, and alert when you haven't.
3. **A default partition "just in case".** It blocks making the months whose rows it holds, and stops a concurrent detach.
4. **Attaching without a validated check.** Postgres then scans the whole table under a lock to prove the rows fit.
5. **Moving a month that still has unpublished events.** They vanish from the relay. Check first, and alert.

## Check your understanding
<!-- bite: 0d5f69ca-0edc-42e6-9656-c5ce7b987df7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="e66e721d" -->
   Mama Put keeps 90 days of events in the outbox, and a month moves once its newest possible event is more than 90 days old. On which date does the April 2027 partition (1–30 April) move to `event_archive`?

   - [x] 30 July 2027
   - [ ] 1 July 2027
   - [ ] 29 July 2027
   - [ ] 1 August 2027

   <details><summary>Answer</summary>

   30 July. April's newest event can be on 30 April; 30 April + 90 days is 29 July, so on the 29th it's exactly 90 days old, and on 30 July it's 91, more than 90.

   </details>

2. <!-- q: mcq id="7d9e2280" -->
   On 10 June 2027 the outbox has partitions for March, April, May and June. A replay asks for events since 15 May. Which partitions does Postgres read?

   - [x] May and June
   - [ ] June only
   - [ ] April, May and June
   - [ ] All four

   <details><summary>Answer</summary>

   May and June. Events since 15 May can only be in the May and June partitions, so pruning skips March and April.

   </details>

3. <!-- q: open id="9ceafe23" -->
   Why does migration `017j` add the check `occurred_at < '2027-01-01 00:00+00'` and validate it, before `033` attaches the old table?

   <details><summary>Answer</summary>

   Attaching a table as the partition "everything before 2027" requires every row to really be before 2027. Without a check Postgres proves that by scanning the whole table while holding a lock, so writes wait. With a validated check, it already knows, and the attach is instant. Validating reads the rows too, but `VALIDATE CONSTRAINT` lets inserts continue while it does.

   </details>

4. <!-- q: mcq id="2fcbfb53" -->
   It's 2 August and nobody made the August partition. What happens when Ada places an order?

   - [x] The order fails, because its `order.placed` event has no partition to go in
   - [ ] The event goes into July's partition
   - [ ] The event is dropped, but the order succeeds
   - [ ] Postgres makes the August partition automatically

   <details><summary>Answer</summary>

   The order fails. The event is written in the same transaction as the order (that's the outbox's whole point), and a row with no matching partition is an error, so the whole transaction rolls back. That's why months are made from the 20th, and an alert fires on the 25th.

   </details>

5. <!-- q: open id="57c02ca6" -->
   Why isn't `orders` partitioned by month, even with 500,000 rows?

   <details><summary>Answer</summary>

   Most order queries look up by `id` or by customer with no date, so every one would have to read every partition; unique keys and the foreign keys from payments, ledger entries and deliveries would have to include the date; and old orders don't leave the table together. The table's queries are already fast with Indexes and Query Plans 1 and 2's indexes. Partitioning pays off for tables like the outbox, where data is shaped by time and old months leave all at once.

   </details>

## Practice
<!-- bite: de69b383-6d9c-4b90-a685-e1fd5914d221 -->

1. Write `017j`, `017k` and `017l`, and run them against a copy of your database with the 500,000-order seed ([[backend/frameworks/net-http/03-designing-the-api-properly/020-indexes-and-query-plans-1|Indexes and Query Plans 1]]) while k6's smoke test writes orders.
2. Check with `\d+ outbox` in `psql` that the partitions and their ranges are as expected.
3. Write the `outbox-months` handler and `monthOf` with a unit test for the month and date arithmetic, including the year changing.
4. Make a fake old month to move: a partition for March 2026, with a few published events, then run the task and check they're in `event_archive`.
5. Compare `EXPLAIN` for a replay from a recent date with a lookup by `id` alone.

**Done when** the migrations run with no failed requests in the smoke test; `SELECT tableoid::regclass, count(*) FROM outbox GROUP BY 1` shows rows in the right partitions; the task moves an old month with no rows copied (its `pg_class.oid` is the same before and after) and refuses a month with an unpublished event; and the replay's plan lists only the partitions it needs.

## Before moving on
<!-- bite: f1c5542c-d26f-4db3-b68a-974a6967f9c3 -->

The outbox now grows month by month and lets go of months whole: made ahead, moved by detaching and attaching, checked before moving, and skipped by queries that say when. And you know why `orders` stays as it is.

That's the data side scaled: three API copies, a replica for reads, and tables that age well. Next, CI and deployment: getting all of this onto a real server, built and checked by a pipeline.

**Next:** [[backend/frameworks/net-http/08-production/093-ci-and-deployment-1|CI and Deployment 1: A Pipeline That Checks Every Change]]. GitHub Actions with type-checks and real-database tests, a protected `main`, and images tagged by commit.

## Related
<!-- bite: b4c40cd2-e490-44c4-9c0c-2c1117f2a42d -->

- [[backend/06-data-modelling/05-partitioning-1/index|Partitioning 1]] in the core: one table a month
- [[backend/06-data-modelling/06-partitioning-2/index|Partitioning 2]] in the core: dropping a month, and the rules that come with it
- [[backend/06-data-modelling/09-sharding-1/index|Sharding 1]] in the core: when one server isn't enough
- [[backend/frameworks/net-http/08-production/091-read-replicas-and-partitioning-1|Previous: Read Replicas and Partitioning 1]]

## About this lesson
<!-- bite: 493db1de-880e-40d0-b3d2-a461812ac1a9 -->

- **Not run yet:** written on 2026-12-12 from [[backend/frameworks/express/08-production/091-read-replicas-and-partitioning-2|Read Replicas and Partitioning 2 in Express]] in Go (the SQL is the same; the job is Go); not run. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 92, part 2 of 2 on read replicas and partitioning, in [[backend/frameworks/net-http/index|net/http]]. Covers what partitioning gives (moving data by the month) and when not to use it (`orders`), the three rules (unique keys include the partition key, every row needs a partition, queries without the key read all partitions), converting the outbox without copying (a concurrent unique index, a `NOT VALID` check validated while writes continue, attach with no scan, renames under `lock_timeout`), a partitioned `event_archive`, a daily scheduler entry that makes next month from the 20th and moves months more than 90 days old with `DETACH ... CONCURRENTLY` and `ATTACH` (refusing months with unpublished events, finishing interrupted detaches), archiving to object storage after two years, and partition pruning in plans.
- **History:** [[backend/frameworks/net-http/07-more-than-one-service/075-cqrs-2|CQRS 2]] named this lesson as the way to move whole months; this is it.
