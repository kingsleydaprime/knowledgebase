---
id: 8cad9dbf-953a-4914-8878-c35d3fb218ed
---

# Storage and Page Layout 1: Pages and What Fits in Them

**Storage and page layout is how a database actually keeps its tables on disk.**

## Before you start
<!-- bite: 462dbd3d-42c9-4afb-8582-7e0abf403472 -->

You should know what a table, row, and primary key are from [[databases/06-the-relational-model-1|the relational model]]. For the lab, you need Python 3 and familiarity with lists, tuples, classes, and byte slices. If the code is unfamiliar, take a detour through [[languages/06-python/03-built-in-types-and-collections|Python collections]] and [[languages/06-python/05-classes-and-the-object-model|classes]]. No database server or third-party packages are required.

By the end, you should be able to:

1. Draw a page and calculate whether another row will fit, including its metadata.
2. Explain why moving row bytes does not necessarily change the row's slot number.
3. Implement and test compaction for a small in-memory page.
4. Explain how caching and row/column layout change the amount of data an operation reads.

**Study route:** work through the page trace and lab first. Attempt the compaction exercise before looking at its hints. The engine-specific sections afterwards connect the model to real databases; they are not prerequisites for writing the lab.

## What storage and page layout is
<!-- bite: 36a22f53-ae62-46e8-ad71-31744ca5e5d7 -->

Your table has a million rows — so where on disk do those rows actually sit, and why does that decide what a query costs? A database does not save one row at a time. It packs rows into fixed-size blocks called pages and reads and writes whole pages. Knowing this explains why some queries are fast and others are slow.

![A 64-byte slotted page in two states: before compaction Bob sits at bytes 56 to 59 with a 5-byte hole after him and 40 free bytes, and after compaction Bob sits at bytes 61 to 64 with 45 free bytes in one piece.](images/db2-03-page-layout.svg)

## Think of it like this
<!-- bite: ff48264f-d79f-412e-a4b0-48fbe49452cc -->

Think of a page as a storage box. The rows are differently sized items; an inventory card records where each item sits. Rearranging the contents is fine if the inventory stays accurate.

**Where the analogy stops working.** The database counts exact byte positions, not approximate physical locations, so whether a row fits is arithmetic you can do exactly — slot and all — as the worked examples below show.

## Terms used in this lesson
<!-- bite: d9769c6b-68e0-448e-aac1-94f21875fd28 -->

1. **Byte offset**: This is a position counted from the start of the page. The first byte is at offset 0.
2. **Record**: This is also called a **tuple**. It is the stored representation of a row, including any row metadata.
3. **Page header**: This is bookkeeping about the page, such as its free-space boundaries.
4. **Slot**: This is a small entry giving a record's location. Our lab stores a byte offset and a length in each slot.
5. **Compaction**: This is moving live records together to turn scattered holes into one free region.
6. **Indirection**: This is looking up a location through another entry, instead of storing the location directly everywhere.

## Everything is pages
<!-- bite: 229c4f61-4145-4fa4-b6a5-23b1ab87113d -->

Suppose you store names in a file, one after another:

```text
AliceBobCara
```

You immediately have two problems. How do you know where one name ends? And if `Bob` changes to `Robert`, where do the extra bytes go without moving everything after it?

A database needs an arrangement that supports finding, changing, caching, and writing records. Many database engines organise that work around a **page**: a fixed-sized chunk of bytes containing records and bookkeeping information.

## Why fixed-sized chunks?
<!-- bite: 1f4e5fba-8043-4fd6-a312-c8b1895af355 -->

A typical PostgreSQL build uses 8 KiB pages, InnoDB defaults to 16 KiB, and SQLite defaults to 4 KiB. These are database choices, not a rule that database pages must equal disk sectors or operating-system pages.

- Storage and operating systems transfer data in blocks. Fetching a useful chunk can amortise I/O overhead; the exact cost depends on caching, device, and request size.
- A cache can reserve equal-sized frames for pages rather than allocate differently sized space for every row.
- A page number identifies a location in a file; a slot identifies a record within that page.

An SQL query asks for rows, but the storage machinery commonly fetches and caches the pages containing those rows. See [[computer-architecture/09-the-memory-hierarchy|the memory hierarchy]] for the same reasoning at the CPU-cache level.

## Inside a page
<!-- bite: d9af8535-1a79-49a4-a3ad-a0077c79af3a -->

A common design for variable-length records is a **slotted page**. This is a useful model, not the exact layout of every row-oriented engine.

```text
low byte offsets                                      high byte offsets
+--------+----------------+------------------+---------------------------+
| header | slot directory |    free space    |     record bytes          |
+--------+----------------+------------------+---------------------------+
                         -->              <--
                 slots grow right    records grow left
```

The slot directory and records grow towards one another. Inserting a record needs space for **both the bytes and its slot**.

## Working through a 64-byte page
<!-- bite: 1e3f0ce1-9c49-42de-b01f-6376d4b271d6 -->

Our teaching format reserves 8 bytes for the header and 4 bytes per slot. Real formats have different sizes. We write ranges as `[start, end)`: include `start`, exclude `end`, so their length is `end - start`.

Initially, bytes `[8, 64)` are available: `64 - 8 = 56` bytes.

1. Insert `b"Alice"` (5 bytes). Slot 0 occupies `[8, 12)` and points to the record at `[59, 64)`.
2. Insert `b"Bob"` (3 bytes). Slot 1 occupies `[12, 16)` and points to `[56, 59)`.

```text
0        8      12      16                    56    59       64
+--------+-------+-------+---------------------+-----+---------+
| header | slot0 | slot1 | free: 40 bytes      | Bob | Alice   |
+--------+-------+-------+---------------------+-----+---------+
          (59,5) (56,3)
```

To read slot 1, use its entry `(56, 3)` and read three bytes starting at offset 56. The caller needs the slot number, not the byte offset.

## Deleting Alice and compacting Bob
<!-- bite: f165b6a8-04d3-4082-b3c8-79e6562f947f -->

Now delete Alice by marking slot 0 unused. Bob stays where it is. There are 45 unused payload-space bytes in total, but only 40 in the central free region; the other 5 form a hole at the end.

Compaction moves Bob from `[56, 59)` to `[61, 64)` and changes **slot 1's offset** from 56 to 61. Slot 1 remains slot 1. Slot 0 remains deleted.

| State          | Slot 0    | Slot 1    | Directory end | Record-region start | Contiguous free bytes |
| -------------- | --------- | --------- | ------------: | ------------------: | --------------------: |
| Empty          | —         | —         |             8 |                  64 |                    56 |
| Alice inserted | `(59, 5)` | —         |            12 |                  59 |                    47 |
| Bob inserted   | `(59, 5)` | `(56, 3)` |            16 |                  56 |                    40 |
| Alice deleted  | deleted   | `(56, 3)` |            16 |                  56 |                    40 |
| Compacted      | deleted   | `(61, 3)` |            16 |                  61 |                    45 |

## Predicting whether 42 bytes fit
<!-- bite: 6553ecfb-6913-4858-9809-96bcade6d119 -->

**Pause and predict:** after compaction, will a 42-byte record fit in a new slot? No: it needs `42 + 4 = 46` bytes, but only 45 are free.

This is why slots are useful: references to a surviving slot need not change just because its bytes move within the page. It does **not** mean physical identifiers are permanent database keys. PostgreSQL's `ctid` identifies a row version by block and item position; updates and table rewrites can change it. Use a logical key for application identity.

## Worked example 1: will the next record fit?
<!-- bite: c041ccf8-2c1e-43dc-96e7-21fa96e82bf3 -->

**Formula.** Free contiguous bytes $= \text{record region start} - \text{directory end}$. Bytes needed $= \text{record bytes} + \text{slot bytes}$.

**Knowns:** the 64-byte teaching page after compaction. The header takes 8 bytes and two slots take $2 \times 4 = 8$ more, so the directory ends at byte 16. Bob now sits at bytes 61 to 64, so the record region starts at 61.

**Want:** free bytes, bytes needed for a 42-byte record, and whether it fits $= ?$

## Worked example 1 continued: will the next record fit?
<!-- bite: c4a5ed2f-f498-4b1b-a93b-74ab5ff8c21e -->

**Put in the values:** free contiguous bytes $= 61 - 16 = \mathbf{45}$. The new record needs $42 + 4 = \mathbf{46}$ bytes — its bytes plus its slot. $46 > 45$, so it **does not fit**, by 1 byte. A 41-byte record would need exactly $41 + 4 = 45$ bytes and would fit with nothing spare, which is what the lab checks.

![The fit calculation after compaction: 45 contiguous free bytes against 46 bytes needed for a 42-byte record and its slot, so the record does not fit.](images/db2-03-fit-compaction.svg)

## What real tuples add
<!-- bite: fc778a95-f494-4765-a68a-6b78a095ffcc -->

Real rows also need information such as null markers, field lengths, and transaction visibility. A page header may carry a checksum and an **LSN** (log sequence number: a position in the recovery log). You do not need those to understand slot indirection; [[databases/26-mvcc-and-concurrency-control-1/index|MVCC]] and [[databases/29-durability-and-recovery-1|recovery]] explain why they are needed.

PostgreSQL does **not** automatically reorder your columns to minimise padding. Field alignment and declared column order can affect row size; the exact layout also depends on nulls and variable-width values. See [[computer-architecture/02-data-representation|data representation]] for alignment. Measure before redesigning a schema for a possible space saving.

Oversized values need another strategy. PostgreSQL's **TOAST** mechanism can compress eligible values and/or store them out of line in chunks. Retrieving large values may require extra reads and decompression, so select the columns you need rather than routinely returning every large field.

## Worked example 2: how many pages does a table take?
<!-- bite: 6f3219f1-2c3f-4f14-816f-56cb77e905ec -->

**Formula.** Rows per page $= \lfloor \text{usable bytes} / (\text{row bytes} + \text{slot bytes}) \rfloor$. Pages needed $= \lceil \text{rows} / \text{rows per page} \rceil$.

**Knowns:** a teaching model with the usual shape — an 8,192-byte page, a 24-byte header, a 4-byte slot and 100-byte rows, in a table of 10,000 rows. Real header sizes differ by engine; the arithmetic is the same method.

**Want:** rows per page and pages needed $= ?$

## Worked example 2 continued: how many pages does a table take?
<!-- bite: 9eb4a21a-926b-4e18-bbdb-0e1a9d4302e1 -->

**Put in the values:** usable bytes $= 8192 - 24 = \mathbf{8168}$. Each row costs $100 + 4 = \mathbf{104}$ bytes with its slot, so rows per page $= \lfloor 8168 / 104 \rfloor = \mathbf{78}$, with 56 bytes to spare on each page. Pages needed $= \lceil 10000 / 78 \rceil = \mathbf{129}$: 128 full pages hold 9,984 rows and the last 16 rows spill onto page 129. That is the size a sequential scan has to read.

![The pages-per-table calculation in a teaching model: 8,168 usable bytes per page, 104 bytes per row with its slot, 78 rows per page, and 129 pages for 10,000 rows.](images/db2-03-pages-per-table.svg)

## Worked example 3: a value too big for one page
<!-- bite: 2c989a86-357a-4520-b81a-67b420288ad3 -->

**Formula.** Overflow pages needed $= \lceil \text{value bytes} / \text{bytes held per overflow page} \rceil$.

**Knowns:** a teaching model for the out-of-line storage described above: a 20,000-byte value, and overflow pages each holding at most 7,900 bytes of it, with the main page row holding a pointer to the chain.

**Want:** overflow pages needed and the size in each $= ?$

## Worked example 3 continued: a value too big for one page
<!-- bite: ab34374f-8057-4c8c-a1dd-cb9a7a7b5149 -->

**Put in the values:** $\lceil 20000 / 7900 \rceil = \mathbf{3}$ overflow pages. The first two hold 7,900 bytes each, leaving $20000 - 2 \times 7900 = \mathbf{4200}$ bytes for the third. Reading that one column value now costs the main page plus three overflow pages, which is why selecting a huge text column you do not need is never free — the row in "What real tuples add" above is the thing this arithmetic describes.

![A 20,000-byte value split across three overflow pages in a teaching model: 7,900 bytes, then 7,900 bytes, then the final 4,200 bytes.](images/db2-03-overflow.svg)

## Check your understanding
<!-- bite: 64a4030b-3ada-45f8-b75e-44948a76228f -->

Attempt these without the note, then compare your reasoning with the answers.

1. <!-- q: mcq id="291102fb" -->
   A 128-byte teaching page has an 8-byte header and three 4-byte slots. Its live records total 90 bytes, with no holes. Can a 15-byte record fit in a new slot?

   - [ ] Yes, because 18 bytes are free and the record is 15
   - [x] No, because it needs 19 bytes (15 for the record and 4 for its slot) and only 18 are free
   - [ ] Yes, after compaction
   - [ ] No, because pages can only hold three records

   <details><summary>Answer</summary>

   No. Free space is 128 − 8 − 12 − 90 = 18 bytes. The new record needs 15 + 4 = 19, because it needs a slot as well. Ignoring the slot would accept a record that doesn't fit.

   </details>

2. <!-- q: exact id="961e272b" answer="22" -->
   A 256-byte page has a 16-byte header and five 4-byte slots. Its live records total 198 bytes, with no holes. How many bytes are free?

   <details><summary>Answer</summary>

   22. 256 − 16 − (5 × 4) − 198 = 256 − 16 − 20 − 198. A new record could then be at most 18 bytes, leaving 4 for its slot.

   </details>

## Check your understanding: worked problems
<!-- bite: 038ffc58-35d8-411c-9677-cc0ba007aeb8 -->

Work each one out on paper first, then open the answer. Fresh page sizes, same arithmetic as the worked examples.

1. <!-- q: exact id="32cf569b" answer="72" -->
   A 512-byte page has a 24-byte header and four 4-byte slots. Its live records total 400 bytes, with no holes. How many bytes are free?

   <details><summary>Answer</summary>

   72. $512 - 24 - (4 \times 4) - 400 = 512 - 24 - 16 - 400 = \mathbf{72}$ bytes. A new record could then be at most 68 bytes, leaving 4 for its slot — worked example 1's fit test with fresh sizes.

   </details>

2. <!-- q: exact id="2e93ba5a" answer="80" -->
   A teaching page holds 4,096 bytes with a 16-byte header. Each row takes 60 bytes and each slot 4 bytes, and the table has 5,000 rows. How many pages does the table take?

   <details><summary>Answer</summary>

   80 pages. Usable bytes are 4096 − 16 = 4080; each row costs 64 bytes with its slot, so a page holds $\lfloor 4080 / 64 \rfloor = 63$ rows. Pages needed $= \lceil 5000 / 63 \rceil = \mathbf{80}$ (79 pages hold 4,977 rows) — worked example 2's method.

   </details>

3. <!-- q: exact id="9bc3a293" answer="3" -->
   A 15,000-byte value is stored out of line in a teaching model where each overflow page holds at most 7,000 bytes of it. How many overflow pages does it need?

   <details><summary>Answer</summary>

   3. $\lceil 15000 / 7000 \rceil = \mathbf{3}$: two full pages hold 14,000 bytes and the last 1,000 bytes go on the third — worked example 3 with fresh sizes.

   </details>

## Before moving on
<!-- bite: 5624d508-35ec-488f-8343-0b923dde3484 -->

You can lay records into a page and say whether the next one fits. **Next:** [[databases/10-storage-and-page-layout-2|10 — Storage and Page Layout 2: Lab: Building a Page]], where you build that page in code and write its compaction yourself.

## Related
<!-- bite: b2715928-996a-40ee-982e-87c74d48efab -->

- Previous: [[databases/08-the-relational-model-3|08 — The Relational Model 3: Declarative Queries, NULL and Keys]] — the tables whose rows these pages store.
- [[databases/12-b-trees-and-indexes-1/index|B-Trees and Indexes]] — the structure built on these pages
- [[databases/15-lsm-trees-1|LSM Trees]] — the write-optimised alternative
- [[computer-architecture/09-the-memory-hierarchy|The Memory Hierarchy]] — the same argument, one level down
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: 92e76562-cf66-4949-a144-d9480bb25dc9 -->

**Level:** Intermediate → Advanced. **Covers:** Why databases store everything in fixed-size pages, what sits inside one, and working out what fits.
