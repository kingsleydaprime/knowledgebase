# Cassandra

## What Cassandra is

**Cassandra is a wide-column database built to spread huge amounts of writes across many machines with no single leader. This subject's lessons are coming soon.**

This subject will teach every idea in the [[databases/index|databases subject]] from Cassandra's side: how you model data in it, query it, index it, keep it correct when many people write at once, and run it in production. The databases subject stays the theory that is true of every engine; this one is what Cassandra actually does. Kind of database: wide-column.

**To read today:** [[databases/nosql-reference|the NoSQL reference]] covers much of this already, as one long reference page. It will be folded into the lessons.

## The project

Every database engine subject builds the same thing: **the data layer for Mama Put**, a food-ordering business. That means the menu, customers, orders, payments and the reports the owner reads each evening. Because every engine builds the same project, you can put two of them side by side and see what each one makes easy and what it makes hard.

## Lesson plan

The lessons aren't written yet. This is the plan.

1. **01 — Installing Cassandra and connecting**: running it on your laptop and talking to it for the first time.
2. **02 — Modelling the data**: keyspaces, tables and partition keys, designed from the queries backwards.
3. **03 — Querying**: CQL and why some queries are refused.
4. **04 — Indexes**: primary keys, clustering columns and secondary indexes.
5. **05 — Transactions and concurrency**: tunable consistency (`ONE`, `QUORUM`, `ALL`) and lightweight transactions.
6. **06 — How it stores data**: the commit log, memtables, SSTables and compaction (an LSM tree).
7. **07 — Replication and scaling**: replication across nodes and data centres, and repair.
8. **08 — Backups and recovery**: snapshots, incremental backups and replacing a dead node.
9. **09 — Operating it**: monitoring, tuning and the mistakes that take it down.
10. **10 — From a backend**: using it from application code, with connection pooling and migrations.

## About this subject

Status: scaffold, lessons coming soon (2026-12-01). Part of [[databases/engines/index|database engines]].
