# Elasticsearch

## What Elasticsearch is

**Elasticsearch is a search engine for your own data: you type a few words, and it brings back the best matches first.**

Think of the search box in a shopping app. You type "fried rice", maybe with a capital letter in the wrong place, and the right dish still comes up at the top. This subject teaches you how to build that, starting from nothing.

You don't need to know Elasticsearch, or any search engine. Each lesson starts in simple words, gives you the standard definition, then explains every hard word in it.

## The project

You'll build the search for **Mama Put**, a small food business. She keeps her menu, customers and orders in [[databases/engines/postgresql/index|PostgreSQL]]. That's the real record. Elasticsearch holds a copy of the dishes, made for searching, and you can always make that copy again.

By the end, you'll have a search program that finds dishes, survives a crash, and repairs its own mistakes.

## The lessons

- [[databases/engines/elasticsearch/00-introduction|00 — Introduction to Elasticsearch]]: what it is, in simple words, and the big definition explained.
1. [[databases/engines/elasticsearch/01-installing-elasticsearch-and-connecting|01 — Installing Elasticsearch and Connecting]]: start it on your laptop, ask if it is well, and save your first dish.
2. [[databases/engines/elasticsearch/02-modelling-the-data-1|02 — Modelling the Data 1: Mappings, Text and Keyword]]: tell it what each field is, and learn the two ways to keep words.
3. [[databases/engines/elasticsearch/03-modelling-the-data-2|03 — Modelling the Data 2: Mappings, Text and Keyword, Worked]]: put in six dishes and five customers, then delete everything and bring it back.
4. [[databases/engines/elasticsearch/04-querying-1|04 — Querying 1: Match, Term, Bool and Aggregations]]: search, filter, sort and count.
5. [[databases/engines/elasticsearch/05-querying-2|05 — Querying 2: Match, Term, Bool and Aggregations, Worked]]: write each kind of search yourself, and see why one dish comes first.
6. [[databases/engines/elasticsearch/06-indexes-1|06 — Indexes 1: Postings, Analysers and Paging]]: how it finds a word so quickly.
7. [[databases/engines/elasticsearch/07-indexes-2|07 — Indexes 2: Postings, Analysers and Paging, Worked]]: look inside with `_analyze`, and build an index with a pen.
8. [[databases/engines/elasticsearch/08-transactions-and-concurrency-1|08 — Transactions and Concurrency 1: Refresh, Versions and Bulk]]: what goes wrong when two people save at once, and how to stop it.
9. [[databases/engines/elasticsearch/09-transactions-and-concurrency-2|09 — Transactions and Concurrency 2: Refresh, Versions and Bulk, Worked]]: cause those problems yourself, then fix them.
10. [[databases/engines/elasticsearch/10-how-it-stores-data|10 — How It Stores Data]]: what happens to a dish after you save it, and why a crash does not lose it.
11. [[databases/engines/elasticsearch/11-replication-and-scaling|11 — Replication and Scaling]]: pieces for size, copies for safety.
12. [[databases/engines/elasticsearch/12-backups-and-recovery|12 — Backups and Recovery]]: lose the index on purpose, and bring it back in two ways.
13. [[databases/engines/elasticsearch/13-operating-it-1|13 — Operating It 1: Health, Allocation, Slow Log and ILM]]: the warning lights, and what each one means.
14. [[databases/engines/elasticsearch/14-operating-it-2|14 — Operating It 2: Health, Allocation, Slow Log and ILM, Worked]]: turn the warning lights on, find the reason, and turn them off.
15. [[databases/engines/elasticsearch/15-from-a-backend-1|15 — From a Backend 1: Dual Write, CDC and Reconciling]]: how a program keeps the search copy up to date.
16. [[databases/engines/elasticsearch/16-from-a-backend-2|16 — From a Backend 2: Dual Write, CDC and Reconciling, Worked]]: write that program, crash it, and watch it repair itself.

## About this subject

**Level:** Beginner, 16 lessons after the introduction. It helps to know what a database is, from the [[databases/index|databases subject]]. The commands haven't been run on a live server yet. Part of [[databases/engines/index|database engines]].
