---
id: e255f59a-5d7c-46ea-aab9-25388ef75df7
---

# How It Stores Data 1: Capacity Units and Partitions

**Storage in DynamoDB is items hashed by partition key across service-managed partitions, charged for in capacity units that round every item up to started blocks.**

## Before you start
<!-- bite: 33536d5b-9f68-4dd7-b14f-3fa4d1573173 -->

You need:

- the consistency prices borrowed in [[databases/engines/dynamodb/04-querying-1|04 — Querying 1: GetItem, Query, Scan and Consistency]] and the transactional doubling from [[databases/engines/dynamodb/08-transactions-and-concurrency-1|lesson 08]], both of which this lesson now proves as arithmetic;
- the theory counterpart: [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]] for pages and access-path lengths in the large. This lesson teaches DynamoDB's partition storage and capacity units, and links back instead of repeating page theory, because the service hides its pages behind partitions and units.

**After this lesson you will be able to:**

1. compute read and write capacity units for stated item sizes, strongly and eventually consistent, by hand;
2. price the standing Mama Put reads, Ada's neighbourhood query against a scan, in units;
3. explain partitions, adaptive capacity and the $1$ MB read page as service-side shapes, modelled in Python and labelled as such;
4. argue provisioned against on-demand aloud on a cost-shaped example, without inventing currency prices.

**How to study it:** every formula first, then the stated size, then one operation per line. Sizes in this lesson are stated modelling sizes unless a worked example says otherwise; the unit rules are the documented service shapes, and Local's accounting is queued live.

## What storage in DynamoDB is
<!-- bite: 74a53747-9b79-442e-b582-66e303430a5b -->

Reads and writes so far were counted in items, so what does the service actually charge for, how are items sized and rounded, and where do they physically land? The partition key's hash places the item; items sharing a partition key share a partition and its throughput ceiling, which is why [[databases/engines/dynamodb/02-modelling-the-data-1|lesson 02]]'s hot partition matters physically and not just logically. Reads bill in read capacity units, RCU, rounded per $4$ KB block; writes bill in write capacity units, WCU, rounded per $1$ KB block. A single read call returns at most a $1$ MB page of evaluated items and hands back a continuation key for the rest. Adaptive capacity, named honestly as a service behaviour rather than a setting you dial, lets a hot partition borrow unused throughput from quieter neighbours over time, smoothing bursts that fixed provisioning would throttle.

None of the physical layout is yours to inspect, tune or back up file by file. That is the managed bargain: no pages, no vacuum, no disk to watch, and in exchange, capacity arithmetic and key design are the whole storage craft this subject teaches.

## Think of it like this
<!-- bite: 75b20e2e-a2ad-4be2-a4f0-2e7f3739f2e2 -->

Think of partitions as the freezer cabinets in a cold store, each cabinet labelled by a hash of the partition key, each holding the folders whose keys hash to it. Ada's folder is in one cabinet whatever order slips accumulate. You do not choose the cabinet, rearrange the shelves or mend the compressor; you pay rent measured in how many folders the staff fetch for you per second, rounded up to started blocks of folder thickness.

**Where the picture stops working.** Cold-store rent is monthly and flat. Capacity units are per-second allowances charged on item sizes actually touched, and a fat folder costs more to fetch than a thin one even at the same call count. Worked examples 1 to 3 are that thickness arithmetic, and it, not the cabinet, is where student budgets are lost.

## Where we stopped
<!-- bite: bfc6183e-bdc7-4489-a127-e3df1e96f382 -->

[[databases/engines/dynamodb/08-transactions-and-concurrency-1|Lesson 08]] left writes guarded and clipped, with a doubling price borrowed and unproved. This lesson pays that debt: the unit rules, the page rule and the partition story, all counted on the canonical $26$ items and stated sizes.

## Terms used in this lesson
<!-- bite: 5657c6a5-b1e3-4798-b1a1-f727ab4b3356 -->

1. **RCU**: This stands for read capacity unit. Strongly consistent reads consume $1$ RCU per started $4$ KB block per item; eventually consistent reads consume half that, the documented shapes proved in worked example 1.
2. **WCU**: This stands for write capacity unit. Writes consume $1$ WCU per started $1$ KB block of the item written.
3. **Partition**: This is a physical storage unit holding items whose partition keys hash to it. Items sharing a partition key value always share one partition.
4. **Adaptive capacity**: This is the service behaviour that lets a hot partition use spare throughput from the table over time. It smooths bursts; it is not a constant you can bank on, and this lesson models it abstractly only.
5. **Page**: This is the maximum evaluated data, $1$ MB in the documented shape, that one query or scan call returns before a continuation key is required.
6. **Burst capacity**: This is short-lived headroom a provisioned table may spend above its provisioned rate. Its exact service-side behaviour moves over time, so this subject names it and queues the constants live.

## More terms used in this lesson
<!-- bite: eb613311-1b1e-4c01-a106-92f80c306a34 -->

7. **Provisioned throughput**: This is capacity bought ahead as RCU and WCU per second, throttling above the bought rate subject to burst and adaptive smoothing.
8. **On-demand throughput**: This is capacity bought per request at a different unit price, with no pre-bought rate to throttle against in the shapes taught here. Lesson 10 prices the shape, never invented currency.
9. **Item size**: This is the billed size of one item under the service's accounting. [[databases/engines/dynamodb/02-modelling-the-data-1|Lesson 02]] modelled $59$ bytes by name-plus-value counting; the service's own accounting is queued live, and this lesson uses stated sizes for unit arithmetic.

## 1. The unit rules, stated once and used everywhere
<!-- bite: b8cbd0a0-d773-48f7-9b0b-b18513eafa14 -->

Read units: a strongly consistent read of an item costs the ceiling of its size over $4$ KB; an eventually consistent read costs half the strongly consistent figure. Query and scan charge on evaluated items, [[databases/engines/dynamodb/04-querying-1|lesson 04]]'s split, with each item rounded the same way, accumulated until the $1$ MB page boundary. Write units: each written item costs the ceiling of its size over $1$ KB, transactional forms doubling both families under [[databases/engines/dynamodb/08-transactions-and-concurrency-1|lesson 08]]'s shape. These are the documented service definitions this subject teaches as the production target. DynamoDB Local does not bill these units, so nothing here is quoted from a local run; every figure is arithmetic over stated sizes, asserted in `scripts/diagrams/db_engines_dynamodb.py`.

## 2. Partitions and the hot-partition consequence
<!-- bite: 96391087-54e5-4345-a8a3-3ef1fb76c82f -->

Hashing the partition key spreads distinct keys across partitions, while one key's items concentrate in one partition with that partition's throughput ceiling. [[databases/engines/dynamodb/02-modelling-the-data-1|Lesson 02]]'s design concentrates each customer's history by intent, a dividend for neighbourhood reads and a liability for a celebrity customer ordering hourly. The modelled spread in worked example 4 hashes the $18$ distinct partition keys of the seed with a Python hash into $4$ modelled partitions, counts $3$, $6$, $8$ and $9$ items, and says in its title that the hash is Python's, not AWS's: the service's hash function is undisclosed, and any lesson quoting its partition numbers as observed would be inventing them. What transfers from model to service is the shape, spread by hashed key, concentration by shared key, ceiling per partition.

## 3. Adaptive capacity and burst, named honestly
<!-- bite: 088cba2e-fbba-4da2-87a0-d9abedced39a -->

Provisioned tables smooth surprises two ways in the service's documented behaviour: short burst spending above the bought rate, and adaptive rebalancing that lends a hot partition idle throughput over time. This subject teaches both as named behaviours with modelled arithmetic and no bankable constants, because their exact windows and ceilings are service-side and move. The modelled trace in [[databases/engines/dynamodb/12-replication-and-scaling|lesson 12]] uses abstract units, a hot key wanting $300$ against a modelled $100$ budget, excess $200$, labelled model-only. The operational consequence stands without constants: throttling under a previously quiet table usually means a hot partition or a genuinely bigger workload, and [[databases/engines/dynamodb/14-operating-it-1|lesson 14]] reads the signals that tell those apart.

## 4. Provisioned against on-demand, argued aloud
<!-- bite: c902d490-82c1-432e-939b-32461f35a2ae -->

Steady traffic argues provisioned: buy the rate you ran all month, work example 5's $10$ units per second for $3600$ seconds totalling $36000$ bought units in the hour, and let burst and adaptive absorb wobble. Spiky traffic argues on-demand: pay per unit used, peak included, no bought rate sitting idle on quiet nights. The argument this subject refuses to fake is currency: per-unit prices differ by region and change over time, so the lesson prices shapes in units and leaves naira figures to the first real bill. The decision rule that survives price changes is stability: predictable baseline with modest peaks provisions well; unpredictable or one-off workloads, a launch day or a viral dish, belong on-demand until the baseline proves itself.

## Check your understanding
<!-- bite: dd92ca9a-ae83-416f-8b48-ab007a79dbab -->

Try each one before you open the answer.

1. <!-- q: mcq id="14b33d1c" -->
   A stated $5$ KB item is read strongly consistently. Its RCU cost is?

   - [ ] $1$, rounded down to whole blocks
   - [x] $2$, the ceiling of $5 \div 4$ started blocks
   - [ ] $5$, one per kilobyte
   - [ ] $0.5$, the eventual price

   <details><summary>Answer</summary>

   $2$ RCU. Reads round up per $4$ KB block, worked example 1. The $0.5$ figure belongs to a $3$ KB eventual read, not this one.
   </details>

2. <!-- q: mcq id="e363fb25" -->
   Why do partitions concentrate a customer's history physically?

   - [ ] The hash function is chosen per customer
   - [x] Items sharing a partition key value hash to the same partition by definition
   - [ ] Adaptive capacity groups them after the fact
   - [ ] The sort key chooses the partition

   <details><summary>Answer</summary>

   Shared key, shared partition, section 2. That concentration buys neighbourhood reads and creates the hot-partition ceiling in one move.
   </details>

3. <!-- q: mcq id="afdf1349" -->
   What does a query return when its evaluated slice exceeds the page shape?

   - [ ] An error unless the caller pre-sizes the page
   - [x] One page plus a continuation key for the remaining evaluated items
   - [ ] The whole slice anyway, pages are advisory
   - [ ] Nothing until a scan is issued

   <details><summary>Answer</summary>

   One page and a continuation key, worked example 4. Looping on that key is caller code, [[databases/engines/dynamodb/16-from-a-backend-1|lesson 16]], because truncation otherwise passes as completeness.
   </details>

4. <!-- q: mcq id="e1e807ca" -->
   Which statement about adaptive capacity is honest in this subject?

   - [ ] It guarantees a stated extra rate for a stated window
   - [ ] It is a setting you enable per table with a dial
   - [x] It is a named service smoothing behaviour, modelled abstractly here with constants queued live
   - [ ] It replaces partition key design for hot customers

   <details><summary>Answer</summary>

   The third. Section 3 teaches the behaviour and refuses bankable constants; design still owes the averages, [[databases/engines/dynamodb/12-replication-and-scaling|lesson 12]] works the hot key.
   </details>

5. <!-- q: mcq id="703c5fe2" -->
   A launch-day menu page expects one violent spike and quiet weeks after. Which capacity shape does section 4 argue for first?

   - [ ] Provisioned at the spike rate, bought all month
   - [x] On-demand for the spike, reassessed once a baseline exists
   - [ ] Provisioned at zero, relying on adaptive capacity entirely
   - [ ] Whichever Local bills less

   <details><summary>Answer</summary>

   On-demand while the workload is a spike in search of a baseline. Provisioned steady shape, worked example 5, pays idle units through the quiet weeks.
   </details>

## Before moving on
<!-- bite: 749c1286-1971-42f2-802f-231036dea69b -->

You can explain capacity units, hot partitions and the two billing modes. **Next:** [[databases/engines/dynamodb/11-how-it-stores-data-2|11 — How It Stores Data 2: Capacity Units and Partitions, Worked]], which counts units for reads, writes, a query against a scan, a page boundary and both billing modes.

## Related
<!-- bite: 841e7cab-24db-4534-8deb-800996213fa5 -->

- Theory counterpart: [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]].
- Units spent by design choices: [[databases/engines/dynamodb/06-indexes-1|06 — Indexes 1: Global, Local and Sparse Indexes]].
- Subject home: [[databases/engines/dynamodb/index|DynamoDB]].

## About this lesson
<!-- bite: a994543e-fe6b-4771-b7c2-582117a8c82d -->

**Level:** Intermediate. Part of the DynamoDB subject, part 1 of 2 on how it stores data, after [[databases/engines/dynamodb/08-transactions-and-concurrency-1|08 — Transactions and Concurrency 1: Transactions, Conditions and Versions]] and [[databases/09-storage-and-page-layout-1|Storage and Page Layout]] in the databases subject. Covers partition storage by hashed partition key, the $1$ MB evaluated page shape, RCU and WCU rounding arithmetic computed by hand on stated sizes, adaptive and burst capacity named honestly as moving service behaviours, item-size discipline against the documented $400$ KB ceiling from [[databases/engines/dynamodb/02-modelling-the-data-1|lesson 02]], and a units-only provisioned against on-demand argument with no currency invented. The page-and-partition framing connects to the former NoSQL reference §2.2 key-value slice, credited in plain text rather than linked because that file is deleted at merge, and corrected where the reference's hash-map picture hides sort-key neighbourhoods and per-partition ceilings. Written-not-run throughout: no Local image was present locally, nothing was pulled, Local bills no capacity units, the partition hash is undisclosed so spreads are Python-modelled in `scripts/diagrams/db_engines_dynamodb.py`, and every unit figure is the documented model asserted before drawing.
