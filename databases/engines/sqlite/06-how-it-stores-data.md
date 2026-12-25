---
id: 7d585e22-da27-4118-b564-4a1cf35f07bd
---

# How It Stores Data

**Storage in SQLite is a single file divided into fixed-size pages, each page a B-tree node or the schema root, with crash safety bought by sidecar files: a rollback journal that copies original pages during a write in delete mode, or a write-ahead log (WAL) that receives new pages first in WAL mode.**

## Before you start
<!-- bite: f482c9cc-f350-4e73-9a3d-a30dcede2df2 -->

You need:

- the seeded tables and locked transactions from [[databases/engines/sqlite/05-transactions-and-concurrency|05 — Transactions and Concurrency]];
- the theory counterparts: [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]] for pages and B-trees, and [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]] for journals and checkpoints. This lesson teaches SQLite's page file, rollback journal and WAL mode as measured files, and links back instead of repeating the theory.

**After this lesson you will be able to:**
1. prove a file's size from `PRAGMA page_count` times `PRAGMA page_size`, and read the 16-byte file header;
2. describe the rollback journal's job while a write transaction is open;
3. follow committed rows from the wal sidecar into the main file across PASSIVE and TRUNCATE checkpoints, in bytes;
4. explain freelist pages after deletes and what `VACUUM` (the command that rewrites the whole file) does and does not promise.

**How to study it:** keep a file manager or `ls -l` habit beside the connection: at each step, predict the main file's size and whether sidecar files exist, then look.

## What storage in SQLite is
<!-- bite: 1854a672-7c20-48b2-992e-313e2f6da95c -->

A SQLite database is one file of 4096-byte pages plus sidecar files that come and go, so where do committed rows live before a checkpoint, and why does deleting rows not shrink anything? Page 1 of the file holds the header (100 bytes, starting with the 16-byte signature `SQLite format 3`) and the root of the `sqlite_schema` table, so the file describes itself. Deleted space does not leave the file; it joins a freelist of reusable pages inside it. Only `VACUUM` rewrites the file smaller, and only a checkpoint moves WAL frames into the main file.

## Think of it like this
<!-- bite: 47487fbd-09af-44d6-9b85-d3abb8e31885 -->

Think of the database file as Mama's big ledger book: fixed-size pages, an index of tables written on page 1. In rollback mode, before smudging a page the cook photocopies it into a side folder (the journal); if the power fails mid-write, the photocopies restore the page. In WAL mode, new entries are written on loose sheets clipped in front of the book (the wal), and a checkpoint is the clerk copying those sheets into the book and clearing the clip.

**Where the picture stops working.** Loose sheets are also read by every reader between checkpoints, and the main book alone is then an outdated copy, which [[databases/engines/sqlite/07-replication-and-scaling|lesson 07]] exploits with a too-clever file copy. And the photocopied or clipped pages are not copies of data in the abstract: they are whole 4096-byte pages, copied by the page, which is why sizes below come in exact page multiples.

## Where we stopped
<!-- bite: 901e5bfe-1734-4190-beea-b47dc6efbea7 -->

[[databases/engines/sqlite/05-transactions-and-concurrency|Lesson 05]] ended with two connections refusing and reading exactly as predicted, a journal file appearing during an open write and vanishing at commit, and WAL snapshots holding steady. This lesson opens the file itself: a 20,000-row table is measured, thinned, and vacuumed, and a fresh WAL file is watched frame by frame through checkpoints.

## Terms used in this lesson
<!-- bite: f6e9434f-e216-4a68-9ed9-d74057847320 -->

1. **Page**: This is one fixed-size slice of the file, 4096 bytes on scratch (`PRAGMA page_size`). Pages are B-tree interiors, leaves, overflow, the schema root, or freelist pages.
2. **Freelist page**: This is a page whose rows were deleted and which the engine keeps inside the file for reuse. `PRAGMA freelist_count` counts them; the file does not shrink while they exist.
3. **Rollback journal**: This is the sidecar file (database name plus `-journal`) written in delete mode before pages change. Its original page images let an interrupted transaction roll back; it is deleted at commit.
4. **WAL mode**: This is the journal mode set by `PRAGMA journal_mode = WAL`, where commits append frames to the `-wal` sidecar and readers read main file plus wal together. The `-shm` sidecar holds shared-memory index state between connections on one machine.
5. **Checkpoint**: This is the operation that copies wal frames into the main file. `PRAGMA wal_checkpoint(PASSIVE)` copies what it can without waiting; `TRUNCATE` after copying resets the wal file to zero bytes. FULL and RESTART modes exist between them and are named here, not run.
6. **VACUUM**: This is the command that rewrites the entire database into a new, compact file and swaps it in, dropping freelist space. It needs exclusive access for the duration and does not run inside a transaction.

## 1. Pages first: measure the file
<!-- bite: 642c5f42-4afd-4c02-b7bc-8d7438167ed3 -->

Create a bulk table of 20,000 rows with about 100 bytes of payload each, in the default delete journal mode:

```sql
CREATE TABLE bulk(id INTEGER PRIMARY KEY, payload TEXT NOT NULL);
```

Scratch measured the file after the inserts: `PRAGMA page_count` read 596, `page_size` read 4096, and the file on disk was $596 \times 4096 = 2441216$ bytes, exactly page count times page size. The first 16 bytes read back as `SQLite format 3` followed by a zero byte, and `sqlite_schema` showed this table rooted at page 2, page 1 being the schema table's own root. In rollback mode with no wal outstanding, that equality, file bytes $=$ pages $\times$ page size, is a checkable invariant, and every size in this lesson is stated against it.

## 2. The rollback journal: photocopies before smudging
<!-- bite: 1fd2b53c-b11b-4437-96bd-65f89ea8f09b -->

[[databases/engines/sqlite/05-transactions-and-concurrency|Lesson 05]] already caught this sidecar in the act: during an open `BEGIN IMMEDIATE` write on a one-page pot, the `-journal` file existed at 4616 bytes (page images plus journal header), and it was gone the moment the transaction committed. The mechanism is the mirror of WAL: in delete mode the engine writes original pages to the journal before overwriting them, so a crash mid-commit can restore the last committed state; at commit it syncs the main file and deletes the journal.

Two consequences follow from the photocopy design. First, a writer in rollback mode rewrites pages in place, which is why its commit needed EXCLUSIVE and could be stalled by a reader ([[databases/engines/sqlite/05-transactions-and-concurrency|lesson 05]]). Second, durability is bought with an extra file write per changed page before the main write: correct, and exactly the cost WAL mode trades away.

## 3. WAL: loose sheets first, checkpoint later
<!-- bite: 0ac10db0-e4e9-492b-b7eb-a02603de4cb1 -->

Switch a fresh file with `PRAGMA journal_mode = WAL;`. On scratch, just switching left the main file at 4096 bytes with no wal file yet. Inserting 100 small rows (autocommit, one transaction each) grew the wal sidecar to 432632 bytes while the main file stayed 4096, even though `PRAGMA page_count` already logically read 4 pages: the count includes wal-resident pages the main file does not hold yet. Every reader meanwhile reads main-plus-wal, so the rows are committed and visible ([[databases/engines/sqlite/05-transactions-and-concurrency|lesson 05]]'s snapshot), they just do not live in the main file.

A PASSIVE checkpoint copied frames across without truncating: it returned `(0, 105, 105)` on scratch, the wal stayed 432632 bytes, and the main file grew to 16384 bytes (4 pages). After 100 more inserts, a TRUNCATE checkpoint returned `(0, 0, 0)`, the wal file became 0 bytes, and the main file held 20480 bytes (5 pages) with all 200 rows inside it. The three numbers in a checkpoint reply are busy flag, log frames, and frames checkpointed; learning them only as far as "nonzero before, zero after a truncate" is enough for this subject.

## 4. Freelist pages and VACUUM
<!-- bite: 13badc44-f54d-4701-8fab-822391ddc456 -->

Deleting rows in rollback mode frees pages into the file's freelist, it does not shorten the file. Scratch deleted 15,000 of the 20,000 bulk rows: live rows fell to 5000, `page_count` stayed 596, and `freelist_count` read 446, leaving $596 - 446 = 150$ used pages inside an unchanged 2,441,216-byte file. Those freelist pages are available for the next inserts, which is why churn-heavy databases hold a steady size without shrinking.

`VACUUM` is the rewrite: scratch re-ran it on the thinned table and the file came back at 149 pages and 610304 bytes, freelist 0, a factor of $596 / 149 = 4.0$ smaller. It copies live data into a fresh file page by page and swaps it in, so it needs the database to itself while it runs and temporarily needs room for the new file. The alternative `PRAGMA auto_vacuum` mode reclaims freelist pages incrementally at commit time instead, at a small steady cost; scratch connections read it off (0). This subject reaches for `VACUUM` explicitly, as [[databases/engines/sqlite/08-backups-and-recovery|lesson 08]] also does with `VACUUM INTO`.

## Worked example 1: twenty thousand rows, measured in pages
<!-- bite: b1f5a80e-fb87-4241-947d-9b4c9df90f5f -->

**Formula.** File bytes $=$ page count $\times$ page size when no wal frames are outstanding: $\text{bytes} = \text{page\_count} \times \text{page\_size}$.

**Knowns:** 20,000 bulk rows in delete mode. Scratch read `page_count` 596 and `page_size` 4096, and `sqlite_schema` rooted `bulk` at page 2.

**Want:** the expected file size $= ?$

## Worked example 1 continued: twenty thousand rows, measured in pages
<!-- bite: c0a09769-e341-450f-93cc-d5a3cb422a25 -->

**Put in the values:** $596 \times 4096 = \mathbf{2441216}$ bytes, and the file on disk measured exactly that on scratch. The 16-byte signature read `SQLite format 3` plus a zero byte, and page 1 rooted the schema table itself, which is how the file describes its own contents before any table page is read.

![One file laid out as a 100-byte header followed by 4096-byte pages, with schema, table and freelist pages marked.](images/sq-06-page-layout.svg)

## Worked example 2: deleting 15,000 rows frees pages, not bytes
<!-- bite: a3c23016-46b1-45f0-9da6-b921152c846e -->

**Formula.** Deletes move pages to the freelist: $\text{used} = \text{page\_count} - \text{freelist\_count}$, with page count and file size unchanged in rollback mode.

**Knowns:** the 596-page bulk file. Delete every row with id over 5000, keeping 5000 live rows.

**Want:** live rows, page count, freelist count and used pages $= ?$

## Worked example 2 continued: deleting 15,000 rows frees pages, not bytes
<!-- bite: a6d857f7-848d-4acf-a1c7-d0fbff969c9c -->

**Put in the values:** live rows $\mathbf{5000}$; page count still $\mathbf{596}$; freelist $\mathbf{446}$; used pages $596 - 446 = \mathbf{150}$. The file stayed 2,441,216 bytes on scratch.

The 150 used pages are not 149: page 1 (the schema root) is among the used pages the vacuumed file later accounts differently, which is why the next example's rewrite lands at 149 rather than exactly the used count. The lesson is the direction, verified by measurement: delete redistributes pages inside the file; it never shortens it.

![Used, freelist and total pages after the delete: 150 in use, 446 free, 596 in the unchanged file.](images/sq-06-freelist.svg)

## Worked example 3: VACUUM rewrites the file four times smaller
<!-- bite: 5a4c4fbb-3a5a-4810-ba1f-019feb75a294 -->

**Formula.** `VACUUM` rebuilds a compact file from live pages only: $\text{shrink factor} = \text{pages before} / \text{pages after}$.

**Knowns:** 5000 live rows in a 596-page file with 446 freelist pages, from worked example 2.

**Want:** pages and bytes after `VACUUM`, and the shrink factor $= ?$

## Worked example 3 continued: VACUUM rewrites the file four times smaller
<!-- bite: 2a3108ce-7741-4ecd-825d-1db568691310 -->

**Put in the values:** after `VACUUM` on scratch, page count read $\mathbf{149}$ and the file measured $149 \times 4096 = \mathbf{610304}$ bytes, with freelist back to $\mathbf{0}$. The shrink factor is $596 / 149 = \mathbf{4.0}$: the thinned table needed one page in four.

`VACUUM` is a rewrite, not a trim: it builds a new file and swaps it in, needs exclusive access meanwhile, and refuses to run inside a transaction. On a churn-heavy live file that is a planned operation, which is why [[databases/engines/sqlite/08-backups-and-recovery|lesson 08]]'s `VACUUM INTO` (write the compact copy beside the original) is often the safer spelling.

![File pages for the same 5000 live rows: 596 before VACUUM and 149 after the rewrite.](images/sq-06-vacuum-shrink.svg)

## Worked example 4: the checkpoint sequence, in bytes
<!-- bite: eb705539-881a-45da-bda3-b06ab3d66288 -->

**Formula.** Committed WAL rows live in the wal until checkpointed: $\text{main bytes}$ grows only at checkpoints, while $\text{page\_count}$ already counts wal-resident pages.

**Knowns:** a fresh WAL file. Insert 100 rows (autocommit), PASSIVE checkpoint, insert 100 more, TRUNCATE checkpoint.

**Want:** main and wal sizes at each stage, and the final row count location $= ?$

## Worked example 4 continued: the checkpoint sequence, in bytes
<!-- bite: 69adb81c-453a-4ea4-98cc-73b9daf2feb7 -->

**Put in the values:**

- After 100 inserts: main $\mathbf{4096}$ bytes, wal $\mathbf{432632}$ bytes, logical `page_count` already $\mathbf{4}$.
- After `wal_checkpoint(PASSIVE)`: reply `(0, 105, 105)`, main $\mathbf{16384}$ bytes, wal still $432632$ bytes (copied, not truncated).
- After 100 more inserts and `wal_checkpoint(TRUNCATE)`: reply `(0, 0, 0)`, wal $\mathbf{0}$ bytes, main $\mathbf{20480}$ bytes (5 pages), all $\mathbf{200}$ rows in the main file.

The wal is not a cache to flush at leisure: it is part of the database until checkpointed, and copying the main file alone mid-sequence loses the uncheckpointed commits. [[databases/engines/sqlite/07-replication-and-scaling|Lesson 07]] turns exactly that trap into the safe-copying rules.

![Committed rows travel from the wal sidecar into the main file at checkpoints, ending with a zero-byte wal.](images/sq-06-wal-checkpoint.svg)

## Common pitfalls
<!-- bite: a951d19e-7c5f-426a-aa7d-d67d09221f26 -->

1. **Expecting deletes to shrink the file.** They free pages into the freelist inside the file. Scratch kept 596 pages and 2,441,216 bytes after deleting three quarters of the rows.
2. **Copying only the main file in WAL mode.** Uncheckpointed commits live in the `-wal` sidecar. [[databases/engines/sqlite/07-replication-and-scaling|Lesson 07]] measures the loss.
3. **Reading `page_count` as main-file pages during WAL.** It counts logical pages including wal-resident ones: 4 counted while the main file held one page.
4. **Running `VACUUM` casually on a live file.** It rewrites the whole database, needs exclusive access, and cannot run inside a transaction. Plan it, or use `VACUUM INTO` ([[databases/engines/sqlite/08-backups-and-recovery|lesson 08]]).
5. **Treating the journal file as stray debris.** In rollback mode the `-journal` sidecar is the crash-recovery copy; deleting it mid-write by hand destroys the undo path.
6. **Forgetting the `-shm` sidecar exists for a reason.** In WAL mode it holds inter-connection state on one machine; backups and copies must respect the wal family, never cherry-pick the main file alone.

## Limits: where storage choices bend
<!-- bite: 84d2897c-4784-4ad0-b781-7a808b2311bb -->

- **Page size is a file-creation choice here.** Scratch files read 4096; changing it means rebuilding the file (`VACUUM` into a file created at the new size), not flipping a live switch.
- **Freelist space is reused, not returned.** Steady-state file size reflects your high-water mark until a `VACUUM` rewrite; monitoring should read `freelist_count`, which [[databases/engines/sqlite/09-operating-it|lesson 09]] teaches.
- **PASSIVE checkpoints do not truncate.** The wal keeps its frames until a later checkpoint can reset it, so wal size reflects reader lifetimes as much as write volume.
- **FULL and RESTART checkpoint modes are named, not run.** This lesson measured PASSIVE and TRUNCATE on scratch; the waiting modes' behaviour under live readers is queued for live confirmation.

## Check your understanding
<!-- bite: 01405e3c-4bca-4545-9355-99a6f2c0f115 -->

Try each one before you open the answer.

1. <!-- q: exact id="8e31aa1c" answer="2441216" accept="2,441,216" -->
   A rollback-mode file reads `page_count` 596 at `page_size` 4096 with no wal outstanding. How many bytes should it occupy?

   <details><summary>Answer</summary>

   2441216, by $596 \times 4096$, as in worked example 1.
   </details>

2. <!-- q: mcq id="077cb76a" -->
   You delete 15,000 of 20,000 rows in delete mode. What happens to the file size on scratch?

   - [x] Nothing: page count stayed 596, with 446 pages on the freelist
   - [ ] It falls by three quarters at once
   - [ ] It grows by the journal size and stays there
   - [ ] It errors until you run VACUUM

   <details><summary>Answer</summary>

   Nothing. Deletes move pages to the freelist inside the file; only a `VACUUM` rewrite (596 to 149 pages on scratch) shrinks it.
   </details>

3. <!-- q: open id="9e6fe204" -->
   Why is copying the main file alone unsafe in WAL mode even after commits succeed?

   <details><summary>Answer</summary>

   Model answer: committed rows may still live only in the `-wal` sidecar. Scratch showed the main file at 4096 bytes holding none of 100 committed rows while the wal held 432632 bytes; the copy must checkpoint first ([[databases/engines/sqlite/07-replication-and-scaling|lesson 07]] measures the loss).
   </details>

4. <!-- q: exact id="bf91834c" answer="150" -->
   `page_count` reads 596 and `freelist_count` reads 446. How many pages are in use?

   <details><summary>Answer</summary>

   150, by $596 - 446$, the worked example 2 arithmetic.
   </details>

5. <!-- q: open id="340e598f" -->
   What does the rollback journal contain, and when is it deleted?

   <details><summary>Answer</summary>

   Model answer: original page images copied before being overwritten, so an interrupted transaction can roll back. It is deleted at commit ([[databases/engines/sqlite/05-transactions-and-concurrency|lesson 05]] watched it vanish), in delete journal mode.
   </details>

## Check your understanding: worked problems
<!-- bite: 27e5770e-e3cc-4edc-8b56-b6507c9834cf -->

Fresh files, same methods.

1. <!-- q: exact id="6c79ba22" answer="4" -->
   A file goes from 596 pages to 149 after `VACUUM`. What is the shrink factor, as on scratch?

   <details><summary>Answer</summary>

   4, by $596 / 149 = 4.0$: one page in four survived carrying the same 5000 live rows.
   </details>

2. <!-- q: exact id="1c85a04c" answer="105" -->
   A PASSIVE checkpoint on scratch returned `(0, 105, 105)`. How many wal frames were checkpointed into the main file?

   <details><summary>Answer</summary>

   105 frames (the third number, matching the second here), which grew the main file from 4096 to 16384 bytes without truncating the wal.
   </details>

3. <!-- q: open id="15d150c7" -->
   `PRAGMA page_count` reads 4 while the main file is 4096 bytes. Explain the discrepancy in one sentence.

   <details><summary>Answer</summary>

   Model answer: in WAL mode `page_count` is logical: it counts pages whose current images live in the wal sidecar, so 4 counted pages sat in one main page plus wal frames on scratch.
   </details>

4. <!-- q: exact id="f559c02f" answer="20480" accept="20,480" -->
   After a TRUNCATE checkpoint, a 200-row WAL database's main file holds 5 pages of 4096 bytes and the wal is 0 bytes. How many bytes is the main file?

   <details><summary>Answer</summary>

   20480, by $5 \times 4096$, the worked example 4 endpoint.
   </details>

## Practice: measure the file yourself
<!-- bite: bd42b3f3-abb8-4ab9-9a06-9ea7197c4db6 -->

1. Build the 20,000-row bulk table in delete mode; check file size against page count times 4096, and read the schema rootpage from `sqlite_schema`.
2. Delete down to 5,000 rows; record `freelist_count` and confirm the file size did not move.
3. Run `VACUUM` outside any transaction; record the new page count and size, and compute the factor.
4. On a separate WAL file, repeat the checkpoint sequence of worked example 4, predicting main and wal sizes before each step.

**Done when** your file measures 596 pages and 2,441,216 bytes before thinning, 150 used plus 446 freelist after, 149 pages after `VACUUM`, and a wal that goes 432632 bytes to 0 across your two checkpoints.

## Before moving on
<!-- bite: 79900b4b-e2f9-490e-bde1-46155d939a48 -->

You are ready for the next note when you can, without looking:

- prove any rollback-mode file size from its two pragmas;
- say where committed WAL rows live between checkpoints;
- explain freelist growth and the `VACUUM` rewrite without hand-waving.

**Recap:** the file is pages (`4096` bytes on scratch) rooted at a self-describing page 1; rollback mode photocopies pages into a journal before smudging them, WAL mode clips new pages into a sidecar until checkpoints copy them across (432632-byte wal to a 20480-byte main file for 200 rows on scratch), deletes fill an internal freelist (596 pages stayed 596 with 446 free), and `VACUUM` rewrites the file four times smaller. Every byte count here was measured on scratch library 3.51.2.

**Previous:** [[databases/engines/sqlite/05-transactions-and-concurrency|05 — Transactions and Concurrency]].

**Next:** [[databases/engines/sqlite/07-replication-and-scaling|07 — Replication and Scaling]]. Making copies that are actually copies: safe file copying, the backup API as a replica seed, and Litestream named honestly.

## Related
<!-- bite: 8b72cd17-0020-4b65-b20a-c219306772ce -->

- Theory counterparts: [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]] and [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]].
- Lookup: [[databases/sql-reference|SQL reference]] for `PRAGMA` page and journal settings.

## About this lesson
<!-- bite: e8207c5a-b815-4484-a20b-aa89bca2e65e -->

**Level:** Intermediate. Part of the SQLite subject. Covers page layout and the file header, `page_count` arithmetic in rollback mode, the rollback journal's role during open writes, WAL sidecar files with PASSIVE and TRUNCATE checkpoints measured in bytes, freelist pages after mass deletes, and `VACUUM` as a full-file rewrite. Every size was reproduced on scratch library 3.51.2: 596 pages equalling 2,441,216 bytes, 150 used plus 446 freelist after deleting to 5,000 rows, 149 pages and 610,304 bytes after `VACUUM`, the 432,632-byte wal beside a 4096-byte main file, the `(0, 105, 105)` PASSIVE reply, and the 20,480-byte main file over a zero-byte wal. FULL and RESTART checkpoint behaviour under live readers, and page-size rebuilds, are named but queued for live confirmation; the `sqlite3` shell's file listings were not used, sizes were read with Python and the operating system.
