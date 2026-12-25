---
id: bfa676b0-e5c5-4c77-b2c3-d912eaa5f39a
---

# How It Stores Data 2: Capacity Units and Partitions, Worked

**A capacity unit is DynamoDB's unit of read or write work, rounded up per item, so every real read and write can be priced in them.**

## Before you start
<!-- bite: 8ef635ab-e151-4392-ba20-b50db442a1ef -->

You should have read [[databases/engines/dynamodb/10-how-it-stores-data-1|10 — How It Stores Data 1: Capacity Units and Partitions]], which covered capacity units, partitions, hot partitions, adaptive capacity, and provisioned against on-demand. This lesson carries straight on from it.

## What capacity units are
<!-- bite: 4863b830-5c69-4e76-9fb0-d60e72baf900 -->

How It Stores Data 1 gave you the unit rules and partitions. How many units does each real read and write cost?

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

The table is $(1, 0.5)$, $(2, 1)$ and $(3, 1.5)$ RCU for $3$, $5$ and $9$ KB: rounding up is the whole trick, and a $4.1$ KB item costs what a $9$ KB-rounding neighbour does at the block boundary. Item-size discipline in [[databases/engines/dynamodb/02-modelling-the-data-1|lesson 02]] was not tidiness; it is this ceiling, charged per item per read.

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

Writes cost $\mathbf{1}$, $\mathbf{1}$ and $\mathbf{3}$ WCU respectively. Note the asymmetry with reads: write rounding is per single kilobyte, so a lean order item and a bloated one part company faster on writes than reads. [[databases/engines/dynamodb/06-indexes-1|Lesson 06]]'s triple write per order, base plus two index entries, pays this rounding three times per order, which is the unit-level restatement of its item count.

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

Ada's designed query costs $\mathbf{3}$ RCU strong or $\mathbf{1.5}$ eventual; the scan costs $\mathbf{26}$ or $\mathbf{13}$ at these stated sizes. [[databases/engines/dynamodb/04-querying-1|Lesson 04]]'s evaluated-item ratio becomes a bill ratio here, and the designed path's saving is $26 - 3 = \mathbf{23}$ strong RCU on this pair of stated sizes. Change the stated sizes and the units move; the evaluated split from [[databases/engines/dynamodb/04-querying-1|lesson 04]] never does.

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

A page holds $\mathbf{341}$ stated $3$ KB items or $\mathbf{10}$ stated $100$ KB items before a continuation key is owed. Pagination is therefore a size phenomenon before it is a count phenomenon: fat items page quickly in partitions that look small by count. Code reading neighbourhoods must loop on the continuation key, [[databases/engines/dynamodb/16-from-a-backend-1|lesson 16]] carries the shape, because one call returning a partial slice silently is the failure this arithmetic predicts.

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

Provisioned shape: $\mathbf{36000}$ units bought for the hour whether used or idle, peaks above $10$ per second throttled subject to burst and adaptive smoothing. On-demand shape in the same model: only units used are counted, the lunch spike included, at on-demand's different per-unit price, which this lesson deliberately does not price in currency. The argument is the shape: steady baselines provision cheaper per used unit, spiky workloads pay the spike premium and sleep through quiet nights unbilled. [[databases/engines/dynamodb/14-operating-it-1|Lesson 14]] turns the signals for switching into alarms.

![Provisioned steady units against on-demand spike shape with no currency claimed.](images/dy-06-provisioned-vs-ondemand.svg)

## Common pitfalls
<!-- bite: f45bf2e5-04bd-4801-8e2f-0eafceb12586 -->

1. **Rounding down in your head.** Ceilings are the rule: $5$ KB reads as $2$ blocks, $2.5$ KB writes as $3$. Budgets built on exact division underbuy by the fractions.
2. **Pricing returned instead of evaluated.** [[databases/engines/dynamodb/04-querying-1|Lesson 04]]'s filter split returns as a unit split here. A $1$-returned query over $3$ evaluated at $3$ KB costs the $3$.
3. **Treating adaptive capacity as a dial.** It is a service smoothing behaviour with moving constants. Designs that need its exact window are designs that will throttle surprised.
4. **Quoting the modelled hash as AWS partitioning.** The $3$, $6$, $8$, $9$ spread is Python md5 over $26$ items into $4$ modelled partitions. The service hash is undisclosed; the shape transfers, the numbers do not.
5. **Forgetting the page in code.** One call, one page, continuation owed. Truncated neighbourhoods look like complete answers until the day they are not, worked example 4.
6. **Inventing currency to settle provisioned against on-demand.** Unit shapes argue the decision; prices are region- and time-shaped and belong to a real bill, section 4.

## Limits: where this storage story bends
<!-- bite: c1e3a1ad-20c4-41ea-8ee1-8873422b35af -->

- **Unit constants are documented shapes, queued live.** RCU and WCU rounding, the $1$ MB page and transactional doubling are taught as the service target; Local bills nothing, and first live verification belongs on the real service shapes when a learner has an account, never from these pages.
- **Item size accounting is the service's.** Stated sizes and [[databases/engines/dynamodb/02-modelling-the-data-1|lesson 02]]'s name-plus-value model teach rounding scale. Exact billed bytes for a given item are the service's computation, confirmed live.
- **Partition ceilings and smoothing windows move.** Named behaviours, modelled abstractly, constants queued. [[databases/engines/dynamodb/14-operating-it-1|Lesson 14]] monitors effects, not constants.
- **On-demand has its own ceilings.** Peak shapes above modelled rates meet service-side limits of their own over ramp windows; the shape argument survives, the spike is not infinite. Verify live before a launch depends on it.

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

**Previous:** [[databases/engines/dynamodb/10-how-it-stores-data-1|10 — How It Stores Data 1: Capacity Units and Partitions]].

**Next:** [[databases/engines/dynamodb/12-replication-and-scaling|12 — Replication and Scaling]]. The single-table service story grows to AWS scale: how partitioning spreads load, streams publish the change feed, and Global Tables replicate, modelled and labelled service-only where Local cannot follow.

## Related
<!-- bite: a7edaedf-269b-4a0f-a80a-cbc86a330e5f -->
- Previous: [[databases/engines/dynamodb/10-how-it-stores-data-1|10 — How It Stores Data 1: Capacity Units and Partitions]] — capacity units, partitions, hot partitions, adaptive capacity, and provisioned against on-demand.

- Theory counterpart: [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]].
- Units spent by design choices: [[databases/engines/dynamodb/06-indexes-1|06 — Indexes 1: Global, Local and Sparse Indexes]].
- Subject home: [[databases/engines/dynamodb/index|DynamoDB]].

## About this lesson
<!-- bite: 4e7549f9-78b8-4a16-ab69-f6a846a2dd3c -->

**Level:** Intermediate. Part of the DynamoDB subject, part 2 of 2 on how it stores data, after [[databases/engines/dynamodb/08-transactions-and-concurrency-1|08 — Transactions and Concurrency 1: Transactions, Conditions and Versions]] and [[databases/09-storage-and-page-layout-1|Storage and Page Layout]] in the databases subject. Covers partition storage by hashed partition key, the $1$ MB evaluated page shape, RCU and WCU rounding arithmetic computed by hand on stated sizes, adaptive and burst capacity named honestly as moving service behaviours, item-size discipline against the documented $400$ KB ceiling from [[databases/engines/dynamodb/02-modelling-the-data-1|lesson 02]], and a units-only provisioned against on-demand argument with no currency invented. The page-and-partition framing connects to the former NoSQL reference §2.2 key-value slice, credited in plain text rather than linked because that file is deleted at merge, and corrected where the reference's hash-map picture hides sort-key neighbourhoods and per-partition ceilings. Written-not-run throughout: no Local image was present locally, nothing was pulled, Local bills no capacity units, the partition hash is undisclosed so spreads are Python-modelled in `scripts/diagrams/db_engines_dynamodb.py`, and every unit figure is the documented model asserted before drawing.
