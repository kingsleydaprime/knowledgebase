---
id: ac2d0a52-b8f6-4262-b919-f981e956f773
kind: interview-bank
---

# Database Interview Questions: SQL, Modelling and Internals

**Running a database, not just querying one, means knowing how indexes, isolation and schema changes work underneath the SQL.**

These questions check whether you have only queried a database or have also run one. Interviewers ask how an index works, what isolation really protects you from, and how you'd change a huge table without an outage, and they listen for the mechanism underneath your answer.

## Indexes and slow queries

### How an index works, and when it doesn't help
<!-- q: interview id="bedc0c6b" level="intermediate" hot="2" -->

How does an index actually work, and when does it *not* help?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Most indexes are B+trees: sorted and balanced, with every value in the leaves and the leaves linked together, which is what makes range scans cheap.
- A lookup reads about log n pages instead of the whole table; even hundreds of millions of rows need only 3 or 4 levels, and the top levels stay in memory.
- A column with few distinct values (a boolean, say) rarely gains from an index: if half the rows match, scanning the table beats one index lookup plus one random fetch per row.
- An index on `(a, b)` helps queries on `a` or on `a` and `b`, but not on `b` alone, the way a phone book sorted by surname can't find everyone called Kingsley.
- A function on the column, like `WHERE UPPER(email) = ?`, can't use a plain index on `email`; it needs an expression index.
- Every index slows inserts, updates and deletes, because each one must be kept up to date, so indexes trade write speed for read speed.

**Follow-up:** What is a covering index, and why can it beat adding another index?

**Detail worth adding:** A covering index holds every column the query needs, so the database answers from the index alone (an index-only scan) and never touches the table. That saves one random page read per row, which is often a bigger win than another index on a different column.

**Revise:** [[databases/12-b-trees-and-indexes-1/index|B-Trees and Indexes]].

</details>

### A slow query, step by step
<!-- q: interview id="7a4e9499" level="intermediate" hot="2" -->

A query is slow. Walk me through how you'd find out why.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Start with `EXPLAIN ANALYZE`, which shows the plan the database actually ran and the real timings, not just its guess.
- Look for a sequential scan on a big table where you expected an index, then ask why: wrong column order, a function on the column, a type mismatch, or the planner rightly choosing the scan.
- Compare estimated rows with actual rows; a big gap means stale statistics, so the planner chose from a wrong picture, and `ANALYZE` fixes it.
- Find the most expensive node: a nested loop over a big set, a sort that spilled to disk because `work_mem` is too small, or a filter applied too late.
- Check that it is the query at all: lock waits, an exhausted connection pool or a saturated disk all look like "slow query" from the app.

**Follow-up:** Name the three join methods and when each one is a good choice.

**Detail worth adding:** A nested loop is good when one side is tiny, a hash join suits two large unsorted sets as long as the hash table fits in memory, and a merge join suits two inputs that are already sorted on the join key. You don't pick the method yourself; you steer the planner with good statistics and useful indexes.

**Revise:** [[databases/17-the-query-pipeline-1|The Query Pipeline]], [[databases/20-join-algorithms-and-the-optimiser-1/index|Join Algorithms and the Optimiser]].

</details>

## Transactions

### ACID, and which letter is the interesting one
<!-- q: interview id="de4f56d4" level="intermediate" hot="2" -->

Explain ACID. Which property is the interesting one?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Atomicity: all of a transaction's changes happen, or none do.
- Consistency: the constraints you declared hold before and after; it's the odd one out, because it's about your schema's rules rather than something the engine does on its own.
- Isolation: transactions running at the same time don't corrupt each other.
- Durability: once a commit returns, the change survives a crash.
- Isolation is the interesting one, because it comes in degrees, and most databases don't use the strictest degree by default.

**Follow-up:** Where does durability actually come from?

**Detail worth adding:** The write-ahead log. The database writes what it is about to do to a sequential log and `fsync`s it before changing any data page, so after a crash it can replay or undo the log. Sequential log writes are much cheaper than random page writes, so the WAL is a speed trick as well as a safety one.

**Revise:** [[databases/23-transactions-and-acid-1/index|Transactions and ACID]], [[databases/29-durability-and-recovery-1|Durability and Recovery]].

</details>

### Isolation levels and their anomalies
<!-- q: interview id="880e5ffd" level="advanced" hot="2" -->

Walk me through the isolation levels and the anomalies each one still allows.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Read Uncommitted allows dirty reads: you see another transaction's changes before it commits.
- Read Committed stops dirty reads but allows non-repeatable reads (the same row read twice gives two values) and phantoms (the same range query gives different rows).
- Repeatable Read also stops non-repeatable reads; classically it still allows phantoms.
- Serializable stops all of them, at the cost of more waiting or more aborted transactions.
- Know the defaults: PostgreSQL and Oracle use Read Committed, MySQL's InnoDB uses Repeatable Read, so the same app code can behave differently on each.

**Follow-up:** PostgreSQL's Repeatable Read is really snapshot isolation. What can still go wrong under it?

**Detail worth adding:** Write skew. Two transactions each read overlapping data, each makes a decision that is valid on its own snapshot, and together they break a rule: two doctors each see the other still on call, and both go off call. Only `SERIALIZABLE` stops it. The mechanism underneath is MVCC: readers see a snapshot instead of waiting for writers, which is why old row versions pile up and `VACUUM` exists.

**Revise:** [[databases/23-transactions-and-acid-1/index|Transactions and ACID]], [[databases/26-mvcc-and-concurrency-control-1/index|MVCC and Concurrency Control]].

</details>

## Modelling

### Normalise or denormalise
<!-- q: interview id="be6040cd" level="intermediate" hot="1" -->

When do you normalise, and when do you denormalise?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Normalise by default: in third normal form each fact lives in exactly one place, so an update can't leave two copies disagreeing.
- Denormalise on purpose, for a read problem you have measured, not one you imagine.
- A denormalised copy is a cache, with every problem a cache has: it can go stale and drift from the truth.
- So you must know how the copy gets updated and have a way to spot when it has diverged.

**Follow-up:** Give a case where denormalising is clearly the right call.

**Detail worth adding:** A counter you would otherwise compute with `COUNT(*)` over millions of rows on every page load; a materialised view for an expensive report; or a customer's name copied onto an old invoice, where the value is *supposed* to stay as it was on the day of the sale.

**Revise:** [[backend/06-data-modelling/index|Data Modelling]], [[databases/database-design-reference|Database design reference]].

</details>

### SQL or NoSQL
<!-- q: interview id="d3831749" level="intermediate" hot="2" -->

SQL or NoSQL: how do you actually decide?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The honest default is relational, because you rarely know all your questions up front and SQL answers ones you didn't plan for.
- NoSQL stores usually make you model *for* your queries, which works while the queries stay the same and hurts when they change.
- Pick a document store for truly varied records read as one unit, key-value for known lookups at huge throughput, wide-column for heavy writes and time series, graph when following relationships *is* the query.
- "NoSQL scales and SQL doesn't" is out of date: partitioned PostgreSQL with replicas serves most apps, and distributed SQL (Spanner, CockroachDB, Vitess) scales without dropping joins or transactions.
- PostgreSQL often already is the NoSQL store you need: `JSONB` for documents, `pgvector` for embeddings, full-text search, so one well-run database is a real advantage.

**Follow-up:** Your team wants to add MongoDB next to PostgreSQL for one feature. What do you ask first?

**Detail worth adding:** What PostgreSQL can't do for that feature, measured, not assumed. A second datastore means a second thing to back up, monitor, upgrade and keep consistent with the first, and the data between them can disagree. If `JSONB` and an index cover the need, the cheapest database is the one you already run.

**Revise:** [[databases/00-what-a-database-is-1|What a Database Is]], [[databases/40-nosql-models-1|NoSQL Models]].

</details>

### UUID primary keys
<!-- q: interview id="3b5d58fc" level="intermediate" hot="1" -->

What are the trade-offs of using a UUID as the primary key?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A UUID can be made by any client with no coordination, doesn't reveal how many rows you have, and makes merging data from several sources safe.
- UUIDv4 is random, so new rows land at random places in the primary-key B-tree, causing page splits, fragmentation and a working set that no longer fits in memory.
- It is 16 bytes against 4 or 8 for an integer, and every secondary index carries a copy of the primary key.
- The modern answer is a time-ordered ID such as UUIDv7 or ULID: a time prefix plus randomness, so you keep coordination-free IDs and new rows still land at the end of the tree.

**Follow-up:** Why do random keys hurt inserts more as the table grows?

**Detail worth adding:** With an increasing key, every insert goes to the last leaf page, which stays in memory. With random keys, each insert can hit any leaf, so once the index is bigger than memory most inserts need a disk read first, and half-full pages from splits waste the space you do have.

**Revise:** [[databases/12-b-trees-and-indexes-1/index|B-Trees and Indexes]], [[languages/01-java/06-applied-systems/02-id-generation-and-idempotency|ID generation and idempotency]].

</details>

## Running it in production

### Connection pools and their size
<!-- q: interview id="15d3667a" level="intermediate" hot="2" -->

How does a connection pool work, and how do you size one?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Opening a database connection is expensive (TCP handshake, TLS, login, and in PostgreSQL a new server process), so a pool keeps connections open and lends them out.
- The main settings are the maximum size, the minimum idle, how long to wait for a connection, and each connection's maximum lifetime.
- Smaller is usually faster: a common starting point is about two connections per database core plus the number of disks.
- A pool of 300 against an 8-core database is slower than one of 20, because the queue moves from your app, where waiting is cheap, into the database, where every connection fights for CPU, memory and locks.
- Set the maximum lifetime below any firewall or load balancer idle timeout, so the pool retires connections before something in the middle silently drops them.

**Follow-up:** You move to serverless functions and the database runs out of connections. Why, and what fixes it?

**Detail worth adding:** Each function instance keeps its own pool, so 500 instances with 10 connections each ask for 5,000 connections. Put a proxy in front, such as PgBouncer or RDS Proxy, so many short-lived clients share a small, fixed set of real connections.

**Revise:** [[databases/35-operating-a-database-1|Operating a Database]], [[backend/01-foundations/09-runtime-and-concurrency-models-4/index|Runtime and Concurrency Models 4]].

</details>

### Replica lag and reading your own writes
<!-- q: interview id="2b78af7c" level="advanced" hot="1" -->

What happens when a read replica lags behind, and how do you make sure users see their own writes?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- With asynchronous replication a replica can be seconds behind the primary.
- The classic bug: a user posts a comment (written to the primary), the page reloads (read from a replica), the comment isn't there, and they post it again.
- Fix 1: send a user's reads to the primary for a short time after they write; simple, but gives up some read scaling.
- Fix 2: remember the write's log position and only read from a replica that has caught up to it; precise, but more machinery.
- Fix 3: sticky routing, so one session always reads from the same replica.

**Follow-up:** What is a monotonic read, and how can replicas break it?

**Detail worth adding:** A monotonic read means you never see time go backwards: once you've seen a value, you never see an older one. If one request hits a replica that's up to date and the next hits one that's further behind, a comment can appear and then vanish. Pinning a user to one replica gives monotonic reads.

**Revise:** [[databases/32-replication-and-scaling-1|Replication and Scaling]], [[architecture/04-distributed-systems/04-consistency-models|Consistency models]].

</details>

### Adding a NOT NULL column to a huge table
<!-- q: interview id="50f9ffb8" level="intermediate" hot="2" -->

How would you safely add a `NOT NULL` column to a 500-million-row table in production?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The naive `ALTER TABLE … ADD COLUMN … NOT NULL DEFAULT x` used to rewrite the whole table under an exclusive lock, which is an outage; PostgreSQL 11+ and recent MySQL do a constant default as a metadata change, so know your version.
- Step 1: add the column as nullable with no default, which is instant.
- Step 2: backfill in small batches with pauses, so you don't saturate the disk or hold one long transaction.
- Step 3: deploy code that writes the column for every new row.
- Step 4: add the constraint as `NOT VALID`, then `VALIDATE` it separately, which takes a weaker lock.

**Follow-up:** What general rule is this pattern following, and why?

**Detail worth adding:** Expand, migrate, contract: every schema change must work with the code that is running right now, because the deploy and the migration never happen at the same instant and you must be able to roll back. The same rule covers renaming a column, changing its type or splitting a table.

**Revise:** [[databases/35-operating-a-database-1|Operating a Database]], [[databases/migrations-reference|Migrations reference]].

</details>
