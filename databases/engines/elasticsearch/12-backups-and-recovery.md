---
id: 9b5b365c-df27-4f61-9461-f0c365448173
---

# Backups and Recovery

**Recovery in Elasticsearch has two roads: restore a snapshot of the index from a repository, or rebuild the index from the source of truth — and for a search copy beside PostgreSQL, the second road is always open.**

## Before you start
<!-- bite: 0d252701-1712-494e-9407-2b29fa5d3887 -->

You need:

- the shard copies and counts of [[databases/engines/elasticsearch/11-replication-and-scaling|11 — Replication and Scaling]], and the rebuildable-copy rule of lesson 02;
- the theory counterpart first: [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]] owns recovery points and restore drills as ideas. This lesson teaches Elasticsearch's two roads back — snapshot repositories with restore-and-count, and the centrepiece rebuild from PostgreSQL — and links back instead of re-teaching the theory.

**After this lesson you will be able to:**

1. register a snapshot repository (filesystem or S3 named), take a snapshot, and restore it under a new name with verification counts;
2. execute the rebuild drill: delete the dishes index, bulk-reindex the six canonical rows from PostgreSQL in batches, and verify document and availability counts;
3. choose between restore and rebuild by repository health and record freshness, with the counts that decide priced.

**How to study it:** no server was run for this subject, so every repository, snapshot and restore shape is WRITTEN-NOT-RUN and every count is modelled in Python, asserted in `scripts/diagrams/db_engines_elasticsearch.py`. The drill's steps are the lesson; your live node's replies are the queued confirmation.

## What backups and recovery in Elasticsearch is
<!-- bite: ed03f2fb-8a37-428b-910f-382a60678de7 -->

The search index is only a copy, so why snapshot it at all — and when the copy is gone or wrong, which road back is faster: restore a snapshot, or rebuild from PostgreSQL? A snapshot repository is external storage the cluster writes snapshot files to: a filesystem repository backed by a shared directory, or an S3-style object repository mounted through its repository plugin, both named here as written shapes. A snapshot captures shard copies at a point in time; restoring lays them back down as a (renamed) index whose document count you then verify. Rebuilding skips the repository entirely: delete the suspect index, read the canonical rows from PostgreSQL, bulk-index them fresh under the lesson 02 mapping, and count to agreement.

The centrepiece of this subject is the second road, because it is the one that can never be lost with the copy: PostgreSQL holds the record (lesson 02), so the worst search disaster is a scripted reindex and a verification count. Snapshots earn their place for speed and for indexes too large or too derived to rebuild cheaply — priced honestly in worked example 4, neither oversold nor dismissed.

## Think of it like this
<!-- bite: caa3b58d-b788-44fd-9ac7-835b90f12753 -->

Think of the menu binder from lesson 10 again. A snapshot is photocopying the whole binder to a fireproof box kept by a neighbour (the repository): whole-binder insurance, taken in minutes, restored by carrying the box home. Rebuilding is retyping the menu from the kitchen's order book (PostgreSQL), which never leaves the kitchen: slower per dish, impossible to lose along with the binder, and the reason the binder is allowed to be mere paper.

**Where the picture stops working.** Real snapshot repositories need registration plumbing (the cluster must be allowed the filesystem path, or hold object-store credentials), snapshots age against a moving record, and a restore lands an index whose counts must be verified before anyone trusts it — photocopies of a binder that was already wrong restore wrongness faithfully. The verification counts are the lesson; the copying is the easy half.

## Where we stopped
<!-- bite: 738030da-2abb-454a-b8c7-aa5e1877a0ca -->

Lesson 11 ended with copies counted and allocation modelled across nodes that do not exist on this laptop. Nothing has been lost yet, deliberately before the lesson that loses things on purpose. This lesson deletes, snapshots, restores and rebuilds — on the model, with counts asserted.

## Terms used in this lesson
<!-- bite: 97cabf79-eb82-48a6-a4d6-a6b51d686476 -->

1. **Snapshot repository**: This is external storage registered with the cluster for snapshot files, here the filesystem type (`fs`) over a shared directory or the S3 type over object storage, both written shapes.
2. **Snapshot**: This is a point-in-time capture of named indexes' shard copies written to a repository, restorable as new indexes.
3. **Restore**: This is laying snapshot shard copies back down as an index, optionally under a renamed target (`rename_pattern`/`rename_replacement` in the written request shape), to be counted before trust.
4. **Path repository trap**: This is the filesystem-repository requirement that the node configuration allow the repository location (`path.repo` setting naming the permitted parent); unallowed paths are refused at registration, a named trap of section 1.
5. **Rebuild (reindex from source)**: This is deleting the copy and bulk-indexing it again from PostgreSQL rows under the declared mapping, lesson 02's copies made good.
6. **Verification count**: This is the post-recovery document count (and spot aggregates) compared against the record before the index serves traffic again, the proof step of every worked example here.

## 1. Repositories: where snapshots live
<!-- bite: 5030243f-4229-4d0e-8b15-397b7f933e10 -->

Registering a filesystem repository is a written two-part shape: the node must be started allowing the path (the `path.repo` configuration naming a parent directory the location lives under), and the cluster registration names type `fs` and the location inside it. The S3 repository type instead stores snapshot files in a bucket through the S3 repository plugin and its credentials settings — named here as the object-store road for clusters whose backups must leave the machine room, with its plugin and credential registration queued as live checks rather than taught spellings. Either way the lesson's point is placement: snapshots live outside the cluster's own disks, because a repository on the same disks as the shards is a second copy of the same disaster.

```sh
PUT /_snapshot/mama_put_fs
{ "type": "fs", "settings": { "location": "/snapshots/mama-put" } }
PUT /_snapshot/mama_put_fs/snap1/_create?wait_for_completion=true
{ "indices": "dishes" }
```

## 2. Restore: lay it down, count it, then trust it
<!-- bite: 6f804d72-a6c6-49e7-b793-95af2df01bcd -->

Restoring writes the snapshot's shard copies back as an index — by default under its original name into a cluster where that name is free, or under a renamed target when the original must survive for comparison. The restore request is therefore a written shape with an explicit rename decision:

```sh
POST /_snapshot/mama_put_fs/snap1/_restore
{
  "indices": "dishes",
  "rename_pattern": "dishes",
  "rename_replacement": "dishes_restored"
}
```

Whatever the name, the restore is not trusted until counted: document count from search or the count API against the snapshot-time expectation, spot-checked by the aggregates lesson 04 taught. A restore that counts $6$ where $6$ were snapshotted has proven the copying path; a restore counted at $5$ has proven only that verification was worth doing — the same count-after-restore discipline every engine subject in this vault drills.

## 3. The rebuild drill: delete, bulk from the record, verify
<!-- bite: 7290a1b8-1ec8-4b15-86a8-077e60a428ec -->

The centrepiece, step by numbered step: (1) confirm the PostgreSQL dish count and the mapping from lesson 02; (2) delete the `dishes` index — the copy, never the record; (3) recreate it with the declared mapping ($1$ shard, laptop replicas $0$); (4) read the six canonical rows from PostgreSQL and bulk-index them in batches (the bulk shape of lesson 08, batches of $2$ giving $3$ batches for $6$ documents); (5) refresh; (6) verify — document count $6$, available-true count $5$, available-false count $1$, price sum $9900$ — before the search box serves a single query again. A mismatch at any verification count restarts the drill; the copy is never hand-patched into agreement.

## 4. Restore or rebuild: choosing by counts and clock
<!-- bite: 4c09ffd8-d179-4035-8083-e0773f3b772c -->

Choose by two questions. Is a snapshot newer than the last good state, in a repository this cluster can still reach? Then restore is the faster road — minutes of cluster work against a reindex of however many documents the copy holds. Is the repository lost, older than the record's last trusted state, or was the snapshot itself taken over a wrong index? Then rebuild: at Mama Put's six documents it is $3$ batches of scripted work from a record that cannot be lost with the index, and at any scale it bounds worst-case recovery by source-of-truth availability alone. The judgement is modelled in worked example 4; the discipline — PostgreSQL survives every Elasticsearch disaster in this subject — is not a judgement at all.

## Worked example 1: snapshot six, restore six, count six
<!-- bite: b9d7a324-8ea0-4fbc-aad2-13559fe9cf4e -->

**Formula.** Restored documents $=$ snapshot documents, verified by counting after restore. Count before $=$ count after is the proof; the copy speed is not asserted.

**Knowns:** the `dishes` index holding $6$ canonical documents; a registered `fs` repository (written shape, section 1); a snapshot named snap1.

**Want:** documents held by the snapshot, and counted after restore under a new name $= ?$

## Worked example 1 continued: snapshot six, restore six, count six
<!-- bite: 0d8e418c-bdcc-483a-a7c7-990251ab5386 -->

**Put in the values:** the snapshot holds $\mathbf{6}$ documents (the whole index, one shard). Restoring it as `dishes_restored` and then counting gives $\mathbf{6}$ again — model asserts both, equality is the claim, timings are not. Delete the original afterwards only after the restored count agrees; a restore you have not counted is a hope with a filename, and this subject's drills count before they celebrate.

![A snapshot holds six documents, the index is deleted, and the restore into a fresh name counts six again, modelled.](images/es-08-snapshot-restore.svg)

## Worked example 2: the rebuild, in batches of two
<!-- bite: d74a6180-afd9-49fe-a9aa-6901bf103be7 -->

**Formula.** Batches $=$ ceiling(documents $\div$ batch size). Documents landed $=$ sum of batch sizes, verified against the record count before trust.

**Knowns:** $6$ canonical dish rows in PostgreSQL; bulk batches of $2$ documents.

**Want:** batch count and sizes, and the landed total $= ?$

## Worked example 2 continued: the rebuild, in batches of two
<!-- bite: e8c90ee7-76a4-43c3-a8b4-44324cb21391 -->

**Put in the values:** batches $= 6 \div 2 = \mathbf{3}$ batches of sizes $(2, 2, 2)$; landed total $= 2 + 2 + 2 = \mathbf{6}$, asserted in the diagram model. The index was deleted and recreated under the lesson 02 mapping first, so every landed document carries the declared types — no dynamic-mapping guessing anywhere in the drill. PostgreSQL was read-only throughout: the record that cannot be lost with the copy just rebuilt the copy, which is the centrepiece claim of this subject made executable.

![Rebuilding the deleted dishes index from PostgreSQL rows in three batches of two documents, modelled drill.](images/es-08-rebuild-batches.svg)

## Worked example 3: verification counts that catch a short rebuild
<!-- bite: 72428a2d-0da9-457f-a9b3-3d5a6d3ea42f -->

**Formula.** Verification $=$ independent counts over the rebuilt copy compared to the record: total documents, available-true, available-false, and a price sum. Any mismatch $=$ rebuild again, never patch by hand.

**Knowns:** rebuilt index after worked example 2; canonical expectations — $6$ dishes, $5$ available, $1$ unavailable (Pounded yam and egusi), prices summing $9900$.

**Want:** the four verification answers $= ?$

## Worked example 3 continued: verification counts that catch a short rebuild
<!-- bite: ae0051e5-79a6-4b40-a198-9950753f4675 -->

**Put in the values:** documents indexed $= \mathbf{6}$; available true $= \mathbf{5}$; available false $= \mathbf{1}$ ($5 + 1 = 6$, the two counts partition the total). Price sum $= 1500 + 1200 + 2500 + 2000 + 1800 + 900 = \mathbf{9900}$ naira, the addition chain of lesson 04 with its answer reused as a checksum. A rebuild landing short — say $5$ documents with available-true $4$ — fails verification on two counts at once and reruns from step (2) of section 3; hand-inserting the missing dish into the copy would pass the count and break the discipline, because the next rebuild would drop the hand patch silently.

![Verification after rebuild: total, available splits and the price sum all counted against the PostgreSQL record.](images/es-08-verify-counts.svg)

## Worked example 4: the repository is gone, the record is not
<!-- bite: 14391314-b322-45b6-a332-f5fa36711f92 -->

**Formula.** Recovery road $=$ restore if a reachable snapshot is at least as fresh as the last trusted state; else rebuild from PostgreSQL. Worst-case documents recovered $=$ record count either way in this subject.

**Knowns:** modelled disaster — index deleted, repository unreachable, PostgreSQL holding the $6$ canonical dishes intact.

**Want:** the road chosen, and the recovered count $= ?$

## Worked example 4 continued: the repository is gone, the record is not
<!-- bite: 8f35680f-7f8b-48c3-9edf-28cbb2d32498 -->

**Put in the values:** road $=$ $\mathbf{rebuild}$: no snapshot is reachable, so the restore half of the choice is empty, and section 3's drill runs from the record — $3$ batches, $6$ documents, verification counts of worked example 3. Recovered $= \mathbf{6}$, bounded by PostgreSQL's availability alone. Had the repository been healthy, restore would have been the faster road to the same $6$; the lesson is that this subject's worst case still ends at a full count, because the copy was never the only copy of anything that matters.

![Two roads back from a deleted index: a healthy snapshot restores fast, a lost repository falls back to rebuilding from PostgreSQL.](images/es-08-restore-vs-rebuild.svg)

## Common pitfalls
<!-- bite: 5439d0dc-9917-499f-aaae-eaf75a4437ad -->

1. **Trusting a restore without counting it.** Restores copy faithfully, including wrongness snapshotted earlier (section 2). Verification counts decide trust; the completion reply alone does not.
2. **Registering an fs repository whose path the nodes do not allow.** The `path.repo` allowance is part of the shape (section 1); skipping it earns a registration refusal on a live node, queued here as a written trap.
3. **Keeping snapshots on the shards' own disks.** Same-disaster storage protects nothing (section 1). Repositories live outside the cluster's disks by placement, fs or S3 alike.
4. **Hand-patching a short rebuild.** Inserting the missing document into the copy passes today's count and vanishes at the next rebuild (worked example 3). Rerun the drill from the record.
5. **Deleting the original index before the restore counts agree.** Worked example 1's order — snapshot, restore, count, only then delete — keeps a working copy alive until its replacement is proven.
6. **Treating snapshots as the record.** A snapshot is a copy of copies (section 4); rebuild-from-PostgreSQL is the road that survives losing everything Elasticsearch-side, repository included.

## Limits: where this recovery story bends
<!-- bite: 0e6be389-10f8-4725-8da9-cf6a54fa8934 -->

- **Repository spellings are WRITTEN-NOT-RUN.** `path.repo` allowances, fs location rules, S3 plugin and credential registration, and restore rename semantics are named shapes; a live first run on the pinned 8 line confirms each, one by one, in the queued checks.
- **Snapshot speed is not asserted.** Minutes-versus-batches in section 4 is a judgement shape for six documents; real snapshot and restore timings scale with shard bytes and repository throughput, measured only by running them.
- **Rebuild cost grows with the copy.** At six documents the drill is $3$ batches by hand; at grown scale it is a scripted job with its own backpressure (lesson 15 is that job's home). The road stays open; its length is honesty-priced there.
- **Freshness is the snapshot's weak axis.** A snapshot restores the index as of its taking, stale against a moved record; verification counts catch shortfalls, and lesson 15's sync keeps the live copy fresh between disasters.

## Check your understanding
<!-- bite: 7dcf1bc3-a2be-416e-8232-d8cc17222aee -->

Try each one before you open the answer.

1. <!-- q: mcq id="44c8567e" -->
   A restore completes and the team deletes the original index immediately, before counting. What is wrong with the order?

   - [ ] Nothing; completion replies are proof enough
   - [x] The replacement must be counted against the snapshot first — a restore can faithfully copy a wrong or short index
   - [ ] Renamed indexes cannot be counted
   - [ ] Deleting indexes requires a snapshot of the snapshot

   <details><summary>Answer</summary>

   Count-before-delete is the drill (worked example 1): snapshot, restore, verify the count, only then remove the original. Completion of copying is not verification of content.
   </details>

2. <!-- q: mcq id="e8787059" -->
   The cluster is gone, its repository with it, but PostgreSQL holds all six canonical dishes. What is the recovery?

   - [ ] Wait for the repository to be rebuilt by the vendor
   - [x] Rebuild: recreate the mapping, bulk-index the PostgreSQL rows in batches, refresh, verify counts
   - [ ] Accept search downtime permanently
   - [ ] Restore the dishes from client browsers

   <details><summary>Answer</summary>

   Section 3's drill, worked example 4: the record survives every copy-side disaster in this subject, so recovery is $3$ batches and a verification count, modelled here and scripted in lesson 15.
   </details>

3. <!-- q: mcq id="d919ebf2" -->
   Which verification pair catches a rebuild that dropped the unavailable dish?

   - [ ] Node count and heap size
   - [x] Total documents ($5$ not $6$) and available-true ($5$ with available-false $0$, not $5$ and $1$)
   - [ ] Cluster colour alone
   - [ ] The snapshot name length

   <details><summary>Answer</summary>

   Worked example 3's counts: total $6$, true $5$, false $1$ partition the rebuild. Dropping Pounded yam and egusi breaks the false count and the total together.
   </details>

4. <!-- q: mcq id="207e4a58" -->
   Where must a snapshot repository live to protect against losing the cluster's disks?

   - [ ] On the same disks as the shards, for speed
   - [x] Outside the cluster's own disks — a shared filesystem location or object storage such as S3, registered with the cluster
   - [ ] Inside the dishes index as documents
   - [ ] Only in the translog

   <details><summary>Answer</summary>

   Section 1's placement rule: same-disaster storage is a second copy of the disaster. Fs locations allowed by `path.repo` and S3 buckets both place snapshots off the shard disks.
   </details>

5. <!-- q: mcq id="f1f8544a" -->
   A healthy snapshot from yesterday and a PostgreSQL record changed this morning both exist. Which road recovers fresher search data?

   - [ ] The snapshot, always, because it is a real backup
   - [x] Rebuild from PostgreSQL, or restore then resync — the snapshot is stale against this morning's record, and verification counts decide
   - [ ] Neither; search stays down until they agree by luck
   - [ ] Hand-edit the missing documents into the restored index

   <details><summary>Answer</summary>

   Section 4's choice: freshness of the reachable road wins. Restore-then-resync or straight rebuild both end at the record's state; hand patches are worked example 3's named anti-pattern.
   </details>

## Check your understanding: worked problems
<!-- bite: 303da517-cf12-4d7d-b552-4bf54abf5cda -->

Fresh numbers, same methods. The first two answers are asserted in the diagram script's quiz checks.

1. <!-- q: exact id="f506f2d1" answer="2" -->
   Six dish documents are rebuilt in batches of $3$. How many batches run?

   <details><summary>Answer</summary>

   2. $6 \div 3 = \mathbf{2}$ batches — worked example 2's ceiling division at the quiz's batch size.
   </details>

2. <!-- q: exact id="0a2f5f23" answer="1650" -->
   The rebuilt index's price sum is $9900$ over $6$ dishes. What average price does the verification aggregation expect?

   <details><summary>Answer</summary>

   1650. $9900 \div 6 = \mathbf{1650}$ naira — lesson 04's average reused as worked example 3's checksum.
   </details>

3. <!-- q: open id="3a531a7e" -->
   A rebuild lands $6$ documents but available-true counts $6$ and available-false counts $0$. The dish missing its flag is the unavailable one. State the verification verdict and the correct response.

   <details><summary>Answer</summary>

   Model answer: verification fails — the expected partition is $5$ true and $1$ false (worked example 3), so the copy disagrees with the record even at the right total. Rerun the rebuild drill from PostgreSQL to fix the landed copy; patching the one flag by hand would pass today and vanish at the next rebuild.
   </details>

4. <!-- q: open id="1ff97bd2" -->
   The snapshot repository is healthy but its newest snapshot predates a mapping change you have since declared. Choose a road and justify it by freshness.

   <details><summary>Answer</summary>

   Model answer: rebuild from PostgreSQL under the current mapping (section 3), because the snapshot predates the declared mapping and restoring it would resurrect the old field types alongside the old data. Freshness of shape and data both favour the record road; restore-then-reindex under the new mapping is the same drill with extra steps.
   </details>

## Practice: lose it on purpose, recover by count
<!-- bite: 3b9cf508-8d72-4553-b380-5e3688c5b5b7 -->

1. Register the fs repository (path allowance included), snapshot `dishes`, restore it as `dishes_restored`, and count to agreement before touching the original.
2. Run the full rebuild drill: delete `dishes`, recreate with the lesson 02 mapping, bulk the six PostgreSQL rows in batches of $2$, refresh.
3. Verify all four counts of worked example 3 against the record; then deliberately rebuild short (five documents) on a throwaway index and watch verification fail it.
4. Simulate repository loss: with snapshots unreachable, recover to full counts by rebuild alone and time your own drill honestly.

**Done when** a restore counts $6$ under its new name, the rebuild lands $6$ in $3$ batches with verification $6/5/1/9900$ green, the short rebuild is caught by the counts, and the repository-less recovery still ends at $6$.

## Before moving on
<!-- bite: e131bf78-7fb0-496e-a31e-598058df9367 -->

You are ready for the next note when you can, without looking:

- register, snapshot, restore and count — in that order — with the path trap named;
- run the delete-bulk-verify rebuild from PostgreSQL end to end;
- choose restore against rebuild by repository health and freshness.

**Recap:** snapshots to an off-disk repository (fs or S3 named) restore fast but must be counted before trust, while rebuilding from PostgreSQL — delete, declare, bulk in batches, refresh, verify $6/5/1/9900$ — survives losing the repository too; in this subject the copy is never the only copy of anything that matters.

**Previous:** [[databases/engines/elasticsearch/11-replication-and-scaling|11 — Replication and Scaling]].

**Next:** [[databases/engines/elasticsearch/13-operating-it-1|13 — Operating It 1: Health, Allocation, Slow Log and ILM]]. The cluster gets operated: health colours read as shard counts, allocation failures explained by signal, slow searches logged by threshold, indexing pressure weathered, and lifecycle policies named for the indexes they actually fit.

## Related
<!-- bite: 2a5f406a-a819-42eb-b097-5b3fc8fc6439 -->

- Theory counterpart: [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]], recovery points as the idea, snapshot-and-rebuild as this engine's answer.
- The copy discipline that makes rebuild safe: [[databases/engines/elasticsearch/02-modelling-the-data-1|02 — Modelling the Data 1: Mappings, Text and Keyword]].
- Subject home: [[databases/engines/elasticsearch/index|Elasticsearch]].

## About this lesson
<!-- bite: 5bc404a0-949a-460b-ab25-cda9f627b8e3 -->

**Level:** Intermediate. Lesson 12 of the Elasticsearch subject. Covers snapshot repositories (filesystem and S3 named, with the `path.repo` allowance trap), snapshot-and-restore with rename and post-restore counting, the centrepiece rebuild-from-PostgreSQL drill (delete, declare, bulk batches, refresh, verify), and the restore-against-rebuild choice by repository health and freshness. Folded from the former NoSQL reference §7.2 shard concepts and §8.4 search-reindexability slice (search as a copy that can be re-indexed from source) adapted to Mama Put, and credited here rather than copied. **WRITTEN-NOT-RUN throughout:** no repository was registered and no snapshot taken for this subject; repository, snapshot and restore spellings are written shapes, and every count — $6$ restored, $3$ batches, verification $6/5/1/9900$ — is modelled in `scripts/diagrams/db_engines_elasticsearch.py`. Live verification (registration refusals, restore timings, S3 plugin behaviour) is queued on the pinned 8 line.
