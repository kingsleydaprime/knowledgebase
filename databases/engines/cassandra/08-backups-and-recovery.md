---
id: ef3efe70-edf7-4ab7-8622-0e3852e76aa5
---

# Backups and Recovery

**A backup in Cassandra is a copy you can return to, taken either as a snapshot, which hard-links the node's current SSTable files into a timestamped directory instantly, or as incremental backups, which copy each SSTable to backup storage once when it flushes; recovery is restoring those files onto a repaired or replacement node and letting streaming and repair converge the copies.**

## Before you start
<!-- bite: 8e8d8fe0-e23c-42b4-90fa-040d46fa2f76 -->

You need:

- the replicated modelled tables from [[databases/engines/cassandra/07-replication-and-scaling|07 — Replication and Scaling]], with deletable experiment rows prepared;
- the theory counterpart [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]] for recovery time and recovery point objectives, copied here as the vocabulary of the trade. This lesson is Cassandra's three tools: snapshots, incremental backups, and node replacement by streaming.

**After this lesson you will be able to:**
1. take a snapshot with `nodetool snapshot` and say what hard links do and do not save;
2. size an incremental backup from the SSTables flushed since the last one;
3. compute a restore-time floor from backup size and copy rate;
4. replace a dead node by streaming its ranges from survivors, and say what must be verified first.

**How to study it:** count files and bytes before running anything. Every size is a labelled Python model on the menu table sizes from [[databases/engines/cassandra/06-how-it-stores-data|lesson 06]]; the live snapshot and restore drills are queued in the live-run list.

## What backups and recovery in Cassandra are
<!-- bite: c0464150-b87e-4b5e-9559-8449b2a5d526 -->

A replica copies mistakes as fast as it copies orders, so how do you go back: with a snapshot copied off the node, with incremental backups, or by replacing the dead node? A snapshot still lives on the same node's disk until you copy it off, so half the lesson is the copy. Recovery point is set by how often snapshots or incremental copies reach storage you control; recovery time is set by copying bytes back and streaming ranges, counted in the worked examples.

## Think of it like this
<!-- bite: 5af697de-1744-47fe-a1c3-3d2a8370167b -->

Think of a snapshot as Mama photocopying the ledger binder's table of contents: every page instantly listed under today's date, the pages themselves still in the binder until carried away. Incremental backup is the runner who carries each newly bound ledger to the safe deposit box the moment it is finished, once. Node replacement is seating a new attendant and handing them copies of the pages their arc needs, from the neighbours who kept them.

**Where the picture stops working.** Photocopy listings burn if the shop burns. A snapshot directory on the same disk as the data protects against bad writes and dropped tables, not against a dead disk or a lost node, which is why the copy off the node is part of the backup, not an optional errand.

## Where we stopped
<!-- bite: c20c910b-8570-40d3-a14e-7d0d821fdb22 -->

[[databases/engines/cassandra/07-replication-and-scaling|Lesson 07]] ended with a returning node owing repair on 3 of 5 modelled ranges, and replicas proved unable to undo anything: each applied every write during the outage, including mistakes. This lesson builds the way back on the [[databases/engines/cassandra/06-how-it-stores-data|lesson 06]] menu files, first as a snapshot, then as incrementals, then as a replacement node streaming its arc.

## Terms used in this lesson
<!-- bite: 175b3004-fd9a-4d97-94d5-36d44e7f7832 -->

1. **Snapshot**: This is the timestamped directory `nodetool snapshot` creates per node and table, holding hard links to the SSTable files as of that moment.
2. **Hard link**: This is a second directory entry for the same file data. Linking costs no new data bytes; the bytes still exist once until either name goes.
3. **Incremental backup**: This is the configuration, set per node, that copies each flushed SSTable to the configured backup location exactly once, as it is created.
4. **Recovery point objective**: This stands for RPO. It bounds acceptable data loss, set here by how often snapshots and incrementals reach storage off the node.
5. **Recovery time objective**: This stands for RTO. It bounds restoration time, floored by copying backup bytes at the rate your storage allows.
6. **Replacement**: This is a fresh node taking a dead node's identity or ranges, streaming its SSTables from surviving replicas, then joining gossip as an equal peer.

## 1. Snapshots: link first, copy off, then trust
<!-- bite: 2b5ed7be-22c4-4888-8893-dad8dfb2f7b4 -->

```sh
nodetool snapshot -t before-menu-price-change
nodetool clearsnapshot -t before-menu-price-change
```

The first command is the operation; the flag names the snapshot to take, here modelled as a pre-change safety point before a risky menu edit. Per table and keyspace, Cassandra creates a timestamped snapshot directory whose files are hard links to the live SSTables. The link instant costs no new data bytes, the modelled accounting of worked example 1. The trust comes from step two: copy that directory to storage off the node, off the disk, off the failure domain, and prove a restore from the copy. `clearsnapshot` with the tag removes the links when the change proves good; the underlying files stay live because the data files hold their own links.

Two snapshot cautions belong in muscle memory. A snapshot captures SSTables, so writes still only in the memtable are not in it until flushed; flush first, or accept the gap and state it. And a snapshot taken across a cluster node by node is a set of per-node moments, not one global instant, unless your procedure flushes and pauses writes deliberately and says so.

## 2. Incremental backups: copy each file once, when it is born
<!-- bite: 51d50703-75cd-4aa0-8fb6-fc9dee6e8014 -->

With incremental backups enabled in the node configuration, every flush copies its new SSTable to the configured backup directory or location. Nothing is recopied on later runs, because the file was already carried away at birth. Worked example 2 sizes a cycle: the files flushed since the last backup are exactly the bytes to move. The discipline is the off-node copy again, plus retention: incremental files accumulate forever unless your backup job expires SSTables older than your retention window, and an expired file must never be deleted while a snapshot or restore plan still lists it.

## 3. Restore and replace: put files back, stream what is missing
<!-- bite: 6bf8b7b1-f20c-40fe-ac95-943fadcb61de -->

Restoring files onto a node means placing snapshot SSTables into the table's data directory with the node stopped or the table drained, then starting the node and letting it serve and repair. Replacing a dead node entirely is [[databases/engines/cassandra/07-replication-and-scaling|lesson 07]]'s streaming run as recovery: a fresh node with the dead node's ranges, or a bootstrap into the ring, streams its arcs from surviving replicas, counted in worked example 4, then repairs before its copies are trusted. Deleting the dead node's identity carelessly, or reusing its address while the cluster still gossips about it, is how half-replaced nodes confuse the ring; the live run records the exact `nodetool` sequence on 5.0, and this lesson teaches the accounting and the order, labelled modelled.

## Worked example 1: what a snapshot links
<!-- bite: acde61b8-c6f9-4a8a-bf19-9e76ffff3261 -->

**Formula.** Snapshot data bytes on the node at link time $=$ sum of live SSTable bytes, counted once because hard links share the same file data. New data bytes $= 0$ aside from directory metadata.

**Knowns:** the modelled menu table holds two SSTables from [[databases/engines/cassandra/06-how-it-stores-data|lesson 06]], 300 and 240 modelled bytes.

**Want:** files linked, total bytes the copy off the node must carry, and new data bytes at link time $= ?$

## Worked example 1 continued: what a snapshot links
<!-- bite: 074b228e-7513-4f04-83e2-acf8c367e037 -->

**Put in the values:** files linked $\mathbf{2}$, totalling $300 + 240 = \mathbf{540}$ modelled bytes. New data bytes at link time: $\mathbf{0}$, because a hard link is another name for the same data. The copy off the node must still carry all $\mathbf{540}$ modelled bytes to be a backup at all, which is the sentence operators forget because the snapshot command returned instantly.

![A modelled snapshot hard-links two SSTable files totalling 540 bytes at zero new data bytes.](images/cass-08-snapshot-files.svg)

## Worked example 2: sizing one incremental cycle
<!-- bite: b266a57f-f7dd-4880-945e-a4adf51ac380 -->

**Formula.** Incremental bytes $=$ sum of the sizes of SSTables flushed since the last backup. Files already copied at earlier flushes contribute $\mathbf{0}$ again.

**Knowns:** since the last backup, three modelled SSTables flushed at 300, 240 and 180 bytes. Two older files from worked example 1 were already carried off in their own cycles.

**Want:** files copied this cycle and bytes moved $= ?$

## Worked example 2 continued: sizing one incremental cycle
<!-- bite: 69806c18-f8d1-4f82-93ae-8fafcf6bab98 -->

**Put in the values:** files copied $\mathbf{3}$. Bytes moved: $300 + 240 + 180 = \mathbf{720}$ modelled bytes, each file exactly once. The 2 older files a fresh full snapshot would carry again contribute nothing here, which is the whole saving incremental backup buys, at the price of needing the older incrementals retained to rebuild a full copy.

![A modelled incremental cycle copies three newly flushed SSTables totalling 720 bytes, each exactly once.](images/cass-08-incremental.svg)

## Worked example 3: the restore-time floor
<!-- bite: bc6d7768-2f2d-4a37-a4f4-bd0ebcba3f68 -->

**Formula.** Copy seconds $=$ backup bytes $\div$ copy rate, before any streaming, repair or replay starts. That quotient is a floor on recovery time, not the recovery time.

**Knowns:** a modelled backup of 50 GB. Storage moves data at a modelled 250 MB per second.

**Want:** copy seconds for 50 GB, and for comparison 10 GB and 100 GB $= ?$

## Worked example 3 continued: the restore-time floor
<!-- bite: 9b2ed283-2f32-4c84-9a78-3b86cfb74d86 -->

**Put in the values:**

- 10 GB: $10000 / 250 = \mathbf{40}$ seconds.
- 50 GB: $50000 / 250 = \mathbf{200}$ seconds.
- 100 GB: $100000 / 250 = \mathbf{400}$ seconds.

Recovery time is those seconds plus reading files back, streaming missing ranges and repairing, so the recovery time objective must budget the floor first and the convergence second. Modelled rates, asserted arithmetic: your storage rate is a live-run measurement, and a backup never restored is a hope, not a floor anyone has stood on.

![Modelled seconds spent merely copying backups of three sizes at 250 megabytes per second before recovery work begins.](images/cass-08-restore-floor.svg)

## Worked example 4: streaming a replacement node's arc
<!-- bite: cfc6e290-08fd-4383-a144-8f1315a56890 -->

**Formula.** Units streamed $=$ ring share taken over $\times$ total data units, for one copy received. A 200 of 1000 token arc is one fifth of the ring.

**Knowns:** the modelled five-node ring pattern from [[databases/engines/cassandra/07-replication-and-scaling|lesson 07]], scaled to 1000 modelled data units. A replacement takes over one 200-token range.

**Want:** share of the ring, and units streamed for that range $= ?$

## Worked example 4 continued: streaming a replacement node's arc
<!-- bite: fc652602-0f98-4466-b3c8-810b9d9bef74 -->

**Put in the values:** share $= 200 / 1000 = \mathbf{1/5}$ of the ring. Units streamed $= 200 / 1000 \times 1000 = \mathbf{200}$ modelled data units, received once as the replacement's copy, from whichever surviving replicas hold those partitions. After streaming, repair verifies the copy cell by cell against the range's other replicas, [[databases/engines/cassandra/07-replication-and-scaling|lesson 07]]'s obligation arriving on schedule. The model counts one range; a real vnode replacement streams many small ranges averaging to the same share.

![A modelled replacement node streams 200 of 1000 data units to take over one fifth of the ring.](images/cass-08-replacement.svg)

## Common pitfalls
<!-- bite: 19214c32-b4a5-4488-8421-20e44540b2fd -->

1. **Snapshotting on the same disk and calling it a backup.** Hard links share the disk's fate. The copy off the node, off the failure domain, is the backup, worked example 1.
2. **Snapshotting with unflushed writes and expecting them inside.** Snapshots hold SSTables. Flush first or state the memtable gap in the recovery point.
3. **Letting incremental files accumulate without retention.** Every flushed file is carried off forever unless expired deliberately. Disk fills, then flushes fail, then the lesson returns as an outage.
4. **Treating the restore floor as the recovery time.** Copying is the floor; streaming and repair sit on top, worked example 3.
5. **Replacing a node while the ring still gossips about the corpse.** Decide the dead node's identity handling first, then stream. Half-replaced nodes confuse membership for everyone.
6. **Never restoring.** A backup procedure that has not produced a counts-checked restore is a hypothesis. Practice restores count rows, exactly as [[databases/engines/cassandra/06-how-it-stores-data|lesson 06]] counted entries.

## Limits: where recovery bends
<!-- bite: 0fef611d-9d36-4018-b87a-5c48683ec778 -->

- **Per-node moments, not one global instant.** Snapshots taken node by node without a write pause are several close moments; state that honestly in the recovery point.
- **Incremental sets need their ancestors.** Restoring one recent increment without the older files it builds on restores half a table. Retention keeps the chain or the restore lies.
- **Tombstone grace still governs.** Restoring old files can resurrect deleted rows if the restore lands after tombstones were dropped elsewhere; repair after restore is not optional.
- **Copy rates are measured, not wished.** The 250 MB per second here is a modelled teaching rate. Your floor is your storage's number, measured on the live run.

## Check your understanding
<!-- bite: 99f3e8d2-569c-4459-85fb-fadf7f9ad389 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4326f06d" -->
   A snapshot command returns instantly on a 540 modelled byte table. What did it just do?

   - [ ] Copied 540 bytes to backup storage
   - [x] Hard-linked the 2 live SSTable files into a snapshot directory, 0 new data bytes
   - [ ] Streamed the ranges to a new node
   - [ ] Flushed the memtable automatically every time

   <details><summary>Answer</summary>

   Hard links at zero new data bytes, worked example 1. The off-node copy is a separate step the backup still owes.
   </details>

2. <!-- q: exact id="65df7620" answer="720" -->
   Three SSTables flushed since the last backup at 300, 240 and 180 modelled bytes. An incremental cycle copies how many modelled bytes?

   <details><summary>Answer</summary>

   720 bytes: $300 + 240 + 180 = 720$, worked example 2.
   </details>

3. <!-- q: open id="89b53748" -->
   Why must a snapshot procedure flush first, or say so when it does not?

   <details><summary>Answer</summary>

   Model answer: snapshots contain SSTable files, so writes still in the memtable are absent from the snapshot. Flushing first closes the gap; skipping it silently moves the recovery point, section 1.
   </details>

4. <!-- q: exact id="64f745bb" answer="200" -->
   At a modelled 250 MB per second, how many seconds does copying a 50 GB backup take, before any recovery work?

   <details><summary>Answer</summary>

   200 seconds: $50000 / 250 = 200$, the floor from worked example 3.
   </details>

5. <!-- q: open id="a0d3e312" -->
   A replacement node streams its 200 modelled units, then someone declares recovery done. What still stands between streaming and trust?

   <details><summary>Answer</summary>

   Model answer: repair of the streamed ranges against the surviving replicas, [[databases/engines/cassandra/07-replication-and-scaling|lesson 07]]'s obligation, plus a counts-checked read of restored rows. Streaming delivers copies; repair verifies them.
   </details>

## Check your understanding: worked problems
<!-- bite: b52c42ca-e200-4d7c-aa3e-69cfbb380526 -->

Fresh backup sets, same accounting. All modelled until run live.

1. <!-- q: exact id="b3195fd1" answer="40" -->
   At the modelled 250 MB per second, how many seconds copy a 10 GB backup?

   <details><summary>Answer</summary>

   40 seconds: $10000 / 250 = 40$, worked example 3's first row.
   </details>

2. <!-- q: open id="771244c1" -->
   A snapshot links SSTables of 300 and 240 modelled bytes. State the new data bytes at link time and the bytes an off-node copy must carry.

   <details><summary>Answer</summary>

   Model answer: 0 new data bytes at link time, by hard link; the off-node copy must carry $300 + 240 = 540$ modelled bytes to exist as a backup, worked example 1.
   </details>

3. <!-- q: exact id="097379d8" answer="3" -->
   An incremental cycle since the last backup flushed three files. How many files does the cycle copy?

   <details><summary>Answer</summary>

   3 files, each once at flush, worked example 2.
   </details>

4. <!-- q: open id="16639f0e" -->
   A replacement takes a 200-of-1000 token arc over 1000 modelled data units. How many units stream, and what follows streaming?

   <details><summary>Answer</summary>

   Model answer: 200 units, one fifth of the ring, followed by repair of those ranges and a counts-checked read, worked example 4.
   </details>

## Practice: snapshot, copy off, restore, count
<!-- bite: 3c974ba2-21b8-4dd4-b482-e3e475613039 -->

1. On the modelled or live menu table, flush, then snapshot with a tag. Predict 2 files linked and 0 new data bytes on the node.
2. Copy the snapshot directory off the node to separate storage. Record the modelled or measured bytes actually carried: 540 in the model.
3. Make a bad change: delete a menu row. Restore the copied snapshot files onto a scratch node or table and count dishes back to 6.
4. Run one incremental cycle drill on paper or live: flush three files, confirm each copied once, total 720 modelled bytes.

**Done when** your sheet shows a snapshot linked at zero new bytes, an off-node copy counted, a restored count of 6 dishes, and one incremental cycle at 3 files and 720 modelled bytes.

## Before moving on
<!-- bite: 09ab4fd1-691e-4398-940f-423a226a08d4 -->

You are ready for the next note when you can, without looking:

- say what a hard link saves and what it does not;
- size an incremental cycle from flushes since the last backup;
- floor a recovery time before promising one.

**Recap:** snapshots hard-link live SSTables at zero new data bytes, a modelled 540 bytes still owed to off-node storage; incrementals copy each flushed file once, 720 modelled bytes in the worked cycle; a 50 GB restore floors at 200 modelled seconds of copying; and a replacement streams its 200-of-1000 arc, then repairs.

**Previous:** [[databases/engines/cassandra/07-replication-and-scaling|07 — Replication and Scaling]].

**Next:** [[databases/engines/cassandra/09-operating-it|09 — Operating It]]. The ring runs day to day now: instruments, hot partitions, compaction lag and the scans that eat the day.

## Related
<!-- bite: 31c74f93-61b9-46a5-b350-a77caed6a0a9 -->

- Theory counterpart: [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]].
- Streaming and repair used here: [[databases/engines/cassandra/07-replication-and-scaling|07 — Replication and Scaling]].
- Subject home: [[databases/engines/cassandra/index|Cassandra]].

## About this lesson
<!-- bite: eebca41d-11de-46cb-81b4-1d937aa58854 -->

**Level:** Intermediate. Part of the Cassandra subject. Covers `nodetool snapshot` hard-link accounting at 540 modelled bytes, incremental backups at 720 modelled bytes per cycle, a restore floor of 200 modelled seconds for 50 GB at 250 MB per second, and node replacement streaming a 200-of-1000 arc followed by repair. Folded in part from the durability vocabulary of [[databases/29-durability-and-recovery-1|Durability and Recovery]]; Cassandra-specific snapshot and incremental mechanics are this lesson's own. **Written, not run:** no snapshot, incremental copy or node replacement was executed on a server while writing; command spellings and output shapes are queued for the live run to confirm against 5.0, and every size is a Python model asserted in the diagram script.
