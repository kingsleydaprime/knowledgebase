# 06. Data Modelling

**This section is about the shape of the data: which table each fact belongs in, when to copy a fact on purpose, and how to split a table that has outgrown one file or one machine.**

## Lessons

Each lesson grows `store/model/` beside the database from section 05, and its lab runs every query against a throwaway PostgreSQL, so every row count, page count and total in a lesson is measured.

### Normalisation

1. [[backend/06-data-modelling/01-normalisation-1/index|01 — Normalisation 1: One Fact, One Place]]: a wide orders table broken three ways (an address with two answers, a dish that can't go on the menu, 1,751 customers deleted with their old orders), then split into three tables that are 29% smaller and need a join.
2. [[backend/06-data-modelling/02-normalisation-2/index|02 — Normalisation 2: Splitting Tables by What Depends on What]]: functional dependencies tested with one query, the first three normal forms, and why the price paid isn't a copy of the menu price (₦186,000 of December's takings).

### Still to write (planned 2026-11-29)

3. Denormalisation 1: copying a fact back on purpose: a stored order total and a customer's order count, measured against the join, kept right by a trigger, and a query that finds drift.
4. Denormalisation 2: a materialized view for the daily sales report, `REFRESH … CONCURRENTLY`, and how stale a read model may be.
5. Partitioning 1: one orders table split by month, and partition pruning in `EXPLAIN`.
6. Partitioning 2: dropping a month instead of deleting it, queries without the partition key, and keys that must include it.
7. Read Replicas 1: a second PostgreSQL that copies the first, replication lag, and reading your own write too soon.
8. Read Replicas 2: routing reads in code, waiting for the replica to catch up, and what failover changes.
9. Sharding 1: customers split across several databases by a hash of their key, and the queries that now need every shard.
10. Sharding 2: adding a shard: how many keys move with `hash % n`, against fixed buckets, and ids and uniqueness across shards.

## Go deeper elsewhere

The [[databases/index|Databases]] subject has the depth behind each lesson here; every lesson links the part it builds on. Also:

- [[databases/database-design-reference|Database design reference]]: entities, keys, relationships and the normal forms.
- [[databases/11-replication-and-scaling|Replication and scaling]]: replicas, failover, partitioning and sharding, as theory.

## Related
- [[backend/index|Backend course]]
