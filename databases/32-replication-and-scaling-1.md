---
id: 30e0dd6c-8488-46be-a26c-3b41b703e599
---

# Replication and Scaling 1: Replication and Read Replicas

**Replication is keeping copies of a database on more than one machine, and scaling is growing a database to handle more users and more data.**

## Before you start
<!-- bite: fec7b1a6-e1b9-4e9a-a0e0-84b0b1dd323e -->

You can already:

- explain the write-ahead log and what a commit waits for → [[databases/29-durability-and-recovery-1|Durability and Recovery]];
- say what a replica would need to replay → that same log, shipped.

After this lesson you will be able to:

1. count replication lag in records and seconds, and say when a read is stale;
2. trace synchronous replication through a quorum, up-count by up-count;
3. count connections before and after pooling, and shards touched by a query with and without its shard key;
4. recite the escalation ladder and say which measured limit pushes you up one rung.

## What replication is
<!-- bite: 2a59be02-34d0-4423-9e22-1531dde67430 -->

[[databases/29-durability-and-recovery-1|Lesson 29]] made one machine survive a crash — so what changes when the machine, not the crash, is the problem? The lesson's advice is to make one machine bigger first and only spread out when you must. Big apps keep copies so that if one server fails, another can take over.

![A replication topology: one primary accepts all writes and streams its write-ahead log to three replicas, any of which can serve reads or take over after a failover.](images/db-11-topology.svg)

## Think of it like this
<!-- bite: 15a0e52b-3f71-4ee7-9eed-23a1cd71bdf5 -->

Think of a head office sending carbon copies of every morning's ledger pages to three branch offices by courier. The branches can answer questions from their copies, and if the head office burns, a branch becomes the new head office — from its latest received page. The copies are always a courier ride behind the original, and everybody in the firm knows it and plans around it.

**Where the analogy stops working.** Couriers are slow in a way networks are not, and a database can also wait for a courier to arrive before saying yes (synchronous replication) — trading speed for certainty in a way no paper office ever could.

## Terms used in this lesson
<!-- bite: 2cef77e7-e388-4d45-90ee-68df1ea867dd -->

1. **Replication**: This is keeping copies of the same data on several machines and keeping them in step. Here the copies are made by shipping the write-ahead log.
2. **Primary**: This is also called the **leader** in some systems. It is the one copy that accepts writes; the others replay what it sends them.
3. **Replica**: This is also called a **follower** or **standby**. It holds a copy by replaying the primary's log, and can serve reads from that copy.
4. **Replication lag**: This is how far behind a replica is, measured in log records or in seconds. A read served from a lagging replica can miss a write the primary already accepted.

## More terms used in this lesson
<!-- bite: 79df2d95-17bf-47ad-b9b9-ae8df13f120d -->

5. **Failover**: This is promoting a replica to primary when the primary dies, and repointing the application at it.
6. **Shard**: This is one of several machines each holding a different slice of the data. A shard key decides which slice a row belongs to.
7. **Connection pooler**: This is a middleman (such as PgBouncer) that multiplexes many client connections onto far fewer server connections.

## Scale up first
<!-- bite: 54e4bb7d-fc92-4f41-b744-b3fa48bd554b -->

**The advice that saves the most time**, and it's unfashionable.

**Modern single machines are enormous.** 128 cores, several TB of RAM, NVMe at millions of IOPS. **A well-tuned Postgres on one big machine handles tens of thousands of transactions per second and terabytes of data.**

**Before distributing anything, check you've done the cheap things:**

1. **Add the missing index.** More outages have been fixed by one index than by any amount of sharding
2. **Fix the N+1 queries.** → [[databases/35-operating-a-database-1|ORMs]]
3. **Add a connection pooler.** Often a several-fold improvement on its own
4. **Cache what's hot** — Redis in front of expensive reads
5. **Tune the buffer pool, `work_mem`, `random_page_cost`**
6. **Buy a bigger machine.** Genuinely — an engineer-month costs more than a year of a larger instance

## Distribution multiplies failure modes
<!-- bite: 54b0c57d-3fde-4c64-88b2-334b68ea4830 -->

Each cheap rung has its own bite above. The warning below is why the ladder exists: every distribution step is also a failure-mode purchase.

> **Distribution multiplies your failure modes.** Every sharded system has partial failures, cross-shard queries, rebalancing, and distributed transactions. **Exhaust vertical scaling first**, and when you do distribute, know exactly which limit forced it.

## Replication
<!-- bite: 47a4332b-b3ed-475f-ad46-0834df789c93 -->

**Copy the data to other machines.** The primary reason is **availability**; read scaling is a useful side effect.

## How the data is shipped
<!-- bite: 0149d25f-a363-498b-a77d-ddb6cd05807b -->

Three shipping shapes exist — physical, logical and statement-based — with different costs. The choice decides what a replica is allowed to be.

**How the data is shipped:**

**Physical / WAL-based** — ship the write-ahead log; replicas replay it byte-for-byte. **Postgres streaming replication.**

*Exact copy, low overhead, and the replica must be the same major version and architecture.* **You cannot replicate a subset.**

**Logical** — ship row-level changes (`INSERT`/`UPDATE`/`DELETE`) rather than physical page changes. **Postgres logical replication, MySQL row-based binlog.**

*Cross-version, selective tables, and you can transform on the way.* **Higher overhead**, and it doesn't replicate DDL in Postgres.

## Statement-based shipping, and why it faded
<!-- bite: 42481313-7fad-432c-a440-e8bb8cbe8c39 -->

Shipping the SQL text itself is compact and dangerous: `random()` and friends produce different results per replica. Row-based shipping replaced it for exactly that reason.

**Statement-based** — ship the SQL. **Compact and dangerous**: `UPDATE t SET x = random()` produces different results on each replica. MySQL defaults to row-based now for exactly this reason.

## Synchronous against asynchronous shipping
<!-- bite: af50dc57-6788-4d2b-a916-24fbdf5235ac -->

How the data is shipped (physical, logical, statement) is settled above. The sharper question is timing: does a commit wait for a replica to receive it, or not?

### Synchronous vs asynchronous

| | Async | Sync |
|---|---|---|
| Commit waits for replica? | **no** | **yes** |
| Write latency | **low** | + network round trip |
| Data loss on primary failure | **possible** | none (to the sync replica) |
| Availability if replica dies | unaffected | **primary blocks** |

## The synchronous trap, and the quorum answer
<!-- bite: 77cc833c-17fa-4480-858e-28131b3458cf -->

Waiting for a replica makes durability stronger and availability weaker in the same move. The usual repair waits for any one of several replicas instead of one named one.

> **The trap with synchronous replication: if the sync replica goes down, your primary stops accepting writes.** You made durability stronger and availability weaker. **That's CAP, concretely.** → [[architecture/04-distributed-systems/02-theoretical-limits|CAP]]
>
> **The usual answer is quorum**: `synchronous_standby_names = 'ANY 1 (r1, r2, r3)'` — wait for *any one* of three. **You get durability without a single replica being a hard dependency.**

**Replication lag is the thing to monitor.** Async replicas are always behind — normally milliseconds, but a long transaction, a big write burst, or a slow replica can push it to minutes.

## Read replicas, and the consistency problem
<!-- bite: 72051b2b-6e00-4bdc-b417-0f021aa152cf -->

Routing reads to replicas scales reads and imports a bug class: your own write may not have arrived yet. The diagram below is that bug.

### Read replicas, and the consistency problem

**Routing reads to replicas scales reads.** It also introduces a real bug class:

![A diagram of a read your writes failure: a POST order request writes to the primary, a following GET order request reads from a replica that has not replayed the write yet, so the order is missing even though the write succeeded.](images/db-11-read-your-writes.svg)

**"I saved it and it disappeared."** Read-your-writes violated by replication lag.

## Fixes for read-your-writes, in order
<!-- bite: bb9dbbf0-d1f4-40b4-ac17-026359a5d054 -->

Four fixes, cheapest first. The last one — accept staleness — is correct exactly where the data allows it, and a bug everywhere else.

**The fixes, in order of preference:**

**Read from the primary after a write** for that user, for a few seconds. Simple and effective.

**Sticky routing** — a user who has written recently is pinned to the primary.

**Wait for the LSN** — record the WAL position of your write and require the replica to have reached it. **Precise, and it costs latency.**

**Accept staleness where it's genuinely fine** — analytics, dashboards, public content.

→ [[architecture/04-distributed-systems/04-consistency-models|Consistency Models]]

## Worked example 1: when may a synchronous write proceed?
<!-- bite: 3fd547b5-8b22-4e2b-bff2-6aaa7a32dcf3 -->

**Formula.** A synchronous commit proceeds when the number of replicas that have received it meets the quorum; `ANY 1 (r1, r2, r3)` needs 1 of the 3 named replicas.

**Knowns:** three sync replicas r1, r2, r3 under an ANY 1 quorum. Cases: 3 up, 2 up, 1 up, 0 up; then the contrast case, one named sync replica, down.

**Want:** proceed or blocked in each case $= ?$

## Worked example 1 continued: when may a synchronous write proceed?
<!-- bite: 2c640abb-713c-4475-bf85-f8541820238a -->

**Put in the values:** with ANY 1, writes **proceed with 3, 2 or 1 replicas up** and block only at **0 up** — losing any two replicas costs nothing. With one named sync replica, that replica going down blocks writes while the other two sit healthy. Durability is identical in the proceeding cases (at least one copy received every commit); availability differs by exactly this table, which is the CAP trade made concrete in lesson 32's terms.

![A table of the quorum scenario: under ANY 1 of three replicas writes proceed with 3, 2 or 1 replicas up and block at 0 up, while a single named replica blocks all writes when it alone is down.](images/db-11-quorum.svg)

## Worked example 2: a replica 4,000 records behind
<!-- bite: 3a95b64f-f922-4f7e-9834-40ab002f08a0 -->

**Formula.** Catch-up time $= \text{records behind} / \text{replay rate}$; a read is stale while the replica's log position is below the write's position.

**Knowns:** a write lands on the primary at log position 10000. Its replica is 4,000 records behind (position 6000) and replays 2,000 records per second. A read hits the replica 1 second after the write.

**Want:** catch-up time, and staleness at 1 second and at 2 seconds $= ?$

## Worked example 2 continued: a replica 4,000 records behind
<!-- bite: c5a1d40c-d339-48c3-b436-4c9dd2367295 -->

**Put in the values:** catch-up takes $4000 / 2000 = \mathbf{2}$ **seconds**. At 1 second the replica has replayed to about 8000 — below the write's 10000 — so the read is **stale** and the user sees the old address. At 2 seconds it has caught up and the read sees the write. Every read-your-writes fix in the section above (primary reads, sticky routing, waiting for a log position) is a way of placing the read on the right side of this one subtraction.

![A timeline of replication lag: a write at log position 10000 at time zero, a stale replica read one second later from position 8000, and a caught-up read at two seconds that sees the write.](images/db-11-lag-timeline.svg)

## Check your understanding
<!-- bite: dc0c979d-0115-42d6-bb97-d9231d9515f9 -->

Try each one before you open the answer.

1. <!-- q: mcq id="d27a894e" -->
   A Postgres database is getting slow under load. Which should you try first?

   - [x] Add the missing index and fix N+1 queries
   - [ ] Shard the database across four machines
   - [ ] Move to a NewSQL database
   - [ ] Add three read replicas

   <details><summary>Answer</summary>

   Indexes and query fixes. More outages are fixed by one index than by sharding. The ladder is: indexes and queries, pooling, caching, a bigger machine, replicas, partitioning, and only then sharding.

   </details>

2. <!-- q: open id="3e81b78e" -->
   A user saves a new address, the page reloads, and the old address is shown. Writes go to the primary and reads go to an async replica. What happened, and what is the simplest fix?

   <details><summary>Answer</summary>

   Replication lag: the read hit the replica before the write reached it, so read-your-writes was broken. The simplest fix is to read from the primary for that user for a few seconds after they write. Sticky routing or waiting for the write's WAL position on the replica also work.

   </details>

3. <!-- q: mcq id="2fff09f0" -->
   You make your only replica synchronous so no commit can be lost. The replica crashes. What happens to the primary?

   - [ ] Nothing; it carries on
   - [x] It stops accepting writes, because every commit waits for the replica
   - [ ] It promotes itself to a replica
   - [ ] It switches to async on its own

   <details><summary>Answer</summary>

   Writes block. You gained durability and lost availability. Quorum fixes this: `synchronous_standby_names = 'ANY 1 (r1, r2, r3)'` waits for any one of three, so no single replica is a hard dependency.

   </details>

## Check your understanding: worked problems
<!-- bite: d6f82488-00d1-49f8-960a-0e5f0a36a82f -->

Work each one on paper first, then open the answer. Fresh numbers, same formulas.

1. <!-- q: exact id="4ff95a14" answer="3" -->
   A replica sits 9,000 records behind and replays 3,000 records per second. How many seconds until it catches up?

   <details><summary>Answer</summary>

   3 seconds. $9000 / 3000 = \mathbf{3}$ seconds — worked example 2's division with new sizes. A read inside that window can be stale.

   </details>

2. <!-- q: mcq id="e21677c8" -->
   Synchronous replication is set to ANY 1 of three replicas (r1, r2, r3). r2 and r3 both crash; r1 is healthy. What happens to writes?

   - [ ] They block, because the quorum majority is lost
   - [x] They proceed — the quorum needs any one replica, and r1 received the commits
   - [ ] They proceed but silently lose durability
   - [ ] The primary demotes itself to a replica

   <details><summary>Answer</summary>

   They proceed. ANY 1 waits for one of the three, and r1 is up, so every commit still has a second copy before acknowledgement — worked example 1's table explains why no majority is needed for this durability shape.

   </details>

## Before moving on
<!-- bite: 2d4dfb13-b5c0-44ef-bf69-76f5d56c9508 -->

You can count replica lag and walk a quorum write. **Next:** [[databases/33-replication-and-scaling-2|33 — Replication and Scaling 2: Failover, Partitioning and Sharding]], which covers failover, partitioning and sharding.

## Related
<!-- bite: 755d74a0-85d7-4bb8-ac3c-4385f5561664 -->

- Previous: [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]] — the log replication ships.

- [[architecture/04-distributed-systems/index|Distributed Systems]] — the theory: consensus, CAP, consistency
- [[databases/29-durability-and-recovery-1|Durability and Recovery]] — the WAL that replication ships
- [[databases/engines/mysql/07-replication-and-scaling|MySQL replication]] — the setup concretely (folded from the former reference's §18)
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: df8ec6a7-6e1d-4c7f-8c55-848b5817b60e -->

**Level:** Advanced. **Covers:** Why to scale up first, how replicas get their data, synchronous against asynchronous, and read replicas.

**The distributed-systems theory is in [[architecture/04-distributed-systems/index|architecture/04-distributed-systems]]** — consensus, consistency models, CAP, partitioning strategies. **This note is the database-operator's view**: what the knobs do and what breaks.
