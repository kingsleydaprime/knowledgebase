# MongoDB

## What MongoDB is

**MongoDB is a document database: it stores records as JSON-like documents instead of rows in tables.**

This subject teaches every idea in the [[databases/index|databases subject]] from MongoDB's side: how you model data in it, query it, index it, keep it correct when many people write at once, and run it in production. The databases subject stays the theory that is true of every engine; this one is what MongoDB actually does. Kind of database: document.

The document model as an idea lives in its home lesson, [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]]; the MongoDB stretches of the former NoSQL reference page are folded into these lessons and credited in each lesson's About note.

## The project

Every database engine subject builds the same thing: **the data layer for Mama Put**, a food-ordering business. That means the menu, customers, orders, payments and the reports the owner reads each evening. Because every engine builds the same project, you can put two of them side by side and see what each one makes easy and what it makes hard.

In this subject the schema grows lesson to lesson as documents: dishes with embedded variants in lesson 02, a modelled 50,000-order copy for indexes in lesson 05, replica sets and shards in lesson 08, and the expand-contract migration in lesson 12. Names, prices and order totals match the relational subject's seed throughout.

## Lesson plan

All 12 lessons are written (10 topics, the long ones in two parts): about 36,500 words and 41 diagrams across the subject. Lesson commands pin `mongo:7`, labelled unverified, because no mongo image exists locally and nothing was pulled or installed while writing; documents, pipelines and counts are Python models asserted in `scripts/diagrams/db_engines_mongodb.py`, and the first real runs are queued to replace the modelled labels.

- [[databases/engines/mongodb/00-introduction|00 — Introduction to MongoDB]]: what it is and the route through this subject.
1. [[databases/engines/mongodb/01-installing-mongodb-and-connecting|01 — Installing MongoDB and Connecting]]: running it on your laptop and talking to it for the first time.
2. [[databases/engines/mongodb/02-modelling-the-data|02 — Modelling the Data]]: documents and collections, and when to embed or reference.
3. [[databases/engines/mongodb/03-querying-1|03 — Querying 1: find, Updates and Pipelines]]: `find`, updates, and aggregation pipelines with `$lookup` and `$unwind`.
4. [[databases/engines/mongodb/04-querying-2|04 — Querying 2: find, Updates and Pipelines, Worked]]: dishes by tag, a nested field, the evening pipeline stage by stage, unwinding tags, and group then look up.
5. [[databases/engines/mongodb/05-indexes|05 — Indexes]]: single-field, compound and multikey indexes, read with `explain()`.
6. [[databases/engines/mongodb/06-transactions-and-concurrency|06 — Transactions and Concurrency]]: multi-document transactions and write concerns.
7. [[databases/engines/mongodb/07-how-it-stores-data|07 — How It Stores Data]]: WiredTiger and the journal.
8. [[databases/engines/mongodb/08-replication-and-scaling-1|08 — Replication and Scaling 1: Replica Sets and Sharding]]: replica sets, elections and read preference, and sharding with its key.
9. [[databases/engines/mongodb/09-replication-and-scaling-2|09 — Replication and Scaling 2: Replica Sets and Sharding, Worked]]: majority arithmetic, the stale window on a secondary, hashed spread, and a rising range key.
10. [[databases/engines/mongodb/10-backups-and-recovery|10 — Backups and Recovery]]: `mongodump`, snapshots and restoring.
11. [[databases/engines/mongodb/11-operating-it|11 — Operating It]]: monitoring, tuning and the mistakes that take it down.
12. [[databases/engines/mongodb/12-from-a-backend|12 — From a Backend]]: using it from application code, with connection pooling and migrations.

## About this subject

Status: complete, 12 lessons (2026-12-14), written not run with modelled counts queued live. Part of [[databases/engines/index|database engines]].
