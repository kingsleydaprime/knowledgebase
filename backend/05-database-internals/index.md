# 05. Database Internals

Where state actually lives, and the correctness problems that appear the moment two requests touch the same row.

**This section is about what the database does with your queries: how it finds rows, how it keeps two requests from corrupting each other, and how the code around it (the ORM, the pool, migrations) helps or hurts.**

## Lessons

From here on, Mama Put's orders live in PostgreSQL. Each lesson grows one folder, `store/`, with a real database and small tools for looking at what it does. The labs run every query against a throwaway PostgreSQL, so every plan and page count in a lesson is measured.

### Indexes

1. [[backend/05-database-internals/01-indexes-1/index|01 — Indexes 1: Finding One Order Without Reading Them All]]: a full table scan of 1,149 pages against an index reading 7, inside a B-tree, and why it stays fast as the table grows.
2. [[backend/05-database-internals/02-indexes-2/index|02 — Indexes 2: Choosing Indexes for the Queries You Actually Run]]: composite indexes in filter-then-sort order, skip scans, functions that hide an index, 2.7 times the writing with 4 extra indexes, and finding indexes nobody uses.

### B-trees and LSM trees

3. [[backend/05-database-internals/03-btrees-and-lsm-trees-1/index|03 — B-Trees and LSM Trees 1: How a B-Tree Takes Writes]]: changing pages in place, page splits, and random UUIDv4 ids against UUIDv7 and `bigint`: two-thirds-full leaves and about 460 pages changed by 1,000 inserts, against 13.
4. [[backend/05-database-internals/04-btrees-and-lsm-trees-2/index|04 — B-Trees and LSM Trees 2: Writing Everything Down, Tidying Up Later]]: a small LSM tree built by hand: memtable, sorted runs, reads that check 40 files, tombstones, compaction, and choosing between the two designs.

### Still to write (planned 2026-11-29)

5. Query Plans 1: reading `EXPLAIN`, step by step.
6. Query Plans 2: `EXPLAIN ANALYZE` on a slow endpoint, estimates against actual rows, and stale statistics.
7. Transactions 1: all or nothing, one client from the pool per transaction, and where the boundary goes.
8. Transactions 2: two requests, one row: the lost update, an atomic `UPDATE`, `SELECT … FOR UPDATE`, and a version column.
9. Isolation Levels 1: what Read Committed and Repeatable Read each let through.
10. Isolation Levels 2: write skew, Serializable, and retrying serialization failures.
11. ORMs and N+1: counting the queries an ORM really sends.
12. The Connection Pool: sizing it, waiting for it, and leaking it.
13. Migrations on a Live Table: expand, migrate, contract; `CREATE INDEX CONCURRENTLY`; lock timeouts.

The old lesson stays until lessons 07, 11 and 13 replace its parts:

- [[backend/05-database-internals/01-databases-in-the-backend|Databases in the Backend]]: ORMs, migrations, transactions and indexing in one page, from the application's side.

## Go deeper elsewhere
This section is deliberately thin because the depth already exists:
- [[databases/database-design-reference|Database design]] · [[databases/sql-reference|SQL]] · [[databases/nosql-reference|NoSQL]] · [[databases/mysql-reference|MySQL]] — the reference layer
- [[databases/interview/01-sql-modelling-and-internals|Databases interview]] — **the sharpest material**: index internals, isolation levels and write skew, `EXPLAIN`, connection pool sizing, and safely migrating a 500M-row table
- [[architecture/04-distributed-systems/10-distributed-transactions|Distributed transactions]] — isolation and MVCC in depth

## The backend-specific parts
- **Transaction boundaries belong in the service layer**, not the repository — the service knows what must succeed together. → [[backend/04-structuring-a-backend/01-layers-controllers-services-repositories/index|layers]]
- **Concurrent writes are a correctness problem**: optimistic locking (`@Version`), pessimistic (`SELECT … FOR UPDATE`), or an atomic conditional `UPDATE … WHERE qty > 0`. Know which your isolation level requires.
- **The connection pool is usually your real concurrency limit** — and smaller is often faster. Time spent waiting for a connection is invisible unless you instrument it.
- **N+1 queries** are the most common performance regression, and they exhaust the pool, which makes them a *service-wide* incident. → [[backend/interview/01-production-debugging|production debugging]]
- **Migrations must be backwards-compatible** with the currently-running code — expand, migrate, contract.

## Related
- [[backend/index|Backend course]]
