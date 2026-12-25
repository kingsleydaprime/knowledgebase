---
id: a38c48df-54c8-440d-aa6e-f3ed6fcccffe
---

# Backups and Recovery

**Backing up in Neo4j, in this subject's Community drill, is materialising one database into a single dump file with `neo4j-admin`, then loading it — under a second name when proving it — and verifying the restored graph by counts.**

## Before you start
<!-- bite: 09ddfafe-ea64-44bb-8557-875cd30875be -->

You need:

- the modelled cluster honesty of [[databases/engines/neo4j/07-replication-and-scaling|07 — Replication and Scaling]];
- the theory counterpart first: [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]] owns snapshots, logs and point-in-time ideas. This lesson teaches Neo4j's `neo4j-admin` dump-and-load drill, restore-under-a-second-name verification, and the Enterprise online-backup shape, and links back instead of repeating recovery theory.

**After this lesson you will be able to:**

1. run the written `neo4j-admin database dump` / `database load` shapes against a stopped-or-staged database (labelled written shapes);
2. restore under a second database name and verify by counts: $26$ nodes and $23$ relationships, label by label;
3. state the point-in-time posture honestly: a dump is the moment it was taken; writes after it are not inside it;
4. name online backup as the Enterprise shape and dump/load as the Community procedure this subject actually drills.

**How to study it:** predict every verification count before "restoring". Spelling, flags and loud output for `neo4j-admin` are written-not-run; the counts are the Python model's assertions, and the drill's arithmetic is the lesson.

**Written-not-run honesty for this whole subject:** no `neo4j:5` image was present in the local `docker images` list when these lessons were written, and nothing was pulled or installed. Every Cypher reply, Browser result, driver shape and server output below is therefore labelled **written-not-run** and modelled in Python in `scripts/diagrams/db_engines_neo4j.py`, which asserts the canonical seed counts before drawing. Where a later sentence says a count or a path length, that number comes from that model, never from a quoted server run.

## What backups and recovery in Neo4j are
<!-- bite: 75a2d044-ddbd-4940-b879-103b520927d4 -->

The graph lives in one volume on one laptop — how do you materialise it as a file, bring it back under a second name, and prove the copy is whole before trusting it? The dump is a frozen copy of the store at dump time: every node, relationship, property and index structure the checks below enumerate. Loading recreates a database from that file; pointing the load at a *different* database name turns recovery into a rehearsal you can inspect side by side with the original, which is how backups earn trust before they are needed. 

Two honest boundaries frame the drill. First, **the dump is point-in-time**: writes after the dump instant are simply not in the file, and this lesson's timeline counts them. Second, **online backup — backing up a running cluster member without stopping it — is an Enterprise feature**, taught here as a named shape beside the Community procedure, never as something the lesson-01 container does. Command spellings (`neo4j-admin database dump <db> … --to-path=…`) are written-not-run for the 5.x line.

This is the canonical seed's safety drill: the same $26$ nodes and $23$ relationships of [[databases/engines/neo4j/02-modelling-the-data|lesson 02]], dumped, restored as a second database, and recounted label by label until the difference column reads zero — the graph counterpart of the other engine subjects' restore checks.

## Think of it like this
<!-- bite: f664f266-2886-40de-abe1-62e5a6a1bb26 -->

Think of the dump as photographing Mama Put's wall from [[databases/engines/neo4j/02-modelling-the-data|lesson 02]] at one instant: every pinned photograph, every string, every tag on every string, in one print. Loading the print under a second name pins a second wall in the next room, and the verification is counting photographs and strings on both walls until the counts agree. A loudspeaker announcement in the shop after the photograph ("order 9 just came in") is not in the print, however carefully the print was taken.

**Where the picture stops working.** Photographs do not check themselves at load time, and a print taken while the shop is mid-rearrangement is a different risk from loading one. Neo4j's dump procedure is built to snapshot a database consistently (written shape, queued live), and the drill's trust comes from the recount, not from the photograph's confidence. The worked examples therefore spend their lines on counts and differences, where recovery is actually proven.

## Where we stopped
<!-- bite: 91df00db-b7bb-4088-ae74-18cea4865a2c -->

[[databases/engines/neo4j/07-replication-and-scaling|Lesson 07]] ended with a modelled Enterprise cluster and one runnable Community server still holding the seeded graph. This lesson protects that graph: dump it, restore it as `mamaput_copy` beside the original, and refuse to call the drill done until every count agrees.

## Terms used in this lesson
<!-- bite: 6e050677-c4fa-4b53-b24b-3a49384b8cea -->

1. **Dump**: This is the materialised file `neo4j-admin database dump` writes for one database at one instant, carrying its nodes, relationships, properties and indexes.
2. **Load**: This is `neo4j-admin database load` recreating a database from a dump file, optionally under a different database name than the source.
3. **Second-name restore**: This is loading a dump as a new database beside the original so both can be counted and compared before any original is touched.
4. **Point in time**: This is the dump instant's frozen state. Writes after it are absent from the file by construction, not by error.
5. **Online backup**: This is the Enterprise shape backing up a running cluster member without stopping it. Community's drill here is dump and load.

## 1. Dump: materialise one database
<!-- bite: 464ecfb7-59b5-47d3-99d1-7d8bd83b278d -->

The Community procedure, written for the 5.x admin tool (flags and output written-not-run, queued for the first live drill):

```sh
docker exec mama-put-neo4j neo4j-admin database dump neo4j --to-path=/backup
```

The dump writes one file for the `neo4j` database into the container's backup path (mount a host directory there in your own drill; the path spelling is part of the queued live check). What the file carries is the whole seeded content the verification will recount: $5$ Customer, $6$ Dish, $8$ Order and $7$ Payment nodes, and $23$ relationships with their properties. The dump is taken at an instant; its timeline is worked example 3. A dump you have never loaded is a hope with a filename, which is why section 2 exists on the same page.

## 2. Load under a second name, then verify by counts
<!-- bite: 91fa91c9-4248-4eec-b31c-b7209f3e00a2 -->

Loading into a fresh database name leaves the original untouched for comparison:

```sh
docker exec mama-put-neo4j neo4j-admin database load neo4j --from-path=/backup --to-database=mamaput_copy
```

Then count both sides, label by label and type by type, and subtract. The modelled target is exact: nodes $26$ against $26$, relationships $23$ against $23$, differences $0$ and $0$. Any non-zero difference is the drill failing honestly — stop, compare, and re-dump rather than shrugging a count away. Verification queries are [[databases/engines/neo4j/03-querying|lesson 03]]'s patterns pointed at the second name: `MATCH (n) RETURN count(n)` per label, `MATCH ()-[r]->() RETURN count(r)` by type (written shapes). The second-name trick is the whole pedagogy: recovery rehearsed where mistakes are free.

## 3. Point in time, and what Enterprise online backup adds
<!-- bite: de0c7194-4897-40dd-9e85-add3d975135e -->

A dump restored tomorrow is the graph as of the dump instant. If the seeded evening's order 9 were written after the dump, the restore shows $8$ orders, not $9$ — the timeline counts this in worked example 3. Between dumps, durability rests on the server's own transaction log and the host subject's recovery theory ([[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]]); this subject does not claim a Community point-in-time-recovery product beyond that, and says so in its limits.

**Online backup is Enterprise.** It backs up a running cluster member's store incrementally while the cluster serves, the shape [[databases/engines/neo4j/07-replication-and-scaling|lesson 07]]'s topology exists to support. It is named, labelled and modelled here — never drilled, because the lesson-01 container is Community. The subject's runnable recovery story stays dump, second-name load, recount.

## Worked example 1: what the dump must carry
<!-- bite: 00ec4199-dda4-4476-a4a1-c2fc01897434 -->

**Formula.** Dump contents $=$ seeded graph: $5 + 6 + 8 + 7 = 26$ nodes; $8 + 8 + 7 = 23$ relationships.

**Knowns:** the canonical seed of [[databases/engines/neo4j/02-modelling-the-data|lesson 02]], in the default database before any lesson-05-style writes.

**Want:** both content counts $= ?$

## Worked example 1 continued: what the dump must carry
<!-- bite: e512e2a1-7570-4edc-b439-32eaff4504e8 -->

**Put in the values:** Nodes by label: Customer $5$, Dish $6$, Order $8$, Payment $7$.

$$5 + 6 + 8 + 7 = \mathbf{26}$$

Relationships by type: `PLACED` $8$, `CONTAINS` $8$, `HAS_PAYMENT` $7$.

$$8 + 8 + 7 = \mathbf{23}$$

The dump file (modelled contents) carries $\mathbf{26}$ **nodes and** $\mathbf{23}$ **relationships** with their properties — these two numbers are the acceptance test the load must pass in worked example 2, and any dump whose restored counts disagree is rejected by arithmetic, not by opinion.

![A table lists dump contents as five customers, six dishes, eight orders, seven payments and twenty-three relationships.](images/neo-08-dump-counts.svg)

## Worked example 2: second-name restore, differences zero
<!-- bite: 763e0401-3788-4096-82b8-b4dc6e930e9f -->

**Formula.** Difference $=$ source count $-$ restored count, per quantity. Nodes $26 - 26$; relationships $23 - 23$.

**Knowns:** source database counts from worked example 1; restored `mamaput_copy` counts in the model identical by construction of the drill.

**Want:** both differences $= ?$

## Worked example 2 continued: second-name restore, differences zero
<!-- bite: 55fc5d0b-cd53-4f99-b691-257f564d7ed0 -->

**Put in the values:** Nodes:

$$26 - 26 = \mathbf{0}$$

Relationships:

$$23 - 23 = \mathbf{0}$$

Label by label the same subtraction reads $5-5$, $6-6$, $8-8$, $7-7$ — all zero in the model. The drill's done-condition is exactly this column of zeros, checked on your own restored copy with [[databases/engines/neo4j/03-querying|lesson 03]]'s count patterns. A single non-zero ends the drill in failure and a fresh dump, however smooth the load output looked.

![A table compares source and restored counts showing zero differences for 26 nodes and 23 relationships.](images/neo-08-restore-verify.svg)

## Worked example 3: the write the dump cannot see
<!-- bite: b6347e69-56e1-4536-948a-c53b65a52583 -->

**Formula.** Restored orders $=$ orders at dump instant. Dump after seeded $8$; order 9 written after; restore shows $8$, live graph shows $9$.

**Knowns:** timeline: seed orders 1–8 exist; dump taken; hypothetical order 9 written afterwards ([[databases/engines/neo4j/05-transactions-and-concurrency|lesson 05]]'s draft, committed this time).

**Want:** order counts in the restore and in the live graph $= ?$

## Worked example 3 continued: the write the dump cannot see
<!-- bite: edb6fec3-1e4d-4830-a6ed-272a09d5e3ca -->

**Put in the values:** At dump instant: $\mathbf{8}$ orders frozen into the file. Order 9 lands afterwards:

$$8 + 1 = \mathbf{9 \text{ live orders}}$$

Restore the dump under a second name and count: $\mathbf{8}$.

$$9 - 8 = \mathbf{1 \text{ order the dump honestly lacks}}$$

That $1$ is not corruption; it is the point-in-time contract, counted. Recovery plans therefore schedule dumps so the acceptable-loss window (writes since the last dump) is a chosen number, reviewed in the host subject's recovery lesson — here, modelled as $1$ order.

![A timeline shows a dump taken after eight seeded orders while a ninth order written later stays outside the restored copy.](images/neo-08-timeline.svg)

## Worked example 4: two backup shapes, one label each
<!-- bite: 6694ede2-66cb-4f69-8fff-f81fb0df828b -->

**Formula.** Community drill $=$ dump + load + recount ($26$, $23$, differences $0$). Enterprise addition $=$ online backup of a running member, labelled, not drilled.

**Knowns:** [[databases/engines/neo4j/01-installing-neo4j-and-connecting|lesson 01]]'s container is Community `neo4j:5`. [[databases/engines/neo4j/07-replication-and-scaling|Lesson 07]]'s cluster is modelled Enterprise.

**Want:** which shape this subject runs, and which it only names $= ?$

## Worked example 4 continued: two backup shapes, one label each
<!-- bite: d2964a82-3759-4bb8-a216-3eea99e42343 -->

**Put in the values:** This subject **runs** (in its written drill) dump and load: one file out, second-name database in, counts compared — $26$ and $23$ landing at difference $0$ is the pass mark.

This subject **names** online backup: an Enterprise procedure for backing up a live cluster member. Its cost model, incremental mechanics and spellings are owned by an Enterprise live run this laptop subject queues, exactly as [[databases/engines/neo4j/07-replication-and-scaling|lesson 07]] queues elections. Two shapes, two labels, no smuggling.

![Boxes contrast the Community dump and load drill with Enterprise online backup labelled as a modelled shape.](images/neo-08-online-backup.svg)

## Common pitfalls
<!-- bite: 9f0faa9d-07cd-4613-aa63-e50c93055ea5 -->

1. **Calling an unloaded dump a backup.** Trust is the recount: $26$ and $23$ with differences $0$ (worked example 2). Until a second-name load passes, the file is an unverified hope.
2. **Restoring over the original first.** Second-name loads exist so mistakes are free. Overwriting the source before counting both sides converts a rehearsal into the incident.
3. **Expecting post-dump writes inside the file.** Order 9 after the dump restores as absent (worked example 3): $8$ in the file, $9$ live. Schedule dumps against an acceptable-loss number, on purpose.
4. **Presenting online backup as a Community flag.** It is Enterprise, like [[databases/engines/neo4j/07-replication-and-scaling|lesson 07]]'s clustering. The Community container dumps and loads; it does not incrementally back up a live member.
5. **Quoting neo4j-admin spellings as observed.** Flags and paths here are written-not-run 5.x shapes. The first live drill confirms or corrects them; the counts are the contract either way.
6. **Verifying only the node total.** Label and type counts catch what a total hides: $26$ right with customers and dishes swapped is still a failed restore. Count by kind, then subtract.

## Limits: where this lesson bends
<!-- bite: 7ba6854f-5c42-489f-b992-cca433b25424 -->

- **Point-in-time posture is stated, not productised.** A dump freezes its instant; this subject claims no Community continuous point-in-time recovery beyond the host theory and the server's own logs, and queues any product claim for a live run.
- **Online backup is Enterprise-modelled.** Mechanics and costs belong to an Enterprise cluster run. The runnable drill is dump, second-name load, recount.
- **Admin spellings are written shapes.** `neo4j-admin database dump/load` flags, paths and loud output are queued for the first live execution; if a flag differs, the counts and the drill survive the correction.
- **A dump is only as fresh as its schedule.** Acceptable loss equals writes since the last dump — modelled here as $1$ order. Choosing that number is operations, and [[databases/engines/neo4j/09-operating-it|lesson 09]]'s panel includes watching it.

## Check your understanding
<!-- bite: 8c413b83-205e-4539-b055-ec33482b8be3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c7281f89" -->
   The seeded dump must carry how many nodes and relationships in the model?

   - [ ] 19 nodes, 23 relationships
   - [x] 26 nodes, 23 relationships
   - [ ] 26 nodes, 26 relationships
   - [ ] 8 nodes, 7 relationships

   <details><summary>Answer</summary>

   $\mathbf{26}$ nodes ($5+6+8+7$) and $\mathbf{23}$ relationships ($8+8+7$) — worked example 1.
   </details>

2. <!-- q: mcq id="019375e0" -->
   A second-name restore verifies clean when the differences read…

   - [x] Nodes 0, relationships 0
   - [ ] Nodes 1, relationships 0
   - [ ] Any small difference is fine
   - [ ] Only the node total matters

   <details><summary>Answer</summary>

   $26-26 = \mathbf{0}$ and $23-23 = \mathbf{0}$, label by label — worked example 2.
   </details>

3. <!-- q: mcq id="f7e44f89" -->
   Order 9 is written after the dump. The restored copy counts orders as…

   - [ ] 9, the latest graph
   - [x] 8, the dump-instant graph
   - [ ] 0, loads refuse stale files
   - [ ] 10, plus a tombstone

   <details><summary>Answer</summary>

   $\mathbf{8}$: the dump froze before order 9; $9 - 8 = 1$ order honestly absent — worked example 3.
   </details>

4. <!-- q: mcq id="bb92276d" -->
   Online backup in this subject is…

   - [ ] A Community flag on neo4j-admin
   - [x] An Enterprise feature, modelled and labelled, not drilled
   - [ ] Provided by the page cache
   - [ ] The same thing as dump and load

   <details><summary>Answer</summary>

   **Enterprise**, named beside the Community dump/load drill — worked example 4.
   </details>

5. <!-- q: mcq id="2270713a" -->
   Why restore under a second database name before trusting a dump?

   - [ ] Loads require a new name always
   - [x] So source and restored counts can be compared with the original untouched
   - [ ] To save disk space
   - [ ] Second names load faster

   <details><summary>Answer</summary>

   Comparison with a free mistake surface: both sides counted, differences zero, original intact — section 2.
   </details>

## Check your understanding: worked problems
<!-- bite: 92bd797a-041f-4b11-aef0-0b63a5defd7f -->

Fresh numbers, same methods as the worked examples.

1. <!-- q: exact id="7a925c67" answer="8" -->
   A dump is taken over the seeded graph (8 orders). One further order is written afterwards, then the dump is restored under a second name. How many orders does the restored copy count?

   <details><summary>Answer</summary>

   8. The dump froze $\mathbf{8}$ orders; the ninth write is outside the file — worked example 3.
   </details>

2. <!-- q: open id="5c6c187e" -->
   Source counts are 26 nodes and 23 relationships; a restored copy counts 24 nodes and 23 relationships. State the verdict and the next move.

   <details><summary>Answer</summary>

   Model answer: differences $26-24 = 2$ nodes and $0$ relationships — the drill **fails**; do not trust the copy. Re-dump from the source, reload under a fresh second name, and recount by label until every difference is $0$ (worked example 2).
   </details>

3. <!-- q: open id="8afc07bf" -->
   In one sentence each: what does the Community drill in this lesson do, and what does Enterprise online backup add?

   <details><summary>Answer</summary>

   Model answer: dump materialises one database to a file and load-plus-recount proves it (26/23, differences 0). Online backup (Enterprise) backs up a running cluster member without stopping it — named and modelled, not drilled (worked example 4).
   </details>

4. <!-- q: open id="b9365af7" -->
   A teammate verifies a restore by checking only that the total node count is 26. Name the failure this misses.

   <details><summary>Answer</summary>

   Model answer: kind swaps and compensating errors — 26 total with, say, 6 customers and 5 dishes passes the total and fails reality. Count per label and per relationship type, then subtract (worked example 1–2).
   </details>

## Practice: dump, restore, recount
<!-- bite: 10aa625b-eefe-4b71-ac62-a290f07b2562 -->

1. Take the written dump shape against your seeded database and note every flag you had to confirm live; that list is your correction queue.
2. Load under `mamaput_copy`; count nodes by label and relationships by type on both names; subtract and require $0$ everywhere.
3. Write one order after a dump (your own Order 9 shape), restore the older file under a third name on paper, and count the honest $1$-order gap.
4. Write the Enterprise label beside online backup in your notes, and delete any sentence implying the Community container performs it.

**Done when** the dump models at 26 nodes and 23 relationships, the second-name restore subtracts to zero on every kind, the post-dump order counts as exactly one absent order, and online backup sits labelled Enterprise-only.

## Before moving on
<!-- bite: a8793406-abe0-4026-bd0d-14c3d3f9a48f -->

You are ready for the next note when you can, without looking:

- recite dump contents as counts by kind;
- verify a restore by subtraction, not by load output;
- state the point-in-time window and the Enterprise boundary without mixing them.

**Recap:** Dump materialises the seeded graph ($26$ nodes, $23$ relationships); a second-name load plus per-kind recounts (differences $0$) is the proof; writes after the dump are outside the file by contract ($8$ restored against $9$ live in the timeline model); and online backup stays labelled **Enterprise**, modelled, never drilled on Community.

**Previous:** [[databases/engines/neo4j/07-replication-and-scaling|07 — Replication and Scaling]].

**Next:** [[databases/engines/neo4j/09-operating-it|09 — Operating It]]. The protected graph now needs watching: PROFILE plans, slow-query thresholds, cache pressure and connection budgets.

## Related
<!-- bite: 2958a2b3-93ab-4cf1-811f-61e0a889653d -->

- Theory counterpart: [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]], whose point-in-time ideas this lesson drills.
- Dump and restore in rows: [[databases/engines/postgresql/08-backups-and-recovery|PostgreSQL 08 — Backups and Recovery]].
- Subject home: [[databases/engines/neo4j/index|Neo4j]].

## About this lesson
<!-- bite: fed31762-f91e-4440-9b0d-48a22dae7815 -->

**Level:** Intermediate. Part of the Neo4j subject. Covers the `neo4j-admin database dump` / `database load` drill shapes, restore under a second database name with count verification (26 nodes, 23 relationships; differences 0), the honest point-in-time posture (a post-dump order restores as absent), and online backup named as Enterprise. Folded from the former NoSQL reference §6 patterns' operational successors and §8's when-to-use-which framing, adapted to the canonical seed's safety drill and credited here in plain text rather than copied. **Written-not-run:** no `neo4j:5` image was present locally and nothing was pulled, so admin spellings, paths and output are written shapes queued for the first live drill; the count arithmetic is asserted by the Python model in `scripts/diagrams/db_engines_neo4j.py`, and online backup is labelled Enterprise-modelled throughout.
