---
id: 5b10bb86-ccf5-461e-aab0-5c78345cd833
---

# B-Trees and Indexes 1: Why a B-Tree

**An index is an extra structure a database keeps so it can find rows quickly without reading the whole table, and a B-tree is the shape most indexes use.**

## Before you start
<!-- bite: b5ac8279-6feb-49dc-8cbe-0cec3667dcc9 -->

You can already:

- Explain that a database stores rows in fixed-size pages (8 KB in PostgreSQL) and reads whole pages at a time → [[databases/09-storage-and-page-layout-1|storage and page layout]].
- Write a `SELECT … WHERE … ORDER BY` query and read its result.
- Explain binary search on a sorted list, and why it takes about log₂ n steps → [[dsa/02-data-structures/01-arrays|arrays]].
- Run Python with `uv`, and have PostgreSQL 16 or later installed locally (`initdb` and `pg_ctl` on your `PATH`); the lab creates and deletes its own throwaway database.

After this lesson you will be able to:

1. Work out how many levels a B+ tree needs for a table, and how many page reads a lookup and a range scan cost.
2. Say which queries a composite index can serve, using the leftmost-prefix rule, and design one for a query.
3. Read `EXPLAIN (ANALYZE, BUFFERS)` well enough to tell an index scan, an index-only scan, a bitmap scan and a sequential scan apart, and to see the pages each read.
4. Explain four reasons the planner won't use an index you made, and what each index costs on every write.

**Study route:** sections 1–4 build the structure. Stop at the predictions in sections 3, 6 and 8 and try them before reading on. Section 10 is the lab. Next week's lesson builds on the plans you learn to read here.

## What a B-tree index is
<!-- bite: 328e6674-275d-499f-92bf-bf1e2fcb7e7c -->

You have a million orders and need order 424242 — how does a database find it without reading all of them? An index works like the index at the back of a textbook, which tells you the page number so you do not read every page. Every time an app finds your account from your email in a split second, an index is doing the work.

## Think of it like this
<!-- bite: cf3263c7-e5fd-4a5f-a7ec-0d71bfbb3612 -->

A school's lost-property office has thousands of items in boxes. To find one, you'd have to open every box. So the office keeps a ring binder at the front: the first page says "A–F: shelf 1, G–M: shelf 2…", each shelf has its own card saying which box holds which names, and each box is sorted. You turn one page, read one card, open one box. Because each page of the binder points to hundreds of places, three steps are enough for a huge office.

**Where the analogy stops working.** The binder never changes in the analogy. A database index has to be updated every time anything is added, changed or removed, and each update costs work and disk writes. An office with ten binders, sorted ten different ways, spends its whole day updating binders. That cost is the second half of this lesson.

## 1. Why this exists
<!-- bite: 706600d4-ce2b-4470-9e8c-2ce5b41ca975 -->

The shop has a million orders. "Show order 424242" without an index means reading the whole table, all 10,310 pages, to find one row. With an index, PostgreSQL reads four pages. "Show customer 42's orders since June" can be answered with a handful of pages or with all ten thousand, depending on which index exists and in what column order. And every index added to make reads fast makes every insert, update and delete slower. Indexes are the biggest performance lever in a database, and the easiest to pull the wrong way.

## Terms used in this lesson
<!-- bite: ccd95dd0-416c-410e-bddc-f41f8d9f6c1c -->

1. **Index**: This is a separate data structure that keeps some of a table's columns in sorted order, with a pointer to each row, so rows can be found without reading the whole table.
2. **Page**: This is the fixed-size block, 8 KB in PostgreSQL, in which a database stores and reads data. A page read is the unit of cost.
3. **B+ tree**: This is the tree that almost every database index uses. Internal nodes hold only keys for routing; all the keys and row pointers are in the leaves, and the leaves are linked in order.

## Terms for the parts of the tree
<!-- bite: 4079fb93-4ba1-4f42-85cb-17ce543547d4 -->

4. **Fanout**: This is how many children one internal node points to. With 8 KB pages and small keys, it's in the hundreds.
5. **Split**: This is what happens when a node is full and a key must be added: it divides in two and passes a key up to its parent.
6. **Clustered index**: This is an index whose leaves are the table rows themselves, so the table is stored in index order. MySQL's InnoDB stores every table this way, by primary key.
7. **Secondary index**: This is any other index. Its leaves hold the indexed columns and a pointer to the row.

## More terms used in this lesson
<!-- bite: 6195997b-2a0f-4904-b083-8e80ae204676 -->

8. **Heap**: In PostgreSQL, this is the table itself: rows stored in pages in no particular order. Indexes point into it.
9. **Index-only scan**: This is answering a query from the index alone, without reading the table, because every column it needs is in the index.
10. **Composite index**: This is an index on several columns, sorted by the first, then by the second within each value of the first, and so on.
11. **Selectivity**: This is the share of rows a condition matches. A condition matching 1% of rows is very selective; one matching 99% isn't.
12. **Sequential scan**: This is reading every page of a table in order. For a large share of rows, it beats an index.
13. **Planner**: This is also called the **optimiser**. It's the part of the database that chooses how to run a query, estimating the cost of each possible plan.
14. **WAL (write-ahead log)**: The letters stand for those words. It's the log every change is written to before the data pages, so changes survive a crash. More indexes means more of it per write.

## 2. Why not a binary tree
<!-- bite: d17a5e5e-c948-4824-996c-88393a711a6d -->

**A balanced binary search tree has $O(\log_2 n)$ lookup, which is optimal in comparisons.** It's also the wrong structure for disk.

**At 100 million rows, $\lceil\log_2(10^8)\rceil = 27$ levels.** Each level is a pointer to a different place in memory or on disk, and **each is a potential page read.** 27 random reads per lookup is unusable.

## Fanout arithmetic: why the levels collapse
<!-- bite: 8e2bcac9-4db8-4477-a5ec-6e4db368b2b7 -->

In words: a B+ tree makes each node a whole page, holding hundreds of keys, so each level divides the search by hundreds instead of by two. The number of levels is the logarithm of the number of leaf pages, to the base of the fanout, plus one for the leaves. With a fanout of about 400 (an 8 KB page of small keys):

$$\log_{400}(10^8) \approx 3.07$$

![Levels needed to find one row among 100,000,000 rows: a balanced binary tree needs 27 levels, while a B+ tree with fanout about 400 needs 4 levels.](../images/db2-04-fanout-levels.svg)

## What the logarithm buys
<!-- bite: b3e87358-4035-44ac-973f-d39d46afcefc -->

so a 100-million-row index needs **four levels**, and a million-row index **three**. The lab's `levels` function gives exactly those, and PostgreSQL agrees: the million-row primary key's root is at level 2 (levels 2, 1 and 0), and a lookup reads **four pages**, three index pages and the one table page holding the row.

## Four page reads instead of twenty-seven
<!-- bite: 7d8850fc-7a6a-4d36-948e-337b6ceeb99c -->

> **Four page reads instead of twenty-seven.** And the top two levels are almost always in memory, **so a lookup in a 100-million-row table is typically one or two physical reads.**
>
> **This is the same argument as [[computer-architecture/09-the-memory-hierarchy|cache lines]]:** you pay per *block fetched*, not per comparison, so make each block do as much work as possible. **A binary tree does one comparison per fetch; a B+ tree does hundreds.**

## Worked example 1: levels for ten million rows
<!-- bite: e470e8a0-a96b-4b55-ba62-5f88afab243c -->

**Formula.** Leaves $= \lceil \text{rows} / \text{keys per leaf} \rceil$. Levels $= 1 + \lceil \log_{\text{fanout}}(\text{leaves}) \rceil$, the extra level being the leaves themselves. A binary tree needs $\lceil \log_2(\text{rows}) \rceil$ levels.

**Knowns:** 10,000,000 rows, 250 keys per leaf and a fanout of 200 (teaching numbers in the shape the lab measures).

**Want:** leaves, B+ tree levels and binary levels $= ?$

## Worked example 1 continued: levels for ten million rows
<!-- bite: a7deb3aa-6ea3-4b88-a9fc-ec9e256af069 -->

**Put in the values:** leaves $= \lceil 10000000 / 250 \rceil = \mathbf{40000}$. One internal level points at 200 leaves and two levels point at $200^2 = 40000$ leaves, so $\log_{200}(40000) = 2$ and levels $= 2 + 1 = \mathbf{3}$. A binary tree needs $\lceil \log_2(10000000) \rceil = \mathbf{24}$ levels, because $2^{23} = 8388608$ is still too few and $2^{24} = 16777216$ is enough. Each level is a page read, so the lookup reads 3 index pages instead of 24 node visits.

![Levels needed for 10,000,000 rows: a balanced binary tree needs 24 levels, while a B+ tree with fanout 200 needs 3 levels.](../images/db2-04-levels-fresh.svg)

## Check your understanding
<!-- bite: e19b694e-c2de-40a0-a408-dcfe1c20dd96 -->

Attempt these without the note, then compare your reasoning with the answers.

1. <!-- q: exact id="17e9338d" answer="3" -->
   Each B+ tree page holds about 300 keys. How many levels does the tree need to index 5 million rows?

   <details><summary>Answer</summary>

   3. Two levels reach 300² = 90,000 rows, which is too few; three reach 300³ = 27,000,000, which is enough. In logs: $\log_{300}(5 \times 10^6) \approx 2.70$, rounded up to 3. A balanced binary tree divides by only 2 per level, so it would need $\log_2(5 \times 10^6) \approx 22.3$, rounded up to 23 levels, and each level can be a separate page read.

   </details>

## Check your understanding: worked problems
<!-- bite: a9a6da59-bd86-4a11-97bf-3cbc878b987f -->

Work each one out on paper first, then open the answer. Fresh sizes, same methods as the worked examples.

1. <!-- q: exact id="eaa2b2aa" answer="3" -->
   Each leaf holds about 200 keys and the fanout is about 250. How many levels does a B+ tree need for 5,000,000 rows?

   <details><summary>Answer</summary>

   3. Leaves $= \lceil 5000000 / 200 \rceil = 25000$. One level reaches 250 leaves and two reach $250^2 = 62500$, which covers 25,000 leaves, so levels $= 2 + 1 = \mathbf{3}$ — worked example 1 with fresh sizes.

   </details>

## Before moving on
<!-- bite: 0b86eada-1bf4-410a-ba6d-7808ce252608 -->

You can work out a B+ tree's height from its fanout and count a lookup's page reads. **Next:** [[databases/13-b-trees-and-indexes-2/index|13 — B-Trees and Indexes 2: Structure, Clustered and Composite Indexes]], which builds the tree, splits it as it grows, and designs composite indexes.

## Related
<!-- bite: 9742f0bf-495f-47ea-80b5-67b330f59b23 -->

- Previous: [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]] — the pages this tree is built from.
- [[databases/15-lsm-trees-1|LSM trees]]: the write-optimised alternative
- [[databases/20-join-algorithms-and-the-optimiser-1/index|Join algorithms and the optimiser]]: how the planner decides to use these
- [[databases/database-design-reference|Database design reference]]: §11, index design strategy
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: a78d2719-71bb-44fd-8a86-805f48412772 -->

**Level:** Intermediate → Advanced. **Covers:** Why an index beats scanning, why a binary tree won't do, and how fanout keeps the tree only a few levels deep.
