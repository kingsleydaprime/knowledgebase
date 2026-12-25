---
id: 7df88181-29ef-4c76-af37-f2f1503bcdff
---

# How It Stores Data 1: Snapshots, the AOF and Eviction

**Storing data in Redis is keeping the working set in RAM, with two optional paper trails to disk: RDB snapshots that copy the past at an instant, and an AOF that appends every write as it happens.**

## Before you start
<!-- bite: 2e9d0b4f-4901-4e03-b738-932c229c3286 -->

You need:

- the seeded structures from [[databases/engines/redis/02-modelling-the-data-1|lesson 02]] to [[databases/engines/redis/09-transactions-and-concurrency-2|lesson 09]] on your scratch server;
- the theory counterparts first: [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]] for pages and blocks, [[databases/15-lsm-trees-1|15 — LSM Trees 1: Why Appends: The LSM Idea]] for the contrasting log-structured shape, and [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]] for logs before data and recovery points. This lesson teaches Redis's own machinery — RDB snapshots, the AOF (append-only file), and eviction under a memory cap — and links back instead of repeating page theory. Eviction policy names only are given here; why LRU (least recently used) is a sensible cache choice is cache theory, linked, not re-taught.

**After this lesson you will be able to:**

1. take an RDB (Redis snapshot file) snapshot with `BGSAVE` and read its effect in `LASTSAVE` and the data directory;
2. state the AOF durability ladder (`appendfsync` everysec/always/no) and the exact loss window each rung buys, quoted from scratch `CONFIG` answers;
3. fill a stated memory cap on scratch and read the eviction result in `DBSIZE` and `INFO stats`;
4. read `MEMORY USAGE` and `INFO memory` as machine-shaped readings, and say what a fragmentation ratio does and does not prove.

**How to study it:** every rate in the loss arithmetic is a stated model; every reply came from scratch Redis 7.4.9 and is labelled scratch. Predict the file and the counts before each reveal.

## What storing data in Redis is
<!-- bite: a76f3fd9-dd8a-4de0-bec9-dfe35254fbe7 -->

Everything lives in memory until a snapshot or a log file says otherwise, so what does Redis write down, and what happens when the memory fills? The in-memory dataset is the real store while the process runs — commands read and write RAM, never pages — which is why reads answer in microseconds and why lesson 10 exists at all: a process that dies takes its RAM with it, so durability is entirely the paper trails' doing. RDB (the snapshot file, `dump.rdb` by default) is compact and fast to reload but point-in-time: writes after the snapshot are simply not in it. The AOF records the write commands themselves, so replay re-executes history up to the last flush, at the price of a larger file and a slower restart. When both are enabled, a restart prefers the AOF for completeness ([[databases/engines/redis/14-backups-and-recovery-1|lesson 14]] works the restore paths).

A second storage fact shadows the first: RAM is finite and shared by all 16 logical databases. Setting `maxmemory` caps the server's dataset memory, and the eviction policy (`maxmemory-policy`) decides what is thrown away at the cap — an error (`noeviction`, the default), or evicted keys chosen by recency, frequency, randomness or remaining TTL. Eviction is a cache policy wearing a storage costume; [[backend/09-caching/01-redis-1/index|the backend caching lesson]] teaches the cache theory on this same server, and this lesson only measures the policy's effect at the cap.

## Think of it like this
<!-- bite: dbb55486-f257-41f1-be6e-6901be996903 -->

Think of RAM as the shop counter itself: everything for today's service is spread on it, reachable at once. An RDB snapshot is the evening photograph of the counter, taken at closing; anything moved after the photograph is not in the picture. The AOF is the day-book beside the counter, one line per action as it happens, flushed to the back office every second (`everysec`), on every action (`always`), or whenever the office feels like collecting it (`no`). Eviction is the counter's tidying rule when stock exceeds the counter's edge: throw the least-recently-touched stock back to the shelves (PostgreSQL), or, under `noeviction`, refuse new stock with an error.

**Where the picture stops working.** Photographs and day-books are copies; the counter is the truth while the shop is open. A Redis restart without either paper trail starts from an empty counter no matter how busy the day was — the scratch `CONFIG` answers below show a server configured exactly that way.

## Where we stopped
<!-- bite: 2032aada-a2b9-4f25-a42f-ee874bfcf788 -->

[[databases/engines/redis/08-transactions-and-concurrency-1|Lesson 08]] ended with atomic scripts guarding portions and locks on one node. The dataset is healthy in RAM and entirely unbacked-up: the scratch server was started with automatic snapshots off and no append-only file, so its `CONFIG` answers are the honest baseline this lesson improves. Nothing yet has been written to disk on purpose.

## Terms used in this lesson
<!-- bite: f0411208-95df-494f-9d3d-742a3903525f -->

1. **RDB**: This stands for the Redis snapshot file format. It is a point-in-time binary copy of the dataset (`dump.rdb` by default), written by `BGSAVE` in the background or by the configured `save` rules.
2. **AOF**: This stands for append-only file. It records write commands as they execute, flushed according to `appendfsync`, and is replayed on restart; version 7 keeps it in an `appendonlydir` folder with a manifest.
3. **Snapshot rule**: This is a `save` line such as `save 300 10` meaning "snapshot if at least 10 writes happened in 300 seconds", any of whose rules firing triggers a snapshot.
4. **Eviction**: This is Redis deleting keys to stay under `maxmemory`, chosen by `maxmemory-policy` — for example `allkeys-lru` evicting least recently used keys across all keys.
5. **Fragmentation ratio**: This is resident memory divided by dataset memory as reported in `INFO memory`, a load-shaped reading rather than a target to chase to 1.0.

## More terms used in this lesson
<!-- bite: e90ffb4b-9e7b-4e26-9066-6d09a065c352 -->

6. **Fork**: This is the operating-system copy the server makes so `BGSAVE` can write the snapshot from a frozen copy while the parent keeps serving commands.
7. **Rewrite**: This is the AOF compaction (`BGREWRITEAOF`) replacing the command history with a minimal snapshot-plus-tail, keeping the file proportional to the dataset instead of the day's traffic.

## 1. RDB snapshots: photographs of the dataset
<!-- bite: d6364a2d-7208-40cd-b0f0-a8769444820d -->

`BGSAVE` forks the process and writes `dump.rdb` from the frozen copy; the parent keeps answering throughout, which is why the command answers `Background saving started` at once. `LASTSAVE` reports the save time, `INFO persistence` reports status and the changes-since count, and the configured `save` rules fire the same path automatically. On the scratch server started with saving off, five small keys followed by `BGSAVE` produced a `dump.rdb` of 198 bytes in the data directory and `LASTSAVE` advanced to the new save time — small because the dataset was small, which is the snapshot's virtue: its size tracks the data, not the traffic.

The cost side is written in the snapshot's definition: it is a photograph. Writes after the shutter closes are absent until the next photograph, and the loss window is exactly the gap between photographs, priced in worked example 2. Snapshots also fork: the copy-on-write the fork creates can spike memory on a large, churn-heavy dataset, a reading [[databases/engines/redis/16-operating-it-1|lesson 16]] watches in `INFO persistence` (the `rdb_last_cow_size` line the scratch server reported).

## 2. The AOF: the day-book, and its flush ladder
<!-- bite: 5f345081-1fa7-4f53-b5cb-fcc6c6a9e69f -->

With `appendonly yes`, every write command is appended to the AOF before (or as) it executes, and `appendfsync` sets when the operating system is told to flush those bytes to durable storage: `everysec` flushes once a second (the reference configuration's stated balance of durability and performance), `always` flushes every write, `no` never asks. On the scratch server `CONFIG GET appendonly` answered `no` (started without it) and `CONFIG GET appendfsync` answered `everysec` — the ladder's middle rung, configured but recording nothing until enabled. Version 7's AOF is a folder, not the single flat file older references name: a manifest, a base snapshot and incremental append files, compacted by rewrites. [[databases/engines/redis/14-backups-and-recovery-1|Lesson 14]] restarts such a server and reads the folder back.

The loss window is the flush interval times the write rate, which worked example 2 prices on stated model rates. `always` closes the window to the in-flight write at the price of storage latency on every command; `no` widens it to the operating system's own schedule, which no lesson here pretends to predict.

## 3. The memory cap and eviction
<!-- bite: 6229dfbb-1050-40e1-a624-fd5c9f5bb567 -->

`maxmemory` caps dataset memory (bytes; $0$ means unbounded, the scratch default). At the cap, `maxmemory-policy` chooses: `noeviction` (default) refuses writes with an out-of-memory error; `allkeys-lru` / `allkeys-lfu` evict across all keys by recency or frequency; the `volatile-*` family evicts only among keys carrying a TTL, by their recency, frequency, randomness or soonest expiry. For a cache, the reference advises `allkeys-lru` or `allkeys-lfu`; for a store holding anything irreplaceable, `noeviction` turns the cap into a loud error instead of silent loss. Which choice serves Mama Put per key class (menu cache evictable, sessions volatile-guarded, counters never) is cache theory linked from the backend subject; this lesson measures what a stated cap does to a stated fill.

## 4. Reading memory honestly
<!-- bite: b2365ffc-f76d-4cc0-b4ce-d791fe94e403 -->

Three readings recur. `MEMORY USAGE key` answers the bytes one key costs, overhead included — 160 bytes for the scratch server's 100-byte test value, a reminder that keys, encodings and allocator rounding cost more than payloads. `INFO memory` reports `used_memory` (dataset-attributed bytes), `used_memory_rss` (resident set size from the operating system) and their ratio, `mem_fragmentation_ratio`: near-empty the scratch server read 2.46M used with ratio 3.84, under the eviction fill 10.00M used with ratio 1.68. The ratio moves with load and allocator behaviour; it is a prompt to compare readings at similar load, never a dial to force to $1.0$. `INFO stats` ends the story with `evicted_keys` since server start — a counter with a birthday, read as "since this process started", never as a rate until divided by uptime, [[databases/engines/redis/16-operating-it-1|lesson 16]]'s habit.

## Check your understanding
<!-- bite: 02b678dc-670f-4db5-b202-5346452804f7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0fcaecd3" -->
   A server runs with automatic saving off and `appendonly no`. The process is killed. What survives?

   - [ ] Everything, because Redis is durable by default
   - [x] Nothing from RAM; no paper trail was configured
   - [ ] Only keys with a TTL
   - [ ] The last 60 seconds of writes

   <details><summary>Answer</summary>

   Nothing. Durability is entirely the snapshot and AOF configuration; with both off, the dataset dies with the process — the scratch baseline of section 2.
   </details>

2. <!-- q: open id="00890204" -->
   Why does `BGSAVE` answer immediately while a snapshot may still be writing?

   <details><summary>Answer</summary>

   Model answer: it forks — the child writes `dump.rdb` from the frozen copy-on-write image while the parent keeps serving commands. `LASTSAVE` advancing (and `INFO persistence` status) is how you know the file landed, worked example 1.
   </details>

3. <!-- q: exact id="a118d744" answer="1200" -->
   At a modelled 20 writes per second, how many writes sit in the gap if the last snapshot was 60 seconds ago?

   <details><summary>Answer</summary>

   1200. Writes at risk $= 60 \times 20 = \mathbf{1200}$, worked example 2's interval-times-rate with fresh numbers.
   </details>

4. <!-- q: mcq id="1da3ae3c" -->
   Under `noeviction` at the memory cap, a write arrives. What answers?

   - [ ] The least recently used key is evicted silently
   - [x] An out-of-memory error; nothing is deleted
   - [ ] The oldest key with a TTL is deleted
   - [ ] The write queues until memory frees

   <details><summary>Answer</summary>

   An error. `noeviction` trades silent loss for a loud refusal — the right trade for anything irreplaceable, section 3.
   </details>

5. <!-- q: open id="431c58e6" -->
   `MEMORY USAGE` says a 100-byte value costs 160 bytes. At a million such keys, what overhead beyond payloads should the budget carry?

   <details><summary>Answer</summary>

   Model answer: $(160 - 100) \times 1000000 = 60{,}000{,}000$ bytes (60 MB) of key, framing and allocator overhead beyond the $100$ MB of payload — worked example 4's per-key arithmetic at the million scale.
   </details>

## Before moving on
<!-- bite: 0c946dc6-4baa-4839-9f94-ea33fcd1f115 -->

You can explain RDB, the AOF flush settings, eviction and how to read memory. **Next:** [[databases/engines/redis/11-how-it-stores-data-2|11 — How It Stores Data 2: Snapshots, the AOF and Eviction, Worked]], which puts numbers on each: a snapshot, the loss windows, a full ten-megabyte cap and the cost of one key.

## Related
<!-- bite: 807408e2-66ba-4dd7-ba7d-c913a3835fa4 -->

- Theory counterparts: [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]], [[databases/15-lsm-trees-1|15 — LSM Trees 1: Why Appends: The LSM Idea]] and [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]].
- Cache theory behind eviction: [[backend/09-caching/01-redis-1/index|Redis 1]].
- Subject home: [[databases/engines/redis/index|Redis]].

## About this lesson
<!-- bite: 42599673-8b50-4655-8f59-8333d8f2201b -->

**Level:** Intermediate. Part of the Redis subject, part 1 of 2 on how it stores data. Covers RDB snapshots (`BGSAVE`, `LASTSAVE`, `save` rules), the AOF with its `appendfsync` ladder and version-7 `appendonlydir` shape, `maxmemory` and the eviction policy family (named, with cache theory linked rather than re-taught), and honest memory readings (`MEMORY USAGE`, `INFO memory`, `evicted_keys`). Folded from the former NoSQL reference section 4.1 (persistence pair, single-threaded execution, eviction mentioned), section 4.6 (persistence configuration and `save` lines) and section 4.8 (eviction policy list and cache advice), adapted to Mama Put and credited here rather than copied; the reference's single-file `appendonly.aof` naming is corrected to version 7's directory form, verified on scratch. Checked on scratch Redis 7.4.9 (`redis:7-alpine`): `BGSAVE` reply, advancing `LASTSAVE`, the 198-byte snapshot for five keys, both `CONFIG GET` answers, the 10 MB cap fill holding 960 keys with `evicted_keys` 1047 and `used_memory_human` 10.00M, and the 160-byte single-key cost were reproduced there and are labelled scratch; write rates in the loss arithmetic are stated models asserted in `scripts/diagrams/db_engines_redis.py`.
