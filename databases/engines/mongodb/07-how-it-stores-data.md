---
id: 5877305c-6d2c-4573-bdba-fc79a5c08475
---

# How It Stores Data

**Storage in MongoDB is a B-tree engine called WiredTiger holding documents in compressed blocks, backed by a journal that records writes before checkpoints flush pages to disk.**

## Before you start
<!-- bite: 24fc5121-5a45-49eb-bb66-b3285e38c8ff -->

You need:

- the durability promises from [[databases/engines/mongodb/06-transactions-and-concurrency|06 — Transactions and Concurrency]], especially what a journal wait buys;
- the theory counterparts: [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]] for pages and blocks, [[databases/15-lsm-trees-1|15 — LSM Trees 1: Why Appends: The LSM Idea]] for the contrasting storage shape, and [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]] for logs before data. This lesson teaches MongoDB's storage engine behaviour, and links back instead of repeating the theory.

**After this lesson you will be able to:**

1. trace a write through memory, journal, acknowledgement and checkpoint as four movements;
2. say what B-tree blocks, compression and the cache each size on this subject's models;
3. count documents per block, stored size at a stated ratio, and journal entries between checkpoints, all labelled modelled;
4. explain what an embedded update rewrites that a referenced update does not.

**How to study it:** every byte count here carries its label. No server was run while writing, so sizes, ratios and intervals are stated modelling assumptions with arithmetic asserted in Python, and the storage settings behind them are queued for your first live settings read. Treat the diagrams as the shapes to verify, not measurements.

## What storage in MongoDB is
<!-- bite: cf77aa7d-04b0-43f4-8217-eeef157af3a6 -->

A document the server acknowledged must survive a crash, so what does MongoDB write first, what does it flush later, and what does a checkpoint actually do? WiredTiger has been the default engine since the 3.2 line named in the reference material. Documents live in leaf blocks keyed for lookup, indexes hold their own B-trees, and a memory cache absorbs the difference between the speed of writes arriving and the speed of disks accepting them. The journal is the promise underneath the acknowledgement: until a checkpoint, the journal, not the data files, is what a crash recovery replays.

## Think of it like this
<!-- bite: a5160cdf-718f-4be4-9f3c-259d68f1b35b -->

Think of the write path as a kitchen notebook with a carbon copy. The cook writes the order in the notebook first — the journal — then works from the working copy at the pass, and only at tidy-up time, the checkpoint, are the working pages filed permanently. If the kitchen closes suddenly, the notebook still tells the next cook exactly what was promised.

**Where the picture stops working.** Paper notebooks are never compressed, evicted under memory pressure or replayed by machine at a thousand entries a second. The interesting storage questions — how much fits in a block, how fast replay catches up, what an update rewrites — begin where the paper runs out, and this lesson counts them on stated models.

## Where we stopped
<!-- bite: fe7c2854-6371-44ab-91f4-7d1a39e894e9 -->

[[databases/engines/mongodb/06-transactions-and-concurrency|Lesson 06]] ended with modelled transactions: portions guarded, orders committed or rolled back as one vector, and majority write concerns waiting for a second member's copy. This lesson goes one level below those promises, to the files under them. Nothing here needs new seed data; the modelled big copy of 50,000 orders from [[databases/engines/mongodb/05-indexes|lesson 05]] supplies the sizes.

## Terms used in this lesson
<!-- bite: 73493fd6-4dc4-4faf-a4b3-de2864626cf0 -->

1. **B-tree**: This is a balanced tree of blocks sorted by key, with documents in the leaves, the shape indexes and collections share here.
2. **Block**: This is a fixed-size unit of stored bytes holding compressed documents and index entries, the storage atom this lesson sizes.
3. **Journal**: This is the append-only log of writes, kept so a crash can replay committed work that checkpoints had not yet flushed.
4. **Checkpoint**: This is the periodic flush that writes cache pages consistently to the data files, after which older journal entries can be retired.
5. **Cache**: This is server memory holding hot blocks, sized by configuration, trading disk visits for memory pressure.

## More terms used in this lesson
<!-- bite: c25691be-7c02-4858-9c23-a56eb52bb2e7 -->

6. **Working set**: This is the data and indexes actively being read and written, the part of the collection that wants to live in cache.
7. **Eviction**: This is the cache removing older blocks to make room, paying disk visits later for the privilege.
8. **LSM**: This stands for log-structured merge tree, the other great storage shape, taught by the theory subject's merge-tree lesson. MongoDB's WiredTiger is a B-tree, not an LSM; the contrast matters for update and read shapes.

## 1. The write path in four movements
<!-- bite: bd14870e-2f41-4fa8-bfeb-7b2ecb883935 -->

Follow one guarded take from [[databases/engines/mongodb/06-transactions-and-concurrency|lesson 06]] down to disk:

1. **Change the page in memory.** The engine locates the dish document in cache or reads its block, and applies the decrement there.
2. **Append the journal record.** Before the change is safe to promise, its record reaches the journal. A write concern asking for journal durability waits exactly here, which is what `j: true` bought in the previous lesson.
3. **Acknowledge the commit.** The writer hears success with the durability its concern specified: memory-and-journal, majority copies, or stronger.
4. **Checkpoint writes pages later.** Periodically the engine flushes a consistent set of cache pages to the data files, and journal entries older than the checkpoint become replay history rather than lifeline.

The order is the durability story. Acknowledgement in movement three never means "already in the data files"; it means the journal, and any majority copies, hold enough to rebuild the change. A crash loses work only where the promise was weaker than the loss: an unjournalled, unreplicated acknowledgement survives in memory alone, and memory is the first thing a crash takes.

## 2. Blocks, compression and cache, sized honestly
<!-- bite: 990ab303-3108-492a-9264-be79fbfbb4d1 -->

WiredTiger stores each collection and each index as its own B-tree. Leaf blocks hold compressed documents; internal blocks hold separator keys steering searches down. Compression algorithms named for this engine in the reference material, including snappy and zstd, trade processor time for smaller blocks and less disk traffic; which algorithm your pinned server actually runs is a settings question for the first live run, and this lesson asserts no default. The cache sits in front of all of it: frequently read blocks stay in memory, cold blocks are evicted, and a working set larger than cache pays disk visits on the evicted part. [[databases/engines/mongodb/11-operating-it|Lesson 11]] turns that sentence into operating arithmetic.

Two modelled consequences follow, and worked examples 1 and 2 count them. First, documents per block is a division problem once you state a document size, and the answer is only as honest as the size you state. Second, compression multiplies that division unfavourably for raw-byte reasoning: the block holds whatever the compressed documents sum to, so stored size is raw size divided by a ratio you must state before you divide. The relational subject measured its heap in real pages; this subject, written without a server, states its estimates in the open and divides anyway, because the method is the lesson and the estimates are labelled.

Concurrency sits at document granularity in this engine: readers and writers touching different documents proceed together, which is why [[databases/engines/mongodb/06-transactions-and-concurrency|lesson 06]]'s guarded updates on separate dishes do not queue behind one another the way a table-level lock picture would suggest. The reference material's shorthand for that mechanism should be read as shorthand; the operational fact to carry is per-document progress.

## 3. Journal, checkpoints and the recovery replay
<!-- bite: ada664a4-a627-496f-be37-95aec12d82bd -->

Between checkpoints, the journal is the database's memory of its promises. Write rate therefore decides journal depth: at a stated 100 writes a second and a modelled 60-second checkpoint interval, 6,000 writes stand between checkpoints, and recovery replays them in order before opening fully. The interval is a modelling assumption in this lesson, to be read from your server's settings on the first live run; the multiplication is the transferable skill.

Updates carry a second storage cost, the rewrite. Changing a field inside a document rewrites storage for that document on its block; changing one embedded variant therefore rewrites the whole dish document's modelled bytes, while the same change in a referenced variant document rewrites only that smaller document. Embedding bought one read in [[databases/engines/mongodb/02-modelling-the-data|lesson 02]] and pays here, at a modelled ratio worked example 4 counts. Growing documents can also force block splits and relocation work in the tree, another reason [[databases/engines/mongodb/02-modelling-the-data|lesson 02]] bounded its arrays: an array that grows by appending rewrites and may move its document repeatedly, while a bounded recent slice plus a referenced overflow does not.

## Worked example 1: documents in a block, on stated sizes
<!-- bite: 37195229-8fb9-4762-b257-733614a8e5c3 -->

**Formula.** Documents per block $= \lfloor \text{block bytes} / \text{modelled bytes per document} \rfloor$.

**Knowns:** a stated modelled block of 4096 bytes. Illustrative document sizes, not measurements: a dish at 256 bytes and an order at 320 bytes.

**Want:** dishes per block and orders per block on this model $= ?$

## Worked example 1 continued: documents in a block, on stated sizes
<!-- bite: acb13f33-11c5-448b-925f-25cbf3dd4a8e -->

**Put in the values:** dishes $\lfloor 4096 / 256 \rfloor = \mathbf{16}$ per block. Orders $\lfloor 4096 / 320 \rfloor = \mathbf{12}$ per block, since $12 \times 320 = 3840$ bytes fit and a 13th would need 4160. Real leaf pages hold compressed documents with per-block overhead and free space for future growth, so a live server's packing will differ; the labelled estimates exist so the division method, and its sensitivity to stated sizes, is unmistakable.

![Documents per 4096-byte block at modelled sizes: 16 dishes, 12 orders, estimates not measurements.](images/mongo-06-docs-per-block.svg)

## Worked example 2: compression multiplies the raw size honestly
<!-- bite: 0b3c37b6-5547-4236-812d-393e6abc7caa -->

**Formula.** Raw modelled bytes $=$ documents $\times$ modelled bytes each; stored bytes $=$ raw bytes divided by the stated ratio.

**Knowns:** the modelled big copy holds 50,000 orders at a stated illustrative 320 bytes each. The stated modelled compression ratio is 4 to 1.

**Want:** raw bytes and stored bytes on this model $= ?$

## Worked example 2 continued: compression multiplies the raw size honestly
<!-- bite: b21e62fc-593c-4bfc-a1a4-9902dd6b9913 -->

**Put in the values:** raw modelled size $= 50000 \times 320 = \mathbf{16000000}$ bytes. At the stated 4-to-1 ratio, stored size $= 16000000 / 4 = \mathbf{4000000}$ bytes. Neither number was measured: the document size and the ratio are the illustration's stated assumptions, chosen so the multiplication is checkable. On your live server the same question is a settings and statistics read, and the ratio you observe there replaces 4 in this formula without changing the method.

![Modelled stored size at a stated 4-to-1 ratio: 16,000,000 raw bytes becoming 4,000,000 stored bytes.](images/mongo-06-compression.svg)

## Worked example 3: the journal window between checkpoints
<!-- bite: 5685176a-4e4a-4b5c-9d15-711f02357e9c -->

**Formula.** Journalled writes between checkpoints $=$ checkpoint interval $\times$ writes per second; replay seconds $=$ entries divided by entries replayed per second.

**Knowns:** a stated modelled checkpoint interval of 60 seconds and a modelled rate of 100 writes per second. Replay is modelled at 1,000 entries per second.

**Want:** writes in the window, and modelled replay time $= ?$

## Worked example 3 continued: the journal window between checkpoints
<!-- bite: 9605da72-c0da-4fd5-bab9-07a643b00c3f -->

**Put in the values:** writes in the window $= 60 \times 100 = \mathbf{6000}$. Replay time $= 6000 / 1000 = \mathbf{6}$ seconds on the model. The interval and both rates are stated assumptions queued against a settings read; what transfers is the shape of the question to ask any database: how much promised work stands only in the journal right now, and how long would replaying it take? The relational subject's write-ahead log answers the same shape in different files.

![The modelled journal window: 6000 writes between checkpoints at a stated 100 per second, replayed in 6 modelled seconds.](images/mongo-06-journal-window.svg)

## Worked example 4: what an embedded update rewrites
<!-- bite: 512b4e91-b605-4532-8a4e-4a03a5283c00 -->

**Formula.** Rewrite ratio $=$ whole modelled dish document bytes divided by modelled variant bytes, when one embedded variant changes.

**Knowns:** stated illustrative sizes: a dish document at 512 bytes, one variant subdocument at 120 bytes.

**Want:** bytes rewritten embedded against referenced, and their ratio $= ?$

## Worked example 4 continued: what an embedded update rewrites
<!-- bite: 311064c0-12a3-4258-987b-a7d1a0690113 -->

**Put in the values:** embedded, changing one variant's price rewrites the modelled **512 bytes** of the dish document. Referenced, it rewrites the variant's own modelled **120 bytes**. The ratio is $512 / 120 = \mathbf{4.27}$, the storage price of [[databases/engines/mongodb/02-modelling-the-data|lesson 02]]'s one-read menu. Ratios near 1 say embed freely; ratios like this one, multiplied by write frequency, are how a hot embedded array becomes a storage problem. The sizes are estimates; the comparison they enable is the lesson.

![Modelled rewrite cost: an embedded variant change rewrites 512 bytes against 120 referenced, a ratio of 4.27.](images/mongo-06-rewrite-cost.svg)

## Common pitfalls
<!-- bite: 0f67ae83-cb61-47de-a40b-d26b21b96268 -->

1. **Believing acknowledgement means data files.** It means the durability your concern bought: journal, majority copies, or memory alone. Checkpoints lag by design.
2. **Sizing storage from unlabelled estimates.** Documents-per-block and compression answers are only as good as the sizes and ratios stated. State them, as the worked examples do, or measure them live.
3. **Assuming a default compression algorithm.** Options are named in the reference material; your server's setting is the fact. Read it before quoting ratios.
4. **Growing embedded arrays hotly.** Every append rewrites and may relocate the document. Bound the array, reference the overflow, as [[databases/engines/mongodb/02-modelling-the-data|lesson 02]] modelled.
5. **Starving the cache, then blaming the disk.** A working set larger than cache pays evictions on every pass. [[databases/engines/mongodb/11-operating-it|Lesson 11]] counts that budget.
6. **Ignoring the journal window in recovery hopes.** Promised work between checkpoints replays before opening. Size the window before promising a recovery time.

## Limits: where storage choices bend
<!-- bite: 8e8432aa-4899-4b8f-be01-cffa3c980c5a -->

- **Every size here is a stated estimate.** Block packing, compression ratios and checkpoint intervals are modelling assumptions with asserted arithmetic, queued against settings reads on the pinned `mongo:7`. No storage statistic was observed while writing.
- **B-tree shape has its own costs.** Updates rewrite leaves, growth splits blocks, and hot keys cluster work; the merge-tree contrast in the theory subject explains the alternative shape MongoDB did not choose here.
- **Compression trades processor for disk.** Smaller blocks help capacity and scans, and decompression taxes the processor on the way back out.
- **The journal is a window, not a backup.** It replays recent promises after a crash; [[databases/engines/mongodb/10-backups-and-recovery|lesson 10]] owns keeping data beyond that window.

## Check your understanding
<!-- bite: 92d4381f-2a11-40c1-ad72-3b3191fb6e9e -->

Try each one before you open the answer.

1. <!-- q: mcq id="e4b7f7ad" -->
   A write is acknowledged with a journal wait. A crash follows before any checkpoint. What rebuilds the write at recovery?

   - [ ] The data files, which already hold it
   - [x] The journal record, replayed by the engine
   - [ ] The client's memory of sending it
   - [ ] The next checkpoint, whenever it happens

   <details><summary>Answer</summary>

   The journal. Acknowledgement with a journal wait means the log record is durable; checkpoints flush pages later, and recovery replays the journal entries since the last checkpoint.
   </details>

2. <!-- q: exact id="a186ff9d" answer="16" -->
   At a modelled 256 bytes per dish in a 4096-byte block, how many dishes fit per block on the model?

   <details><summary>Answer</summary>

   16. $\lfloor 4096 / 256 \rfloor = 16$, an estimate-driven packing count from worked example 1, not a measured page fill.
   </details>

3. <!-- q: open id="3f1d402c" -->
   Why does changing one embedded variant rewrite more than the variant?

   <details><summary>Answer</summary>

   Model answer: storage rewrites the document containing the variant. At the modelled 512 bytes against 120, the ratio is $512 / 120 = 4.27$, the update price of the one-read embedding from [[databases/engines/mongodb/02-modelling-the-data|lesson 02]].
   </details>

4. <!-- q: exact id="05149569" answer="6000" -->
   At a modelled 100 writes per second over a stated 60-second checkpoint interval, how many writes stand in the journal window?

   <details><summary>Answer</summary>

   6000. The window product $60 \times 100 = 6000$ is worked example 3's model; the interval itself is queued for a live settings read.
   </details>

5. <!-- q: mcq id="dade198f" -->
   Which sentence about compression in this lesson is honest?

   - [x] Algorithms such as snappy and zstd are named options, and the ratio used here is a stated modelling assumption
   - [ ] The server was measured compressing Mama Put orders 4 to 1
   - [ ] Compression is why documents need no journal
   - [ ] Every block holds exactly 16 dishes

   <details><summary>Answer</summary>

   The 4-to-1 ratio and the block packing are labelled illustrations so the arithmetic can be checked. No server ran, no ratio was measured, and packing follows the sizes you state.
   </details>

## Check your understanding: worked problems
<!-- bite: c535ba5f-9f4f-4c0a-969e-550a55a72cf8 -->

Fresh models, same methods. The first two answers are asserted in the diagram script's quiz checks.

1. <!-- q: exact id="ab977a0e" answer="32" -->
   At a modelled 128 bytes per document, how many documents fit in a 4096-byte block?

   <details><summary>Answer</summary>

   32. $\lfloor 4096 / 128 \rfloor = 32$, worked example 1's division with a fresh stated size.
   </details>

2. <!-- q: exact id="a2d47cbb" answer="450" -->
   A stated checkpoint interval is 90 seconds and the modelled write rate is 5 per second. How many writes stand in the journal window?

   <details><summary>Answer</summary>

   450. $90 \times 5 = 450$ entries, the same window multiplication as worked example 3.
   </details>

3. <!-- q: open id="20b340f0" -->
   State the four movements of a journal-waited write in order, and say which movement a checkpoint belongs to.

   <details><summary>Answer</summary>

   Model answer: change the page in memory, append the journal record, acknowledge the commit, and flush pages at checkpoint later; the checkpoint is the fourth movement, after acknowledgement, which is why the journal carries promises in between.
   </details>

4. <!-- q: open id="40e0b6ec" -->
   At the modelled sizes 512 and 120 bytes, a menu team embeds a frequently edited variant into the dish. Using worked example 4's ratio, say what they pay per edit and when referencing wins.

   <details><summary>Answer</summary>

   Model answer: each edit rewrites 512 modelled bytes against 120 referenced, a 4.27 ratio. Referencing wins when that variant changes often enough, or grows, that the rewrite premium outweighs the extra read [[databases/engines/mongodb/02-modelling-the-data|lesson 02]] counted.
   </details>

## Practice: read your storage settings
<!-- bite: 7a424096-d88f-4e14-bcbd-0ef6708419b7 -->

1. On your first live server, read the storage settings you can find: engine, compression choice, cache size. Write them beside this lesson's stated assumptions and mark each assumed-versus-observed.
2. Recompute worked examples 1 and 2 with one setting you observed, and keep the arithmetic, discarding only the estimates it replaces.
3. Estimate your journal window from a checkpoint interval setting and a write rate you can observe, and write the replay count beside the model's 6,000.
4. Pick one embedded field on the seed dishes and state the rewrite ratio your observed sizes imply.

**Done when** every number you quote from this lesson in your notes carries a label: observed on your server, or modelled here with its stated assumption beside it.

## Before moving on
<!-- bite: 26ae5aaf-9f9c-48e0-b186-900ff7dd7793 -->

You are ready for the next note when you can, without looking:

- recite the four movements of a write and place the checkpoint among them;
- divide stated sizes into block counts and stored sizes, labelling every estimate;
- say what recovery replays, and why an embedded update rewrites a whole document.

**Recap:** WiredTiger holds compressed B-tree blocks in front of a journal; acknowledgement spends the journal before checkpoints spend pages; compression and cache are sized by stated ratios and budgets; and embedding's one read is repaid as whole-document rewrites. All sizes here are labelled models awaiting your settings read.

**Previous:** [[databases/engines/mongodb/06-transactions-and-concurrency|06 — Transactions and Concurrency]].

**Next:** [[databases/engines/mongodb/08-replication-and-scaling-1|08 — Replication and Scaling 1: Replica Sets and Sharding]]. The journal promise meets other members: replica sets, elections, and spreading data across shards.

## Related
<!-- bite: 8f2264fb-6efe-46df-9957-2912459bf335 -->

- Theory counterparts: [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]], [[databases/15-lsm-trees-1|15 — LSM Trees 1: Why Appends: The LSM Idea]] for the contrasting storage shape, and [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]].
- The same write-path question answered in the relational engine: [[databases/engines/postgresql/06-how-it-stores-data|PostgreSQL 06 — How It Stores Data]], where page counts and log positions were measured on scratch runs this subject can only model.
- Subject home: [[databases/engines/mongodb/index|MongoDB]].

## About this lesson
<!-- bite: 352d057e-1010-41ce-90f0-bb8342479900 -->

**Level:** Intermediate. Part of the MongoDB subject. Covers the WiredTiger B-tree engine, compressed blocks, the memory cache and eviction pressure, the journal-first write path, checkpoints and recovery replay, and embedded-update rewrite cost. Folded from the former NoSQL reference section 3.1 on internal storage, with its default-engine and compression facts carried conservatively and its concurrency shorthand not repeated as a mechanism claim. Written, not run: block packing at modelled sizes, a stated 4-to-1 compression illustration, a modelled 60-second checkpoint window of 6,000 writes replaying in 6 modelled seconds, and a 512-against-120 rewrite ratio are arithmetic asserted in `scripts/diagrams/db_engines_mongodb.py`; engine settings, compression choice and checkpoint behaviour are queued for a live settings read on the pinned `mongo:7`.
