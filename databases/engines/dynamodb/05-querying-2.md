---
id: 19de3c18-2903-44ad-874b-c75b4f5cd7e4
---

# Querying 2: GetItem, Query, Scan and Consistency, Worked

**Each DynamoDB read, GetItem, Query or Scan, has a cost you can count in capacity units before you run it.**

## Before you start
<!-- bite: 15176d88-9eed-4bef-acda-64a9746e1e6a -->

You should have read [[databases/engines/dynamodb/04-querying-1|04 — Querying 1: GetItem, Query, Scan and Consistency]], which covered `GetItem`, `Query`, `Scan` and read consistency. This lesson carries straight on from it.

## What each read costs
<!-- bite: 7410a6c9-de01-4156-a3b4-1c066d8028da -->

Querying 1 gave you the three reads and the consistency choice. What does each read cost on real items?

## Worked example 1: one dish, exact key
<!-- bite: 17c62f81-e46f-4cf2-bf11-19a51a204514 -->

**Formula.** Items returned $=$ items stored under the exact primary key, $1$ or $0$.

**Knowns:** one modelled item has `PK` `DISH#1` and `SK` `DISH#1`, Jollof rice at $1500$. The get supplies exactly that pair.

**Want:** items returned $= ?$

## Worked example 1 continued: one dish, exact key
<!-- bite: 1ed981b8-93fd-440e-8a88-b273b0fbfdb5 -->

**Put in the values:**

$$\begin{aligned}
\text{items under key} &= 1 &&\text{the modelled Jollof dish item} \\
\text{items returned} &= 1 &&\text{same exact key}
\end{aligned}$$

The answer is $\mathbf{1}$ item, Jollof rice at $1500$, and the modelled evaluation count is also $1$: the read touched exactly the item it returned. Ask for `DISH#99` instead and the same formula returns $\mathbf{0}$, which checkout code treats as dish-not-found rather than a crash.

![An exact-key GetItem for DISH#1 returning the one modelled Jollof item.](images/dy-03-getitem.svg)

## Worked example 2: Ada's orders by neighbourhood query
<!-- bite: c2cd048a-7647-4b5d-8b5b-b609360b9714 -->

**Formula.** Query evaluated $=$ items in the chosen sort-key slice; returned $=$ evaluated when no filter is present.

**Knowns:** partition `CUSTOMER#1` holds $4$ items. The sort-key prefix `ORDER#` selects orders $1$, $2$ and $8$. No filter expression is present.

**Want:** evaluated and returned $= ?$

## Worked example 2 continued: Ada's orders by neighbourhood query
<!-- bite: 99bdd819-700d-412d-b56b-7033d551d210 -->

**Put in the values:**

$$\begin{aligned}
\text{partition items} &= 4 &&\text{profile plus three orders} \\
\text{evaluated in slice} &= 3 &&\text{the ORDER\# prefix only} \\
\text{returned} &= 3 &&\text{no filter removes any}
\end{aligned}$$

The query evaluates $\mathbf{3}$ items and returns $\mathbf{3}$ orders, in stored sort-key order, live takings $8600$ as [[databases/engines/dynamodb/02-modelling-the-data-1|lesson 02]] counted. The profile item in the same partition is not evaluated, because the key condition selected the slice before reading: that selection, not a filter, is what saves the work.

![Query on CUSTOMER#1 evaluating the three ORDER# items and returning all three orders.](images/dy-03-query-ada-orders.svg)

## Worked example 3: the filter removes, the key condition saves
<!-- bite: 0b4a25c9-79fd-4cb0-a8b4-a4d834edb467 -->

**Formula.** Evaluated $=$ items selected by the key condition, unchanged by a filter. Returned $=$ evaluated items passing the filter.

**Knowns:** the same Ada slice evaluates $3$ orders. Their statuses are `ready` for order $1$, `collected` for order $2$ and `collected` for order $8$. The filter is status equals `ready`.

**Want:** evaluated and returned $= ?$

## Worked example 3 continued: the filter removes, the key condition saves
<!-- bite: 6b152ee7-7830-4274-8c2d-fd17bd259c3f -->

**Put in the values:**

$$\begin{aligned}
\text{evaluated} &= 3 &&\text{key condition unchanged} \\
\text{passing filter} &= 1 &&\text{order 1 only; orders 2 and 8 are collected} \\
\text{returned} &= 1 &&\text{result}
\end{aligned}$$

Evaluated stays $\mathbf{3}$ and returned falls to $\mathbf{1}$. The filter did its job of shaping the answer and none of the job of reducing the read, which is why [[databases/engines/dynamodb/02-modelling-the-data-1|lesson 02]] designs sort keys that encode the tests good filters keep failing to save money on. Had status been part of a designed sort key, the slice itself would have evaluated $1$.

![Key condition evaluating three Ada orders while a status filter returns only the ready one.](images/dy-03-key-vs-filter.svg)

## Worked example 4: pending orders by scan
<!-- bite: e1e56a03-4ef9-49f7-9586-f3feadab8647 -->

**Formula.** Scan evaluated $=$ every item in the table. Returned $=$ evaluated items passing the filter.

**Knowns:** the modelled table holds $26$ items. Pending orders are $3$ and $7$, so $2$ items pass a status-equals-`pending` filter.

**Want:** evaluated, returned, and evaluated-per-returned $= ?$

## Worked example 4 continued: pending orders by scan
<!-- bite: 3b510cff-cdee-4ca4-8b64-75b8524d1d72 -->

**Put in the values:**

$$\begin{aligned}
\text{evaluated} &= 26 &&\text{the whole modelled table} \\
\text{returned} &= 2 &&\text{orders 3 and 7} \\
\text{evaluated per returned} &= 26 \div 2 &&\text{divide the two counts} \\
&= 13 &&\text{result}
\end{aligned}$$

The scan evaluates $\mathbf{26}$ items to return $\mathbf{2}$, thirteen evaluated per returned order. Against worked example 2's query evaluating $3$ for $3$ returned, the scan reads nearly nine times the modelled items for a smaller answer. That ratio, not ideology, is why [[databases/engines/dynamodb/06-indexes-1|lesson 06]] builds the pending order an index path instead of letting every kitchen board refresh pay it.

![Scan evaluating all 26 modelled items to return the two pending orders.](images/dy-03-scan-cost.svg)

## Worked example 5: same answer, two consistency prices
<!-- bite: 4be6ddea-ce43-4aed-a86b-a510c3c13e38 -->

**Formula.** Strong read units for a stated $3$ KB item $=$ ceil$(3 \div 4) = 1$ RCU. Eventual read units $=$ strong units $\div 2$.

**Knowns:** [[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]] states the documented rounding rules proved there; this example borrows the $3$ KB stated size only. Both reads ask for the same $1$ dish item.

**Want:** strong units, eventual units, and their ratio $= ?$

## Worked example 5 continued: same answer, two consistency prices
<!-- bite: 4e578b75-3290-41ba-bc1c-096bbfff9897 -->

**Put in the values:**

$$\begin{aligned}
\text{strong} &= 1 &&\text{one started 4 KB block} \\
\text{eventual} &= 1 \div 2 &&\text{halve for the default read} \\
&= 0.5 &&\text{result} \\
\text{ratio} &= 1 \div 0.5 &&\text{divide strong by eventual} \\
&= 2 &&\text{result}
\end{aligned}$$

The same modelled answer costs $\mathbf{1}$ RCU strongly consistent and $\mathbf{0.5}$ RCU eventually consistent, ratio $\mathbf{2}$. Consistency here is a per-read purchase, not an engine personality: the kitchen board reads eventually, the just-placed order confirmation reads its own write strongly on the base table, and no read of [[databases/engines/dynamodb/06-indexes-1|lesson 06]]'s GSIs can buy strong at any price.

![One modelled dish read priced at 1 RCU strongly consistent and 0.5 RCU eventually consistent.](images/dy-03-consistency-reads.svg)

## Common pitfalls
<!-- bite: 46caa4ce-4dcc-4041-8da8-4114760f7829 -->

1. **Reading evaluated as returned.** A filter returning $1$ of $3$ evaluated still read $3$. Capacity bills the $3$; [[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]] turns that sentence into units.
2. **Querying without the partition key.** A query missing its partition equality is a scan wearing a query's clothes. The key condition's first clause is compulsory for a reason.
3. **Sorting in code what the sort key already ordered.** Ada's history returns in `SK` order. Re-sorting it teaches nothing and hides a design that already worked.
4. **Treating a missing key as an error.** `GetItem` on `DISH#99` returning no item is a normal $0$, worked example 1's other branch, and checkout must answer dish-not-found from it.
5. **Scanning the till screen.** The pending question gets a GSI in [[databases/engines/dynamodb/06-indexes-1|lesson 06]] precisely because worked example 4's $26$-for-$2$ ratio repeats every refresh.
6. **Asking a GSI for a strong read.** Global indexes are eventually consistent only. Strong questions are designed onto the base table or its LSI.

## Limits: where these read shapes bend
<!-- bite: 989bc259-8df5-446d-98a6-33b17faf9c1b -->

- **Pages, not partitions, bound a single call.** A query or scan stops at the documented page shape and continues only with its continuation key, [[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]] counts the items. Code that assumes one call returns a whole neighbourhood will silently truncate large ones.
- **Key conditions are a small language.** Equality on the partition key plus one sort-key test is the whole neighbourhood grammar. Richer questions need indexes, [[databases/engines/dynamodb/06-indexes-1|lesson 06]], not cleverer expressions.
- **Strong reads exist only where stated.** Base table and LSI paths, per read, at double price. GSIs and the transactional read shapes of [[databases/engines/dynamodb/08-transactions-and-concurrency-1|lesson 08]] carry their own rules, labelled there.
- **Local cannot prove the prices.** Capacity units are a service accounting shape; Local's read behaviour is queued live, and every unit figure here is the documented model, asserted in Python.

## Check your understanding: worked problems
<!-- bite: f824915e-7c04-4433-9114-979d27981d3c -->

Fresh partitions, same counting. Exact answers are modelled over the canonical seed.

1. <!-- q: exact id="e1d92a6a" answer="3" -->
   A strongly consistent read of one stated $9$ KB item: [[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]]'s rule is one RCU per started $4$ KB block. How many RCU?

   <details><summary>Answer</summary>

   3: $9$ KB starts ceil$(9 \div 4) = \mathbf{3}$ blocks, so $\mathbf{3}$ RCU strongly, worked example 5's rule at a larger size.
   </details>

2. <!-- q: exact id="00ff437d" answer="1" -->
   Chioma's order slice evaluates her $3$ orders. A filter for status `collected` is applied; orders $4$, $5$ and $7$ are `ready`, `collected` and `pending`. How many items are returned?

   <details><summary>Answer</summary>

   1 returned of $\mathbf{3}$ evaluated. Only order $5$ is `collected`; orders $4$ and $7$ are filtered out after evaluation, worked example 3's split. The priced count stays $3$.
   </details>

3. <!-- q: open id="2e627b6d" -->
   A scan filter for status `ready` over the $26$ modelled items returns orders $1$ and $4$. State evaluated, returned, and evaluated per returned.

   <details><summary>Answer</summary>

   Model answer: evaluated $\mathbf{26}$, returned $\mathbf{2}$, ratio $26 \div 2 = \mathbf{13}$ per returned order, worked example 4 with the other two-row status. The ratio is the scan's signature at this table size.
   </details>

4. <!-- q: open id="7eb04b1e" -->
   Your query for Ada's orders adds a filter for fulfilment `delivery`. Orders $1$, $2$, $8$ are delivery, pickup, pickup. State evaluated and returned, and name which clause saved the work.

   <details><summary>Answer</summary>

   Model answer: evaluated $\mathbf{3}$, returned $\mathbf{1}$ (order $1$). The key condition saved the work by selecting the `ORDER#` slice; the filter only removed orders $2$ and $8$ afterwards, worked example 3.
   </details>

## Practice: read the seed three ways
<!-- bite: 443bd528-034d-482f-b22f-b98ececf369f -->

1. Write the `GetItem` key for dish $4$, Suya platter, and predict the modelled return count before checking.
2. Write the `Query` key condition for Chioma's orders, then add a status filter for `pending`; predict evaluated and returned separately.
3. Write the `Scan` filter for collected orders over the modelled table; predict evaluated per returned.
4. For the read-your-own-write confirmation after placing order $9$, state which read kind you would buy and on which path.

**Done when** every prediction separates evaluated from returned, the scan ratio is stated as a number, and your strong-read choice names a base-table or LSI path rather than a GSI.

## Before moving on
<!-- bite: 5e0a631a-b3a5-4dee-b229-8f16a1f02d33 -->

You are ready for the next note when you can, without looking:

- price a read in evaluated items before naming its returned items;
- write the key condition for a partition slice and say what the filter adds;
- recite where strong reads exist and where they cannot be bought.

**Recap:** exact keys fetch one item, keyed neighbourhoods read designed slices, filters reshape answers after payment, and scans evaluate the whole table. Reads are bought per question, and the key design from [[databases/engines/dynamodb/02-modelling-the-data-1|lesson 02]] is what makes the cheap questions cheap.

**Previous:** [[databases/engines/dynamodb/04-querying-1|04 — Querying 1: GetItem, Query, Scan and Consistency]].

**Next:** [[databases/engines/dynamodb/06-indexes-1|06 — Indexes 1: Global, Local and Sparse Indexes]]. The questions with no designed path, pending orders and orders by dish, get their indexes: global and local, sparse and honest about their write cost.

## Related
<!-- bite: 8be0c4fb-a417-4b11-b840-d48402aeccb9 -->
- Previous: [[databases/engines/dynamodb/04-querying-1|04 — Querying 1: GetItem, Query, Scan and Consistency]] — `GetItem`, `Query`, `Scan` and read consistency.

- Theory counterpart: [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]], for the query freedom this engine deliberately narrows.
- Index theory: [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]].
- Subject home: [[databases/engines/dynamodb/index|DynamoDB]].

## About this lesson
<!-- bite: edc6db95-1ea8-46da-9635-3a25bbd510ed -->

**Level:** Beginner. Lesson 05 of the DynamoDB subject, part 2 of 2 on querying, after [[databases/engines/dynamodb/02-modelling-the-data-1|02 — Modelling the Data 1: One Table from Four Questions]]. Covers `GetItem`, `PutItem`, `UpdateItem` and `DeleteItem` by exact key, `Query` with key-condition slicing separated from filter expressions and each priced in items evaluated, whole-table `Scan` priced at $26$ evaluated for $2$ returned on the canonical seed, and per-read consistency choice. The exact-key ticket is folded from the former NoSQL reference §2.2, and the eventual-consistency-is-fine slice of §8.4 folded from the same former reference, both credited in plain text rather than linked because that file is deleted at merge; the §8.4 framing is corrected in-lesson, since strong reads are purchasable per read on the base table and LSI while GSIs stay eventually consistent only, so eventual is a default and a price, not the engine's fate. Written-not-run throughout: no Local image was present locally and nothing was pulled or installed, so evaluated and returned counts are Python-modelled in `scripts/diagrams/db_engines_dynamodb.py` and asserted before drawing, request JSON shapes follow the documented API, and page behaviour, GSI consistency in Local and capacity pricing are queued for the first live run.
