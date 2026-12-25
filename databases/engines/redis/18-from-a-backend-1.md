---
id: e0ea7a70-ce2c-48ef-85e5-eb8ff3e1c660
---

# From a Backend 1: Clients, Cache-Aside and Pools

**Using Redis from a backend is sending the same commands through a client library that pools connections, batches trips, and dedicates one connection to subscribing — while every correctness property stays exactly where the server put it.**

## Before you start
<!-- bite: e1d75137-03e0-4769-9c56-99d6df4b2dcb -->

You need:

- the operating panel from [[databases/engines/redis/16-operating-it-1|16 — Operating It 1: INFO, Connections, Slow Commands and Memory]] and the command fluency of [[databases/engines/redis/02-modelling-the-data-1|lesson 02]] to [[databases/engines/redis/09-transactions-and-concurrency-2|lesson 09]];
- the theory counterpart first: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]] for connection discipline in the large. This lesson is the Redis-facing side of backend work: what the server sees from application code, which this subject teaches in RESP-shaped commands and trip arithmetic even where no driver was run. The vault's backend caching section is the worked home of these patterns: [[backend/09-caching/index|09 — Caching]], opening with [[backend/09-caching/01-redis-1/index|Redis 1]].

**After this lesson you will be able to:**

1. state what a client library adds over raw commands (pipelines, pools, subscribers) and what it cannot add (atomic decisions, fresh reads);
2. budget connections from the backend side — copies × pools + worker + subscribers — against the live-read server ceiling;
3. run the menu cache-aside pattern with trip counts, and name the stampede and invalidation shapes the backend section measures;
4. migrate Redis data honestly: versioned key names and batched rewrites, with the schema-migration story stated as what it is not.

**How to study it:** driver shapes below are named from the vault's backend work and flagged where a live driver run is queued; every command-level claim was scratch-verified in earlier lessons and cross-referenced. Counts that are models say so in their sentences.

## What using Redis from a backend is
<!-- bite: 7f7432d6-1c54-4cd3-8a7f-1832366152bb -->

The commands were easy in a terminal, so what changes when three app copies, a worker and a subscriber all share one Redis? A library cannot make a read fresh (replicas trail, [[databases/engines/redis/12-replication-and-scaling-1|lesson 12]]), cannot make `MULTI` roll back ([[databases/engines/redis/08-transactions-and-concurrency-1|lesson 08]]), and cannot invent a secondary index ([[databases/engines/redis/06-indexes-1|lesson 06]]); it can only stop wasting round trips and connections. The vault's backend work uses the `redis` npm package (pinned at 6.3.1 in its labs) with `createClient` — the connection shapes below follow that stack and correct the older ioredis examples in the folded reference, which are named as superseded where they appear. Pools are per process: three app copies are three pools against one server ceiling, the multiplication [[databases/engines/redis/16-operating-it-1|lesson 16]] budgets.

The pattern this lesson exists for is the one the backend section opens with: the menu cache. A menu read checks Redis, loads from PostgreSQL on a miss, and fills the cache with an expiry; 200 reads with one cold load is the modelled shape worked example 3 prices, and [[backend/09-caching/01-redis-1/index|Redis 1]] and its sequels measure the stampedes, races and invalidations around it on the same server commands taught here.

## Think of it like this
<!-- bite: bc97880e-c87e-4af4-b065-8255bdb01293 -->

Think of each app copy as a waiter with a small tray of order slips (its pool). The kitchen (Redis) serves one slip at a time at its single pass. A waiter who walks to the pass for every slip wastes journeys (round trips); one who carries a stack per journey pipelines. The pool is the tray size: copies times trays must fit the pass's patience (`maxclients`), and one waiter is stationed at the doorbell (the subscriber connection) doing nothing else.

**Where the picture stops working.** Trays and journeys are the library's courtesy; the kitchen's rules are unchanged by politeness. A stack of slips still stamps neighbours after a bad slip ([[databases/engines/redis/08-transactions-and-concurrency-1|lesson 08]]), a tray read still trails replica boards ([[databases/engines/redis/12-replication-and-scaling-1|lesson 12]]), and no tray size creates an index the kitchen never kept ([[databases/engines/redis/06-indexes-1|lesson 06]]). The worked examples price the courtesy and name the rules it cannot move.

## Where we stopped
<!-- bite: 63c1d89f-5f94-44aa-99d9-4f36e90411fc -->

[[databases/engines/redis/16-operating-it-1|Lesson 16]] ended with the panel read on scratch: `maxclients` 10000 live-read, slow log baseline empty, fragmentation understood as weather. The server is being operated. This closing lesson connects it to the code that has been knocking since [[databases/engines/redis/01-installing-redis-and-connecting|lesson 01]], from the backend side only — driver spellings named, behaviour queued where no driver ran.

## Terms used in this lesson
<!-- bite: cf9c03f6-724b-46f8-9257-6310ae70ade0 -->

1. **Client library**: This is the package speaking RESP for your code, such as the `redis` npm package's `createClient` in the vault's backend labs, pooling and pipelining on your behalf.
2. **Connection pool**: This is a process-local set of reusable connections, such as 25 per app copy claimed against the server ceiling in worked example 1.
3. **Pipeline (library)**: This is the client's batched-send API (and its `multi()` transaction builder), one trip for many commands, replies read after sending, as in [[databases/engines/redis/04-querying-1|lesson 04]].
4. **Cache-aside**: This is the read pattern "check Redis, on miss load from the record and fill the cache with an expiry", such as menu reads after one cold load serving 199 more.
5. **Subscriber connection**: This is a dedicated pooled-out connection parked in `SUBSCRIBE`, unable to run queries until it unsubscribes, one per process that listens.

## More terms used in this lesson
<!-- bite: 2811df80-c615-4ed6-a5b3-faeb4c3e9269 -->

6. **Versioned key**: This is a key name carrying its schema generation, such as `gen:menu:2` replacing `gen:menu:1`, so migration is a rename the readers adopt, not a rewrite under them.
7. **Migration (Redis honesty)**: This is changing key shapes by dual-read or versioned cutover with batched rewrites; there is no DDL, no constraint, and no server-checked schema to migrate.

## 1. The client library: what it adds, what it cannot
<!-- bite: 77c6a578-1db3-4597-a9c6-ccaa3caf20c2 -->

A client library (the vault's backend labs pin the `redis` package at 6.3.1, `createClient` throughout) adds three courtesies: a pool so connections are reused instead of dialled per request; a pipeline builder so batched commands cost one trip ([[databases/engines/redis/04-querying-1|lesson 04]]'s arithmetic, library-shaped); and a `multi()` builder emitting `MULTI`/`EXEC` with [[databases/engines/redis/08-transactions-and-concurrency-1|lesson 08]]'s exact honesty — queued errors abort, run-time errors sit in the results array, nothing rolls back, whatever the method chain looks like. It cannot add freshness, atomicity beyond the server's scripts, indexes the data model lacks, or a schema the server enforces. The reference material's Node section teaches the same shapes through `ioredis` (its `defineCommand` Lua wrapper, its `pipeline()` and `multi()` examples); ioredis is a living library but it is not this vault's pinned stack, so this subject names the shapes and defers spellings to the backend section that runs them — a correction carried openly, lesson 18's About records it.

```typescript
// shape only — the vault backend labs pin the redis package (6.3.1) and run this
const client = createClient({ url: process.env.REDIS_URL });
await client.connect();
await client.pipeline()               // one trip: many commands
  .hGetAll('dish:1')                  // (shape sketch, not a run)
  .exec();
```

## 2. Cache-aside for the menu: the pattern, priced
<!-- bite: 8f6b8672-7b5e-4f8b-a556-1a89a2b736c5 -->

The backend section's opening pattern, in this subject's commands: `GET gen:menu:<version>` (or the dish hash `HGETALL`); on a hit, serve; on a miss, load rows from PostgreSQL, `SET ... EX <ttl>` the rendered menu (or `HSET` the dish), and serve. [[backend/09-caching/index|09 — Caching]] measures the consequences lesson by lesson — stampedes on expiry (one loader via an `NX` lock, [[databases/engines/redis/08-transactions-and-concurrency-1|lesson 08]]'s shape), the delete-on-write invalidation race and its versioned-key fix, tag and `SCAN` invalidation at 100,000 keys. This subject's contribution is the command-level price: one trip per hit once pipelined or `MGET`-batched, one load per expiry window, and the fill itself a plain `SET EX` scratch-verified in [[databases/engines/redis/02-modelling-the-data-1|lesson 02]]. Worked example 3 prices the modelled version: 200 reads, 1 cold load.

## 3. Pools and subscribers from the backend side
<!-- bite: eb3e258f-58e5-4fc9-85f6-bbe9fbc2af1a -->

[[databases/engines/redis/16-operating-it-1|Lesson 16]] budgeted the server side (copies × pools against the live-read 10000). The backend side adds the claimants unit tests forget: the worker's pool, and one subscriber connection per listening process ([[databases/engines/redis/04-querying-1|lesson 04]]: a subscribed connection can run nothing else, so it cannot come from the query pool). Worked example 1 prices a stated shape: four copies at pool 25 plus a worker at 25 claim 125 — trivial against 10000, which is precisely why Redis ceilings rarely bind until someone multiplies pools by copies in a scaling change and discovers the sum at 3 a.m. The defence is the stated budget, written where scaling decisions are made, subscribers included.

## 4. Migrations, honestly: there is no schema to migrate
<!-- bite: be3f13de-45e1-465c-8f12-2fdffda79472 -->

A relational migration alters columns under constraints; Redis has neither. What changes over a system's life is key shapes and value encodings — dish `price` becoming `price_naira`, a session string becoming a hash, the menu cache gaining a generation. The honest tools are three. Versioned keys: write new reads to `gen:menu:2`, backfill in batches, switch readers, delete the old generation when drained (worked example 3's shape). Dual-read transitions: read new, fall back to old, write new — safe and slow, bounded by a removal date. Rebuilds: since every Redis lane is rebuildable from PostgreSQL ([[databases/engines/redis/02-modelling-the-data-1|lesson 02]]), the cheapest migration is often flushing the lane and letting it refill, for caches — never for anything unrebuildable, of which Redis should hold none. And the anti-pattern, named plainly: `FLUSHDB` in production as a "migration" deletes sessions, counters and caches in one command (worked example 4); scratch answered its `OK` and `DBSIZE` $0$ for a reason this lesson wants felt, on a throwaway server only.

## Check your understanding
<!-- bite: bcea8a99-5293-4b77-9193-db64b4ea8e76 -->

Try each one before you open the answer.

1. <!-- q: mcq id="acf28da5" -->
   A backend's `multi()` chain emits three commands; the middle one errors at run time. What does the library's promise amount to?

   - [ ] Full rollback, like a SQL transaction
   - [x] The server's `EXEC` array with an error slot; siblings applied ([[databases/engines/redis/08-transactions-and-concurrency-1|lesson 08]])
   - [ ] The library silently retries the block
   - [ ] Nothing runs

   <details><summary>Answer</summary>

   The server's honesty, sugared: run-time errors sit in the results and neighbours stay applied. Client syntax adds no rollback the server did not promise — [[databases/engines/redis/08-transactions-and-concurrency-1|lesson 08]]'s `(1, error, 1)`.
   </details>

2. <!-- q: open id="f327e676" -->
   Why does each listening process need a subscriber connection outside its query pool?

   <details><summary>Answer</summary>

   Model answer: a connection parked in `SUBSCRIBE` cannot run other commands ([[databases/engines/redis/04-querying-1|lesson 04]]), so borrowing one from the query pool would stall queries behind the subscription — or the subscription behind queries. One dedicated connection per listening process, budgeted in [[databases/engines/redis/16-operating-it-1|lesson 16]]'s sum.
   </details>

3. <!-- q: exact id="d63fdd30" answer="80" -->
   Eight app copies each pool 10 connections. How many connections do the copies claim before workers?

   <details><summary>Answer</summary>

   80. $8 \times 10 = \mathbf{80}$ claimed by the copies alone, worked example 1's multiplication at the quiz's sizes.
   </details>

4. <!-- q: mcq id="1eb1f507" -->
   A cache key-shape migration is planned as `FLUSHDB` then refill, on the shared production database holding sessions. Verdict?

   - [ ] Fine; refill is instant
   - [x] Unsafe: one command deletes sessions and counters too; version the keys or rebuild only a lane you solely own
   - [ ] Fine if run at night
   - [ ] Required before any rename

   <details><summary>Answer</summary>

   Unsafe. `FLUSHDB` empties the selected database wholesale (worked example 4); versioned cutover or a sole-owned rebuild migrates without deleting other jobs' state.
   </details>

5. <!-- q: open id="3808fee5" -->
   In cache-aside, what two companions must the filling `SET` have before the pattern is safe to serve traffic?

   <details><summary>Answer</summary>

   Model answer: an expiry (`EX`, bounding staleness) and an invalidation story on writes (delete-on-write or versioned names, per the backend caching lessons). The fill command alone caches forever and serves the race the backend section measures — sections 2 and 4.
   </details>

## Before moving on
<!-- bite: 36225a72-3218-4706-b2f9-fd37b51d3631 -->

You can use Redis from code with cache-aside, a pool and a subscriber. **Next:** [[databases/engines/redis/19-from-a-backend-2|19 — From a Backend 2: Clients, Cache-Aside and Pools, Worked]], which counts the backend's connections, reads six dishes in one trip, prices cache-aside and backfills a key generation.

## Related
<!-- bite: 4896225a-fcd9-49d2-84e8-300b0fd338a4 -->

- Theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]], spent from the client side here.
- The measured home of these patterns: [[backend/09-caching/01-redis-1/index|Redis 1]] and [[backend/09-caching/index|09 — Caching]].
- System of record beside this lane: [[databases/engines/postgresql/index|PostgreSQL]].
- Subject home: [[databases/engines/redis/index|Redis]].

## About this lesson
<!-- bite: 68ec714e-b4fd-407c-be9b-8856f1c120d7 -->

**Level:** Intermediate. Part of the Redis subject, part 1 of 2 on using it from a backend. Covers client-library courtesies (pools, pipelines, `multi()`, dedicated subscriber connections) over unchanged server contracts, backend connection budgeting against the live-read ceiling, the cache-aside menu pattern priced in trips and loads, and honest schema-less migration by versioned keys, dual-reads and sole-owned rebuilds — with `FLUSHDB` named as the anti-migration on shared databases. Folded from the former NoSQL reference section 4.9 (Node client shapes: single, cluster, pipeline, `MULTI`) with its `ioredis` spellings corrected to the vault's pinned `redis` package (6.3.1, `createClient`) as used in [[backend/09-caching/index|the backend caching section]], and credited here rather than copied; the reference's cache-module example is not carried. Built on the backend caching section's patterns ([[backend/09-caching/01-redis-1/index|Redis 1]] onward, linked from section 2) — its stampede, race and invalidation measurements are referenced, not re-run. No driver was run for this subject: pool behaviour, reconnect shapes and `multi()` result formats on the installed client are queued for the first live backend run in the subject's live-check list; command-level claims underneath (pipeline trips, `SET EX` fills, `FLUSHDB` emptying a throwaway database to `DBSIZE` 0) were scratch-verified on Redis 7.4.9 (`redis:7-alpine`) in earlier lessons and are labelled scratch where quoted. Redis is stated plainly throughout as not the system of record for orders or money; PostgreSQL owns that record.
