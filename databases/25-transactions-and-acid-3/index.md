---
id: dfd05b9f-299a-461f-8aa2-e5b573736893
---

# Transactions and ACID 3: Fixing the Lost Update, Write Skew and the Lab

**A lost update is one transaction overwriting another's change without seeing it; write skew is two transactions each making a safe-looking change that together break a rule.**

## Before you start
<!-- bite: 6f482701-ee1b-43f7-9260-4653b6c3bb85 -->

You should have read [[databases/24-transactions-and-acid-2/index|24 — Transactions and ACID 2: Isolation Levels and What They Cost]], which covered the isolation levels, what the standard and the real defaults are, and what each level costs. This lesson carries straight on from it.

## What a lost update and write skew are
<!-- bite: acef21df-dc0b-4370-8a64-cceac4f28ed8 -->

Transactions and ACID 2 showed which levels stop which anomalies. How do you actually fix a lost update or a write skew in your own code?

## 1. Four ways to fix the lost update
<!-- bite: ede84223-972d-4bfa-a440-74798dfdaf9a -->

The lab runs each against the same two-transaction race:

1. **Let the database do the arithmetic.** `UPDATE accounts SET balance = balance - 20` re-reads the row as it updates it, so both deductions land: **70**. The simplest fix, whenever the new value can be expressed in SQL.
2. **Lock the row when you read it.** `SELECT balance FROM accounts WHERE id = 1 FOR UPDATE` takes a row lock, so a second `FOR UPDATE` waits until the first transaction commits, then reads the new value. In the lab, the second reader, given a 100 ms `lock_timeout`, gets `LockNotAvailable`: proof it would have waited. **This is the standard fix** when the application must read, decide, then write. `FOR SHARE` lets other readers in but blocks writers.

## The other two fixes for the lost update
<!-- bite: 9134efe3-b6e5-445d-ad79-8b39caaad936 -->

3. **Raise the isolation level** to Repeatable Read, and retry on the serialization failure.
4. **Optimistic concurrency with a version column**:

```sql
UPDATE accounts SET balance = 90, version = version + 1
WHERE id = 1 AND version = 3;
-- 0 rows updated → someone else changed it first → reload and retry
```

**No lock is held between reading and writing**, which matters when a user spends thirty seconds between loading a form and submitting it. **Holding a database lock across a user's thinking time is always wrong.** In the lab, the first update changes 1 row and the second, with the same old version, changes 0.

## 2. Write skew, and Serializable
<!-- bite: ef9bffe1-09c5-4ff6-9f4c-f087643c4a58 -->

**Predict before reading on.** Alice and Bob are both on call. Each runs: begin; count the doctors on call; if there are at least 2, take myself off call; commit. They run at the same time at Repeatable Read. How many are on call afterwards? And at Serializable?

<details>
<summary>After your prediction</summary>

At Repeatable Read, **0**: each counted 2 in its own snapshot, and they updated different rows, so nothing conflicts. That's write skew. At Serializable, the first to commit succeeds, and the second's `COMMIT` fails with a serialization failure: SSI noticed that each transaction read what the other was about to change, so no one-at-a-time order could produce the result. **1** doctor stays on call. When the failed transaction is retried, it counts 1 on call, so it doesn't take Bob off: the lab's last test checks that Bob is still on call afterwards.

</details>

Without Serializable, write skew needs a lock on what the check reads: `SELECT … FOR UPDATE` on the rows counted, or a constraint the database enforces itself.

## Worked example 4: write skew, schedule by schedule
<!-- bite: f8a3a2cf-84e6-4396-a65a-316019e14e67 -->

**Formula.** Each transaction checks a rule over rows it reads, then writes a different row than the other transaction. Compare the interleaved result with every one-at-a-time order.

**Knowns:** Alice and Bob are both on call, so the count is 2. The rule is that at least one doctor stays on call. Each transaction counts the doctors on call; if the count is at least 2, it takes itself off call — Alice updates Alice's row, Bob updates Bob's row.

**Want:** doctors on call after both commit at Repeatable Read, and after Serializable with a retry $= ?$

## Worked example 4 continued: write skew, schedule by schedule
<!-- bite: 7482316e-8488-4033-8eef-26e0f0e449c4 -->

**Put in the values:** at Repeatable Read each transaction counts 2 in its own snapshot and takes itself off, and because they write different rows nothing conflicts. Both commit, leaving $\mathbf{0}$ doctors on call — a result no one-at-a-time order can produce. Under Serializable the first commit succeeds, the second transaction's commit fails with a serialization failure, and its retry counts 1 on call, so it stays: $\mathbf{1}$ doctor remains, and the rule holds.

![The write-skew schedule for two doctors: at Repeatable Read both commit leaving 0 doctors on call, while under Serializable the retry leaves 1 doctor on call.](../images/db2-08-write-skew.svg)

## 3. Choosing a level
<!-- bite: 7a73e4e0-26e7-4f1d-b0db-b37196c04d4b -->

**Read Committed is the right default** for most applications, *provided* you handle the concurrency you actually have:

- Express updates as arithmetic in SQL wherever possible.
- **Use `SELECT … FOR UPDATE` for the specific read-then-write cases**, which is more surgical than raising the level everywhere.
- **Use optimistic concurrency** across user think time, or under low contention.
- **Raise to Serializable when correctness genuinely needs it**: financial invariants, stock, bookings, any rule that spans several rows. **And implement retry.**

## 4. Practical notes
<!-- bite: 740f0e14-05b8-4821-843b-eb3e33977321 -->

- **Keep transactions short.** A long transaction holds locks, blocks vacuum, and lengthens the chain of row versions → [[databases/26-mvcc-and-concurrency-control-1/index|MVCC]].
- **Never hold a transaction open across a network call.** Calling an external API inside a transaction ties database locks to someone else's latency and timeouts.
- **Never hold one across user interaction.** Use optimistic concurrency instead.
- **Access rows in a consistent order** everywhere in your code. **Deadlocks happen when two transactions lock the same rows in opposite orders**; consistent ordering prevents them structurally.

## Practical notes continued: retries and timeouts
<!-- bite: 92201215-707f-450f-abb8-4f5282f900f7 -->

- **Retry serialization failures and deadlocks.** Both are *expected* outcomes, not bugs: exponential backoff, a retry limit, and transaction bodies that are safe to run twice.
- **Set timeouts.** `statement_timeout` and `idle_in_transaction_session_timeout` stop one stuck session holding locks indefinitely. **The second is especially important**: an application that opens a transaction and stalls blocks vacuum across the whole database.
- **Know your framework's default.** ORMs and connection poolers may set an isolation level, wrap statements in transactions, or leave auto-commit on. **Check rather than assume** → [[databases/35-operating-a-database-1|operating a database]].
- **Test concurrency deliberately.** Anomalies don't appear in single-threaded tests. Open two `psql` sessions and step through a race by hand; it takes ten minutes and builds the intuition faster than anything else.

## 5. The lab: two sessions, stepped by hand
<!-- bite: b7f351eb-a6a0-47e4-b84b-55f9898ba4b0 -->

`test_isolation.py` opens two connections, `a` and `b`, with auto-commit on so every `BEGIN` and `COMMIT` is explicit, and steps them one statement at a time, so each interleaving is exact. Where `b` would wait for `a`'s lock, it's given a short `lock_timeout`, so "it would block" becomes an error the test can check. It uses the same [`with-postgres.sh`](https://github.com/kingsleydaprime/knowledgebase/tree/main/databases/25-transactions-and-acid-3/labs/shared) throwaway cluster as week 5.

## 5. The lab: the anomalies on a real PostgreSQL
<!-- bite: d6df4984-1ef1-4ab1-bce3-9209cf322df5 -->

```python
"""The anomalies, made to happen on a real PostgreSQL 18, and what each isolation level and fix does about them.
Two connections, a and b, are stepped one statement at a time, so every interleaving is exact. Where one session
would wait for the other's lock, it gets a short lock_timeout instead, so "it would block" becomes a checkable error.
Run through ../shared/with-postgres.sh."""
import time
import unittest

import psycopg
from psycopg import errors


def connect() -> psycopg.Connection:
    # autocommit=True: psycopg starts no transactions of its own, so the tests' explicit BEGIN and COMMIT are the
    # only ones, exactly as they'd be typed into psql.
    return psycopg.connect(autocommit=True)


def value(conn: psycopg.Connection, sql: str, params=()) -> object:
    return conn.execute(sql, params).fetchone()[0]


def with_retry(work, attempts: int = 5):
    """Runs `work`, retrying when PostgreSQL reports a serialization failure or a deadlock: both are expected
    outcomes under concurrency, and the right response is to run the whole transaction again."""
    for attempt in range(attempts):
        try:
            return work()
        except (errors.SerializationFailure, errors.DeadlockDetected):
            if attempt == attempts - 1:
                raise
            time.sleep(0.01 * 2**attempt)  # back off a little longer each time


class Isolation(unittest.TestCase):
    def setUp(self):
        self.a, self.b = connect(), connect()
        self.a.execute("""
            DROP TABLE IF EXISTS accounts, doctors;
            CREATE TABLE accounts (id int PRIMARY KEY, balance int NOT NULL CHECK (balance >= 0), version int NOT NULL DEFAULT 1);
            INSERT INTO accounts (id, balance) VALUES (1, 100), (2, 50);
            CREATE TABLE doctors (name text PRIMARY KEY, on_call boolean NOT NULL);
            INSERT INTO doctors VALUES ('alice', true), ('bob', true);
        """)

    def tearDown(self):
        self.a.close()
        self.b.close()

    def balance(self, account: int = 1) -> int:
        return value(self.a, "SELECT balance FROM accounts WHERE id = %s", [account])

    def test_atomicity_a_failed_transfer_leaves_no_trace(self):
        self.a.execute("BEGIN")
        self.a.execute("UPDATE accounts SET balance = balance + 150 WHERE id = 2")  # the credit succeeds...
        with self.assertRaises(errors.CheckViolation):
            self.a.execute("UPDATE accounts SET balance = balance - 150 WHERE id = 1")  # ...the debit can't: 100 - 150 < 0
        self.a.execute("ROLLBACK")  # after an error the transaction is aborted: only ROLLBACK is accepted
        self.assertEqual((self.balance(1), self.balance(2)), (100, 50))  # not even the credit happened

    def test_no_dirty_reads_even_when_you_ask_for_read_uncommitted(self):
        self.b.execute("BEGIN")
        self.b.execute("UPDATE accounts SET balance = 0 WHERE id = 1")  # not committed
        self.a.execute("BEGIN ISOLATION LEVEL READ UNCOMMITTED")  # PostgreSQL runs this as Read Committed
        self.assertEqual(self.balance(), 100)  # the uncommitted 0 is invisible
        self.a.execute("COMMIT")
        self.b.execute("ROLLBACK")

    def test_read_committed_sees_other_commits_between_statements(self):
        for level, second_read in [("READ COMMITTED", 70), ("REPEATABLE READ", 100)]:
            self.a.execute("UPDATE accounts SET balance = 100 WHERE id = 1")
            self.a.execute(f"BEGIN ISOLATION LEVEL {level}")
            self.assertEqual(self.balance(), 100)
            self.b.execute("UPDATE accounts SET balance = 70 WHERE id = 1")  # b commits in between (autocommit)
            self.assertEqual(self.balance(), second_read, level)  # non-repeatable read, or a stable snapshot
            self.a.execute("COMMIT")

    def test_phantoms_in_read_committed_not_in_postgres_repeatable_read(self):
        for level, second_count in [("READ COMMITTED", 3), ("REPEATABLE READ", 2)]:
            self.a.execute("DELETE FROM accounts WHERE id = 3")
            self.a.execute(f"BEGIN ISOLATION LEVEL {level}")
            self.assertEqual(value(self.a, "SELECT count(*) FROM accounts"), 2)
            self.b.execute("INSERT INTO accounts (id, balance) VALUES (3, 10)")
            self.assertEqual(value(self.a, "SELECT count(*) FROM accounts"), second_count, level)
            self.a.execute("COMMIT")

    def test_a_lost_update_in_read_committed(self):
        # Both read 100, compute in the application, and write back. The second write erases the first.
        self.a.execute("BEGIN")
        self.b.execute("BEGIN")
        seen_a, seen_b = self.balance(), value(self.b, "SELECT balance FROM accounts WHERE id = 1")
        self.a.execute("UPDATE accounts SET balance = %s WHERE id = 1", [seen_a - 10])
        self.a.execute("COMMIT")
        self.b.execute("UPDATE accounts SET balance = %s WHERE id = 1", [seen_b - 20])
        self.b.execute("COMMIT")
        self.assertEqual(self.balance(), 80)  # should be 70: a's 10 is gone

    def test_fix_one_let_the_database_do_the_arithmetic(self):
        self.a.execute("BEGIN")
        self.b.execute("BEGIN")
        self.a.execute("UPDATE accounts SET balance = balance - 10 WHERE id = 1")
        self.a.execute("COMMIT")
        self.b.execute("UPDATE accounts SET balance = balance - 20 WHERE id = 1")  # re-reads the row it updates
        self.b.execute("COMMIT")
        self.assertEqual(self.balance(), 70)

    def test_fix_two_select_for_update_makes_the_second_reader_wait(self):
        self.a.execute("BEGIN")
        self.assertEqual(value(self.a, "SELECT balance FROM accounts WHERE id = 1 FOR UPDATE"), 100)
        self.b.execute("BEGIN")
        self.b.execute("SET LOCAL lock_timeout = '100ms'")
        with self.assertRaises(errors.LockNotAvailable):  # b would wait until a commits
            self.b.execute("SELECT balance FROM accounts WHERE id = 1 FOR UPDATE")
        self.b.execute("ROLLBACK")
        self.a.execute("UPDATE accounts SET balance = 90 WHERE id = 1")
        self.a.execute("COMMIT")
        self.b.execute("BEGIN")  # after a commits, b's read sees 90, and its write is correct
        self.assertEqual(value(self.b, "SELECT balance FROM accounts WHERE id = 1 FOR UPDATE"), 90)
        self.b.execute("UPDATE accounts SET balance = 70 WHERE id = 1")
        self.b.execute("COMMIT")
        self.assertEqual(self.balance(), 70)

    def test_fix_three_repeatable_read_refuses_the_second_write(self):
        self.a.execute("BEGIN ISOLATION LEVEL REPEATABLE READ")
        self.b.execute("BEGIN ISOLATION LEVEL REPEATABLE READ")
        seen_b = value(self.b, "SELECT balance FROM accounts WHERE id = 1")
        self.a.execute("UPDATE accounts SET balance = balance - 10 WHERE id = 1")
        self.a.execute("COMMIT")
        with self.assertRaisesRegex(errors.SerializationFailure, "could not serialize access due to concurrent update"):
            self.b.execute("UPDATE accounts SET balance = %s WHERE id = 1", [seen_b - 20])
        self.b.execute("ROLLBACK")  # the application must now run b's whole transaction again
        self.assertEqual(self.balance(), 90)

    def test_fix_four_optimistic_concurrency_with_a_version_column(self):
        version = value(self.a, "SELECT version FROM accounts WHERE id = 1")
        first = self.a.execute("UPDATE accounts SET balance = 90, version = version + 1 WHERE id = 1 AND version = %s", [version])
        second = self.b.execute("UPDATE accounts SET balance = 80, version = version + 1 WHERE id = 1 AND version = %s", [version])
        self.assertEqual((first.rowcount, second.rowcount), (1, 0))  # 0 rows: someone changed it first; reload and retry
        self.assertEqual(self.balance(), 90)

    def test_write_skew_survives_repeatable_read_and_serializable_stops_it(self):
        def go_off_call(conn: psycopg.Connection, name: str, level: str) -> None:
            conn.execute(f"BEGIN ISOLATION LEVEL {level}")
            if value(conn, "SELECT count(*) FROM doctors WHERE on_call") >= 2:  # the rule: someone must stay on call
                conn.execute("UPDATE doctors SET on_call = false WHERE name = %s", [name])

        go_off_call(self.a, "alice", "REPEATABLE READ")
        go_off_call(self.b, "bob", "REPEATABLE READ")  # each saw 2 on call, in its own snapshot
        self.a.execute("COMMIT")
        self.b.execute("COMMIT")
        self.assertEqual(value(self.a, "SELECT count(*) FROM doctors WHERE on_call"), 0)  # both left: write skew

        self.a.execute("UPDATE doctors SET on_call = true")
        go_off_call(self.a, "alice", "SERIALIZABLE")
        go_off_call(self.b, "bob", "SERIALIZABLE")
        self.a.execute("COMMIT")
        with self.assertRaises(errors.SerializationFailure):  # SSI spots the read/write cycle and aborts one
            self.b.execute("COMMIT")
        self.assertEqual(value(self.a, "SELECT count(*) FROM doctors WHERE on_call"), 1)

    def test_the_retried_transaction_sees_the_new_state_and_keeps_the_rule(self):
        def bob_goes_off_call():
            try:
                self.b.execute("BEGIN ISOLATION LEVEL SERIALIZABLE")
                if value(self.b, "SELECT count(*) FROM doctors WHERE on_call") >= 2:
                    self.b.execute("UPDATE doctors SET on_call = false WHERE name = 'bob'")
                self.b.execute("COMMIT")
            except Exception:
                self.b.execute("ROLLBACK")
                raise

        self.a.execute("BEGIN ISOLATION LEVEL SERIALIZABLE")
        self.assertEqual(value(self.a, "SELECT count(*) FROM doctors WHERE on_call"), 2)
        self.a.execute("UPDATE doctors SET on_call = false WHERE name = 'alice'")
        self.b.execute("BEGIN ISOLATION LEVEL SERIALIZABLE")  # bob's first attempt starts before alice commits
        value(self.b, "SELECT count(*) FROM doctors WHERE on_call")
        self.b.execute("UPDATE doctors SET on_call = false WHERE name = 'bob'")
        self.a.execute("COMMIT")
        with self.assertRaises(errors.SerializationFailure):
            self.b.execute("COMMIT")
        self.b.execute("ROLLBACK")
        with_retry(bob_goes_off_call)  # the retry sees 1 on call, so bob stays
        self.assertEqual(value(self.a, "SELECT name FROM doctors WHERE on_call"), "bob")


if __name__ == "__main__":
    unittest.main()
```

## 5. The lab: where the code lives, and how to run it
<!-- bite: 838b4e83-4ded-4a31-8d86-7e5712763600 -->

**Lab:** the code is in [`databases/25-transactions-and-acid-3/labs/python/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/databases/25-transactions-and-acid-3/labs/python). From the vault root, `python3 labs/run.py transactions-and-acid/python` runs it and checks this page still shows the same code. It needs PostgreSQL 16 or later installed. Expect 11 passing tests in about a second.

## Common pitfalls
<!-- bite: 4b25ad98-e8b8-4663-aa1e-6d2ef9b3501d -->

1. **Read, compute in the application, write back, at Read Committed.** The lost update. Use SQL arithmetic, `FOR UPDATE`, or a version column.
2. **Raising the isolation level without retry.** Serialization failures then become user-facing errors.
3. **Retrying only the failed statement.** The whole transaction must run again, from its first read.
4. **Side effects inside a retried transaction.** An email sent from inside it is sent once per attempt.
5. **Assuming the database's default is Serializable.** In PostgreSQL it's Read Committed; in MySQL, Repeatable Read.
6. **Holding a transaction open across a network call or a user's think time.**
7. **Checking a multi-row rule at Repeatable Read.** Write skew gets through. Use Serializable or lock what you read.

## Limits: what isolation levels do not promise
<!-- bite: 59ec458d-5354-4cdf-8bf9-387dbf8f2c54 -->

- **Read Committed is the default almost everywhere.** It prevents dirty reads and allows non-repeatable reads, phantoms, lost updates and write skew; code written as if transactions were serializable is exposed.
- **Repeatable Read means different things.** In PostgreSQL it is snapshot isolation and also prevents phantoms; the standard's version allows them. Read the database's own documentation.
- **Stronger levels need retry code.** A serialization failure is the database asking you to run the transaction again, and its body must be safe to run twice.
- **No level fixes a check that reads the wrong rows.** Write skew survives snapshot isolation because the transactions write different rows; locking what the check reads, or a database constraint, closes that gap.

## Check your understanding
<!-- bite: 0bb92b32-de91-4101-85b0-7292e63fd3d5 -->

Attempt these without the note, then compare your reasoning with the answers.

1. <!-- q: open id="269b799f" -->
   A hospital rule says at least one doctor must be on call. Two doctors are on call. Each doctor's transaction checks "are at least 2 on call?", sees yes, and sets their own row to off call. Both commit, and nobody is on call. Why doesn't Repeatable Read stop this, and what does?

   <details><summary>Answer</summary>

   Each transaction reads its own snapshot, sees 2 on call, and updates a different row, so there's no write-write conflict for Repeatable Read to catch. This is write skew. Serializable (SSI) tracks read-write dependencies between transactions and aborts one when they form a cycle. Locking the rows the check reads with `FOR UPDATE` also works.

   </details>

2. <!-- q: open id="970f8370" -->
   Why is optimistic concurrency better than `FOR UPDATE` for an edit form a user keeps open for a minute?

   <details><summary>Answer</summary>

   `FOR UPDATE` would hold a row lock, and an open transaction, for the whole minute, blocking other writers and vacuum. Optimistic concurrency holds nothing while the user thinks. It only checks the version when the form is submitted, and asks the user to reload if someone else changed it.

   </details>

## Check your understanding: worked problems
<!-- bite: 482ff946-13b8-43b9-9de9-bcdefcaa9037 -->

Trace each schedule on paper first, then open the answer. Fresh balances, same interleavings as the worked examples.

1. <!-- q: exact id="d911a534" answer="0" -->
   Optimistic concurrency: a row has version 7. Two updates both run `... SET balance = ..., version = version + 1 WHERE id = 1 AND version = 7`. The first runs and commits. How many rows does the second update change?

   <details><summary>Answer</summary>

   0 rows. The first update changed 1 row and moved the version to 8, so the second update's condition `version = 7` matches nothing. Zero rows changed is the signal to reload and retry the whole transaction.

   </details>

## Practice — independent task
<!-- bite: 9243a4d6-662d-45ef-af7b-9fbb57a912b7 -->

**Book the last seat safely.**

1. In a scratch copy of the lab, create `seats (id int PRIMARY KEY, booked_by text)` with one free seat, and write `book(conn, name)`: find a free seat and give it to `name`.
2. Write a test that starts two bookings with two connections, interleaved so both find the same free seat, and show that the naive version gives the seat to both, the second overwriting the first.
3. Fix it twice, with `FOR UPDATE` and with Serializable plus retry. In each, exactly one booking succeeds and the other is told there are no seats.

**Done when:** your race test fails against the naive version and passes against both fixes, and you can say which fix you'd choose for a ticketing site with thousands of people trying to book the same concert at once, and why.

<details>
<summary>Hints — after your attempt</summary>

- The naive race: both sessions `SELECT id FROM seats WHERE booked_by IS NULL` before either `UPDATE`s.
- With `FOR UPDATE`, add `SKIP LOCKED` to let the second booking move straight on to the next free seat instead of waiting: the standard way to hand out rows from a queue.
- Under heavy contention for one row, Serializable aborts most attempts and retries pile up; locking (with `SKIP LOCKED` where possible) usually behaves better.

</details>

## Before moving on
<!-- bite: 131125cf-2370-45eb-be1b-61c793a2d64c -->

You can say what each part of ACID guards against, name the five anomalies from a trace, say what each PostgreSQL level prevents and costs, fix a lost update four ways, and retry a serialization failure correctly.

**Recap.** A transaction is all-or-nothing against failures (atomicity, durability) and shielded from other transactions to the degree its isolation level says. PostgreSQL's default, Read Committed, takes a snapshot per statement: no dirty reads, but non-repeatable reads, phantoms, lost updates and write skew all happen. Repeatable Read takes one snapshot per transaction and refuses conflicting writes with a serialization failure; Serializable (SSI) also catches write skew. Fix lost updates with SQL arithmetic, `FOR UPDATE`, a stronger level, or a version column. And whenever the database can say "try again", retry the whole transaction.

**Next:** [[databases/26-mvcc-and-concurrency-control-1/index|MVCC and concurrency control]]: how PostgreSQL keeps all these snapshots without readers and writers blocking each other, and what that costs.

## Related
<!-- bite: 69f892a7-2be4-4137-a78e-757efe624bba -->

- Previous: [[databases/24-transactions-and-acid-2/index|24 — Transactions and ACID 2: Isolation Levels and What They Cost]] — the isolation levels, what the standard and the real defaults are, and what each level costs.
- [[databases/26-mvcc-and-concurrency-control-1/index|MVCC and concurrency control]]: how isolation is actually implemented
- [[databases/29-durability-and-recovery-1|Durability and recovery]]: the A and D of ACID
- [[architecture/04-distributed-systems/04-consistency-models|Consistency models]]: the same problem across machines
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: cc9faef8-c82a-4773-9b31-cd2f395f8461 -->

**Level:** Intermediate → Advanced. **Covers:** Four fixes for the lost update, write skew and Serializable, choosing a level, and the lab with two real sessions.
