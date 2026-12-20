---
id: eec41c98-09db-4b8f-b249-b0c953e3521e
---

# Replication and Scaling

**Replication in Elasticsearch is copying whole shards: an index's primary shards each hold the index split into Lucene pieces (lesson 06), and replicas are full copies of those primary shards placed on other nodes, serving reads and surviving node loss.**

## Before you start
<!-- bite: 9b9e35d3-2502-44fe-ae10-90def8fcc96a -->

You need:

- the Lucene shard anatomy of [[databases/engines/elasticsearch/06-how-it-stores-data|06 — How It Stores Data]] (segments plus translog per shard copy);
- the theory counterpart first: [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]] owns copies, leaders and scaling-out as ideas. This lesson teaches Elasticsearch's own scaling unit — primary and replica shards across nodes — and its allocation and role machinery, linking back instead of re-teaching the theory.

**After this lesson you will be able to:**

1. count primary shards, replicas and document copies for the dishes index at laptop and production settings;
2. explain allocation: why a replica refuses the primary's node, and what yellow health on one node means;
3. size primary shards with ceiling arithmetic under a named rule of thumb, and say when Mama Put outgrows one shard;
4. name node roles and the master majority, with counts.

**How to study it:** all behaviour here is modelled — no multi-node cluster was run for this subject, and the single-node laptop cannot even assign a replica. Counts are asserted in `scripts/diagrams/db_engines_elasticsearch.py`; allocation verdicts are modelled judgements a live `_cluster/allocation/explain` must confirm (lesson 09 reads that signal).

## What replication and scaling in Elasticsearch is
<!-- bite: 5d577bad-22ca-4ee0-b291-7edfa43b0f7e -->

One shard holds the whole menu today, so what are replicas for, where are copies allowed to live, and how big must Mama Put grow before one shard stops being the right answer? Scaling out means more primary shards (chosen at index creation, immutable afterwards) spread over more data nodes, with the cluster coordinating searches across the pieces. Replica counts, by contrast, can change at any time. Allocation is the cluster's placement machinery deciding which node may hold which copy — a primary and its replica never share a node by default, so one node loss leaves a live copy to promote.

Mama Put today needs the opposite of drama: $1$ primary shard and, in production shape, $1$ replica across two nodes; on the laptop, $0$ replicas so health stays green with nowhere unassigned. This lesson prices that smallness honestly and shows the arithmetic that ends it.

## Think of it like this
<!-- bite: 2aef66bc-45ec-4acf-a4ab-7fd55f2d49ac -->

Think of the menu binder from lesson 06 split for a busy shop. The binder is divided into sections (primary shards), each section photocopied whole (a replica), and the photocopies shelved in a different shop (another node) so a fire in one shop leaves the menu readable in the other. Customers asking questions get routed to whichever shelf answers first; the owner asking "where is section two's copy?" gets a shelf answer, never "on top of the original".

**Where the picture stops working.** Photocopies do not update themselves and shelves do not choose themselves. Real replicas trail the primary's translog by replication lag, allocation weighs disk watermarks and awareness rules before shelving anything, and master-eligible nodes vote on cluster changes by majority. The worked examples count copies, placements and votes; the picture only names them.

## Where we stopped
<!-- bite: 830dc0af-9ffc-4569-8018-b7bf0a4d9cae -->

Lesson 06 ended with one primary shard's segments and translog on one laptop disk, six documents stored once. This lesson adds the copy, the second node it lives on, and the thresholds that would someday demand more shards.

## Terms used in this lesson
<!-- bite: 0589f7fa-3bec-4574-8495-626359011daf -->

1. **Primary shard**: This is one of the index's original Lucene pieces, created at index creation in the declared count. Documents are routed to exactly one primary shard; replicas copy primaries.
2. **Replica shard**: This is a full copy of one primary shard on another node, kept in sync from the primary, serving reads and promoting itself if the primary's node is lost.
3. **Node roles**: This is the job set a node carries: master-eligible (cluster state votes), data (stores shard copies), coordinating (fans out queries), ingest (parses documents on the way in), with combinations for small clusters.
4. **Shard allocation**: This is the cluster's placement decision for every shard copy: which node holds it, under awareness, watermark and balancing rules, explained per shard by the allocation-explain signal of lesson 09.
5. **Data node**: This is a node whose data role stores shard copies and serves their searches — the shelf the photocopies live on.
6. **Cluster state**: This is the agreed metadata (indexes, mappings, routing, node membership) every master-eligible node votes to advance by majority.

## 1. Copies: primaries split, replicas duplicate
<!-- bite: 89a702ce-9aeb-4e42-bc2f-55b6b92b2f53 -->

Set `number_of_shards` $1$ and `number_of_replicas` $1$ and the dishes index holds $2$ shard copies: one primary, one replica, each a full Lucene index of the same $6$ documents. Searches fan out to whichever copies answer; writes go to the primary and replicate. Change `number_of_shards` later and nothing happens — the setting is fixed at creation, so a wrong initial split is repaired by a new index and the lesson 08 rebuild, never by editing. Change `number_of_replicas` and allocation reacts at once, which is why the laptop lesson could set $0$ and production sets $1$ against the same index shape.

## 2. Allocation: copies refuse to room together
<!-- bite: 3d5c8581-6977-447f-beb8-4bce660a051b -->

Default allocation awareness keeps a primary and its replicas off the same node, so any single node loss leaves at least one live copy of every shard. On the one-node laptop a requested replica therefore stays unassigned — yellow health, reads fine, copy waiting for a home that does not exist — which is awareness succeeding, not failing. Disk watermarks add the second refusal: a node past its flood-stage watermark stops accepting new shard copies (and starts relocating others), so a nearly-full node is refused even when it is the only candidate. Lesson 09 reads both refusals out of the allocation-explain signal; here the placement counts are modelled: two nodes, primary on one, replica on the other, one loss survivable with $1$ live copy per shard.

## 3. Sizing: when one shard stops being enough
<!-- bite: f7189caf-6a5f-4d38-a30a-844f836fa538 -->

Shard count is a capacity decision made before the data arrives, priced here with a named rule of thumb: keep primary shards to a modelled $30$ GB each (guidance-shaped, labelled as the model it is, never measured on a live node for this subject). A projected $90$ GB index then needs ceiling$(90 / 30) = 3$ primary shards; Mama Put's six documents sit orders of magnitude below one shard's comfortable size, needing $1$ primary shard with $1$ replica in production shape and $0$ on the laptop. The thresholds that end one-shard contentment are shard size, per-shard document count and query fan-out latency under real load — all live measurements this lesson names and refuses to invent numbers for beyond the ceiling arithmetic asserted in its model.

## 4. Node roles: who votes, who stores, who asks
<!-- bite: 287fa16e-ab58-482f-b14c-4337a240486f -->

A node carries declared roles. Master-eligible nodes hold and vote on cluster state: three of them elect by majority of $2$, the arithmetic that keeps two partitions from both believing they lead. Data nodes store shard copies and answer their searches. Coordinating nodes receive client searches and fan them out across shards without necessarily holding copies. Ingest nodes run pipelines parsing documents on the way in. Small clusters combine roles on each node (the lesson 01 laptop node is all of them at once); separated roles are the production shape when data volume or job isolation demands it. This subject names the four roles and the majority count, and deep-teaches none of their tuning.

## Worked example 1: one primary, one replica, twelve copies
<!-- bite: 9152dc27-7a03-4a42-81a6-8b44a9ce8f1e -->

**Formula.** Shard copies $= 1 \text{ primary} + \text{replicas}$ per primary shard. Document copies $=$ logical documents $\times$ shard copies.

**Knowns:** $1$ primary shard (laptop creation setting), $1$ replica in production shape, $6$ logical dish documents.

**Want:** shard copies and document copies $= ?$

## Worked example 1 continued: one primary, one replica, twelve copies
<!-- bite: af15c46d-11da-49cd-80a0-45c0d4ce0baf -->

**Put in the values:** shard copies $= 1 + 1 = \mathbf{2}$. Document copies $= 6 \times 2 = \mathbf{12}$, asserted in the diagram model. The primary shard is a Lucene index of segments and translog (lesson 06); the replica is a second such index on another node's disk, replicating writes from the primary. Same six documents, twice the disk, one node loss of headroom — the entire trade in two multiplications.

![One primary shard plus one replica makes two shard copies holding twelve document copies, modelled arithmetic.](images/es-07-shard-copies.svg)

## Worked example 2: sizing shards that do not exist yet
<!-- bite: c3da9a6d-0d9a-40e5-9d25-bf983f34047f -->

**Formula.** Primary shards required $=$ ceiling(projected size $\div$ per-shard guidance), with guidance modelled at $30$ GB per shard. Shard count is fixed at creation; replicas are not.

**Knowns:** a hypothetical grown index projected at $90$ GB; Mama Put today at $6$ documents.

**Want:** primary shards for the projection, and for Mama Put $= ?$

## Worked example 2 continued: sizing shards that do not exist yet
<!-- bite: cc7cd72a-d4a9-407b-98e2-6af8f77816e4 -->

**Put in the values:** $90 \div 30 = 3$, ceiling of an exact division is $\mathbf{3}$ primary shards. Mama Put: six documents need $\mathbf{1}$ primary shard under any plausible guidance — the ceiling of a rounding error is still $1$, and that $1$ is the lesson's laptop setting. The $30$ GB figure is the named rule of thumb the model asserts, labelled as guidance-shaped; a live sizing decision measures shard bytes and query latency on the pinned 8 line before splitting anything, and splits by creating a new index (lesson 08 rebuild), never by editing the shard count.

![Primary shards by projected size under a modelled 30 GB rule: one for Mama Put, three at ninety gigabytes.](images/es-07-shard-sizing.svg)

## Worked example 3: two nodes, one survivable loss
<!-- bite: 8db2fae5-47f3-416f-8568-5fa1fcadf5fd -->

**Formula.** Live copies after losing one node $=$ copies placed off that node. Allocation awareness forbids primary-plus-replica co-location, so a $1+1$ index on $2$ nodes keeps $1$ copy per shard live after either loss.

**Knowns:** modelled topology — laptop $1$ node with $1$ replica requested; then $2$ nodes accepting placement.

**Want:** replica state on one node, and live copies per shard after one loss on two nodes $= ?$

## Worked example 3 continued: two nodes, one survivable loss
<!-- bite: 465a4875-6708-49e8-a856-f2ef5da59447 -->

**Put in the values:** on $\mathbf{1}$ node the replica is unassigned (yellow health, lesson 09): copies live $= 1$ primary, waiting copy $= 1$. On $\mathbf{2}$ nodes allocation places the replica on the other node: after losing either node, live copies per shard $= \mathbf{1}$ — the promotion candidate, reads continuing from the survivor. Awareness bought that survival by refusing the easy placement twice; lesson 09's allocation-explain reading shows the refusal reason by name when it happens on a live cluster.

![Allocation by topology: a replica homeless on one node, housed on another node so one loss leaves a live copy.](images/es-07-allocation.svg)

## Worked example 4: roles and the majority of three
<!-- bite: deffcb4b-772d-4904-9a10-649cbb59ca3a -->

**Formula.** Majority of $n$ voting members $= \lfloor n/2 \rfloor + 1$. For $n = 3$: majority $= 2$.

**Knowns:** $3$ master-eligible nodes in the modelled production shape; roles master-eligible, data, coordinating, ingest.

**Want:** the majority count, and each role's one-line job $= ?$

## Worked example 4 continued: roles and the majority of three
<!-- bite: e3c75ee8-dc7c-4fcc-b3d0-c8ee56d5b8cd -->

**Put in the values:** majority $= 3 \div 2$ floored $= 1$, then $1 + 1 = \mathbf{2}$ — two of three master-eligible nodes must agree to advance cluster state, so a lone partition cannot elect itself leader. Jobs: master-eligible nodes vote on cluster state; data nodes store shard copies; coordinating nodes fan searches out; ingest nodes parse documents on the way in. Combined on one laptop node (lesson 01) all four ride together; separated, they are the production shapes this subject names without tuning.

![Node roles with the master-eligible majority counted: two of three votes advance cluster state, modelled.](images/es-07-node-roles.svg)

## Common pitfalls
<!-- bite: 20b8969b-14e0-459b-a54a-2a3a56fcb13e -->

1. **Requesting replicas on a one-node laptop and panicking at yellow.** Awareness correctly refuses same-node copies (worked example 3); set $0$ replicas for the lab or add a node. Yellow here is placement honesty.
2. **Expecting to raise shard count in place when data grows.** `number_of_shards` is fixed at creation (section 3); growth past one shard means a new index and a rebuild from PostgreSQL (lesson 08), planned before the wall.
3. **Co-locating primary and replica by configuration pressure.** Awareness exists so one loss cannot take both copies; overriding it for convenience spends the survival the replica was bought for.
4. **Sizing shards by document count alone.** Bytes per shard, per-shard search load and fan-out latency decide splits (worked example 2); six documents settles nothing about a grown menu.
5. **Confusing replica lag with replica absence.** A replica trails the primary's writes by replication distance; stale reads there are lag (lesson 05's core counterpart territory), while an unassigned replica is placement (worked example 3). Different signals, different fixes.
6. **Letting every node be master-eligible by default drift.** Voting members multiply state agreement cost; roles are declared on purpose (section 4), majority arithmetic included.

## Limits: where this scaling story bends
<!-- bite: 5e5cf0a0-1c16-44b8-bbd4-42d069f24a90 -->

- **No multi-node run exists for this subject.** Allocation, promotion and lag behaviour are modelled counts and named mechanisms; a live two- and three-node drill on the pinned 8 line is queued, including timed node loss.
- **The $30$ GB shard guidance is labelled model.** It prices the ceiling arithmetic honestly as a rule of thumb, not a measured threshold; live sizing measures bytes and latency first.
- **Replicas copy shards, not records.** A promoted replica is still a search copy beside PostgreSQL (lesson 02); replication inside the cluster never promotes the copy to system of record.
- **Shard-count changes are rebuilds.** The fix for a wrong initial split is lesson 08's delete-and-reindex from the record — cheap at Mama Put scale, a project at real scale, which is why section 3's arithmetic happens before creation.

## Check your understanding
<!-- bite: 1a70e1d6-050a-4127-8bbc-c8ac1fb40c11 -->

Try each one before you open the answer.

1. <!-- q: mcq id="fe5bb706" -->
   An index is created with $1$ primary shard and later needs $3$ primaries for growth. How does that change happen?

   - [ ] By updating `number_of_shards` in place
   - [x] It cannot: create a new index with $3$ primaries and rebuild into it from PostgreSQL (lesson 08)
   - [ ] By raising replicas to $3$
   - [ ] By a refresh

   <details><summary>Answer</summary>

   Primary shard count is fixed at creation (sections 1 and 3). Replica count changes freely; shard count changes only by rebuild into a new index.
   </details>

2. <!-- q: mcq id="1fb46833" -->
   On your one-node laptop, health is yellow with your replica unassigned. Diagnosis?

   - [ ] Data is being lost
   - [x] Allocation awareness refuses to place a primary and its replica on the same node, and no second node exists
   - [ ] The heap is undersized
   - [ ] Refresh is disabled

   <details><summary>Answer</summary>

   Placement honesty, not loss (worked example 3): the primary serves reads while the copy waits for another node. The lab sets $0$ replicas so this state is a lesson, not a surprise.
   </details>

3. <!-- q: mcq id="d0d5109c" -->
   Under the modelled $30$ GB per-shard guidance, a projected $60$ GB index needs how many primary shards?

   - [ ] $1$
   - [x] $2$
   - [ ] $6$
   - [ ] $60$

   <details><summary>Answer</summary>

   Ceiling$(60 / 30) = \mathbf{2}$ — worked example 2's division at the quiz's projection.
   </details>

4. <!-- q: mcq id="ea5223e0" -->
   Three master-eligible nodes must advance cluster state. How many must agree?

   - [ ] $1$ of $3$
   - [x] $2$ of $3$
   - [ ] $3$ of $3$
   - [ ] All data nodes

   <details><summary>Answer</summary>

   Majority $\lfloor 3/2 \rfloor + 1 = 2$ (worked example 4), so no lone partition can elect itself and advance state alone.
   </details>

5. <!-- q: mcq id="c8d7d2a7" -->
   Which copies does a data node hold in this subject's production shape for dishes?

   - [ ] Only primaries, never replicas
   - [x] Shard copies — primaries and replicas of the dishes index, as Lucene segment sets (lesson 06)
   - [ ] The PostgreSQL record files
   - [ ] Kafka topics

   <details><summary>Answer</summary>

   Data nodes store shard copies (section 4); the PostgreSQL record stays in PostgreSQL, and brokers are lesson 10's sync machinery, not shard storage.
   </details>

## Check your understanding: worked problems
<!-- bite: e96daf5d-45f9-4e6f-a542-2efe54f0547d -->

Fresh numbers, same methods. The first two answers are asserted in the diagram script's quiz checks.

1. <!-- q: exact id="fb5376e3" answer="2" -->
   A projected $60$ GB index is sized at a modelled $30$ GB per primary shard. How many primary shards does the ceiling rule give?

   <details><summary>Answer</summary>

   2. $60 \div 30 = 2$, ceiling unchanged at an exact division: $\mathbf{2}$ primary shards — worked example 2 at the quiz's projection.
   </details>

2. <!-- q: exact id="13868b8f" answer="2" -->
   Three master-eligible nodes vote on cluster state. What is the majority count?

   <details><summary>Answer</summary>

   2. $\lfloor 3/2 \rfloor + 1 = \mathbf{2}$ agreeing members required — worked example 4's arithmetic.
   </details>

3. <!-- q: open id="7c110d46" -->
   A two-node cluster loses the node holding a primary shard; its replica lives on the survivor. State the live-copy count per shard and the replica's next job.

   <details><summary>Answer</summary>

   Model answer: $1$ live copy per shard remains (worked example 3), and the surviving replica is promoted toward primary duty while allocation seeks a replacement copy on a remaining node — reads continue from the survivor meanwhile.
   </details>

4. <!-- q: open id="627f6448" -->
   Mama Put's menu grows to a projected $45$ GB index. Using the modelled guidance, how many primary shards, and how is the change actually made?

   <details><summary>Answer</summary>

   Model answer: ceiling$(45 / 30) = 2$ primary shards. The change is made by creating a new index with that shard count and rebuilding the documents from PostgreSQL (lesson 08), since the existing index's shard count is fixed at its creation (section 3).
   </details>

## Practice: count copies before you cluster
<!-- bite: 99eaadb8-ce5c-4703-ab5e-64342f0feaa8 -->

1. On the laptop, flip `number_of_replicas` $0 \rightarrow 1$ on a throwaway index and record the yellow state and the unassigned copy name from health.
2. Compute shard counts by hand for projections $30$, $60$ and $90$ GB under the modelled guidance; compare with worked example 2.
3. Sketch the two-node placement for dishes (primary one side, replica other) and mark what survives each single-node loss.
4. List the four node roles against lesson 01's single node and name which roles it combines.

**Done when** the replica flip shows unassigned-on-one-node, the ceiling counts read $1$, $2$, $3$, the two-node sketch keeps $1$ live copy per shard after either loss, and the majority of three is recited as $2$.

## Before moving on
<!-- bite: f0014d82-fc3b-41a2-b5e9-8f3153cbe086 -->

You are ready for the next note when you can, without looking:

- count shard copies and document copies from primary and replica settings;
- explain replica refusal on one node as awareness succeeding;
- size shards by ceiling arithmetic and recite the majority rule.

**Recap:** primary shards split the index at creation and replicas copy them whole onto other nodes under allocation awareness; shard count is fixed, replica count is free, sizing is ceiling arithmetic under a labelled $30$ GB model, and node roles (master-eligible by majority, data, coordinating, ingest) name who does what — modelled throughout, because no multi-node run backs this subject yet.

**Previous:** [[databases/engines/elasticsearch/06-how-it-stores-data|06 — How It Stores Data]].

**Next:** [[databases/engines/elasticsearch/08-backups-and-recovery|08 — Backups and Recovery]]. Recovery gets its two roads: snapshots to a repository with restore-and-count proof, and the centrepiece rebuild of the whole index from PostgreSQL.

## Related
<!-- bite: 40d56d5a-f0d3-4391-ad51-3c4b4c285639 -->

- Theory counterpart: [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]], copies and leaders as ideas, shards here.
- The shard anatomy being copied: [[databases/engines/elasticsearch/06-how-it-stores-data|06 — How It Stores Data]].
- Subject home: [[databases/engines/elasticsearch/index|Elasticsearch]].

## About this lesson
<!-- bite: 7888d2a9-5e3b-4c17-9a31-8a3d84701592 -->

**Level:** Intermediate. Lesson 07 of the Elasticsearch subject. Covers primary and replica shards as the scaling unit (a primary shard as a Lucene index), allocation awareness and watermark refusals as placement counts, ceiling shard sizing under a labelled $30$ GB rule of thumb, immutable shard count against changeable replicas, and node roles with the master majority. Folded from the former NoSQL reference §7.2 (shard and replica concepts, fixed shards against changeable replicas) adapted to Mama Put scale, and credited here rather than copied; the reference's example shard counts ($5$, then $3$) are replaced by this subject's one-shard arithmetic with its growth priced. **Modelled throughout, WRITTEN-NOT-RUN for clusters:** no multi-node cluster, allocation run or promotion was executed for this subject; every count is asserted in `scripts/diagrams/db_engines_elasticsearch.py`, and live allocation-explain verdicts are queued checks read properly in lesson 09.
