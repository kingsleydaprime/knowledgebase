---
id: 3f2dcf7d-1c2f-4a5b-a6af-ec115425a85b
---

# How It Stores Data

**Storing data in Elasticsearch is appending each landed write to a shard's transaction log at once, then periodically cutting the buffered writes into a new immutable Lucene segment that search can read, with background merges folding segments together over time.**

## Before you start
<!-- bite: 730b3f31-0569-48af-822a-e8207f248feb -->

You need:

- the refresh and translog promises made in [[databases/engines/elasticsearch/08-transactions-and-concurrency-1|08 — Transactions and Concurrency 1: Refresh, Versions and Bulk]];
- the theory counterparts first: [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]] owns pages and on-disk layout as an idea, and the LSM kinship is credited where it belongs, to [[databases/15-lsm-trees-1|15 — LSM Trees 1: Why Appends: The LSM Idea]]: buffered writes flushing into immutable sorted runs, background compaction folding runs together. This lesson teaches Elasticsearch's own machinery on that kinship — Lucene segments, the per-shard transaction log, refresh cuts and background merges — and links back instead of re-deriving it.

**After this lesson you will be able to:**

1. count segments across refreshes and merges, and say why segments are immutable once written;
2. separate refresh (visibility) from the translog (the durability bridge to the next segment) in a crash story;
3. price replica copies on disk for the six-dish index and name what a shard's directory holds;
4. place the one-second refresh window on a timeline with modelled hits at each instant.

**How to study it:** segment and translog counts below are modelled in Python and asserted in `scripts/diagrams/db_engines_elasticsearch.py`; no server was run and no segment was inspected for this subject. Kinship to LSM trees is credited, mechanics taught are Elasticsearch's own.

## What storing data in Elasticsearch is
<!-- bite: 4595802a-f071-478a-aa23-9ad0921b0b3c -->

Search visibility arrives in one-second jumps and old versions linger on disk, so what does a shard actually write, when it writes it, and what survives a crash in between? A primary shard is itself one Lucene index: a directory of segments (each an immutable inverted index plus stored fields), its own transaction log, and the cluster-state bookkeeping that says which pieces exist. Refresh is the segment cut — visibility. The transaction log, drilled in the core durability lesson as a write-ahead log, is the bridge: writes replay from it after a crash until a segment holds them, so an unrefreshed-but-landed write is durable without yet being searchable, and a refreshed write is searchable from its segment with the log free to trim behind it.

The LSM kinship is real and named: buffered memtable-style writes flushing into immutable sorted runs, compaction merging runs and discarding dead versions — core lesson 08's shape, here wearing Lucene's segment names. What is Elasticsearch's own: segments become searchable at refresh on a one-second rhythm, merges run in the background under indexing pressure (lesson 13), and each shard copy carries the whole apparatus per node disk.

## Think of it like this
<!-- bite: e0e6ba02-3f14-4b17-8341-29525cfbfa74 -->

Think of a shard as a stack of printed menu cards in a binder. Writing a dish change scribbles the new card and slips a copy of the slip into the day's logbook at once — that logbook is the translog, so a fire (a crash) can rebuild the slips. Every second the clerk collects the day's slips, prints them as one new sealed card-set (a segment), and slides it into the binder where customers can search it. Old card-sets are never edited; the clerk periodically rebinding several sets into one, throwing superseded cards away as the rebinding goes, is the background merge.

**Where the picture stops working.** Real segments are searched in parallel and merges compete with fresh writes for disk and CPU, which is why indexing pressure (lesson 13) exists at all. And a logbook slip is not searchable until printed: durability and visibility are different events on different clocks, the whole subject of the worked examples.

## Where we stopped
<!-- bite: 0ab81b8c-df3c-4fab-99af-2a78c8e6506e -->

Lesson 08 ended with writes landing conditionally and bulk items answering individually, over an index whose disk story was promised but not told. This lesson tells it: segments cut at refresh, translog bridging durability, merges reclaiming, shards on disk.

## Terms used in this lesson
<!-- bite: 0c7b504c-8a49-46aa-aa85-4a5da8cf0e9e -->

1. **Segment**: This is an immutable Lucene index file set holding a batch of documents with their inverted indexes and stored fields. A refresh cuts a new segment; a merge rewrites several into fewer.
2. **Transaction log (translog)**: This is the per-shard append-only record of landed operations not yet flushed into a segment. After a crash, unflushed operations replay from it.
3. **Refresh**: This is the segment cut from lesson 08, revisited as storage: buffered writes become a searchable segment. It is not a flush and not a durability promise by itself.
4. **Flush**: This is the operation that forces buffered writes into a segment and trims the translog behind them, the storage-side companion a refresh does not replace.
5. **Merge**: This is the background rewriting of several segments into one, discarding deleted and superseded document versions as it goes. Merges are why segments can be immutable yet storage stays bounded.
6. **Shard (on disk)**: This is one Lucene index per primary or replica copy: its segments, its translog and its state files on one node's disk. Lesson 11 distributes these copies.

## 1. Segments: immutable batches, cut at refresh
<!-- bite: a331c215-2cdf-414f-b4f1-50fd09207fb9 -->

Documents indexed between refreshes accumulate in memory buffers; the refresh folds them into one new segment, searchable as a unit, and never edited afterwards. Update a document and the old version stays in its segment as a deleted-and-superseded entry while the new version lands in a later segment; searches resolve to the live version, and disk still pays for the dead one until a merge rewrites the segments together and drops it. Two documents refreshed, then one more refreshed, therefore hold two segments ($2$ and $1$ documents) until a merge folds them into one segment of $3$ — the modelled counts of worked example 1, and the reason a force-merge-style operation is a maintenance tool with a cost, never a refresh-day habit.

## 2. The translog: durable before searchable
<!-- bite: 33819160-d723-4a44-94f8-7eabc80dac60 -->

Each landed write appends to the shard's transaction log before the write is acknowledged as landed in the model's story, so $3$ documents indexed but not yet refreshed exist durable-without-searchable: a crash replays the log into a fresh segment on recovery and the $3$ documents return with the index. The log is trimmed by flushes once segments hold the operations, and its flush policy (interval triggers named, timings a queued live check) is the durability dial of this engine, answering to the core durability lesson's write-ahead-log family rather than to refresh at all. Conflating the two clocks is the beginner error this lesson exists to prevent: refresh moves visibility, the translog moves survival, and a flush advances both clocks at once.

## 3. Merges: where deleted versions go to die
<!-- bite: 0423f426-b355-465d-a3b8-78c6000b2731 -->

Background merges continuously rewrite segment sets into larger ones, discarding deleted documents and old versions of updated ones, reclaiming the disk their immutability spent. Merge work competes with indexing and search for CPU and IO, which is why a burst of writes can trigger indexing-pressure backoff (lesson 13): the node protects its merges and translogs by slowing new writes. For Mama Put's six documents merges are beneath notice; the mechanism matters because it is the storage price of every update in lesson 08 — each landed conditional write eventually pays a merge-shaped rewrite of the versions it superseded.

## 4. A shard on disk: copies counted
<!-- bite: d017e833-1da0-4263-99c7-397c8cc2c06b -->

On one node disk, a shard copy is a directory holding its segment files (the inverted indexes and stored document fields search reads), its translog file, and small state files. Six logical dish documents with zero replicas store $\mathbf{6}$ document copies in $1$ primary shard on $1$ node; adding one replica stores $12$ document copies across $2$ shard copies, each copy with its own segments and translog on its own node's disk (lesson 11 allocates them). Disk sizing arithmetic therefore counts logical documents times copies, plus segment overhead and dead versions awaiting merges — the modelled copy counts of worked example 4, with real bytes a live measurement this subject does not claim.

## Worked example 1: two refreshes, two segments, one merge
<!-- bite: 7919ecc5-3cb3-498a-bcb9-71d5affef3b4 -->

**Formula.** Segments after $k$ refreshes with writes between $=$ segments cut, until a merge folds them: documents held $=$ sum of segment sizes. Merged segments $= 1$, documents unchanged.

**Knowns:** modelled writes — $2$ documents, refresh; $1$ document, refresh; then a background merge runs.

**Want:** segment count and sizes before the merge, and after $= ?$

## Worked example 1 continued: two refreshes, two segments, one merge
<!-- bite: c19876a2-d785-4805-a45d-d9b9acb57d52 -->

**Put in the values:** before the merge the shard holds $\mathbf{2}$ segments sized $[2, 1]$, summing $2 + 1 = \mathbf{3}$ documents. The merge rewrites them into $\mathbf{1}$ segment holding $[3]$ — same $3$ documents, one file set, any deleted versions in between discarded in the rewrite. The arithmetic is a sum before and a single bracket after, and the modelled counts are asserted in the diagram script; on a live node a segments view would show the same shape with your own sizes.

![Two refreshes cut segments of two and one documents, and a background merge folds them into one segment of three.](images/es-06-segments.svg)

## Worked example 2: three unrefreshed writes survive a crash
<!-- bite: 10eb71b8-2cba-4373-a0fd-db3947561395 -->

**Formula.** Durable-at-crash $=$ operations in segments $+$ operations replayed from the translog. Searchable-at-crash $=$ operations in segments only.

**Knowns:** modelled state — $3$ documents indexed (landed, translog-held), refresh not yet run, then a crash and restart.

**Want:** documents searchable before the crash, and documents recovered after replay $= ?$

## Worked example 2 continued: three unrefreshed writes survive a crash
<!-- bite: 09d314be-65da-4ebf-9ddb-f8d031f1b7cc -->

**Put in the values:** searchable before the crash $= \mathbf{0}$ of the $3$, because no segment holds them yet — lesson 08's invisible window. After restart, translog replay rebuilds them into a segment: recovered $= \mathbf{3}$, every landed write back, now searchable. Refresh never entered the durability arithmetic; the log carried survival alone, which is why worked example 2 of lesson 09 could promise landed writes durable-before-searchable without contradiction.

![Three landed but unrefreshed writes: invisible to search, replayed from the transaction log after a crash, modelled.](images/es-06-translog.svg)

## Worked example 3: the one-second window on a timeline
<!-- bite: 319452b1-f692-4f08-8186-79dbe6ff21ae -->

**Formula.** Searchable at time $t$ $=$ writes whose refresh boundary is at or before $t$. Default boundary $=$ $1$ second rhythm per index (written shape; explicit refresh forces the boundary in tests).

**Knowns:** modelled writes landing at $t = 0.0$ to $0.8$ seconds; searches at $t = 0.9$ and $t = 1.1$ seconds.

**Want:** hits at each search instant $= ?$

## Worked example 3 continued: the one-second window on a timeline
<!-- bite: ba6e0cb2-e596-4ddf-90d9-1dd1fb01dcc1 -->

**Put in the values:** at $t = 0.9$ the refresh boundary has not been crossed, so the search names $\mathbf{0}$ hits — the writes are landed and durable (translog) yet invisible. At $t = 1.0$ the segment is cut. At $t = 1.1$ the same search names $\mathbf{3}$ hits. Two searches $0.2$ seconds apart disagree completely, neither is lying, and the boundary between them is the refresh clock, not the durability clock of worked example 2.

![Near-real-time on a timeline: search at 0.9 seconds misses, the one-second refresh cuts, search at 1.1 seconds hits.](images/es-06-refresh-timing.svg)

## Worked example 4: document copies across replica settings
<!-- bite: ce988cbf-a16d-45c6-814e-648ec2f59a62 -->

**Formula.** Document copies on disk $=$ logical documents $\times$ $(1 + \text{replicas})$, counted per shard copy on its own node disk in lesson 11's allocation.

**Knowns:** $6$ logical dish documents; settings $0$ replicas (laptop) and $1$ replica (production shape).

**Want:** document copies under each setting $= ?$

## Worked example 4 continued: document copies across replica settings
<!-- bite: b9e79247-3b1b-4e65-8f2b-5b132292889b -->

**Put in the values:** zero replicas: $6 \times 1 = \mathbf{6}$ document copies in the single primary shard. One replica: $6 \times 2 = \mathbf{12}$ document copies across $2$ shard copies. The multiplication is the disk arithmetic of section 4, one operation per line, and real bytes per copy (segments plus dead versions plus translog) are a live measurement queued, not claimed here.

![Six logical dishes stored once with no replica, and twelve document copies with one replica, modelled counts.](images/es-06-disk-copies.svg)

## Common pitfalls
<!-- bite: 3ffe58a3-8d7a-4d2a-8cb6-7c7f53a957d6 -->

1. **Calling refresh a durability operation.** Refresh makes writes searchable; the translog makes landed writes survive. A refresh with a trimmed log segment is durable from the segment, but the refresh itself promised nothing about power loss (worked example 2).
2. **Expecting updates to edit segments in place.** Segments are immutable; updates write new versions elsewhere and merges discard the dead (section 1). Disk usage lags logical deletions by design.
3. **Force-merging as a reflex.** Merges rewrite data and compete with writes (section 3). On a six-document teaching index they are beneath notice; on a grown one they are a deliberate maintenance act.
4. **Blaming the refresh interval for crash losses.** Unrefreshed landed writes replay from the translog (worked example 2); losses, when they come, are translog-policy and replica stories (lessons 11 and 15), not refresh stories.
5. **Sizing disk by logical documents alone.** Copies multiply by replicas, and dead versions ride along until merges (worked example 4). The bill is copies times bytes per copy, not documents times a guess.

## Limits: where this storage story bends
<!-- bite: 1e410bf5-93ab-4916-9eb4-8634cb9b55bd -->

- **Segment internals are Lucene's.** This lesson teaches the segment lifecycle (cut, search, merge, discard) as Elasticsearch presents it; Lucene file formats and merge policies are named as the layer below, not deep-taught.
- **Translog flush timings are named, not measured.** Interval and size triggers exist as policies; their live behaviour on the pinned 8 line is a queued check, and no durability window in milliseconds is claimed anywhere in this subject.
- **Copy counts are modelled, bytes are not.** Six documents times copies is asserted arithmetic; bytes per segment on a live node depend on analysers, stored fields and dead-version load, measured only by running one.
- **All shapes are WRITTEN-NOT-RUN.** Segment views, flush requests and log files are written shapes; the Python model asserts the counts and sequences over the canonical seed.

## Check your understanding
<!-- bite: 5f0b4511-e332-4311-bade-4809de51f740 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3a42f7e5" -->
   Three documents are indexed, no refresh runs, and the node crashes. After restart they are searchable again. What carried them?

   - [ ] The refresh schedule
   - [x] Translog replay rebuilding the landed writes into a segment
   - [ ] The keyword sub-fields
   - [ ] A snapshot repository

   <details><summary>Answer</summary>

   The per-shard transaction log held the landed writes independent of visibility (worked example 2). Refresh governs searchability; replay governs survival.
   </details>

2. <!-- q: mcq id="b78e878f" -->
   Why do segments merge in the background at all, if each refresh already made writes searchable?

   - [ ] To make writes searchable faster
   - [x] To rewrite immutable segments into fewer files, discarding deleted and superseded versions
   - [ ] To change field mappings in place
   - [ ] To encrypt the index

   <details><summary>Answer</summary>

   Immutability means updates and deletes leave dead versions behind; merges are the only garbage collection (section 3, worked example 1). Searchability was already handled by the refresh cut.
   </details>

3. <!-- q: mcq id="c9ac0e32" -->
   A search at $0.9$ seconds names $0$ hits for writes landed at $0.0$ to $0.8$ seconds, and a search at $1.1$ seconds names $3$. The writes were durable throughout. Which clock explains the miss?

   - [ ] The translog flush clock
   - [x] The refresh boundary: no segment had been cut yet at $0.9$ seconds
   - [ ] The snapshot schedule
   - [ ] The merge policy

   <details><summary>Answer</summary>

   Visibility waited for the one-second refresh cut (worked example 3) while the translog held durability the whole time — two clocks, two jobs.
   </details>

4. <!-- q: mcq id="0e0fd259" -->
   Six logical documents with $1$ replica store how many document copies on disk, in total?

   - [ ] $6$
   - [x] $12$
   - [ ] $2$
   - [ ] $36$

   <details><summary>Answer</summary>

   $6 \times (1 + 1) = \mathbf{12}$ copies across $2$ shard copies (worked example 4). One operation, both lines shown there.
   </details>

5. <!-- q: mcq id="f28317c6" -->
   Which core lesson owns the buffered-writes-flush-and-compact kinship this lesson credited?

   - [ ] B-Trees and Indexes
   - [ ] Transactions and ACID
   - [x] LSM Trees
   - [ ] Operating a Database

   <details><summary>Answer</summary>

   [[databases/15-lsm-trees-1|15 — LSM Trees 1: Why Appends: The LSM Idea]]: immutable runs from flushed buffers, background compaction discarding dead versions — the shape Lucene segments wear here (section 1).
   </details>

## Check your understanding: worked problems
<!-- bite: 23906d9a-af72-4252-b7fb-9ea9961b53d7 -->

Fresh numbers, same methods. The first two answers are asserted in the diagram script's quiz checks.

1. <!-- q: exact id="94af44ed" answer="5" -->
   Segments holding $4$ documents and $1$ document merge together. How many documents does the merged segment hold?

   <details><summary>Answer</summary>

   5. $4 + 1 = \mathbf{5}$ documents in $\mathbf{1}$ merged segment — worked example 1's sum at the quiz's sizes.
   </details>

2. <!-- q: exact id="0b8a6889" answer="12" -->
   Six logical dish documents are stored with $1$ replica. How many document copies sit on disk in total?

   <details><summary>Answer</summary>

   12. $6 \times 2 = \mathbf{12}$ copies across primary and replica shard copies — worked example 4 unchanged, asserted in the diagram script.
   </details>

3. <!-- q: open id="e447a20c" -->
   A writer refreshes the index every write "for durability" and a crash still loses nothing, then a colleague asks why the refresh was never the saving part. Answer with the two clocks named.

   <details><summary>Answer</summary>

   Model answer: the translog clock carried survival — landed writes replay whatever the refresh state (worked example 2) — while refresh only cut segments for visibility, at segment-churn cost (section 2). Refresh-every-write buys predictable search, not extra durability.
   </details>

4. <!-- q: open id="3a607f1e" -->
   Disk usage stays high weeks after many dish updates deleted old versions, though logical documents are few. Explain with the merge mechanism and name the maintenance lever.

   <details><summary>Answer</summary>

   Model answer: segments are immutable, so superseded versions occupy their original segments until a background merge rewrites them away (sections 1 and 3). The lever is letting merges run (and, deliberately, a force-merge style maintenance act) rather than expecting in-place edits to reclaim space.
   </details>

## Practice: watch the segment clocks
<!-- bite: d01e6b92-2021-4122-84e3-2cba725da0bb -->

1. Index two documents, refresh, list segments; index one more, refresh, list again — confirm $[2, 1]$ in some order, then watch a merge fold them.
2. Index three documents without refreshing, search (predict $0$), restart the node, and search again after recovery (predict $3$ from translog replay).
3. Time a search loop across a refresh boundary and record hits at $0.9$-style and $1.1$-style instants against your own node.
4. Flip replicas $0 \rightarrow 1$ on a throwaway index and recount document copies in the shard view.

**Done when** the segment counts read $[2, 1]$ then $[3]$, the crash drill recovers $3$ unrefreshed documents, the boundary searches disagree exactly as modelled, and the replica flip doubles the copy count to $12$ for six documents.

## Before moving on
<!-- bite: 095f9a26-dd93-4c5d-960c-24663fbbc37b -->

You are ready for the next note when you can, without looking:

- count segments across refreshes and a merge, dead versions included in the story;
- separate the refresh clock from the translog clock in a crash narrative;
- multiply logical documents by copies for a disk estimate.

**Recap:** landed writes append to the translog at once, refresh cuts them into immutable searchable segments on a one-second beat, background merges fold segments and discard the dead — LSM kinship credited to the core lesson, Lucene segment mechanics taught here — and every shard copy carries segments plus log on its own disk.

**Previous:** [[databases/engines/elasticsearch/09-transactions-and-concurrency-2|09 — Transactions and Concurrency 2: Refresh, Versions and Bulk, Worked]].

**Next:** [[databases/engines/elasticsearch/11-replication-and-scaling|11 — Replication and Scaling]]. The single shard gets its copies and neighbours: primary and replica shards, allocation across nodes, node roles, and the sizing arithmetic that keeps Mama Put at one shard.

## Related
<!-- bite: f806a70f-2927-4a74-94d9-5231cb649075 -->

- Theory counterparts: [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]] for on-disk layout as an idea, [[databases/15-lsm-trees-1|15 — LSM Trees 1: Why Appends: The LSM Idea]] for the credited flush-and-compact kinship, and [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]] for log-before-acknowledgement thinking.
- The visibility contract built on these segments: [[databases/engines/elasticsearch/08-transactions-and-concurrency-1|08 — Transactions and Concurrency 1: Refresh, Versions and Bulk]].
- Subject home: [[databases/engines/elasticsearch/index|Elasticsearch]].

## About this lesson
<!-- bite: 71fd9e21-6202-4494-b7f7-4855254a4a6e -->

**Level:** Intermediate. Lesson 10 of the Elasticsearch subject. Covers Lucene segments cut at refresh, the per-shard translog as durability bridge distinct from visibility, background merges discarding dead versions, and shard-copy disk arithmetic — with LSM kinship credited to core lesson 08 and Elasticsearch machinery taught in its own terms. Folded from the former NoSQL reference §7.2 shard phrasing (a shard as a Lucene index) adapted to Mama Put, and credited here rather than copied; no segment internals are claimed beyond the lifecycle this subject asserts. **WRITTEN-NOT-RUN throughout:** segment counts, translog replay outcomes and copy arithmetic are modelled in `scripts/diagrams/db_engines_elasticsearch.py` over the canonical seed; flush timings, merge behaviour under load and segment views are queued live checks on the pinned 8 line.
