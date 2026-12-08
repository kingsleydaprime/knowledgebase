---
id: 30e0dd6c-8488-46be-a26c-3b41b703e599
---

# Replication and Scaling

Replication is keeping copies of a database on more than one machine, and scaling is growing a database to handle more users and more data. The lesson's advice is to make one machine bigger first and only spread out when you must. Big apps keep copies so that if one server fails, another can take over.

## Scale up first
<!-- bite: 54e4bb7d-fc92-4f41-b744-b3fa48bd554b -->

**The advice that saves the most time**, and it's unfashionable.

**Modern single machines are enormous.** 128 cores, several TB of RAM, NVMe at millions of IOPS. **A well-tuned Postgres on one big machine handles tens of thousands of transactions per second and terabytes of data.**

**Before distributing anything, check you've done the cheap things:**

1. **Add the missing index.** More outages have been fixed by one index than by any amount of sharding
2. **Fix the N+1 queries.** → [[databases/12-operating-a-database|ORMs]]
3. **Add a connection pooler.** Often a several-fold improvement on its own
4. **Cache what's hot** — Redis in front of expensive reads
5. **Tune the buffer pool, `work_mem`, `random_page_cost`**
6. **Buy a bigger machine.** Genuinely — an engineer-month costs more than a year of a larger instance

> **Distribution multiplies your failure modes.** Every sharded system has partial failures, cross-shard queries, rebalancing, and distributed transactions. **Exhaust vertical scaling first**, and when you do distribute, know exactly which limit forced it.

## Replication
<!-- bite: 47a4332b-b3ed-475f-ad46-0834df789c93 -->

**Copy the data to other machines.** The primary reason is **availability**; read scaling is a useful side effect.

**How the data is shipped:**

**Physical / WAL-based** — ship the write-ahead log; replicas replay it byte-for-byte. **Postgres streaming replication.**

*Exact copy, low overhead, and the replica must be the same major version and architecture.* **You cannot replicate a subset.**

**Logical** — ship row-level changes (`INSERT`/`UPDATE`/`DELETE`) rather than physical page changes. **Postgres logical replication, MySQL row-based binlog.**

*Cross-version, selective tables, and you can transform on the way.* **Higher overhead**, and it doesn't replicate DDL in Postgres.

**Statement-based** — ship the SQL. **Compact and dangerous**: `UPDATE t SET x = random()` produces different results on each replica. MySQL defaults to row-based now for exactly this reason.

### Synchronous vs asynchronous

| | Async | Sync |
|---|---|---|
| Commit waits for replica? | **no** | **yes** |
| Write latency | **low** | + network round trip |
| Data loss on primary failure | **possible** | none (to the sync replica) |
| Availability if replica dies | unaffected | **primary blocks** |

> **The trap with synchronous replication: if the sync replica goes down, your primary stops accepting writes.** You made durability stronger and availability weaker. **That's CAP, concretely.** → [[architecture/04-distributed-systems/02-theoretical-limits|CAP]]
>
> **The usual answer is quorum**: `synchronous_standby_names = 'ANY 1 (r1, r2, r3)'` — wait for *any one* of three. **You get durability without a single replica being a hard dependency.**

**Replication lag is the thing to monitor.** Async replicas are always behind — normally milliseconds, but a long transaction, a big write burst, or a slow replica can push it to minutes.

### Read replicas, and the consistency problem

**Routing reads to replicas scales reads.** It also introduces a real bug class:

```text
POST /orders    → writes to primary
GET  /orders    → reads from replica → order isn't there yet
```

**"I saved it and it disappeared."** Read-your-writes violated by replication lag.

**The fixes, in order of preference:**

**Read from the primary after a write** for that user, for a few seconds. Simple and effective.

**Sticky routing** — a user who has written recently is pinned to the primary.

**Wait for the LSN** — record the WAL position of your write and require the replica to have reached it. **Precise, and it costs latency.**

**Accept staleness where it's genuinely fine** — analytics, dashboards, public content.

→ [[architecture/04-distributed-systems/04-consistency-models|Consistency Models]]

## Failover
<!-- bite: 38241fcc-2897-4977-a83a-b94f30c332bb -->

**What happens when the primary dies**, and it's harder than it looks.

**Manual** — a human promotes a replica. Slow, and safe.

**Automatic** — Patroni, repmgr, or a managed service handles it. **Fast, and it introduces split-brain risk.**

> **Split brain: the old primary isn't dead, just unreachable.** Now two nodes accept writes, and the divergence must eventually be resolved by throwing some away.
>
> **Prevention requires fencing** — a quorum-based decision (Patroni uses etcd/Consul) plus **STONITH**: forcibly stop the old primary before promoting. **A failover system without fencing is a data-loss system that hasn't triggered yet.**

**What must be handled:** promoting a replica, repointing the application (a VIP, DNS, or a proxy like PgBouncer/HAProxy), re-syncing the old primary (`pg_rewind`), and re-pointing the other replicas.

**Test it.** **A failover system never exercised does not work.** Schedule failovers deliberately.

## Partitioning and sharding
<!-- bite: 74bedb53-f6f3-4be1-9ae7-4a34a30d866f -->

**Split the data across storage.** Two distinct things with confusingly similar names:

**Partitioning (within one database)** — one logical table, multiple physical tables, by range, list or hash.

**Genuinely useful and much less costly than sharding:**

- **Partition pruning** — the planner skips partitions the predicate excludes
- **`DROP PARTITION` for retention** — dropping last year's data is instant, versus a `DELETE` of a hundred million rows that bloats the table for days. **This alone justifies partitioning time-series tables**
- Smaller indexes per partition, and per-partition maintenance

**Costs:** the partition key must be in your queries (or you scan everything), unique constraints must include the partition key, and cross-partition joins are more expensive.

**Sharding (across machines)** — different rows on different servers.

**What you give up, and it's a lot:**

**Cross-shard joins** — either impossible, or a scatter-gather with an application-side merge.

**Cross-shard transactions** — need two-phase commit, which is slow and has its own failure modes. → [[architecture/04-distributed-systems/10-distributed-transactions|Distributed Transactions]]

**Global constraints** — a `UNIQUE` on email across shards requires coordination.

**Rebalancing** — adding a shard means moving data. **Consistent hashing** minimises movement. → [[architecture/04-distributed-systems/13-partitioning|Partitioning]]

**Hot shards** — one celebrity user, one popular tenant, and one shard carries the load.

> **Shard key choice is the decision you cannot easily reverse.** It determines which queries are cheap forever. **Pick one that appears in almost every query** — `tenant_id` in a multi-tenant application, `user_id` in a social product. **A shard key that isn't in your `WHERE` clause turns every query into a scatter-gather.**

**Alternatives worth considering first:** Citus (Postgres extension that shards for you), Vitess (MySQL), or a NewSQL database (CockroachDB, TiDB, Spanner) that handles distribution natively — **giving you distributed SQL with transactions, at the cost of higher latency per operation.**

## Connection pooling
<!-- bite: 35558835-3200-40d2-8bc3-a37d0475bee1 -->

**Underrated, and often the highest-leverage single change.**

**Postgres forks a process per connection**, each with its own memory. **A few hundred connections is a lot**; thousands will thrash the machine.

**Application connection pools help but don't solve it** — 20 app servers × 20 connections each = 400 connections.

**PgBouncer** sits in front and multiplexes:

| Mode | Behaviour |
|---|---|
| **Session** | connection held for the client session |
| **Transaction** | **connection returned after each transaction** — the useful one |
| Statement | returned after each statement; breaks transactions |

> **Transaction pooling lets 10,000 client connections share 50 server connections**, because most are idle at any moment. **The improvement is frequently several-fold.**
>
> **The catch: session state doesn't survive.** Prepared statements, `SET` variables, advisory locks, `LISTEN/NOTIFY` and temp tables break under transaction pooling, because you get a different backend each time. **Check your ORM and driver** — many need `prepareThreshold=0` or an equivalent.

**Rule of thumb:** `max_connections` around `2–4 × cores`, with a pooler in front. **More connections than that reduces throughput** — they contend rather than parallelise.

## Caching
<!-- bite: cd82bb67-06a9-4504-88ef-005fa719fc13 -->

**The other read-scaling lever.**

**Where to cache:** the database's own buffer pool (free, already there), the application layer (Redis/Memcached), or a CDN for anything public.

**Invalidation is the hard part**, and the strategies are:

**TTL** — simple, and serves stale data for up to the TTL.

**Write-through** — update the cache on write. Consistent, and it couples your write path to the cache.

**Explicit invalidation** — delete the key on write. **Correct until you miss one**, and you will.

**Change data capture** — invalidate from the replication stream. **Robust and more machinery** — Debezium is the standard tool.

**The failure modes worth naming:**

**Thundering herd / cache stampede** — a popular key expires and a thousand requests hit the database simultaneously. **Fix with a lock on regeneration, or probabilistic early expiry.**

**Cache penetration** — repeated requests for keys that don't exist bypass the cache entirely. **Cache the negative result.**

## The order to try things
<!-- bite: 911f6392-8cd6-4130-ba5d-2344afad8a6a -->

**A rough escalation ladder**, and most systems never leave the first three rungs:

```text
1. Indexes and query fixes         ← most problems die here
2. Connection pooling
3. Caching
4. Bigger machine
5. Read replicas
6. Partitioning (within one DB)
7. Sharding / distributed SQL      ← real complexity starts here
```

**Each step adds operational burden.** Stop as soon as the problem is solved, and **know which specific limit pushed you to the next rung** — "we're at 90% CPU on the largest instance available" is a reason; "we might need to scale someday" is not.

---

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

4. <!-- q: open id="91fa0944" -->
   During an automatic failover, the old primary was only unreachable, not dead, and both nodes accepted writes for a minute. What is this called, and what prevents it?

   <details><summary>Answer</summary>

   Split brain. Prevent it with fencing: a quorum decision (Patroni uses etcd or Consul) plus STONITH, forcibly stopping the old primary before a replica is promoted.

   </details>

5. <!-- q: exact id="744b87d5" answer="600" -->
   30 application servers each keep a pool of 20 database connections. How many connections does Postgres have to hold open?

   <details><summary>Answer</summary>

   600 (30 × 20). Postgres runs a process per connection, so that is a lot. PgBouncer in transaction mode lets them share a few dozen real server connections.

   </details>

6. <!-- q: mcq id="2c7466e2" -->
   A multi-tenant SaaS app is being sharded. Almost every query includes `tenant_id`. Which shard key fits best?

   - [x] `tenant_id`
   - [ ] `created_at`
   - [ ] A random number per row
   - [ ] `email`

   <details><summary>Answer</summary>

   `tenant_id`. It appears in almost every `WHERE`, so most queries go to one shard. A key that isn't in your queries turns every query into a scatter-gather across all shards, and the choice is hard to undo.

   </details>

**Next:** [[databases/12-operating-a-database|Operating a Database]]. You know how a database works and grows; the last lesson is about running one day to day: changing it while it's live, finding slow queries and choosing which database to use.

## Related
<!-- bite: 755d74a0-85d7-4bb8-ac3c-4385f5561664 -->
- [[architecture/04-distributed-systems/index|Distributed Systems]] — the theory: consensus, CAP, consistency
- [[databases/10-durability-and-recovery|Durability and Recovery]] — the WAL that replication ships
- [[databases/mysql-reference|MySQL Reference]] — §18, replication setup concretely
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: df8ec6a7-6e1d-4c7f-8c55-848b5817b60e -->

**Level:** Advanced. **Covers:** Read replicas, failover, partitioning, and the order in which you should actually try things.

**The distributed-systems theory is in [[architecture/04-distributed-systems/index|architecture/04-distributed-systems]]** — consensus, consistency models, CAP, partitioning strategies. **This note is the database-operator's view**: what the knobs do and what breaks.
