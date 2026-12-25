---
id: 6836b0d1-3831-484b-8e4c-b00c698a8a69
---

# Introduction to SQLite

**SQLite is a whole SQL database in one file, built into phones, browsers and many apps, with no server to run.**

## Before you start
<!-- bite: 1e56a552-1e42-4558-ab2a-640eebb55890 -->

Before [[databases/engines/sqlite/01-installing-sqlite-and-connecting|lesson 01]], you will need:

- a terminal you can type commands into;
- Python 3 with its standard library, because this subject runs its scratch work through Python's built-in `sqlite3` module;
- the theory counterpart first: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] explains why a database beats files. This subject teaches what SQLite does with that idea, and links back instead of repeating it.

You do not need a programming language beyond the small Python snippets shown in [[databases/engines/sqlite/01-installing-sqlite-and-connecting|lesson 01]], and you do not need to install anything for it.

By the end of this lesson you can:

1. say what SQLite is for, in your own words;
2. name the route through [[databases/engines/sqlite/01-installing-sqlite-and-connecting|lesson 01]] to [[databases/engines/sqlite/10-from-a-backend|lesson 10]];
3. say what you will have built by the end of the subject;
4. know what to have ready before [[databases/engines/sqlite/01-installing-sqlite-and-connecting|lesson 01]].

## What SQLite is
<!-- bite: 24c2e35a-8376-405b-9bfe-10937d72ec67 -->

The databases subject showed how any database works underneath. But what if the whole database had to live inside the app itself?

SQLite exists for the many places where an application needs a real database but cannot justify a separate server. In this vault every engine subject builds the same project, the data layer for Mama Put, a food-ordering business with a menu, customers, orders, payments and evening reports, so SQLite's job here is to hold those connected records in a single file inside the app's own world.

The [[databases/index|databases subject]] stays the theory that is true of every engine, and SQLite speaks SQL like other relational engines. This subject is narrower: it teaches what SQLite specifically does, including living as a library rather than a server. Reach for SQLite when one file in one application is enough and simplicity matters most. Reach for a server-based relational engine instead when many separate programs must share one database over a network, which is the shape the server subjects assume.

## Think of it like this
<!-- bite: 35cdce37-4285-489b-aaa2-39c45e6675c0 -->

Picture a food truck with one well-organised ring binder riding in the cab. The binder holds the day's stock list, the regulars, the orders taken and what they paid, all in one place that travels with the truck. There is no head-office computer to phone first: open the binder, find the page, write the new order in.

**Where the analogy stops working:** a binder is read slowly by one person at a time, while SQLite still answers SQL questions, keeps records safe when writing, and must be honest about its single-writer limit. Copying a file is easy, but this subject also teaches backing it up and using it from a backend without fooling yourself.

## The key ideas, before you start
<!-- bite: c7add0c9-04b2-4640-a714-ec8843515657 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **The whole database is one file.** There is no server: your program opens the file directly, and the database goes wherever the file goes ([[databases/engines/sqlite/01-installing-sqlite-and-connecting|lesson 01]]).
2. **Column types are a preference unless you ask for strict.** An ordinary table accepts a value of another type; a strict table refuses it ([[databases/engines/sqlite/02-modelling-the-data|lesson 02]]).
3. **It speaks ordinary SQL, sped up by indexes.** Queries and indexes work much as they do in bigger engines, so what you learn here carries over ([[databases/engines/sqlite/03-querying|lesson 03]] and [[databases/engines/sqlite/04-indexes|lesson 04]]).
4. **Many readers, one writer.** Any number of connections can read at once, but only one can write at a time, so writes are kept short ([[databases/engines/sqlite/05-transactions-and-concurrency|lesson 05]]).
5. **A journal keeps the file safe.** Changes go to a journal or write-ahead log first, so a crash in the middle of a write leaves the file whole, and copies are made with a safe backup rather than a plain file copy ([[databases/engines/sqlite/06-how-it-stores-data|lesson 06]] to [[databases/engines/sqlite/08-backups-and-recovery|lesson 08]]).

## What you'll learn in this subject
<!-- bite: dba56a83-91c6-4bd0-bccf-8a98467f211f -->

By the end you will have built the Mama Put data layer in SQLite, growing from its first tables to a version used from application code. The route is:

1. **Installing SQLite and Connecting** — opening your first file database and talking to it for the first time.
2. **Modelling the Data** — tables, flexible type rules and stricter table forms.
3. **Querying** — SQL through a connection, with the shell labelled where it differs.
4. **Indexes** — speeding up lookups, and reading what the planner chose.
5. **Transactions and Concurrency** — safe writing, locking and living with a single writer.
6. **How It Stores Data** — pages, the safety journal and the write-ahead mode.
7. **Replication and Scaling** — copying the file safely, and tools that follow it.
8. **Backups and Recovery** — making a safe copy and getting data back.
9. **Operating It** — watching, tuning and avoiding the mistakes that take it down.
10. **From a Backend** — using it from application code, honestly about pooling, with safe schema changes.

## Check your understanding
<!-- bite: d5d215f6-3383-49ad-95dc-27a306d8b1cc -->

Try each one before you open the answer.

1. <!-- q: mcq id="419df5e7" -->
   A phone app must store its own records on the device, with no separate database server to maintain. Which engine fits that shape in this subject?
   - [x] SQLite, a whole SQL database in one file inside the app
   - [ ] A server database that several programs connect to over a network
   - [ ] A managed service reached only over an API

   <details><summary>Answer</summary>

   SQLite. It lives as a library inside the program, so the app carries its database with it and no server has to be run.

   </details>

2. <!-- q: open id="f46ec289" -->
   In your own words, what is the difference between the databases subject and this SQLite subject?
   <details><summary>Answer</summary>

   Model answer: the databases subject is the theory that is true of every engine, including why a database beats files. This subject is what SQLite specifically does with those ideas, lesson by lesson, on the Mama Put project.

   </details>

3. <!-- q: gap id="314e1f56" answers="file" -->
   SQLite is a whole SQL database in one ___, built into phones, browsers and many apps.
   <details><summary>Answer</summary>

   File. There is no server to run: the database is a single file the application opens directly.

   </details>

## Before moving on
<!-- bite: 9efa71e1-1739-4c88-8d3b-e19169267054 -->

SQLite is the embedded relational engine this subject uses to build Mama Put's data layer in one file, from a first opening through modelling, querying, indexes, safe writing, storage, copies, recovery and operating it, to use from a backend.

Done when: you can summarise in your own words what SQLite is for, name the route from [[databases/engines/sqlite/01-installing-sqlite-and-connecting|lesson 01]] to [[databases/engines/sqlite/10-from-a-backend|lesson 10]], and say what you will have built.

**Next:** [[databases/engines/sqlite/01-installing-sqlite-and-connecting|01 — Installing SQLite and Connecting]], where you open your first file database.

## Related
<!-- bite: e3f2aaed-d2d5-454f-9e08-3cc7bdf9ab3b -->

- [[databases/engines/index|database engines]]
- [[databases/engines/sqlite/01-installing-sqlite-and-connecting|01 — Installing SQLite and Connecting]]

## About this lesson
<!-- bite: b8cfa7d4-e5d9-4505-a0b5-58dad80045a7 -->

**Level:** Beginner. **Covers:** what SQLite is, where it sits beside the databases core, and the route through this subject. Sources: this subject's index and lesson 01 of this subject.
