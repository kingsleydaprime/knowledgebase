# MySQL

## What MySQL is

**MySQL is a free relational database that runs a huge share of the web, from WordPress to large social networks.**

This subject teaches every idea in the [[databases/index|databases subject]] from MySQL's side: how you model data in it, query it, index it, keep it correct when many people write at once, and run it in production. The databases subject stays the theory that is true of every engine; this one is what MySQL actually does. Kind of database: relational.

**To read today:** the lessons below, folded from the former long MySQL reference page (removed at merge; its setup and administration material now lives in lessons 01 and 09).

## The project

Every database engine subject builds the same thing: **the data layer for Mama Put**, a food-ordering business. That means the menu, customers, orders, payments and the reports the owner reads each evening. Because every engine builds the same project, you can put two of them side by side and see what each one makes easy and what it makes hard.

In this subject the schema is the canonical one in InnoDB form: the four tables in lesson 02, the 50,000-order constructed copy for indexes in lesson 04, replication copies in lesson 07, and the expand-contract migration in lesson 10.

## Lesson plan

All 11 lessons are written (10 topics, the long ones in two parts): about 39,000 words and 41 diagrams across the subject. Lesson commands pin `mysql:8`, labelled unverified throughout: no MySQL or MariaDB image existed locally when the lessons were written and none was pulled, so every lesson is written-not-run, its counts are asserted models in `scripts/diagrams/db_engines_mysql.py`, and its live-server shapes are queued in LIVE-RUNS-TODO.

- [[databases/engines/mysql/00-introduction|00 — Introduction to MySQL]]: what it is and the route through this subject.
1. [[databases/engines/mysql/01-installing-mysql-and-connecting|01 — Installing MySQL and Connecting]]: running it on your laptop and talking to it for the first time.
2. [[databases/engines/mysql/02-modelling-the-data|02 — Modelling the Data]]: tables, types and storage engines (InnoDB).
3. [[databases/engines/mysql/03-querying|03 — Querying]]: SQL in MySQL's dialect, and where it differs from PostgreSQL.
4. [[databases/engines/mysql/04-indexes|04 — Indexes]]: B-tree indexes and InnoDB's clustered primary key, read with `EXPLAIN`.
5. [[databases/engines/mysql/05-transactions-and-concurrency|05 — Transactions and Concurrency]]: InnoDB transactions, locking and isolation levels.
6. [[databases/engines/mysql/06-how-it-stores-data|06 — How It Stores Data]]: InnoDB pages, the redo log and the buffer pool.
7. [[databases/engines/mysql/07-replication-and-scaling|07 — Replication and Scaling]]: binlog replication and group replication.
8. [[databases/engines/mysql/08-backups-and-recovery|08 — Backups and Recovery]]: `mysqldump`, physical backups and point-in-time recovery.
9. [[databases/engines/mysql/09-operating-it|09 — Operating It]]: monitoring, tuning and the mistakes that take it down.
10. [[databases/engines/mysql/10-from-a-backend-1|10 — From a Backend 1: Pools, Parameters and Migrations]]: connection pools, parameters, and migrations around implicit commits.
11. [[databases/engines/mysql/11-from-a-backend-2|11 — From a Backend 2: Pools, Parameters and Migrations, Worked]]: the pool budget, a parameterised take, an injection string kept as data, a retried transaction, and a batched backfill.

## About this subject

Status: complete, 11 lessons (2026-12-14). Written-not-run: no MySQL image was available locally, so the live run on `mysql:8` is queued rather than claimed. Part of [[databases/engines/index|database engines]].
