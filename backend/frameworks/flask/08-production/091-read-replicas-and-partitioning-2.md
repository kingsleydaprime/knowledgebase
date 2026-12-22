---
id: e2ef79ef-5230-4428-84ed-48ae874c4f3f
---

# Read Replicas and Partitioning 2: One Table a Month

**Partitioning means splitting one logical table into several physical tables (partitions) by a key — here, calendar months of `occurred_at` — so the database touches only the months a query needs, and old months can be detached, archived or dropped whole.**

## Before you start
<!-- bite: 439a5caf-31d7-4c96-bdbf-8e9294c5374d -->

You should have the outbox as history from [[backend/frameworks/flask/07-more-than-one-service/062-splitting-out-a-microservice-2|Splitting Out a Microservice 2]] and [[backend/frameworks/flask/07-more-than-one-service/074-cqrs-2|CQRS 2]], the migration runner's `-- migrate: no-transaction` handling from [[backend/frameworks/flask/03-designing-the-api-properly/020-indexes-and-query-plans-2|Indexes and Query Plans 2]], and Background Jobs 3's timetable machinery.

After this lesson you will be able to:

1. Say which tables deserve partitioning (large, time-shaped, old rows cold) and which don't.
2. Convert the outbox in place: concurrent unique index, an unvalidated check + validate, attach the old table as the first partition, swap names in one short transaction.
3. Run the monthly lifecycle as a daily timetable job: create next month by the 20th, detach months older than 90 days once fully published — `DETACH CONCURRENTLY` on a dedicated autocommit connection, never inside a transaction.

## What partitioning is
<!-- bite: 5fb80eb6-ee4b-4139-b621-c03ff7c3ab45 -->

The outbox keeps every event Mama Put has ever published — by design, since CQRS 2. A few hundred thousand rows is nothing today. In two years it won't be. So how does a table age gracefully, one month at a time, without ever stopping writes? Queries with the partition key prune the rest away; the table still answers as one table to every statement that names it.

This is part 2 of 2. Here: which tables earn it, the rules it imposes, converting the outbox without copying it, and the monthly lifecycle job.

## Where we stopped
<!-- bite: 224e0d10-b85a-4c20-b409-f7b44b36e669 -->

CQRS 2 made the outbox the event history: never deleted, 90 days kept hot, older months archived by a monthly copy job. It works. It also means the relay's unpublished-rows scan and replay's history walks share one ever-growing table — and the monthly copy job is a `DELETE`+`INSERT` that rewrites what partitioning would simply detach.

## Think of it like this
<!-- bite: 88cdb009-f01f-4f85-842c-a9417bacac2d -->

Mama's order books are one book per month, shelved in a row. "Last Tuesday's orders?" — one shelf pulled down. "Every order ever?" — the whole row, and nobody asks that during lunch. When a month is safely past, its book moves to the storeroom whole: no copying pages, no re-shelving loose leaves.

**Where the picture stops working.** Books on shelves don't refuse a delivery because this month's shelf wasn't built. A partitioned table does exactly that: a row whose month has no partition is an error the *writer* pays for. Hence months made ahead, alarmed on by the 25th.

## Terms used in this lesson
<!-- bite: 856dcd73-2659-4169-bc31-3826c9bdb602 -->

1. **Partition**: This is one physical table holding one slice (one month) of the logical table's rows.
2. **Partition key**: This is the column the slices are cut by — `occurred_at` here. Every unique key must include it.
3. **Pruning**: This is Postgres ruling out whole partitions from a query's `WHERE` clause, so only relevant months are scanned.
4. **Attach / detach**: This is adding an existing table as a partition, or removing one whole — `DETACH CONCURRENTLY` doesn't block writes to the rest.
5. **Unvalidated constraint**: This is a constraint added instantly in its unvalidated form but validated in the background, so Postgres can prove existing rows without holding writes.

## Step 1: which tables are worth it
<!-- bite: 20be3dd2-a81c-49e1-81a9-395e93776fe0 -->

Partition a table when it is **large, shaped by time, and its old rows go cold** together. Mama Put's outbox is exactly that: append-only, read mostly by recent time, moved after 90 days. `event_archive` is the same.

`orders` isn't, even at 500,000 rows. Most of its queries ask by `id` or by customer, with no date, and every one of them would have to look in **every** partition. Payments, ledger entries and deliveries point at orders with foreign keys, and those get awkward when the key must include a date. Indexes 1–2's indexes already make its queries fast. If `orders` ever needs splitting, it'll be by customer across servers (sharding), and that's a much bigger step.

## Step 2: the rules that come with it
<!-- bite: 8ed73ff2-7166-44a9-bf74-ef22a0888253 -->

Three rules come with partitioning in Postgres, and each changes something:

1. **Every unique key must include the partition key.** The outbox's primary key is `id`; a partitioned outbox can only promise `(id, occurred_at)` is unique. Ids are random UUIDs, so two the same is not a real risk, and consumers already deduplicate by `id` (Splitting Out 3).
2. **Every row needs a partition.** An event in a month with no partition is refused with an error, and the order that wrote it fails. So months are made ahead of time (Step 5), and an alert fires if next month doesn't exist by the 25th. There's no catch-all **default** partition: it would hold rows from months that then can't be made, and it stops Step 5's detach.
3. **Queries without the key read every partition.** The relay's `WHERE published_at IS NULL` is fine (each partition has its small partial index, and old ones are empty). Anything that looks an event up by `id` alone should also say roughly when.

## Step 3: getting ready, while writes continue
<!-- bite: 0c78d20a-7347-40df-a723-6289eb809fa1 -->

You can't turn an existing table into a partitioned one in place. But you can make a **new** partitioned table and attach the old one as its first partition, holding everything up to a date, with no copying. The date must be after every row now in the table and every row written until the switch: in December 2026, that's **1 January 2027**.

`api/migrations/030_outbox_partition_prep.sql` — note the number: this subject's API sequence runs `028_password_resets`, `029_token_version` (Breaking It on Purpose 1), so the partitioning trio is 030–032 here, whatever number a sibling subject uses for the same moves:

```sql
-- migrate: no-transaction
CREATE UNIQUE INDEX CONCURRENTLY outbox_id_occurred_idx ON outbox (id, occurred_at);
ALTER TABLE outbox ADD CONSTRAINT outbox_id_occurred_key UNIQUE USING INDEX outbox_id_occurred_idx;
ALTER TABLE outbox ADD CONSTRAINT outbox_before_2027 CHECK (occurred_at < '2027-01-01 00:00+00') NOT VALID;
ALTER TABLE outbox VALIDATE CONSTRAINT outbox_before_2027;
```

1. **The unique index**, built without blocking writes (Indexes and Query Plans 2's `CONCURRENTLY`, under the runner's `-- migrate: no-transaction` flag that lesson added), becomes the `(id, occurred_at)` constraint the partitioned table will need.
2. **Add unvalidated, then validate**: adding the check is instant; validating reads every row but lets inserts carry on. Once it's valid, Postgres **knows** every row is before 2027, so attaching won't need to scan them again.
3. **Bounds in UTC** (`+00`): partitions are calendar months in UTC. Lagos is an hour ahead, which doesn't matter for keeping 90 days. (Event *days* for humans stay Lagos in CQRS read models; partition bounds are machine months.)

## Step 4: the switch, in one short transaction
<!-- bite: 848a2390-0f9e-4ad0-a886-594a8a98741e -->

`api/migrations/031_outbox_partitioned.sql`:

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

Why it's quick: the attach finds the validated check and skips the scan, and it finds indexes on the old table matching the new table's (Splitting Out 2's partial index, CQRS 2's history index, and Step 3's unique one) and reuses them instead of building new ones. The renames need a brief exclusive lock. **`lock_timeout`** is the safety: if the relay is holding a lock, the migration gives up after 2 seconds instead of queueing every new order behind it. Run it again a moment later.

Every piece of code says `outbox`, and after the renames `outbox` is the partitioned table, so nothing else changes. `032_event_archive_partitioned.sql` gives `event_archive` the same columns, the same unique `(id, occurred_at)` and `PARTITION BY RANGE (occurred_at)`. If yours already holds rows, convert it with the same three moves.

These exact statements were run in scratch against a local `postgres:16-alpine` while this lesson was written: the prep validated, the switch attached without copying (rows intact), January and February rows routed to their partitions, a March row was refused with "no partition of relation" until its partition existed, and the plans in Step 6 pruned as claimed. The lesson pins `postgres:17`; first run there is queued live.

## Seeing the switch without copying
<!-- bite: fe8d38cf-6b42-4851-98af-a2d08a540be5 -->

The four moves, in order.

![Turning the outbox into a partitioned table in December without copying it: add a unique index and a check that every row is before 1 January 2027 and validate the check while writes continue, make a new partitioned table, attach the old table as the partition for everything before January with no scan thanks to the check, add the January and February partitions, then swap the names in one short transaction guarded by a 2-second lock timeout.](../../../images/fl11b-partition-switch.svg)

## Step 5: months made ahead, months moved on — the daily timetable job
<!-- bite: 3eb5902d-0069-40d0-ad54-c5dd2f7118ac -->

CQRS 2's monthly copy job is replaced by one daily task in Background Jobs 3's scheduler, `outbox-months`, at 03:00 Lagos with one run per slot claimed in Postgres. It does two things.

**Make next month.** From the 20th, if next month's partition doesn't exist, create it (`CREATE TABLE IF NOT EXISTS outbox_2027_07 PARTITION OF outbox FOR VALUES FROM (...) TO (...)`). A gauge, `outbox_months_ahead`, says how many future months exist; an alert fires if it's 0 on the 25th. Running daily means a missed night is no problem.

**Move months older than 90 days.** A month moves once its **newest** possible event is more than 90 days old. March 2027 ends on 31 March, and 31 March + 90 days is 29 June, so March moves on 30 June:

```python
def move_month(pool, month_start: date) -> None:
    label = month_start.strftime("%Y_%m")
    part = f"outbox_{label}"
    with pool.connection() as conn:                      # pinned check-out, ours for the job
        stuck = conn.execute(
            f"SELECT 1 FROM {part} WHERE published_at IS NULL LIMIT 1").fetchone()
    if stuck:
        raise RuntimeError(f"{part} still has unpublished events")   # alert; don't hide them in the archive
    with pool.connection() as conn:                      # dedicated connection, autocommit
        conn.autocommit = True
        conn.execute(f"ALTER TABLE outbox DETACH PARTITION {part} CONCURRENTLY")
        conn.execute(
            f"ALTER TABLE event_archive ATTACH PARTITION {part} "
            f"FOR VALUES FROM ('{month_start.isoformat()}') TO ('{add_one_month(month_start).isoformat()}')")
        conn.execute(f"ALTER TABLE {part} RENAME TO event_archive_{label}")
```

1. **Unpublished events stop the move.** A 90-day-old event that was never published is a bug, and moving it would hide it from the relay for good.
2. **`DETACH ... CONCURRENTLY`** doesn't block inserts into the outbox — and it **cannot run inside a transaction block**. In this subject that means the job's own checked-out connection with `autocommit` on, each statement separate, never polling a connection mid-transaction (the Real-time Updates 1 `LISTEN` honesty, again: some statements need a connection whose state is entirely ours). This exact shape — pool checkout, `conn.autocommit = True`, detach — was scratch-verified against a local Postgres with psycopg while writing. It also leaves a check constraint matching the month on the detached table, so the attach to `event_archive` doesn't scan it either (scratch-verified: the March partition attached and answered its row).
3. **If the job dies between steps**, the next night finds the month in an in-between state. Before anything else, it finishes an interrupted detach with `ALTER TABLE outbox DETACH PARTITION ... FINALIZE`, and attaches any `outbox_` table that's no longer part of `outbox`.

The table names come from the job's own month list, never from input — which is why building SQL from strings is safe here (psycopg parameters can only stand for values, never identifiers; the names are code-generated from dates).

**Old archive months** follow the same idea one level down: after two years (the number written in `DECISIONS.md`), the month is copied out with `COPY ... TO STDOUT` into a compressed file in object storage (Scaling Out 2's MinIO/S3), checked, and the partition dropped.

## Step 6: plans that skip months
<!-- bite: 6b50baaf-f7c5-41b4-b45e-99b1ebe31b59 -->

CQRS 2's replay reads `WHERE (occurred_at, id) > (%s, %s) ORDER BY occurred_at, id`. With partitions, Postgres can rule whole months out from `occurred_at` alone:

![On 10 June 2027 a replay of the last 7 days reads only the June 2027 partition; the last 30 days read May and June; the last 90 days read March to June; a query with no occurred_at condition must read every partition.](../../../images/fl11b-partition-prune.svg)

Check it with `EXPLAIN` (Indexes and Query Plans 1): a replay from 3 June shows a scan of `outbox_2027_06` only — scratch-verified above, plans and all. Run the same query with `WHERE id = %s` and no date, and the plan lists every partition — rule 3 from Step 2, seen in a plan. Add `AND occurred_at > now() - interval '90 days'` to lookups by id, and only the recent months are read. (The months-touched sets for 7/30/90 days on 10 June 2027 are asserted in this batch's diagram script.)

## The Python in this lesson
<!-- bite: c18b809b-5b49-4bb7-bc65-c276c392c6ce -->

1. **`CREATE UNIQUE INDEX CONCURRENTLY` under `-- migrate: no-transaction`**: the runner flag from Indexes and Query Plans 2 exists for exactly this — index builds and partition detaches cannot run inside a transaction block, and the job honours that by construction.
2. **Unvalidated then validated**: instant enforcement for new rows, background validation for old ones; Postgres then *knows* the bound without rescanning at attach time.
3. **`DETACH PARTITION ... CONCURRENTLY` on a dedicated autocommit connection**: psycopg refuses the concurrent form inside a transaction, so the job checks out one connection, sets `autocommit = True` on it (scratch-verified), and runs each statement on its own. A pooled connection borrowed mid-job by a transaction would carry state the statement forbids.
4. **Identifier construction from dates only**: `f"outbox_{label}"` where `label` is `strftime` output of a `date` the code computed — safe because the input space is twelve strings a year, never user data.
5. **The daily job on Background Jobs 3's slot machinery**: one run per slot claimed in Postgres + Lagos 03:00 + catch-up means one run per day however many workers tick — the scheduler lesson doing partition lifecycle with no new machinery.

## Your project so far
<!-- bite: d155e136-0b34-4845-bdfb-9f5dedb8821d -->

```text
mama-put/
├── DECISIONS.md                          ← 90 days hot, archive after, object storage after two years
└── api/
    ├── migrations/
    │   ├── 030_outbox_partition_prep.sql      ← NEW: concurrent unique index + CHECK NOT VALID/VALIDATE
    │   ├── 031_outbox_partitioned.sql         ← NEW: attach old table, Jan/Feb partitions, rename swap
    │   └── 032_event_archive_partitioned.sql  ← NEW: archive partitioned the same way
    └── app/jobs/
        └── outbox_months.py                   ← NEW: daily make-next-month / detach-old job (dedicated conn)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 70e68c34-9b32-4270-98ef-bd34fc95f33a -->

1. **A default partition.** It silently swallows mis-bound months, then can't be detached cleanly. No default: missing month must be a loud error, caught by the ahead-gauge.
2. **Unique keys without the partition key.** Postgres refuses them — `(id, occurred_at)` is the price of admission, and UUID randomness makes it free.
3. **Detaching inside a transaction.** `DETACH CONCURRENTLY` forbids transaction blocks; a pooled connection inside `with conn.transaction()`-style flow makes Postgres refuse it. Dedicated autocommit connection, separate statements.
4. **Moving months with unpublished rows.** That's hiding relay bugs in the archive. The stuck-check stops the move and alerts instead.
5. **Partitioning `orders` because it's big.** Id/customer queries without dates would scan every partition. Size alone isn't the criterion — shape by time is.

## Check your understanding
<!-- bite: cce71c54-3671-43ac-ab9c-e10c37385fc7 -->

Try each one before you open the answer.

1. <!-- q: exact id="2bbc2802" answer="30" -->
   March 2027's newest event is 31 March. With a 90-day retention, March moves on about which June date? (31 Mar + 90 days = 29 Jun; moves next day.)

   <details><summary>Answer</summary>

   30 June: a month moves once its *newest possible* event is more than 90 days old (31 Mar + 90 d = 29 Jun, so the daily job moves it on the 30th) — checked against unpublished rows first.

   </details>

2. <!-- q: open id="a09b966e" -->
   Why does Step 3 add the check unvalidated and validate it *before* the attach, instead of letting the attach scan?

   <details><summary>Answer</summary>

   Validation runs while writes continue (instant add, background scan), and once valid, Postgres *knows* every row predates 2027 — so `ATTACH` skips its scan entirely and the switch transaction stays short. Without the pre-validated check, attach re-verifies every row under lock.

   </details>

3. <!-- q: mcq id="fcd6bc13" -->
   A replay query has no `occurred_at` condition (looks up by `id` alone). What does the plan do?

   - [x] Scans every partition
   - [ ] Uses the primary key index only, one partition
   - [ ] Errors until a date is added
   - [ ] Reads only the newest month

   <details><summary>Answer</summary>

   Every partition: pruning needs the partition key in the predicate. Rule 3's fix is including a coarse `occurred_at >` bound in by-id lookups.

   </details>

4. <!-- q: open id="8b856680" -->
   Why must `DETACH PARTITION ... CONCURRENTLY` run on a dedicated autocommit connection rather than a pooled transactional one?

   <details><summary>Answer</summary>

   Concurrent detach is forbidden inside a transaction block, and psycopg's default pooled connections begin one implicitly. A dedicated checked-out connection with autocommit on — the `LISTEN` connection's lesson reused — is the honest equivalent: some statements need a connection whose state is entirely ours.

   </details>

5. <!-- q: gap id="63e620b0" answers="partition key|occurred_at" -->
   Every unique key on a partitioned table must include the ___ — here, `occurred_at` — so the outbox's becomes `(id, occurred_at)`.

   <details><summary>Answer</summary>

   The **partition key**. Postgres can only enforce uniqueness within a partition unless the key spans partitions; including `occurred_at` makes `(id, occurred_at)` the enforceable promise (UUID collision risk being negligible).

   </details>

## Practice
<!-- bite: bfa1ec31-60fc-4ea7-9cb4-24f82dd22ac2 -->

1. Run migrations 030–032 on a staging copy with the relay running; time the switch transaction.
2. Run the daily job manually for a synthetic old month; verify attach/detach, the unpublished guard, and the ahead-gauge alert firing when next month is dropped in staging.

**Done when** the switch completes inside its `lock_timeout` with orders flowing throughout (relay lag flat in metrics); a by-id lookup without a date shows all partitions in `EXPLAIN` and the bounded version shows one; a month with an unpublished row refuses to move and alerts; and the ahead-gauge reads 0→1 around the 25th drill.

## Before moving on
<!-- bite: fd63e1ab-d89a-4b93-a836-b9fefba7e925 -->

The outbox now ages by the month: pruned reads, whole-month detaches, archive partitions — history kept, hot table small, writes never blocked by the bookkeeping.

That closes Part 7's data work. Next, the pipeline that checks every change and ships it: CI first, then DNS/TLS, then the deploy itself over SSH — and what makes each step safe to run on a Friday.

**Next:** [[backend/frameworks/flask/08-production/092-ci-and-deployment-1|CI and Deployment 1: A Pipeline That Checks Every Change]]. GitHub Actions with type-checks and real-database tests, a protected `main`, and images tagged by commit.

## Related
<!-- bite: 8668a577-5b4c-4de0-9645-2e63ff3ae6d1 -->

- [[backend/frameworks/flask/08-production/090-read-replicas-and-partitioning-1|Previous: Read Replicas and Partitioning 1]]
- [[backend/frameworks/flask/03-designing-the-api-properly/020-indexes-and-query-plans-2|Indexes and Query Plans 2]] — `CONCURRENTLY` and the runner's no-transaction flag
- [[backend/frameworks/flask/07-more-than-one-service/074-cqrs-2|CQRS 2]] — the replay whose plans Step 6 prunes

## About this lesson
<!-- bite: e7fdf5aa-1d67-408b-9294-484b84dfbb0e -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/091-read-replicas-and-partitioning-2|Read Replicas and Partitioning 2]] in Flask idiom, and not run. Adaptations pinned: only the outbox (and its archive) partitions — large, time-shaped, cold-going-old — while `orders` stays unpartitioned (id/customer queries would scan every partition); conversion follows the no-copy path (`CREATE UNIQUE INDEX CONCURRENTLY` under the runner's `-- migrate: no-transaction` flag from Indexes and Query Plans 2, an unvalidated check + `VALIDATE` so attach skips its scan, new partitioned table with the old table attached as the pre-2027 partition, name swap under `lock_timeout='2s'`); migrations `030_outbox_partition_prep.sql`, `031_outbox_partitioned.sql`, `032_event_archive_partitioned.sql` continue this subject's sequence after `029_token_version.sql` (numbering differs from the sibling subjects' because the sequence is this subject's own, stated aloud); the monthly lifecycle is a daily Background Jobs 3 timetable job (one run per slot, 03:00 Lagos) making next month ahead (alert at zero future months on the 25th) and detaching months once their newest event is over 90 days old **and fully published** — `DETACH CONCURRENTLY` on a dedicated psycopg autocommit connection (scratch-verified with the installed psycopg 3.3.10 against a local Postgres) with `FINALIZE` recovery noted. The switch, routing, missing-month refusal, pruning plans and detach/attach were scratch-verified on `postgres:16-alpine` while writing; pins stay `postgres:17`. Pruning sets (7d→June only, 30d→May+June, 90d→March–June on 10 Jun 2027) and the 30 June move date are asserted in `scripts/diagrams/flask_batch11b.py`. Live risks queued: reproving the same plans on `postgres:17`, attach index-matching against this subject's existing partial/history indexes, `lock_timeout` interplay with relay claims, and partition-boundary correctness across leap Februaries. No new routes: the pin stays **63**.
- **Level:** Intermediate → Advanced. Lesson 91, part 2 of 2 on read replicas and partitioning, in [[backend/frameworks/flask/index|Flask]]. Covers which tables deserve partitioning, the unique-key/no-default/pruning rules, converting the outbox with concurrent index + validated CHECK + attach + rename swap, the daily make/detach timetable job on a dedicated autocommit connection, and plan shapes that skip months.
