---
id: 19de3c18-2903-44ad-874b-c75b4f5cd7e4
---

# Querying

**Querying in DynamoDB is choosing, per question, between an exact-key fetch, a partition neighbourhood read and a whole-table scan, and paying for items evaluated rather than items returned.**

## Before you start
<!-- bite: 15176d88-9eed-4bef-acda-64a9746e1e6a -->

You need:

- the $26$ placed items and their partitions from [[databases/engines/dynamodb/02-modelling-the-data|02 — Modelling the Data]];
- the theory counterpart: [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]] for what a query is in the relational world, where the engine chooses the path. This lesson teaches DynamoDB's narrower, deliberate shapes, where you choose the path by designing the key, and links back instead of repeating SQL.

**After this lesson you will be able to:**

1. fetch one item by exact key with `GetItem`, and say what a missing key returns;
2. read a partition neighbourhood with `Query`, separating the key condition that narrows the read from a filter expression that only removes items afterwards, each priced in items evaluated;
3. explain why `Scan` is the expensive word, with this table's modelled counts;
4. choose between eventually and strongly consistent reads on the base table, and state where stronger reading is unavailable.

**How to study it:** before each worked example, predict items evaluated and items returned as two different numbers. That split is the lesson. Every count is modelled in Python over the canonical seed; the API shapes are written-not-run against Local.

## What querying in DynamoDB is
<!-- bite: 6900bd36-eeac-4333-876b-71d4f4e3c761 -->

One dish, one customer's history and every pending order are three different questions, so which read shape answers each one without reading the whole table? `GetItem` takes a full primary key and returns the one item or nothing. `Query` takes a partition key value, optionally conditions on the sort key, and reads the matching slice of one partition, returning items in sort-key order. A filter expression on either read removes items after they have been evaluated, so it changes what comes back but never what the read cost. `Scan` reads the whole table in pages and applies the same filter afterwards, which is why it is the last resort its name deserves.

Writes complete the small vocabulary: `PutItem` stores a whole item, `UpdateItem` changes named attributes, and `DeleteItem` removes by exact key. Each is addressed by key, never by a search, which is lesson 02's design rule enforced by the API itself.

## Think of it like this
<!-- bite: 453b904e-7f8b-4e9d-84e8-6b5211e48997 -->

Think of the filing cabinet again. `GetItem` is asking for one labelled slip by its exact folder and divider. `Query` is opening Ada's folder and taking every slip whose divider begins with `ORDER#`, in folder order. `Scan` is opening every folder in the cabinet and reading every slip to find the pending ones.

**Where the picture stops working.** Paper reading costs your evening either way, so the cabinet hides the difference that matters here: DynamoDB prices evaluated items, so a filter that discards $25$ of $26$ modelled items still paid to evaluate all $26$. Worked examples 3 and 4 count that payment in full.

## Where we stopped
<!-- bite: 61f961b6-08fc-44cf-8b29-627083946b2a -->

Lesson 02 placed $26$ items: Ada's partition `CUSTOMER#1` holds $4$ items, orders $1$, $2$ and $8$ among them, and the whole table holds $8$ orders, $2$ of them pending. This lesson reads those placements three ways and prices each reading in items evaluated.

## Terms used in this lesson
<!-- bite: 954aeaac-9111-493b-a5b3-e055f439b1b1 -->

1. **GetItem**: This is the exact-key read. Given the whole primary key, it returns the one item or no item.
2. **Query**: This is the partition read. Given one partition key value, it returns the matching sort-key slice of that partition, in sort-key order.
3. **Key condition expression**: This is the part of a query that selects the slice, equality on the partition key plus an optional sort-key condition such as begins-with. Only items the key condition selects are evaluated.
4. **Filter expression**: This is a post-read test on attributes, such as status equals `ready`. It removes returned items without reducing items evaluated.
5. **Scan**: This is the whole-table read, page by page, with any filter applied afterwards. It evaluates every item in the table or index it scans.
6. **Evaluated items**: These are the items a read actually examined and therefore pays for, whether or not a filter later returns them.

## More terms used in this lesson
<!-- bite: b8556d88-2cbf-4c6e-bc8c-17dba09641ca -->

7. **PutItem**: This is the whole-item write. Given a full item under a key, it stores it, replacing any item already there unless a condition says otherwise; lesson 05 owns conditions.
8. **UpdateItem**: This is the attribute write. It sets, removes or increments named attributes on the item at an exact key, creating the item if a sort-keyed write shape permits in the shapes taught later.
9. **Strongly consistent read**: This is a read that reflects the latest completed write. On the base table it costs more read capacity than the default eventually consistent read, priced in lesson 06.
10. **Eventually consistent read**: This is the default read shape on most paths. It may answer with slightly stale data shortly after a write, at half the strong read's capacity price.

## 1. GetItem: the exact ticket
<!-- bite: 89a7d1d3-3cad-4dff-9fe1-c153c79606f6 -->

```json
{
  "TableName": "mama-put",
  "Key": {"PK": {"S": "DISH#1"}, "SK": {"S": "DISH#1"}}
}
```

The request is the key-value ticket from [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]] unchanged: whole key in, one value out. A key naming no item returns no item, a normal answer your code must handle, not an error to be surprised by. `PutItem` is the same ticket in the other direction, whole item stored under its key, and `UpdateItem` modifies named attributes at the key, including incrementing `portions_left` for lesson 05's guard and removing attributes when a fact expires. `DeleteItem` removes by the same exact pair. None of the four searches: a read that does not know its key is not one of these operations, which is the API enforcing lesson 02's design discipline.

## 2. Query: partition first, sort key second, filter last
<!-- bite: c9034f8c-6970-4525-ac14-69adab991f69 -->

```json
{
  "TableName": "mama-put",
  "KeyConditionExpression": "PK = :pk AND begins_with(SK, :prefix)",
  "ExpressionAttributeValues": {
    ":pk": {"S": "CUSTOMER#1"},
    ":prefix": {"S": "ORDER#"}
  }
}
```

Three clauses, three different jobs, and only the first two reduce work. The partition-key equality chooses one partition. The sort-key condition, here begins-with on `ORDER#`, chooses a slice inside it and preserves stored order. A filter expression, absent above, would then test attributes on the evaluated slice: worked example 3 adds status `ready` as a filter and watches evaluated stay at $3$ while returned falls to $1$. Pricing follows the same split: capacity is charged on evaluated items' sizes, lesson 06 computes the units, so moving a test from filter position into key position is the cheapest optimisation this engine offers, when the key design allows it.

## 3. Scan: the whole cabinet, honestly priced
<!-- bite: e1381cfe-707d-423e-82a6-58012f11e862 -->

```json
{
  "TableName": "mama-put",
  "FilterExpression": "status = :pending",
  "ExpressionAttributeValues": {":pending": {"S": "pending"}}
}
```

`Scan` exists, and for a one-off report over $26$ modelled items it is even fine. Its danger is that the filter looks like the query while the bill looks like the table. Every page evaluates up to the documented $1$ MB page shape, lesson 06 counts items per page, and a filter returning $2$ pending orders from $26$ evaluated items is worked example 4's whole argument. The professional habit this subject teaches: a `Scan` in production code is a design smell with a page size, acceptable for audits and exports, never for a till screen, and lesson 04 exists so the pending question gets an index instead.

## 4. Consistency on reads, chosen per read
<!-- bite: a05331b2-3c18-4708-b513-0a4f0c6d1143 -->

The base table offers strongly consistent reads for `GetItem` and `Query` at double the eventually consistent capacity price on the same item, and the eventually consistent default everywhere else that matters. Two boundaries are stated now because later lessons lean on them. A global secondary index is eventually consistent only: there is no strong read against lesson 04's `ByStatus` or `ByDish` indexes. A local secondary index shares the base table's partition and can be read strongly, one of the few things it buys over a GSI. The folded reference slice that called DynamoDB simply eventual is corrected here in the open: eventual is the default and the price-saver, strong is a per-read choice on the paths that support it, and the choice belongs to the question, read-your-own-write after checkout being the classic strong case.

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
\text{evaluated in slice} &= 3 &&\text{the ORDER# prefix only} \\
\text{returned} &= 3 &&\text{no filter removes any}
\end{aligned}$$

The query evaluates $\mathbf{3}$ items and returns $\mathbf{3}$ orders, in stored sort-key order, live takings $8600$ as lesson 02 counted. The profile item in the same partition is not evaluated, because the key condition selected the slice before reading: that selection, not a filter, is what saves the work.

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

Evaluated stays $\mathbf{3}$ and returned falls to $\mathbf{1}$. The filter did its job of shaping the answer and none of the job of reducing the read, which is why lesson 02 designs sort keys that encode the tests good filters keep failing to save money on. Had status been part of a designed sort key, the slice itself would have evaluated $1$.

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

The scan evaluates $\mathbf{26}$ items to return $\mathbf{2}$, thirteen evaluated per returned order. Against worked example 2's query evaluating $3$ for $3$ returned, the scan reads nearly nine times the modelled items for a smaller answer. That ratio, not ideology, is why lesson 04 builds the pending order an index path instead of letting every kitchen board refresh pay it.

![Scan evaluating all 26 modelled items to return the two pending orders.](images/dy-03-scan-cost.svg)

## Worked example 5: same answer, two consistency prices
<!-- bite: 4be6ddea-ce43-4aed-a86b-a510c3c13e38 -->

**Formula.** Strong read units for a stated $3$ KB item $=$ ceil$(3 \div 4) = 1$ RCU. Eventual read units $=$ strong units $\div 2$.

**Knowns:** lesson 06 states the documented rounding rules proved there; this example borrows the $3$ KB stated size only. Both reads ask for the same $1$ dish item.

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

The same modelled answer costs $\mathbf{1}$ RCU strongly consistent and $\mathbf{0.5}$ RCU eventually consistent, ratio $\mathbf{2}$. Consistency here is a per-read purchase, not an engine personality: the kitchen board reads eventually, the just-placed order confirmation reads its own write strongly on the base table, and no read of lesson 04's GSIs can buy strong at any price.

![One modelled dish read priced at 1 RCU strongly consistent and 0.5 RCU eventually consistent.](images/dy-03-consistency-reads.svg)

## Common pitfalls
<!-- bite: 46caa4ce-4dcc-4041-8da8-4114760f7829 -->

1. **Reading evaluated as returned.** A filter returning $1$ of $3$ evaluated still read $3$. Capacity bills the $3$; lesson 06 turns that sentence into units.
2. **Querying without the partition key.** A query missing its partition equality is a scan wearing a query's clothes. The key condition's first clause is compulsory for a reason.
3. **Sorting in code what the sort key already ordered.** Ada's history returns in `SK` order. Re-sorting it teaches nothing and hides a design that already worked.
4. **Treating a missing key as an error.** `GetItem` on `DISH#99` returning no item is a normal $0$, worked example 1's other branch, and checkout must answer dish-not-found from it.
5. **Scanning the till screen.** The pending question gets a GSI in lesson 04 precisely because worked example 4's $26$-for-$2$ ratio repeats every refresh.
6. **Asking a GSI for a strong read.** Global indexes are eventually consistent only. Strong questions are designed onto the base table or its LSI.

## Limits: where these read shapes bend
<!-- bite: 989bc259-8df5-446d-98a6-33b17faf9c1b -->

- **Pages, not partitions, bound a single call.** A query or scan stops at the documented page shape and continues only with its continuation key, lesson 06 counts the items. Code that assumes one call returns a whole neighbourhood will silently truncate large ones.
- **Key conditions are a small language.** Equality on the partition key plus one sort-key test is the whole neighbourhood grammar. Richer questions need indexes, lesson 04, not cleverer expressions.
- **Strong reads exist only where stated.** Base table and LSI paths, per read, at double price. GSIs and the transactional read shapes of lesson 05 carry their own rules, labelled there.
- **Local cannot prove the prices.** Capacity units are a service accounting shape; Local's read behaviour is queued live, and every unit figure here is the documented model, asserted in Python.

## Check your understanding
<!-- bite: be6de2ba-db76-4731-ac8b-057e6fdfcbcf -->

Try each one before you open the answer.

1. <!-- q: mcq id="6ee30a68" -->
   A query evaluates $3$ items and its filter returns $1$. What did the read pay for?

   - [ ] Only the $1$ returned item
   - [x] All $3$ evaluated items; the filter shapes the answer after payment
   - [ ] Nothing, because a filter makes reads free
   - [ ] $26$ items, the whole table

   <details><summary>Answer</summary>

   The $3$ evaluated. Key conditions reduce evaluation; filters never do, worked example 3.
   </details>

2. <!-- q: mcq id="788bf1e9" -->
   Which read fetches Jollof rice alone by its full key?

   - [ ] Scan with a name filter
   - [ ] Query on partition `DISH#1` with no sort-key condition and a filter
   - [x] `GetItem` with `PK` `DISH#1` and `SK` `DISH#1`
   - [ ] Query on the by-status index

   <details><summary>Answer</summary>

   `GetItem`. The whole primary key is in, the one item is out, worked example 1. The query forms evaluate neighbourhoods the question does not need.
   </details>

3. <!-- q: mcq id="305dea15" -->
   Why is `Scan` called the expensive word in this subject's plan?

   - [ ] It is eventually consistent only
   - [x] It evaluates every item in the table to apply its filter afterwards
   - [ ] It cannot run against Local
   - [ ] It requires strongly consistent reads

   <details><summary>Answer</summary>

   Evaluation is the bill. Worked example 4 evaluated $26$ modelled items to return $2$ pending orders, a $13$-per-returned ratio no till screen should pay per refresh.
   </details>

4. <!-- q: mcq id="76742b7a" -->
   On which path can you not buy a strongly consistent read at any price?

   - [ ] `GetItem` on the base table
   - [ ] `Query` on the base table
   - [ ] `Query` on the local secondary index
   - [x] `Query` on a global secondary index

   <details><summary>Answer</summary>

   The GSI. Global indexes are eventually consistent only, section 4, while base-table and LSI reads can be bought strong at the doubled price of worked example 5.
   </details>

5. <!-- q: mcq id="073ce323" -->
   `GetItem` for `DISH#99` returns no item. What should checkout do?

   - [ ] Crash, because a missing key is a server error
   - [ ] Scan for a similar dish name
   - [x] Answer dish-not-found; no item under that key is a normal $0$ result
   - [ ] Retry until the dish appears

   <details><summary>Answer</summary>

   Treat $0$ as the answer. Exact-key reads return the item or nothing, worked example 1, and the nothing branch is designed input, not failure.
   </details>

## Check your understanding: worked problems
<!-- bite: f824915e-7c04-4433-9114-979d27981d3c -->

Fresh partitions, same counting. Exact answers are modelled over the canonical seed.

1. <!-- q: exact id="e1d92a6a" answer="3" -->
   A strongly consistent read of one stated $9$ KB item: lesson 06's rule is one RCU per started $4$ KB block. How many RCU?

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

**Recap:** exact keys fetch one item, keyed neighbourhoods read designed slices, filters reshape answers after payment, and scans evaluate the whole table. Reads are bought per question, and the key design from lesson 02 is what makes the cheap questions cheap.

**Previous:** [[databases/engines/dynamodb/02-modelling-the-data|02 — Modelling the Data]].

**Next:** [[databases/engines/dynamodb/04-indexes|04 — Indexes]]. The questions with no designed path, pending orders and orders by dish, get their indexes: global and local, sparse and honest about their write cost.

## Related
<!-- bite: 8be0c4fb-a417-4b11-b840-d48402aeccb9 -->

- Theory counterpart: [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]], for the query freedom this engine deliberately narrows.
- Index theory: [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]].
- Subject home: [[databases/engines/dynamodb/index|DynamoDB]].

## About this lesson
<!-- bite: edc6db95-1ea8-46da-9635-3a25bbd510ed -->

**Level:** Beginner. Lesson 03 of the DynamoDB subject, after [[databases/engines/dynamodb/02-modelling-the-data|02 — Modelling the Data]]. Covers `GetItem`, `PutItem`, `UpdateItem` and `DeleteItem` by exact key, `Query` with key-condition slicing separated from filter expressions and each priced in items evaluated, whole-table `Scan` priced at $26$ evaluated for $2$ returned on the canonical seed, and per-read consistency choice. The exact-key ticket is folded from the former NoSQL reference §2.2, and the eventual-consistency-is-fine slice of §8.4 folded from the same former reference, both credited in plain text rather than linked because that file is deleted at merge; the §8.4 framing is corrected in-lesson, since strong reads are purchasable per read on the base table and LSI while GSIs stay eventually consistent only, so eventual is a default and a price, not the engine's fate. Written-not-run throughout: no Local image was present locally and nothing was pulled or installed, so evaluated and returned counts are Python-modelled in `scripts/diagrams/db_engines_dynamodb.py` and asserted before drawing, request JSON shapes follow the documented API, and page behaviour, GSI consistency in Local and capacity pricing are queued for the first live run.
