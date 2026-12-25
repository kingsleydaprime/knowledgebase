---
id: 38d876e3-2cba-49ed-a714-f248786d1c08
---

# Operating It

**Operating Cassandra is reading its built-in instruments as gauges: `nodetool status` and `ring` for membership and placement, `tpstats` for thread pool pressure, `compactionstats` for merges pending, `tablestats` for per-table SSTable counts and sizes, the slow query log for statements over a duration threshold, and table warnings for oversized partitions and tombstone counts.**

## Before you start
<!-- bite: 2449a102-62e0-494c-bc22-9e0902745529 -->

You need:

- the modelled ring and tables from [[databases/engines/cassandra/08-backups-and-recovery|08 — Backups and Recovery]];
- the theory counterpart [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]] for total-work ranking and instrument windows. This lesson is Cassandra's own gauges: `nodetool` views, the slow query log, table statistics and the partition and tombstone warnings.

**After this lesson you will be able to:**
1. grow a modelled status-only partition for a year and say why the day bucket exists;
2. rank query shapes by total rows examined per day, not by the scariest single call;
3. read a compaction backlog as an inflow-minus-outflow subtraction;
4. name the instrument for each operating question, with its window stated.

**How to study it:** every number is a labelled Python model. Instruments are named in their real forms, and their live output shapes are queued for the live run rather than quoted as observed.

## What operating Cassandra is
<!-- bite: 381871fd-0687-4a61-8abc-ea60990d0240 -->

Cassandra tells you what it is doing if you ask the right instruments, so how do you find the hot partition, the scan eating the day and compaction falling behind? The server keeps these counters itself; your job is to ask in honest units, rank by total work, and act on the holder of the problem, whether that is a hot partition, a filtered scan or a compaction backlog. Java management extensions, written JMX, expose the same gauges to monitoring systems, named here and left to your stack's exporter choice on the live run.

## Think of it like this
<!-- bite: 142f85d6-985e-40f4-9d5c-339c8cd49215 -->

Think of the dashboard as Mama's pass at lunch. `tpstats` is the ticket rail: how many tickets are waiting at each station. Compaction stats are the washing-up pile: plates arriving faster than washing. The slow query log is the day's tally by dish: the dish that ate the most total labour minutes, not the one plate that took longest once. A hot partition is one station with every ticket in the kitchen pinned to it.

**Where the picture stops working.** A kitchen tally is written at close with a window everyone knows. Cassandra counters accumulate since node start or last reset, and a number without its window is a rumour. State the window when you quote a total, exactly as in the theory counterpart.

## Where we stopped
<!-- bite: 9c94a4ce-c4a5-4da0-a60f-33c692f9f550 -->

[[databases/engines/cassandra/08-backups-and-recovery|Lesson 08]] ended with snapshots linked, incrementals sized and a replacement streamed and repaired. This lesson turns the instruments on those same modelled tables and ring: first the partition that grows too well, then the scan arithmetic, then compaction inflow against outflow, then the instrument map itself.

## Terms used in this lesson
<!-- bite: fcc821a8-acd5-432c-8873-9bfa94232117 -->

1. **Hot partition**: This is a partition concentrating rows, reads or writes far beyond its ring neighbours, so its primary node carries a disproportionate load.
2. **Slow query log**: This is the node log of statements exceeding a configured duration threshold, with rows examined and partitions touched where the statement reports them.
3. **Pending compactions**: This is the count of merge tasks waiting or running, read in `compactionstats`; a rising backlog is inflow beating outflow.
4. **Table statistics**: This is the per-table view from `tablestats`: SSTable count, live and tombstone-dead space, and read and write counts since the window opened.
5. **Tombstone warning**: This is the log warning a wide partition read can emit when it encounters many tombstones, telling you the partition's deletes are taxing its reads.
6. **Total work**: This is rows examined multiplied by calls, per shape per day. Ranking by total work finds the shapes eating the day.

## 1. Hot partitions: the status-only trap counted
<!-- bite: e5b3e454-a74f-4289-9fff-c8905dc5968d -->

[[databases/engines/cassandra/02-modelling-the-data|Lesson 02]] put the day inside the orders partition key for one reason, counted here. Pending lands at a modelled 2 orders a day. Keyed by status alone, that partition holds $2 \times 365 = 730$ modelled rows after a year, every pending read wading deeper, all of it primarily on one node. Keyed by status and day, today's live bucket holds today's 2 pending orders, and last year's buckets are cold partitions other queries never touch. The general law: a partition key built from a value that only ever accumulates needs a time bucket inside it, or a remodel migration, [[databases/engines/cassandra/10-from-a-backend|lesson 10]]'s backfill, before the partition becomes the outage. The same warning applies to a celebrity customer in `customer_events` and a single mega-vendor in `menu_by_vendor`: watch per-partition sizes in table statistics, not just table totals.

## 2. Rank scans by total work
<!-- bite: 27d72dc5-80ca-45fb-800d-e46d986e29d7 -->

The slow query log tempts you to chase the single slowest statement. The theory counterpart's discipline applies unchanged: rank shapes by total work. A partition read examining 4 modelled rows on 10,000 calls a day examines $4 \times 10000 = 40000$ rows a day. A filtering scan examining 50,000 modelled rows on only 100 calls examines $50000 \times 100 = 5000000$ rows a day, 125 times the work, from the shape that looks rare. [[databases/engines/cassandra/03-querying|Lesson 03]]'s refusal exists to stop the second shape at write time; when it appears in the slow log anyway, usually through `ALLOW FILTERING` added under pressure, the fix is the remodel, not a faster scan.

## 3. Compaction backlog: inflow minus outflow
<!-- bite: 29b94bdb-0b21-4889-ad5d-7da1a027f545 -->

A node receiving modelled 10 flushes a day while completing 8 merges a day falls behind by $10 - 8 = 2$ tasks a day, 60 pending after 30 days. Reads then reconcile across more SSTables, latency tails stretch during merge bursts as the theory counterpart's LSM lesson warned, and `compactionstats` shows the pile plainly. The handles, in order: find why merges are slow or starved, from disk contention to throttling settings; rebalance load so flush inflow evens out; only then tune strategy, [[databases/engines/cassandra/06-how-it-stores-data|lesson 06]]'s size-tiered against leveled trade read against your measured read amplification. Pausing compaction to make reads fast today borrows against tomorrow at compound interest.

## 4. The instrument map, kept on one card
<!-- bite: 368c8b67-e922-4dca-80d3-8bdeada022c2 -->

Membership and ring share: `nodetool status` and `nodetool ring`. Thread pool pressure: `nodetool tpstats`. Merges pending and running: `nodetool compactionstats`. Per-table files and space: `nodetool tablestats`. Slow statements: the slow query log, quoted with its threshold and window. Node health events in the node log, from gossip flaps to dropped messages under overload. Each instrument answers its question in section order in the final worked example, and every one of them is queued for its live output shape on 5.0 rather than quoted from observation here.

## Worked example 1: one year in a status-only partition
<!-- bite: dbb4ace6-0446-43e1-80a4-b09c5bf7fcc6 -->

**Formula.** Rows in an accumulating partition $=$ rows per day $\times$ days accumulated. A bucketed partition holds one bucket at a time.

**Knowns:** pending at a modelled 2 orders a day, for 365 days, with no bucket in the key. Today's bucket in the modelled design holds the same 2 orders.

**Want:** year-end status-only size, against today's bucket size $= ?$

## Worked example 1 continued: one year in a status-only partition
<!-- bite: 2b3f2204-deb0-491e-a4e5-5595e89d04c7 -->

**Put in the values:**

- Status only: $2 \times 365 = \mathbf{730}$ modelled rows in the one pending partition.
- Status and day: $\mathbf{2}$ modelled rows in today's live bucket.

The ratio is the design lesson of [[databases/engines/cassandra/02-modelling-the-data|lesson 02]] with a year's interest: $730$ against $2$, concentration of reads and primary load on one node in the first design, a day-sized tray in the second. Modelled counts, asserted in the script; a live pending partition's measured size is a `tablestats` and partition-size exercise on the live run.

![A modelled status-only pending partition grows to 730 rows in a year against 2 in a day bucket.](images/cass-09-hot-partition.svg)

## Worked example 2: ranking shapes by total work
<!-- bite: b938175b-d3f7-4652-9e2e-d1c3d44445cc -->

**Formula.** Total rows examined per day $=$ rows examined per call $\times$ calls per day. Rank descending by that total.

**Knowns:** shape A, a partition read examining 4 modelled rows on 10,000 calls a day. Shape B, a filtering scan examining 50,000 modelled rows on 100 calls a day.

**Want:** each daily total, and the ranking $= ?$

## Worked example 2 continued: ranking shapes by total work
<!-- bite: 1dec3d03-6ff7-44f0-90b3-928d6ebe7f6d -->

**Put in the values:**

- Shape A: $4 \times 10000 = \mathbf{40000}$ rows a day.
- Shape B: $50000 \times 100 = \mathbf{5000000}$ rows a day.

Shape B does $\mathbf{125}$ times the daily work of shape A while being called one hundredth as often. Ranking by single-call latency would chase shape A's worst moment; ranking by total work, the slow log's proper use, sends you to remodel shape B, [[databases/engines/cassandra/03-querying|lesson 03]]'s fix applied at operating scale.

![Modelled daily rows examined rank a rare filtering scan far above a frequent partition read.](images/cass-09-scan-totals.svg)

## Worked example 3: the compaction backlog subtraction
<!-- bite: 616d4f17-c836-44ab-845b-947bee4ee6c6 -->

**Formula.** Backlog change per day $=$ flushes in $-$ merges completed. Accumulated backlog $=$ daily change $\times$ days, while the rates hold.

**Knowns:** modelled inflow 10 flushes a day, modelled outflow 8 merges a day, sustained 30 days.

**Want:** daily change, and backlog at day 30 $= ?$

## Worked example 3 continued: the compaction backlog subtraction
<!-- bite: 701ca2cd-1892-47a5-ad53-e326e4e8233e -->

**Put in the values:** daily change $= 10 - 8 = \mathbf{2}$ tasks a day behind. After 30 days: $2 \times 30 = \mathbf{60}$ pending modelled tasks. Read `compactionstats` for the real pile, and notice what the pile costs reads meanwhile: more SSTables reconciled per partition read, [[databases/engines/cassandra/06-how-it-stores-data|lesson 06]]'s layered cost compounding because the merges that would thin the layers are the ones falling behind.

![A modelled compaction backlog grows by two tasks a day to sixty pending after thirty days.](images/cass-09-compaction-backlog.svg)

## Worked example 4: which instrument answers which question
<!-- bite: 9b9b2cd6-7bd8-4e09-8e72-90e7a54e34db -->

**Formula.** Match each operating question to its instrument, in the order section 4 lists them: slow statement, pending merges, pool pressure, node state.

**Knowns:** four questions from a modelled lunch incident: one statement took seconds, merges look piled up, reads queue, and nobody is sure a node is up.

**Want:** the four instruments named $= ?$

## Worked example 4 continued: which instrument answers which question
<!-- bite: e668b39f-ca8d-4926-8345-cf67d976c32b -->

**Put in the values:** the slow statement lives in the $\mathbf{slow\ query\ log}$, quoted with its duration threshold. The pile lives in $\mathbf{compactionstats}$ via `nodetool`. The queue lives in $\mathbf{tpstats}$ via `nodetool`. Node state lives in $\mathbf{nodetool\ status}$. Modelled shapes, real instrument names: the live run records each output's layout on 5.0, and the habit that survives every version is stating the window and threshold beside any number you quote from them.

![Four operating questions matched to the slow query log, compaction stats, tpstats and nodetool status.](images/cass-09-instruments.svg)

## Common pitfalls
<!-- bite: 491ffc9a-9e6a-4512-bb5c-f53d749d75f6 -->

1. **Letting a status-only partition grow for a year.** Accumulating keys need time buckets, [[databases/engines/cassandra/02-modelling-the-data|lesson 02]]. Worked example 1 counts the interest at 730 modelled rows.
2. **Chasing the slowest single statement.** Rank by total work, worked example 2. Rare scans at 5,000,000 modelled rows a day outrank frequent cheap reads.
3. **Pausing compaction to fix latency today.** The backlog compounds and reads pay it with interest, worked example 3.
4. **Quoting counters without windows.** Since-start totals and since-reset totals are different numbers answering different questions. State the window.
5. **Tuning thresholds before reading instruments.** Alerting on tombstone warnings and slow logs beats guessing; measure the partition sizes first.
6. **Treating `ALLOW FILTERING` appearances as harmless.** Each one in the slow log is [[databases/engines/cassandra/03-querying|lesson 03]]'s scan with a production address. Remodel the question.

## Limits: where operating bends
<!-- bite: 39ca4c70-c34d-4bc1-977b-273d81318dad -->

- **Instruments are per node.** Cluster stories are assembled from node gauges; one node's calm does not clear another's hotspot.
- **Log-shaped numbers vary by version.** Layouts of `nodetool` output are queued for the live run on 5.0; meanings are stable, columns may move.
- **Backlog arithmetic assumes steady rates.** Flush inflow follows your write pattern, which follows lunch rushes including yours.
- **JMX exposure is a security decision.** Management gauges belong on private networks with access control, [[databases/engines/cassandra/01-installing-cassandra-and-connecting|lesson 01]]'s port discipline applied to monitoring.

## Check your understanding
<!-- bite: d509330d-4775-4086-9ac6-e4faf7ee58ff -->

Try each one before you open the answer.

1. <!-- q: mcq id="135b87d6" -->
   Which instrument shows merges pending on a node?

   - [ ] The slow query log
   - [x] `compactionstats` via `nodetool`
   - [ ] `DESCRIBE KEYSPACES`
   - [ ] The commit log segment count alone

   <details><summary>Answer</summary>

   `compactionstats`, section 4. The modelled pile behind it grows at 2 tasks a day in worked example 3.
   </details>

2. <!-- q: exact id="0991c56a" answer="730" -->
   Pending at 2 modelled orders a day accumulates in a status-only partition for 365 days. How many rows at year end?

   <details><summary>Answer</summary>

   730 rows: $2 \times 365 = 730$, worked example 1.
   </details>

3. <!-- q: open id="19666fed" -->
   A rare filtering scan examines 50,000 rows on 100 calls a day. Why does it outrank a partition read called 10,000 times a day?

   <details><summary>Answer</summary>

   Model answer: by total work. The scan examines $50000 \times 100 = 5000000$ modelled rows a day against the read's $4 \times 10000 = 40000$, worked example 2.
   </details>

4. <!-- q: exact id="c0264113" answer="60" -->
   Compaction completes 8 merges a day against 10 flushes a day for 30 days. How many tasks are pending at day 30?

   <details><summary>Answer</summary>

   60 tasks: $(10 - 8) \times 30 = 60$, worked example 3.
   </details>

5. <!-- q: open id="62ef18a2" -->
   You quote a `tablestats` tombstone count in an incident channel with no window attached. What is missing, and why does it matter?

   <details><summary>Answer</summary>

   Model answer: the window over which the counters accumulated, since start or since reset. Without it the number cannot be compared with yesterday's, section 4's discipline.
   </details>

## Check your understanding: worked problems
<!-- bite: 38f0f2a7-9dfb-4a21-9fa1-29e6f35bf0fe -->

Fresh incidents, same subtractions.

1. <!-- q: exact id="8b86f988" answer="40000" -->
   A partition read examines 4 modelled rows on 10,000 calls a day. How many rows does it examine daily?

   <details><summary>Answer</summary>

   40000: $4 \times 10000 = 40000$, worked example 2's shape A.
   </details>

2. <!-- q: open id="60b8be2d" -->
   A scan examines 20,000 modelled rows on 50 calls a day, against the shape A total above. Which ranks higher by total work, and by how much?

   <details><summary>Answer</summary>

   Model answer: the scan, at $20000 \times 50 = 1000000$ rows a day, against 40000, which is 25 times the work. Rank by the product, not by call count.
   </details>

3. <!-- q: exact id="09cfae4f" answer="2" -->
   Flush inflow is 10 a day and merges complete 8 a day. What is the daily backlog change?

   <details><summary>Answer</summary>

   2 tasks a day behind: $10 - 8 = 2$, worked example 3.
   </details>

4. <!-- q: open id="d88b0e9b" -->
   A pending partition without a day bucket holds 730 modelled rows after a year. Name the modelling fix and its lesson.

   <details><summary>Answer</summary>

   Model answer: remodel to status and day, the [[databases/engines/cassandra/02-modelling-the-data|lesson 02]] bucket, backfilled as [[databases/engines/cassandra/10-from-a-backend|lesson 10]] teaches. Today's live bucket then holds 2 modelled rows.
   </details>

## Practice: run the instruments
<!-- bite: de615721-30b3-4c0f-afdd-2e79540680c5 -->

1. On your modelled or live ring, run `nodetool tablestats` and find one table's SSTable count. Compare the shape with [[databases/engines/cassandra/06-how-it-stores-data|lesson 06]]'s layered files.
2. Run `nodetool compactionstats` and `nodetool tpstats` during a small write burst. Record pending merges before and after, predicting the inflow-minus-outflow direction.
3. Run one `ALLOW FILTERING` scan deliberately, then find it in the slow query log with its threshold. Compute its daily total work from your call guess.
4. Write the hot-partition watch list for Mama Put: pending status, celebrity customer, mega-vendor. State each one's bucket or split before it grows.

**Done when** your sheet shows a backlog subtraction with a window, a total-work ranking naming the scan first, and the instrument for each quoted number written beside it.

## Before moving on
<!-- bite: 47e03f4e-fa66-48e8-a794-2a12cd4784c4 -->

You are ready for the next note when you can, without looking:

- count an accumulating partition's year of growth;
- rank shapes by daily total rows examined;
- name the instrument and window for an operating question.

**Recap:** operating Cassandra is reading gauges honestly: a status-only pending partition grows to 730 modelled rows in a year against a day bucket's 2, a rare scan examines 5,000,000 modelled rows a day against a frequent read's 40,000, and compaction falls behind at 2 modelled tasks a day to 60 pending in a month unless inflow and outflow are faced directly.

**Previous:** [[databases/engines/cassandra/08-backups-and-recovery|08 — Backups and Recovery]].

**Next:** [[databases/engines/cassandra/10-from-a-backend|10 — From a Backend]]. An application spends all of it: driver pools, prepared statements, and the schema migrations Cassandra makes you earn the hard way.

## Related
<!-- bite: 3a85eb0a-7f18-4a4e-bd4a-ac22cf8db0d7 -->

- Theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]].
- Storage the gauges watch: [[databases/engines/cassandra/06-how-it-stores-data|06 — How It Stores Data]].
- Subject home: [[databases/engines/cassandra/index|Cassandra]].

## About this lesson
<!-- bite: 79ef31ac-2395-4759-8a59-fd26105d7c35 -->

**Level:** Intermediate. Part of the Cassandra subject. Covers hot partitions counted at 730 modelled rows a year without a day bucket, total-work ranking at 5,000,000 against 40,000 modelled rows a day, compaction backlog inflow-minus-outflow at 60 pending after 30 modelled days, and the `nodetool` instrument map. Folded in spirit from [[databases/35-operating-a-database-1|Operating a Database]]: total-time ranking and window honesty carried over, Cassandra gauges taught in their own names. **Written, not run:** no `nodetool` view, slow log entry or tombstone warning was observed on a server while writing; instrument names are real, output layouts are queued for the live run on 5.0, and every count is a Python model asserted in the diagram script.
