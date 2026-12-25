---
id: 170de2b9-92bd-4122-a0b3-1836997ab945
---

# Indexes

**Indexes in MongoDB are sorted structures, kept beside a collection, that map field values to the documents holding them so a query can examine matching entries instead of every document.**

## Before you start
<!-- bite: 45ec43dd-32f9-4402-93b0-d3667db9e52f -->

You need:

- the seeded collections and pipeline habits from [[databases/engines/mongodb/03-querying-1|03 — Querying 1: find, Updates and Pipelines]];
- the theory counterpart: [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]] explains what an index is and why entries are sorted. This lesson teaches MongoDB's index kinds, its compound prefix rule, and how to read `explain()` shapes here.

**After this lesson you will be able to:**

1. grow a modelled 50,000-order copy and state what a scan examines on the model;
2. read an `explain()` shape by its stage and examined counts, labelled modelled until a live run;
3. choose among single-field, compound, multikey and unique indexes for Mama Put's questions;
4. predict whether a compound index serves a filter, from its prefix rule.

**How to study it:** predict examined counts before each example. This subject was written with no MongoDB server and no local mongo image, so every `explain()` shape here is a labelled model of the fields to expect, with counts asserted in Python, and the first live run is queued to replace the label.

## What indexes in MongoDB are
<!-- bite: 99e8982c-3a42-4ad2-b6db-030a0c8bffba -->

A filter over 50,000 orders either examines every document or follows an index, so how do single-field, compound and multikey indexes change what `explain()` reports? An index on one field orders entries by that field. A compound index orders by several fields in the order you declare them, and that order decides which filters it can serve. An index on an array field is multikey: it holds one entry per array element. Every index also costs writes, because each insert must add its entries, and storage, because entries are kept on disk. The `_id` index exists on every collection from the first document.

## Think of it like this
<!-- bite: 6fc3b9aa-9517-4e99-b3da-64b2ff60dcfc -->

Think of an index as the alphabetical card drawer behind the counter. Without it, finding every slip for Suya means reading the whole day's notebook. With a drawer sorted by dish, you pull only the Suya cards, in dish order. A compound drawer sorts first by customer, then by time inside each customer, so one customer's evening comes out already in time order.

**Where the picture stops working.** Cards never go stale, duplicate themselves or slow down the writing of new cards. Index entries do all three: a multikey index duplicates a dish once per tag, and every insert pays to file its cards in every drawer you declared.

## Where we stopped
<!-- bite: 51cc5659-8145-4990-a9f5-7188b46a8a34 -->

[[databases/engines/mongodb/03-querying-1|Lesson 03]] ended with stage-counted pipelines on eight orders, small enough that a scan examines almost nothing worth counting. This lesson grows a deliberately bigger copy to make index effects countable. The big copy is modelled here in Python, because no server was run while writing; on your first live run the same pattern is the seeding recipe, stated in section 1.

## Terms used in this lesson
<!-- bite: 22abb392-8be5-49fa-bbd2-716b0393e4c5 -->

1. **Collection scan**: This is a query reading documents by walking the collection itself instead of an index, reported in a modelled plan shape as a scan stage over the collection.
2. **Single-field index**: This is an index on one field, such as dish identifier or creation time.
3. **Compound index**: This is an index on several fields in declared order, such as customer identifier then creation time descending.
4. **Prefix rule**: This is the rule that a compound index serves a filter on its leading fields, in order, and not on a later field alone.
5. **Multikey index**: This is an index on an array field, holding one entry per element, so a dish with two tags files two entries.

## More terms used in this lesson
<!-- bite: 2838198d-39cd-4656-b038-ac937dd39341 -->

6. **Unique index**: This is an index that also refuses a second entry with the same key value, such as a customer phone number.
7. **Explain**: This is the `explain()` operation reporting the plan a query is reported as using, with stages and examined counts to read like a receipt.
8. **Examined**: This counts documents or keys a plan looked at, as distinct from the documents it returned.

## 1. Grow the big copy, as a stated pattern
<!-- bite: 10be29bf-d832-4203-958a-daf4cc5907f7 -->

The PostgreSQL subject seeded 50,000 orders for its index lesson. This subject models the same scale with a pattern simple enough to count by hand and reproduce live: 50,000 orders in sequence, dish cycling through the six dishes, customer cycling through the five customers, and creation sequence increasing. On that pattern the counts fall out exactly. Dish 4, residue 3 in the six-cycle, owns 8,333 orders. Customer 1, residue 0 in the five-cycle, owns 10,000. Both counts are asserted over generated Python tuples in the diagram script; no database was seeded with them while writing.

A second modelled pattern serves the multikey example: 20,000 dishes in which exactly 200 carry both tags rice and party, the pattern the relational subject used for its multi-value index lesson. Keeping the pattern and changing the engine is the point of the comparison.

## 2. Read explain like a receipt
<!-- bite: 77d82bee-d643-4aa2-9aec-e99ef4415b1a -->

Run a query through `explain()` in two recorded flavours when you have a server: a winning-plan shape without execution, and an execution shape with examined counts. Read the fields, in this order:

```javascript
db.orders.find({ "items.dishId": ObjectId("...") }).explain("executionStats")
```

- The winning plan's stage names say the road taken: a collection scan stage over the collection, or an index scan stage fetching documents by key.
- `nReturned` counts documents the query returns.
- `totalDocsExamined` counts documents looked at.
- `totalKeysExamined` counts index entries looked at, which a collection scan does not produce in the same way.
- A sort stage present or absent says whether ordering was paid separately.

Every shape in this lesson is labelled modelled. The field names above are the receipt lines to verify on your first live run; the counts attached to them in the examples are Python model counts for the stated patterns, never observed server output, and no execution time is quoted anywhere in this subject.

## 3. Three families, and the unique rule
<!-- bite: e2dec190-cf3a-4f88-9231-5cf6b34174c0 -->

```javascript
db.dishes.createIndex({ price_naira: 1 })
db.orders.createIndex({ customerId: 1, createdAt: -1 })
db.dishes.createIndex({ tags: 1 })
db.customers.createIndex({ phone: 1 }, { unique: true })
db.payments.createIndex({ provider_ref: 1 }, { unique: true })
```

Four decisions cover Mama Put's questions. A **single-field** index serves equality and range filters on that field, in either direction of travel. A **compound** index serves filters by its prefix: customer-then-time serves a customer filter, sorted newest first inside the customer, with no separate sort. Equality fields belong before the sort field, and the range test, if any, after it, because that is the declared order entries are stored in. A later field alone is not served, however selective it looks. A **multikey** index is created on an array field such as `tags` or `items.dishId`; each element files its own entry pointing at the same document, which is why worked example 3 counts entries separately from documents. A **unique** index adds a refusal: the second document with the same phone or provider reference is rejected, the closest thing MongoDB has to the relational subject's unique constraints.

The reference material also names text indexes for word search, sparse and partial indexes for subsets of documents, time-to-live indexes that delete documents after a stated age, and wildcard indexes over many fields. They are real families with real costs; this teaching subject creates none of them on the seed, and names them here so a reader meets them as options rather than surprises. Listing and dropping indexes use the collection's index listing and drop-by-specification forms; [[databases/engines/mongodb/11-operating-it|lesson 11]] returns to watching which indexes earn their keep.

## Worked example 1: the scan receipt, modelled
<!-- bite: 642a179d-0391-472a-8c11-c589c2d46318 -->

**Formula.** A collection scan examines $|\text{collection}|$ documents and returns the matches; matches $= |\text{collection}| - \text{removed}$, where removed counts documents the filter rejected.

**Knowns:** the modelled big copy holds 50,000 orders. Dish 4 owns 8,333 of them on the stated cycle.

**Want:** documents examined and removed by a scan filtering dish 4, against keys examined on the modelled index shape $= ?$

## Worked example 1 continued: the scan receipt, modelled
<!-- bite: 8d7638b4-1dff-44df-b0de-c867a670b221 -->

**Put in the values:** the scan examines **50,000** documents, keeps **8,333** and removes $50000 - 8333 = \mathbf{41667}$. The modelled index shape for the same filter examines **8,333 keys**, one per matching document on this pattern, and returns the same 8,333. The gap between 50,000 examined and 8,333 examined is the whole lesson in one subtraction. It is a Python pattern count, not an `explain()` run: when you seed the pattern live, your receipt should show those examined numbers if the pattern seeded as stated, and any difference means the pattern, not the arithmetic, diverged.

![Modelled examined counts for the dish 4 filter: a 50000-document scan against 8333 index keys.](images/mongo-04-scan-shapes.svg)

## Worked example 2: compound order, and no sort
<!-- bite: 5b5bd1df-be9b-48af-b8d4-b2486ea4c6a8 -->

**Formula.** A compound customer-then-time index holds one customer's entries already in time order: keys examined $= |\text{that customer's orders}|$, sorts paid $= 0$. A customer-only index examines the same keys and then sorts them.

**Knowns:** the modelled big copy gives customer 1 exactly 10,000 orders. The question is customer 1's orders, newest first.

**Want:** keys examined and sorts under each index shape $= ?$

## Worked example 2 continued: compound order, and no sort
<!-- bite: d65d805c-4848-4610-a836-66d2854723b8 -->

**Put in the values:** compound, **10,000 keys examined, 0 sorts**, because descending creation time is the stored order inside the customer prefix. Customer-only, **10,000 keys examined plus a sort of 10,000 rows**. Same answers, different work, and the difference is visible in the modelled receipt as a missing sort stage. The prefix rule rides along: the same index serves a customer filter without a time condition, and refuses to serve a time-only filter, because time is never the leading field of any entry.

![The compound prefix rule on the modelled plan: customer filters served, time-only filters not served.](images/mongo-04-compound-prefix.svg)

## Worked example 3: multikey entries are not documents
<!-- bite: 6da58094-20e2-48e6-b225-865e77e329d5 -->

**Formula.** Multikey entries $= \sum |\text{array}|$ over all documents; matched documents are the distinct documents among matching entries.

**Knowns:** the 6 seed dishes carry tag counts 2, 2, 1, 2, 1 and 2. The modelled big pattern has 20,000 dishes, 200 of them carrying both rice and party and the rest carrying one tag each.

**Want:** seed multikey entries, big-pattern entries, and big-pattern matches $= ?$

## Worked example 3 continued: multikey entries are not documents
<!-- bite: 767dedd5-5c66-4010-8c45-96a2e390cd98 -->

**Put in the values:** seed entries $= 2 + 2 + 1 + 2 + 1 + 2 = \mathbf{10}$ entries for 6 documents. Big pattern entries $= 200 \times 2 + 19800 \times 1 = \mathbf{20200}$ entries, and the rice-and-party filter keeps **200 documents** out of 20,000, the same kept count the relational subject's multi-value index lesson observed on its scratch pattern. Entries and documents answer different questions: entries size the index and its write cost, documents are what the query returns. A dish matched by two of its own tag entries is still one dish in the answer.

![Multikey tag entries: 10 on the seed menu against 20200 on the modelled 20000-dish pattern.](images/mongo-04-multikey-entries.svg)

## Worked example 4: the unique refusal, modelled
<!-- bite: 1f44cc5e-b376-482b-98a3-8bbefe79e504 -->

**Formula.** A unique index admits one document per key value: admitted $= |\text{distinct keys}|$, refused duplicates add $0$ documents.

**Knowns:** the 5 seed phones are distinct. The 7 payment provider references are distinct. A modelled duplicate phone insert is attempted against the 5.

**Want:** documents after the duplicate attempt $= ?$

## Worked example 4 continued: the unique refusal, modelled
<!-- bite: dc2b1f11-c91c-4956-8277-827f35e508a1 -->

**Put in the values:** distinct phones $= \mathbf{5}$, so a unique phone index accepts all 5 customers, and the duplicate attempt is refused in the model, leaving **5 customer documents, 0 added**. The same shape holds for `provider_ref` over 7 distinct teaching references. This is the model of the rule asserted in Python; the server's refusal wording on a live run is the queued check, and no wording is quoted here. Uniqueness is a key rule, not a range rule: it says nothing about whether a phone looks plausible, which remains application validation.

![A duplicate phone under a modelled unique index: five distinct phones stay five, zero documents added.](images/mongo-04-unique-refusal.svg)

## Common pitfalls
<!-- bite: e1f007e4-e3fe-4d56-9328-85fc9e331a1b -->

1. **Reading modelled shapes as observed output.** Every `explain()` number here is a Python pattern count. The receipt fields are the lesson; the first run replaces the label.
2. **Declaring compound fields in the wrong order.** A time-then-customer index cannot serve a customer-only filter. Equality first, sort field next, range last.
3. **Expecting a later compound field to serve alone.** The prefix rule forbids it, however selective that field is by itself.
4. **Confusing multikey entries with documents.** Ten tag entries over six dishes file two dishes twice each. Count entries for cost, documents for answers.
5. **Indexing everything.** Each index costs writes and storage forever. Declare indexes for stated questions, and audit them in [[databases/engines/mongodb/11-operating-it|lesson 11]].
6. **Treating unique as validation.** Unique refuses duplicates; it does not prove a phone, price or reference is well-formed. Shape rules are the validator's job from [[databases/engines/mongodb/02-modelling-the-data|lesson 02]].

## Limits: where indexes bend
<!-- bite: 187406f6-b1d6-463b-a6ca-a3a0c5ea5b7a -->

- **An index narrows examination; it does not skip scattered fetches.** Matching 8,333 of 50,000 documents by key still means visiting those 8,333 documents wherever they lie.
- **Index shapes here are modelled receipts.** Stage names and field names are taught, counts are pattern arithmetic, and timings are never quoted. Your live receipt governs.
- **Write cost is permanent.** Every declared index is paid on every insert and update of its fields, including in the big copy you seed only to measure.
- **Compound order is a commitment.** Reordering fields means a new index; the old one's prefix service does not transfer.

## Check your understanding
<!-- bite: 73854dfc-f4ab-461b-b3d8-7620e02988ad -->

Try each one before you open the answer.

1. <!-- q: exact id="95e054e0" answer="41667" -->
   On the modelled 50,000-order copy, a scan filtering dish 4 keeps 8,333 documents. How many does it remove?

   <details><summary>Answer</summary>

   41667. Examined 50000, kept 8333, removed $50000 - 8333 = 41667$, the scan receipt of worked example 1.
   </details>

2. <!-- q: mcq id="0e085bb3" -->
   A compound index on customer then creation time is asked for creation-time-only orders, newest first, across all customers. What does the prefix rule say?

   - [ ] Served, because creation time is indexed
   - [x] Not served on that field alone; creation time is never the leading field
   - [ ] Served if the filter is selective enough
   - [ ] Served after a sort stage is added

   <details><summary>Answer</summary>

   Not served. Every entry begins with a customer, so a time-only question has no prefix to enter the index by. A separate time-leading index is a different declaration with its own cost.
   </details>

3. <!-- q: open id="f2d6187c" -->
   Why do six seed dishes produce ten multikey tag entries?

   <details><summary>Answer</summary>

   Model answer: the index files one entry per array element. Tag counts 2, 2, 1, 2, 1 and 2 sum to 10 entries pointing at 6 documents, as in worked example 3.
   </details>

4. <!-- q: exact id="448dfb10" answer="0" -->
   In the modelled compound shape for customer 1's newest-first orders, how many sorts are paid?

   <details><summary>Answer</summary>

   0. The keys are already in descending creation order inside the customer prefix, 10000 keys examined and no sort stage.
   </details>

5. <!-- q: mcq id="f383d540" -->
   A duplicate phone insert against a unique phone index, on the model, changes the customer count by how much?

   - [ ] It adds a sixth customer
   - [ ] It overwrites the first customer
   - [x] It adds 0 documents; the count stays 5
   - [ ] It deletes the original phone entry

   <details><summary>Answer</summary>

   Unique refuses the duplicate. Distinct keys are 5 before and after, and the refused write adds nothing, whatever wording a live server uses to say so.
   </details>

## Check your understanding: worked problems
<!-- bite: 17c397de-3dea-4995-b2dd-ffd1f64fe1fd -->

Fresh copies, same methods. The first two answers are asserted in the diagram script's quiz checks.

1. <!-- q: exact id="0515a6c7" answer="19800" -->
   A modelled 20,000-dish copy has a filter keeping 200 dishes. A scan of the whole copy removes how many documents?

   <details><summary>Answer</summary>

   19800. Removed $= 20000 - 200 = 19800$, against 200 kept, the scan side of worked example 3's pattern.
   </details>

2. <!-- q: exact id="e1dda8f1" answer="10000" -->
   On the modelled 50,000-order pattern, customer 1 owns one order in five. How many orders does customer 1 own?

   <details><summary>Answer</summary>

   10000. One fifth of 50000 is 10000, and it is also the key count in worked example 2's compound shape.
   </details>

3. <!-- q: open id="b7ae8c4e" -->
   Name the `explain()` fields you would read to tell a scan receipt from an index receipt, and what examined count each side carries on the model.

   <details><summary>Answer</summary>

   Model answer: the stage name tells the road; `totalDocsExamined` is 50000 on the modelled scan against `totalKeysExamined` near 8333 on the modelled index shape for the dish filter, with `nReturned` 8333 on both. Fields are the lesson, numbers are the pattern.
   </details>

4. <!-- q: open id="9d6a9a37" -->
   A question asks for orders by creation time across all customers, and another asks for one customer's orders newest first. Which single compound declaration serves the second and not the first, and why?

   <details><summary>Answer</summary>

   Model answer: customer then creation time descending. It serves the customer prefix in stored time order, and by the prefix rule no entry leads with creation time, so the across-all-customers question cannot enter by it.
   </details>

## Practice: three receipts, labelled honestly
<!-- bite: 33a05543-a99f-4d88-9ab9-19cfeb774997 -->

1. Seed the stated 50,000-order pattern on your first live server, then run the dish filter through `explain()` with execution stats. Compare examined counts with worked example 1, and record any difference as a pattern difference or a shape difference.
2. Create the compound customer-then-time index and compare the sort stage's presence with worked example 2.
3. Create the multikey tags index on the seed dishes and count entries against worked example 3's 10.
4. Attempt the duplicate phone against a unique index and record the server's actual refusal wording beside the model.

**Done when** your receipts show the modelled examined counts or you have written down where they differ and why, the compound plan carries no sort for the newest-first question, and the unique refusal is recorded in the server's own words.

## Before moving on
<!-- bite: abc2e9ae-2b42-4960-bbd2-2a9ca5f29290 -->

You are ready for the next note when you can, without looking:

- subtract kept from examined to narrate a scan receipt;
- state the prefix rule and apply it to a new compound declaration;
- separate multikey entries from documents, and unique refusals from validation.

**Recap:** a scan examines 50,000 and removes 41,667 to keep dish 4's 8,333 on the model; a compound index serves its prefix in stored order with no sort; a multikey index files one entry per element; and a unique index refuses duplicates while proving nothing about shape. Every receipt here is a labelled Python model queued for your first live `explain()`.

**Previous:** [[databases/engines/mongodb/04-querying-2|04 — Querying 2: find, Updates and Pipelines, Worked]].

**Next:** [[databases/engines/mongodb/06-transactions-and-concurrency|06 — Transactions and Concurrency]]. Single documents already change atomically; here several documents learn to change together, or not at all.

## Related
<!-- bite: a7602ba1-fdeb-4a25-9e82-eb9d698fea16 -->

- Theory counterpart: [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]].
- The same scale question in the relational engine: [[databases/engines/postgresql/04-indexes|PostgreSQL 04 — Indexes]], where B-tree, multi-value and range-summarising indexes were observed on scratch runs this subject can only model.
- Subject home: [[databases/engines/mongodb/index|MongoDB]].

## About this lesson
<!-- bite: 8f2303cc-9bee-4327-ac88-5d700ac8d053 -->

**Level:** Intermediate. Part of the MongoDB subject. Covers single-field, compound and multikey indexes, the compound prefix rule, unique indexes, and reading `explain()` stage and examined fields. Folded from the former NoSQL reference section 3.7 on indexes, with its text, sparse, partial, time-to-live and wildcard families named as options rather than taught on the seed, and its compound-order warning kept as the lesson's prefix rule. Written, not run: the 50,000-order and 20,000-dish patterns, examined counts 50,000 against 8,333 and 10,000 with no sort, multikey entries 10 and 20,200, and the unique refusal are Python models asserted in `scripts/diagrams/db_engines_mongodb.py`; no `explain()` output, index size or timing was observed, and the first live receipts are queued in the practice section.
