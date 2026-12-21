---
id: a6ba66e6-1cf3-4708-a84c-1f147b3fe9c0
---

# Transactions and ACID 2: Isolation Levels and What They Cost

**An isolation level is how much a transaction is protected from other transactions running at the same time.**

## Before you start
<!-- bite: 246ae599-ec5d-47fc-aab9-97361797a9c9 -->

You should have read [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]], which covered what a transaction is, and the anomalies two transactions can cause, the lost update and write skew among them. This lesson carries straight on from it.

## What an isolation level is
<!-- bite: ca997cda-a943-4ae8-8b91-440a9357d97a -->

Transactions and ACID 1 showed what goes wrong when two transactions touch the same data. How much does each isolation level protect you, and at what cost?

## 1. The isolation levels
<!-- bite: 06448ee0-f401-49ce-ac96-f0333f0f8031 -->

**The SQL standard defines four**, by which anomalies they allow:

| Level | Dirty read | Non-repeatable | Phantom | Write skew |
|---|---|---|---|---|
| **Read Uncommitted** | ✅ possible | ✅ | ✅ | ✅ |
| **Read Committed** | ❌ prevented | ✅ | ✅ | ✅ |
| **Repeatable Read** | ❌ | ❌ | ✅* | ✅ |
| **Serializable** | ❌ | ❌ | ❌ | ❌ |


![What PostgreSQL prevents at each isolation level: Read Committed prevents dirty reads only, Repeatable Read also prevents non-repeatable reads and phantoms but allows write skew, and Serializable prevents all four anomalies.](../images/db2-08-isolation-levels.svg)

## The asterisk: stronger than the standard
<!-- bite: db9729ba-86c5-4536-99bb-592bcd140d14 -->

**\*The asterisk matters.** The standard says Repeatable Read allows phantoms. **PostgreSQL's Repeatable Read is Snapshot Isolation, and prevents phantoms**: in the lab, a Read Committed transaction counts 2 accounts, another session inserts one, and the second count says 3; under Repeatable Read it still says 2. **InnoDB's Repeatable Read prevents them too**, by locking the gaps between index entries. **So both are stronger than the standard requires**, in different ways.

## The standard, and why its table misleads
<!-- bite: 338332be-3359-4d1f-b22d-d13aca2f4afe -->

> **The standard is widely regarded as poorly specified.** It was written around a lock-based implementation and doesn't cleanly describe snapshot-based systems, which is why "Repeatable Read" means noticeably different things in PostgreSQL, MySQL and Oracle. **Berenson and others' 1995 paper *A Critique of ANSI SQL Isolation Levels* is the standard reference for why**, and it's where Snapshot Isolation was formally named.

**Read Uncommitted is essentially unused.** PostgreSQL runs it as Read Committed: in the lab, a session asking for Read Uncommitted still can't see another session's uncommitted change.

## What the defaults actually are
<!-- bite: f149b8bb-9215-480d-8dbb-8b2233e41325 -->

**What the defaults actually are:**

| Database | Default |
|---|---|
| **PostgreSQL** | Read Committed |
| **MySQL/InnoDB** | **Repeatable Read** |
| **Oracle** | Read Committed (snapshot-based) |
| **SQL Server** | Read Committed (lock-based by default) |
| **CockroachDB** | **Serializable** |

> **Two things worth taking in.**
>
> **You are almost certainly running at Read Committed**, which allows non-repeatable reads, phantoms, lost updates and write skew. **Most application code is written as though transactions are serializable.** That gap is where a real class of production bugs lives: the kind that appear only under load and can't be reproduced on a laptop.
>
> **PostgreSQL and MySQL differ at their defaults**, so behaviour genuinely changes when you port between them.

## 2. What each level costs, and the lost update
<!-- bite: 010ef50e-0d47-46c3-9c2c-5e272eee4140 -->

**Stronger isolation costs concurrency**, and the mechanism differs by engine:

- **Read Committed**: each *statement* sees a snapshot taken when that statement starts, **so two queries in the same transaction can see different data.** It's cheap, with high concurrency. In the lab, a Read Committed transaction reads 100, another session commits 70, and the same transaction's next read says 70.
- **Repeatable Read (Snapshot Isolation)**: the *transaction* takes one snapshot at its first statement and sees it throughout. The second read in the same scenario says 100. **A consistent view, with no read locks.**

## Predicting the lost update at two levels
<!-- bite: 9f5aa5f6-035a-4f0f-a192-3108df195b9f -->

**Predict before reading on.** Two Read Committed transactions each read a balance of 100. The first writes 90 (it read 100, minus 10) and commits. The second writes 80 (it read 100, minus 20) and commits. What's the final balance? What happens to the second transaction if both run at Repeatable Read instead?

<details>
<summary>After your prediction</summary>

At Read Committed the final balance is **80**, where 70 is right: a **lost update**, and no error anywhere. At Repeatable Read, the second transaction's `UPDATE` fails:

```text
ERROR: could not serialize access due to concurrent update
```

Its snapshot says 100, but the row has changed since, so PostgreSQL refuses rather than overwrite a change the transaction never saw. The final balance stays 90, and **the application must run the second transaction again**, from the beginning, so it reads 90 and writes 70. The lab checks both.

</details>

## Retrying, and how Serializable is built
<!-- bite: d1f0bfaa-c64c-49db-b3b9-39e9e3c079a1 -->

> **Your application must be ready to retry.** This is the part people miss when they raise the isolation level: **the database is now telling you to try again, and code that doesn't handle it just fails.** Retry the whole transaction with backoff, and keep its body free of side effects (no emails sent from inside it) so running it twice is safe. The lab's `with_retry` does this.

**Serializable**: the result is equivalent to *some* order of running the transactions one at a time. There are two ways to implement it:

- **Two-phase locking**: take locks as you go, release them only at commit. **It's correct, and it serialises heavily**: readers block writers.
- **Serializable Snapshot Isolation (SSI)**, PostgreSQL 9.1+: **optimistic**. Run under snapshot isolation, track which transactions read what the others wrote, and abort one if a dangerous cycle forms. **No read locks, and much better concurrency**, at the cost of more aborts under contention. It still needs retry logic.

## Worked example 3: two reads, one commit between them
<!-- bite: 58f612c8-62bb-432d-acef-9b0fb849eca7 -->

**Formula.** Read Committed takes a fresh snapshot per statement, so the second read sees everything committed since the first. Repeatable Read takes one snapshot per transaction, so every read in the transaction sees the same committed state.

**Knowns:** a balance of 100. A transaction reads it, another transaction commits a new balance of 70, then the first transaction reads again — once at Read Committed and once at Repeatable Read.

**Want:** the second read at each level $= ?$

## Worked example 3 continued: two reads, one commit between them
<!-- bite: 8e910349-0b79-4334-be2f-d036921fa510 -->

**Put in the values:** both first reads see $\mathbf{100}$. At Read Committed the second statement takes a new snapshot and sees $\mathbf{70}$: a non-repeatable read. At Repeatable Read the transaction keeps its starting snapshot and the second read still sees $\mathbf{100}$. Same statements, same interleaving, different snapshot rule.

![Two reads with a commit between them: both levels first read 100, then Read Committed reads 70 on the second read while Repeatable Read still reads 100.](../images/db2-08-snapshot-reads.svg)

## Check your understanding
<!-- bite: 21d74855-55ee-46fd-8dbe-c77f4cef1088 -->

Attempt these without the note, then compare your reasoning with the answers.

1. <!-- q: open id="f2113b8d" -->
   What must an application do when PostgreSQL reports `could not serialize access`?

   <details><summary>Answer</summary>

   Roll back and run the whole transaction again from the start, so its reads see the new state, with a short backoff and a limit on attempts. The transaction body must be safe to run more than once.

   </details>

## Check your understanding: worked problems
<!-- bite: b97568d3-9adc-417e-ad1c-949bd3b925b2 -->

Trace each schedule on paper first, then open the answer. Fresh balances, same interleavings as the worked examples.

1. <!-- q: exact id="1d02b212" answer="180" -->
   A transaction at Read Committed reads a balance of 240. Another transaction commits a balance of 180. The first transaction reads the balance again. What does it see?

   <details><summary>Answer</summary>

   180. Read Committed takes a fresh snapshot per statement, so the second read sees the newly committed $\mathbf{180}$ — a non-repeatable read. At Repeatable Read it would still see 240, as in worked example 3.

   </details>

## Before moving on
<!-- bite: 4fb1e2dc-9c57-4d24-9249-d662bcbcd660 -->

You can say what each PostgreSQL level prevents and retry a serialization failure. **Next:** [[databases/25-transactions-and-acid-3/index|25 — Transactions and ACID 3: Fixing the Lost Update, Write Skew and the Lab]], which fixes the lost update four ways, handles write skew and steps two real sessions by hand.

## Related
<!-- bite: 4491fc3a-418a-40d3-96a1-1457ba7e83a3 -->

- Previous: [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]] — what a transaction is, and the anomalies two transactions can cause, the lost update and write skew among them.
- [[databases/26-mvcc-and-concurrency-control-1/index|MVCC and concurrency control]]: how isolation is actually implemented
- [[databases/29-durability-and-recovery-1|Durability and recovery]]: the A and D of ACID
- [[architecture/04-distributed-systems/04-consistency-models|Consistency models]]: the same problem across machines
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: 9d677f8c-fc7b-404f-a5c5-84a72ccadbbc -->

**Level:** Intermediate → Advanced. **Covers:** The isolation levels, what the standard and the real defaults are, and what each level costs.
