---
id: 9f54aca3-1723-459d-a8f7-8ba2eee67d95
---

# Replication and Scaling

**Replication in SQLite is not a feature of the engine; it is something you build around the file, with the backup API or filesystem discipline, because the engine itself never sends a changed page anywhere.**

## Before you start
<!-- bite: 4a5df7fd-ff34-4e3d-a423-4cf8b2d2a8f4 -->

You need:

- the page and checkpoint mechanics from [[databases/engines/sqlite/06-how-it-stores-data|06 — How It Stores Data]], especially where committed WAL rows live;
- the theory counterpart [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]] for replication lag and read scaling in general. This lesson teaches what is true when the "cluster" is one file and its sidecars, and links back instead of repeating the theory.

**After this lesson you will be able to:**
1. prove that copying only the main file in WAL mode loses uncheckpointed commits, with counts;
2. copy safely two ways that were run on scratch: checkpoint-then-copy, and the backup API as a replica seed;
3. scale reads with extra connections and copies while keeping the single-writer rule;
4. describe Litestream's job (shipping wal frames to object storage) labelled as modelled and not run, with its lag arithmetic checked but its behaviour queued live.

**How to study it:** at each copy, predict the reopened row count before opening the copy. The gap between prediction and opening is the lesson.

## What replication in SQLite is
<!-- bite: cf02c149-42f8-4c51-8040-094eacc9c3c2 -->

SQLite has no built-in replication, so how do you copy a database safely, seed a read copy, and stay honest about tools like Litestream that were not run here? There is no primary to promote, no replica lag counter to read, and no log shipping built in. What exists: one writer process can hand a consistent snapshot to a copy through the backup API, files can be copied when they are quiet or checkpointed, readers can share the file in WAL mode, and external tools can watch the wal and ship its frames. Everything beyond the first two is named honestly below as modelled or not run.

## Think of it like this
<!-- bite: c32683f7-0237-4fa1-b4fa-4764b0a812ba -->

Think of the main file as the ledger book and the wal as loose sheets clipped in front of it ([[databases/engines/sqlite/06-how-it-stores-data|lesson 06]]). Copying the book while loose sheets are still clipped to it gives you yesterday's book, however many orders were taken today. A safe copy either waits while the clerk copies the sheets in (a checkpoint), copies the whole clipped bundle at a quiet moment, or asks the book itself for a clean reprint (the backup API).

**Where the picture stops working.** A reprint is a snapshot, not a subscription: the copy diverges from the source the instant the source writes again, and no engine mechanism reconciles them. Continuous tools such as Litestream exist to narrow that divergence by shipping wal frames as they land, but they are external programs watching your files, not a mode the engine switches on.

## Where we stopped
<!-- bite: 3c5fee16-6bcd-4669-8162-0d88077d4f65 -->

[[databases/engines/sqlite/06-how-it-stores-data|Lesson 06]] ended with a WAL file watched through checkpoints: a 432632-byte wal beside a 4096-byte main file, a PASSIVE checkpoint copying frames without truncating, and a TRUNCATE checkpoint leaving a zero-byte wal over a complete main file. This lesson spends that knowledge on copies: what a naive copy loses, what a safe copy keeps, and how far a reader fleet scales beside one writer.

## Terms used in this lesson
<!-- bite: 7decf6d5-6596-4561-b9df-15f35f6cbfa4 -->

1. **Replica seed**: This is a consistent copy made once, from which a read copy starts. Here it is made with the backup API; [[databases/engines/sqlite/08-backups-and-recovery|lesson 08]] teaches the same API for backups.
2. **Snapshot**: This is a copy frozen at one moment. It diverges from its source immediately upon the source's next write; a snapshot is not a subscription.
3. **Safe copy**: This is a copy taken at a moment when the file family is consistent: after a truncate checkpoint (main file complete, wal empty), or through the backup API, which reads a consistent snapshot itself.
4. **Lag**: This is how far behind a copy is, measured here in missing committed rows for file copies, and in seconds for the modelled frame-shipping arithmetic of worked example 4.
5. **Litestream**: This is an external tool that watches a SQLite wal file in WAL mode and streams its frames to object storage for backup and point-in-time-style restores. It is not part of SQLite, was not installed or run for this subject, and everything said about its timing below is labelled modelled.

## 1. The naive copy loses committed rows
<!-- bite: 5a7352a8-a832-4302-a147-17fe78583ec9 -->

Build a WAL table, commit 100 rows, checkpoint-truncate so the main file is complete, then commit 50 more rows and stop before any further checkpoint. Copy only the main file and open the copy:

```sql
PRAGMA journal_mode = WAL;
PRAGMA wal_checkpoint(TRUNCATE);
```

Scratch counted the reopened copy at $\mathbf{100}$ rows: the 50 newest commits sat in the `-wal` sidecar, which `shutil.copy` of the main file alone never took. After a TRUNCATE checkpoint (wal back to 0 bytes, main file complete), the identical copy counted $\mathbf{150}$. The commits were never lost on the source; the copy was simply taken from an incomplete member of the file family. That is the whole hazard, measured: $150 - 100 = 50$ committed rows invisible to a main-file-only copy.

Safe recipes follow from [[databases/engines/sqlite/06-how-it-stores-data|lesson 06]]: checkpoint-truncate, then copy the main file (run above); or copy the whole family (main, `-wal`, `-shm`) only with writers stopped, named here as the rule without a live-writer demo. Anything else gambles exactly the 50 rows priced above.

## 2. The backup API seeds a replica
<!-- bite: 1bffb0af-b47f-4b57-abce-21f7f3bc0536 -->

Python exposes the engine's online backup directly:

```python
src.backup(dst)
```

Scratch seeded the canonical Mama Put database this way: source and destination both counted 8 orders. One new order on the source (order 9) left the destination at 8, and a second `backup(dst)` brought it to 9. The API reads a consistent snapshot of the source at copy time, wal included, with no checkpoint ceremony and no quiet moment required of the filesystem. [[databases/engines/sqlite/08-backups-and-recovery|Lesson 08]] returns to it for backups proper, progress callbacks included.

What it does not do is subscribe. The destination is a photograph, and the arithmetic of divergence is simply the source's writes since the photograph: 1 order here, 50 rows in section 1's wal. Re-seeding is cheap for small files and is the honest baseline every fancier scheme must beat.

## 3. Scaling reads, and saying writes plainly
<!-- bite: 1a333d55-aa42-46b9-941f-b4eb898cb7a8 -->

Reads scale around the single writer in two run ways. First, WAL mode already lets reader connections read committed snapshots during a write transaction: scratch held a write open on the 150-row table while two reader connections each read the old value, and both read the new value after the writer committed. Second, seeded copies (section 2) can serve read-only reports on another machine or process, stale by exactly their snapshot age.

Writes do not scale out. Every replica seed above is a copy of one file with one writer's history; a second writer to the same file is still refused ([[databases/engines/sqlite/05-transactions-and-concurrency|lesson 05]]), and two files written independently are two databases awaiting a merge nobody here performed. Tools in the Litestream family, and multi-node SQLite systems built around the same file, exist outside this engine and outside this subject's runs: they are named in worked example 4 with their lag arithmetic modelled and their behaviour queued, never quoted as observed.

## Worked example 1: the copy that missed 50 commits
<!-- bite: 5ff4aa41-ef96-40b9-ace5-45ca7dd382bd -->

**Formula.** A main-file-only copy sees committed rows $=$ rows checkpointed into the main file: $\text{visible} = \text{total committed} - \text{rows still in the wal}$.

**Knowns:** 100 rows committed and truncate-checkpointed, then 50 more rows committed into the wal with no further checkpoint. The wal sidecar is nonzero at copy time on scratch.

**Want:** the row count of the copied main file alone $= ?$

## Worked example 1 continued: the copy that missed 50 commits
<!-- bite: 296f6ec5-e49a-4bef-b761-4cccb7da64fb -->

**Put in the values:** total committed $150$; rows still only in the wal $50$; visible in the copy $150 - 50 = \mathbf{100}$, exactly the scratch count on reopening the copied file. The 50 missing rows were committed, durable on the source, and absent from the copy purely because their pages had not been checkpointed yet.

After a TRUNCATE checkpoint on scratch, the same copy procedure counted $\mathbf{150}$. The fix is one pragma (`PRAGMA wal_checkpoint(TRUNCATE)`) issued before copying, or the backup API of worked example 2, which never needs the ceremony.

![A main-file-only copy counts 100 rows before checkpointing and all 150 after a truncate checkpoint.](images/sq-07-naive-copy.svg)

## Worked example 2: a backup-API seed diverges at once
<!-- bite: 15c54b03-7358-4cc0-8e9d-cae5cdac02b1 -->

**Formula.** A snapshot copy equals its source at copy time and trails by every later write: $\text{replica} = \text{source at backup}$, then $\text{lag} = \text{writes since}$.

**Knowns:** canonical source at 8 orders, seeded to a destination by `src.backup(dst)`. Source then takes order 9. A second backup follows.

**Want:** source and replica counts at each moment $= ?$

## Worked example 2 continued: a backup-API seed diverges at once
<!-- bite: 32d4cb90-4849-440c-a1a8-8bb4aab606cf -->

**Put in the values:** after seeding, source $\mathbf{8}$ and replica $\mathbf{8}$. After order 9 on the source: source $\mathbf{9}$, replica still $\mathbf{8}$, lag $9 - 8 = \mathbf{1}$ order. After the second backup: replica $\mathbf{9}$, lag $\mathbf{0}$ again, until the next write.

That sawtooth is the entire replication story the engine itself offers: snapshot, diverge, re-snapshot. Continuous shipping (worked example 4) exists to saw smaller teeth, by watching the wal rather than re-copying the file.

![A backup-API replica counts 8 beside its source, stays at 8 while the source takes a ninth order, then catches up.](images/sq-07-backup-replica.svg)

## Worked example 3: readers beside the writer
<!-- bite: 17806041-81c0-4156-90eb-037cfff4c090 -->

**Formula.** In WAL mode readers are not refused by an open write transaction: readings during the write answer from the last committed snapshot on each reader connection.

**Knowns:** the 150-row WAL table. One writer opens `BEGIN IMMEDIATE` and updates a row uncommitted. Two reader connections read that row during the transaction, then read again after the writer commits.

**Want:** the readings during and after $= ?$

## Worked example 3 continued: readers beside the writer
<!-- bite: 8c2747b6-818b-4187-ac5a-bbef333badaa -->

**Put in the values:** during the open write, both readers returned the pre-write value on scratch (two readings, neither refused, neither seeing the pending change). After the writer committed, the reader read the new value `z`. Read scaling here means more connections answering reports during writes, at snapshot freshness.

The writer count did not move: one writer held the transaction throughout, and a second writer would still have been refused with code 5 ([[databases/engines/sqlite/05-transactions-and-concurrency|lesson 05]]). WAL widened the reading side of the bargain; it did not touch the writing side.

![Two reader connections read committed values beside an open write transaction in WAL mode.](images/sq-07-readers-wal.svg)

## Worked example 4: Litestream lag, modelled and labelled
<!-- bite: 64026b37-69e8-4106-8baf-fd9e1c22c1c3 -->

**Formula.** Modelled lag in seconds $= \text{frames waiting} / \text{frames shipped per second}$. This is arithmetic over a stated teaching assumption, not a measurement of any tool.

**Knowns:** [[databases/engines/sqlite/06-how-it-stores-data|lesson 06]]'s PASSIVE checkpoint moved 105 frames. Suppose, as a model only, a wal-shipping tool moves 105 frames per second. Litestream itself was not installed or run for this subject.

**Want:** the modelled lag for one checkpoint's worth of frames $= ?$

## Worked example 4 continued: Litestream lag, modelled and labelled
<!-- bite: 8522c910-52a4-444d-9362-b3494bcea9d7 -->

**Put in the values:** $105 / 105 = \mathbf{1}$ second of modelled lag for 105 waiting frames. A report read from the shipped copy one modelled second after the write is therefore treated as not yet replica-visible, by the same stale-window discipline the theory counterpart teaches.

What was run: the 105-frame checkpoint count ([[databases/engines/sqlite/06-how-it-stores-data|lesson 06]], scratch) and the division. What was not run: Litestream, its configuration, its restore behaviour, or its current maintenance state. Those are queued in the subject's live-run list, and no lesson sentence claims them as observed. The safe-copy and backup-API recipes above need no such queue: they were run, with counts.

![A modelled timeline for wal-frame shipping lag, labelled as arithmetic rather than a tool measurement.](images/sq-07-litestream-model.svg)

## Common pitfalls
<!-- bite: d24cd369-7001-4e09-a42f-ac401d05761b -->

1. **Copying the main file alone in WAL mode.** Scratch lost 50 committed rows that way (150 committed, 100 in the copy). Checkpoint-truncate first, or use the backup API.
2. **Treating a snapshot as a replica subscription.** A backup-API seed diverges at the source's next write: 8 beside 9 until re-seeded.
3. **Copying the file family mid-write without a discipline.** The trio-copy rule needs writers stopped; the checkpoint recipe and the backup API are the run alternatives taught here.
4. **Promising read-your-writes freshness from a copy.** A seeded copy answers as of its snapshot moment. Lag is a count of missing writes, and worked example 2 priced it at 1 order.
5. **Claiming tool behaviour you never ran.** Litestream's shipping and restore were modelled (105 frames, 1 second), not executed. Queue them live; never quote them observed.
6. **Scaling writers by adding files.** Two independently written files are two databases. The engine admits one writer per file, and no merge was run or promised here.

## Limits: where replication bends
<!-- bite: f79751c3-e0ed-409a-ae33-88674dbc40ad -->

- **No built-in log shipping or promotion.** Every scheme here is snapshots, file discipline, or external tools; there is no replica lag counter in the engine to read.
- **Snapshot freshness is the copy's age.** Between re-seeds the copy answers yesterday's questions correctly and today's not at all.
- **External tools are queued, not verified.** Litestream behaviour, multi-process contention beyond [[databases/engines/sqlite/05-transactions-and-concurrency|lesson 05]]'s demos, and any multi-node SQLite system's claims await live runs.
- **Read scaling multiplies stale copies.** Each seeded copy is consistent and independently stale; nothing here reconciles two diverged copies.

## Check your understanding
<!-- bite: cfc28379-7aee-4fda-b890-e1f6bf8e80d1 -->

Try each one before you open the answer.

1. <!-- q: exact id="0c23f7d4" answer="50" -->
   150 rows are committed in WAL mode, 50 of them not yet checkpointed. A main-file-only copy reopens. How many committed rows is it missing?

   <details><summary>Answer</summary>

   50, by $150 - 100 = 50$: the copy counted the 100 checkpointed rows on scratch.
   </details>

2. <!-- q: mcq id="9b7340ac" -->
   Which copying recipe was actually run and counted in this lesson?

   - [ ] Copy main, wal and shm files while writers are active
   - [x] Truncate-checkpoint, then copy the main file (100 became 150 visible)
   - [ ] Checkpoint through Litestream and restore
   - [ ] Ask the engine to promote the copy

   <details><summary>Answer</summary>

   The checkpoint-then-copy recipe, alongside the backup API seed. The trio copy mid-write and Litestream were named as rules or models, not run.
   </details>

3. <!-- q: open id="1c665d83" -->
   A backup-API replica counts 8 orders while its source counts 9. In one sentence, what happened and what closes the gap?

   <details><summary>Answer</summary>

   Model answer: the source took order 9 after the snapshot was seeded, so the replica trails by that one write; running `backup(dst)` again re-snapshots it to 9, until the next write reopens the lag.
   </details>

4. <!-- q: exact id="6e958508" answer="1" -->
   Modelled lag: 105 frames wait, shipping moves 105 frames a second. How many seconds of lag is that, in the labelled model?

   <details><summary>Answer</summary>

   1, by $105 / 105$. The frame count is scratch-measured ([[databases/engines/sqlite/06-how-it-stores-data|lesson 06]]); the shipping rate and the tool are modelled and queued, not run.
   </details>

5. <!-- q: mcq id="8f645c62" -->
   Two reader connections read during an open WAL write transaction. What do they get?

   - [ ] A refusal with code 5
   - [ ] The writer's uncommitted values
   - [x] The last committed values, from their snapshots
   - [ ] Only values already checkpointed into the main file

   <details><summary>Answer</summary>

   The last committed values. Scratch readers both read the pre-write value during the transaction and the new value only after the commit.
   </details>

## Check your understanding: worked problems
<!-- bite: f5a9248c-3bb4-42a4-a09d-28be2040d904 -->

Fresh copies, same methods.

1. <!-- q: exact id="09630665" answer="150" -->
   You truncate-checkpoint, then copy the main file from a WAL database holding 150 committed rows. What does the copy count on reopening, as on scratch?

   <details><summary>Answer</summary>

   150. The checkpoint moved every committed page into the main file, so the copy is complete: 100 before the checkpoint became 150 after it.
   </details>

2. <!-- q: open id="b8627965" -->
   Write the two run recipes for a safe copy, one filesystem way and one API way, in one line each.

   <details><summary>Answer</summary>

   Model answer: `PRAGMA wal_checkpoint(TRUNCATE);` then copy the main file; or `src.backup(dst)` in Python, which snapshots consistently with the wal included.
   </details>

3. <!-- q: exact id="bfbd13f0" answer="0" -->
   A replica is re-seeded by a second backup immediately after order 9 lands. What is its lag, in orders, at that instant?

   <details><summary>Answer</summary>

   0: source 9, replica 9 after the second backup. The lag reopens at the next source write.
   </details>

4. <!-- q: open id="bc0f847e" -->
   A colleague reports Litestream restore timings from this subject's lessons. What is wrong with that attribution?

   <details><summary>Answer</summary>

   Model answer: Litestream was not installed or run for this subject (the shell inventory likewise found no `sqlite3` program). The 105-frame, 1-second numbers are a labelled lag model over scratch-measured frames; tool behaviour is queued for live runs.
   </details>

## Practice: copy it three ways
<!-- bite: eb983f93-c884-4e11-ac7a-dc9cfc372e75 -->

1. Reproduce the loss: WAL table, 100 rows, truncate-checkpoint, 50 more commits, copy the main file alone, count 100.
2. Truncate-checkpoint and copy again; count 150. Note the wal size before each copy.
3. Seed the canonical database with the backup API, add order 9 to the source, count both sides, re-seed, and count again.
4. Hold a WAL write transaction open and read from two more connections; confirm both read the old value, then the new one after commit.

**Done when** your naive copy visibly misses 50 committed rows, your checkpointed copy counts 150, your replica sawtooths 8 to 9 to 9 again across a re-seed, and both readers answered under an open write.

## Before moving on
<!-- bite: ea09c23e-5cd7-4c65-b11a-3b797aca59c7 -->

You are ready for the next note when you can, without looking:

- state both run safe-copy recipes and the count each one protects;
- explain snapshot divergence as writes-since-seed;
- separate modelled Litestream lag from measured checkpoint frames without blinking.

**Recap:** the engine replicates nothing by itself. A main-file-only copy in WAL mode lost 50 of 150 committed rows on scratch until a truncate checkpoint made it whole; the backup API seeds a consistent replica that diverges by exactly the source's later writes (8 beside 9 until re-seeded); readers scale beside the one writer in WAL mode. Litestream-style frame shipping is modelled at 105 frames a second (1 second of lag) and queued live, never claimed as run.

**Previous:** [[databases/engines/sqlite/06-how-it-stores-data|06 — How It Stores Data]].

**Next:** [[databases/engines/sqlite/08-backups-and-recovery|08 — Backups and Recovery]]. The backup API and `VACUUM INTO` as round trips, and the honest absence of point-in-time replay.

## Related
<!-- bite: de453231-1582-4d31-9b9d-9b1ece63b680 -->

- Theory counterpart: [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]].
- Next lesson's tooling: [[databases/engines/sqlite/08-backups-and-recovery|08 — Backups and Recovery]] for the backup API in depth.

## About this lesson
<!-- bite: bd3f7f4b-f3a0-41e7-983e-bde2a847f702 -->

**Level:** Intermediate to advanced. Part of the SQLite subject. Covers the absence of built-in replication, safe copying after a truncate checkpoint, the backup API as a replica seed with immediate divergence, read scaling beside the single writer in WAL mode, and Litestream-style wal shipping as a labelled model. Run on scratch library 3.51.2 through Python: the naive main-file copy missing 50 of 150 committed rows and the checkpointed copy counting 150, the replica sawtooth 8, 8-beside-9, 9, and two readers answering during an open write. Litestream was not installed or run; its 105-frames-per-second lag figure is arithmetic over [[databases/engines/sqlite/06-how-it-stores-data|lesson 06]]'s measured frame count (1 modelled second) and its behaviour, multi-process contention beyond [[databases/engines/sqlite/05-transactions-and-concurrency|lesson 05]], and trio-copying under live writers are queued in the subject's live-run list.
