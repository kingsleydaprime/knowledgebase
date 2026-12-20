---
id: 7df88181-29ef-4c76-af37-f2f1503bcdff
---

# How It Stores Data

**Storing data in Redis is keeping the working set in RAM, with two optional paper trails to disk: RDB snapshots that copy the past at an instant, and an AOF that appends every write as it happens.**

## Before you start
<!-- bite: 2e9d0b4f-4901-4e03-b738-932c229c3286 -->

You need:

- the seeded structures from lessons 02 to 05 on your scratch server;
- the theory counterparts first: [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]] for pages and blocks, [[databases/15-lsm-trees-1|15 — LSM Trees 1: Why Appends: The LSM Idea]] for the contrasting log-structured shape, and [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]] for logs before data and recovery points. This lesson teaches Redis's own machinery — RDB snapshots, the AOF (append-only file), and eviction under a memory cap — and links back instead of repeating page theory. Eviction policy names only are given here; why LRU (least recently used) is a sensible cache choice is cache theory, linked, not re-taught.

**After this lesson you will be able to:**

1. take an RDB (Redis snapshot file) snapshot with `BGSAVE` and read its effect in `LASTSAVE` and the data directory;
2. state the AOF durability ladder (`appendfsync` everysec/always/no) and the exact loss window each rung buys, quoted from scratch `CONFIG` answers;
3. fill a stated memory cap on scratch and read the eviction result in `DBSIZE` and `INFO stats`;
4. read `MEMORY USAGE` and `INFO memory` as machine-shaped readings, and say what a fragmentation ratio does and does not prove.

**How to study it:** every rate in the loss arithmetic is a stated model; every reply came from scratch Redis 7.4.9 and is labelled scratch. Predict the file and the counts before each reveal.

## What storing data in Redis is
<!-- bite: a76f3fd9-dd8a-4de0-bec9-dfe35254fbe7 -->

Everything lives in memory until a snapshot or a log file says otherwise, so what does Redis write down, and what happens when the memory fills? The in-memory dataset is the real store while the process runs — commands read and write RAM, never pages — which is why reads answer in microseconds and why lesson 06 exists at all: a process that dies takes its RAM with it, so durability is entirely the paper trails' doing. RDB (the snapshot file, `dump.rdb` by default) is compact and fast to reload but point-in-time: writes after the snapshot are simply not in it. The AOF records the write commands themselves, so replay re-executes history up to the last flush, at the price of a larger file and a slower restart. When both are enabled, a restart prefers the AOF for completeness (lesson 08 works the restore paths).

A second storage fact shadows the first: RAM is finite and shared by all 16 logical databases. Setting `maxmemory` caps the server's dataset memory, and the eviction policy (`maxmemory-policy`) decides what is thrown away at the cap — an error (`noeviction`, the default), or evicted keys chosen by recency, frequency, randomness or remaining TTL. Eviction is a cache policy wearing a storage costume; [[backend/09-caching/01-redis-1/index|the backend caching lesson]] teaches the cache theory on this same server, and this lesson only measures the policy's effect at the cap.

## Think of it like this
<!-- bite: dbb55486-f257-41f1-be6e-6901be996903 -->

Think of RAM as the shop counter itself: everything for today's service is spread on it, reachable at once. An RDB snapshot is the evening photograph of the counter, taken at closing; anything moved after the photograph is not in the picture. The AOF is the day-book beside the counter, one line per action as it happens, flushed to the back office every second (`everysec`), on every action (`always`), or whenever the office feels like collecting it (`no`). Eviction is the counter's tidying rule when stock exceeds the counter's edge: throw the least-recently-touched stock back to the shelves (PostgreSQL), or, under `noeviction`, refuse new stock with an error.

**Where the picture stops working.** Photographs and day-books are copies; the counter is the truth while the shop is open. A Redis restart without either paper trail starts from an empty counter no matter how busy the day was — the scratch `CONFIG` answers below show a server configured exactly that way.

## Where we stopped
<!-- bite: 2032aada-a2b9-4f25-a42f-ee874bfcf788 -->

Lesson 05 ended with atomic scripts guarding portions and locks on one node. The dataset is healthy in RAM and entirely unbacked-up: the scratch server was started with automatic snapshots off and no append-only file, so its `CONFIG` answers are the honest baseline this lesson improves. Nothing yet has been written to disk on purpose.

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

The cost side is written in the snapshot's definition: it is a photograph. Writes after the shutter closes are absent until the next photograph, and the loss window is exactly the gap between photographs, priced in worked example 2. Snapshots also fork: the copy-on-write the fork creates can spike memory on a large, churn-heavy dataset, a reading lesson 09 watches in `INFO persistence` (the `rdb_last_cow_size` line the scratch server reported).

## 2. The AOF: the day-book, and its flush ladder
<!-- bite: 5f345081-1fa7-4f53-b5cb-fcc6c6a9e69f -->

With `appendonly yes`, every write command is appended to the AOF before (or as) it executes, and `appendfsync` sets when the operating system is told to flush those bytes to durable storage: `everysec` flushes once a second (the reference configuration's stated balance of durability and performance), `always` flushes every write, `no` never asks. On the scratch server `CONFIG GET appendonly` answered `no` (started without it) and `CONFIG GET appendfsync` answered `everysec` — the ladder's middle rung, configured but recording nothing until enabled. Version 7's AOF is a folder, not the single flat file older references name: a manifest, a base snapshot and incremental append files, compacted by rewrites. Lesson 08 restarts such a server and reads the folder back.

The loss window is the flush interval times the write rate, which worked example 2 prices on stated model rates. `always` closes the window to the in-flight write at the price of storage latency on every command; `no` widens it to the operating system's own schedule, which no lesson here pretends to predict.

## 3. The memory cap and eviction
<!-- bite: 6229dfbb-1050-40e1-a624-fd5c9f5bb567 -->

`maxmemory` caps dataset memory (bytes; $0$ means unbounded, the scratch default). At the cap, `maxmemory-policy` chooses: `noeviction` (default) refuses writes with an out-of-memory error; `allkeys-lru` / `allkeys-lfu` evict across all keys by recency or frequency; the `volatile-*` family evicts only among keys carrying a TTL, by their recency, frequency, randomness or soonest expiry. For a cache, the reference advises `allkeys-lru` or `allkeys-lfu`; for a store holding anything irreplaceable, `noeviction` turns the cap into a loud error instead of silent loss. Which choice serves Mama Put per key class (menu cache evictable, sessions volatile-guarded, counters never) is cache theory linked from the backend subject; this lesson measures what a stated cap does to a stated fill.

## 4. Reading memory honestly
<!-- bite: b2365ffc-f76d-4cc0-b4ce-d791fe94e403 -->

Three readings recur. `MEMORY USAGE key` answers the bytes one key costs, overhead included — 160 bytes for the scratch server's 100-byte test value, a reminder that keys, encodings and allocator rounding cost more than payloads. `INFO memory` reports `used_memory` (dataset-attributed bytes), `used_memory_rss` (resident set size from the operating system) and their ratio, `mem_fragmentation_ratio`: near-empty the scratch server read 2.46M used with ratio 3.84, under the eviction fill 10.00M used with ratio 1.68. The ratio moves with load and allocator behaviour; it is a prompt to compare readings at similar load, never a dial to force to $1.0$. `INFO stats` ends the story with `evicted_keys` since server start — a counter with a birthday, read as "since this process started", never as a rate until divided by uptime, lesson 09's habit.

## Worked example 1: a five-key photograph
<!-- bite: 04201d2b-5334-4308-995c-c6f50cf9c060 -->

**Formula.** Snapshot file size tracks dataset size at shutter time, not traffic since: five small keys snapshot to a small file. `LASTSAVE` after $>$ `LASTSAVE` before proves a new snapshot landed.

**Knowns:** scratch server with saving off; five `snap:*` keys of 100-byte values; `BGSAVE` issued. `LASTSAVE` before read 1797309912 on the scratch clock.

**Want:** the `BGSAVE` reply, the file produced, and the `LASTSAVE` movement $= ?$

## Worked example 1 continued: a five-key photograph
<!-- bite: 6d85e24d-da6b-4384-971a-fce122077edd -->

**Put in the values:** `BGSAVE` answered $\mathbf{Background\ saving\ started}$ at once (the fork writes without blocking commands), `LASTSAVE` after read $\mathbf{1797309938}$ on the scratch clock — advanced, proving the new snapshot — and the data directory held $\mathbf{dump.rdb}$ at $\mathbf{198\ bytes}$ for the five-key dataset. Lesson 08 reuses the same path with a two-key seed (149 bytes there, because the seed differed): size follows the data photographed, the file's name and the reply do not vary.

![Snapshots copy the past at an instant; the append-only file records the present as it happens.](images/rd-06-save-then-append.svg)

## Worked example 2: pricing the loss windows
<!-- bite: c8db3738-fc3f-428c-afa5-691ace9d941b -->

**Formula.** Writes at risk $=$ interval $\times$ write rate, in writes. Snapshot: interval is the gap since the last photograph. AOF: interval is the flush setting's period.

**Knowns:** modelled rate $10$ writes per second. Snapshot rule from the reference configuration: `save 300 10` (a photograph at most every $300$ seconds by that rule). AOF `everysec`: $1$-second flush.

**Want:** writes at risk in a crash just before a snapshot, and just after an AOF flush $= ?$

## Worked example 2 continued: pricing the loss windows
<!-- bite: 666d75f8-59d6-451e-add5-938587c59eaf -->

**Put in the values:** snapshot risk $= 300 \times 10 = \mathbf{3000}$ writes, everything since the last photograph. AOF risk $= 1 \times 10 = \mathbf{10}$ writes, everything since the last second's flush. The rates are the model; the intervals are the mechanisms. Change the rate to $100$ writes per second and both numbers multiply by ten: $30000$ against $100$. Choosing between the trails is choosing which interval your data can afford to lose, and `always` is the rung where the interval collapses to the single in-flight write at storage latency per command.

![Writes at risk in a crash at 10 writes per second: 3000 since a snapshot, about 10 since the last AOF flush.](images/rd-06-loss-windows.svg)

## Worked example 3: filling a ten-megabyte counter
<!-- bite: 65f2cde0-3277-4aac-a488-df403e441ef1 -->

**Formula.** Keys kept at the cap $\approx$ offered keys $-$ evicted keys, bounded by cap $\div$ per-key cost. `DBSIZE` reads what survived; `evicted_keys` reads the policy's removals since start.

**Knowns:** scratch `CONFIG SET maxmemory 10485760` (10 MB) and policy `allkeys-lru`; 2000 offered values of about 8000 bytes each.

**Want:** `DBSIZE` at the cap, `evicted_keys`, and the used-memory reading $= ?$

## Worked example 3 continued: filling a ten-megabyte counter
<!-- bite: 5f363029-5a7b-4dfd-9102-f7c834970c48 -->

**Put in the values:** after the fill, `DBSIZE` answered $\mathbf{960}$ keys held, `INFO stats` read `evicted_keys` $\mathbf{1047}$ since this server process started, and `used_memory_human` read $\mathbf{10.00M}$ — the cap held at its stated size while roughly half the offered stock was evicted away. (The evicted counter's birthday predates the fill by the earlier probes, so $960 + 1047$ need not reconcile to exactly 2000; `DBSIZE` is the fill's own reading. The lesson is the holding: the cap is a hard edge, and the policy decides who falls off it.)

![Filling a stated 10 MB cap with about 8000-byte values: 960 keys held, 1047 evictions counted since start.](images/rd-06-eviction-fill.svg)

## Worked example 4: what one small key costs
<!-- bite: 625474a7-1b96-4df4-b444-b983be6505b0 -->

**Formula.** Per-key cost $=$ `MEMORY USAGE` for that key, payload plus key, encoding and allocator overhead. Dataset reading $=$ `used_memory`; resident reading $=$ `used_memory_rss`; ratio $= rss \div used$.

**Knowns:** one scratch key holding a 100-byte value. Model pair for the division: $9200000$ resident bytes over $2460000$ used bytes (stated illustration).

**Want:** the one key's cost, and the model ratio $= ?$

## Worked example 4 continued: what one small key costs
<!-- bite: 0154efe8-8052-4817-abb3-26d77ee769a1 -->

**Put in the values:** `MEMORY USAGE snap:0` answered $\mathbf{160\ bytes}$ for a 100-byte value — $60$ bytes of key, framing and allocator rounding, which at a million keys is $60$ MB of overhead nobody budgeted. The model ratio $= 9200000 \div 2460000 \approx \mathbf{3.74}$, against the scratch server's own reported $3.84$ near-empty and $1.68$ under load: the formula's shape is portable, the readings are that machine at that moment. Budget keys by their `MEMORY USAGE`, not by their payloads' lengths.

![One 100-byte value costs 160 bytes as a key; the server's overall memory reading sits beside it.](images/rd-06-memory-usage.svg)

## Common pitfalls
<!-- bite: b64ffd9e-fa22-4e1b-b034-b1b09f968550 -->

1. **Assuming in-memory means durable.** With saving off and `appendonly no` — the scratch baseline — a restart is an empty database. Durability is the paper trail you configured, nothing else.
2. **Copying `dump.rdb` from a running server under load.** A hot copy can catch the file mid-write. Use `BGSAVE` to completion (or copy between saves) and verify by loading, lesson 08.
3. **Setting `maxmemory` smaller than the server's own overhead.** On scratch, a 1–2 MB test cap rejected writes with out-of-memory errors because baseline usage already exceeded it; eviction never got to choose. Size caps against `used_memory` readings, not wishes.
4. **Reading `evicted_keys` as a rate.** It counts since process start. Divide by uptime before alarming, or read its delta between two polls (lesson 09).
5. **Chasing fragmentation ratio 1.0.** The ratio is load-shaped allocator weather. Compare at similar load; a sudden climb with flat dataset growth is the prompt, not the value.
6. **Enabling the AOF and never rewriting it.** Without rewrites the day-book grows with traffic, not data. `auto-aof-rewrite` settings (reference: percentage 100, minimum 64mb in its example) keep the file proportional.

## Limits: where this storage bends
<!-- bite: 07fa97d4-6fd2-401c-9555-2e35145a99f1 -->

- **No point-in-time picker.** RDB gives whole photographs; AOF gives a tail. There is no "restore to 14:32" dial between them — recovery points are snapshots and flush boundaries, priced in lesson 08 against [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]]'s objectives.
- **Fork cost on big, churny datasets.** `BGSAVE` copy-on-write can spike memory while saving; the snapshot that protects you can also pressure the cap, and eviction policy decides the consequences.
- **AOF replay time grows with history between rewrites.** Restart latency is the day-book's length until rewrites keep it short. Fast datasets with rare rewrites restart slowly.
- **Eviction is silent data loss by design.** Under `allkeys-*`, the cap deletes without asking. Anything irreplaceable belongs under `noeviction` with an alarm, in PostgreSQL by preference.
- **16 logical databases share one cap.** A runaway cache in database 0 evicts sessions in database 1 under `allkeys-*`. Isolation is naming discipline and policy choice, not the `SELECT` rooms.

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

## Check your understanding: worked problems
<!-- bite: a2c9b999-7d01-4895-a779-d8ddfdccab75 -->

Fresh numbers, same methods. The first two answers are asserted in the diagram script's quiz checks.

1. <!-- q: exact id="51624e48" answer="1200" -->
   At a modelled 20 writes per second, an everysecond AOF risks about how many writes, while a snapshot 60 seconds old risks how many? Give the snapshot figure.

   <details><summary>Answer</summary>

   1200 at risk since the snapshot ($60 \times 20$), against about $20$ since the last AOF flush ($1 \times 20$) — worked example 2 with the quiz's stated rate.
   </details>

2. <!-- q: exact id="fec5611c" answer="40" -->
   A modelled 10 GB archive is copied at 250 MB per second for a restore. How many seconds is the copy alone?

   <details><summary>Answer</summary>

   40. $10000 \div 250 = \mathbf{40}$ seconds before replay starts, lesson 08's floor arithmetic at this size.
   </details>

3. <!-- q: open id="c83fe078" -->
   A cap of 10 MB held 960 of 2000 offered 8000-byte values. Estimate the per-key cost the cap implies, and name the two readings that prove the cap held.

   <details><summary>Answer</summary>

   Model answer: $10485760 \div 960 \approx 10922$ bytes per kept key (value plus overhead past the 8000-byte payload). The proofs are `used_memory_human` reading 10.00M and `evicted_keys` counting the removals, worked example 3.
   </details>

4. <!-- q: open id="d7d4e5c9" -->
   Two readings of the same server: ratio 3.84 near-empty, 1.68 under fill. A colleague proposes paging at "ratio over 2.0". Critique with this lesson's readings.

   <details><summary>Answer</summary>

   Model answer: the near-empty server itself reads 3.84, so the page would fire on an idle, healthy process; the ratio is load-shaped. Page on the delta at similar load, or on dataset growth against the cap — worked example 4.
   </details>

## Practice: photograph, lag, fill, weigh
<!-- bite: 0285f12a-02ec-40d4-b046-412ad9b74254 -->

1. With saving off, write five small keys, run `BGSAVE`, and confirm `LASTSAVE` advanced and `dump.rdb` exists in `/data` (note its size).
2. Read `CONFIG GET appendonly` and `appendfsync` on your server; price the loss window at your own guessed write rate for both trails.
3. In a throwaway server only: set `maxmemory` to 10485760 with `allkeys-lru`, offer 2000 values of about 8000 bytes, and read `DBSIZE`, `evicted_keys` and `used_memory_human`. Reset the cap to 0 and flush afterwards.
4. Weigh one key with `MEMORY USAGE`, then read `INFO memory` at rest and under load, noting both fragmentation ratios.

**Done when** the snapshot file exists with `LASTSAVE` advanced, both loss windows are priced in writes, the capped fill holds near its 10 MB edge with evictions counted, and one key's overhead is named in bytes.

## Before moving on
<!-- bite: 0c946dc6-4baa-4839-9f94-ea33fcd1f115 -->

You are ready for the next note when you can, without looking:

- explain the photograph and the day-book, their files, and which a restart prefers;
- price a loss window as interval times rate for either trail;
- describe what the cap does under `noeviction` versus `allkeys-lru`, with the scratch readings attached.

**Recap:** RAM is the store; RDB photographs copy the past compactly at intervals, the AOF day-book replays the present up to the last flush, and `maxmemory` plus policy decide what the counter throws away when full. Every durability word in this subject is one of those three mechanisms, measured.

**Previous:** [[databases/engines/redis/05-transactions-and-concurrency|05 — Transactions and Concurrency]].

**Next:** [[databases/engines/redis/07-replication-and-scaling|07 — Replication and Scaling]]. One node has a ceiling; replicas, Sentinel failover and Cluster slots raise it — modelled here, queued live, because no multi-node run stands behind this subject yet.

## Related
<!-- bite: 807408e2-66ba-4dd7-ba7d-c913a3835fa4 -->

- Theory counterparts: [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]], [[databases/15-lsm-trees-1|15 — LSM Trees 1: Why Appends: The LSM Idea]] and [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]].
- Cache theory behind eviction: [[backend/09-caching/01-redis-1/index|Redis 1]].
- Subject home: [[databases/engines/redis/index|Redis]].

## About this lesson
<!-- bite: 42599673-8b50-4655-8f59-8333d8f2201b -->

**Level:** Intermediate. Lesson 06 of the Redis subject. Covers RDB snapshots (`BGSAVE`, `LASTSAVE`, `save` rules), the AOF with its `appendfsync` ladder and version-7 `appendonlydir` shape, `maxmemory` and the eviction policy family (named, with cache theory linked rather than re-taught), and honest memory readings (`MEMORY USAGE`, `INFO memory`, `evicted_keys`). Folded from the former NoSQL reference section 4.1 (persistence pair, single-threaded execution, eviction mentioned), section 4.6 (persistence configuration and `save` lines) and section 4.8 (eviction policy list and cache advice), adapted to Mama Put and credited here rather than copied; the reference's single-file `appendonly.aof` naming is corrected to version 7's directory form, verified on scratch. Checked on scratch Redis 7.4.9 (`redis:7-alpine`): `BGSAVE` reply, advancing `LASTSAVE`, the 198-byte snapshot for five keys, both `CONFIG GET` answers, the 10 MB cap fill holding 960 keys with `evicted_keys` 1047 and `used_memory_human` 10.00M, and the 160-byte single-key cost were reproduced there and are labelled scratch; write rates in the loss arithmetic are stated models asserted in `scripts/diagrams/db_engines_redis.py`.
