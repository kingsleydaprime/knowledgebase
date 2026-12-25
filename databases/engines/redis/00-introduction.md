---
id: d1e2675e-371c-412a-af23-d92ac03b32a8
---

# Introduction to Redis

**Redis is an in-memory key-value store, used as a cache, a queue and a fast counter beside a main database.**

## Before you start
<!-- bite: 94315bb6-d22c-4bd3-bef8-8da9d1233cca -->

Before [[databases/engines/redis/01-installing-redis-and-connecting|lesson 01]], you will need:

- a terminal you can type commands into;
- Docker (or Podman, written `podman` where Docker appears below), so Redis can run in a container instead of being installed as a system service;
- the theory counterparts first: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] explains why a database beats files, and [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]] owns the key-value model as an idea, including the session key with a lifetime counted in seconds. This subject teaches what Redis does with those ideas, and links back instead of repeating them.

You do not need a programming language for [[databases/engines/redis/01-installing-redis-and-connecting|lesson 01]].

By the end of this lesson you can:

1. say what Redis is for, in your own words;
2. name the route through [[databases/engines/redis/01-installing-redis-and-connecting|lesson 01]] to [[databases/engines/redis/19-from-a-backend-2|lesson 19]];
3. say what you will have built by the end of the subject;
4. know what to have ready before [[databases/engines/redis/01-installing-redis-and-connecting|lesson 01]].

## What Redis is
<!-- bite: efa97c52-43c5-43b6-8c4f-0ce50ecc828c -->

The databases subject showed how any database works underneath. But what if the main database is too slow for the few questions asked thousands of times a second?

Redis exists to answer a small number of questions extremely fast, from memory, beside the database that keeps the lasting records. In this vault every engine subject builds the same project, the data layer for Mama Put, a food-ordering business with a menu, customers, orders, payments and evening reports, so Redis's job here is the fast lane only: the menu cache, sessions, rate-limit counters, the dish leaderboard and the order-events stream, with the order book staying in PostgreSQL throughout.

The [[databases/index|databases subject]] stays the theory that is true of every engine, and its model lessons own the key-value idea. This subject is narrower: it teaches what Redis specifically does with that idea. Reach for Redis when a main database is already keeping the lasting records and you need a cache, a queue or a fast counter beside it. Reach for a relational engine instead as the home of the records themselves, especially when orders and payments must agree and be questioned together.

## Think of it like this
<!-- bite: 6c7d7308-1820-4e34-98f5-ac61a3c6db68 -->

Picture the whiteboard on the wall of the Mama Put kitchen, right beside the order book in the back office. Tickets for dishes cooking right now go up on the board, most-ordered dish counts are chalked where everyone can glance at them, and finished tickets are wiped clean. The board is not the order book: if there is ever a doubt about what was sold, the book, not the board, settles it.

**Where the analogy stops working:** a whiteboard cannot be wiped by accident and rediscovered later, while Redis data lives in memory and needs deliberate choices about saving, copying and letting things expire. This subject teaches those choices, and keeps one rule throughout: here Redis is the fast lane beside PostgreSQL, never the record of what Mama Put sold.

## The key ideas, before you start
<!-- bite: 38130bf7-8aac-40f8-8ab7-7783671e190d -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Everything lives in memory.** That is why it is so fast, and why it usually sits beside a main database as a cache rather than replacing it ([[databases/engines/redis/10-how-it-stores-data-1|lesson 10]] and [[databases/engines/redis/18-from-a-backend-1|lesson 18]]).
2. **Every value sits under a key, and values have shapes.** A key can hold plain text, a list, a set, a ranking, a small record or a stream of events ([[databases/engines/redis/02-modelling-the-data-1|lesson 02]]).
3. **You find things by key name, not by searching.** There are no queries across the data, so choosing good key names is most of the design ([[databases/engines/redis/06-indexes-1|lesson 06]]).
4. **Commands run one at a time.** Redis finishes each command before starting the next, so a counter never loses a count when many people update it at once ([[databases/engines/redis/08-transactions-and-concurrency-1|lesson 08]]).
5. **Saving to disk is a choice you make.** It can take snapshots, keep a record of every write, or neither, and a cache can afford to lose its data while a queue cannot ([[databases/engines/redis/10-how-it-stores-data-1|lesson 10]] and [[databases/engines/redis/14-backups-and-recovery-1|lesson 14]]).

## What you'll learn in this subject
<!-- bite: 7f809e43-a977-4e5c-b726-afd52de42758 -->

By the end you will have built Mama Put's fast lane in Redis, growing from its first dish hashes and counters to a backend cache beside PostgreSQL. The route is:

1. **Installing Redis and Connecting** — running it on your laptop and talking to it for the first time.
2. **Modelling the Data** — keys and its built-in structures for lists, sets, rankings and streams.
3. **Querying** — talking to it in batches, and grouping several steps into one atomic script.
4. **Indexes** — staying findable without indexes, through key naming and secondary structures.
5. **Transactions and Concurrency** — grouping commands so they happen together or not at all.
6. **How It Stores Data** — snapshots, the append-only record and what happens when memory fills.
7. **Replication and Scaling** — replicas, a watchdog arrangement and the clustered form.
8. **Backups and Recovery** — backing up and restoring its saved files.
9. **Operating It** — watching, tuning and avoiding the mistakes that take it down.
10. **From a Backend** — using the cache-aside pattern from application code, with pooling and safe changes.

## Check your understanding
<!-- bite: 7ed943ae-110f-429c-8fe4-086bbf173538 -->

Try each one before you open the answer.

1. <!-- q: mcq id="6457d7bc" -->
   Mama Put's order book stays in PostgreSQL, but the menu needs a fast cache and the till needs a quick counter. Which engine fits those beside-jobs in this subject?
   - [x] Redis, an in-memory key-value store used beside a main database
   - [ ] A relational database holding the order book itself
   - [ ] A search engine ranking text by relevance

   <details><summary>Answer</summary>

   Redis. In this subject it is the fast lane beside PostgreSQL — cache, sessions, counters and streams — while PostgreSQL remains the system of record.

   </details>

2. <!-- q: open id="c1f75fec" -->
   In your own words, why does this subject never make Redis the home of Mama Put's orders?
   <details><summary>Answer</summary>

   Model answer: Redis keeps its data in memory and is presented here as a cache, queue and fast counter beside a main database. The lasting, agreed record of orders stays in PostgreSQL, so the board never overrules the order book.

   </details>

3. <!-- q: gap id="28473323" answers="memory|in-memory" -->
   Redis is an in-___ key-value store, used beside a main database.
   <details><summary>Answer</summary>

   Memory. Redis holds its data in memory, which is why it answers so fast and why saving and expiry need deliberate choices.

   </details>

## Before moving on
<!-- bite: b88585f2-51e7-4009-8a07-680b9c95cc08 -->

Redis is the in-memory helper this subject builds beside Mama Put's PostgreSQL order book, from a first connection through modelling, querying, findability, grouped commands, saving, copies, recovery and operating it, to use from a backend.

Done when: you can summarise in your own words what Redis is for, name the route from [[databases/engines/redis/01-installing-redis-and-connecting|lesson 01]] to [[databases/engines/redis/18-from-a-backend-1|lesson 18]], and say what you will have built.

**Next:** [[databases/engines/redis/01-installing-redis-and-connecting|01 — Installing Redis and Connecting]], where you start it on your laptop for the first time.

## Related
<!-- bite: 854ce85a-173c-4a86-8ad3-4b6b6797e817 -->

- [[databases/engines/index|database engines]]
- [[databases/engines/redis/01-installing-redis-and-connecting|01 — Installing Redis and Connecting]]

## About this lesson
<!-- bite: 89f4f412-f2ad-4183-9490-4e4358c6f5dc -->

**Level:** Beginner. **Covers:** what Redis is, where it sits beside the databases core, and the route through this subject. Sources: this subject's index and lesson 01 of this subject.
