---
id: 8bd2f46d-c74d-409d-8444-5d63019e888f
---

# Querying

**Querying in Cassandra is asking CQL, the Cassandra Query Language, for rows inside partitions the modelling named: give the partition key as an equality, optionally range the clustering columns that follow it in the primary key, and read the rows in the clustering order the table declared.**

## Before you start
<!-- bite: 3b06ee26-7e1c-448c-9de1-62533b40acd3 -->

You need:

- the seeded tables from [[databases/engines/cassandra/02-modelling-the-data|02 — Modelling the Data]]: nine events, six dishes, eight orders on 2026-12-10;
- the theory counterparts [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]] for what a query is, and [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]] for why wide-column questions live inside one partition. This lesson is the Cassandra dialect: CQL statements the server accepts, and the exact shape of the ones it refuses.

**After this lesson you will be able to:**
1. run partition reads and clustering ranges in CQL and predict the rows and order returned;
2. diagnose a refused query from its missing partition key, clustering prefix or ordering clause;
3. say what `ALLOW FILTERING` actually does to the rows examined, with counts;
4. write the modelled table a refused question needs, instead of filtering forever.

**How to study it:** predict rows read before running each statement. Every count is modelled in Python and labelled as such; the refusal wording below is the documented shape, queued for the live run to confirm word for word.

## What querying in Cassandra is
<!-- bite: d12ed60c-7d5b-44b8-a3fb-544e7825195e -->

Cassandra answers the questions its tables were modelled for and refuses the rest, so how do you read a refusal and tell a partition read from a scan? There is no join, no subquery and no general-purpose optimiser choosing between access paths. The primary key is the access path, which is why [[databases/engines/cassandra/02-modelling-the-data|lesson 02]] designed tables backwards from questions. A statement that asks across partitions without saying so is refused with a filtering warning, and a statement that insists on scanning must say `ALLOW FILTERING` out loud.

## Think of it like this
<!-- bite: 48bb928b-ecd2-4cc8-87e1-267ac0d9d2d9 -->

Think of each partition as one tray on Mama's board. A good query names the tray: pending today, Ada's folder, tunde_kitchen's menu. The server walks to that tray and reads the slips in the order they were filed. A query that names no tray asks the runner to search every tray in the shop, and Cassandra makes you say that dangerous sentence out loud before it will.

**Where the picture stops working.** Trays in a shop are searched by eye and the cost is a tired runner. In Cassandra the cost is network calls to every node holding the table, multiplied by rows examined, and it lands on the same machines serving your good queries. The refusal exists to make you feel that cost at write time, in the query text, instead of at lunch rush.

## Where we stopped
<!-- bite: 5c29cf65-9dd3-4c73-bb94-ca6a73e06aa1 -->

[[databases/engines/cassandra/02-modelling-the-data|Lesson 02]] ended with three tables created and seeded in the model, nine events, six dishes and eight orders, each partition counted. This lesson asks those tables their modelled questions, in order, and then asks the questions they were not modelled for, to learn the refusals.

## Terms used in this lesson
<!-- bite: 93fe4ce9-8650-49d1-8b86-4bf709a0c6c3 -->

1. **Partition read**: This is a query naming the full partition key by equality, so the server reads one partition, on the nodes holding its copies.
2. **Clustering prefix**: This is the rule that clustering columns can be constrained only in primary key order, after the partition key, each one only if every earlier clustering column is constrained.
3. **Refusal**: This is the server rejecting a statement before running it, because answering it would mean filtering across partitions. The message names the missing piece.
4. **ALLOW FILTERING**: This is the clause that permits a scan that filters rows after reading them. It always works and always costs rows examined.
5. **Rows examined**: This is every row the server reads to answer, kept or thrown away. A partition read examines its partition; a filtered scan examines the table.

## 1. Partition reads: name the tray
<!-- bite: b29c0a04-e266-4c3c-9657-40ab473f20cc -->

```cql
SELECT event_time, event_type, order_id, total_naira
FROM customer_events
WHERE customer_id = 'ada'
ORDER BY event_time DESC
LIMIT 4;
```

Modelled answer: 4 rows, rated, collected, ready, placed, newest first. The `ORDER BY` asks for the clustering order the table already stores, descending time, so the server returns rows in file order without sorting anything. `LIMIT` here caps the partition read, it does not rescue a scan.

The vendor menu is the same shape with a different tray:

```cql
SELECT dish_name, price_naira, portions_left
FROM menu_by_vendor
WHERE vendor_id = 'tunde_kitchen';
```

Modelled answer: 2 rows, Suya platter and Fried rice, in dish identifier order.

## 2. Clustering ranges: inside the tray, in key order
<!-- bite: 0e803072-579e-401d-a205-cc7792c988a9 -->

Once the partition key is given by equality, the next clustering column may be ranged:

```cql
SELECT event_time, event_type
FROM customer_events
WHERE customer_id = 'ada' AND event_time >= '2026-12-10 09:30:00';
```

Modelled answer: 3 rows, everything in Ada's partition from 09:30 on, stopping before the 09:00 placed event. The prefix rule is the discipline: `event_time` is the first clustering column, so it may be ranged; `event_id` may be constrained only once `event_time` is pinned by equality. Skipping ahead is a refusal, diagnosed in worked example 3.

Writes are upserts in CQL: `INSERT` with an existing primary key overwrites the row's columns, and `UPDATE` requires the full primary key in its `WHERE` clause. There is no separate insert-or-update decision to make.

## 3. Refusals: the server naming your missing piece
<!-- bite: 2e99875d-13c3-4986-95ea-ed96db09d560 -->

Ask for every placed event, with no partition named:

```cql
SELECT * FROM customer_events WHERE event_type = 'placed';
```

Modelled verdict: refused, because `event_type` is a regular column and the statement would filter across every partition. The documented refusal shape says the query might involve data filtering and timeouts, and suggests `ALLOW FILTERING` if that is really intended. Adding the clause runs the scan:

```cql
SELECT * FROM customer_events WHERE event_type = 'placed' ALLOW FILTERING;
```

Modelled cost: examines all 9 rows to keep the 3 placed rows. On the teaching seed that is a shrug; on a year of events it is the [[databases/engines/cassandra/09-operating-it|lesson 09]] scan arithmetic. The honest fix for a question asked daily is a table partitioned by event type and day, built in [[databases/engines/cassandra/02-modelling-the-data|lesson 02]]'s manner.

Ordering is the third refusal family. `ORDER BY total_naira` on the kitchen board asks for an order the table never stored, because only clustering columns carry a declared sort order. The board answers newest first for free; takings order belongs to a report job reading the partition, not to CQL sorting.

## 4. Writing in CQL: upserts with full keys
<!-- bite: 721dc64c-f7d0-4781-90bc-809147aa67a2 -->

```cql
INSERT INTO menu_by_vendor (vendor_id, dish_id, dish_name, price_naira, portions_left, available)
VALUES ('tunde_kitchen', 'suya-platter', 'Suya platter', 2000, 12, true);

UPDATE menu_by_vendor SET portions_left = 9
WHERE vendor_id = 'tunde_kitchen' AND dish_id = 'suya-platter';
```

Both statements name the full primary key. The `INSERT` is an upsert: running it twice with new portions overwrites the cells, it does not create a duplicate row. `DELETE` likewise needs the partition key and any clustering columns it means to hit; deleting a partition whole is the one statement that needs only the partition key, and it writes a tombstone marker [[databases/engines/cassandra/06-how-it-stores-data|lesson 06]] explains.

## Worked example 1: Ada, newest first
<!-- bite: 04968687-2d15-428a-be3f-2a81a2fc5f66 -->

**Formula.** Partition read rows $= |\text{partition named in WHERE}|$, returned in declared clustering order.

**Knowns:** the modelled seed. Ada's partition holds placed at 09:00, ready at 09:30, collected at 09:55 and rated at 10:10. The table declares event time descending.

**Want:** the rows returned, in order $= ?$

## Worked example 1 continued: Ada, newest first
<!-- bite: 51732cd2-f306-40ae-8fb7-b6009ada9be2 -->

**Put in the values:** the `WHERE` names one partition holding $\mathbf{4}$ rows. Read in declared order they come back rated, collected, ready, placed. Tunde's 3 rows and Chioma's 2 rows are never examined, because no statement named their partitions. Modelled rows examined: $\mathbf{4}$, rows returned: $\mathbf{4}$.

![A modelled partition read returns Ada four events newest first and never reads the other customers partitions.](images/cass-03-ada-newest.svg)

## Worked example 2: a clustering range inside the tray
<!-- bite: 8bd718a0-6f09-4889-b919-0e5bdc192df1 -->

**Formula.** Rows kept by a clustering range $=$ rows in the named partition whose clustering value satisfies the range, in key order.

**Knowns:** Ada's times are 09:00, 09:30, 09:55 and 10:10. The range starts at 09:30 inclusive.

**Want:** rows kept and rows skipped $= ?$

## Worked example 2 continued: a clustering range inside the tray
<!-- bite: b04e1da6-e520-4b38-80de-f6983edf99aa -->

**Put in the values:** 09:30, 09:55 and 10:10 satisfy the range, so $\mathbf{3}$ rows are kept. The 09:00 placed row is skipped by the clustering bound before it is read as a result, which is the range doing the work the tray filing prepared. Rows examined inside the read: the kept 3, out of a whole table of 9 modelled rows.

![Ada events at or after 09:30 keep three of her four rows in the modelled clustering range.](images/cass-03-range-read.svg)

## Worked example 3: the refused placed-events query
<!-- bite: 5b7d71c8-5d56-4650-bfe1-9123135d1685 -->

**Formula.** A query is refused when its `WHERE` constrains a regular column without the partition key: verdict $=$ refused. The filtering form examines $|\text{table}|$ rows to keep the matches.

**Knowns:** placed events are Ada at 09:00, Tunde at 10:05 and Chioma at 10:40, three of nine. The attempted query constrains only `event_type`.

**Want:** the verdict, then the scan cost if filtering is allowed $= ?$

## Worked example 3 continued: the refused placed-events query
<!-- bite: b858e5ed-ca0a-49a0-a3d6-d4598a535443 -->

**Put in the values:** no partition key is named, so the statement is $\mathbf{refused}$ before any row moves. With `ALLOW FILTERING` the server examines all $\mathbf{9}$ rows to keep $\mathbf{3}$ placed rows. The diagnosis to carry: missing partition key. The modelled fix, if Mama asks this daily, is a table partitioned by event type and day, written at event time, so the question becomes a partition read of 3 rows instead of a scan of 9 grown large.

![The placed-events question is refused without a partition key and scans nine modelled rows to keep three when filtering is allowed.](images/cass-03-refused-filter.svg)

## Worked example 4: the pending board in clustering order
<!-- bite: fe63ab9c-5b95-4a5a-8ce1-22dccbbe7386 -->

**Formula.** A partition read returns rows in declared clustering order: here created time descending inside the pending and day partition.

**Knowns:** the pending partition for 2026-12-10 holds order 3 at 10:05 totalling 4500 and order 7 at 12:05 totalling 4000. A query also asks to order by total amount.

**Want:** the board order, and the verdict on ordering by total $= ?$

## Worked example 4 continued: the pending board in clustering order
<!-- bite: 9b6ceec4-51b1-446d-b9cf-4659853c4d2a -->

**Put in the values:** the board returns order $\mathbf{7}$ first at 12:05, then order $\mathbf{3}$ at 10:05, newest first with no sort step, because created time descending is the declared clustering order. Ordering by `total_naira`, a regular column with no declared order, is $\mathbf{refused}$ without filtering. If Mama wants biggest pending order first every day, that is a new table modelled for takings order, or a report job summing the 2-row partition in application code. The refusal is the modelling conversation asking to happen.

![The modelled pending board returns order seven then order three in clustering order by time.](images/cass-03-pending-order.svg)

## Common pitfalls
<!-- bite: 8d819925-01dd-46c8-8329-7d54125c0d9a -->

1. **Adding `ALLOW FILTERING` to make the refusal go away.** The clause runs a scan; it does not make the query modelled. Rows examined grow with the table while the refusal stays silent.
2. **Ranging a later clustering column while skipping an earlier one.** The prefix rule refuses it. Constrain `event_time` by equality before touching `event_id`.
3. **Expecting `ORDER BY` on a regular column.** Only clustering order exists. Anything else needs sorting in code over a partition you already read, or a new table.
4. **Writing a partial-key `UPDATE` or `DELETE`.** CQL writes need the full primary key in `WHERE`. A regular-column condition turns the write into a refusal or a scan.
5. **Reading `LIMIT` as a performance cure.** `LIMIT 4` on a filtered scan still examines rows to find 4 matches. On a partition read it merely caps a cheap read.
6. **Joining in your head.** There is no join to fall back on. A question needing two tables is two partition reads and a join in application code, counted honestly.

## Limits: where querying bends
<!-- bite: 5445c807-0001-4d79-aab0-e72a97fa304d -->

- **Aggregation is not CQL's job.** Totals over a partition are computed by reading the partition rows, usually in the application or a report job. There is no `GROUP BY` over the cluster to lean on.
- **No general optimiser.** The server will not save a badly modelled question by choosing a cleverer path. The primary key is the path, and [[databases/engines/cassandra/02-modelling-the-data|lesson 02]] chose it.
- **Filtered scans have no natural bound.** `ALLOW FILTERING` reads the table segment it must, today 9 rows, at production scale whatever the table holds.
- **Refusal wording is version-shaped.** The documented shape is taught here and queued for the live run; treat exact sentences as unverified until recorded on 5.0.

## Check your understanding
<!-- bite: c8f59105-c3fc-42b8-980f-c9a24a133ea3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="90998935" -->
   Which statement reads exactly one partition?

   - [ ] `SELECT * FROM customer_events WHERE event_type = 'placed';`
   - [x] `SELECT * FROM customer_events WHERE customer_id = 'ada';`
   - [ ] `SELECT * FROM customer_events ORDER BY total_naira;`
   - [ ] `SELECT * FROM menu_by_vendor WHERE dish_id = 'suya-platter';`

   <details><summary>Answer</summary>

   Only the second names the full partition key by equality. The others constrain regular or clustering columns without it, which worked example 3 diagnoses as refusals or scans.
   </details>

2. <!-- q: open id="72551e57" -->
   A query ranges `event_id` while leaving `event_time` unconstrained, with the partition key given. What does the prefix rule say?

   <details><summary>Answer</summary>

   Model answer: refused as modelled. Clustering columns are constrained in primary key order, so `event_id` needs `event_time` pinned by equality first, as section 2 states.
   </details>

3. <!-- q: exact id="db512c6e" answer="9" -->
   With `ALLOW FILTERING`, how many modelled rows does the placed-events scan examine to keep its matches?

   <details><summary>Answer</summary>

   9 rows examined to keep 3 placed rows, worked example 3.
   </details>

4. <!-- q: mcq id="b1436b9f" -->
   Inserting a row whose full primary key already exists in CQL will:

   - [ ] Refuse with a duplicate key error
   - [x] Overwrite the named cells, because `INSERT` is an upsert
   - [ ] Create a second row the read must merge
   - [ ] Require deleting the old row first in a transaction

   <details><summary>Answer</summary>

   `INSERT` is an upsert keyed by the full primary key, section 4. Duplicate detection is not part of the statement.
   </details>

5. <!-- q: open id="32a7e170" -->
   The pending board returns orders 7 then 3. A teammate adds `ORDER BY total_naira` and gets a refusal. What is the diagnosis and the honest options?

   <details><summary>Answer</summary>

   Model answer: total amount is a regular column with no declared clustering order, so the ordering is refused. Options: sort the 2-row partition in application code, or model a takings-ordered table if the question is daily. Filtering the board is the expensive non-answer.
   </details>

## Check your understanding: worked problems
<!-- bite: 0facf666-53c8-4400-a4bc-8447ee83a160 -->

Fresh trays, same diagnosis method.

1. <!-- q: exact id="1b9b43ac" answer="4" -->
   A partition read names mama_put on the modelled menu. How many rows does it return?

   <details><summary>Answer</summary>

   4 rows: Jollof, Beans, Pounded yam and Moi moi sorted by dish identifier, [[databases/engines/cassandra/02-modelling-the-data|lesson 02]].
   </details>

2. <!-- q: open id="a7088e81" -->
   Diagnose this statement and rewrite it as a partition read where one exists: `SELECT * FROM orders_by_status_day WHERE customer_id = 'ada' ALLOW FILTERING;`

   <details><summary>Answer</summary>

   Model answer: it filters the kitchen board table by a regular column, examining all 8 modelled orders. Ada's orders question belongs on a customer-partitioned table such as `customer_events`, reading her partition only.
   </details>

3. <!-- q: exact id="4be539c2" answer="2" -->
   The pending partition for the modelled day is read with no range. How many rows return, and in what order?

   <details><summary>Answer</summary>

   2 rows: order 7 at 12:05, then order 3 at 10:05, clustering order as in worked example 4. The exact answer field counts the rows.
   </details>

4. <!-- q: open id="68ba9e1a" -->
   Write the `UPDATE` that sets Suya portions to 9 as a full-key write, and say why a version without `dish_id` cannot work.

   <details><summary>Answer</summary>

   Model answer: `UPDATE menu_by_vendor SET portions_left = 9 WHERE vendor_id = 'tunde_kitchen' AND dish_id = 'suya-platter';`. Without the clustering column the write does not name one row, so CQL refuses it as a filtered write.
   </details>

## Practice: ask, predict, diagnose
<!-- bite: 21b2e103-d1b1-4177-aa11-8f77d9599b0a -->

1. Run the two partition reads in section 1. Predict rows and order first: 4 newest-first events, then 2 menu rows.
2. Run the clustering range from 09:30 and confirm 3 kept rows.
3. Attempt the placed-events query without the clause, record the refusal wording from your own session, then run it with filtering and count 9 examined against 3 kept in your notes.
4. Attempt the takings ordering on the pending board and write the diagnosis in one sentence naming the missing clustering order.

**Done when** your sheet shows 4, 3, 2 and 2 rows for the four good reads, one refusal quoted from your own session, and the scan cost 9 examined to keep 3 written beside it. Until run live, mark every shape modelled.

## Before moving on
<!-- bite: 0c3cd2d5-9c7a-4088-aa6e-51e9b30e9ca7 -->

You are ready for the next note when you can, without looking:

- read a partition and a clustering range, predicting rows examined;
- diagnose a refusal from its missing key, prefix or ordering;
- state the scan cost of `ALLOW FILTERING` in rows examined.

**Recap:** CQL questions name a partition by equality, optionally range the clustering prefix, and come back in declared order. Everything else is refused or, with `ALLOW FILTERING`, scans: Ada newest first reads 4 of 9, the placed-events scan examines 9 to keep 3, and the pending board returns order 7 then 3 with no sort step at all.

**Previous:** [[databases/engines/cassandra/02-modelling-the-data|02 — Modelling the Data]].

**Next:** [[databases/engines/cassandra/04-indexes|04 — Indexes]]. The primary key is an index by construction; [[databases/engines/cassandra/04-indexes|lesson 04]] asks what a secondary index adds, and what it costs.

## Related
<!-- bite: b2d065bd-fb66-4cb4-b0e0-1e44cb51e7dd -->

- Theory counterparts: [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]] and [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]].
- Index counterpart in this subject: [[databases/engines/cassandra/04-indexes|04 — Indexes]].
- Subject home: [[databases/engines/cassandra/index|Cassandra]].

## About this lesson
<!-- bite: bac36148-81bc-454e-87fe-bf5e017883f8 -->

**Level:** Beginner. Part of the Cassandra subject. Covers partition reads, clustering ranges and the prefix rule, written upserts with full keys, refusal diagnosis for missing partition keys and non-clustering ordering, and the modelled scan cost of `ALLOW FILTERING` at 9 examined to keep 3. Folded from the CQL material in the former NoSQL reference section 5.4, credited here; its comment calling a plain select a full scan is corrected in section 3, where only the filtering form is taught as the scan. **Written, not run:** refusal wording is the documented shape queued for the live run on 5.0, and every count is a Python model asserted in the subject diagram script.
