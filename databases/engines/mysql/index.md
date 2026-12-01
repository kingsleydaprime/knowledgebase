# MySQL

## What MySQL is

**MySQL is a free relational database that runs a huge share of the web, from WordPress to large social networks. This subject's lessons are coming soon.**

This subject will teach every idea in the [[databases/index|databases subject]] from MySQL's side: how you model data in it, query it, index it, keep it correct when many people write at once, and run it in production. The databases subject stays the theory that is true of every engine; this one is what MySQL actually does. Kind of database: relational.

**To read today:** [[databases/mysql-reference|the MySQL reference]] covers much of this already, as one long reference page. It will be folded into the lessons.

## The project

Every database engine subject builds the same thing: **the data layer for Mama Put**, a food-ordering business. That means the menu, customers, orders, payments and the reports the owner reads each evening. Because every engine builds the same project, you can put two of them side by side and see what each one makes easy and what it makes hard.

## Lesson plan

The lessons aren't written yet. This is the plan.

1. **01 — Installing MySQL and connecting**: running it on your laptop and talking to it for the first time.
2. **02 — Modelling the data**: tables, types and storage engines (InnoDB).
3. **03 — Querying**: SQL in MySQL's dialect, and where it differs from PostgreSQL.
4. **04 — Indexes**: B-tree indexes and InnoDB's clustered primary key, read with `EXPLAIN`.
5. **05 — Transactions and concurrency**: InnoDB transactions, locking and isolation levels.
6. **06 — How it stores data**: InnoDB pages, the redo log and the buffer pool.
7. **07 — Replication and scaling**: binlog replication and group replication.
8. **08 — Backups and recovery**: `mysqldump`, physical backups and point-in-time recovery.
9. **09 — Operating it**: monitoring, tuning and the mistakes that take it down.
10. **10 — From a backend**: using it from application code, with connection pooling and migrations.

## About this subject

Status: scaffold, lessons coming soon (2026-12-01). Part of [[databases/engines/index|database engines]].
