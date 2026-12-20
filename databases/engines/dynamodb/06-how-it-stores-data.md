---
id: bfa676b0-e5c5-4c77-b2c3-d912eaa5f39a
---

# How It Stores Data

**Storage in DynamoDB is items hashed by partition key across service-managed partitions, charged for in capacity units that round every item up to started blocks.**

## Before you start
<!-- bite: 8ef635ab-e151-4392-ba20-b50db442a1ef -->

You need:

- the consistency prices borrowed in [[databases/engines/dynamodb/03-querying|03 — Querying]] and the transactional doubling from lesson 05, both of which this lesson now proves as arithmetic;
- the theory counterpart: [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]] for pages and access-path lengths in the large. This lesson teaches DynamoDB's partition storage and capacity units, and links back instead of repeating page theory, because the service hides its pages behind partitions and units.

**After this lesson you will be able to:**

1. compute read and write capacity units for stated item sizes, strongly and eventually consistent, by hand;
2. price the standing Mama Put reads, Ada's neighbourhood query against a scan, in units;
3. explain partitions, adaptive capacity and the $1$ MB read page as service-side shapes, modelled in Python and labelled as such;
4. argue provisioned against on-demand aloud on a cost-shaped example, without inventing currency prices.

**How to study it:** every formula first, then the stated size, then one operation per line. Sizes in this lesson are stated modelling sizes unless a worked example says otherwise; the unit rules are the documented service shapes, and Local's accounting is queued live.

## What storage in DynamoDB is
<!-- bite: 74a53747-9b79-442e-b582-66e303430a5b -->

Reads and writes so far were counted in items, so what does the service actually charge for, how are items sized and rounded, and where do they physically land? The partition key's hash places the item; items sharing a partition key share a partition and its throughput ceiling, which is why lesson 02's hot partition matters physically and not just logically. Reads bill in read capacity units, RCU, rounded per $4$ KB block; writes bill in write capacity units, WCU, rounded per $1$ KB block. A single read call returns at most a $1$ MB page of evaluated items and hands back a continuation key for the rest. Adaptive capacity, named honestly as a service behaviour rather than a setting you dial, lets a hot partition borrow unused throughput from quieter neighbours over time, smoothing bursts that fixed provisioning would throttle.

None of the physical layout is yours to inspect, tune or back up file by file. That is the managed bargain: no pages, no vacuum, no disk to watch, and in exchange, capacity arithmetic and key design are the whole storage craft this subject teaches.

## Think of it like this
<!-- bite: 75b20e2e-a2ad-4be2-a4f0-2e7f3739f2e2 -->

Think of partitions as the freezer cabinets in a cold store, each cabinet labelled by a hash of the partition key, each holding the folders whose keys hash to it. Ada's folder is in one cabinet whatever order slips accumulate. You do not choose the cabinet, rearrange the shelves or mend the compressor; you pay rent measured in how many folders the staff fetch for you per second, rounded up to started blocks of folder thickness.

**Where the picture stops working.** Cold-store rent is monthly and flat. Capacity units are per-second allowances charged on item sizes actually touched, and a fat folder costs more to fetch than a thin one even at the same call count. Worked examples 1 to 3 are that thickness arithmetic, and it, not the cabinet, is where student budgets are lost.

## Where we stopped
<!-- bite: bfc6183e-bdc7-4489-a127-e3df1e96f382 -->

Lesson 05 left writes guarded and clipped, with a doubling price borrowed and unproved. This lesson pays that debt: the unit rules, the page rule and the partition story, all counted on the canonical $26$ items and stated sizes.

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
8. **On-demand throughput**: This is capacity bought per request at a different unit price, with no pre-bought rate to throttle against in the shapes taught here. Lesson 06 prices the shape, never invented currency.
9. **Item size**: This is the billed size of one item under the service's accounting. Lesson 02 modelled $59$ bytes by name-plus-value counting; the service's own accounting is queued live, and this lesson uses stated sizes for unit arithmetic.

## 1. The unit rules, stated once and used everywhere
<!-- bite: b8cbd0a0-d773-48f7-9b0b-b18513eafa14 -->

Read units: a strongly consistent read of an item costs the ceiling of its size over $4$ KB; an eventually consistent read costs half the strongly consistent figure. Query and scan charge on evaluated items, lesson 03's split, with each item rounded the same way, accumulated until the $1$ MB page boundary. Write units: each written item costs the ceiling of its size over $1$ KB, transactional forms doubling both families under lesson 05's shape. These are the documented service definitions this subject teaches as the production target. DynamoDB Local does not bill these units, so nothing here is quoted from a local run; every figure is arithmetic over stated sizes, asserted in `scripts/diagrams/db_engines_dynamodb.py`.

## 2. Partitions and the hot-partition consequence
<!-- bite: 96391087-54e5-4345-a8a3-3ef1fb76c82f -->

Hashing the partition key spreads distinct keys across partitions, while one key's items concentrate in one partition with that partition's throughput ceiling. Lesson 02's design concentrates each customer's history by intent, a dividend for neighbourhood reads and a liability for a celebrity customer ordering hourly. The modelled spread in worked example 4 hashes the $18$ distinct partition keys of the seed with a Python hash into $4$ modelled partitions, counts $3$, $6$, $8$ and $9$ items, and says in its title that the hash is Python's, not AWS's: the service's hash function is undisclosed, and any lesson quoting its partition numbers as observed would be inventing them. What transfers from model to service is the shape, spread by hashed key, concentration by shared key, ceiling per partition.

## 3. Adaptive capacity and burst, named honestly
<!-- bite: 088cba2e-fbba-4da2-87a0-d9abedced39a -->

Provisioned tables smooth surprises two ways in the service's documented behaviour: short burst spending above the bought rate, and adaptive rebalancing that lends a hot partition idle throughput over time. This subject teaches both as named behaviours with modelled arithmetic and no bankable constants, because their exact windows and ceilings are service-side and move. The modelled trace in lesson 07 uses abstract units, a hot key wanting $300$ against a modelled $100$ budget, excess $200$, labelled model-only. The operational consequence stands without constants: throttling under a previously quiet table usually means a hot partition or a genuinely bigger workload, and lesson 09 reads the signals that tell those apart.

## 4. Provisioned against on-demand, argued aloud
<!-- bite: c902d490-82c1-432e-939b-32461f35a2ae -->

Steady traffic argues provisioned: buy the rate you ran all month, work example 5's $10$ units per second for $3600$ seconds totalling $36000$ bought units in the hour, and let burst and adaptive absorb wobble. Spiky traffic argues on-demand: pay per unit used, peak included, no bought rate sitting idle on quiet nights. The argument this subject refuses to fake is currency: per-unit prices differ by region and change over time, so the lesson prices shapes in units and leaves naira figures to the first real bill. The decision rule that survives price changes is stability: predictable baseline with modest peaks provisions well; unpredictable or one-off workloads, a launch day or a viral dish, belong on-demand until the baseline proves itself.

## Worked example 1: read units by stated size
<!-- bite: 976cffbc-3e6d-4615-a04f-f8c4a83bbc9f -->

**Formula.** Strong RCU $=$ ceil$(\text{size KB} \div 4)$. Eventual RCU $=$ strong RCU $\div 2$.

**Knowns:** stated modelled sizes $3$ KB, $5$ KB and $9$ KB, one item each, read strongly and eventually.

**Want:** strong and eventual RCU for each size $= ?$

## Worked example 1 continued: read units by stated size
<!-- bite: fa947184-824b-46fa-ad99-f2255317dd54 -->

**Put in the values:**

$$\begin{aligned}
3\ \text{KB strong} &: \lceil 3 \div 4 \rceil = 1 &&\text{one started block} \\
3\ \text{KB eventual} &= 1 \div 2 = 0.5 &&\text{halve the strong figure} \\
5\ \text{KB strong} &: \lceil 5 \div 4 \rceil = 2 &&\text{two started blocks} \\
5\ \text{KB eventual} &= 2 \div 2 = 1 &&\text{halve} \\
9\ \text{KB strong} &: \lceil 9 \div 4 \rceil = 3 &&\text{three started blocks} \\
9\ \text{KB eventual} &= 3 \div 2 = 1.5 &&\text{halve}
\end{aligned}$$

The table is $(1, 0.5)$, $(2, 1)$ and $(3, 1.5)$ RCU for $3$, $5$ and $9$ KB: rounding up is the whole trick, and a $4.1$ KB item costs what a $9$ KB-rounding neighbour does at the block boundary. Item-size discipline in lesson 02 was not tidiness; it is this ceiling, charged per item per read.

![Read capacity units for stated item sizes rounded up to started 4 KB blocks.](images/dy-06-rcu-arithmetic.svg)

![Modelled item sizes beside the read and write blocks they round up to.](images/dy-06-item-size.svg)

## Worked example 2: write units by stated size
<!-- bite: 9aceee0f-d421-47cd-98bd-9b21384dca61 -->

**Formula.** WCU $=$ ceil$(\text{size KB} \div 1)$.

**Knowns:** stated modelled sizes $0.5$ KB, $1$ KB and $2.5$ KB, one write each.

**Want:** WCU for each $= ?$

## Worked example 2 continued: write units by stated size
<!-- bite: 76e23b09-44ff-4e14-b400-3a5ecce2bf3b -->

**Put in the values:**

$$\begin{aligned}
0.5\ \text{KB} &: \lceil 0.5 \div 1 \rceil = 1 &&\text{one started block} \\
1\ \text{KB} &: \lceil 1 \div 1 \rceil = 1 &&\text{exactly one block} \\
2.5\ \text{KB} &: \lceil 2.5 \div 1 \rceil = 3 &&\text{three started blocks}
\end{aligned}$$

Writes cost $\mathbf{1}$, $\mathbf{1}$ and $\mathbf{3}$ WCU respectively. Note the asymmetry with reads: write rounding is per single kilobyte, so a lean order item and a bloated one part company faster on writes than reads. Lesson 04's triple write per order, base plus two index entries, pays this rounding three times per order, which is the unit-level restatement of its item count.

![Write capacity units for stated item sizes rounded up to started 1 KB blocks.](images/dy-06-wcu-arithmetic.svg)

## Worked example 3: Ada's query against a scan, in units
<!-- bite: dfb691e1-ae88-406c-a37d-e9abd2933a08 -->

**Formula.** Read cost $=$ evaluated items $\times$ per-item units at the stated size and consistency.

**Knowns:** Ada's query evaluates $3$ items at a stated $3$ KB each. A scan evaluates all $26$ modelled items at a stated $1$ KB each. Strong costs from worked example 1's rule; eventual halves it.

**Want:** Ada query cost strong and eventual; scan cost strong and eventual $= ?$

## Worked example 3 continued: Ada's query against a scan, in units
<!-- bite: fb4127d9-1121-4591-b00d-0b2d8367e807 -->

**Put in the values:**

$$\begin{aligned}
\text{Ada strong} &= 3 \times 1 = 3 &&\text{three 3 KB items, 1 RCU each} \\
\text{Ada eventual} &= 3 \times 0.5 = 1.5 &&\text{halve the strong total} \\
\text{Scan strong} &= 26 \times 1 = 26 &&\text{twenty-six 1 KB items} \\
\text{Scan eventual} &= 26 \div 2 = 13 &&\text{halve}
\end{aligned}$$

Ada's designed query costs $\mathbf{3}$ RCU strong or $\mathbf{1.5}$ eventual; the scan costs $\mathbf{26}$ or $\mathbf{13}$ at these stated sizes. Lesson 03's evaluated-item ratio becomes a bill ratio here, and the designed path's saving is $26 - 3 = \mathbf{23}$ strong RCU on this pair of stated sizes. Change the stated sizes and the units move; the evaluated split from lesson 03 never does.

![Capacity units for Ada neighbourhood query against whole-table scan at stated sizes.](images/dy-06-ada-vs-scan.svg)

## Worked example 4: the page boundary
<!-- bite: 679b2c23-aa69-4aaf-9e03-21452dc73850 -->

**Formula.** Items per page $=$ floor$(1024\ \text{KB} \div \text{item KB})$ at a stated uniform size, under the documented $1$ MB page shape.

**Knowns:** page budget $1024$ KB. Stated sizes $3$ KB and $100$ KB, uniform within each trace.

**Want:** items per page at each size $= ?$

## Worked example 4 continued: the page boundary
<!-- bite: 86d8de39-d54b-49b2-8aca-db967cc4d8f8 -->

**Put in the values:**

$$\begin{aligned}
\text{at 3 KB} &: \lfloor 1024 \div 3 \rfloor = 341 &&\text{floor the division} \\
\text{at 100 KB} &: \lfloor 1024 \div 100 \rfloor = 10 &&\text{floor again}
\end{aligned}$$

A page holds $\mathbf{341}$ stated $3$ KB items or $\mathbf{10}$ stated $100$ KB items before a continuation key is owed. Pagination is therefore a size phenomenon before it is a count phenomenon: fat items page quickly in partitions that look small by count. Code reading neighbourhoods must loop on the continuation key, lesson 10 carries the shape, because one call returning a partial slice silently is the failure this arithmetic predicts.

![Items per modelled 1 MB page at 3 KB and at 100 KB stated item sizes.](images/dy-06-query-1mb-page.svg)

## Worked example 5: provisioned steady against on-demand spike, in units
<!-- bite: 138c35e2-ee22-46e4-824f-4a994c27d207 -->

**Formula.** Provisioned units in an hour $=$ bought rate per second $\times$ seconds. On-demand units $=$ units actually used, in this shape-only model.

**Knowns:** modelled steady rate $10$ units per second. One hour is $3600$ seconds. No currency price is claimed for either unit kind.

**Want:** provisioned hour total, and the shape of the on-demand side $= ?$

## Worked example 5 continued: provisioned steady against on-demand spike, in units
<!-- bite: 63764b5d-42c1-45b2-ba3c-ccf59db182c3 -->

**Put in the values:**

$$\begin{aligned}
\text{provisioned hour} &= 10 \times 3600 &&\text{rate times seconds} \\
&= 36000 &&\text{units bought for the hour}
\end{aligned}$$

Provisioned shape: $\mathbf{36000}$ units bought for the hour whether used or idle, peaks above $10$ per second throttled subject to burst and adaptive smoothing. On-demand shape in the same model: only units used are counted, the lunch spike included, at on-demand's different per-unit price, which this lesson deliberately does not price in currency. The argument is the shape: steady baselines provision cheaper per used unit, spiky workloads pay the spike premium and sleep through quiet nights unbilled. Lesson 09 turns the signals for switching into alarms.

![Provisioned steady units against on-demand spike shape with no currency claimed.](images/dy-06-provisioned-vs-ondemand.svg)

## Common pitfalls
<!-- bite: f45bf2e5-04bd-4801-8e2f-0eafceb12586 -->

1. **Rounding down in your head.** Ceilings are the rule: $5$ KB reads as $2$ blocks, $2.5$ KB writes as $3$. Budgets built on exact division underbuy by the fractions.
2. **Pricing returned instead of evaluated.** Lesson 03's filter split returns as a unit split here. A $1$-returned query over $3$ evaluated at $3$ KB costs the $3$.
3. **Treating adaptive capacity as a dial.** It is a service smoothing behaviour with moving constants. Designs that need its exact window are designs that will throttle surprised.
4. **Quoting the modelled hash as AWS partitioning.** The $3$, $6$, $8$, $9$ spread is Python md5 over $26$ items into $4$ modelled partitions. The service hash is undisclosed; the shape transfers, the numbers do not.
5. **Forgetting the page in code.** One call, one page, continuation owed. Truncated neighbourhoods look like complete answers until the day they are not, worked example 4.
6. **Inventing currency to settle provisioned against on-demand.** Unit shapes argue the decision; prices are region- and time-shaped and belong to a real bill, section 4.

## Limits: where this storage story bends
<!-- bite: c1e3a1ad-20c4-41ea-8ee1-8873422b35af -->

- **Unit constants are documented shapes, queued live.** RCU and WCU rounding, the $1$ MB page and transactional doubling are taught as the service target; Local bills nothing, and first live verification belongs on the real service shapes when a learner has an account, never from these pages.
- **Item size accounting is the service's.** Stated sizes and lesson 02's name-plus-value model teach rounding scale. Exact billed bytes for a given item are the service's computation, confirmed live.
- **Partition ceilings and smoothing windows move.** Named behaviours, modelled abstractly, constants queued. Lesson 09 monitors effects, not constants.
- **On-demand has its own ceilings.** Peak shapes above modelled rates meet service-side limits of their own over ramp windows; the shape argument survives, the spike is not infinite. Verify live before a launch depends on it.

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

   One page and a continuation key, worked example 4. Looping on that key is caller code, lesson 10, because truncation otherwise passes as completeness.
   </details>

4. <!-- q: mcq id="e1e807ca" -->
   Which statement about adaptive capacity is honest in this subject?

   - [ ] It guarantees a stated extra rate for a stated window
   - [ ] It is a setting you enable per table with a dial
   - [x] It is a named service smoothing behaviour, modelled abstractly here with constants queued live
   - [ ] It replaces partition key design for hot customers

   <details><summary>Answer</summary>

   The third. Section 3 teaches the behaviour and refuses bankable constants; design still owes the averages, lesson 07 works the hot key.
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

## Check your understanding: worked problems
<!-- bite: 009390ba-1e52-46f1-9905-6945a4c89903 -->

Fresh sizes, same ceilings. Exact answers use the documented unit rules over stated sizes.

1. <!-- q: exact id="f28adfea" answer="1" -->
   One stated $5$ KB item is read eventually consistently. How many RCU?

   <details><summary>Answer</summary>

   1: strong is ceil$(5 \div 4) = 2$, eventual halves it, $2 \div 2 = \mathbf{1}$ RCU, worked example 1.
   </details>

2. <!-- q: exact id="4520bcc7" answer="3" -->
   One stated $2.5$ KB item is written once. How many WCU?

   <details><summary>Answer</summary>

   3: ceil$(2.5 \div 1) = \mathbf{3}$ WCU, worked example 2. Writes round per single kilobyte, faster than reads part company.
   </details>

3. <!-- q: open id="8a8db5ee" -->
   At a stated uniform $4$ KB per item, how many items fit one $1024$ KB page before a continuation key, and what does the caller owe next?

   <details><summary>Answer</summary>

   Model answer: floor$(1024 \div 4) = \mathbf{256}$ items, then the caller owes a follow-up call carrying the continuation key if more evaluated items remain, worked example 4.
   </details>

4. <!-- q: open id="1aa154dd" -->
   A provisioned table is bought at $25$ units per second. How many units does the hour buy, and what idle cost does the on-demand shape avoid on a quiet night?

   <details><summary>Answer</summary>

   Model answer: $25 \times 3600 = \mathbf{90000}$ units bought for the hour regardless of use; on-demand counts only units actually used in the shape, worked example 5 at the quiz rate. No currency is claimed for either side.
   </details>

## Practice: price the standing questions
<!-- bite: 6ef2051a-acf5-42ed-b221-2ffc016de777 -->

1. Price one $9$ KB dish item read strongly and eventually, and written once, showing each ceiling.
2. Price Chioma's $3$-order query at a stated $3$ KB per order, strong and eventual, against a scan of $26$ items at a stated $1$ KB.
3. At a stated $10$ KB per item, count items per page, and write the loop shape your reader code owes.
4. Write the one-paragraph provisioned against on-demand argument for Mama Put's lunch spike, in units only, naming what a real bill would settle.

**Done when** every price shows its ceiling line before its total, the page count uses floor division, and your argument contains no invented currency figure.

## Before moving on
<!-- bite: 2743590c-1b43-472d-958e-66f8e5e74a2f -->

You are ready for the next note when you can, without looking:

- compute RCU and WCU for any stated size with ceilings shown;
- price evaluated items, not returned ones;
- argue provisioned against on-demand in units, with adaptive smoothing named and unbanked.

**Recap:** items hash by partition key into service partitions, bill in RCU and WCU rounded up to started blocks, page at $1$ MB evaluated, and smooth hot partitions adaptively. Storage craft here is key design plus size discipline plus the capacity-shape decision.

**Previous:** [[databases/engines/dynamodb/05-transactions-and-concurrency|05 — Transactions and Concurrency]].

**Next:** [[databases/engines/dynamodb/07-replication-and-scaling|07 — Replication and Scaling]]. The single-table service story grows to AWS scale: how partitioning spreads load, streams publish the change feed, and Global Tables replicate, modelled and labelled service-only where Local cannot follow.

## Related
<!-- bite: a7edaedf-269b-4a0f-a80a-cbc86a330e5f -->

- Theory counterpart: [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]].
- Units spent by design choices: [[databases/engines/dynamodb/04-indexes|04 — Indexes]].
- Subject home: [[databases/engines/dynamodb/index|DynamoDB]].

## About this lesson
<!-- bite: 4e7549f9-78b8-4a16-ab69-f6a846a2dd3c -->

**Level:** Intermediate. Lesson 06 of the DynamoDB subject, after [[databases/engines/dynamodb/05-transactions-and-concurrency|05 — Transactions and Concurrency]] and [[databases/09-storage-and-page-layout-1|Storage and Page Layout]] in the databases subject. Covers partition storage by hashed partition key, the $1$ MB evaluated page shape, RCU and WCU rounding arithmetic computed by hand on stated sizes, adaptive and burst capacity named honestly as moving service behaviours, item-size discipline against the documented $400$ KB ceiling from lesson 02, and a units-only provisioned against on-demand argument with no currency invented. The page-and-partition framing connects to the former NoSQL reference §2.2 key-value slice, credited in plain text rather than linked because that file is deleted at merge, and corrected where the reference's hash-map picture hides sort-key neighbourhoods and per-partition ceilings. Written-not-run throughout: no Local image was present locally, nothing was pulled, Local bills no capacity units, the partition hash is undisclosed so spreads are Python-modelled in `scripts/diagrams/db_engines_dynamodb.py`, and every unit figure is the documented model asserted before drawing.
