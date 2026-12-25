---
id: 941ecfb6-218e-486b-97a8-848d9263cba8
---

# From a Backend 2: Clients, Cache-Aside and Pools, Worked

**A Redis client library pools connections, cache-aside reads the cache first and the database only on a miss, and each has a cost when the backend runs it.**

## Before you start
<!-- bite: 60ddc629-973e-468a-87cf-8cc5b2b40f1c -->

You should have read [[databases/engines/redis/18-from-a-backend-1|18 — From a Backend 1: Clients, Cache-Aside and Pools]], which covered the client library, cache-aside, pools and subscribers, and why there is no schema to migrate. This lesson carries straight on from it.

## What the backend pieces cost
<!-- bite: c5fde63a-4743-4910-9af4-f2685fc993d4 -->

From a Backend 1 gave you the client, cache-aside and pools. What do they cost when the backend runs them?

## Worked example 1: the backend's connection claim
<!-- bite: fed48aa9-6d33-4840-b755-a05d63d60e72 -->

**Formula.** Server connections claimed $=$ copies $\times$ pool $+$ worker pool $+$ subscriber connections. Headroom $=$ live-read `maxclients` $-$ claimed.

**Knowns:** scratch-read ceiling $10000$ ([[databases/engines/redis/16-operating-it-1|lesson 16]]). Modelled backend: 4 app copies pooling 25 each, 1 worker pooling 25, subscribers counted inside the pools' headroom note.

**Want:** total claimed and headroom $= ?$

## Worked example 1 continued: the backend's connection claim
<!-- bite: 1e0b18fb-af39-448f-9988-8deff3474834 -->

**Put in the values:** claimed $= 4 \times 25 + 25 = 100 + 25 = \mathbf{125}$ connections (plus one parked subscriber per listening process, small against this headroom but always named). Headroom $= 10000 - 125 = \mathbf{9875}$. The numbers are the stated model against the scratch-read cap; no driver was run for this subject, and the live queue carries real pool behaviour on the pinned client. The discipline being priced is the same as [[databases/engines/redis/16-operating-it-1|lesson 16]]'s, from the other side of the wire: pools multiply per copy, so the budget is written before the copies are.

![Backend connections against the scratch-read cap of 10000: four copies and a worker claim 125, modelled pools.](images/rd-10-pool-budget.svg)

## Worked example 2: six dishes, one trip
<!-- bite: 05b40190-99ab-4f06-8d64-00d2524fef8c -->

**Formula.** Separate `HGETALL`s for $n$ dishes cost $n$ trips; one pipeline costs $1$ trip and returns $n$ replies in order, identical answers ([[databases/engines/redis/04-querying-1|lesson 04]]'s scratch-verified arithmetic).

**Knowns:** a menu page needs the six seed dish hashes. String cousin scratch-verified: `MGET` answered three values in 1 trip; a 100-command pipeline answered in 1 trip.

**Want:** trips by each method for the six dishes $= ?$

## Worked example 2 continued: six dishes, one trip
<!-- bite: ee61c89d-9ed1-423a-886e-ad2b47875d90 -->

**Put in the values:** six separate reads cost $\mathbf{6}$ trips. One pipeline of six `HGETALL` commands costs $\mathbf{1}$ trip and returns the same six forms in send order — saving $6 - 1 = \mathbf{5}$ trips per menu load, at menu-page frequency. The library's pipeline builder changes nothing about the answers, only the walking ([[databases/engines/redis/04-querying-1|lesson 04]]); and the moment the page must branch on a reply (price changed mid-load?), the batch ends and a script or a second trip begins.

![One hundred pipelined increments return in a single trip, the trip arithmetic behind the six-dish pipeline.](images/rd-03-pipeline-hundred.svg)

## Worked example 3: two hundred reads, one cold load
<!-- bite: 4f0010e2-0081-4308-a087-93c8abac7a79 -->

**Formula.** Database loads $=$ misses in the window; reads served per load $=$ window reads $\div$ loads. The filling `SET ... EX` was scratch-verified in [[databases/engines/redis/02-modelling-the-data-1|lesson 02]].

**Knowns:** modelled on the backend caching section's figures: 200 menu reads inside one TTL window, cache cold at the first. One `SET gen:menu:1 ... EX` fill follows the load.

**Want:** loads, reads per load, and the fill's shape $= ?$

## Worked example 3 continued: two hundred reads, one cold load
<!-- bite: 46b8ddca-0176-4d21-8aac-185dd6fc2854 -->

**Put in the values:** loads $= \mathbf{1}$ (the first read), reads served per load $= 200 \div 1 = \mathbf{200}$ across the window on this model, the fill being one `SET` with `EX` — the command scratch-verified with sessions and counters in [[databases/engines/redis/02-modelling-the-data-1|lesson 02]]. The backend subject measures the real incidents around this shape (stampede locks, jittered expiries, invalidation races) in [[backend/09-caching/index|its caching section]]; this lesson's claim stops at the arithmetic and the command. A versioned fill (`gen:menu:2`) is also the migration shape of section 4: readers adopt the new name, the old generation drains unread.

![Menu reads against database loads with a warm cache: 200 reads served per load, modelled.](images/rd-10-cache-aside.svg)

## Worked example 4: backfilling a key generation, and the flush that must not migrate
<!-- bite: 71767172-cd29-4f63-9a0b-c6bf7f0c9ae6 -->

**Formula.** Backfill batches $=$ ceiling(keys $\div$ batch size); a completed versioned backfill reruns to $0$ new keys because the versioned name is the record. `FLUSHDB` deletes all keys in the selected database: at-risk count $=$ `DBSIZE` for that database.

**Knowns:** 6 dish cache keys to move from generation 1 to 2, batches of 2 (modelled). Scratch separately: `FLUSHDB` answered `OK` and left `DBSIZE` $0$ on a throwaway database.

**Want:** batch count and sizes, rerun effect, and the flush's at-risk count form $= ?$

## Worked example 4 continued: backfilling a key generation, and the flush that must not migrate
<!-- bite: 79bd127d-3206-4f1a-bf9e-171d1c7acb0e -->

**Put in the values:** batches $= 6 \div 2 = \mathbf{3}$ batches of sizes $(2, 2, 2)$; a rerun after completion rewrites $\mathbf{0}$ keys, the versioned name itself being the completion record — the modelled shape of section 4. Against that, the flush: one command, entire selected database gone, at-risk set $=$ every key `DBSIZE` counted for the database you selected, sessions and counters included. On scratch that was a throwaway database reading $0$ afterwards; in a shared production database it is an incident with a one-word cause. Migrations rename and drain; they never flush what they do not solely own.

![Moving cached dishes to a new key generation in three batches of two, modelled.](images/rd-10-versioned-keys.svg)

![One flush command empties a whole logical database: on scratch it answered OK and DBSIZE read 0.](images/rd-10-flush-danger.svg)

## Common pitfalls
<!-- bite: eabd56c4-504c-47e3-b71c-83e65c248625 -->

1. **Assuming the library adds guarantees.** Pipelines and `multi()` sugar emit [[databases/engines/redis/04-querying-1|lesson 04]]/05 commands with identical honesty: no rollback, no freshness, no indexes. Read the server's contract, not the method chain's confidence.
2. **Serving queries from the subscriber connection.** A subscribed connection cannot run commands ([[databases/engines/redis/04-querying-1|lesson 04]]). Every listening process parks a dedicated connection; pools that forget it deadlock their own pub/sub.
3. **Sizing pools by copy, forgetting copies.** One copy's pool of 25 is innocent; twelve copies are 300 before workers. Budget the product (worked example 1), subscribers included.
4. **Migrating by `FLUSHDB` on a shared database.** One command deletes every job's keys in that database (worked example 4). Version, dual-read, or rebuild a lane you solely own.
5. **Caching without an expiry or invalidation story.** Cache-aside's fill needs its `EX` and its delete-on-write/version discipline; [[backend/09-caching/index|the backend caching lessons]] measure what happens without them (stampedes, stale races).
6. **Holding unrebuildable state as if Redis were the record.** Sessions and counters are chosen rebuildable-or-acceptable-loss ([[databases/engines/redis/02-modelling-the-data-1|lesson 02]]). Anything else belongs in PostgreSQL, reached through the backend's other client.

## Limits: where this backend story bends
<!-- bite: 88486de9-37e6-4999-b5c8-96a1e93fed80 -->

- **No driver was run for this subject.** Client spellings follow the vault's backend labs (the `redis` package 6.3.1, `createClient`); pool waiting behaviour, reconnect shapes and library `multi()` result formats on the installed versions are queued for the live list. Command replies underneath were scratch-verified in [[databases/engines/redis/02-modelling-the-data-1|lesson 02]] to [[databases/engines/redis/17-operating-it-2|lesson 17]].
- **Reference client examples are corrected, not carried.** The folded reference's ioredis shapes (section 4.9) and older `HMSET`/pipeline spellings are taught as shapes here; where they conflict with the vault's pinned stack, the backend section governs.
- **No schema, no migrations framework.** Versioned keys and dual-reads are conventions your code keeps; the server checks nothing, and a missed backfill batch is invisible until a reader falls back.
- **The backend section owns the measurements.** Stampede counts, invalidation races and cache timings live in [[backend/09-caching/index|09 — Caching]], run against real stacks. This lesson prices trips and claims; it does not re-measure their labs.
- **PostgreSQL remains the record.** Everything from a backend that must survive audit lives there; Redis from a backend is speed, rebuilt or repopulated when lost.

## Check your understanding: worked problems
<!-- bite: aea2485b-6c52-4ae7-9b9a-f164609e0b73 -->

Fresh numbers, same methods. The first two answers are asserted in the diagram script's quiz checks.

1. <!-- q: exact id="22a3937c" answer="80" -->
   Eight copies pool 10 connections each. Connections claimed by the copies?

   <details><summary>Answer</summary>

   80. $8 \times 10 = \mathbf{80}$, worked example 1 with pool 10.
   </details>

2. <!-- q: exact id="6f96e9bc" answer="3" -->
   Nine keys are backfilled in batches of 4. How many batches?

   <details><summary>Answer</summary>

   3 batches, sizes $(4, 4, 1)$: $4 + 4 + 1 = 9$, worked example 4's batching at a non-dividing size.
   </details>

3. <!-- q: open id="3229bd14" -->
   A menu page pipelines six dish reads (1 trip) and then, on a price-change reply, must branch. Why does the pipeline end there, and what begins?

   <details><summary>Answer</summary>

   Model answer: replies are read only after all commands are sent, so no command in the batch can depend on an earlier reply ([[databases/engines/redis/04-querying-1|lesson 04]]). The branch begins as a second trip or a server-side Lua decision ([[databases/engines/redis/08-transactions-and-concurrency-1|lesson 08]]), not inside the pipeline.
   </details>

4. <!-- q: open id="32ff80a0" -->
   A team proposes storing orders only in Redis hashes "because the backend already pools Redis nicely". Refuse it in this subject's terms, naming the two facts that decide.

   <details><summary>Answer</summary>

   Model answer: (1) Redis here is a rebuildable lane, and its loss windows (snapshot gap or skipped flush, [[databases/engines/redis/14-backups-and-recovery-1|lesson 14]]) would lose the order book itself; (2) its transactions do not roll back ([[databases/engines/redis/08-transactions-and-concurrency-1|lesson 08]]), so order-plus-payment atomicity has no home here. Orders live in PostgreSQL, the system of record ([[databases/engines/redis/02-modelling-the-data-1|lesson 02]]); Redis caches and notifies beside it.
   </details>

## Practice: from the terminal's side of the wire
<!-- bite: 198d057f-8536-4071-a29a-9036547d9bed -->

1. Price your backend claim on paper: copies × pools + worker + one subscriber per listener, against your server's live `CONFIG GET maxclients`. Write the sum where a scaling change would see it.
2. Re-run [[databases/engines/redis/04-querying-1|lesson 04]]'s trip counts as the library would send them: six dish reads separately (6 trips) and in one pipeline (1 trip); confirm identical answers.
3. Fill `gen:menu:1` with `SET ... EX` after a simulated load; read it 199 more times by script and count loads (1). Then backfill six dish keys to generation 2 in batches of 2 and confirm a rerun rewrites 0.
4. On a throwaway database only, run `FLUSHDB`, read `DBSIZE` $0$, and write down what a shared production database would have lost — the habit that prevents it.

**Done when** the connection sum names every claimant class, the trip counts are 6 against 1 with identical forms, the cache-aside model reads 200 per load, the backfill completes in 3 batches with a 0-rewrite rerun, and the flush drill stayed on a database nobody else owns.

## Before moving on
<!-- bite: 1d8c766f-acf6-4655-998e-bbd1df257fa8 -->

You are ready for the next note when you can, without looking:

- budget connections from the backend side, subscribers included, against the live ceiling;
- price cache-aside in trips and loads, with its expiry and invalidation companions named;
- migrate by versioned keys and batches, and recite why `FLUSHDB` is never a migration on a shared database.

**Recap:** a client library pools, pipelines and parks subscribers — courtesies over unchanged server contracts. From a backend, Redis serves the menu cache, sessions and counters beside PostgreSQL's record; pools multiply per copy against one ceiling; and data shape changes travel by versioned names and batched rewrites, honestly schema-less.

**Previous:** [[databases/engines/redis/18-from-a-backend-1|18 — From a Backend 1: Clients, Cache-Aside and Pools]].

**Next:** none in this subject; the Redis subject closes here. For the theory each lesson linked, return to the [[databases/index|databases subject]]; for the measured backend patterns, continue in [[backend/09-caching/index|09 — Caching]].

## Related
<!-- bite: d760491f-4312-4896-ba4f-1e82bfd5b41b -->
- Previous: [[databases/engines/redis/18-from-a-backend-1|18 — From a Backend 1: Clients, Cache-Aside and Pools]] — the client library, cache-aside, pools and subscribers, and why there is no schema to migrate.

- Theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]], spent from the client side here.
- The measured home of these patterns: [[backend/09-caching/01-redis-1/index|Redis 1]] and [[backend/09-caching/index|09 — Caching]].
- System of record beside this lane: [[databases/engines/postgresql/index|PostgreSQL]].
- Subject home: [[databases/engines/redis/index|Redis]].

## About this lesson
<!-- bite: 15bf8204-625b-4c0d-b45e-1a268d654fb7 -->

**Level:** Intermediate. Part of the Redis subject, part 2 of 2 on using it from a backend, closing it. Covers client-library courtesies (pools, pipelines, `multi()`, dedicated subscriber connections) over unchanged server contracts, backend connection budgeting against the live-read ceiling, the cache-aside menu pattern priced in trips and loads, and honest schema-less migration by versioned keys, dual-reads and sole-owned rebuilds — with `FLUSHDB` named as the anti-migration on shared databases. Folded from the former NoSQL reference section 4.9 (Node client shapes: single, cluster, pipeline, `MULTI`) with its `ioredis` spellings corrected to the vault's pinned `redis` package (6.3.1, `createClient`) as used in [[backend/09-caching/index|the backend caching section]], and credited here rather than copied; the reference's cache-module example is not carried. Built on the backend caching section's patterns ([[backend/09-caching/01-redis-1/index|Redis 1]] onward, linked from section 2) — its stampede, race and invalidation measurements are referenced, not re-run. No driver was run for this subject: pool behaviour, reconnect shapes and `multi()` result formats on the installed client are queued for the first live backend run in the subject's live-check list; command-level claims underneath (pipeline trips, `SET EX` fills, `FLUSHDB` emptying a throwaway database to `DBSIZE` 0) were scratch-verified on Redis 7.4.9 (`redis:7-alpine`) in earlier lessons and are labelled scratch where quoted. Redis is stated plainly throughout as not the system of record for orders or money; PostgreSQL owns that record.
