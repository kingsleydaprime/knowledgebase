---
id: f4364711-bb5d-4597-8ceb-90df8d48c07c
---

# Transactions and Concurrency

**A transaction in SQLite is a group of statements that lands all at once or not at all, guarded by file locks that admit many readers but exactly one writer.**

## Before you start
<!-- bite: 74540e8a-ac99-4c77-b852-2db36634e8c5 -->

You need:

- the seeded tables from [[databases/engines/sqlite/04-indexes|04 — Indexes]];
- the theory counterparts: [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]] for atomicity, consistency, isolation and durability (ACID), and [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]] for snapshot reading. This lesson teaches SQLite's own single-writer locking, and links back instead of repeating the theory.

**After this lesson you will be able to:**
1. predict the `database is locked` refusal (error code 5) when a second connection writes while the first holds the write lock;
2. explain the SHARED, RESERVED and EXCLUSIVE locks and why a reader can stall a writer's commit in rollback journal mode;
3. describe the WAL snapshot a reader keeps for its whole transaction;
4. roll back part of a transaction with a savepoint, and take portions with a guarded update whose row count is the verdict.

**How to study it:** run the two-connection demos with `timeout=0` connections so refusals arrive at once instead of after a busy-handler wait. Predict each reading before running it: old value, new value, or locked.

## What transactions in SQLite are
<!-- bite: 677070a8-a700-4f43-8748-4ee1705d7c81 -->

SQLite allows many readers but only one writer at a time, so what does the second writer see, what does a reader see mid-write, and when does a commit itself get refused? Readers take a SHARED lock while reading. A writer about to change the database takes a RESERVED lock, announcing intent while readers still read the last committed state, and needs EXCLUSIVE at commit time in rollback journal mode; in WAL mode it appends to the write-ahead log instead. When a lock cannot be taken, SQLite refuses at once with error code 5, `SQLITE_BUSY`, reported by Python as `OperationalError: database is locked`, unless the connection's busy timeout makes it wait and retry first ([[databases/engines/sqlite/09-operating-it|lesson 09]] reads that setting). There is no queue of waiting writers and no row-level locking: the lock is on the whole database file.

## Think of it like this
<!-- bite: 19deb6bf-558c-45a1-807e-8dc630de0cdd -->

Think of Mama's one chopping board at a busy counter. Many people can read the menu board (SHARED), one cook at a time can claim the board to chop (RESERVED), and while chopping, the finished dish is not on the pass until it is plated (EXCLUSIVE at commit). A second cook reaching for the board is not given a ticket; they are told the board is busy, right now.

**Where the picture stops working.** A board is visible across the kitchen. Locks here are file locks held by connections, including other processes, and the busy timeout can make a connection politely retry instead of being refused instantly. The picture also hides the journal: before the knife touches food, the cook copies the board's current state aside, which is the rollback journal file of [[databases/engines/sqlite/06-how-it-stores-data|lesson 06]].

## Where we stopped
<!-- bite: d90edbf4-c561-488d-ba54-7ac3392c9051 -->

[[databases/engines/sqlite/04-indexes|Lesson 04]] ended with plan shapes on a 50,000-order copy and a wal switched on for measuring. This lesson returns to small tables and two connections at once: a Suya platter pot starting at 12 portions, then 11, then 9, then 6, with every refusal and reading checked against a second connection opened to the same file.

## Terms used in this lesson
<!-- bite: d8799132-ff7d-4067-bc6d-4b43a9f1b86e -->

1. **Transaction**: This is a `BEGIN` ... `COMMIT` group that lands atomically. `BEGIN IMMEDIATE` takes the write lock up front; a plain deferred `BEGIN` takes locks only as statements need them.
2. **SHARED lock**: This is the read lock. Several connections may hold it at once, and in rollback journal mode it blocks a writer's commit until the readers finish.
3. **RESERVED lock**: This is the write-intent lock taken by `BEGIN IMMEDIATE` or the first write. Other writers are refused, but readers still read the last committed state.
4. **EXCLUSIVE lock**: This is the lock that excludes everyone, taken at commit in rollback journal mode, or immediately from `BEGIN EXCLUSIVE`, where even readers are refused.
5. **SQLITE_BUSY**: This is error code 5, the engine's busy refusal, named `SQLITE_BUSY` and reported in Python as `OperationalError: database is locked`. A busy timeout turns instant refusals into waits.
6. **Snapshot**: This is the committed state a WAL reader keeps seeing for its whole transaction, however much the writer commits underneath it.
7. **Savepoint**: This is a named partial rollback point inside a transaction. `ROLLBACK TO` a savepoint undoes later work without abandoning the whole transaction.

## 1. One writer: BEGIN IMMEDIATE and the busy refusal
<!-- bite: f21b5caa-d55c-4a16-826e-c278c2852393 -->

Open two connections to the same file, both with a zero busy timeout so lock fights fail fast (Python's default connection waits up to 5 seconds instead; [[databases/engines/sqlite/09-operating-it|lesson 09]] separates the two honestly):

```python
a = sqlite3.connect(path, timeout=0)
b = sqlite3.connect(path, timeout=0)
```

Connection A claims the writer's seat and changes the pot; connection B tries the same thing:

```sql
BEGIN IMMEDIATE;
UPDATE dishes SET portions_left = 11 WHERE name = 'Suya platter';
```

Scratch, with the pot at 12 before A wrote: B's update on its timeout-zero connection was refused with `OperationalError` code 5, `database is locked`, while B could still read the last committed value 12 under A's RESERVED lock. A rollback journal sidecar file existed on disk for the whole open write (4616 bytes on scratch for this one-page pot). After A committed, the journal file was gone and B read 11.

The shape to memorise: the second writer is not queued, lodged or retried by the engine when the timeout is zero. It is refused, with code 5, and your code decides whether to wait (a busy timeout), retry, or report. `BEGIN EXCLUSIVE` goes further: scratch showed even a read refused with code 5 while an exclusive transaction was open, rollback released it.

## 2. A reader can stall a commit in rollback mode
<!-- bite: dc4506e4-5970-411a-baf7-03102d9e2a0d -->

Rollback journal mode (the default `delete` mode from [[databases/engines/sqlite/01-installing-sqlite-and-connecting|lesson 01]]) needs EXCLUSIVE to commit, and a SHARED reader holds the door. Scratch ran the dance exactly:

1. B opens a deferred transaction and reads 11, holding SHARED.
2. A takes `BEGIN IMMEDIATE`, updates the pot to 9 under RESERVED.
3. A's `COMMIT` is refused: code 5, `database is locked`, journal still present.
4. B ends its transaction; A's same commit now succeeds and the pot settles at 9.

Nothing was half-committed at any point: the writer simply could not finish while a reader was still looking at the old world. In the write-ahead log (WAL) mode of section 3 thisparticular stall disappears, because commits append to the wal instead of rewriting the main file under an exclusive lock.

## 3. WAL snapshots, savepoints, and the guarded take
<!-- bite: 88863bac-d695-4457-b069-72fbf5699766 -->

In WAL mode a reader's transaction pins one snapshot. Scratch: a reader began and read 9; the writer committed 7 underneath; the reader read 9 again inside the same transaction; after the reader committed and read afresh, it saw 7. The reader never saw a half-written pot, and the writer never waited for the reader. That is the concurrency bargain WAL buys, detailed in [[databases/engines/sqlite/06-how-it-stores-data|lesson 06]].

Inside one transaction, a savepoint marks a partial undo:

```sql
BEGIN;
INSERT INTO dishes VALUES (2, 'Fried rice', 9);
SAVEPOINT sp1;
INSERT INTO dishes VALUES (3, 'Extra plate', 1);
ROLLBACK TO sp1;
COMMIT;
```

Scratch kept dishes 1 and 2: the second insert landed, the third was rolled back to the savepoint, and the transaction committed the rest. Savepoints are how a multi-step write keeps-or-drops one step without starting over.

Finally, the guarded take this subject's backend canon uses, deciding by row count:

```sql
UPDATE dishes
SET portions_left = portions_left - ?
WHERE id = ? AND portions_left >= ?
RETURNING portions_left;
```

From 9 portions, taking 3 returned the row at 6 left; taking 99 returned 0 rows and changed nothing. One statement, parameters bound, verdict in the row count: no read-then-write race for a second writer to slip between, because there is only ever one writer and the guard is inside its statement.

## Worked example 1: the second writer is refused
<!-- bite: 9d70c4e9-a025-4514-ba2f-30d705b34633 -->

**Formula.** Writers allowed on one file $= 1$ at a time: a second write attempt under an open `BEGIN IMMEDIATE` yields code 5, while reads still see the last committed value.

**Knowns:** pot at 12. Connection A holds `BEGIN IMMEDIATE` and has updated the pot to 11, uncommitted. Connection B, timeout zero, attempts a write, then reads.

**Want:** B's write outcome, B's reading, and the journal's presence $= ?$

## Worked example 1 continued: the second writer is refused
<!-- bite: e76db1f7-065b-4773-b832-2706d51d39bf -->

**Put in the values:** B's write was refused on scratch with `OperationalError` code $\mathbf{5}$: `database is locked`. The rollback journal file existed at that moment ($4616$ bytes for the one-page pot), because A's uncommitted page images were copied aside before being overwritten. B's read returned the last committed $\mathbf{12}$, not A's pending 11, because a RESERVED lock still lets readers see the committed world.

After A committed, the journal file was gone and B read $\mathbf{11}$. Two connections, one writer, one refusal, no waiting: that ratio $1$ allowed of $2$ attempts is the single-writer rule in miniature.

![One writer holds RESERVED while the second write is refused with code 5 and reads still return the committed value.](images/sq-05-busy-write.svg)

## Worked example 2: a reader stalls the commit
<!-- bite: 40c91440-08f4-46dc-88f9-37f187d4a8fd -->

**Formula.** In rollback journal mode a commit needs EXCLUSIVE: $\text{commit allowed} = \text{no SHARED reader holds the file}$, else code 5 and the journal stays.

**Knowns:** pot committed at 11. B reads 11 inside a deferred transaction (SHARED). A updates to 9 under `BEGIN IMMEDIATE` and tries to commit.

**Want:** A's commit outcome, then the outcome after B ends its transaction $= ?$

## Worked example 2 continued: a reader stalls the commit
<!-- bite: f18a677d-b4a9-455b-94f6-387b56b0fb78 -->

**Put in the values:** A's first commit was refused on scratch with code $\mathbf{5}$, `database is locked`, and the rollback journal stayed on disk: the write was prepared but not landed. B then committed its read transaction, releasing SHARED, and A's retried commit succeeded, settling the pot at $\mathbf{9}$.

The lesson is the mode's cost stated plainly: in rollback journal mode, long-lived readers can postpone writers at commit time, not just at write time. WAL mode (worked example 3) removes exactly this stall by letting commits append instead of excluding.

![A SHARED reader blocks the writer commit until the reader ends its transaction, then the commit lands at 9.](images/sq-05-reader-blocks-commit.svg)

## Worked example 3: a WAL reader keeps one snapshot
<!-- bite: b0296dd4-d1db-49e7-8920-cc3825f0fbd8 -->

**Formula.** In WAL mode a read transaction's snapshot is fixed at its first read: $\text{seen} = \text{committed state at snapshot time}$ for the whole transaction, whatever commits later.

**Knowns:** a WAL pot committed at 9. Reader begins and reads. Writer commits 7 underneath. Reader reads again, then ends its transaction and reads a third time.

**Want:** the three readings $= ?$

## Worked example 3 continued: a WAL reader keeps one snapshot
<!-- bite: 500c4801-cdb8-4045-8712-f4638ca13323 -->

**Put in the values:** the three readings on scratch were $\mathbf{9}$, $\mathbf{9}$, then $\mathbf{7}$. The writer committed 7 between the reader's first and second reads and neither waited nor was refused; the reader's second read still answered from its snapshot. Only after ending its transaction did the reader take a new snapshot and see 7.

Compare worked example 2: same two-connection shape, opposite friction. WAL trades a sidecar file and checkpoint work ([[databases/engines/sqlite/06-how-it-stores-data|lesson 06]]) for readers and the writer no longer stalling each other.

![A WAL reader sees the same 9 across a writer commit to 7, then sees 7 after ending its transaction.](images/sq-05-wal-snapshot.svg)

## Worked example 4: the savepoint keeps the first insert only
<!-- bite: e34c59b2-49d6-49aa-a03a-8804240a6fc5 -->

**Formula.** A savepoint rollback undoes statements after it and keeps everything before it: $\text{kept} = \text{statements before SAVEPOINT}$, $\text{dropped} = \text{statements after}$.

**Knowns:** inside one transaction, insert dish 2, take `SAVEPOINT sp1`, insert dish 3, roll back to `sp1`, commit.

**Want:** the dish ids present afterwards $= ?$

## Worked example 4 continued: the savepoint keeps the first insert only
<!-- bite: e6ccbc08-f2ec-4673-9cf7-94b66d185ec2 -->

**Put in the values:** scratch kept ids $\mathbf{[1, 2]}$: dish 2, inserted before the savepoint, survived the commit; dish 3, inserted after it, was undone by `ROLLBACK TO sp1` and never existed outside the transaction. The transaction itself committed normally.

The guarded take from section 3 rode on the same pot afterwards: from 9 portions, taking 3 returned the row at $\mathbf{6}$ left, and taking 99 returned $\mathbf{0}$ rows with the pot unchanged. Row count as verdict is the habit [[databases/engines/sqlite/10-from-a-backend|lesson 10]] carries into the backend.

![Two inserts inside one transaction, where rolling back to the savepoint keeps only the first.](images/sq-05-savepoint.svg)

## Common pitfalls
<!-- bite: b17cce11-9856-4100-861c-4a84702bed24 -->

1. **Opening a second writer and expecting a queue.** With a zero timeout the second writer gets code 5 at once. Waiting is a busy-timeout and retry policy you configure, not engine magic.
2. **Reading Python defaults as engine defaults.** The scratch demos used `timeout=0`; an ordinary Python connection defaults to a 5-second busy wait. [[databases/engines/sqlite/09-operating-it|Lesson 09]] reads the pragma either way.
3. **Holding a read transaction open across a writer commit in rollback mode.** The writer's commit is refused (code 5) until you end it, journal still on disk.
4. **Confusing RESERVED with EXCLUSIVE.** Under RESERVED, readers still read committed values; under EXCLUSIVE, even reads are refused. Scratch showed both, with code 5 each time the lock could not be taken.
5. **Doing read-then-write takes.** Between your read and your update another writer cannot slip in within one statement, but across statements it can. Guard inside the `UPDATE` and read the row count.
6. **Abandoning whole transactions for one bad step.** A savepoint rolls back one step and keeps the rest, as worked example 4 showed with ids [1, 2] kept.

## Limits: where this locking bends
<!-- bite: 7c8c75d6-32df-43cb-ad16-feeceff8719b -->

- **One writer per file, full stop.** Locking granularity is the whole database, so a long write transaction stalls every other writer no matter how small the table touched.
- **Two-connection demos are not a contention study.** Multi-process contention beyond these controlled interleavings is queued for live runs; the lesson claims only what timeout-zero connections proved.
- **Busy timeouts trade refusals for latency.** [[databases/engines/sqlite/09-operating-it|Lesson 09]] sets the wait deliberately; an unexamined default just moves the stall, it does not remove it.
- **WAL does not multiply writers.** It frees readers from the writer (worked example 3), but writers still serialize one at a time on the same file.

## Check your understanding
<!-- bite: f2ecc196-8a7a-4de2-9c9a-5c17bedfed39 -->

Try each one before you open the answer. The pot starts at 12 portions unless a question says otherwise.

1. <!-- q: exact id="7ba1cce4" answer="5" -->
   A second writer, on a timeout-zero connection, tries to write while the first holds `BEGIN IMMEDIATE`. What SQLite error code answers?

   <details><summary>Answer</summary>

   5, SQLITE_BUSY, reported by Python as `OperationalError: database is locked`, as in worked example 1.
   </details>

2. <!-- q: mcq id="49d7974b" -->
   Connection A holds `BEGIN IMMEDIATE` with an uncommitted update to 11. Connection B reads the pot. What does B see?

   - [ ] 11, A's pending value
   - [x] 12, the last committed value, because RESERVED still allows readers
   - [ ] A refusal with code 5
   - [ ] A blank row

   <details><summary>Answer</summary>

   12. The RESERVED lock announces intent without hiding the committed world; B read 12 on scratch until A committed.
   </details>

3. <!-- q: open id="2c850a87" -->
   In rollback journal mode, why can a reader that only reads prevent a writer from committing?

   <details><summary>Answer</summary>

   Model answer: committing needs the EXCLUSIVE lock, and the reader's SHARED lock forbids it. Scratch showed the commit refused with code 5 while the journal stayed, succeeding only after the reader ended its transaction.
   </details>

4. <!-- q: exact id="71cdea7e" answer="6" -->
   The pot stands at 9. A guarded take of 3 succeeds. How many portions remain?

   <details><summary>Answer</summary>

   6, by $9 - 3$, returned by the guarded `UPDATE ... RETURNING` on scratch.
   </details>

5. <!-- q: mcq id="a1e45a0d" -->
   In WAL mode, a reader transaction reads 9, the writer commits 7, and the reader reads again inside the same transaction. What does the second read return?

   - [ ] 7, the newest committed value
   - [x] 9, its snapshot's value
   - [ ] Code 5, database is locked
   - [ ] Whatever the wal checkpoint last copied

   <details><summary>Answer</summary>

   9. A WAL read transaction keeps one snapshot for its whole life; it sees 7 only after ending the transaction and reading afresh.
   </details>

## Check your understanding: worked problems
<!-- bite: eec50725-b4a7-4918-9688-9a1e8b164ec7 -->

Fresh pots, same methods.

1. <!-- q: exact id="6be93eeb" answer="0" -->
   The pot stands at 9. A guarded take of 99 runs. How many rows does it return, and how much does the pot change?

   <details><summary>Answer</summary>

   0 rows, and nothing changes. The guard `portions_left >= 99` is false, so the update touches no row, as on scratch.
   </details>

2. <!-- q: open id="6a753ac4" -->
   A writer in rollback mode commits and is refused with code 5, journal still present. Name the lock somebody else is holding and the one-line remedy.

   <details><summary>Answer</summary>

   Model answer: a reader holds SHARED, which forbids the writer's EXCLUSIVE commit. End the reader's transaction, then retry the commit, exactly the worked example 2 dance.
   </details>

3. <!-- q: exact id="119038dd" answer="2" -->
   Inside one transaction you insert dish 2, take a savepoint, insert dish 3, and roll back to the savepoint. A pre-existing dish 1 is also present. How many of the three ids {1, 2, 3} exist after commit?

   <details><summary>Answer</summary>

   2: ids 1 and 2. The savepoint rollback undid only dish 3, as worked example 4 showed.
   </details>

4. <!-- q: open id="c44b75ab" -->
   You need many reader connections to keep reading reports while one writer takes orders. Which journal mode do you choose, and what does it not change?

   <details><summary>Answer</summary>

   Model answer: WAL (write-ahead log) mode, where readers keep snapshots beside the writer. It does not multiply writers: there is still exactly one writer at a time per file.
   </details>

## Practice: refuse, stall, snapshot
<!-- bite: fbb9d30b-0dd7-4883-ac5e-870f315b0307 -->

1. Open two timeout-zero connections to one file. A: `BEGIN IMMEDIATE`, update the pot; B: try a write (predict code 5), then read (predict the old value). Commit A and read again.
2. Repeat the reader-stalls-commit dance: B reads inside a transaction, A updates and tries to commit, then B ends and A commits.
3. Switch a copy of the file to WAL and repeat the snapshot readings of worked example 3.
4. Run the savepoint sequence and the guarded takes of 3 and 99.

**Done when** you have produced code 5 twice for two different reasons, read the same snapshot value twice across a writer commit, kept ids [1, 2] through a savepoint rollback, and taken the pot from 9 to 6 with a 0-row refusal beside it.

## Before moving on
<!-- bite: 288e62de-3050-45b3-86cf-c057ad0ad5c1 -->

You are ready for the next note when you can, without looking:

- name the three locks and which commit needs which;
- predict code 5 for a second writer and for a stalled rollback-mode commit;
- state what a WAL snapshot freezes and what a savepoint keeps.

**Recap:** one writer per file, refused with code 5 (`database is locked`) when the seat is taken; readers read committed values under RESERVED, block commits under SHARED in rollback mode, and keep whole-transaction snapshots in WAL mode. Savepoints keep-or-drop single steps, and the guarded take decides by row count. Every interleaving here was run on scratch with two timeout-zero connections against library 3.51.2.

**Previous:** [[databases/engines/sqlite/04-indexes|04 — Indexes]].

**Next:** [[databases/engines/sqlite/06-how-it-stores-data|06 — How It Stores Data]]. The same file, opened up: pages, the rollback journal, and WAL checkpointing measured in bytes.

## Related
<!-- bite: 5ab1cf60-3216-44eb-b60c-db649dbe12f6 -->

- Theory counterparts: [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]] and [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]].
- Lookup: [[databases/sql-reference|SQL reference]] for transaction statements.

## About this lesson
<!-- bite: fef0146f-e437-410b-95cf-c61f51a9f0c7 -->

**Level:** Intermediate. Part of the SQLite subject. Covers `BEGIN IMMEDIATE` and deferred transactions, SHARED, RESERVED and EXCLUSIVE locks, the `SQLITE_BUSY` refusal at code 5, rollback-mode commit stalls, WAL snapshots, savepoint partial rollbacks, and guarded updates decided by row count. Every interleaving was run on scratch library 3.51.2 with two `timeout=0` Python connections to one file: the busy write and its 4616-byte journal, committed readings 12 then 11, the stalled commit settling at 9, the exclusive-lock read refusal, savepoint ids [1, 2], the guarded take from 9 to 6 beside a 0-row take of 99, and WAL snapshot readings 9, 9, then 7. Multi-process contention beyond these two-connection demos, and busy-timeout waiting behaviour under load, are queued for live runs rather than claimed.
