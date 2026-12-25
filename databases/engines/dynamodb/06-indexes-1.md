---
id: de6e5235-c081-4848-9f1a-6b1e70c3bb42
---

# Indexes 1: Global, Local and Sparse Indexes

**An index in DynamoDB is a second keyed place where a projected copy of an item can be found by a different key.**

## Before you start
<!-- bite: 68386f9f-52de-4d8d-b9bb-d0957f9f5b18 -->

You need:

- the evaluated-versus-returned pricing from [[databases/engines/dynamodb/04-querying-1|04 — Querying 1: GetItem, Query, Scan and Consistency]], where a scan paid $26$ evaluated for $2$ pending orders;
- the theory counterpart: [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]] for what an index trades. This lesson teaches DynamoDB's two index kinds, global and local, and links back instead of repeating B-tree theory, because these indexes are keyed tables, not tree decorations on one table.

**After this lesson you will be able to:**

1. distinguish a global secondary index, a separate table with its own partition key, from a local secondary index, the base partition key with an alternate sort key;
2. place [[databases/engines/dynamodb/02-modelling-the-data-1|lesson 02]]'s declared `ByStatus` and `ByDish` GSIs and `ByCustomerStatus` LSI on the canonical seed and count their entries;
3. explain sparse indexes, where items lacking the index key attributes are simply absent;
4. apply the rule with no exceptions in this subject: no query without a designed access path.

**How to study it:** for every question, first name the path, then count the entries that path holds. Every count is modelled in Python over the canonical seed; index consistency in Local is flagged verify-on-first-live-run wherever claimed.

## What indexes in DynamoDB are
<!-- bite: 7de0dcee-dfbf-401e-b0bb-d4144a493227 -->

Pending orders and Jollof's orders have no neighbourhood in the base table, so which index shape gives each question a designed path, and what does it charge per write? A global secondary index, GSI, is a separate table with its own partition key and sort key: every base item carrying the index key attributes gets an entry there, and the index answers queries the base table cannot, at eventually consistent reads only. A local secondary index, LSI, stays inside the base table sharing its partition key, offering an alternate sort-key ordering of the same partition, readable strongly. Both are maintained by the service on every write to a covered item, so both charge writes, [[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]] prices the units, and neither is a free B-tree the engine improvises at query time.

That maintenance contract is the design. An index is a promise that a named question will be answered by a neighbourhood read, paid for on every relevant write whether or not the question is asked today.

## Think of it like this
<!-- bite: 9ce908c1-e8c5-48f5-a9e3-5baf4c2e7c3c -->

Think of the base table as Mama Put's cabinet. A GSI is a second cabinet across the room, organised by a different label, holding photocopies of slips that carry that label. The kitchen board's pending-order cabinet holds a photocopy of each order slip, filed under its status. An LSI is a second set of coloured dividers inside the same customer folder, reordering the same slips by status instead of by order number.

**Where the picture stops working.** Photocopies and dividers sound manual and free. Service-maintained indexes are neither: every order write files its base slip and its photocopies together, a status change re-files them, and an index read in the GSI cabinet may show yesterday's photocopy for a moment, because global indexes read eventually. Worked examples count the copies before admiring the filing.

## Where we stopped
<!-- bite: e33061f6-175b-4574-82e5-18f89c4145cd -->

[[databases/engines/dynamodb/04-querying-1|Lesson 04]] left two questions scan-priced: all pending orders, and orders by dish. [[databases/engines/dynamodb/02-modelling-the-data-1|Lesson 02]] already declared the answers at table creation: `ByStatus` and `ByDish` global indexes, plus `ByCustomerStatus` as the local index. This lesson puts the canonical seed's entries into each and counts what the maintenance costs.

## Terms used in this lesson
<!-- bite: 23d1945b-0016-451e-a95a-921ad888b633 -->

1. **Global secondary index**: This is a separate table with its own partition key and sort key. Reads against it are eventually consistent only.
2. **Local secondary index**: This is an alternate sort-key ordering inside the base table, sharing the base partition key. It must be defined at table creation.
3. **Sparse index**: This is an index where items lacking the index key attributes have no entry. Only orders carry `GSI1PK` in this design, so only orders appear in `ByStatus`.
4. **Index entry**: This is one item-shaped record in an index, projected from a base item. One order write creates one base item plus one entry in each covering GSI here.
5. **Projection**: This is the choice of which attributes an index entry carries. `ALL` projected the whole item in [[databases/engines/dynamodb/02-modelling-the-data-1|lesson 02]]'s creation shape, at the largest write and storage price.
6. **Designed access path**: This is the named key, partition plus sort-key slice or index, that a question is allowed to read. No path, no query.

## 1. The global index: a separate table, eventually consistent
<!-- bite: badd9f71-5882-4a9d-806c-40ebe7a4747c -->

`ByStatus` keys its entries by `GSI1PK` values such as `STATUS#pending`, with sort key `GSI1SK` holding the order's day and number, so the kitchen board's question, what is pending, is one index partition read. `ByDish` keys by `GSI2PK` such as `DISH#1`, so Jollof's order history is one index partition read, worked example 2. Both are separate tables in the service's accounting: their own capacity, their own throttling, their own eventual lag, and a write to an order updates the base item and both index entries together, three modelled item writes for one order, priced in [[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]]. The eventually consistent restriction is absolute for GSIs: no strong read exists against them, so a just-changed status may answer stale from the index while the base table already tells the truth, a lag [[databases/engines/dynamodb/12-replication-and-scaling|lesson 12]] models and [[databases/engines/dynamodb/16-from-a-backend-1|lesson 16]]'s backend must respect.

## 2. The local index: same partition, second ordering
<!-- bite: 11f6500c-4479-4dd7-b9eb-10b6683c8388 -->

`ByCustomerStatus`, the LSI declared in [[databases/engines/dynamodb/02-modelling-the-data-1|lesson 02]], keeps `PK` as `CUSTOMER#1` and sorts that same partition by an alternate attribute sequenced into the sort key, status first, order number second. Ada's ready orders are therefore the slice of her own partition where the alternate sort key begins with the ready prefix, one modelled item, worked example 4. Three LSI facts govern its use. It shares the base partition key exactly, so it can only reorder questions the base partition already groups. It can only be created with the table, because the base table's partitioning is fixed at birth. And its reads can be strongly consistent, the one consistency advantage it holds over every GSI, at the strong price [[databases/engines/dynamodb/04-querying-1|lesson 04]] counted.

## 3. Sparse indexes: absence as a feature
<!-- bite: 4a289c9c-20ff-4323-b463-3d1b4008a208 -->

Because only order items carry `GSI1PK` and `GSI2PK` attributes, only orders enter `ByStatus` and `ByDish`. The $5$ customer profiles, $6$ dishes and $7$ payments in the modelled $26$ simply do not exist in those indexes: $8$ entries present, $18$ items absent, worked example 3. Sparsity is the cheapest index design there is, since maintenance and storage follow entries, not base items, and it is controlled by attribute presence, which makes it a modelling decision: put the index key attributes only on the kind the index serves, and the index stays lean by construction. The matching duty is on the writer: an order written without its index attributes is invisible to the board it was meant to feed, a bug [[databases/engines/dynamodb/16-from-a-backend-1|lesson 16]]'s idempotent writes must guard by construction.

## 4. The rule: no query without a designed access path
<!-- bite: b7bec42c-e167-4488-a6b5-cfc38e6ca98d -->

Every question in this subject now names its path. Ada's orders: base partition slice. One dish: exact key. My ready orders: LSI slice inside my partition. All pending orders: `ByStatus` partition. Jollof's orders: `ByDish` partition. Anything else, a question nobody designed for, is answered by scan, audit, export or a new index designed in [[databases/engines/dynamodb/02-modelling-the-data-1|lesson 02]]'s manner, never by pretending a filter on a scan is a path. The rule sounds stern until worked example 5 prices the alternative across the four standing questions: designed paths evaluate $3$, $2$, $3$ and $1$ modelled items where undirected scans evaluate $26$ each time.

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

## Before moving on
<!-- bite: c160827e-7100-42c3-b539-1a915dcb2a17 -->

You can choose a global, local or sparse index for a question. **Next:** [[databases/engines/dynamodb/07-indexes-2|07 — Indexes 2: Global, Local and Sparse Indexes, Worked]], which counts each one: writes, reads, sparsity, and four questions given their access paths.

## Related
<!-- bite: 491c2165-a3f5-4edd-8f9f-f46157f97fa7 -->

- Theory counterpart: [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]].
- Access paths priced: [[databases/engines/dynamodb/04-querying-1|04 — Querying 1: GetItem, Query, Scan and Consistency]].
- Subject home: [[databases/engines/dynamodb/index|DynamoDB]].

## About this lesson
<!-- bite: 959878f5-19cc-4868-8f0a-a01e14825e3c -->

**Level:** Intermediate. Part of the DynamoDB subject, part 1 of 2 on indexes, after [[databases/engines/dynamodb/04-querying-1|04 — Querying 1: GetItem, Query, Scan and Consistency]] and [[databases/12-b-trees-and-indexes-1/index|B-Trees and Indexes]] in the databases subject. Covers GSIs as separate eventually consistent tables, the LSI as a creation-time alternate sort ordering with strong reads, sparse indexes by attribute presence, projection `ALL` at triple modelled order-write cost, and the designed-access-path rule, all counted on the canonical seed. The key-lookup framing is folded from the former NoSQL reference §2.2 and its §8.2 slice, credited in plain text rather than linked because that file is deleted at merge; the §8.2 framing of DynamoDB as the larger-than-RAM key lookup is corrected in-lesson, since the indexes here answer designed neighbourhood questions, not memory-size leftovers. Written-not-run throughout: no Local image was present locally, nothing was pulled or installed, and GSI consistency, LSI behaviour and index limits in Local are flagged verify-on-first-live-run wherever claimed. Entry counts are Python-modelled in `scripts/diagrams/db_engines_dynamodb.py` and asserted before drawing.
