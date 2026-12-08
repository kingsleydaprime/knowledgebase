---
id: c4c1ef44-098e-45d9-838c-eae2797e39b5
kind: reference
---

# Databases — Interview Prep

From [[databases/sql-reference|sql-reference]], [[databases/database-design-reference|database-design-reference]], [[databases/nosql-reference|nosql-reference]] — and now backed by the [[databases/index|numbered course]], whose notes 04 (indexes), 07 (the optimiser), 08 (isolation) and 09 (MVCC) cover exactly what this round asks about.

## Files
1. [[databases/interview/01-sql-modelling-and-internals|SQL, Modelling & Internals]] — indexes, transactions, isolation, query plans, normalisation, SQL vs NoSQL

## Why this round matters more than people expect

The database is where most real performance problems live and where most real data-loss bugs originate. In a backend interview, **the database questions are where they find out whether you've operated a system or only queried one.**

The tell: whether you reach for `EXPLAIN` before you reach for an opinion.

## Related
- [[databases/database-design-reference|Database design reference]]
- [[architecture/interview/01-system-design-round|System design round]] — Q7 is "scale the database"
- [[languages/01-java/interview/03-spring-persistence-and-systems|Java persistence]] — N+1, `@Transactional`, optimistic locking
- [[architecture/04-distributed-systems/10-distributed-transactions|Distributed transactions]] — isolation levels in depth
