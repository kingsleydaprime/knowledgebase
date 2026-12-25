---
id: f964c294-d07c-418c-91ae-223be4dec418
---

# Indexes

**An index in PostgreSQL is a separate sorted structure the server maintains beside the table, mapping column values to the heap pages holding matching rows, at the price of extra writes and disk.**

## Before you start
<!-- bite: 18db8cf7-1cde-40f0-b098-eec3938c6b50 -->

You need:

- the seeded tables from [[databases/engines/postgresql/03-querying|03 — Querying]];
- the theory counterpart [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]] for why an index turns a scan into a search. This lesson teaches PostgreSQL's three index families in this subject, B-tree, GIN and BRIN, and the exact plan words that describe them.

**After this lesson you will be able to:**
1. grow a 50,000-order copy of the table and read its size in pages;
2. read `EXPLAIN ANALYZE` output: rows kept, rows removed, buffers touched, heap blocks exact or lossy;
3. choose between a B-tree and a GIN index for equality and containment questions, and a BRIN index for physically ordered time ranges;
4. explain the leftmost rule for a composite B-tree, with a plan as evidence.

**How to study it:** run each plan before reading its breakdown. Predict the node type first: scan, or index, and which index.

## What indexes in PostgreSQL are
<!-- bite: 416c79c6-bdc1-4001-a7ee-01bf4284f577 -->

PostgreSQL finds one dish among 50,000 orders three different ways, so which index shape helps which question, and how do you read the plan that proves it? A B-tree index suits equality and range questions on ordered values. A GIN index, a generalised inverted index, suits containment questions inside arrays and JSON documents, where one row must be findable by each of its elements. A BRIN index, a block range index, stores only a tiny summary per block range and suits data physically written in order, such as orders arriving by time. `EXPLAIN ANALYZE` runs the query and then reports what actually happened, node by node.

## Think of it like this
<!-- bite: 2d722d5e-1134-425d-9da3-3c63072ae100 -->

Think of the heap as Mama's notebook, page after page. A B-tree is an index card drawer sorted by dish: open the `4` drawer, get the page list. A GIN index is a card per ingredient: every dish listing rice has a rice card pointing at its page. BRIN is a sticky note on each bundle of pages saying the dates inside, good enough to skip whole bundles, never exact enough to name the row.

**Where the picture stops working.** Cards are made once. PostgreSQL maintains every index on every insert and update, forever. An index you never query still taxes every write. That trade is the whole lesson.

## Where we stopped
<!-- bite: 695d7e35-3177-4a0a-b155-b436ad9c4588 -->

[[databases/engines/postgresql/03-querying|Lesson 03]] ended with correct answers over 8 orders, where any plan is instant and teaches nothing about cost. This lesson grows a deliberate copy for cost questions: `orders_big` with 50,000 orders written in time order, and `dishes_big` with 20,000 dishes for the GIN question. The seeded `orders` table stays untouched for reports.

## Terms used in this lesson
<!-- bite: 13ce0546-b73e-42bb-9a45-7d944b3152b6 -->

1. **Heap**: This is the table's main storage: rows in pages, in the order they were written by default. Indexes point into the heap; the heap holds the data.
2. **B-tree**: This is the balanced tree index PostgreSQL builds for `CREATE INDEX` without a method. It answers equality and range questions on one column or a leftmost prefix of several.
3. **GIN index**: This is an inverted index for composite values. One index entry exists per element, so an array or document can be found by any element it contains.
4. **BRIN index**: This is a summary index "block range index". It keeps one small summary per range of heap blocks and can only say "rows like this may be in these ranges", after which the heap is rechecked.
5. **Plan**: This is the tree of nodes the server ran, printed by `EXPLAIN`. Each node names its scan type, rows produced, loops, and buffers touched.
6. **Buffers**: This is the count of pages read or found in cache during the run, split into shared hits and shared reads in `EXPLAIN (ANALYZE, BUFFERS)`.

## 1. Grow the big copy
<!-- bite: fa0f00f7-79f8-402a-863b-2d1f8dbab6d9 -->

```sql
CREATE TABLE orders_big (LIKE orders INCLUDING DEFAULTS);
INSERT INTO orders_big
  (id, customer_id, dish_id, quantity, total_naira, status, fulfilment, delivery_address, created_at)
OVERRIDING SYSTEM VALUE
SELECT g, 1 + (g % 5), 1 + (g % 6), 1 + (g % 3), 1500, 'collected', 'pickup', NULL,
       '2026-01-01 08:00:00+01'::timestamptz + (g || ' minutes')::interval
FROM generate_series(1, 50000) AS g;
ALTER TABLE orders_big ADD PRIMARY KEY (id);
ANALYZE orders_big;
```

Two PostgreSQL details hide here. `LIKE ... INCLUDING DEFAULTS` copies defaults but not the identity property, so ids are supplied explicitly with `OVERRIDING SYSTEM VALUE`. And `ANALYZE` refreshes the planner's statistics; without it the server plans from guesses about an empty table. Scratch measured the result: 50,000 rows in 618 heap pages, about 80.9 rows per page, heap size 4944 kB. That page count is the unit every plan below is read in.

## 2. Read a plan like a receipt
<!-- bite: d05f64c3-7cea-43ca-b246-56abead759d9 -->

Run the dish count with no secondary index yet:

```sql
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF)
SELECT count(*) FROM orders_big WHERE dish_id = 4;
```

Scratch answered with a `Seq Scan`, 8333 rows kept, 41667 rows removed by filter, 618 buffers hit, execution about 4.6 milliseconds on that machine. Read it as a receipt: the server read every page, kept one row in six, and threw the rest away. `COSTS OFF` removes the planner's estimates so the actuals stand alone; in production you keep costs on to compare estimate against reality, which the theory counterpart teaches.

## 3. Three index families, three questions
<!-- bite: b6049c72-0ffc-4e55-a6aa-169ccd494578 -->

A B-tree on `dish_id`, a BRIN on `created_at`, and a GIN on a dish's `tags` each answer a different shape of question. Create them, then re-run the same questions:

```sql
CREATE INDEX orders_big_dish_idx ON orders_big (dish_id);
CREATE INDEX orders_big_created_brin ON orders_big USING brin (created_at);
CREATE INDEX dishes_big_tags_gin ON dishes_big USING gin (tags);
```

The sections below read the three scratch plans in turn. One composite rule needs stating now: an index on `(customer_id, created_at)` helps questions naming `customer_id` first, and helps `customer_id` plus a time range, but a time-range question alone cannot use its leftmost column. Scratch confirmed it: the same day window cost 19 buffers through the composite with customer named, against 133 through BRIN alone.

## Worked example 1: the seq scan receipt
<!-- bite: 2f22d699-5130-48b9-8bd0-af49b224ec77 -->

**Formula.** A scan keeps $\text{kept}$ rows and removes the rest: $\text{removed} = \text{total} - \text{kept}$, and pages read equal the heap's page count when nothing narrows the search.

**Knowns:** 50000 rows, 618 pages. Dish 4 is every sixth row by construction, so kept is about one sixth.

**Want:** kept, removed, and buffers $= ?$

## Worked example 1 continued: the seq scan receipt
<!-- bite: 3cb6c575-1361-4ea6-a70a-6eb2109ba9e4 -->

**Put in the values:**

- Total rows: $50000$.
- Kept by the filter: $\mathbf{8333}$.
- Removed: $50000 - 8333 = \mathbf{41667}$.
- Buffers: $\mathbf{618}$, the whole heap, because a sequential scan has no narrower path.

The scratch plan said exactly: `Seq Scan ... rows=8333`, `Rows Removed by Filter: 41667`, `Buffers: shared hit=618`. Rows per page check: $50000 / 618 = 80.9$, which is why one kept row in six still forces all 618 pages to be read.

![The sequential scan receipt: 50000 rows in 618 pages, 8333 kept and 41667 removed by the filter.](images/pg-04-seq-scan.svg)

## Worked example 2: a B-tree on dish_id, and what bitmap means
<!-- bite: 9e90eb99-8305-4cfb-8ad2-e71461581f90 -->

**Formula.** A B-tree narrows to matching entries; a bitmap heap scan then visits the heap pages those entries name. Pages visited now depend on where matches physically sit, scattered or clustered.

**Knowns:** dish 4 rows are every sixth row, spread through all 618 pages. The B-tree index on scratch measured 360 kB.

**Want:** rows returned, heap blocks, and what did not improve $= ?$

## Worked example 2 continued: a B-tree on dish_id, and what bitmap means
<!-- bite: 2781e544-4ca7-469c-bebc-8a0e2f878280 -->

**Put in the values:** the scratch plan after `CREATE INDEX orders_big_dish_idx` showed a `Bitmap Heap Scan` with `Heap Blocks: exact=618` and a `Bitmap Index Scan` returning 8333 rows. Execution dropped from about 4.6 milliseconds to about 2.1 milliseconds on that machine, with buffers shared hit 621 and read 9 in that run.

The honest reading: the index found the rows without scanning them, but because dish 4 is scattered through every page, the heap part still touched all 618 blocks. A B-tree wins biggest when matches cluster, or when you need one row: the primary key lookup for id 42424 cost 4 buffers hit plus 2 reads on scratch, against 618 for the table. Same table, same server, different question shapes.

![Pages touched by the whole-heap scan against the BRIN one-day window: 618 pages against 133 buffers.](images/pg-04-pages-read.svg)

## Worked example 3: GIN for the tags question
<!-- bite: 4d0332a6-481d-434c-a6f4-b5bdb7662e29 -->

**Formula.** GIN inverts the array: one entry per element, so containment asks "which rows have an entry for every asked element". Kept rows are those dishes; removed rows are the rest.

**Knowns:** `dishes_big` holds 20000 dishes. Exactly 200 carry both `rice` and `party`, by the generation rule `g % 100 = 0`. Before any index, the scratch seq scan removed 19800 rows.

**Want:** kept and removed after the GIN index $= ?$

## Worked example 3 continued: GIN for the tags question
<!-- bite: 406922d7-f6d7-45d3-a513-78667646e654 -->

**Put in the values:**

- Total dishes: $20000$.
- Kept by containment: $\mathbf{200}$.
- Removed: $20000 - 200 = \mathbf{19800}$.

After `CREATE INDEX ... USING gin (tags)` (48 kB on scratch), the plan became a bitmap scan whose heap blocks were `exact=200`: precisely the pages of the 200 matching dishes, against 267 heap buffers for the earlier seq scan. A B-tree on `tags` cannot answer this `@>` question at all, because the array as a whole has no single sorted position for its elements. The same shape answered the JSONB containment question on `nutrition` with its own GIN index: 200 kept of 20000, exact=200 heap blocks, 80 kB index on scratch.

![Dishes matching both tags: 200 kept against 19800 removed by the filter before the GIN index.](images/pg-04-gin-kept.svg)

## Worked example 4: BRIN, the sticky note that says maybe
<!-- bite: ba857ec6-206e-4b76-a8a7-d2fe4c406f42 -->

**Formula.** BRIN summaries cover block ranges (128 pages each by default). A day question asks the summaries, then rechecks candidate pages: $\text{examined} = \text{kept} + \text{rechecked away}$.

**Knowns:** one day of `orders_big` holds 1440 orders. Scratch BRIN plan: `Heap Blocks: lossy=128`, `Rows Removed by Index Recheck: 8928`, buffers 133, index size 24 kB.

**Want:** examined rows, and buffers saved against the 618-page heap $= ?$

## Worked example 4 continued: BRIN, the sticky note that says maybe
<!-- bite: ecc25774-dd91-4628-9227-2f42813d2177 -->

**Put in the values:**

- Kept after recheck: $\mathbf{1440}$.
- Removed by recheck: $\mathbf{8928}$.
- Examined in candidate ranges: $1440 + 8928 = \mathbf{10368}$ rows.
- Rows per summary range check: $10368 / 128 = \mathbf{81}$ rows per page, matching the heap's 80.9.
- Buffers saved: $618 - 133 = \mathbf{485}$ fewer pages than the whole heap.

The word `lossy` is the tell: BRIN's summary says these 128 blocks might contain the day, and the heap recheck throws away 8928 rows that were never in it. In exchange the index costs 24 kB against the B-tree's 360 kB on the same table. BRIN earns its place only when physical order matches the question, as time-ordered orders do; shuffle the rows and the sticky notes say "maybe" everywhere.

![BRIN narrows the day question to 128 candidate blocks; the heap recheck examines 10368 rows and keeps 1440.](images/pg-04-brin-recheck.svg)

## Common pitfalls
<!-- bite: 6b30f354-bd27-46fc-bb15-066ead68db6c -->

1. **Indexing every column "just in case".** Every index is maintained on every write and costs disk. The lesson's three indexes each answer a named question; unnamed indexes are pure tax.
2. **Expecting a B-tree to answer array containment.** `@>` over `tags` needs GIN. A B-tree on the whole array answers equality of the whole array, a different question.
3. **Trusting BRIN on shuffled data.** BRIN summaries assume nearby rows are alike. Random physical order makes every range a maybe, and the recheck reads the table anyway.
4. **Skipping `ANALYZE` after a bulk load.** The planner then guesses from stale statistics. Scratch sizes were read only after `ANALYZE`.
5. **Reading execution time as a promise.** A millisecond figure belongs to the machine and cache state that produced it. Rows, buffers and heap blocks are the portable evidence.
6. **Forgetting the leftmost rule.** `(customer_id, created_at)` does not serve a bare `created_at` question; the least significant column is not a shortcut into the tree.

## Limits: where indexes bend
<!-- bite: c8a59bcb-7b50-4d26-a23f-3d1045453a74 -->

- **An index narrows pages; clustering decides the heap bill.** Dish 4's B-tree plan still touched 618 heap blocks because matches were scattered. Index plus physical order is the full story.
- **BRIN is lossy by design.** It trades exactness for a 24 kB index; the recheck cost is the price, quoted in rows removed by recheck.
- **Writes pay for read speed.** [[databases/engines/postgresql/06-how-it-stores-data|Lesson 06]] shows the heap side of that bill, where every index gains an entry per non-HOT update.
- **Small tables ignore indexes.** On the 8-row seeded `orders`, a seq scan is the correct plan; the planner is right to skip the index, and forcing it teaches nothing.

## Check your understanding
<!-- bite: 67687272-38fb-413f-a981-fb87bb7156b3 -->

Try each one before you read the answer. The big tables are the section's `orders_big` (50000 rows, 618 pages) and `dishes_big` (20000 rows).

1. <!-- q: exact id="c52c2fdb" answer="41667" accept="41,667" -->
   The pre-index seq scan on `orders_big` kept 8333 rows. How many did it remove by filter?

   <details><summary>Answer</summary>

   41667, by $50000 - 8333$, as in worked example 1.
   </details>

2. <!-- q: mcq id="4328a3db" -->
   Which index family answers `tags @> ARRAY['rice','party']` on a large dishes table?

   - [ ] B-tree on `tags`
   - [x] GIN on `tags`
   - [ ] BRIN on `tags`
   - [ ] The primary key

   <details><summary>Answer</summary>

   GIN. It indexes each element, so containment finds rows holding every asked element. A B-tree orders whole arrays, which is a different question.
   </details>

3. <!-- q: open id="0555a825" -->
   In the BRIN plan, what does `Heap Blocks: lossy=128` mean, in your own words?

   <details><summary>Answer</summary>

   Model answer: the summary said 128 blocks might contain matches, without certainty, so the heap had to recheck those blocks row by row. Lossy summaries trade exactness for a tiny index.
   </details>

4. <!-- q: exact id="69f0a3a0" answer="133" -->
   The BRIN day-window plan reported how many buffers in total on scratch?

   <details><summary>Answer</summary>

   133, against 618 pages for the whole heap: 485 fewer, as in worked example 4.
   </details>

5. <!-- q: mcq id="e95b80fa" -->
   An index exists on `(customer_id, created_at)`. Which question can it serve alone?

   - [ ] `WHERE created_at >= ...` with no customer named
   - [x] `WHERE customer_id = 3 AND created_at >= ...`
   - [ ] `WHERE total_naira > 100`
   - [ ] `WHERE tags @> ARRAY['rice']`

   <details><summary>Answer</summary>

   The customer-first question. The leftmost rule means the tree is entered through `customer_id`; scratch showed that form costing 19 buffers against 133 by BRIN alone.
   </details>

## Check your understanding: worked problems
<!-- bite: 0f9dc30b-aef0-4072-bf98-dad11e5f8640 -->

Read each plan shape and answer. Fresh rows, same reading method.

1. <!-- q: open id="10341dd2" -->
   A plan shows `Seq Scan`, rows 500, `Rows Removed by Filter: 49500`, buffers 618. Write one sentence on what the server did and what would change it.

   <details><summary>Answer</summary>

   Model answer: it read all 618 pages and kept 500 of 50000 rows, discarding the rest; an index whose shape matches the filter (B-tree for equality, GIN for containment, BRIN for ordered ranges) would narrow the pages read.
   </details>

2. <!-- q: exact id="6b80e173" answer="19800" accept="19,800" -->
   A GIN bitmap plan on a 20000-dish table reports heap blocks exact=200 for a tags question. How many dishes did the filter keep if the heap blocks held one kept dish each?

   <details><summary>Answer</summary>

   200 kept, so removed is $20000 - 200 = 19800$, the worked example 3 arithmetic.
   </details>

3. <!-- q: exact id="b3b54ab8" answer="9440" accept="9,440" -->
   A BRIN recheck keeps 1440 rows and removes 8000 by recheck. How many rows were examined in candidate ranges?

   <details><summary>Answer</summary>

   9440, by $1440 + 8000$. In the lesson's scratch run the recheck removed 8928 instead, making 10368 examined, the worked example 4 arithmetic.
   </details>

4. <!-- q: open id="6d66c2d2" -->
   Why did the dish_id B-tree plan still report heap blocks exact=618 even though the index worked?

   <details><summary>Answer</summary>

   Model answer: dish 4 matches are scattered through every page, so visiting each matching row's page touches the whole heap. The index saved the scanning of non-matching rows, not the page visits to matches.
   </details>

## Practice: three plans, three receipts
<!-- bite: c9acdcbd-c88c-4a65-86db-a397c2daaba9 -->

1. Build `orders_big` with 50000 rows as in section 1, then `ANALYZE` and record its page count from `pg_class`.
2. Run the dish count plan before any index; then create the B-tree and run it again. Write down kept, removed, heap blocks and buffers each time.
3. Create the BRIN index on `created_at` and run a one-day count; record lossy blocks and rows removed by recheck.
4. On `dishes_big`, run the two-tag containment before and after the GIN index.

**Done when** your three receipts show a whole-heap buffer count for the seq scan, exact heap blocks equal to kept rows for the GIN question, and a lossy block count for BRIN, with each index's size read from `pg_stat_user_indexes`.

## Before moving on
<!-- bite: a649b2a2-6715-4ab3-a1ec-01a7ad8c2099 -->

You are ready for the next note when you can, without looking:

- read kept, removed, buffers and heap blocks off any plan;
- match equality to B-tree, containment to GIN, and ordered ranges to BRIN;
- state the leftmost rule and the write-side price of an index.

**Recap:** plans are receipts: rows kept against rows removed, pages actually touched, and heap blocks exact or lossy. On scratch, the seq scan read 618 pages to keep 8333 rows, GIN kept exactly 200 heap blocks for 200 dishes, and BRIN examined 10368 rows to keep one day's 1440, all while the indexes themselves stayed small.

**Previous:** [[databases/engines/postgresql/03-querying|03 — Querying]].

**Next:** [[databases/engines/postgresql/05-transactions-and-concurrency|05 — Transactions and Concurrency]]. Two terminals, one pot of portions, and what PostgreSQL lets each of them see.

## Related
<!-- bite: 864cd6bc-4931-427e-aa51-3cafac0cd3ac -->

- Theory counterpart: [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]], and for plan choice itself [[databases/20-join-algorithms-and-the-optimiser-1/index|20 — Join Algorithms and the Optimiser 1: The Three Join Algorithms]].
- Lookup: [[databases/sql-reference|SQL reference]] for `EXPLAIN` options.
- This subject's index page: [[databases/engines/postgresql/index|PostgreSQL]].

## About this lesson
<!-- bite: 1611fd8d-f9db-4d40-9253-e7c9b3677e18 -->

**Level:** Intermediate. Part of the PostgreSQL subject. Covers building a 50000-row copy, reading `EXPLAIN (ANALYZE, BUFFERS)` receipts, B-tree bitmap scans, GIN containment over arrays and JSONB, BRIN lossy range summaries with recheck, and the composite leftmost rule. All plan shapes, page counts (618 heap pages), row counts (8333 kept, 41667 removed), index sizes (360 kB B-tree, 48 kB and 80 kB GIN, 24 kB BRIN) and buffer counts were reproduced on scratch PostgreSQL 16.14; execution times quoted are that machine's and are labelled as examples. Lesson commands pin `postgres:17`, where plan wording may differ in detail while the rows, buffers and heap blocks carry the same meaning.
