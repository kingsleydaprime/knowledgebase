---
id: b3cc9971-7d84-40af-bb3e-9c74e775d6d6
---

# Replication and Scaling 3: Pooling, Caching and the Order to Try Things

**Connection pooling is reusing a small set of database connections across many requests; caching is keeping answers in fast memory so the database isn't asked again.**

## Before you start
<!-- bite: e95d0d2e-f597-4683-8976-ed30eeea270b -->

You should have read [[databases/33-replication-and-scaling-2|33 — Replication and Scaling 2: Failover, Partitioning and Sharding]], which covered failover, partitioning inside one database, and sharding across machines with the right key. This lesson carries straight on from it.

## What pooling and caching are
<!-- bite: cca87a30-2b39-4552-91ac-0a2145f53ddc -->

Replication and Scaling 2 split data across machines. Before that, what cheaper fixes, pooling and caching, should you try first?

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

## What transaction pooling buys, and what it breaks
<!-- bite: ca357133-29e6-4549-9d85-d3685d95b172 -->

Session pooling shares nothing useful; transaction pooling returns the server connection after each transaction, so thousands of mostly-idle clients share a few dozen backends. Session state is the price, named below.

> **Transaction pooling lets 10,000 client connections share 50 server connections**, because most are idle at any moment. **The improvement is frequently several-fold.**
>
> **The catch: session state doesn't survive.** Prepared statements, `SET` variables, advisory locks, `LISTEN/NOTIFY` and temp tables break under transaction pooling, because you get a different backend each time. **Check your ORM and driver** — many need `prepareThreshold=0` or an equivalent.

**Rule of thumb:** `max_connections` around `2–4 × cores`, with a pooler in front. **More connections than that reduces throughput** — they contend rather than parallelise.

## Worked example 4: 300 connections through one pooler
<!-- bite: 9d43fe17-a039-46b4-b93f-2fcb097dfb02 -->

**Formula.** Direct connections $= \text{servers} \times \text{pool per server}$; pooled server connections are the pooler's own setting.

**Knowns:** 12 application servers, each pooling 25 database connections, against PostgreSQL (a process per connection). A PgBouncer in transaction mode holds 40 server connections.

**Want:** connections PostgreSQL holds, both ways $= ?$

## Worked example 4 continued: 300 connections through one pooler
<!-- bite: aa1488e2-48bf-45ec-a87a-29a3c046ee74 -->

**Put in the values:** direct, $12 \times 25 = \mathbf{300}$ **server connections**, each a process with its own memory. Through the pooler: **40**. That is a $300 / 40 = \mathbf{7.5}$-fold cut, before counting the context-switching 300 mostly-idle processes were causing. The catch from the section above applies unchanged: prepared statements and session settings do not survive transaction pooling, so the driver must be told.

![A bar chart comparing PostgreSQL connections held: 12 application servers pooling 25 connections each hold 300 connections directly, while a PgBouncer transaction pooler holds 40 server connections for the same clients.](images/db-11-pooling.svg)

## Caching
<!-- bite: cd82bb67-06a9-4504-88ef-005fa719fc13 -->

**The other read-scaling lever.**

**Where to cache:** the database's own buffer pool (free, already there), the application layer (Redis/Memcached), or a CDN for anything public.

**Invalidation is the hard part**, and the strategies are:

**TTL** — simple, and serves stale data for up to the TTL.

**Write-through** — update the cache on write. Consistent, and it couples your write path to the cache.

**Explicit invalidation** — delete the key on write. **Correct until you miss one**, and you will.

**Change data capture** — invalidate from the replication stream. **Robust and more machinery** — Debezium is the standard tool.

## Cache failure modes worth naming
<!-- bite: d8faa45d-2f22-41e4-bf5a-e94188176070 -->

Staleness strategies are settled above. Two failure shapes deserve their own names because each has hurt real systems at scale: the stampede on expiry, and the penetration of absent keys.

**The failure modes worth naming:**

**Thundering herd / cache stampede** — a popular key expires and a thousand requests hit the database simultaneously. **Fix with a lock on regeneration, or probabilistic early expiry.**

**Cache penetration** — repeated requests for keys that don't exist bypass the cache entirely. **Cache the negative result.**

## The order to try things
<!-- bite: 911f6392-8cd6-4130-ba5d-2344afad8a6a -->

**A rough escalation ladder**, and most systems never leave the first three rungs:

1. **Indexes and query fixes** — most problems die here
2. **Connection pooling**
3. **Caching**
4. **Bigger machine**
5. **Read replicas**
6. **Partitioning (within one DB)**
7. **Sharding / distributed SQL** — real complexity starts here

**Each step adds operational burden.** Stop as soon as the problem is solved, and **know which specific limit pushed you to the next rung** — "we're at 90% CPU on the largest instance available" is a reason; "we might need to scale someday" is not.

---

## Common pitfalls
<!-- bite: f719d7e5-f7dc-4857-ac9a-78ce5b0d25a8 -->

1. **Sharding before exhausting one machine.** Indexes, pooling, caching and a bigger instance solve most slowness; distribution multiplies failure modes from the first rung.
2. **Reading your writes from a lagging replica.** "I saved it and it disappeared" is lag, not corruption; route fresh writes to the primary or wait for the log position.

## Common pitfalls continued: replicas, shards and pools
<!-- bite: 9af22934-9272-445b-a6c6-928d24f9ba3f -->

3. **One named synchronous replica.** Its death stops writes; a quorum such as ANY 1 of 3 keeps the durability without the single point of blocking.
4. **Failover without fencing.** An unreachable (not dead) primary plus automatic promotion is split brain; quorum plus STONITH first, promote second.
5. **A shard key that is not in your WHERE clauses.** Every keyless query becomes a sixteen-way scatter-gather, and the key is nearly impossible to change later.
6. **Pooling connections with session state attached.** Prepared statements, `SET` variables and advisory locks break under transaction pooling unless the driver is configured for it.

## Limits: copies are not independence
<!-- bite: 60fcbfd6-6d36-449c-b845-347f6b2ebbac -->

- **A replica replays your mistakes.** It protects against dead hardware, not against a wrong `DELETE`; that is a backup's job ([[databases/29-durability-and-recovery-1|lesson 29]]).
- **Synchronous means coupled.** Every added durability wait is an availability dependency on the replica side of the wait.
- **Physical replication is all-or-nothing.** You cannot replicate a subset of tables by WAL shipping; logical replication can, at higher overhead and without DDL in PostgreSQL.
- **The ladder is the limit.** Each rung adds machinery whose failure modes you now own; stopping early is frequently the correct engineering decision.

## Check your understanding
<!-- bite: 17efb605-2b3b-4720-ad46-2a93d5397f02 -->

Try each one before you open the answer.

1. <!-- q: exact id="744b87d5" answer="600" -->
   30 application servers each keep a pool of 20 database connections. How many connections does Postgres have to hold open?

   <details><summary>Answer</summary>

   600 (30 × 20). Postgres runs a process per connection, so that is a lot. PgBouncer in transaction mode lets them share a few dozen real server connections.

   </details>

## Check your understanding: worked problems
<!-- bite: 9054a7ec-ba85-4a12-9621-d8dcbbfa95f1 -->

Work each one on paper first, then open the answer. Fresh numbers, same formulas.

1. <!-- q: exact id="40d4486c" answer="300" -->
   20 application servers each hold a pool of 15 database connections, opened directly against PostgreSQL. How many connections does PostgreSQL hold?

   <details><summary>Answer</summary>

   300. $20 \times 15 = \mathbf{300}$ processes' worth of connections — worked example 4's multiplication, and the reason a pooler sits in front.

   </details>

## Before moving on
<!-- bite: f5a8e43d-db3b-4eca-b133-2a5984023448 -->

You can count lag in seconds, walk a quorum up-count by up-count, count connections through a pooler, and count shards touched with and without the key.

**Next:** [[databases/35-operating-a-database-1|Operating a Database]]. You know how a database works and grows; the last lesson is about running one day to day: changing it while it's live, finding slow queries and choosing which database to use.

## Related
<!-- bite: 29ed8bf0-8415-46ae-a818-cd52b663cba6 -->

- Previous: [[databases/33-replication-and-scaling-2|33 — Replication and Scaling 2: Failover, Partitioning and Sharding]] — failover, partitioning inside one database, and sharding across machines with the right key.

- [[architecture/04-distributed-systems/index|Distributed Systems]] — the theory: consensus, CAP, consistency
- [[databases/29-durability-and-recovery-1|Durability and Recovery]] — the WAL that replication ships
- [[databases/engines/mysql/07-replication-and-scaling|MySQL replication]] — the setup concretely (folded from the former reference's §18)
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: cbff288c-d954-4850-bc2d-f9207c843ec3 -->

**Level:** Advanced. **Covers:** Connection pooling, caching and its failure modes, and the order to try things in.

**The distributed-systems theory is in [[architecture/04-distributed-systems/index|architecture/04-distributed-systems]]** — consensus, consistency models, CAP, partitioning strategies. **This note is the database-operator's view**: what the knobs do and what breaks.
