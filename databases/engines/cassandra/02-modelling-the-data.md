---
id: 3fe26259-8416-4450-9d6c-6265eb987da2
---

# Modelling the Data

**Modelling data in Cassandra is choosing, for each query you intend to ask, a table whose partition key puts exactly that query's rows in one place, then duplicating the fact into however many tables the questions need.**

## Before you start
<!-- bite: 4f3866ab-de9f-44f5-b25f-bff03b43c375 -->

You need:

- the running node and connection from [[databases/engines/cassandra/01-installing-cassandra-and-connecting|01 — Installing Cassandra and Connecting]];
- the home-subject theory first: [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]] owns the wide-column model as an idea, with one folder per customer from its worked example. This lesson teaches Cassandra's own modelling in CQL and links back instead of repeating the idea.

**After this lesson you will be able to:**
1. create the `mama_put` keyspace and say what its replication setting commits you to;
2. design three Mama Put tables backwards from three named queries, with the partition key that answers each;
3. place modelled partitions on a token ring and count the rows each query reads;
4. say why copying the same fact into a second table is the design, not a mistake to apologise for.

**How to study it:** list Mama Put's questions before reading each table. Predict the partition key, then check. Every count here is modelled in Python and labelled as such; no server answered these queries while writing.

## What modelling data in Cassandra is
<!-- bite: 341920b8-8ace-432a-b04c-c5dc5c3ac089 -->

The same Mama Put orders need customer history, a vendor menu and a kitchen board, so which partition keys make each question touch one partition? The wide-column idea from the home subject becomes concrete here: a table is a set of partitions, the partition key chooses one partition, and clustering columns sort the rows inside it. A question that crosses partitions is not optimised by the server; it is answered by a scan, or refused, which [[databases/engines/cassandra/03-querying|lesson 03]] teaches you to read.

This is the Mama Put data layer redesigned query-first. The PostgreSQL subject normalised first and joined later. Here the same business gets one table per question, and the joins of the relational design become extra copies written on purpose at insert time.

## Think of it like this
<!-- bite: b3399741-cec4-4d24-86e2-17aec1632be1 -->

Think of the three tables as three filing cabinets behind Mama's counter. The customer cabinet files every slip under the customer, newest first. The vendor cabinet files dishes under the kitchen that cooks them. The kitchen board files today's orders under status and day, so the board for pending lunch orders is one tray. Nobody walks the whole shop to fill one tray.

**Where the picture stops working.** Paper cabinets never copy a slip into a second cabinet and keep the copies in step forever. Cassandra tables do exactly that: an order placed once is written to the customer table and to the kitchen board table, and keeping the copies agreeing is your writers' job, forever. [[databases/engines/cassandra/10-from-a-backend|Lesson 10]] prices that discipline.

## Where we stopped
<!-- bite: 7bf76852-1884-4746-99e7-e13b744899c5 -->

[[databases/engines/cassandra/01-installing-cassandra-and-connecting|Lesson 01]] ended with an empty one-node container, a connection, and the honesty label modelled on every shape. This lesson creates the keyspace and the first tables, and seeds the teaching dataset the rest of the subject queries: five customers, six dishes with a vendor column the relational schema did not need, eight orders on one day, and nine customer events.

## Terms used in this lesson
<!-- bite: 0e7a2790-797f-4693-8d62-7f71e5273f8e -->

1. **Keyspace**: This is Cassandra's namespace holding tables and one replication setting: how many copies of the data, and in which datacentres. This subject creates `mama_put`.
2. **Partition key**: This is the column, or column pair, whose value hashes to a token and places a partition on a node. All rows sharing it live together.
3. **Clustering column**: This is a column that sorts rows inside a partition and can be range-filtered once the partition key is given. Event time is this subject's workhorse.
4. **Token**: This is a number on the ring a partition key hashes to. The first node token at or after it owns the partition.
5. **Replication factor**: This stands for RF, the number of copies of each partition the keyspace asks for. RF is chosen per keyspace, in [[databases/engines/cassandra/07-replication-and-scaling|lesson 07]] modelled properly.

## 1. The keyspace, and the one decision it carries
<!-- bite: f5f6fe51-1a85-4aa8-a43b-5eecc22d9bb9 -->

```cql
CREATE KEYSPACE mama_put
  WITH replication = {
    'class': 'NetworkTopologyStrategy',
    'datacenter1': 3
  };
USE mama_put;
```

`NetworkTopologyStrategy` is the multi-datacentre strategy: it asks for a copy count per datacentre, here 3 in `datacenter1`, the datacentre name a one-node laptop cluster uses. Treat this as the target setting the lessons model against. On the single laptop node of [[databases/engines/cassandra/01-installing-cassandra-and-connecting|lesson 01]], three copies cannot be placed on three nodes that do not exist, so your first live run will either start a three-node ring or rehearse with a smaller factor and say so. That honesty is part of the lesson: the factor is a promise about machines, and a promise cannot be kept by one machine.

The anti-relational lesson is in the next three tables. In PostgreSQL you modelled customers, dishes, orders and payments once, then joined. Here you start from the questions Mama actually asks at close of business:

1. What happened for this customer, newest first?
2. What is on this vendor's menu right now?
3. What is pending, ready or collected today, in time order?

Each question gets a table.

## 2. Customer events: one partition per customer
<!-- bite: f47decbb-0f3b-40a4-9731-0c3ebbd45f69 -->

```cql
CREATE TABLE customer_events (
  customer_id text,
  event_time  timestamp,
  event_id    text,
  event_type  text,
  order_id    int,
  total_naira int,
  PRIMARY KEY ((customer_id), event_time, event_id)
) WITH CLUSTERING ORDER BY (event_time DESC, event_id ASC);
```

Read the primary key out loud: partition by customer, then sort by event time descending, then by event id. Ada's four events sit newest first in one partition, and the query "Ada, newest first" reads exactly that partition. The seed, from the home subject's wide-column example renamed to this subject's customers, is nine events: Ada 4 from 09:00 placed to 10:10 rated, Tunde 3, Chioma 2. Musa and Ngozi have no events in the seed, which is itself a modelling fact: an empty partition is just a partition nobody has written to yet.

Notice what is absent. There is no foreign key to an orders table, because there is no orders table in this design for this question. The event copies the order id and total it needs.

## 3. Menu by vendor: one partition per kitchen
<!-- bite: af29c19d-8fbe-4870-acb6-f0cb2daba070 -->

```cql
CREATE TABLE menu_by_vendor (
  vendor_id     text,
  dish_id       text,
  dish_name     text,
  price_naira   int,
  portions_left int,
  available     boolean,
  PRIMARY KEY ((vendor_id), dish_id)
);
```

The PostgreSQL menu needed no vendor column because one restaurant held one menu. This redesign serves two kitchens, so the query "menu for this vendor" chooses vendor as the partition key. The seed splits the same six dishes by kitchen: `mama_put` serves Jollof rice at 1500, Beans and plantain at 1200, Pounded yam and egusi at 2500 unavailable with no portions, and Moi moi at 900; `tunde_kitchen` serves Suya platter at 2000 with 12 portions and Fried rice at 1800. A menu read for `tunde_kitchen` touches one partition of 2 rows. Remember that 12 portions; [[databases/engines/cassandra/05-transactions-and-concurrency|lesson 05]] races two callers over it.

## 4. Orders by status and day: the kitchen board
<!-- bite: 4dccb354-1248-4a2b-a8d1-abda08dd775b -->

```cql
CREATE TABLE orders_by_status_day (
  status      text,
  day_bucket  text,
  created_at  timestamp,
  order_id    int,
  customer_id text,
  dish_id     text,
  quantity    int,
  total_naira int,
  fulfilment  text,
  PRIMARY KEY ((status, day_bucket), created_at, order_id)
) WITH CLUSTERING ORDER BY (created_at DESC, order_id ASC);
```

The partition key is the pair, status and day, written `2026-12-10` here. The day bucket is the load-bearing choice: a partition keyed by status alone would grow for a year in one partition, and [[databases/engines/cassandra/09-operating-it|lesson 09]] counts that growth. With the day inside the key, the pending board for today is one partition of 2 rows, ready holds 2, collected 3 and cancelled 1, over the same eight orders as the PostgreSQL seed, totals 8500, 6600, 6800 and 1500 in status order as modelled in the worked example.

Customers need one more table for the profile question, `customers_by_id` partitioned by `customer_id` holding name, city and a `map<text, text>` of preferences such as spice level. [[databases/engines/cassandra/04-indexes|Lesson 04]] puts a secondary index on its city column.

## Worked example 1: placing five customers on a modelled ring
<!-- bite: c44395d7-308f-46e9-89cb-1bee02fb09d6 -->

**Formula.** Owner $=$ the first node token at or after the partition token, wrapping at the ring end. With replication factor $RF = 2$, replicas $=$ the owner plus the next distinct node clockwise.

**Knowns:** a modelled 0 to 999 ring with node tokens 200, 500 and 800. Modelled customer tokens are ada 120, tunde 430, chioma 770, musa 210 and ngozi 560. These tokens are teaching values chosen for spread, not hash output from a server.

**Want:** each customer's replica nodes $= ?$

## Worked example 1 continued: placing five customers on a modelled ring
<!-- bite: 3cab69e4-3566-4222-948d-9d7497a61b90 -->

**Put in the values:** ada 120 finds node-a at 200, then node-b at 500. Tunde 430 finds node-b, then node-c. Chioma 770 finds node-c at 800, then wraps to node-a. Musa 210 finds node-b at 500, then node-c. Ngozi 560 finds node-c, then node-a.

Placements: ada on node-a and node-b, tunde on node-b and node-c, chioma on node-c and node-a, musa on node-b and node-c, ngozi on node-c and node-a. Every partition holds 2 copies, and no customer shares both copies with a neighbour in the same seat. The diagram script asserts this table exactly, and the lesson labels it modelled because no ring answered while writing.

![A modelled token ring places five customer partitions across three nodes with two copies each.](images/cass-02-token-ring.svg)

## Worked example 2: one partition against the whole table
<!-- bite: dcfeada5-3f4e-4936-998f-fcaa0ee3a324 -->

**Formula.** Rows read by a partition query $= |\text{partition}|$. Rows read by a question crossing partitions $= |\text{table}|$.

**Knowns:** nine events. Ada's partition holds 4 rows. The question "every customer's placed event" lives in no single partition.

**Want:** rows read for Ada newest first, and for the cross-customer question $= ?$

## Worked example 2 continued: one partition against the whole table
<!-- bite: 23152456-5379-4ad1-a46f-52ae7030f272 -->

**Put in the values:** Ada's question reads $\mathbf{4}$ rows of the 9-table and stops. The cross-customer question must visit all 3 non-empty partitions and examine $\mathbf{9}$ rows. That gap is the whole design rule: the second question gets its own table partitioned by whatever it groups by, written at the same moment the event is written. One query, one table.

![Modelled event partitions hold 4, 3 and 2 rows of 9, so a cross-customer question examines the whole table.](images/cass-02-event-partitions.svg)

## Worked example 3: menu partitions by vendor
<!-- bite: 66a109e7-fa83-4e3c-95b0-52a263a29363 -->

**Formula.** Rows read for one vendor menu $= |\text{that vendor partition}|$.

**Knowns:** six dishes. Mama Put's vendor partition holds Jollof rice, Beans and plantain, Pounded yam and egusi, and Moi moi. Tunde Kitchen holds Suya platter and Fried rice.

**Want:** partition sizes, and rows read for the tunde_kitchen menu $= ?$

## Worked example 3 continued: menu partitions by vendor
<!-- bite: b780cc58-8078-4d97-9b25-548650c7351a -->

**Put in the values:** the partitions hold $\mathbf{4}$ and $\mathbf{2}$ dishes. The tunde_kitchen menu reads 2 rows, in the one partition the vendor key names, never touching the other vendor's 4 rows. If one vendor came to serve almost the whole menu, this partition would grow hot while the other stayed cold; [[databases/engines/cassandra/09-operating-it|lesson 09]] models that imbalance and its cures.

![Modelled menu partitions split six dishes as four under mama_put and two under tunde_kitchen.](images/cass-02-menu-partitions.svg)

## Worked example 4: the kitchen board by status and day
<!-- bite: 61aa115c-c577-4b9b-98d7-38b6dac0695e -->

**Formula.** Partition rows $=$ orders with that status on that day. Partition takings $= \sum \text{total\_naira}$ over those orders.

**Knowns:** eight orders on 2026-12-10. Pending are orders 3 at 4500 and 7 at 4000. Ready are 1 at 3000 and 4 at 3600. Collected are 2 at 2000, 5 at 1200 and 8 at 3600. Cancelled is 6 at 1500.

**Want:** each partition size and takings, and the day total $= ?$

## Worked example 4 continued: the kitchen board by status and day
<!-- bite: 0211d711-6e86-486a-b6e0-116b81c50956 -->

**Put in the values:**

- pending: $2$ orders, $4500 + 4000 = \mathbf{8500}$.
- ready: $2$ orders, $3000 + 3600 = \mathbf{6600}$.
- collected: $3$ orders, $2000 + 1200 + 3600 = \mathbf{6800}$.
- cancelled: $1$ order, $\mathbf{1500}$.

The partitions hold $2 + 2 + 3 + 1 = \mathbf{8}$ orders and the takings sum to $\mathbf{23400}$, the same day total the PostgreSQL subject computed before removing the cancellation. Each board the kitchen reads is one partition, sorted newest first by the clustering order declared in section 4.

![Modelled orders-by-status-day partitions for 2026-12-10 hold 2, 2, 3 and 1 orders with their takings.](images/cass-02-status-day.svg)

## Common pitfalls
<!-- bite: b06a5d8d-9d95-47c6-aec7-19cb5fb771ff -->

1. **Modelling by entity because the relational design did.** One orders table for every question forces cross-partition reads. Design from the questions backwards, one table per question.
2. **Choosing a partition key nobody asks by.** A key that never appears in a query as an equality condition makes every query a scan. List the queries first.
3. **Forgetting the day bucket.** Status alone is a partition that grows forever. Time-versioned keys like status and day keep each live partition day-sized.
4. **Believing duplication is free.** Every copy is a write your code must repeat and a copy that can disagree if a writer dies halfway. [[databases/engines/cassandra/10-from-a-backend|Lesson 10]] prices the discipline.
5. **Trusting modelled tokens as hash output.** The tokens here are teaching values. A real ring hashes partition keys, and [[databases/engines/cassandra/07-replication-and-scaling|lesson 07]] models placement on that basis without quoting invented hash values as observed.
6. **Creating the keyspace with single-node promises.** A replication factor of 3 needs three nodes to place copies on. State which machines the factor assumes, or the lesson setup lies to you.

## Limits: where this modelling bends
<!-- bite: f9457948-e881-4e3f-ba8d-875a9f8136ca -->

- **Unplanned questions have no table.** A question invented after modelling, such as takings by dish for the month, needs a new table and a backfill, which [[databases/engines/cassandra/10-from-a-backend|lesson 10]] teaches as a migration.
- **Copies can disagree.** Two tables holding the same fact agree only if every writer writes both, every time. There is no foreign key and no cross-table transaction to save you.
- **Partition size is your problem.** A popular customer or a status without a day bucket concentrates rows and reads in one partition, on one primary node.
- **Types are narrower than the relational schema.** CQL has no identity column, no foreign key and no check constraint; ids are minted by the application and rules live in writers.

## Check your understanding
<!-- bite: c4fca5fd-456e-437e-8994-198178086b1a -->

Try each one before you open the answer.

1. <!-- q: mcq id="19bee3c8" -->
   Which partition key answers the kitchen question "show today's pending orders, newest first" in one partition read?

   - [ ] `customer_id` on `customer_events`
   - [x] The pair of status and day bucket on `orders_by_status_day`
   - [ ] `dish_id` on a menu table
   - [ ] Any key at all, because the server sorts it out

   <details><summary>Answer</summary>

   The pair, status pending with day 2026-12-10, names exactly the pending board partition of 2 rows from worked example 4.
   </details>

2. <!-- q: open id="88214e2e" -->
   Why does `orders_by_status_day` carry the day inside its partition key instead of partitioning by status alone?

   <details><summary>Answer</summary>

   Model answer: a status-only partition never stops growing, so every pending read would wade through a year's rows and concentrate on one primary. The day bucket keeps each live partition to one day of orders, as worked example 4 counts.
   </details>

3. <!-- q: exact id="d13d16da" answer="4" -->
   How many rows are in Ada's partition of the modelled `customer_events` seed?

   <details><summary>Answer</summary>

   4: placed, ready, collected and rated, as in worked example 2.
   </details>

4. <!-- q: mcq id="6a55b648" -->
   On the modelled ring, chioma's token 770 with node tokens 200, 500 and 800 is owned first by:

   - [ ] node-a at 200
   - [ ] node-b at 500
   - [x] node-c at 800, wrapping to node-a for the second copy
   - [ ] Nobody; 770 falls off the ring

   <details><summary>Answer</summary>

   Node-c at 800 is the first token at or after 770. The second replica wraps to node-a, as in worked example 1.
   </details>

5. <!-- q: open id="e828121d" -->
   A new question arrives: takings by customer for today. Which table answers it in one partition read, and if none does, what is the Cassandra fix?

   <details><summary>Answer</summary>

   Model answer: none of the three tables groups by customer and day for takings, so the fix is a fourth table partitioned by customer and day with the total copied in at write time, then backfilled. One query, one table.
   </details>

## Check your understanding: worked problems
<!-- bite: f71a6db2-3a88-4177-86cb-979ef6ddf07a -->

Fresh questions, same design method. Design the table, name the partition key, then open the answer.

1. <!-- q: exact id="d1f7e5ae" answer="2" -->
   The tunde_kitchen menu partition is read in the seed. How many rows does reading that vendor menu touch?

   <details><summary>Answer</summary>

   2: Suya platter and Fried rice, worked example 3.
   </details>

2. <!-- q: open id="6d4902a8" -->
   Design the table for the query "this customer's events since 09:30, newest first". Name its partition key, its clustering columns and its rows read on the seed.

   <details><summary>Answer</summary>

   Model answer: `customer_events` itself, partition key `customer_id`, clustering `event_time` descending then `event_id`, reading Ada's partition only. Since 09:30 keeps 3 of her 4 rows, [[databases/engines/cassandra/03-querying|lesson 03]].
   </details>

3. <!-- q: exact id="0e3484c1" answer="8500" -->
   Orders 3 and 7 are pending. Their totals are 4500 and 4000. What is the pending partition takings in naira for the modelled day?

   <details><summary>Answer</summary>

   8500: $4500 + 4000 = \mathbf{8500}$, worked example 4 with the same two orders.

   </details>

4. <!-- q: open id="252a2725" -->
   A modelled partition token is 610 on nodes at 200, 500 and 800 with replication factor 2. Which nodes hold it, and why?

   <details><summary>Answer</summary>

   Model answer: node-c at 800 owns it first, then node-a at 200 by wrapping, the same walk as chioma in worked example 1.
   </details>

## Practice: design backwards, then create
<!-- bite: aae942a8-a43d-40e5-8994-20badbfab6bb -->

1. Write Mama Put's five most frequent questions on paper before looking at section 2. For each, name the partition key that would put its answer in one partition.
2. Create the keyspace and the three tables exactly as in sections 1 to 4, on a three-node ring if you have one, or record the smaller factor your laptop ring can honestly keep.
3. Seed the nine events, six dishes and eight orders. Count each partition with the queries [[databases/engines/cassandra/03-querying|lesson 03]] teaches, predicting 4, 3 and 2, then 4 and 2, then 2, 2, 3 and 1 first.
4. Place the five modelled customer tokens on the ring by hand and compare with `nodetool` on your live ring, labelling whichever numbers the model invented.

**Done when** your question list names a partition key per question, your created tables match the lesson declarations, and your counts come back 9, 6 and 8 with the partition splits from the worked examples.

## Before moving on
<!-- bite: 1c77c7f6-ade7-4730-9985-e7358a5d28fb -->

You are ready for the next note when you can, without looking:

- recite the three tables and the question each one answers;
- place a partition on a modelled ring and name its replicas;
- explain why the day sits inside the status partition key.

**Recap:** Cassandra modelling is query-first: partition by the value the question gives you, cluster by the order it needs, and copy facts into as many tables as questions demand. The modelled seed places Ada's 4 events, tunde_kitchen's 2 dishes and the pending board's 8500 naira each in one partition read, and the PostgreSQL day total of 23400 survives the redesign unchanged.

**Previous:** [[databases/engines/cassandra/01-installing-cassandra-and-connecting|01 — Installing Cassandra and Connecting]].

**Next:** [[databases/engines/cassandra/03-querying|03 — Querying]]. The tables get their questions asked in CQL, and the server starts refusing the ones the modelling did not prepare for.

## Related
<!-- bite: 7a5b8a7e-196f-4f14-be3c-f539c8e2620a -->

- Home-subject theory: [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]], whose wide-column example this lesson renames and seeds.
- Same project, relational answer: [[databases/engines/postgresql/02-modelling-the-data|PostgreSQL 02 Modelling the Data]].
- Subject home: [[databases/engines/cassandra/index|Cassandra]].

## About this lesson
<!-- bite: 5cc314f1-602e-43b7-b424-1ac2af31b40b -->

**Level:** Beginner to intermediate. Part of the Cassandra subject. Covers keyspace creation with `NetworkTopologyStrategy`, partition keys and clustering columns, query-first table design for customer events, vendor menu and status-and-day orders, and modelled token placement. Folded from the wide-column and Cassandra modelling material in the former NoSQL reference sections 2.3 and 5.2 to 5.5, credited here; the reference's cross-table batch example is not carried as written, because it omits the logged-batch isolation and cost caveats [[databases/engines/cassandra/05-transactions-and-concurrency|lesson 05]] teaches. **Written, not run:** every count is a Python model asserted in `scripts/diagrams/db_engines_cassandra.py`, tokens are teaching values, and no `cqlsh` output is quoted as observed.
