---
id: 941ecfb6-218e-486b-97a8-848d9263cba8
---

# From a Backend

**Using Redis from a backend is sending the same commands through a client library that pools connections, batches trips, and dedicates one connection to subscribing — while every correctness property stays exactly where the server put it.**

## Before you start
<!-- bite: 60ddc629-973e-468a-87cf-8cc5b2b40f1c -->

You need:

- the operating panel from [[databases/engines/redis/09-operating-it|09 — Operating It]] and the command fluency of lessons 02 to 05;
- the theory counterpart first: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]] for connection discipline in the large. This lesson is the Redis-facing side of backend work: what the server sees from application code, which this subject teaches in RESP-shaped commands and trip arithmetic even where no driver was run. The vault's backend caching section is the worked home of these patterns: [[backend/09-caching/index|09 — Caching]], opening with [[backend/09-caching/01-redis-1/index|Redis 1]].

**After this lesson you will be able to:**

1. state what a client library adds over raw commands (pipelines, pools, subscribers) and what it cannot add (atomic decisions, fresh reads);
2. budget connections from the backend side — copies × pools + worker + subscribers — against the live-read server ceiling;
3. run the menu cache-aside pattern with trip counts, and name the stampede and invalidation shapes the backend section measures;
4. migrate Redis data honestly: versioned key names and batched rewrites, with the schema-migration story stated as what it is not.

**How to study it:** driver shapes below are named from the vault's backend work and flagged where a live driver run is queued; every command-level claim was scratch-verified in earlier lessons and cross-referenced. Counts that are models say so in their sentences.

## What using Redis from a backend is
<!-- bite: 7f7432d6-1c54-4cd3-8a7f-1832366152bb -->

The commands were easy in a terminal, so what changes when three app copies, a worker and a subscriber all share one Redis? A library cannot make a read fresh (replicas trail, lesson 07), cannot make `MULTI` roll back (lesson 05), and cannot invent a secondary index (lesson 04); it can only stop wasting round trips and connections. The vault's backend work uses the `redis` npm package (pinned at 6.3.1 in its labs) with `createClient` — the connection shapes below follow that stack and correct the older ioredis examples in the folded reference, which are named as superseded where they appear. Pools are per process: three app copies are three pools against one server ceiling, the multiplication lesson 09 budgets.

The pattern this lesson exists for is the one the backend section opens with: the menu cache. A menu read checks Redis, loads from PostgreSQL on a miss, and fills the cache with an expiry; 200 reads with one cold load is the modelled shape worked example 3 prices, and [[backend/09-caching/01-redis-1/index|Redis 1]] and its sequels measure the stampedes, races and invalidations around it on the same server commands taught here.

## Think of it like this
<!-- bite: bc97880e-c87e-4af4-b065-8255bdb01293 -->

Think of each app copy as a waiter with a small tray of order slips (its pool). The kitchen (Redis) serves one slip at a time at its single pass. A waiter who walks to the pass for every slip wastes journeys (round trips); one who carries a stack per journey pipelines. The pool is the tray size: copies times trays must fit the pass's patience (`maxclients`), and one waiter is stationed at the doorbell (the subscriber connection) doing nothing else.

**Where the picture stops working.** Trays and journeys are the library's courtesy; the kitchen's rules are unchanged by politeness. A stack of slips still stamps neighbours after a bad slip (lesson 05), a tray read still trails replica boards (lesson 07), and no tray size creates an index the kitchen never kept (lesson 04). The worked examples price the courtesy and name the rules it cannot move.

## Where we stopped
<!-- bite: 63c1d89f-5f94-44aa-99d9-4f36e90411fc -->

Lesson 09 ended with the panel read on scratch: `maxclients` 10000 live-read, slow log baseline empty, fragmentation understood as weather. The server is being operated. This closing lesson connects it to the code that has been knocking since lesson 01, from the backend side only — driver spellings named, behaviour queued where no driver ran.

## Terms used in this lesson
<!-- bite: cf9c03f6-724b-46f8-9257-6310ae70ade0 -->

1. **Client library**: This is the package speaking RESP for your code, such as the `redis` npm package's `createClient` in the vault's backend labs, pooling and pipelining on your behalf.
2. **Connection pool**: This is a process-local set of reusable connections, such as 25 per app copy claimed against the server ceiling in worked example 1.
3. **Pipeline (library)**: This is the client's batched-send API (and its `multi()` transaction builder), one trip for many commands, replies read after sending, as in lesson 03.
4. **Cache-aside**: This is the read pattern "check Redis, on miss load from the record and fill the cache with an expiry", such as menu reads after one cold load serving 199 more.
5. **Subscriber connection**: This is a dedicated pooled-out connection parked in `SUBSCRIBE`, unable to run queries until it unsubscribes, one per process that listens.

## More terms used in this lesson
<!-- bite: 2811df80-c615-4ed6-a5b3-faeb4c3e9269 -->

6. **Versioned key**: This is a key name carrying its schema generation, such as `gen:menu:2` replacing `gen:menu:1`, so migration is a rename the readers adopt, not a rewrite under them.
7. **Migration (Redis honesty)**: This is changing key shapes by dual-read or versioned cutover with batched rewrites; there is no DDL, no constraint, and no server-checked schema to migrate.

## 1. The client library: what it adds, what it cannot
<!-- bite: 77c6a578-1db3-4597-a9c6-ccaa3caf20c2 -->

A client library (the vault's backend labs pin the `redis` package at 6.3.1, `createClient` throughout) adds three courtesies: a pool so connections are reused instead of dialled per request; a pipeline builder so batched commands cost one trip (lesson 03's arithmetic, library-shaped); and a `multi()` builder emitting `MULTI`/`EXEC` with lesson 05's exact honesty — queued errors abort, run-time errors sit in the results array, nothing rolls back, whatever the method chain looks like. It cannot add freshness, atomicity beyond the server's scripts, indexes the data model lacks, or a schema the server enforces. The reference material's Node section teaches the same shapes through `ioredis` (its `defineCommand` Lua wrapper, its `pipeline()` and `multi()` examples); ioredis is a living library but it is not this vault's pinned stack, so this subject names the shapes and defers spellings to the backend section that runs them — a correction carried openly, lesson 10's About records it.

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

The backend section's opening pattern, in this subject's commands: `GET gen:menu:<version>` (or the dish hash `HGETALL`); on a hit, serve; on a miss, load rows from PostgreSQL, `SET ... EX <ttl>` the rendered menu (or `HSET` the dish), and serve. [[backend/09-caching/index|09 — Caching]] measures the consequences lesson by lesson — stampedes on expiry (one loader via an `NX` lock, lesson 05's shape), the delete-on-write invalidation race and its versioned-key fix, tag and `SCAN` invalidation at 100,000 keys. This subject's contribution is the command-level price: one trip per hit once pipelined or `MGET`-batched, one load per expiry window, and the fill itself a plain `SET EX` scratch-verified in lesson 02. Worked example 3 prices the modelled version: 200 reads, 1 cold load.

## 3. Pools and subscribers from the backend side
<!-- bite: eb3e258f-58e5-4fc9-85f6-bbe9fbc2af1a -->

Lesson 09 budgeted the server side (copies × pools against the live-read 10000). The backend side adds the claimants unit tests forget: the worker's pool, and one subscriber connection per listening process (lesson 03: a subscribed connection can run nothing else, so it cannot come from the query pool). Worked example 1 prices a stated shape: four copies at pool 25 plus a worker at 25 claim 125 — trivial against 10000, which is precisely why Redis ceilings rarely bind until someone multiplies pools by copies in a scaling change and discovers the sum at 3 a.m. The defence is the stated budget, written where scaling decisions are made, subscribers included.

## 4. Migrations, honestly: there is no schema to migrate
<!-- bite: be3f13de-45e1-465c-8f12-2fdffda79472 -->

A relational migration alters columns under constraints; Redis has neither. What changes over a system's life is key shapes and value encodings — dish `price` becoming `price_naira`, a session string becoming a hash, the menu cache gaining a generation. The honest tools are three. Versioned keys: write new reads to `gen:menu:2`, backfill in batches, switch readers, delete the old generation when drained (worked example 3's shape). Dual-read transitions: read new, fall back to old, write new — safe and slow, bounded by a removal date. Rebuilds: since every Redis lane is rebuildable from PostgreSQL (lesson 02), the cheapest migration is often flushing the lane and letting it refill, for caches — never for anything unrebuildable, of which Redis should hold none. And the anti-pattern, named plainly: `FLUSHDB` in production as a "migration" deletes sessions, counters and caches in one command (worked example 4); scratch answered its `OK` and `DBSIZE` $0$ for a reason this lesson wants felt, on a throwaway server only.

## Worked example 1: the backend's connection claim
<!-- bite: fed48aa9-6d33-4840-b755-a05d63d60e72 -->

**Formula.** Server connections claimed $=$ copies $\times$ pool $+$ worker pool $+$ subscriber connections. Headroom $=$ live-read `maxclients` $-$ claimed.

**Knowns:** scratch-read ceiling $10000$ (lesson 09). Modelled backend: 4 app copies pooling 25 each, 1 worker pooling 25, subscribers counted inside the pools' headroom note.

**Want:** total claimed and headroom $= ?$

## Worked example 1 continued: the backend's connection claim
<!-- bite: 1e0b18fb-af39-448f-9988-8deff3474834 -->

**Put in the values:** claimed $= 4 \times 25 + 25 = 100 + 25 = \mathbf{125}$ connections (plus one parked subscriber per listening process, small against this headroom but always named). Headroom $= 10000 - 125 = \mathbf{9875}$. The numbers are the stated model against the scratch-read cap; no driver was run for this subject, and the live queue carries real pool behaviour on the pinned client. The discipline being priced is the same as lesson 09's, from the other side of the wire: pools multiply per copy, so the budget is written before the copies are.

![Backend connections against the scratch-read cap of 10000: four copies and a worker claim 125, modelled pools.](images/rd-10-pool-budget.svg)

## Worked example 2: six dishes, one trip
<!-- bite: 05b40190-99ab-4f06-8d64-00d2524fef8c -->

**Formula.** Separate `HGETALL`s for $n$ dishes cost $n$ trips; one pipeline costs $1$ trip and returns $n$ replies in order, identical answers (lesson 03's scratch-verified arithmetic).

**Knowns:** a menu page needs the six seed dish hashes. String cousin scratch-verified: `MGET` answered three values in 1 trip; a 100-command pipeline answered in 1 trip.

**Want:** trips by each method for the six dishes $= ?$

## Worked example 2 continued: six dishes, one trip
<!-- bite: ee61c89d-9ed1-423a-886e-ad2b47875d90 -->

**Put in the values:** six separate reads cost $\mathbf{6}$ trips. One pipeline of six `HGETALL` commands costs $\mathbf{1}$ trip and returns the same six forms in send order — saving $6 - 1 = \mathbf{5}$ trips per menu load, at menu-page frequency. The library's pipeline builder changes nothing about the answers, only the walking (lesson 03); and the moment the page must branch on a reply (price changed mid-load?), the batch ends and a script or a second trip begins.

![One hundred pipelined increments return in a single trip, the trip arithmetic behind the six-dish pipeline.](images/rd-03-pipeline-hundred.svg)

## Worked example 3: two hundred reads, one cold load
<!-- bite: 4f0010e2-0081-4308-a087-93c8abac7a79 -->

**Formula.** Database loads $=$ misses in the window; reads served per load $=$ window reads $\div$ loads. The filling `SET ... EX` was scratch-verified in lesson 02.

**Knowns:** modelled on the backend caching section's figures: 200 menu reads inside one TTL window, cache cold at the first. One `SET gen:menu:1 ... EX` fill follows the load.

**Want:** loads, reads per load, and the fill's shape $= ?$

## Worked example 3 continued: two hundred reads, one cold load
<!-- bite: 46b8ddca-0176-4d21-8aac-185dd6fc2854 -->

**Put in the values:** loads $= \mathbf{1}$ (the first read), reads served per load $= 200 \div 1 = \mathbf{200}$ across the window on this model, the fill being one `SET` with `EX` — the command scratch-verified with sessions and counters in lesson 02. The backend subject measures the real incidents around this shape (stampede locks, jittered expiries, invalidation races) in [[backend/09-caching/index|its caching section]]; this lesson's claim stops at the arithmetic and the command. A versioned fill (`gen:menu:2`) is also the migration shape of section 4: readers adopt the new name, the old generation drains unread.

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

1. **Assuming the library adds guarantees.** Pipelines and `multi()` sugar emit lesson 03/05 commands with identical honesty: no rollback, no freshness, no indexes. Read the server's contract, not the method chain's confidence.
2. **Serving queries from the subscriber connection.** A subscribed connection cannot run commands (lesson 03). Every listening process parks a dedicated connection; pools that forget it deadlock their own pub/sub.
3. **Sizing pools by copy, forgetting copies.** One copy's pool of 25 is innocent; twelve copies are 300 before workers. Budget the product (worked example 1), subscribers included.
4. **Migrating by `FLUSHDB` on a shared database.** One command deletes every job's keys in that database (worked example 4). Version, dual-read, or rebuild a lane you solely own.
5. **Caching without an expiry or invalidation story.** Cache-aside's fill needs its `EX` and its delete-on-write/version discipline; [[backend/09-caching/index|the backend caching lessons]] measure what happens without them (stampedes, stale races).
6. **Holding unrebuildable state as if Redis were the record.** Sessions and counters are chosen rebuildable-or-acceptable-loss (lesson 02). Anything else belongs in PostgreSQL, reached through the backend's other client.

## Limits: where this backend story bends
<!-- bite: 88486de9-37e6-4999-b5c8-96a1e93fed80 -->

- **No driver was run for this subject.** Client spellings follow the vault's backend labs (the `redis` package 6.3.1, `createClient`); pool waiting behaviour, reconnect shapes and library `multi()` result formats on the installed versions are queued for the live list. Command replies underneath were scratch-verified in lessons 02 to 09.
- **Reference client examples are corrected, not carried.** The folded reference's ioredis shapes (section 4.9) and older `HMSET`/pipeline spellings are taught as shapes here; where they conflict with the vault's pinned stack, the backend section governs.
- **No schema, no migrations framework.** Versioned keys and dual-reads are conventions your code keeps; the server checks nothing, and a missed backfill batch is invisible until a reader falls back.
- **The backend section owns the measurements.** Stampede counts, invalidation races and cache timings live in [[backend/09-caching/index|09 — Caching]], run against real stacks. This lesson prices trips and claims; it does not re-measure their labs.
- **PostgreSQL remains the record.** Everything from a backend that must survive audit lives there; Redis from a backend is speed, rebuilt or repopulated when lost.

## Check your understanding
<!-- bite: bcea8a99-5293-4b77-9193-db64b4ea8e76 -->

Try each one before you open the answer.

1. <!-- q: mcq id="acf28da5" -->
   A backend's `multi()` chain emits three commands; the middle one errors at run time. What does the library's promise amount to?

   - [ ] Full rollback, like a SQL transaction
   - [x] The server's `EXEC` array with an error slot; siblings applied (lesson 05)
   - [ ] The library silently retries the block
   - [ ] Nothing runs

   <details><summary>Answer</summary>

   The server's honesty, sugared: run-time errors sit in the results and neighbours stay applied. Client syntax adds no rollback the server did not promise — lesson 05's `(1, error, 1)`.
   </details>

2. <!-- q: open id="f327e676" -->
   Why does each listening process need a subscriber connection outside its query pool?

   <details><summary>Answer</summary>

   Model answer: a connection parked in `SUBSCRIBE` cannot run other commands (lesson 03), so borrowing one from the query pool would stall queries behind the subscription — or the subscription behind queries. One dedicated connection per listening process, budgeted in lesson 09's sum.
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

   Model answer: replies are read only after all commands are sent, so no command in the batch can depend on an earlier reply (lesson 03). The branch begins as a second trip or a server-side Lua decision (lesson 05), not inside the pipeline.
   </details>

4. <!-- q: open id="32ff80a0" -->
   A team proposes storing orders only in Redis hashes "because the backend already pools Redis nicely". Refuse it in this subject's terms, naming the two facts that decide.

   <details><summary>Answer</summary>

   Model answer: (1) Redis here is a rebuildable lane, and its loss windows (snapshot gap or skipped flush, lesson 08) would lose the order book itself; (2) its transactions do not roll back (lesson 05), so order-plus-payment atomicity has no home here. Orders live in PostgreSQL, the system of record (lesson 02); Redis caches and notifies beside it.
   </details>

## Practice: from the terminal's side of the wire
<!-- bite: 198d057f-8536-4071-a29a-9036547d9bed -->

1. Price your backend claim on paper: copies × pools + worker + one subscriber per listener, against your server's live `CONFIG GET maxclients`. Write the sum where a scaling change would see it.
2. Re-run lesson 03's trip counts as the library would send them: six dish reads separately (6 trips) and in one pipeline (1 trip); confirm identical answers.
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

**Previous:** [[databases/engines/redis/09-operating-it|09 — Operating It]].

**Next:** none in this subject; the Redis subject closes here. For the theory each lesson linked, return to the [[databases/index|databases subject]]; for the measured backend patterns, continue in [[backend/09-caching/index|09 — Caching]].

## Related
<!-- bite: d760491f-4312-4896-ba4f-1e82bfd5b41b -->

- Theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]], spent from the client side here.
- The measured home of these patterns: [[backend/09-caching/01-redis-1/index|Redis 1]] and [[backend/09-caching/index|09 — Caching]].
- System of record beside this lane: [[databases/engines/postgresql/index|PostgreSQL]].
- Subject home: [[databases/engines/redis/index|Redis]].

## About this lesson
<!-- bite: 15bf8204-625b-4c0d-b45e-1a268d654fb7 -->

**Level:** Intermediate. Lesson 10 of the Redis subject, closing it. Covers client-library courtesies (pools, pipelines, `multi()`, dedicated subscriber connections) over unchanged server contracts, backend connection budgeting against the live-read ceiling, the cache-aside menu pattern priced in trips and loads, and honest schema-less migration by versioned keys, dual-reads and sole-owned rebuilds — with `FLUSHDB` named as the anti-migration on shared databases. Folded from the former NoSQL reference section 4.9 (Node client shapes: single, cluster, pipeline, `MULTI`) with its `ioredis` spellings corrected to the vault's pinned `redis` package (6.3.1, `createClient`) as used in [[backend/09-caching/index|the backend caching section]], and credited here rather than copied; the reference's cache-module example is not carried. Built on the backend caching section's patterns ([[backend/09-caching/01-redis-1/index|Redis 1]] onward, linked from section 2) — its stampede, race and invalidation measurements are referenced, not re-run. No driver was run for this subject: pool behaviour, reconnect shapes and `multi()` result formats on the installed client are queued for the first live backend run in the subject's live-check list; command-level claims underneath (pipeline trips, `SET EX` fills, `FLUSHDB` emptying a throwaway database to `DBSIZE` 0) were scratch-verified on Redis 7.4.9 (`redis:7-alpine`) in earlier lessons and are labelled scratch where quoted. Redis is stated plainly throughout as not the system of record for orders or money; PostgreSQL owns that record.
