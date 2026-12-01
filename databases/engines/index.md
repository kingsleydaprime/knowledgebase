---
subject_group: true
---

# Database Engines

## What this folder is

**A database engine is one real database product, like PostgreSQL or MongoDB, and this folder gives each one its own subject.** The [[databases/index|databases subject]] teaches the ideas true of every database. Each subject here teaches the same ideas the way one engine does them, and builds the same project, the data layer for Mama Put, so you can compare engines the way [[backend/frameworks/index|the backend frameworks]] compare.

More is coming: for now each subject has its lesson plan.

## The engines

| Engine | Kind | Best at |
|---|---|---|
| [[databases/engines/postgresql/index\|PostgreSQL]] | relational | the default choice for a new backend |
| [[databases/engines/mysql/index\|MySQL]] | relational | huge web workloads, very well known |
| [[databases/engines/sqlite/index\|SQLite]] | relational, in one file | apps, phones, small sites, tests |
| [[databases/engines/mongodb/index\|MongoDB]] | document | records that change shape, nested data |
| [[databases/engines/cassandra/index\|Cassandra]] | wide-column | very many writes across many machines |
| [[databases/engines/redis/index\|Redis]] | key-value, in memory | caching, queues, counters |

Others may follow later: DynamoDB, Neo4j and Elasticsearch.
