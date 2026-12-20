---
id: 72ed6992-06eb-4c2f-9138-467e2c81ce0b
---

# Indexes

**An index in DynamoDB is a second keyed place where a projected copy of an item can be found by a different key.**

## Before you start
<!-- bite: cd437c3d-c684-4ec6-aa31-15a8461750cb -->

You need:

- the evaluated-versus-returned pricing from [[databases/engines/dynamodb/03-querying|03 — Querying]], where a scan paid $26$ evaluated for $2$ pending orders;
- the theory counterpart: [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]] for what an index trades. This lesson teaches DynamoDB's two index kinds, global and local, and links back instead of repeating B-tree theory, because these indexes are keyed tables, not tree decorations on one table.

**After this lesson you will be able to:**

1. distinguish a global secondary index, a separate table with its own partition key, from a local secondary index, the base partition key with an alternate sort key;
2. place lesson 02's declared `ByStatus` and `ByDish` GSIs and `ByCustomerStatus` LSI on the canonical seed and count their entries;
3. explain sparse indexes, where items lacking the index key attributes are simply absent;
4. apply the rule with no exceptions in this subject: no query without a designed access path.

**How to study it:** for every question, first name the path, then count the entries that path holds. Every count is modelled in Python over the canonical seed; index consistency in Local is flagged verify-on-first-live-run wherever claimed.

## What indexes in DynamoDB are
<!-- bite: 7de0dcee-dfbf-401e-b0bb-d4144a493227 -->

Pending orders and Jollof's orders have no neighbourhood in the base table, so which index shape gives each question a designed path, and what does it charge per write? A global secondary index, GSI, is a separate table with its own partition key and sort key: every base item carrying the index key attributes gets an entry there, and the index answers queries the base table cannot, at eventually consistent reads only. A local secondary index, LSI, stays inside the base table sharing its partition key, offering an alternate sort-key ordering of the same partition, readable strongly. Both are maintained by the service on every write to a covered item, so both charge writes, lesson 06 prices the units, and neither is a free B-tree the engine improvises at query time.

That maintenance contract is the design. An index is a promise that a named question will be answered by a neighbourhood read, paid for on every relevant write whether or not the question is asked today.

## Think of it like this
<!-- bite: 9ce908c1-e8c5-48f5-a9e3-5baf4c2e7c3c -->

Think of the base table as Mama Put's cabinet. A GSI is a second cabinet across the room, organised by a different label, holding photocopies of slips that carry that label. The kitchen board's pending-order cabinet holds a photocopy of each order slip, filed under its status. An LSI is a second set of coloured dividers inside the same customer folder, reordering the same slips by status instead of by order number.

**Where the picture stops working.** Photocopies and dividers sound manual and free. Service-maintained indexes are neither: every order write files its base slip and its photocopies together, a status change re-files them, and an index read in the GSI cabinet may show yesterday's photocopy for a moment, because global indexes read eventually. Worked examples count the copies before admiring the filing.

## Where we stopped
<!-- bite: e33061f6-175b-4574-82e5-18f89c4145cd -->

Lesson 03 left two questions scan-priced: all pending orders, and orders by dish. Lesson 02 already declared the answers at table creation: `ByStatus` and `ByDish` global indexes, plus `ByCustomerStatus` as the local index. This lesson puts the canonical seed's entries into each and counts what the maintenance costs.

## Terms used in this lesson
<!-- bite: 23d1945b-0016-451e-a95a-921ad888b633 -->

1. **Global secondary index**: This is a separate table with its own partition key and sort key. Reads against it are eventually consistent only.
2. **Local secondary index**: This is an alternate sort-key ordering inside the base table, sharing the base partition key. It must be defined at table creation.
3. **Sparse index**: This is an index where items lacking the index key attributes have no entry. Only orders carry `GSI1PK` in this design, so only orders appear in `ByStatus`.
4. **Index entry**: This is one item-shaped record in an index, projected from a base item. One order write creates one base item plus one entry in each covering GSI here.
5. **Projection**: This is the choice of which attributes an index entry carries. `ALL` projected the whole item in lesson 02's creation shape, at the largest write and storage price.
6. **Designed access path**: This is the named key, partition plus sort-key slice or index, that a question is allowed to read. No path, no query.

## 1. The global index: a separate table, eventually consistent
<!-- bite: badd9f71-5882-4a9d-806c-40ebe7a4747c -->

`ByStatus` keys its entries by `GSI1PK` values such as `STATUS#pending`, with sort key `GSI1SK` holding the order's day and number, so the kitchen board's question, what is pending, is one index partition read. `ByDish` keys by `GSI2PK` such as `DISH#1`, so Jollof's order history is one index partition read, worked example 2. Both are separate tables in the service's accounting: their own capacity, their own throttling, their own eventual lag, and a write to an order updates the base item and both index entries together, three modelled item writes for one order, priced in lesson 06. The eventually consistent restriction is absolute for GSIs: no strong read exists against them, so a just-changed status may answer stale from the index while the base table already tells the truth, a lag lesson 07 models and lesson 10's backend must respect.

## 2. The local index: same partition, second ordering
<!-- bite: 11f6500c-4479-4dd7-b9eb-10b6683c8388 -->

`ByCustomerStatus`, the LSI declared in lesson 02, keeps `PK` as `CUSTOMER#1` and sorts that same partition by an alternate attribute sequenced into the sort key, status first, order number second. Ada's ready orders are therefore the slice of her own partition where the alternate sort key begins with the ready prefix, one modelled item, worked example 4. Three LSI facts govern its use. It shares the base partition key exactly, so it can only reorder questions the base partition already groups. It can only be created with the table, because the base table's partitioning is fixed at birth. And its reads can be strongly consistent, the one consistency advantage it holds over every GSI, at the strong price lesson 03 counted.

## 3. Sparse indexes: absence as a feature
<!-- bite: 4a289c9c-20ff-4323-b463-3d1b4008a208 -->

Because only order items carry `GSI1PK` and `GSI2PK` attributes, only orders enter `ByStatus` and `ByDish`. The $5$ customer profiles, $6$ dishes and $7$ payments in the modelled $26$ simply do not exist in those indexes: $8$ entries present, $18$ items absent, worked example 3. Sparsity is the cheapest index design there is, since maintenance and storage follow entries, not base items, and it is controlled by attribute presence, which makes it a modelling decision: put the index key attributes only on the kind the index serves, and the index stays lean by construction. The matching duty is on the writer: an order written without its index attributes is invisible to the board it was meant to feed, a bug lesson 10's idempotent writes must guard by construction.

## 4. The rule: no query without a designed access path
<!-- bite: b7bec42c-e167-4488-a6b5-cfc38e6ca98d -->

Every question in this subject now names its path. Ada's orders: base partition slice. One dish: exact key. My ready orders: LSI slice inside my partition. All pending orders: `ByStatus` partition. Jollof's orders: `ByDish` partition. Anything else, a question nobody designed for, is answered by scan, audit, export or a new index designed in lesson 02's manner, never by pretending a filter on a scan is a path. The rule sounds stern until worked example 5 prices the alternative across the four standing questions: designed paths evaluate $3$, $2$, $3$ and $1$ modelled items where undirected scans evaluate $26$ each time.

## Worked example 1: two global indexes, one order write
<!-- bite: 884b47f1-abea-43bf-aa6e-1aaf639a9cc1 -->

**Formula.** Modelled item writes per order write $=$ base item $(1)$ $+$ covering GSI entries.

**Knowns:** an order carries both `GSI1PK` for `ByStatus` and `GSI2PK` for `ByDish`, with projection `ALL` declared in lesson 02. It carries no LSI sort attribute beyond its status sequence.

**Want:** modelled item writes for one order put $= ?$

## Worked example 1 continued: two global indexes, one order write
<!-- bite: b7f87b24-5b96-411a-8f44-822d696c341a -->

**Put in the values:**

$$\begin{aligned}
\text{modelled writes} &= 1 + 2 &&\text{base plus two GSI entries} \\
&= 3 &&\text{result}
\end{aligned}$$

One order put is $\mathbf{3}$ modelled item writes: the base order item and its entries in `ByStatus` and `ByDish`. That triple is the standing price of the two designed paths, charged on every order creation and again, in entry form, on every status change the board must see. Lesson 06 turns writes into units; the count here is the shape of the bill.

![A global index as a separate modelled table beside a local index sharing the base partition.](images/dy-04-gsi-vs-lsi.svg)

## Worked example 2: Jollof's orders through ByDish
<!-- bite: 6335f48d-5762-40d6-8aa2-dceef0bd0eb8 -->

**Formula.** Index partition items $=$ base orders carrying `GSI2PK` equal to `DISH#1`. Live takings $=$ their totals minus the cancelled one.

**Knowns:** orders $1$, $3$ and $6$ name dish $1$, totals $3000$, $4500$, $1500$, order $6$ cancelled. Dish $3$, Pounded yam and egusi, has no orders.

**Want:** items returned for `DISH#1`, and live takings $= ?$

## Worked example 2 continued: Jollof's orders through ByDish
<!-- bite: fcd6457a-1adc-45da-9ea7-76d3c9c62c66 -->

**Put in the values:**

$$\begin{aligned}
\text{returned} &= 3 &&\text{orders 1, 3, 6 in the index partition} \\
\text{all takings} &= 3000 + 4500 + 1500 &&\text{add the three} \\
&= 9000 &&\text{result} \\
\text{live takings} &= 9000 - 1500 &&\text{remove cancelled order 6} \\
&= 7500 &&\text{result}
\end{aligned}$$

The `ByDish` partition for `DISH#1` returns $\mathbf{3}$ items with live takings $\mathbf{7500}$, and the partition for `DISH#3` returns $\mathbf{0}$, the unavailable dish honestly empty rather than scan-discovered empty. The index read is eventually consistent, so a brand-new Jollof order may be missing from this answer inside the lag window lesson 07 models; the base partition `CUSTOMER#` route remains the strong witness.

![GSI ByDish partition for Jollof returning three orders with live takings of 7500.](images/dy-04-bydish-gsi.svg)

## Worked example 3: sparsity counted
<!-- bite: 881210af-6b6a-4999-918d-9b0e3f0feee1 -->

**Formula.** Index entries $=$ base items carrying the index key attributes. Absent $=$ base items $-$ entries.

**Knowns:** the base table models $26$ items. Only the $8$ order items carry `GSI1PK`; profiles, dishes and payments do not.

**Want:** `ByStatus` entries and absent items $= ?$

## Worked example 3 continued: sparsity counted
<!-- bite: 09b96e7a-8fc6-4e44-9ad6-15bf1b385be5 -->

**Put in the values:**

$$\begin{aligned}
\text{entries} &= 8 &&\text{order items only} \\
\text{absent} &= 26 - 8 &&\text{subtract entries from base items} \\
&= 18 &&\text{result}
\end{aligned}$$

`ByStatus` holds $\mathbf{8}$ modelled entries and $\mathbf{18}$ base items are absent from it, the $5$ profiles, $6$ dishes and $7$ payments. Sparse maintenance is why the board's index costs one entry per order rather than one per item in the table, and why putting `GSI1PK` on a dish item by accident would be a design bug with a write bill attached.

![Sparse ByStatus index holding 8 order entries with 18 base items absent.](images/dy-04-sparse-gsi.svg)

## Worked example 4: Ada's ready orders through the local index
<!-- bite: 4ce48bfa-cc84-4908-9acd-e34f29b58d67 -->

**Formula.** LSI slice items $=$ items in partition `CUSTOMER#1` whose alternate sort key carries the ready status prefix.

**Knowns:** Ada's orders are $1$ ready, $2$ collected and $8$ collected. The LSI shares partition `CUSTOMER#1` and can be read strongly, unlike the GSIs.

**Want:** items returned for Ada, ready $= ?$

## Worked example 4 continued: Ada's ready orders through the local index
<!-- bite: 108a7025-c37c-41fd-a1cb-6ff8f8dd7925 -->

**Put in the values:**

$$\begin{aligned}
\text{Ada orders} &= 3 &&\text{orders 1, 2, 8 modelled} \\
\text{ready among them} &= 1 &&\text{order 1 only} \\
\text{returned} &= 1 &&\text{result}
\end{aligned}$$

The local slice returns $\mathbf{1}$ item, order $1$, evaluated inside Ada's own partition with a strong read available. Compare the paths honestly: the LSI answers a within-partition ordering question strongly and cheaply, but it cannot answer all ready orders across customers, because its partition key is still the customer. That boundary is not a flaw; it is the definition of local.

![Local index defined at creation sharing CUSTOMER# partition keys with an alternate status sort.](images/dy-04-lsi-at-creation.svg)

## Worked example 5: four questions, four designed evaluations
<!-- bite: 57d34d54-a0c9-4f1d-b572-c13ee9ab62a5 -->

**Formula.** Designed evaluations $=$ sum of the modelled slice sizes for the four standing questions.

**Knowns:** Ada's orders evaluate $3$ on the base partition. All pending evaluate $2$ on `ByStatus`. Jollof's orders evaluate $3$ on `ByDish`. Ada's ready orders evaluate $1$ on the LSI.

**Want:** total designed evaluations, against four scans $= ?$

## Worked example 5 continued: four questions, four designed evaluations
<!-- bite: 82365b1b-30b3-4e1a-a028-f2291f1ebdbb -->

**Put in the values:**

$$\begin{aligned}
\text{designed total} &= 3 + 2 + 3 + 1 &&\text{add the four slices} \\
&= 9 &&\text{result} \\
\text{four scans} &= 4 \times 26 &&\text{each scan the whole table} \\
&= 104 &&\text{result}
\end{aligned}$$

Designed paths evaluate $\mathbf{9}$ modelled items across the four questions against $\mathbf{104}$ for four scans, $26$ each. The indexes charge $3$ modelled writes per order from worked example 1 to buy that $95$ item saving per four-question round, $104 - 9 = \mathbf{95}$. Whether the trade pays is arithmetic per workload, and lesson 06 prices both sides in units; the rule exists so the trade is made once, in design, instead of nightly, in scans.

![Four standing questions naming their designed paths against the undirected scan alternative.](images/dy-04-access-path-rule.svg)

## Common pitfalls
<!-- bite: 44c7905e-ce60-49ce-97f3-e2f765693d9c -->

1. **Asking a GSI for freshness.** Global indexes read eventually, with no strong option. A stale board answer inside the lag window is the contract, not a bug to retry against.
2. **Promising an LSI after creation.** It shares the base partition and alternate sort key fixed at birth. A later need means a new table copy or a GSI, lesson 02's declare-now habit.
3. **Indexing everything, sparsely nothing.** Projection `ALL` on two GSIs already triples order writes in the model. Index keys on non-order items would grow entries from $8$ toward $26$ for no question's benefit.
4. **Forgetting index attributes on write.** An order without `GSI1PK` is absent from `ByStatus` by sparsity's own rule. Writers must stamp index keys by construction, lesson 10.
5. **Reading an index as the record.** Index entries are projected copies. When base and index disagree inside the lag, the base item wins, the same discipline as cache lanes elsewhere in the vault.
6. **Claiming Local proved index consistency.** GSI behaviour in Local is flagged verify-on-first-live-run in this subject; the eventually-only rule taught here is the service shape.

## Limits: where these indexes bend
<!-- bite: 198baa7f-f48d-45c9-a15e-d5bee95a7ef9 -->

- **GSI reads lag, LSI questions stay home.** Global reach with eventual answers, or local reach with strong answers: every index choice in this subject is that trade restated.
- **Write amplification is standing, not occasional.** Three modelled writes per order at this design's projection, every order, before capacity units enter in lesson 06.
- **Indexes cannot answer undreamed questions.** A new question with no designed path gets a scan, an export or a new index after design argument, in that order of shame.
- **Limits per table are service-side.** Index counts and key limits taught here are the documented shapes for the production target; Local's enforcement is queued live.

## Check your understanding
<!-- bite: 201b54f8-b929-4162-9809-049d1bde9f27 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c182ff4a" -->
   Which index can answer "all pending orders across customers"?

   - [ ] The local index on the customer partition
   - [x] The `ByStatus` global secondary index
   - [ ] The base table sort key
   - [ ] A scan with a filter, by definition a designed path

   <details><summary>Answer</summary>

   The GSI, whose partition key is status across the whole table. The LSI still groups by customer, and a scan is precisely the undesigned path the rule forbids, worked example 5.
   </details>

2. <!-- q: mcq id="66185705" -->
   Why does `ByStatus` hold $8$ entries rather than $26$?

   - [ ] The service samples one item in three
   - [x] It is sparse: only order items carry `GSI1PK`, so only orders have entries
   - [ ] Payments are stored in the index instead
   - [ ] Projection ALL excludes non-orders automatically

   <details><summary>Answer</summary>

   Sparsity by attribute presence. $26 - 8 = 18$ modelled items lack the key attributes and are absent, worked example 3.
   </details>

3. <!-- q: mcq id="48fe6f4d" -->
   A status change on order $3$ must appear on the kitchen board. What confirms the board's copy immediately?

   - [ ] A strongly consistent read of `ByStatus`
   - [x] Nothing in the GSI; read the base item for the strong truth while the index catches up
   - [ ] Re-creating the GSI
   - [ ] The LSI, which spans all customers

   <details><summary>Answer</summary>

   The base item. GSIs are eventually consistent only, section 1, so the board treats its index answer as near-current and the base partition as the witness of record.
   </details>

4. <!-- q: mcq id="1f8f0f3d" -->
   Six months in, you need Ada's orders by status sorted differently and wish you had declared more indexes. What is true of the LSI wish?

   - [ ] LSIs can be added to a live table freely
   - [x] A new LSI cannot be added after creation; a new table copy or a GSI is the route
   - [ ] Local will add it automatically on restart
   - [ ] The sort key can be redefined in place

   <details><summary>Answer</summary>

   Creation-time is the LSI rule, section 2. GSIs, as separate tables, can be added later; the local sharing of the base partition is fixed at the table's birth.
   </details>

5. <!-- q: mcq id="41fb1c5d" -->
   An order write in this design costs how many modelled item writes, and why?

   - [ ] $1$, indexes are read-only decorations
   - [ ] $2$, base plus one index
   - [x] $3$, base item plus `ByStatus` and `ByDish` entries
   - [ ] $26$, every item is rewritten

   <details><summary>Answer</summary>

   Three, worked example 1: $1 + 2 = \mathbf{3}$. That standing triple is the price of the two designed paths the board and the dish history read.
   </details>

## Check your understanding: worked problems
<!-- bite: f7658026-8a28-4f64-bca9-74448561be71 -->

Fresh status counts, same methods. Exact answers are modelled over the canonical seed.

1. <!-- q: exact id="5778c5f4" answer="2" -->
   How many entries sit in the `ByStatus` partition for `STATUS#pending`?

   <details><summary>Answer</summary>

   2: orders $3$ and $7$ are pending, so the partition returns $\mathbf{2}$ items, worked example 5's slice in isolation.
   </details>

2. <!-- q: exact id="3e173fe5" answer="18" -->
   The base table models $26$ items and `ByDish` is sparse over orders only. How many items are absent from `ByDish`?

   <details><summary>Answer</summary>

   18: $26 - 8 = \mathbf{18}$, worked example 3's subtraction, orders being the $8$ present entries.
   </details>

3. <!-- q: open id="0de0b723" -->
   A new order for Moi moi is placed. Using this design's projection and index set, state its modelled item writes and name each one.

   <details><summary>Answer</summary>

   Model answer: $\mathbf{3}$ writes, the base order item in its customer partition plus its `ByStatus` entry and its `ByDish` entry for `DISH#6`, worked example 1. The payment put that follows is a separate base item with no GSI attributes, adding $1$ more base write and no index entries.
   </details>

4. <!-- q: open id="87cb4655" -->
   The kitchen board refreshes the pending question $10$ times an hour. Compare modelled evaluated items for $10$ board reads by `ByStatus` against $10$ scans.

   <details><summary>Answer</summary>

   Model answer: by index $10 \times 2 = \mathbf{20}$ evaluated; by scan $10 \times 26 = \mathbf{260}$ evaluated; saving $260 - 20 = \mathbf{240}$ modelled items per hour, worked example 5 at board frequency. The index's $3$-write cost per order is paid once per order, not per refresh.
   </details>

## Practice: file the seed into its indexes
<!-- bite: 25f2036b-d448-47d8-b40f-4e9619d5f9a4 -->

1. List the $8$ `ByStatus` entries by status partition and check the counts $2$, $3$, $2$, $1$ across ready, collected, pending and cancelled.
2. List the `ByDish` partition for `DISH#4`, Suya platter, and state its orders and live takings.
3. Write Ada's LSI slice for collected orders and state the strong-read option that GSIs lack.
4. For a hypothetical new question, marketplace takings by city, state whether a designed path exists in this table and, if not, which of the three honest routes you would take: scan, export, or new index.

**Done when** your status partitions sum to $8$, Suya's partition names its $2$ orders totalling $6000$ live, Ada's collected slice returns $2$ items, and the city question is refused a path with a reason.

## Before moving on
<!-- bite: c9e982b3-3470-4fbe-8c5c-8fd507098c80 -->

You are ready for the next note when you can, without looking:

- recite GSI against LSI on partition key, timing and consistency in one breath each;
- count sparse entries from attribute presence;
- state the no-query-without-a-designed-path rule and its $9$ against $104$ modelled argument.

**Recap:** global indexes buy cross-partition questions as separate eventually consistent tables; the local index buys a strong within-partition reordering fixed at creation; sparsity keeps both lean; and every write pays the index maintenance the design promised.

**Previous:** [[databases/engines/dynamodb/03-querying|03 — Querying]].

**Next:** [[databases/engines/dynamodb/05-transactions-and-concurrency|05 — Transactions and Concurrency]]. Reads are designed; now writes must be safe together, with conditions and optimistic locking guarding the portions take.

## Related
<!-- bite: ec78686c-0159-4e12-830e-f23497491d0c -->

- Theory counterpart: [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]].
- Access paths priced: [[databases/engines/dynamodb/03-querying|03 — Querying]].
- Subject home: [[databases/engines/dynamodb/index|DynamoDB]].

## About this lesson
<!-- bite: 9f104a7a-8e89-4978-92f7-510781b7e794 -->

**Level:** Intermediate. Lesson 04 of the DynamoDB subject, after [[databases/engines/dynamodb/03-querying|03 — Querying]] and [[databases/12-b-trees-and-indexes-1/index|B-Trees and Indexes]] in the databases subject. Covers GSIs as separate eventually consistent tables, the LSI as a creation-time alternate sort ordering with strong reads, sparse indexes by attribute presence, projection `ALL` at triple modelled order-write cost, and the designed-access-path rule, all counted on the canonical seed. The key-lookup framing is folded from the former NoSQL reference §2.2 and its §8.2 slice, credited in plain text rather than linked because that file is deleted at merge; the §8.2 framing of DynamoDB as the larger-than-RAM key lookup is corrected in-lesson, since the indexes here answer designed neighbourhood questions, not memory-size leftovers. Written-not-run throughout: no Local image was present locally, nothing was pulled or installed, and GSI consistency, LSI behaviour and index limits in Local are flagged verify-on-first-live-run wherever claimed. Entry counts are Python-modelled in `scripts/diagrams/db_engines_dynamodb.py` and asserted before drawing.
