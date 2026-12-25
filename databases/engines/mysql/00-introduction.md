---
id: 0a94dbb0-8fee-41f4-98d8-4303e75e0161
---

# Introduction to MySQL

**MySQL is a free relational database that runs a huge share of the web, from WordPress to large social networks.**

## Before you start
<!-- bite: ddb77282-3733-42b3-bf45-555968d110e3 -->

Before [[databases/engines/mysql/01-installing-mysql-and-connecting|lesson 01]], you will need:

- a terminal you can type commands into;
- Docker (or Podman, written `podman` where Docker appears below), so MySQL can run in a container instead of being installed as a system service;
- the theory counterpart first: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] explains why a database beats files, and [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]] teaches the SQL itself. This subject teaches what MySQL does with those ideas, and links back instead of repeating them.

You do not need a programming language for [[databases/engines/mysql/01-installing-mysql-and-connecting|lesson 01]].

By the end of this lesson you can:

1. say what MySQL is for, in your own words;
2. name the route through [[databases/engines/mysql/01-installing-mysql-and-connecting|lesson 01]] to [[databases/engines/mysql/11-from-a-backend-2|lesson 11]];
3. say what you will have built by the end of the subject;
4. know what to have ready before [[databases/engines/mysql/01-installing-mysql-and-connecting|lesson 01]].

## What MySQL is
<!-- bite: f843a9fa-1461-414e-8e65-8f5f0e2903cc -->

The databases subject showed how any database works underneath. But which relational engine sits behind so much of the web, and what does it do its own way?

MySQL exists to be a widely used relational home for application records, the kind of database behind a great deal of the web. In this vault every engine subject builds the same project, the data layer for Mama Put, a food-ordering business with a menu, customers, orders, payments and evening reports, so MySQL's job here is to hold those connected records in its own form.

The [[databases/index|databases subject]] stays the theory that is true of every engine, and its SQL lessons teach the shared language. This subject is narrower: it teaches what MySQL actually does with those ideas, including where its dialect differs from PostgreSQL's. Reach for a relational engine such as MySQL when your records belong together in tables and an order and its payment must agree. A different engine is the better first reach when the main job is not relational at all, which the later engine subjects cover.

## Think of it like this
<!-- bite: fcb12e26-2568-4f4f-b57e-57930e83788b -->

Picture a busy takeaway counter with a well-kept order book behind it. Every order gets its own line, each customer is recognised from earlier visits, and the till totals must match the order book before the food leaves the kitchen. The queue moves fast because the common questions — who ordered, what did they pay, what is still cooking — have a known place to be answered.

**Where the analogy stops working:** a paper order book cannot answer questions across thousands of past orders, cannot keep many writers from stepping on each other, and cannot make backup copies spread across machines. MySQL does those jobs in software, and this subject follows it from a first connection to running it properly.

## The key ideas, before you start
<!-- bite: f11b172b-cede-4764-84d7-396bcf65be91 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Data lives in tables, kept by a storage engine.** Tables hold rows with the same columns, and underneath, a part called the storage engine (InnoDB by default) keeps them on disk ([[databases/engines/mysql/02-modelling-the-data|lesson 02]]).
2. **It speaks SQL with its own accent.** Most of what you know from SQL works, but some spellings and behaviours differ from PostgreSQL ([[databases/engines/mysql/03-querying|lesson 03]]).
3. **Rows are kept in primary-key order.** Looking a row up by its primary key is the fastest path, and every other index points back to that key ([[databases/engines/mysql/04-indexes|lesson 04]]).
4. **A transaction is all or nothing.** An order and its payment are saved together or not at all, and locks stop two writers spoiling each other's work ([[databases/engines/mysql/05-transactions-and-concurrency|lesson 05]]).
5. **Copies follow a log of changes.** MySQL records every change in its binary log, so other machines replay it to stay in step, and a backup can roll forward to a chosen moment ([[databases/engines/mysql/07-replication-and-scaling|lesson 07]] and [[databases/engines/mysql/08-backups-and-recovery|lesson 08]]).

## What you'll learn in this subject
<!-- bite: 218bc934-4514-4c85-a95f-926425db952c -->

By the end you will have built the Mama Put data layer in MySQL, in the canonical schema this subject uses, growing to a version used from application code. The route is:

1. **Installing MySQL and Connecting** — running it on your laptop and talking to it for the first time.
2. **Modelling the Data** — tables, types and the storage engine that holds them.
3. **Querying** — SQL in MySQL's dialect, and where it differs from PostgreSQL.
4. **Indexes** — the clustered primary key and other indexes, and reading what the planner chose.
5. **Transactions and Concurrency** — keeping many writers correct at once, through locking and isolation choices.
6. **How It Stores Data** — pages, the safety log and the memory that speeds reads.
7. **Replication and Scaling** — keeping copies up to date, in more than one style.
8. **Backups and Recovery** — returning to a chosen earlier moment after something goes wrong.
9. **Operating It** — watching, tuning and avoiding the mistakes that take it down.
10. **From a Backend** — using it from application code, with connection pooling and safe schema changes.

## Check your understanding
<!-- bite: 4999222e-9646-482a-9438-264649bd45fb -->

Try each one before you open the answer.

1. <!-- q: mcq id="3a860fd1" -->
   A website keeps accounts, posts and comments that must stay consistent with each other. Which kind of database is MySQL in this subject?
   - [x] A relational database, with related records held across tables
   - [ ] A store that holds each record as a self-contained document
   - [ ] A cache that sits beside the real database

   <details><summary>Answer</summary>

   A relational database. MySQL holds connected records in tables, which is why a website's accounts, posts and comments can be kept in agreement.

   </details>

2. <!-- q: open id="6f05d063" -->
   In your own words, what is the difference between the databases subject and this MySQL subject?
   <details><summary>Answer</summary>

   Model answer: the databases subject is the theory that is true of every engine, including the shared SQL ideas. This subject is what MySQL specifically does with those ideas, lesson by lesson, on the Mama Put project.

   </details>

3. <!-- q: gap id="f4417ed4" answers="relational" -->
   MySQL is a free ___ database, and in this subject it holds Mama Put's menu, customers, orders and payments as related records.
   <details><summary>Answer</summary>

   Relational. That is the kind of database MySQL is here, and the reason the Mama Put records are modelled as related tables rather than loose files.

   </details>

## Before moving on
<!-- bite: eed27523-7024-4960-b5af-0af27e7aeabd -->

MySQL is the relational engine this subject uses to build Mama Put's core data layer, from a first connection through modelling, querying, indexes, safe writing, storage, copies, recovery and operating it, to use from a backend.

Done when: you can summarise in your own words what MySQL is for, name the route from [[databases/engines/mysql/01-installing-mysql-and-connecting|lesson 01]] to [[databases/engines/mysql/10-from-a-backend-1|lesson 10]], and say what you will have built.

**Next:** [[databases/engines/mysql/01-installing-mysql-and-connecting|01 — Installing MySQL and Connecting]], where you start it on your laptop for the first time.

## Related
<!-- bite: e1bc13e7-0957-4702-b0b6-7fd9b999d4d1 -->

- [[databases/engines/index|database engines]]
- [[databases/engines/mysql/01-installing-mysql-and-connecting|01 — Installing MySQL and Connecting]]

## About this lesson
<!-- bite: 9a47c8cb-d4b7-421e-a17f-ea7c908b9218 -->

**Level:** Beginner. **Covers:** what MySQL is, where it sits beside the databases core, and the route through this subject. Sources: this subject's index and lesson 01 of this subject.
