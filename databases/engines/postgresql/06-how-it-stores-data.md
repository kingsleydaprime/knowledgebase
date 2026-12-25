---
id: 09f2b334-2065-4b65-93b6-47499183d2c8
---

# How It Stores Data

**Storage in PostgreSQL is three cooperating parts: the heap, where rows live in 8192-byte pages in write order; the write-ahead log (WAL), an append-only record of every change, written and flushed before the commit is acknowledged; and checkpointing plus VACUUM, the background work that writes dirty pages to disk and reclaims space from dead row versions.**

## Before you start
<!-- bite: 431c2482-1615-4b51-a6d2-b39f9dd507e4 -->

You need:

- the seeded tables from [[databases/engines/postgresql/05-transactions-and-concurrency|05 — Transactions and Concurrency]], plus permission to experiment on a throwaway table;
- the theory counterparts [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]] for pages and [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]] for why a log comes before a page. This lesson is PostgreSQL's own machinery: heap, WAL, LSNs, checkpoints, HOT updates and VACUUM as commands you can run.

**After this lesson you will be able to:**
1. read a table's page count and size, and convert pages to bytes yourself;
2. measure WAL growth from one insert with `pg_current_wal_lsn()` and `pg_wal_lsn_diff`;
3. show bloat after scattered deletes, why plain `VACUUM` reuses space without shrinking the file, and what `VACUUM FULL` pays to shrink it;
4. tell a HOT update from a non-HOT update in `pg_stat_user_tables`, and say why indexed columns decide.

**How to study it:** every number here comes from a named table you build in the lesson. Build it, measure it, then delete it.

## What storage in PostgreSQL is
<!-- bite: 326c716b-063a-4f95-8a90-c19d82f2eccb -->

PostgreSQL writes every change to a log before it trusts memory, so how do heap pages, the WAL, checkpoints and VACUUM divide the work of keeping data safe and small? A log sequence number, or LSN, names a byte position in the WAL, so "how much log did that make" is a subtraction. Updates never overwrite a row in place for other readers: the old version stays until no snapshot can see it, and VACUUM is what eventually marks that space free.

## Think of it like this
<!-- bite: a1305595-a7b0-4b65-ba30-b0d9ac2f9b9a -->

Think of the WAL as Mama's order pad by the phone. Every order is written in the pad before the kitchen acts on it, in ink, in order. The heap is the kitchen's stacked plates: fast to pile, slower to tidy. A checkpoint is carrying dirty plates to the sink in a batch; VACUUM is washing up, finding broken plates and stacking the good ones again.

**Where the picture stops working.** Paper is written once. WAL records can be replayed, recycled after a checkpoint passes them, and shipped to replicas, which is [[databases/engines/postgresql/07-replication-and-scaling|lesson 07]]. And a broken plate in the heap is not removed by washing up alone if good plates sit scattered around it; that tale is worked example 2.

## Where we stopped
<!-- bite: 7c7799e4-3009-433e-ae34-0f5a255f9705 -->

[[databases/engines/postgresql/05-transactions-and-concurrency|Lesson 05]] ended with snapshots and versions in the air: row versions created by each update, held alive for readers. This lesson goes one level down and looks at those versions physically, on a fresh throwaway table `heap_demo`, plus the counters on the real `dishes` table.

## Terms used in this lesson
<!-- bite: c11508f4-e8b2-4409-ae30-b625d7809b90 -->

1. **Page**: This is the fixed 8192-byte block PostgreSQL reads and writes as a unit (`SHOW block_size` on scratch answered 8192). Heap size is pages times block size.
2. **Heap**: This is a table's main storage area: its rows laid out across pages. `pg_relation_size` reports the heap alone; `pg_total_relation_size` adds indexes and side files.
3. **WAL**: This stands for write-ahead log. It is the sequential log of changes, flushed to disk before a commit is acknowledged, and replayed after a crash to rebuild memory's state.
4. **LSN**: This stands for log sequence number. It is a WAL byte position written like `0/2CE07D0`; subtracting two LSNs with `pg_wal_lsn_diff` gives bytes of log between them.
5. **Checkpoint**: This is the moment PostgreSQL writes all dirty pages to disk, bounding how much WAL must be replayed after a crash. `CHECKPOINT` runs one on demand.
6. **Dead tuple**: This is an old row version no snapshot can see any more, left in a page until VACUUM marks its space reusable. Dead tuples are bloat until reclaimed.
7. **HOT update**: This stands for heap-only tuple update. When an update touches no indexed column and the new version fits on the same page, only the heap changes; no index gains an entry.

## 1. Pages first: measure the heap
<!-- bite: a4495d53-cef2-4fba-b4b8-eeebfaa0b07e -->

```sql
DROP TABLE IF EXISTS heap_demo;
CREATE TABLE heap_demo (id integer PRIMARY KEY, note text NOT NULL, filler text NOT NULL);
INSERT INTO heap_demo
SELECT g, 'note ' || g, repeat('x', 100) FROM generate_series(1, 10000) g;
VACUUM ANALYZE heap_demo;
SELECT pg_size_pretty(pg_relation_size('heap_demo')) AS heap,
       (SELECT relpages FROM pg_class WHERE relname = 'heap_demo') AS pages;
```

Scratch answered 1456 kB over 182 pages. Check the built-in arithmetic: $182 \times 8192 = 1490944$ bytes, which is the printed 1456 kB rounded by `pg_size_pretty`. If a size ever surprises you, this multiplication either explains it or finds a second relation hiding in the total.

## 2. WAL before pages: the write path
<!-- bite: 2418db78-04bf-490b-a944-fb79d37b4aa8 -->

The rule from the theory counterpart, in PostgreSQL's own order: change the page in memory, append the WAL record, flush the log, acknowledge the commit, and let a later checkpoint write the page. One measurement makes it tangible:

```sql
SELECT pg_current_wal_lsn() AS lsn_before \gset
INSERT INTO dishes (name, price_naira, portions_left) VALUES ('WAL probe', 1000, 5);
SELECT pg_wal_lsn_diff(pg_current_wal_lsn(), :'lsn_before'::pg_lsn) AS bytes_between;
```

Scratch measured **224 bytes** between `0/2CE07D0` and `0/2CE08B0` for one small insert (the difference is $0xE0 = 224$ in hex). A whole 8192-byte page will eventually be written at checkpoint, but the commit only ever waited for 224 bytes of sequential log. Group commit batches those flushes across concurrent commits, which is why a busy server still commits fast.

Settings worth verifying rather than trusting, all checked on scratch: `wal_level` answered `replica`, `archive_mode` answered `off` on the plain scratch server ([[databases/engines/postgresql/08-backups-and-recovery|lesson 08]] turns it on), `max_wal_size` stood at 1GB, `checkpoint_timeout` at 5min, and `wal_segment_size` at 16MB. Quote your own `SHOW` output in production work; these are scratch defaults, not promises.

## 3. VACUUM: reclaim space, not necessarily shrinkage
<!-- bite: db33cb72-58e9-4868-9441-db2a14b638c1 -->

Plain `VACUUM` walks pages, marks dead tuples' space reusable for future inserts, updates visibility information, and truncates empty pages at the end of the file. It does not rewrite live rows. Delete scattered rows (every row whose id is not a multiple of 10) and the file keeps all 182 pages after `VACUUM`, because live rows sit on every page. Reclaim and shrinkage are different verbs, and confusing them is the classic bloat misunderstanding worked example 2 measures.

`VACUUM FULL` rewrites the whole table into a new file, taking an `ACCESS EXCLUSIVE` lock for the duration. It shrinks; it also blocks all reads and writes while it runs. On a live orders table that lock is how a tidy-up becomes an outage, which [[databases/engines/postgresql/09-operating-it|lesson 09]] returns to.

Autovacuum runs the plain form automatically, triggered by thresholds verified on scratch: `autovacuum_vacuum_threshold` 50 dead tuples plus `autovacuum_vacuum_scale_factor` 0.2 of the table size (analyze uses 50 and 0.1). A table with 1000 rows therefore needs about $50 + 0.2 \times 1000 = 250$ dead tuples before autovacuum wakes for it, by the usual threshold-plus-scale shape.

## 4. HOT updates: when indexes stay out of it
<!-- bite: a16de4e6-d2e3-4e4b-a804-72bd23218386 -->

An update creates a new row version. If no indexed column changes and the new version fits on the same page, PostgreSQL chains the versions inside the heap only: a HOT update, and no index is touched. Update an indexed column, and every index must gain an entry for the new version.

The counters prove it. On scratch, `dishes` showed `n_tup_upd` and `n_tup_hot_upd` at 27 and 27 after portions-only updates. After creating an index on `name` and updating `name`, the counters moved to 28 and **27**: the update counted, the HOT count did not. Two practical corollaries: frequent updates to unindexed columns are cheap in index maintenance, and adding an index on a hot column makes its updates pay full price. One measurement caveat, verified on scratch: `pg_stat_user_tables` counters can lag a moment behind because statistics are gathered asynchronously; a fresh session a breath later shows the settled numbers.

`fillfactor`, a per-table storage parameter (70 percent in the author's probe), leaves free space on each page when a table is rewritten, buying room for HOT chains. It is a table-rewrite-time choice, not a live knob, so it belongs in a migration, not in a midnight fix.

## Worked example 1: one insert, 224 bytes of WAL
<!-- bite: 8ea51438-a5c5-42a5-b8d9-150c925c9548 -->

**Formula.** Bytes of log for a change $=$ end LSN $-$ start LSN, computed by `pg_wal_lsn_diff(after, before)`.

**Knowns:** scratch start `0/2CE07D0`, end `0/2CE08B0`, for inserting one small dish row.

**Want:** the difference $= ?$

## Worked example 1 continued: one insert, 224 bytes of WAL
<!-- bite: 4a8afcc2-23ad-4895-ac9c-3451f38bc98b -->

**Put in the values**, converting the hex tails one subtraction at a time:

- End tail: $0x2CE08B0$.
- Start tail: $0x2CE07D0$.
- Difference: $0x2CE08B0 - 0x2CE07D0 = 0xE0$.
- $0xE0 = \mathbf{224}$ bytes.

The scratch query answered `bytes_between = 224`, agreeing with the hand subtraction. Compare the commitment: the page is 8192 bytes, yet the commit waited on 224 bytes of log. That ratio, log first and pages later, is the entire durability design of the theory counterpart, measured.

![One small insert measured in WAL: the log position moves 224 bytes between the readings.](images/pg-06-wal-lsn.svg)

## Worked example 2: bloat that VACUUM reuses but does not shrink
<!-- bite: 4c27864e-a469-44a3-a37b-7499114d8899 -->

**Formula.** Heap bytes $=$ pages $\times$ block size. Shrinkage ratio $=$ pages before $\div$ pages after a rewrite.

**Knowns:** `heap_demo` starts at 182 pages and 1456 kB with 10000 rows. Deleting 9000 scattered rows leaves 1000 live rows on all 182 pages.

**Want:** size after plain `VACUUM`, and after `VACUUM FULL` $= ?$

## Worked example 2 continued: bloat that VACUUM reuses but does not shrink
<!-- bite: 97bed31c-21da-48a5-b80f-35d4c2e7180d -->

**Put in the values:**

- After scattered deletes, before vacuum: $182 \times 8192 = 1490944$ bytes, printed as $\mathbf{1456\ kB}$.
- After plain `VACUUM`: still $\mathbf{182}$ pages and 1456 kB, because live rows remain on every page; the space is marked reusable, the file is not shorter. `pg_stat_user_tables` then showed 1000 live and 0 dead tuples.
- After `VACUUM FULL`: $\mathbf{19}$ pages, $19 \times 8192 = 155648$ bytes, printed as $\mathbf{152\ kB}$, for the same 1000 live rows.
- Shrinkage: $182 / 19 = \mathbf{9.58}$ times fewer pages.

Scratch printed exactly 182, 182, then 19. The lesson: if a table's file size is the complaint, plain VACUUM is the wrong-shaped tool unless the dead space sits at the file's end, where truncation can act. Rewriting live tables belongs in a planned window with the lock understood, or in an online rebuild pattern, never as a reflex.

![Heap pages for 1000 live rows: 182 before and after plain VACUUM, then 19 after VACUUM FULL rewrites the table.](images/pg-06-heap-pages.svg)

## Worked example 3: HOT or not, read off the counters
<!-- bite: 38f3748a-d3fe-4790-85f1-87e707a3d0f5 -->

**Formula.** HOT share $=$ `n_tup_hot_upd` $\div$ `n_tup_upd`, read in a fresh session after the updates settle. An update to an indexed column increments only the denominator.

**Knowns:** scratch `dishes` stood at 27 total updates and 27 HOT updates after portions-only changes. One `name` update followed, with an index on `name` present.

**Want:** both counters after, and the HOT share $= ?$

## Worked example 3 continued: HOT or not, read off the counters
<!-- bite: 270b8798-462b-4b39-b80c-6a9f5faa9021 -->

**Put in the values:**

- Before: total $27$, HOT $27$.
- After one indexed `name` update: total $27 + 1 = \mathbf{28}$, HOT $\mathbf{27}$ (unchanged).
- HOT share: $27 / 28 = 0.964$, about 96 percent, with the one non-HOT update visible as the gap.

Scratch showed exactly 28 and 27. The gap between the two counters is your non-HOT count, and on a busy table a growing gap is index maintenance being billed per update, which is a finding, not a curiosity.

![Update counters on scratch: 28 total updates against 27 HOT updates after one indexed-column change.](images/pg-06-hot-counters.svg)

## Worked example 4: the autovacuum threshold arithmetic
<!-- bite: 2aa5801e-e730-4b8d-b5df-7f831fd8be68 -->

**Formula.** Autovacuum wakes for a table when dead tuples exceed threshold plus scale times live size: $\text{trigger} = 50 + 0.2 \times \text{rows}$ on scratch defaults.

**Knowns:** scratch settings threshold 50, scale factor 0.2. Table sizes to test: `dishes` with 6 rows, and a hypothetical 1,000,000-row orders table.

**Want:** each trigger $= ?$

## Worked example 4 continued: the autovacuum threshold arithmetic
<!-- bite: e72d1b1c-bc61-40f9-abf6-5839583a431d -->

**Put in the values:**

- For `dishes`: $50 + 0.2 \times 6 = 50 + 1.2 = 51.2$, so about $\mathbf{52}$ dead tuples would trigger it, though a 6-row table rarely accumulates them between manual vacuums.
- For 1,000,000 rows: $0.2 \times 1000000 = 200000$, then $200000 + 50 = \mathbf{200050}$ dead tuples before autovacuum schedules that table.

The scale term is the lesson: big tables are allowed proportionally more dead versions, which is why a huge orders table can carry six figures of bloat while still being "normal". If that bloat is your problem, the knobs are per-table threshold and scale overrides set deliberately, not a global panic.

![A write in four movements: change the page in memory, append the WAL record, acknowledge the commit, and write pages at checkpoint later.](images/pg-06-write-path.svg)

## Common pitfalls
<!-- bite: 3de8e23c-0ba0-46b9-88c9-d9463870c937 -->

1. **Expecting plain `VACUUM` to shrink the file.** It frees space for reuse and truncates only trailing empty pages. Scattered live rows keep every page, as example 2 showed.
2. **Running `VACUUM FULL` on a live hot table at midnight.** It takes an exclusive lock and rewrites; reads and writes wait for the whole rewrite.
3. **Reading `pg_stat_user_tables` in the same breath as the update.** Counters are gathered asynchronously and can lag by a moment; re-read in a fresh session.
4. **Blaming the heap for an index's size.** `pg_relation_size` is the heap; `pg_total_relation_size` includes indexes. Report which one you mean.
5. **Turning autovacuum off to "fix" slowness.** Dead versions then accumulate without bound and snapshots pin them longer. Tune thresholds per table instead.
6. **Updating indexed columns in hot paths unknowingly.** Each such update maintains every index. The HOT counters in example 3 are how you catch it.

## Limits: where storage choices bend
<!-- bite: 9fa5b077-28a4-4d07-987e-2357c1d5d159 -->

- **WAL is safety bought with disk and flushes.** `wal_level=replica` on scratch costs more log than the minimum; [[databases/engines/postgresql/07-replication-and-scaling|lesson 07]] needs it, [[databases/engines/postgresql/08-backups-and-recovery|lesson 08]] archives it, and the bill is always present.
- **Checkpoints trade crash replay time against write spikes.** A checkpoint every 5 minutes bounds replay; forcing them constantly moves the spikes, not removes them.
- **VACUUM cannot reclaim what a snapshot still sees.** One long transaction from [[databases/engines/postgresql/05-transactions-and-concurrency|lesson 05]] pins dead versions across the tables it touched.
- **fillfactor spends pages to buy HOT room.** Seventy percent packing wastes a third of every page until updates need it; it is a per-table bet, placed at rewrite time.

## Check your understanding
<!-- bite: d085f13d-051a-4e15-9438-b5f433821521 -->

Try each one before you open the answer.

1. <!-- q: exact id="2d9ff511" answer="1490944" accept="1,490,944" -->
   A heap holds 182 pages of 8192 bytes. How many bytes is that?

   <details><summary>Answer</summary>

   1490944 bytes, the multiplication from worked example 2, printed by the server as 1456 kB.
   </details>

2. <!-- q: mcq id="f67f3bb7" -->
   After scattered deletes and a plain `VACUUM`, what happened to the heap file of 182 pages holding 1000 live rows?

   - [x] Still 182 pages; the space is reusable but the file did not shrink
   - [ ] It shrank to 19 pages immediately
   - [ ] It grew by one page per vacuum
   - [ ] The rows were deleted from disk

   <details><summary>Answer</summary>

   Still 182 pages on scratch. Plain VACUUM marks dead space reusable; only a rewrite (or trailing truncation) shortens the file.
   </details>

3. <!-- q: open id="16fb90ee" -->
   Why does a commit wait for the WAL flush but not for the heap page write?

   <details><summary>Answer</summary>

   Model answer: because the WAL record alone can reconstruct the change after a crash by replay, so durability is satisfied by the sequential log flush (224 bytes in worked example 1). The page reaches disk later at checkpoint.
   </details>

4. <!-- q: exact id="a2dd82c0" answer="27" -->
   After one indexed-column update, `n_tup_hot_upd` stayed at what scratch value while `n_tup_upd` rose to 28?

   <details><summary>Answer</summary>

   27. The gap between the counters is the non-HOT count, as in worked example 3.
   </details>

5. <!-- q: open id="3898856b" -->
   A long-open transaction from [[databases/engines/postgresql/05-transactions-and-concurrency|lesson 05]] is running. What does it do to VACUUM's reclaiming, and where would you see it?

   <details><summary>Answer</summary>

   Model answer: versions its snapshot can still see cannot be reclaimed, so dead tuples accumulate on tables it touched. `n_dead_tup` in `pg_stat_user_tables` staying high across vacuums is the symptom.
   </details>

## Check your understanding: worked problems
<!-- bite: 994a5b10-1b35-46e3-9750-7d6d0d27c1c5 -->

Fresh tables, same arithmetic.

1. <!-- q: exact id="5c147bbd" answer="200050" accept="200,050" -->
   With threshold 50 and scale factor 0.2, at how many dead tuples does autovacuum trigger on a 1,000,000-row table?

   <details><summary>Answer</summary>

   200050: first $0.2 \times 1000000 = 200000$, then $200000 + 50 = 200050$, as in worked example 4.
   </details>

2. <!-- q: exact id="51eff284" answer="155648" accept="155,648" -->
   A rewritten table occupies 19 pages. How many bytes is that at 8192 bytes a page?

   <details><summary>Answer</summary>

   155648 bytes ($19 \times 8192$), printed as 152 kB in worked example 2.
   </details>

3. <!-- q: open id="69e3a892" -->
   `pg_relation_size` says 1456 kB and `pg_total_relation_size` says 6088 kB for a table with one index. What does the difference contain, and which query settles it?

   <details><summary>Answer</summary>

   Model answer: indexes and any toast or visibility storage beside the heap; the scratch `orders_big` pair was 4944 kB heap against 6088 kB total with its primary key. `pg_stat_user_indexes` lists each index's size to settle the split.
   </details>

4. <!-- q: exact id="505845b8" answer="224" -->
   An LSN moves from `0/2CE07D0` to `0/2CE08B0`. How many WAL bytes is that, in the shape of worked example 1?

   <details><summary>Answer</summary>

   224 bytes: the hex tails differ by $0xE0$, which is 224 in decimal.
   </details>

## Practice: bloat, measured honestly
<!-- bite: 3b63f797-329e-4e72-90d2-308c8086ae3e -->

1. Build `heap_demo` with 10000 rows as in section 1 and record pages and `pg_size_pretty(pg_relation_size(...))`.
2. Delete 9000 scattered rows (keep every tenth id). Measure again, then `VACUUM`, then measure a third time.
3. Measure one insert's WAL bytes with the `\gset` pattern from section 2.
4. On `dishes`, run two portions-only updates, wait a breath, and read both update counters in a fresh session; then add a `name` index, update one name, and read them again. Drop the index afterwards.

**Done when** your sheet shows 182 pages surviving plain VACUUM and becoming 19 only after a rewrite you ran on the throwaway table, one measured WAL byte count for one insert, and one counter pair where HOT stayed flat while total rose.

## Before moving on
<!-- bite: 2a08aabc-1ed5-407d-8d2c-b5dae5503e3b -->

You are ready for the next note when you can, without looking:

- convert pages to bytes and back;
- narrate log-first, checkpoint-later, with an LSN subtraction;
- separate reclaiming space from shrinking a file, and HOT from non-HOT.

**Recap:** the heap holds versions in 8192-byte pages, the WAL (224 bytes for one small insert on scratch) buys durability before pages move, checkpoints bound replay, VACUUM reclaims without necessarily shrinking, and indexed columns decide whether an update is HOT.

**Previous:** [[databases/engines/postgresql/05-transactions-and-concurrency|05 — Transactions and Concurrency]].

**Next:** [[databases/engines/postgresql/07-replication-and-scaling|07 — Replication and Scaling]]. The WAL you just measured gets shipped to other machines, twice, in two different ways.

## Related
<!-- bite: eeda13e8-b85d-4ec5-a132-bd15a3aa3475 -->

- Theory counterparts: [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]] and [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]].
- [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]] for why dead versions exist at all.
- Next in this subject: [[databases/engines/postgresql/07-replication-and-scaling|07 — Replication and Scaling]].

## About this lesson
<!-- bite: 2246a877-75de-4524-a4bd-87aeeb3be8fa -->

**Level:** Intermediate. Part of the PostgreSQL subject. Covers heap pages and size arithmetic, the WAL write path with LSN measurement, checkpoints, plain VACUUM versus VACUUM FULL on a measured bloat table (182 pages and 1456 kB surviving plain VACUUM, 19 pages and 152 kB after a rewrite on scratch), HOT updates read from `pg_stat_user_tables`, autovacuum threshold arithmetic, and fillfactor. Settings quoted (block size 8192, wal_level replica, archive_mode off, wal_segment_size 16MB, autovacuum threshold 50 and scale 0.2) were read from scratch PostgreSQL 16.14 `pg_settings`; lesson commands pin `postgres:17`, and your own `SHOW` output is the authority for your server.
