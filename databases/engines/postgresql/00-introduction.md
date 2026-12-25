---
id: a764a599-b5a6-4de5-9fad-cfa5076246bc
---

# Introduction to PostgreSQL

**PostgreSQL is a free relational database, the one most new backends pick and the one this vault's backend lessons use.**

## Before you start
<!-- bite: c85cf775-824d-4721-9793-be2e99238ec6 -->

Before [[databases/engines/postgresql/01-installing-postgresql-and-connecting|lesson 01]], you will need:

- a terminal you can type commands into;
- Docker (or Podman, written `podman` where Docker appears below), so PostgreSQL can run in a container instead of being installed as a system service;
- the theory counterpart first: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] explains why a database beats files, and [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]] teaches the SQL itself. This subject teaches what PostgreSQL does with those ideas, and links back instead of repeating them.

You do not need a programming language for [[databases/engines/postgresql/01-installing-postgresql-and-connecting|lesson 01]].

By the end of this lesson you can:

1. say what PostgreSQL is for, in your own words;
2. name the route through [[databases/engines/postgresql/01-installing-postgresql-and-connecting|lesson 01]] to [[databases/engines/postgresql/10-from-a-backend|lesson 10]];
3. say what you will have built by the end of the subject;
4. know what to have ready before [[databases/engines/postgresql/01-installing-postgresql-and-connecting|lesson 01]].

## What PostgreSQL is
<!-- bite: 36483c2c-e656-423d-8caf-a7f794798abb -->

The databases subject showed how any database works underneath. But if an application can keep its core records in only one engine, which should it be?

PostgreSQL exists to be the dependable relational home for an application's core records. In this vault every engine subject builds the same project, the data layer for Mama Put, a food-ordering business with a menu, customers, orders, payments and evening reports, so PostgreSQL's job here is to hold those connected records and answer questions across them.

The [[databases/index|databases subject]] stays the theory that is true of every engine, and its SQL lessons teach the shared language. This subject is narrower: it teaches what PostgreSQL actually does with those ideas. Reach for a relational engine such as PostgreSQL when your records belong together in tables, when an order and its payment must agree, and when questions join customers, dishes and orders. A different engine is the better first reach when the main job is not relational at all, which the later engine subjects cover.

## Think of it like this
<!-- bite: d96c6342-43e5-483e-aa1b-ecea39ce1e52 -->

Picture the back office of a busy restaurant. There are bound ledgers for the menu, for customers, for orders and for payments, and nobody scribbles a new order on a loose scrap of paper. When an order is taken, the matching pages are filled in together, so the order book and the payment book never disagree about what was sold. A careful clerk can also find every order placed by one customer without reading the whole book, because the ledgers are kept in a tidy order.

**Where the analogy stops working:** real ledgers are read by people, while PostgreSQL is driven by SQL, keeps several kinds of indexes, and has to stay correct when many writers arrive at once. The subject takes those differences one lesson at a time rather than pretending a paper book is a running server.

## The key ideas, before you start
<!-- bite: 3095bc80-feb1-43c6-bb56-92f2f90b3997 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Data lives in tables of rows.** Each table holds one kind of thing, such as dishes, customers or orders, and every row has the same columns ([[databases/engines/postgresql/02-modelling-the-data|lesson 02]]).
2. **You say what you want, and it works out how.** You ask in SQL for the answer, and PostgreSQL's planner chooses the route to it ([[databases/engines/postgresql/03-querying|lesson 03]]).
3. **An index is a shortcut to rows.** Without one, PostgreSQL reads the whole table; with the right one, it goes straight to the rows it needs ([[databases/engines/postgresql/04-indexes|lesson 04]]).
4. **A transaction is all or nothing.** An order and its payment are saved together or not at all, even when many people write at once ([[databases/engines/postgresql/05-transactions-and-concurrency|lesson 05]]).
5. **Every change goes into a log first.** That log is what brings it back after a crash, keeps copies on other machines up to date, and lets you restore to an earlier moment ([[databases/engines/postgresql/06-how-it-stores-data|lesson 06]] to [[databases/engines/postgresql/08-backups-and-recovery|lesson 08]]).

## What you'll learn in this subject
<!-- bite: d8f16003-ae59-42a0-8759-f5dbaef78534 -->

By the end you will have built the Mama Put data layer in PostgreSQL, growing from its first tables to a version used from application code. The route is:

1. **Installing PostgreSQL and Connecting** — running it on your laptop and talking to it for the first time.
2. **Modelling the Data** — tables and types, including flexible document-style and list values.
3. **Querying** — SQL in depth, with results combined and ranked step by step.
4. **Indexes** — several kinds of index, and reading what the planner chose.
5. **Transactions and Concurrency** — keeping many writers correct at once, and the isolation choices behind that.
6. **How It Stores Data** — how rows are kept, written safely and cleaned up.
7. **Replication and Scaling** — keeping copies up to date and spreading the read load.
8. **Backups and Recovery** — returning to a chosen earlier moment after something goes wrong.
9. **Operating It** — watching, tuning and avoiding the mistakes that take it down.
10. **From a Backend** — using it from application code, with connection pooling and safe schema changes.

## Check your understanding
<!-- bite: ac326774-1829-454b-8f5a-a2866d076f7d -->

Try each one before you open the answer.

1. <!-- q: mcq id="8c107506" -->
   Mama Put must keep an order and its payment in agreement, and tonight's report joins customers, dishes and orders. Which kind of database does this subject start from?
   - [x] A relational database, with related records held across tables
   - [ ] A cache that sits beside the real database
   - [ ] A search copy rebuilt from another database

   <details><summary>Answer</summary>

   A relational database. PostgreSQL holds the connected Mama Put records themselves, while caches and search copies are other engines' jobs in their own subjects.

   </details>

2. <!-- q: open id="154939fe" -->
   In your own words, what is the difference between the databases subject and this PostgreSQL subject?
   <details><summary>Answer</summary>

   Model answer: the databases subject is the theory that is true of every engine, including the shared SQL ideas. This subject is what PostgreSQL specifically does with those ideas, lesson by lesson, on the Mama Put project.

   </details>

3. <!-- q: gap id="029c5e60" answers="relational" -->
   PostgreSQL is a free ___ database that holds Mama Put's menu, customers, orders and payments as related records.
   <details><summary>Answer</summary>

   Relational. That is the kind of database PostgreSQL is in this subject, and the reason orders, payments and customers can be questioned together.

   </details>

## Before moving on
<!-- bite: f52de2b0-4650-49b3-af2b-9b3d4fe64dbb -->

PostgreSQL is the relational engine this subject uses to build Mama Put's core data layer, from a first connection through modelling, querying, indexes, safe writing, storage, copies, recovery and operating it, to use from a backend.

Done when: you can summarise in your own words what PostgreSQL is for, name the route from [[databases/engines/postgresql/01-installing-postgresql-and-connecting|lesson 01]] to [[databases/engines/postgresql/10-from-a-backend|lesson 10]], and say what you will have built.

**Next:** [[databases/engines/postgresql/01-installing-postgresql-and-connecting|01 — Installing PostgreSQL and Connecting]], where you run it on your laptop for the first time.

## Related
<!-- bite: 2f917fbe-a8a9-4649-a303-ac39756a21aa -->

- [[databases/engines/index|database engines]]
- [[databases/engines/postgresql/01-installing-postgresql-and-connecting|01 — Installing PostgreSQL and Connecting]]

## About this lesson
<!-- bite: 74bbf79f-1f05-40b6-83c1-4160f88ebbac -->

**Level:** Beginner. **Covers:** what PostgreSQL is, where it sits beside the databases core, and the route through this subject. Sources: this subject's index and lesson 01 of this subject.
