---
id: 16130f01-961a-4946-a113-f4fbf19eb5c1
---

# Backups and Recovery

**Backups and recovery in MySQL come in three shapes: a logical dump of statements that recreate the data, a physical copy of the data files taken hot, and a replay of the binary log chain from a base point to a chosen stop.**

## Before you start
<!-- bite: ead60a7a-a112-4a35-8e26-98cea4a62775 -->

You need:

- the seeded database from [[databases/engines/mysql/07-replication-and-scaling|07 — Replication and Scaling]], binary log understood as the shipping log;
- the theory counterpart [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]] for recovery point and recovery time as promises with prices. This lesson teaches MySQL's three recovery shapes — dump, physical copy, replay — and links back instead of repeating the theory.

**After this lesson you will be able to:**
1. take a consistent logical dump under a snapshot and restore it with counts to prove;
2. place a physical backup correctly: hot copy, prepare, copy back;
3. replay a binary log chain to a stop point just before a bad event;
4. state the unbroken-chain rule that makes any of the third shape possible.

**How to study it:** predict the restored counts before each restore step. This subject was written without a MySQL server, so dumps, restores and replays below are modelled arithmetic over the seed counts, with every tool invocation queued for the first live run.

## What backups and recovery in MySQL are
<!-- bite: 80663ed4-9489-40d9-8a41-9ad6e455dd73 -->

A replica faithfully copies mistakes too, so how do a logical dump, a physical copy and a binary-log replay each get Mama Put back to the minute before the bad delete? The dump is portable and readable at the price of a slower restore on large data. The physical copy restores by putting files back, at the price of tooling outside the server image. The replay is not a backup by itself: it extends any base backup forward through time until the stop point, which is what turns recovery from a day-granular hope into a minute-granular promise. A replica is none of the three, because it applies mistakes as faithfully as good writes.

## Think of it like this
<!-- bite: f87167de-87ee-4e27-b44a-7a625cbce67e -->

Think of the dump as Mama transcribing the notebook by hand each evening: slow, complete, readable by any successor. The physical copy is photographing every page without closing the kitchen. The binary log replay is the delivery ledger for everything written since the photograph, read aloud to a fresh notebook until the page before the disaster.

**Where the picture stops working.** A hand transcription is only as consistent as the moment the transcriber froze the shop, and a photograph of pages mid-write needs its order book — the prepare step — before the pages agree. And the ledger replay stops where you tell it to stop: one minute too far replays the disaster with great fidelity.

## Where we stopped
<!-- bite: eaccad0a-98ac-43fb-8c06-73b3188fc7f9 -->

[[databases/engines/mysql/07-replication-and-scaling|Lesson 07]] ended with replicas replaying the binary log behind by a measurable queue. That same log, kept after the fact, is the recovery instrument here. The seed counts every shape must preserve are fixed: five customers, six dishes, eight orders and seven payments.

## Terms used in this lesson
<!-- bite: c28853ec-9c34-4ee3-81df-75fe36af4899 -->

1. **Logical dump**: This is a file of statements that recreate schema and data, produced here by `mysqldump`. It is portable across server versions in a way raw files are not.
2. **Consistent snapshot**: This is the single-transaction view a dump reads under, seeing the database as of one moment while writes continue. InnoDB tables only; a mixed-engine dump has no such moment.
3. **Physical backup**: This is a hot copy of the InnoDB data files, taken while the server runs, then prepared — its redo applied — before it can serve as a restore source.
4. **Point-in-time recovery**: This is restoring a base backup and replaying the binary log chain forward to a chosen stop point, recovering the state just before an error rather than the last backup's state.
5. **Recovery point**: This is the moment the recovered data represents, the promise's near edge. The stop point chosen in worked example 3 is a recovery point decision, priced in modelled minutes.

## 1. Logical dumps: transcribe, restore, count
<!-- bite: b76ac772-26f5-4882-bbea-0d917324441c -->

The everyday logical dump of an InnoDB database runs under one consistent snapshot:

```sh
mysqldump -u root -p \
  --single-transaction \
  --routines --triggers --events \
  mama_put > mama_put_full.sql
```

`--single-transaction` opens the snapshot of section 2 so the dump reads one moment without locking tables against writers. The companion flags carry the database's routines, triggers and scheduled events, which a bare data dump silently omits. Variants worth knowing by name: table subsets for one hot table, `--no-data` for a schema-only export to version control, `--no-create-info` for data only, and piping through compression for the nightly file. Restoring is feeding the file back to a named database, creating the database first when the target is empty:

```sh
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS mama_put;"
mysql -u root -p mama_put < mama_put_full.sql
```

A parallel dump tool from the 5.7 line appears in older references under the name `mysqlpump`. This lesson does not carry it as a current recommendation: treat it as legacy spelling to confirm or retire on your version's live run, and reach for the dump command above, whose behaviour the lesson actually models.

## 2. The snapshot a dump reads
<!-- bite: 7e3fb53c-24cf-41dd-b4fd-efd4ec641ccb -->

`--single-transaction` begins a repeatable-read transaction and lets `mysqldump` read every table through that snapshot. Writes landing during the dump commit to the live tables and stay invisible to the dump, which is precisely the behaviour worked example 2 counts. Two boundaries keep the promise honest. The snapshot covers InnoDB tables; a table on another engine has no such view, and its dump moment is whatever the read moment was. And a DDL change during the dump interacts with the implicit-commit behaviour of [[databases/engines/mysql/05-transactions-and-concurrency|lesson 05]] in ways this lesson queues rather than settles: dumps during schema migrations are a choreography problem for [[databases/engines/mysql/10-from-a-backend-1|lesson 10]], not a command flag.

## 3. Physical backups: photograph, prepare, copy back
<!-- bite: 6d8c365d-4557-489f-8c48-f6a3ca3162a4 -->

For large databases a statement-by-statement restore is the slow path, and the reference's answer is a hot physical backup with Percona XtraBackup, a third-party tool matched to the server's major version — it is not inside the `mysql:8` image, and its installation is part of the queued live work. The shape is three acts: back up while the server runs, with InnoDB's redo captured alongside the pages; prepare, applying that captured redo so the files agree at one moment; and restore, with the server stopped, by copying the prepared files back and letting the server start on them. Skip the prepare act and the copied pages disagree with each other exactly as [[databases/engines/mysql/06-how-it-stores-data|lesson 06]]'s write path predicts. Filesystem snapshots from the storage layer solve the same problem one level down and are named here as the platform alternative, with their own consistency dance queued.

## 4. Point-in-time recovery: replay to a stop point
<!-- bite: 65413786-1a88-4bc0-867f-b5d72692b6ad -->

After any base — a dump restored, a physical copy put back — the binary log chain replays forward. The tool is `mysqlbinlog`, printing log events as statements to pipe into a server, bounded two ways the reference drills: by position, `--stop-position`, for stopping at an exact event boundary, and by datetime, `--start-datetime` with `--stop-datetime`, for stopping at a wall-clock minute. Worked example 3 models the datetime shape: base at ten o'clock, bad delete at 12:40, replay stopped at 12:39 in server time.

The chain rule governs everything: every binary log file from the base's moment to the stop point must still exist. Retention purges that break the chain — the administration [[databases/engines/mysql/09-operating-it|lesson 09]] and the reference's binary-log section both handle — move the earliest reachable recovery point forward to the next surviving base. A recovery promise is therefore a pair: a base backup younger than the retention horizon, and an unbroken log chain from it. Break either half and point-in-time recovery quietly becomes last-backup recovery.

## Worked example 1: the dump round trip, counted
<!-- bite: c57a83af-f76d-4792-be53-5397bd6dbca7 -->

**Formula.** A faithful round trip preserves each table's row count: restored total equals the sum of the four seeded counts, and each table matches individually.

**Knowns:** the seed holds five customers, six dishes, eight orders and seven payments.

**Want:** every restored count and the total $= ?$

## Worked example 1 continued: the dump round trip, counted
<!-- bite: 014ee6b0-2909-47da-aed1-3a6b82c6a27e -->

**Put in the values:**

- Customers: $\mathbf{5}$ before, $\mathbf{5}$ after.
- Dishes: $\mathbf{6}$ before, $\mathbf{6}$ after.
- Orders: $\mathbf{8}$ before, $\mathbf{8}$ after.
- Payments: $\mathbf{7}$ before, $\mathbf{7}$ after.
- Total: $5 + 6 + 8 + 7 = \mathbf{26}$ rows across $\mathbf{4}$ tables.

That table of eight equalities is the modelled restore contract. The script asserts the counts from the seed lists; the live version is your restore drill in the practice, where the same eight numbers must come back from a file and a fresh server or the backup does not exist in any sense that matters. Note what the dump does not carry by default: server-level accounts and grants live outside one database's dump, so a fresh server needs its users recreated — [[databases/engines/mysql/01-installing-mysql-and-connecting|lesson 01]]'s account statements reused — before the restored data can be served.

![Modelled dump round trip counts: each of the four tables restores to its seeded count, 26 rows in all.](images/my-08-round-trip.svg)

## Worked example 2: the snapshot excludes the mid-dump insert
<!-- bite: 7aaaa141-eace-43d9-a2ae-0880e238daa7 -->

**Formula.** A single-transaction dump contains the snapshot's rows, not the live table's: snapshot count plus mid-dump inserts equals the live count at dump end.

**Knowns:** when the dump's snapshot opens, orders holds 8 rows. During the dump, one new order commits on the live server.

**Want:** the live count at the end, and the dumped count $= ?$

## Worked example 2 continued: the snapshot excludes the mid-dump insert
<!-- bite: 5cf66440-7603-49f7-982f-9ae82fbfa5ec -->

**Put in the values:**

- Snapshot at dump open: $\mathbf{8}$ orders.
- Inserted during the dump: $\mathbf{1}$ order.
- Live at dump end: $8 + 1 = \mathbf{9}$ orders.
- Inside the dump file: $\mathbf{8}$ orders, the snapshot's view.

The model asserts the pair as schedule arithmetic over the seed count. On a live server the same shape is visible by inserting order nine while a slow dump runs against a large table — the textbook behaviour this lesson queues for that run. The operational reading: a dump is a photograph of a moment, honestly labelled, and the binary log chain of section 4 is how a restore walks from that moment to any later one.

![A modelled snapshot excludes the insert that lands during the dump: the file holds 8 orders while the live table holds 9.](images/my-08-snapshot.svg)

## Worked example 3: replay stops one minute before the bad delete
<!-- bite: 36b320f8-c361-48c8-acc0-529014b4950d -->

**Formula.** Point-in-time recovery replays from the base moment to the stop moment: covered minutes equal stop minute minus base minute, and the bad event stays excluded when its minute exceeds the stop minute.

**Knowns:** in the model, the base backup is taken at 10:00, minute 600 of the day. A bad delete lands at 12:40, minute 760. The replay is stopped at 12:39, minute 759, in server wall-clock time.

**Want:** covered minutes and the safety margin $= ?$

## Worked example 3 continued: replay stops one minute before the bad delete
<!-- bite: 0fcebf68-26ef-4607-89f3-c3f8df187b60 -->

**Put in the values:**

- Base minute: $\mathbf{600}$. Stop minute: $\mathbf{759}$. Bad minute: $\mathbf{760}$.
- Covered by replay: $759 - 600 = \mathbf{159}$ modelled minutes.
- Margin before the bad event: $760 - 759 = \mathbf{1}$ minute.

The recovered copy therefore holds the dishes — the deletion never replayed — while losing exactly the one workplace minute between the stop and the mistake, plus whatever legitimate work landed in that same minute and must be re-entered by hand. The script asserts the three minute values and both differences. The live cautions are queued with the tool: clock agreement between the log's timestamps and your stop choice, and whether a stop position names the event to include or the event to stop before, are first-run verifications this lesson states as questions rather than assumes.

![Modelled point-in-time recovery: a 10:00 base replayed to a 12:39 stop excludes the 12:40 bad delete.](images/my-08-pitr-window.svg)

## Worked example 4: the retention chain, as a table
<!-- bite: df09167f-bf36-4582-925e-0556433d27ce -->

**Formula.** A base backup can replay forward only while every binary log since its moment survives retention. With a modelled retention of 7 days, the chain from a day-0 base is intact through day 7 and broken by the purge that follows.

**Knowns:** base backup on day 0. Retention keeps 7 days of binary log in the model.

**Want:** the last day the day-0 base can reach, and the recovery shape after the purge $= ?$

## Worked example 4 continued: the retention chain, as a table
<!-- bite: 2c8e9a59-ca11-4ae4-b85a-4debf8048ee3 -->

**Put in the values:**

- Day 0: backup taken, chain starts $\mathbf{intact}$.
- Day 7: logs back to day 0 still retained, chain $\mathbf{intact}$ — the day-0 base can still replay a full week forward.
- After the day-7 purge passes the base moment: the oldest files vanish, and recovery from day 0 is $\mathbf{no\ longer\ possible}$; only a newer base with its own surviving chain serves.

The modelled retention is seven days throughout, asserted as the single parameter the table reads. Your server's retention setting — whose name and unit changed across 8-line releases and is queued for the live `SHOW VARIABLES` check — must be sized against the slowest full cycle: take a fresh base well inside the horizon, every time, so the chain rule never has a gap to break on.

![Modelled retention chain: a day-0 base replays cleanly through day 7 of retained logs and not past the purge.](images/my-08-retention.svg)

## Common pitfalls
<!-- bite: ef8abb17-e039-42b4-ab9b-95173d2b6fe1 -->

1. **Calling an untested dump a backup.** A backup is a restore you have performed. Until the counts of worked example 1 come back from your file on a fresh server, you own a hopeful text file.
2. **Using a replica as the recovery plan.** Replicas apply the bad delete at replication speed. Recovery points come from dumps, physical copies and log chains that stop before the event.
3. **Dumping a mixed-engine database under one snapshot flag.** The single-transaction promise covers InnoDB tables. Other engines in the same dump are read at whatever moment the scan reaches them.
4. **Purging the chain a base still needs.** Retention sized by disk appetite rather than recovery promise silently moves the reachable point forward. The chain rule outranks the disk bar.
5. **Copying physical files without preparing them.** Hot-copied pages disagree until their captured redo is applied. The prepare act is what turns a file copy into a backup.
6. **Leaving dump files world-readable.** A dump is the whole database in text, credentials-shaped secrets included. Restrict the file, rotate anything it exposes that should never have been in it, and keep real passwords in the environment, never in backup scripts committed anywhere.

## Limits: where recovery bends
<!-- bite: db9f9f38-188a-4c4a-a8dc-a77de811156a -->

- **Logical restores scale with the data.** Statement-by-statement replay of a huge dump is the slowest recovery shape here; physical copies exist for the large end, at tooling cost.
- **Stop points are clock statements.** Datetime-bounded replay trusts the servers' clocks to agree. Position-bounded replay trusts your bookkeeping. Either trust must be earned in the drill.
- **Recovery time is not in these examples.** Counted correctness is modelled; how long your dump takes to load is a live measurement against a recovery-time promise, [[databases/engines/mysql/09-operating-it|lesson 09]]'s instrumentation again.
- **Accounts live outside the dump.** A database dump restores data and schema, not the server's user table. Fresh-server recovery rehearses account creation too.

## Check your understanding
<!-- bite: 52c6a946-abd0-44ae-84a7-6ebb13e124da -->

Try each one before you open the answer.

1. <!-- q: mcq id="9c894561" -->
   What does `--single-transaction` on `mysqldump` buy an InnoDB database?

   - [ ] Faster compression
   - [x] A consistent snapshot without locking writers out for the dump's duration
   - [ ] Automatic point-in-time recovery
   - [ ] A physical file copy

   <details><summary>Answer</summary>

   The snapshot. The dump reads one moment's committed state while live writes continue invisibly to it, as in worked example 2. It is still a logical dump, restored by replaying statements.
   </details>

2. <!-- q: open id="a2fc39cb" -->
   Why is a replica not a recovery point after a bad delete at 12:40?

   <details><summary>Answer</summary>

   Model answer: the replica applies the delete from the binary log within its lag window, so by the time anyone looks, the mistake is already faithfully present on every copy. Recovery needs a base and a log chain stopped before 12:40.
   </details>

3. <!-- q: exact id="c9b5f47e" answer="26" -->
   The four seeded tables hold 5, 6, 8 and 7 rows. What total must a faithful restore reproduce?

   <details><summary>Answer</summary>

   26 rows in all, as in worked example 1, with each table matching individually.
   </details>

4. <!-- q: mcq id="5380b7e2" -->
   What is the prepare step in a physical backup for?

   - [ ] Compressing the files for storage
   - [x] Applying the captured redo so hot-copied pages agree at one moment
   - [ ] Granting restore permissions
   - [ ] Replaying the binary log to now

   <details><summary>Answer</summary>

   The pages were copied at different instants while writes flew. Applying the redo captured with the copy brings them to a single consistent moment before they can serve.
   </details>

5. <!-- q: open id="5d75caaf" -->
   A base backup is ten days old and binary log retention is seven days. What recovery points remain available, and what rule explains it?

   <details><summary>Answer</summary>

   Model answer: only recovery from a newer base, or to that base's own moment. The chain rule: replay needs every log file from the base moment forward, and the purge removed the first three days of this base's chain (worked example 4).
   </details>

## Check your understanding: worked problems
<!-- bite: 54f7d718-3a46-4d90-8fda-dcf98e726c51 -->

Fresh moments, same arithmetic as the worked examples.

1. <!-- q: exact id="0bf06a54" answer="27" -->
   One extra customer is seeded before the dump, taking customers to six. What total must the restore now reproduce?

   <details><summary>Answer</summary>

   27 rows: the original 26 with one customer added, by worked example 1's per-table sum.
   </details>

2. <!-- q: exact id="0b1c5ba0" answer="149" -->
   A base is taken at 09:00 and replay stops at 11:29, one minute before a bad event at 11:30. How many modelled minutes does replay cover?

   <details><summary>Answer</summary>

   149 minutes: 689 minus 540, by worked example 3's subtraction, with a one-minute margin before the bad event.
   </details>

3. <!-- q: open id="e5fc140e" -->
   The dump finishes while the live orders table holds 9 rows, and the dump contains 8. Explain the discrepancy in one sentence.

   <details><summary>Answer</summary>

   Model answer: the ninth order committed during the dump, after the snapshot opened, so it is live but invisible to the dump — worked example 2's arithmetic on your own server.
   </details>

4. <!-- q: open id="7f1c4c0e" -->
   Name the two halves of a point-in-time recovery promise and the failure mode when either half is missing.

   <details><summary>Answer</summary>

   Model answer: a base backup younger than the retention horizon, and an unbroken binary log chain from that base to the stop point. Without the base there is nothing to replay onto; without the chain, recovery silently degrades to the base's own moment.
   </details>

## Practice: break it, then go back
<!-- bite: ddcf0d27-e282-480f-b13b-d80f463da290 -->

1. Take a `--single-transaction` dump of the seeded database and restore it onto a fresh scratch server; verify 5, 6, 8 and 7.
2. Insert a ninth order during a deliberately slow dump of a large copy, and confirm the dump still holds the snapshot count.
3. Delete a dish on the primary, restore the base, and replay the binary log with a stop one minute before the delete; verify the dish is back and later good work is kept.
4. Purge binary logs older than your scratch base and attempt the same recovery; record exactly where the chain refuses.

**Done when** your restored counts match the seed table, your snapshot discrepancy is explained by the insert timing, and your stopped replay keeps the dish while excluding the delete.

## Before moving on
<!-- bite: 35f43225-208a-420a-8bfc-f108dc90b2a1 -->

You are ready for the next note when you can, without looking:

- recite the three recovery shapes and what each costs;
- count a round trip back to 26 rows;
- state the chain rule and the one-minute stop discipline.

**Recap:** dumps transcribe under a snapshot, physical copies photograph and prepare, and binary-log replay walks any base to a chosen minute — provided the chain survived. Every count here is modelled from the seed; the drills in the practice are where your backups become real.

**Previous:** [[databases/engines/mysql/07-replication-and-scaling|07 — Replication and Scaling]].

**Next:** [[databases/engines/mysql/09-operating-it|09 — Operating It]]. Budgets, blockers and the slow log: running this server without surprises.

## Related
<!-- bite: f5effb49-5d27-45fe-9805-36a64da3bdef -->

- Theory counterpart: [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]].
- The PostgreSQL counterpart [[databases/engines/postgresql/08-backups-and-recovery|08 — Backups and Recovery]] times its replay against a promoted cluster on scratch; compare the stop-point mechanics.
- Subject home: [[databases/engines/mysql/index|MySQL]].

## About this lesson
<!-- bite: b96df6e0-a578-43e7-bf1a-7a4af27f8a15 -->

**Level:** Intermediate. Part of the MySQL subject. Covers logical dumps under `--single-transaction` with routines, triggers and events, schema-only and data-only variants, snapshot boundaries for non-InnoDB tables and concurrent DDL, hot physical backups through preparation to copy-back with third-party tooling matched to the server line, binary-log replay bounded by position and by datetime, and the retention chain rule. Written-not-run throughout: round-trip counts (5, 6, 8, 7 totalling 26), the snapshot pair (8 dumped, 9 live) and the modelled replay minutes (600 to 759, margin 1) are asserted models from `scripts/diagrams/db_engines_mysql.py`; every dump, restore and replay invocation on the pinned `mysql:8` line is queued for the first live run. Folds section 17 of the former MySQL reference page — naming its parallel-dump tool as legacy spelling rather than a current recommendation — and the binary-log retention administration of its section 14.4.
