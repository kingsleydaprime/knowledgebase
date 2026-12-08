---
id: 9750bed2-c86f-4e68-af45-77410ab78dfc
---

# What a Database Is

A database is a program that stores information and lets you find it, change it and keep it safe, even when many people use it at once. Your bank balance, your WhatsApp messages and the menu of an online food shop all sit in one. So why not just save them in ordinary files? This lesson answers that, and it's the first lesson of the course: you don't need to know anything about databases or SQL yet.

## Why not just files
<!-- bite: 2ae6c3c1-6a43-4115-b8e7-1847f034eba7 -->

**Every database exists because somebody tried files first.**

Store your records as JSON on disk. Then:

**Concurrency.** Two processes write the same file. One overwrites the other, or you get a half-written file. **You need locking**, and now you're building a lock manager.

**Crash safety.** The power fails mid-write. **Half a record is on disk.** You need write-ahead logging and recovery. → [[databases/10-durability-and-recovery|Durability and Recovery]]

**Finding things.** "All orders over £100 from last month" means reading every record. **You need indexes.** → [[databases/04-b-trees-and-indexes/index|B-Trees and Indexes]]

**Memory limits.** The data exceeds RAM. **You need a buffer pool and a page-based format.** → [[databases/03-storage-and-page-layout|Storage and Page Layout]]

**Atomicity across records.** Transfer money between two accounts — both writes must happen or neither. **You need transactions.** → [[databases/08-transactions-and-acid/index|Transactions and ACID]]

**Consistency rules.** "Every order must reference a real customer." **You need constraints.**

> **A database is what you get when you take those six problems seriously.** It's not a fancy file format — it's forty years of accumulated answers to problems that appear the moment more than one thing touches your data.
>
> **Which is the argument against writing your own.** Not that it's hard to start; it's that you will re-derive all six, badly, over years. → [[build-your-own-shit/06-your-own-database|build-your-own-database]] exists to make that concrete, and its own "where to stop" section is the honest version of this argument.

## ACID
<!-- bite: c2807437-e92c-4554-b68b-5ae4687176e5 -->

**The transactional guarantees**, and they're more slippery than the acronym suggests.

**Atomicity** — all of a transaction happens, or none. **Implemented by the write-ahead log**: undo what a failed transaction did.

**Consistency** — the database moves from one valid state to another, where "valid" means your constraints hold.

> **The C is the odd one out.** Atomicity, isolation and durability are properties the *database* provides. **Consistency is a property of your application's rules** — the database just enforces the constraints you declared. Several database researchers have observed that C is in the acronym mostly because ACID is pronounceable.

**Isolation** — concurrent transactions don't interfere. **The one with degrees**, and the one people misunderstand. → [[databases/09-mvcc-and-concurrency-control/index|MVCC]]

**Durability** — once committed, it survives a crash. **Implemented by fsync on the log.**

**The honest caveats:**

**Isolation is almost never full.** Most databases default to Read Committed or Snapshot Isolation, **not** Serializable. **You are probably running with anomalies your code doesn't handle.** → [[databases/08-transactions-and-acid/index|Isolation levels]]

**Durability depends on fsync actually working.** Disks lie about flushing, filesystems buffer, and virtualised storage adds layers. **"Committed" is only as strong as your weakest layer.**

**ACID is per-node.** Across machines it becomes a much harder problem. → [[architecture/04-distributed-systems/10-distributed-transactions|Distributed Transactions]]

## OLTP vs OLAP
<!-- bite: f62f939d-a9c5-48eb-abcc-95cbab0fbbe0 -->

**The split that explains most of the database landscape**, and getting it wrong is the commonest architectural mistake in this area.

| | **OLTP** | **OLAP** |
|---|---|---|
| Workload | many small reads/writes | few huge scans |
| Query | "get order 12345" | "revenue by region by month" |
| Rows touched | one to a few | millions |
| Columns touched | **all of them** | **three of forty** |
| Latency target | milliseconds | seconds to minutes |
| Storage | **row-oriented** | **column-oriented** |
| Examples | Postgres, MySQL | ClickHouse, BigQuery, Snowflake, DuckDB |

> **The storage layout follows directly from the access pattern.** OLTP reads whole rows, so store rows together. OLAP reads three columns of forty, so **store columns together** — you read only what you need, and identical values compress enormously. **A column store can be 10–100× faster on analytical queries and terrible at fetching one row.** → [[databases/03-storage-and-page-layout|Row vs Column Storage]]

**The practical failure:** running analytics on your production OLTP database. A single `GROUP BY` over a year of orders scans millions of rows, evicts the buffer pool, and **your transactional latency collapses while it runs.**

**The standard answer:** a read replica for reporting, or an ETL/CDC pipeline into a warehouse. **HTAP** systems claim to do both; treat the claim sceptically.

## The landscape
<!-- bite: 17dda77f-d9f1-4d89-8abe-5220a790c675 -->

| Family | Model | Good at | Weak at |
|---|---|---|---|
| **Relational** | tables, SQL | **general purpose**, joins, integrity | horizontal scale, flexible schema |
| **Document** | JSON docs | aggregates fetched together, flexible schema | joins, cross-document consistency |
| **Key-value** | K→V | **speed**, caching, sessions | queries other than "by key" |
| **Wide-column** | partitioned rows | **write throughput**, time series | ad-hoc queries, joins |
| **Graph** | nodes and edges | **traversals**, relationships | scans, aggregates |
| **Search** | inverted index | **full-text**, faceting | as a source of truth |
| **Time-series** | timestamped points | **append-heavy**, retention, downsampling | updates |

**Full tours of each in [[databases/nosql-reference|nosql-reference]].**

> **The default should be a relational database**, and the reason isn't conservatism. **You usually don't know your access patterns yet.** A relational schema plus indexes supports queries you haven't thought of; a document or wide-column model bakes today's access pattern into the storage layout, and changing it later means a migration.
>
> **Postgres in particular has absorbed most of the specialised use cases** — JSONB for documents, full-text search, PostGIS for geospatial, `pg_trgm` for fuzzy matching, TimescaleDB for time series, and arrays. **"Just use Postgres" is a defensible default for most systems**, and running one database well beats running four badly.

**When you genuinely need something else:**

- **Redis** — you need sub-millisecond reads on hot data, or you need the data structures (sorted sets for leaderboards, streams for queues)
- **Cassandra/ScyllaDB** — write throughput beyond what one node can take, with a known partition key
- **Elasticsearch** — real full-text relevance ranking, not `LIKE '%foo%'`
- **A graph database** — traversals of unbounded depth are the *primary* query. Recursive CTEs handle shallow cases fine
- **A column store** — analytical scans over hundreds of millions of rows

**Polyglot persistence** — using several — is legitimate and it costs you: more operational surface, more failure modes, and **consistency between stores becomes your problem.** → [[architecture/04-distributed-systems/index|Distributed Systems]]

## The NoSQL story
<!-- bite: 3be4363b-17a2-4205-8c62-8e505f2aec4b -->

Worth knowing because the vocabulary is still around.

**Late 2000s.** Web-scale companies hit limits scaling relational databases horizontally. Joins and ACID across shards are genuinely hard, so a wave of systems dropped them for scale and availability.

**What was learned:**

**The scaling problems were real.** So were the solutions — partitioning, eventual consistency, and replication ideas that fed back into everything.

**"NoSQL" was never one thing.** A document store and a graph database have nothing in common but the absence of SQL.

**"Schemaless" mostly means the schema lives in your application**, unversioned and unenforced. It hasn't gone away; it's moved somewhere nobody can check it.

**Most applications never needed it.** The scale that motivated Dynamo and Bigtable is rare, and **a well-indexed Postgres on modern hardware handles far more than people assume** — tens of thousands of transactions per second on one machine.

**The systems converged.** MongoDB added transactions and joins. Cassandra added SQL-ish CQL. Relational databases added JSON columns and horizontal scaling. **"NewSQL" (CockroachDB, Spanner, TiDB, Vitess) is explicitly relational-with-horizontal-scale**, which is where the argument landed.

## Reading this track
<!-- bite: a7591daa-27bf-446e-afc9-30f6d196d203 -->

**After Your First SQL Queries, the next 12 notes are the *internals* layer — how a database works underneath.** The vault's four reference files cover the surface in depth and are not repeated here:

| For | Read |
|---|---|
| **SQL syntax**, joins, window functions, CTEs | [[databases/sql-reference\|sql-reference]] (4,200 lines) |
| **Schema design**, normalisation, keys, patterns | [[databases/database-design-reference\|database-design-reference]] |
| **MySQL specifics**, admin, replication setup | [[databases/mysql-reference\|mysql-reference]] |
| **MongoDB, Redis, Cassandra, Neo4j, Elasticsearch** | [[databases/nosql-reference\|nosql-reference]] |

**02–05 are storage** — the relational model, pages, B-trees, LSM trees.
**06–07 are query processing** — the pipeline, join algorithms, the optimiser.
**08–10 are transactions** — ACID, MVCC, and crash recovery.
**11–12 are scaling and operating.**

**Prerequisites:** none for this lesson; the next one, [[databases/01-your-first-sql|Your First SQL Queries]], teaches SQL before the rest of the course uses it. [[dsa/02-data-structures/06-trees/01-trees|Trees]] and [[computer-architecture/09-the-memory-hierarchy|the memory hierarchy]] make notes 03–05 much more concrete.

**Next:** [[databases/01-your-first-sql|Your First SQL Queries]]. You now know what a database does for you; next you use one, building a small shop's tables and asking them questions in SQL, so that the rest of the course has real queries to look inside.

---

## Check your understanding
<!-- bite: 9ca1fa1f-7604-40a2-b51e-89fe477fe7aa -->

Try each one before you open the answer.

1. <!-- q: mcq id="3c9b67d2" -->
   A team stores orders as JSON files. Which of these problems will they end up solving themselves? Choose all that apply.

   - [x] Two processes writing the same file at once
   - [x] A power cut leaving half a record on disk
   - [x] Finding "all orders over ₦50,000 from last month" without reading every file
   - [ ] Choosing a file name

   <details><summary>Answer</summary>

   The first three: concurrency needs locking, crash safety needs a write-ahead log, and fast lookups need indexes. Add memory limits, transactions and constraints, and you have the six problems a database already solves.

   </details>

2. <!-- q: mcq id="318b8c58" -->
   Which ACID property is really about your application's own rules, with the database only enforcing the constraints you declare?

   - [ ] Atomicity
   - [x] Consistency
   - [ ] Isolation
   - [ ] Durability

   <details><summary>Answer</summary>

   Consistency. Atomicity, isolation and durability are things the database provides. "Valid state" means your constraints hold, and only you decide what those are.

   </details>

3. <!-- q: mcq id="e48c1c3b" -->
   A dashboard query computes revenue by region by month, reading three columns out of forty across 200 million rows. Which kind of storage suits it?

   - [ ] Row-oriented, like a normal Postgres table
   - [x] Column-oriented, like ClickHouse or DuckDB
   - [ ] A key-value store
   - [ ] A graph database

   <details><summary>Answer</summary>

   Column storage. This is OLAP: a few huge scans touching a few columns. Storing columns together means reading only the three you need, and similar values compress well. Row storage suits OLTP, which fetches whole rows one at a time.

   </details>

4. <!-- q: open id="293590e4" -->
   Someone runs a `GROUP BY` over a year of orders on the production database at lunchtime, and checkout gets slow for everyone. Why, and what is the usual fix?

   <details><summary>Answer</summary>

   The analytical query scans millions of rows, pushes the hot pages out of the buffer pool and competes for disk and CPU, so the small transactional queries get slow. Run reports on a read replica, or copy the data into a warehouse with ETL or change data capture.

   </details>

5. <!-- q: open id="96e01832" -->
   Why should a new project usually start with a relational database rather than a document or wide-column store?

   <details><summary>Answer</summary>

   You usually don't know your access patterns yet. A relational schema plus indexes can answer queries you haven't thought of. A document or wide-column model builds today's access pattern into the storage layout, and changing it later means a migration. Postgres also covers many special cases (JSON, full-text search, geospatial), so one database run well often beats several.

   </details>

6. <!-- q: mcq id="ef36ebd8" -->
   Which need is a good reason to add Redis next to your main database?

   - [ ] Storing customer records with foreign keys
   - [x] Sub-millisecond reads of hot data, or a leaderboard using sorted sets
   - [ ] Running monthly revenue reports
   - [ ] Replacing backups

   <details><summary>Answer</summary>

   Very fast reads of hot data, or its data structures such as sorted sets and streams. Every extra store adds operational work and makes consistency between stores your problem, so add one only for a need like this.

   </details>

## Related
<!-- bite: b86e7100-59b9-4756-ad2a-0fe7f42f5a90 -->
- [[databases/02-the-relational-model|The Relational Model]] — the theory under SQL
- [[databases/03-storage-and-page-layout|Storage and Page Layout]] — where the bytes go
- [[databases/sql-reference|SQL Reference]] — the syntax layer
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: 223ca18e-30a4-43dc-a4df-e0fcf0c3a059 -->

**Level:** Beginner → Intermediate. **Covers:** Why not just use files, what ACID actually buys you, and how the landscape is shaped.
