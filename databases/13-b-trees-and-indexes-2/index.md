---
id: d8e79a15-7b39-4fa0-bc87-b14f8a4c25b2
---

# B-Trees and Indexes 2: Structure, Clustered and Composite Indexes

**A B+ tree is the index structure that keeps every key in its leaves, in order, with routing keys above them; a composite index is one built on several columns.**

## Before you start
<!-- bite: 4443d4dc-65e7-430e-9307-41b2b83d9da7 -->

You should have read [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]], which covered why an index beats scanning, why a binary tree won't do, and how fanout keeps the tree only a few levels deep. This lesson carries straight on from it.

## What a B+ tree and a composite index are
<!-- bite: ae0aa5ff-d3dc-4b24-8785-d335c9acec3d -->

B-Trees and Indexes 1 showed why a wide tree needs only a few page reads. How is that tree actually built, and how do you design an index on several columns?

## 1. The structure, and how it grows
<!-- bite: 5a73fb28-3258-47f7-9e46-4ecdf76e7f97 -->

![A B+ tree drawn with one internal node holding routing keys 40, 80 and 120 above four linked leaves holding 10 to 30, 45 to 70, 85 to 90 and 130 to 140.](../images/db2-04-btree-structure.svg)

**The "+" in B+ tree means all values live in the leaves.** Internal nodes hold only keys, for routing. Three properties follow:

## Three properties of the plus
<!-- bite: 2084e463-c607-4efa-96f2-77157d5d3fdb -->

1. **Higher fanout.** Internal nodes hold no payload, so more keys fit per page, so the tree is shallower.
2. **Leaves are linked.** A range scan finds the start, then follows the leaf chain, with no tree traversal per row. That's why `WHERE created_at BETWEEN … AND …` is efficient, and why B+ trees beat hash indexes for ranges.
3. **All leaves are at the same depth.** Every lookup costs the same, so performance is predictable.

## How balance is kept on write
<!-- bite: af200b95-aa06-4624-8035-bc28802ae114 -->

**Balance is kept on write.** A full leaf **splits** in half, and the right half's first key is copied up to the parent as a separator. If the parent is now full, it splits too, moving its middle key up. A split can climb to the root, and a root split is the only way the tree grows a level. Deletes can merge underfull nodes, though most databases defer that and tolerate some empty space.

**Predict before reading on.** A tree whose nodes hold at most 3 keys is given the keys 1 to 10 in order. How tall is it, how many pages does looking up 7 read, and how many does the range 4 to 8 read?

<details>
<summary>After your prediction</summary>

Height **3**: leaves `[1 2] [3 4] [5 6] [7 8] [9 10]`, two internal nodes above them, and a root holding `[7]`. Looking up 7 reads **3** pages, one per level, and so does looking up a key that isn't there. The range 4 to 8 reads **6**: three to reach the leaf holding 4, then along the chain through `[5 6]` and `[7 8]`, and one more leaf, `[9 10]`, to discover that 9 is past the end. The lab builds this tree and checks every number. It also inserts a million keys in random order into nodes of 400, gets height 3, and finds any key in 3 page reads.

</details>

**Concurrency** uses **latch crabbing**: hold a latch on the child, and release the parent once you know no split will propagate up. Modern engines use B-link trees, which add a right-sibling pointer so readers never block on a concurrent split.

## Worked example 2: inserting until the tree splits
<!-- bite: 8f516884-7593-40a2-9067-396e31456257 -->

**Formula.** Insert into the leaf the routing keys send you to. A leaf holding more than the maximum keys splits in half, and the right half's first key is copied up as a separator. An internal node that overflows splits the same way, moving its middle key up.

**Knowns:** a teaching tree whose nodes hold at most 3 keys. Insert, one at a time: 10, 20, 30, 40, 5, 25.

**Want:** the final leaves, root keys and height $= ?$

## Worked example 2 continued: inserting until the tree splits
<!-- bite: b849a4ed-1d09-49ce-b5d4-d80a32cfc1ee -->

**Put in the values, step by step:**

| Insert | What happens |
|---|---|
| 10, 20, 30 | One leaf: 10 20 30. Full, but not overfull, so no split. |
| 40 | The leaf becomes 10 20 30 40 and splits: 10 20 and 30 40, with 30 copied up. Root holds 30; height 2. |
| 5 | Goes to the left leaf: 5 10 20. Full again, no split. |
| 25 | The left leaf becomes 5 10 20 25 and splits: 5 10 and 20 25, with 20 copied up. Root now holds 20 and 30. |

Final tree: root keys $\mathbf{[20,\ 30]}$, leaves $\mathbf{[5\ 10]}$, $\mathbf{[20\ 25]}$ and $\mathbf{[30\ 40]}$, height **2**. Note how the root split at insert 40 is what grew the tree, and the second split only added a key to the existing root.

## Seeing the split tree
<!-- bite: 29d430a2-5fe9-4fd1-be3f-0c5d8b6a0ba1 -->

![The tree after inserting 10, 20, 30, 40, 5 and 25 into nodes holding at most 3 keys: a root holding 20 and 30 above leaves 5 10, 20 25 and 30 40.](../images/db2-04-insert-split-tree.svg)

The middle leaf is highlighted: it is the leaf that split last, when 25 arrived, and 20, its new first key, is the key the split added to the root.

## Worked example 3: counting page reads for search and range
<!-- bite: bff161e6-034e-49bf-9aef-92756fef17e7 -->

**Formula.** A lookup reads one page per level, so pages $=$ height. A range reads the height pages down to the first leaf, then one more page per extra leaf walked until a key passes the end of the range.

**Knowns:** the final tree from worked example 2: height 2, root [20, 30], leaves [5 10], [20 25] and [30 40], leaves linked in order.

**Want:** pages read and result for search 25, search 99 and range 10 to 30 $= ?$

## Worked example 3 continued: counting page reads for search and range
<!-- bite: ea87bdd1-261b-40e0-b5a9-185329669d63 -->

**Put in the values:** search 25 follows the root to leaf [20 25]: $\mathbf{2}$ pages, found. Search 99 follows the root to leaf [30 40]: $\mathbf{2}$ pages, not found — a miss costs the same as a hit, because every leaf sits at the same depth. The range 10 to 30 descends 2 pages to leaf [5 10], then walks the leaf chain through [20 25] and into [30 40], where key 30 is collected and 40 ends the walk: $\mathbf{4}$ pages in all, returning $10, 20, 25, 30$. The range pays for the leaves it walks through, which is why linked leaves matter.

![Page reads on the height-2 tree: searching 25 reads 2 pages and finds it, searching 99 reads 2 pages and misses, and the range 10 to 30 reads 4 pages and returns 10, 20, 25 and 30.](../images/db2-04-search-range-trace.svg)

## 2. Clustered and secondary indexes
<!-- bite: c0bd1391-15fe-468c-bd73-f354c70d6482 -->

**Covered in [[databases/09-storage-and-page-layout-1|note 03]], and it's the difference that decides an index's cost.**

- **Clustered (InnoDB's primary key)**: the table *is* the tree. Leaves contain the full rows.
- **Secondary index**: leaves contain the indexed key plus a pointer to the row.

**What the pointer is matters enormously:**

| | Secondary leaf holds | Lookup cost |
|---|---|---|
| **PostgreSQL (heap)** | `ctid`: (page, slot) | index → heap page |
| **InnoDB (clustered)** | **the primary key** | index → **primary-key tree traversal** |

> **So in InnoDB every secondary index lookup is two B-tree traversals**, and **a wide primary key inflates every secondary index**, because the primary key is copied into each one. **A 40-byte natural primary key across six secondary indexes wastes a great deal of space and reading.** That's another argument for narrow surrogate keys.

## Seeing which scan a query used: `EXPLAIN`
<!-- bite: ef6bcfb5-0f34-4e21-952f-50b8a9198983 -->

**`EXPLAIN` is a command you put in front of a query to make the database print its plan: the steps it chose to answer that query.** `EXPLAIN ANALYZE` also runs the query and adds the real row counts and times, and `BUFFERS` adds how many pages each step read. A plan looks like this:

```text
Index Scan using orders_customer_id_idx on orders  (actual rows=40 loops=1)
  Index Cond: (customer_id = 42)
  Buffers: shared hit=43
```

In this lesson you only need the first word of each step, which names the scan:

- **`Seq Scan`**: reads every page of the table, no index.
- **`Index Scan`**: walks the index, then fetches each matching row from the table.
- **`Index Only Scan`**: answers from the index alone, never touching the table.
- **`Bitmap Heap Scan`**: collects the matching row positions from the index first, then reads those table pages in page order.

Reading a whole plan, joins and cost estimates included, comes in [[databases/20-join-algorithms-and-the-optimiser-1/index|Join Algorithms and the Optimiser]].

## 3. Index-only scans
<!-- bite: c55fa354-b0cc-4c02-ae9e-012ef8b61c4f -->

**The optimisation worth designing for.** If **every column the query needs is in the index**, the database never touches the table:

```sql
CREATE INDEX orders_customer_total ON orders (customer_id) INCLUDE (total);

SELECT total FROM orders WHERE customer_id = 42;
-- both columns are in the index → no heap access
```

**PostgreSQL calls it an *index-only scan*, and it needs the visibility map to confirm each page is all-visible.** Otherwise it must check the heap for each row's visibility anyway. In the lab, right after `VACUUM`, the plan shows `Index Only Scan` with **`Heap Fetches: 0`**. After an `UPDATE` of customer 42's orders, with no vacuum since, the same query shows `Heap Fetches: 40`: still called an index-only scan, but reading the table for every row. **So a table that hasn't been vacuumed recently loses index-only scans**, which is a real and confusing performance regression → [[databases/26-mvcc-and-concurrency-control-1/index|MVCC]].

## `INCLUDE` columns: stored without ordering
<!-- bite: d82d0cd9-0d29-432a-a3c5-7e95fe6fde27 -->

**`INCLUDE` columns** (PostgreSQL 11+, SQL Server) store extra columns in the leaves **without** making them part of the key, so they don't affect ordering or uniqueness, and don't bloat the internal nodes.

## 4. Composite indexes and the leftmost rule
<!-- bite: 80c8de67-913a-4093-8594-9c8ced885943 -->

**An index on `(a, b, c)` is sorted by `a`, then by `b` within each `a`, then by `c`.** In words: the index can only narrow a search using its columns from the left, each tested for equality, and then at most one range. A column after a gap, or after a range, can only filter rows the index has already found.

| Query | Uses index? |
|---|---|
| `WHERE a = 1` | ✅ |
| `WHERE a = 1 AND b = 2` | ✅ |
| `WHERE a = 1 AND b = 2 AND c = 3` | ✅ fully |
| `WHERE b = 2` | ❌ **cannot narrow** (but see skip scan, below) |
| `WHERE a = 1 AND c = 3` | ⚠️ narrows by `a` only, then filters |
| `WHERE a > 1 AND b = 2` | ⚠️ a range on `a` stops `b` narrowing |

The lab's `usable_prefix` encodes the table, and its tests check every row of it.

## The leftmost-prefix rule
<!-- bite: f418854d-bf5f-4e18-8d99-1f50b35cda62 -->

> **The leftmost prefix rule.** Think of a phone book sorted by (surname, forename): finding everyone called "Smith" is easy; finding everyone called "John" means reading the whole book.
>
> **Note the last row: once you use a range, later columns can't narrow the search.** So **put equality columns before range columns** when ordering a composite index. That one rule fixes a lot of underperforming indexes.

**Ordering guidance:** equality columns first, then the range column, then columns needed only for output. **Selectivity matters less than people say**; the leftmost rule dominates.

## Predicting with (customer_id, created_at)
<!-- bite: c6f2cdb1-d6d7-4925-a975-dbdd63a0260a -->

**Predict before reading on.** The shop's orders have an index on `(customer_id, created_at)`, with 50,000 different customers. What does PostgreSQL do for `WHERE customer_id = 42 AND created_at > '2026-06-01'`? For `WHERE created_at` in one particular hour, with no customer? Now replace the index with one on `(status, created_at)`, where `status` has only two values. What happens to the hour query?

<details>
<summary>After your prediction</summary>

The first uses the index, with both columns narrowing the search. The hour query **can't use it**, and PostgreSQL reads the whole table: a `Seq Scan` through all 10,310 pages, throwing away 999,880 rows to find 120.

The third is new in **PostgreSQL 18: skip scan**. With `(status, created_at)`, the planner searches the index once for each `status` value, as if you'd written `status = 'complete' AND …` and then `status = 'pending' AND …`. The hour query becomes an `Index Scan` reading 21 pages. It works only when the leading column has **few distinct values**. With 50,000 customers it would mean 50,000 searches, so the planner still prefers the sequential scan. The leftmost rule still describes what a B-tree can narrow; skip scan is a way to run several narrow searches cheaply. The lab checks all three plans.

</details>

## Worked example 4: what a composite index narrows by
<!-- bite: 333f2368-bc63-4a4f-a740-234a9b507042 -->

**Formula.** An index on $(a, b)$ is sorted by $a$, then by $b$ within each $a$. The usable prefix is the leading equality columns, then at most one range column; anything after a gap or a range only filters.

**Knowns:** an index on $(customer\_id, created\_at)$ over 1,000,000 orders belonging to 50,000 customers, so each customer has $1000000 / 50000 = 20$ orders.

**Want:** the usable prefix for equality on customer_id with a created_at range, a created_at range alone, and a customer_id range alone $= ?$

## Worked example 4 continued: what a composite index narrows by
<!-- bite: dadd969c-ea16-41bf-a042-08d485ac8216 -->

**Put in the values:** equality on $customer\_id$ then a range on $created\_at$ uses **both columns**: it narrows a million orders to one customer's 20, then applies the date range inside them. A $created\_at$ range alone has no leading column, so the usable prefix is **empty** — a scan, or a skip scan where the planner finds one cheap enough. A $customer\_id$ range alone uses **customer_id only**, and $created\_at$ can only filter rows already found. Equality first, then the one range column, is the ordering rule this arithmetic keeps pointing at.

![What an index on customer_id and created_at can narrow by: equality on customer_id plus a date range uses both columns and leaves about 20 rows, a date range alone narrows by neither column, and a customer range alone uses only customer_id.](../images/db2-04-composite-prefix.svg)

## Check your understanding
<!-- bite: 32cb4a6f-b17d-423d-8697-4ee34796d351 -->

Attempt these without the note, then compare your reasoning with the answers.

1. <!-- q: open id="f3c77c27" -->
   A lookup through a three-level B+ tree in PostgreSQL reads four pages. Where does each one come from?

   <details><summary>Answer</summary>

   Three from the index: the root (level 2), an internal page (level 1) and a leaf (level 0). One from the table: the heap page holding the row the leaf points to.

   </details>

2. <!-- q: mcq id="ac05bf7c" -->
   An index exists on `(customer_id, created_at)`. Which `WHERE` clause can use both columns to narrow the search?

   - [ ] `WHERE created_at > X`
   - [x] `WHERE customer_id = 7 AND created_at > X`
   - [ ] `WHERE customer_id > 7 AND created_at = X`
   - [ ] None of them

   <details><summary>Answer</summary>

   `customer_id = 7 AND created_at > X`: equality on the leading column, then a range on the next. `created_at > X` alone has no leading column, so it can't narrow (it's a sequential scan, or a skip scan if that's cheaper). With `customer_id > 7 AND created_at = X`, only `customer_id` narrows, because after a range, `created_at` isn't sorted across different customers, so it can only filter.

   </details>

3. <!-- q: open id="60a0f95e" -->
   A query filters on `created_at` alone. One index is on `(status, created_at)`, where `status` has 2 distinct values. Another is on `(customer_id, created_at)`, where `customer_id` has 50,000 distinct values. Why might PostgreSQL 18 use a skip scan on the first index but not the second?

   <details><summary>Answer</summary>

   A skip scan searches the index once per distinct value of the leading column. With `status` that's about two searches. With `customer_id` it's 50,000 searches, which costs more than reading the table, so the planner rejects it.

   </details>

4. <!-- q: open id="d4b3bb2e" -->
   An index-only scan's `Heap Fetches` goes from 0 to 40 after an `UPDATE`. Why, and what brings it back to 0?

   <details><summary>Answer</summary>

   The `UPDATE` wrote new row versions, so those pages are no longer marked all-visible in the visibility map, and an index-only scan must check the table to see which version each transaction may see. `VACUUM` marks the pages all-visible again.

   </details>

## Check your understanding: worked problems
<!-- bite: c92bd422-fb1f-47e5-ae08-dc3c448a811d -->

Work each one out on paper first, then open the answer. Fresh sizes, same methods as the worked examples.

1. <!-- q: exact id="59eb8ab4" answer="70" -->
   Into a tree whose nodes hold at most 3 keys you insert 50, 60, 70 and then 80. What separator does the root hold afterwards?

   <details><summary>Answer</summary>

   70. The first leaf holds 50 60 70; inserting 80 overflows it, so it splits into 50 60 and 70 80, and the right half's first key, $\mathbf{70}$, is copied up — worked example 2's first split.

   </details>

2. <!-- q: exact id="95a97daa" answer="5" -->
   A tree has height 3 with leaves [1 2], [3 4], [5 6], [7 8] and [9 10] linked in order. How many pages does the range 3 to 6 read?

   <details><summary>Answer</summary>

   5. Three pages down to leaf [3 4], one more along the chain to [5 6], and one more into [7 8] to discover that 7 is past the end: $3 + 1 + 1 = \mathbf{5}$ pages, returning 3, 4, 5, 6 — worked example 3's counting.

   </details>

## Before moving on
<!-- bite: 8fc15443-ad6c-4794-be31-eec550a3068d -->

You can trace a B+ tree insert, read a scan in `EXPLAIN` and design a composite index. **Next:** [[databases/14-b-trees-and-indexes-3/index|14 — B-Trees and Indexes 3: Other Index Types and the Lab]], which covers other index types, when an index hurts, and the lab.

## Related
<!-- bite: c51ece0f-64fb-46e8-8bc7-0bfc58f96569 -->

- Previous: [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]] — why an index beats scanning, why a binary tree won't do, and how fanout keeps the tree only a few levels deep.
- [[databases/15-lsm-trees-1|LSM trees]]: the write-optimised alternative
- [[databases/20-join-algorithms-and-the-optimiser-1/index|Join algorithms and the optimiser]]: how the planner decides to use these
- [[databases/database-design-reference|Database design reference]]: §11, index design strategy
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: 8081ac96-eb4f-4d83-85b7-77ab73fda266 -->

**Level:** Intermediate → Advanced. **Covers:** How a B+ tree is built and grows, clustered and secondary indexes, index-only scans, and composite indexes.
