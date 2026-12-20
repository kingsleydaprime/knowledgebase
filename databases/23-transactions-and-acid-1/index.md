---
id: 32ce432e-feda-4666-a89d-8485d328a37e
---

# Transactions and ACID 1: Transactions and the Anomalies

**A transaction is a group of database changes that must all happen together or not at all, and ACID is the short name for the four promises it makes.**

## Before you start
<!-- bite: f47debb5-0de9-4d74-939a-17acb1ab5181 -->

You can already:

- Write `UPDATE` and `SELECT` statements, and run them in `psql` or from code.
- Explain what a row lock is in general terms: something that makes a second writer wait → [[os/06-concurrency-primitives|locks and races]] (helpful, not required).
- Run Python with `uv`, and have PostgreSQL 16 or later installed locally; the lab creates and deletes its own database, as in [[databases/12-b-trees-and-indexes-1/index|B-trees and indexes]].

After this lesson you will be able to:

1. Say what each letter of ACID guarantees, and which threat (a failure or a concurrent transaction) it guards against.
2. Recognise a dirty read, a non-repeatable read, a phantom, a lost update and write skew from a trace of two transactions.
3. Say what PostgreSQL's Read Committed, Repeatable Read and Serializable each prevent, and what they cost.
4. Fix a lost update four ways, and write the retry loop that Repeatable Read and Serializable require.

**Study route:** sections 1–4 build the vocabulary. Stop at the predictions in sections 5 and 7 and try them before reading on. Section 10 is the lab. The next lesson, MVCC, shows *how* PostgreSQL does all this.

## What a transaction and ACID is
<!-- bite: 18e120cc-92bb-45a8-8540-2730a1a0ff29 -->

You send money in a bank app — so what guarantees that the money leaving one account is the same money arriving in the other, even if the app crashes or two people act at once? The four promises are about being complete, valid, kept separate from other work and saved safely. The money leaving your account and arriving in the other one is one transaction.

![A transaction flow with one start and two endings: BEGIN starts the updates, COMMIT keeps every update, and ROLLBACK undoes every update.](../images/db2-08-transaction-flow.svg)

## Think of it like this
<!-- bite: 292d67ff-45dc-4d94-aa63-93f83b06515f -->

Two brothers share a money jar with £10 in it. Each wants to buy an £8 game. Each looks in the jar, sees £10, thinks "plenty", and goes off to the shop. Now they owe £6 they don't have. Each check was right when it was made; the problem is that both checked before either took the money. A grown-up could fix it by letting only one person near the jar at a time, or by making each brother check again just before taking the money. Databases offer both, and a range in between.

**Where the analogy stops working.** A family can afford to make one brother wait. A database with thousands of users can't make everyone wait their turn, so by default it lets transactions run side by side and only stops some of the collisions. Which collisions it stops is the *isolation level*, and the default stops fewer than most people assume.

## 1. Why this exists
<!-- bite: f1e6d00b-6b70-4cae-8dd3-5f1a1259eba1 -->

The shop has a gift-card balance. Checkout reads the balance, checks it covers the order, and writes the new balance. On a quiet day that's fine. During a sale, the same customer double-clicks "pay" and two requests run at once: both read £100, both see enough, and both write their own result. One deduction disappears, and nobody notices until the books don't balance. Nothing crashed and no error appeared, and a test with one user will never reproduce it. This lesson is about naming that kind of bug precisely, and choosing the database feature that prevents it.

## Terms used in this lesson
<!-- bite: e5d39322-02ce-42bb-ab6a-d31198926558 -->

1. **Transaction**: This is a group of database operations that succeed or fail as one unit, started with `BEGIN` and ended with `COMMIT` (keep everything) or `ROLLBACK` (undo everything).
2. **ACID**: This stands for atomicity, consistency, isolation and durability, the four guarantees a transaction makes.
3. **Atomicity**: This means a transaction's changes all happen or none do, even if it fails halfway.
4. **Consistency**: This means a transaction moves the database from one valid state to another, where "valid" is defined by its constraints, such as `CHECK (balance >= 0)`.
5. **Isolation**: This means concurrent transactions don't see each other's half-finished work. How much they're shielded from each other is the isolation level.
6. **Durability**: This means a committed change survives a crash.

## More terms used in this lesson
<!-- bite: f61d18cb-1ab0-4599-af3c-de338cb44d26 -->

7. **Isolation level**: This is a setting that chooses which interference between concurrent transactions is allowed. The standard ones are Read Uncommitted, Read Committed, Repeatable Read and Serializable.
8. **Snapshot**: This is the consistent picture of the database a statement or transaction reads from: everything committed before a certain moment, and nothing after.
9. **Anomaly**: This is a result that couldn't happen if the transactions had run one after the other.
10. **Serialization failure**: This is PostgreSQL refusing to complete a transaction because it can't make the result look as if transactions ran one at a time. The error code is `40001`, and the right response is to run the whole transaction again.
11. **Optimistic concurrency**: This means letting transactions proceed without locks, and detecting at write time whether someone else changed the data in between, usually with a version number.

## 2. What a transaction is
<!-- bite: 41cd9df7-8ad5-4383-91fb-50188be43806 -->

**A group of operations that succeed or fail together.**

```sql
BEGIN;
UPDATE accounts SET balance = balance - 100 WHERE id = 1;
UPDATE accounts SET balance = balance + 100 WHERE id = 2;
COMMIT;
```

**Either both updates happen or neither does.** No state exists where money left one account and didn't arrive at the other. In the lab, a transfer credits account 2 first, then the debit from account 1 fails its `CHECK (balance >= 0)`. After `ROLLBACK`, both balances are exactly what they were: not even the credit happened. After any error, PostgreSQL marks the transaction as aborted and accepts only `ROLLBACK`.

**The guarantee is against two different threats:**

- **Failures**: a crash, an error, a lost connection halfway through. Handled by **atomicity and durability**, through the write-ahead log → [[databases/29-durability-and-recovery-1|durability and recovery]].
- **Concurrency**: another transaction reading or writing the same data at the same time. Handled by **isolation**, and that's the rest of this lesson.

## Worked example 1: a transfer that fails halfway
<!-- bite: 0ac6ff5a-fef4-4a08-9d0c-03c83093b284 -->

**Formula.** A transaction is atomic: either every update commits, or the whole transaction rolls back and every balance returns to its start value. Check the total before and after.

**Knowns:** account 1 holds 100 and account 2 holds 50, a total of 150, with a `CHECK (balance >= 0)` on each account. The transfer credits account 2 by 150 first, then tries to debit account 1 by 150.

**Want:** both balances after the failed debit and rollback $= ?$

## Worked example 1 continued: a transfer that fails halfway
<!-- bite: 091aff5b-34f7-4f3a-a298-65f4f2b80851 -->

**Put in the values:** after the credit, the uncommitted state is $(100, 200)$. The debit would give account 1 a balance of $100 - 150 = -50$, which fails its check, so PostgreSQL aborts the transaction. Rollback undoes the credit too: the final balances are $\mathbf{(100, 50)}$, total $\mathbf{150}$, exactly as at the start. Not even the successful-looking credit happened.

![The failed transfer traced step by step: starting from accounts 100 and 50, crediting the second account by 150 is rolled back when the debit fails, ending again at 100 and 50.](../images/db2-08-atomic-transfer.svg)

## 3. The anomalies
<!-- bite: d7cd6cc3-68cf-4e19-b8d2-acf7d5ad8456 -->

**They're defined by what can go wrong when transactions interleave**, and isolation levels are defined in terms of them, so the names are worth knowing precisely.

1. **Dirty read**: reading data another transaction wrote but hasn't committed. **If it rolls back, you read something that never existed.**
2. **Non-repeatable read**: reading the same row twice in one transaction and getting different values, because another transaction committed a change in between.
3. **Phantom read**: running the same *query* twice and getting different **rows**, because another transaction inserted or deleted matching rows.

> **A non-repeatable read is about a row's *value* changing. A phantom is about the *set of rows* changing.** They're prevented by different mechanisms: row locks stop the first; range locks or snapshots stop the second.

## Lost update: read, compute, overwrite
<!-- bite: d0b0d8cf-45b8-44a9-a063-a32cc6d26366 -->

4. **Lost update**: two transactions read the same value, both change it, and the second write overwrites the first:

```text
T1: read balance = 100
T2: read balance = 100
T1: write balance = 100 - 10 = 90
T2: write balance = 100 - 20 = 80    ← T1's deduction is gone
```

## Write skew: valid alone, broken together
<!-- bite: bff91c72-cc44-43d9-8321-bdcbce9ae46d -->

5. **Write skew**: the subtle one, and the one that survives Snapshot Isolation:

```text
Rule: at least one doctor must be on call.
Currently: Alice and Bob are both on call.

T1: Alice checks: 2 on call, fine. She takes herself off call.
T2: Bob checks:   2 on call, fine. He takes himself off call.

Both commit. Zero doctors on call. Each transaction was valid on its own.
```

**Neither transaction changed a row the other one changed**: they read the same rows, but wrote *different* ones. **Snapshot Isolation allows this**, and it's why Serializable exists as a separate level.

## Worked example 2: the lost-update schedule
<!-- bite: 88906086-95b0-454f-b2b1-e2ec4178e88e -->

**Formula.** Run one at a time, the final balance is the start value minus both deductions. Interleaved as read-compute-write, the second write overwrites the first with a value computed from a stale read.

**Knowns:** a balance of 100. Transaction 1 reads 100, computes $100 - 10 = 90$ and writes 90. Transaction 2 reads 100 before transaction 1 commits, computes $100 - 20 = 80$ and writes 80.

**Want:** the final balance, against the one-at-a-time result $= ?$

## Worked example 2 continued: the lost-update schedule
<!-- bite: 48c0a72f-0e36-4c17-ac57-cf3e38082736 -->

**Put in the values:** one at a time the balance would be $100 - 10 - 20 = \mathbf{70}$. In the interleaved schedule transaction 2 writes its stale $\mathbf{80}$ last, so the final balance is **80** and transaction 1's deduction of 10 is lost, with no error anywhere. The reads were right; the writes were computed too early.

![The lost-update schedule on a balance of 100: both transactions read 100, the first writes 90 and commits, then the second writes its stale 80 so the final balance is 80.](../images/db2-08-lost-update.svg)

## Check your understanding
<!-- bite: b3e4b146-f18e-4e61-85dc-0d44468f5b26 -->

Attempt these without the note, then compare your reasoning with the answers.

1. <!-- q: mcq id="b03b7b1b" -->
   Which ACID guarantees protect against a crash halfway through a transaction? Choose all that apply.

   - [x] Atomicity
   - [ ] Isolation
   - [x] Durability
   - [ ] None of them

   <details><summary>Answer</summary>

   Atomicity and durability. The write-ahead log lets PostgreSQL undo an unfinished transaction and keep a committed one. Isolation protects against other transactions running at the same time. Consistency is kept by both, through constraints.

   </details>

2. <!-- q: mcq id="e0f6bab6" -->
   A transaction counts orders twice and gets 10, then 11, because another transaction inserted an order in between. Which anomaly is this?

   - [ ] Dirty read
   - [ ] Lost update
   - [x] Phantom read
   - [ ] Write skew

   <details><summary>Answer</summary>

   A phantom read: the set of rows matching the query changed. In PostgreSQL, Repeatable Read stops it, because the whole transaction reads one snapshot. (The SQL standard only requires Serializable to.)

   </details>

3. <!-- q: open id="28892e21" -->
   A balance is 100. Transaction A reads it, computes 80, and writes `SET balance = 80`. Transaction B meanwhile took 10 and committed 90. Why does `UPDATE … SET balance = balance - 20` avoid losing B's change when writing `80` doesn't?

   <details><summary>Answer</summary>

   The `UPDATE` reads the row's current value at the moment it changes it, while holding the row's lock, so it subtracts from 90 and leaves 70. Writing `80` uses a value read earlier, which is stale, so B's withdrawal vanishes.

   </details>

## Check your understanding: worked problems
<!-- bite: e467e5fb-741c-43ad-b742-d2673ccff672 -->

Trace each schedule on paper first, then open the answer. Fresh balances, same interleavings as the worked examples.

1. <!-- q: exact id="25229550" answer="200" -->
   A balance is 250. Transaction 1 reads 250, computes a deduction of 30 and writes 220, then commits. Transaction 2 had already read 250 before that commit, and writes its computed $250 - 50 = 200$. What is the final balance, and what would one-at-a-time have given?

   <details><summary>Answer</summary>

   200 here, against 170 one at a time. Transaction 2's stale write overwrites transaction 1's 30 deduction: $250 - 30 - 50 = 170$ would be correct, so the $\mathbf{200}$ loses 30 — worked example 2's schedule.

   </details>

2. <!-- q: exact id="36f0b30f" answer="500" -->
   Account 1 holds 300 and account 2 holds 200. A transfer of 400 credits account 2 first, then the debit from account 1 fails its balance check, and the transaction rolls back. What is the total of the two accounts afterwards?

   <details><summary>Answer</summary>

   500. Rollback undoes the credit with the failed debit, restoring $(300, 200)$, so the total is $300 + 200 = \mathbf{500}$ — worked example 1's atomicity with fresh amounts.

   </details>

## Before moving on
<!-- bite: 2039ff6b-2c28-4a83-a296-407a2c2919ab -->

You can say what a transaction guarantees and name an anomaly from its trace. **Next:** [[databases/24-transactions-and-acid-2/index|24 — Transactions and ACID 2: Isolation Levels and What They Cost]], which covers what each isolation level prevents and what it costs.

## Related
<!-- bite: c5175ac3-c3a5-4dad-b6fc-3821719e18a0 -->

- Previous: [[databases/22-join-algorithms-and-the-optimiser-3/index|22 — Join Algorithms and the Optimiser 3: Fixing Bad Plans, Pagination and the Lab]] — how queries are combined and planned before transactions enter.
- [[databases/26-mvcc-and-concurrency-control-1/index|MVCC and concurrency control]]: how isolation is actually implemented
- [[databases/29-durability-and-recovery-1|Durability and recovery]]: the A and D of ACID
- [[architecture/04-distributed-systems/04-consistency-models|Consistency models]]: the same problem across machines
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: d72b21e8-65f8-42e5-9d86-c45313f81112 -->

**Level:** Intermediate → Advanced. **Covers:** What a transaction is, and the anomalies two transactions can cause, the lost update and write skew among them.
