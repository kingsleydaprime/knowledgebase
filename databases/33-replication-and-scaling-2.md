---
id: c8ced080-2585-49d3-b15a-38f8ac307e3f
---

# Replication and Scaling 2: Failover, Partitioning and Sharding

**Failover is promoting a copy of the database when the primary dies; sharding is splitting the data across machines when it is too big for one.**

## Before you start
<!-- bite: aaf81212-807e-46d4-a405-3dade369b512 -->

You should have read [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]], which covered why to scale up first, how replicas get their data, synchronous against asynchronous, and read replicas. This lesson carries straight on from it.

## What failover and sharding are
<!-- bite: 926e767b-fa8a-4dee-b1b5-83152486822b -->

Replication and Scaling 1 kept copies of the data on other machines. What happens when the primary dies, and what if the data is too big for one machine?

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

## Partitioning within one database
<!-- bite: c3ed16f0-d5bd-43f6-9ddd-2a2fdea5638b -->

Two different splits share similar names. The first stays inside one database: one logical table in several physical pieces, pruned by the planner and dropped whole at retention time.

**Partitioning (within one database)** — one logical table, multiple physical tables, by range, list or hash.

**Genuinely useful and much less costly than sharding:**

- **Partition pruning** — the planner skips partitions the predicate excludes
- **`DROP PARTITION` for retention** — dropping last year's data is instant, versus a `DELETE` of a hundred million rows that bloats the table for days. **This alone justifies partitioning time-series tables**
- Smaller indexes per partition, and per-partition maintenance

**Costs:** the partition key must be in your queries (or you scan everything), unique constraints must include the partition key, and cross-partition joins are more expensive.

## Sharding across machines
<!-- bite: 743db49e-cd6e-4475-9797-7fa71833397e -->

The second split puts different rows on different servers. Everything the next paragraphs list — cross-shard joins, global constraints, hot shards — is the price of that move, and the shard key is the decision that sets most of it.

**Sharding (across machines)** — different rows on different servers.

**What you give up, and it's a lot:**

## What sharding gives up
<!-- bite: a7026cfa-c485-4703-a44b-76d48c64d63d -->

Cross-shard joins, cross-shard transactions and global constraints head the price list. The paragraphs below are that list, item by item.

**Cross-shard joins** — either impossible, or a scatter-gather with an application-side merge.

**Cross-shard transactions** — need two-phase commit, which is slow and has its own failure modes. → [[architecture/04-distributed-systems/10-distributed-transactions|Distributed Transactions]]

**Global constraints** — a `UNIQUE` on email across shards requires coordination.

**Rebalancing** — adding a shard means moving data. **Consistent hashing** minimises movement. → [[architecture/04-distributed-systems/13-partitioning|Partitioning]]

**Hot shards** — one celebrity user, one popular tenant, and one shard carries the load.

## Shard key choice is the decision you cannot reverse
<!-- bite: ca31bfd1-6600-4933-9da7-2b797f29616c -->

Hot shards and rebalancing are real costs, but the key choice outranks both: it decides, permanently, which queries are cheap. Alternatives that avoid choosing by hand follow it.

> **Shard key choice is the decision you cannot easily reverse.** It determines which queries are cheap forever. **Pick one that appears in almost every query** — `tenant_id` in a multi-tenant application, `user_id` in a social product. **A shard key that isn't in your `WHERE` clause turns every query into a scatter-gather.**

**Alternatives worth considering first:** Citus (Postgres extension that shards for you), Vitess (MySQL), or a NewSQL database (CockroachDB, TiDB, Spanner) that handles distribution natively — **giving you distributed SQL with transactions, at the cost of higher latency per operation.**

## Worked example 3: one shard against a sixteen-way scatter
<!-- bite: b412c232-1dc9-43fd-8dfa-9a80ab26fff6 -->

**Formula.** Shards touched $= 1$ when the query carries the shard key; $= \text{all shards}$ when it does not.

**Knowns:** 16 shards keyed by tenant. Query A filters `tenant_id = 42`. Query B filters on order total only, with no tenant anywhere in it.

**Want:** shards touched by each query $= ?$

## Worked example 3 continued: one shard against a sixteen-way scatter
<!-- bite: ad20cc15-4820-4048-b135-b92aff98f206 -->

**Put in the values:** query A touches **1 shard** — the router computes tenant 42's home and asks only there. Query B touches **all 16 shards** and merges 16 partial answers (scatter-gather): sixteen times the fan-out before any row is counted. The shard key is chosen once and paid for on every query for the life of the system, which is why "appears in almost every WHERE" is the selection rule.

![A grid of sixteen shard boxes: the orange box for tenant 42 is the only shard a tenant query touches, while a query without the shard key must touch all sixteen shards and merge their answers.](images/db-11-shards.svg)

## Check your understanding
<!-- bite: eb15bb1d-2565-4eeb-a7e6-d3e74cddddd0 -->

Try each one before you open the answer.

1. <!-- q: open id="91fa0944" -->
   During an automatic failover, the old primary was only unreachable, not dead, and both nodes accepted writes for a minute. What is this called, and what prevents it?

   <details><summary>Answer</summary>

   Split brain. Prevent it with fencing: a quorum decision (Patroni uses etcd or Consul) plus STONITH, forcibly stopping the old primary before a replica is promoted.

   </details>

2. <!-- q: mcq id="2c7466e2" -->
   A multi-tenant SaaS app is being sharded. Almost every query includes `tenant_id`. Which shard key fits best?

   - [x] `tenant_id`
   - [ ] `created_at`
   - [ ] A random number per row
   - [ ] `email`

   <details><summary>Answer</summary>

   `tenant_id`. It appears in almost every `WHERE`, so most queries go to one shard. A key that isn't in your queries turns every query into a scatter-gather across all shards, and the choice is hard to undo.

   </details>

## Check your understanding: worked problems
<!-- bite: 6b2a625e-4aee-4b48-bb19-97d5e9e7f2ca -->

Work each one on paper first, then open the answer. Fresh numbers, same formulas.

1. <!-- q: exact id="32d83590" answer="24" -->
   A system shards across 24 machines by tenant. A report query filters on date only and mentions no tenant. How many shards does it touch?

   <details><summary>Answer</summary>

   24. Without the shard key the router cannot prune, so the query scatters to every shard and merges: **24** partial answers — worked example 3's scatter with fresh sizes.

   </details>

## Before moving on
<!-- bite: aa6d52f0-6650-40c5-a7df-081f226078f4 -->

You can count the shards a query touches with and without the key. **Next:** [[databases/34-replication-and-scaling-3|34 — Replication and Scaling 3: Pooling, Caching and the Order to Try Things]], which covers connection pooling, caching and the order to try things in.

## Related
<!-- bite: bbe6b8ca-6511-40c1-9d2e-85a3faf70db0 -->

- Previous: [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]] — why to scale up first, how replicas get their data, synchronous against asynchronous, and read replicas.

- [[architecture/04-distributed-systems/index|Distributed Systems]] — the theory: consensus, CAP, consistency
- [[databases/29-durability-and-recovery-1|Durability and Recovery]] — the WAL that replication ships
- [[databases/engines/mysql/07-replication-and-scaling|MySQL replication]] — the setup concretely (folded from the former reference's §18)
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: 528d8f4c-f55d-4efd-946a-edfdfc4edc40 -->

**Level:** Advanced. **Covers:** Failover, partitioning inside one database, and sharding across machines with the right key.

**The distributed-systems theory is in [[architecture/04-distributed-systems/index|architecture/04-distributed-systems]]** — consensus, consistency models, CAP, partitioning strategies. **This note is the database-operator's view**: what the knobs do and what breaks.
