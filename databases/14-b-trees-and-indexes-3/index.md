---
id: dd5166cd-e07b-4a35-84f2-3495069f2e00
---

# B-Trees and Indexes 3: Other Index Types and the Lab

**Beyond the B-tree, databases offer other kinds of index, such as partial, GIN, GiST and BRIN indexes, each fast for one kind of question.**

## Before you start
<!-- bite: d1ca5dc4-a5a3-429e-95f8-86a1de0c6091 -->

You should have read [[databases/13-b-trees-and-indexes-2/index|13 — B-Trees and Indexes 2: Structure, Clustered and Composite Indexes]], which covered how a B+ tree is built and grows, clustered and secondary indexes, index-only scans, and composite indexes. This lesson carries straight on from it.

## What the other index types are
<!-- bite: 8b5a52f2-8c63-46ac-a98d-28695d97b152 -->

B-Trees and Indexes 2 built the B+ tree and designed composite indexes. What other kinds of index are there, when does an index hurt, and does a real PostgreSQL behave like the model?

## 1. Index types beyond B-tree
<!-- bite: d8f23aba-00f8-4e94-ba47-ed71908c3bb4 -->

| Type | Good for | Cannot do |
|---|---|---|
| **B-tree** | equality, **ranges**, sorting, prefix `LIKE` | — the default for a reason |
| **Hash** | equality only | ranges, ordering |
| **GIN** | **arrays, JSONB, full-text**: many keys per row | slow to update |
| **GiST** | geometric, ranges, nearest-neighbour | |
| **BRIN** | **huge naturally ordered tables**: tiny index | unordered data |
| **Bitmap** | low-cardinality columns in OLAP | high update rates |

## BRIN: a tiny index for ordered data
<!-- bite: 6a9d6aaa-49b5-4dab-ad4e-2f0c088bd833 -->

**BRIN deserves a mention** because it's underused: it stores the minimum and maximum per range of pages, so an index on a billion-row time-series table can be **kilobytes** rather than gigabytes. **It only works if the data's physical order follows the indexed column**, which is exactly true for append-only time series.

## Partial and expression indexes
<!-- bite: e0020979-94e0-438f-909d-137f7b3b2ba1 -->

**Partial indexes** index a subset of rows:

```sql
CREATE INDEX orders_pending ON orders (created_at) WHERE status = 'pending';
```

**If 1% of orders are pending, the index is about 1% of the size**: in the lab, 240 KB against 21.4 MB for the same index on every row. It stays hot in memory, which makes it **excellent for queue-like tables**.

**Expression indexes** index a computed value, `lower(email)`, which is required for an index to serve `WHERE lower(email) = …` (section 8).

## 2. When indexes make things worse
<!-- bite: 7619b2a6-ecb4-4628-9789-f5386f279abc -->

**Every index is a cost**, and this is the half people skip:

- **Writes slow down.** Every `INSERT`, `UPDATE` and `DELETE` must maintain every index, and log the change to each. In the lab, 10,000 inserts into a table with four extra indexes write **3.0 times** the WAL of the same inserts with only a primary key.
- **Space.** Indexes commonly exceed the table's size in total.
- **Memory pressure.** Index pages compete with table pages for the buffer cache.
- **The planner gets more choices**, and more chances to choose badly.

**Predict before reading on.** An index exists on `status`. 99% of orders are `complete` and 1% `pending`. Which of `WHERE status = 'complete'` and `WHERE status = 'pending'` uses the index?

<details>
<summary>After your prediction</summary>

Only `pending`. For `complete`, the planner chooses a **sequential scan**, and it's right: fetching 99% of rows one index entry at a time means jumping around the table, which costs more than reading it straight through. The lab checks both plans. This surprises people more than anything else about indexes.

</details>

## When an index will not be used at all
<!-- bite: e4569342-ed3b-457c-925f-d302714ebd05 -->

**When an index won't be used at all:**

1. **Low selectivity**, as above.
2. **A function applied to the column.** In the lab, `WHERE lower(email) = 'user42@example.com'` is a `Seq Scan` despite an index on `email`; after `CREATE INDEX ON orders (lower(email))` it's an `Index Scan`.
3. **Implicit type casts.** `WHERE varchar_col = 123` may cast the column, not the literal.
4. **A leading wildcard.** `LIKE '%foo'` can't use a B-tree prefix. Use trigrams (`pg_trgm`) or full-text search.
5. **`OR` across columns**, which is sometimes better as a `UNION` of two indexed queries.

**Find unused indexes:**

```sql
SELECT relname, indexrelname, idx_scan
FROM pg_stat_user_indexes WHERE idx_scan = 0;
```

**Drop them.** An index with zero scans is pure write cost → [[databases/35-operating-a-database-1|operating a database]].

## 3. Practical notes
<!-- bite: c0135df9-5636-45eb-bde8-372ef83cf981 -->

- **Index your foreign keys.** Most databases don't do it automatically, and **an unindexed foreign key makes deletes on the parent table scan the child**, a common cause of mysterious lock contention.
- **Index what you filter, join and sort on**, in that order of priority.
- **Prefer fewer, wider composite indexes** to many single-column ones. One index on `(a, b)` serves `WHERE a` too; two separate indexes serve neither combination well.
- **`CREATE INDEX CONCURRENTLY`** in PostgreSQL. A plain `CREATE INDEX` blocks writes for the duration; on a large production table, that's an outage.
- **Rebuild bloated indexes** with `REINDEX CONCURRENTLY`.
- **Check it's used.** `EXPLAIN (ANALYZE, BUFFERS)`. **Creating an index and not verifying it's used is the most common wasted effort in database tuning** → [[databases/20-join-algorithms-and-the-optimiser-1/index|reading EXPLAIN]].

## 4. The lab: a model tree, and a real database
<!-- bite: 5da3b1e0-d452-4518-8d5b-ec37ca7959e7 -->

`btree.py` is a B+ tree you can watch: inserts with splits, lookups and range scans that count page reads, the `levels` arithmetic, and the leftmost-prefix rule. `test_btree.py` checks the model. `test_postgres.py` loads a million orders into a real PostgreSQL database and checks every PostgreSQL claim in this lesson by reading `EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON)`: the index depth with `pageinspect`, the four pages per lookup, the composite and skip-scan plans, index-only scans before and after an update, the selectivity and expression-index cases, the partial index's size, and the write cost in WAL bytes.

[`labs/shared/with-postgres.sh`](https://github.com/kingsleydaprime/knowledgebase/tree/main/databases/14-b-trees-and-indexes-3/labs/shared) creates a throwaway PostgreSQL cluster in a temporary folder, reachable through a socket there and a random port on 127.0.0.1 only, runs the tests, and deletes it. It turns off autovacuum and parallel query, so plans are the same on every run, and durability, because nothing is kept.

## 4. The lab: the model B+ tree in `btree.py`
<!-- bite: bd33bde3-04ea-45b9-98ac-edb15becf2a4 -->

```python
"""A B+ tree you can watch, the arithmetic of its height, and the leftmost-prefix rule of composite indexes.
A teaching model: one node is one "page", and every node visited counts as one page read."""
import math
from dataclasses import dataclass, field
from typing import Any


def levels(rows: int, keys_per_leaf: int, fanout: int) -> int:
    """How many levels a B+ tree needs: one level of leaves, then enough internal levels to point at them all."""
    leaves = math.ceil(rows / keys_per_leaf)
    return 1 + max(0, math.ceil(math.log(leaves, fanout) - 1e-12))  # tiny slack so exact powers don't round up


@dataclass
class Leaf:
    keys: list = field(default_factory=list)
    values: list = field(default_factory=list)
    next: "Leaf | None" = None  # the leaves form a linked list, for range scans


@dataclass
class Internal:
    keys: list = field(default_factory=list)  # routing only: children[i] holds keys < keys[i]
    children: list = field(default_factory=list)


class BPlusTree:
    """Keys and values live only in the leaves. A node holds at most `max_keys` keys; one more and it splits."""

    def __init__(self, max_keys: int):
        if max_keys < 3:
            raise ValueError("max_keys must be at least 3")
        self.max_keys = max_keys
        self.root: Leaf | Internal = Leaf()
        self.height = 1

    def search(self, key) -> tuple[Any, int]:
        """(value or None, pages read). Always reads exactly `height` pages: every leaf is at the same depth."""
        node, pages = self.root, 1
        while isinstance(node, Internal):
            node, pages = node.children[self._child(node, key)], pages + 1
        i = self._find(node.keys, key)
        return (node.values[i] if i < len(node.keys) and node.keys[i] == key else None), pages

    def range(self, lo, hi) -> tuple[list, int]:
        """Values for lo <= key <= hi, and pages read: down the tree once, then along the leaf chain."""
        node, pages = self.root, 1
        while isinstance(node, Internal):
            node, pages = node.children[self._child(node, lo)], pages + 1
        found = []
        while node is not None:
            for k, v in zip(node.keys, node.values):
                if k > hi:
                    return found, pages
                if k >= lo:
                    found.append(v)
            node = node.next
            if node is not None:
                pages += 1
        return found, pages

    def insert(self, key, value) -> None:
        split = self._insert(self.root, key, value)
        if split:  # the root split: the only way the tree grows a level
            separator, right = split
            self.root = Internal([separator], [self.root, right])
            self.height += 1

    def _insert(self, node, key, value):
        if isinstance(node, Leaf):
            i = self._find(node.keys, key)
            if i < len(node.keys) and node.keys[i] == key:
                node.values[i] = value  # an existing key: replace
                return None
            node.keys.insert(i, key)
            node.values.insert(i, value)
            if len(node.keys) <= self.max_keys:
                return None
            mid = len(node.keys) // 2  # split in half; the right half's first key is copied up
            right = Leaf(node.keys[mid:], node.values[mid:], node.next)
            node.keys, node.values, node.next = node.keys[:mid], node.values[:mid], right
            return right.keys[0], right
        i = self._child(node, key)
        split = self._insert(node.children[i], key, value)
        if not split:
            return None
        separator, right = split
        node.keys.insert(i, separator)
        node.children.insert(i + 1, right)
        if len(node.keys) <= self.max_keys:
            return None
        mid = len(node.keys) // 2  # an internal split moves the middle key up, rather than copying it
        up = node.keys[mid]
        sibling = Internal(node.keys[mid + 1:], node.children[mid + 1:])
        node.keys, node.children = node.keys[:mid], node.children[:mid + 1]
        return up, sibling

    @staticmethod
    def _find(keys: list, key) -> int:
        lo, hi = 0, len(keys)
        while lo < hi:
            mid = (lo + hi) // 2
            if keys[mid] < key:
                lo = mid + 1
            else:
                hi = mid
        return lo

    @staticmethod
    def _child(node: Internal, key) -> int:
        i = 0
        while i < len(node.keys) and key >= node.keys[i]:
            i += 1
        return i


def usable_prefix(index: tuple[str, ...], equal: set[str], ranges: set[str]) -> list[str]:
    """The index columns that narrow the search: equality columns from the left, then at most one range column.
    Columns after a range, or after a gap, can only filter rows the index has already found."""
    used = []
    for column in index:
        if column in equal:
            used.append(column)
        elif column in ranges:
            used.append(column)
            break  # after a range, the next column isn't sorted within it
        else:
            break  # a gap: nothing to the right can be used to narrow
    return used
```

## 4. The lab: checking the model tree
<!-- bite: b078296a-d1f1-461a-a186-b4a9d41317ee -->

```python
import math
import random
import unittest

from btree import BPlusTree, Internal, Leaf, levels, usable_prefix


class Model(unittest.TestCase):
    def test_why_not_a_binary_tree(self):
        self.assertEqual(math.ceil(math.log2(10**8)), 27)  # a balanced binary tree over 100 million keys: 27 levels
        self.assertEqual(levels(10**8, 367, 400), 4)  # a B+ tree: 4, and the top two or three stay in memory
        self.assertEqual(levels(10**6, 367, 400), 3)  # a million rows: 3, as Postgres reports below

    def test_splits_keep_every_leaf_at_the_same_depth(self):
        tree = BPlusTree(max_keys=3)
        for k in range(1, 11):
            tree.insert(k, f"v{k}")
        self.assertEqual(tree.height, 3)
        self.assertIsInstance(tree.root, Internal)
        self.assertEqual(tree.root.keys, [7])  # the separator that last moved up
        leaves, node = [], tree.root
        while isinstance(node, Internal):
            node = node.children[0]
        while node:
            leaves.append(node.keys)
            node = node.next
        self.assertEqual(leaves, [[1, 2], [3, 4], [5, 6], [7, 8], [9, 10]])  # linked, in order

    def test_a_lookup_reads_one_page_per_level(self):
        tree = BPlusTree(max_keys=3)
        for k in range(1, 11):
            tree.insert(k, f"v{k}")
        self.assertEqual(tree.search(7), ("v7", 3))
        self.assertEqual(tree.search(99), (None, 3))  # a miss costs the same
        self.assertEqual(tree.range(4, 8), (["v4", "v5", "v6", "v7", "v8"], 6))  # down once, then along the leaves

    def test_a_million_keys_three_pages(self):
        keys = list(range(1_000_000))
        random.Random(1).shuffle(keys)
        tree = BPlusTree(max_keys=400)
        for k in keys:
            tree.insert(k, k)
        self.assertEqual((tree.height, tree.search(424_242)), (3, (424_242, 3)))

    def test_the_leftmost_prefix_rule(self):
        index = ("a", "b", "c")
        self.assertEqual(usable_prefix(index, {"a"}, set()), ["a"])
        self.assertEqual(usable_prefix(index, {"a", "b", "c"}, set()), ["a", "b", "c"])
        self.assertEqual(usable_prefix(index, {"b"}, set()), [])  # no leading column: can't narrow
        self.assertEqual(usable_prefix(index, {"a", "c"}, set()), ["a"])  # a gap at b: c only filters
        self.assertEqual(usable_prefix(index, {"b"}, {"a"}), ["a"])  # a range on a: b only filters
        self.assertEqual(usable_prefix(index, {"a"}, {"b"}), ["a", "b"])  # equality first, then the range


if __name__ == "__main__":
    unittest.main()
```

## 4. The lab: checking it on a real PostgreSQL
<!-- bite: a379bcc8-53f2-4ddb-b2f3-212d487f54b6 -->

```python
"""The same ideas, checked on a real PostgreSQL 18 with a million rows. Run through ../shared/with-postgres.sh."""
import json
import unittest

import psycopg

SETUP = """
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE TABLE orders AS
SELECT i AS id, i % 50000 AS customer_id,
       timestamptz '2026-01-01 00:00Z' + i * interval '30 seconds' AS created_at,
       (i::bigint * 7919 % 10000)::int AS total,       -- i * 7919 alone overflows a 32-bit integer
       CASE WHEN i % 100 = 0 THEN 'pending' ELSE 'complete' END AS status,
       'User' || i || '@Example.com' AS email
FROM generate_series(1, 1000000) AS i;
ALTER TABLE orders ADD PRIMARY KEY (id);
VACUUM ANALYZE orders;
"""


def nodes(plan: dict):
    """Every node of an EXPLAIN plan, top first."""
    yield plan
    for child in plan.get("Plans", []):
        yield from nodes(child)


class Postgres(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = psycopg.connect(autocommit=True)  # PGHOST etc. come from with-postgres.sh
        for statement in SETUP.split(";\n"):  # one at a time: several in one call run as one transaction,
            if statement.strip():  # and VACUUM refuses to run inside a transaction
                cls.db.execute(statement)

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def explain(self, sql: str) -> list[dict]:
        row = self.db.execute(f"EXPLAIN (ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON) {sql}").fetchone()
        plan = row[0] if isinstance(row[0], list) else json.loads(row[0])
        return list(nodes(plan[0]["Plan"]))

    def pages(self, plan: list[dict]) -> int:
        top = plan[0]
        return top["Shared Hit Blocks"] + top["Shared Read Blocks"]  # the top node's counts include its children's

    def test_a_million_row_index_has_three_levels_and_a_lookup_reads_four_pages(self):
        level = self.db.execute("SELECT level FROM bt_metap('orders_pkey')").fetchone()[0]
        self.assertEqual(level, 2)  # the root is at level 2: levels 2, 1 and 0 (the leaves)
        plan = self.explain("SELECT * FROM orders WHERE id = 424242")
        self.assertEqual(plan[0]["Node Type"], "Index Scan")
        self.assertEqual(self.pages(plan), 4)  # three index pages, then the table page with the row

    def test_a_composite_index_serves_its_leading_column_not_the_second_alone(self):
        self.db.execute("CREATE INDEX orders_customer_created ON orders (customer_id, created_at)")
        try:
            both = self.explain("SELECT * FROM orders WHERE customer_id = 42 AND created_at > '2026-06-01'")
            self.assertIn("orders_customer_created", [n.get("Index Name") for n in both])
            second = self.explain("SELECT * FROM orders WHERE created_at >= '2026-06-01' AND created_at < '2026-06-01 01:00'")
            self.assertEqual(second[0]["Node Type"], "Seq Scan")  # 50,000 customers to skip through: not worth it
        finally:
            self.db.execute("DROP INDEX orders_customer_created")

    def test_skip_scan_uses_an_index_without_its_leading_column_when_that_has_few_values(self):
        self.db.execute("CREATE INDEX orders_status_created ON orders (status, created_at)")
        try:
            plan = self.explain("SELECT * FROM orders WHERE created_at >= '2026-06-01' AND created_at < '2026-06-01 01:00'")
            self.assertEqual((plan[0]["Node Type"], plan[0]["Index Name"]), ("Index Scan", "orders_status_created"))
            self.assertEqual(plan[0]["Actual Rows"], 120)
            self.assertLess(self.pages(plan), 50)  # a few searches, one per status value: 21 pages; a full scan reads 10,310
        finally:
            self.db.execute("DROP INDEX orders_status_created")

    def test_an_index_only_scan_needs_a_vacuumed_table(self):
        self.db.execute("CREATE INDEX orders_customer_total ON orders (customer_id) INCLUDE (total)")
        try:
            self.db.execute("VACUUM orders")
            clean = self.explain("SELECT total FROM orders WHERE customer_id = 42")
            self.assertEqual((clean[0]["Node Type"], clean[0]["Heap Fetches"]), ("Index Only Scan", 0))
            self.db.execute("UPDATE orders SET total = total + 1 WHERE customer_id = 42")  # pages no longer all-visible
            dirty = self.explain("SELECT total FROM orders WHERE customer_id = 42")
            self.assertGreater(dirty[0]["Heap Fetches"], 0)  # it had to check the table after all
        finally:
            self.db.execute("DROP INDEX orders_customer_total")
            self.db.execute("VACUUM orders")

    def test_the_planner_refuses_an_index_that_matches_most_rows(self):
        self.db.execute("CREATE INDEX orders_status ON orders (status)")
        try:
            self.db.execute("ANALYZE orders")
            self.assertEqual(self.explain("SELECT * FROM orders WHERE status = 'complete'")[0]["Node Type"], "Seq Scan")  # 99%
            self.assertEqual(self.explain("SELECT * FROM orders WHERE status = 'pending'")[0]["Node Type"], "Index Scan")  # 1%
        finally:
            self.db.execute("DROP INDEX orders_status")

    def test_a_function_on_the_column_needs_an_expression_index(self):
        self.db.execute("CREATE INDEX orders_email ON orders (email)")
        try:
            query = "SELECT * FROM orders WHERE lower(email) = 'user42@example.com'"
            self.assertEqual(self.explain(query)[0]["Node Type"], "Seq Scan")  # the index on email doesn't help
            self.db.execute("CREATE INDEX orders_email_lower ON orders (lower(email))")
            self.db.execute("ANALYZE orders")
            self.assertEqual(self.explain(query)[0]["Node Type"], "Index Scan")
        finally:
            self.db.execute("DROP INDEX IF EXISTS orders_email; DROP INDEX IF EXISTS orders_email_lower")

    def test_a_partial_index_is_a_fraction_of_the_size(self):
        self.db.execute("CREATE INDEX orders_pending ON orders (created_at) WHERE status = 'pending'")
        self.db.execute("CREATE INDEX orders_created ON orders (created_at)")
        try:
            partial, full = self.db.execute("SELECT pg_relation_size('orders_pending'), pg_relation_size('orders_created')").fetchone()
            self.assertLess(partial / full, 0.02)  # 1% of the rows, about 1% of the size
        finally:
            self.db.execute("DROP INDEX orders_pending; DROP INDEX orders_created")

    def test_every_index_is_paid_for_on_every_write(self):
        self.db.execute("""
            CREATE TABLE plain (id int PRIMARY KEY, a int, b int, c int, d int);
            CREATE TABLE indexed (id int PRIMARY KEY, a int, b int, c int, d int);
            CREATE INDEX ON indexed (a); CREATE INDEX ON indexed (b); CREATE INDEX ON indexed (c); CREATE INDEX ON indexed (d);
        """)
        wal = []
        for table in ["plain", "indexed"]:
            before = self.db.execute("SELECT pg_current_wal_insert_lsn()").fetchone()[0]
            self.db.execute(f"INSERT INTO {table} SELECT i, i * 31 % 1000, i * 37 % 1000, i * 41 % 1000, i * 43 % 1000 FROM generate_series(1, 10000) i")
            wal.append(self.db.execute("SELECT pg_wal_lsn_diff(pg_current_wal_insert_lsn(), %s)", [before]).fetchone()[0])
        self.assertGreater(wal[1] / wal[0], 2.5)  # four more indexes: about three times the log written


if __name__ == "__main__":
    unittest.main()
```

## 4. The lab: where the code lives, and how to run it
<!-- bite: cee7c215-e250-49b4-83a9-6cdbf7cc6e3d -->

**Lab:** the code is in [`databases/14-b-trees-and-indexes-3/labs/python/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/databases/14-b-trees-and-indexes-3/labs/python). From the vault root, `python3 labs/run.py b-trees-and-indexes/python` runs everything and checks this page still shows the same code. It needs PostgreSQL 16 or later installed (`initdb` and `pg_ctl`); `uv` fetches the psycopg driver on the first run. Expect 13 passing tests in about 25 seconds, most of it loading the million rows and the model's million inserts.

## Common pitfalls
<!-- bite: aa2f4fcc-895e-4228-b3dd-d3c5cf4098f2 -->

1. **Indexing a column, then filtering on a function of it.** `lower(email)`, `date(created_at)`: index the expression instead.
2. **Composite indexes in the wrong order.** Equality columns first, then the range column.
3. **Expecting an index to be used for a common value.** For a large share of rows, a sequential scan is right.
4. **Never vacuuming a table that relies on index-only scans.** Every row goes back to the table.
5. **Adding indexes "just in case".** Each one is paid for on every write. Check `idx_scan` and drop unused ones.
6. **`CREATE INDEX` without `CONCURRENTLY` on a busy production table.** Writes are blocked until it finishes.
7. **Not checking the plan.** An index that isn't in `EXPLAIN` output isn't helping.

## Limits: where a B-tree index stops helping
<!-- bite: 589747b3-01fb-4f18-8cb8-cf281d03f665 -->

- **Indexes are paid for on every write.** Each one is maintained on every insert, update and delete, and logged; the lab measures about three times the WAL with four extra indexes.
- **A common value is scanned, not sought.** When most rows match, reading the table in order beats jumping through an index, and the planner is right to refuse.
- **Only a prefix narrows.** After a range column, later index columns filter; they do not narrow. Skip scans work around this only when the leading column has few distinct values.
- **Index-only scans need a vacuumed table.** Without an all-visible map, the scan still checks the heap for every row.

## Check your understanding
<!-- bite: 40ea5ab1-b6db-491d-8114-cb0b3122d618 -->

Attempt these without the note, then compare your reasoning with the answers.

1. <!-- q: open id="f15ea490" -->
   Why is a sequential scan the right plan for `WHERE status = 'complete'` when 99% of rows match?

   <details><summary>Answer</summary>

   Fetching 99% of rows through the index means jumping between table pages almost a million times, in index order rather than physical order, and reading most pages several times. Reading the table straight through reads each page once, in order. Below a few per cent, the index wins; well above it, the sequential scan does.

   </details>

## Check your understanding: worked problems
<!-- bite: 9c70a670-9977-4a88-80c3-2277ca0ce550 -->

Work each one out on paper first, then open the answer. Fresh sizes, same methods as the worked examples.

1. <!-- q: exact id="32fbc3c0" answer="0.8" accept="0.8 MB" -->
   A full index on a table is 40 MB. A partial index keeps only the 2% of rows that are pending. About how large is the partial index, in MB?

   <details><summary>Answer</summary>

   About 0.8 MB. $40 \times 0.02 = \mathbf{0.8}$ MB, plus page rounding — the lab's 1% partial index measured 240 KB against 21.4 MB for the full one, the same proportion.

   </details>

## Practice — independent task
<!-- bite: f96ed742-7241-424b-a42a-935c69eef795 -->

**Design indexes for three queries, predict, then verify.**

1. Extend `test_postgres.py`'s setup with a `customers` table (100,000 rows, with `country` and `signed_up_at`), and add `customer_id` as a foreign key on orders.
2. For each query, write down the index you'd create and the plan you expect *before* running anything:
   - the latest 20 orders for one customer, newest first;
   - all pending orders older than a week, oldest first;
   - customers from one country who signed up this year.
3. Create your indexes, and add a test per query that checks the plan's node type and index name, and that it reads fewer than 50 pages.

**Done when:** all three tests pass, your written predictions are next to the measured plans, and every wrong prediction has one sentence on why. (This week's "by Sunday" task, a slow query from a real project fixed with `EXPLAIN ANALYZE`, comes after the [[databases/20-join-algorithms-and-the-optimiser-1/index|next lesson]].)

<details>
<summary>Hints — after your attempt</summary>

- "Newest first" for one customer: `(customer_id, created_at DESC)` serves both the filter and the order, so there's no sort node.
- "Pending, oldest first": the partial index from section 7, `(created_at) WHERE status = 'pending'`.
- Country plus signed-up date: equality first, `(country, signed_up_at)`.

</details>

## Before moving on
<!-- bite: 2069e4d8-97ea-4943-b935-fd0f3be988d0 -->

You can work out a B+ tree's height and a lookup's page reads, design a composite index with equality before range, read an index scan, index-only scan, bitmap scan and sequential scan in `EXPLAIN`, and explain when an index won't be used and what each one costs.

**Recap.** A B+ tree puts hundreds of keys in each page-sized node, so a million rows need 3 levels and a hundred million 4; a lookup reads one page per level plus the row's table page, 4 pages in the lab. All values sit in linked leaves, so ranges are cheap. A composite index narrows by its leading equality columns and then one range; PostgreSQL 18's skip scan can work around a leading column with few values. Index-only scans skip the table when every needed column is in the index and the table is vacuumed. The planner rightly ignores an index for common values, and can't use one through a function without an expression index. Every index costs space, memory and write work: four extra indexes tripled the WAL per insert.

**Next:** [[databases/15-lsm-trees-1|LSM Trees]]. A B-tree updates pages in place, which makes writes slow when there are very many; the next lesson shows the other way to store data, built for writing fast.

## Related
<!-- bite: dd397554-aa78-4636-8012-2958b9f3d2be -->

- Previous: [[databases/13-b-trees-and-indexes-2/index|13 — B-Trees and Indexes 2: Structure, Clustered and Composite Indexes]] — how a B+ tree is built and grows, clustered and secondary indexes, index-only scans, and composite indexes.
- [[databases/15-lsm-trees-1|LSM trees]]: the write-optimised alternative
- [[databases/20-join-algorithms-and-the-optimiser-1/index|Join algorithms and the optimiser]]: how the planner decides to use these
- [[databases/database-design-reference|Database design reference]]: §11, index design strategy
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: eda5e79e-e01a-49b6-9db4-25752ead7754 -->

**Level:** Intermediate → Advanced. **Covers:** Index types beyond the B-tree, when an index makes things worse, and the lab on a model tree and a real PostgreSQL.
