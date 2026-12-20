# Redis

## What Redis is

**Redis is an in-memory key-value store, used as a cache, a queue and a fast counter beside a main database.**

This subject teaches every idea in the [[databases/index|databases subject]] from Redis's side: how you model data in it, query it, index it, keep it correct when many people write at once, and run it in production. The databases subject stays the theory that is true of every engine; this one is what Redis actually does. Kind of database: key-value.

In this subject Redis is the fast lane beside PostgreSQL, never the system of record for orders: the menu cache, sessions, rate-limit counters, the dish leaderboard and the order-events stream, with the order book staying in PostgreSQL throughout.

## The project

Every database engine subject builds the same thing: **the data layer for Mama Put**, a food-ordering business. That means the menu, customers, orders, payments and the reports the owner reads each evening. Because every engine builds the same project, you can put two of them side by side and see what each one makes easy and what it makes hard.

In this subject the fast lane grows lesson to lesson: the six dish hashes and counters in lesson 02, the tag and price trays in lesson 06, the snapshot and day-book drills in lessons 10 and 14, and the backend cache-aside in lesson 18.

## Lesson plan

All 19 lessons are written (10 topics, the long ones in two parts): about 38,200 words and 43 diagrams across the subject. Lesson commands pin `redis:7`; single-node commands were scratch-verified on `redis:7-alpine` locally (Redis 7.4.9) and are labelled scratch in the lessons, while multi-node replication, Sentinel and Cluster behaviour is modelled in Python and queued live (see lesson 12).

- [[databases/engines/redis/00-introduction|00 — Introduction to Redis]]: what it is and the route through this subject.
1. [[databases/engines/redis/01-installing-redis-and-connecting|01 — Installing Redis and Connecting]]: running it on your laptop and talking to it for the first time.
2. [[databases/engines/redis/02-modelling-the-data-1|02 — Modelling the Data 1: Keys and the Six Structures]]: keys and the data structures: strings, hashes, lists, sets, sorted sets and streams.
3. [[databases/engines/redis/03-modelling-the-data-2|03 — Modelling the Data 2: Keys and the Six Structures, Worked]]: a counter that expires, a dish hash, the takings leaderboard, a queue with no duplicates, and order events in a stream.
4. [[databases/engines/redis/04-querying-1|04 — Querying 1: Commands, Pipelines, Scripts and SCAN]]: commands, pipelines, Lua scripts, SCAN and pub/sub.
5. [[databases/engines/redis/05-querying-2|05 — Querying 2: Commands, Pipelines, Scripts and SCAN, Worked]]: round trips counted, a hundred increments in one trip, a rate limit in one script, SCAN against KEYS, and a subscriber.
6. [[databases/engines/redis/06-indexes-1|06 — Indexes 1: Sets and Sorted Sets as Indexes]]: why Redis has no secondary indexes, and the sets and sorted sets you keep in their place.
7. [[databases/engines/redis/07-indexes-2|07 — Indexes 2: Sets and Sorted Sets as Indexes, Worked]]: rice dishes by tag, a price band in one read, one customer's orders, and the crash between two writes.
8. [[databases/engines/redis/08-transactions-and-concurrency-1|08 — Transactions and Concurrency 1: MULTI, WATCH and Lua]]: `MULTI`/`EXEC`, `WATCH`, atomic Lua scripts and the single thread.
9. [[databases/engines/redis/09-transactions-and-concurrency-2|09 — Transactions and Concurrency 2: MULTI, WATCH and Lua, Worked]]: a happy block, two kinds of error inside a block, a watcher that refuses, and a guarded take with a token-checked release.
10. [[databases/engines/redis/10-how-it-stores-data-1|10 — How It Stores Data 1: Snapshots, the AOF and Eviction]]: RDB snapshots, the append-only file, the memory cap and eviction.
11. [[databases/engines/redis/11-how-it-stores-data-2|11 — How It Stores Data 2: Snapshots, the AOF and Eviction, Worked]]: a five-key snapshot, the loss windows priced, a counter that fills ten megabytes, and what one small key costs.
12. [[databases/engines/redis/12-replication-and-scaling-1|12 — Replication and Scaling 1: Replicas, Sentinel and Cluster]]: replicas, Sentinel and Redis Cluster.
13. [[databases/engines/redis/13-replication-and-scaling-2|13 — Replication and Scaling 2: Replicas, Sentinel and Cluster, Worked]]: the stale window on a replica, 16384 slots split three ways, one customer in one slot, and failover votes.
14. [[databases/engines/redis/14-backups-and-recovery-1|14 — Backups and Recovery 1: RDB and AOF Backups]]: backing up and restoring RDB and AOF files, and pricing the recovery point.
15. [[databases/engines/redis/15-backups-and-recovery-2|15 — Backups and Recovery 2: RDB and AOF Backups, Worked]]: an RDB round trip, an AOF restart, two recovery points in lost writes, and the copy-time floor.
16. [[databases/engines/redis/16-operating-it-1|16 — Operating It 1: INFO, Connections, Slow Commands and Memory]]: reading INFO, connection budgets, slow commands and memory.
17. [[databases/engines/redis/17-operating-it-2|17 — Operating It 2: INFO, Connections, Slow Commands and Memory, Worked]]: a connection budget, slow commands found and ranked, and fragmentation against eviction.
18. [[databases/engines/redis/18-from-a-backend-1|18 — From a Backend 1: Clients, Cache-Aside and Pools]]: the client library, cache-aside, pools and subscribers, and why there is no schema to migrate.
19. [[databases/engines/redis/19-from-a-backend-2|19 — From a Backend 2: Clients, Cache-Aside and Pools, Worked]]: the backend's connections, six dishes in one trip, cache-aside priced, and a key-generation backfill.

## About this subject

Status: complete, 19 lessons (2026-12-15). Part of [[databases/engines/index|database engines]].
