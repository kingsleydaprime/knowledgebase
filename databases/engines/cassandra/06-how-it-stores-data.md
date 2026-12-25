---
id: 0f87b7e4-044a-4d35-bf90-c2120233b16f
---

# How It Stores Data

**Storage in Cassandra is the LSM design of the home subject, per table and per node: a sequential commit log records every write for crash replay, an in-memory memtable buffers writes in sorted order, a flush writes that memtable as one immutable SSTable, a sorted string table, on disk, and background compaction merges SSTables into fewer files, dropping overwritten copies and, when safe, deleted keys with their tombstones.**

## Before you start
<!-- bite: 3fe6c7f5-6bbc-4b35-9984-2064910d641d -->

You need:

- the seeded tables from [[databases/engines/cassandra/05-transactions-and-concurrency|05 — Transactions and Concurrency]], plus permission to experiment on a throwaway table;
- the home-subject theory first: [[databases/15-lsm-trees-1|15 — LSM Trees 1: Why Appends: The LSM Idea]] owns log-structured merge theory, memtable and compaction ideas in general. This lesson teaches Cassandra's own machinery: its commit log, per-table memtables, SSTable files with bloom filters, and its compaction strategies, and links back instead of repeating the theory.

**After this lesson you will be able to:**
1. trace one write through commit log and memtable to a flush;
2. read two modelled SSTables and say which copy a read returns, file by file;
3. account for compaction in bytes and entries, including the tombstone it drops;
4. state the two compaction strategies this subject models and what each spends.

**How to study it:** every byte count here is a labelled Python model on the modelled menu table. No SSTable was flushed on a real node while writing, and the lesson says so wherever a shape is quoted.

## What storage in Cassandra is
<!-- bite: a77b0047-0087-4544-93d3-3e48c1ea8bff -->

Cassandra never overwrites a file to accept your write, so how do the commit log, memtable flushes and SSTable compaction divide durability, speed and space? Cassandra Query Language writes never update a file in place. Each SSTable carries a bloom filter so a read can skip files that certainly lack the key, and an index of where partitions live inside the file. Reads reconcile memtable and files newest first, exactly the layered picture the theory counterpart drew, now with Cassandra's names and operators attached.

## Think of it like this
<!-- bite: 758ada73-c71e-49e5-aa44-da84acc2b18d -->

Think of the commit log as Mama's order pad by the phone: every order written in ink, in sequence, before the kitchen acts. The memtable is the day's ticket spike, tickets pinned in customer order as they arrive. When the spike fills, the tickets are copied in order into a bound ledger file, an SSTable, and a fresh spike is started. Compaction is the evening rebinding: ledgers merged into one clean ledger, struck-through tickets removed, duplicates kept only in their newest form.

**Where the picture stops working.** Paper ledgers are rebound whole once. Cassandra compaction runs continuously in the background, in parts, while writes keep landing, and it may only drop a tombstone once every replica has seen the delete and the grace period has passed. The rebinding is a tenant in the same kitchen, competing for hands with service, which is [[databases/engines/cassandra/09-operating-it|lesson 09]]'s operating problem.

## Where we stopped
<!-- bite: 7ec8d082-36cb-45f3-a55a-8d8790180fdb -->

[[databases/engines/cassandra/05-transactions-and-concurrency|Lesson 05]] ended with consistency levels counting acknowledgements across replicas and a lightweight transaction racing for the last portions. This lesson goes one level down, onto one node and one modelled table, `menu_by_vendor`, and follows those same portions writes into log, memory and files.

## Terms used in this lesson
<!-- bite: c5a6d367-f0cf-466b-a005-ca715f967211 -->

1. **Commit log**: This is the sequential log of writes, appended before the memtable change is acknowledged, and replayed into the memtable after a crash. Segments are recycled once their writes have flushed.
2. **Memtable**: This is the in-memory sorted buffer for one table. Writes land here after the commit log, and reads check it first.
3. **SSTable**: This stands for sorted string table. It is one immutable file written by one flush, holding partitions in token and clustering order with a bloom filter and a partition index.
4. **Flush**: This is the moment a full memtable is frozen and written as one new SSTable. The commit log segments covering those writes become recyclable.
5. **Tombstone**: This is a deletion marker written as data, because immutable files cannot have rows removed from them. It hides older copies until compaction proves nobody else holds them.
6. **Compaction**: This is the background merge of SSTables into fewer files. It keeps the newest copy of each cell, drops overwritten history, and drops tombstones only when safe across replicas.

## 1. The write path: log first, memory second, file later
<!-- bite: 7577f77d-cb1e-4da1-9cb1-578eb62c98ae -->

The order matters and is testable. One `INSERT` or `UPDATE` appends its record to the commit log, applies the cells to the memtable, and only then is acknowledged at the chosen consistency level. After a crash, the commit log replays undflushed writes back into the memtable, so acknowledged writes survive even though no SSTable yet holds them. Reads check the memtable first, then SSTables newest to oldest, reconciling by timestamp as [[databases/engines/cassandra/05-transactions-and-concurrency|lesson 05]] taught.

Memory is the model's fiction made useful: the numbers in the worked examples use small modelled byte sizes so the accounting fits on one page. On a real node the memtable flush threshold is a configured size per table, the commit log lives on its own disks in a well-run deployment, and `nodetool` reports both. [[databases/engines/cassandra/09-operating-it|Lesson 09]] turns those instruments on.

## 2. Flushes make SSTables, and SSTables are never edited
<!-- bite: 158442f8-4501-40ff-a32e-984240f6f789 -->

When a memtable fills, Cassandra freezes it, writes one SSTable for that table in sorted order, and starts a fresh memtable. The file then never changes. An update to Jollof portions from 20 to 17 writes new cells into the live memtable; the older value remains in the older file, shadowed at read time. A delete of Fried rice writes a tombstone cell; the older file's Fried rice row stays on disk until compaction merges the files and removes both. This is the home subject's layered read with Cassandra's flush mechanics attached, and worked examples 2 and 3 count it on the modelled menu.

## 3. Compaction strategies: size-tiered and leveled
<!-- bite: d6862ff2-f573-4aa7-a211-22bf7698a835 -->

Two strategies dominate practice. Size-tiered compaction groups SSTables of similar size and merges them, the long-standing default posture: cheap writes, paid for in read amplification while several same-size files coexist and in extra space, since a merge needs room for inputs and output. Leveled compaction keeps SSTables in non-overlapping size bands per level, so a key lives in at most one file per level: reads get cheaper and steadier, paid for in more rewrite work. Either way, compaction drops a tombstone only when the delete has had its grace period on every replica, the `gc_grace_seconds` horizon [[databases/engines/cassandra/07-replication-and-scaling|lesson 07]] meets again in repair: drop it sooner and a lagging replica can resurrect the deleted row from its older copy when it rejoins.

Compaction also compresses. Sorted immutable files compress well, and Cassandra compresses SSTable chunks by default posture; the modelled bytes in this lesson are uncompressed teaching bytes, labelled so, because the accounting lesson survives compression unchanged.

## Worked example 1: three writes through log and memtable
<!-- bite: 98ea0bd1-6d2c-44e1-a713-adc0bbb9e2aa -->

**Formula.** Every acknowledged write touches the commit log once and the memtable once before any file exists for it: log records $=$ writes, memtable cells $=$ writes until the first flush.

**Knowns:** the modelled menu receives three writes with no flush between them: Jollof falls to 17 portions, Suya rises to 9 after the [[databases/engines/cassandra/05-transactions-and-concurrency|lesson 05]] race, and Fried rice is deleted.

**Want:** commit log records, memtable cells held, and SSTables written $= ?$

## Worked example 1 continued: three writes through log and memtable
<!-- bite: 8a613a12-6c59-4111-994b-9be991d5578c -->

**Put in the values:** commit log records $\mathbf{3}$, one sequential append per write. Memtable cells held: $\mathbf{3}$, two portion values and one tombstone. SSTables written so far: $\mathbf{0}$, because no flush has run in the model. If the node crashed at this instant, replay of those 3 records rebuilds exactly that memtable, which is the durability bargain: sequential log first, sorted files later, the same shape the theory counterpart measured for other engines.

![A modelled write lands in the commit log and memtable first, and only a later flush writes one sorted SSTable.](images/cass-06-write-path.svg)

## Worked example 2: two flushes layered by age
<!-- bite: 4f73cf04-fdba-4f12-88d9-968965873f6e -->

**Formula.** Read newest layer first: memtable, then SSTables newest to oldest. The first copy found wins, and a tombstone means absent.

**Knowns:** an older modelled SSTable holds Jollof portions 20, Suya portions 12 and Fried rice portions 9, three entries of 100 modelled bytes each. A newer SSTable holds Suya portions 9, Fried rice tombstone of 40 modelled bytes, and Jollof portions 17, three entries totalling 240 modelled bytes.

**Want:** stored entries and bytes, and the read result for each dish $= ?$

## Worked example 2 continued: two flushes layered by age
<!-- bite: c27ffe3d-a2fd-40e9-9d68-6653e0b7542c -->

**Put in the values:** stored entries are $3 + 3 = \mathbf{6}$ and stored bytes are $300 + 240 = \mathbf{540}$ modelled bytes. Reads return Jollof $\mathbf{17}$ from the newer file, Suya $\mathbf{9}$ from the newer file, and Fried rice $\mathbf{absent}$, stopped by the tombstone before the older file's row is even considered. Six entries stored for two live keys: the layered cost the home subject counted, now in menu portions.

![Two modelled SSTables layer an older menu file under a newer one carrying updates and a tombstone.](images/cass-06-flush-tables.svg)

## Worked example 3: compaction accounting in bytes
<!-- bite: 335f505f-f351-41d0-a5c5-281c1657f8aa -->

**Formula.** Output bytes $=$ live entries kept after merging. Space amplification before the merge $=$ stored bytes $\div$ live bytes.

**Knowns:** the 540 modelled stored bytes and 6 entries from worked example 2. Live keys are Jollof at 17 and Suya at 9, each a 100 modelled byte entry.

**Want:** output entries and bytes, bytes freed, and amplification before the merge $= ?$

## Worked example 3 continued: compaction accounting in bytes
<!-- bite: fa6ee769-681b-4bb0-91a2-832afd625bf7 -->

**Put in the values:**

- Output entries: $\mathbf{2}$, Jollof 17 and Suya 9.
- Output bytes: $2 \times 100 = \mathbf{200}$ modelled bytes.
- Bytes freed when the merge finishes: $540 - 200 = \mathbf{340}$.
- Space amplification before: $540 / 200 = \mathbf{2.7}$ times.

The tombstone and its older Fried rice copy leave together in this model, which assumes the grace and replica conditions of section 3 are met; on a live run that assumption is the first thing to verify, because a premature tombstone drop is how deleted rows resurrect. Until the merge runs, notice, the delete in worked example 1 made the modelled table bigger: 540 stored bytes for a menu that logically holds 200.

![Modelled stored bytes fall from 540 across two SSTables to 200 live bytes after compaction merges them.](images/cass-06-compaction-bytes.svg)

## Worked example 4: bloom filters skip files on a read
<!-- bite: 31b9b2d3-00cc-4539-b167-1b75f1d61269 -->

**Formula.** Files opened $=$ layers whose bloom filter does not say certainly absent, newest first, stopping at the first hit or tombstone.

**Knowns:** an empty memtable and the two modelled SSTables from worked example 2, each with a bloom filter. Two reads: a key in neither file, and Jollof, held in both files with the newer value winning.

**Want:** files opened for each read $= ?$

## Worked example 4 continued: bloom filters skip files on a read
<!-- bite: b3b3fa4b-a489-4de8-9e1e-e3f79a46003e -->

**Put in the values:** for the absent key, both filters say certainly absent, so $\mathbf{0}$ files are opened and the answer absent is certain. For Jollof, the newer file's filter says maybe present, that file opens, returns 17, and the read stops: $\mathbf{1}$ file opened. A false positive would open the newer file needlessly and still never hide the older value; that asymmetry, certain absence per file with possible false presence, is what makes layered reads practical, exactly as the home subject taught.

![A modelled bloom filter lets an absent key open zero files and stops a Jollof read after one file.](images/cass-06-bloom-reads.svg)

## Common pitfalls
<!-- bite: 6cbe675a-3546-423b-99d6-76bb9be2e620 -->

1. **Expecting deletes to free space.** Deletes write tombstones. Space returns only when compaction merges every older copy away and the grace conditions hold, worked example 3.
2. **Treating the commit log as a backup.** It is replay material for unflushed writes, recycled after flush. [[databases/engines/cassandra/08-backups-and-recovery|Lesson 08]] is backups.
3. **Reading counters or file lists immediately after a flush and calling them settled.** Compaction and statistics trail the write path; [[databases/engines/cassandra/09-operating-it|lesson 09]] quotes windows with its numbers.
4. **Filling disks and compacting anyway.** A merge can need room for inputs and output at once. Headroom is an operating requirement, not slack to tune away.
5. **Choosing a compaction strategy by fashion.** Size-tiered spends reads and space to save writes; leveled spends writes to save reads. The workload decides, section 3.
6. **Dropping tombstones early in your head.** The modelled merge drops one only after grace and replica agreement. Premature drops resurrect deleted rows, which repair in [[databases/engines/cassandra/07-replication-and-scaling|lesson 07]] must then fight again.

## Limits: where this storage bends
<!-- bite: ed22ede4-f8aa-422a-a00b-ec8ba26c571e -->

- **Reads pay for layers.** Bloom filters bound point reads, but wide partition reads still reconcile cells across memtable and files.
- **Compaction competes with service.** Background merges share disk and CPU with foreground writes and reads, and fall behind visibly when write inflow outruns them, [[databases/engines/cassandra/09-operating-it|lesson 09]].
- **Old versions linger by design.** Space amplification between compactions is normal operating state, counted at 2.7 before the modelled merge.
- **Compression and real sizes are node-shaped.** Modelled bytes here are uncompressed teaching units; a live node's numbers depend on its compression settings and data, queued for the live run.

## Check your understanding
<!-- bite: c742892a-02fd-42e4-bb95-33628f6fe11c -->

Try each one before you open the answer.

1. <!-- q: mcq id="f41cc347" -->
   A write is acknowledged, then the node crashes before any flush. Where does the value survive?

   - [ ] In an SSTable, because every write flushes
   - [x] In the commit log, replayed into the memtable on restart
   - [ ] Nowhere; unflushed writes are lost by design
   - [ ] In the bloom filter

   <details><summary>Answer</summary>

   The commit log, section 1. Replay rebuilds the memtable from its sequential records, worked example 1.
   </details>

2. <!-- q: exact id="7f977f5d" answer="340" -->
   Stored modelled bytes are 540 before compaction and 200 after. How many modelled bytes does the merge free?

   <details><summary>Answer</summary>

   340 bytes: $540 - 200 = 340$, worked example 3.
   </details>

3. <!-- q: open id="02124c2d" -->
   Fried rice reads absent although its row sits in the older SSTable. Explain the read in two sentences.

   <details><summary>Answer</summary>

   Model answer: the newer SSTable holds a tombstone for Fried rice, and reads stop at the first tombstone newest-first. The older row contributes disk bytes until compaction merges both away, worked example 2.
   </details>

4. <!-- q: mcq id="b2484576" -->
   A key's bloom filter in the newer SSTable says certainly absent. What can the reader safely do?

   - [ ] Stop the whole search; the key exists nowhere
   - [x] Skip that file; absence is certain for that file only
   - [ ] Open the file anyway to be sure
   - [ ] Rebuild the filter first

   <details><summary>Answer</summary>

   Skip that file and continue to older layers, worked example 4. Bloom filters have no false absences, per file.
   </details>

5. <!-- q: open id="a34a01bf" -->
   Why can a delete make a table's disk usage rise before compaction runs?

   <details><summary>Answer</summary>

   Model answer: immutable files cannot be edited, so the delete writes a new tombstone entry into the memtable and its next flush, while the deleted row's bytes remain in older files until a merge drops both, worked examples 2 and 3.
   </details>

## Check your understanding: worked problems
<!-- bite: 50512ff5-a650-4034-989c-c8f676f19712 -->

Fresh files, same accounting.

1. <!-- q: exact id="298be3cb" answer="3" -->
   An older file holds entries for keys a, b and c. A newer file holds a new b, a tombstone for c, and d. After a merge drops overwritten and deleted keys, how many live entries remain?

   <details><summary>Answer</summary>

   3 live entries: a, the new b, and d. The old b is overwritten and c leaves with its tombstone, worked example 3's shape.
   </details>

2. <!-- q: exact id="eb3a10f2" answer="0" -->
   An absent key consults two modelled bloom filters and both say certainly absent. How many files does the read open?

   <details><summary>Answer</summary>

   0 files, worked example 4's absent read on the modelled menu.
   </details>

3. <!-- q: open id="6fa3407a" -->
   A memtable holds three modelled writes and no flush has run. State what a crash loses, what replay restores, and what file count proves it.

   <details><summary>Answer</summary>

   Model answer: nothing acknowledged is lost; replay of the three commit log records restores the three cells, and the SSTable count staying at 0 before the flush is the proof shape, worked example 1.
   </details>

4. <!-- q: exact id="a319d4ff" answer="200" -->
   A merge output holds 2 live entries of 100 modelled bytes each. What is the output size in modelled bytes?

   <details><summary>Answer</summary>

   200 modelled bytes: $2 \times 100 = 200$, worked example 3.
   </details>

## Practice: follow three writes to files
<!-- bite: 1c583842-3e97-4cad-ae1e-c51eea6bf865 -->

1. On a throwaway modelled or live table, write the three menu changes from worked example 1 with no flush between them. Predict log records 3, memtable cells 3, files 0.
2. Force or await flushes until two SSTables exist, then record their sizes. Compare the story, not the exact bytes, with the modelled 300 and 240.
3. Read Jollof, Suya and the deleted Fried rice. Predict 17, 9 and absent before running.
4. Let compaction merge the files and record live entries against stored entries before the merge.

**Done when** your sheet shows the write path in order, the layered reads 17, 9 and absent, and a before-and-after entry count where the tombstone leaves with its older copy.

## Before moving on
<!-- bite: 949f34e2-ec03-45d7-8e6c-fb8dc4b20935 -->

You are ready for the next note when you can, without looking:

- narrate log, memtable, flush and SSTable for one write;
- account for a compaction in entries and bytes;
- say when a tombstone may finally leave.

**Recap:** writes append to the commit log and land in the memtable; flushes write immutable SSTables newest fields on top; compaction merges them, counted here at 540 modelled bytes stored falling to 200 live, freeing 340, with bloom filters keeping point reads to zero or one file opened. Deletes add tombstones until that merge proves they can leave.

**Previous:** [[databases/engines/cassandra/05-transactions-and-concurrency|05 — Transactions and Concurrency]].

**Next:** [[databases/engines/cassandra/07-replication-and-scaling|07 — Replication and Scaling]]. The files you just merged live on several nodes now: placement, datacentres and repair decide which copies exist where.

## Related
<!-- bite: 3bb308ac-a552-4439-9237-b8740096ef86 -->

- Home-subject theory: [[databases/15-lsm-trees-1|15 — LSM Trees 1: Why Appends: The LSM Idea]].
- Operating consequences: [[databases/engines/cassandra/09-operating-it|09 — Operating It]] in this subject.
- Subject home: [[databases/engines/cassandra/index|Cassandra]].

## About this lesson
<!-- bite: 759b0d81-e70d-4df7-896b-4fd5e9a9a1df -->

**Level:** Intermediate. Part of the Cassandra subject. Covers the commit log and memtable write path, flushes producing immutable SSTables, layered reads with bloom filters, tombstones, and size-tiered versus leveled compaction accounted at 540 to 200 modelled bytes on the menu table. The LSM theory is credited to and linked from [[databases/15-lsm-trees-1|LSM Trees]] in the databases subject; this lesson teaches Cassandra's per-table machinery only. Folded in part from the former NoSQL reference section 5.1's write-optimised summary, credited here. **Written, not run:** no flush or compaction was observed on a server while writing; byte sizes are uncompressed teaching models asserted in the diagram script, and observing real SSTables, `nodetool compactionstats` and tombstone drop timing is queued for the live run.
