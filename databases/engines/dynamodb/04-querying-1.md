---
id: 054dc4ca-3e4d-4bab-9c4a-72e3a8690cc0
---

# Querying 1: GetItem, Query, Scan and Consistency

**Querying in DynamoDB is choosing, per question, between an exact-key fetch, a partition neighbourhood read and a whole-table scan, and paying for items evaluated rather than items returned.**

## Before you start
<!-- bite: 7ce6a4e8-b0c2-4671-9fc8-f0b59f26ff40 -->

You need:

- the $26$ placed items and their partitions from [[databases/engines/dynamodb/02-modelling-the-data-1|02 — Modelling the Data 1: One Table from Four Questions]];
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

Writes complete the small vocabulary: `PutItem` stores a whole item, `UpdateItem` changes named attributes, and `DeleteItem` removes by exact key. Each is addressed by key, never by a search, which is [[databases/engines/dynamodb/02-modelling-the-data-1|lesson 02]]'s design rule enforced by the API itself.

## Think of it like this
<!-- bite: 453b904e-7f8b-4e9d-84e8-6b5211e48997 -->

Think of the filing cabinet again. `GetItem` is asking for one labelled slip by its exact folder and divider. `Query` is opening Ada's folder and taking every slip whose divider begins with `ORDER#`, in folder order. `Scan` is opening every folder in the cabinet and reading every slip to find the pending ones.

**Where the picture stops working.** Paper reading costs your evening either way, so the cabinet hides the difference that matters here: DynamoDB prices evaluated items, so a filter that discards $25$ of $26$ modelled items still paid to evaluate all $26$. Worked examples 3 and 4 count that payment in full.

## Where we stopped
<!-- bite: 61f961b6-08fc-44cf-8b29-627083946b2a -->

[[databases/engines/dynamodb/02-modelling-the-data-1|Lesson 02]] placed $26$ items: Ada's partition `CUSTOMER#1` holds $4$ items, orders $1$, $2$ and $8$ among them, and the whole table holds $8$ orders, $2$ of them pending. This lesson reads those placements three ways and prices each reading in items evaluated.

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

7. **PutItem**: This is the whole-item write. Given a full item under a key, it stores it, replacing any item already there unless a condition says otherwise; [[databases/engines/dynamodb/08-transactions-and-concurrency-1|lesson 08]] owns conditions.
8. **UpdateItem**: This is the attribute write. It sets, removes or increments named attributes on the item at an exact key, creating the item if a sort-keyed write shape permits in the shapes taught later.
9. **Strongly consistent read**: This is a read that reflects the latest completed write. On the base table it costs more read capacity than the default eventually consistent read, priced in [[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]].
10. **Eventually consistent read**: This is the default read shape on most paths. It may answer with slightly stale data shortly after a write, at half the strong read's capacity price.

## 1. GetItem: the exact ticket
<!-- bite: 89a7d1d3-3cad-4dff-9fe1-c153c79606f6 -->

```json
{
  "TableName": "mama-put",
  "Key": {"PK": {"S": "DISH#1"}, "SK": {"S": "DISH#1"}}
}
```

The request is the key-value ticket from [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]] unchanged: whole key in, one value out. A key naming no item returns no item, a normal answer your code must handle, not an error to be surprised by. `PutItem` is the same ticket in the other direction, whole item stored under its key, and `UpdateItem` modifies named attributes at the key, including incrementing `portions_left` for [[databases/engines/dynamodb/08-transactions-and-concurrency-1|lesson 08]]'s guard and removing attributes when a fact expires. `DeleteItem` removes by the same exact pair. None of the four searches: a read that does not know its key is not one of these operations, which is the API enforcing [[databases/engines/dynamodb/02-modelling-the-data-1|lesson 02]]'s design discipline.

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

Three clauses, three different jobs, and only the first two reduce work. The partition-key equality chooses one partition. The sort-key condition, here begins-with on `ORDER#`, chooses a slice inside it and preserves stored order. A filter expression, absent above, would then test attributes on the evaluated slice: worked example 3 adds status `ready` as a filter and watches evaluated stay at $3$ while returned falls to $1$. Pricing follows the same split: capacity is charged on evaluated items' sizes, [[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]] computes the units, so moving a test from filter position into key position is the cheapest optimisation this engine offers, when the key design allows it.

## 3. Scan: the whole cabinet, honestly priced
<!-- bite: e1381cfe-707d-423e-82a6-58012f11e862 -->

```json
{
  "TableName": "mama-put",
  "FilterExpression": "status = :pending",
  "ExpressionAttributeValues": {":pending": {"S": "pending"}}
}
```

`Scan` exists, and for a one-off report over $26$ modelled items it is even fine. Its danger is that the filter looks like the query while the bill looks like the table. Every page evaluates up to the documented $1$ MB page shape, [[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]] counts items per page, and a filter returning $2$ pending orders from $26$ evaluated items is worked example 4's whole argument. The professional habit this subject teaches: a `Scan` in production code is a design smell with a page size, acceptable for audits and exports, never for a till screen, and [[databases/engines/dynamodb/06-indexes-1|lesson 06]] exists so the pending question gets an index instead.

## 4. Consistency on reads, chosen per read
<!-- bite: a05331b2-3c18-4708-b513-0a4f0c6d1143 -->

The base table offers strongly consistent reads for `GetItem` and `Query` at double the eventually consistent capacity price on the same item, and the eventually consistent default everywhere else that matters. Two boundaries are stated now because later lessons lean on them. A global secondary index is eventually consistent only: there is no strong read against [[databases/engines/dynamodb/06-indexes-1|lesson 06]]'s `ByStatus` or `ByDish` indexes. A local secondary index shares the base table's partition and can be read strongly, one of the few things it buys over a GSI. The folded reference slice that called DynamoDB simply eventual is corrected here in the open: eventual is the default and the price-saver, strong is a per-read choice on the paths that support it, and the choice belongs to the question, read-your-own-write after checkout being the classic strong case.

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

## Before moving on
<!-- bite: a0488f9e-7fbf-4d2e-96a9-23fcfe4c13ed -->

You can choose between `GetItem`, `Query` and `Scan` and pick a consistency per read. **Next:** [[databases/engines/dynamodb/05-querying-2|05 — Querying 2: GetItem, Query, Scan and Consistency, Worked]], which prices each read on real items, filters and consistency included.

## Related
<!-- bite: a47e0ae1-2154-4b0a-abee-eb9ba8d2e7bf -->

- Theory counterpart: [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]], for the query freedom this engine deliberately narrows.
- Index theory: [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]].
- Subject home: [[databases/engines/dynamodb/index|DynamoDB]].

## About this lesson
<!-- bite: 703a37a0-8984-489b-bf90-7fdc412a3791 -->

**Level:** Beginner. Part of the DynamoDB subject, part 1 of 2 on querying, after [[databases/engines/dynamodb/02-modelling-the-data-1|02 — Modelling the Data 1: One Table from Four Questions]]. Covers `GetItem`, `PutItem`, `UpdateItem` and `DeleteItem` by exact key, `Query` with key-condition slicing separated from filter expressions and each priced in items evaluated, whole-table `Scan` priced at $26$ evaluated for $2$ returned on the canonical seed, and per-read consistency choice. The exact-key ticket is folded from the former NoSQL reference §2.2, and the eventual-consistency-is-fine slice of §8.4 folded from the same former reference, both credited in plain text rather than linked because that file is deleted at merge; the §8.4 framing is corrected in-lesson, since strong reads are purchasable per read on the base table and LSI while GSIs stay eventually consistent only, so eventual is a default and a price, not the engine's fate. Written-not-run throughout: no Local image was present locally and nothing was pulled or installed, so evaluated and returned counts are Python-modelled in `scripts/diagrams/db_engines_dynamodb.py` and asserted before drawing, request JSON shapes follow the documented API, and page behaviour, GSI consistency in Local and capacity pricing are queued for the first live run.
