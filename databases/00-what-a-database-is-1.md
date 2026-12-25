---
id: 87dcca81-73e7-4d95-82ed-7518381ee6c8
---

# What a Database Is 1: Why Not Just Files

**A database is a program that stores information and lets you find it, change it and keep it safe, even when many people use it at once.**

## Before you start
<!-- bite: b8e0a2fb-79fa-4ef3-9c3a-2a61a9765209 -->

You need nothing for this lesson. If you have ever saved a text file, a spreadsheet or a notes app, you already know every idea here in everyday form.

After this lesson you will be able to:

1. name the six problems files give you, and what a database does instead;
2. say what the four ACID promises mean in plain words;
3. tell an OLTP job (one small order) from an OLAP job (a huge report) and say which storage each wants;
4. pick a sensible first database for a new project, and say when you would add another.

## What a database is
<!-- bite: 41bae86c-49c7-4fec-a962-6cc80887ba59 -->

You keep lists in files — so why do files fall apart when two people, a crash and a search arrive together? Your bank balance, your WhatsApp messages and the menu of an online food shop all sit in a database. You don't need to know anything about databases or SQL yet.

![Files give you six recurring problems, and a database is the bundle of answers: locking and transactions for rival writers, a write-ahead log for power cuts, indexes for finding rows, pages and a buffer pool for data bigger than memory, atomicity for transfers, and declared constraints for the rules.](images/db-00-files-vs-database.svg)

## Think of it like this
<!-- bite: c59c36b1-c48e-4283-a3c2-7f4c5d18ae2a -->

Imagine the busiest desk in a market office. Traders shout orders at the clerk all day, the phone rings, and twice the power has flickered. A good clerk does not keep one notebook that everyone scribbles in: she keeps one orderly ledger, writes each confirmed order down in full before she says yes, can find any trader's page in seconds, and never leaves a transfer half-written because the lights went out. That clerk, with a perfect memory and no lunch breaks, is roughly what a database is.

**Where the analogy stops working.** A clerk can only serve one queue nicely, and a real database also has to be fast on a computer's disk, safe when the whole machine dies, and right when thousands of clerks (programs) work at once. Those extra hard parts are the rest of this course.

## Terms used in this lesson
<!-- bite: cb6774e0-3c53-4ae9-ab24-e39da06b61d5 -->

1. **Database**: This is a program that stores information and lets you find it, change it and keep it safe. Your bank balance and a shop's orders both live in one. A database is also used for the stored information itself, so context has to tell you which meaning is meant.
2. **Row**: This is also called a **record**. It is one entry in a table, such as one order with its customer, date and total filled in.
3. **Transaction**: This is a group of changes that counts as one unit. Either every change in the group lands, or none of them does. Moving money between two accounts is a transaction: take it from one, put it in the other, or do neither.
4. **Index**: This is a separate, sorted lookup structure the database keeps beside a table. It answers "where is the row with this key" in a few steps instead of reading every row.
5. **Buffer pool**: This is the memory the database keeps for pages of data it is currently working with. Pages move between this memory and the disk.

## Why not just files
<!-- bite: 2ae6c3c1-6a43-4115-b8e7-1847f034eba7 -->

**Every database exists because somebody tried files first.**

Store your records as JSON on disk. Then:

**Concurrency.** Two processes write the same file. One overwrites the other, or you get a half-written file. **You need locking**, and now you're building a lock manager.

## A power cut halfway through a save
<!-- bite: 41dd0f74-d90f-4845-beac-1a054af76594 -->

Split from the opening list so each problem gets room to land; the fix named here is taught properly in [[databases/29-durability-and-recovery-1|Durability and Recovery]].

**Crash safety.** The power fails mid-write. **Half a record is on disk.** You need write-ahead logging and recovery. → [[databases/29-durability-and-recovery-1|Durability and Recovery]]

## Finding one order in a million
<!-- bite: 5b65b550-7f3d-4f3b-ae19-76e3ba1840d9 -->

The third file problem is searching. Its fix is the subject of [[databases/12-b-trees-and-indexes-1/index|B-Trees and Indexes]], and worked example 2 below counts the difference on a small scale.

**Finding things.** "All orders over £100 from last month" means reading every record. **You need indexes.** → [[databases/12-b-trees-and-indexes-1/index|B-Trees and Indexes]]

**Memory limits.** The data exceeds RAM. **You need a buffer pool and a page-based format.** → [[databases/09-storage-and-page-layout-1|Storage and Page Layout]]

**Atomicity across records.** Transfer money between two accounts — both writes must happen or neither. **You need transactions.** → [[databases/23-transactions-and-acid-1/index|Transactions and ACID]]

**Consistency rules.** "Every order must reference a real customer." **You need constraints.**

## Six problems, one bundle of answers
<!-- bite: 3b02f5a6-f6f5-41ff-b4d0-d83ebdcec18e -->

Each problem above has the same shape: the fix is machinery you would have to build, test and keep correct yourself. The next bite gathers them into the sentence this lesson is built around.

> **A database is what you get when you take those six problems seriously.** It's not a fancy file format — it's forty years of accumulated answers to problems that appear the moment more than one thing touches your data.
>
> **Which is the argument against writing your own.** Not that it's hard to start; it's that you will re-derive all six, badly, over years. → [[build-your-own-shit/06-your-own-database|build-your-own-database]] exists to make that concrete, and its own "where to stop" section is the honest version of this argument.

## Worked example 1: two writers, one stale copy
<!-- bite: 4c6a0975-386e-4555-8285-fa1501d466e0 -->

**Formula.** Final file = whichever copy saves last, unchanged.

**Knowns:** an orders file holding orders 1 and 2. Writer A opens it, adds order 3 and saves. Writer B had opened the old copy earlier, adds order 4 to that stale copy and saves after A.

**Want:** the orders in the final file $= ?$

## Worked example 1 continued: two writers, one stale copy
<!-- bite: f9964e39-d343-485a-b3dc-649fafc33a79 -->

**Put in the values:** A saves **[1, 2, 3]**, then B saves its stale copy plus order 4: **[1, 2, 4]**. Order 3 is overwritten and lost — **1 of the 2 updates gone**, with no error anywhere. A database prevents exactly this with locking and transactions ([[databases/23-transactions-and-acid-1/index|lesson 23]]–[[databases/28-mvcc-and-concurrency-control-3/index|lesson 28]]), so the second writer waits instead of trampling the first.

![A timeline showing the orders file starting with orders 1 and 2, writer A saving order 3, writer B then saving order 4 from a stale copy, and the final file holding orders 1, 2 and 4 with order 3 lost.](images/db-00-two-writers.svg)

## Worked example 2: scanning a million orders to find one
<!-- bite: 5fb33498-8463-477f-a2f6-364ac1a335f2 -->

**Formula.** Records examined by a scan = every record in the file.

**Knowns:** a file of 1,000,000 orders, and a question about one order.

**Want:** records examined, scan against index $= ?$

## Worked example 2 continued: scanning a million orders to find one
<!-- bite: e6e3414c-6c1a-4a44-bb91-0e8a9e016012 -->

**Put in the values:** the scan reads **1,000,000 records** and keeps one. An index walks down in **3 page reads** (root, leaf, then the table page) and examines **1 record**. That is the whole business case for indexes in one line: the answer is the same, the reading is not — and [[databases/12-b-trees-and-indexes-1/index|lesson 12]] shows how the tree stays at a handful of pages even at a billion rows.

![A bar chart comparing records examined to find one order among 1,000,000: a file scan examines all 1,000,000 records, while an index path examines 1 record after 3 page reads.](images/db-00-scan-vs-index.svg)

## Check your understanding
<!-- bite: de426a5d-968d-45a6-b056-5d8d545f07f1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3c9b67d2" -->
   A team stores orders as JSON files. Which of these problems will they end up solving themselves? Choose all that apply.

   - [x] Two processes writing the same file at once
   - [x] A power cut leaving half a record on disk
   - [x] Finding "all orders over ₦50,000 from last month" without reading every file
   - [ ] Choosing a file name

   <details><summary>Answer</summary>

   The first three: concurrency needs locking, crash safety needs a write-ahead log, and fast lookups need indexes. Add memory limits, transactions and constraints, and you have the six problems a database already solves.

   </details>

## Check your understanding: worked problems
<!-- bite: b371cf67-99b2-4c8d-ba3a-753e60d97c13 -->

Work each one out on paper first, then open the answer. All four use fresh numbers; the method is the same as the worked examples.

1. <!-- q: exact id="3ffe1ad3" answer="1" -->
   A file scan must read a 2,000,000-order file to find one order. Using an index, how many records does the search itself examine once it reaches the right page?

   <details><summary>Answer</summary>

   1. The index walk reads a few pages and lands on the one record. The scan examines all 2,000,000 records; the index path examines the record it was asked for, which is worked example 2 with bigger numbers.

   </details>

2. <!-- q: open id="a0405e07" -->
   A café puts its orders in a shared text file. Two tills add orders at lunch; at closing, some orders are missing, and nobody saw an error. Explain, in three or four sentences, what happened and which database idea fixes it.

   <details><summary>Answer</summary>

   Each till opened a copy of the file, added its orders locally and saved the whole file back; the second save overwrote the first till's additions, which is worked example 1 with coffee. A database serialises the writers with locking and transactions, so the second till's work waits for, and then builds on, the first till's committed orders instead of replacing them.

   </details>

## Before moving on
<!-- bite: 046a2b68-bffe-42db-8518-a4d7b89ecb8a -->

You can name the six problems files leave you with and how a database answers each. **Next:** [[databases/01-what-a-database-is-2|01 — What a Database Is 2: ACID, and OLTP against OLAP]], which turns those answers into four named promises, ACID, and shows why reports want storage of their own.

## Related
<!-- bite: 814351d3-a196-4905-9590-dfaed90f8c61 -->

- Previous: none — this is the first lesson of the course; the [[databases/index|Databases map]] is the way in.

- [[databases/06-the-relational-model-1|The Relational Model]] — the theory under SQL
- [[databases/09-storage-and-page-layout-1|Storage and Page Layout]] — where the bytes go
- [[databases/sql-reference|SQL Reference]] — the syntax layer
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: 140a5dce-8bb1-4ef5-9425-c61649e84dc0 -->

**Level:** Beginner → Intermediate. **Covers:** Why not just use files: the six problems a database solves for you.
