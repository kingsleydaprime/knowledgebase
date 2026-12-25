---
id: 96a3f93e-9d14-42ec-991a-651056ad19cd
---

# Querying 1: find, Updates and Pipelines

**Querying in MongoDB is asking the server for documents matching a filter, or sending documents through a pipeline of named stages that filter, group, reshape and sort them.**

## Before you start
<!-- bite: 877913a5-40e3-4c31-8731-41aecafb1f0f -->

You need:

- the seeded four collections from [[databases/engines/mongodb/02-modelling-the-data|02 — Modelling the Data]]: five customers, six dishes, eight orders with one cancelled, seven payments;
- the theory counterparts: [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]] for asking questions of stored data at all, and [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]] for why a document aggregate arrives in one read. This lesson teaches MongoDB's query shapes and its pipeline, and links back instead of repeating them.

**After this lesson you will be able to:**

1. filter documents with comparison, logical and array operators, including nested fields by dot notation;
2. update one document with update operators, and shape answers with projection, sorting and limits;
3. run an aggregation pipeline stage by stage, predicting the document count after every stage;
4. say exactly which customers a pipeline starting from orders cannot see, and why.

**How to study it:** predict each count before reading its answer. The pipeline examples step through intermediate counts, and every count is a Python model on the seed asserted in the diagram script, because no server run stands behind this subject yet. Code here is written to run on your first live connection; outcomes are models to verify there.

## What querying in MongoDB is
<!-- bite: 1f44ccd1-b7d5-4b8b-a9b1-18e5d4b97b4d -->

MongoDB answers questions with filters on documents and with pipelines that transform them stage by stage, so how do you total the evening, rank the dishes and count the tags without writing a loop? A filter is a document-shaped question: field names with values, or with operator objects such as a greater-than test. A pipeline is a list of stages, each stage taking documents in and handing documents on, so a report is built left to right and every intermediate count can be stated and checked. Where SQL declares what you want and the server chooses a plan, MongoDB gives you more of the steps yourself, and takes more of the responsibility yourself with them.

## Think of it like this
<!-- bite: c08fa854-63e4-41b5-b438-002721ad5006 -->

Think of the evening report as Mama reading the day's notebook at close. First she crosses out the cancelled order. Then she totals what remains, pile by pile: this customer's slips, that dish's slips. A pipeline stage is one pass over the slips on the counter, each pass leaving a smaller, neater pile for the next pass.

**Where the picture stops working.** Paper slips arrive in the order they were written. Documents in a collection have no natural order a query may rely on: without an explicit sort stage, a pipeline hands documents on in whatever order the server read them. The sort stage is not decoration.

## Where we stopped
<!-- bite: 673b4b61-e0b1-4ae1-bc49-df71adb7f78e -->

[[databases/engines/mongodb/02-modelling-the-data|Lesson 02]] ended with four seeded collections and two modelled refusals learned. One order, Musa Bello's, is cancelled, and Ngozi Obi has no orders at all yet. Both facts will show up in this lesson's answers on purpose: the report must exclude the cancelled money, and a pipeline that starts from orders will not list the customers who spent nothing. Seed `createdAt` values increase with order id, so sorting by creation time and by id agree on this dataset.

## Terms used in this lesson
<!-- bite: db150f4b-e6ef-40fc-8ad7-e74343f26dea -->

1. **Filter**: This is the document-shaped question that selects documents, such as a tags field containing rice.
2. **Operator**: This is a dollar-named instruction inside a filter or update, such as `$gt` for greater than or `$set` for assigning a field.
3. **Projection**: This is the part of a find that names which fields to return and which to leave out.
4. **Pipeline**: This is a list of aggregation stages run in order, each stage transforming documents for the next.
5. **Stage**: This is one named step of a pipeline, such as `$match` for filtering or `$group` for totalling by a key.

## More terms used in this lesson
<!-- bite: a5c9781f-1467-4184-a312-2ccaae94afd6 -->

6. **Dot notation**: This is naming a nested field by a dotted path, such as `nutrition.kcal` for the kcal inside a dish's nutrition document.
7. **Unwind**: This is the `$unwind` stage turning an array field into one document per element.
8. **Lookup**: This is the `$lookup` stage joining documents from another collection by matching fields, the pipeline's answer to a join.

## 1. Asking with find: fields, nesting and arrays
<!-- bite: 47a679b1-1a68-4f59-9c58-f4f1f703d861 -->

A filter tests fields, nested fields by dot notation, and array membership directly:

```javascript
db.dishes.find({ tags: "rice" })
db.dishes.find({ tags: { $in: ["vegan", "rice"] } })
db.dishes.find({ "nutrition.kcal": { $gt: 600 } })
db.orders.find({ status: { $ne: "cancelled" } })
db.customers.find({ "address.city": "Lagos", "preferences.spice": "hot" })
```

Four shapes carry most beginner questions. Equality on an array field means the array contains the value, so `tags: "rice"` needs no special array operator. `$in` means the field equals any listed value, which on an array means overlapping with the list. `$gt`, `$gte`, `$lt` and `$lte` compare numbers, and `$ne` excludes a value. Logical operators `$and`, `$or` and `$nor` combine whole filter documents, and `$exists` tests whether a named field is present at all. Comparison between different types does not coerce the way casual reading expects: a string `"600"` is not the number `600`, so seed and query must agree on types, a trap the matched counts below rely on you noticing.

Projection shapes the answer, sorting orders it, and limits bound it:

```javascript
db.dishes.find(
  { "nutrition.kcal": { $gt: 600 } },
  { name: 1, "nutrition.protein_g": 1, _id: 0 }
).sort({ "nutrition.kcal": -1 }).limit(10)
db.orders.countDocuments({ status: { $ne: "cancelled" } })
```

The `1` values include fields and the `_id: 0` excludes the identifier; exact projection behaviour for nested paths is queued for the first live run. Count with `countDocuments` when the count must match the filter exactly; there is also a faster approximate count from collection metadata, whose trade-off is speed against exactness and which this subject does not use for report answers.

## 2. Updating one document, without a transaction yet
<!-- bite: 377b7d3b-30c4-429b-bbec-159d0502ecd7 -->

Updates name a filter and an update document of operators. The common ones, taught here as shapes with their live outcomes queued, are `$set` to assign a field, `$unset` to remove one, `$inc` to add a number, `$push` to append to an array, `$pull` to remove matching elements, `$addToSet` to append only if absent, and `$min` and `$max` to move a value only in one direction. An upsert option inserts when the filter matches nothing. A find-and-modify form returns the document before or after the change, which [[databases/engines/mongodb/06-transactions-and-concurrency|lesson 06]] uses for the guarded take, where the filter itself carries the guard.

Two disciplines matter from the first update. First, `updateOne` changes the first match and `updateMany` every match, so the filter is a safety decision, not a suggestion. Second, these are single-document operations: each document changes atomically on its own, and anything spanning documents needs the session machinery of [[databases/engines/mongodb/06-transactions-and-concurrency|lesson 06]]. This lesson shows the operators; it asserts no update outcomes, because none fall out of the seed counts the diagram script models.

## 3. Pipelines: filter, group, sort, project
<!-- bite: 4c955352-c33e-4d57-b651-45c8fa0f6540 -->

The evening report per customer, as a pipeline whose stage counts worked example 3 steps through:

```javascript
db.orders.aggregate([
  { $match: { status: { $ne: "cancelled" } } },
  { $group: {
      _id: "$customerId",
      orders: { $sum: 1 },
      total: { $sum: "$total_naira" }
  } },
  { $sort: { total: -1 } },
  { $project: { _id: 0, customerId: "$_id", orders: 1, total: 1 } }
])
```

Read it as the counter passes from the picture. `$match` is the filter stage, placed first so later stages see fewer documents. `$group` collapses documents by the `_id` key expression and sums within each group. `$sort` orders the group documents. `$project` reshapes fields for the reader. A second `$match` after `$group` filters on aggregated results, which is the honest way to keep only customers over a threshold, because the field `total` exists only after grouping. Other stages used below are `$unwind` for arrays, `$lookup` for joining a collection, `$addFields` for computed fields, `$count` for a total document count, and `$facet` for several sub-pipelines over the same input. Stage order is the query, so predict counts stage by stage before running anything.

## 4. Lookup, unwind, and the customers a pipeline cannot see
<!-- bite: 6838141c-11ac-4aec-8af7-42881f09bc15 -->

Per-dish takings with names attached join after grouping, so the lookup touches one document per dish instead of one per order:

```javascript
db.orders.aggregate([
  { $match: { status: { $ne: "cancelled" } } },
  { $group: { _id: { $arrayElemAt: ["$items.dishId", 0] },
              total: { $sum: "$total_naira" } } },
  { $lookup: { from: "dishes", localField: "_id",
               foreignField: "_id", as: "dish" } },
  { $sort: { total: -1 } },
  { $project: { _id: 0, dish: { $arrayElemAt: ["$dish.name", 0] }, total: 1 } }
])
```

The lookup stage attaches matching dish documents as an array under `dish`; projecting the first element reshapes that array to a name. Tag counting goes the other way: `$unwind` on a dish's `tags` array makes one document per tag, after which a group by tag counts frequencies. Neither stage creates or destroys money; they repackage documents, which is why their stage counts are checkable arithmetic.

The absent-customer lesson is structural. This pipeline starts from `orders`, so its groups are exactly the customers who have live orders. Musa's only order is cancelled, filtered out by the first stage, and Ngozi has no orders to group at all. The PostgreSQL subject listed both with zeros by starting from customers and left-joining orders. The MongoDB equivalent starts from customers and looks orders up, or runs the orders pipeline and merges zero rows in application code. Choosing the starting collection is choosing which zeros exist, and a report that needs them must say so.

## Check your understanding
<!-- bite: 246881bc-acba-47b6-9a43-9e69d97acc08 -->

Try each one before you open the answer.

1. <!-- q: exact id="ccbd90d6" answer="7" -->
   How many documents does the `$match` stage of worked example 3 pass on from the 8 seed orders?

   <details><summary>Answer</summary>

   7. The cancelled order is removed, and takings 23400 minus its 1500 give the live 21900 the group stage sums back to.
   </details>

2. <!-- q: mcq id="61d743f1" -->
   The per-customer pipeline lists 3 customers. Where are Musa Bello and Ngozi Obi?

   - [ ] Deleted by the sort stage
   - [x] Absent because the pipeline starts from orders, and neither has a live order to group
   - [ ] Hidden by the projection
   - [ ] Counted inside Chioma Eze's group

   <details><summary>Answer</summary>

   Groups form only from documents that arrive. Musa's only order is cancelled in the first stage, and Ngozi has no orders, so no group key for either ever exists. Starting from customers with a lookup is the shape that lists them with zeros.
   </details>

3. <!-- q: open id="e80c0b29" -->
   Write the filter for dishes whose nutrition kcal exceeds 600, and say why no cast is needed here.

   <details><summary>Answer</summary>

   Model answer: `{ "nutrition.kcal": { $gt: 600 } }`. The stored kcal values are numbers, so the comparison is numeric; the relational subject needed a cast only because its extraction returned text.
   </details>

4. <!-- q: exact id="b252d728" answer="10" -->
   Unwinding the tags of the 6 seed dishes produces how many documents?

   <details><summary>Answer</summary>

   10. Tag counts 2, 2, 1, 2, 1 and 2 sum to 10, and the eight tag groups count back to the same 10.
   </details>

5. <!-- q: mcq id="c82a1190" -->
   Why group by dish before the `$lookup` in worked example 5?

   - [ ] Grouping is required before any lookup
   - [x] The lookup then touches 5 group documents instead of 7 order documents, and each matches 1 dish
   - [ ] Lookup cannot read an identifier field
   - [ ] Sorting must happen before joining

   <details><summary>Answer</summary>

   The lookup still returns the right dish per group, with fewer documents to process and no repeated matches for the same dish. Order of stages is a cost decision the modeller owns.
   </details>

## Before moving on
<!-- bite: ad384d32-685a-4814-a9a9-8a0ab8c01a98 -->

You can query with `find`, update one document and build a pipeline. **Next:** [[databases/engines/mongodb/04-querying-2|04 — Querying 2: find, Updates and Pipelines, Worked]], which runs `find` on tags and nested fields and walks a pipeline stage by stage.

## Related
<!-- bite: 7a150a46-bd20-4559-b491-fbcc78288c07 -->

- Theory counterparts: [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]] and [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]].
- The same evening report in the relational engine: [[databases/engines/postgresql/03-querying|PostgreSQL 03 — Querying]], where left joins provided the zero rows this lesson's pipeline must start from customers to obtain.
- Subject home: [[databases/engines/mongodb/index|MongoDB]].

## About this lesson
<!-- bite: fea55f1a-8c4f-4dd5-a315-b0ac888be222 -->

**Level:** Beginner to intermediate. Part of the MongoDB subject, part 1 of 2 on querying. Covers find filters with comparison, logical and array operators, dot notation, projection, sorting and counting, single-document update operators as shapes, and aggregation stages `$match`, `$group`, `$sort`, `$project`, `$unwind` and `$lookup` with stepped counts. Folded from the former NoSQL reference sections 3.3 on operations and 3.6 on the aggregation pipeline, adapted to the Mama Put seed and credited here; the reference's per-user revenue pipeline becomes this lesson's per-customer and per-dish reports. Written, not run: every count, including stage counts $[8, 7, 3, 3, 3]$ and $[8, 7, 5, 5, 5]$, is a Python model asserted in `scripts/diagrams/db_engines_mongodb.py`, update outcomes are taught as operator shapes with no results asserted, and result field shapes are queued for the first live run on the pinned `mongo:7`.
