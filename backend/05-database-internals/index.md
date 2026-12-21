# 05. Database Internals

**This section is about what the database does with your queries: how it finds rows, how it keeps two requests from corrupting each other, and how the code around it (the ORM, the pool, migrations) helps or hurts.**

## Lessons

From here on, Mama Put's orders live in PostgreSQL. Each lesson grows one folder, `store/`, with a real database and small tools for looking at what it does. The labs run every query against a throwaway PostgreSQL, so every plan and page count in a lesson is measured.

### Indexes

1. [[backend/05-database-internals/01-indexes-1/index|01 — Indexes 1: Finding One Order Without Reading Them All]]: a full table scan of 1,149 pages against an index reading 7, inside a B-tree, and why it stays fast as the table grows.
2. [[backend/05-database-internals/02-indexes-2/index|02 — Indexes 2: Choosing Indexes for the Queries You Actually Run]]: composite indexes in filter-then-sort order, skip scans, functions that hide an index, 2.7 times the writing with 4 extra indexes, and finding indexes nobody uses.

### B-trees and LSM trees

3. [[backend/05-database-internals/03-btrees-and-lsm-trees-1/index|03 — B-Trees and LSM Trees 1: How a B-Tree Takes Writes]]: changing pages in place, page splits, and random UUIDv4 ids against UUIDv7 and `bigint`: two-thirds-full leaves and about 460 pages changed by 1,000 inserts, against 13.
4. [[backend/05-database-internals/04-btrees-and-lsm-trees-2/index|04 — B-Trees and LSM Trees 2: Writing Everything Down, Tidying Up Later]]: a small LSM tree built by hand: memtable, sorted runs, reads that check 40 files, tombstones, compaction, and choosing between the two designs.

### Query plans

5. [[backend/05-database-internals/05-query-plans-1/index|05 — Query Plans 1: Reading EXPLAIN, Step by Step]]: the database's recipe for a query, read from the bottom up, and where its costs come from.
6. [[backend/05-database-internals/06-query-plans-2/index|06 — Query Plans 2: EXPLAIN ANALYZE and a Plan That Went Wrong]]: guesses against what really happened, and a plan ruined by out-of-date statistics.

### Transactions

7. [[backend/05-database-internals/07-transactions-1/index|07 — Transactions 1: All or Nothing]]: keeping an order's writes together, and the connection-pool mistake that quietly breaks transactions.
8. [[backend/05-database-internals/08-transactions-2/index|08 — Transactions 2: Two Requests, One Row]]: two customers buying the last plate, and three ways to stop both getting it.

### Isolation levels

9. [[backend/05-database-internals/09-isolation-levels-1/index|09 — Isolation Levels 1: What Each Transaction Is Allowed to See]]: Read Committed against Repeatable Read on an end-of-day report.
10. [[backend/05-database-internals/10-isolation-levels-2/index|10 — Isolation Levels 2: Write Skew, Serializable and Retrying]]: two cooks going home at once, Serializable refusing one, and the retry loop it needs.

### The code around the database

11. [[backend/05-database-internals/11-orms-and-n-plus-1/index|11 — ORMs and N+1: Counting the Queries You Really Send]]: one page sending 501 queries, and cutting it to 2 or 1.
12. [[backend/05-database-internals/12-the-connection-pool/index|12 — The Connection Pool: Sizing It, Waiting for It, Leaking It]]: requests waiting for a connection, a leak that empties the pool, and choosing its size.
13. [[backend/05-database-internals/13-migrations-on-a-live-table/index|13 — Migrations on a Live Table: Changing the Schema While Orders Keep Coming]]: the lock queue, lock timeouts, building indexes concurrently, and expand, migrate, contract.

## By the end you'll be able to

By the end of this section you will be able to:

- read when an index helps, choose composite indexes, and explain B-trees and LSM trees;
- read EXPLAIN and EXPLAIN ANALYZE, and spot a plan ruined by stale statistics;
- keep writes together in transactions, stop two buyers getting the last plate, and pick an isolation level;
- catch N+1 queries, size and watch a connection pool, and migrate a live table without locking it.

## Go deeper elsewhere

The [[databases/index|Databases]] subject has the depth behind each lesson here; every lesson links the part it builds on. Also:

- [[databases/interview/01-sql-modelling-and-internals|Databases interview]]: index internals, isolation levels and write skew, `EXPLAIN`, pool sizing, and migrating a 500-million-row table, as interview answers.
- [[architecture/04-distributed-systems/10-distributed-transactions|Distributed transactions]]: when one transaction spans more than one database.

## Related
- [[backend/index|Backend course]]

## About this section

- **Level:** intermediate.
- **Checked:** the labs have been run; the numbers in the lessons are measured.
