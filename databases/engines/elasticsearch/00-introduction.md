---
id: 6ec09060-945b-4b42-9974-ef50f715ea30
---

# Introduction to Elasticsearch

**Elasticsearch is a distributed search and analytics engine (built on Lucene) that stores JSON documents in inverted indexes, so text questions are answered by relevance ranking instead of table scans.**

## Before you start
<!-- bite: 631f048b-cec4-4c93-adbb-d7e840e62bff -->

Before lesson 01, you will need:

- a terminal you can type commands into, with Docker and curl available;
- the theory counterparts first: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] explains why a database beats files and names Elasticsearch as the relevance-ranking answer, and [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]] owns document and search models as ideas. This subject teaches what Elasticsearch does with those ideas, and links back instead of repeating them.

You do not need a programming language for lesson 01.

By the end of this lesson you can:

1. say what Elasticsearch is for, in your own words;
2. name the route through lessons 01 to 16;
3. say what you will have built by the end of the subject;
4. know what to have ready before lesson 01.

## What Elasticsearch is
<!-- bite: c58df166-1776-42a7-a3e9-8120f5b2c47c -->

This subject is the Elasticsearch side of the databases subject: what this search engine does beside a main database, and how its copies are modelled, queried, kept in step and run.

Elasticsearch exists to answer text questions by relevance ranking rather than by scanning rows one by one. In this vault every engine subject builds the same project, the data layer for Mama Put, a food-ordering business with a menu, customers, orders, payments and evening reports, so Elasticsearch's job here is the searchable copy: a dish index first, then customer search, with everything held here a rebuildable copy of a PostgreSQL row.

The [[databases/index|databases subject]] stays the theory that is true of every engine, and its model lessons own the document and search ideas. This subject is narrower: it teaches what Elasticsearch specifically does with those ideas. Reach for a search engine when the question is "find the text most like this, best matches first" and a rebuilt copy is acceptable. Reach for a relational engine instead as the home of the records themselves, where orders and payments must agree, which is why PostgreSQL stays the system of record throughout this subject. This subject is written-not-run, so it claims no live server behaviour; its replies are modelled shapes to verify when you run them.

## Think of it like this
<!-- bite: 334ba4b8-3fc1-4a97-ac61-637488d314aa -->

Picture the index at the back of a fat cookbook. The recipes themselves sit in page order, but at the back every ingredient and keyword lists the pages where it appears, so finding everything with jollof or chicken takes seconds. The index cards are even sorted into likely usefulness, so the best matches are promised first instead of every page being read in order.

**Where the analogy stops working:** a printed index never changes, while menus change daily and must be re-indexed, kept in step with the kitchen's real order book, and copied across machines. Here PostgreSQL stays that order book, and Elasticsearch is a rebuildable search copy beside it — a habit this subject teaches from the first index to keeping the copy in sync.

## The key ideas, before you start
<!-- bite: d672d06c-f747-494c-8717-6d5de390711e -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **It holds a search copy, not the main records.** Mama Put's orders stay in PostgreSQL; Elasticsearch keeps a copy built for searching, and can be rebuilt from it (lessons 02, 12 and 15).
2. **An inverted index maps words to documents.** Like the index at the back of a book, it lists each word and where it appears, after text is split into words and lowercased so "Jollof Rice" matches "jollof" (lesson 06).
3. **Results come ranked by relevance.** A text search does not just say yes or no; it puts the best match first (lesson 04).
4. **New documents show up after a short pause.** A document becomes searchable at the next refresh, usually within a second, which is why it is called near real time (lessons 08 and 10).
5. **An index is split into shards, each with copies.** Shards spread the data across machines, and copies keep it searchable when one machine fails (lesson 11).

## What you'll learn in this subject
<!-- bite: f0170616-97e4-4481-8e83-c555b60723d8 -->

By the end you will have built Mama Put's searchable copy beside PostgreSQL, growing from its first dish index to a version kept in step from a backend. The route is:

1. **Installing Elasticsearch and Connecting** — running a single node on your laptop and talking to it for the first time.
2. **Modelling the Data** — indexes, documents and mappings; Mama Put as searchable documents beside PostgreSQL.
3. **Querying** — text and exact questions, combined conditions, sorting and trimming the reply.
4. **Indexes** — the inverted index, analysers and keyword sub-fields behind the searching.
5. **Transactions and Concurrency** — near-real-time visibility, guarded updates, and the transactions it does not offer.
6. **How It Stores Data** — segments, the transaction log, refresh and merges.
7. **Replication and Scaling** — shards, copies and the roles of each node.
8. **Backups and Recovery** — snapshots, restore, and rebuilding the whole index from PostgreSQL.
9. **Operating It** — cluster health, shard placement and slow-question discipline.
10. **From a Backend** — keeping the search copy in sync, and querying it from application code.

## Check your understanding
<!-- bite: da32e0bb-aef0-4cbb-aebe-3a30d8a75220 -->

Try each one before you open the answer.

1. <!-- q: mcq id="145923c1" -->
   A customer types a few words and wants the best-matching dishes first, not rows read one by one in table order. Which engine in this group answers that shape of question?
   - [ ] Elasticsearch, which ranks text matches by relevance
   - [ ] SQLite, a whole database in one file with no server
   - [ ] Cassandra, a wide-column database with no single leader

   <details><summary>Answer</summary>

   Elasticsearch. It stores documents in inverted indexes so text questions are answered by relevance ranking instead of table scans.

   </details>

2. <!-- q: open id="655865c8" -->
   In your own words, why does PostgreSQL stay the system of record in this subject while Elasticsearch holds a copy?
   <details><summary>Answer</summary>

   Model answer: Elasticsearch here is a search copy beside PostgreSQL, built for relevance-ranked text questions. Everything written to it is a rebuildable copy of a PostgreSQL row, so the relational database remains the agreed home of Mama Put's records.

   </details>

3. <!-- q: gap id="f18cf89d" answers="relevance" -->
   Elasticsearch answers text questions by ___ ranking, instead of scanning rows one by one.
   <details><summary>Answer</summary>

   Relevance. Best matches first is the promise that separates a search engine from a table scan.

   </details>

## Before moving on
<!-- bite: 46888fcc-9478-4023-bcb1-cf8324b1a9ac -->

Elasticsearch is the search engine this subject builds as a rebuildable copy beside Mama Put's PostgreSQL records, from a first connection through modelling, querying, the inverted index, guarded updates, storage, copies, recovery and operating it, to keeping the copy in sync from a backend.

Done when: you can summarise in your own words what Elasticsearch is for, name the route from lesson 01 to lesson 15, and say what you will have built.

**Next:** [[databases/engines/elasticsearch/01-installing-elasticsearch-and-connecting|01 — Installing Elasticsearch and Connecting]], where you run a single node on your laptop for the first time.

## Related
<!-- bite: 83e4f3a5-270a-4f8e-94f7-7c2f986022b2 -->

- [[databases/engines/index|database engines]]
- [[databases/engines/elasticsearch/01-installing-elasticsearch-and-connecting|01 — Installing Elasticsearch and Connecting]]

## About this lesson
<!-- bite: f9d636b9-84fe-4085-82be-bda5a788b60c -->

**Level:** Beginner. **Covers:** what Elasticsearch is, where it sits beside the databases core, and the route through this subject. Sources: this subject's index and lesson 01 of this subject.
