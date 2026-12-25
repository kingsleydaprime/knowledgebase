---
id: 2c4b93d7-25cd-4d58-9b85-d686eabb7316
---

# Introduction to Cassandra

**Cassandra is a wide-column database built to spread huge amounts of writes across many machines with no single leader.**

## Before you start
<!-- bite: aa4b6495-865c-4e5f-86a2-006ac79935f6 -->

Before [[databases/engines/cassandra/01-installing-cassandra-and-connecting|lesson 01]], you will need:

- a terminal you can type commands into;
- Docker, so Cassandra can run in a container instead of being installed as a system service;
- the theory counterpart first: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] explains why a database beats files, and [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]] owns the wide-column idea as a model. This subject teaches what Cassandra does with that idea in CQL, and links back instead of repeating the theory.

You do not need a programming language for [[databases/engines/cassandra/01-installing-cassandra-and-connecting|lesson 01]].

By the end of this lesson you can:

1. say what Cassandra is for, in your own words;
2. name the route through [[databases/engines/cassandra/01-installing-cassandra-and-connecting|lesson 01]] to [[databases/engines/cassandra/10-from-a-backend|lesson 10]];
3. say what you will have built by the end of the subject;
4. know what to have ready before [[databases/engines/cassandra/01-installing-cassandra-and-connecting|lesson 01]].

## What Cassandra is
<!-- bite: 67cdec94-f4db-4a5d-9ec4-21ccae0cb4ee -->

The databases subject showed how any database works underneath. But what if writes pour in faster than any single leader machine can take them?

Cassandra exists for workloads where writes arrive in huge volume and must be spread across many machines, with no single leader to become a bottleneck. In this vault every engine subject builds the same project, the data layer for Mama Put, a food-ordering business with a menu, customers, orders, payments and evening reports, so Cassandra's job here is to hold that business in tables designed backwards from the questions they must answer.

The [[databases/index|databases subject]] stays the theory that is true of every engine, and its model lessons own the wide-column idea. This subject is narrower: it teaches what Cassandra specifically does with that idea, in its own query language. Reach for Cassandra when a flood of writes across many machines is the problem, and when you know the questions in advance well enough to design tables for them. Reach for a relational engine instead when the main work is flexible questions joining many kinds of record on one well-run server, which is the shape the relational subjects assume.

## Think of it like this
<!-- bite: 6d416915-bbae-4f63-aa2d-ac0c0b7155af -->

Picture a chain of busy Mama Put branches, each with its own order counter and its own stack of order slips. No single head office has to approve every order: a branch takes the order, writes it down, and shares copies with the other branches when it can. If one counter closes for the night, the chain keeps trading, and the slips that arrive late are still sorted into the piles when they turn up.

**Where the analogy stops working:** paper slips do not reconcile themselves, and a branch cannot be allowed to invent its own filing system. Cassandra decides in advance which machine holds which rows, how copies are kept in step, and which questions a table was built to answer quickly — and refuses the rest, which is the habit this subject teaches you to design around.

## The key ideas, before you start
<!-- bite: 8c9bbaef-8687-48ff-a456-3b24fd19d553 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Every node is equal.** There is no leader: any machine accepts a write, and the data is spread around all of them ([[databases/engines/cassandra/07-replication-and-scaling|lesson 07]]).
2. **The partition key decides where a row lives.** All rows with the same partition key are stored together on the same machines ([[databases/engines/cassandra/02-modelling-the-data|lesson 02]]).
3. **Tables are designed from the questions backwards.** You make one table per question, copying data between tables is normal, and a question that ignores the partition key is refused ([[databases/engines/cassandra/02-modelling-the-data|lesson 02]] and [[databases/engines/cassandra/03-querying|lesson 03]]).
4. **You choose how many copies must agree.** Each read or write says whether one copy, most copies or all copies must answer ([[databases/engines/cassandra/05-transactions-and-concurrency|lesson 05]]).
5. **Writes are appended now and tidied later.** A write goes to a log and to memory at once, and later gets flushed to files that are merged in the background ([[databases/engines/cassandra/06-how-it-stores-data|lesson 06]]).

## What you'll learn in this subject
<!-- bite: 3abeddb5-82b5-4683-92aa-2c27c4d95bc3 -->

By the end you will have built the Mama Put data layer in Cassandra, designed from its queries backwards to a version used from application code. The route is:

1. **Installing Cassandra and Connecting** — running one laptop node and talking to it for the first time.
2. **Modelling the Data** — keyspaces, tables and partition keys, designed from the queries backwards.
3. **Querying** — the query language, and why some questions are refused.
4. **Indexes** — primary keys, clustering columns and secondary indexes.
5. **Transactions and Concurrency** — choosing how many copies must agree, and guarded single-row writes.
6. **How It Stores Data** — the commit log, memory tables, stored files and compaction.
7. **Replication and Scaling** — spreading copies across nodes and sites, and repair.
8. **Backups and Recovery** — snapshots, incremental copies and replacing a dead node.
9. **Operating It** — watching, tuning and avoiding the mistakes that take it down.
10. **From a Backend** — using it from application code, with connection pooling and safe schema changes.

## Check your understanding
<!-- bite: 7943cbfb-7e4f-4b7b-885a-c7a541ee14fa -->

Try each one before you open the answer.

1. <!-- q: mcq id="855f5a13" -->
   A service must absorb a huge stream of writes spread across many machines, with no single leader in charge. Which engine in this group of subjects is built for that shape?
   - [x] Cassandra, a wide-column database with no single leader
   - [ ] SQLite, a whole database in one file
   - [ ] Elasticsearch, a search copy beside a main database

   <details><summary>Answer</summary>

   Cassandra. It is built to spread huge amounts of writes across many machines, rather than funnelling them through one leader.

   </details>

2. <!-- q: open id="47330dde" -->
   In your own words, what is the difference between the databases subject and this Cassandra subject?
   <details><summary>Answer</summary>

   Model answer: the databases subject is the theory that is true of every engine, and its model lessons own the wide-column idea. This subject is what Cassandra specifically does with that idea, lesson by lesson, on the Mama Put project.

   </details>

3. <!-- q: gap id="7fb0374c" answers="writes" -->
   Cassandra is built to spread huge amounts of ___ across many machines, with no single leader.
   <details><summary>Answer</summary>

   Writes. Absorbing a large write load across machines is the job Cassandra is presented as being built for.

   </details>

## Before moving on
<!-- bite: dc4e0e15-f79d-49f7-a56f-32fad69218f2 -->

Cassandra is the wide-column engine this subject uses to build Mama Put's data layer for a heavy write load, from a first connection through modelling, querying, indexes, consistency choices, storage, copies, recovery and operating it, to use from a backend.

Done when: you can summarise in your own words what Cassandra is for, name the route from [[databases/engines/cassandra/01-installing-cassandra-and-connecting|lesson 01]] to [[databases/engines/cassandra/10-from-a-backend|lesson 10]], and say what you will have built.

**Next:** [[databases/engines/cassandra/01-installing-cassandra-and-connecting|01 — Installing Cassandra and Connecting]], where you run one laptop node for the first time.

## Related
<!-- bite: 5cec5a3d-4b12-4979-8ac6-a5e3de9b5cfd -->

- [[databases/engines/index|database engines]]
- [[databases/engines/cassandra/01-installing-cassandra-and-connecting|01 — Installing Cassandra and Connecting]]

## About this lesson
<!-- bite: 47b2c43f-b020-4874-b667-bfa9487f3393 -->

**Level:** Beginner. **Covers:** what Cassandra is, where it sits beside the databases core, and the route through this subject. Sources: this subject's index and lesson 01 of this subject.
