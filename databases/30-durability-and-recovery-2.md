---
id: 363d0980-615f-4e6a-bcb8-cec9d514e349
---

# Durability and Recovery 2: fsync and Synchronous Commit

**fsync() is the system call that tells the operating system to push a file's written data all the way to durable storage before it returns.**

## Before you start
<!-- bite: a813286e-8b52-4487-9d7b-9e26649b1b0a -->

You should have read [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]], which covered the problem of a crash mid-write, write-ahead logging, ARIES recovery and checkpoints. This lesson carries straight on from it.

## What fsync is
<!-- bite: 1d389e02-f43f-4b4b-b8e3-5641ae1412b8 -->

Durability and Recovery 1 made a database recover from its log. But the log is only safe once it reaches the disk, so what happens when the disk lies? Then `fsync()` returning means nothing, and there are more layers of caching between your write and the platter than people expect.

![A vertical stack of four layers a write passes through: the application write call, the OS page cache which loses data on power failure, the disk write cache which also loses data unless flushed, and persistent media which is actually durable.](images/db-10-fsync-layers.svg)

## The ways the layers below fsync can lie
<!-- bite: 93896f60-63b6-44d6-8a56-fc4c7c8fcbd6 -->

A successful return is a claim by several layers of cache. Drives, filesystems and virtualised storage have each, at times, claimed more than the platter could keep.

**Historical and ongoing problems:**

**Drives that ignore flush commands.** Consumer SSDs have shipped claiming a flush completed while data sat in volatile cache. **A power cut then loses acknowledged commits.**

**Virtualised and networked storage** adds layers, each with its own caching and its own honesty.

## Fsyncgate: when a retry lies
<!-- bite: 27cd1c04-990f-4863-a8be-eea494a288a9 -->

The 2018 Linux writeback incident is the cautionary tale: an error reported once, then success on retry, with the pages already discarded. The industry answer was to stop, loudly.

> **The fsyncgate incident (2018)** is the one worth knowing. **On Linux, if a writeback error occurs, `fsync()` may report the error *once* and then return success on subsequent calls** — with the dirty pages already discarded. **Postgres was treating a failed fsync as retryable, and retrying got a success.**
>
> **The fix, across Postgres, MySQL and others: panic and crash the server on fsync failure**, forcing recovery from the WAL rather than continuing with possibly-lost data. **The correct response to "I cannot confirm durability" is to stop**, and it took the industry a surprisingly long time to conclude that.

## Group commit: one fsync for a batch
<!-- bite: 1f5c39f0-1594-455c-8374-53a251fbbfba -->

Transactions arriving together can share one flush. Each waits a moment for company, then one fsync acknowledges them all — the throughput fix counted next.

**Group commit** is the throughput fix: **batch the fsyncs of several concurrent transactions into one.** Each transaction waits a moment for others to join, then one fsync commits them all. **Turns one fsync per transaction into one per batch** — a large throughput win at a small latency cost. `commit_delay` in Postgres; on by default in InnoDB.

**Testing durability honestly requires pulling the power.** `diskchecker.pl` and similar tools exist for this. **Nobody does it, and that's why storage stacks lie for years before anyone notices.**

## Worked example 3: batching the fsyncs
<!-- bite: 8ff01e87-e550-4577-a745-81fb31bbf315 -->

**Formula.** fsyncs per second $= \text{commits per second} / \text{batch size}$.

**Knowns:** 300 commits per second arrive. Alone, each commit forces its own fsync. Batched, 10 commits share one fsync (group commit).

**Want:** fsyncs per second in each shape $= ?$

## Worked example 3 continued: batching the fsyncs
<!-- bite: 3e80a6fd-3980-4719-a38b-f9a98363648f -->

**Put in the values:** alone, **300 fsyncs per second** — one per commit, the disk flush rate becomes the commit rate. Batched by 10: $300 / 10 = \mathbf{30}$ **fsyncs per second**, a tenfold cut bought with a small wait for batch-mates. Nothing about durability changed; the same log bytes reach disk before acknowledgement, just in company.

![A bar chart comparing fsyncs per second at 300 commits: one fsync per commit needs 300 fsyncs per second, while group commit in batches of 10 needs 30 fsyncs per second.](images/db-10-group-commit.svg)

## Synchronous commit
<!-- bite: 21901f08-c924-42a8-9a64-99c494e4155b -->

**The knob that trades durability for throughput**, and it's a legitimate choice.

**Postgres `synchronous_commit`:**

| Setting | Meaning |
|---|---|
| `on` | **fsync locally before acknowledging.** Default |
| `off` | acknowledge immediately, fsync within `wal_writer_delay` |
| `local` | fsync locally, don't wait for replicas |
| `remote_write` | wait for a replica to receive it |
| `remote_apply` | wait for a replica to apply it |

## What turning synchronous commit off really trades
<!-- bite: 7bf3b494-b3b1-45b6-8354-6fb65eb2624d -->

The table above is the knob set. The blockquote below is the honest price list: speed now, the last few hundred milliseconds of commits at risk on a crash, and no risk of corruption.

> **`synchronous_commit = off` can be several times faster and does *not* risk corruption** — the database stays consistent, because the WAL rule still holds. **You lose only the last few hundred milliseconds of committed transactions** on a crash.
>
> **That's an acceptable trade for analytics, event ingestion, or anything where losing a moment of data is survivable — and unacceptable for payments.** It can be set per-transaction, which is the right granularity: run the payment path synchronously and the metrics path asynchronously.

**InnoDB's equivalent** is `innodb_flush_log_at_trx_commit`: `1` (fsync per commit, ACID), `2` (write to OS, fsync per second), `0` (fsync per second). **`2` survives a process crash but not an OS crash.**

## Check your understanding
<!-- bite: 09cc9d9a-e8fd-4d39-820a-424377dd9b8d -->

Try each one before you open the answer.

1. <!-- q: open id="9eb7c50f" -->
   During fsyncgate (2018), Postgres retried an `fsync()` that had failed, got success, and carried on. Why was that wrong, and what do databases do now?

   <details><summary>Answer</summary>

   On Linux, after a writeback error, `fsync()` may report the error once and then return success, with the dirty pages already thrown away. The retry's success meant nothing: the data was lost. Now Postgres, MySQL and others panic and crash on an fsync failure, forcing recovery from the WAL. If you can't confirm durability, stop.

   </details>

2. <!-- q: mcq id="f34b4d12" -->
   A service records page-view events and also takes payments. Where is `synchronous_commit = off` a sensible choice?

   - [x] For the page-view transactions only
   - [ ] For the payment transactions only
   - [ ] For both
   - [ ] Neither, because it corrupts the database

   <details><summary>Answer</summary>

   Page views only. `off` doesn't risk corruption, because the WAL rule still holds, but a crash can lose the last few hundred milliseconds of committed transactions. Losing a few page views is survivable; losing a payment isn't. It can be set per transaction.

   </details>

## Check your understanding: worked problems
<!-- bite: 81fa93c1-11cd-450b-b682-9fce0bd09854 -->

Work each one on paper first, then open the answer. Fresh numbers, same formulas.

1. <!-- q: exact id="5eed51e3" answer="50" -->
   A system commits 400 transactions per second with group commit batching 8 at a time. How many fsyncs per second does it need?

   <details><summary>Answer</summary>

   50. fsyncs $= 400 / 8 = \mathbf{50}$ per second, against 400 unbatched — worked example 3's division with new sizes.

   </details>

## Before moving on
<!-- bite: eb8787a7-d9df-4c02-89ba-003fa5090da9 -->

You can batch fsyncs and say what synchronous commit off risks. **Next:** [[databases/31-durability-and-recovery-3|31 — Durability and Recovery 3: Backups and Point-in-Time Recovery]], which covers backups, point-in-time recovery, and an honest recovery time.

## Related
<!-- bite: 6efc421e-386d-427b-a1c6-755f570d9671 -->

- Previous: [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]] — the problem of a crash mid-write, write-ahead logging, ARIES recovery and checkpoints.

- [[databases/26-mvcc-and-concurrency-control-1/index|MVCC]] — what the log is protecting
- [[databases/32-replication-and-scaling-1|Replication and Scaling]] — the same WAL, shipped elsewhere
- [[architecture/04-distributed-systems/12-the-log-and-state-machines|The Log and State Machines]] — the same idea, generalised
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: 975cd53b-5af8-4010-8e47-299f8a3737d2 -->

**Level:** Advanced. **Covers:** How `fsync` can lie, group commit, and what turning synchronous commit off really trades.
