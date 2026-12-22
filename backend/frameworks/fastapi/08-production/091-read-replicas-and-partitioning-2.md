---
id: 74bffd7f-5b43-4ddd-b88f-c794f4b3eb61
---

# Read Replicas and Partitioning 2: One Table a Month

**Partitioning means splitting one logical table into several physical tables (partitions) by a key — here, calendar months of `occurred_at` — so the database touches only the months a query needs, and old months can be detached, archived or dropped whole.**

## Before you start
<!-- bite: b59c8e08-5b47-4665-88d4-8e148ec0b02c -->

You should have the outbox as history from [[backend/frameworks/fastapi/07-more-than-one-service/062-splitting-out-a-microservice-2|Splitting Out a Microservice 2]] and [[backend/frameworks/fastapi/07-more-than-one-service/074-cqrs-2|CQRS 2]], the migration runner's `-- migrate: no-transaction` flag from [[backend/frameworks/fastapi/03-designing-the-api-properly/020-indexes-and-query-plans-2|Indexes and Query Plans 2]], and Background Jobs 3's timetable machinery.

After this lesson you will be able to:

1. Say which tables deserve partitioning (large, time-shaped, old rows cold) and which don't.
2. Convert the outbox in place: concurrent unique index, an unvalidated check + validate, attach the old table as the first partition, swap names in one short transaction.
3. Run the monthly lifecycle as a daily timetable job: create next month by the 20th, detach months older than 90 days once fully published — `DETACH CONCURRENTLY` on a dedicated connection, never inside a transaction.

## What partitioning is
<!-- bite: 7e9e7a8a-83bd-4a10-838f-9b5937a4129b -->

The outbox keeps every event Mama Put has ever published — by design, since CQRS 2. A few hundred thousand rows is nothing today. In two years it won't be. So how does a table age gracefully, one month at a time, without ever stopping writes? Queries with the partition key prune the rest away; the table still answers as one table to every statement that names it.

This is part 2 of 2. Here: which tables earn it, the rules it imposes, converting the outbox without copying it, and the monthly lifecycle job.

## Where we stopped
<!-- bite: 285f392a-b686-44c3-b826-efc2b6a29627 -->

CQRS 2 made the outbox the event history: never deleted, 90 days kept hot, older months archived by a monthly copy job. It works. It also means the relay's unpublished-rows scan and replay's history walks share one ever-growing table — and the monthly copy job is a `DELETE`+`INSERT` that rewrites what partitioning would simply detach.

## Think of it like this
<!-- bite: 6ab7642a-ef39-48bd-b4a7-1c140df14699 -->

Mama's order books are one book per month, shelved in a row. "Last Tuesday's orders?" — one shelf pulled down. "Every order ever?" — the whole row, and nobody asks that during lunch. When a month is safely past, its book moves to the storeroom whole: no copying pages, no re-shelving loose leaves.

**Where the picture stops working.** Books on shelves don't refuse a delivery because this month's shelf wasn't built. A partitioned table does exactly that: a row whose month has no partition is an error the *writer* pays for. Hence months made ahead, alarmed on by the 25th.

## Terms used in this lesson
<!-- bite: 50a90f91-369a-4d31-8724-92401604291c -->

1. **Partition**: This is one physical table holding one slice (one month) of the logical table's rows.
2. **Partition key**: This is the column the slices are cut by — `occurred_at` here. Every unique key must include it.
3. **Pruning**: This is Postgres ruling out whole partitions from a query's `WHERE` clause, so only relevant months are scanned.
4. **Attach / detach**: This is adding an existing table as a partition, or removing one whole — `DETACH CONCURRENTLY` doesn't block writes to the rest.
5. **Unvalidated constraint**: This is a constraint added instantly in its unvalidated form but validated in the background, so Postgres can prove existing rows without holding writes.

## Step 1: which tables are worth it
<!-- bite: bb76c863-38d9-4fbe-b1cd-6df43e263c3e -->

Partition a table when it is **large, shaped by time, and its old rows go cold** together. Mama Put's outbox is exactly that: append-only, read mostly by recent time, moved after 90 days. `event_archive` is the same.

`orders` isn't, even at 500,000 rows. Most of its queries ask by `id` or by customer, with no date, and every one of them would have to look in **every** partition. Payments, ledger entries and deliveries point at orders with foreign keys, and those get awkward when the key must include a date. Indexes 1–2's indexes already make its queries fast. If `orders` ever needs splitting, it'll be by customer across servers (sharding), and that's a much bigger step.

## Step 2: the rules that come with it
<!-- bite: b3aa0cb1-5558-4abe-aceb-765f1e4bc023 -->

Three rules come with partitioning in Postgres, and each changes something:

1. **Every unique key must include the partition key.** The outbox's primary key is `id`; a partitioned outbox can only promise `(id, occurred_at)` is unique. Ids are random UUIDs, so two the same is not a real risk, and consumers already deduplicate by `id` (Splitting Out 3).
2. **Every row needs a partition.** An event in a month with no partition is refused with an error, and the order that wrote it fails. So months are made ahead of time (Step 5), and an alert fires if next month doesn't exist by the 25th. There's no catch-all **default** partition: it would hold rows from months that then can't be made, and it stops Step 5's detach.
3. **Queries without the key read every partition.** The relay's `WHERE published_at IS NULL` is fine (each partition has its small partial index, and old ones are empty). Anything that looks an event up by `id` alone should also say roughly when.

## Step 3: getting ready, while writes continue
<!-- bite: ef80653c-c4ee-40e9-aac4-3da12fc122cd -->

You can't turn an existing table into a partitioned one in place. But you can make a **new** partitioned table and attach the old one as its first partition, holding everything up to a date, with no copying. The date must be after every row now in the table and every row written until the switch: in December 2026, that's **1 January 2027**.

`api/migrations/028_outbox_partition_prep.sql` (the API sequence continues after `027_token_version.sql`; one statement per flagged file, the batch-4 runner rule):

```sql
-- migrate: no-transaction
CREATE UNIQUE INDEX CONCURRENTLY outbox_id_occurred_idx ON outbox (id, occurred_at);
ALTER TABLE outbox ADD CONSTRAINT outbox_id_occurred_key UNIQUE USING INDEX outbox_id_occurred_idx;
ALTER TABLE outbox ADD CONSTRAINT outbox_before_2027 CHECK (occurred_at < '2027-01-01 00:00+00') NOT VALID;
ALTER TABLE outbox VALIDATE CONSTRAINT outbox_before_2027;
```

1. **The unique index**, built without blocking writes (Indexes 2's `CONCURRENTLY`), becomes the `(id, occurred_at)` constraint the partitioned table will need.
2. **Add unvalidated, then validate**: adding the check is instant; validating reads every row but lets inserts carry on. Once it's valid, Postgres **knows** every row is before 2027, so attaching won't need to scan them again.
3. **Bounds in UTC** (`+00`): partitions are calendar months in UTC. Lagos is an hour ahead, which doesn't matter for keeping 90 days. (Event *days* for humans stay Lagos in CQRS read models; partition bounds are machine months.)

## Step 4: the switch, in one short transaction
<!-- bite: 4dbc00f0-7809-4cd1-a071-579b205ab820 -->

`api/migrations/029_outbox_partitioned.sql`:

```sql
SET lock_timeout = '2s';

CREATE TABLE outbox_p (
  id            uuid        NOT NULL DEFAULT gen_random_uuid(),
  type          text        NOT NULL,
  version       integer     NOT NULL,
  data          jsonb       NOT NULL,
  occurred_at   timestamptz NOT NULL DEFAULT now(),
  published_at  timestamptz,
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

![Turning the outbox into a partitioned table in December without copying it: add a CHECK that every row is before 1 January 2027 (checked once, while writes continue), make a new partitioned table, attach the old table as the partition for everything before January (no scan, thanks to the CHECK), add the January and February partitions, then swap the names in one short transaction](../../../images/fa-partition-prune.svg)

Why it's quick: the attach finds the validated check and skips the scan, and it finds indexes on the old table matching the new table's (Splitting Out 2's partial index, CQRS 2's history index, and Step 3's unique one) and reuses them instead of building new ones. The renames need a brief exclusive lock. **`lock_timeout`** is the safety: if the relay is holding a lock, the migration gives up after 2 seconds instead of queueing every new order behind it. Run it again a moment later.

Every piece of code says `outbox`, and after the renames `outbox` is the partitioned table, so nothing else changes. `030_event_archive_partitioned.sql` gives `event_archive` the same columns, the same unique `(id, occurred_at)` and `PARTITION BY RANGE (occurred_at)`. If yours already holds rows, convert it with the same three moves.

## Step 5: months made ahead, months moved on — the daily timetable job
<!-- bite: 5effa41a-e214-4788-82f0-17dd2f62bc0d -->

CQRS 2's monthly copy job is replaced by one daily task in Background Jobs 3's scheduler, `outbox-months`, at 03:00 Lagos with `once_per_slot`. It does two things.

**Make next month.** From the 20th, if next month's partition doesn't exist, create it (`CREATE TABLE IF NOT EXISTS outbox_2027_07 PARTITION OF outbox FOR VALUES FROM (...) TO (...)`). A gauge, `outbox_months_ahead`, says how many future months exist; an alert fires if it's 0 on the 25th. Running daily means a missed night is no problem.

**Move months older than 90 days.** A month moves once its **newest** possible event is more than 90 days old. March 2027 ends on 31 March, and 31 March + 90 days is 29 June, so March moves on 30 June:

```python
async def move_month(conn, month_start: date) -> None:
    label = month_start.strftime("%Y_%m")
    part = f"outbox_{label}"
    stuck = await conn.fetchval(f"SELECT 1 FROM {part} WHERE published_at IS NULL LIMIT 1")
    if stuck:
        raise RuntimeError(f"{part} still has unpublished events")       # alert; don't hide them in the archive
    await conn.execute(f"ALTER TABLE outbox DETACH PARTITION {part} CONCURRENTLY")
    await conn.execute(f"ALTER TABLE event_archive ATTACH PARTITION {part} FOR VALUES FROM ('{month_start.isoformat()}') TO ('{add_one_month(month_start).isoformat()}')")
    await conn.execute(f"ALTER TABLE {part} RENAME TO event_archive_{label}")
```

1. **Unpublished events stop the move.** A 90-day-old event that was never published is a bug, and moving it would hide it from the relay for good.
2. **`DETACH ... CONCURRENTLY`** doesn't block inserts into the outbox. It can't run inside a transaction — and in asyncpg neither can it run on a *pooled* connection carelessly: the job runs it on a **dedicated connection** (the Real-time Updates 1 `LISTEN` honesty, again: some statements need a connection whose state and transaction status are entirely ours), as separate statements, never wrapped in `async with conn.transaction()`. It also leaves a check constraint matching the month on the detached table, so the attach to `event_archive` doesn't scan it either.
3. **If the job dies between steps**, the next night finds the month in an in-between state. Before anything else, it finishes an interrupted detach with `ALTER TABLE outbox DETACH PARTITION ... FINALIZE`, and attaches any `outbox_` table that's no longer part of `outbox`.

The table names come from the job's own month list, never from input — which is why building SQL from strings is safe here (asyncpg parameters can only stand for values, never identifiers; the names are code-generated from dates).

**Old archive months** follow the same idea one level down: after two years (the number written in `DECISIONS.md`), the month is copied out with `COPY ... TO STDOUT` into a compressed file in object storage (Scaling Out 2's MinIO/S3), checked, and the partition dropped.

## Step 6: plans that skip months
<!-- bite: 9d8f42e8-8a64-4d1b-ba32-a4027ebeb454 -->

CQRS 2's replay reads `WHERE (occurred_at, id) > ($1, $2) ORDER BY occurred_at, id`. With partitions, Postgres can rule whole months out from `occurred_at` alone:

![On 10 June 2027, a replay of the last 7 days reads only June's partition; the last 30 days read May and June (months_touched asserted: 7d=[2027_06], 30d=[2027_05, 2027_06], 90d=[2027_03..2027_06]); a query with no occurred_at condition must read every partition](../../../images/fa-partition-prune.svg)

Check it with `EXPLAIN` (Indexes 1): a replay from 3 June shows a scan of `outbox_2027_06` only. Run the same query with `WHERE id = $1` and no date, and the plan lists every partition — rule 3 from Step 2, seen in a plan. Add `AND occurred_at > now() - interval '90 days'` to lookups by id, and only the recent months are read.

## The Python in this lesson
<!-- bite: eccd6bcc-9f78-464b-82bc-90bf4d48861a -->

1. **`CREATE UNIQUE INDEX CONCURRENTLY` under `-- migrate: no-transaction`**: the batch-4 runner flag exists for exactly this — index builds and partition detaches cannot run inside a transaction block, and the job honours that by construction.
2. **Unvalidated then validated**: instant enforcement for new rows, background validation for old ones; Postgres then *knows* the bound without rescanning at attach time.
3. **`DETACH PARTITION ... CONCURRENTLY` outside any transaction, on a dedicated connection**: the statement refuses transaction blocks (asyncpg would error), and a dedicated connection keeps its session state entirely ours — the `LISTEN` connection lesson, reused.
4. **Identifier construction from dates only**: `f"outbox_{label}"` where `label` is `strftime` output of a `date` the code computed — safe because the input space is twelve strings a year, never user data.
5. **The daily job on Background Jobs 3's slot machinery**: `once_per_slot` + Lagos 03:00 + dedupe key means one run per day however many workers tick, catch-up policy `once` — the scheduler lesson doing partition lifecycle with no new machinery.

## Your project so far
<!-- bite: 16f5e565-ca53-4ee4-b5ea-be612fd3262d -->

```text
mama-put/
├── DECISIONS.md                          ← 90 days hot, archive after, object storage after two years
└── api/
    ├── migrations/
    │   ├── 028_outbox_partition_prep.sql      ← NEW: concurrent unique index + CHECK NOT VALID/VALIDATE
    │   ├── 029_outbox_partitioned.sql         ← NEW: attach old table, Jan/Feb partitions, rename swap
    │   └── 030_event_archive_partitioned.sql  ← NEW: archive partitioned the same way
    └── app/jobs/
        └── outbox_months.py                 ← NEW: daily make-next-month / detach-old job (dedicated conn)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: da2159c9-c316-4f84-b044-1123a08a00ba -->

1. **A default partition.** It silently swallows mis-bound months, then can't be detached cleanly. No default: missing month must be a loud error, caught by the ahead-gauge.
2. **Unique keys without the partition key.** Postgres refuses them — `(id, occurred_at)` is the price of admission, and UUID randomness makes it free.
3. **Detaching inside a transaction (or on a pooled connection).** `DETACH CONCURRENTLY` forbids transaction blocks; pooled connections carry session state you don't own. Dedicated connection, separate statements.
4. **Moving months with unpublished rows.** That's hiding relay bugs in the archive. The stuck-check stops the move and alerts instead.
5. **Partitioning `orders` because it's big.** Id/customer queries without dates would scan every partition. Size alone isn't the criterion — shape by time is.

## Check your understanding
<!-- bite: 60e81384-60b3-4104-8c1c-c01d8cebd924 -->

Try each one before you open the answer.

1. <!-- q: exact id="b86d3b19" answer="30" -->
   March 2027's newest event is 31 March. With a 90-day retention, March moves on about which June date? (31 Mar + 90 days = 29 Jun; moves next day.)

   <details><summary>Answer</summary>

   30 June: a month moves once its *newest possible* event is more than 90 days old (31 Mar + 90 d = 29 Jun, so the daily job moves it on the 30th) — checked against unpublished rows first.

   </details>

2. <!-- q: open id="6b460277" -->
   Why does Step 3 add the check unvalidated and validate it *before* the attach, instead of letting the attach scan?

   <details><summary>Answer</summary>

   Validation runs while writes continue (instant add, background scan), and once valid, Postgres *knows* every row predates 2027 — so `ATTACH` skips its scan entirely and the switch transaction stays short. Without the pre-validated check, attach re-verifies every row under lock.

   </details>

3. <!-- q: mcq id="3aea549e" -->
   A replay query has no `occurred_at` condition (looks up by `id` alone). What does the plan do?

   - [x] Scans every partition
   - [ ] Uses the primary key index only, one partition
   - [ ] Errors until a date is added
   - [ ] Reads only the newest month

   <details><summary>Answer</summary>

   Every partition: pruning needs the partition key in the predicate. Rule 3's fix is including a coarse `occurred_at >` bound in by-id lookups.

   </details>

4. <!-- q: open id="d03728ba" -->
   Why must `DETACH PARTITION ... CONCURRENTLY` run on a dedicated asyncpg connection outside any transaction?

   <details><summary>Answer</summary>

   Concurrent detach is forbidden inside a transaction block (asyncpg's `async with conn.transaction()` would make Postgres refuse it), and a pooled connection's session state belongs to the pool's next borrower. A dedicated connection the job owns outright is the honest equivalent of the `LISTEN` connection: some statements need a connection whose state is entirely ours.

   </details>

5. <!-- q: gap id="604f26d8" answers="partition key|occurred_at" -->
   Every unique key on a partitioned table must include the ___ — here, `occurred_at` — so the outbox's becomes `(id, occurred_at)`.

   <details><summary>Answer</summary>

   The **partition key**. Postgres can only enforce uniqueness within a partition unless the key spans partitions; including `occurred_at` makes `(id, occurred_at)` the enforceable promise (UUID collision risk being negligible).

   </details>

## Practice
<!-- bite: 08ed0eb6-fef4-4a61-b04e-61a5b46ba30a -->

1. Run migrations 028–030 on a staging copy with the relay running; time the switch transaction.
2. Run the daily job manually for a synthetic old month; verify attach/detach, the unpublished guard, and the ahead-gauge alert firing when next month is dropped in staging.

**Done when** the switch completes inside its `lock_timeout` with orders flowing throughout (relay lag flat in metrics); a by-id lookup without a date shows all partitions in `EXPLAIN` and the bounded version shows one; a month with an unpublished row refuses to move and alerts; and the ahead-gauge reads 0→1 around the 25th drill.

## Before moving on
<!-- bite: fe2a5f63-745c-4229-881e-52152b43c1d9 -->

The outbox now ages by the month: pruned reads, whole-month detaches, archive partitions — history kept, hot table small, writes never blocked by the bookkeeping.

That closes Part 7's data work. Next, the pipeline that checks every change and ships it: CI first, then DNS/TLS, then the deploy itself over SSH — and what makes each step safe to run on a Friday.

**Next:** [[backend/frameworks/fastapi/08-production/092-ci-and-deployment-1|CI and Deployment 1: A Pipeline That Checks Every Change]]. GitHub Actions with type-checks and real-database tests, a protected `main`, and images tagged by commit.

## Related
<!-- bite: 5fde6151-1b54-4d1a-97b5-7beb13ce1273 -->

- [[backend/frameworks/fastapi/08-production/090-read-replicas-and-partitioning-1|Previous: Read Replicas and Partitioning 1]]
- [[backend/frameworks/fastapi/03-designing-the-api-properly/020-indexes-and-query-plans-2|Indexes and Query Plans 2]] — `CONCURRENTLY` and the runner's no-transaction flag
- [[backend/frameworks/fastapi/07-more-than-one-service/074-cqrs-2|CQRS 2]] — the replay whose plans Step 6 prunes

## About this lesson
<!-- bite: a3200d8a-b385-487e-b0ee-70e9adc6cb17 -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/091-read-replicas-and-partitioning-2|Read Replicas and Partitioning 2]] in FastAPI/asyncpg idiom, and not run. Adaptations pinned: only the outbox (and its archive) partitions — large, time-shaped, cold-going-old — while `orders` stays unpartitioned (id/customer queries would scan every partition); conversion follows the no-copy path (`CREATE UNIQUE INDEX CONCURRENTLY` under the batch-4 runner's `-- migrate: no-transaction` flag, an unvalidated check + `VALIDATE` so attach skips its scan, new partitioned table with the old table attached as the pre-2027 partition, name swap under `lock_timeout='2s'`); the monthly lifecycle is a daily Background Jobs 3 timetable job (`once_per_slot`, 03:00 Lagos) making next month ahead (alert at zero future months on the 25th) and detaching months once their newest event is >90 days old **and fully published** — `DETACH CONCURRENTLY` asserted to run on a dedicated asyncpg connection outside any transaction (the `LISTEN`-connection honesty from Real-time Updates 1), with `FINALIZE` recovery for interrupted detaches. Migrations `028_outbox_partition_prep.sql`, `029_outbox_partitioned.sql`, `030_event_archive_partitioned.sql` continue the API sequence after `027_token_version.sql`. Pruning assertions (7d→June only, 30d→May+June on 10 Jun 2027) come from the shared Express model. Live-check risks: attach index-matching behaviour against this subject's existing partial/history indexes, `lock_timeout` interplay with relay claims, `FINALIZE` semantics for interrupted concurrent detaches, and partition-boundary correctness across leap Februaries.
- **Level:** Intermediate → Advanced. Lesson 91, part 2 of 2 on read replicas and partitioning, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers which tables deserve partitioning, the unique-key/no-default/pruning rules, converting the outbox with concurrent index + validated CHECK + attach + rename swap, the daily make/detach timetable job on a dedicated connection, and plan shapes that skip months.
