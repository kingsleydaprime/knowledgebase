---
id: 4f00a9ea-ffe9-4ec0-ae8c-9c4296922bec
---

# LSM Trees 1: Why Appends: The LSM Idea

**An LSM tree is a way of storing data that is built for writing a lot of data very fast.**

## Before you start
<!-- bite: b49eeb06-c804-4bd2-bd16-7f7b7563975d -->

You can already:

- explain what a B-tree lookup costs in pages read, and why a page is the unit of work → [[databases/12-b-trees-and-indexes-1/index|B-Trees and Indexes]];
- say what a page is → [[databases/09-storage-and-page-layout-1|Storage and Page Layout]].

After this lesson you will be able to:

1. compute the write amplification of one B-tree change;
2. trace writes through a memtable, two SSTables and a compaction, key by key;
3. say what a read pays in an LSM tree, and how Bloom filters cut that bill;
4. choose between B-tree and LSM designs by workload, not by fashion.

## What an LSM tree is
<!-- bite: 0041122b-9b5a-41bf-b139-4c87fb8e2e83 -->

[[databases/12-b-trees-and-indexes-1/index|Lesson 12]] found rows with a B-tree — so what does it cost when the workload is nearly all writes? New writes are collected in memory and saved to disk in sorted batches, instead of changing the file in place each time. Systems that take in huge numbers of writes, like message logs and chat apps, often use an LSM tree.

![An LSM tree in three layers: writes land in the in-memory memtable, fill it, and flush as sorted immutable SSTables, which background compaction later merges while dropping overwritten and deleted keys.](images/db-05-layers.svg)

## Think of it like this
<!-- bite: 7df2f0b0-e187-45ea-b812-6ed5ffcad676 -->

Think of a busy notebook keeper who never rubs anything out. New orders go straight onto the next blank lines of a scratch pad; when the pad fills, she copies it, in order, onto a clean sheet and starts a fresh pad. Corrections are written fresh on the newest pad, and crossings-out are only tidied when sheets are merged into a final sorted pile. Writing is fast because she only ever appends; reading is slower because she may have to check several pads.

**Where the analogy stops working.** The keeper knows her pads by heart. The database checks a Bloom filter first — a small, fallible memory that can say "certainly not in this sheet" without opening it — which is what makes the multi-pad hunt practical.

## Terms used in this lesson
<!-- bite: 866b6ff9-f427-4679-88a2-519bcf34d4b2 -->

1. **LSM tree**: This stands for log-structured merge tree. It is a storage design that buffers writes in memory, flushes them as sorted files, and merges those files in the background instead of updating pages in place.
2. **Memtable**: This is the in-memory sorted buffer where new writes land first. When it fills, it is flushed to disk as one sorted file.
3. **SSTable**: This stands for sorted string table. It is a sorted, unchangeable file of key-value pairs written by one flush.
4. **Tombstone**: This is a marker record saying a key has been deleted. It must be kept until every older copy of that key has been merged away.

## More terms used in this lesson
<!-- bite: de56f791-270d-4afa-9eb8-677817f358f2 -->

5. **Compaction**: This is the background merge of SSTables into fewer files. Overwritten keys keep only their newest value, and deleted keys finally disappear with their tombstones.
6. **Bloom filter**: This is a small probabilistic structure that answers "is this key definitely absent from this file". It never wrongly says absent; it sometimes wrongly says maybe present.
7. **Write amplification**: This is bytes actually written divided by bytes the application changed. Changing 25 bytes by writing an 8,000-byte page is amplification of 320.

## The problem with B-trees on writes
<!-- bite: 4182f5eb-9a69-453b-a87d-c37d89d6ce03 -->

**A B-tree update is a random write.** Find the leaf, modify it in place, mark the page dirty, eventually write 8 KB back to disk.

**The costs:**

**Random I/O.** Catastrophic on spinning disks, and still meaningful on SSDs.

**Write amplification.** Changing 20 bytes writes an entire 8 KB page — **400× amplification**, plus the WAL record, plus a full-page image after a checkpoint.

**Page splits** cause fragmentation and extra writes under random-key insert patterns.

## The SSD layer makes it worse
<!-- bite: a80802d2-7453-4122-97a4-d4248a694e6a -->

Flash storage cannot overwrite in place either, so the device does its own tidying in the background. The database paying for a whole page per small change multiplies with the device paying again underneath it.

**On SSDs there's a further layer:** flash can't overwrite in place, so the FTL does its own garbage collection. **Database write amplification multiplies with device write amplification**, and it wears the drive.

## Worked example 1: what one small change costs a B-tree
<!-- bite: 74fbe18f-9c47-4154-bae3-c7262bc4a7db -->

**Formula.** Write amplification $= \text{bytes written} / \text{bytes changed}$.

**Knowns:** a page of 8,000 bytes (rounded, as in the quiz below) and one changed value occupying 25 bytes in that page. The write-ahead log record is extra on top.

**Want:** write amplification for that one change $= ?$

## Worked example 1 continued: what one small change costs a B-tree
<!-- bite: d08e6882-e9e2-4c27-8237-91bd12079a6f -->

**Put in the values:** $8000 / 25 = \mathbf{320}$. **320 times** the bytes changed are written, for the page alone — before the log record and before any full-page image a checkpoint forces. The next worked examples show the LSM side of the same ledger: same writes, nothing overwritten in place, tidying deferred to compaction.

![A bar chart comparing 25 bytes changed with the whole 8,000-byte page a B-tree writes back for that change, an amplification of 320 times.](images/db-05-write-amplification.svg)

## The LSM idea
<!-- bite: dd076a2f-09b9-49b0-906c-ad3b482d0291 -->

> **Never update in place. Only ever append, and sort later.**

![Writes land in the memtable, a sorted in-memory buffer also protected by a write-ahead log, flush as three overlapping SSTables in L0 and three sorted non-overlapping SSTables in L1, with L2 ten times larger, while background compaction merges the levels.](images/db-05-memtable-levels.svg)

## One write, end to end
<!-- bite: 9ee10fa4-b5ca-4c86-aaaa-ad7ccb320e28 -->

The diagram above is the structure; the three short paragraphs that follow are the whole life of one write: append, buffer, flush. Deletes get their own paragraph because they are the odd case.

**A write:** append to the WAL (sequential), insert into the in-memory memtable. **Done.** No disk seek, no page read.

**When the memtable fills**, it's frozen and flushed as a new **SSTable** — a sorted, immutable file. **One large sequential write.**

**Compaction** merges SSTables in the background, discarding overwritten and deleted keys.

**Deletes write a tombstone** — a marker saying "this key is gone" — because you can't modify an immutable file. **The tombstone must survive until every older copy of the key has been compacted away**, which is why deletes in an LSM don't free space immediately, and why a delete-heavy workload can grow.

## Worked example 2: two flushes, layered reads
<!-- bite: ff7da84d-2bbe-4cef-8be7-9f61695e5445 -->

**Formula.** Read newest layer first: memtable, then SSTables from newest to oldest; the first copy found wins, and a tombstone means absent.

**Knowns:** flush 1 writes a=1, b=2, c=3, d=4 into the first SSTable. Flush 2 writes b=20, a tombstone for c, and e=5 into the newer SSTable.

**Want:** the values read for a, b, c and e $= ?$

## Worked example 2 continued: two flushes, layered reads
<!-- bite: b6b6ab05-1377-4f3e-ba7e-75c5092e07db -->

**Put in the values:** a is absent from the newer SSTable, so the read falls through to **a=1** in the first SSTable. b is found in the newer SSTable first: **b=20**, and the older b=2 is shadowed. c hits its tombstone in the newer SSTable and the answer is **absent**, never reaching the first SSTable's c=3. e reads **e=5** from the newer SSTable. Seven entries are stored (4 + 3) for four live keys.

![A table of two SSTables before compaction: the first SSTable holds a=1, b=2, c=3 and d=4, while the newer SSTable holds b=20, a tombstone for c and e=5, so reads take the newest copy or stop at the tombstone.](images/db-05-flush-trace.svg)

## Worked example 3: compaction merges the two flushes
<!-- bite: 4abeabbb-5807-4bb5-9918-281a909ba078 -->

**Formula.** Merged entries = stored entries minus overwritten copies minus deleted keys (tombstones removed with them).

**Knowns:** the 7 stored entries from worked example 2: the first SSTable (a=1, b=2, c=3, d=4) and the newer SSTable (b=20, tombstone c, e=5).

**Want:** entries after compaction, and space amplification before it $= ?$

## Worked example 3 continued: compaction merges the two flushes
<!-- bite: 49d6c654-384c-46ba-9865-721f0026b874 -->

**Put in the values:** merging keeps the newest copy of each key and drops the tombstoned c with its older copy: **a=1, b=20, d=4, e=5 — 4 entries**. Before merging, 7 entries are stored for 4 live keys, a space amplification of $7/4 = \mathbf{1.75}$ times. Compaction is what eventually collects that rent; until it runs, deletes make the files bigger, not smaller.

![A table of the compacted result for keys a to e: a=1, b=20, d=4 and e=5 survive, replacing 7 stored entries with 4 live entries once the overwritten b and deleted c are merged away.](images/db-05-compaction.svg)

## Check your understanding
<!-- bite: e3d70834-e466-4595-a793-fd4ae454ca2c -->

Try each one before you open the answer.

1. <!-- q: exact id="12ed0a3c" answer="200" -->
   A B-tree changes a 40-byte value in place, and the page size is 8 KB (8,000 bytes, to keep the numbers round). What is the write amplification for that one change, counting only the page write?

   <details><summary>Answer</summary>

   200×. 8,000 / 40 = 200 bytes written per byte changed. The WAL record and any full-page image add more on top.

   </details>

2. <!-- q: gap id="d460c860" answers="memtable;SSTable|sstable|sorted string table" -->
   In an LSM tree a write goes to the WAL and then into the in-memory ___. When that fills, it is flushed to disk as a sorted, immutable file called an ___.

   <details><summary>Answer</summary>

   Memtable, then SSTable. The flush is one large sequential write, which is why LSM writes are fast.

   </details>

## Check your understanding: worked problems
<!-- bite: 2a7fbbab-21d8-4fe5-b2fe-dc0b2b513e69 -->

Work each one on paper first, then open the answer. Fresh numbers, same methods.

1. <!-- q: exact id="7a1f6e3d" answer="256" -->
   A B-tree page is 4096 bytes and one change alters 16 bytes in it. Counting only the page write, what is the write amplification?

   <details><summary>Answer</summary>

   256 times. $4096 / 16 = \mathbf{256}$ bytes written per byte changed — worked example 1's formula with fresh sizes, before the log record is counted.

   </details>

2. <!-- q: exact id="fab451cb" answer="5" -->
   The first SSTable holds a, b, c, d, e. The newer SSTable holds a new b, a tombstone for c, and f. After compaction merges them, how many live keys remain?

   <details><summary>Answer</summary>

   5. The merge keeps a, the new b, d, e and f; the old b is overwritten and c is deleted with its tombstone. Eight stored entries become **5** live keys — worked example 3's count with different letters.

   </details>

## Before moving on
<!-- bite: ab5709f2-6d9b-4bb6-a2bb-ccec4cf8bae9 -->

You can cost a B-tree page rewrite and trace keys through flushes and a compaction. **Next:** [[databases/16-lsm-trees-2|16 — LSM Trees 2: Reads, Compaction and Choosing]], which counts what reads pay for that, and how to choose between the two designs.

## Related
<!-- bite: 7dc958af-e589-45ba-81bc-49458da3064d -->

- Previous: [[databases/14-b-trees-and-indexes-3/index|14 — B-Trees and Indexes 3: Other Index Types and the Lab]] — the read-optimised design this lesson trades against.

- [[databases/12-b-trees-and-indexes-1/index|B-Trees and Indexes]] — the read-optimised alternative
- [[databases/09-storage-and-page-layout-1|Storage and Page Layout]] — pages and the buffer pool
- [[build-your-own-shit/06-your-own-database|build-your-own-database]] — which offers LSM as the easier storage engine to build
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: e3425596-799c-4bf7-ba92-837481768403 -->

**Level:** Advanced. **Covers:** Why B-trees struggle with heavy writes, and the LSM idea: write to memory, flush, then merge.
