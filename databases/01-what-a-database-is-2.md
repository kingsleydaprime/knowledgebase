---
id: 389954a8-a837-45e6-b073-5502f9e3cf78
---

# What a Database Is 2: ACID, and OLTP against OLAP

**ACID is the four promises a database makes about every change; OLTP and OLAP are the two kinds of work it serves: many small transactions, and large reports.**

## Before you start
<!-- bite: 8ac9e171-09ba-473f-bad7-6ecae1a5c376 -->

You should have read [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]], which covered why not just use files: the six problems a database solves for you. This lesson carries straight on from it.

## What ACID, OLTP and OLAP are
<!-- bite: c9a4257f-d824-403a-92e6-0325ab3f4133 -->

What a Database Is 1 showed the problems files leave you to solve. What exactly does a database promise in return, and why do reports need a different kind of storage?

## ACID
<!-- bite: c2807437-e92c-4554-b68b-5ae4687176e5 -->

**The transactional guarantees**, and they're more slippery than the acronym suggests.

**Atomicity** — all of a transaction happens, or none. **Implemented by the write-ahead log**: undo what a failed transaction did.

## Consistency: valid before, valid after
<!-- bite: 3bb7fa6a-507d-4aef-9387-4f42ccfc9d16 -->

The second promise is about your rules, and it is the odd one out: keep reading, the next bite (already in the original) explains why.

**Consistency** — the database moves from one valid state to another, where "valid" means your constraints hold.

> **The C is the odd one out.** Atomicity, isolation and durability are properties the *database* provides. **Consistency is a property of your application's rules** — the database just enforces the constraints you declared. Several database researchers have observed that C is in the acronym mostly because ACID is pronounceable.

## Isolation: neighbours do not interfere
<!-- bite: e2ae2ca1-8b83-412a-8ba7-818e959fe9ce -->

The third promise says two transactions running at the same time should not see each other half-done. It comes in grades, which is why it gets the most room in [[databases/23-transactions-and-acid-1/index|lesson 23]].

**Isolation** — concurrent transactions don't interfere. **The one with degrees**, and the one people misunderstand. → [[databases/26-mvcc-and-concurrency-control-1/index|MVCC]]

## Durability: committed means it stays committed
<!-- bite: 954e46a5-dc63-4715-be4d-c8953ebad733 -->

The fourth promise is the everyday one: once the database says "saved", a crash a second later must not quietly un-save it. [[databases/29-durability-and-recovery-1|Lesson 29]] shows the log that makes this true.

**Durability** — once committed, it survives a crash. **Implemented by fsync on the log.**

## The honest caveats, in plain words
<!-- bite: 4fcd1485-9ffc-40e3-97a3-ac5473dc2b39 -->

Three warnings belong with the acronym, because each promise is weaker in practice than the slogan. They are spelled out in the paragraphs that follow.

**The honest caveats:**

**Isolation is almost never full.** Most databases default to Read Committed or Snapshot Isolation, **not** Serializable. **You are probably running with anomalies your code doesn't handle.** → [[databases/23-transactions-and-acid-1/index|Isolation levels]]

**Durability depends on fsync actually working.** Disks lie about flushing, filesystems buffer, and virtualised storage adds layers. **"Committed" is only as strong as your weakest layer.**

**ACID is per-node.** Across machines it becomes a much harder problem. → [[architecture/04-distributed-systems/10-distributed-transactions|Distributed Transactions]]

## Worked example 3: a transfer interrupted by a crash
<!-- bite: 67001e33-b23b-4af1-a477-d355004b20f5 -->

**Formula.** Total money kept must be the same before and after, crash or no crash.

**Knowns:** account A holds 500, account B holds 300, and a transfer of 200 moves money from A to B. Total before $= 500 + 300 = 800$.

**Want:** the total after a crash at each point $= ?$

## Worked example 3 continued: a transfer interrupted by a crash
<!-- bite: 340cb246-9f15-45ea-826c-7f747738def8 -->

**Put in the values:** crash after the debit only and the accounts are 300 and 300, total **600** — 200 destroyed. Crash after the credit only: 500 and 500, total **1,000** — 200 created from nothing. Only doing both writes or neither keeps the total at **800**. That all-or-nothing is atomicity, the first ACID promise, and it is why a transfer is a transaction and not two independent saves.

![A table of a 200 transfer between account A holding 500 and account B holding 300: before the transfer the total is 800, after a debit-only crash it is 600, after a credit-only crash it is 1,000, and after both writes it is 800 again.](images/db-00-transfer.svg)

## OLTP vs OLAP
<!-- bite: f62f939d-a9c5-48eb-abcc-95cbab0fbbe0 -->

**The split that explains most of the database landscape**, and getting it wrong is the commonest architectural mistake in this area.

| | **OLTP** | **OLAP** |
|---|---|---|
| Workload | many small reads/writes | few huge scans |
| Query | "get order 12345" | "revenue by region by month" |
| Rows touched | one to a few | millions |
| Columns touched | **all of them** | **three of forty** |
| Latency target | milliseconds | seconds to minutes |
| Storage | **row-oriented** | **column-oriented** |
| Examples | Postgres, MySQL | ClickHouse, BigQuery, Snowflake, DuckDB |

## Why the storage layout follows the job
<!-- bite: 16b6a893-17d4-4558-b072-e33ba1c1475d -->

One lookup touches a whole row; one report touches three columns of two hundred million rows. The layout that serves the first wastes work on the second, and the reverse is also true.

> **The storage layout follows directly from the access pattern.** OLTP reads whole rows, so store rows together. OLAP reads three columns of forty, so **store columns together** — you read only what you need, and identical values compress enormously. **A column store can be 10–100× faster on analytical queries and terrible at fetching one row.** → [[databases/09-storage-and-page-layout-1|Row vs Column Storage]]

## The practical failure: reports on the shop database
<!-- bite: f4a44b60-75df-4319-9552-4b173257f330 -->

Running the report on the live shop database is the mistake this split exists to prevent. Two standard escapes follow in the original text.

**The practical failure:** running analytics on your production OLTP database. A single `GROUP BY` over a year of orders scans millions of rows, evicts the buffer pool, and **your transactional latency collapses while it runs.**

**The standard answer:** a read replica for reporting, or an ETL/CDC pipeline into a warehouse. **HTAP** systems claim to do both; treat the claim sceptically.

## Worked example 4: reading three columns out of forty
<!-- bite: e44ee283-6cde-41e2-b4c2-139f3c4f9e37 -->

**Formula.** Values read by a row store $= \text{rows} \times \text{all columns}$; by a column store $= \text{rows} \times \text{columns needed}$.

**Knowns:** a sales table with 200,000,000 rows and 40 columns. The report needs 3 columns.

**Want:** values read each way $= ?$

## Worked example 4 continued: reading three columns out of forty
<!-- bite: 3be31aa1-3657-4471-9d81-3c685ae49039 -->

**Put in the values:** row store $200{,}000{,}000 \times 40 = \mathbf{8{,}000{,}000{,}000}$ values. Column store $200{,}000{,}000 \times 3 = \mathbf{600{,}000{,}000}$ values. The column store reads **13.3 times fewer values** (40/3), before counting the better compression identical values get side by side. For one order lookup the sums flip: the row store reads 1 row, all 40 columns included, which is exactly what a checkout page asked for.

![A bar chart of values read for a revenue report over 200 million rows: a row store reading all 40 columns reads 8,000,000,000 values, while a column store reading only the 3 needed columns reads 600,000,000 values.](images/db-00-columns-read.svg)

## Check your understanding
<!-- bite: 40f2d3a8-50e1-41ef-b38f-904ee8a4dad1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="318b8c58" -->
   Which ACID property is really about your application's own rules, with the database only enforcing the constraints you declare?

   - [ ] Atomicity
   - [x] Consistency
   - [ ] Isolation
   - [ ] Durability

   <details><summary>Answer</summary>

   Consistency. Atomicity, isolation and durability are things the database provides. "Valid state" means your constraints hold, and only you decide what those are.

   </details>

2. <!-- q: mcq id="e48c1c3b" -->
   A dashboard query computes revenue by region by month, reading three columns out of forty across 200 million rows. Which kind of storage suits it?

   - [ ] Row-oriented, like a normal Postgres table
   - [x] Column-oriented, like ClickHouse or DuckDB
   - [ ] A key-value store
   - [ ] A graph database

   <details><summary>Answer</summary>

   Column storage. This is OLAP: a few huge scans touching a few columns. Storing columns together means reading only the three you need, and similar values compress well. Row storage suits OLTP, which fetches whole rows one at a time.

   </details>

3. <!-- q: open id="293590e4" -->
   Someone runs a `GROUP BY` over a year of orders on the production database at lunchtime, and checkout gets slow for everyone. Why, and what is the usual fix?

   <details><summary>Answer</summary>

   The analytical query scans millions of rows, pushes the hot pages out of the buffer pool and competes for disk and CPU, so the small transactional queries get slow. Run reports on a read replica, or copy the data into a warehouse with ETL or change data capture.

   </details>

## Check your understanding: worked problems
<!-- bite: 87067076-d85d-4b6b-8a25-f886abb5b0e5 -->

Work each one out on paper first, then open the answer. All four use fresh numbers; the method is the same as the worked examples.

1. <!-- q: exact id="8e5d6a9a" answer="480000000" accept="480,000,000" -->
   A column store holds a table of 120,000,000 rows and 30 columns. A report reads 4 columns. How many values does it read?

   <details><summary>Answer</summary>

   480,000,000. Values read $= 120{,}000{,}000 \times 4$. A row store would read $120{,}000{,}000 \times 30$ — seven and a half times more (30/4).

   </details>

2. <!-- q: mcq id="560fc665" -->
   A transfer of 750 takes money out of account A and crashes before account B is credited. What happened to the total money in the two accounts?

   - [ ] Nothing; both writes always land together in files
   - [x] It fell by 750, because the debit landed and the credit never did
   - [ ] It rose by 750, because the credit landed first
   - [ ] The file refuses to open again

   <details><summary>Answer</summary>

   It fell by 750. Two independent saves can be torn apart by a crash, which is exactly the debit-only row of worked example 3. A transaction makes the pair all-or-nothing, keeping the total unchanged.

   </details>

## Before moving on
<!-- bite: 6abc5244-e6f6-4158-94ed-7abd209d018c -->

You can say the four ACID promises in plain words and tell an OLTP job from an OLAP job. **Next:** [[databases/02-what-a-database-is-3|02 — What a Database Is 3: The Kinds of Database]], which maps the kinds of database and shows why a new project usually starts relational.

## Related
<!-- bite: fe3305be-ebf2-4eec-b932-ffdfb391db73 -->

- Previous: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] — why not just use files: the six problems a database solves for you.

- [[databases/06-the-relational-model-1|The Relational Model]] — the theory under SQL
- [[databases/09-storage-and-page-layout-1|Storage and Page Layout]] — where the bytes go
- [[databases/sql-reference|SQL Reference]] — the syntax layer
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: 29a6b14d-2a6a-4800-8fa6-da777f745356 -->

**Level:** Beginner → Intermediate. **Covers:** The four ACID promises in plain words, and why shop work and reports want different storage.
