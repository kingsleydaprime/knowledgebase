---
id: 5913c7ab-dff7-4d51-a0f1-f40ee55db075
---

# Transactions and Concurrency

**A transaction in PostgreSQL is a group of statements that succeeds or fails as one unit, begun with `BEGIN` and ended with `COMMIT` or `ROLLBACK`, and concurrency control is the set of rules deciding what one transaction may see of another's unfinished or finished work.**

## Before you start
<!-- bite: 9a4e2fb9-d9ff-4e78-88cb-4bf373f72a20 -->

You need:

- the seeded `dishes` table from [[databases/engines/postgresql/04-indexes|04 — Indexes]], with dish 4 (Suya platter) reset to 12 portions for the experiments;
- two terminal windows, or two `psql` sessions, open on the same database at once. Concurrency cannot be studied in one window;
- the theory counterparts [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]] and [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]] for why snapshots exist. This lesson is the PostgreSQL behaviour: the four levels as actually offered, and the exact errors.

**After this lesson you will be able to:**
1. demonstrate a non-repeatable read under Read Committed and its absence under Repeatable Read;
2. reproduce write skew under Repeatable Read and its refusal under Serializable;
3. force and read a deadlock, and prevent one by locking rows in id order;
4. take the last portions with a guarded `UPDATE ... RETURNING` inside a transaction, and retry a serialization failure whole.

**How to study it:** run the two sessions side by side with the pauses written in. Interleaving is the experiment; typing faster changes the result.

## What transactions and concurrency in PostgreSQL are
<!-- bite: 10b17ea6-b71f-4cc6-92e8-8418f108fa74 -->

Two terminals read the same 12 portions of suya, so what does each isolation level let the second writer see, change, or be refused? PostgreSQL never makes readers wait for writers: MVCC, multi-version concurrency control, keeps old row versions alive so a reader sees the row as of its snapshot while a writer creates a new version. The four isolation levels then choose how much of that freedom to give up: Read Uncommitted (here, still Read Committed behaviour), Read Committed, Repeatable Read and Serializable.

## Think of it like this
<!-- bite: 8ded34af-18df-42c4-a9f9-9881202933d0 -->

Think of the pot of portions with two attendants. Each attendant takes orders against the count as of the moment they look, and writes a new count nobody else can half-read. The levels decide how fresh each look is: every question gets new eyes (Read Committed), or the attendant keeps one notebook page for the whole shift (Repeatable Read), or the management checks whether the two shifts' decisions can coexist at all (Serializable).

**Where the picture stops working.** Attendants can be asked to wait. PostgreSQL's Serializable does not wait and negotiate; it lets both work, then aborts one whole transaction at commit time if the interleaving cannot be serialised. The abort is the mechanism, and retrying is your job.

## Where we stopped
<!-- bite: e1b11f98-8a0b-4967-b495-e40b4eb49ed0 -->

[[databases/engines/postgresql/04-indexes|Lesson 04]] ended with plans over the big copies and the small seeded tables untouched by cost questions. This lesson returns to the seeded `dishes` table and puts two sessions on it: dish 4 with 12 portions of Suya platter, dishes 1 and 5 available for the write-skew experiment.

## Terms used in this lesson
<!-- bite: 394448a9-f720-403c-accd-349735f2f0af -->

1. **Transaction**: This is a group of statements treated as one unit: either all of its changes commit, or none do. `BEGIN`, `COMMIT` and `ROLLBACK` delimit it.
2. **Snapshot**: This is the database state as of one moment, the set of committed versions a transaction's reads can see. Read Committed takes a new snapshot per statement; the stricter levels take one per transaction.
3. **MVCC**: This stands for multi-version concurrency control. Writers create new row versions instead of overwriting in place, so readers keep seeing their snapshot's version without blocking.
4. **Row lock**: This is the exclusive hold a writer takes on a row it updates or selects with `FOR UPDATE`, released at commit. Other writers to that row wait.
5. **Serialization failure**: This is the abort PostgreSQL raises, SQLSTATE 40001, when a transaction's interleaving cannot be equivalent to any one-at-a-time order. The whole transaction must be retried.
6. **Deadlock**: This is a cycle of waits: each transaction holds a row the other wants. PostgreSQL detects the cycle and aborts one transaction with `deadlock detected`.

## 1. The default: Read Committed, fresh eyes per statement
<!-- bite: 4a0bf8d6-6830-4b18-b22b-e2b62f19b51f -->

Session A reads portions, session B changes and commits them, session A reads again inside its still-open transaction:

```sql
-- Session A
BEGIN;
SELECT portions_left FROM dishes WHERE id = 4;   -- 12

-- Session B
BEGIN;
UPDATE dishes SET portions_left = 10 WHERE id = 4;
COMMIT;

-- Session A, same transaction
SELECT portions_left FROM dishes WHERE id = 4;   -- 10 on scratch
COMMIT;
```

This is the non-repeatable read: the same query in one transaction answered 12 and then 10. Read Committed is PostgreSQL's default and the right default for most service work, as the backend lessons rely on guarded updates rather than snapshot promises. The guarded form folds check and change into one statement:

```sql
UPDATE dishes
SET portions_left = portions_left - 3
WHERE id = 4 AND available AND portions_left >= 3
RETURNING id, price_naira, portions_left;
```

From 9 portions on scratch, taking 3 returned the row at 6 left; asking for 99 returned 0 rows and changed nothing. That one-statement guard is why last-plate work needs no exotic isolation level.

## 2. Repeatable Read: one snapshot, and a refusal on write
<!-- bite: f9f8e4dc-972c-4f12-bd07-ccecf80ba1f6 -->

The same interleaving with `BEGIN ISOLATION LEVEL REPEATABLE READ` in session A: both reads answer 12, because the snapshot was fixed at the first statement. The surprise is the write: updating the row B already changed makes PostgreSQL raise, in the author's verbose scratch run:

```text
ERROR:  40001: could not serialize access due to concurrent update
```

The transaction is then aborted and must be rolled back and retried as a whole. Repeatable Read in PostgreSQL is stronger than its name in some engines: it notices the concurrent update at write time instead of silently overwriting.

## 3. Write skew, and what Serializable adds
<!-- bite: 922a1fc2-166e-4b2f-b089-ee150501ae44 -->

Two dishes, one rule: at least one of Jollof rice (1) and Fried rice (5) must stay available. Each transaction checks the other dish is available, then marks its own dish unavailable. Under Repeatable Read both commit, on scratch: the check read a snapshot where the other dish was available, and the writes touched different rows, so no rule fired. The menu ends with both unavailable and the rule broken. This shape has a name, write skew, and it is the classic hole in snapshot isolation.

Under Serializable, the same interleaving aborts the second transaction. Scratch answered:

```text
ERROR:  could not serialize access due to read/write dependencies among transactions
DETAIL:  Reason code: Canceled on identification as a pivot, during write.
HINT:  The transaction might succeed if retried.
```

One dish stayed available and the rule held. Serializable does not make the work faster or simpler; it makes the interleaving equivalent to some one-at-a-time order, and charges you retries to keep the bargain.

## 4. Deadlocks and the id order cure
<!-- bite: 674df6c7-7d46-4ae6-89f9-bd875d3d6b97 -->

Transaction A updates dish 1, then dish 5. Transaction B updates dish 5, then dish 1. Each holds one row and waits for the other's. PostgreSQL's detector found the cycle and aborted B on scratch:

```text
ERROR:  deadlock detected
DETAIL:  Process 119 waits for ShareLock on transaction 782; blocked by process 121.
Process 121 waits for ShareLock on transaction 783; blocked by process 119.
```

Process numbers vary; the words do not. The cure is dull and complete: lock rows in the same global order everywhere, here ascending `id`, so the second transaction waits at the first row instead of forming a cycle. Sorting batch updates by id is the application-side habit, and [[databases/engines/postgresql/10-from-a-backend|lesson 10]] returns to it.

## Worked example 1: Read Committed sees the new count mid-transaction
<!-- bite: 3bd1d792-2d1f-448d-b879-120a72f2d2aa -->

**Formula.** Read Committed snapshot rule: each statement sees all transactions committed before that statement began, $=$ start-of-statement visibility.

**Knowns:** portions start at 12. Session A reads (12). Session B commits a change to 10. Session A reads again.

**Want:** A's second reading $= ?$

## Worked example 1 continued: Read Committed sees the new count mid-transaction
<!-- bite: e0fb59b1-77cf-44cc-b326-ed32964278a4 -->

**Put in the values:**

- First read, before B commits: $\mathbf{12}$.
- B commits portions $= 10$ in between.
- Second read, a new statement, a new snapshot: $\mathbf{10}$.

Scratch confirmed the trace 12, then 10, then 10 after commit. The same-statement-twice test is the definition: if the answer can change between statements inside one transaction, you are in Read Committed.

![Read committed takes a fresh snapshot for every statement: the second read in one transaction sees the committed 10.](images/pg-05-rc-snapshot.svg)

## Worked example 2: Repeatable Read holds the snapshot, then refuses the write
<!-- bite: e2e10972-fa1d-4d7d-b728-fb87cc63de6c -->

**Formula.** One snapshot per transaction: every read sees the state at snapshot time; a write to a row changed after the snapshot raises the serialization failure.

**Knowns:** portions 12 at A's snapshot. B commits 9. A reads twice, then updates the same row.

**Want:** A's three outcomes $= ?$

## Worked example 2 continued: Repeatable Read holds the snapshot, then refuses the write
<!-- bite: abd8d9f2-5435-4e53-bf87-e40491e1dfcf -->

**Put in the values:**

- First read: $\mathbf{12}$.
- Second read, after B's commit of 9: still $\mathbf{12}$, because the snapshot did not move.
- Update of the same row: **refused**, `40001: could not serialize access due to concurrent update` on scratch in verbose mode.
- Final stored value after rollback: $\mathbf{9}$, B's commit.

The refusal is protective, not a bug: applying A's decrement to a row A never saw would silently overwrite B. The correct response is to roll back, re-read at a fresh snapshot, and redo the work, which is exactly the retry loop [[databases/engines/postgresql/10-from-a-backend|lesson 10]] writes for applications.

![Repeatable read keeps one snapshot: both reads show 12, and the later update is refused with 40001.](images/pg-05-rr-snapshot.svg)

## Worked example 3: write skew under both stricter levels
<!-- bite: eecfedb6-3281-4973-a50f-7b0d1eb606ae -->

**Formula.** Rule: at least one of dishes 1 and 5 available. Each transaction: read the other's flag, then clear its own. Outcome depends on whether read-write dependencies between the transactions are checked.

**Knowns:** both dishes available at the start. Interleaving: each reads the other available, A clears dish 1 and commits, then B clears dish 5.

**Want:** final flags under Repeatable Read and under Serializable $= ?$

## Worked example 3 continued: write skew under both stricter levels
<!-- bite: 68a7d3d8-32ab-42f8-bab2-6d89dd8d5649 -->

**Put in the values:**

- Under Repeatable Read, B's write touches a different row from A's, and its snapshot still shows dish 1 available, so B commits. Final: dish 1 $\mathbf{false}$, dish 5 $\mathbf{false}$. The rule is broken with no error anywhere.
- Under Serializable, the same commit is identified as a pivot in a read-write dependency cycle and refused: `could not serialize access due to read/write dependencies among transactions`, with the hint that the transaction might succeed if retried. Final: dish 1 $\mathbf{false}$, dish 5 $\mathbf{true}$. The rule holds.

Scratch produced both outcomes with the same statements, differing only in the `BEGIN` line. That is the whole justification for Serializable's cost: it is the level that sees this bug.

![Write skew compared: Repeatable Read lets both dishes end unavailable; Serializable refuses the second commit.](images/pg-05-write-skew.svg)

## Worked example 4: the deadlock, and the id order cure
<!-- bite: c489e8d3-4016-4aa8-a01f-fdda7d442b51 -->

**Formula.** A cycle needs two holds and two waits: A holds row 1 and wants row 5 while B holds row 5 and wants row 1, so neither can ever move. Ordering every lock by ascending id removes the second hold-then-wait shape.

**Knowns:** transaction A updates dish 1, then dish 5. Transaction B updates dish 5, then dish 1, paused between steps so both holds exist at once.

**Want:** the outcome unordered, then ordered $= ?$

## Worked example 4 continued: the deadlock, and the id order cure
<!-- bite: d7331703-c37d-4908-bc9c-7ec254331543 -->

**Put in the values:**

- Unordered: A holds dish 1, B holds dish 5, A waits for 5, B waits for 1. The cycle closes, and PostgreSQL aborts one transaction. Scratch answered B with `ERROR:  deadlock detected`, naming both processes (numbers vary).
- Ordered: both transactions take dish 1 first. B waits at dish 1 until A commits, then proceeds. No cycle, no abort, one wait.

The guarded take from section 1 is the other half of everyday safety: from 9 portions, taking 3 returned the row at 6 left, and taking 99 returned 0 rows with nothing changed. Ordering plus guarding is the whole concurrency toolkit most services need, before Serializable's retries enter the picture.

![Unordered locking forms a cycle and one transaction is aborted; locking in id order lets the second wait and finish.](images/pg-05-deadlock-order.svg)

## Common pitfalls
<!-- bite: f0e5156f-c1d0-4c4d-b4ff-14099645f311 -->

1. **Reading, deciding, then writing in separate statements under Read Committed.** Between the read and the write, the row can change. Guard in the `UPDATE` itself, as example 4 does.
2. **Catching a serialization failure and committing anyway.** The transaction is aborted; retry the whole unit of work at a fresh snapshot, or not at all.
3. **Updating rows in whatever order the caller supplied.** Opposite orders deadlock. Sort by id before locking a batch.
4. **Holding a transaction open across human time.** An idle transaction holds its snapshot and its locks, and blocks vacuum from cleaning versions. [[databases/engines/postgresql/09-operating-it|Lesson 09]] shows the query that finds it.
5. **Assuming Repeatable Read prevents write skew.** It does not, by construction: disjoint writes are invisible to each other's snapshots. Only Serializable checks the dependencies.
6. **Using `SELECT ... FOR UPDATE` without remembering it waits.** The wait is the point, but an unbounded wait is a hang. [[databases/engines/postgresql/09-operating-it|Lesson 09]] covers `lock_timeout` as the seatbelt.

## Limits: where isolation levels bend
<!-- bite: 0e3228ca-4a43-4eb6-973a-1d40956c21f5 -->

- **Read Uncommitted is accepted and ignored here.** PostgreSQL parses it and runs Read Committed; there is no dirty-read level to choose. Do not design against it.
- **Serializable costs retries under contention.** Pivot aborts are correct behaviour, and a hot row can make retries frequent. Measure before paying.
- **Snapshots age.** A long Repeatable Read transaction pins old versions alive and stalls cleanup, which [[databases/engines/postgresql/06-how-it-stores-data|lesson 06]] shows as retained dead tuples.
- **Isolation is per transaction, not per app.** One Serializable summary does not protect a Read Committed order path next to it. Choose per unit of work.

## Check your understanding
<!-- bite: acd478f5-55b9-4b3e-8e48-4da9620b0bfb -->

Try each one before you open the answer. Assume two sessions, A and B, on dish 4.

1. <!-- q: mcq id="7ad920b9" -->
   Under Read Committed, A reads 12 portions, B commits 10, A reads again in the same transaction. What does A see?

   - [ ] 12, its snapshot value
   - [x] 10, a fresh snapshot for the new statement
   - [ ] An error
   - [ ] It waits until A commits

   <details><summary>Answer</summary>

   10. Read Committed takes its snapshot per statement, which is the non-repeatable read from worked example 1.
   </details>

2. <!-- q: exact id="20406732" answer="40001" -->
   A Repeatable Read transaction updates a row changed after its snapshot. Which SQLSTATE does PostgreSQL raise?

   <details><summary>Answer</summary>

   40001, printed by scratch in verbose mode as `could not serialize access due to concurrent update`.
   </details>

3. <!-- q: open id="150accb0" -->
   Why does write skew survive Repeatable Read but not Serializable?

   <details><summary>Answer</summary>

   Model answer: each transaction's read is true in its own snapshot, and the writes touch different rows, so snapshot checks pass. Serializable additionally tracks read-write dependencies between the transactions and aborts the pivot when they cycle.
   </details>

4. <!-- q: exact id="0d95e32c" answer="0" -->
   The guarded take tries to take 99 portions from a dish holding 6. How many rows does the `UPDATE ... RETURNING` return?

   <details><summary>Answer</summary>

   0 rows, and nothing changes. The guard `portions_left >= 99` is false, as in worked example 4.
   </details>

5. <!-- q: mcq id="dffb631e" -->
   Two transactions update dishes 1-then-5 and 5-then-1. The cure that removes the cycle is:

   - [ ] Raising the isolation level
   - [ ] Adding indexes first
   - [x] Locking rows in the same order, by ascending id, everywhere
   - [ ] Committing faster in code comments

   <details><summary>Answer</summary>

   One global locking order. The second transaction then waits at the first row instead of holding the second and forming a cycle.
   </details>

## Check your understanding: worked problems
<!-- bite: bfce603d-c719-4686-9014-bab5fd48d9f1 -->

Two-session traces, fresh numbers. Answer with what each session sees.

1. <!-- q: exact id="b0d72e80" answer="7" -->
   A at Repeatable Read snapshots portions 7. B commits 5. A reads again. What does A read?

   <details><summary>Answer</summary>

   7. The snapshot does not move under Repeatable Read, exactly as 12 stayed 12 in worked example 2.
   </details>

2. <!-- q: open id="86dac405" -->
   Write the guarded statement that takes 2 portions of dish 1 and returns the new count, refusing silently when fewer remain.

   <details><summary>Answer</summary>

   Model answer: `UPDATE dishes SET portions_left = portions_left - 2 WHERE id = 1 AND available AND portions_left >= 2 RETURNING id, portions_left;`. Zero rows back means the take was refused.
   </details>

3. <!-- q: exact id="212f4780" answer="false" -->
   Under Serializable, A clears dish 1's availability and commits. B, which read dish 1 as available, tries to clear dish 5 and is aborted as the pivot. What is dish 5's availability after both attempts?

   <details><summary>Answer</summary>

   true. B's transaction was refused whole, so its write never landed, as in worked example 3.
   </details>

4. <!-- q: open id="463301d3" -->
   Your retry loop catches SQLSTATE 40001 from a Serializable transaction. What must it re-run: the failed statement alone, or the whole transaction?

   <details><summary>Answer</summary>

   Model answer: the whole transaction, from `BEGIN`, because the aborted transaction's snapshot and reads are gone. Re-running one statement inside the aborted transaction only earns the `current transaction is aborted` error.
   </details>

## Practice: two terminals, four experiments
<!-- bite: 803b7848-ad3d-4384-813b-3b2d6072e260 -->

1. Reset dish 4 to 12 portions. Run the Read Committed trace, then the Repeatable Read trace, with a pause between sessions' steps. Record each reading.
2. Run the write-skew interleaving under Repeatable Read, confirm both dishes unavailable, reset both to available, then run it under Serializable and confirm the pivot error and one dish still available.
3. Force the deadlock with opposite update orders. Read the error, roll back, and re-run with both transactions locking in id order.
4. Finish with the guarded take: from 9, take 3 (expect 6 back), then 99 (expect 0 rows).

**Done when** your notes show 12-then-10 under Read Committed, 12-then-12-then-40001 under Repeatable Read, both-false becoming one-false-one-true across the two stricter levels, one `deadlock detected`, and the guarded take returning 6 then nothing.

## Before moving on
<!-- bite: 08f9df98-dcc2-4150-b5f8-8287138b2ad5 -->

You are ready for the next note when you can, without looking:

- narrate both snapshots across a two-session trace;
- say why write skew passes Repeatable Read and fails Serializable;
- order batch locks by id and retry 40001 whole.

**Recap:** Read Committed refreshes per statement, Repeatable Read fixes one snapshot and refuses conflicting writes with 40001, Serializable additionally aborts dependency pivots, and ordering locks by id removes deadlock cycles. The guarded update remains the everyday tool that needs none of this drama.

**Previous:** [[databases/engines/postgresql/04-indexes|04 — Indexes]].

**Next:** [[databases/engines/postgresql/06-how-it-stores-data|06 — How It Stores Data]]. Underneath the snapshots: heap pages, versions, the write-ahead log, and the vacuum that reclaims them.

## Related
<!-- bite: 9b83cdc0-a3a9-45e7-8db5-77fc35ad5ded -->

- Theory counterparts: [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]] and [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]].
- Application version: [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] for the guarded update inside a service transaction.
- Next in this subject: [[databases/engines/postgresql/06-how-it-stores-data|06 — How It Stores Data]].

## About this lesson
<!-- bite: 5302cc11-1fee-48fe-9f8d-08fd0d04524d -->

**Level:** Intermediate. Part of the PostgreSQL subject. Covers the four isolation levels as PostgreSQL offers them, per-statement versus per-transaction snapshots, the Repeatable Read concurrent-update refusal (verified SQLSTATE 40001 in verbose mode on scratch), write skew and the Serializable pivot abort, deadlock detection texts, and the guarded `UPDATE ... RETURNING`. Every trace was run with two interleaved `psql` sessions against scratch PostgreSQL 16.14: 12 to 10 under Read Committed, 12 and 12 then refusal under Repeatable Read ending at the other session's 9, both-unavailable versus pivot-refused write skew, one deadlock abort, and the guarded take from 9 to 6 then 0 rows. Lesson commands pin `postgres:17`; session timings in your runs will differ, the outcomes should not.
