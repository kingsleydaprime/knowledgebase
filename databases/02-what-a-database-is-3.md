---
id: 9750bed2-c86f-4e68-af45-77410ab78dfc
---

# What a Database Is 3: The Kinds of Database

**The kinds of database are the families databases fall into by the shape they store data in: relational tables, documents, key-value pairs, wide columns, graphs, search indexes and time series.**

## Before you start
<!-- bite: add4c6a0-1598-4152-a1e8-aeedd5eacad3 -->

You should have read [[databases/01-what-a-database-is-2|01 — What a Database Is 2: ACID, and OLTP against OLAP]], which covered the four ACID promises in plain words, and why shop work and reports want different storage. This lesson carries straight on from it.

## What the kinds of database are
<!-- bite: be5a6386-52a8-47d4-9476-07547c6eef74 -->

What a Database Is 2 gave you ACID and the split between shop work and reports. With so many databases on offer, which one should you start with?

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

**Full tours of each are in the [[databases/engines/index|engine subjects]], one per product.**

## The default: start relational
<!-- bite: a0f1b157-8b90-4230-8950-5824d7f936bd -->

The table above is a menu, not an instruction to buy everything on it. The reasoning for the usual starting point follows, with the Postgres footnote that closes the argument.

> **The default should be a relational database**, and the reason isn't conservatism. **You usually don't know your access patterns yet.** A relational schema plus indexes supports queries you haven't thought of; a document or wide-column model bakes today's access pattern into the storage layout, and changing it later means a migration.
>
> **Postgres in particular has absorbed most of the specialised use cases** — JSONB for documents, full-text search, PostGIS for geospatial, `pg_trgm` for fuzzy matching, TimescaleDB for time series, and arrays. **"Just use Postgres" is a defensible default for most systems**, and running one database well beats running four badly.

## When to reach for something else
<!-- bite: 42b7db37-51ea-4a52-8e04-2f1a20197c56 -->

The default is relational; these are the measured reasons to leave it. Each bullet names the need first and the system second, which is the order the decision should happen in.

**When you genuinely need something else:**

- **Redis** — you need sub-millisecond reads on hot data, or you need the data structures (sorted sets for leaderboards, streams for queues)
- **Cassandra/ScyllaDB** — write throughput beyond what one node can take, with a known partition key
- **Elasticsearch** — real full-text relevance ranking, not `LIKE '%foo%'`
- **A graph database** — traversals of unbounded depth are the *primary* query. Recursive CTEs handle shallow cases fine
- **A column store** — analytical scans over hundreds of millions of rows

## Using several databases at once
<!-- bite: 7cfc3ea3-215c-4f2a-8b8a-c3b40f334e6d -->

Running more than one store is sometimes right, and it always costs: every extra system is another thing to back up, secure and understand at 3 a.m.

**Polyglot persistence** — using several — is legitimate and it costs you: more operational surface, more failure modes, and **consistency between stores becomes your problem.** → [[architecture/04-distributed-systems/index|Distributed Systems]]

## The NoSQL story
<!-- bite: 3be4363b-17a2-4205-8c62-8e505f2aec4b -->

Worth knowing because the vocabulary is still around.

**Late 2000s.** Web-scale companies hit limits scaling relational databases horizontally. Joins and ACID across shards are genuinely hard, so a wave of systems dropped them for scale and availability.

## What was learned from the NoSQL wave
<!-- bite: 00e789e4-bfe4-4713-960e-198f73b967a7 -->

Four lessons survived the excitement, and they are listed next. They explain why the landscape table above looks the way it does today.

**What was learned:**

**The scaling problems were real.** So were the solutions — partitioning, eventual consistency, and replication ideas that fed back into everything.

**"NoSQL" was never one thing.** A document store and a graph database have nothing in common but the absence of SQL.

**"Schemaless" mostly means the schema lives in your application**, unversioned and unenforced. It hasn't gone away; it's moved somewhere nobody can check it.

**Most applications never needed it.** The scale that motivated Dynamo and Bigtable is rare, and **a well-indexed Postgres on modern hardware handles far more than people assume** — tens of thousands of transactions per second on one machine.

## The systems converged
<!-- bite: 5b4b07b2-68eb-4200-8158-fc63f5892dad -->

The wave ended not with a winner but with borrowing: every family took the best ideas from the others. The next section of this lesson turns the whole tour into a reading route.

**The systems converged.** MongoDB added transactions and joins. Cassandra added SQL-ish CQL. Relational databases added JSON columns and horizontal scaling. **"NewSQL" (CockroachDB, Spanner, TiDB, Vitess) is explicitly relational-with-horizontal-scale**, which is where the argument landed.

## Reading this track
<!-- bite: a7591daa-27bf-446e-afc9-30f6d196d203 -->

**After Your First SQL Queries, the next 12 notes are the *internals* layer — how a database works underneath.** The vault's reference files and engine subjects cover the surface in depth and are not repeated here:

| For | Read |
|---|---|
| **SQL syntax**, joins, window functions, CTEs | [[databases/sql-reference\|sql-reference]] (4,200 lines) |
| **Schema design**, normalisation, keys, patterns | [[databases/database-design-reference\|database-design-reference]] |
| **MySQL specifics**, admin, replication setup | [[databases/engines/mysql/index\|MySQL engine subject]] |
| **MongoDB, Redis, Cassandra, Neo4j, Elasticsearch and the rest** | [[databases/engines/index\|the engine subjects]] |

## How the rest of this course is laid out
<!-- bite: 77a26b07-59df-4751-adf8-35257cee5a24 -->

The tour is done. What remains in this lesson is a map: which notes teach what, and where the reference files take over from the lessons.

**02–05 are storage** — the relational model, pages, B-trees, LSM trees.
**06–07 are query processing** — the pipeline, join algorithms, the optimiser.
**08–10 are transactions** — ACID, MVCC, and crash recovery.
**11–12 are scaling and operating.**

**Prerequisites:** none for this lesson; the next one, [[databases/03-your-first-sql-1|Your First SQL Queries]], teaches SQL before the rest of the course uses it. [[dsa/02-data-structures/06-trees/01-trees|Trees]] and [[computer-architecture/09-the-memory-hierarchy|the memory hierarchy]] make notes 03–05 much more concrete.

---

## Common pitfalls
<!-- bite: 1d475be7-9f35-4060-a17c-ca00b4eaf231 -->

1. **Treating a database as a fancy file.** The six problems in worked examples 1 and 2 arrive the moment a second writer, a crash or a search shows up — re-deriving worse versions of them is the classic trap.
2. **Quoting ACID as a yes-or-no badge.** Consistency is your rules, isolation comes in grades, and durability is only as strong as the weakest storage layer under the log.

## Common pitfalls continued: storage and scale
<!-- bite: 5ced978d-157a-40a3-ab3d-beecf77d9176 -->

3. **Running reports on the live shop database.** One huge scan evicts the pages checkout needs; reports belong on a replica or in a warehouse.
4. **Choosing a specialised store before knowing the access pattern.** A document layout bakes in today's questions; changing your mind later means a migration.
5. **Assuming "NoSQL" means one kind of thing.** Document, graph, wide-column and search stores share nothing but the absence of SQL.
6. **Believing more databases means fewer problems.** Every extra store adds operations and makes consistency between stores your job.

## Limits: promises a database makes, and promises it does not
<!-- bite: 499e45ee-243f-49cf-9c3c-3aaa7719ffb5 -->

- **A database is not a backup.** It protects against crashes and rival writers, not against you deleting the wrong table; that protection is [[databases/29-durability-and-recovery-1|lesson 29]]'s backups.
- **ACID is per machine.** Keeping all four promises across several machines is a different, harder problem (distributed transactions).
- **The C is yours.** The database enforces constraints you declare; it cannot know your business rules.
- **Scale has a ceiling.** One well-run relational database carries most apps; the specialised stores earn their keep only at measured limits.

## Check your understanding
<!-- bite: 9ca1fa1f-7604-40a2-b51e-89fe477fe7aa -->

Try each one before you open the answer.

1. <!-- q: open id="96e01832" -->
   Why should a new project usually start with a relational database rather than a document or wide-column store?

   <details><summary>Answer</summary>

   You usually don't know your access patterns yet. A relational schema plus indexes can answer queries you haven't thought of. A document or wide-column model builds today's access pattern into the storage layout, and changing it later means a migration. Postgres also covers many special cases (JSON, full-text search, geospatial), so one database run well often beats several.

   </details>

2. <!-- q: mcq id="ef36ebd8" -->
   Which need is a good reason to add Redis next to your main database?

   - [ ] Storing customer records with foreign keys
   - [x] Sub-millisecond reads of hot data, or a leaderboard using sorted sets
   - [ ] Running monthly revenue reports
   - [ ] Replacing backups

   <details><summary>Answer</summary>

   Very fast reads of hot data, or its data structures such as sorted sets and streams. Every extra store adds operational work and makes consistency between stores your problem, so add one only for a need like this.

   </details>

## Before moving on
<!-- bite: 5235990c-da40-4d13-afcb-e803ad4daf5d -->

You can name the six file problems and their fixes, say the four ACID promises in plain words, tell an OLTP job from an OLAP job, and pick a first database without guessing.

**Next:** [[databases/03-your-first-sql-1|Your First SQL Queries]]. You now know what a database does for you; next you use one, building a small shop's tables and asking them questions in SQL, so that the rest of the course has real queries to look inside.

## Related
<!-- bite: b86e7100-59b9-4756-ad2a-0fe7f42f5a90 -->

- Previous: [[databases/01-what-a-database-is-2|01 — What a Database Is 2: ACID, and OLTP against OLAP]] — the four ACID promises in plain words, and why shop work and reports want different storage.

- [[databases/06-the-relational-model-1|The Relational Model]] — the theory under SQL
- [[databases/09-storage-and-page-layout-1|Storage and Page Layout]] — where the bytes go
- [[databases/sql-reference|SQL Reference]] — the syntax layer
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: 223ca18e-30a4-43dc-a4df-e0fcf0c3a059 -->

**Level:** Beginner → Intermediate. **Covers:** The kinds of database, why to start relational, what the NoSQL wave taught, and how this course is laid out.
