---
id: 8e188194-516c-4f16-98b9-677bea5787f1
---

# Join Algorithms and the Optimiser 3: Fixing Bad Plans, Pagination and the Lab

**Fixing a bad plan means giving the planner better information, such as fresh statistics or a better index, or rewriting the query, until it picks a faster plan.**

## Before you start
<!-- bite: feecfe1d-9ea3-4885-8bff-933f241d5f6c -->

You should have read [[databases/21-join-algorithms-and-the-optimiser-2/index|21 — Join Algorithms and the Optimiser 2: Join Order and Cost Estimation]], which covered what PostgreSQL chooses, how it searches join orders, and how its cost estimates are made and where they fail. This lesson carries straight on from it.

## What fixing a bad plan is
<!-- bite: 6e6688b7-a49e-4d14-b2ce-03c65086729e -->

Join Algorithms and the Optimiser 2 showed how the planner's estimates fail. What do you do when it picks a bad plan, and what does pagination quietly cost?

## 1. When the planner is wrong
<!-- bite: d6c6baa6-c7ee-4251-90f4-b4a0a4d8837c -->

**Diagnose first**, always:

```sql
EXPLAIN (ANALYZE, BUFFERS) SELECT ...;
```

**Compare `rows=` (estimated) with `actual rows=` on every node.** A large difference at some node is the root cause, and everything above it inherited the bad assumption. **Find the *lowest* node with a bad estimate**; that's where to fix it. Note that for a node inside a loop, `actual rows` is per loop, so multiply by `loops` before comparing.

## Fixes, in rough order of preference
<!-- bite: 77b3e189-0bf5-4bab-b6e1-37ca1cc5a4c8 -->

Diagnose first (previous bite), then fix from cheapest to bluntest. The list below is ordered so the first items cost nothing.

**Then, in rough order of preference:**

1. **`ANALYZE` the table.** It's free, and fixes the commonest case.
2. **Raise the statistics target** for a skewed column: `ALTER TABLE t ALTER COLUMN c SET STATISTICS 1000;` (the default is 100). More buckets give a finer histogram and a longer most-common-values list.
3. **`CREATE STATISTICS`** for correlated columns.

## Fixes continued: indexes, rewrites and knobs
<!-- bite: 725cccf4-3305-4f4f-b905-d5ec39e1d1f2 -->

The blunter fixes follow: an index that matches the condition, a rewrite, the cost knobs, more work memory, and last the plan forcers of last resort.

4. **Add or fix an index**, especially a composite one matching the condition's order → [[databases/12-b-trees-and-indexes-1/index|B-trees and indexes]].
5. **Rewrite the query.** Turn a correlated subquery into a join; split an `OR` into a `UNION`; use `LATERAL` for top-N-per-group.
6. **Tune the cost constants**: `random_page_cost` for SSDs, `effective_cache_size` to reflect the real memory.
7. **Raise `work_mem`** if hash joins or sorts spill. It's **per operation, not per connection**: a query with three sorts can use three times `work_mem`, on every connection running it.
8. **Last resort: force the plan.** PostgreSQL has no hints by design. You get blunt session settings like `enable_nestloop = off`, or the `pg_hint_plan` extension. MySQL, Oracle and SQL Server have real hints.

## Why PostgreSQL refuses hints
<!-- bite: a1cac742-dc0a-4da1-87f9-9e34a1f24204 -->

The refusal is deliberate and contested, and the paragraph below states both sides. It explains why the fixes above are rewrites and statistics rather than instructions.

> **PostgreSQL's refusal to add hints is a deliberate and contested design decision.** The argument: hints freeze a plan that was right for last year's data. The counter-argument: sometimes you know something the planner can't, and the query has to work *today*. **Both are right**, which is why the extension exists.

## 2. Pagination: the cost you can't see in the query
<!-- bite: a91924aa-1ff6-4f1d-b119-7ce15f8880f9 -->

**Predict before reading on.** `SELECT * FROM orders ORDER BY id OFFSET 100000 LIMIT 20` returns 20 rows. How many rows does PostgreSQL read to produce them? And for `WHERE id > 100000 ORDER BY id LIMIT 20`?

<details>
<summary>After your prediction</summary>

The `OFFSET` query reads **100,020** rows through the primary-key index, about 800 pages, and throws away the first 100,000. The keyset query reads **20** rows and 4 pages, because the index search starts at `id > 100000`. The cost of `OFFSET` grows with the page number; keyset pagination costs the same for page 1 and page 5,000. The lab checks both. **Use keyset pagination** for anything users can page deep into, passing the last seen ID (and any tie-breaking column) to the next request.

</details>

## Worked example 4: page 251 by OFFSET and by keyset
<!-- bite: a6961531-300d-451e-afad-b09874c124f7 -->

**Formula.** An `OFFSET` page reads every skipped row plus the page: rows read $= \text{offset} + \text{limit}$. A keyset page reads only the page.

**Knowns:** `LIMIT 20` with `OFFSET 5000`, against `WHERE id > 5000 ORDER BY id LIMIT 20`, over the orders table.

**Want:** rows read by each $= ?$

## Worked example 4 continued: page 251 by OFFSET and by keyset
<!-- bite: b3c62793-1698-4a1c-bf37-c568850ed9df -->

**Put in the values:** the `OFFSET` query reads $5000 + 20 = \mathbf{5{,}020}$ rows and discards 5,000 of them. The keyset query starts the index walk at id 5000 and reads **20 rows**. Deepen the page and the first number grows without bound while the second stays at 20 — section 7's promise, counted.

![A bar chart comparing rows read to fetch a deep page: OFFSET 5000 with LIMIT 20 reads 5,020 rows, while a keyset condition id greater than 5000 with LIMIT 20 reads 20 rows.](../images/db-07-pagination.svg)

## 3. Practical notes
<!-- bite: 62314ce7-d64c-4314-aded-fc70333c14e7 -->

- **Estimated against actual rows is the diagnostic.** Learn to read that one comparison before anything else.
- **Set `random_page_cost = 1.1` on SSDs.**
- **`ANALYZE` after bulk loads and large migrations.** Autovacuum is triggered by thresholds of changed rows, and can lag badly after an unusual burst of writes.
- **Watch for `Batches: N` above 1** on hash nodes and `Sort Method: external` on sorts; both mean a spill to disk.
- **Test plans against production-sized data.** A plan chosen for 1,000 rows tells you nothing about 10 million, and **plan changes at scale are the commonest "it worked in staging" failure.**

## 4. The lab: join algorithms counted, and PostgreSQL's choices checked
<!-- bite: fa413965-8067-4899-90fa-7e587a37291d -->

`joins.py` writes out the nested loop, the index nested loop, the hash join and the merge join, each counting its work, plus the independence estimate and the pagination arithmetic. `test_joins.py` checks they give the same rows and counts their steps. `test_postgres.py` loads 50,000 customers, a million orders and 30,000 addresses into a throwaway PostgreSQL, and checks every plan in sections 3, 5 and 7 by reading `EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON)`. It uses the same [`with-postgres.sh`](https://github.com/kingsleydaprime/knowledgebase/tree/main/databases/22-join-algorithms-and-the-optimiser-3/labs/shared) as the previous lesson: a temporary cluster with autovacuum and parallel query off, so plans repeat exactly.

## 4. The lab: the three join algorithms, written out
<!-- bite: 24e675dc-46e6-4908-830a-d05ab41011bc -->

```python
"""The three join algorithms, written out, each counting its work; and the arithmetic of two classic estimation
failures. Rows are (key, value) pairs; every join returns (outer value, inner value) pairs for matching keys."""
from collections import defaultdict


def nested_loop(outer: list, inner: list) -> tuple[list, int]:
    """For every outer row, look at every inner row: N × M comparisons."""
    out, comparisons = [], 0
    for ok, ov in outer:
        for ik, iv in inner:
            comparisons += 1
            if ok == ik:
                out.append((ov, iv))
    return out, comparisons


def index_nested_loop(outer: list, inner_sorted: list) -> tuple[list, int]:
    """The inner side has an index (here, a sorted list searched by bisection): about N × log₂ M steps."""
    keys = [k for k, _ in inner_sorted]
    out, steps = [], 0
    for ok, ov in outer:
        lo, hi = 0, len(keys)
        while lo < hi:  # find the first inner key >= ok
            steps += 1
            mid = (lo + hi) // 2
            if keys[mid] < ok:
                lo = mid + 1
            else:
                hi = mid
        while lo < len(keys) and keys[lo] == ok:
            out.append((ov, inner_sorted[lo][1]))
            lo += 1
    return out, steps


def hash_join(outer: list, inner: list) -> tuple[list, int]:
    """Build a hash table on the inner (smaller) side, then probe it once per outer row: N + M operations.
    Equality only: a hash table can't answer 'less than'."""
    table = defaultdict(list)
    for ik, iv in inner:  # build
        table[ik].append(iv)
    out = []
    for ok, ov in outer:  # probe
        out.extend((ov, iv) for iv in table.get(ok, []))
    return out, len(inner) + len(outer)


def merge_join(outer_sorted: list, inner_sorted: list) -> tuple[list, int]:
    """Both sides sorted by key: walk them together like merging two sorted lists, about N + M steps."""
    out, steps, i, j = [], 0, 0, 0
    while i < len(outer_sorted) and j < len(inner_sorted):
        steps += 1
        ok, ik = outer_sorted[i][0], inner_sorted[j][0]
        if ok < ik:
            i += 1
        elif ok > ik:
            j += 1
        else:
            j_end = j
            while j_end < len(inner_sorted) and inner_sorted[j_end][0] == ok:  # every inner row with this key
                out.append((outer_sorted[i][1], inner_sorted[j_end][1]))
                j_end += 1
            i += 1  # the next outer row may have the same key, so j stays where the group starts
    return out, steps


def independent_estimate(rows: int, *selectivities: float) -> float:
    """What a planner assumes for `a AND b` without extended statistics: the selectivities multiply."""
    estimate = rows
    for s in selectivities:
        estimate *= s
    return estimate


def rows_read_for_page(offset: int, limit: int, keyset: bool) -> int:
    """OFFSET reads and discards every skipped row; keyset pagination (WHERE id > last_seen) starts at the right place."""
    return limit if keyset else offset + limit
```

## 4. The lab: checking the algorithms agree
<!-- bite: 6fac7448-f103-4b95-af59-0c21b463f7f9 -->

```python
import unittest

from joins import hash_join, index_nested_loop, independent_estimate, merge_join, nested_loop, rows_read_for_page

# 10,000 orders across 1,000 customers: the order's customer is its key.
ORDERS = [(1 + i % 1_000, f"order {i}") for i in range(10_000)]
CUSTOMERS = [(c, f"customer {c}") for c in range(1, 1_001)]


class Joins(unittest.TestCase):
    def test_all_three_algorithms_give_the_same_answer(self):
        expected = sorted(nested_loop(ORDERS, CUSTOMERS)[0])
        self.assertEqual(len(expected), 10_000)
        self.assertEqual(sorted(index_nested_loop(ORDERS, CUSTOMERS)[0]), expected)
        self.assertEqual(sorted(hash_join(ORDERS, CUSTOMERS)[0]), expected)
        self.assertEqual(sorted(merge_join(sorted(ORDERS), CUSTOMERS)[0]), expected)

    def test_they_differ_enormously_in_work(self):
        self.assertEqual(nested_loop(ORDERS, CUSTOMERS)[1], 10_000_000)  # N × M
        self.assertEqual(index_nested_loop(ORDERS, CUSTOMERS)[1], 99_780)  # about N × log₂ M = 10,000 × 10
        self.assertEqual(hash_join(ORDERS, CUSTOMERS)[1], 11_000)  # build 1,000, probe 10,000
        self.assertEqual(merge_join(sorted(ORDERS), CUSTOMERS)[1], 10_999)  # about N + M, once both are sorted

    def test_a_small_outer_side_makes_the_indexed_nested_loop_cheapest(self):
        one_customer = [row for row in ORDERS if row[0] == 42]  # 10 orders
        self.assertEqual(index_nested_loop(one_customer, CUSTOMERS)[1], 100)  # 10 lookups of 10 steps
        self.assertEqual(hash_join(one_customer, CUSTOMERS)[1], 1_010)  # still builds the whole table

    def test_correlated_columns_fool_the_independence_assumption(self):
        # 30,000 addresses in 10 cities; London is 10% of them, the UK is 30%, and every London address is in the UK.
        self.assertEqual(round(independent_estimate(30_000, 0.1, 0.3)), 900)  # what the planner assumes
        self.assertEqual(round(independent_estimate(30_000, 0.1)), 3_000)  # the truth: London implies the UK

    def test_offset_pagination_reads_everything_it_skips(self):
        self.assertEqual(rows_read_for_page(100_000, 20, keyset=False), 100_020)
        self.assertEqual(rows_read_for_page(100_000, 20, keyset=True), 20)


if __name__ == "__main__":
    unittest.main()
```

## 4. The lab: PostgreSQL's real choices, checked
<!-- bite: e8d2ce6a-918b-4776-a77d-ef23928c6bd9 -->

```python
"""How PostgreSQL 18 chooses joins, and where its estimates go wrong. Run through ../shared/with-postgres.sh."""
import json
import unittest

import psycopg

SETUP = """
CREATE TABLE customers AS
SELECT i AS id, 'Customer ' || i AS name, i * 37 % 5000 AS credit_limit FROM generate_series(1, 50000) i;
ALTER TABLE customers ADD PRIMARY KEY (id);
CREATE TABLE orders AS
SELECT i AS id, 1 + i % 50000 AS customer_id, (i::bigint * 7919 % 10000)::int AS total FROM generate_series(1, 1000000) i;
ALTER TABLE orders ADD PRIMARY KEY (id);
CREATE INDEX orders_customer_id ON orders (customer_id);
CREATE TABLE addresses AS
SELECT i AS id,
       (ARRAY['London','Manchester','Leeds','Paris','Lyon','Lille','Berlin','Munich','Hamburg','Cologne'])[1 + i % 10] AS city,
       (ARRAY['UK','UK','UK','France','France','France','Germany','Germany','Germany','Germany'])[1 + i % 10] AS country
FROM generate_series(1, 30000) i;
VACUUM ANALYZE customers;
VACUUM ANALYZE orders;
ANALYZE addresses
"""


def nodes(plan: dict):
    yield plan
    for child in plan.get("Plans", []):
        yield from nodes(child)


class Postgres(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = psycopg.connect(autocommit=True)
        for statement in SETUP.split(";\n"):  # one at a time: VACUUM can't run inside a multi-statement call
            cls.db.execute(statement)

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def explain(self, sql: str, analyze: bool = True) -> list[dict]:
        options = "ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON" if analyze else "FORMAT JSON"
        row = self.db.execute(f"EXPLAIN ({options}) {sql}").fetchone()
        plan = row[0] if isinstance(row[0], list) else json.loads(row[0])
        return list(nodes(plan[0]["Plan"]))

    def types(self, plan: list[dict]) -> list[str]:
        return [n["Node Type"] for n in plan]

    def test_large_to_large_on_equality_is_a_hash_join(self):
        plan = self.explain("SELECT count(*) FROM orders o JOIN customers c ON c.id = o.customer_id")
        self.assertIn("Hash Join", self.types(plan))
        hash_node = next(n for n in plan if n["Node Type"] == "Hash")
        self.assertEqual(hash_node["Hash Batches"], 1)  # the 50,000 customers fit in work_mem (4 MB by default)

    def test_too_little_memory_and_the_hash_join_spills_to_disk(self):
        self.db.execute("SET work_mem = '64kB'")
        try:
            plan = self.explain("SELECT count(*) FROM orders o JOIN customers c ON c.id = o.customer_id")
            hash_node = next(n for n in plan if n["Node Type"] == "Hash")
            self.assertEqual(hash_node["Hash Batches"], 16)  # split into 16 partitions, joined one at a time
            self.assertGreater(plan[0]["Temp Written Blocks"], 0)  # written to temporary files and read back
        finally:
            self.db.execute("RESET work_mem")

    def test_a_small_outer_side_is_a_nested_loop_through_an_index(self):
        plan = self.explain("SELECT c.name, o.total FROM orders o JOIN customers c ON c.id = o.customer_id WHERE o.customer_id = 42")
        self.assertEqual(plan[0]["Node Type"], "Nested Loop")
        self.assertEqual(plan[0]["Actual Rows"], 20)
        self.assertLess(plan[0]["Shared Hit Blocks"] + plan[0]["Shared Read Blocks"], 50)  # a few dozen pages, not thousands

    def test_an_inequality_join_can_only_be_a_nested_loop(self):
        plan = self.explain("SELECT count(*) FROM orders o JOIN customers c ON o.total < c.credit_limit WHERE c.id < 10 AND o.id < 1000", analyze=False)
        self.assertIn("Nested Loop", self.types(plan))
        self.assertFalse({"Hash Join", "Merge Join"} & set(self.types(plan)))  # neither works on '<' in PostgreSQL

    def test_a_merge_join_when_hashing_is_ruled_out_and_both_sides_come_sorted(self):
        self.db.execute("SET enable_hashjoin = off")  # a session setting for experiments, never for production
        try:
            plan = self.explain("SELECT count(*) FROM orders o JOIN customers c ON c.id = o.customer_id", analyze=False)
            merge = next(n for n in plan if n["Node Type"] == "Merge Join")
            self.assertEqual({p["Node Type"] for p in merge["Plans"]}, {"Index Only Scan"})  # sorted by the indexes: no sort
        finally:
            self.db.execute("RESET enable_hashjoin")

    def test_correlated_columns_are_underestimated_until_the_planner_is_told(self):
        query = "SELECT * FROM addresses WHERE city = 'London' AND country = 'UK'"
        before = self.explain(query)[0]
        self.assertEqual((before["Plan Rows"], before["Actual Rows"]), (900, 3000))  # 10% × 30%: assumed independent
        self.db.execute("CREATE STATISTICS addresses_city_country (dependencies) ON city, country FROM addresses")
        self.db.execute("ANALYZE addresses")
        after = self.explain(query)[0]
        self.assertEqual((after["Plan Rows"], after["Actual Rows"]), (3000, 3000))  # city decides country: now exact

    def test_offset_reads_every_row_it_skips_keyset_pagination_does_not(self):
        offset = self.explain("SELECT * FROM orders ORDER BY id OFFSET 100000 LIMIT 20")
        keyset = self.explain("SELECT * FROM orders WHERE id > 100000 ORDER BY id LIMIT 20")
        self.assertEqual((offset[1]["Actual Rows"], keyset[1]["Actual Rows"]), (100020, 20))  # the scans under each Limit
        self.assertGreater(offset[0]["Shared Hit Blocks"] + offset[0]["Shared Read Blocks"], 800)
        self.assertLess(keyset[0]["Shared Hit Blocks"] + keyset[0]["Shared Read Blocks"], 10)


if __name__ == "__main__":
    unittest.main()
```

## 4. The lab: where the code lives, and how to run it
<!-- bite: dc09c3ca-e41d-4570-8095-b6121657464f -->

**Lab:** the code is in [`databases/22-join-algorithms-and-the-optimiser-3/labs/python/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/databases/22-join-algorithms-and-the-optimiser-3/labs/python). From the vault root, `python3 labs/run.py join-algorithms-and-the-optimiser/python` runs everything and checks this page still shows the same code. It needs PostgreSQL 16 or later installed. Expect 12 passing tests in under ten seconds.

## Common pitfalls
<!-- bite: 4fa9ea55-32cf-44a7-9606-d50a1af46fa3 -->

1. **Reading only the top line of a plan.** The total time is at the top; the cause is at the lowest node where estimated and actual rows part ways.
2. **Forgetting `loops`.** A node showing 20 actual rows with `loops=50000` produced a million.
3. **Never running `ANALYZE` after a bulk load.** The planner plans for the table you used to have.
4. **Assuming columns are independent.** City and country, model and manufacturer, status and closed date: tell the planner with `CREATE STATISTICS`.
5. **Raising `work_mem` globally to fix one query.** It's per operation per connection; a busy server can run out of memory. Raise it for the session or the role that needs it.
6. **`OFFSET` pagination over large tables.** It reads everything it skips.
7. **Leaving `enable_*` settings off.** They're for experiments, not production fixes.

## Limits: estimates, engines and equality
<!-- bite: 6d3ab647-093a-482c-8dcf-566920018f09 -->

- **Counts here are a teaching model.** The lab's PostgreSQL counts are the ground truth for its plans; step counts on other engines differ in constants, not in shape.
- **Hash and merge joins need equality in PostgreSQL.** An inequality condition leaves the nested loop as the only method, whatever its size.
- **Statistics go stale.** Estimates are only as fresh as the last `ANALYZE`; a table that grew a hundredfold is planned for as the table it used to be.
- **Memory is per operation.** Raising `work_mem` globally raises the ceiling for every sort and hash on every connection; the spill it cures can become an outage elsewhere.

## Check your understanding
<!-- bite: 5c1e05ff-2af6-4ed1-80ee-954929e0c675 -->

Attempt these without the note, then compare your reasoning with the answers.

1. <!-- q: exact id="14ad9bc4" answer="60000" accept="60,000" -->
   A product list shows 25 products per page using `LIMIT 25 OFFSET …`. How many rows does the database read to show page 2,400?

   <details><summary>Answer</summary>

   60,000. Page 2,400 skips 2,399 × 25 = 59,975 rows and returns 25, and it reads all of them. Each page is slower than the last. Use keyset pagination instead: `WHERE (name, id) > (:last_name, :last_id) ORDER BY name, id LIMIT 25`, with an index on `(name, id)`.

   </details>

## Check your understanding: worked problems
<!-- bite: 43733962-2a4b-4fd5-8b73-80268db94c43 -->

Work each one on paper first, then open the answer. Fresh numbers, the same four methods as the worked examples.

1. <!-- q: exact id="24a6b064" answer="20025" accept="20,025" -->
   A product list shows 25 per page with `LIMIT 25 OFFSET ...`. How many rows does the database read to show page 801?

   <details><summary>Answer</summary>

   20,025. Page 801 skips $800 \times 25 = 20{,}000$ rows and reads all of them plus its 25 — worked example 4's arithmetic. Keyset pagination reads 25.

   </details>

## Practice — independent task (this week's "by Sunday" task)
<!-- bite: 8c382abf-a349-41c9-8ec0-89e26c5b8e3e -->

**Fix one slow query from a real project, with evidence.**

1. Pick a project with a PostgreSQL database: the flagship, nextvibe, or the direct-debit sandbox. Find a query that's slow, or one you suspect: a list page, a report, a search. Run it against realistic data; if the development database is small, generate more with `generate_series`, as the lab does.
2. Run `EXPLAIN (ANALYZE, BUFFERS)` and save the output.
3. Find the lowest node whose estimated and actual rows differ, or the node with the most buffers, and write one sentence on why.
4. Fix it with the least invasive change that works: `ANALYZE`, an index, extended statistics, a rewrite, keyset pagination.
5. Run it again and save the new plan.

## A smaller step first
<!-- bite: 500c3ad0-7874-4b71-83b9-a3e7191551e3 -->

If real-project data is not at hand today, the lab addresses exercise is the smaller step: add one independent condition and predict both estimates before running anything.

**A smaller step first:** in the lab, add a fourth condition to the addresses query that's independent of the others, such as `id % 2 = 0`. Predict the estimate with and without the extended statistics before running it.

**Done when:** you have the query, both plans, the diagnosing node named with its estimated and actual rows, the change you made, and the before and after times and buffers, written up in your project's learning notes.

## Before moving on
<!-- bite: ee85bab2-7e02-4620-92bc-ec7a4cde3325 -->

You can trace the three join algorithms and say which fits which sizes and conditions, read a plan for its estimate-against-actual rows, name the classic estimation failures and their fixes, and fix a real slow query with evidence.

**Recap.** A nested loop is right for a small outer side with an indexed inner side, and catastrophic for a large one; a hash join is right for large equality joins, if the build side fits in `work_mem`; a merge join suits inputs already sorted. PostgreSQL needs equality for both hash and merge joins. The planner picks from estimates built on statistics, and its classic failures are correlated columns, stale statistics, skew and functions: in the lab, 900 estimated against 3,000 actual, fixed exactly by `CREATE STATISTICS`. Diagnose by finding the lowest node where `rows=` and `actual rows=` differ, then fix the cheapest way: `ANALYZE`, statistics, an index, a rewrite. And `OFFSET` reads everything it skips, so page with keysets.

**Next:** [[databases/23-transactions-and-acid-1/index|Transactions and ACID]]. So far one query ran alone; next, what happens when many people change the same data at the same time, and how a database keeps their changes from clashing.

## Related
<!-- bite: 476fd3c1-76dc-4b30-a277-856aa4e22794 -->

- Previous: [[databases/21-join-algorithms-and-the-optimiser-2/index|21 — Join Algorithms and the Optimiser 2: Join Order and Cost Estimation]] — what PostgreSQL chooses, how it searches join orders, and how its cost estimates are made and where they fail.

- [[databases/17-the-query-pipeline-1|The query pipeline]]: where planning sits
- [[databases/12-b-trees-and-indexes-1/index|B-trees and indexes]]: the access methods being chosen between
- [[databases/sql-reference|SQL reference]]: §26 on writing queries the planner handles well
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: 5861c255-f214-4612-8073-8f8697ef6fea -->

**Level:** Advanced. **Covers:** Fixing a planner that is wrong, the hidden cost of `OFFSET` pagination, and the lab on PostgreSQL's real choices.
