# DynamoDB

## What DynamoDB is

**DynamoDB is Amazon's key-value and document database, reached over an API instead of a SQL connection, where every table is designed around named keys and the queries you must answer.**

This subject teaches every idea in the [[databases/index|databases subject]] from DynamoDB's side: how you model data in it, query it, index it, keep it correct when many people write at once, and run it in production. The databases subject stays the theory that is true of every engine; this one is what DynamoDB actually does. Kind of database: key-value (managed, API-only).

In this subject DynamoDB is the production-shaped data layer modelled against DynamoDB Local on your laptop: one `mama-put` table holding customers, dishes, orders and payments under designed partition and sort keys, with the AWS service shapes as the target every local rehearsal points at.

## The project

Every database engine subject builds the same thing: **the data layer for Mama Put**, a food-ordering business. That means the menu, customers, orders, payments and the reports the owner reads each evening. Because every engine builds the same project, you can put two of them side by side and see what each one makes easy and what it makes hard.

In this subject the single table grows lesson to lesson: its $26$ modelled items in lesson 02, its designed reads and indexes in lessons 04 and 06, its guarded checkout clip in lesson 08, and its backend commands in lesson 16.

## Lesson plan

All 17 lessons are written (10 topics, the long ones in two parts): about 37,400 words and 47 diagrams across the subject. The stand-in taught here is DynamoDB Local (`amazon/dynamodb-local`) at `http://localhost:8000` with no version number claimed, because no Local image was present locally at authoring time and nothing was pulled or installed: every command is therefore labelled written-not-run and every count is modelled in Python in `scripts/diagrams/db_engines_dynamodb.py`, with AWS API shapes as the production target queued live. Local differs from the service throughout — no Global Tables, different streams, different limits and capacity — and each lesson says where.

- [[databases/engines/dynamodb/00-introduction|00 — Introduction to DynamoDB]]: what it is and the route through this subject.
1. [[databases/engines/dynamodb/01-installing-dynamodb-local-and-connecting|01 — Installing DynamoDB Local and Connecting]]: running the local stand-in on your laptop and talking to it with the AWS CLI for the first time.
2. [[databases/engines/dynamodb/02-modelling-the-data-1|02 — Modelling the Data 1: One Table from Four Questions]]: designing one table from its access questions, and the 400 KB item limit.
3. [[databases/engines/dynamodb/03-modelling-the-data-2|03 — Modelling the Data 2: One Table from Four Questions, Worked]]: the single table counted, Ada's partition, Jollof's adjacency list, and one order against the item limit.
4. [[databases/engines/dynamodb/04-querying-1|04 — Querying 1: GetItem, Query, Scan and Consistency]]: `GetItem`, `Query`, `Scan` and read consistency.
5. [[databases/engines/dynamodb/05-querying-2|05 — Querying 2: GetItem, Query, Scan and Consistency, Worked]]: one dish by key, Ada's orders, what a filter really saves, pending orders by scan, and two consistency prices.
6. [[databases/engines/dynamodb/06-indexes-1|06 — Indexes 1: Global, Local and Sparse Indexes]]: global, local and sparse indexes, and the rule of no query without an access path.
7. [[databases/engines/dynamodb/07-indexes-2|07 — Indexes 2: Global, Local and Sparse Indexes, Worked]]: two global indexes on one write, Jollof's orders, sparsity counted, Ada's ready orders, and four questions designed.
8. [[databases/engines/dynamodb/08-transactions-and-concurrency-1|08 — Transactions and Concurrency 1: Transactions, Conditions and Versions]]: the three-write checkout transaction, conditions, optimistic locking and their limits.
9. [[databases/engines/dynamodb/09-transactions-and-concurrency-2|09 — Transactions and Concurrency 2: Transactions, Conditions and Versions, Worked]]: the checkout landing, a guard refusing it, rival tills and versions, one conditional update, and the price of a transaction.
10. [[databases/engines/dynamodb/10-how-it-stores-data-1|10 — How It Stores Data 1: Capacity Units and Partitions]]: capacity units, partitions, hot partitions, adaptive capacity, and provisioned against on-demand.
11. [[databases/engines/dynamodb/11-how-it-stores-data-2|11 — How It Stores Data 2: Capacity Units and Partitions, Worked]]: read and write units by size, a query against a scan in units, the page boundary, and steady against spiky load priced.
12. [[databases/engines/dynamodb/12-replication-and-scaling|12 — Replication and Scaling]]: automatic partitioning at AWS scale, streams and Global Tables.
13. [[databases/engines/dynamodb/13-backups-and-recovery|13 — Backups and Recovery]]: point-in-time recovery, on-demand backup and restore.
14. [[databases/engines/dynamodb/14-operating-it-1|14 — Operating It 1: Throttles, Alarms and Cost]]: throttle signals, headroom and alarms, cost levers, and what DynamoDB Local cannot show.
15. [[databases/engines/dynamodb/15-operating-it-2|15 — Operating It 2: Throttles, Alarms and Cost, Worked]]: a throttled minute, headroom before it runs out, the top talkers, and the sparse-index lever counted.
16. [[databases/engines/dynamodb/16-from-a-backend-1|16 — From a Backend 1: The Client, Idempotency and Streams]]: the client, idempotent writes, the transactional checkout from code, and the stream consumer.
17. [[databases/engines/dynamodb/17-from-a-backend-2|17 — From a Backend 2: The Client, Idempotency and Streams, Worked]]: one dish read, an idempotent put replayed, checkout in one call, a stream checkpoint, and two endpoints kept apart.

## About this subject

Status: complete, 17 lessons (2026-12-15), written-not-run against DynamoDB Local and queued live. Part of [[databases/engines/index|database engines]].
