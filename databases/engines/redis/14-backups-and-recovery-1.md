---
id: ca7889cc-7f55-4654-b6cc-9063d95649a1
---

# Backups and Recovery 1: RDB and AOF Backups

**Backups in Redis are copies of the paper trails taken off the server: `dump.rdb` snapshots for point-in-time recovery, and the `appendonlydir` AOF files for replay-to-last-flush recovery.**

## Before you start
<!-- bite: 8bae3a3e-aed5-4081-a09e-15c566d90a86 -->

You need:

- the snapshot and AOF trails from [[databases/engines/redis/10-how-it-stores-data-1|10 — How It Stores Data 1: Snapshots, the AOF and Eviction]] on your scratch servers;
- the theory counterpart first: [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]] for recovery points, restore floors and the recovery time and recovery point objectives. This lesson teaches Redis's two mechanisms as backup practice, and links back instead of repeating those objectives. One honesty headline up front: Redis has no minute-picker — no restore-to-14:32 dial between snapshots. Recovery points are whole snapshots and flush boundaries.

**After this lesson you will be able to:**

1. snapshot with `BGSAVE`, copy `dump.rdb` off the server, and restore it into a fresh one, counting keys after;
2. restart an AOF-enabled server and verify the dataset by counts and values, naming the `appendonlydir` files;
3. price both loss windows (snapshot gap and flush gap) at a stated write rate, and state the recovery point each trail can honestly promise;
4. price the restore floor — copy time before replay — and say why exit codes prove nothing without counts.

**How to study it:** the two round trips below were run on scratch Redis 7.4.9 (149-byte snapshot restored to exact counts; AOF server restarted to exact contents) and are labelled scratch. Rates and archive sizes in the pricing examples are stated models.

## What backups and recovery in Redis are
<!-- bite: f04a8b24-e6ad-441f-9891-e75a04357dd4 -->

A snapshot file and a day-book file are the whole recovery story, so how do you back them up, restore them, and know what you lost? There is no backup command to run and no archive format to learn — `BGSAVE` writes the snapshot, the AOF appends itself, and copying files is the backup. Recovery is the mirror: place the files in a fresh server's data directory, start it, and count. Copying must happen at rest or between `BGSAVE`s (a copy catching a snapshot mid-write is [[databases/engines/redis/10-how-it-stores-data-1|lesson 10]]'s pitfall), and the copy must leave the machine — a snapshot beside the process it protects against is a photograph in the burning shop.

The recovery point objectives [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]] names are answered here by mechanism, not by dial: snapshot recovery promises "everything up to the photograph", AOF recovery with `everysec` promises "all but about a second's writes", AOF with `always` promises "all but the in-flight write". Mama Put's Redis lanes are rebuildable from PostgreSQL ([[databases/engines/redis/02-modelling-the-data-1|lesson 02]]), so these promises protect convenience and counters, never the order book alone — the honest framing that makes a one-second window acceptable here where it would not be for money.

## Think of it like this
<!-- bite: b5fd3da8-adf6-41a1-a22c-7391b43c9607 -->

Think of the snapshot as the evening photograph photocopied and sent to the owner's cousin: if the shop burns, the cousin's copy shows the counter as of closing. The AOF day-book's pages are likewise photocopied nightly, torn page by page; recovery re-reads the book from the last photographed page forward. Missing pages between copies are not mysterious — they are exactly the writes since the last copy, priced below in writes, not in regret.

**Where the picture stops working.** Photocopies of a book being written can catch a half-turned page. File copies must respect the same boundary: snapshot to completion first, copy second, count after restore always. The worked examples count every stage.

## Where we stopped
<!-- bite: e99a3e5b-8626-4f28-a902-33aea52a37b9 -->

[[databases/engines/redis/12-replication-and-scaling-1|Lesson 12]] designed copies and shards on paper (modelled, queued live) around the single node. [[databases/engines/redis/10-how-it-stores-data-1|Lesson 10]] left that node with `BGSAVE` proven, a 198-byte five-key snapshot, `CONFIG` answers showing the trails off by default, and a 10 MB cap fully understood. This lesson turns the trails into backups: copy, move, restore, count.

## Terms used in this lesson
<!-- bite: 371cb1d2-6739-4641-9686-885c0dc11374 -->

1. **Snapshot copy**: This is a finished `dump.rdb` copied off the server, such as the 149-byte file restored in worked example 1.
2. **Restore**: This is placing backup files in a fresh server's data directory and starting it, then verifying by counts.
3. **Recovery point**: This is the moment up to which data survives, such as the shutter instant of a snapshot or the last AOF flush, priced in writes.
4. **Restore floor**: This is the minimum recovery time set by copying the archive before any replay starts, such as 8 seconds for a modelled 2 GB at 250 MB per second.
5. **Manifest**: This is the AOF folder's index file naming its base snapshot and incremental parts, `appendonly.aof.manifest` in version 7.

## More terms used in this lesson
<!-- bite: 383673b7-7adf-439a-a9c9-3681b2463269 -->

6. **Rebuild**: This is regenerating Redis lanes from PostgreSQL after a loss, such as re-caching the menu and re-seeding counters. Available precisely because Redis is not the record.
7. **Verification count**: This is the after-restore `DBSIZE` and spot-read comparison against the source, the proof a restore worked.

## 1. RDB backup and restore: copy the photograph
<!-- bite: 02bdda92-47e2-4797-9c07-be42f0242e87 -->

The drill is short. `BGSAVE` to completion on the source; copy `dump.rdb` out (host copy, object storage, anywhere off the machine); on the target, place it as `dump.rdb` in the data directory and start the server with the AOF off (or the AOF will prefer its own history, [[databases/engines/redis/10-how-it-stores-data-1|lesson 10]]'s preference rule); then count. The scratch drill seeded two keys (`dish:1` hash, `counter` 42), snapshotted to a 149-byte `dump.rdb`, copied it into a fresh container's `/data`, and the fresh server answered `DBSIZE` $2$ with `HGETALL dish:1` intact and `GET counter` answering $42$. Two keys in, two keys out, values spot-read: that count-and-read is the whole verification, and it is not optional garnish — a truncated copy can also "start successfully" onto fewer keys.

## 2. AOF backup and restart: replay the day-book
<!-- bite: 00b244ce-27f1-48c8-b139-f97100c31262 -->

With `appendonly yes`, the backup unit is the whole `appendonlydir` folder on version 7 — manifest, base snapshot (`appendonly.aof.1.base.rdb`), and incremental files (`appendonly.aof.1.incr.aof`) — copied as a set, between writes or with the server paused for the copy's duration if the copy must be exact. The scratch AOF server (started with `--appendonly yes --appendfsync everysec`) held a dish string and a three-entry list; after a container restart it answered `DBSIZE` $2$, the dish value readable, and the list `o1, o2, o3` in order — replay re-executed history to the last flush and the counts matched the source exactly. Copying that folder mid-stream risks a torn tail segment; the honest drill copies with the server quiesced or accepts that the tail beyond the copy is the loss window, priced next.

## 3. Recovery points, priced honestly
<!-- bite: 579c5f35-c4ee-4d26-83a6-c6487e466ee3 -->

Each trail promises a point, and the point costs writes at your rate. Snapshot recovery loses everything since the shutter: at a modelled 10 writes per second and a 300-second snapshot rule, up to $300 \times 10 = 3000$ writes — in Mama Put's lanes, a morning of menu views and counters to rebuild from PostgreSQL, not money lost. The `everysec` AOF loses about $1 \times 10 = 10$ writes. `always` loses the in-flight write. There is no third dial: no archive-streaming to a chosen minute exists in this engine's core, and any design needing one belongs to PostgreSQL-side recovery or to accepting the rebuild. Stating the recovery point in writes, per trail, before the incident is the entire discipline.

## 4. The restore floor and the count
<!-- bite: 0ac53efd-4826-4f85-a1a7-28c6778e6112 -->

Recovery time floors at copy time: archive size divided by copy rate, before load or replay begins. The model below prices 2 GB at 250 MB per second as 8 seconds; the scratch 149-byte file copied instantly, which proves the path and nothing about the timing at scale. Above the floor sit load times (snapshot load is fast; AOF replay is the day-book's length, [[databases/engines/redis/10-how-it-stores-data-1|lesson 10]]). And above every floor sits the rule with no exceptions in this subject: **count after restore**. `DBSIZE` against the source, plus a spot-read of named keys (`GET counter`, `HGETALL dish:1`, the list's order), is the difference between a backup and a hope. Exit code zero has never counted a key.

## Check your understanding
<!-- bite: 35d85697-cea4-4d4f-b848-74e2d83120c9 -->

Try each one before you open the answer.

1. <!-- q: mcq id="b554a82e" -->
   You copied `dump.rdb` while `BGSAVE` was still running and the restore loads 40 of 100 keys. What is the likeliest cause, and the fix?

   - [ ] The snapshot format dropped keys; use AOF
   - [x] The copy caught a mid-write file; snapshot to completion, then copy
   - [ ] The target server is too small
   - [ ] `DBSIZE` undercounts after restores

   <details><summary>Answer</summary>

   A torn copy. `BGSAVE` writes the file over time; copying during the write can catch it short. Complete the save (watch `LASTSAVE`/`INFO persistence`), then copy — section 1.
   </details>

2. <!-- q: open id="cadb1122" -->
   After an AOF restart, `DBSIZE` matches the source but `LRANGE` shows the list reversed. What does that tell you?

   <details><summary>Answer</summary>

   Model answer: the source and the replay disagree on order — commands replay in execution order, so a reversed list means the restored folder is not the source's history (wrong folder, wrong generation, or a base/incremental mismatch). Counts alone were necessary, not sufficient; the spot-read caught it — worked example 2's verification discipline.
   </details>

3. <!-- q: exact id="342c5232" answer="450" -->
   A modelled 90-second gap at 5 writes per second precedes a crash whose only trail is a snapshot from before the gap. How many writes must be redone from elsewhere?

   <details><summary>Answer</summary>

   450. Writes at risk $= 90 \times 5 = \mathbf{450}$, worked example 3's interval-times-rate.
   </details>

4. <!-- q: mcq id="a4a90503" -->
   Which statement about Redis recovery points is correct?

   - [ ] Restore to any minute with a dial
   - [x] Snapshot points, or AOF replay to the last flush — no minute-picker in core
   - [ ] The last replica's state at crash time, exactly
   - [ ] Whatever the copy caught, uncounted

   <details><summary>Answer</summary>

   The second. Core recovery points are whole photographs and flush boundaries, priced in writes; there is no chosen-moment restore — sections 3 and 4.
   </details>

5. <!-- q: open id="5243ed6f" -->
   Why is a one-second AOF loss window acceptable for Mama Put's Redis lanes but not for its order book?

   <details><summary>Answer</summary>

   Model answer: the lanes (menu cache, counters, leaderboard, streams) are rebuildable from PostgreSQL, so a second's writes cost a rebuild, not money ([[databases/engines/redis/02-modelling-the-data-1|lesson 02]]). The order book is the record itself; its recovery promises live in the PostgreSQL subject, with snapshot/PITR machinery this engine does not have.
   </details>

## Before moving on
<!-- bite: 55cf779e-ba37-4504-a1f0-3b07fcf6e441 -->

You can back up and restore both file types and price a recovery point. **Next:** [[databases/engines/redis/15-backups-and-recovery-2|15 — Backups and Recovery 2: RDB and AOF Backups, Worked]], which runs an RDB round trip and an AOF restart and counts what each recovery point loses.

## Related
<!-- bite: 628ab5ff-7da0-4409-ad25-2f084b5aa72e -->

- Theory counterpart: [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]], for objectives this engine answers by mechanism.
- Trails introduced: [[databases/engines/redis/10-how-it-stores-data-1|10 — How It Stores Data 1: Snapshots, the AOF and Eviction]].
- Subject home: [[databases/engines/redis/index|Redis]].

## About this lesson
<!-- bite: 7c85628a-7a19-4af7-85c3-46bd28cc59f6 -->

**Level:** Intermediate. Part of the Redis subject, part 1 of 2 on backups and recovery. Covers the RDB copy-and-restore drill with verification counts, AOF folder backup and restart replay, recovery points priced in writes for both trails (and the absence of a point-in-time dial in core), and the copy-time restore floor. Folded from the former NoSQL reference section 4.6 (persistence configuration, both-runners-prefer-AOF behaviour) and section 4.1's persistence pair, adapted to Mama Put and credited here rather than copied; the reference's flat-file AOF naming is corrected to version 7's `appendonlydir` trio, verified on scratch. Checked on scratch Redis 7.4.9 (`redis:7-alpine`): the 149-byte two-key snapshot restored into a fresh container answering `DBSIZE` 2 with both spot reads equal, and the AOF server restarted to `DBSIZE` 2 with the list `o1, o2, o3` in order, were reproduced there and are labelled scratch; write rates and archive sizes in the pricing examples are stated models asserted in `scripts/diagrams/db_engines_redis.py`. Replica-file restores remain queued with [[databases/engines/redis/12-replication-and-scaling-1|lesson 12]]'s live list.
