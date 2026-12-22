---
id: 86a01ae5-0e15-4957-ae6e-14fe7235350c
---

# MVCC and Concurrency Control 3: Locks, Deadlocks and the Lab

**A lock makes one writer wait for another; a deadlock is two transactions each waiting for a lock the other holds.**

## Before you start
<!-- bite: da26d241-e75b-4651-b081-948bf5033d11 -->

You should have read [[databases/27-mvcc-and-concurrency-control-2/index|27 — MVCC and Concurrency Control 2: Old Versions, VACUUM and Wraparound]], which covered where PostgreSQL and InnoDB keep old versions, HOT updates, `VACUUM` and what blocks it, and transaction ID wraparound. This lesson carries straight on from it.

## What locks and deadlocks are
<!-- bite: e564e885-223c-4332-ab25-5de8d1435eb3 -->

MVCC and Concurrency Control 2 cleaned up old versions. Writers still block writers, so what do locks queue up, and how do deadlocks form?

## 1. Locking
<!-- bite: 9fa707c5-bf9b-4827-8871-66d2579b3bf5 -->

**MVCC removes read locks. Write locks remain.**

**Row-level locks:**

| Lock | Taken by | Conflicts with |
|---|---|---|
| `FOR UPDATE` | explicit, or `UPDATE`/`DELETE` | other row locks |
| `FOR NO KEY UPDATE` | an `UPDATE` not touching a key | `FOR UPDATE` |
| `FOR SHARE` | explicit | `FOR UPDATE` |
| `FOR KEY SHARE` | **foreign-key checks** | `FOR UPDATE` |

**Table-level locks** range from `ACCESS SHARE`, taken by a plain `SELECT`, to `ACCESS EXCLUSIVE`, taken by `DROP`, `TRUNCATE` and most `ALTER TABLE`.

**InnoDB adds gap locks and next-key locks** at Repeatable Read, locking the *gaps between* index entries to prevent phantoms. **They cause deadlocks that surprise people**, because you can conflict on rows that don't exist.

## 2. The migration that queues everything
<!-- bite: a239ad59-07ec-4a61-a9af-758eeee4beb4 -->

**Predict before reading on.** Session A has an open transaction that ran `SELECT count(*) FROM accounts`. Session B runs `ALTER TABLE accounts ADD COLUMN note text`. Session C then runs `SELECT count(*) FROM accounts`. A's lock and C's lock don't conflict with each other. Does C's query run?

<details>
<summary>After your prediction</summary>

**No.** B's `ALTER TABLE` needs an `ACCESS EXCLUSIVE` lock, so it waits for A. And **every new query on the table, even a plain `SELECT`, queues behind B**, because PostgreSQL grants locks in order and C's lock conflicts with the one B is waiting for. In the lab, C (with a 200 ms lock timeout) fails with `LockNotAvailable`. One slow transaction plus one migration has stopped all reads of the table. When A commits, B runs and the queue drains.

**The fix is one line:** give the migration a `lock_timeout`, so it gives up and can be retried instead of building a queue:

```sql
SET lock_timeout = '3s';
ALTER TABLE ...;
```

In the lab, B with a 200 ms `lock_timeout` fails fast, and C's reads carry on untouched. **This line prevents a large share of migration-caused outages.**

</details>

## 3. Deadlocks
<!-- bite: 2a8e81f0-99d6-4d36-8b06-91e8a2fa2144 -->

**Two transactions each holding a lock the other wants:**

```text
T1: locks row A ─────────► wants row B
T2: locks row B ─────────► wants row A
```

**After waiting `deadlock_timeout` (1 second by default), PostgreSQL looks for a cycle in the graph of who is waiting for whom, and cancels one transaction**, the *deadlock victim*, with a `deadlock detected` error. The other gets its lock and continues. In the lab, exactly one of the two sessions gets `DeadlockDetected`. **This is a normal outcome, not a bug**, and the application must retry the victim's transaction.

## Preventing the cycle
<!-- bite: 54a8db64-46cc-4c1d-80c5-77e734901100 -->

Deadlock detection picks a victim; prevention never forms the cycle. Consistent lock ordering is the structural fix, and the worked example next traces both shapes.

**Prevention:**

- **Lock rows in a consistent order.** If every transaction locks accounts in ascending ID order, **no cycle can form**: the second transaction simply waits its turn at the first row. In the lab, two sessions both running `SELECT … WHERE id IN (1, 2) ORDER BY id FOR UPDATE` never deadlock; the second just waits. This is the structural fix, worth enforcing as a convention.
- **Keep transactions short**, so less time is spent holding locks.
- **Take the strongest lock first**, rather than upgrading a shared lock to an exclusive one mid-transaction, a classic deadlock source.
- **Use `SELECT … FOR UPDATE` deliberately**, rather than relying on whatever order statements happen to lock rows in.

## Debugging a deadlock after the fact
<!-- bite: cd541e54-db45-45c7-bcc9-fbbc4016ec76 -->

The database logs both statements of a detected deadlock, which usually makes the ordering fix obvious. Read the log pair before changing any code.

**Debug them:** PostgreSQL logs both queries of a deadlock by default, and `SHOW ENGINE INNODB STATUS` shows the last one in MySQL. **The log tells you exactly which two statements conflicted**, which usually makes the ordering fix obvious.

## Worked example 5: one cycle, and the ordering that cannot form it
<!-- bite: 7b2d1075-428f-4aaf-a15d-94e276e83fbe -->

**Formula.** A deadlock needs a cycle in the waits-for graph: T1 holds row 1 and wants row 2 while T2 holds row 2 and wants row 1.

**Knowns:** two accounts, 1 and 2, and two transfers between them. First each transfer locks in the order its statements happen to mention the accounts (opposite orders). Then both lock in ascending id order.

**Want:** waits and cycles in each shape $= ?$

## Worked example 5 continued: one cycle, and the ordering that cannot form it
<!-- bite: febfdf7d-3d57-4134-a639-a61fdcfec097 -->

**Put in the values:** unordered, T1 holds 1 and waits for 2 while T2 holds 2 and waits for 1 — a **cycle of length 2**, and the database cancels one victim. Ordered, the second transfer reaches for row 1 first, finds it held, and simply **waits 1 time** (one wait, zero cycles) until the first transfer commits. Same locks, same rows; the order is the entire difference.

![A diagram contrasting two locking shapes: unordered locking forms a waits-for cycle between transactions holding rows 1 and 2, while ordered locking has the second transaction wait its turn at row 1 with no cycle.](../images/db-09-deadlock.svg)

## 4. The lab: MVCC, looked at directly
<!-- bite: 7e85529a-3534-45ec-8bb4-6957a9b863aa -->

`test_mvcc.py` uses two or three sessions. Where a session must block, it runs in a thread, and the test waits until `pg_stat_activity` reports it waiting for a lock before taking the next step, so the order of events is exact. It uses `pageinspect` to count row versions on a page and index entries, and `pgstattuple` to count dead tuples. It shares the [`with-postgres.sh`](https://github.com/kingsleydaprime/knowledgebase/tree/main/databases/28-mvcc-and-concurrency-control-3/labs/shared) throwaway cluster, which turns autovacuum off, so dead versions stay until the test vacuums.

## 4. The lab: MVCC on a real PostgreSQL, looked at directly
<!-- bite: c20f0df1-631f-493b-8132-1c005d48af70 -->

```python
"""MVCC on a real PostgreSQL 18, looked at directly: row versions on the page, snapshots, what blocks vacuum,
HOT updates, deadlocks, and the DDL lock queue. Run through ../shared/with-postgres.sh.
Connections are stepped one statement at a time; where a session must block, it runs in a thread, and the test
waits until PostgreSQL reports it waiting before going on."""
import threading
import time
import unittest

import psycopg
from psycopg import errors


def connect() -> psycopg.Connection:
    return psycopg.connect(autocommit=True)  # every BEGIN and COMMIT below is explicit


def value(conn: psycopg.Connection, sql: str, params=()) -> object:
    return conn.execute(sql, params).fetchone()[0]


def wait_until_blocked(watcher: psycopg.Connection, pid: int) -> None:
    """Waits until the session with this backend pid is waiting for a lock: the moment to take the next step."""
    for _ in range(500):
        if value(watcher, "SELECT wait_event_type FROM pg_stat_activity WHERE pid = %s", [pid]) == "Lock":
            return
        time.sleep(0.01)
    raise AssertionError(f"session {pid} never waited for a lock")


class Mvcc(unittest.TestCase):
    def setUp(self):
        self.a, self.b = connect(), connect()
        self.a.execute("""
            CREATE EXTENSION IF NOT EXISTS pageinspect;
            CREATE EXTENSION IF NOT EXISTS pgstattuple;
            DROP TABLE IF EXISTS accounts;
            CREATE TABLE accounts (id int PRIMARY KEY, email text NOT NULL, balance int NOT NULL) WITH (fillfactor = 90);
            CREATE INDEX accounts_email ON accounts (email);
            INSERT INTO accounts SELECT i, 'user' || i || '@example.com', 100 FROM generate_series(1, 1000) i;
        """)
        self.a.execute("VACUUM accounts")  # on its own: VACUUM can't run in the transaction a multi-statement call makes

    def tearDown(self):
        self.a.close()
        self.b.close()

    def versions_on_page(self, page: int = 0) -> int:
        """Row versions physically present on a heap page, live or dead."""
        return value(self.a, "SELECT count(*) FROM heap_page_items(get_raw_page('accounts', %s)) WHERE t_data IS NOT NULL", [page])

    def test_an_update_writes_a_new_version_and_the_old_one_stays_while_a_snapshot_needs_it(self):
        before = self.versions_on_page()
        self.b.execute("BEGIN ISOLATION LEVEL REPEATABLE READ")
        self.assertEqual(value(self.b, "SELECT balance FROM accounts WHERE id = 1"), 100)  # b's snapshot needs version 1
        xmin, ctid = self.a.execute("SELECT xmin::text, ctid::text FROM accounts WHERE id = 1").fetchone()
        self.a.execute("UPDATE accounts SET balance = 90 WHERE id = 1")
        new_xmin, new_ctid = self.a.execute("SELECT xmin::text, ctid::text FROM accounts WHERE id = 1").fetchone()
        self.assertNotEqual((new_xmin, new_ctid), (xmin, ctid))  # a new version, by a new transaction, in a new place
        self.assertEqual(self.versions_on_page(), before + 1)  # the old one is still on the page...
        self.assertEqual(value(self.b, "SELECT balance FROM accounts WHERE id = 1"), 100)  # ...because b still reads it
        self.b.execute("COMMIT")  # now nobody needs the old version
        self.a.execute("VACUUM accounts")  # (a later read may prune it from the page sooner; VACUUM always does)
        self.assertEqual(self.versions_on_page(), before)

    def test_readers_and_writers_dont_block_each_other(self):
        self.a.execute("BEGIN ISOLATION LEVEL REPEATABLE READ")
        self.assertEqual(value(self.a, "SELECT balance FROM accounts WHERE id = 1"), 100)  # a's snapshot is taken here
        self.b.execute("SET lock_timeout = '100ms'")  # if b had to wait for a, this would raise
        self.b.execute("UPDATE accounts SET balance = 50 WHERE id = 1")  # finishes at once
        self.assertEqual(value(self.a, "SELECT balance FROM accounts WHERE id = 1"), 100)  # a still reads its version
        self.a.execute("COMMIT")
        self.assertEqual(value(self.a, "SELECT balance FROM accounts WHERE id = 1"), 50)

    def test_writers_still_block_writers(self):
        self.a.execute("BEGIN")
        self.a.execute("UPDATE accounts SET balance = 90 WHERE id = 1")
        self.b.execute("SET lock_timeout = '100ms'")
        with self.assertRaises(errors.LockNotAvailable):
            self.b.execute("UPDATE accounts SET balance = 80 WHERE id = 1")
        self.b.execute("UPDATE accounts SET balance = 80 WHERE id = 2")  # a different row: no conflict
        self.a.execute("COMMIT")

    def test_an_open_snapshot_stops_vacuum_removing_anything(self):
        self.a.execute("BEGIN ISOLATION LEVEL REPEATABLE READ")
        value(self.a, "SELECT 1")  # a's snapshot exists from its first statement, whatever it reads
        self.b.execute("UPDATE accounts SET balance = balance + 1")  # 1,000 dead versions
        self.b.execute("VACUUM accounts")
        self.assertEqual(value(self.b, "SELECT dead_tuple_count FROM pgstattuple('accounts')"), 1000)  # all kept for a
        self.a.execute("COMMIT")
        self.b.execute("VACUUM accounts")
        self.assertEqual(value(self.b, "SELECT dead_tuple_count FROM pgstattuple('accounts')"), 0)

    def test_hot_updates_skip_the_indexes_other_updates_touch_them_all(self):
        def pkey_entries() -> int:  # entries in the primary key's index for row 1 (the index is small: one leaf)
            return value(self.a, "SELECT count(*) FROM bt_page_items('accounts_pkey', 1) WHERE data = '01 00 00 00 00 00 00 00'")

        self.assertEqual(pkey_entries(), 1)
        self.a.execute("UPDATE accounts SET balance = 1 WHERE id = 1")  # no indexed column changed: a HOT update
        self.assertEqual(pkey_entries(), 1)  # the index wasn't touched
        self.a.execute("UPDATE accounts SET email = 'new@example.com' WHERE id = 1")  # an indexed column changed
        self.assertEqual(pkey_entries(), 2)  # so every index gets a new entry, even the primary key, whose value didn't change

    def test_a_deadlock_is_detected_and_one_transaction_is_chosen_as_the_victim(self):
        for conn in (self.a, self.b):
            conn.execute("SET deadlock_timeout = '100ms'")  # how long to wait before checking for a cycle
        self.a.execute("BEGIN")
        self.b.execute("BEGIN")
        self.a.execute("UPDATE accounts SET balance = 1 WHERE id = 1")  # a holds row 1
        self.b.execute("UPDATE accounts SET balance = 2 WHERE id = 2")  # b holds row 2
        outcome: dict[str, BaseException | None] = {}

        def a_wants_row_2():
            try:
                self.a.execute("UPDATE accounts SET balance = 1 WHERE id = 2")
                outcome["a"] = None
            except psycopg.Error as e:
                outcome["a"] = e

        waiting = threading.Thread(target=a_wants_row_2)
        waiting.start()
        wait_until_blocked(self.b, self.a.info.backend_pid)
        try:
            self.b.execute("UPDATE accounts SET balance = 2 WHERE id = 1")  # b wants row 1: a cycle
            outcome["b"] = None
        except psycopg.Error as e:
            outcome["b"] = e
        waiting.join()
        victims = [who for who, error in outcome.items() if isinstance(error, errors.DeadlockDetected)]
        self.assertEqual(len(victims), 1)  # exactly one was rolled back; the other got its row
        for conn in (self.a, self.b):
            conn.execute("ROLLBACK")

    def test_locking_rows_in_the_same_order_cannot_deadlock(self):
        self.a.execute("BEGIN")
        self.a.execute("SELECT * FROM accounts WHERE id IN (1, 2) ORDER BY id FOR UPDATE")  # both rows, in id order
        self.b.execute("BEGIN")
        self.b.execute("SET LOCAL lock_timeout = '100ms'")
        with self.assertRaises(errors.LockNotAvailable):  # b simply waits its turn at row 1; no cycle is possible
            self.b.execute("SELECT * FROM accounts WHERE id IN (1, 2) ORDER BY id FOR UPDATE")
        self.b.execute("ROLLBACK")
        self.a.execute("COMMIT")

    def test_a_waiting_alter_table_blocks_every_query_queued_behind_it(self):
        c = connect()
        self.a.execute("BEGIN")
        self.a.execute("SELECT count(*) FROM accounts")  # a holds a weak lock until it commits
        alter_error: list[BaseException] = []

        def alter():
            try:
                self.b.execute("ALTER TABLE accounts ADD COLUMN note text")  # needs an exclusive lock: waits for a
            except psycopg.Error as e:
                alter_error.append(e)

        waiting = threading.Thread(target=alter)
        waiting.start()
        wait_until_blocked(c, self.b.info.backend_pid)
        c.execute("SET lock_timeout = '200ms'")
        with self.assertRaises(errors.LockNotAvailable):  # a plain SELECT now queues behind the waiting ALTER
            c.execute("SELECT count(*) FROM accounts")
        self.a.execute("COMMIT")  # a finishes; the ALTER runs; the queue drains
        waiting.join()
        self.assertEqual(alter_error, [])
        self.assertEqual(value(c, "SELECT count(*) FROM accounts"), 1000)

        # The fix: give the migration a lock_timeout, so it gives up instead of building a queue.
        self.a.execute("BEGIN")
        self.a.execute("SELECT count(*) FROM accounts")
        self.b.execute("SET lock_timeout = '200ms'")
        with self.assertRaises(errors.LockNotAvailable):
            self.b.execute("ALTER TABLE accounts ADD COLUMN another text")
        self.assertEqual(value(c, "SELECT count(*) FROM accounts"), 1000)  # nothing queued: reads carry on
        self.a.execute("COMMIT")
        c.close()


if __name__ == "__main__":
    unittest.main()
```

## 4. The lab: where the code lives, and how to run it
<!-- bite: 51e19bff-89ba-4bb5-ab69-5347f6c7a956 -->

**Lab:** the code is in [`databases/28-mvcc-and-concurrency-control-3/labs/python/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/databases/28-mvcc-and-concurrency-control-3/labs/python). From the vault root, `python3 labs/run.py mvcc-and-concurrency-control/python` runs it and checks this page still shows the same code. It needs PostgreSQL 16 or later installed. Expect 8 passing tests in a couple of seconds.

## Common pitfalls
<!-- bite: 63d53995-98b5-4e81-bd30-f7d2b6a451da -->

1. **An open transaction left idle.** It blocks vacuum database-wide. Set `idle_in_transaction_session_timeout`.
2. **Schema migrations without `lock_timeout`.** One slow query plus one `ALTER TABLE` stops all access to the table.
3. **Indexing a frequently updated column without thinking.** Every update of it becomes non-HOT and writes to every index.
4. **Locking rows in whatever order the code happens to reach them.** Sort first.
5. **Treating deadlocks and serialization failures as bugs.** They're expected: retry.
6. **Leaving autovacuum at its defaults for a billion-row table.** Hundreds of millions of dead rows build up before it starts.
7. **Forgetting replication slots for replicas that no longer exist.** They hold back vacuum and fill the disk with log.

## Limits: versions are not free
<!-- bite: e9f8f90c-0249-40b9-b583-621d380582f7 -->

- **Old versions cost space and scans.** Until `VACUUM` runs, indexes point at dead versions too, and reads pay to skip them.
- **One snapshot gates the whole database.** Cleanup horizons are global: an idle reader in one corner blocks reclamation everywhere.
- **HOT is conditional.** It needs no indexed column changed and room on the same page; a full page makes even a small update non-HOT.
- **Writers still queue.** MVCC removes reader-writer blocking, not writer-writer blocking on the same row, and DDL lock queues remain a production hazard.

## Check your understanding
<!-- bite: ee2cf0c6-cd6f-4b11-a8a0-67faed20b0c6 -->

Attempt these without the note, then compare your reasoning with the answers.

1. <!-- q: mcq id="f85ebe78" -->
   An `ALTER TABLE` is waiting for a lock because a long transaction is using the table. New plain `SELECT`s on that table now hang too. Why?

   - [ ] `SELECT` always waits for `ALTER TABLE`
   - [x] Table locks are granted in queue order, and a new `SELECT`'s lock conflicts with the `ACCESS EXCLUSIVE` lock the `ALTER TABLE` is queued for
   - [ ] The long transaction blocks all reads
   - [ ] Vacuum has locked the table

   <details><summary>Answer</summary>

   Queue order. The `ALTER TABLE` waits for `ACCESS EXCLUSIVE`, and each new `SELECT` needs `ACCESS SHARE`, which conflicts with that, so it queues behind it, even though it doesn't conflict with the transaction holding things up. Set a short `lock_timeout` on migrations.

   </details>

2. <!-- q: open id="7bc0f6c7" -->
   Two transactions transfer money between accounts 1 and 2, in opposite directions. How do they deadlock, and what one change to the code prevents it?

   <details><summary>Answer</summary>

   One locks account 1 and wants 2; the other locks 2 and wants 1: a cycle. Always lock both accounts in ascending ID order, for example with `SELECT … WHERE id IN (1, 2) ORDER BY id FOR UPDATE` at the start, so the second transfer simply waits for the first.

   </details>

## Check your understanding: worked problems
<!-- bite: e1a46700-e697-470a-877f-ded717229747 -->

Work each one on paper first, then open the answer. Fresh numbers, same rules.

1. <!-- q: mcq id="c2f273c5" -->
   Two transfers both lock accounts 1 and 2 in ascending id order. What happens when the second transfer starts while the first is mid-transaction?

   - [ ] A deadlock cycle opens and one is cancelled
   - [x] The second simply waits at account 1; no cycle can form
   - [ ] Both proceed by reading different versions
   - [ ] The first is automatically rolled back

   <details><summary>Answer</summary>

   It waits at account 1. With one agreed order there is no way to hold 2 while wanting 1, so the waits-for graph stays acyclic — worked example 5's ordered shape.

   </details>

## Practice — independent task
<!-- bite: 506a345a-c284-481a-8938-ffec4b71be37 -->

**Find what's blocking, in a real database.**

1. In two `psql` sessions on your flagship's development database, reproduce a lock wait: session 1 updates a row inside an open transaction, session 2 updates the same row.
2. From a third session, write one query on `pg_stat_activity` and `pg_locks` (or `pg_blocking_pids(pid)`) that shows which session is blocked, which session blocks it, how long it's waited, and the blocker's last query.
3. Reproduce an idle open transaction, update rows in another session, and show with `pg_stat_user_tables` or `pgstattuple` that vacuum can't clean them, then that it can once the idle transaction ends.

**Done when:** you have your blocking query saved somewhere you'll find it during an incident, the two experiments written up with their numbers, and the `idle_in_transaction_session_timeout` you'd set for your project and why.

<details>
<summary>Hints — after your attempt</summary>

- `SELECT pid, pg_blocking_pids(pid), wait_event_type, now() - query_start, query FROM pg_stat_activity WHERE cardinality(pg_blocking_pids(pid)) > 0;` is most of it. Join back to `pg_stat_activity` for the blocker's query.
- `VACUUM (VERBOSE) table` reports how many dead row versions "cannot be removed yet".

</details>

## Before moving on
<!-- bite: 252b0e3d-56f3-4083-9721-74a748d0b64f -->

You can explain how versions and snapshots let readers and writers work without blocking, say what vacuum does and what blocks it, explain HOT updates and why PostgreSQL updates touch every index, prevent deadlocks by ordering, and run a migration with `lock_timeout`.

**Recap.** MVCC keeps several versions of each row, marked with the transactions that created and replaced them, so each transaction reads its snapshot's versions without read locks: readers and writers don't block each other, though writers still block writers. PostgreSQL keeps old versions in the table, so updates write whole new versions (touching every index unless the update is HOT), dead versions accumulate, and `VACUUM` must clean them up. Any open snapshot, anywhere, stops that. Freeze old transaction IDs before wraparound. Deadlocks are detected and one transaction is cancelled; consistent lock order prevents them. And a waiting `ALTER TABLE` queues every query behind it unless it has a `lock_timeout`.

**Next:** [[databases/29-durability-and-recovery-1|Durability and Recovery]]. Changes no longer clash while the database runs; next, how a committed change survives when the power goes off mid-write. (In SWE 103 the next week is the web end to end, starting with [[networking/10-dns-in-depth/index|DNS]].)

## Related
<!-- bite: f85e100f-eb3b-40eb-9edb-b8b8a64a8cc0 -->

- Previous: [[databases/27-mvcc-and-concurrency-control-2/index|27 — MVCC and Concurrency Control 2: Old Versions, VACUUM and Wraparound]] — where PostgreSQL and InnoDB keep old versions, HOT updates, `VACUUM` and what blocks it, and transaction ID wraparound.

- [[databases/23-transactions-and-acid-1/index|Transactions and ACID]]: the guarantees this implements
- [[databases/29-durability-and-recovery-1|Durability and recovery]]: the log underneath
- [[databases/35-operating-a-database-1|Operating a database]]: vacuum, bloat and monitoring in production
- [[os/06-concurrency-primitives|Concurrency primitives]]: locks one layer down
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: bca32ece-ede7-433d-8755-a186d1848679 -->

**Level:** Advanced. **Covers:** Locks, the migration that queues everything, deadlocks and how to prevent them, and the lab on a real PostgreSQL.
