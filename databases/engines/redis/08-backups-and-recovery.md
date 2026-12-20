---
id: faa07d7c-1fd7-431b-9c54-2a2a7e122145
---

# Backups and Recovery

**Backups in Redis are copies of the paper trails taken off the server: `dump.rdb` snapshots for point-in-time recovery, and the `appendonlydir` AOF files for replay-to-last-flush recovery.**

## Before you start
<!-- bite: 144d5c31-304f-4529-b5ac-da7f215465cd -->

You need:

- the snapshot and AOF trails from [[databases/engines/redis/06-how-it-stores-data|06 — How It Stores Data]] on your scratch servers;
- the theory counterpart first: [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]] for recovery points, restore floors and the recovery time and recovery point objectives. This lesson teaches Redis's two mechanisms as backup practice, and links back instead of repeating those objectives. One honesty headline up front: Redis has no minute-picker — no restore-to-14:32 dial between snapshots. Recovery points are whole snapshots and flush boundaries.

**After this lesson you will be able to:**

1. snapshot with `BGSAVE`, copy `dump.rdb` off the server, and restore it into a fresh one, counting keys after;
2. restart an AOF-enabled server and verify the dataset by counts and values, naming the `appendonlydir` files;
3. price both loss windows (snapshot gap and flush gap) at a stated write rate, and state the recovery point each trail can honestly promise;
4. price the restore floor — copy time before replay — and say why exit codes prove nothing without counts.

**How to study it:** the two round trips below were run on scratch Redis 7.4.9 (149-byte snapshot restored to exact counts; AOF server restarted to exact contents) and are labelled scratch. Rates and archive sizes in the pricing examples are stated models.

## What backups and recovery in Redis are
<!-- bite: f04a8b24-e6ad-441f-9891-e75a04357dd4 -->

A snapshot file and a day-book file are the whole recovery story, so how do you back them up, restore them, and know what you lost? There is no backup command to run and no archive format to learn — `BGSAVE` writes the snapshot, the AOF appends itself, and copying files is the backup. Recovery is the mirror: place the files in a fresh server's data directory, start it, and count. Copying must happen at rest or between `BGSAVE`s (a copy catching a snapshot mid-write is lesson 06's pitfall), and the copy must leave the machine — a snapshot beside the process it protects against is a photograph in the burning shop.

The recovery point objectives [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]] names are answered here by mechanism, not by dial: snapshot recovery promises "everything up to the photograph", AOF recovery with `everysec` promises "all but about a second's writes", AOF with `always` promises "all but the in-flight write". Mama Put's Redis lanes are rebuildable from PostgreSQL (lesson 02), so these promises protect convenience and counters, never the order book alone — the honest framing that makes a one-second window acceptable here where it would not be for money.

## Think of it like this
<!-- bite: b5fd3da8-adf6-41a1-a22c-7391b43c9607 -->

Think of the snapshot as the evening photograph photocopied and sent to the owner's cousin: if the shop burns, the cousin's copy shows the counter as of closing. The AOF day-book's pages are likewise photocopied nightly, torn page by page; recovery re-reads the book from the last photographed page forward. Missing pages between copies are not mysterious — they are exactly the writes since the last copy, priced below in writes, not in regret.

**Where the picture stops working.** Photocopies of a book being written can catch a half-turned page. File copies must respect the same boundary: snapshot to completion first, copy second, count after restore always. The worked examples count every stage.

## Where we stopped
<!-- bite: e99a3e5b-8626-4f28-a902-33aea52a37b9 -->

Lesson 07 designed copies and shards on paper (modelled, queued live) around the single node. Lesson 06 left that node with `BGSAVE` proven, a 198-byte five-key snapshot, `CONFIG` answers showing the trails off by default, and a 10 MB cap fully understood. This lesson turns the trails into backups: copy, move, restore, count.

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

The drill is short. `BGSAVE` to completion on the source; copy `dump.rdb` out (host copy, object storage, anywhere off the machine); on the target, place it as `dump.rdb` in the data directory and start the server with the AOF off (or the AOF will prefer its own history, lesson 06's preference rule); then count. The scratch drill seeded two keys (`dish:1` hash, `counter` 42), snapshotted to a 149-byte `dump.rdb`, copied it into a fresh container's `/data`, and the fresh server answered `DBSIZE` $2$ with `HGETALL dish:1` intact and `GET counter` answering $42$. Two keys in, two keys out, values spot-read: that count-and-read is the whole verification, and it is not optional garnish — a truncated copy can also "start successfully" onto fewer keys.

## 2. AOF backup and restart: replay the day-book
<!-- bite: 00b244ce-27f1-48c8-b139-f97100c31262 -->

With `appendonly yes`, the backup unit is the whole `appendonlydir` folder on version 7 — manifest, base snapshot (`appendonly.aof.1.base.rdb`), and incremental files (`appendonly.aof.1.incr.aof`) — copied as a set, between writes or with the server paused for the copy's duration if the copy must be exact. The scratch AOF server (started with `--appendonly yes --appendfsync everysec`) held a dish string and a three-entry list; after a container restart it answered `DBSIZE` $2$, the dish value readable, and the list `o1, o2, o3` in order — replay re-executed history to the last flush and the counts matched the source exactly. Copying that folder mid-stream risks a torn tail segment; the honest drill copies with the server quiesced or accepts that the tail beyond the copy is the loss window, priced next.

## 3. Recovery points, priced honestly
<!-- bite: 579c5f35-c4ee-4d26-83a6-c6487e466ee3 -->

Each trail promises a point, and the point costs writes at your rate. Snapshot recovery loses everything since the shutter: at a modelled 10 writes per second and a 300-second snapshot rule, up to $300 \times 10 = 3000$ writes — in Mama Put's lanes, a morning of menu views and counters to rebuild from PostgreSQL, not money lost. The `everysec` AOF loses about $1 \times 10 = 10$ writes. `always` loses the in-flight write. There is no third dial: no archive-streaming to a chosen minute exists in this engine's core, and any design needing one belongs to PostgreSQL-side recovery or to accepting the rebuild. Stating the recovery point in writes, per trail, before the incident is the entire discipline.

## 4. The restore floor and the count
<!-- bite: 0ac53efd-4826-4f85-a1a7-28c6778e6112 -->

Recovery time floors at copy time: archive size divided by copy rate, before load or replay begins. The model below prices 2 GB at 250 MB per second as 8 seconds; the scratch 149-byte file copied instantly, which proves the path and nothing about the timing at scale. Above the floor sit load times (snapshot load is fast; AOF replay is the day-book's length, lesson 06). And above every floor sits the rule with no exceptions in this subject: **count after restore**. `DBSIZE` against the source, plus a spot-read of named keys (`GET counter`, `HGETALL dish:1`, the list's order), is the difference between a backup and a hope. Exit code zero has never counted a key.

## Worked example 1: the 149-byte round trip
<!-- bite: 05f10e14-49b2-4df7-a26e-38caa33eb972 -->

**Formula.** Restored keys $=$ source keys, verified by `DBSIZE` and spot reads. File size tracks the seed (two small keys), not the mechanism's ceiling.

**Knowns:** scratch seed of 2 keys (`HSET dish:1 ...`, `SET counter 42`); `BGSAVE`, copy `dump.rdb` to a fresh container, start with AOF off.

**Want:** snapshot size, restored `DBSIZE`, and the two spot-read answers $= ?$

## Worked example 1 continued: the 149-byte round trip
<!-- bite: 240606c9-99e4-44e5-974c-78949ab9ae23 -->

**Put in the values:** the snapshot file was $\mathbf{149\ bytes}$; the fresh server answered `DBSIZE` $\mathbf{2}$, `HGETALL dish:1` returned name `Jollof rice` and price `1500`, and `GET counter` answered $\mathbf{42}$. Source 2 keys, restored 2 keys, values spot-read equal: the photograph copied, moved house, and developed true. The same file at a thousand keys proves the path identically; only its byte count and the floor below change.

![Keys counted in the source and again after an RDB restore: two in, two out, values spot-read.](images/rd-08-round-trip.svg)

## Worked example 2: the day-book restart
<!-- bite: 7e576bee-dfb7-411b-ae8b-3e63e49ae9b2 -->

**Formula.** After AOF replay, `DBSIZE` $=$ distinct keys written before the restart (minus any tail past the last flush). List order survives because commands replay in order.

**Knowns:** scratch AOF server (`appendonly yes`, `everysec`): `SET dish:1`, `RPUSH events:orders o1 o2 o3`. Container restarted.

**Want:** `DBSIZE` after restart, the dish value, and the list contents $= ?$

## Worked example 2 continued: the day-book restart
<!-- bite: 5b196434-a5ff-417e-aabf-00d202f1b093 -->

**Put in the values:** `DBSIZE` answered $\mathbf{2}$; `GET dish:1` answered $\mathbf{Jollof\ rice}$; `LRANGE events:orders 0 -1` answered $\mathbf{o1, o2, o3}$ in push order. The folder held exactly the version-7 trio on scratch — `appendonly.aof.1.base.rdb`, `appendonly.aof.1.incr.aof`, `appendonly.aof.manifest` — the set a backup copies whole. Replay re-executed the day-book to its last flush and the counts matched the pre-restart source key for key.

![After an AOF restart: DBSIZE 2, the dish readable, the list in order.](images/rd-08-aof-restart.svg)

## Worked example 3: the two recovery points in writes
<!-- bite: 41e0ca30-502f-4da7-a5c4-3292be3e7996 -->

**Formula.** Writes to redo $=$ gap seconds $\times$ write rate. Snapshot gap $= 300$ s (the stated rule), AOF `everysec` gap $= 1$ s, at a modelled $10$ writes per second.

**Knowns:** modelled rate $10$/s. Crash just before a snapshot on one trail; just after a flush on the other.

**Want:** writes lost under each trail $= ?$

## Worked example 3 continued: the two recovery points in writes
<!-- bite: 0797342a-bccd-4665-a904-67a4035576a6 -->

**Put in the values:** snapshot trail loses up to $300 \times 10 = \mathbf{3000}$ writes; the `everysec` day-book loses about $1 \times 10 = \mathbf{10}$ writes. At $100$ writes per second both multiply by ten ($30000$ against $100$) — the intervals are the mechanisms, the rate is your shop's. For Mama Put's rebuildable lanes either number is recoverable from PostgreSQL by rebuilding (lesson 02's discipline); the pricing tells you how much rebuilding, before the night it matters. A design that cannot rebuild its Redis state must not be storing that state only here.

![Writes to redo after a crash at 10 writes per second: 3000 since a snapshot, about 10 since the last flush.](images/rd-08-loss-windows.svg)

## Worked example 4: the copy-time floor
<!-- bite: 969821ab-f548-4669-b087-c391787900be -->

**Formula.** Copy seconds $=$ archive megabytes $\div$ copy megabytes per second, before any load or replay.

**Knowns:** modelled archives of 0.25 GB, 2 GB and 10 GB (250 MB, 2000 MB, 10000 MB) at a modelled 250 MB per second.

**Want:** copy seconds at each size $= ?$

## Worked example 4 continued: the copy-time floor
<!-- bite: 7d88355e-f415-4980-8910-70618cf4b696 -->

**Put in the values:** $250 \div 250 = \mathbf{1\ s}$; $2000 \div 250 = \mathbf{8\ s}$; $10000 \div 250 = \mathbf{40\ s}$ — all before the server loads or replays a byte. The scratch 149-byte file's instant copy proves the restore path, never the floor at scale: floors are sized from your archive's real megabytes (`ls`, not memory of the dataset's RAM size, since snapshot and AOF bytes differ from both). Budget recovery time as floor plus load plus verification, and rehearse the sum, or the objective in [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]] is fiction.

![Seconds to copy an archive before replay, at a modelled 250 MB per second: 1, 8 and 40.](images/rd-08-restore-floor.svg)

## Common pitfalls
<!-- bite: 7ce029a9-307b-4972-8bfa-ec96a782a1bf -->

1. **Copying the snapshot file mid-write.** A torn `dump.rdb` can load short or fail. `BGSAVE` to completion first; copy second; section 1's order is the safety property.
2. **Backing up to the same machine.** The photograph in the burning shop. Copies leave the host (object storage, another machine) or they are decoration.
3. **Copying half an AOF folder.** The manifest names its parts; copying the incremental file without its base snapshot restores a book missing its first pages. Copy the folder as a set.
4. **Trusting the exit code.** Startup success with wrong counts is the common silent failure. `DBSIZE` plus spot reads, every restore, no exceptions (section 4).
5. **Promising minute-level recovery.** There is no dial. Promise snapshot points or flush points, in writes, per trail (worked example 3).
6. **Forgetting the lanes are rebuildable — or forgetting they are not the record.** Rebuild menus, counters and leaderboards from PostgreSQL calmly; never let a restored Redis copy outvote the orders table.

## Limits: where this recovery bends
<!-- bite: ae11b0e5-d3be-4294-ae29-067f01ec9a32 -->

- **No point-in-time recovery to a chosen moment.** Photographs and flush tails only. Designs needing minute-pickers must keep their record (and their recovery) in PostgreSQL.
- **AOF copy exactness needs a pause.** A live folder copy can tear the tail segment; quiesce for exactness or accept the priced tail as loss.
- **Restore time is floor plus replay.** Large day-books without rewrites replay slowly (lesson 06); snapshot restores are the fast path when the gap is affordable.
- **Backups inherit the snapshot's blindness.** Anything evicted before the shutter (lesson 06) is absent from the photograph too. Retention and backup are different knobs.
- **Replicas are not in this lesson's drills.** Lesson 07's copies are modelled; restoring from a replica's files adds its lag to every promise above, queued live.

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

   Model answer: the lanes (menu cache, counters, leaderboard, streams) are rebuildable from PostgreSQL, so a second's writes cost a rebuild, not money (lesson 02). The order book is the record itself; its recovery promises live in the PostgreSQL subject, with snapshot/PITR machinery this engine does not have.
   </details>

## Check your understanding: worked problems
<!-- bite: 15e2b6eb-d801-42f3-881a-97357b4d7d9a -->

Fresh numbers, same methods. The first two answers are asserted in the diagram script's quiz checks.

1. <!-- q: exact id="9806e3d3" answer="450" -->
   A modelled 90-second snapshot gap at 5 writes per second crashes. Writes to redo?

   <details><summary>Answer</summary>

   450. $90 \times 5 = \mathbf{450}$ writes since the photograph, worked example 3.
   </details>

2. <!-- q: exact id="5110e922" answer="40" -->
   A modelled 10 GB archive copies at 250 MB per second. Copy time before replay?

   <details><summary>Answer</summary>

   40 seconds. $10000 \div 250 = \mathbf{40}$, worked example 4's floor at this size.
   </details>

3. <!-- q: open id="dec21963" -->
   Your AOF folder copy omitted `appendonly.aof.manifest`. The server starts on the remaining files. What do you expect, and what is the fix?

   <details><summary>Answer</summary>

   Model answer: expect the parts to disagree or the incremental history to lack its base — the manifest is the folder's index of generations (lesson 06's folder). Fix: copy the whole `appendonlydir` as a set, then verify by counts and spot reads before trusting it.
   </details>

4. <!-- q: open id="3b766727" -->
   A restore floors at 40 seconds of copying. Load and replay add a modelled 5 minutes; verification adds 1 minute. State the honest recovery-time promise and its two premises.

   <details><summary>Answer</summary>

   Model answer: about $40\text{ s} + 300\text{ s} + 60\text{ s} = 400$ seconds (6 minutes 40 seconds), premised on (a) the modelled copy rate holding for the real archive size and (b) the recorded counts matching after load — the floor arithmetic of worked example 4 plus lesson 06's replay caution. Promising the 40 seconds alone would quote the floor as the recovery.
   </details>

## Practice: copy, move, restore, count
<!-- bite: 7861c7ca-582a-48cb-ae93-5a0f883ad13c -->

1. Seed two keys (one hash, one counter), `BGSAVE`, and note `dump.rdb`'s size and `LASTSAVE`; copy the file out of the container.
2. Start a fresh container with the copy mounted at `/data` (AOF off); confirm `DBSIZE` and both spot reads (hash fields, counter value).
3. On an `--appendonly yes` server, write a string and a three-item list, restart the container, and verify `DBSIZE`, the value, and the list order. List the `appendonlydir` files.
4. Price your own windows: guess a write rate, multiply by your snapshot interval and by one second, and write both recovery points in your runbook.

**Done when** the restored counts equal the source counts with spot reads equal, the restarted AOF shows its three files matched by content, and both recovery points are written down in writes — not in promises.

## Before moving on
<!-- bite: 28e93ff1-1451-41d6-b74d-0a3786fbbd50 -->

You are ready for the next note when you can, without looking:

- run the snapshot drill in order (save, copy, place, start, count) and say why the order matters;
- name the three AOF folder files and the restart verification;
- price a loss window and a restore floor from stated rates, and recite the count rule.

**Recap:** backups are file copies of the photograph and the day-book, taken at rest and stored off the machine; recovery is place, start, and count — with points promised in writes (snapshot gap or flush gap) and times floored by copy speed. The lanes rebuild from PostgreSQL; the record never depended on them.

**Previous:** [[databases/engines/redis/07-replication-and-scaling|07 — Replication and Scaling]].

**Next:** [[databases/engines/redis/09-operating-it|09 — Operating It]]. The configured, backed-up server gets its daily discipline: `INFO` readings, connection budgets, slow-command discipline, and the mistakes that take it down.

## Related
<!-- bite: 9335fad6-83ac-4548-a09d-5983b4f9002d -->

- Theory counterpart: [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]], for objectives this engine answers by mechanism.
- Trails introduced: [[databases/engines/redis/06-how-it-stores-data|06 — How It Stores Data]].
- Subject home: [[databases/engines/redis/index|Redis]].

## About this lesson
<!-- bite: 477f659c-036e-4407-a805-0829cd630a19 -->

**Level:** Intermediate. Lesson 08 of the Redis subject. Covers the RDB copy-and-restore drill with verification counts, AOF folder backup and restart replay, recovery points priced in writes for both trails (and the absence of a point-in-time dial in core), and the copy-time restore floor. Folded from the former NoSQL reference section 4.6 (persistence configuration, both-runners-prefer-AOF behaviour) and section 4.1's persistence pair, adapted to Mama Put and credited here rather than copied; the reference's flat-file AOF naming is corrected to version 7's `appendonlydir` trio, verified on scratch. Checked on scratch Redis 7.4.9 (`redis:7-alpine`): the 149-byte two-key snapshot restored into a fresh container answering `DBSIZE` 2 with both spot reads equal, and the AOF server restarted to `DBSIZE` 2 with the list `o1, o2, o3` in order, were reproduced there and are labelled scratch; write rates and archive sizes in the pricing examples are stated models asserted in `scripts/diagrams/db_engines_redis.py`. Replica-file restores remain queued with lesson 07's live list.
