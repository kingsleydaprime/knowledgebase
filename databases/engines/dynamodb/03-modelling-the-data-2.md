---
id: 83a90e40-b40f-4931-9ba9-844754a1beb0
---

# Modelling the Data 2: One Table from Four Questions, Worked

**The worked model is the one DynamoDB table built from four questions, filled with real items and read by each question in turn.**

## Before you start
<!-- bite: 9624ae77-8748-4464-9c59-36eadf8090ab -->

You should have read [[databases/engines/dynamodb/02-modelling-the-data-1|02 — Modelling the Data 1: One Table from Four Questions]], which covered designing one table from its access questions, and the 400 KB item limit. This lesson carries straight on from it.

## What the worked model is
<!-- bite: afc62df8-56d5-4999-addf-5baddf3d1036 -->

Modelling the Data 1 designed one table from four questions. What does that table hold, and how do the questions read it?

## Worked example 1: counting the single table
<!-- bite: a919092a-32e9-42f3-86f2-5d37ffb687b8 -->

**Formula.** Base items $=$ customer profiles $+$ dishes $+$ orders $+$ payments.

**Knowns:** canonical seed counts are $5$ customers, $6$ dishes, $8$ orders and $7$ payments. One item per canonical record in this design.

**Want:** base items in the one table $= ?$

## Worked example 1 continued: counting the single table
<!-- bite: 7b76ddd7-8d28-4bb1-9032-360c3d161dff -->

**Put in the values:**

$$\begin{aligned}
\text{base items} &= 5 + 6 + 8 + 7 &&\text{add the four kinds} \\
&= 26 &&\text{result}
\end{aligned}$$

The model holds $\mathbf{26}$ base items: $5$ customer profiles, $6$ dishes, $8$ orders and $7$ payments. Every later lesson prices reads and writes against this $26$, and a design that adds a copy must say so in its count, as [[databases/engines/dynamodb/06-indexes-1|lesson 06]]'s sparse indexes do.

![One DynamoDB table holding 26 modelled items across customers, dishes, orders and payments.](images/dy-02-single-table-map.svg)

## Worked example 2: Ada's partition, read in sort-key order
<!-- bite: af95c3b7-bc4c-41ed-88a1-6ed413ec3500 -->

**Formula.** Items in partition `CUSTOMER#1` $=$ profile items with that key $(1)$ $+$ order items with that key.

**Knowns:** Ada is customer $1$. Her canonical orders are $1$, $2$ and $8$, all carrying `PK` `CUSTOMER#1` with sort keys `ORDER#1`, `ORDER#2` and `ORDER#8`.

**Want:** items in Ada's partition, and her live takings $= ?$

## Worked example 2 continued: Ada's partition, read in sort-key order
<!-- bite: 3ef50c0b-54eb-4058-8357-6ffcc1104e69 -->

**Put in the values:**

$$\begin{aligned}
\text{partition items} &= 1 + 3 &&\text{profile plus orders 1, 2, 8} \\
&= 4 &&\text{result} \\
\text{Ada live takings} &= 3000 + 2000 + 3600 &&\text{her three totals, all live} \\
&= 8600 &&\text{result}
\end{aligned}$$

Ada's partition holds $\mathbf{4}$ items, and a sort-key prefix read for `ORDER#` returns her $3$ orders in stored sort-key order, live takings $\mathbf{8600}$. No sorting step exists in the read: the partition was built sorted, which is the whole dividend of designing the sort key. Chioma's partition is the same shape with $4$ items and orders $4$, $5$, $7$; Musa's holds only cancelled order $6$; Ngozi's holds her profile and no orders at all.

![Ada partition CUSTOMER#1 holding her profile and orders 1, 2 and 8 in sort-key order.](images/dy-02-ada-partition.svg)

## Worked example 3: Jollof's adjacency, priced in orders
<!-- bite: 654fb356-66d2-4a9f-bc32-9d2daa0c4f74 -->

**Formula.** Orders naming `DISH#1` $=$ canonical orders whose dish is $1$. Live takings for the dish $=$ those totals minus cancelled ones.

**Knowns:** orders $1$, $3$ and $6$ name dish $1$, totalling $3000$, $4500$ and $1500$. Order $6$ is cancelled.

**Want:** Jollof order count, all-takings and live takings $= ?$

## Worked example 3 continued: Jollof's adjacency, priced in orders
<!-- bite: c0d02ac9-ae1b-4aad-9314-8a5e0d2fe7e6 -->

**Put in the values:**

$$\begin{aligned}
\text{all takings} &= 3000 + 4500 + 1500 &&\text{add the three orders} \\
&= 9000 &&\text{result} \\
\text{live takings} &= 9000 - 1500 &&\text{remove cancelled order 6} \\
&= 7500 &&\text{result}
\end{aligned}$$

Jollof joins $\mathbf{3}$ orders totalling $\mathbf{9000}$, live $\mathbf{7500}$ once cancelled order $6$ is removed, the same live figure the Redis leaderboard modelled from the other side. In this lesson that adjacency is a fact stored on each order item; [[databases/engines/dynamodb/06-indexes-1|lesson 06]] turns it into the `ByDish` GSI path that reads it directly.

![Designed access paths on the canonical seed, from Ada orders to Jollof orders by dish.](images/dy-02-key-design.svg)

## Worked example 4: one order item against the 400 KB ceiling
<!-- bite: 547fe922-ef44-4742-9009-7e961d0ebe41 -->

**Formula.** Modelled bytes $=$ sum over attributes of name length $+$ stringified value length. Headroom $=$ limit $-$ modelled bytes.

**Knowns:** order $1$'s modelled item carries `PK` `CUSTOMER#1`, `SK` `ORDER#1`, `dishId` `DISH#1`, `total_naira` $3000$ and `status` `ready`. The documented limit is $400$ KB $= 409600$ bytes. This name-plus-value counting is the lesson's stated model, not DynamoDB's internal accounting.

**Want:** modelled bytes, and headroom $= ?$

## Worked example 4 continued: one order item against the 400 KB ceiling
<!-- bite: 65dab40e-12d8-4b2b-9ec0-1a6b2007ae72 -->

**Put in the values:**

$$\begin{aligned}
PK &: 2 + 10 = 12 &&\text{name plus value} \\
SK &: 2 + 7 = 9 &&\text{add its bytes} \\
\text{dishId} &: 6 + 6 = 12 &&\text{add its bytes} \\
\text{total\_naira} &: 10 + 4 = 14 &&\text{add its bytes} \\
\text{status} &: 6 + 5 = 11 &&\text{add its bytes} \\
\text{modelled bytes} &= 12 + 9 + 12 + 14 + 11 &&\text{sum the fields} \\
&= 59 &&\text{result}
\end{aligned}$$

The modelled item is $\mathbf{59}$ bytes against a $\mathbf{409600}$ byte ceiling, headroom so large the limit is not a constraint on slips like this one. The lesson the limit teaches is about the other design: one giant item holding a history would walk straight into the ceiling, which is why histories here are many small items in a sorted partition instead.

![Modelled bytes per field of order item 1, summing to 59 bytes against the documented limit.](images/dy-02-item-model.svg)

![Modelled order item of 59 bytes beside the documented 400 KB item limit of 409600 bytes.](images/dy-02-400kb-limit.svg)

## Common pitfalls
<!-- bite: 9c47cec0-1b21-4c3b-a118-58a9129a0fa6 -->

1. **Designing tables from entities instead of questions.** A customers table, a dishes table and an orders table reproduce PostgreSQL with worse tools. List access patterns first; each pattern earns its key.
2. **Expecting to add an LSI later.** Local secondary indexes are defined at table creation only. The declare-now habit of section 3 exists because [[databases/engines/dynamodb/06-indexes-1|lesson 06]]'s LSI cannot be retrofitted.
3. **Stuffing a history into one item.** A partition is the sorted home for related items; one $400$ KB item is a ceiling with a design error behind it, worked example 4.
4. **Copying facts with no question paying.** Every duplicated attribute is a write cost forever. Adjacency copies here each answer a named pattern from section 1.
5. **Forgetting that the sort key is the order.** Reads return sort-key order for free and any other order costs a sort in your code or a new key. Design the prefix you will read.
6. **Treating Local's acceptance as proof.** Local accepts shapes the service may refuse on limits. Creation spellings here are written-not-run and queued live.

## Limits: where this modelling bends
<!-- bite: 9a8c2072-3a5c-4ca3-9ee2-0578379a23e0 -->

- **One table is a taught choice, not a law.** Separate tables per kind are legitimate when access patterns do not share partitions; the single-table discipline earns its keep here because Mama Put's questions are neighbourhood reads.
- **No joins means duplication is forever.** When a copied dish price on an old order must stay historical, that is correct; when a status copy must track the order item, [[databases/engines/dynamodb/06-indexes-1|lesson 06]]'s index maintenance carries the cost openly instead.
- **Hot partitions are designed in, then managed.** All of Ada's orders share one partition by design. [[databases/engines/dynamodb/10-how-it-stores-data-1|Lesson 10]] prices that concentration and [[databases/engines/dynamodb/12-replication-and-scaling|lesson 12]] models the service spreading it.
- **Real item-size accounting differs from the model.** The $59$ byte figure teaches scale against $400$ KB; DynamoDB's own accounting, and Local's enforcement, are queued for the first live run.

## Check your understanding: worked problems
<!-- bite: d3b1a534-f1ba-4d20-8f75-7e0d1e3a3dba -->

Fresh counts, same methods. Exact answers are modelled over the canonical seed.

1. <!-- q: exact id="fb020134" answer="4" -->
   Chioma is customer $3$ with orders $4$, $5$ and $7$. Including her profile item, how many items sit in partition `CUSTOMER#3` in the model?

   <details><summary>Answer</summary>

   4: $1 + 3 = \mathbf{4}$, worked example 2 with Chioma's three orders in place of Ada's.
   </details>

2. <!-- q: exact id="bc31e5c0" answer="0" -->
   Ngozi Obi is customer $5$ and has no canonical orders. How many order items sit in partition `CUSTOMER#5`?

   <details><summary>Answer</summary>

   0. Her profile item is there, but no order carries `PK` `CUSTOMER#5`, so the order count is $\mathbf{0}$; an empty history is a designed answer, not a missing partition.
   </details>

3. <!-- q: open id="3c0ae34a" -->
   Musa Bello's only order is cancelled order $6$ at $1500$. State his partition's item count, order count and live takings.

   <details><summary>Answer</summary>

   Model answer: partition `CUSTOMER#4` holds $2$ items (profile plus order $6$), $1$ order, live takings $1500 - 1500 = \mathbf{0}$. The cancelled order is stored and excluded by the live question, worked example 3's subtraction.
   </details>

4. <!-- q: open id="c9eccaaf" -->
   Using the stated byte model, an item gains one attribute `city` with value `Lagos`. By how many modelled bytes does it grow?

   <details><summary>Answer</summary>

   Model answer: $4 + 5 = \mathbf{9}$ bytes, name length plus value length, worked example 4's per-field addition on a fresh attribute. The model, not DynamoDB's accounting, is what is being exercised.
   </details>

## Practice: place the seed by hand
<!-- bite: 62fca00f-3aa5-44e0-8655-16ccc62dcd60 -->

1. Write out all $26$ modelled items as `PK` and `SK` pairs, grouped by kind, and check the four kind counts against worked example 1.
2. List partition `CUSTOMER#3` in stored sort-key order, and mark which item a prefix read for `ORDER#` returns.
3. For each of the four questions in section 1, write the designed path in one line: partition, sort-key prefix, or index name.
4. Compute the modelled bytes of a payment item for order $1$ under the stated counting model, and compare it with the $409600$ byte ceiling.

**Done when** your $26$ pairs group $5$, $6$, $8$ and $7$ by kind, Chioma's partition lists $4$ items, each of the four questions names its path, and your payment item's modelled bytes sit far below the ceiling with the subtraction shown.

## Before moving on
<!-- bite: d5a63df8-a677-4e83-8a0b-ed8ecc700183 -->

You are ready for the next note when you can, without looking:

- recite the four item kinds, their key forms and their counts;
- explain why Ada's history reads back already sorted;
- state the $400$ KB item limit and the creation-time rule for local indexes.

**Recap:** modelling is placing facts where named questions will read them: profiles and dishes under their own keys, orders inside the customer's partition, payments inside the order's. One table, $26$ items, indexes declared at birth because some of them can never be added later.

**Previous:** [[databases/engines/dynamodb/02-modelling-the-data-1|02 — Modelling the Data 1: One Table from Four Questions]].

**Next:** [[databases/engines/dynamodb/04-querying-1|04 — Querying 1: GetItem, Query, Scan and Consistency]]. The placed items get their read shapes: exact gets, neighbourhood queries priced in evaluated items, and the whole-table scan that this design exists to avoid.

## Related
<!-- bite: ae938aa3-04c2-4828-974c-0ef30020524d -->
- Previous: [[databases/engines/dynamodb/02-modelling-the-data-1|02 — Modelling the Data 1: One Table from Four Questions]] — designing one table from its access questions, and the 400 KB item limit.

- Home subject for the key-value model: [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]].
- Same seed as relational tables: [[databases/engines/postgresql/02-modelling-the-data|PostgreSQL 02 — Modelling the Data]].
- Subject home: [[databases/engines/dynamodb/index|DynamoDB]].

## About this lesson
<!-- bite: 7e8d16fb-0ee9-45f7-b3ac-7ec5a42ae5ac -->

**Level:** Beginner. Part of the DynamoDB subject, part 2 of 2 on modelling the data, after [[databases/engines/dynamodb/01-installing-dynamodb-local-and-connecting|lesson 01]] and [[databases/40-nosql-models-1|NoSQL Models]] in the databases subject. Covers access-pattern-first single-table design, partition and sort keys, adjacency items for orders and payments, creation-time index declaration, and the documented $400$ KB item limit, all on the canonical Mama Put seed of $5$ customers, $6$ dishes at $1500$, $1200$, $2500$, $2000$, $1800$ and $900$, $8$ orders and $7$ payments with live takings $21900$. The key-value framing of exact key in and value out is folded from the former NoSQL reference §2.2, credited in plain text rather than linked because that file is deleted at merge; the reference's giant-hash-map picture is corrected in-lesson, since a partition sorted by sort key is a neighbourhood structure, not a single hash lookup. Written-not-run throughout: no `amazon/dynamodb-local` image was present locally, nothing was pulled, `moto` was not installed, and the create-table spelling, the LSI behaviour in Local and the item-size accounting are queued for the first live run. Every count and the byte model are asserted in Python in `scripts/diagrams/db_engines_dynamodb.py` before drawing.
