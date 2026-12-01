# PostgreSQL

## What PostgreSQL is

**PostgreSQL is a free relational database, the one most new backends pick, and the one this vault's backend lessons use. This subject's lessons are coming soon.**

This subject will teach every idea in the [[databases/index|databases subject]] from PostgreSQL's side: how you model data in it, query it, index it, keep it correct when many people write at once, and run it in production. The databases subject stays the theory that is true of every engine; this one is what PostgreSQL actually does. Kind of database: relational.

## The project

Every database engine subject builds the same thing: **the data layer for Mama Put**, a food-ordering business. That means the menu, customers, orders, payments and the reports the owner reads each evening. Because every engine builds the same project, you can put two of them side by side and see what each one makes easy and what it makes hard.

## Lesson plan

The lessons aren't written yet. This is the plan.

1. **01 — Installing PostgreSQL and connecting**: running it on your laptop and talking to it for the first time.
2. **02 — Modelling the data**: tables and types (including `jsonb` and arrays).
3. **03 — Querying**: SQL with `psql`, CTEs and window functions.
4. **04 — Indexes**: B-tree, GIN and BRIN indexes, read with `EXPLAIN ANALYZE`.
5. **05 — Transactions and concurrency**: MVCC and the four isolation levels.
6. **06 — How it stores data**: the heap, the write-ahead log and `VACUUM`.
7. **07 — Replication and scaling**: streaming and logical replication.
8. **08 — Backups and recovery**: `pg_dump`, base backups and point-in-time recovery.
9. **09 — Operating it**: monitoring, tuning and the mistakes that take it down.
10. **10 — From a backend**: using it from application code, with connection pooling and migrations.

## About this subject

Status: scaffold, lessons coming soon (2026-12-01). Part of [[databases/engines/index|database engines]].
