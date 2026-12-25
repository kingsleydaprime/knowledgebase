---
id: f4f50356-10bb-4e30-87d6-04b9bec9ddbb
---

# Indexes

**An index in Cassandra is first of all the primary key: the partition key hashes rows to nodes and the clustering columns sort each partition, so equality on the partition key and ranges on the clustering prefix are index reads by construction, with no separate structure to maintain.**

## Before you start
<!-- bite: 9c65a978-7816-43a2-b7bc-0c44d78a7973 -->

You need:

- the seeded tables from [[databases/engines/cassandra/03-querying|03 — Querying]], including `customers_by_id` from [[databases/engines/cassandra/02-modelling-the-data|lesson 02]] section 4;
- the theory counterpart [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]] for what an index buys in a B-tree engine. This lesson is Cassandra's different answer: the primary key is the index, clustering columns sort inside it, and secondary indexes are a separate, narrower tool.

**After this lesson you will be able to:**
1. explain why the primary key needs no `CREATE INDEX` and what each part of it indexes;
2. use clustering ranges as the range index inside a partition;
3. create and interrogate a secondary index on a low-cardinality column, counting what it returns;
4. refuse a secondary index on a near-constant column, with the partition sizes as evidence.

**How to study it:** for every question, first ask whether the primary key already answers it. Reach for a secondary index only when the modelled counts say the indexed values partition the data kindly. All counts are modelled and labelled.

## What indexes in Cassandra are
<!-- bite: 1b624901-1a88-4fcf-ac62-1c7c5cde2f61 -->

Cassandra already indexes by its primary key, so what does a secondary index add, and when does it build a partition too big to read? A secondary index, created with `CREATE INDEX`, is a hidden table keyed by the indexed column's value: each distinct value becomes a partition holding the primary keys of matching rows. It serves equality questions on that column, it is maintained on every write like every other copy this subject writes, and it inherits all the partition-size discipline of [[databases/engines/cassandra/02-modelling-the-data|lesson 02]], pointed at values instead of entities.

## Think of it like this
<!-- bite: 27926be8-3ae8-4eaa-adf3-cf22234d550f -->

Think of the primary key as Mama's filing system itself: folders by customer, slips newest first inside. A secondary index is a second set of index cards, one card per city, listing which folders hold a Lagos customer. The cards are handy for "who is in Lagos". A card index on "has a folder or not" would pile almost every card into one slot, and finding anything would mean reading that slot whole.

**Where the picture stops working.** Index cards in a drawer do not replicate themselves to other branches, and a card written for one branch kitchen must be written for every copy when the folder changes. Cassandra maintains the hidden index table on the same nodes as the data, at the same consistency level, forever. An index nobody queries is a tax on every write, exactly as in the theory counterpart.

## Where we stopped
<!-- bite: ced31f2c-6eb2-4894-8c16-f9609d1b24de -->

[[databases/engines/cassandra/03-querying|Lesson 03]] ended with partition reads returning 4, 3 and 2 rows, clustering ranges working inside a partition, and three refusal families diagnosed. This lesson asks the next question about those same tables: when the question's equality column is not in the primary key, what helps, and what merely moves the scan?

## Terms used in this lesson
<!-- bite: 4ab6fb6a-3092-468f-ae6d-8e606ebba9e0 -->

1. **Primary key index**: This is the access structure the primary key declaration creates by itself: partition key equality finds the partition, clustering prefix ranges scan inside it in stored order.
2. **Clustering range**: This is a range condition on the first clustering column, or on a prefix, applied after partition equality. It is the range index of this engine.
3. **Secondary index**: This is a hidden table, keyed by one column's value, mapping that value to the primary keys of rows carrying it. Created per column with `CREATE INDEX`.
4. **Indexed value partition**: This is one distinct value's entry in the hidden table, holding every matching row's key. Its size is the count of rows with that value.
5. **Cardinality**: This is how many distinct values a column takes, and how evenly rows spread among them. Secondary indexes want many values, evenly spread, asked by equality.

## 1. The primary key is already the index
<!-- bite: 2908bbcc-3424-4da4-9fef-1702d7162df2 -->

```cql
SELECT dish_name, price_naira FROM menu_by_vendor
WHERE vendor_id = 'mama_put';
```

Modelled answer: her 4 dishes in dish identifier order, beans-plantain, jollof-rice, moi-moi, pounded-yam. No index statement exists to write, because the table declaration was the index declaration in [[databases/engines/cassandra/02-modelling-the-data|lesson 02]]. Asking for one dish by its identifier alone, `WHERE dish_id = 'suya-platter'`, names no partition and meets [[databases/engines/cassandra/03-querying|lesson 03]]'s refusal: the clustering column is the second half of an access path whose first half is missing. The Cassandra fix for "find a dish by id" is not an index file; it is the second table [[databases/engines/cassandra/02-modelling-the-data|lesson 02]]'s rule predicts, `dishes_by_id` partitioned by dish identifier, written at the same moment as the vendor copy.

## 2. Clustering ranges are the range index
<!-- bite: a7e6e0e4-4b40-480d-a9d3-a8b445d0d6b6 -->

```cql
SELECT event_time, event_type FROM customer_events
WHERE customer_id = 'ada' AND event_time > '2026-12-10 09:00:00';
```

Modelled answer: 3 of Ada's 4 events, ready, collected and rated. In a B-tree engine a range index scans sorted leaves. Here the partition was written sorted, so the range reads a slice of one file order. That is the whole range story: modelling chose the sort at table creation, and no index created later can re-sort a partition.

## 3. Secondary indexes: one column, equality only, values as partitions
<!-- bite: d7d4f3e5-9b54-4da9-aa96-46e2bcfa24ed -->

```cql
CREATE INDEX customers_by_city_idx ON customers_by_id (city);
SELECT customer_id, name FROM customers_by_id WHERE city = 'Lagos';
```

Modelled answer: Ada Okafor and Chioma Eze, 2 of the 5 customers. The hidden index table holds one value partition per city: Lagos lists 2 customer keys, Ibadan, Kano and Enugu list 1 each. The query reads the Lagos value partition, then fetches those 2 rows by their primary keys. Compare [[databases/engines/cassandra/03-querying|lesson 03]]'s filtered scan, which examined all 5 customer rows to keep the same 2: the index turned a 5-row examination into a 2-key lookup, on a column whose values spread the seed kindly.

Two disciplines ride along. A secondary index serves equality on its one column; ranges and ordering still belong to primary-key modelling. And every write to `customers_by_id` now maintains the hidden table as well, on every replica, at the write's consistency level.

## 4. The near-constant trap
<!-- bite: 71fbeef1-7802-44c7-bd76-e955149b582b -->

The tempting index on `menu_by_vendor(available)` fails the cardinality test in section 3's terms. In the modelled menu, `available` is true for 5 of 6 dishes and false for 1, so the hidden table's true value partition holds 5 dish keys out of 6: the index has built one giant partition for the common case, and the query "available dishes for this vendor" would read that near-whole value partition to save almost nothing, while every menu write maintains it. The primary key already answers the vendor's menu in one partition read; the index adds a worse copy of the same answer. Cardinality first, index second.

## Worked example 1: the vendor prefix needs no created index
<!-- bite: cf077fe3-98d9-4e39-aaa7-5a6c3f2bdeef -->

**Formula.** Rows returned by a partition-prefix read $= |\text{partition named}|$, in clustering order, with zero created indexes consulted.

**Knowns:** the mama_put vendor partition holds dishes with identifiers beans-plantain, jollof-rice, moi-moi and pounded-yam. The table's primary key is vendor then dish identifier.

**Want:** rows returned and their order $= ?$

## Worked example 1 continued: the vendor prefix needs no created index
<!-- bite: a86c657b-5bc7-4efe-8bb6-c2d928e6edab -->

**Put in the values:** the read returns $\mathbf{4}$ rows sorted by dish identifier, because the primary key that placed them also sorted them. Created indexes consulted: $\mathbf{0}$. The modelled lesson is the absence: in this engine the declaration in [[databases/engines/cassandra/02-modelling-the-data|lesson 02]] already built the structure a relational engine would build with `CREATE INDEX` on the leftmost columns.

![The modelled mama_put menu partition returns four dishes sorted by dish identifier with no created index.](images/cass-04-vendor-prefix.svg)

## Worked example 2: a clustering range is the range index
<!-- bite: b8e55486-d7fd-4b9e-a189-2f660363eb81 -->

**Formula.** Rows examined by a clustering range $=$ rows in the named partition satisfying the bound, read in stored order. Rows avoided $= |\text{table}| - |\text{partition slice}|$ against a scan.

**Knowns:** nine modelled events in the table. Ada's partition after 09:00 holds ready, collected and rated.

**Want:** rows returned by Ada after 09:00, against the table size $= ?$

## Worked example 2 continued: a clustering range is the range index
<!-- bite: d66387d7-ff3a-427f-bd5c-bc3895b2c1d0 -->

**Put in the values:** the range returns $\mathbf{3}$ rows from 1 partition, never examining the other $\mathbf{6}$ events a table scan would touch to find them. The range index was built at insert time, when the events were filed newest first. No statement created later can add a range path the modelling did not write, which is why [[databases/engines/cassandra/02-modelling-the-data|lesson 02]]'s clustering order choices are permanent until a new table is backfilled, as [[databases/engines/cassandra/10-from-a-backend|lesson 10]] teaches.

![Ada events after 09:00 return three rows from one modelled partition against nine rows in the whole table.](images/cass-04-clustering-range.svg)

## Worked example 3: a secondary index on city
<!-- bite: 66eae6cc-dbee-4c09-8840-e5ca588812b0 -->

**Formula.** Rows returned $=$ rows whose indexed value equals the asked value. Rows a filtered scan examines to find them $= |\text{table}|$.

**Knowns:** five customers. Lagos holds Ada Okafor and Chioma Eze. The other cities hold one customer each.

**Want:** the Lagos result, and the scan it replaces $= ?$

## Worked example 3 continued: a secondary index on city
<!-- bite: 43448c6f-a000-4edf-9a21-10925616c455 -->

**Put in the values:** the index keeps $\mathbf{2}$ customers for Lagos, Ada and Chioma, fetched as primary keys from the Lagos value partition after it held 2 entries. The scan it replaces examined $\mathbf{5}$ rows to keep the same 2. Small seed, honest ratio: the win grows with the table only while the indexed values stay evenly spread, which the next worked example breaks on purpose.

![A modelled secondary index on city returns two Lagos customers against five rows a scan would examine.](images/cass-04-city-index.svg)

## Worked example 4: the available-flag trap, counted
<!-- bite: 91e55a9b-9b4a-479e-8262-aa05231c4266 -->

**Formula.** An indexed value partition holds one entry per row carrying that value: $|\text{value partition}| = \text{rows with that value}$.

**Knowns:** six modelled dishes. Available is true for five and false for one, the false being Pounded yam and egusi at zero portions.

**Want:** the two value partition sizes, and the verdict $= ?$

## Worked example 4 continued: the available-flag trap, counted
<!-- bite: 2cf56fd3-4dd2-41e1-ae23-070ae557899f -->

**Put in the values:** the true value partition holds $\mathbf{5}$ of 6 dish keys and the false holds $\mathbf{1}$. A query for available dishes would read a value partition containing five sixths of the table, return them, and maintain that partition on every menu write. Verdict: $\mathbf{refused}$ by design judgement, before any server refuses it for you. The vendor partition read already answers a kitchen's available dishes by reading its 4 or 2 rows and filtering in the reply; the index would pay maintenance to examine almost the same rows through a second structure.

![The modelled available flag splits six dishes five to one, warning against an index on a near-constant column.](images/cass-04-available-trap.svg)

## Common pitfalls
<!-- bite: 01476c70-c453-406f-acac-6fb3103b39ab -->

1. **Creating an index to avoid remodelling.** If the question is daily, the fix is a table partitioned for it, written at insert time. A secondary index is the narrower tool for equality on a well-spread column.
2. **Indexing a boolean or status-like column.** Near-constant values build one giant value partition, worked example 4. Cardinality and spread come first.
3. **Expecting range or ordering help from a secondary index.** It serves equality on one column. Ranges and sorts belong to clustering modelling.
4. **Indexing then forgetting the write tax.** Every insert and update maintains the hidden table on every replica. An unqueried index is pure cost.
5. **Querying a clustering column without its partition key and calling it an index lookup.** That is [[databases/engines/cassandra/03-querying|lesson 03]]'s refusal, not an index path. The prefix rule has no secondary-index exception.
6. **Assuming one index per question is free to add later.** Creating a secondary index backfills from existing data when it is created; on a large table that build is a job to schedule, and [[databases/engines/cassandra/10-from-a-backend|lesson 10]] treats index creation as a migration with the same care.

## Limits: where indexes bend
<!-- bite: 056f3364-266e-4559-a8d9-85b49e55423f -->

- **Equality only.** A secondary index answers one value on one column. Combining indexed columns, or ranging them, falls back to filtered scans.
- **Value partitions can grow hot.** A popular city, or a true flag, concentrates index reads exactly as a hot data partition does in [[databases/engines/cassandra/09-operating-it|lesson 09]].
- **No planner to rescue you.** The server does not choose between your primary key and your secondary index by cost the way a relational planner does; the statement you write names the path, and the modelling must have built it.
- **Index and data must agree.** Index maintenance rides the same writes and consistency levels as the table; a missed index update is a stale answer, healed by the same repair machinery as any other copy.

## Check your understanding
<!-- bite: ea108ec2-937b-4150-a4ea-d5eaaa730f52 -->

Try each one before you open the answer.

1. <!-- q: mcq id="92bc2316" -->
   Which structure answers `WHERE vendor_id = 'mama_put'` with no `CREATE INDEX` ever run?

   - [ ] A secondary index on vendor
   - [x] The primary key, partition then clustering
   - [ ] The commit log
   - [ ] A materialised view built by a background job

   <details><summary>Answer</summary>

   The primary key itself, worked example 1: partition equality finds the partition and clustering order sorts it.
   </details>

2. <!-- q: open id="22a2b12a" -->
   Why does a secondary index on `available` fail even though `CREATE INDEX` would accept it?

   <details><summary>Answer</summary>

   Model answer: its true value partition would hold 5 of the 6 modelled dishes, so the index read examines almost the whole table through a second maintained structure. Cardinality and spread decide, worked example 4.
   </details>

3. <!-- q: exact id="2e05ec64" answer="2" -->
   How many modelled customers does the city index return for Lagos?

   <details><summary>Answer</summary>

   2: Ada Okafor and Chioma Eze, against 5 examined by the scan it replaces, worked example 3.
   </details>

4. <!-- q: mcq id="983dedd0" -->
   A secondary index on city can answer which of these efficiently?

   - [x] `city = 'Lagos'`
   - [ ] `city > 'Kano'` as a range scan
   - [ ] Ordering customers by name
   - [ ] `city = 'Lagos' AND name = 'Ada Okafor'` as one indexed path

   <details><summary>Answer</summary>

   Equality on the indexed column only. Ranges, ordering and second-column paths belong to primary-key modelling, section 3.
   </details>

5. <!-- q: open id="dc2ee488" -->
   A teammate proposes querying `menu_by_vendor` by dish identifier alone and calls the primary key an index that should handle it. What is the refusal, and the modelled fix?

   <details><summary>Answer</summary>

   Model answer: the clustering column has no partition to start from, so the statement is refused or scans. The fix is a `dishes_by_id` table partitioned by dish identifier, dual-written, as section 1 states.
   </details>

## Check your understanding: worked problems
<!-- bite: d49bb9a3-ae1e-441b-bedd-e957804d9539 -->

Fresh columns, same cardinality method.

1. <!-- q: exact id="b10adb20" answer="5" -->
   A column is true for 5 of 6 modelled dishes. What is the size of its true value partition if indexed?

   <details><summary>Answer</summary>

   5 entries: value partitions hold one entry per matching row, worked example 4.
   </details>

2. <!-- q: open id="3084a853" -->
   A new secondary index is proposed on `customer_events(event_type)`. Using the seed counts, state the two value partition sizes that matter most and the verdict.

   <details><summary>Answer</summary>

   Model answer: placed holds 3 of 9 modelled rows and ready holds 2, with singletons behind them. The spread is kinder than the available flag, but the daily-question test still applies: if placed events are asked daily, model a table partitioned by event type and day instead.
   </details>

3. <!-- q: exact id="4a8dbb99" answer="3" -->
   Ada after 09:00 returns how many modelled events by clustering range?

   <details><summary>Answer</summary>

   3: ready, collected and rated, worked example 2.
   </details>

4. <!-- q: open id="e65eeaf0" -->
   Write the index creation for the city example and the query it serves, naming the write tax in one sentence.

   <details><summary>Answer</summary>

   Model answer: `CREATE INDEX customers_by_city_idx ON customers_by_id (city);` serving `WHERE city = 'Lagos'`. Every customer write thereafter also maintains the hidden city table on every replica.
   </details>

## Practice: index or remodel
<!-- bite: 601fe2eb-924e-41db-a4ed-9b02725d0ff3 -->

1. For each of these questions, decide index or remodel before running anything: customers in Lagos; a dish by its identifier; Ada's events after 09:00; available dishes for mama_put.
2. Create the city index on the modelled table and run the Lagos query. Predict 2 returned against 5 examined by hand from the seed.
3. Run the vendor menu read and confirm 4 rows with no created index involved.
4. Write the value partition sizes for a proposed index on `available`, then delete that proposal from your design notes with the counts as the reason.

**Done when** your sheet shows 4 by primary key, 3 by clustering range, 2 by secondary index, and a 5-of-6 trap refused with its counts quoted.

## Before moving on
<!-- bite: 7e329e83-bd46-423c-b1ca-c2462544716d -->

You are ready for the next note when you can, without looking:

- say why the primary key is already an index;
- count a value partition before creating its index;
- choose remodel over index for a daily question.

**Recap:** Cassandra indexes by declaration: partition key equality and clustering ranges are built-in access paths, secondary indexes are hidden equality tables keyed by value, and a near-constant column builds a giant value partition, counted here at 5 of 6 dishes for available true. The city index earning its keep at 2 returned of 5 examined is the kind spread the tool was made for.

**Previous:** [[databases/engines/cassandra/03-querying|03 — Querying]].

**Next:** [[databases/engines/cassandra/05-transactions-and-concurrency|05 — Transactions and Concurrency]]. Copies on several nodes must agree, and tunable consistency is where you choose how much agreement to buy.

## Related
<!-- bite: bc8ee327-3d3f-4901-9b45-089581fd7368 -->

- Theory counterpart: [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]].
- Query rules used here: [[databases/engines/cassandra/03-querying|03 — Querying]] in this subject.
- Subject home: [[databases/engines/cassandra/index|Cassandra]].

## About this lesson
<!-- bite: 2f5a30f1-d063-4fbb-9ffb-4b85f169ddbb -->

**Level:** Intermediate. Part of the Cassandra subject. Covers primary-key and clustering access paths, secondary indexes as hidden value-partitioned tables, equality-only service, and the cardinality trap counted on the modelled menu. Folded from the primary-key and consistency material in the former NoSQL reference sections 5.3 and 5.5, credited here, with its secondary-index caution kept and sharpened into counts. **Written, not run:** no index was created on a server while writing; every count is a Python model asserted in the subject diagram script, and index creation timing is queued for the live run.
