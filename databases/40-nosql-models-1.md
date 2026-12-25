---
id: 6d91820a-bbca-4da2-bece-91e43a78adb0
---

# NoSQL Models 1: Documents and Wide Columns

**NoSQL (Not Only SQL) is a family label for databases that store data in shapes other than relational tables.**

## Before you start
<!-- bite: eaa7e6df-a0b4-4be1-9998-fa7a2414a530 -->

You can already:

- create tables, fill them and ask questions in SQL (Structured Query Language) → [[databases/03-your-first-sql-1|Your First SQL Queries]];
- say what a relation, a row and a key are, and why tables suit some questions → [[databases/06-the-relational-model-1|The Relational Model]].

After this lesson you will be able to:

1. name the four NoSQL models and the shape of data in each;
2. count reads, stale copies, partition rows and hops on small Mama Put datasets;
3. run session and cart expiry arithmetic with $expiry = created + TTL$;
4. choose a model from the access pattern first, and say what each choice gives up.

## What NoSQL is
<!-- bite: 3928537e-2b38-4467-8ad5-d3358da1ff84 -->

Lesson [[databases/06-the-relational-model-1|06]] described data as tables — so what shape does data take when a table is the wrong shape? NoSQL is not anti-SQL and it is not one thing: the four models below differ from each other as much as any of them differs from tables. What they share is starting from the shape of the data and its questions, rather than from tables joined back together.

The relational model stays the default wherever questions are unplanned and joins are the point, as [[databases/06-the-relational-model-1|lesson 06]] showed. These models earn their keep where the access pattern is known in advance and one shape answers it directly.

## The four shapes side by side
<!-- bite: 71e03a36-297e-4f50-ad61-3bd851a5b8a9 -->

![Four NoSQL shapes side by side: a document holding nested variants, wide-column partitions sorted inside, a key-value pair found by exact key, and a graph of nodes joined by edges.](images/db15-four-models.svg)

Keep this page in mind: every worked example below is one of these four panels, counted.

## Think of it like this
<!-- bite: a438bf1d-d82d-4702-99b0-946c5a15e818 -->

Think of Mama Put's order pad. A document is one order slip with everything written on it. A wide-column store is a folder per customer, slips filed newest first. A key-value store is a coat-check ticket: hand over the exact ticket number, get that coat back. A graph is the corkboard where strings join photos — vendor to dish to customer — and following a string is the query.

**Where the analogy stops working.** Paper never copies itself to another branch, never expires on a timer, and never gets read by a thousand hands at once. Every interesting NoSQL question — copies disagreeing, keys vanishing, graphs walked by many readers — begins exactly where the paper runs out.

## Terms used in this lesson
<!-- bite: 3c02a9c3-5c30-45c5-bb4e-a652fa252b86 -->

1. **NoSQL**: This stands for Not Only SQL. It is a family label covering several different data shapes, not one database or one query style.
2. **Document**: This is a self-contained record with named fields, often written in JSON (JavaScript Object Notation), such as one dish with its name and variants inside it.
3. **Collection**: This is a group of documents kept together, such as a menu collection holding one document per dish. Documents in one collection may carry different fields.
4. **Aggregate**: This is a group of data that is read and written together as one unit, such as a dish together with its variants.
5. **Partition key**: This is the value that decides which partition a row belongs to, such as customer id placing every event for Ada in Ada's partition.
6. **Clustering column**: This is a column that sorts rows inside a partition, such as event time ordering one customer's events.

## More terms used in this lesson
<!-- bite: d7a8a485-4eb2-4e0c-80b5-15b3ff8294a1 -->

7. **Key**: This is the exact name used to find one stored value, such as `session:ada`. Finding by key needs the whole key, never a search inside values.
8. **TTL**: This stands for time to live. It is how long a key may live before the store deletes it on its own, measured in seconds.
9. **Node**: This is one thing in a graph, such as a vendor, a dish or a customer. A node carries its own fields.
10. **Edge**: This is a named link between two nodes, such as Mama Put serving Jollof. Following edges one hop at a time is a traversal.
11. **Traversal**: This is walking a graph edge by edge from a starting node, visiting only neighbours reached along the way.

## The document model
<!-- bite: 979f9faa-73e6-46aa-b0bd-ac0886b9fddd -->

In the document model the unit of storage is one self-contained record. A dish document can hold its variants inside it, nested, so the whole aggregate arrives in a single read. Embedding suits data that is always read together, belongs to exactly one parent and changes together. The opposite choice, referencing, stores related data as its own documents and joins them in application code.

Embedding buys one read and sells you duplication: anything copied in must be updated everywhere it was copied. Referencing buys one place to change and sells you extra reads. Worked example 1 counts both sides on Mama Put's menu.

## Worked example 1: menu as documents, embedded or referenced
<!-- bite: f3647605-9be0-43b0-963a-2473f0e58279 -->

**Formula.** Reads with variants, embedded $= 1$; referenced $= 1 + |variants|$. Stale copies after a price change $=$ copies made.

**Knowns:** a menu collection of 3 dishes — Jollof, Egusi and Suya — each with 2 variants. Orders referencing dishes: Jollof 3, Egusi 3, Suya 2, which is 8 orders. Teaching counts for the shapes, not one engine's behaviour.

**Want:** documents held, reads per dish, and stale copies after a Jollof price change $= ?$

## Worked example 1 continued: menu as documents, embedded or referenced
<!-- bite: a4737f6e-b0ac-4d9a-ac2f-505111f78864 -->

**Put in the values:** embedded, the menu is **3 documents** holding **6 variants** inside them, and Jollof with both variants costs **1 read**. Referenced, it is $3 + 6 = \mathbf{9}$ documents and Jollof costs $1 + 2 = \mathbf{3}$ reads. If each order document also copies the dish price, the Jollof price sits in **3 order copies**; changing the menu price then leaves 3 stale copies, against **1 update** when orders only reference the dish. Embed what belongs to one parent and is read with it; reference what is shared.

![Three dish documents with variants embedded inside each: Jollof, Egusi and Suya with two variants apiece, each readable in one read, against 9 documents and 3 reads per dish when referenced.](images/db15-document-menu.svg)

## The wide-column model
<!-- bite: b67b3212-60ed-4358-93e8-890f2b3064a7 -->

In the wide-column model, rows live in partitions. The partition key places a row; clustering columns then sort everything inside its partition, so one partition is read in order without scanning the rest. Different rows may carry different columns, which suits event data where a payment and a complaint hold different facts. The design rule is query-first: list the questions first, then build one table per question, because a question that crosses partitions pays for a scan of all of them.

## Worked example 2: order events, one partition per customer
<!-- bite: a7a0c20d-47bd-48c0-b072-341dcf942056 -->

**Formula.** Rows read by a partition query $= |partition|$; rows read by a cross-partition query $= |table|$.

**Knowns:** 9 order events partitioned by customer and sorted by event time inside: Ada has 4, from 09:00 placed to 10:10 rated; Bola has 3; Chidi has 2.

**Want:** rows read for "Ada, newest first", and for "every customer's 09:00 event" $= ?$

## Worked example 2 continued: order events, one partition per customer
<!-- bite: d2f64e08-3d31-4864-afe6-b4358e43d4a8 -->

**Put in the values:** Ada's partition holds **4 rows**, already in time order, so her history reads **4 rows** of the 9. The cross-customer question visits all **3 partitions** and reads all **9 rows**, because no partition contains it — which is why the second question gets its own table, partitioned by time or status, written at the same moment. One query, one table: that is the whole design rule.

![Order events in three partitions by customer: Ada with 4 events, Bola with 3 and Chidi with 2, each partition sorted by event time inside.](images/db15-wide-column-partitions.svg)

## Check your understanding
<!-- bite: 21c83dab-6e5b-4561-9bfd-243979674fe5 -->

Try each one before you open the answer.

1. <!-- q: mcq id="51d19a7f" -->
   What does NoSQL stand for?

   - [x] Not Only SQL
   - [ ] Never use SQL again
   - [ ] No Structured Queries at all
   - [ ] One database that replaces SQL everywhere

   <details><summary>Answer</summary>

   Not Only SQL. The label covers a family of shapes that sit beside SQL, not a single replacement for it — [[databases/06-the-relational-model-1|lesson 06]]'s tables remain the default for unplanned questions and joins.

   </details>

2. <!-- q: exact id="fb7c967d" answer="3" -->
   A dish document has 2 variants stored as separate referenced documents. Reading the dish with both variants costs how many reads?

   <details><summary>Answer</summary>

   3. One read for the dish document plus one per variant document: $1 + 2 = \mathbf{3}$, against 1 read when the variants are embedded — worked example 1's trade.

   </details>

3. <!-- q: mcq id="054897c2" -->
   In a wide-column table partitioned by customer, why is "every customer's 09:00 event" expensive?

   - [ ] Wide-column stores cannot hold event times
   - [x] No single partition contains it, so all partitions must be visited
   - [ ] Events must be sorted before reading
   - [ ] The partition key forbids time queries

   <details><summary>Answer</summary>

   The question crosses partitions: it visits all 3 customer partitions and reads all 9 events, where "Ada newest first" reads only her 4. The fix is a second table partitioned by time, written on purpose — worked example 2.

   </details>

4. <!-- q: open id="d8d7f061" -->
   Why embed a dish's variants in the dish document but reference the customer from an order document?

   <details><summary>Answer</summary>

   Variants belong to exactly one dish and are always read with it, so embedding costs 1 read and no sharing is lost. A customer appears in many orders, so embedding the customer would copy one fact into every order and leave stale copies after any change; referencing keeps one place to update.

   </details>

## Check your understanding: worked problems
<!-- bite: a9b2a8e6-8da5-41f1-a6f8-4f79d33f126f -->

Work each one out on paper first, then open the answer. Fresh numbers, same methods as the worked examples.

1. <!-- q: exact id="d05265ae" answer="12" -->
   An Egusi price is copied into each of 12 order documents. The menu price changes. How many stale copies does the change leave behind?

   <details><summary>Answer</summary>

   12. One stale copy per order document that embedded the price. Referencing the dish instead would need 1 update, in the menu document — worked example 1's 3 stale Jollof copies, at a bigger size.

   </details>

## Before moving on
<!-- bite: 3d8dde3a-8020-4ffa-a68f-e78d677050ef -->

You can embed or reference in a document and partition rows by key. **Next:** [[databases/41-nosql-models-2|41 — NoSQL Models 2: Key-Value, Graphs and Choosing]], which covers the key-value and graph models and choosing between all four.

## Related
<!-- bite: 7c9412b3-6464-4bbf-93df-739de63d9937 -->

- Previous: [[databases/08-the-relational-model-3|08 — The Relational Model 3: Declarative Queries, NULL and Keys]] — tables, the shape this lesson sets beside its alternatives.
- Next in reading order: [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]] — what any model becomes on disk.
- [[databases/engines/index|Database engines]] — nine subjects (PostgreSQL, MySQL, SQLite, MongoDB, Cassandra, Redis, DynamoDB, Neo4j, Elasticsearch), one Mama Put data layer each.
- [[databases/32-replication-and-scaling-1|Replication and Scaling]] — copies across machines, the wide-column lesson's backdrop.
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: 67d6a052-e70d-433c-a322-2670d5e72000 -->

**Level:** Intermediate. **Covers:** What NoSQL means, the four shapes side by side, and the document and wide-column models on Mama Put.
