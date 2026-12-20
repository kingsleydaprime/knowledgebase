---
id: bb94016f-9077-4cc3-ab4e-a3504711e52f
---

# Querying

**Querying in MongoDB is asking the server for documents matching a filter, or sending documents through a pipeline of named stages that filter, group, reshape and sort them.**

## Before you start
<!-- bite: 08eadfc3-c5ff-4587-827c-62acd13d2689 -->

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

Lesson 02 ended with four seeded collections and two modelled refusals learned. One order, Musa Bello's, is cancelled, and Ngozi Obi has no orders at all yet. Both facts will show up in this lesson's answers on purpose: the report must exclude the cancelled money, and a pipeline that starts from orders will not list the customers who spent nothing. Seed `createdAt` values increase with order id, so sorting by creation time and by id agree on this dataset.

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

Updates name a filter and an update document of operators. The common ones, taught here as shapes with their live outcomes queued, are `$set` to assign a field, `$unset` to remove one, `$inc` to add a number, `$push` to append to an array, `$pull` to remove matching elements, `$addToSet` to append only if absent, and `$min` and `$max` to move a value only in one direction. An upsert option inserts when the filter matches nothing. A find-and-modify form returns the document before or after the change, which lesson 05 uses for the guarded take, where the filter itself carries the guard.

Two disciplines matter from the first update. First, `updateOne` changes the first match and `updateMany` every match, so the filter is a safety decision, not a suggestion. Second, these are single-document operations: each document changes atomically on its own, and anything spanning documents needs the session machinery of lesson 05. This lesson shows the operators; it asserts no update outcomes, because none fall out of the seed counts the diagram script models.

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

## Worked example 1: dishes tagged rice
<!-- bite: e1f5d2f2-83fb-476c-b8aa-3e1a55a98fff -->

**Formula.** Keep a dish when its tags array contains the value: $\text{tags} \ni \text{rice}$, and for overlap, when tags share any element with the list $\{\text{vegan}, \text{rice}\}$.

**Knowns:** six dishes with tag sets: Jollof rice $\{\text{rice, party}\}$, Beans and plantain $\{\text{vegan, protein}\}$, Pounded yam and egusi $\{\text{swallow}\}$, Suya platter $\{\text{grill, spicy}\}$, Fried rice $\{\text{rice}\}$, Moi moi $\{\text{vegan, steam}\}$.

**Want:** dishes kept by the contains filter, and by the overlap filter $= ?$

## Worked example 1 continued: dishes tagged rice
<!-- bite: 95ffa842-fe68-41b0-b485-87504d891197 -->

**Put in the values:** contains rice keeps Jollof rice and Fried rice: **2 of 6**. Overlap with vegan or rice adds Beans and plantain (vegan) and Moi moi (vegan): **4 dishes**. In MongoDB the second question is the `$in` filter on the array field, and the first is plain equality on that field. Both counts are Python models on the seed; the PostgreSQL subject reached the same 2 and 4 with its contains and overlap operators, which is the comparison this subject exists to make.

![Dishes whose tags contain rice: Jollof rice and Fried rice, two of the six on the menu, modelled find.](images/mongo-03-rice-tags.svg)

## Worked example 2: calories above 600, from a nested field
<!-- bite: 2ed19d84-ed38-4c0e-80ad-79ebb7f4db84 -->

**Formula.** Dot notation reaches inside the nutrition document: keep dishes where $\text{nutrition.kcal} > 600$.

**Knowns:** kcal values in menu order are 640, 520, 780, 610, 590 and 340, with protein values 18, 16, 22, 31, 14 and 11.

**Want:** names and protein kept by the nested filter $= ?$

## Worked example 2 continued: calories above 600, from a nested field
<!-- bite: c5a4888f-4068-4e9e-b2ca-86587fdfb8ec -->

**Put in the values:** 640, 780 and 610 exceed 600; 520, 590 and 340 do not. Kept: **3 dishes** — Jollof rice with protein 18, Pounded yam and egusi with protein 22, and Suya platter with protein 31. The nested comparison needed no cast, because the stored kcal values are numbers, unlike the relational subject's text extraction, which had to convert before comparing. The price of that convenience is type discipline: a kcal stored as text would silently fail every numeric comparison, and the filter would answer 2 or fewer with no error.

![Calories per dish in the nutrition documents: three dishes sit above 600 kilocalories, modelled find.](images/mongo-03-kcal-filter.svg)

## Worked example 3: the evening pipeline, stage by stage
<!-- bite: d0d4e53c-5812-45b2-a422-923209c3c48c -->

**Formula.** Stage counts transform one into the next: $|\text{out}|$ after `$match`, then after `$group`, then after `$sort` and `$project`, with the grouped sums added back to the live total.

**Knowns:** 8 orders, order 6 cancelled at 1500. Live orders 1, 2 and 8 belong to customer 1; order 3 to customer 2; orders 4, 5 and 7 to customer 3.

**Want:** the count after every stage, the three group totals, and the groups' sum $= ?$

## Worked example 3 continued: the evening pipeline, stage by stage
<!-- bite: b5d59f38-38ea-4bc8-ab09-cab2eb0be302 -->

**Put in the values**, model first, code second:

- `$match` live orders: $8 \to \mathbf{7}$ documents, takings $23400 - 1500 = 21900$.
- `$group` by customer: $7 \to \mathbf{3}$ groups. Customer 3: $3600 + 1200 + 4000 = 8800$ over 3 orders. Customer 1: $3000 + 2000 + 3600 = 8600$ over 3 orders. Customer 2: $4500$ over 1 order.
- `$sort` by total descending: $3 \to 3$, largest first.
- `$project` reshape: $3 \to 3$ documents with customer ids named.

Stage counts are $[8, 7, 3, 3, 3]$, and the groups add back: $8800 + 8600 + 4500 = \mathbf{21900}$, agreeing with the `$match` total. That agreement is the regression check for any rewrite of this pipeline. The two customers with no live orders are absent from all 3 groups, for the structural reason section 4 gave.

![The per-customer pipeline stage by stage: 8 orders in, 7 after the match, 3 groups out, counts modelled in Python.](images/mongo-03-pipeline-stages.svg)

## Worked example 4: unwinding tags into rows
<!-- bite: e77a00a2-436b-4219-a915-d93d51674973 -->

**Formula.** Unwound rows $= \sum |\text{tags}|$ over all dishes; grouping those rows by tag counts each tag's dishes, where a dish with a tag contributes exactly one row for it.

**Knowns:** tag counts per dish are 2, 2, 1, 2, 1 and 2 across the six menu-order dishes.

**Want:** unwound rows, distinct tags, and the top tag count $= ?$

## Worked example 4 continued: unwinding tags into rows
<!-- bite: 921aec52-ad21-4d4a-b8f3-c34386fe02f9 -->

**Put in the values:** unwound rows $= 2 + 2 + 1 + 2 + 1 + 2 = \mathbf{10}$, from 6 dish documents. Grouping gives **8 tags**: rice 2 and vegan 2 at the top, and party, protein, swallow, grill, spicy and steam at 1 each. The group counts add back to the unwound rows: $2 + 2 + 1 + 1 + 1 + 1 + 1 + 1 = 10$. When that addition fails on your own run, a stage before the group filtered or unwound differently than you believe, and the stage counts are where to look.

![Tag counts after unwinding six dishes into ten rows: rice and vegan lead with two each, modelled pipeline.](images/mongo-03-tag-counts.svg)

## Worked example 5: group first, then look the dish up
<!-- bite: b3c1a0d3-1759-4ad6-9f94-5e8e3e3957da -->

**Formula.** Live orders group by dish, then each group looks up its one dish document: stage counts $[8, 7, 5, 5, 5]$ through match, group, lookup, sort and project.

**Knowns:** live takings per dish are Jollof rice 7500, Suya platter 6000, Fried rice 3600, Moi moi 3600 and Beans and plantain 1200. Each group key is a dish identifier present exactly once in `dishes`.

**Want:** per-dish takings in order, and documents matched per lookup $= ?$

## Worked example 5 continued: group first, then look the dish up
<!-- bite: 59e0228b-4a58-498b-824b-4e16fef3cc38 -->

**Put in the values:** after `$match`, 7 documents remain. `$group` by dish gives **5 groups** with the takings listed in the knowns. `$lookup` against `dishes` matches **exactly 1 dish document per group**, 5 documents in and 5 out, because the lookup starts from groups, not from the 7 orders. `$sort` and `$project` keep 5. The same ranks the relational subject produced with a window function fall out of a group and a sort here, with the tie at 3600 sharing third place in the sorted list and no rank number computed at all. If a rank column is wanted, it is computed from the sorted groups afterwards, by the same greater-count rule the theory subject teaches.

![Live takings per dish after grouping and looking up dish names: the tie at 3600, modelled pipeline.](images/mongo-03-per-dish.svg)

## Common pitfalls
<!-- bite: 2362b3c1-8e2e-4772-8a68-9718a4a091e9 -->

1. **Starting a report from the wrong collection.** A pipeline from orders can never list orderless customers. Start from customers and look up orders when zeros are required.
2. **Filtering on a grouped field before it exists.** A post-group field such as `total` can only be matched after the `$group` stage. An earlier `$match` on it matches nothing.
3. **Trusting document order without a sort.** Collections and pipelines promise no order. Add a sort stage, with a tiebreaker such as `_id`, wherever order matters.
4. **Comparing across types.** A numeric filter against text-stored numbers matches nothing and errors nowhere. Seed and query must agree on types.
5. **Letting `$unwind` erase empty arrays.** A dish with no tags produces no unwound row by default. Decide whether that absence is the answer you want before unwinding.
6. **Counting groups as documents.** Three groups after `$group` are three documents with summed fields, not three orders. Stage counts only make sense named by stage.

## Limits: where pipeline querying bends
<!-- bite: 77851f4e-4626-420c-a1cf-6a7118f159b0 -->

- **A pipeline is a program you maintain.** Stages are imperative steps; a rewrite that changes one stage's output silently changes every later stage, which is why stage counts are this lesson's regression test.
- **Lookup is a join with costs and limits.** It works, and grouping before it keeps it small here, but a lookup over ungrouped documents multiplies work per document.
- **Updates here are single-document.** Nothing in this lesson makes two documents change together or not at all; that is lesson 05.
- **Exports of stage shapes are modelled.** The pipeline code is written to run, and its counts are Python models. Field names in results, especially projected nested paths, are queued for confirmation on the first live run.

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

## Check your understanding: worked problems
<!-- bite: 63e363ac-1a8e-424b-9ef7-7e2f9542b4d0 -->

Fresh data, same methods. The first two answers are asserted in the diagram script's quiz checks.

1. <!-- q: exact id="6773a24b" answer="6000" -->
   A fresh set of 4 orders has statuses and totals: active 1000, cancelled 500, active 2000, active 3000. A pipeline matches non-cancelled orders, then sums their totals. How many documents pass the match, and what is the sum?

   <details><summary>Answer</summary>

   3 documents pass, totalling 6000: $1000 + 2000 + 3000 = 6000$. The cancelled 500 never reaches the group stage.
   </details>

2. <!-- q: exact id="5a87de2d" answer="6" -->
   Three fresh documents carry tag lists of lengths 2, 1 and 3. Unwinding tags over all three produces how many documents?

   <details><summary>Answer</summary>

   6. Unwound rows are the sum of array lengths: $2 + 1 + 3 = 6$, the same addition as worked example 4 at a smaller size.
   </details>

3. <!-- q: open id="bed3bc82" -->
   Write the pipeline skeleton that totals live orders per customer, naming each stage's job in comments.

   <details><summary>Answer</summary>

   Model answer: `$match` non-cancelled, `$group` by `customerId` summing count and `total_naira`, `$sort` by the sum descending, `$project` the reshaped fields. On the seed the stage counts are 8, 7, 3, 3, 3.
   </details>

4. <!-- q: open id="703ce6d7" -->
   A pipeline must list every customer with a live total, including customers with no live orders. Starting from which collection, and with which stage, do you get the zeros?

   <details><summary>Answer</summary>

   Model answer: start from `customers`, then `$lookup` live orders by customer, unwind with empty-array preservation if needed, and group or project with a zero fallback. Starting from orders structurally cannot produce the zero rows.
   </details>

## Practice: the evening report, stage by stage
<!-- bite: a2c57d40-a53b-4c3c-9a7c-4a0720258b06 -->

1. Run the two modelled finds: rice-tagged dishes, and kcal over 600. Compare names and counts with worked examples 1 and 2.
2. Run the per-customer pipeline, printing or checking counts after `$match` and after `$group` before trusting the sorted output.
3. Run the unwind-and-group tag count, and verify the groups add back to 10.
4. Run the group-then-lookup per-dish pipeline and confirm each lookup matched exactly 1 dish.

**Done when** your stage counts read 8, 7, 3, 3, 3 for the per-customer report with totals 8800, 8600 and 4500, the tag groups add to 10, and every per-dish lookup matched 1. Until this runs live, those numbers stay labelled modelled in your notes.

## Before moving on
<!-- bite: 391b0f00-d311-4f3d-8d36-72b69d30d727 -->

You are ready for the next note when you can, without looking:

- write filters on nested and array fields, and say what each operator keeps;
- narrate a pipeline stage by stage with predicted counts;
- explain which collection a report must start from to see its zeros.

**Recap:** finds filter documents, pipelines transform them stage by stage, and stage counts are the regression test. The seeded answers — 2 rice dishes, 3 dishes over 600 kcal, 7 live orders in 3 customer groups totalling 21900, 10 unwound tag rows in 8 groups — are Python models here, ready to be confirmed or corrected by your first live run.

**Previous:** [[databases/engines/mongodb/02-modelling-the-data|02 — Modelling the Data]].

**Next:** [[databases/engines/mongodb/04-indexes|04 — Indexes]]. The same questions move to a 50,000-document copy, and `explain()` shows what each question examines.

## Related
<!-- bite: cce7754f-f815-4d41-8789-a212d1074a4d -->

- Theory counterparts: [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]] and [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]].
- The same evening report in the relational engine: [[databases/engines/postgresql/03-querying|PostgreSQL 03 — Querying]], where left joins provided the zero rows this lesson's pipeline must start from customers to obtain.
- Subject home: [[databases/engines/mongodb/index|MongoDB]].

## About this lesson
<!-- bite: d89b48f4-db1d-45d3-b751-9ed5f155f59a -->

**Level:** Beginner to intermediate. Lesson 03 of the MongoDB subject. Covers find filters with comparison, logical and array operators, dot notation, projection, sorting and counting, single-document update operators as shapes, and aggregation stages `$match`, `$group`, `$sort`, `$project`, `$unwind` and `$lookup` with stepped counts. Folded from the former NoSQL reference sections 3.3 on operations and 3.6 on the aggregation pipeline, adapted to the Mama Put seed and credited here; the reference's per-user revenue pipeline becomes this lesson's per-customer and per-dish reports. Written, not run: every count, including stage counts $[8, 7, 3, 3, 3]$ and $[8, 7, 5, 5, 5]$, is a Python model asserted in `scripts/diagrams/db_engines_mongodb.py`, update outcomes are taught as operator shapes with no results asserted, and result field shapes are queued for the first live run on the pinned `mongo:7`.
