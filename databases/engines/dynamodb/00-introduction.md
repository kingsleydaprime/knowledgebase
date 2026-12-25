---
id: 2a5192ae-1a98-481c-a428-8154806552f2
---

# Introduction to DynamoDB

**DynamoDB is Amazon's key-value and document database, reached over an API instead of a SQL connection, where every table is designed around named keys and the queries you must answer.**

## Before you start
<!-- bite: 66d090b9-3a08-4a56-801a-3ced627a095a -->

Before [[databases/engines/dynamodb/01-installing-dynamodb-local-and-connecting|lesson 01]], you will need:

- a terminal you can type commands into;
- Docker, so the stand-in can run in a container instead of being installed as a system service;
- the theory counterparts first: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] explains why a database beats loose files, and [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]] owns the key-value idea, exact key in and value out. This subject teaches what DynamoDB does with that idea, and links back instead of repeating the survey.

You do not need an AWS account for any lesson in this subject.

By the end of this lesson you can:

1. say what DynamoDB is for, in your own words;
2. name the route through [[databases/engines/dynamodb/01-installing-dynamodb-local-and-connecting|lesson 01]] to [[databases/engines/dynamodb/17-from-a-backend-2|lesson 17]];
3. say what you will have built by the end of the subject;
4. know what to have ready before [[databases/engines/dynamodb/01-installing-dynamodb-local-and-connecting|lesson 01]].

## What DynamoDB is
<!-- bite: f936257d-f574-44b0-a369-135005da6341 -->

The databases subject showed how any database works underneath. But what if you never want to run a database server at all, only call one over an API?

DynamoDB exists as a managed key-value and document database, reached over an API rather than a SQL connection. In this vault every engine subject builds the same project, the data layer for Mama Put, so DynamoDB's job here is that business held as items in one designed table, rehearsed against its laptop stand-in.

The [[databases/index|databases subject]] stays the theory that is true of every engine, and its model lessons own the key-value idea. This subject is narrower: it teaches what DynamoDB specifically does with that idea. Reach for DynamoDB when you already know the questions your tables must answer, can name the keys for them, and want the service to carry the scaling. Reach for a relational engine instead when the questions are still open-ended and join many kinds of record freely, which is the shape the relational subjects assume. This subject is written-not-run against the local stand-in, so it claims no live behaviour from the real service.

## Think of it like this
<!-- bite: 88355292-c7fd-48e1-9ef4-b4cba09ecfd8 -->

Picture a wall of labelled pigeonholes behind the Mama Put counter. Staff decide in advance what goes in each hole — one for a customer's orders, one for a dish, one for a payment — and label every hole with the key needed to find it again. Ask for something the labels were designed for and it is in hand at once. Ask for something nobody planned a label for, and someone has to pull shelves down and read every slip.

**Where the analogy stops working:** pigeonholes do not charge by the handful, spread across a huge building, or refuse a badly labelled request. DynamoDB makes an unplanned question expensive, so this subject designs keys from the questions first.

## The key ideas, before you start
<!-- bite: dc28adff-0d6e-452e-96d5-0d4b2e9ac9bb -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **You talk to a service, not a server you run.** Amazon runs DynamoDB and you send it requests; on your laptop a local stand-in plays its part ([[databases/engines/dynamodb/01-installing-dynamodb-local-and-connecting|lesson 01]]).
2. **Every item is found by its keys.** The partition key, and the optional sort key, are the fast way in; there is no other quick route ([[databases/engines/dynamodb/02-modelling-the-data-1|lesson 02]]).
3. **The table is designed from the questions.** You list every question Mama Put must answer first, then shape the keys so each one is a key lookup, because reading the whole table is slow and costly ([[databases/engines/dynamodb/02-modelling-the-data-1|lesson 02]] and [[databases/engines/dynamodb/04-querying-1|lesson 04]]).
4. **Other questions need extra indexes.** A secondary index is a second copy of the data, keyed a different way, for a question the main keys cannot answer ([[databases/engines/dynamodb/06-indexes-1|lesson 06]]).
5. **You pay for every read and write.** Capacity, set in advance or charged as you go, decides both the bill and when requests get slowed down ([[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]] and [[databases/engines/dynamodb/14-operating-it-1|lesson 14]]).

## What you'll learn in this subject
<!-- bite: ae6e2c90-c6ed-48d9-8992-c38605d6529a -->

By the end you will have built the Mama Put data layer as one DynamoDB table, growing from its first modelled items to a version used from a backend. The route is:

1. **Installing DynamoDB Local and Connecting** — running the local stand-in and pointing the AWS CLI at it for the first time.
2. **Modelling the Data** — one table, its partition and sort keys, and single-table design for Mama Put.
3. **Querying** — direct item reads and designed key lookups, and why reading everything is the expensive word.
4. **Indexes** — extra tables for other questions, sparse indexes and the query-first rule.
5. **Transactions and Concurrency** — guarded writes across items, and refusing a write whose conditions no longer hold.
6. **How It Stores Data** — partitions, item sizes and capacity, provisioned or on demand.
7. **Replication and Scaling** — automatic partitioning at service scale, change streams and worldwide copies.
8. **Backups and Recovery** — point-in-time recovery, on-demand backup and restore.
9. **Operating It** — throttling, capacity alarms and keeping cost under control.
10. **From a Backend** — the client shapes, writes that are safe to repeat, and following the change stream.

## Check your understanding
<!-- bite: cd6115eb-7e0b-433e-922f-38054e7408e5 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4a6e903f" -->
   A team already knows the exact questions its table must answer, and can name the keys for each one. Which engine in this group of subjects is designed around that deal?
   - [x] DynamoDB, where tables are designed around named keys and known queries
   - [ ] SQLite, a whole database in one file with no server
   - [ ] A relational engine queried freely in SQL, joining tables as needed

   <details><summary>Answer</summary>

   DynamoDB. Every table there is designed around named keys and the queries you must answer, and an unplanned question has no designed path.

   </details>

2. <!-- q: open id="7dc52705" -->
   In your own words, what is the difference between the databases subject and this DynamoDB subject, and what will you practise against?
   <details><summary>Answer</summary>

   Model answer: the databases subject is the theory true of every engine. This subject is what DynamoDB does with the key-value idea, rehearsed written-not-run against its laptop stand-in, claiming no live behaviour.

   </details>

3. <!-- q: gap id="6d3a5489" answers="API" -->
   DynamoDB is reached over an ___, instead of a SQL connection.
   <details><summary>Answer</summary>

   API. That API-only shape is why this subject rehearses against a local stand-in and designs keys before it writes anything.

   </details>

## Before moving on
<!-- bite: 42fef745-d94b-4958-822e-0c162851fe9d -->

DynamoDB is the managed key-value and document engine this subject uses to build Mama Put's data layer as one designed table, from a first local connection through modelling, querying, extra indexes, guarded writes, capacity, copies, recovery and operating it, to use from a backend.

Done when: you can summarise in your own words what DynamoDB is for, name the route from [[databases/engines/dynamodb/01-installing-dynamodb-local-and-connecting|lesson 01]] to [[databases/engines/dynamodb/16-from-a-backend-1|lesson 16]], and say what you will have built.

**Next:** [[databases/engines/dynamodb/01-installing-dynamodb-local-and-connecting|01 — Installing DynamoDB Local and Connecting]], where you run the local stand-in for the first time.

## Related
<!-- bite: 360a8fd4-3c5c-47a8-8e46-b6af95bf0789 -->

- [[databases/engines/index|database engines]]
- [[databases/engines/dynamodb/01-installing-dynamodb-local-and-connecting|01 — Installing DynamoDB Local and Connecting]]

## About this lesson
<!-- bite: 2ad461dc-bbef-4c89-b489-8d0a58d07c6d -->

**Level:** Beginner. **Covers:** what DynamoDB is, where it sits beside the databases core, and the route through this subject. Sources: this subject's index and lesson 01 of this subject.
