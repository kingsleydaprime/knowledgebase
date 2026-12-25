---
id: e46220da-2707-44f9-9149-527cb9728556
---

# MVCC and Concurrency Control 1: How MVCC Works

**MVCC (multiversion concurrency control) is the common way a database lets many people read and change data at once: it keeps more than one version of a row, so readers see a steady picture while writers make changes.**

## Before you start
<!-- bite: cf31baa5-1c01-4869-99b1-533ec003d889 -->

You can already:

- Explain isolation levels, snapshots and serialization failures, and fix a lost update with `FOR UPDATE` → [[databases/23-transactions-and-acid-1/index|transactions and ACID]].
- Read an index-only scan's `Heap Fetches`, and say what the visibility map is for → [[databases/12-b-trees-and-indexes-1/index|B-trees and indexes]].
- Run Python with `uv`, and have PostgreSQL 16 or later installed locally.

After this lesson you will be able to:

1. Explain how a row version's `xmin` and `xmax` and a transaction's snapshot decide what that transaction sees, and why readers and writers don't block each other.
2. Say what `VACUUM` does, what stops it working, and why a forgotten open transaction can bloat every table.
3. Explain a HOT update, and why a PostgreSQL update that changes one indexed column writes a new entry in every index.
4. Prevent deadlocks by lock ordering, and run a schema migration without queueing every query behind it.

**Study route:** sections 1–4 explain versions and snapshots. Stop at the predictions in sections 5, 6 and 8 and try them before reading on. Section 10 is the lab.

## What MVCC is
<!-- bite: 5531544b-427a-4f6d-887c-f944e540ce1d -->

[[databases/23-transactions-and-acid-1/index|Lesson 23]] named the isolation levels — so how does a database actually show each transaction its own steady picture while others write? Concurrency control in general is how a database lets many people read and change data at the same time without mixing up each other's work. MVCC is why thousands of people can use the same app at once without seeing half-finished updates.

![A timeline of three snapshots reading one row: a snapshot at transaction 150 sees balance 100, a snapshot at 250 sees balance 90, and a snapshot at 350 sees balance 80, all while newer versions exist.](../images/db-09-snapshots.svg)

## Think of it like this
<!-- bite: a035c5ae-f8ea-4176-a624-3bda773d3ddf -->

A class notice board has one sheet per pupil. Instead of rubbing out and rewriting a sheet, the teacher pins a new one on top, marked with the time, and leaves the old one underneath. Anyone who started reading at 9:00 keeps reading the sheets as they were at 9:00, even if new ones go up at 9:05, so nobody has to wait for the teacher to finish, and the teacher doesn't wait for the readers. At the end of the day a caretaker takes down the old sheets nobody is still reading.

## Where the analogy stops working
<!-- bite: 0d68792b-67a4-474c-9d6b-b32f25ad4331 -->

On a notice board the pile of old sheets is visible. In PostgreSQL the old versions build up silently inside the table, and one forgotten reader can stop the caretaker (`VACUUM`) from removing any of them, anywhere.

**Where the analogy stops working.** On a notice board you'd notice the pile getting thick. In PostgreSQL, the old versions build up silently inside the table's pages, and if one reader never finishes, say a forgotten open transaction, the caretaker may take down *nothing*, anywhere in the database, until that reader leaves.

## 1. Why this exists
<!-- bite: 342a9034-30d8-40ac-b7c7-2d8ad35a18fa -->

The shop's nightly report reads every order for twenty minutes. Meanwhile, customers keep placing and updating orders. With locks alone, the report's read locks would block every order update for twenty minutes, or the updates would block the report. Neither is acceptable. Almost every modern database solves this the same way: keep several versions of each row, so the report reads the versions as they were when it started while customers write new ones. That's MVCC, and it works so well that it's easy to forget it has costs: dead versions to clean up, a cleaner that can be blocked, and updates that rewrite more than you'd think.

## Terms used in this lesson
<!-- bite: 38c56fb0-3baa-4ffa-acbb-dd57b75eae58 -->

1. **MVCC (multiversion concurrency control)**: The letters stand for those words. It's keeping several versions of each row, so that each transaction can read the versions that match its snapshot without locking anything.
2. **Row version**: This is also called a **tuple**. It's one stored copy of a row as it was after one particular change.
3. **`xmin` and `xmax`**: These are the IDs of the transaction that created a row version and the one that deleted or replaced it. `xmax` is empty while the version is current.
4. **Dead tuple**: This is a row version that no current or future snapshot can see any more. It still takes up space until it's cleaned up.
5. **`VACUUM`**: This is PostgreSQL's clean-up: it removes dead tuples so their space can be reused, updates the visibility map, and freezes old transaction IDs.
6. **`ctid`**: This is a row version's physical address in PostgreSQL: (page number, position on the page).

## More terms used in this lesson
<!-- bite: bed7a434-5145-4767-b2e8-b05e0138b43b -->

Four more terms the locking and clean-up sections use:

7. **HOT update**: This stands for heap-only tuple. It's an update where no indexed column changed and the new version fits on the same page, so the indexes don't need new entries.
8. **Pruning**: This is PostgreSQL removing dead versions from a page during an ordinary read or write of that page, without waiting for `VACUUM`.
9. **Deadlock**: This is two or more transactions each waiting for a lock another one holds, so none can ever continue.
10. **Lock queue**: This is the line of sessions waiting for a lock on the same object. A session waiting for a strong lock makes later sessions wait behind it, even for weak locks.
11. **Transaction ID wraparound**: PostgreSQL's transaction IDs are 32-bit and count round after about 4 billion. Old rows must be "frozen" before then, or they would seem to come from the future.

## 2. Two approaches
<!-- bite: 23ffa707-47e7-4194-818b-a1e87794a423 -->

**Pessimistic: two-phase locking.** Take locks before touching data, and hold them until commit. **The problem: readers block writers and writers block readers.** A long report blocks every update to the rows it reads, and concurrency collapses under mixed workloads.

**Optimistic: MVCC.** Keep multiple versions of each row. Readers see the version that was current when their snapshot began.

> **The MVCC rule, and it's the whole idea:**
>
> **Readers never block writers. Writers never block readers.**
>
> **Writers still block writers** on the same row; that part is unavoidable.

## The lab version of the rule
<!-- bite: f3f20692-9d24-47a1-84ee-d440be22a8e8 -->

The blockquote above is the whole idea in one line. The lab paragraph that follows runs it on a real PostgreSQL: a reader at 100 while a writer commits 50, and writers still blocking writers on the same row.

In the lab, session A opens a Repeatable Read transaction and reads a balance of 100. Session B, with a 100 ms lock timeout so any wait would fail, updates the balance to 50 and finishes at once. A reads again: still 100. A commits and reads: 50. But when A holds an uncommitted update on row 1, B's update of row 1 fails its lock timeout, while B's update of row 2 goes straight through.

**Essentially every modern database uses MVCC**: PostgreSQL, InnoDB, Oracle, SQL Server (optionally), CockroachDB, and MongoDB's WiredTiger.

## 3. How MVCC works
<!-- bite: 0ee06859-d064-4cc7-ba49-55609e2818cd -->

**Each row version carries visibility information:**

| Field | Meaning |
|---|---|
| `xmin` | the transaction that **created** this version |
| `xmax` | the transaction that **deleted or replaced** it (or empty) |

**A transaction has a snapshot**: the set of transactions that had committed at the moment it began. In words: a version is visible if the transaction that created it had committed by your snapshot, and the transaction that replaced it, if any, hadn't.

**An `UPDATE` doesn't change a row in place.** It writes a **new version** and sets `xmax` on the old one. **The old version stays** until nobody can see it any more:

```text
 Row id=1, updated twice:

 version A: xmin=100, xmax=200   balance=100   ← old snapshots see this
 version B: xmin=200, xmax=300   balance=90
 version C: xmin=300, xmax=null  balance=80    ← current
```

## One snapshot, one version
<!-- bite: e8ef41a3-e4c2-4c0b-a1b7-425293f500d7 -->

The visibility rule in words: a version is visible when its creator had committed by your snapshot and its replacer had not. The worked example next applies that rule three times.

**A transaction whose snapshot was taken when 200 was the latest committed transaction sees version B**, whatever has happened since. **That's a consistent snapshot with no locks taken.**

## Looking at versions directly
<!-- bite: f96e871c-80a2-46e1-85dc-2aec0ea5e1b6 -->

The lab paragraph below inspects the hidden columns and counts versions on a page. It is the same chain, seen through pageinspect instead of the table above.

The lab looks at this directly. Every row exposes the hidden columns `xmin` and `ctid`, and the `pageinspect` extension shows every version stored on a page. After an update, the row has a new `xmin` and a new `ctid`: a new version, in a new place. While another session's snapshot still needs the old version, the page holds **one more version than before**. Once that snapshot ends and `VACUUM` runs, the count is back to where it started.

## Worked example 1: three snapshots, three balances
<!-- bite: 66aa3a1b-113e-475a-95d0-15327e4463f7 -->

**Formula.** A version is visible to a snapshot when $xmin \leq \text{snapshot} < xmax$ (with an empty xmax meaning current).

**Knowns:** one row, three versions. A: created by 100, replaced by 200, balance 100. B: created by 200, replaced by 300, balance 90. C: created by 300, current, balance 80. Snapshots taken at 150, 250 and 350.

**Want:** the balance each snapshot sees $= ?$

## Worked example 1 continued: three snapshots, three balances
<!-- bite: b5d8aac8-bb30-4160-87aa-0b71200273fb -->

**Put in the values:** snapshot 150: version A ($100 \leq 150 < 200$) is visible — **100**. Snapshot 250: version B ($200 \leq 250 < 300$) — **90**. Snapshot 350: version C ($300 \leq 350$, no xmax) — **80**. No locks were taken by any reader; the snapshot alone picks the version. Writers still block writers on the same row, because two new versions cannot both replace the same current one.

![A table of one row's three versions: version A created by transaction 100 and replaced by 200 holds balance 100, version B created by 200 and replaced by 300 holds 90, and version C created by 300 holds 80 as the current version.](../images/db-09-version-chain.svg)

## Check your understanding
<!-- bite: 73e4524e-1077-4c50-a8dd-b91ec81da678 -->

Attempt these without the note, then compare your reasoning with the answers.

1. <!-- q: open id="adc566c5" -->
   A Repeatable Read transaction reads a row, and another session updates it and commits. Why can the update finish without waiting, and what does the first transaction see if it reads again?

   <details><summary>Answer</summary>

   The update writes a new row version rather than changing the one the reader is using, so it needs no lock that conflicts with reading. The reader keeps seeing the old version, the one its snapshot says is visible, until it commits.

   </details>

## Check your understanding: worked problems
<!-- bite: 9f6c546a-adb5-4fd2-a5e5-913bb2109478 -->

Work each one on paper first, then open the answer. Fresh numbers, same rules.

1. <!-- q: exact id="f5560ef2" answer="200" -->
   A row has version X created by transaction 50 (balance 200) and replaced by transaction 80, and version Y created by 80 with balance 150. What balance does a snapshot taken at transaction 70 see?

   <details><summary>Answer</summary>

   200. Snapshot 70 satisfies $50 \leq 70 < 80$, so version X is the visible one — worked example 1's rule with fresh transaction numbers.

   </details>

## Before moving on
<!-- bite: a4f255a8-9daa-442e-a0d8-8395fbf2d52a -->

You can read a row's versions and say which one a snapshot sees. **Next:** [[databases/27-mvcc-and-concurrency-control-2/index|27 — MVCC and Concurrency Control 2: Old Versions, VACUUM and Wraparound]], which covers where old versions live, what `VACUUM` does and what blocks it.

## Related
<!-- bite: 21fa5f4d-514f-4d32-9fd4-c78cbc33ab18 -->

- Previous: [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]] — the guarantees this lesson implements.

- [[databases/23-transactions-and-acid-1/index|Transactions and ACID]]: the guarantees this implements
- [[databases/29-durability-and-recovery-1|Durability and recovery]]: the log underneath
- [[databases/35-operating-a-database-1|Operating a database]]: vacuum, bloat and monitoring in production
- [[os/06-concurrency-primitives|Concurrency primitives]]: locks one layer down
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: d1649926-a1f2-42f8-a360-5d8174515c5a -->

**Level:** Advanced. **Covers:** Locking against keeping versions, and how MVCC lets each transaction read its own snapshot.
