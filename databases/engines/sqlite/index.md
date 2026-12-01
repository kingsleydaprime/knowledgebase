# SQLite

## What SQLite is

**SQLite is a whole SQL database in one file, built into phones, browsers and many apps, with no server to run. This subject's lessons are coming soon.**

This subject will teach every idea in the [[databases/index|databases subject]] from SQLite's side: how you model data in it, query it, index it, keep it correct when many people write at once, and run it in production. The databases subject stays the theory that is true of every engine; this one is what SQLite actually does. Kind of database: relational (embedded).

## The project

Every database engine subject builds the same thing: **the data layer for Mama Put**, a food-ordering business. That means the menu, customers, orders, payments and the reports the owner reads each evening. Because every engine builds the same project, you can put two of them side by side and see what each one makes easy and what it makes hard.

## Lesson plan

The lessons aren't written yet. This is the plan.

1. **01 — Installing SQLite and connecting**: running it on your laptop and talking to it for the first time.
2. **02 — Modelling the data**: tables, type affinity and `STRICT` tables.
3. **03 — Querying**: SQL with the `sqlite3` shell.
4. **04 — Indexes**: B-tree indexes, read with `EXPLAIN QUERY PLAN`.
5. **05 — Transactions and concurrency**: transactions, locking and the single writer.
6. **06 — How it stores data**: pages, the rollback journal and WAL mode.
7. **07 — Replication and scaling**: copying the file safely, and replication tools like Litestream.
8. **08 — Backups and recovery**: the backup API and `VACUUM INTO`.
9. **09 — Operating it**: monitoring, tuning and the mistakes that take it down.
10. **10 — From a backend**: using it from application code, with connection pooling and migrations.

## About this subject

Status: scaffold, lessons coming soon (2026-12-01). Part of [[databases/engines/index|database engines]].
