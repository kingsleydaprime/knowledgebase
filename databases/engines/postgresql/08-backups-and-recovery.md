---
id: c781d63a-15b2-44d9-971e-fadc59403102
---

# Backups and Recovery

**A backup in PostgreSQL is a copy you can return to, taken in one of two shapes: a logical dump, which writes the database as SQL statements and data in table order, restorable table by table; or a base backup, which copies the data files themselves, restorable only whole but replayable forward through archived WAL to any moment the archive reaches.**

## Before you start
<!-- bite: fc1198e3-37cb-4aaf-b1a4-43eea7089697 -->

You need:

- the seeded database from [[databases/engines/postgresql/07-replication-and-scaling|07 — Replication and Scaling]], on scratch containers if you follow the checks;
- the theory counterpart [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]] for WAL, checkpoints and the recovery time and recovery point objectives. This lesson is PostgreSQL's three tools: `pg_dump` and `pg_restore`, `pg_basebackup`, and archived-WAL point-in-time recovery (PITR).

**After this lesson you will be able to:**
1. take a custom-format dump and restore it into a fresh database, proving row counts equal;
2. take a compressed base backup and name its files;
3. recover to a chosen transaction with archived WAL, and prove the bad row is absent while the good row before it remains;
4. compute a restore-time floor and say what bounds data loss.

## What backups and recovery in PostgreSQL are
<!-- bite: c310c1f2-54d4-44ae-81e4-422e9eafa1a7 -->

A replica copies mistakes as fast as it copies orders, so how do you go back to before the bad write: with a dump, with a base backup, or with point-in-time recovery? Point-in-time recovery (PITR) is that replay: start from a base backup, feed the recovery process archived WAL segments through a `restore_command`, stop before a chosen transaction, time or LSN, and promote the result to a writable server. A replica is none of these, because it faithfully applies your mistakes at streaming speed.

## Think of it like this
<!-- bite: 54a48fde-2487-4a50-a564-b1aaa6490d0f -->

Think of `pg_dump` as transcribing the notebook into a clean copy anyone can read aloud: slower for a huge notebook, but you can read back just the orders chapter. A base backup is photographing every page as it stood at one instant. PITR is then playing the order pad forward from that photograph, page by page, stopping the film at the frame before the bad order.

**Where the picture stops working.** Photographs in this analogy are consistent only because PostgreSQL checkpoints first and replays from the checkpoint's WAL position; a naive file copy mid-write is not a base backup at all. And the film only exists where WAL was archived, segment by segment, which is why archiving is configured before the incident, not during it.

## Where we stopped
<!-- bite: 6ab446c5-9f5f-490a-b554-200530b2cffe -->

[[databases/engines/postgresql/07-replication-and-scaling|Lesson 07]] ended with a streaming standby and a logical subscriber, both proven copies, and both proven unable to undo anything: each applied every change, including the probe inserts. This lesson builds the way back: first a dump of the seeded database, then a base backup with archived WAL, then a recovery that excludes one named bad transaction.

## Terms used in this lesson
<!-- bite: 6d345bfe-c6fd-42ef-9752-69597f6c5b98 -->

1. **Logical dump**: This is a backup written as SQL: schema statements, then data in `COPY` form. `pg_dump` writes it; `pg_restore` (custom format) or `psql` (plain format) reads it back.
2. **Base backup**: This is a file-level copy of a cluster taken with `pg_basebackup`, consistent from its start checkpoint and replayable forward.
3. **Archive**: This is the directory or store holding completed WAL segments copied by `archive_command`. PITR is possible exactly as far back as the archive reaches.
4. **Recovery target**: This is the chosen stopping point for replay: a transaction id, a time, an LSN or a named restore point, optionally inclusive or exclusive of the target transaction itself.
5. **Promote**: This is ending recovery and making the recovered cluster a writable primary, on a new timeline. After promotion the old future is gone.
6. **RTO and RPO**: These stand for recovery time objective and recovery point objective. The RTO bounds how long restoration may take; the RPO bounds how much committed data loss is acceptable, set by how often WAL reaches the archive.

## 1. Logical dumps: transcribe, restore, count
<!-- bite: 97ea42c2-7663-454f-a69f-341fe1b6455f -->

```sh
pg_dump -U postgres -d mama_put -Fc -f /tmp/mama_put.dump
pg_restore -l /tmp/mama_put.dump | head
createdb mama_put_backup_test
pg_restore -U postgres -d mama_put_backup_test --no-owner /tmp/mama_put.dump
```

`-Fc` writes the custom format: one compressed file, listable with `pg_restore -l`, restorable whole or by named objects, and inspectable before you trust it. The plain format (`pg_dump` without `-Fc`) is a text script `psql` can read, useful for grepping one table's data. Scratch verification: the custom dump of the seeded database plus its big scratch copies was 392.8K, its table of contents header reported `CUSTOM` format and `Dumped from database version: 16.14`, and restoring into a fresh database reproduced the seeded counts exactly: customers 5, dishes 6, orders 8, payments 7 (26 rows across the four tables). Count after every restore; "it exited 0" is not a proof, "the counts match" is.

Two dump habits worth keeping. `--data-only` with `--table=orders` writes just one table's rows, in the `COPY` form the scratch header showed. And a dump is taken against the live server without stopping it; section 2's base backup is the one that pairs with continuous WAL archiving.

## 2. Base backups: photograph the files, correctly
<!-- bite: d0c32c43-a653-47ca-8681-af7405c09719 -->

```sh
pg_basebackup -h localhost -p 5433 -U postgres \
  -D /tmp/pitrwork/base -Ft -z -X stream -v
```

`-Ft` writes tar files instead of a directory tree; `-z` compresses them; `-X stream` streams the WAL written during the backup alongside. Scratch produced three files in the target folder: `base.tar.gz` at 4.0M, `pg_wal.tar.gz` at 16.7K, and `backup_manifest` listing the contents with checksums. Those sizes belong to that scratch cluster (mostly the seeded tables and system catalogs); yours will differ, and the file list is the portable part: data tar, WAL tar, manifest, plus a `backup_label` inside the data tar naming the start checkpoint.

A base backup alone restores to the backup's end moment. Everything after that moment lives or dies with the WAL archive, which is the next section's whole subject.

## 3. PITR: archive WAL, replay to a target, promote
<!-- bite: 2c2591c7-d734-45be-8709-9fb8e0ce5f53 -->

Configure archiving on the server **before** you need it:

```conf
wal_level = replica
archive_mode = on
archive_command = 'cp %p /tmp/pitrarchive/%f'
```

`%p` is the segment's path, `%f` its file name. A segment is archived when it fills or is switched, which creates the lesson's favourite trap: the segment holding your bad transaction may still sit unarchived on the primary. Scratch hit exactly this: recovery first ended before its target was reached, and only after `SELECT pg_switch_wal()` pushed the segment into the archive did replay reach the target. Switch WAL to archive promptly when an incident is declared, before recovering.

Recovery on a fresh copy of the base backup replaces the standby settings with recovery settings in `postgresql.auto.conf`:

```conf
port = '5434'
restore_command = 'cp /tmp/pitrarchive/%f %p'
recovery_target_xid = '741'
recovery_target_inclusive = 'false'
recovery_target_action = 'promote'
archive_mode = 'off'
```

plus an empty `recovery.signal` file in the data directory. A target by transaction id with inclusive set to false means: replay everything up to, but not including, transaction 741. Time targets work the same way against commit timestamps. The scratch log narrated the whole journey: starting point-in-time recovery, redo from the backup's checkpoint LSN, each archived segment restored in turn, consistent state reached, redo done, and the server ready to accept connections after promotion.

## Worked example 1: the dump round trip, counted
<!-- bite: a21e5a5f-ac5a-49c1-a6b7-59161a6e6dc2 -->

**Formula.** Round-trip equality: restored count $=$ source count for every table, in the seeded set $\text{customers} + \text{dishes} + \text{orders} + \text{payments}$.

**Knowns:** source counts 5, 6, 8 and 7. The dump is custom format, restored with `--no-owner` into a database that started empty.

**Want:** each restored count, and the total $= ?$

## Worked example 1 continued: the dump round trip, counted
<!-- bite: 73114929-83ba-44e5-ab2d-3426faf437bf -->

**Put in the values:**

- Customers: source $5$, restored $\mathbf{5}$.
- Dishes: source $6$, restored $\mathbf{6}$.
- Orders: source $8$, restored $\mathbf{8}$.
- Payments: source $7$, restored $\mathbf{7}$.
- Total: $5 + 6 = 11$, then $11 + 8 = 19$, then $19 + 7 = \mathbf{26}$ rows.

Scratch printed that exact quadruple from the restored database. The `--no-owner` flag matters when the dump's owner roles do not exist on the target; without it, restore emits errors per object while still loading data, which is a confusing non-failure. Listing first (`pg_restore -l`) and counting after are the two cheap proofs around every restore.

![A logical dump and restore: write the database out, restore it into a fresh database, and check the counts match.](images/pg-08-dump-restore.svg)

## Worked example 2: what a compressed base backup contains
<!-- bite: 681aa17d-a879-4764-bcb8-e00746078e04 -->

**Formula.** A `-Ft -z` base backup is three deliverables: the data tar, the WAL tar, and the manifest; sizes are properties of the source cluster.

**Knowns:** scratch target listing after `-Ft -z -X stream`: `base.tar.gz` 4.0M, `pg_wal.tar.gz` 16.7K, `backup_manifest` present.

**Want:** the file list $= ?$

## Worked example 2 continued: what a compressed base backup contains
<!-- bite: 51547233-51a4-4c7b-b2b3-d5eed02fb204 -->

**Put in the values:** three files, no more, no less, from the scratch listing:

- `base.tar.gz`: the data files, $\mathbf{4.0M}$ there.
- `pg_wal.tar.gz`: WAL streamed during the backup, $\mathbf{16.7K}$ there.
- `backup_manifest`: contents and checksums, the inventory you verify before trusting a copy.

Extracting the two tars into one directory reconstitutes a cluster: add `recovery.signal` and the recovery settings from section 3, and it starts in recovery. That sentence is the entire PITR setup; worked example 3 runs it.

![Dump and restore counts on scratch agreeing table by table: 5, 6, 8 and 7 in both databases.](images/pg-08-round-trip.svg)

## Worked example 3: replay stops before transaction 741
<!-- bite: 05dcdabd-ba87-453b-b707-b99cef58f3b1 -->

**Formula.** With `recovery_target_inclusive` false, replay applies every commit before the target transaction and none of it: keep the marker, drop the bad row.

**Knowns:** primary dishes after the incident: 6 seeded, plus `PITR marker before`, plus `PITR bad row after target` in transaction 741. Target: xid 741, exclusive. Base backup taken after the marker, before the bad row.

**Want:** recovered dish count and contents $= ?$

## Worked example 3 continued: replay stops before transaction 741
<!-- bite: dcb4a29c-c997-4032-9ba6-b6752de89a0e -->

**Put in the values:**

- Primary before recovery: $6 + 1 + 1 = \mathbf{8}$ dishes, both probe rows present.
- Replay applies the marker's insert (before the target): $+1$.
- Replay stops before transaction 741: the bad row contributes $+0$.
- Recovered count: $6 + 1 + 0 = \mathbf{7}$ dishes, marker present, bad row absent.
- After promotion: `pg_is_in_recovery()` answers $\mathbf{false}$; the recovered cluster is writable on a new timeline.

Scratch recovered exactly that: one `PITR%` row (the marker), 7 dishes in total, server ready to accept connections. The two failed first attempts are part of the lesson: recovery ended before the target was reached while the needed segment sat unarchived, and `pg_switch_wal()` on the primary was the fix, not a recovery setting.

![Point-in-time recovery timeline: base backup, the good marker transaction kept, the bad transaction excluded, then promotion.](images/pg-08-pitr-timeline.svg)

## Worked example 4: the restore-time floor
<!-- bite: b27b9d77-7bb4-4f39-9301-c74b1ecf525a -->

**Formula.** Copying the backup is the floor under recovery time: $\text{seconds} = \text{bytes} / \text{rate}$, computed here in MB per second.

**Knowns:** a 50 GB backup, restored at 250 MB/s, before any WAL replay begins.

**Want:** the copy time $= ?$

## Worked example 4 continued: the restore-time floor
<!-- bite: f2bdd6b5-f8de-42c4-8033-c3237072fe1f -->

**Put in the values:**

- Size in MB: $50 \times 1000 = 50000$ MB.
- Time: $50000 / 250 = \mathbf{200}$ seconds.

That is the RTO floor for this backup on that path: three minutes and twenty seconds spent copying, before extracting, replaying archived WAL, promoting, and repointing the application. Ten GB at the same rate costs $10000 / 250 = 40$ seconds, and 100 GB costs 400, which is why backup size and restore bandwidth belong in the same planning conversation. The RPO side is set by archiving cadence: WAL reaches the archive in 16MB segments ([[databases/engines/postgresql/06-how-it-stores-data|lesson 06]]) or on switch, so the loss window is bounded by segment completion, and an incident-time `pg_switch_wal()` closes it deliberately.

![Seconds to copy a backup at 250 MB per second before any replay: 40 for 10 GB, 200 for 50 GB, 400 for 100 GB.](images/pg-08-restore-floor.svg)

## Common pitfalls
<!-- bite: 14451a44-815e-42fc-987d-ab79c111d4af -->

1. **Calling a replica a backup.** Streaming applies the dropped table within the second. Backups are the copies that leave the primary at a chosen moment: dumps and base backups.
2. **Archiving nothing and discovering it during recovery.** `archive_mode` was `off` on the plain scratch server. Turn it on, watch segments arrive, and test a recovery before you need one.
3. **Forgetting the unarchived last segment.** Recovery ended before the target until a switch archived it. At incident time: `pg_switch_wal()`, then recover.
4. **Restoring without counting.** Exit codes hide partial owner errors. The proof is per-table counts against the source, as in worked example 1.
5. **Recovering over the only copy.** PITR writes a promoted new timeline into the target directory. Recover into fresh storage, compare, then cut over deliberately.
6. **Hand-copying data files mid-write as a "base backup".** Consistency comes from the checkpoint plus streamed WAL inside `pg_basebackup`; scissors-and-glue copies corrupt silently.

## Limits: where recovery bends
<!-- bite: c56bd727-a77d-4022-b828-07319b2730bf -->

- **A dump restores to dump time, never beyond.** No WAL attaches to `pg_dump` output; between dumps, accepted loss is the gap. PITR exists to shrink that gap to segment cadence.
- **PITR reaches only as far as the archive.** A base backup plus a broken archive is a recovery that ends early, loudly, in the log, exactly as scratch showed twice.
- **Promotion is one-way.** The recovered cluster starts a new timeline; the primary's later future, including good rows after the target, must be re-applied or exported by hand if you want both.
- **Restore time has a floor set by bytes over bandwidth.** Example 4's 200 seconds is optimistic arithmetic; replay, promotion and application repointing add to it.

## Check your understanding
<!-- bite: df87c967-0aea-4c48-b405-688372157b17 -->

Try each one before you open the answer.

1. <!-- q: exact id="763e6f29" answer="7" -->
   A PITR primary holds 6 seeded dishes, one good marker, and one bad row in the target transaction. Exclusive recovery to that transaction keeps how many dishes?

   <details><summary>Answer</summary>

   7: seeded 6 plus the marker, with the bad row contributing 0, as in worked example 3.
   </details>

2. <!-- q: mcq id="4a677753" -->
   Why is a streaming replica not a backup against an accidental `DROP TABLE`?

   - [ ] Replicas are slower than primaries
   - [x] The drop streams to the replica within the second, deleting it there too
   - [ ] Replicas cannot hold dropped tables
   - [ ] Backups are only for hardware failure

   <details><summary>Answer</summary>

   Replication propagates changes faithfully, including your own mistakes. Only point-in-time copies, dumps and PITR, hold an earlier moment still.
   </details>

3. <!-- q: exact id="f54800d7" answer="200" accept="200 seconds" -->
   At 250 MB/s, how many seconds does copying a 50 GB backup take, by the floor formula?

   <details><summary>Answer</summary>

   200 seconds: $50000 / 250$, before extraction or replay, as in worked example 4.
   </details>

4. <!-- q: open id="efc3390b" -->
   Recovery fails with "recovery ended before configured recovery target was reached" although the archive looks configured. What is the likely cause and the one-statement remedy on the primary?

   <details><summary>Answer</summary>

   Model answer: the segment containing the target commit has not been archived yet, because segments archive on completion or switch. Run `SELECT pg_switch_wal()` on the primary to push it into the archive, then retry recovery, exactly the scratch detour.
   </details>

5. <!-- q: mcq id="f287d66f" -->
   Which files does a `pg_basebackup -Ft -z` produce in its target on scratch?

   - [ ] One plain SQL script
   - [x] Compressed data and WAL tar files plus a backup manifest
   - [ ] A live directory copy only
   - [ ] JSONB documents per table

   <details><summary>Answer</summary>

   `base.tar.gz`, `pg_wal.tar.gz` and `backup_manifest` on scratch, as in worked example 2.
   </details>

## Check your understanding: worked problems
<!-- bite: 6ea83e56-8959-4f0b-9454-cdb6a04011f0 -->

Fresh incidents, same methods.

1. <!-- q: exact id="b97d2b92" answer="400" accept="400 seconds" -->
   A 100 GB backup restores at 250 MB/s. What is the copy-time floor?

   <details><summary>Answer</summary>

   400 seconds by $100000 / 250$, the worked example 4 arithmetic at double size.
   </details>

2. <!-- q: exact id="8c33c328" answer="26" -->
   A restored database counts customers, dishes, orders and payments as 5, 6, 8 and 7. What is the four-table total you compare against the source?

   <details><summary>Answer</summary>

   26, by $5 + 6 = 11$, $11 + 8 = 19$, $19 + 7 = 26$, as in worked example 1.
   </details>

3. <!-- q: open id="cd565c25" -->
   Write the recovery settings (in words as four settings) that recover a base backup to just before transaction 900 and promote.

   <details><summary>Answer</summary>

   Model answer: `restore_command` pointing at the archive, `recovery_target_xid = '900'`, `recovery_target_inclusive = 'false'`, `recovery_target_action = 'promote'`, plus `recovery.signal` in the data directory, the section 3 shape with the lesson's 741 swapped for 900.
   </details>

4. <!-- q: exact id="06d42d22" answer="40" accept="40 seconds" -->
   At 250 MB/s, what does copying a 10 GB backup cost?

   <details><summary>Answer</summary>

   40 seconds by $10000 / 250$.
   </details>

## Practice: break it, then go back
<!-- bite: 73b58825-69f6-45d4-8dc0-1f3bb2919c0f -->

1. Dump the seeded database in custom format, restore into a fresh database, and prove the four counts match (5, 6, 8, 7).
2. Take a `-Ft -z -X stream` base backup of a small cluster with `archive_mode = on`; list the three files and the archive's segments.
3. Insert a marker row, take the base backup, insert a bad row, switch WAL, and recover the copy to just before the bad row's transaction (find its xid from the row's `xmin`).
4. Prove the recovered cluster: marker present, bad row absent, `pg_is_in_recovery()` false after promotion.

**Done when** your restored dump shows 26 rows across the four tables, your base backup folder lists the manifest beside both tars, and your recovered database holds the marker dish and not the bad one.

## Before moving on
<!-- bite: dcc17190-14f7-408b-bf19-aa77e96c44e2 -->

You are ready for the next note when you can, without looking:

- dump, restore, and count as the proof;
- name the three base-backup deliverables;
- recover to an exclusive transaction target and handle the unarchived-segment trap.

**Recap:** replicas copy the present, dumps transcribe a moment, and base backups plus archived WAL replay any moment the archive reaches. Scratch proved all three shapes: a 26-row round trip, a three-file compressed base backup, and a promotion stopping before transaction 741 with 7 dishes kept.

**Previous:** [[databases/engines/postgresql/07-replication-and-scaling|07 — Replication and Scaling]].

**Next:** [[databases/engines/postgresql/09-operating-it|09 — Operating It]]. Watching the server you just learned to back up: settings, slow queries, blocking, and the mistakes that take it down.

## Related
<!-- bite: 8690612d-025d-4b3a-b190-7fee4cb6bfc9 -->

- Theory counterpart: [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]].
- Replication, the copy that propagates mistakes: [[databases/engines/postgresql/07-replication-and-scaling|07 — Replication and Scaling]].
- Reference: [[databases/migrations-reference|Migrations reference]] for schema-side safety alongside data-side backups.

## About this lesson
<!-- bite: a32b0464-017b-41a8-9400-4b09a59ca914 -->

**Level:** Intermediate to advanced. Part of the PostgreSQL subject. Covers custom-format `pg_dump` and `pg_restore` round trips, compressed tar base backups with `pg_basebackup`, WAL archiving with `archive_command`, and point-in-time recovery to an exclusive transaction target with promotion. Every mechanism here was executed on scratch PostgreSQL 16.14: the dump restored counts 5, 6, 8, 7; the base backup produced `base.tar.gz` (4.0M), `pg_wal.tar.gz` (16.7K) and `backup_manifest`; and PITR replayed archived segments to stop before transaction 741, keeping the marker dish (7 dishes recovered, bad row absent, `pg_is_in_recovery()` false after promotion), including the unarchived-segment failure and its `pg_switch_wal()` remedy. Lesson commands pin `postgres:17`; the same recovery on 17 is queued in the subject's live-run list, and target-by-time behaviour is taught from the same verified mechanism.
