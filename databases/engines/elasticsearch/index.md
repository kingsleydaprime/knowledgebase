# Elasticsearch

## What Elasticsearch is

**Elasticsearch is a distributed search and analytics engine (built on Lucene) that stores JSON documents in inverted indexes, so text questions are answered by relevance ranking instead of table scans.**

This subject teaches every idea in the [[databases/index|databases subject]] from Elasticsearch's side: how you model data in it, query it, index it, keep it correct when many people write at once, and run it in production. The databases subject stays the theory that is true of every engine; this one is what Elasticsearch actually does. Kind of database: search engine.

In this subject the search copy grows beside PostgreSQL, which stays the system of record: a searchable dish index first, then customer search fed by the sync patterns of the last lesson. Everything written to Elasticsearch here is a rebuildable copy of a PostgreSQL row.

## The project

Every database engine subject builds the same thing: **the data layer for Mama Put**, a food-ordering business. That means the menu, customers, orders, payments and the reports the owner reads each evening. Because every engine builds the same project, you can put two of them side by side and see what each one makes easy and what it makes hard.

In this subject the search copy grows lesson to lesson: the declared dishes mapping and six dish documents in lesson 02, the ranking, bool and aggregation queries in lesson 04, the rebuild-from-PostgreSQL drill in lesson 12, and the backend sync patterns in lesson 15.

## Lesson plan

All 16 lessons are written (10 topics, the long ones in two parts): about 39,400 words and 47 diagrams across the subject. Lesson commands pin `docker.elastic.co/elasticsearch/elasticsearch:8`, labelled unverified; no Elasticsearch image was present locally at writing time and no server was run, so every REST shape is written-not-run and behaviour is modelled in Python (see lessons 01 and 15).

- [[databases/engines/elasticsearch/00-introduction|00 — Introduction to Elasticsearch]]: what it is and the route through this subject.
1. [[databases/engines/elasticsearch/01-installing-elasticsearch-and-connecting|01 — Installing Elasticsearch and Connecting]]: running a single node on your laptop and talking to it for the first time.
2. [[databases/engines/elasticsearch/02-modelling-the-data-1|02 — Modelling the Data 1: Mappings, Text and Keyword]]: declaring a mapping, text against keyword, a second document shape, and why the index is a copy.
3. [[databases/engines/elasticsearch/03-modelling-the-data-2|03 — Modelling the Data 2: Mappings, Text and Keyword, Worked]]: six fields declared, the dynamic-mapping trap, text against keyword, customers searched, and the copy deleted.
4. [[databases/engines/elasticsearch/04-querying-1|04 — Querying 1: Match, Term, Bool and Aggregations]]: `match`, `term`, `multi_match`, `bool` and aggregations.
5. [[databases/engines/elasticsearch/05-querying-2|05 — Querying 2: Match, Term, Bool and Aggregations, Worked]]: OR ranking, term against match, a boosted field, bool clauses, and buckets with no documents.
6. [[databases/engines/elasticsearch/06-indexes-1|06 — Indexes 1: Postings, Analysers and Paging]]: posting lists, analysers, keyword sub-fields and paging cost.
7. [[databases/engines/elasticsearch/07-indexes-2|07 — Indexes 2: Postings, Analysers and Paging, Worked]]: two posting lists, the analyser chain both sides, union and intersection, whole-name questions, and deep paging priced.
8. [[databases/engines/elasticsearch/08-transactions-and-concurrency-1|08 — Transactions and Concurrency 1: Refresh, Versions and Bulk]]: refresh, optimistic concurrency with `seq_no`, partial updates, bulk, and the missing transaction.
9. [[databases/engines/elasticsearch/09-transactions-and-concurrency-2|09 — Transactions and Concurrency 2: Refresh, Versions and Bulk, Worked]]: indexed but invisible, a stale `seq_no` losing, a partial update, a bulk with one conflict, and a crash between two writes.
10. [[databases/engines/elasticsearch/10-how-it-stores-data|10 — How It Stores Data]]: Lucene segments, the transaction log, refresh and merges.
11. [[databases/engines/elasticsearch/11-replication-and-scaling|11 — Replication and Scaling]]: shards, replicas and node roles.
12. [[databases/engines/elasticsearch/12-backups-and-recovery|12 — Backups and Recovery]]: snapshots to a repository, restore, and rebuilding the whole index from PostgreSQL.
13. [[databases/engines/elasticsearch/13-operating-it-1|13 — Operating It 1: Health, Allocation, Slow Log and ILM]]: health colours, allocation explain, the slow log, indexing pressure and ILM.
14. [[databases/engines/elasticsearch/14-operating-it-2|14 — Operating It 2: Health, Allocation, Slow Log and ILM, Worked]]: three colours counted, a refusal named, slow searches found, bursts bounced, and lifecycle phases.
15. [[databases/engines/elasticsearch/15-from-a-backend-1|15 — From a Backend 1: Dual Write, CDC and Reconciling]]: dual write, outbox events and CDC, reconciling by count, and calling it from code.
16. [[databases/engines/elasticsearch/16-from-a-backend-2|16 — From a Backend 2: Dual Write, CDC and Reconciling, Worked]]: the dual-write window priced, redelivery, CDC lag, the backstop catching misses, and the client decision.

## About this subject

Status: complete, 16 lessons (2026-12-15). Part of [[databases/engines/index|database engines]].
