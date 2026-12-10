---
id: d242cce7-2733-41fe-8fd6-4b15f8240b73
---

# Practice Exercises

**Setup:** `sqlite3` (in Python's standard library — nothing to install) does most of this. A few exercises need **PostgreSQL**, and are marked; Docker is the fastest route:
```bash
docker run --rm -e POSTGRES_PASSWORD=x -p 5432:5432 postgres:16
```

**Build a table worth measuring** — 500,000 rows minimum. **On 1,000 rows every query is fast and every exercise here is invisible**, which is itself the first lesson.

Solutions with measured results in [[databases/14-practice-exercises-solutions|note 14]].

---

## Part A — Storage and indexes (notes 03–05)
<!-- bite: 5ed71d2e-c4dc-450f-9c62-665daf928296 -->

**1. Earn the index.**
Load 500k users with an `email` column. Time 200 lookups by email with no index. Add `CREATE INDEX`. Time the same 200.
**Done when:** you have both timings and the ratio, and **`EXPLAIN QUERY PLAN` changed its wording** in a way you can quote → [[databases/04-b-trees-and-indexes/index|note 04]].

**2. Read the plan, not the clock.**
Run `EXPLAIN` (Postgres: `EXPLAIN ANALYZE`) on: a lookup by primary key, a lookup on an unindexed column, a range query, and a `LIKE '%foo%'`.
**Done when:** you can predict *before running* which produce a scan and which a seek — and can explain why leading-wildcard `LIKE` cannot use a B-tree.

**3. Kill your own index, four ways.**
Get the optimiser to ignore an index you created, by: wrapping the column in a function, comparing against a different type, using a leading wildcard, and selecting most of the table.
**Done when:** you have four plans showing a scan, and can state the general rule that covers all four. **The fourth is not a bug** → [[databases/07-join-algorithms-and-the-optimiser/index|note 07]].

**4. Composite index column order.**
Create `INDEX(a, b)`. Query on `a` alone, on `b` alone, and on both.
**Done when:** you can state which of the three uses the index and why — **the leftmost-prefix rule**, derived from your own plans rather than memorised.

**5. Covering index.**
Find a query where adding a column to the index removes a table lookup entirely. Compare plans.
**Done when:** the plan says *covering* / *index only*, and you can explain what I/O disappeared → [[databases/03-storage-and-page-layout|note 03]].

---

## Part B — Queries and joins (notes 06–07)
<!-- bite: eb7ade19-a4d6-4c63-aa03-2812d5f942b2 -->

**6. Watch the optimiser change its mind.**
Take a join between a large and a small table. Run `EXPLAIN`. Now `ANALYZE` (update statistics) and run it again. Then delete 90% of one table, re-analyze, and look again.
**Done when:** the join *algorithm* changed, and you can name the statistic that drove it → [[databases/07-join-algorithms-and-the-optimiser/index|note 07]].

**7. Reproduce N+1.**
Write application code that fetches 100 orders then loops fetching each customer. Count queries. Rewrite as a single join.
**Done when:** you have 101 vs 1, and the timing difference. **This is the most common performance bug in application code** → [[backend/frameworks/django/02-the-core-backend/002-django|Django]].

**8. Make the planner wrong.**
Construct a query where the estimated row count differs from actual by 100× or more (`EXPLAIN ANALYZE` shows both). Correlated columns are the easy route.
**Done when:** you can point at the estimate-vs-actual gap and say what assumption the planner made. **Bad estimates, not bad algorithms, cause most slow plans.**

---

## Part C — Transactions and concurrency (notes 08–09)
<!-- bite: 56514121-84a1-46d4-a16a-a046f200796a -->

**9. Observe a dirty read — or fail to.**
Two connections. Set isolation to `READ UNCOMMITTED` and try to see uncommitted data.
**Done when:** you either observed it, or discovered your database **doesn't implement that level** and can say what it does instead. *(Postgres silently gives you READ COMMITTED — knowing that is the exercise.)*

**10. Cause a non-repeatable read and a phantom.** *(Postgres)*
In `READ COMMITTED`, read a row twice in one transaction with another transaction committing between. Then repeat at `REPEATABLE READ`.
**Done when:** you have produced the anomaly at one level and shown it prevented at the other → [[databases/08-transactions-and-acid/index|note 08]].

**11. Deadlock on purpose.** *(Postgres)*
Two transactions updating two rows in opposite order.
**Done when:** the database detects it and kills one, and you have the error message. Then fix it by **ordering the writes consistently** — the standard remedy.

**12. Watch MVCC leave rubbish.** *(Postgres)*
Update a row 10,000 times in a loop. Check table size before and after with `pg_relation_size`. Then `VACUUM` and check again.
**Done when:** the table grew despite the row count being constant, and you can explain why an `UPDATE` is really an insert → [[databases/09-mvcc-and-concurrency-control/index|note 09]].

---

## Part D — Durability (note 10)
<!-- bite: 31597975-98fa-4835-9428-b8feca465db6 -->

**13. Prove the WAL is doing something.**
Insert 10,000 rows: (a) one transaction per row, (b) all in one transaction, (c) with `synchronous_commit = off` (Postgres) or `PRAGMA synchronous = OFF` (SQLite).
**Done when:** you have three timings that differ by orders of magnitude, and **can state exactly what durability you gave up in (c)** → [[databases/10-durability-and-recovery|note 10]].

**14. Kill it mid-write.**
Start a long transaction, then `kill -9` the database process. Restart it.
**Done when:** the database recovers to a consistent state with your uncommitted work gone, and you have found the recovery message in the log. **This is ACID's D and A, demonstrated rather than believed.**

## Check your understanding
<!-- bite: ec1c005c-a019-43b4-91b3-7f08935ddedd -->

A short warm-up before the exercises. Try each one before you open the answer.

1. <!-- q: mcq id="85412ba3" -->
   An index exists on `email`. Which `WHERE` clause can't use it as a B-tree search?

   - [ ] `WHERE email = 'ada@example.com'`
   - [ ] `WHERE email LIKE 'ada%'`
   - [x] `WHERE email LIKE '%@example.com'`
   - [ ] `WHERE email > 'm'`

   <details><summary>Answer</summary>

   The leading wildcard. A B-tree is sorted from the first character, so it can find everything starting with `ada`, but "ends with @example.com" can be anywhere in the order.

   </details>

2. <!-- q: mcq id="8f227078" -->
   An index exists on `(a, b)`. Which query can use it to narrow the search?

   - [x] `WHERE a = 5`
   - [ ] `WHERE b = 5`
   - [ ] Both equally
   - [ ] Neither

   <details><summary>Answer</summary>

   `WHERE a = 5`. This is the leftmost-prefix rule: the index is sorted by `a` first, then by `b` within each `a`, so `b` alone isn't in any useful order.

   </details>

3. <!-- q: open id="0ce9b92c" -->
   Why do these exercises insist on a table of at least 500,000 rows?

   <details><summary>Answer</summary>

   On 1,000 rows every query is fast whatever the plan, so indexes, joins and bad estimates make no visible difference. The effects only show at a realistic size. That is the first lesson: you can't judge a plan from a tiny table.

   </details>

**Next:** [[databases/14-practice-exercises-solutions|Solutions]], once you've tried each exercise yourself. After that, pick one engine to learn in depth from [[databases/engines/index|database engines]].

## Related
<!-- bite: 4c81bd1a-52d6-43fa-a6b2-d9cd48976f83 -->
- [[databases/14-practice-exercises-solutions|Solutions]] — with measured results
- [[databases/index|the course]] · [[databases/sql-reference|SQL reference]]

## About this lesson
<!-- bite: 5a8facf9-0cfb-4843-ad5a-7477d2febc46 -->

**Level:** Intermediate. **Covers:** Fourteen exercises against a real database. **The internals in this course are all observable from the outside — if you know what to ask.**

*Source: [reference] — results in note 14 measured Aug 2026.*
