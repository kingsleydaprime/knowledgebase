---
id: bb1d1880-2757-4acd-ba37-f8996945b1b1
---

# Indexes

**An index in InnoDB is a sorted B-tree the engine maintains beside the data, and the primary key's B-tree is special: its leaf pages hold the whole row, so the table itself is that tree.**

## Before you start
<!-- bite: 445355de-be41-48ec-88c8-23c465db5158 -->

You need:

- the seeded tables from [[databases/engines/mysql/03-querying|03 — Querying]];
- the theory counterpart [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]] for why an index turns a scan into a search. This lesson teaches InnoDB's clustered organisation and the exact plan words that describe it.

**After this lesson you will be able to:**
1. grow a 50,000-order copy of the table by a stated construction rule;
2. read `EXPLAIN` output: access type, key chosen, estimated rows, and the extra flags that matter;
3. explain why the primary key is the table in InnoDB, why secondary indexes point at it, and what a covering index saves;
4. state the leftmost rule for a composite index, with modelled counts as evidence.

**How to study it:** run each plan before reading its breakdown, and predict the access type first. No server was available for this subject, so every plan shape below is modelled from the construction counts and queued for the first live run — say so plainly when you read them.

## What indexes in MySQL are
<!-- bite: 109b3bee-fd81-451a-8f0f-bc4d49d195c7 -->

InnoDB finds one dish among 50,000 constructed orders through a clustered primary key, so which index shape helps which question, and how do you read the plan that proves it? A secondary B-tree's leaves hold the indexed values plus the primary key, so following a secondary index means landing on the primary key first and only then reading the row — unless the secondary index already carries every column the query needs, which is a covering index and skips the second landing. `EXPLAIN` reports the planner's chosen access path before you run anything, and in the 8 line its tree and JSON formats print the same plan as a structure instead of a table.

## Think of it like this
<!-- bite: 3bacf2b5-a192-4544-9195-25a252b2b78c -->

Think of the clustered primary key as Mama's notebook itself, pages in id order. A secondary index is a card drawer sorted by dish: open the dish-4 drawer and you get a list of order ids, then you walk those ids back into the notebook. A covering index is a drawer whose cards were written with the total already on them, so the notebook walk is skipped for totals-only questions.

**Where the picture stops working.** Cards are made once. InnoDB maintains every index on every insert and update, forever. An index you never query still taxes every write. That trade is the whole lesson.

## Where we stopped
<!-- bite: 824b0ea9-5ac6-4d39-8199-aa5e7e7406b2 -->

[[databases/engines/mysql/03-querying|Lesson 03]] ended with correct answers over 8 orders, where any plan is instant and teaches nothing about cost. This lesson grows a deliberate copy for cost questions: `orders_big` with 50,000 orders written in id order, dish assigned by a fixed cycle and customer likewise. The seeded `orders` table stays untouched for reports. The construction rule is the model's contract: in the model, the row built from sequence value n carries customer cycle position n mod 5 and dish cycle position n mod 6, and the diagram script asserts every count the lesson quotes from exactly that rule.

## Terms used in this lesson
<!-- bite: 0c3eb57e-0ca9-4e69-978d-6d001ac7a3a4 -->

1. **Clustered primary key**: This is the InnoDB organisation where the primary key B-tree's leaves contain the full row. The table and its primary index are one structure, ordered by the key.
2. **Secondary index**: This is any other B-tree on the table. Its leaves store the indexed columns and the primary key value, never a physical pointer to a heap page, because InnoDB tables have no separate heap.
3. **Covering index**: This is a secondary index carrying every column a query reads, so the answer comes from index entries alone and the clustered lookup is saved. `EXPLAIN` flags this shape as using the index.
4. **Plan**: This is the access path the planner chose, printed by `EXPLAIN`. Its type column names the access kind, its key column names the index used, and its rows column estimates rows examined.
5. **Invisible index**: This is an index the engine maintains on every write but the planner is forbidden to choose. It exists to test a drop safely: make it invisible, watch, then drop it if nothing hurt.

## 1. Grow the big copy
<!-- bite: 77c1db9e-8782-4a70-8651-d3b5b1aafe69 -->

Build a plain copy of the orders shape without the foreign keys — it is a cost probe, not a second orders table — then fill it from a recursive number sequence:

```sql
CREATE TABLE orders_big LIKE orders;

INSERT INTO orders_big (customer_id, dish_id, quantity, total_naira, status, fulfilment)
WITH RECURSIVE seq(n) AS (
  SELECT 1 UNION ALL SELECT n + 1 FROM seq WHERE n < 50000
)
SELECT 1 + (n % 5), 1 + (n % 6), 1, 1500, 'collected', 'pickup' FROM seq;

ANALYZE TABLE orders_big;
```

The modulo operators place dish 4 every sixth row and customer 3 every fifth row, which is what makes every count in this lesson computable before any server exists. `ANALYZE TABLE` refreshes the statistics the planner reads; without it the server plans from guesses about an empty-looking table. The recursive-to-insert spelling is queued for the live run's first syntax check, labelled honestly rather than assumed.

## 2. Read a plan like a receipt
<!-- bite: d680c357-f0d8-4b56-9761-ba6f1c11d5da -->

Run the dish count with no secondary index yet:

```sql
EXPLAIN SELECT COUNT(*) FROM orders_big WHERE dish_id = 4;
EXPLAIN FORMAT=TREE SELECT COUNT(*) FROM orders_big WHERE dish_id = 4;
```

Read the traditional table across five columns. The access `type` ranks from best to worst as: `const` for a single row by primary key or unique key, `eq_ref` for one row per joined table, `ref` for an index lookup returning possibly many rows, `range` for an index range scan, `index` for reading a whole index, and `ALL` for a full table scan. The `key` column names the index actually used, or nothing when there is none. The `rows` column estimates rows examined. The `Extra` column carries the flags worth learning by heart: `Using index` means the index covered the query, `Using where` means filtering happened after the lookup, `Using filesort` means a sort step is the price, and `Using temporary` means a temporary table was built. The tree format prints the same choices as nested steps, and running the query under `EXPLAIN ANALYZE` — available from the 8.0.18 line — adds measured timings, queued here as a version fact to confirm live.

## 3. Clustered, secondary, covering, composite
<!-- bite: 7e1a8d6e-bb02-48a8-badb-84b518f0a9f6 -->

Three index shapes answer three different shapes of question on the big copy. The primary key answers one-row questions by id. A secondary index on the dish answers the dish-count question by narrowing to matching entries, each of which then lands on the clustered tree for the row — unless the query only needs columns the secondary index already carries. A composite secondary index answers customer-first questions: an index on customer and then creation time serves a customer equality plus a time range, because the tree is entered through its leftmost column, and a time-range question alone cannot descend it.

One correction to a widely repeated claim belongs here, because the reference this subject folds in gets it wrong. InnoDB does not leave foreign-key columns unindexed if you forget: an index on the child key columns is required for the constraint, and if none exists InnoDB creates one automatically. The lesson's [[databases/engines/mysql/02-modelling-the-data|lesson 02]] schema names its foreign-key indexes explicitly so the names are yours to read in `SHOW INDEX FROM orders`, but their absence would not mean their non-existence. Inspect; never assume.

Beyond the B-tree shapes, two named neighbours earn one line each. A `FULLTEXT` index serves word search over text columns through `MATCH ... AGAINST`, with relevance scoring this subject names but does not exercise. And an invisible index, made with `ALTER TABLE ... ALTER INDEX name INVISIBLE`, is maintained but unplannable, the safe rehearsal for a drop.

## Worked example 1: the scan receipt, modelled
<!-- bite: c44dacae-79f1-4e2d-a38f-f2eb1d3c045a -->

**Formula.** A no-index count examines every constructed row and keeps the matches: examined rows equal the construction total, and removed equals examined minus kept.

**Knowns:** 50,000 constructed orders. Dish 4 is every sixth row by the construction rule, starting from the sequence arithmetic in the diagram script.

**Want:** examined, kept and removed $= ?$

## Worked example 1 continued: the scan receipt, modelled
<!-- bite: 48c42502-d21b-4680-a7dd-e383258402e7 -->

**Put in the values:**

- Examined: $\mathbf{50000}$, the whole constructed table.
- Kept, dish 4: $\mathbf{8333}$.
- Removed: $50000 - 8333 = \mathbf{41667}$.

These are construction counts asserted in Python, not rows read off a server plan: the model builds the dish list for sequence values 1 to 50000 and counts the fourth dish. The plan shape your live server prints for the section 2 query — access type, key column, row estimate — is queued for the first run, and the counts are what the plan's estimate should be judged against. A secondary index on dish would change the examined count in the model's terms to the matching entries; whether your planner chooses it, and what the tree format calls the steps, is a live observation this lesson does not fake.

![The modelled scan receipt: 50000 constructed orders examined, 8333 kept for dish 4 and 41667 removed.](images/my-04-seq-receipt.svg)

## Worked example 2: the clustered tree, at an assumed fanout
<!-- bite: fe91340e-a46c-47cc-a7eb-5f0a904f8714 -->

**Formula.** A B-tree of fanout $F$ and $L$ levels holds up to $F^L$ entries. Find the smallest level count whose capacity covers the row count, under a stated fanout assumption.

**Knowns:** 50,000 rows. The model assumes a fanout of 100 entries per node — a teaching assumption, stated so the arithmetic is checkable, not a measured InnoDB node occupancy.

**Want:** levels needed, and modelled leaf pages $= ?$

## Worked example 2 continued: the clustered tree, at an assumed fanout
<!-- bite: 558c44d0-b48f-4d35-b21e-65b27d3d6126 -->

**Put in the values:**

- Two levels at fanout 100 hold $100 \times 100 = \mathbf{10000}$ entries, below 50000.
- Three levels hold $100 \times 100 \times 100 = \mathbf{1000000}$ entries, above 50000.
- Modelled leaf pages at the same assumption: $50000 / 100 = \mathbf{500}$.

So the model tree needs $\mathbf{3}$ levels: root, one internal level, leaves. The honest label matters more than the number: real InnoDB fanout varies with key size and page fill, so your live tree's height and page count are observations to make with `SHOW TABLE STATUS` and index statistics, not constants this lesson asserts. What survives every fanout is the shape of the argument — a primary-key lookup for one id descends a handful of pages instead of reading the table — and the rows-touched count of one row for that lookup.

![Modelled clustered tree capacity at an assumed fanout of 100: two levels fall short and three levels cover 50000 rows.](images/my-04-clustered-height.svg)

## Worked example 3: covering, and the second landing saved
<!-- bite: ea8ef4b1-f3d3-4f7d-ac0c-3bdd513300db -->

**Formula.** A secondary index lookup touches one index entry per match. A covering index answers from those entries alone; a non-covering one then lands on the clustered tree once per match for the row.

**Knowns:** in the construction, customer 3 owns every fifth row of 50,000. The question asks for a total per order for customer 3's orders.

**Want:** the customer-3 row count, and the covering landing count $= ?$

## Worked example 3 continued: covering, and the second landing saved
<!-- bite: 0ac20bca-63ec-40fd-9195-2e7ca31762da -->

**Put in the values:**

- Customer 3's constructed orders: $50000 / 5 = \mathbf{10000}$.
- With a secondary index carrying customer and total, the model answers from $\mathbf{10000}$ index entries and $\mathbf{0}$ clustered landings.
- Without the total in the index, the same 10000 matches would each pay a clustered landing in the model.

That zero is the covering index's whole value proposition, and `EXPLAIN`'s `Using index` flag is its signature: the planner telling you the second landing was skipped. The lesson's advice is to design for the questions you actually ask — the evening report's columns — rather than indexing every column in hope. Whether your planner agrees on a given day is, again, a live observation; the counts being judged are the model's.

![Modelled row counts for three question shapes: one-row primary key, covering customer lookup, and the no-index dish count.](images/my-04-covering-index.svg)

## Worked example 4: the leftmost rule
<!-- bite: b35b8807-3223-4032-b619-1ab4c02fafef -->

**Formula.** A composite index on columns A then B is entered through A. A question naming A first can descend; a question naming B alone cannot use the leftmost advantage, whatever B's own selectivity.

**Knowns:** the composite index orders by customer first, then creation time. Customer 3 owns 10000 constructed rows, each carrying some creation time in the model.

**Want:** which of the two questions the composite serves, and the customer-3 count $= ?$

## Worked example 4 continued: the leftmost rule
<!-- bite: 16eb47e1-5010-4c3b-a78b-e410f218dbf9 -->

**Put in the values:**

- Customer equality plus a time range: the tree is entered at customer 3, whose modelled set is $\mathbf{10000}$ rows, then narrowed by time inside that customer's entries. Served.
- Time range alone: there is no leftmost entry point, so the composite cannot be descended for it. Not served by this index.

The remedy when both questions matter is a second index ordered the other way round, paid for on every write — two trees maintained is the price of two doors. And note the asymmetry this lesson's index hints exist for: `USE INDEX`, `IGNORE INDEX` and `FORCE INDEX` can steer today's planner, but a hint freezes today's choice into tomorrow's code, so the reference's advice stands — fix the query or the index set first, hint last.

![The leftmost rule in the model: the customer-first composite serves its leftmost question and not the time-only one.](images/my-04-leftmost.svg)

## Common pitfalls
<!-- bite: 067f0100-085e-47ae-bb24-cf7601f06d8e -->

1. **Indexing every column just in case.** Every secondary index is a second tree maintained beside the clustered one, paid on every write. The lesson's indexes each answer a named question; unnamed indexes are pure tax.
2. **Imagining secondary indexes point at heap pages.** InnoDB secondary leaves carry the primary key. Every non-covering secondary lookup pays the clustered landing, and rows scattered through the tree make that landing touch many leaf pages.
3. **Trusting row estimates as examined counts.** The `rows` column is the planner's estimate from statistics. After a bulk load without `ANALYZE TABLE`, it can be confidently wrong.
4. **Freezing a plan with index hints.** A forced index locks the query to today's data shape. When the distribution changes, the hint keeps choosing the expensive door.
5. **Forgetting that invisible is not free.** An invisible index is still maintained on every write. It rehearses a drop; it does not suspend the tax.
6. **Indexing with a random primary key by default.** The clustered tree is ordered by its key. Random keys — random universal identifiers are the common case — scatter inserts through the tree and fragment leaf pages, the storage cost [[databases/engines/mysql/06-how-it-stores-data|lesson 06]] prices.

## Limits: where indexes bend
<!-- bite: a87348f6-f6bc-4332-8e5a-8969efab0db0 -->

- **An index narrows entries; clustering decides the landing bill.** Dish matches scattered through the clustered tree pay a landing's page touches each. Index plus key order is the full story.
- **The fanout numbers are a stated model.** Real occupancy depends on key width and fill. Height arguments survive; exact page counts are live observations.
- **Writes pay for read speed.** [[databases/engines/mysql/06-how-it-stores-data|Lesson 06]] shows the page side of that bill, where every index gains an entry per insert.
- **Small tables ignore indexes, correctly.** On the 8-row seeded orders a scan is the right plan; the planner skipping the index is good judgement, not a fault.
- **Plan wording is queued, not quoted.** Access-type names here are the documented vocabulary; your tree-format output on the pinned line is the first live evidence.

## Check your understanding
<!-- bite: 9c7ca619-52ca-4a0c-bccc-681eb57e5bf1 -->

Try each one before you open the answer. The big table is the section's 50,000-order construction.

1. <!-- q: exact id="fb0bbd77" answer="41667" -->
   The modelled no-index dish count keeps 8333 of 50000 constructed orders. How many rows are removed?

   <details><summary>Answer</summary>

   41667, by subtracting 8333 from 50000, as in worked example 1.
   </details>

2. <!-- q: mcq id="b61e8303" -->
   What does an InnoDB secondary index leaf actually store?

   - [ ] A physical pointer to a heap page
   - [x] The indexed values plus the primary key
   - [ ] A copy of every column in the table
   - [ ] The row's creation timestamp only

   <details><summary>Answer</summary>

   The indexed values and the primary key. Following the key into the clustered tree is the second landing a covering index exists to skip.
   </details>

3. <!-- q: open id="eaebf5d0" -->
   In an `EXPLAIN` row, what do the type, key and Extra columns each tell you, in one sentence each?

   <details><summary>Answer</summary>

   Model answer: type names the access kind from const down to a full scan, key names the index chosen or its absence, and Extra flags behaviours such as covering the query from the index or building a temporary table.
   </details>

4. <!-- q: mcq id="cea5a44b" -->
   An index exists on customer_id first and created_at second. Which question can it serve alone?

   - [ ] A creation-time range with no customer named
   - [x] Customer 3 plus a creation-time range
   - [ ] A total greater than any chosen value, alone
   - [ ] A dish equality, alone

   <details><summary>Answer</summary>

   The customer-first question. The tree is entered through its leftmost column; the time-only question has no entry point into this composite.
   </details>

5. <!-- q: exact id="3de8f720" answer="10000" -->
   In the construction, customer 3 owns every fifth of the 50000 orders. How many orders does the covering-index model touch?

   <details><summary>Answer</summary>

   10000 index entries and no clustered landings, as in worked example 3.
   </details>

## Check your understanding: worked problems
<!-- bite: f75a37a3-4732-44c2-875a-b8bed754d867 -->

Read each modelled shape and answer. Fresh rows, same method.

1. <!-- q: open id="35dec8b7" -->
   A live plan shows access type ALL with no key on a large table. Write one sentence on what the server did and what would change it.

   <details><summary>Answer</summary>

   Model answer: it read the whole clustered tree because no index shape matched the filter; an index whose leading column and columns match the question would narrow the entries examined, and the plan's key column would name it.
   </details>

2. <!-- q: exact id="2d088870" answer="500" -->
   At the worked example's assumed fanout of 100 entries per node, how many modelled leaf pages hold 50000 rows?

   <details><summary>Answer</summary>

   500 modelled leaf pages, by dividing 50000 by the assumed fanout of 100. It is a stated assumption here, not a measured InnoDB count.
   </details>

3. <!-- q: mcq id="bcdcbd87" -->
   Why make an index invisible before dropping it?

   - [ ] Invisible indexes stop costing writes
   - [x] The planner stops choosing it while the engine keeps maintaining it, so any harm shows up safely first
   - [ ] Invisible indexes block all queries using the table
   - [ ] Dropping is illegal for visible indexes

   <details><summary>Answer</summary>

   It is a rehearsal: if no query slows while the planner cannot choose it, the drop is safe. The write tax continues until the index is actually dropped.
   </details>

4. <!-- q: open id="19d1529e" -->
   A colleague insists InnoDB leaves foreign-key columns unindexed unless you create the index. Correct them in two sentences.

   <details><summary>Answer</summary>

   Model answer: InnoDB requires an index on the child key columns for the constraint and creates one automatically if none exists. Naming your own is still better — deterministic names you can read with `SHOW INDEX FROM` — but absence of a declared index does not mean absence of an index.
   </details>

## Practice: three plans, three receipts
<!-- bite: 47786c51-16bb-41f8-8f25-7544215a7737 -->

1. Build `orders_big` with the section 1 construction, then `ANALYZE TABLE` and record its size from `SHOW TABLE STATUS`.
2. Run the dish count plan before any secondary index; then add the dish index and run it again in table and tree formats. Write down access type, key and estimated rows each time.
3. Add the covering index for the customer-total question and confirm the `Using index` flag appears.
4. Make one index invisible, rerun its question, and record what the planner does instead.

**Done when** your receipts show a whole-table access with no key before the dish index, a named key after it, the covering flag on the customer question, and a plan that changed when the index went invisible — each labelled with the server version that produced it.

## Before moving on
<!-- bite: 59518503-8f3e-420c-b2f2-e24848d167b3 -->

You are ready for the next note when you can, without looking:

- read access type, key, estimated rows and Extra off any plan;
- explain clustered against secondary against covering in one breath;
- state the leftmost rule and the write-side price of an index.

**Recap:** InnoDB's table is its primary-key tree, secondary indexes are side drawers pointing at primary keys, and covering indexes skip the walk back. On the modelled 50,000-order construction the counts are 8333 kept of 50000 examined, 10000 entries for customer 3, and a three-level tree at the stated fanout assumption — asserted arithmetic awaiting live plans to judge it.

**Previous:** [[databases/engines/mysql/03-querying|03 — Querying]].

**Next:** [[databases/engines/mysql/05-transactions-and-concurrency|05 — Transactions and Concurrency]]. Two sessions, one pot of portions, and what InnoDB lets each of them see and block.

## Related
<!-- bite: c9621449-9409-498f-9224-d778227c3463 -->

- Theory counterpart: [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]], and for plan choice itself [[databases/20-join-algorithms-and-the-optimiser-1/index|20 — Join Algorithms and the Optimiser 1: The Three Join Algorithms]].
- Lookup: [[databases/sql-reference|SQL reference]] for `EXPLAIN` options.
- This subject's index page: [[databases/engines/mysql/index|MySQL]].

## About this lesson
<!-- bite: 322e344b-7885-409d-ad9a-85e8e4f62de9 -->

**Level:** Intermediate. Part of the MySQL subject. Covers the 50,000-order construction, reading `EXPLAIN` and its tree format, the clustered primary key with secondary leaves carrying the key, covering indexes and the `Using index` flag, the composite leftmost rule, index hints used sparingly, full-text indexes named, invisible indexes as drop rehearsals, and `ANALYZE TABLE` statistics hygiene. Written-not-run throughout: examined and kept counts (50000, 8333, 41667), customer counts (10000) and the fanout-height arithmetic are asserted models from `scripts/diagrams/db_engines_mysql.py`, while every live plan shape, the recursive-insert spelling and the tree-format wording on the pinned `mysql:8` line are queued for the first live run. Folds section 11 and the `EXPLAIN` reading of section 15 from the former MySQL reference page, and corrects its section 20 claim about foreign-key indexes: InnoDB creates the required child-key index automatically when none exists.
