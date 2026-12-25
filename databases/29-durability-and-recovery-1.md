---
id: 7fbbab0c-98ce-4099-a013-bb3adc4b4d3b
---

# Durability and Recovery 1: Write-Ahead Logging and Checkpoints

**Durability is a database's promise that once it says your change is saved, the change will survive even if the power goes off a second later.**

## Before you start
<!-- bite: e8abfdb9-133b-43dc-b248-ca7214b3b18e -->

You can already:

- explain what a row version, a snapshot and a commit are → [[databases/26-mvcc-and-concurrency-control-1/index|MVCC and Concurrency Control]];
- say why a page write is the expensive unit → [[databases/09-storage-and-page-layout-1|Storage and Page Layout]].

After this lesson you will be able to:

1. trace a crash through redo and undo on a two-account example, and say why history is repeated first;
2. count log records replayed from a checkpoint, and fsyncs saved by group commit;
3. turn a backup size and a restore rate into a recovery time, and an archive interval into a loss window;
4. say what synchronous commit settings trade, and when each trade is sane.

## What durability is
<!-- bite: 88ff4135-511e-4ae3-bb45-ad9347d2ca1e -->

[[databases/26-mvcc-and-concurrency-control-1/index|Lesson 26]] kept every version safe while the machine ran — so what keeps a committed change safe when the machine itself dies? Recovery is how the database gets back to a correct state after such a crash. The main trick is to write each change to a log first, before updating the tables.

![The write-ahead log flow: a change lands in a memory page, its log record is appended and fsynced, the commit is acknowledged, and dirty pages reach disk minutes later at a checkpoint.](images/db-10-wal-flow.svg)

## Think of it like this
<!-- bite: ee3fb073-62ac-414e-98e2-86ef76df829d -->

Think of a market trader who writes every sale in a bound day-book before handing over the goods, and only copies totals into the big ledger at closing time. If the stall burns down at noon, the day-book sends her to the right totals again — for the sales she confirmed, and only those. The day-book is the write-ahead log: small, sequential, written first.

**Where the analogy stops working.** A trader replays her day-book by eye. The database replays thousands of log records by algorithm (ARIES), including work it will immediately undo, because repeating history exactly is what makes recovery safe to restart.

## Terms used in this lesson
<!-- bite: 2fbdfb07-53d0-496d-a88d-e7bb5ffa68fa -->

1. **Durability**: This is the promise that a committed change survives a crash. "Committed" is only as strong as the storage layer the promise ultimately rests on.
2. **Write-ahead log (WAL)**: This is a sequential file of change records. The record for a change is written and flushed to disk before the data page it describes may be, and before the commit is acknowledged.
3. **LSN**: This stands for log sequence number. It is the position of a record in the log, and each data page carries the LSN of the last record applied to it.
4. **fsync**: This is the system call that asks the operating system and disk to make written bytes survive. It is the moment a log record becomes durable.

## More terms used in this lesson
<!-- bite: aefe3936-628b-42b6-8c20-b4bb54ec897b -->

5. **Checkpoint**: This is writing all dirty pages to disk and recording the log position, so recovery only replays from there.
6. **RPO**: This stands for recovery point objective. It is how much committed data you may lose, measured as a window of time.
7. **RTO**: This stands for recovery time objective. It is how long restoration may take — in practice, whatever a timed restore actually takes.

## The problem
<!-- bite: 9cde982d-27c1-4df1-b905-757e13635fc8 -->

**A commit must survive a crash.** But writing every changed page to disk at commit time would be:

**Slow** — random writes scattered across the file.

**Amplified** — an 8 KB page write for a 20-byte change.

**Not even atomic** — a torn page (partially written when power failed) leaves corruption, because a disk's atomic write unit is smaller than a database page.

## Write-ahead logging
<!-- bite: 016e33c0-deba-4bff-a920-f0bdcdd209a4 -->

> **The WAL rule: write the *description of the change* to a sequential log, and fsync that, before modifying the data pages.**

**A commit becomes one sequential append plus one fsync.** The actual pages are written lazily, later, in the background.

![A branching diagram of one transaction: it modifies a page in the buffer pool in memory and appends a WAL record, fsyncs the log and returns the commit, then minutes later a checkpoint writes the dirty pages to disk.](images/db-10-transaction-chain.svg)

## What one log record says
<!-- bite: c7765cd4-940f-4bbe-8f3f-558f6c995e9d -->

A record is small and specific: relation, page, offset, old bytes, new bytes. The paragraphs that follow turn those records into the two rules every recovery story obeys.

**A WAL record says what changed:** "in relation X, page 42, offset 128, the old bytes were A and the new bytes are B."

**Why it works:** if you crash after the WAL is durable but before the pages are written, **the log has enough information to redo the change.** If you crash mid-transaction, the log has enough to undo it.

## The two WAL invariants
<!-- bite: 30c3aff8-bbde-4136-a2b2-c3539d092397 -->

Write-ahead (log before page) and force-at-commit (log flushed before acknowledgement) are the whole contract. Both Postgres and InnoDB keep their logs under these rules.

**The two invariants:**

**Write-ahead** — the WAL record hits disk before the corresponding data page. Enforced by tracking each page's **LSN** (log sequence number) and refusing to flush a page whose LSN exceeds the flushed log position.

**Force-at-commit** — the WAL up to the commit record is fsynced before the commit is acknowledged.

**Both `pg_wal` (Postgres) and `ib_logfile` (InnoDB) are this.**

## ARIES
<!-- bite: ec56dc25-d7f6-40e3-a5f2-5a77d3a9eb8a -->

**The recovery algorithm essentially everyone implements** (Mohan et al., 1992). **Three phases after a crash:**

**1. Analysis** — scan forward from the last checkpoint. Determine which transactions were in flight and which pages were dirty.

**2. Redo** — **repeat history.** Replay *every* logged change since the checkpoint, including those from transactions that will be rolled back. **This restores the exact state at the moment of the crash.**

**3. Undo** — roll back the transactions that hadn't committed, writing **compensation log records** as it goes.

> **"Repeat history, then undo" is the counterintuitive part.** Why redo work you're about to undo? **Because it makes recovery restartable.** If you crash *during* recovery, you can start over — the state is always well-defined, and compensation records mean undo is itself idempotent. **That's what makes ARIES robust rather than merely correct on the happy path.**

## Worked example 1: redo both, undo one
<!-- bite: 828f573f-25de-4b26-b601-43a49e878a38 -->

**Formula.** Recovery restores the crash state by redoing every logged change since the checkpoint, then undoes the transactions with no commit record.

**Knowns:** accounts A and B start at 100 each. The log records: T1 sets A to 90; T2 sets B to 80; T1 commits. Then the power fails. T2 never committed.

**Want:** A and B after recovery $= ?$

## Worked example 1 continued: redo both, undo one
<!-- bite: 3c9b6490-69c4-4422-840b-81a6064d9bf4 -->

**Put in the values:** redo replays both changes, reaching the crash state A=90, B=80. Undo then rolls back T2 (no commit record, compensation records written as it goes): B returns to 100. Final state: **A=90, B=100** — T1's committed work kept, T2's uncommitted work gone. Redoing T2 first looks wasteful and is the point: if recovery crashes halfway, it restarts from a well-defined state.

![A table of recovery replay: redo reapplies T1 setting A to 90 and T2 setting B to 80, then undo restores B to 100 because T2 never committed, leaving A at 90 and B at 100.](images/db-10-redo-undo.svg)

## Checkpoints
<!-- bite: 15abf56c-cd20-49dd-b3ee-5baa1a7bdfdb -->

**A checkpoint writes all dirty buffer pages to disk and records the position in the log.**

**It bounds recovery time** — you only replay from the last checkpoint, not from the beginning of time.

**The trade:**

**Frequent checkpoints** → fast recovery, **more I/O during normal operation**, and I/O spikes that hurt latency.

**Infrequent checkpoints** → less steady-state I/O, **long recovery** after a crash.

**Postgres spreads checkpoint writes over time** (`checkpoint_completion_target`, now 0.9 by default) rather than dumping them at once, precisely to avoid the latency spike. **A checkpoint storm — where the write burst stalls foreground queries — is a classic symptom of this being tuned wrong**, and `log_checkpoints = on` is how you see it.

## Full-page writes after a checkpoint
<!-- bite: 2199e780-4f0e-4337-a82f-55e685533c2e -->

The first touch of each page after a checkpoint logs the whole page, which insures against torn pages at a predictable cost in extra log volume right after each checkpoint.

**Full-page writes:** after a checkpoint, the first modification to each page logs the **entire page**, not just the delta. **This protects against torn pages**, and it's why WAL volume spikes right after a checkpoint. Disabling it is only safe on filesystems with atomic page writes (ZFS, or hardware with battery-backed cache).

## Worked example 2: replaying from a checkpoint
<!-- bite: 7f3632b9-4834-4d4d-af40-3337b9794c00 -->

**Formula.** Records replayed after a crash $= \text{crash record} - \text{checkpoint record}$.

**Knowns:** the last checkpoint was recorded at log record 800. The crash happens at log record 1050. Replay runs at 1,000 records per second.

**Want:** records replayed, and seconds of replay, with and without the checkpoint $= ?$

## Worked example 2 continued: replaying from a checkpoint
<!-- bite: e24b3fc7-c57f-494f-9cfe-47a2ceb3cb1a -->

**Put in the values:** replay starts at the checkpoint: $1050 - 800 = \mathbf{250}$ **records**, about **0.25 seconds** at the stated rate. Without any checkpoint it would replay all **1,050 records** (1.05 seconds) — and a database that checkpointed only at birth would replay a lifetime of log. Frequent checkpoints buy recovery time with steady-state writes; that trade is the checkpoint knob.

![A bar chart comparing log records replayed after a crash at record 1050: no checkpoint ever replays 1,050 records, while a checkpoint at record 800 replays only 250 records.](images/db-10-checkpoint-replay.svg)

## Check your understanding
<!-- bite: 18d056ba-3301-419c-8f3d-0630b237b1cc -->

Try each one before you open the answer.

1. <!-- q: mcq id="196f8f22" -->
   Under the WAL rule, what must be on disk before a commit is acknowledged?

   - [ ] Every data page the transaction changed
   - [x] The WAL records up to and including the commit record
   - [ ] A checkpoint
   - [ ] A full backup

   <details><summary>Answer</summary>

   The WAL up to the commit record, fsynced. The data pages are written later by checkpoints. If the server crashes before then, the log has enough to redo the changes.

   </details>

2. <!-- q: gap id="f2055ed8" answers="analysis;redo;undo" -->
   ARIES recovers in three phases: ___ (find in-flight transactions and dirty pages), ___ (repeat history, replaying every logged change), then ___ (roll back transactions that never committed).

   <details><summary>Answer</summary>

   Analysis, redo, undo. Redoing even the changes that will be undone puts the database in the exact state of the crash, which makes recovery restartable if it crashes again.

   </details>

## Check your understanding: worked problems
<!-- bite: 9510d5c7-213a-4875-9ce0-992ce143301b -->

Work each one on paper first, then open the answer. Fresh numbers, same formulas.

1. <!-- q: exact id="14eaded9" answer="250" -->
   The last checkpoint is at log record 1,750 and a crash stops at record 2,000. How many records does recovery replay?

   <details><summary>Answer</summary>

   250. Replay runs from the checkpoint: $2000 - 1750 = \mathbf{250}$ records — worked example 2's subtraction.

   </details>

2. <!-- q: open id="41048644" -->
   A crash follows this log: T1 sets A to 70 and commits; T2 sets B to 60 and never commits. Trace recovery in three steps and give the final values, starting from A=100, B=100.

   <details><summary>Answer</summary>

   Analysis notes T1 committed and T2 in flight. Redo replays both changes, reaching A=70, B=60 — the exact crash state. Undo rolls back T2, restoring B to 100. Final: **A=70, B=100**, T1 kept and T2 gone, which is worked example 1 with different numbers.

   </details>

## Before moving on
<!-- bite: 20fa97fa-223c-4361-b8fc-be1058527f80 -->

You can trace redo-then-undo on a small log and count replay from a checkpoint. **Next:** [[databases/30-durability-and-recovery-2|30 — Durability and Recovery 2: fsync and Synchronous Commit]], which covers how `fsync` can lie and what group and synchronous commit trade.

## Related
<!-- bite: 888279f5-5576-4112-a67f-f09561762c8e -->

- Previous: [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]] — the versions this log protects.

- [[databases/26-mvcc-and-concurrency-control-1/index|MVCC]] — what the log is protecting
- [[databases/32-replication-and-scaling-1|Replication and Scaling]] — the same WAL, shipped elsewhere
- [[architecture/04-distributed-systems/12-the-log-and-state-machines|The Log and State Machines]] — the same idea, generalised
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: f204a3b1-0795-49b6-9b53-6332bcefd3ff -->

**Level:** Advanced. **Covers:** The problem of a crash mid-write, write-ahead logging, ARIES recovery and checkpoints.
