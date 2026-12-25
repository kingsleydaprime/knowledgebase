---
id: d631779d-0ee8-4de4-8ddb-ecbb4cdc27b1
---

# Transactions and Concurrency

**A transaction in InnoDB is a set of statements the engine treats as one unit with a consistent snapshot for ordinary reads, record locks for writes, and a commit point where the unit becomes durable.**

## Before you start
<!-- bite: 71017f23-de4a-4be5-a6de-66bb3d861847 -->

You need:

- the seeded `dishes` table from [[databases/engines/mysql/04-indexes|04 — Indexes]], with dish 4, Suya platter, standing at 12 portions for the experiments;
- the theory counterparts [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]] and [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]] for what a transaction promises. This lesson teaches InnoDB's own defaults, snapshots and locks, and links back instead of repeating the theory.

**After this lesson you will be able to:**
1. state MySQL's autocommit default and begin, commit and roll back an explicit transaction;
2. say why InnoDB's default isolation level differs from PostgreSQL's, and what each level does to consistent reads;
3. distinguish a snapshot read from a locking read, and predict the modelled schedules for both;
4. explain gap locks in one sentence, and run the deadlock-and-retry discipline in the right order.

**How to study it:** run the two-session traces in two terminals, predicting each reading before you switch windows. This subject was written without a MySQL server, so the schedules below are modelled in Python and the terminal traces are queued for the first live run — the discipline of predicting first is the lesson either way.

## What transactions and concurrency in MySQL are
<!-- bite: d4be8a33-fc35-4ff7-b448-b728feb00ac2 -->

InnoDB lets two sessions read the same pot of portions at once, so which reads see a snapshot, which reads lock, and what stops two rush-hour orders taking the last plate twice? Ordinary `SELECT` statements take consistent reads: they read a snapshot of committed data as of a point the isolation level chooses, and they do not lock the rows they read. Writes and explicit locking reads — `SELECT ... FOR UPDATE` foremost — take current reads: the latest committed version, held under lock until the transaction ends. That split, snapshot reads that never wait against current reads that always lock, is the whole InnoDB concurrency story in one line.

## Think of it like this
<!-- bite: bad42ffa-5131-4cf5-95ca-f21d2acedab9 -->

Think of two cashiers at Mama Put's pass, each with a notepad. Session A's notepad shows the portions board as it stood when A started reading; session B can still chalk a new number on the board, and A's notepad does not change. But the moment A reaches for the last plate to promise it to a customer, A puts a hand on that plate — a lock — and B's hand waits until A commits or walks away.

**Where the picture stops working.** Notepads in the picture update on a schedule you choose. InnoDB's snapshot timing is set by the isolation level and the first consistent read, and locking reads ignore the notepad entirely and read the board. Which notepad behaviour you get is exactly the four-level table in section 2.

## Where we stopped
<!-- bite: 6a72d6d0-bb16-43a8-b365-08cce363a995 -->

[[databases/engines/mysql/04-indexes|Lesson 04]] ended with plan shapes over the big copy and the small seeded tables untouched by contention. This lesson returns to the seeded `dishes` table and puts two sessions on it: dish 4 with 12 portions of Suya platter ready to be promised twice by two rush-hour terminals. The seeded `orders` table's customer 3 keys will serve as the gap-lock territory.

## Terms used in this lesson
<!-- bite: 7ffeba0c-7404-4d52-a8dd-13d7d93a91de -->

1. **Autocommit**: This is the session setting, on by default, under which every statement commits as its own transaction unless an explicit transaction block is open. Read it with `SHOW VARIABLES LIKE 'autocommit'`.
2. **Consistent read**: This is an ordinary `SELECT` reading a snapshot of committed versions, without locking the rows it touches. Writers are never blocked by it.
3. **Current read**: This is a read of the latest committed version, taken by writes and locking reads, with locks held to commit or rollback. `FOR UPDATE` is the explicit spelling.
4. **Gap lock**: This is InnoDB's lock on the space between index records in a searched range. Under the default isolation level it is what stops a phantom insert landing inside a range another transaction has locked by reading.
5. **Deadlock**: This is a cycle of waits, detected by InnoDB, where the engine rolls back a chosen victim transaction and reports an error instead of waiting forever. The victim's work is gone; retrying is the application's job.

## 1. Autocommit, explicit blocks, and the DDL exception
<!-- bite: b0b8f896-3a3a-4742-9264-094b9995d9c3 -->

By default each statement is its own transaction: send an `INSERT`, it commits before the reply returns. An explicit block changes that for its duration:

```sql
START TRANSACTION;
UPDATE dishes SET portions_left = portions_left - 3 WHERE id = 4;
COMMIT;
```

`BEGIN` spells the same start. `ROLLBACK` undoes everything since the start, and a savepoint names a smaller undo point inside the block — `SAVEPOINT name`, `ROLLBACK TO SAVEPOINT name`, `RELEASE SAVEPOINT name` — for the risky middle step of a long unit of work. Turning autocommit off for a session, `SET autocommit = 0`, makes every statement join an open transaction until an explicit `COMMIT`, which is convenient in scripts and a trap in servers: a forgotten commit leaves locks held indefinitely.

One exception must be burned in before any migration work: DDL statements cause an implicit commit in MySQL. A migration that mixes schema change and data change inside one supposed transaction is not atomic, however the code reads. [[databases/engines/mysql/10-from-a-backend-1|Lesson 10]] builds its migration discipline on exactly that fact.

## 2. The four isolation levels, InnoDB's way
<!-- bite: 5c1009cd-b99c-4521-a8da-e304383b5a92 -->

Settings spell the level per session or per transaction: `SET SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED`, and its three siblings. The textbook table, with InnoDB's defaults bold in effect:

- **READ UNCOMMITTED**: reads see other sessions' uncommitted work. The lesson's one-line verdict is the reference's: almost never use it.
- **READ COMMITTED**: each statement reads a fresh snapshot of committed data. This is PostgreSQL's default, and not InnoDB's.
- **REPEATABLE READ**: InnoDB's default. In the usual teaching model, the transaction's consistent-read snapshot is established at its first consistent read and reused until the transaction ends, so repeated reads agree. Locking reads and writes still take current reads of the latest committed data.
- **SERIALIZABLE**: reads take shared locks as if they were locking reads, trading concurrency for the strongest guarantee.

For ranges, the default level adds the behaviour this lesson's third example models: a locking read over a searched index range under REPEATABLE READ takes next-key locks — the record lock plus a lock on the gap before it — which is what blocks a phantom row from being inserted into the searched range mid-transaction. Under READ COMMITTED most gap locks are not taken, with duplicate-key checking among the exceptions. The reference's shorthand that phantom rows survive "in some edge cases" at the default level is not carried into this lesson as written: the next-key mechanism is the precise claim, and its exact edges are queued for the live traces.

## 3. Locking reads, queues and waits
<!-- bite: bc7bc736-acb1-421c-85a8-ef90f0b75d45 -->

Two spellings take locks on purpose. `SELECT ... FOR UPDATE` takes an exclusive lock on the rows it reads; `SELECT ... LOCK IN SHARE MODE` takes a shared lock that lets fellow holders read while blocking writers. The guarded take from the seeded table needs no explicit lock at all, because a single `UPDATE` is atomic — the guard and the decrement land together:

```sql
UPDATE dishes
SET portions_left = portions_left - 3
WHERE id = 4 AND portions_left >= 3;
```

For job queues, the reference's favourite spelling earns its place: append `FOR UPDATE SKIP LOCKED` to a claim query and each worker takes a different pending row instead of queueing behind the first. Its sibling `NOWAIT` fails immediately when the lock is held, trading a wait for an error the caller can route elsewhere. Both are textbook InnoDB spellings in the 8 line; their exact error shapes in a live trace are queued. A lock waiter is bounded by `innodb_lock_wait_timeout`, whose textbook default is 50 seconds, after which the waiting transaction is rolled back with a lock-wait error — a setting [[databases/engines/mysql/09-operating-it|lesson 09]] reads from the ledger rather than trusts from memory.

## 4. Deadlocks: detected, victimised, retried whole
<!-- bite: 6ba1e59e-58e9-41e2-b7d3-a51688a2afc6 -->

When two transactions lock in opposite orders, each can end up holding what the other wants. InnoDB detects the cycle, chooses a victim, rolls it back and reports deadlock error 1213. The application contract is non-negotiable: catch that error, roll back, and retry the whole transaction from its first statement, with a small growing pause between attempts. Retrying only the failed statement is wrong, because the victim's earlier statements in the transaction were rolled back with it.

Prevention is cheaper than retry: lock rows in a consistent order — by primary key, say — in every code path that touches more than one row, so cycles cannot form. And keep transactions short: every open transaction holds its locks and its snapshot, and both have prices [[databases/engines/mysql/06-how-it-stores-data|lesson 06]] itemises.

## Worked example 1: snapshot reads at two levels, modelled
<!-- bite: 7cc290fd-9ac7-4d95-bed6-b5f501d81d71 -->

**Formula.** A consistent re-read returns the snapshot's value at the level's snapshot moment: under the modelled REPEATABLE READ schedule it is the first-read value both times; under READ COMMITTED each statement takes a fresh snapshot.

**Knowns:** session A reads dish 4 at 12 portions. Session B then takes 3 portions and commits, leaving 9 committed. Session A reads again by plain `SELECT`.

**Want:** A's two readings at each level $= ?$

## Worked example 1 continued: snapshot reads at two levels, modelled
<!-- bite: 1b3c4ef2-51b0-4933-bdbc-7f71279d44e9 -->

**Put in the values:**

- REPEATABLE READ model: A reads $\mathbf{12}$, B commits the change to 9, A re-reads $\mathbf{12}$ — the snapshot from its first consistent read.
- READ COMMITTED model: A reads $\mathbf{12}$, B commits, A's next statement re-reads $\mathbf{9}$ — a fresh snapshot per statement.

The model asserts both reading pairs as schedule arithmetic. The live traces — two terminals stepped in just this order — are queued, with one sophistication flagged for them: if A writes instead of reading, A's write is a current read and sees the latest committed 9 even at the default level, because locking reads ignore the notepad. Predict that wrinkle now and the live run holds no surprises.

![Modelled snapshot re-reads: REPEATABLE READ holds 12 in the model while READ COMMITTED moves to 9.](images/my-05-snapshot-reads.svg)

## Worked example 2: the guarded take, in one statement
<!-- bite: 069c2caf-d319-4e3a-826e-e7ec02fdc750 -->

**Formula.** A guarded update decrements only when the guard passes in the same atomic statement: rows affected is 1 when portions cover the take, and 0 when they do not.

**Knowns:** dish 4 stands at 12 portions. Two attempts follow, in sequence: take 3, then take 999. The statement is the section 3 `UPDATE` with its own take built into both places.

**Want:** portions after each attempt, and rows affected $= ?$

## Worked example 2 continued: the guarded take, in one statement
<!-- bite: 5f1c1085-4728-4332-b547-39a24631427c -->

**Put in the values:**

- Take 3 from 12: the guard $12 \ge 3$ passes, $\mathbf{1}$ row is affected, and portions become $12 - 3 = \mathbf{9}$.
- Take 999 from 9: the guard fails, $\mathbf{0}$ rows are affected, and portions stay $\mathbf{9}$.

No explicit lock, no read-then-write window: the statement either lands whole or not at all, which is why this guarded form, not a read followed by a write, is the lesson's take pattern. The model asserts the pair of outcomes arithmetically; a live run confirms the affected-row counts the server reports.

![The guarded take on Suya portions in the model: take 3 lands once, take 999 matches no rows.](images/my-05-guarded-take.svg)

## Worked example 3: the gap between customer 3's order keys
<!-- bite: 91659031-043f-47c7-b132-3937def351a2 -->

**Formula.** A locking read over an index range under the default level locks the searched records and the gaps around them. An insert whose key falls in a locked gap waits for the locking transaction to end.

**Knowns:** in the seed, customer 3's orders carry ids 4, 5 and 7. Session A takes a locking read over customer 3's orders. Session B tries to insert a new order row whose index key lands between A's searched keys.

**Want:** the key set, the gap territory, and B's outcome $= ?$

## Worked example 3 continued: the gap between customer 3's order keys
<!-- bite: 1934ddca-3d24-431d-a630-da03179c33df -->

**Put in the values:**

- Customer 3's seeded keys: $\mathbf{[4, 5, 7]}$.
- A locking read over that range models record locks on those keys plus next-key coverage of the gaps before them: between 4 and 5, between 5 and 7, and the edges of the searched range.
- B's insert into the locked territory $\mathbf{waits}$. When A commits, the locks release and B's insert proceeds.

This is a toy model of the mechanism, asserted as the key list plus the wait ordering; where exactly InnoDB draws next-key boundaries for a given query shape — which index the planner uses, whether the scan is forward or backward — is a live-trace question this lesson queues rather than settles. The business translation survives every edge case: at the default level, a range you have locked by reading cannot silently gain a phantom row underneath you.

![A modelled gap lock: session B's insert into the locked range waits until session A commits.](images/my-05-gap-lock.svg)

## Worked example 4: the deadlock, and the id-order cure
<!-- bite: 81445295-5c29-4f02-b67e-37b18f8ad0fa -->

**Formula.** Two transactions locking the same two rows in opposite orders form a wait cycle. The detector rolls back one victim, and the survivor proceeds. Locking both rows in the same order in both transactions makes the cycle impossible.

**Knowns:** transaction T1 locks dish 1, then wants dish 4. Transaction T2 locks dish 4, then wants dish 1. In the model the detector's victim is T2.

**Want:** the cycle, the victim's fate, and the cured order $= ?$

## Worked example 4 continued: the deadlock, and the id-order cure
<!-- bite: d0b4eab3-0587-450b-b6e3-96f77a5c9aaa -->

**Put in the values:**

- T1 holds dish 1 and waits for dish 4; T2 holds dish 4 and waits for dish 1: one cycle, $\mathbf{2}$ waiters.
- The model victim T2 is rolled back entirely — both its lock and its earlier work in the transaction are gone — and T1 proceeds.
- The cure: both transactions lock dish 1 first and dish 4 second. Whoever arrives second waits at the first lock instead of forming a cycle, and no victim is chosen.

The application half of the cure is the retry contract from section 4: on the deadlock error, rerun the whole transaction with a growing pause, at most a few times. The model's victim choice is illustrative — the live detector's choice is its own — but the contract does not depend on which victim it picks.

![Opposite lock orders form a modelled deadlock; locking in id order in both transactions removes the cycle.](images/my-05-deadlock-order.svg)

## Common pitfalls
<!-- bite: c0628576-d89e-4207-acf5-6e91dfcde1d9 -->

1. **Assuming a multi-statement unit committed atomically by default.** Under autocommit each statement commits alone, so a crash between the order insert and the payment insert leaves half a business transaction on disk. Open the block explicitly.
2. **Trusting a transaction around DDL.** Schema-changing statements commit implicitly. A migration that must be all-or-nothing needs the expand-contract discipline of [[databases/engines/mysql/10-from-a-backend-1|lesson 10]], not a transaction bracket.
3. **Expecting a plain SELECT to lock.** Consistent reads never lock and never wait. If the code needs the row held, it must say `FOR UPDATE` and end its transaction promptly.
4. **Retrying one statement after a deadlock.** The victim's whole transaction rolled back, including statements that reported success. Retry the unit, from `START TRANSACTION`, or the retry writes into a half-undone state.
5. **Leaving transactions open over coffee.** An idle open transaction holds its locks and pins its snapshot, blocking writers and delaying old-version cleanup. Short transactions are a correctness feature, not a style preference.
6. **Reaching for READ UNCOMMITTED to fix blocking.** Dirty reads trade a visible wait for invisible corruption. Fix the lock order, the transaction length or the level deliberately instead.

## Limits: where isolation levels bend
<!-- bite: b347dd4b-cb5f-4886-94d8-49fb8d2c0a35 -->

- **All of this is InnoDB.** A table on a legacy non-transactional engine ignores transactions, savepoints and isolation levels entirely, which is why [[databases/engines/mysql/02-modelling-the-data|lesson 02]] puts the engine in every statement.
- **Snapshot timing is a teaching model here.** The first-consistent-read moment and the exact gap boundaries of a given query shape are queued live traces; the level table's promises are the durable part.
- **Gap locks surprise at the default level.** Inserts into searched ranges wait in ways READ COMMITTED mostly avoids. If phantom-wait stalls appear in latency, the level choice per transaction is a measured decision, [[databases/engines/mysql/09-operating-it|lesson 09]]'s territory.
- **Deadlock victims are chosen by the engine.** The retry contract must work whoever is picked, including the transaction you most wanted to survive.

## Check your understanding
<!-- bite: 95166a96-42b9-44a2-93f4-dbfe790433d7 -->

Try each one before you open the answer. Assume two sessions, A and B, on dish 4 at 12 portions unless a question says otherwise.

1. <!-- q: mcq id="53537da4" -->
   What is InnoDB's default isolation level, and how does it differ from PostgreSQL's default?

   - [ ] READ COMMITTED in both
   - [x] REPEATABLE READ in InnoDB, READ COMMITTED in PostgreSQL
   - [ ] SERIALIZABLE in both
   - [ ] READ UNCOMMITTED in InnoDB

   <details><summary>Answer</summary>

   REPEATABLE READ is InnoDB's default; PostgreSQL defaults to READ COMMITTED. The practical difference is snapshot-per-transaction for consistent reads against fresh-per-statement.
   </details>

2. <!-- q: open id="99352f7b" -->
   Session A reads portions 12 by plain SELECT at the default level. Session B commits a take down to 9. Session A reads again by plain SELECT. What does A see in the model, and what changes if A writes instead?

   <details><summary>Answer</summary>

   Model answer: A sees 12 again, its consistent-read snapshot. If A writes, the write is a current read and meets the latest committed 9 under lock, ignoring the snapshot.
   </details>

3. <!-- q: mcq id="40799221" -->
   A claim query ends with `FOR UPDATE SKIP LOCKED`. What behaviour does it buy a job queue?

   - [ ] It reads uncommitted rows
   - [x] Each worker takes a different pending row instead of waiting behind the first locked one
   - [ ] It disables the transaction
   - [ ] It raises the isolation level

   <details><summary>Answer</summary>

   Locked rows are skipped, so concurrent workers claim different jobs in parallel. `NOWAIT` is the sibling that fails at once instead of skipping.
   </details>

4. <!-- q: exact id="fd0502f6" answer="9" -->
   Dish 4 stands at 12 portions. A guarded take of 3 lands. What remains?

   <details><summary>Answer</summary>

   9 portions, with one row affected, as in worked example 2.
   </details>

5. <!-- q: mcq id="028ff0dd" -->
   Your transaction is chosen as the deadlock victim halfway through five statements. What must the application do?

   - [ ] Re-run only the failed statement
   - [ ] Commit what remains and carry on
   - [x] Roll back (already done by the engine) and retry the whole transaction
   - [ ] Raise the lock wait timeout and retry the statement

   <details><summary>Answer</summary>

   The whole transaction. The victim's earlier statements were rolled back with it, so a single-statement retry would write into a half-undone unit.
   </details>

## Check your understanding: worked problems
<!-- bite: a1ecf10f-3867-4331-b277-2d39b97219f8 -->

Fresh schedules, same methods as the worked examples.

1. <!-- q: exact id="d01f9557" answer="5" -->
   Portions stand at 9 after a guarded take. A second guarded take of 4 lands. What remains?

   <details><summary>Answer</summary>

   5 portions, one row affected again, by the subtraction in worked example 2.
   </details>

2. <!-- q: open id="6c55691d" -->
   At READ COMMITTED in the model, session A reads 12, B commits down to 9, and A reads again. What are A's two readings, and which rule produces the second?

   <details><summary>Answer</summary>

   Model answer: 12 then 9. Each statement takes a fresh snapshot of committed data, so A's second statement sees B's committed take, per worked example 1.
   </details>

3. <!-- q: exact id="f88f68b4" answer="3" -->
   Under autocommit, a script sends three independent statements with no explicit transaction. How many commits does the server perform for them?

   <details><summary>Answer</summary>

   3 commits, one per statement. An explicit block would make it one commit at the end, and a DDL statement inside a block would force its own implicit commit in between.
   </details>

4. <!-- q: open id="06fe9970" -->
   Customer 1's seeded order keys are 1, 2 and 8. In the gap-lock model's terms, which gaps does a locking read over customer 1's range cover?

   <details><summary>Answer</summary>

   Model answer: the gaps before and between those keys — below 1, between 1 and 2, between 2 and 8, and above 8 within the searched range — by the next-key rule from worked example 3. Exact boundary drawing for a given query shape is a queued live trace.
   </details>

## Practice: two terminals, four experiments
<!-- bite: 41cdc7b2-526a-4fec-908d-2daa81424ba6 -->

1. Reset dish 4 to 12 portions. Run the snapshot trace at READ COMMITTED and at REPEATABLE READ, recording each reading.
2. Run the guarded take of 3, then the guarded take of 999, and record affected rows and remaining portions each time.
3. Hold a `FOR UPDATE` lock on customer 3's orders in terminal A, insert into the range from terminal B, and record the wait and its release on commit.
4. Force the opposite-order deadlock across dishes 1 and 4, record the victim and its error, then rerun both transactions in id order.

**Done when** your traces show the two snapshot behaviours side by side, the guarded outcomes 9-portions-then-unchanged, an observed insert wait released by commit, and a deadlock whose victim retried whole and succeeded.

## Before moving on
<!-- bite: c8413222-f8c8-4e15-8d7e-b68f2e87d862 -->

You are ready for the next note when you can, without looking:

- state the autocommit default and the DDL implicit-commit exception;
- separate consistent reads from current reads and name the default level;
- recite the deadlock contract: whole-transaction retry, consistent lock order.

**Recap:** InnoDB concurrency is snapshots for readers, locks for writers, next-key gap locks at the default REPEATABLE READ level, and a deadlock detector whose victim the application must be ready to rerun whole. The schedules in this lesson are asserted models; your two terminals are the live evidence.

**Previous:** [[databases/engines/mysql/04-indexes|04 — Indexes]].

**Next:** [[databases/engines/mysql/06-how-it-stores-data|06 — How It Stores Data]]. Pages, the buffer pool and the redo log underneath the locks you just took.

## Related
<!-- bite: 564f960c-4cb4-498e-84a7-4f8e546dff34 -->

- Theory counterparts: [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]] and [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]].
- The PostgreSQL counterpart [[databases/engines/postgresql/05-transactions-and-concurrency|05 — Transactions and Concurrency]] runs the same portions story at READ COMMITTED default with no gap locks; compare the defaults.
- Subject home: [[databases/engines/mysql/index|MySQL]].

## About this lesson
<!-- bite: 5f374c90-951b-470c-a97c-77a8d9b6b475 -->

**Level:** Intermediate. Part of the MySQL subject. Covers autocommit and explicit transaction blocks with savepoints, the DDL implicit-commit exception, InnoDB's four isolation levels with REPEATABLE READ as the default against PostgreSQL's READ COMMITTED, consistent against current reads, next-key gap locks in modelled form, `FOR UPDATE` and `LOCK IN SHARE MODE` locking reads, `SKIP LOCKED` queue claims and `NOWAIT`, the guarded single-statement take, lock-wait timeouts, and deadlock detection with whole-transaction retry. Written-not-run throughout: snapshot reading pairs, guarded-take outcomes, the customer-3 key set and the modelled deadlock victim are asserted schedules from `scripts/diagrams/db_engines_mysql.py`, and every two-terminal trace on the pinned `mysql:8` line is queued for the first live run. Folds section 12 of the former MySQL reference page, correcting its loose phantom-row shorthand into the next-key mechanism.
