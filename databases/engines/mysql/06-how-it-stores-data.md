---
id: c911c175-3bf7-47ac-8f5e-4f3239d6e072
---

# How It Stores Data

**Storage in InnoDB is a B-tree of fixed-size pages, sixteen kilobytes by default, whose leaf pages hold the rows ordered by primary key, fronted by an in-memory buffer pool and guarded by a redo log written before the data pages it describes.**

## Before you start
<!-- bite: 9ea7a78b-3ef3-49dd-92f8-3d5b3dc85a60 -->

You need:

- the big copy and the plan vocabulary from [[databases/engines/mysql/04-indexes|04 — Indexes]], plus the locks from [[databases/engines/mysql/05-transactions-and-concurrency|05 — Transactions and Concurrency]];
- the theory counterparts [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]] for pages in general, [[databases/15-lsm-trees-1|15 — LSM Trees 1: Why Appends: The LSM Idea]] for the other great storage family InnoDB does not belong to, and [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]] for what durability promises cost. This lesson teaches InnoDB's own page, pool and log machinery.

**After this lesson you will be able to:**
1. state the default page size and what the clustered tree's leaves hold;
2. walk the four-step write path from buffer-pool page to durable commit;
3. separate the redo log's job from the binary log's job without hesitating;
4. say where deleted row space goes, and what a table rebuild does and does not fix.

**How to study it:** keep the stated-model labels in view. Every page count here comes from an assumption printed beside it and asserted in the diagram script; no server page was observed for this subject, and the first live run's `SHOW TABLE STATUS` is the check.

## What storage in InnoDB is
<!-- bite: 665dcf66-3130-4474-a923-9772993984f0 -->

InnoDB keeps the whole table inside one B-tree of sixteen-kilobyte pages, so how does a write reach disk safely, what does the buffer pool actually cache, and where does deleted space go? Each table's clustered tree lives in its own tablespace file by default in the 8 line. Reads fetch pages into the buffer pool and serve repeats from memory; writes modify the pooled page, append a redo record describing the change, and only later flush the dirty page to disk — the redo, replayed after a crash, is what makes the early commit safe. The theory subject's page is here with InnoDB's name on it.

## Think of it like this
<!-- bite: bccb861b-5b09-40af-9512-e9ad9ab956ce -->

Think of the buffer pool as the countertop: the dishes in tonight's service sit there in reach, and the pantry shelves behind are the disk pages. Setting a dish on the counter is a page read; cooking on it is a modification, noted in the order book — the redo log — before the dish ever goes back to the shelf. If the kitchen power dies mid-service, the order book rebuilds the counter state exactly.

**Where the picture stops working.** The counter holds a limited number of dishes chosen by a replacement policy you do not directly control, and the order book is not the delivery ledger: redo rebuilds this server's own pages after a crash, while the binary log in [[databases/engines/mysql/07-replication-and-scaling|lesson 07]] ships changes to other servers and [[databases/engines/mysql/08-backups-and-recovery|lesson 08]] replays it for point-in-time recovery. Two logs, two jobs, one word apart.

## Where we stopped
<!-- bite: bf7b547f-e907-4fc9-b364-7d129c47f825 -->

[[databases/engines/mysql/05-transactions-and-concurrency|Lesson 05]] ended with locks held in memory: snapshots, gap locks, a modelled deadlock. Underneath those locks sit pages. This lesson opens the file: the 50,000-order construction from [[databases/engines/mysql/04-indexes|lesson 04]] becomes a stated page model, the guarded take becomes a write-path trace, and the snapshot reads become undo history.

## Terms used in this lesson
<!-- bite: 497a813d-df74-4a56-89e0-55405514a4da -->

1. **Page**: This is InnoDB's fixed-size unit of storage, 16384 bytes by default in the textbook 8-line configuration. Rows, index entries and free space all live inside pages.
2. **Buffer pool**: This is the server's main memory cache of pages, sized by `innodb_buffer_pool_size`. Reads and writes operate on pooled pages, not directly on disk.
3. **Redo log**: This is the write-ahead log of page changes. A change is recorded in redo before its dirty page may be flushed, so a crash replays redo onto older page images and loses no committed work the flush settings cover.
4. **Undo history**: This is the store of previous row versions that consistent reads and rollbacks need. A long-lived snapshot pins old versions in undo until its transaction ends.
5. **Dirty page**: This is a pooled page modified in memory whose new image has not yet reached disk. Checkpoints and background flushing bound how many dirty pages accumulate.

## 1. Pages first: the clustered file
<!-- bite: c212a84e-8d47-41b6-bc93-005dd4e98155 -->

The default page size is sixteen kilobytes, a server-level choice made when the data directory is initialised; changing it later means rebuilding the data, which is [[databases/engines/mysql/09-operating-it|lesson 09]]'s cautionary tale rather than a dial to spin. Inside the page budget, leaf pages of the clustered tree hold full rows in key order, internal pages hold separator keys and child pointers, and the row format — DYNAMIC by default in the 8 line — stores long column values partly off-page when a row outgrows its leaf budget, keeping a pointer beside the key columns. The PostgreSQL subject's heap ordered rows by arrival; InnoDB's clustered tree orders them by primary key, which is why [[databases/engines/mysql/04-indexes|lesson 04]]'s random-key warning was a storage warning: arrivals land where the key sorts, never simply at the end.

## 2. The write path: redo before pages
<!-- bite: da02d86f-9aa2-4701-8bd8-0a4549150eeb -->

A committed update travels four steps. The page is modified in the buffer pool. A redo record describing the change is appended to the redo log. At commit, the flush setting decides how hard the redo hits the disk: `innodb_flush_log_at_trx_commit` at 1 fsyncs the redo at every commit, the safe textbook posture; at 2 the write reaches the operating system at commit and the disk once a second; at 0 the log flushes periodically and a crash can take the last second of commits with it. Only later does the dirty data page itself flush to its file, bounded by checkpoints that keep the redo needed for recovery finite. Crash or restart, and redo replays onto the older page images to rebuild the committed state. Serving other servers is not this log's job at all — that is the binary log, [[databases/engines/mysql/07-replication-and-scaling|lesson 07]] — and recovering to a chosen moment is [[databases/engines/mysql/08-backups-and-recovery|lesson 08]]'s replay working on the other log.

## 3. Undo: the versions snapshots read
<!-- bite: 70cc7940-ac44-4de7-aec3-85ec8ca23afc -->

[[databases/engines/mysql/05-transactions-and-concurrency|Lesson 05]]'s snapshot reads need the old versions to exist somewhere. InnoDB keeps them as undo history: when a row is updated, its previous image joins the undo chain, and a consistent read walks the chain back to the version visible in its snapshot. Rollback walks the same chain forwards. The price is retention: a long-running read transaction pins its snapshot's versions, undo grows, and the purge process that reclaims spent versions must wait. This is the concrete mechanism behind [[databases/engines/mysql/05-transactions-and-concurrency|lesson 05]]'s warning to keep transactions short — the lock story and the undo story are the same story told from two sides. Deleting a row follows the same path: the record is marked, becomes invisible to new snapshots, and its space returns only when purge passes and no snapshot still needs it.

## 4. Splits, free space and rebuilds
<!-- bite: 0b04d5bc-e8d2-47db-b055-52098a57078b -->

When an insert lands in a full leaf, the page splits: entries redistribute across two pages, an internal separator rises, and the tree grows a level only when the root itself splits. Sorted appends — the `AUTO_INCREMENT` pattern — concentrate splits at the right edge, which is the clustered tree's happiest case. Deleted and purged space does not shrink files on the spot; it becomes free space inside pages and on free-page lists, reused by later inserts whose keys land there. `OPTIMIZE TABLE` rebuilds a table to reclaim that space wholesale, at the price of a full copy — a maintenance operation [[databases/engines/mysql/09-operating-it|lesson 09]] schedules deliberately rather than reaches for in a panic.

Against the theory subject's other family: InnoDB updates rows in place in its tree, where the LSM design of [[databases/15-lsm-trees-1|15 — LSM Trees 1: Why Appends: The LSM Idea]] appends sorted runs and compacts them in the background. Same durability problem, opposite trade — in-place trees pay random writes and read-amplifying landings, log-structured designs pay write amplification and background merging. This subject lives on the in-place side.

## Worked example 1: the modelled page count
<!-- bite: 39f7240b-34b3-4fdc-9c9e-4371a704d681 -->

**Formula.** Modelled pages equal the ceiling of rows divided by assumed rows per page: pages $= \lceil \text{rows} / \text{rows per page} \rceil$, under assumptions stated beside the formula.

**Knowns:** the [[databases/engines/mysql/04-indexes|lesson 04]] construction has 50,000 orders. The model assumes a page size of 16384 bytes, the textbook default, and an assumed 80 rows per page — a teaching parameter chosen so the arithmetic is visible, not a measured InnoDB occupancy for this row shape.

**Want:** the modelled page count $= ?$

## Worked example 1 continued: the modelled page count
<!-- bite: 694645be-2ab4-4681-860b-2a5b62b41116 -->

**Put in the values:**

- Rows: $\mathbf{50000}$.
- Assumed rows per page: $\mathbf{80}$.
- Modelled pages: $50000 / 80 = \mathbf{625}$ pages exactly, with no rounding needed.

The picture states its assumptions as plainly as its result, because they are half the result: real InnoDB pages for these orders will hold whatever the row bytes, key sizes and fill history dictate, and [[databases/engines/mysql/04-indexes|lesson 04]]'s fanout-100 tree model already gave a different leaf count for the same table under a different stated assumption. Both models agree on the lesson — tens of thousands of rows are hundreds of pages, and one lookup descends a few of them — and neither is a server observation. Your live `SHOW TABLE STATUS` row for the big copy is the first real page accounting.

![Modelled page count for the constructed orders: 50000 rows at an assumed 80 rows per page gives 625 pages.](images/my-06-page-model.svg)

## Worked example 2: a leaf split, at teaching capacity
<!-- bite: 3cb686e8-8075-4592-9d14-b822f4e47658 -->

**Formula.** A leaf holding capacity entries splits when one more arrives: existing entries divide across two leaves, the new entry follows its key, and the leaf count grows by one per split.

**Knowns:** the model uses a teaching capacity of 4 entries per leaf, small enough to draw. Keys 1 to 7 arrive in sorted order, as `AUTO_INCREMENT` inserts do.

**Want:** the final leaves and the split count $= ?$

## Worked example 2 continued: a leaf split, at teaching capacity
<!-- bite: 0825111e-c188-450e-850f-68da3246c0de -->

**Put in the values:** trace the sorted arrivals at capacity 4.

- Keys 1, 2, 3, 4 fill the first leaf.
- Key 5 overflows it: $\mathbf{1}$ split, leaving leaves $[1,2]$ and $[3,4,5]$ in the model's division.
- Keys 6 then 7 grow the second leaf to capacity and overflow it: a $\mathbf{2nd}$ split.
- Final leaves: $\mathbf{[1,2]}$, $\mathbf{[3,4]}$, $\mathbf{[5,6,7]}$ — 3 leaves after 2 splits.

The capacity is a model parameter, four entries being a classroom size rather than an InnoDB page's contents, and the division point is the model's median split. What transfers to the real tree is the discipline: sorted appends split at the right edge, the root splits last and rarest, and every split writes both the new leaf and its parent separator into the write path of section 2.

![Modelled leaves after sorted inserts at teaching capacity 4: two splits leave three leaves holding keys 1 to 7.](images/my-06-leaf-split.svg)

## Worked example 3: one guarded take through the write path
<!-- bite: 595d963b-2a2d-4903-be74-fd7e33dc1252 -->

**Formula.** The write path counts four modelled steps: modify the pooled page, append redo, flush redo at commit under the setting, flush the dirty page later. Durability at commit rests on step 3, not on the data page.

**Knowns:** the [[databases/engines/mysql/05-transactions-and-concurrency|lesson 05]] guarded take removes 3 portions from dish 4 and commits. The lesson server models `innodb_flush_log_at_trx_commit` at 1, the safe textbook posture from the reference configuration.

**Want:** the step list, and which step makes the commit durable $= ?$

## Worked example 3 continued: one guarded take through the write path
<!-- bite: 86d4dc7e-a736-421f-b10e-b2f814ebfbf0 -->

**Put in the values:**

- Step 1: the dish row's page is modified in the buffer pool, portions 12 becoming 9 in memory.
- Step 2: a redo record describing the change is appended.
- Step 3: commit fsyncs the redo under setting $\mathbf{1}$ — $\mathbf{this\ is\ the\ durability\ point}$.
- Step 4: the dirty page flushes to disk later, on checkpoint schedule, and a crash before it replays step 2's record onto the older page.

Four modelled steps, asserted as the ordered list in the script. The setting's alternatives are the reference's ladder: 2 writes redo to the operating system at commit and fsyncs about once a second, fast and usually safe; 0 flushes periodically, fastest and willing to lose recent commits in a crash. Which rung a production server chooses is a durability-versus-latency decision stated before the incident, [[databases/engines/mysql/09-operating-it|lesson 09]]'s ledger again. None of the timing is observed here; the step order is the textbook mechanism, queued for the live run's redo inspection.

![The modelled write path in four steps: modify the pooled page, append and flush redo, then flush the dirty page later.](images/my-06-write-path.svg)

## Worked example 4: buffer-pool hits under uniform touches
<!-- bite: 017deeb3-1e88-43bc-bd38-a4c3f80ff9bd -->

**Formula.** Under uniform random touches over a working set, the modelled hit share is the pooled pages divided by the working-set pages: hits $= \text{pool} / \text{working set}$ when the pool is the smaller side.

**Knowns:** the page model from worked example 1 gives a 625-page working set. The model states a pool holding 125 of those pages. Touches are assumed uniform — every page equally likely — which is the assumption real locality will violate in your favour.

**Want:** the modelled hit share $= ?$

## Worked example 4 continued: buffer-pool hits under uniform touches
<!-- bite: 25017b8b-d43b-4bde-a092-afb2d0f46cfa -->

**Put in the values:**

- Pool pages: $\mathbf{125}$.
- Working-set pages: $\mathbf{625}$.
- Hit share: $125 / 625 = \mathbf{20}$ percent of modelled touches.

Read the number as a floor built on a deliberately hostile assumption: uniform touches are the worst case for any cache, and real order workloads touch recent pages and hot indexes far more than cold ones, which is why `innodb_buffer_pool_size` sizing in [[databases/engines/mysql/09-operating-it|lesson 09]] targets the working set a workload actually cycles through. The reference's guideline — a pool around seventy to eighty percent of the machine's memory on a dedicated server — is filed there as a starting posture to verify, never as a measurement. The script asserts the division; your server's buffer pool statistics are the live version of this count.

![Modelled buffer-pool hits at a stated pool size: 125 pooled pages of a 625-page working set give a 20 percent uniform hit share.](images/my-06-buffer-pool.svg)

## Common pitfalls
<!-- bite: ed13ab0a-8ec9-430d-ad5b-bd79fd60ae72 -->

1. **Confusing redo with the binary log.** Redo is this server's crash-recovery log for its own pages. The binary log ships changes to replicas and feeds point-in-time recovery. Different files, different jobs, [[databases/engines/mysql/07-replication-and-scaling|lesson 07]] and [[databases/engines/mysql/08-backups-and-recovery|lesson 08]].
2. **Expecting deleted space to shrink the file at once.** Purge frees space for reuse inside pages and on free lists. The tablespace file keeps its size until a rebuild reclaims it wholesale.
3. **Treating undo as a backup.** Undo holds previous versions for snapshots and rollback inside the live server. It cannot restore a dropped table or a wrongly deleted database; that is [[databases/engines/mysql/08-backups-and-recovery|lesson 08]].
4. **Assuming the buffer pool guarantees hits.** The pool caches what fits and evicts under pressure. A working set larger than the pool, touched uniformly, misses most of the time — worked example 4's arithmetic.
5. **Changing flashy settings without the rebuild cost.** The page size is chosen at data-directory initialisation. Rebuilding a production data directory to change it is a project, not a variable edit.
6. **Blaming the tree for a random key's behaviour.** Random-ordered keys scatter inserts and splits through the clustered tree. The pages are doing exactly what the key order asks; [[databases/engines/mysql/04-indexes|lesson 04]]'s pitfall and this lesson's splits are one warning.

## Limits: where storage choices bend
<!-- bite: e0c9c9f2-b01b-4fbf-9242-1c84b24cdb94 -->

- **Every page count here is a stated model.** Assumed rows per page, assumed fanout, assumed uniform touches. Real occupancy, fill factors and eviction behaviour are live observations, and the lesson's two different models of the same table already disagree by design.
- **Redo flush settings trade durability for latency explicitly.** Setting 1 is the lesson's posture, not a universal law; the choice belongs in a written durability decision, not in a defaults file copied from a blog.
- **Undo retention is bounded by your longest snapshot.** One idle reporting transaction can hold old versions hostage across the whole table. Monitoring that transaction is [[databases/engines/mysql/09-operating-it|lesson 09]].
- **InnoDB is one storage family.** Its in-place tree is the right default for this subject's transactional tables; the memory-resident and archive engines the reference catalogues solve narrower problems, and neither carries the redo story above.

## Check your understanding
<!-- bite: 4d0dc568-4df2-4e35-bb5a-faeff1ca507f -->

Try each one before you open the answer.

1. <!-- q: mcq id="7ee31826" -->
   What do the leaf pages of InnoDB's clustered primary-key tree contain?

   - [ ] Pointers to a separate heap
   - [x] The full rows, ordered by primary key
   - [ ] Only the key columns
   - [ ] A copy of the redo log

   <details><summary>Answer</summary>

   The full rows. The clustered tree is the table; there is no separate heap for it to point at, which is the structural difference from the PostgreSQL subject.
   </details>

2. <!-- q: open id="f4743266" -->
   In one sentence each, what are the redo log for and the binary log for?

   <details><summary>Answer</summary>

   Model answer: redo replays this server's own page changes after a crash so committed work the flush setting covers survives, while the binary log ships committed changes to replicas and feeds point-in-time recovery on other copies.
   </details>

3. <!-- q: exact id="858991c0" answer="625" -->
   In the page model at an assumed 80 rows per page, how many pages hold the 50000 constructed orders?

   <details><summary>Answer</summary>

   625 pages, as in worked example 1. The assumption is the teaching parameter; the count is the division.
   </details>

4. <!-- q: mcq id="8e5c77be" -->
   At `innodb_flush_log_at_trx_commit` equal to 1, what makes a commit durable before the data page reaches disk?

   - [ ] The dirty page flush
   - [x] The fsynced redo record
   - [ ] The undo history
   - [ ] The binary log position

   <details><summary>Answer</summary>

   The redo flush at commit. Crash recovery replays that record onto the older page image, so the data page can arrive later without endangering the commit.
   </details>

5. <!-- q: open id="d5c1e15a" -->
   Why does a long-running snapshot transaction slow the storage layer even while it only reads?

   <details><summary>Answer</summary>

   Model answer: its snapshot pins old row versions in undo history, so purge cannot reclaim them, undo grows, and updates must walk longer version chains. Short read transactions are storage hygiene.
   </details>

## Check your understanding: worked problems
<!-- bite: c595ef29-339d-4969-a38a-9fd753c2d82f -->

Fresh numbers, same models as the worked examples.

1. <!-- q: exact id="7cf77fc8" answer="313" -->
   At the same assumed 80 rows per page, how many modelled pages hold 25000 rows, rounding up?

   <details><summary>Answer</summary>

   313 pages, since 25000 divided by 80 is 312 and a half, and a partial page is still a page, by worked example 1's ceiling.
   </details>

2. <!-- q: exact id="3dcc53dd" answer="40" -->
   The working set is 625 modelled pages and the pool holds 250. Under uniform touches, what hit share does the model give, as a percentage?

   <details><summary>Answer</summary>

   40 percent, 250 out of 625, doubling worked example 4's pool and its share together.
   </details>

3. <!-- q: open id="edee1e45" -->
   In the capacity-4 leaf model, keys 8 and then 9 arrive in sorted order after the three final leaves of worked example 2. How many leaves end the story, and why?

   <details><summary>Answer</summary>

   Model answer: 4 leaves. Key 8 fills the last leaf to four entries; key 9 overflows it and forces one more split, dividing that leaf across two, for a third split and a fourth leaf overall.
   </details>

4. <!-- q: open id="ff6cda6f" -->
   A table file is far larger than its live data after a million deletions. What does the space become, and what reclaims the file size?

   <details><summary>Answer</summary>

   Model answer: purged space becomes free space inside pages and on free-page lists, reusable by later inserts landing there. Only a rebuild such as `OPTIMIZE TABLE` shrinks the file wholesale, at copy cost.
   </details>

## Practice: measure your own pages
<!-- bite: 0383eef4-ee7b-4916-b520-22b8621c158d -->

1. Read `SHOW TABLE STATUS` for the big copy and record its size and row estimate against the modelled 625 pages.
2. Read the buffer pool size and flush setting from the variables, and write down which durability rung your server is on.
3. Insert a batch of sorted rows and a batch of random-key rows into scratch copies, then compare their table sizes.
4. Delete most of a scratch copy, record the unchanged file size, then rebuild it and record the size again.

**Done when** your recorded page accounting replaces the lesson's assumptions with your server's own numbers, and you can name the redo flush rung your commit durability rests on.

## Before moving on
<!-- bite: ec5ec46e-7a18-4262-874c-1434bf445435 -->

You are ready for the next note when you can, without looking:

- walk the four-step write path and name redo's job apart from the binary log's;
- state the page-model assumptions behind 625 and the hit-share formula behind 20 percent;
- explain where deleted space goes and what a rebuild reclaims.

**Recap:** InnoDB storage is a clustered B-tree of sixteen-kilobyte pages behind a buffer pool, written through redo first and flushed later, with undo holding the versions snapshots read. Every count in this lesson is a stated model asserted in code; your live tablespace statistics are the first real page census.

**Previous:** [[databases/engines/mysql/05-transactions-and-concurrency|05 — Transactions and Concurrency]].

**Next:** [[databases/engines/mysql/07-replication-and-scaling|07 — Replication and Scaling]]. The binary log leaves this server: replicas, lag arithmetic and group majorities.

## Related
<!-- bite: 89d79b07-4062-49f8-9e1b-fec5da094cfb -->

- Theory counterparts: [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]], [[databases/15-lsm-trees-1|15 — LSM Trees 1: Why Appends: The LSM Idea]] for the other storage family, and [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]].
- The PostgreSQL counterpart [[databases/engines/postgresql/06-how-it-stores-data|06 — How It Stores Data]] measures a heap and its write-ahead log on scratch; compare what a clustered tree changes.
- Subject home: [[databases/engines/mysql/index|MySQL]].

## About this lesson
<!-- bite: cfe426bd-0b3f-4667-8045-00a846a07c89 -->

**Level:** Intermediate. Part of the MySQL subject. Covers sixteen-kilobyte pages and the clustered tablespace file in textbook form, the buffer pool, the four-step write path with the `innodb_flush_log_at_trx_commit` ladder, undo history behind snapshot reads, leaf splits at a teaching capacity, free-space reuse after purge, and table rebuilds. Written-not-run throughout: the 625-page model, the split trace, the write-path steps and the 20 percent uniform-touch hit share are asserted models from `scripts/diagrams/db_engines_mysql.py` under assumptions stated beside each, and no page count, occupancy or redo timing from a real server is claimed. Folds the InnoDB and engine material of section 10 and the buffer-pool and flush configuration of section 16 from the former MySQL reference page, with its table-maintenance note from section 14.2.
