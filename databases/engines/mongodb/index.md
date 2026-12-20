# MongoDB

## What MongoDB is

**MongoDB is a document database: it stores records as JSON-like documents instead of rows in tables.**

This subject teaches every idea in the [[databases/index|databases subject]] from MongoDB's side: how you model data in it, query it, index it, keep it correct when many people write at once, and run it in production. The databases subject stays the theory that is true of every engine; this one is what MongoDB actually does. Kind of database: document.

The document model as an idea lives in its home lesson, [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]]; the MongoDB stretches of the former NoSQL reference page are folded into these lessons and credited in each lesson's About note.

## The project

Every database engine subject builds the same thing: **the data layer for Mama Put**, a food-ordering business. That means the menu, customers, orders, payments and the reports the owner reads each evening. Because every engine builds the same project, you can put two of them side by side and see what each one makes easy and what it makes hard.

In this subject the schema grows lesson to lesson as documents: dishes with embedded variants in lesson 02, a modelled 50,000-order copy for indexes in lesson 04, replica sets and shards in lesson 07, and the expand-contract migration in lesson 10. Names, prices and order totals match the relational subject's seed throughout.

## Lesson plan

All 10 lessons are written: about 36,500 words and 41 diagrams across the subject. Lesson commands pin `mongo:7`, labelled unverified, because no mongo image exists locally and nothing was pulled or installed while writing; documents, pipelines and counts are Python models asserted in `scripts/diagrams/db_engines_mongodb.py`, and the first real runs are queued to replace the modelled labels.

- [[databases/engines/mongodb/00-introduction|00 — Introduction to MongoDB]]: what it is and the route through this subject.
1. [[databases/engines/mongodb/01-installing-mongodb-and-connecting|01 — Installing MongoDB and Connecting]]: running it on your laptop and talking to it for the first time.
2. [[databases/engines/mongodb/02-modelling-the-data|02 — Modelling the Data]]: documents and collections, and when to embed or reference.
3. [[databases/engines/mongodb/03-querying|03 — Querying]]: queries and the aggregation pipeline.
4. [[databases/engines/mongodb/04-indexes|04 — Indexes]]: single-field, compound and multikey indexes, read with `explain()`.
5. [[databases/engines/mongodb/05-transactions-and-concurrency|05 — Transactions and Concurrency]]: multi-document transactions and write concerns.
6. [[databases/engines/mongodb/06-how-it-stores-data|06 — How It Stores Data]]: WiredTiger and the journal.
7. [[databases/engines/mongodb/07-replication-and-scaling|07 — Replication and Scaling]]: replica sets and sharding.
8. [[databases/engines/mongodb/08-backups-and-recovery|08 — Backups and Recovery]]: `mongodump`, snapshots and restoring.
9. [[databases/engines/mongodb/09-operating-it|09 — Operating It]]: monitoring, tuning and the mistakes that take it down.
10. [[databases/engines/mongodb/10-from-a-backend|10 — From a Backend]]: using it from application code, with connection pooling and migrations.

## About this subject

Status: complete, 10 lessons (2026-12-14), written not run with modelled counts queued live. Part of [[databases/engines/index|database engines]].
