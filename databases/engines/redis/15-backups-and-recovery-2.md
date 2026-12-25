---
id: faa07d7c-1fd7-431b-9c54-2a2a7e122145
---

# Backups and Recovery 2: RDB and AOF Backups, Worked

**An RDB backup restores Redis to the moment of a snapshot; an AOF backup replays writes up to its last flush.**

## Before you start
<!-- bite: 144d5c31-304f-4529-b5ac-da7f215465cd -->

You should have read [[databases/engines/redis/14-backups-and-recovery-1|14 — Backups and Recovery 1: RDB and AOF Backups]], which covered backing up and restoring RDB and AOF files, and pricing the recovery point. This lesson carries straight on from it.

## What a Redis backup restores
<!-- bite: 8256eab6-7295-4f76-a44c-0a2511378cea -->

Backups and Recovery 1 gave you RDB and AOF backups and the recovery point. What do they look like on a real file and a real restart?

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

**Put in the values:** snapshot trail loses up to $300 \times 10 = \mathbf{3000}$ writes; the `everysec` day-book loses about $1 \times 10 = \mathbf{10}$ writes. At $100$ writes per second both multiply by ten ($30000$ against $100$) — the intervals are the mechanisms, the rate is your shop's. For Mama Put's rebuildable lanes either number is recoverable from PostgreSQL by rebuilding ([[databases/engines/redis/02-modelling-the-data-1|lesson 02]]'s discipline); the pricing tells you how much rebuilding, before the night it matters. A design that cannot rebuild its Redis state must not be storing that state only here.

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
- **Restore time is floor plus replay.** Large day-books without rewrites replay slowly ([[databases/engines/redis/10-how-it-stores-data-1|lesson 10]]); snapshot restores are the fast path when the gap is affordable.
- **Backups inherit the snapshot's blindness.** Anything evicted before the shutter ([[databases/engines/redis/10-how-it-stores-data-1|lesson 10]]) is absent from the photograph too. Retention and backup are different knobs.
- **Replicas are not in this lesson's drills.** [[databases/engines/redis/12-replication-and-scaling-1|Lesson 12]]'s copies are modelled; restoring from a replica's files adds its lag to every promise above, queued live.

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

   Model answer: expect the parts to disagree or the incremental history to lack its base — the manifest is the folder's index of generations ([[databases/engines/redis/10-how-it-stores-data-1|lesson 10]]'s folder). Fix: copy the whole `appendonlydir` as a set, then verify by counts and spot reads before trusting it.
   </details>

4. <!-- q: open id="3b766727" -->
   A restore floors at 40 seconds of copying. Load and replay add a modelled 5 minutes; verification adds 1 minute. State the honest recovery-time promise and its two premises.

   <details><summary>Answer</summary>

   Model answer: about $40\text{ s} + 300\text{ s} + 60\text{ s} = 400$ seconds (6 minutes 40 seconds), premised on (a) the modelled copy rate holding for the real archive size and (b) the recorded counts matching after load — the floor arithmetic of worked example 4 plus [[databases/engines/redis/10-how-it-stores-data-1|lesson 10]]'s replay caution. Promising the 40 seconds alone would quote the floor as the recovery.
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

**Previous:** [[databases/engines/redis/14-backups-and-recovery-1|14 — Backups and Recovery 1: RDB and AOF Backups]].

**Next:** [[databases/engines/redis/16-operating-it-1|16 — Operating It 1: INFO, Connections, Slow Commands and Memory]]. The configured, backed-up server gets its daily discipline: `INFO` readings, connection budgets, slow-command discipline, and the mistakes that take it down.

## Related
<!-- bite: 9335fad6-83ac-4548-a09d-5983b4f9002d -->
- Previous: [[databases/engines/redis/14-backups-and-recovery-1|14 — Backups and Recovery 1: RDB and AOF Backups]] — backing up and restoring RDB and AOF files, and pricing the recovery point.

- Theory counterpart: [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]], for objectives this engine answers by mechanism.
- Trails introduced: [[databases/engines/redis/10-how-it-stores-data-1|10 — How It Stores Data 1: Snapshots, the AOF and Eviction]].
- Subject home: [[databases/engines/redis/index|Redis]].

## About this lesson
<!-- bite: 477f659c-036e-4407-a805-0829cd630a19 -->

**Level:** Intermediate. Part of the Redis subject, part 2 of 2 on backups and recovery. Covers the RDB copy-and-restore drill with verification counts, AOF folder backup and restart replay, recovery points priced in writes for both trails (and the absence of a point-in-time dial in core), and the copy-time restore floor. Folded from the former NoSQL reference section 4.6 (persistence configuration, both-runners-prefer-AOF behaviour) and section 4.1's persistence pair, adapted to Mama Put and credited here rather than copied; the reference's flat-file AOF naming is corrected to version 7's `appendonlydir` trio, verified on scratch. Checked on scratch Redis 7.4.9 (`redis:7-alpine`): the 149-byte two-key snapshot restored into a fresh container answering `DBSIZE` 2 with both spot reads equal, and the AOF server restarted to `DBSIZE` 2 with the list `o1, o2, o3` in order, were reproduced there and are labelled scratch; write rates and archive sizes in the pricing examples are stated models asserted in `scripts/diagrams/db_engines_redis.py`. Replica-file restores remain queued with [[databases/engines/redis/12-replication-and-scaling-1|lesson 12]]'s live list.
