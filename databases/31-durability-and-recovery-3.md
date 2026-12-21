---
id: e9440ad6-4e61-4741-bb83-650ecf2d9f83
---

# Durability and Recovery 3: Backups and Point-in-Time Recovery

**Point-in-time recovery (PITR) is restoring a database to any chosen moment by replaying archived write-ahead log on top of a base backup.**

## Before you start
<!-- bite: 90d01288-db16-42c4-af97-2034f5caa79c -->

You should have read [[databases/30-durability-and-recovery-2|30 — Durability and Recovery 2: fsync and Synchronous Commit]], which covered how `fsync` can lie, group commit, and what turning synchronous commit off really trades. This lesson carries straight on from it.

## What point-in-time recovery is
<!-- bite: f9e43a55-4cb8-4c9c-941e-e3f9515933e6 -->

Durability and Recovery 2 made commits durable on one machine. But what saves you when the data is lost by mistake, or the whole machine goes? The WAL does more than crash recovery: take a base backup, archive every WAL segment, and you can restore to **any moment** — including "one second before someone ran `DELETE` without a `WHERE`".

**Postgres:** `pg_basebackup` plus `archive_command`, or **pgBackRest / WAL-G**, which handle compression, parallelism, retention and verification. **Use one of those rather than hand-rolling.**

**Logical backup** (`pg_dump`) is portable across versions and architectures, and **restores slowly** — it replays SQL. Fine for small databases and schema migration; too slow for large recovery.

## The rules that matter more than the tooling
<!-- bite: 971c5b6c-c43b-428e-b673-36baa7aae85f -->

Backups plus archived log give point-in-time recovery, but four rules decide whether that promise is real. The first is also the shortest: an unrestored backup is a hope, not a backup.

> **The rules that matter more than the tooling:**
>
> **A backup you haven't restored is not a backup.** Test restores on a schedule, and time them — **your RTO is whatever a restore actually takes**, not what you hoped.
>
> **Keep backups off the machine, and off the account.** Ransomware and a compromised credential both take out backups stored alongside production.
>
> **Replication is not a backup.** A replica faithfully replicates `DROP TABLE` in milliseconds. **Backups protect against *mistakes*; replicas protect against *hardware*.** These are different threats and you need both. → [[databases/32-replication-and-scaling-1|Replication]]

## Name your RPO and RTO before choosing
<!-- bite: 0b64536e-b1a6-485f-ac31-72ea4b68c846 -->

Recovery point and recovery time objectives are numbers, and they determine the architecture: synchronous settings, replica mode and backup frequency all follow from them.

**Define your targets explicitly:** **RPO** (how much data may be lost) and **RTO** (how long recovery may take). **They determine your architecture** — `synchronous_commit`, replication mode, and backup frequency all follow from the numbers.

## Worked example 4: turning size and rate into an RTO
<!-- bite: 92e8884f-c10c-4c25-9c3f-1557f34c98d3 -->

**Formula.** Restore time $= \text{backup size} / \text{restore rate}$; data-loss window $\leq$ the archive interval.

**Knowns:** a 50 GB base backup. Restores run at 250 MB per second. The WAL is archived every 30 seconds, so a restore can replay to within one archive interval of the failure.

**Want:** the restore-time floor, and the loss window $= ?$

## Worked example 4 continued: turning size and rate into an RTO
<!-- bite: 4c6425d6-d202-4117-b874-a5721bf7d4ef -->

**Put in the values:** $50{,}000 / 250 = \mathbf{200}$ **seconds** of pure copying — 200 MB per second is 50 GB in $50 \times 1000 / 250 = 200$ seconds, before replay and checks, so the real RTO is longer and must be timed. The loss window is capped at **30 seconds**: anything committed and archived is recoverable, which is exactly the recovery point objective the archive interval was chosen to meet.

![A table of backup arithmetic: a 50 GB backup restored at 250 MB per second takes 200 seconds as the restore-time floor, and archiving the WAL every 30 seconds caps the data-loss window at 30 seconds.](images/db-10-restore.svg)

## Practical notes
<!-- bite: 80b5ec2f-5764-4d4d-9ebf-e8bcc87c5482 -->

**Put the WAL on its own fast device** if you can. It's sequential and latency-critical; keeping it off the same spindles as random data I/O helps.

**Size `max_wal_size` generously.** Too small forces frequent checkpoints and constant full-page writes.

**Monitor WAL generation rate** — a sudden spike means either a write burst or something pathological (an unvacuumed table, a runaway update).

**Never disable full-page writes** unless you genuinely have atomic page writes.

**Never disable fsync in production.** `fsync = off` exists for bulk-loading a database you can rebuild, and nothing else. **The message in the docs is not being cautious for the sake of it.**

## Watch the archive, because the disk fills
<!-- bite: bd38a8ab-31bd-4417-8358-d3e1de7c89a2 -->

If archiving stalls, unarchived log accumulates until the WAL disk is full — and a full WAL disk stops the database. Monitoring generation rate is the early warning.

**Watch for archive failures.** If `archive_command` starts failing, WAL accumulates until the disk fills — **and a full WAL disk stops the database.**

**Test recovery, including wraparound and disk-full scenarios**, before they happen at 3am.

---

## Common pitfalls
<!-- bite: 7895a274-0f58-4f16-b95f-28299162cc02 -->

1. **Acknowledging before the log is flushed.** That is exactly what force-at-commit forbids; a commit message sent earlier is a promise the crash can break.
2. **Treating a fsync error as retryable.** After fsyncgate, retry-to-success proves nothing: stop and recover from the log instead.

## Common pitfalls continued: checkpoints and backups
<!-- bite: d804d484-234d-48ec-8e80-ef065f80f25f -->

3. **Disabling full-page writes for speed.** Torn pages are corruption, not a tuning trade, unless page writes are genuinely atomic.
4. **Calling a replica a backup.** The replica faithfully streams your mistaken `DROP TABLE`; backups protect against mistakes, replicas against hardware.
5. **Trusting an untested restore time.** Your RTO is whatever a timed restore takes; an untested number is a hope with units.
6. **Letting checkpoints storm.** A burst of page writes at checkpoint time stalls foreground queries; spread them (`checkpoint_completion_target`) and watch `log_checkpoints`.

## Limits: durability ends where the hardware lies
<!-- bite: 5b4c9d1b-5ce4-41ad-9b8b-2c591a2b502b -->

- **The promise is a chain.** Application, operating system, device cache and media must each honour it; the weakest layer sets the truth of "committed".
- **Recovery time is bounded by the checkpoint.** Infrequent checkpoints mean long replays; the bound is a knob, not a law.
- **Point-in-time recovery needs the archive complete.** One missing segment breaks the chain to the moment you ask for.
- **A backup ages.** Media, credentials and formats rot; a five-year-old backup is a restore experiment, not a recovery plan.

## Check your understanding
<!-- bite: 484469a6-98d9-4b22-827f-5b2de56c702c -->

Try each one before you open the answer.

1. <!-- q: mcq id="43a34c70" -->
   Someone runs `DROP TABLE orders;` on the primary by mistake. What saves you?

   - [ ] The streaming replica
   - [x] A base backup plus archived WAL, restored to just before the drop
   - [ ] Group commit
   - [ ] A checkpoint

   <details><summary>Answer</summary>

   Point-in-time recovery from a backup and the WAL archive. The replica copies the `DROP TABLE` within milliseconds. Replicas protect against hardware failure; backups protect against mistakes.

   </details>

2. <!-- q: open id="94e9d983" -->
   What do RPO and RTO mean, and why does the lesson say "your RTO is whatever a restore actually takes"?

   <details><summary>Answer</summary>

   RPO, the recovery point objective, is how much data you may lose. RTO, the recovery time objective, is how long recovery may take. Until you have restored a real backup and timed it, the RTO you wrote down is a hope. Restores take as long as they take, so test them on a schedule.

   </details>

## Check your understanding: worked problems
<!-- bite: 8ea9b2c1-ce3d-49a9-820a-52e9aa407f46 -->

Work each one on paper first, then open the answer. Fresh numbers, same formulas.

1. <!-- q: exact id="443827fe" answer="400" -->
   An 80 GB backup restores at 200 MB per second. What is the restore-time floor, in seconds (ignoring replay)?

   <details><summary>Answer</summary>

   400 seconds. $80 \times 1000 / 200 = \mathbf{400}$ seconds of copying, before replay — worked example 4's arithmetic, and the reason the timed-restore rule exists.

   </details>

## Before moving on
<!-- bite: e164cd66-20fc-4885-9f77-3c956e15ec9b -->

You can trace redo-then-undo on a small log, count replay from a checkpoint, batch fsyncs, and turn backup size into an honest recovery time.

**Next:** [[databases/32-replication-and-scaling-1|Replication and Scaling]]. One machine can now survive a crash; next, what happens when you keep copies on several machines, and when one machine isn't big enough.

## Related
<!-- bite: ac5b6977-5c25-4fbb-9d7e-8c9f178e4312 -->

- Previous: [[databases/30-durability-and-recovery-2|30 — Durability and Recovery 2: fsync and Synchronous Commit]] — how `fsync` can lie, group commit, and what turning synchronous commit off really trades.

- [[databases/26-mvcc-and-concurrency-control-1/index|MVCC]] — what the log is protecting
- [[databases/32-replication-and-scaling-1|Replication and Scaling]] — the same WAL, shipped elsewhere
- [[architecture/04-distributed-systems/12-the-log-and-state-machines|The Log and State Machines]] — the same idea, generalised
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: ddb3bb9a-f804-4429-84bd-ac6cde2b6385 -->

**Level:** Advanced. **Covers:** Backups and point-in-time recovery, RPO and RTO, and watching the WAL archive.
