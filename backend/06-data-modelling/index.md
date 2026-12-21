# 06. Data Modelling

**This section is about the shape of the data: which table each fact belongs in, when to copy a fact on purpose, and how to split a table that has outgrown one file or one machine.**

## Lessons

Each lesson grows `store/model/` beside the database from section 05, and its lab runs every query against a throwaway PostgreSQL, so every row count, page count and total in a lesson is measured.

### Normalisation

1. [[backend/06-data-modelling/01-normalisation-1/index|01 — Normalisation 1: One Fact, One Place]]: a wide orders table broken three ways (an address with two answers, a dish that can't go on the menu, 1,751 customers deleted with their old orders), then split into three tables that are 29% smaller and need a join.
2. [[backend/06-data-modelling/02-normalisation-2/index|02 — Normalisation 2: Splitting Tables by What Depends on What]]: functional dependencies tested with one query, the first three normal forms, and why the price paid isn't a copy of the menu price (₦186,000 of December's takings).

### Denormalisation

3. [[backend/06-data-modelling/03-denormalisation-1/index|03 — Denormalisation 1: Copying a Fact on Purpose]]: a customers page reading 420 pages counted against 22 from stored copies, drift found by one query, a trigger that keeps the copies right, about 1.8 times the WAL, and the hot row.
4. [[backend/06-data-modelling/04-denormalisation-2/index|04 — Denormalisation 2: A Report Worked Out Once, Read Many Times]]: a materialized view reading 4 pages instead of 834, staleness until a refresh, a refresh that locks readers out, and `REFRESH … CONCURRENTLY`.

### Partitioning

5. [[backend/06-data-modelling/05-partitioning-1/index|05 — Partitioning 1: One Table a Month]]: orders split into 12 monthly partitions, March's refunds reading 84 pages instead of 960, the queries that can't be pruned, and an order with no partition.
6. [[backend/06-data-modelling/06-partitioning-2/index|06 — Partitioning 2: Dropping a Month, and the Rules That Come With It]]: dropping January writing about 12 KB of WAL against 502 KB for `DELETE`, keys that must include the partition key, lookups by id, and the default-partition trap.

### Read replicas

7. [[backend/06-data-modelling/07-read-replicas-1/index|07 — Read Replicas 1: A Second Database That Copies the First]]: a real streaming replica, lag measured in bytes of WAL, a customer who can't see the order they just placed, and a replica refusing writes.
8. [[backend/06-data-modelling/08-read-replicas-2/index|08 — Read Replicas 2: Routing Reads, and When the Primary Dies]]: a router that sends a user to the primary only until the replica has their write, then failover: a confirmed order lost, and two primaries.

### Sharding

9. [[backend/06-data-modelling/09-sharding-1/index|09 — Sharding 1: Customers Split Across Four Databases]]: 500 customers on each of 4 shards by a hash of the phone, one-shard queries against fan-out, the newest orders overall, and a hot key putting 42% of orders on one shard.
10. [[backend/06-data-modelling/10-sharding-2/index|10 — Sharding 2: Adding a Shard Without Moving Everyone]]: `hash % 5` moving 1,602 of 2,000 customers against 378 with 64 buckets, moving buckets for real, and ids that don't clash across shards.

## By the end you'll be able to

By the end of this section you will be able to:

- put each fact in one place with the first three normal forms;
- copy a fact on purpose, and keep materialized views fresh;
- partition a table by month and drop old months cheaply;
- route reads to replicas without showing users stale data;
- shard by a hash and add a shard without moving everyone.

## Go deeper elsewhere

The [[databases/index|Databases]] subject has the depth behind each lesson here; every lesson links the part it builds on. Also:

- [[databases/database-design-reference|Database design reference]]: entities, keys, relationships and the normal forms.
- [[databases/32-replication-and-scaling-1|Replication and scaling]]: replicas, failover, partitioning and sharding, as theory.

## Related
- [[backend/index|Backend course]]

## About this section

- **Level:** intermediate.
- **Checked:** the labs have been run; the numbers in the lessons are measured.
