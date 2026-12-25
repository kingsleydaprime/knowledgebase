---
id: 2879e3fb-2619-459b-bf14-c22b55249254
---

# Backups and Recovery

**Backups in DynamoDB are service-side recovery points from which whole tables are restored under new names, never in-place undo.**

## Before you start
<!-- bite: 557e1038-b99f-41e2-9c28-69aada193f50 -->

You need:

- the service-versus-Local boundary from [[databases/engines/dynamodb/12-replication-and-scaling|12 — Replication and Scaling]], because every recovery feature here is a service feature;
- the theory counterpart: [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]] for recovery points and restore honesty in the large. This lesson teaches DynamoDB's three recovery shapes, point-in-time recovery, on-demand backup and export, and links back instead of repeating recovery theory.

**After this lesson you will be able to:**

1. state the documented $35$ day point-in-time recovery window shape and restore a table to a new name at a chosen moment inside it;
2. take and restore an on-demand backup, counting restored items by kind against the seed;
3. run a delete-one restore drill in the model, with live and restored counts side by side;
4. name export to S3 as the outside-the-service copy, labelled service-side and queued live.

**How to study it:** count items before and after every modelled restore. Restore-drill counts are modelled in Python over the canonical seed; every recovery command here is a service shape, written-not-run, because Local has no PITR dial to turn.

## What backups in DynamoDB are
<!-- bite: cc9bcfe0-21ec-433b-b155-772453970652 -->

A deleted order or a dropped table is a minute's mistake, so which recovery shape brings Mama Put back, to when, and under what new name? Point-in-time recovery, PITR, continuously backs the table inside a documented $35$ day window, so a restore names a moment and a target table name and the service rebuilds a copy as of that moment. An on-demand backup is a manual snapshot taken when asked, retained per its own policy, restorable to a new table. Export to S3 writes a point-in-time copy of the table's items out of the service entirely, for analytics, archiving or a rebuild elsewhere. Three properties govern all of them: restores land under new names so the wounded table is never overwritten blind, recovery granularity is the table at a moment rather than the single mistaken item, and none of it exists in DynamoDB Local, whose container restart is an empty table list, [[databases/engines/dynamodb/01-installing-dynamodb-local-and-connecting|lesson 01]]'s in-memory truth.

## Think of it like this
<!-- bite: 99e8e1cb-f2ab-4e92-88d5-5c962d67e448 -->

Think of PITR as the shop's camera roll: every moment of the last $35$ days, documented shape, kept so you can ask for the counter as it looked at $14:03$ on the bad day. An on-demand backup is a photocopy of the whole day-book taken before penalties, filed by hand. Export to S3 is carrying the day-book copies out of the shop to a warehouse nobody can spill soup on.

**Where the picture stops working.** Photographs do not restore themselves, and neither do tables: a restore manufactures a new table under a new name, then a human or a renaming step points the shop at it, after counting its slips. Worked examples count the restored slips every time, because an uncounted restore is a rumour, not a recovery.

## Where we stopped
<!-- bite: 2a87c938-61f3-473f-87ac-375bb3da22d8 -->

[[databases/engines/dynamodb/12-replication-and-scaling|Lesson 12]] ended with writes replicated and streamed, all modelled. This lesson turns time itself into the copy: the $26$ modelled seed items, backed up and restored by kind, with one deliberate deletion drilled against the copy.

## Terms used in this lesson
<!-- bite: 23315586-1101-49df-9142-ff38739d07b7 -->

1. **Point-in-time recovery**: This is restore to a chosen moment within the documented $35$ day window, producing a new table holding the items as of that moment.
2. **On-demand backup**: This is a manual full-table snapshot taken on request, restorable to a new table name under its own retention.
3. **Restore**: This is manufacturing a new table from a recovery point. The target name is always new in this subject's shapes.
4. **Export to S3**: This is a point-in-time copy of table items written to Amazon S3 storage outside DynamoDB, for reading elsewhere. S3 stands for Simple Storage Service.
5. **Recovery point**: This is the moment or snapshot a restore names, such as a timestamp inside the PITR window or a backup ARN identifying an on-demand snapshot.
6. **Restore drill**: This is a rehearsed restore to a scratch table name, counted by kind before it is ever trusted in anger.

## 1. Point-in-time recovery: the 35-day camera roll
<!-- bite: cf5f91ee-b0fd-4596-9b8e-e040201096a6 -->

```json
{
  "SourceTableName": "mama-put",
  "TargetTableName": "mama-put-restored-thu-1403",
  "RestoreTimePoint": "2026-12-10T14:03:00Z"
}
```

Enable PITR on the provisioned-or-on-demand service table and the service keeps continuous backups inside the documented $35$ day window. The restore request above is the shape: source table, brand-new target name, a moment inside the window. Cost is a standing charge for the window whether or not a restore ever happens, the camera roll running nightly, so PITR is bought where a minute's mistake is worth days of retained moments. Outside the window the moments are simply gone, day $35$ being worked example 1's edge arithmetic, and no restore dial reaches further back. Everything in this section is the service shape: Local has no continuous backup to restore from, and the first live verification belongs to a real account this subject never calls.

## 2. On-demand backup: the filed photocopy
<!-- bite: 4182b8d4-d7b3-4096-81fc-c10a229b2572 -->

```json
{"TableName": "mama-put", "BackupName": "before-penalties-friday"}
```

An on-demand backup captures the whole table when asked, named by you, retained under the policy you set, and restorable to a new table by backup reference. Where PITR is a rolling window you pay to keep always-on, the on-demand snapshot is a deliberate filing: before a migration, before a penalties run, before [[databases/engines/dynamodb/16-from-a-backend-1|lesson 16]]'s backend changes key shapes. The restore discipline is identical, new target name, counted items by kind, worked example 2. The failure it answers is the table-scale accident, the wrong script against the whole book, where per-item undo was never on offer at any price.

## 3. Export to S3: the copy outside the shop
<!-- bite: f1412172-171f-4d95-80ac-33eb7288fd30 -->

```json
{
  "TableName": "mama-put",
  "S3Bucket": "mama-put-exports",
  "ExportType": "SELECT",
  "S3Prefix": "exports/dec10-evening/"
}
```

An export job writes a point-in-time copy of the table's items to S3 in the documented export shapes, where analytics tools, auditors or a rebuild read them without touching the live table's capacity. It is the only shape here whose copy lives outside DynamoDB's own recovery machinery, which makes it the archive and the evidence copy as well as a restore source of last resort, rebuilt in by loading rather than by a restore call. Export spelling and bucket policy are service-side and queued live; the modelled counts of worked example 4 are the seed's kinds carried out unchanged.

## Worked example 1: the window edge
<!-- bite: 6cff7282-549f-4ddb-a0d7-de3dc099900c -->

**Formula.** Days of window remaining $=$ documented window $(35) -$ day reached.

**Knowns:** documented PITR window shape $35$ days. Trace days $0$, $34$ and $35$ from enablement.

**Want:** remaining window at day $34$, and the state at day $35$ $= ?$

## Worked example 1 continued: the window edge
<!-- bite: 8825e266-dbaf-43c5-ad9f-c1ec49c6e15d -->

**Put in the values:**

$$\begin{aligned}
\text{at day 34} &= 35 - 34 &&\text{subtract reached from window} \\
&= 1 &&\text{one day remains} \\
\text{at day 35} &= 35 - 35 &&\text{subtract at the edge} \\
&= 0 &&\text{window exhausted}
\end{aligned}$$

At day $34$ the modelled window holds $\mathbf{1}$ day of remaining reach; at day $35$ it holds $\mathbf{0}$, and moments older than the window are no longer restore points in the documented shape. Retention arithmetic is dull until the day it is the whole disaster, which is why the window edge is a worked example and not a footnote.

![Point-in-time recovery window modelled across 35 days with the edge counted down.](images/dy-08-pitr-window.svg)

## Worked example 2: restore counts by kind
<!-- bite: 8a11ecbe-59bf-44d7-8cc4-9c468cc935a3 -->

**Formula.** Restored items $=$ customer profiles $+$ dishes $+$ orders $+$ payments in the recovery point.

**Knowns:** the seed kinds count $5$, $6$, $8$ and $7$ respectively, restored whole to a new table name from a pre-accident point.

**Want:** restored total $= ?$

## Worked example 2 continued: restore counts by kind
<!-- bite: e551338a-a8ad-4a0d-856c-b31daf55d7b4 -->

**Put in the values:**

$$\begin{aligned}
\text{restored} &= 5 + 6 + 8 + 7 &&\text{add the four kinds} \\
&= 26 &&\text{result}
\end{aligned}$$

The restored copy counts $\mathbf{26}$ items, the full seed, with takings questions answering $21900$ live as [[databases/engines/dynamodb/02-modelling-the-data-1|lesson 02]] counted, spot-checked rather than trusted. A restore drill that does not count by kind has verified only that a table name exists, which is the precise failure this subject's drills exist to prevent.

![Restored items by kind into a new table counting 5, 6, 8 and 7 for 26 total.](images/dy-08-restore-counts.svg)

## Worked example 3: delete one, restore twenty-six
<!-- bite: 6b723921-c511-489b-9051-41cec178963e -->

**Formula.** Live after delete $=$ items before $-$ deleted $(1)$. Restored copy $=$ recovery point count, independent of later deletions.

**Knowns:** modelled items before, $26$. One order item, order $6$, is deleted from the live table in the drill. The pre-delete recovery point holds the full seed.

**Want:** live count after, restored count $= ?$

## Worked example 3 continued: delete one, restore twenty-six
<!-- bite: 4336ab8e-04d7-4300-8c55-96d20054a299 -->

**Put in the values:**

$$\begin{aligned}
\text{live after} &= 26 - 1 &&\text{subtract the deleted item} \\
&= 25 &&\text{result} \\
\text{restored copy} &= 26 &&\text{pre-delete point, unchanged}
\end{aligned}$$

The live table models $\mathbf{25}$ items after the deletion and the restored copy $\mathbf{26}$, the missing order present only in the copy. Recovery here is surgical in effect and blunt in shape: you receive a whole new table, then promote, merge or rename by counted decision. Deleting the live original first and restoring second would have inverted the safety, which is why target names are always new.

![Delete-one drill showing 25 live items against a 26-item restored copy.](images/dy-08-delete-drill.svg)

## Worked example 4: export carries the same kinds out
<!-- bite: 98475f17-c659-4095-9345-dfc1818e1c7f -->

**Formula.** Exported items $=$ placed items by kind, $5 + 6 + 8 + 7$, file layout not modelled.

**Knowns:** the modelled export shape carries the full seed to S3 as a point-in-time copy. No export job was run; the count is the seed's, the job is service-side and queued live.

**Want:** exported items by kind and total $= ?$

## Worked example 4 continued: export carries the same kinds out
<!-- bite: ea49db6b-afc7-4c47-8e12-1bb4c1bfa825 -->

**Put in the values:**

$$\begin{aligned}
\text{exported} &= 5 + 6 + 8 + 7 &&\text{add the carried kinds} \\
&= 26 &&\text{result}
\end{aligned}$$

The modelled export carries $\mathbf{26}$ items, customer profiles $5$, dishes $6$, orders $8$, payments $7$, out of the service unchanged in count. What an outside reader does with the files, totals, archives, rebuilds, is their shape to design; what this lesson guarantees is only that the copy was counted before it was believed.

![Export to S3 modelled carrying 26 items by kind outside the service.](images/dy-08-export-s3.svg)

## Common pitfalls
<!-- bite: 8bfe52eb-4a10-405f-bbcd-af57a1b29fa0 -->

1. **Restoring over the live table by habit.** Restores here manufacture new names. Overwriting the wounded table before counting the copy destroys the evidence and possibly the only good minutes.
2. **Drilling without counting.** A restore answering counts $5$, $6$, $8$, $7$ is verified. A restore answering a table name is a rumour with an ARN, worked example 2.
3. **Discovering the window edge during the incident.** Day $35$ holds $0$ reach in the model, worked example 1. Retention is bought in calm weather or not at all.
4. **Expecting per-item undo.** Recovery granularity is the table at a moment. One deleted order returns as a whole restored table to promote or merge from, worked example 3.
5. **Treating Local restart as backup.** An `-inMemory` restart is an empty list. Nothing in [[databases/engines/dynamodb/01-installing-dynamodb-local-and-connecting|lesson 01]]'s container is a recovery point, and no lesson here pretends otherwise.
6. **Exporting and never reading back.** An unread export is storage cost wearing a safety costume. Drills read the copy out and count it, worked example 4.

## Limits: where these recoveries bend
<!-- bite: 034afce4-7902-4569-8a5d-a9ca5af7fce8 -->

- **Every shape here is service-side.** PITR enablement, on-demand backup, restore and export run in AWS, never in Local and never from this subject's pages. Spelling, retention choices and costs are first-live-run and first-real-bill confirmations.
- **The $35$ day window is a documented shape with a hard edge.** Moments outside it are gone in the model and in the service shape taught; longer retention is an export-and-archive decision, not a wider dial.
- **Restores manufacture tables, they do not rewind them.** Promoting, merging or renaming the restored copy is application work with its own counted risks, [[databases/engines/dynamodb/16-from-a-backend-1|lesson 16]]'s migrations neighbour.
- **A backup untested is a hypothesis.** The drill counts here are modelled; a real restore drill on a real account is the first occasion any of this becomes evidence.

## Check your understanding
<!-- bite: ec2211a4-da49-446a-bbd9-021eaa6fb7cb -->

Try each one before you open the answer.

1. <!-- q: mcq id="73be8d91" -->
   A restore request names source, target and moment. What must the target be?

   - [ ] The source table itself, wound back in place
   - [x] A brand-new table name holding the table as of the moment
   - [ ] An S3 bucket prefix
   - [ ] A backup ARN in the source account

   <details><summary>Answer</summary>

   A new table manufactured at the recovery point, section 1. In-place rewind is not the shape, which is why promotion is a counted decision after the restore.
   </details>

2. <!-- q: mcq id="0cd86d52" -->
   At day $34$ of the documented PITR window, how much reach remains in the model?

   - [ ] $34$ days
   - [ ] $35$ days
   - [x] $1$ day, since $35 - 34 = 1$
   - [ ] None; the window closes at day $30$

   <details><summary>Answer</summary>

   One day, worked example 1. The edge arithmetic is the retention lesson: buy the window before the incident needs it.
   </details>

3. <!-- q: mcq id="e6dd22be" -->
   Your drill deleted one item, leaving $25$ live modelled items, then restored the pre-delete point. The restored copy counts?

   - [ ] $25$, inheriting the deletion
   - [x] $26$, the recovery point is independent of later writes
   - [ ] $0$, restores start empty
   - [ ] $7$, payments only

   <details><summary>Answer</summary>

   $26$, worked example 3. Later deletions wound the live table, not the filed recovery point.
   </details>

4. <!-- q: mcq id="90984c4f" -->
   What distinguishes export to S3 from the two restore shapes?

   - [ ] It is the only shape available in Local
   - [x] Its copy lives outside DynamoDB, for outside readers, rather than as a restorable table in the service
   - [ ] It restores faster than PITR
   - [ ] It keeps a $35$ day rolling window

   <details><summary>Answer</summary>

   The copy's residence, section 3. PITR and on-demand backup restore to tables inside the service; export writes items out for analytics, archive or rebuild.
   </details>

5. <!-- q: mcq id="8e639cd4" -->
   Why does this subject run no restore against DynamoDB Local?

   - [ ] Local restores are too fast to observe
   - [x] Local has no PITR or backup machinery; restarts are empty, and every shape here is service-side queued live
   - [ ] Restores require a second table the container cannot hold
   - [ ] The CLI lacks restore commands locally

   <details><summary>Answer</summary>

   The machinery is service-side, section 1's close. Modelling the counts in Python and labelling the boundary is the honest substitute this subject allows itself.
   </details>

## Check your understanding: worked problems
<!-- bite: 50a24b23-4f6d-44ee-b7fa-5f2de6fa453b -->

Fresh accident counts, same restore arithmetic. All modelled over the seed.

1. <!-- q: exact id="c78a4598" answer="1" -->
   In the documented $35$ day window model, a restore is planned at day $34$. How many days of reach remain at that moment?

   <details><summary>Answer</summary>

   1: $35 - 34 = \mathbf{1}$ day, worked example 1. The neighbouring moment at day $35$ would hold $0$.
   </details>

2. <!-- q: exact id="2a7d8369" answer="24" -->
   A drill deletes $2$ modelled items from the $26$ item table, then counts the live table. What does it count?

   <details><summary>Answer</summary>

   24: $26 - 2 = \mathbf{24}$ live items, worked example 3 with two deletions. The pre-delete recovery point still counts $26$.
   </details>

3. <!-- q: open id="0f921d18" -->
   A restored drill table counts customers $5$, dishes $6$, orders $7$, payments $7$. The evening takings question therefore cannot yet be trusted. Why, and what count fixes it?

   <details><summary>Answer</summary>

   Model answer: orders count $7$ against the seed's $8$, one order missing, so live takings may read short of $21900$. The fix is a recovery point counting $5 + 6 + 8 + 7 = \mathbf{26}$ before promotion, worked example 2's by-kind count.
   </details>

4. <!-- q: open id="7e7b0eb0" -->
   State the three recovery shapes by their copy's residence, and name which one an auditor reads outside the service.

   <details><summary>Answer</summary>

   Model answer: PITR restores a table inside the service at a chosen moment in its window; on-demand backup restores a table inside the service from a filed snapshot; export to S3 writes items outside DynamoDB for outside readers, the auditor's copy, sections 1 to 3.
   </details>

## Practice: drill a restore on paper
<!-- bite: b6ef0d18-a403-45af-a5e1-028fc10ab4e8 -->

1. Write the PITR restore shape for the seed table at a moment inside the window, naming source, new target and moment.
2. Count a modelled restore by kind and verify the total against $26$ before trusting any takings number from it.
3. Drill the deletion of orders $6$ and $8$ in the model: state live count, restored count, and the promotion decision in one sentence each.
4. List what an export carries out by kind, and write where its copy lives while PITR copies live inside the service.

**Done when** every restore names a new target, every count sums by kind before it is believed, and the word Local appears only beside the sentence that it has none of this machinery.

## Before moving on
<!-- bite: 53b5f296-e27c-43f9-a522-1dcc0ce67cb8 -->

You are ready for the next note when you can, without looking:

- recite the three copy residences: window, snapshot, outside export;
- count a restore by kind and state its target-name rule;
- explain why a Local restart is an empty list and never a recovery.

**Recap:** PITR offers any moment inside a documented $35$ day window, on-demand backups file whole-table snapshots on request, and exports carry counted copies outside the service. Restores manufacture new tables; drills count them; Local holds none of it.

**Previous:** [[databases/engines/dynamodb/12-replication-and-scaling|12 — Replication and Scaling]].

**Next:** [[databases/engines/dynamodb/14-operating-it-1|14 — Operating It 1: Throttles, Alarms and Cost]]. The service now needs watching: throttle signals, capacity alarms, contributor insight into hot keys, and the cost levers [[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]] priced in units.

## Related
<!-- bite: e3de3297-45b9-412b-bfce-d0724f0c44b4 -->

- Theory counterpart: [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]].
- The empty stand-in: [[databases/engines/dynamodb/01-installing-dynamodb-local-and-connecting|01 — Installing DynamoDB Local and Connecting]].
- Subject home: [[databases/engines/dynamodb/index|DynamoDB]].

## About this lesson
<!-- bite: a2b380d1-2730-427d-9cf0-19f5745958d4 -->

**Level:** Intermediate. Part of the DynamoDB subject, after [[databases/engines/dynamodb/12-replication-and-scaling|12 — Replication and Scaling]] and [[databases/29-durability-and-recovery-1|Durability and Recovery]] in the databases subject. Covers point-in-time recovery inside the documented $35$ day window shape, restore to a new table name, on-demand backup and restore, export to S3 as the outside copy, and restore drills counted by kind over the canonical $26$ items. The key-value framing folded from the former NoSQL reference §2.2 is credited in plain text rather than linked because that file is deleted at merge, and no part of that framing is carried as a recovery claim: recovery here is whole-table manufactured copies, a deliberate correction to any read of the copy as a rewindable hash map. Written-not-run throughout: no Local image was present locally, nothing was pulled, no AWS endpoint was called, PITR, backup and export are service shapes queued for the first live run, and every drill count is Python-modelled in `scripts/diagrams/db_engines_dynamodb.py` and asserted before drawing.
