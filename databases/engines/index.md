---
subject_group: true
---

# Database Engines

## What this folder is

**A database engine is one real database product, like PostgreSQL or MongoDB, and this folder gives each one its own subject.** The [[databases/index|databases subject]] teaches the ideas true of every database. Each subject here teaches the same ideas the way one engine does them, and builds the same project, the data layer for Mama Put, so you can compare engines the way [[backend/frameworks/index|the backend frameworks]] compare.

All nine are written: PostgreSQL, MySQL, SQLite, MongoDB, Cassandra, Redis, DynamoDB, Neo4j and Elasticsearch. Each covers the same 10 topics. In Redis, DynamoDB, Elasticsearch, MongoDB and MySQL the longer topics come in two parts, so the same topic can have a different lesson number from one engine to the next.

## The engines

| Engine | Kind | Best at |
|---|---|---|
| [[databases/engines/postgresql/index\|PostgreSQL]] | relational | the default choice for a new backend |
| [[databases/engines/mysql/index\|MySQL]] | relational | huge web workloads, very well known |
| [[databases/engines/sqlite/index\|SQLite]] | relational, in one file | apps, phones, small sites, tests |
| [[databases/engines/mongodb/index\|MongoDB]] | document | records that change shape, nested data |
| [[databases/engines/cassandra/index\|Cassandra]] | wide-column | very many writes across many machines |
| [[databases/engines/redis/index\|Redis]] | key-value, in memory | caching, queues, counters |
| [[databases/engines/dynamodb/index\|DynamoDB]] | key-value, managed API | key lookup at cloud scale, designed access patterns |
| [[databases/engines/neo4j/index\|Neo4j]] | graph | traversals, paths, relationship questions |
| [[databases/engines/elasticsearch/index\|Elasticsearch]] | search | full-text search with relevance ranking |

## Choosing, and using several at once

Choose by access pattern, not by fashion — [[databases/40-nosql-models-1|NoSQL Models]] teaches the shapes, and the default stays relational: PostgreSQL answers most questions, including document-shaped and simple text ones, with one system to run. Reach for a specialised engine when a measured need says so: DynamoDB or Cassandra when write volume outgrows one primary, Neo4j when the questions are about paths through relationships, Elasticsearch when relevance-ranked text search is the product.

Using several at once (polyglot persistence) is sometimes right and always a bill: every extra store is another service to monitor, patch and back up, another set of credentials, another failure mode, another skill to keep. The safe shape is one system of record with rebuildable copies beside it — Redis caches that can be dropped and refilled, an Elasticsearch index that can be deleted and rebuilt from PostgreSQL — so the second store can be wrong, stale or down without taking orders with it.
