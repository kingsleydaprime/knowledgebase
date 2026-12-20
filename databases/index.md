# Databases

## What a database is

**A database is a program that stores information and lets you find it, change it and keep it safe, even when many people use it at once.**

Your bank balance, your messages, the products in an online shop and the posts on social media all live in databases. You could store information in ordinary files, but files fall apart quickly: two people saving at the same moment can overwrite each other, a power cut halfway through a save can leave the file broken, and finding one customer among a million means reading the whole file. A database solves all of these problems for you.

Most databases are **relational**: they store information in tables, like spreadsheets, with rows and columns. You talk to them in a language called **SQL**, for example `SELECT name FROM customers WHERE city = 'Lagos'`.

This course explains **how a database works inside**: how it stores data on disk, how it finds rows quickly, how it stops two people's changes from clashing, and how it survives a crash.

## What you'll be able to do

By the end you will be able to:
- explain why databases exist and what they promise you;
- understand why some queries are fast and others are slow, and make slow ones fast with **indexes**;
- read a query plan, the database's explanation of how it will run your query;
- explain what happens when two people change the same data at the same time, and avoid the bugs that causes;
- explain how a database survives a crash without losing your data;
- change a live database's structure without taking the app down.

## Where to start

**Start at note 00, even if you've used a database before.** It explains what a database does for you and why plain files aren't enough. Note 01 then teaches you to use one with SQL, building a small shop yourself, and the rest of the course explains what's happening inside.

**If you can already write SQL,** skim note 01 and carry on with note 02. Notes 02–05 are about how data is stored, 06–07 about how queries run, 08–10 about safety when many people use the database at once, and 11–12 about running a database for real.

0. [[databases/00-what-a-database-is-1|What a Database Is 1: Why Not Just Files]]: why not just use files: the six problems a database solves for you.
1. [[databases/01-what-a-database-is-2|What a Database Is 2: ACID, and OLTP against OLAP]]: the four ACID promises in plain words, and why shop work and reports want different storage.
2. [[databases/02-what-a-database-is-3|What a Database Is 3: The Kinds of Database]]: the kinds of database, why to start relational, what the NoSQL wave taught, and how this course is laid out.
3. [[databases/03-your-first-sql-1|Your First SQL 1: Setting Up and Making a Table]]: setting up a database, making the shop's tables and filling them with `INSERT`.
4. [[databases/04-your-first-sql-2|Your First SQL 2: Asking Questions, Counting and Grouping]]: asking questions with `SELECT`, `WHERE`, `ORDER BY` and `LIMIT`, then counting, adding up and grouping.
5. [[databases/05-your-first-sql-3|Your First SQL 3: Joins and Changing Data]]: combining two tables with `JOIN`, changing and deleting rows safely, and answering the shop owner's questions.
6. [[databases/06-the-relational-model-1|The Relational Model 1: Codd's Idea and Tables as Relations]]: Codd's idea, data independence, and what it means for a table to be a relation.
7. [[databases/07-the-relational-model-2|The Relational Model 2: Relational Algebra and Its Equivalences]]: relational algebra, a join defined literally, and the equivalences the optimiser uses to rewrite queries.
8. [[databases/08-the-relational-model-3|The Relational Model 3: Declarative Queries, NULL and Keys]]: what declarative querying gains and costs, how NULL behaves, keys and integrity, and what survived.
40. [[databases/40-nosql-models-1|NoSQL Models 1: Documents and Wide Columns]]: what NoSQL means, the four shapes side by side, and the document and wide-column models on Mama Put.
41. [[databases/41-nosql-models-2|NoSQL Models 2: Key-Value, Graphs and Choosing]]: the key-value and graph models, how the queries and consistency differ, and choosing a model for a case.
9. [[databases/09-storage-and-page-layout-1|Storage and Page Layout 1: Pages and What Fits in Them]]: why databases store everything in fixed-size pages, what sits inside one, and working out what fits.
10. [[databases/10-storage-and-page-layout-2|Storage and Page Layout 2: Lab: Building a Page]]: building a teaching page in Python, watching fragmentation happen, and writing `compact()` yourself.
11. [[databases/11-storage-and-page-layout-3|Storage and Page Layout 3: The Buffer Pool and Column Storage]]: the buffer pool, row against column storage, and how a table is organised across its pages.
12. [[databases/12-b-trees-and-indexes-1/index|B-Trees and Indexes 1: Why a B-Tree]]: why an index beats scanning, why a binary tree won't do, and how fanout keeps the tree only a few levels deep.
13. [[databases/13-b-trees-and-indexes-2/index|B-Trees and Indexes 2: Structure, Clustered and Composite Indexes]]: how a B+ tree is built and grows, clustered and secondary indexes, index-only scans, and composite indexes.
14. [[databases/14-b-trees-and-indexes-3/index|B-Trees and Indexes 3: Other Index Types and the Lab]]: index types beyond the B-tree, when an index makes things worse, and the lab on a model tree and a real PostgreSQL.
15. [[databases/15-lsm-trees-1|LSM Trees 1: Why Appends: The LSM Idea]]: why B-trees struggle with heavy writes, and the LSM idea: write to memory, flush, then merge.
16. [[databases/16-lsm-trees-2|LSM Trees 2: Reads, Compaction and Choosing]]: what reads cost in an LSM tree, Bloom filters, compaction strategies, and choosing between LSM and B-tree.
17. [[databases/17-the-query-pipeline-1|The Query Pipeline 1: Parse, Bind and Rewrite]]: the stages a query goes through, and the first three: parsing, binding and rewriting.
18. [[databases/18-the-query-pipeline-2|The Query Pipeline 2: Planning and Executing]]: choosing a plan, caching it, and running it: pull, batch and compiled execution, and when sorts spill.
19. [[databases/19-the-query-pipeline-3|The Query Pipeline 3: Reading a Plan]]: reading a plan with `EXPLAIN ANALYZE`, what to look for first, and where the time really goes.
20. [[databases/20-join-algorithms-and-the-optimiser-1/index|Join Algorithms and the Optimiser 1: The Three Join Algorithms]]: why join algorithms matter, and the nested loop, hash and merge joins counted side by side.
21. [[databases/21-join-algorithms-and-the-optimiser-2/index|Join Algorithms and the Optimiser 2: Join Order and Cost Estimation]]: what PostgreSQL chooses, how it searches join orders, and how its cost estimates are made and where they fail.
22. [[databases/22-join-algorithms-and-the-optimiser-3/index|Join Algorithms and the Optimiser 3: Fixing Bad Plans, Pagination and the Lab]]: fixing a planner that is wrong, the hidden cost of `OFFSET` pagination, and the lab on PostgreSQL's real choices.
23. [[databases/23-transactions-and-acid-1/index|Transactions and ACID 1: Transactions and the Anomalies]]: what a transaction is, and the anomalies two transactions can cause, the lost update and write skew among them.
24. [[databases/24-transactions-and-acid-2/index|Transactions and ACID 2: Isolation Levels and What They Cost]]: the isolation levels, what the standard and the real defaults are, and what each level costs.
25. [[databases/25-transactions-and-acid-3/index|Transactions and ACID 3: Fixing the Lost Update, Write Skew and the Lab]]: four fixes for the lost update, write skew and Serializable, choosing a level, and the lab with two real sessions.
26. [[databases/26-mvcc-and-concurrency-control-1/index|MVCC and Concurrency Control 1: How MVCC Works]]: locking against keeping versions, and how MVCC lets each transaction read its own snapshot.
27. [[databases/27-mvcc-and-concurrency-control-2/index|MVCC and Concurrency Control 2: Old Versions, VACUUM and Wraparound]]: where PostgreSQL and InnoDB keep old versions, HOT updates, `VACUUM` and what blocks it, and transaction ID wraparound.
28. [[databases/28-mvcc-and-concurrency-control-3/index|MVCC and Concurrency Control 3: Locks, Deadlocks and the Lab]]: locks, the migration that queues everything, deadlocks and how to prevent them, and the lab on a real PostgreSQL.
29. [[databases/29-durability-and-recovery-1|Durability and Recovery 1: Write-Ahead Logging and Checkpoints]]: the problem of a crash mid-write, write-ahead logging, ARIES recovery and checkpoints.
30. [[databases/30-durability-and-recovery-2|Durability and Recovery 2: fsync and Synchronous Commit]]: how `fsync` can lie, group commit, and what turning synchronous commit off really trades.
31. [[databases/31-durability-and-recovery-3|Durability and Recovery 3: Backups and Point-in-Time Recovery]]: backups and point-in-time recovery, RPO and RTO, and watching the WAL archive.
32. [[databases/32-replication-and-scaling-1|Replication and Scaling 1: Replication and Read Replicas]]: why to scale up first, how replicas get their data, synchronous against asynchronous, and read replicas.
33. [[databases/33-replication-and-scaling-2|Replication and Scaling 2: Failover, Partitioning and Sharding]]: failover, partitioning inside one database, and sharding across machines with the right key.
34. [[databases/34-replication-and-scaling-3|Replication and Scaling 3: Pooling, Caching and the Order to Try Things]]: connection pooling, caching and its failure modes, and the order to try things in.
35. [[databases/35-operating-a-database-1|Operating a Database 1: Migrations on a Live Database]]: changing a live database safely: cheap and costly schema changes, expand–contract, and batched backfills.
36. [[databases/36-operating-a-database-2|Operating a Database 2: ORMs, N+1 and Monitoring]]: the N+1 problem and other ORM traps, and monitoring connections, bloat and slow queries.
37. [[databases/37-operating-a-database-3|Operating a Database 3: Security and Choosing a Database]]: least privilege, encryption and network reach, and choosing a database for measured reasons.

## One engine at a time

This subject teaches the ideas true of every database. To learn one real database in depth, PostgreSQL, MySQL, SQLite, MongoDB, Cassandra or Redis, see [[databases/engines/index|database engines]]: each is a subject of its own (lessons coming soon).

## For quick lookup

These reference files are for looking things up, not reading through.

- [[databases/sql-reference|SQL reference]]: how to write queries: joins, window functions, subqueries.
- [[databases/database-design-reference|Database design reference]]: designing tables: keys, normalisation (organising data to avoid repetition), and common patterns.
- [[databases/engines/mysql/index|MySQL engine subject]]: MySQL-specific setup and administration, lesson by lesson.
- [[databases/engines/index|Database engines]]: the engines that don't use tables — MongoDB, Redis, Cassandra, DynamoDB, Neo4j and Elasticsearch — each taught lesson by lesson in its own subject.
- [[databases/migrations-reference|Migrations reference]]: changing a database's structure safely over time.

## Practice

- [[databases/38-practice-exercises|Practice Exercises]]: fourteen exercises against a real database, such as making a query thousands of times faster with one index, causing a deadlock on purpose, and killing the server mid-save to see what survives.
- [[databases/39-practice-exercises-solutions|Solutions]]: worked answers. Try first.
- [[databases/projects|Projects]]: hands-on tasks, from easy (🟢) to hard (🔴), each with a clear "done when".
- [[build-your-own-shit/06-your-own-database|Build your own database]]: write a small database yourself, step by step.

## Key ideas to remember

1. **Everything is stored in pages,** fixed-size blocks the database reads and writes as a unit. → [[databases/09-storage-and-page-layout-1|09]]
2. **An index on several columns only helps if your query uses the first one.** An index on `(a, b, c)` can't help `WHERE b = 2`. → [[databases/12-b-trees-and-indexes-1/index|12]]
3. **When a query is slow, compare the database's guessed row counts with the real ones** (`EXPLAIN ANALYZE`). The first big mismatch usually points to the problem. → [[databases/20-join-algorithms-and-the-optimiser-1/index|20]]
4. **Your database probably protects you less than you think by default.** Two people updating the same row can quietly lose one person's change. → [[databases/23-transactions-and-acid-1/index|23]]
5. **Long-running transactions cause most slowdowns** in databases like Postgres. → [[databases/26-mvcc-and-concurrency-control-1/index|26]]
6. **A copy of your database is not a backup.** If someone deletes a table, the copy deletes it too, a moment later. → [[databases/29-durability-and-recovery-1|29]]
7. **Make one machine faster before splitting across many.** Indexes, caching and a bigger machine are enough for most apps. → [[databases/32-replication-and-scaling-1|32]]
8. **The most common database mistake in apps is running one query per item in a loop** (called "N+1") instead of one query for all of them. → [[databases/35-operating-a-database-1|35]]

## Related

- [[backend/index|Backend]]: where apps use databases.
- [[data-engineering/index|Data Engineering]]: moving large amounts of data between databases for analysis.
- [[architecture/04-distributed-systems/index|Distributed Systems]]: what changes when data is spread across many machines.
- [[databases/interview/index|Databases interview prep]]: what interviewers ask about all this.

---

## About this course

- **Size:** the course is 16 lessons (00–15, solutions page included), about 79,000 words, written in August 2026 and brought to standard in December 2026. The five reference files are older and much longer (about 11,600 lines).
- **Where it came from:** the standard books (*Database Internals*, *Designing Data-Intensive Applications*, *Architecture of a Database System*) and the Postgres and MySQL documentation, not from running a large database in production. It's strongest on how things work, and thinner on judgement, such as how bad a given slowdown is in practice.
- **Teaching quality:** lessons 00–38 and 40 (NoSQL Models, placed after 02 in reading order) meet the full lesson standard (worked examples, practice, checks) after the December 2026 standard pass, and the solutions page (14) now carries a picture for its one equation; Your First SQL was added in November 2026 and moved after What a Database Is in December 2026.
- **Not covered yet:** data warehouses, stream processing, vector databases, and time-series databases.
- **Further reading:** *Database Internals* (Petrov), *Designing Data-Intensive Applications* (Kleppmann), *The Art of PostgreSQL*.
