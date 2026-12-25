---
id: d6c4cdf4-67e7-49b7-a8ef-b78454f6999c
---

# Backups and Recovery

**Backups in MongoDB are independent copies, made by dumping documents or snapshotting files, that survive mistakes replication faithfully copies, and recovery is restoring one of those copies and proving by counts that it holds what the source held.**

## Before you start
<!-- bite: 2f5c958e-2d4b-423a-9c3d-485c39151e65 -->

You need:

- the seeded collections from [[databases/engines/mongodb/02-modelling-the-data|lesson 02]] and the replica-set shapes from [[databases/engines/mongodb/08-replication-and-scaling-1|lesson 08]], though this lesson's dumps run against a single server happily;
- the theory counterpart: [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]] for recovery points and restore floors as ideas. This lesson teaches MongoDB's dump tools, snapshot cautions and oplog replay, and links back instead of repeating the theory.

**After this lesson you will be able to:**

1. dump `mama_put` to an archive and restore it under a different name;
2. state what a filesystem snapshot must do to be consistent, and what counting catches when it did not;
3. size an oplog replay window for recovery to a chosen moment, on modelled rates;
4. prove a restore by per-collection counts, never by exit status alone.

**How to study it:** predict counts, entry totals and copy seconds before each example. No server was run while writing, so commands are written shapes and every count is a Python model asserted in the diagram script, with the first dump and restore queued to check them.

## What backups and recovery in MongoDB are
<!-- bite: 3763208d-270e-4f83-98c5-cae354fea5f7 -->

Replication copies data to other members, so how do you keep a copy that survives deleting the data carefully, and prove a restore gave it all back? A replica set protects against losing a member; it happily replicates a dropped collection, a bad migration and a mistaken delete to every copy within seconds. A backup is the only copy that does not take orders from the present. `mongodump` writes documents out in a restorable form; `mongorestore` reads them back, into the same database or a differently named one for rehearsal.

## Think of it like this
<!-- bite: 8241b40f-6598-44c3-9583-0ba3b03ac72d -->

Think of a backup as a photocopied order book locked in a drawer in another building. The branches can sync their books perfectly all day — [[databases/engines/mongodb/08-replication-and-scaling-1|lesson 08]]'s replication — and still all inherit the page Mama tore out by mistake. The photocopy in the drawer is the version from before the tear.

**Where the picture stops working.** Paper photocopies are taken at one instant from a still book. A live database keeps writing during its dump, files copy at different speeds, and a hurried snapshot can hold orders from one moment and payments from another. The worked examples count those seams, because seams are where backups quietly lie.

## Where we stopped
<!-- bite: 7b4bf18b-009e-42ed-b8a7-59bcb2a979e6 -->

[[databases/engines/mongodb/08-replication-and-scaling-1|Lesson 08]] ended with modelled replica sets, elections and shard routing, none of it built. The seed still stands at five customers, six dishes, eight orders and seven payments — 26 documents whose counts every restore in this lesson must reproduce. Recovery targets beyond the seed, such as a chosen moment mid-evening, are modelled timelines, since no dump was taken while writing.

## Terms used in this lesson
<!-- bite: 4b991bc5-311b-40a4-af9e-feb2640bca04 -->

1. **Dump**: This is a backup made by reading documents out of a database into restorable files or an archive.
2. **Restore**: This is reading a dump back into a database, proven by comparing document counts per collection.
3. **Snapshot**: This is a copy of data files taken at one moment by the filesystem or storage layer, consistent only if the writing agreed to pause or flush for it.
4. **PITR**: This stands for point-in-time recovery: restore a base copy, then replay the operation log up to a chosen moment.
5. **Oplog**: This is the operation log replayed for point-in-time recovery on a replica set, the same stream secondaries copy in [[databases/engines/mongodb/08-replication-and-scaling-1|lesson 08]].

## More terms used in this lesson
<!-- bite: 4a969f17-6d69-4f57-aae6-d7bcd9a9e747 -->

6. **RPO**: This stands for recovery point objective: how much committed data a failure may lose, measured as time since the last usable copy point.
7. **RTO**: This stands for recovery time objective: how long restoring service may take after a failure, floored by copying the backup before any replay starts.

## 1. Dump, restore elsewhere, count everything
<!-- bite: f2a11ba9-769d-4752-a802-ce36ca2bcbd1 -->

The working loop, written as shapes to run on your first live server:

```sh
mongodump --db mama_put --archive=mama-put.dump --gzip
mongorestore --db mama_put_restored --archive=mama-put.dump --gzip
```

Then count every collection in both databases and compare: customers 5, dishes 6, orders 8, payments 7, the modelled expectation worked example 1 asserts. Restoring under a different name is the rehearsal habit: the real database is never the first thing a new restore touches. Two cautions ride along. A dump taken from a busy primary reads collections at slightly different moments, which is harmless for a teaching seed and a consistency question at rush hour. And tool presence is a live check: confirm the dump and restore tools exist in your pinned image or run them from a tools container, because this subject verified no image while writing; the tools and their flags are queued in the live list, not asserted as observed.

Indexes ride along in a dump in the form the tools record them; whether every nuance of yours returns is again a first-run verification, and [[databases/engines/mongodb/05-indexes|lesson 05]]'s indexes are cheap to recreate by the lesson's own declarations if a restore brings data without them.

## 2. Snapshots: fast copies with a consistency price
<!-- bite: e0598463-6a12-4f78-a546-581471f5cbfe -->

A filesystem snapshot copies the data files far faster than dumping documents, and that speed is bought with a pause: the server must flush and hold its writes steady for the snapshot instant, or stop entirely during a file copy, depending on the method. Copy data files from a running, unflushed server and you may collect orders from one moment and payments from the next, or files mid-checkpoint from [[databases/engines/mongodb/07-how-it-stores-data|lesson 07]]. The copy looks complete — every file present, restore exits cleanly — and holds a database that never existed at any single moment.

The defence is unchanged from the relational subject: count after restore, per collection, against the source, and treat any mismatch as a failed backup however clean the exit looked. Worked example 4 models the exact miss counting catches. Snapshots earn their place at large sizes and for base copies under point-in-time recovery; dumps earn theirs as the simple, portable, inspectable rehearsal copy every operator should be able to make unaided.

## 3. Point-in-time recovery with the oplog
<!-- bite: 10fd81fd-0536-4525-88a5-8816d1db6873 -->

On a replica set, recovery to a chosen moment chains two artefacts: a base dump or snapshot, then the oplog entries written after it, replayed up to the target moment. `mongodump` can capture the oplog span covering its own run, so the dump plus its captured oplog can be restored and then replayed forward to a timestamp, stopping before a bad write rather than after a whole day. The window arithmetic is unforgiving: entries written during the dump must replay, entries older than the retained oplog are gone forever, and a target beyond retention is simply not offered.

Replica-set membership is the entry ticket: a standalone server has no oplog to replay, just as it has no transactions in lesson 06. In this written-not-run subject the whole chain is taught as modelled counts and timeline shapes; your first live run owes a dump, a captured oplog span, a restore to a moment before a marked bad document, and counts proving the bad document absent and its predecessor present.

## Worked example 1: the dump round trip, counted
<!-- bite: 5e802cf1-00ac-43d2-8679-04420461e509 -->

**Formula.** Round-trip equality: restored count $=$ source count for every collection, in the seeded set $\text{customers} + \text{dishes} + \text{orders} + \text{payments}$.

**Knowns:** the seed counts are 5, 6, 8 and 7 across the four collections.

**Want:** the four restored counts and their total $= ?$

## Worked example 1 continued: the dump round trip, counted
<!-- bite: ed94c2c6-9bff-40c4-85fd-831f2ad5eb3c -->

**Put in the values:** restored as $(5, 6, 8, 7)$, totalling $5 + 6 + 8 + 7 = \mathbf{26}$ documents, exactly the source's 26. That integer equality, per collection and not just in total, is the acceptance test. A restore reporting 26 documents distributed $(5, 6, 7, 8)$ would pass the total and fail the truth, which is why the check is per collection. These are modelled expectations for your first live round trip, asserted in Python; until that run, the dump loop above is a written shape, and the counts are what it must reproduce.

![Dump and restore counts to compare after a live restore: 5, 6, 8 and 7 documents, 26 in all, modelled expectations.](images/mongo-08-round-trip.svg)

## Worked example 2: the oplog window arithmetic
<!-- bite: 1c6a8125-7a73-4efb-bade-d5c2f4ccbcec -->

**Formula.** Entries during a dump $=$ dump seconds $\times$ writes per second; retained capacity $=$ retention seconds $\times$ writes per second; headroom $=$ capacity $-$ entries during the dump.

**Knowns:** modelled dump duration 120 seconds at a modelled 10 writes per second. Modelled retention is 3,600 seconds at the same rate.

**Want:** entries to replay, capacity, and headroom $= ?$

## Worked example 2 continued: the oplog window arithmetic
<!-- bite: 1e7eb357-84e8-42cc-bbda-0805979da9b2 -->

**Put in the values:** entries during the dump $= 120 \times 10 = \mathbf{1200}$, which point-in-time recovery must replay past the base copy before reaching the dump's own end moment. Capacity in the modelled retention window is $3600 \times 10 = \mathbf{36000}$ entries, leaving headroom $36000 - 1200 = \mathbf{34800}$ entries. Rates and durations are stated modelling assumptions; the subtraction shape survives any live values substituted into it, and a headroom that reaches zero on your server means the recovery target you want has already aged out of the oplog.

![Modelled oplog entries: 1200 written during the dump against 36000 retained, headroom 34800.](images/mongo-08-oplog-window.svg)

## Worked example 3: the restore-time floor
<!-- bite: ba427419-a041-4fee-bef9-5c8cd9a8d49d -->

**Formula.** Copy seconds $=$ archive megabytes divided by copy megabytes per second; replay and startup add to the floor, never subtract from it.

**Knowns:** a modelled 50 gigabyte archive copied at a modelled 250 megabytes per second, counting 1,000 megabytes per gigabyte as the diagram script does.

**Want:** seconds before replay can even start $= ?$

## Worked example 3 continued: the restore-time floor
<!-- bite: 95799a09-e938-4de1-9517-0bee85963c0e -->

**Put in the values:** $50 \times 1000 = 50000$ megabytes, and $50000 / 250 = \mathbf{200}$ seconds of copying before one oplog entry replays. That floor sits under every recovery time objective: promise a 3-minute restore from a 50-gigabyte archive on this copy rate and arithmetic refuses before engineering begins. Sizes and rates are modelled illustrations; the floor argument — copying first, replay second, objective last — is the durable lesson, shared with the relational subject's recovery arithmetic.

![Copy seconds before any replay at a modelled 250 megabytes per second: 40, 200 and 400 for 10, 50 and 100 gigabytes.](images/mongo-08-restore-floor.svg)

## Worked example 4: a hurried snapshot caught by counting
<!-- bite: 9bc49fe2-47c2-46b0-8407-524469f29d03 -->

**Formula.** Restored-minus-source per collection must be zero everywhere; a missed in-flight write shows as exactly that collection short by the writes in flight.

**Knowns:** a modelled file copy taken while 1 payment write was still in flight, with orders complete at 8 and payments complete at 7 on the source.

**Want:** restored payments, and the count difference that exposes the copy $= ?$

## Worked example 4 continued: a hurried snapshot caught by counting
<!-- bite: 4769bf96-e938-4de1-9517-0bee85963c0e -->

**Put in the values:** restored payments $= 7 - 1 = \mathbf{6}$, against orders still restored at 8. The per-collection check flags a difference of **1 payment**, and the snapshot is rejected as a backup however smoothly the copy completed. The scenario is modelled, not a run; the discipline it teaches is portable to every live backup method: files present and exit code zero are the beginning of a restore test, and matching counts are its end.

![A hurried file copy caught by counting: orders restore complete at 8, payments short at 6 against a source of 7, modelled.](images/mongo-08-snapshot-check.svg)

## Common pitfalls
<!-- bite: 5aecab76-1b17-4627-ac47-18de46d27eee -->

1. **Trusting exit status as proof.** A restore can exit cleanly into a short collection. Count per collection against the source, every time.
2. **Rehearsing only in production.** First restores belong in a differently named database on a safe server, as section 1's loop does.
3. **Snapshotting a running, unflushed server.** Files from different moments compose into a database that never existed. Pause or flush for the snapshot, or dump documents instead.
4. **Forgetting retention.** Point-in-time targets older than the retained oplog are not offered, whatever the dump's age. Size the window before promising the moment.
5. **Backing up only inside the replica set's reach.** Replication propagates deletions within seconds. Keep at least one copy the live system cannot rewrite.
6. **Never restoring.** An unrestored backup is a hypothesis. The round trip in worked example 1 is the test, and it is cheap at teaching scale.

## Limits: where recovery bends
<!-- bite: 11561232-c3e2-4e0d-a9c0-19eb98df931c -->

- **Dump consistency is moment-shaped.** Collections read at different instants during a busy dump; teaching counts hide the seam, rush hour exposes it.
- **Point-in-time recovery needs a replica set.** No oplog, no replay targets; the standalone shapes of this lesson stop at dump-and-restore.
- **Recovery objectives are floored by copying.** Worked example 3's 200 modelled seconds arrive before replay begins, and no objective survives arithmetic that ignores them.
- **Every command here is unwitnessed.** Dump flags, tool presence in the pinned image, oplog capture and snapshot mechanics are written shapes with modelled counts, queued for their first live runs.

## Check your understanding
<!-- bite: 396c04a9-efa9-4b81-a6f3-35a91d8d676f -->

Try each one before you open the answer.

1. <!-- q: exact id="a7c3bd4b" answer="26" -->
   The seed collections hold 5, 6, 8 and 7 documents. What four-collection total must a restored database reproduce?

   <details><summary>Answer</summary>

   26. $5 + 6 + 8 + 7 = 26$, checked per collection rather than by total alone, as worked example 1 insists.
   </details>

2. <!-- q: mcq id="149aabeb" -->
   A mongorestore exits with status zero. What proves the backup worked?

   - [ ] The archive file is non-empty
   - [x] Per-collection document counts in the restored database match the source
   - [ ] The dump command ran without complaints last night
   - [ ] A secondary has the same oplog position

   <details><summary>Answer</summary>

   Counts are the proof. Worked example 4's snapshot also completed smoothly while holding one payment fewer than its source, and only the per-collection comparison exposed it.
   </details>

3. <!-- q: open id="8c3f0a4c" -->
   Why does replication not count as a backup against a mistaken collection drop?

   <details><summary>Answer</summary>

   Model answer: replication propagates the drop to every member as a legitimate write. A backup is a copy outside that stream, made before the mistake, which restore can read back while the live system cannot rewrite it.
   </details>

4. <!-- q: exact id="68abcb15" answer="1200" -->
   On worked example 2's model, a 120-second dump at 10 writes per second creates how many oplog entries to replay?

   <details><summary>Answer</summary>

   1200. $120 \times 10 = 1200$ entries written during the dump, against a modelled retention capacity of 36000.
   </details>

5. <!-- q: mcq id="368fc155" -->
   What must a filesystem snapshot do about writes to be consistent?

   - [ ] Copy faster than the write rate
   - [x] Flush and hold writes steady for the snapshot instant, or copy while stopped
   - [ ] Run on a secondary only
   - [ ] Exclude the largest collection

   <details><summary>Answer</summary>

   Consistency is agreement with the writer, not speed. Without a flush-and-hold or a stop, files from different moments compose a database that never existed, and only counting catches the seam.
   </details>

## Check your understanding: worked problems
<!-- bite: 5d105a39-ea97-470c-b344-9f949af4da3b -->

Fresh archives, same arithmetic. The first two answers are asserted in the diagram script's quiz checks.

1. <!-- q: exact id="dd45914c" answer="450" -->
   A modelled dump takes 90 seconds at 5 writes per second. How many oplog entries does point-in-time recovery have to replay past the dump?

   <details><summary>Answer</summary>

   450. $90 \times 5 = 450$ entries, the window product of worked example 2 with fresh rates.
   </details>

2. <!-- q: exact id="c27eeab6" answer="40" -->
   A modelled 10-gigabyte archive copies at 250 megabytes per second, 1,000 megabytes to the gigabyte. How many seconds before replay starts?

   <details><summary>Answer</summary>

   40. $10 \times 1000 / 250 = 40$ seconds, the floor of worked example 3 at a smaller archive.
   </details>

3. <!-- q: open id="b5bdc6b1" -->
   Write the dump-and-rehearse loop for `mama_put`, and name the verification step that ends it.

   <details><summary>Answer</summary>

   Model answer: dump the database to a gzipped archive, restore into `mama_put_restored`, then count customers, dishes, orders and payments there against 5, 6, 8 and 7. The loop is a written shape until its first live run.
   </details>

4. <!-- q: open id="95f91504" -->
   A restore target moment is older than the retained oplog. State the consequence in one sentence, with worked example 2's numbers behind it.

   <details><summary>Answer</summary>

   Model answer: the moment cannot be offered at all; on the model, entries beyond the 36,000-entry retention capacity have aged out, and only a base copy at or after the target can serve recovery.
   </details>

## Practice: break it, then go back
<!-- bite: 905d2f50-8d74-470c-9fa2-e56de7ab4ebf -->

1. Dump the seeded database to an archive, restore it under a new name, and count all four collections against the source.
2. Mark a bad document in the live database, then restore and replay to the moment before it on a replica set's oplog, proving the bad document absent and its predecessor present.
3. Time a modelled copy of your archive at a stated rate and write the floor beside worked example 3's 200 seconds.
4. Copy the data files of a stopped server once, restore from them, and count; then state what changes if the same copy runs against a live, unflushed server.

**Done when** your restored counts read 5, 6, 8 and 7, your point-in-time target excludes the bad document by replay position rather than by deletion, and every timing you quote carries the modelled-or-observed label it earned.

## Before moving on
<!-- bite: ad644dbe-06fd-4c20-96e6-af09d99114ee -->

You are ready for the next note when you can, without looking:

- recite the dump-rehearse-count loop and its per-collection proof;
- state the consistency price of a filesystem snapshot;
- multiply a dump window into oplog entries and a copy floor into seconds.

**Recap:** replication copies the present, including its mistakes; dumps and snapshots keep a past the present cannot rewrite; point-in-time recovery replays the oplog from a base copy to a chosen moment inside retention; and counts, never exit codes, prove a restore. Commands here are written shapes with modelled counts, ready for their first live dumps.

**Previous:** [[databases/engines/mongodb/09-replication-and-scaling-2|09 — Replication and Scaling 2: Replica Sets and Sharding, Worked]].

**Next:** [[databases/engines/mongodb/11-operating-it|11 — Operating It]]. Recovery keeps the data; operating keeps the server honest day to day, from connection budgets to the indexes that earn their keep.

## Related
<!-- bite: 7025efe9-95c6-4479-924a-ee2c190ad376 -->

- Theory counterpart: [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]].
- The durability machinery a restore replays: [[databases/engines/mongodb/07-how-it-stores-data|07 — How It Stores Data]].
- Base-copy thinking in the relational engine: [[databases/engines/postgresql/08-backups-and-recovery|PostgreSQL 08 — Backups and Recovery]], where dump round trips and point-in-time targets were observed on scratch runs.
- Subject home: [[databases/engines/mongodb/index|MongoDB]].

## About this lesson
<!-- bite: 26fc07d6-fc12-4f8b-80d1-4578f28a0406 -->

**Level:** Intermediate. Part of the MongoDB subject. Covers document dumps and restores, rehearsal under a second name, filesystem-snapshot consistency, per-collection count proof, modelled oplog windows for point-in-time recovery, and restore-time floors. No MongoDB-specific stretch of the former NoSQL reference covers backups, so this lesson is new material built on the PostgreSQL subject's lesson 10 shape and credited to the theory counterpart, with its dump loop adapted from the reference's tool family. Written, not run: round-trip counts 5, 6, 8 and 7 totalling 26, an oplog model of 1,200 entries against 36,000 retained, a 200-second modelled copy floor, and a one-payment snapshot miss are Python models asserted in `scripts/diagrams/db_engines_mongodb.py`; dump, restore, oplog-capture and snapshot commands are queued live checks on the pinned `mongo:7`, including verifying the tools ship in that image.
