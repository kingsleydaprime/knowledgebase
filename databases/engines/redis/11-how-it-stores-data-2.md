---
id: bfc40a7c-21cb-4aea-9925-c98a0fd93ac8
---

# How It Stores Data 2: Snapshots, the AOF and Eviction, Worked

**An RDB snapshot copies Redis memory at one moment, the AOF logs every write, and eviction removes keys when memory runs out.**

## Before you start
<!-- bite: a93335d5-2151-44c7-bd52-72928bd851f7 -->

You should have read [[databases/engines/redis/10-how-it-stores-data-1|10 — How It Stores Data 1: Snapshots, the AOF and Eviction]], which covered RDB snapshots, the append-only file, the memory cap and eviction. This lesson carries straight on from it.

## What each way of storing can lose
<!-- bite: 198aa2dc-d155-441f-95fe-3f7e63db676f -->

How It Stores Data 1 gave you snapshots, the AOF and eviction. How much can you lose with each, and how much memory does a key really take?

## Worked example 1: a five-key photograph
<!-- bite: 04201d2b-5334-4308-995c-c6f50cf9c060 -->

**Formula.** Snapshot file size tracks dataset size at shutter time, not traffic since: five small keys snapshot to a small file. `LASTSAVE` after $>$ `LASTSAVE` before proves a new snapshot landed.

**Knowns:** scratch server with saving off; five `snap:*` keys of 100-byte values; `BGSAVE` issued. `LASTSAVE` before read 1797309912 on the scratch clock.

**Want:** the `BGSAVE` reply, the file produced, and the `LASTSAVE` movement $= ?$

## Worked example 1 continued: a five-key photograph
<!-- bite: 6d85e24d-da6b-4384-971a-fce122077edd -->

**Put in the values:** `BGSAVE` answered $\mathbf{Background\ saving\ started}$ at once (the fork writes without blocking commands), `LASTSAVE` after read $\mathbf{1797309938}$ on the scratch clock — advanced, proving the new snapshot — and the data directory held $\mathbf{dump.rdb}$ at $\mathbf{198\ bytes}$ for the five-key dataset. [[databases/engines/redis/14-backups-and-recovery-1|Lesson 14]] reuses the same path with a two-key seed (149 bytes there, because the seed differed): size follows the data photographed, the file's name and the reply do not vary.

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
2. **Copying `dump.rdb` from a running server under load.** A hot copy can catch the file mid-write. Use `BGSAVE` to completion (or copy between saves) and verify by loading, [[databases/engines/redis/14-backups-and-recovery-1|lesson 14]].
3. **Setting `maxmemory` smaller than the server's own overhead.** On scratch, a 1–2 MB test cap rejected writes with out-of-memory errors because baseline usage already exceeded it; eviction never got to choose. Size caps against `used_memory` readings, not wishes.
4. **Reading `evicted_keys` as a rate.** It counts since process start. Divide by uptime before alarming, or read its delta between two polls ([[databases/engines/redis/16-operating-it-1|lesson 16]]).
5. **Chasing fragmentation ratio 1.0.** The ratio is load-shaped allocator weather. Compare at similar load; a sudden climb with flat dataset growth is the prompt, not the value.
6. **Enabling the AOF and never rewriting it.** Without rewrites the day-book grows with traffic, not data. `auto-aof-rewrite` settings (reference: percentage 100, minimum 64mb in its example) keep the file proportional.

## Limits: where this storage bends
<!-- bite: 07fa97d4-6fd2-401c-9555-2e35145a99f1 -->

- **No point-in-time picker.** RDB gives whole photographs; AOF gives a tail. There is no "restore to 14:32" dial between them — recovery points are snapshots and flush boundaries, priced in [[databases/engines/redis/14-backups-and-recovery-1|lesson 14]] against [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]]'s objectives.
- **Fork cost on big, churny datasets.** `BGSAVE` copy-on-write can spike memory while saving; the snapshot that protects you can also pressure the cap, and eviction policy decides the consequences.
- **AOF replay time grows with history between rewrites.** Restart latency is the day-book's length until rewrites keep it short. Fast datasets with rare rewrites restart slowly.
- **Eviction is silent data loss by design.** Under `allkeys-*`, the cap deletes without asking. Anything irreplaceable belongs under `noeviction` with an alarm, in PostgreSQL by preference.
- **16 logical databases share one cap.** A runaway cache in database 0 evicts sessions in database 1 under `allkeys-*`. Isolation is naming discipline and policy choice, not the `SELECT` rooms.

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

   40. $10000 \div 250 = \mathbf{40}$ seconds before replay starts, [[databases/engines/redis/14-backups-and-recovery-1|lesson 14]]'s floor arithmetic at this size.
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
<!-- bite: 1c20c409-fc02-4cdb-8244-37df8eb0b7f5 -->

You are ready for the next note when you can, without looking:

- explain the photograph and the day-book, their files, and which a restart prefers;
- price a loss window as interval times rate for either trail;
- describe what the cap does under `noeviction` versus `allkeys-lru`, with the scratch readings attached.

**Recap:** RAM is the store; RDB photographs copy the past compactly at intervals, the AOF day-book replays the present up to the last flush, and `maxmemory` plus policy decide what the counter throws away when full. Every durability word in this subject is one of those three mechanisms, measured.

**Previous:** [[databases/engines/redis/10-how-it-stores-data-1|10 — How It Stores Data 1: Snapshots, the AOF and Eviction]].

**Next:** [[databases/engines/redis/12-replication-and-scaling-1|12 — Replication and Scaling 1: Replicas, Sentinel and Cluster]]. One node has a ceiling; replicas, Sentinel failover and Cluster slots raise it — modelled here, queued live, because no multi-node run stands behind this subject yet.

## Related
<!-- bite: 2ffdefac-a517-4d67-995b-bcb751481371 -->
- Previous: [[databases/engines/redis/10-how-it-stores-data-1|10 — How It Stores Data 1: Snapshots, the AOF and Eviction]] — RDB snapshots, the append-only file, the memory cap and eviction.

- Theory counterparts: [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]], [[databases/15-lsm-trees-1|15 — LSM Trees 1: Why Appends: The LSM Idea]] and [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]].
- Cache theory behind eviction: [[backend/09-caching/01-redis-1/index|Redis 1]].
- Subject home: [[databases/engines/redis/index|Redis]].

## About this lesson
<!-- bite: ee2eb43f-38fc-4287-84c0-5fae0fc200f4 -->

**Level:** Intermediate. Part of the Redis subject, part 2 of 2 on how it stores data. Covers RDB snapshots (`BGSAVE`, `LASTSAVE`, `save` rules), the AOF with its `appendfsync` ladder and version-7 `appendonlydir` shape, `maxmemory` and the eviction policy family (named, with cache theory linked rather than re-taught), and honest memory readings (`MEMORY USAGE`, `INFO memory`, `evicted_keys`). Folded from the former NoSQL reference section 4.1 (persistence pair, single-threaded execution, eviction mentioned), section 4.6 (persistence configuration and `save` lines) and section 4.8 (eviction policy list and cache advice), adapted to Mama Put and credited here rather than copied; the reference's single-file `appendonly.aof` naming is corrected to version 7's directory form, verified on scratch. Checked on scratch Redis 7.4.9 (`redis:7-alpine`): `BGSAVE` reply, advancing `LASTSAVE`, the 198-byte snapshot for five keys, both `CONFIG GET` answers, the 10 MB cap fill holding 960 keys with `evicted_keys` 1047 and `used_memory_human` 10.00M, and the 160-byte single-key cost were reproduced there and are labelled scratch; write rates in the loss arithmetic are stated models asserted in `scripts/diagrams/db_engines_redis.py`.
