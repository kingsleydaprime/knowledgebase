---
id: d242cce7-2733-41fe-8fd6-4b15f8240b73
---

# Practice Exercises

**These practice exercises are experiments that test the course's claims about indexes, plans, transactions and recovery on a real database, with your own measurements.**

## Before you start
<!-- bite: 0ec9776b-a169-4d93-93dc-c3edaa272c2c -->

You can already build and query tables in SQL → [[databases/03-your-first-sql-1|Your First SQL Queries]], explain pages, B-trees, query plans, joins, transactions and durability from [[databases/09-storage-and-page-layout-1|note 03]] through [[databases/29-durability-and-recovery-1|note 10]], and read an `EXPLAIN` plan well enough to say whether it scanned or sought.

After these exercises you will be able to:

1. predict a plan before running it, then quote the plan wording that proves the prediction right or wrong;
2. produce an anomaly, a deadlock and a bad estimate on purpose, and name the mechanism that prevents each;
3. measure what durability costs, and kill a database mid-write safely on disposable data.

**Study route:** one part at a time. Write your prediction down first, run the exercise on a throwaway database, and only then check the solutions page (note 14, linked at the end of this lesson). Postgres exercises need a local server; the Docker command in the next section starts one.

## What these practice exercises are
<!-- bite: 2fe69c3e-81f1-4d1a-ba70-7c7786ca1f31 -->

You have read how indexes, plans, transactions and recovery work — so how do you prove each claim on a real database, with your own measurements?

**Setup:** `sqlite3` (in Python's standard library — nothing to install) does most of this. A few exercises need **PostgreSQL**, and are marked; Docker is the fastest route:
```bash
docker run --rm -e POSTGRES_PASSWORD=x -p 5432:5432 postgres:16
```

## Building a table worth measuring
<!-- bite: 7d2b657d-8237-4e64-804e-8f0828b43e3e -->

**Build a table worth measuring** — 500,000 rows minimum. **On 1,000 rows every query is fast and every exercise here is invisible**, which is itself the first lesson.

Solutions with measured results in [[databases/39-practice-exercises-solutions|note 14]].

![Fourteen practice exercises in four parts: storage and indexes as exercises 1 to 5, queries and joins as 6 to 8, transactions as 9 to 12, and durability as 13 to 14.](images/db2-13-exercise-map.svg)

## Think of it like this
<!-- bite: 98eceb16-3f9a-4494-b0ea-187aa56c777d -->

Think of a flight simulator. Each exercise puts you in the seat for a situation that is expensive or embarrassing to meet first in real life — a plan that scans a million rows, two transactions overwriting each other, a server killed mid-write — while the database underneath is disposable and nobody's data is at stake.

**Where the analogy stops working.** A simulator behaves the same every run. A real database's timings depend on your machine, your cache and your data, so the plan wording is the evidence to quote, and the worked answers in note 14 are measurements from one machine, labelled as such.

## Terms used in these exercises
<!-- bite: d7c5816c-cf5b-4f27-ba77-397abf3729d8 -->

1. **Scan**: This is reading every page or row of a table in order, because nothing narrower was found. A sequential scan is the usual wording in a plan.
2. **Seek**: This is descending an index to the first matching entry, then walking entries in order. Plans call the same move an index scan.
3. **Plan**: This is the database's explanation of how it will run a query, shown by `EXPLAIN`. The wording, not the clock, is the reliable evidence.
4. **Estimate**: This is the planner's guessed row count for a step, shown beside the actual count when a plan is analysed.
5. **Snapshot**: This is the consistent picture of committed data a statement or transaction reads from, as in [[databases/23-transactions-and-acid-1/index|Transactions and ACID]].
6. **Write-ahead log**: This is also called the **WAL**. It is the log every change is written to before the data pages, so changes survive a crash.


## Worked pattern 1: why the table must be big
<!-- bite: 18784b73-15b5-4c13-af3e-02f9de63fe40 -->

**Formula.** Rows inspected with no index $= \text{lookups} \times \text{rows scanned per lookup}$.

**Knowns:** a miniature count, not a measured result: 200 lookups by email, first against a 1,000-row table and then against a 500,000-row table. The numbered exercise 1 measures both on a real database; its answers live in note 14.

**Want:** rows inspected at each size $= ?$

## Worked pattern 1 continued: why the table must be big
<!-- bite: 6d20e3ff-1562-4b8b-a175-f77133112f9d -->

**Put in the values:** $200 \times 1000 = \mathbf{200000}$ inspections on the small table, against $200 \times 500000 = \mathbf{100000000}$ on the large one — 500 times as many. On the small table every plan finishes before you can see the difference; at the large size the scan and the seek are orders of magnitude apart, which is why the exercises insist on 500,000 rows.

![Rows inspected by 200 lookups with no index: a 1,000-row table inspects 200,000 rows, while a 500,000-row table inspects 100,000,000 rows.](images/db2-13-scale-inspections.svg)


## Worked pattern 2: predicting a seek or a scan
<!-- bite: bde2d1cf-3cbb-484c-9964-1f9b47758261 -->

**Formula.** A B-tree is ordered by the start of the key. A condition on a prefix can seek to that section; a condition on a suffix alone must scan and filter.

**Knowns:** a miniature sorted list of 8 emails: ada at shop.test, bola at shop.test, chi at shop.test, dara at other.test, efe at shop.test, femi at other.test, goke at shop.test and halima at other.test. Exercise 2 asks for the same prediction on a real database.

**Want:** how each query is answered, and how many rows match $= ?$

## Worked pattern 2 continued: predicting a seek or a scan
<!-- bite: 7beee2ed-3446-402d-9039-946a29455c9c -->

**Put in the values:** a prefix query for addresses starting with a seeks straight to the a section and matches $\mathbf{1}$ row (ada at shop.test). A suffix query for addresses ending at shop.test matches $\mathbf{5}$ of the 8 rows, but the list is sorted by the start of the string, so there is no section to seek to: the database scans all 8 and filters. Predict the wording first — seek for the prefix, scan for the suffix — then let `EXPLAIN` judge you.

![A miniature list of 8 sorted emails: a prefix query starting with a seeks to 1 matching row, while a suffix query for addresses ending at shop.test must scan all 8 rows to find its 5 matches.](images/db2-13-prefix-prediction.svg)


## Worked pattern 3: predicting a second read
<!-- bite: 607f5ac6-0f58-402b-bb65-f3410855841a -->

**Formula.** Read Committed takes a fresh snapshot per statement; Repeatable Read takes one snapshot per transaction. Ask what changed between the two reads, and which snapshot each level is holding.

**Knowns:** a miniature schedule: a transaction reads a balance of 90, another transaction commits a balance of 60, then the first transaction reads again — once at each level. Exercise 10 runs the measured version on PostgreSQL.

**Want:** the second read at each level $= ?$

## Worked pattern 3 continued: predicting a second read
<!-- bite: 24f4e441-4e5c-4a5d-b626-e46c73e5e5d1 -->

**Put in the values:** at Read Committed the second statement takes a new snapshot, so it reads $\mathbf{60}$. At Repeatable Read the transaction keeps its starting snapshot, so it still reads $\mathbf{90}$. Writing that prediction down before you run exercise 10 is the whole skill: the level name tells you which snapshot rule to apply.

![One commit between two reads in a miniature schedule: the first read is 90, another transaction commits a balance of 60, then Read Committed reads 60 while Repeatable Read still reads 90.](images/db2-13-snapshot-pattern.svg)

## Part A — Storage and indexes (notes 03–05)
<!-- bite: 5ed71d2e-c4dc-450f-9c62-665daf928296 -->

**1. Earn the index.**
Load 500k users with an `email` column. Time 200 lookups by email with no index. Add `CREATE INDEX`. Time the same 200.
**Done when:** you have both timings and the ratio, and **`EXPLAIN QUERY PLAN` changed its wording** in a way you can quote → [[databases/12-b-trees-and-indexes-1/index|note 04]].

**2. Read the plan, not the clock.**
Run `EXPLAIN` (Postgres: `EXPLAIN ANALYZE`) on: a lookup by primary key, a lookup on an unindexed column, a range query, and a `LIKE '%foo%'`.
**Done when:** you can predict *before running* which produce a scan and which a seek — and can explain why leading-wildcard `LIKE` cannot use a B-tree.


## Part A continued: exercises 3 to 5
<!-- bite: e86eef93-41e0-4172-93b5-b189e85cd83d -->

**3. Kill your own index, four ways.**
Get the optimiser to ignore an index you created, by: wrapping the column in a function, comparing against a different type, using a leading wildcard, and selecting most of the table.
**Done when:** you have four plans showing a scan, and can state the general rule that covers all four. **The fourth is not a bug** → [[databases/20-join-algorithms-and-the-optimiser-1/index|note 07]].

**4. Composite index column order.**
Create `INDEX(a, b)`. Query on `a` alone, on `b` alone, and on both.
**Done when:** you can state which of the three uses the index and why — **the leftmost-prefix rule**, derived from your own plans rather than memorised.

**5. Covering index.**
Find a query where adding a column to the index removes a table lookup entirely. Compare plans.
**Done when:** the plan says *covering* / *index only*, and you can explain what I/O disappeared → [[databases/09-storage-and-page-layout-1|note 03]].

---

## Part B — Queries and joins (notes 06–07)
<!-- bite: eb7ade19-a4d6-4c63-aa03-2812d5f942b2 -->

**6. Watch the optimiser change its mind.**
Take a join between a large and a small table. Run `EXPLAIN`. Now `ANALYZE` (update statistics) and run it again. Then delete 90% of one table, re-analyze, and look again.
**Done when:** the join *algorithm* changed, and you can name the statistic that drove it → [[databases/20-join-algorithms-and-the-optimiser-1/index|note 07]].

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
**Done when:** you have produced the anomaly at one level and shown it prevented at the other → [[databases/23-transactions-and-acid-1/index|note 08]].


## Part C continued: exercises 11 to 12
<!-- bite: 7749a70d-f2d2-4b89-91ac-2758f7b22ede -->

**11. Deadlock on purpose.** *(Postgres)*
Two transactions updating two rows in opposite order.
**Done when:** the database detects it and kills one, and you have the error message. Then fix it by **ordering the writes consistently** — the standard remedy.

**12. Watch MVCC leave rubbish.** *(Postgres)*
Update a row 10,000 times in a loop. Check table size before and after with `pg_relation_size`. Then `VACUUM` and check again.
**Done when:** the table grew despite the row count being constant, and you can explain why an `UPDATE` is really an insert → [[databases/26-mvcc-and-concurrency-control-1/index|note 09]].

---

## Part D — Durability (note 10)
<!-- bite: 31597975-98fa-4835-9428-b8feca465db6 -->

**13. Prove the WAL is doing something.**
Insert 10,000 rows: (a) one transaction per row, (b) all in one transaction, (c) with `synchronous_commit = off` (Postgres) or `PRAGMA synchronous = OFF` (SQLite).
**Done when:** you have three timings that differ by orders of magnitude, and **can state exactly what durability you gave up in (c)** → [[databases/29-durability-and-recovery-1|note 10]].

**14. Kill it mid-write.**
Start a long transaction, then `kill -9` the database process. Restart it.
**Done when:** the database recovers to a consistent state with your uncommitted work gone, and you have found the recovery message in the log. **This is ACID's D and A, demonstrated rather than believed.**

## Common pitfalls
<!-- bite: 790be536-bdb3-4b8f-a486-b594627afeaa -->

1. **Measuring on a tiny table.** On 1,000 rows every query is fast whatever the plan, so nothing is visible; the exercises need 500,000 rows minimum.
2. **Trusting one timing.** A warm cache can make a bad plan look fine. Quote the plan wording, and use timings as supporting evidence.
3. **Reading the solutions first.** Each "Done when" is a prediction test; check note 14 only after your own plan or trace is written down.
4. **Running `EXPLAIN ANALYZE` on a write barehanded.** Analysing executes the statement, deletes included. Wrap writes in a transaction and roll back.
5. **Assuming isolation names travel between databases.** PostgreSQL silently runs Read Uncommitted as Read Committed; exercise 9 exists to catch exactly that assumption.
6. **Killing a real server.** Exercise 14 kills the process on purpose. Run it only against the throwaway database from the setup, never a database you care about.

## Limits: measurements are labelled, not universal
<!-- bite: 9d26c932-0fb4-4e58-89c7-d1a4109ab4bd -->

- **Timings depend on the machine.** Note 14's figures were measured on one laptop-class machine in August 2026, on SQLite in memory and PostgreSQL 16; yours will differ, and the plans are the transferable part.
- **Engine behaviour differs.** Dirty reads cannot be produced in PostgreSQL at all, and plan algorithms differ between SQLite and PostgreSQL; each exercise says which engine it needs.
- **These are patterns, not the answers.** The worked patterns above use miniature counts so the method is visible; the measured answers to all fourteen exercises stay in note 14.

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


4. <!-- q: mcq id="13a81fdb" -->
   You added an index and one timing got faster, but the cache was warm. What is the more reliable evidence that the index is being used?

   - [ ] The single faster timing
   - [x] The plan wording changed to a search using the index
   - [ ] The table felt smaller
   - [ ] The query returned fewer rows

   <details><summary>Answer</summary>

   The plan wording. A warm cache can make even a scan look acceptable for one run; exercise 1's "Done when" asks for the `EXPLAIN QUERY PLAN` wording you can quote, with the timings beside it.

   </details>

5. <!-- q: mcq id="03529c28" -->
   You want to see the plan for a `DELETE`, using `EXPLAIN ANALYZE`. How do you run it safely?

   - [ ] Run it barehanded; `EXPLAIN` never executes anything
   - [x] Wrap it in a transaction and roll back afterwards
   - [ ] Run it on the production database at night
   - [ ] Add `LIMIT 1` to the delete

   <details><summary>Answer</summary>

   Wrap it in a transaction and roll back. `EXPLAIN ANALYZE` actually runs the statement, so a bare `DELETE` really deletes; the rollback undoes it.

   </details>

6. <!-- q: open id="d838e45d" -->
   Every exercise's "Done when" asks for a prediction before running, where it can. Why is the prediction worth writing down?

   <details><summary>Answer</summary>

   Because a plan you merely look at teaches you to recognise wording, while a prediction exposes your model: when the run disagrees, the gap between the two is exactly what you misunderstood — a leftmost-prefix gap, a snapshot rule, a stale statistic. Note 14's answers are for comparing against your prediction, not for copying before it.

   </details>

## Check your understanding: worked problems
<!-- bite: 37d9a7af-2275-4170-ada9-3b6b755960ff -->

Miniature counts again, fresh numbers. The measured versions are the numbered exercises, answered in note 14.

1. <!-- q: exact id="53e62933" answer="1000000" accept="1,000,000" -->
   With no index, 50 lookups each scan a 20,000-row table. How many rows are inspected in total?

   <details><summary>Answer</summary>

   1,000,000. $50 \times 20000 = \mathbf{1000000}$ inspections — worked pattern 1's multiplication at a smaller size.

   </details>

2. <!-- q: exact id="3be53f32" answer="1" -->
   A sorted miniature list holds 6 emails: ada, bola and dara ending at x.test, and chi, efe and femi ending at y.test, sorted by the full address. A prefix query for addresses starting with a runs against a B-tree on the address. How many rows match?

   <details><summary>Answer</summary>

   1. Only ada starts with a, and the B-tree seeks to that section to find it. The suffix query for addresses ending at x.test would match 4 of the 6, but by scanning, because the ordering is by the start of the string — worked pattern 2.

   </details>

3. <!-- q: exact id="6348f30d" answer="40" -->
   A transaction at Read Committed reads a balance of 75. Another transaction commits a balance of 40. The first transaction reads again at Read Committed. What does it see?

   <details><summary>Answer</summary>

   40. A fresh snapshot per statement picks up the commit, so the second read is $\mathbf{40}$; at Repeatable Read it would still be 75 — worked pattern 3 with fresh amounts.

   </details>

## Before moving on
<!-- bite: b3e52a6f-5167-444c-95dd-6af1034e61df -->
**Next:** [[databases/39-practice-exercises-solutions|Solutions]], once you've tried each exercise yourself. After that, pick one engine to learn in depth from [[databases/engines/index|database engines]].

## Related
<!-- bite: 4c81bd1a-52d6-43fa-a6b2-d9cd48976f83 -->
- Previous: [[databases/37-operating-a-database-3|37 — Operating a Database 3: Security and Choosing a Database]] — running a database safely before putting its claims to the test.
- [[databases/39-practice-exercises-solutions|Solutions]] — with measured results
- [[databases/index|the course]] · [[databases/sql-reference|SQL reference]]

## About this lesson
<!-- bite: 5a8facf9-0cfb-4843-ad5a-7477d2febc46 -->

**Level:** Intermediate. **Covers:** Fourteen exercises against a real database. **The internals in this course are all observable from the outside — if you know what to ask.**

*Source: [reference] — results in note 14 measured Aug 2026.*
