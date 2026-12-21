---
id: c982b815-8982-4f49-a99b-5c5ee44f1844
---

# Storage and Page Layout 3: The Buffer Pool and Column Storage

**The buffer pool is the part of memory where a database keeps the pages it is using; column storage keeps each column's values together instead of each row's.**

## Before you start
<!-- bite: c937be04-923c-40e2-8745-e8ec3c3d5324 -->

You should have read [[databases/10-storage-and-page-layout-2|10 — Storage and Page Layout 2: Lab: Building a Page]], which covered building a teaching page in Python, watching fragmentation happen, and writing `compact()` yourself. This lesson carries straight on from it.

## What the buffer pool and column storage are
<!-- bite: b1ccd416-5004-46ba-a0b5-0286ce7f74fd -->

Storage and Page Layout 2 built one page. A database has millions of them, so which pages stay in memory, and should a page hold rows or columns?

## The buffer pool
<!-- bite: 67db0ba9-613a-43c1-bcec-3bd286616fc6 -->

The page lab manipulates one in-memory page. A real database must decide which of many pages to keep in memory. Its **buffer pool** is a cache of database pages.

![The buffer pool decision for page 17: if the page is already in a memory frame it is used from cache, and if not, a frame is found and page 17 is loaded.](images/db2-03-buffer-pool.svg)

## Cache hits, misses, pinned and dirty pages
<!-- bite: 187a1189-5e7f-4817-8b0f-d71dd25a1f73 -->

A cache hit avoids fetching the page from the underlying file. A miss may be served from the operating system's cache rather than the physical device; “buffer miss” does not automatically mean “disk read”.

| Property | Meaning                                               | Consequence                                        |
| -------- | ----------------------------------------------------- | -------------------------------------------------- |
| Pinned   | An operation is currently using this frame            | It cannot be evicted while pinned                  |
| Dirty    | The page has changes not yet written to its data file | It needs a write before its frame can be reused    |
| Clean    | No outstanding changes relative to the data file      | An unpinned frame can be reused without writing it |

Pinning and dirtiness are separate properties: a page can be both pinned and dirty.

## Evicting pages and sizing the pool
<!-- bite: 4a06213d-f5dc-4f74-900e-22af6ae4cd22 -->

Eviction policies vary. PostgreSQL uses a clock-sweep-style policy with usage counts rather than maintaining a perfect least-recently-used ordering on every access. Large sequential scans can use a limited ring of buffers to reduce displacement of frequently reused pages.

A dirty page is also part of the crash-recovery story. In a write-ahead logging system, the relevant **WAL** (write-ahead log: recovery information about changes) must be made durable before the changed data page is written. The page itself is not the whole transaction. Continue with [[databases/29-durability-and-recovery-1|durability and recovery]] for the ordering rules.

## Sizing the pool from measurements
<!-- bite: 2c298336-ca91-48e2-9fb7-957ef6810df3 -->

For PostgreSQL on a dedicated server, roughly 25% of RAM is a common starting point for `shared_buffers`, not a universal optimum. PostgreSQL also relies on the OS cache. Dedicated InnoDB deployments often allocate a larger share to their buffer pool; whether data-file I/O bypasses the OS cache depends on configuration and platform, not just the engine name.

Leave room for connections, query workspaces, the OS, and other processes. Inspect cache statistics **alongside** query latency, physical reads, memory pressure, and workload shape. A high hit ratio can coexist with bad performance; a scan-heavy workload need not achieve an arbitrary 99% target.

## Row vs column storage
<!-- bite: 9759efb2-5af3-47a4-b8d6-197e3ac95caa -->

A slotted page explains how to fit records. There is a separate question: should neighbouring bytes belong to the same **row** or the same **column**?

```text
Rows:                         Columns:
(1, Alice, 30)                id:   [1, 2, 3]
(2, Bob,   25)                name: [Alice, Bob, Cara]
(3, Cara,  41)                age:  [30, 25, 41]
```

## Fetching one row or averaging a column
<!-- bite: a378ef42-4ee5-4413-8b7f-83457187e695 -->

- Fetch a whole customer by ID: a row-oriented layout keeps that customer's fields together. The lookup can still require index and table-page reads; “one row” does not mean “one I/O”.
- Average ages across millions of customers: a column-oriented layout can read the age values without also scanning every name and address.

This is why row storage often suits **OLTP** (many small operational reads/writes), while column storage often suits **OLAP** (large analytical scans). Indexes, compression, caching, and selectivity still matter; the labels alone do not determine the faster plan.

## How columns compress
<!-- bite: 4547d2a5-f998-4455-aeab-20b29381f1ca -->

Columns often compress well because adjacent values share a type and may repeat:

| Encoding    | Small example                                               | What it saves                    |
| ----------- | ----------------------------------------------------------- | -------------------------------- |
| Run-length  | `active, active, active` → `(active, 3)`                    | Repeated consecutive values      |
| Dictionary  | `London, Leeds, London` → codes `0, 1, 0` plus a dictionary | Repeated long values             |
| Delta       | `1000, 1002, 1003` → base `1000`, differences `2, 1`        | Small changes between neighbours |
| Bit-packing | Integers from 0 to 1000 fit in 10 bits                      | Unused high-order bits           |

Columnar engines can also process batches rather than one row at a time. This **vectorised execution** can reduce per-row overhead and sometimes use [[computer-architecture/03-instruction-sets|SIMD instructions]]. Systems such as DuckDB and ClickHouse combine these techniques; do not assume a fixed speedup without measuring your query.

Hybrid analytical formats such as Parquet and ORC partition data into row groups or stripes and then store columns within those groups. This balances column-wise access with manageable chunks. It is related to the partition-attributes-across layout idea, rather than literally the small slotted page from our lab.

## Worked example 4: bytes read, row against column
<!-- bite: f8bbc331-6a32-44a8-bc9c-32928db51268 -->

**Formula.** Bytes read $= \text{rows} \times \text{values read per row} \times \text{bytes per value}$.

**Knowns:** a teaching count: 1,000,000 rows, 20 columns per row, 8 bytes per value, and a query that needs 2 of the columns. A row store reads every value in the row; a column store reads only the 2 needed columns.

**Want:** bytes read by each layout $= ?$

## Worked example 4 continued: bytes read, row against column
<!-- bite: 988213f2-a25a-4823-b234-67169a0c79a0 -->

**Put in the values:** the row store reads $1000000 \times 20 \times 8 = \mathbf{160000000}$ bytes, which is 160 MB here (counting a megabyte as 1,000,000 bytes for this comparison). The column store reads $1000000 \times 2 \times 8 = \mathbf{16000000}$ bytes, or 16 MB. Same answer, a tenth of the reading — and real column formats then compress those values further, as the table above shows.

![Bytes read for two columns from 1,000,000 rows: a row store reading all 20 columns reads 160 MB, while a column store reading 2 columns reads 16 MB.](images/db2-03-column-bytes.svg)

## Table organisation
<!-- bite: 696ca289-2c28-424b-8b10-904e86062eac -->

Once rows occupy many pages, an engine needs a policy for placing them.

| Question               | Heap-organised table                                     | Clustered / index-organised table                                       |
| ---------------------- | -------------------------------------------------------- | ----------------------------------------------------------------------- |
| Where do rows go?      | A page with available space, with no key-order guarantee | Into the leaves of the clustering B-tree                                |
| Primary-key lookup     | Often index lookup followed by heap access               | Tree traversal reaches the row in a leaf                                |
| Primary-key range scan | May visit scattered heap pages                           | Rows are nearby in key order, though not necessarily contiguous on disk |
| Secondary index        | Often refers to a physical row location                  | In InnoDB, stores the primary key for a subsequent clustered lookup     |

PostgreSQL's standard table storage is heap-organised; `CLUSTER` can rewrite a table in index order but does not maintain that order after later writes. InnoDB organises rows by a clustered index, normally the primary key. SQL Server and Oracle also offer heap and clustered/index-organised choices with their own details.

A random primary key in InnoDB distributes inserts across the clustered tree and can increase page splits and cache churn. Time-ordered keys, including suitably stored UUIDv7 values, can improve locality. They are not a universal free win: increasing keys may concentrate concurrent inserts on a hot region, and random keys still affect PostgreSQL's **indexes**, even though they do not determine heap placement.

## Fill factor and key choice
<!-- bite: 10c58e0d-256f-4b30-ace5-1a4a17f19281 -->

**Fill factor** is a configurable amount of packing in some structures. Leaving room on PostgreSQL heap pages can help eligible updates create a new row version on the same page; it also makes the table larger. Choose it from observed update patterns, not a blanket “lower is better” rule. Index fill-factor settings have related but distinct purposes.

## Free space and fragmentation
<!-- bite: 991323b2-f980-4507-b967-f9647b3b4371 -->

The lab already showed the central idea: deleting a record does not shrink its page. Deleting rows usually does not immediately shrink the database file either.

In PostgreSQL, old row versions can be reclaimed once no transaction needs them. `VACUUM` makes that space reusable, and the free space map helps locate pages with room. Ordinary vacuum can sometimes return wholly empty pages at the file's end; it generally does not compact all partially occupied pages into a smaller file.

`VACUUM FULL` rewrites a table and needs an exclusive lock. Rewriting/repacking tools have their own space, locking, and operational requirements; “online” does not mean risk-free or lock-free. Do not run maintenance experiments against a live database for this lesson.

Fragmentation and **bloat** mean extra space and potentially more reads for the same useful data. MVCC's old versions are one cause, not a phenomenon unique to PostgreSQL. Read [[databases/26-mvcc-and-concurrency-control-1/index|MVCC]] before interpreting dead-tuple counts as a command to rebuild everything.

## Common pitfalls
<!-- bite: ea3bc24a-c061-41de-9c39-c6d7b2206e44 -->

1. **Forgetting the slot.** A record fits only when its bytes plus its slot fit in the contiguous free space, as worked example 1 shows; ignoring the slot accepts a record that does not fit.
2. **Reading deleted space as free.** Deleting a row leaves a hole; the space is reusable only after compaction or vacuum makes it contiguous again.
3. **Renumbering slots during compaction.** Callers hold slot numbers, so compaction updates the offset inside the slot and keeps the number.
4. **Treating a buffer miss as a disk read.** A miss may still be served from the operating system's cache.
5. **Selecting every large column by habit.** A value stored out of line costs extra page reads, as worked example 3 counts.
6. **Lowering the fill factor on a guess.** Leaving room helps some update patterns and wastes space on others; choose it from observed updates.

## Limits: the teaching page is a model
<!-- bite: 401af201-6bd1-4965-ad1b-ba2a1a3e72ed -->

- **Header and slot sizes are the lab's.** Real engines use different sizes, checksums and visibility fields; the arithmetic method is what carries over.
- **The lab has no concurrency or durability.** Nothing in it locks, logs or survives a crash; later lessons add those.
- **Page sizes quoted here are defaults, not laws.** PostgreSQL, InnoDB and SQLite differ, and all three can be configured.
- **A model's numbers are labelled where they are invented.** The 8,192-byte page with a 24-byte header in the worked examples is a counting exercise, not a claim about your database.

## Check your understanding
<!-- bite: 4fa06fe9-8332-47ea-ac4b-0914cad4a24d -->

Attempt these without the note, then compare your reasoning with the answers.

1. <!-- q: open id="a1149d68" -->
   Why is a dirty page not necessarily eligible for eviction? Why is a clean page not necessarily eligible either?

   <details><summary>Answer</summary>

   A dirty page needs its changes safely written before the frame is reused, and it may also be pinned. A clean page may be pinned too. "Clean" describes its write state, not whether another operation is using it.

   </details>

2. <!-- q: open id="ef7954d6" -->
   Your analytical query reads one numeric column from a wide table. What can column storage save, and what would you measure before claiming it is faster?

   <details><summary>Answer</summary>

   It can avoid reading unrelated fields and can use compression and batched execution. Compare equivalent query results, and inspect bytes read, cache conditions, query plans and timings on representative data. Don't claim a speed-up multiplier that holds for every engine.

   </details>

## Check your understanding: worked problems
<!-- bite: 532984b7-1435-4241-a884-4f82e88ad4d3 -->

Work each one out on paper first, then open the answer. Fresh page sizes, same arithmetic as the worked examples.

1. <!-- q: exact id="29071f2c" answer="800000" accept="800,000" -->
   A table has 200,000 rows and 10 columns, each value taking 4 bytes. A query needs 1 column. In a column store, how many bytes does it read for that column?

   <details><summary>Answer</summary>

   800,000 bytes. $200000 \times 1 \times 4 = \mathbf{800000}$, against $200000 \times 10 \times 4 = 8000000$ bytes read by a row store that must read whole rows — worked example 4.

   </details>

## What to actually do
<!-- bite: 8c7d2271-fbab-4553-a674-4e460f35d721 -->

- Choose types that represent the required range and semantics; smaller correct records can improve density. Do not undersize a field just to save bytes.
- Request only the columns you need, especially when values are large or stored out of line.
- Treat key choice, buffer sizing, and fill factor as workload-specific decisions.
- Start by observing. PostgreSQL's `pg_stat_user_tables` and the `pgstattuple` extension can help investigate space use, but some inspection operations themselves cost work.
- Consider a columnar engine for analytical scans, rather than assuming more indexes on an operational database are always the answer.

## Before moving on
<!-- bite: 7fb16fb6-9fe6-4597-aaf3-5c072fbbe2fd -->

**Next:** [[databases/12-b-trees-and-indexes-1/index|B-Trees and Indexes]] uses pages to find records without scanning everything. Later, [[databases/38-practice-exercises|practice exercises]] 1–5 connect page and index reasoning to actual query plans; exercise 5 asks you to identify a heap/table fetch that an index can avoid. Use a disposable local database for those experiments.

For a larger implementation, [[build-your-own-shit/06-your-own-database|build your own database]] extends beyond this in-memory model into files, indexes, and recovery. Passing the lab proves your teaching model behaves as specified, not that you have implemented a production storage engine.

## Related
<!-- bite: 46c5d730-a4f5-40bf-a97d-4169df1bbaf6 -->

- Previous: [[databases/10-storage-and-page-layout-2|10 — Storage and Page Layout 2: Lab: Building a Page]] — building a teaching page in Python, watching fragmentation happen, and writing `compact()` yourself.
- [[databases/12-b-trees-and-indexes-1/index|B-Trees and Indexes]] — the structure built on these pages
- [[databases/15-lsm-trees-1|LSM Trees]] — the write-optimised alternative
- [[computer-architecture/09-the-memory-hierarchy|The Memory Hierarchy]] — the same argument, one level down
- [[databases/index|Databases map]]

## Further reading
<!-- bite: 1a0918b1-a477-4d10-ab35-b1fa42c2a2f8 -->

- [PostgreSQL: Database Page Layout](https://www.postgresql.org/docs/current/storage-page-layout.html) — actual page headers, item identifiers, and tuple layout
- [PostgreSQL: TOAST](https://www.postgresql.org/docs/current/storage-toast.html) — storage of large attribute values
- [PostgreSQL: Routine Vacuuming](https://www.postgresql.org/docs/current/routine-vacuuming.html) — reuse versus returning space to the operating system

These describe a real engine. The 64-byte Python page above is a deliberately smaller teaching format.

## About this lesson
<!-- bite: dd754364-6544-4679-a4ac-0b228eae4648 -->

**Level:** Intermediate → Advanced. **Covers:** The buffer pool, row against column storage, and how a table is organised across its pages.
