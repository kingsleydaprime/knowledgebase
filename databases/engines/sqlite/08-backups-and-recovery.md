---
id: 810e98af-ccdc-41b0-8058-a0b7e0192be2
---

# Backups and Recovery

**A backup in SQLite is a consistent snapshot of the whole database file, produced either by the engine's backup API, which copies page by page from a live source, or by `VACUUM INTO`, which writes a fresh compact file beside the original.**

## Before you start
<!-- bite: c3c6f1e3-c6e9-46fe-8bfc-be379b1645b9 -->

You need:

- the safe-copy discipline from [[databases/engines/sqlite/07-replication-and-scaling|07 — Replication and Scaling]], especially why a live main file alone is not a backup in WAL mode;
- the theory counterpart [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]] for durability, restore objectives and recovery points. This lesson teaches SQLite's own backup mechanisms as run round trips, and links back instead of repeating the theory.

**After this lesson you will be able to:**
1. take a backup through the backup API (application programming interface) with a progress callback, and prove the copy by row counts and `integrity_check`;
2. write a fresh compact backup file with `VACUUM INTO` and reopen it;
3. break a source deliberately and restore the deleted rows from a backup file, with counts before and after;
4. state plainly what is absent: no built-in point-in-time replay, so an older backup restores an older world and later rows stay absent.

**How to study it:** every mechanism below ends in reopening the copy and counting. A backup you have not reopened is a hope, not a backup.

## What backups in SQLite are
<!-- bite: 5eb5e79d-439f-46e6-9070-e00a1bb19e9f -->

SQLite backups are consistent file snapshots made by an API or by `VACUUM INTO`, so what does a round trip prove, and what can no backup here recover? Both include tables, indexes and the schema, because the unit copied is the file itself, not a logical dump of rows. Recovery is therefore unspectacular: put the backup file where the database belongs, open it, and verify. There is no archived log to replay and no point-in-time target to name inside the engine; the restore point is exactly the backup's moment, and gaps between backups are gaps in recoverable history. External wal-shipping tools narrow those gaps by other means ([[databases/engines/sqlite/07-replication-and-scaling|lesson 07]]'s labelled model), but they are not the engine's recovery path.

## Think of it like this
<!-- bite: aa7ed84e-2e4d-40ab-a57a-633e66fc28ab -->

Think of a backup as a photocopy of Mama's whole ledger book, photos included in reading order. The backup API is the clerk turning pages while the shop keeps trading the current page, re-checking any page that changes under the copier until the copy is consistent. `VACUUM INTO` is the scribe who rewrites the book fresh, dropping blank freelist pages in the copying. Recovery is reopening the photocopy: whatever was true at copy time is true there, and nothing after it.

**Where the picture stops working.** A photocopy cannot be edited backwards to a time between copies. If order 8 arrived after the photocopy, restoring the photocopy restores seven orders, and order 8 must be re-entered from elsewhere. The engine offers no replay tape to roll the copy forward; that absence is worked example 4.

## Where we stopped
<!-- bite: 728816c7-9233-4fe7-8d74-c6e003fe2686 -->

[[databases/engines/sqlite/07-replication-and-scaling|Lesson 07]] ended with copies measured honestly: a naive main-file copy missing 50 committed WAL rows, a truncate-checkpointed copy made whole, and a backup-API seed diverging by exactly the writes since its snapshot. This lesson turns that seed into a backup discipline: round trips with progress reporting, a compacted twin file, a deliberate break, and a restore with counts at every step.

## Terms used in this lesson
<!-- bite: a01e653e-da0f-436e-9cbd-cb46dc7f056d -->

1. **Backup API**: This is the engine's online backup facility, reached in Python as `Connection.backup(target)`. It copies a live database consistently, page by page, without stopping the source.
2. **Progress callback**: This is a function the backup API calls as it copies, receiving a status, pages remaining, and total pages. A final status of 101 with 0 remaining means done on scratch.
3. **VACUUM INTO**: This is a statement that writes a compact copy of the whole database to a new file path, leaving the original untouched. Unlike `VACUUM`, it does not replace the live file.
4. **integrity_check**: This is `PRAGMA integrity_check`, which verifies the file's B-trees and cross-references and answers `ok` on a sound file. It is the reopening proof every copy here receives.
5. **Restore point**: This is the moment a backup captures. Recovery returns to that moment exactly; rows committed after it are absent from the restored file.

## 1. The backup API round trip, with progress
<!-- bite: 858fc168-873e-4cdd-982d-975a9bc0c026 -->

```python
calls = []
def prog(status, remaining, total):
    calls.append((status, remaining, total))
    return 0
src.backup(dst, pages=1, progress=prog)
```

Here `pages=1` copies one page per step, so the callback reports often; `pages=-1` (the default) copies until done. On scratch over the canonical five-table database, the final callback was `(101, 0, 9)`: status 101 (done), 0 pages remaining, 9 pages total. The destination then counted customers 5, dishes 6, dish_tags 10, orders 8 and payments 7, matching the source, and `PRAGMA integrity_check` answered `ok` on the copy. In the `sqlite3` shell, the dot-command `.backup` performs the same engine backup (labelled shell-only: the authoring machine had no shell, and the Python API run above is the measured equivalent).

Two properties deserve emphasis. The source stays live throughout; the API re-reads pages that change during the copy until the snapshot is consistent. And the destination is a whole database file from the first page, schema included, so recovery needs no import step: open it and count.

## 2. VACUUM INTO: the compact twin
<!-- bite: f5f3ed52-393e-4ee7-b352-e9d01a840ef6 -->

```sql
VACUUM INTO 'vacuuminto.db';
```

Scratch wrote the canonical database this way without touching the original: the new file counted 8 orders on reopening, answered `ok` to `integrity_check`, and measured 9 pages times 4096 bytes, 36864 bytes, of compact file. Where the backup API mirrors the source page for page, `VACUUM INTO` rewrites it the way `VACUUM` rewrites live files ([[databases/engines/sqlite/06-how-it-stores-data|lesson 06]]): freelist space excluded, pages repacked. Either is a legitimate backup; `VACUUM INTO` additionally hands you a defragmented copy to archive or ship.

## 3. Break it, then restore it
<!-- bite: 8c1fee00-612e-4dce-91f3-d5e474681f0c -->

Scratch broke the source on purpose: delete order 8's payment, then order 8 itself (the foreign key from [[databases/engines/sqlite/02-modelling-the-data|lesson 02]] insists on that order), and the source orders count fell to 7. The backup file from section 1 still counted 8, and reopening it as the database brings order 8 back with its payment.

A second backup taken after the deletion counted 7 orders and 6 payments on scratch, which is the general rule made countable: each backup is the world of its moment, and restoring an older one restores the older world whole, deletions and all. There is no engine setting to replay just the minutes after it; point-in-time recovery in the PostgreSQL subject's sense does not exist here, and any narrower-window recovery is an external wal-shipping arrangement ([[databases/engines/sqlite/07-replication-and-scaling|lesson 07]], labelled model) or a fresh backup taken more often. The shell's `.restore` dot-command swaps a backup file in the same spirit (labelled, not run here); whichever spelling you use, the proof step is identical: reopen, count, `integrity_check`.

## Worked example 1: the backup API round trip, counted
<!-- bite: bb6263ac-55c1-41ec-84cf-af8fb7f5e1ab -->

**Formula.** A backup is proven by equality of counts and a clean integrity answer: source counts $=$ restored counts, and `integrity_check` $=$ `ok`.

**Knowns:** the canonical database (5 customers, 6 dishes, 10 tag rows, 8 orders, 7 payments) backed up with `pages=1` progress reporting.

**Want:** the final progress triple and the restored counts $= ?$

## Worked example 1 continued: the backup API round trip, counted
<!-- bite: e9fb6a17-b5ec-400b-8a4d-d7150b03ebf1 -->

**Put in the values:** scratch's final callback was $\mathbf{(101, 0, 9)}$: done, 0 of 9 pages remaining. Restored counts were customers $\mathbf{5}$, dishes $\mathbf{6}$, dish_tags $\mathbf{10}$, orders $\mathbf{8}$, payments $\mathbf{7}$, and `integrity_check` answered $\mathbf{ok}$.

Total restored rows: $5 + 6 + 10 + 8 + 7 = 32$, the [[databases/engines/sqlite/02-modelling-the-data|lesson 02]] seed size. The equality is the proof: a backup that reopens light is detected here, at backup time, instead of at disaster time.

![Source and restored row counts side by side for all five tables after a backup API round trip.](images/sq-08-backup-roundtrip.svg)

## Worked example 2: VACUUM INTO writes a compact twin
<!-- bite: e549aff6-8ad2-4437-8110-bf789869b990 -->

**Formula.** `VACUUM INTO` writes live pages only to a new file: $\text{bytes} = \text{pages} \times 4096$ for the compacted copy, original untouched.

**Knowns:** the canonical database, copied with `VACUUM INTO 'vacuuminto.db'`.

**Want:** the restored order count, the integrity answer, and the copy's size $= ?$

## Worked example 2 continued: VACUUM INTO writes a compact twin
<!-- bite: 48f10580-705a-4df7-8558-d23f27376da1 -->

**Put in the values:** the twin counted $\mathbf{8}$ orders on reopening, `integrity_check` answered $\mathbf{ok}$, and `page_count` read 9, so the file measured $9 \times 4096 = \mathbf{36864}$ bytes on scratch.

Same 32 rows as worked example 1, written as a fresh compact file instead of a page-for-page mirror. Choose by intent: mirror for a faithful twin, `VACUUM INTO` when the archive should also shed freelist bloat.

![A VACUUM INTO copy verified by its order count, its integrity answer, and its page-count size.](images/sq-08-vacuum-into.svg)

## Worked example 3: delete order 8, restore it from the backup
<!-- bite: 5906b0cd-b340-436d-ad72-34e9003ab9cb -->

**Formula.** Restoring a backup file returns its snapshot counts, whatever the source did afterwards: $\text{restored} = \text{backup at its moment} = 8$ orders.

**Knowns:** a backup file counting 8 orders exists. On the source, order 8's payment is deleted, then order 8, leaving 7 orders.

**Want:** source and backup counts at the break, and the restored count $= ?$

## Worked example 3 continued: delete order 8, restore it from the backup
<!-- bite: 066415fb-be37-42f6-8a08-843de9cd6868 -->

**Put in the values:** after the two deletes the source counted $\mathbf{7}$ orders; the backup file still counted $\mathbf{8}$. Restoring means using the backup file as the database, at which point the count is $\mathbf{8}$ again and order 8 exists with its payment.

The foreign key shaped the break itself: deleting order 8 while its payment lived was refused, so the payment went first, exactly as a careful operator would. Recovery needed no replay, no log and no merge: the snapshot was the recovery.

![Orders counted in the backup file, in the broken source, and again after restoring from the backup.](images/sq-08-restore-rows.svg)

## Worked example 4: the older backup restores an older world
<!-- bite: 503e114e-49e4-42c8-be57-543933888a49 -->

**Formula.** Absence after restore $=$ writes after the backup: $\text{missing} = \text{current} - \text{at backup}$, and a post-deletion backup captures the deletion, here one payment fewer.

**Knowns:** backup A was taken when orders numbered 8 and payments 7. The source then lost order 8 and its payment (worked example 3), dropping to 7 orders and 6 payments, and a fresh backup B was taken.

**Want:** what each backup restores, and the window arithmetic $= ?$

## Worked example 4 continued: the older backup restores an older world
<!-- bite: 6fddea1f-6be9-40e2-9939-dd060b866b42 -->

**Put in the values:** backup A restores $\mathbf{8}$ orders and $\mathbf{7}$ payments; backup B, taken after the deletion, counts $\mathbf{7}$ orders and $\mathbf{6}$ payments on scratch, payments $7 - 1 = 6$ because the deleted payment is gone from that world too.

The window between backups is unrecoverable from either file alone: $8 - 7 = \mathbf{1}$ order of history exists in backup A but not B, and in neither is there a dial to restore "everything except the deletion". SQLite has no built-in point-in-time replay to turn. Narrower windows mean more frequent backups, or an external wal-shipping tool of the [[databases/engines/sqlite/07-replication-and-scaling|lesson 07]] kind, whose behaviour was modelled there and queued here, never run.

![Two backups restoring two different worlds, with the later order absent from the older copy and the deletion present in the newer.](images/sq-08-restore-window.svg)

## Common pitfalls
<!-- bite: a8a2dc85-594d-488d-897c-7259a244747a -->

1. **Backing up by copying the live main file in WAL mode.** That is [[databases/engines/sqlite/07-replication-and-scaling|lesson 07]]'s measured loss (50 of 150 commits missing). Use the backup API, `VACUUM INTO`, or checkpoint-then-copy.
2. **Never reopening the backup.** Every copy in this lesson was proven by counts plus `integrity_check`. An unopened backup is a hope.
3. **Expecting point-in-time recovery.** There is no replay dial. An older backup returns the older world whole, later writes absent (worked example 4).
4. **Deleting a parent row around its foreign keys.** Order 8 could not go before its payment; the schema refused, on the backup source exactly as on the live one.
5. **Reading progress output as decoration.** The final callback (101, 0, 9) is a completion proof with a page total; a backup loop that never sees remaining 0 has not finished.
6. **Confusing `VACUUM INTO` with replacing the live file.** It writes a twin beside the original. The live `VACUUM` swap is [[databases/engines/sqlite/06-how-it-stores-data|lesson 06]]'s rewrite, with exclusive-access consequences.

## Limits: where recovery bends
<!-- bite: 6de09543-5ad7-49d0-b13a-6734cae9f570 -->

- **Recovery points are backup moments only.** Between two backups, history is whichever copy you restore; there is no finer dial inside the engine.
- **A damaged backup file is a damaged restore.** The counts-plus-integrity proof at backup time is the only defence run here; off-machine copies are an operations habit ([[databases/engines/sqlite/09-operating-it|lesson 09]]), not an engine feature.
- **Restore is a file swap, not a merge.** Restoring backup A over a live source discards the source's later commits wholesale. The sawtooth of [[databases/engines/sqlite/07-replication-and-scaling|lesson 07]] is the price list.
- **Shell spellings are labelled, not run.** `.backup` and `.restore` were not executed on the authoring machine (no shell installed); the Python backup API and `VACUUM INTO` runs above are the measured equivalents.

## Check your understanding
<!-- bite: eeeb47c7-43fd-44a6-9259-435d92c9bb16 -->

Try each one before you open the answer.

1. <!-- q: exact id="4e002731" answer="36864" accept="36,864" -->
   A `VACUUM INTO` copy measures 9 pages of 4096 bytes. How many bytes is the file?

   <details><summary>Answer</summary>

   36864, by $9 \times 4096$, as in worked example 2.
   </details>

2. <!-- q: mcq id="8704c8f6" -->
   The backup API progress callback ends at `(101, 0, 9)`. What does that certify?

   - [ ] Three pages failed to copy
   - [x] The copy is done: status 101, 0 of 9 pages remaining
   - [ ] Nine backups were taken
   - [ ] The source was locked for 101 seconds

   <details><summary>Answer</summary>

   Completion. Remaining 0 is the done condition, and 9 is the page total copied from the canonical database on scratch.
   </details>

3. <!-- q: open id="7ae86da7" -->
   You restore yesterday's backup over today's database. What happens to today's last 40 orders, and why is there no setting to save just them?

   <details><summary>Answer</summary>

   Model answer: they are absent in the restored file. A backup is a whole-file snapshot of its moment, and SQLite has no built-in point-in-time replay to roll it forward; only newer backups (or an external wal shipper) carry those rows.
   </details>

4. <!-- q: exact id="c2f8b019" answer="8" -->
   The source lost order 8 and counts 7 orders. The backup file from before the deletion counts how many?

   <details><summary>Answer</summary>

   8. Restoring replaces the file with the snapshot world, order 8 and its payment included, as in worked example 3.
   </details>

5. <!-- q: open id="e89977ec" -->
   Why must the payment row be deleted before order 8 in the break-it exercise?

   <details><summary>Answer</summary>

   Model answer: `payments.order_id` references `orders(id)` with foreign keys on, so deleting the order while its payment lives is refused. Deleting the payment first satisfies the schema, then the order.
   </details>

## Check your understanding: worked problems
<!-- bite: 63cbe0a0-c39f-4b6a-9b3f-06fafb5d28cd -->

Fresh snapshots, same methods.

1. <!-- q: exact id="238b8a09" answer="32" -->
   A restored backup counts customers 5, dishes 6, tags 10, orders 8 and payments 7. How many rows is that in all, as in worked example 1?

   <details><summary>Answer</summary>

   32, by $5 + 6 + 10 + 8 + 7$.
   </details>

2. <!-- q: open id="8ba5d752" -->
   Name the two proofs you run on a freshly opened backup file before trusting it, with their scratch answers for the canonical copy.

   <details><summary>Answer</summary>

   Model answer: row counts per table (5, 6, 10, 8, 7 for the canonical seed) and `PRAGMA integrity_check` answering `ok`. Both were run on scratch for the backup-API and `VACUUM INTO` copies.
   </details>

3. <!-- q: exact id="a8f3caeb" answer="6" -->
   A database had 7 payments. One payment and its order are deleted, then a fresh backup is taken. How many payments does the new backup count?

   <details><summary>Answer</summary>

   6, by $7 - 1$, exactly the post-deletion backup count on scratch.
   </details>

4. <!-- q: open id="020cc40d" -->
   A colleague asks for recovery "to five minutes before the bad deploy" using only engine backups. Give the honest answer in one sentence.

   <details><summary>Answer</summary>

   Model answer: unavailable from engine backups alone, because SQLite has no built-in point-in-time replay; you restore the nearest backup snapshot whole, or narrow the window with more frequent backups or an external wal shipper.
   </details>

## Practice: break it, then go back
<!-- bite: 89f436fe-102e-49fa-ac8b-6140468f36fe -->

1. Back up the canonical database with the API, `pages=1`, recording the final progress triple; reopen the copy, count all five tables, and run `integrity_check`.
2. Repeat with `VACUUM INTO`; confirm 8 orders, `ok`, and the page-count size.
3. Delete order 8's payment then order 8 on the source; confirm 7, then restore by using the backup file and confirm 8.
4. Take a fresh backup after the deletion and confirm it counts 7 orders and 6 payments: two backups, two worlds.

**Done when** both round trips verify by counts and integrity, the break and restore move the order count 8 to 7 to 8, and your newest backup honestly contains the deletion.

## Before moving on
<!-- bite: 5c1d4d2b-1214-4d5a-b758-62762a860fed -->

You are ready for the next note when you can, without looking:

- run and prove an API backup and a `VACUUM INTO` copy in counts and bytes;
- restore by file swap and say precisely which writes that discards;
- state the point-in-time absence without reaching for another engine's vocabulary.

**Recap:** backups here are whole-file snapshots: the API copied the canonical database through a progress callback ending `(101, 0, 9)` and restored all 32 rows with integrity `ok`; `VACUUM INTO` wrote a compact 36864-byte twin; deleting order 8 dropped the source to 7 while the backup kept 8, ready to swap back. An older backup restores an older world with later rows absent, because the engine has no point-in-time replay. Shell `.backup`/`.restore` spellings are labelled equivalents; the Python runs are the measured ones.

**Previous:** [[databases/engines/sqlite/07-replication-and-scaling|07 — Replication and Scaling]].

**Next:** [[databases/engines/sqlite/09-operating-it|09 — Operating It]]. The pragma ledger, busy timeouts, `ANALYZE` statistics, and functions that exist only on one connection.

## Related
<!-- bite: 6d061258-c657-42a2-8258-8bc3b7eb170b -->

- Theory counterpart: [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]].
- Seeding copies: [[databases/engines/sqlite/07-replication-and-scaling|07 — Replication and Scaling]].

## About this lesson
<!-- bite: a5f9ea9b-ca7d-4558-98e4-2bb970f3531f -->

**Level:** Intermediate to advanced. Part of the SQLite subject. Covers the backup API with progress callbacks, `VACUUM INTO` compact copies, reopen-and-verify discipline with row counts and `integrity_check`, deliberate breakage and file-swap restoration, and the absence of built-in point-in-time replay. Every mechanism was run on scratch library 3.51.2 through Python: the `(101, 0, 9)` final progress triple, restored counts of 5, 6, 10, 8 and 7, the 36864-byte `VACUUM INTO` twin with integrity `ok`, the 8-to-7-to-8 delete-and-restore counts, and the post-deletion backup counting 7 orders and 6 payments. Shell `.backup` and `.restore` forms are taught as labelled equivalents because the `sqlite3` shell was absent on the authoring machine; external wal-shipping recovery tools remain queued for live runs, as in [[databases/engines/sqlite/07-replication-and-scaling|lesson 07]].
