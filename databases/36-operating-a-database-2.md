---
id: f253707e-074e-4826-843b-cc65b4717409
---

# Operating a Database 2: ORMs, N+1 and Monitoring

**An ORM is a library that maps database rows to objects in your code; the N+1 problem is sending one query for a list and then one more for every item in it.**

## Before you start
<!-- bite: a77b26d0-0d2f-4f51-833f-0e98e5bf2400 -->

You should have read [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]], which covered changing a live database safely: cheap and costly schema changes, expand–contract, and batched backfills. This lesson carries straight on from it.

## What ORMs and the N+1 problem are
<!-- bite: ea303212-f7d4-4b19-8611-c988d05210a4 -->

Operating a Database 1 changed a live database safely. What does your application's own code do to the database, and how do you watch it?

## ORMs and N+1
<!-- bite: bb2bdb6a-9b30-4838-869e-c26c681e2021 -->

**The most common application-level database problem, by a wide margin.**

```python
for order in Order.objects.all():        # 1 query
    print(order.customer.name)           # N queries — one per order
```

**101 round trips instead of 1.** Each individually fast; the total is dominated by network latency.

## Eager loading: the fix, per ORM
<!-- bite: 08e21845-85bd-4e67-af54-0b61cdbc3824 -->

The loop above is the disease; the table below is the standard cure in four frameworks. Two queries (or one join) replace the fifty-one.

**The fix is eager loading:**

| ORM | Fix |
|---|---|
| Django | `select_related()` (join) / `prefetch_related()` (second query) |
| SQLAlchemy | `joinedload()` / `selectinload()` |
| Rails | `includes()` |
| Hibernate | `JOIN FETCH`, `@BatchSize` |

## When two queries beat one join
<!-- bite: f9fb0b57-85f1-4681-99d9-7d9698c2cbe0 -->

Eager loading has its own trap: joining several one-to-many relations multiplies rows into a Cartesian explosion. A second `IN` query is often the faster shape despite being "more queries".

> **Two joins is usually better than two queries; ten joins is usually worse than two queries.** A join multiplying rows across several one-to-many relationships produces a Cartesian explosion — the same customer row repeated hundreds of times. **`prefetch_related`/`selectinload` issue a second query with `WHERE id IN (...)` instead**, which is often faster despite being "more queries".

**Detect N+1 automatically** — `django-debug-toolbar`, `bullet` (Rails), or a query-count assertion in tests. **A test that fails when a page issues more than N queries catches the regression before production**, and it's cheap to add.

## Other ORM problems worth a look
<!-- bite: be59848b-82ea-4277-aad1-76c7114a9477 -->

Beyond N+1: star-selects pulling columns you do not need, hidden per-request transactions blocking vacuum, generated SQL nobody has read, and migrations the ORM generates without the safe options.

**Other ORM problems:**

**`SELECT *` by default** — pulling TOASTed columns you don't need. Use `.only()`/`.defer()`.

**Hidden transactions.** Many ORMs wrap requests in a transaction. **Long request = long transaction = blocked vacuum.** → [[databases/26-mvcc-and-concurrency-control-1/index|MVCC]]

**Generated SQL you've never read.** `EXPLAIN` what your ORM actually emits — it's frequently not what you pictured.

**Migrations that lock.** ORM-generated migrations rarely use `CONCURRENTLY` or `NOT VALID`. **Review them.**

## The honest position on ORMs
<!-- bite: 2841233d-5431-4ba3-9eb5-0ff7bccbcc39 -->

ORMs are genuinely good at the common 90 percent and genuinely bad at complex queries. Use the ORM for the routine and drop to raw SQL for the rest, rather than fighting it into a window function.

> **The honest position on ORMs:** they're genuinely good for CRUD, mapping, and migrations, and genuinely bad at complex queries. **Use the ORM for the 90% and drop to raw SQL for the rest** — most ORMs support this well, and fighting the ORM to express a window function is wasted effort.

## Worked example 3: one page, fifty-one queries, fifty-two milliseconds
<!-- bite: 89cb79ed-7550-4243-ab14-0ac1bfc5538d -->

**Formula.** N+1 queries $= 1 + N$ for a page of $N$ rows each chasing one related row; total time $= $ list query $+ N \times$ per-lookup cost.

**Knowns:** a page lists 50 orders, then reads each order's customer in the loop. The orders query takes 2 ms; each customer lookup costs 1.0 ms once its round trip is counted. Eager loading fetches orders and customers in 2 queries taking 5 ms in total.

**Want:** query count and time, N+1 against eager $= ?$

## Worked example 3 continued: one page, fifty-one queries, fifty-two milliseconds
<!-- bite: 0bc62b50-2296-4ca4-8568-d5ee1cc27df2 -->

**Put in the values:** N+1 makes $1 + 50 = \mathbf{51}$ **queries** costing $2 + 50 \times 1.0 = \mathbf{52}$ **ms** — every lookup individually fast, the total dominated by fifty round trips. Eager loading makes **2 queries** in **5 ms**. Nothing about the page changed; only the shape of asking did, which is why this is the commonest application-level database problem there is.

![A bar chart comparing time spent on queries for one page of 50 orders: the N+1 shape makes 51 queries taking 52 ms, while eager loading makes 2 queries taking 5 ms.](images/db-12-nplus1.svg)

## Monitoring
<!-- bite: 31ffef14-5f82-40d9-bdb2-5b3588b93f41 -->

**What to watch, roughly in order of usefulness:**

**Slow queries.** `pg_stat_statements` is the single most valuable extension — total time, mean time and call count per normalised query. **Sort by total time, not mean**: a 5ms query called a million times costs more than a 2-second query called twice, and it's the one people miss.

## Connections: watching the idle ones
<!-- bite: e08d9764-c947-44fc-b417-87f524903c25 -->

Active and idle counts matter, but idle-in-transaction is the leading indicator: it predicts blocked vacuum and lock pileups before either shows up as slowness.

**Connections** — active, idle, and **idle in transaction**. That last one is the leading indicator of blocked vacuum and lock pileups.

**Cache hit ratio** — below ~99% on OLTP means your working set doesn't fit.

**Replication lag** — in bytes and seconds.

**Locks and waits** — `pg_locks`, and blocked-query detection.

## Bloat, transaction age and disk
<!-- bite: a97cee6a-69ec-445d-9483-0293a3db1278 -->

Dead tuples, the transaction-ID age alarm, WAL disk space and checkpoint frequency — the slow-burn signals that become outages if nobody is watching them.

**Bloat and dead tuples** — `pg_stat_user_tables`, and `last_autovacuum` timestamps.

**Transaction ID age** — `age(datfrozenxid)`. **The wraparound alarm.** → [[databases/26-mvcc-and-concurrency-control-1/index|VACUUM]]

**Disk space** — including WAL. **A full WAL disk stops the database**, and abandoned replication slots are the usual cause.

**Checkpoint frequency** — `log_checkpoints = on`. Frequent checkpoints mean `max_wal_size` is too small.

**Set `log_min_duration_statement`** to log anything slow, and `auto_explain` to capture plans for them. → [[devops/07-observability/index|Observability]]

## Worked example 4: ranking queries by total time
<!-- bite: d9d7f489-68f5-44e5-a2c4-b4336cb673be -->

**Formula.** Total time per day $= \text{mean time} \times \text{calls per day}$.

**Knowns:** from `pg_stat_statements`, three query shapes: A averages 500 ms over 200 calls a day; B averages 3 ms over 100,000 calls; C averages 50 ms over 10,000 calls.

**Want:** seconds per day for each, and the ranking $= ?$

## Worked example 4 continued: ranking queries by total time
<!-- bite: 553bfe86-6889-48e1-97a0-45d6b5170e2f -->

**Put in the values:** A costs $500 \times 200 / 1000 = \mathbf{100}$ **s/day**. B costs $3 \times 100{,}000 / 1000 = \mathbf{300}$ **s/day**. C costs $50 \times 10{,}000 / 1000 = \mathbf{500}$ **s/day**. Ranked by total time: **C, then B, then A** — the reverse of the ranking by mean, where B looks innocent at 3 ms. Sort by total time, or the fast-and-constant query is the one you miss.

![A bar chart of seconds per day by query shape: A at 500 ms times 200 calls costs 100 seconds, B at 3 ms times 100,000 calls costs 300 seconds, and C at 50 ms times 10,000 calls costs 500 seconds.](images/db-12-total-time.svg)

## Check your understanding
<!-- bite: 771fce10-4d9e-4cae-ba1c-7b2610330c14 -->

Try each one before you open the answer.

1. <!-- q: exact id="d037cc77" answer="51" -->
   A page lists 50 orders, then reads `order.customer.name` for each one in a loop, and each read runs its own query. How many queries does the page make?

   <details><summary>Answer</summary>

   51: one for the orders and one per order for its customer. That is N+1. Eager loading (`select_related`, `joinedload`, `includes`) brings it down to 1 or 2.

   </details>

2. <!-- q: mcq id="91f4a26b" -->
   `pg_stat_statements` shows query A: mean 2 seconds, called 10 times a day. Query B: mean 4 ms, called 2 million times a day. Which costs more total time?

   - [ ] A
   - [x] B
   - [ ] They're the same
   - [ ] You can't tell from this

   <details><summary>Answer</summary>

   B. A totals 20 seconds a day; B totals 8,000 seconds, more than two hours. Sort by total time, not mean, or you'll miss the fast query that runs constantly.

   </details>

## Check your understanding: worked problems
<!-- bite: 9e811737-8d00-4686-8ba7-61e14011aebb -->

Work each one on paper first, then open the answer. Fresh numbers, same formulas.

1. <!-- q: exact id="990c212f" answer="201" -->
   A page lists 200 orders, then reads `order.customer.name` for each in a loop, each read its own query. How many queries does the page make?

   <details><summary>Answer</summary>

   201: one for the orders and one per order for its customer — worked example 3's $1 + N$ with $N = 200$. Eager loading brings it to 1 or 2.

   </details>

2. <!-- q: exact id="33570ac6" answer="500" -->
   `pg_stat_statements` shows a query averaging 10 ms, called 50,000 times a day. What is its total time per day, in seconds?

   <details><summary>Answer</summary>

   500 seconds. $10 \times 50{,}000 / 1000 = \mathbf{500}$ s/day — worked example 4's ranking arithmetic for one shape.

   </details>

## Before moving on
<!-- bite: 43c08ee2-009d-4c85-bf88-014b8c8a8e51 -->

You can count an N+1 page and rank queries by total time. **Next:** [[databases/37-operating-a-database-3|37 — Operating a Database 3: Security and Choosing a Database]], which covers securing a database and choosing one.

## Related
<!-- bite: aa2454b5-7e99-42f9-b846-c26751693d67 -->

- Previous: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]] — changing a live database safely: cheap and costly schema changes, expand–contract, and batched backfills.

- [[databases/32-replication-and-scaling-1|Replication and Scaling]] — when one machine isn't enough
- [[databases/interview/01-sql-modelling-and-internals|Databases interview]] — what gets asked about all this
- [[devops/07-observability/index|Observability]] — the monitoring layer
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: 01582b5b-808b-45da-a7f5-d33f39dfe8a2 -->

**Level:** Intermediate → Advanced. **Covers:** The N+1 problem and other ORM traps, and monitoring connections, bloat and slow queries.
