---
id: a7b85d9f-0a45-475f-9b7b-0996179e8640
---

# Introduction to MongoDB

**MongoDB is a document database: it stores records as JSON-like documents instead of rows in tables.**

## Before you start
<!-- bite: d794110d-abe7-4ef2-a637-1f1a8a34164c -->

Before [[databases/engines/mongodb/01-installing-mongodb-and-connecting|lesson 01]], you will need:

- a terminal you can type commands into;
- Docker (or Podman, written `podman` where Docker appears below), so MongoDB can run in a container instead of being installed as a system service;
- the theory counterpart first: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] explains why a database beats files. This subject teaches what MongoDB does with that idea, and links back instead of repeating it.

You do not need a programming language for [[databases/engines/mongodb/01-installing-mongodb-and-connecting|lesson 01]].

By the end of this lesson you can:

1. say what MongoDB is for, in your own words;
2. name the route through [[databases/engines/mongodb/01-installing-mongodb-and-connecting|lesson 01]] to [[databases/engines/mongodb/12-from-a-backend|lesson 12]];
3. say what you will have built by the end of the subject;
4. know what to have ready before [[databases/engines/mongodb/01-installing-mongodb-and-connecting|lesson 01]].

## What MongoDB is
<!-- bite: a89e2384-eb8e-44ba-a9d4-2dbfab1c0bee -->

The databases subject showed how any database works underneath. But what if your records don't fit neatly into rows and columns?

MongoDB exists for records that sit naturally as one self-contained document, read and written as a unit. In this vault every engine subject builds the same project, the data layer for Mama Put, a food-ordering business with a menu, customers, orders, payments and evening reports, so MongoDB's job here is to hold that business as documents whose names, prices and totals match the relational subject's seed throughout.

The [[databases/index|databases subject]] stays the theory that is true of every engine, and its document-model lesson owns the idea itself. This subject is narrower: it teaches what MongoDB specifically does with that idea. Reach for a document database such as MongoDB when the thing you read together also changes together, and when the shape of one record may vary from the next. Reach for a relational engine instead when the main work is asking questions that join many kinds of record, or when one fact must live in exactly one place, which is the shape the relational subjects assume.

## Think of it like this
<!-- bite: 1730afdb-fab1-449b-893e-1cf636c24584 -->

Picture a stack of order cards on the Mama Put counter. Each card is one order, complete in itself: the customer, the dishes, the extras tucked inside that card, and what was paid. Most cards look alike, but one order notes an allergy in a corner while another lists a second delivery address, and neither card needs a whole new form. Cards are gathered into piles by kind, so finding a customer's orders means going to that pile, not rebuilding the order from separate books.

**Where the analogy stops working:** paper cards cannot be searched, counted and grouped quickly across thousands of orders, and loose cards can be lost or copied badly. MongoDB keeps the document shape in software, with queries and indexes over those documents, and this subject teaches when to keep related facts inside one document and when to point to another.

## The key ideas, before you start
<!-- bite: 189b5dd2-ff82-41c9-a133-204bcdde0f23 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **A record is a document.** Each one is JSON-like, with fields that can hold lists and other documents, and documents of one kind sit together in a collection ([[databases/engines/mongodb/02-modelling-the-data|lesson 02]]).
2. **Embed what you read together, reference what you share.** An order can carry its items inside it, while the customer stays a separate document the order points to ([[databases/engines/mongodb/02-modelling-the-data|lesson 02]]).
3. **You find documents, then reshape them in stages.** A query picks the documents, and a pipeline of steps filters, groups and sorts them into a report ([[databases/engines/mongodb/03-querying-1|lesson 03]]).
4. **One document is always written whole.** A change to a single document never half-happens; writing across several documents needs a transaction, which costs more ([[databases/engines/mongodb/06-transactions-and-concurrency|lesson 06]]).
5. **Copies stay in step in a replica set.** Several servers hold the same data, one takes the writes, and another takes over if it fails ([[databases/engines/mongodb/08-replication-and-scaling-1|lesson 08]]).

## What you'll learn in this subject
<!-- bite: d3f52789-e8f9-43d0-a65b-82dbae714550 -->

By the end you will have built the Mama Put data layer as MongoDB documents, growing from dishes with embedded variants to a version used from application code. The route is:

1. **Installing MongoDB and Connecting** — running it on your laptop and talking to it for the first time.
2. **Modelling the Data** — documents and collections, and when to embed or reference.
3. **Querying** — finding documents, then reshaping and grouping them step by step.
4. **Indexes** — single-field, compound and array-covering indexes, and reading what the planner chose.
5. **Transactions and Concurrency** — writing across documents safely, and how much agreement to ask for.
6. **How It Stores Data** — the storage engine and its safety journal.
7. **Replication and Scaling** — keeping copies in step and spreading data across machines.
8. **Backups and Recovery** — taking clean copies and restoring them.
9. **Operating It** — watching, tuning and avoiding the mistakes that take it down.
10. **From a Backend** — using it from application code, with connection pooling and safe schema changes.

## Check your understanding
<!-- bite: c652876e-0ed3-413a-aefc-f9a5fc557b53 -->

Try each one before you open the answer.

1. <!-- q: mcq id="2e20a8bc" -->
   One order card holds the customer, the dishes and the extras for that single order, and the whole card is read together. Which kind of database fits that shape in this subject?
   - [x] A document database, storing JSON-like documents
   - [ ] A relational database, storing rows in tables
   - [ ] A search engine ranking text by relevance

   <details><summary>Answer</summary>

   A document database. MongoDB stores each record as a self-contained document, so the parts of one order travel together.

   </details>

2. <!-- q: open id="aca05e08" -->
   In your own words, what is the difference between the databases subject and this MongoDB subject?
   <details><summary>Answer</summary>

   Model answer: the databases subject is the theory that is true of every engine, and its model lessons own the document idea. This subject is what MongoDB specifically does with that idea, lesson by lesson, on the Mama Put project.

   </details>

3. <!-- q: gap id="d3f9e36e" answers="documents" -->
   MongoDB stores records as JSON-like ___, instead of rows in tables.
   <details><summary>Answer</summary>

   Documents. That document shape, rather than rows across tables, is what makes MongoDB a document database.

   </details>

## Before moving on
<!-- bite: bd505347-54b3-4543-954f-9d3effb66ae0 -->

MongoDB is the document engine this subject uses to build Mama Put's data layer as documents, from a first connection through modelling, querying, indexes, safe writing, storage, copies, recovery and operating it, to use from a backend.

Done when: you can summarise in your own words what MongoDB is for, name the route from [[databases/engines/mongodb/01-installing-mongodb-and-connecting|lesson 01]] to [[databases/engines/mongodb/12-from-a-backend|lesson 12]], and say what you will have built.

**Next:** [[databases/engines/mongodb/01-installing-mongodb-and-connecting|01 — Installing MongoDB and Connecting]], where you start it on your laptop for the first time.

## Related
<!-- bite: 718b7757-182e-4b5f-8811-a73ca46aa3ac -->

- [[databases/engines/index|database engines]]
- [[databases/engines/mongodb/01-installing-mongodb-and-connecting|01 — Installing MongoDB and Connecting]]

## About this lesson
<!-- bite: 1e789196-52ac-44f8-a96a-5e8c3234a9cb -->

**Level:** Beginner. **Covers:** what MongoDB is, where it sits beside the databases core, and the route through this subject. Sources: this subject's index and lesson 01 of this subject.
