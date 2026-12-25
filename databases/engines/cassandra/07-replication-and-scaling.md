---
id: ac071a80-b386-43c6-9cf7-eb6081a1b0f6
---

# Replication and Scaling

**Replication in Cassandra is placing each partition's copies on the next distinct nodes clockwise from its token owner, under a strategy the keyspace names: `NetworkTopologyStrategy` asks for a copy count per datacentre, and every node is seeded from the gossip ring with no primary to copy from.**

## Before you start
<!-- bite: 3c82c74f-1407-4149-afed-47a58429d98e -->

You need:

- the modelled tables and storage path from [[databases/engines/cassandra/06-how-it-stores-data|06 — How It Stores Data]];
- the theory counterpart [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]] for lag, quorums and why a replica is not a backup. This lesson is Cassandra's placement machinery: token ranges, replica sets under a datacentre-aware strategy, node growth by streaming, and repair.

**After this lesson you will be able to:**
1. place modelled partitions on a five-node ring and name each replica set;
2. say what range a joining node streams, counted in ring tokens;
3. read a multi-datacentre replication setting in copies and local quorum acks;
4. name the ranges repair must cover after a node returns from an outage.

**How to study it:** keep the five-node modelled ring open beside every example. Counts are Python models asserted in the diagram script; a live three-node ring is queued in the subject live-run list.

## What replication in Cassandra is
<!-- bite: 0886b3c0-3abb-4736-8093-e997239ab001 -->

Copies live on many equal nodes, so how does the ring place them, how does a new node take its share, and what repairs the copies a dead node missed? Gossip is the membership chatter nodes use to learn who is up. Adding a node means choosing its tokens, streaming the ranges those tokens take over from surviving replicas, and serving reads as an equal peer, which is scaling out. Copies diverge while nodes are down, converge by hinted handoff for brief absences and by repair for everything else, and disagreeing cells reconcile by timestamp at read time, as [[databases/engines/cassandra/05-transactions-and-concurrency|lesson 05]] taught.

## Think of it like this
<!-- bite: 01f756ba-1836-49d8-b687-d4e477d19220 -->

Think of the ring as seats around Mama's big round counter, each seat holding a range of order slips by hash token. A new seat inserted between two old ones takes the slips in the arc behind it, handed over by the neighbours. When a seat is empty for an evening, neighbours cover its slips from their copies, and when the sitter returns, the arcs they missed are recopied by repair before anyone trusts the seat again.

**Where the picture stops working.** Counter seats are fixed arc by arc. A real Cassandra node normally holds many small token ranges interleaved with its neighbours, so a joining node streams many slices at once, not one arc. The one-range model in this lesson is the teaching simplification, labelled modelled, and the live run records the real vnode shape.

## Where we stopped
<!-- bite: 50def60b-458a-4a42-95c7-84f2190524c8 -->

[[databases/engines/cassandra/06-how-it-stores-data|Lesson 06]] ended on one node: writes in the commit log and memtable, flushes as SSTables, compaction merging 540 modelled bytes to 200 live. This lesson multiplies those files across nodes: the same menu table's partitions placed on a modelled five-node ring, then a sixth seat added, then a second datacentre, then a repaired return.

## Terms used in this lesson
<!-- bite: 778b64f6-2df0-4816-a8a6-9c473a45653c -->

1. **Token range**: This is the arc of the ring ending at one node token: partitions whose tokens fall in it are primarily owned by that node.
2. **Replica set**: This is the set of distinct nodes holding copies of one partition: the owner plus the next distinct nodes clockwise until the replication factor is met.
3. **Streaming**: This is the transfer by which a joining node receives the ranges its tokens take over, from the replicas already holding those partitions.
4. **Gossip**: This is the peer-to-peer membership protocol by which nodes learn each other's state and address seed lists.
5. **Repair**: This is the anti-entropy process, run with `nodetool repair`, that compares replicas range by range and transfers cells they disagree on.
6. **Hinted handoff**: This is the stored hint a live node keeps for a down peer's writes, replayed when the peer returns. It covers brief absences, not week-long ones.

## 1. Placement on a five-node modelled ring
<!-- bite: 35d46dff-4cd7-4371-9089-db3290ed9219 -->

Keep [[databases/engines/cassandra/02-modelling-the-data|lesson 02]]'s walk and grow it. Five modelled nodes sit at tokens 0, 200, 400, 600 and 800 on the 1000 token teaching ring, replication factor 3. Ada's modelled token 120 finds owner node-a at 200, then node-b and node-c. Tunde at 430 finds node-c, node-d and node-e. Chioma at 770 finds node-d, node-e and node-a by wrapping. Each primary range is 200 tokens wide, one fifth of the ring, asserted in the worked examples. A real cluster gives each node many interleaved ranges; the averages this model teaches, share per node and replica walk, carry over unchanged.

## 2. Adding a node: tokens first, then streaming
<!-- bite: 1e733a14-0195-4fa6-b74c-84b4063adc9d -->

A joining node picks tokens in the gaps, announces itself through seed gossip, and streams. In the modelled ring a sixth node at token 500 takes the primary range behind it, tokens 400 to 500, previously owned by node-c at 600: a 100 token arc, one tenth of the ring, streamed from the surviving replicas before the range serves as primary. Replica sets across that arc shift by one seat, and the cluster is balanced by arcs, not by electing anyone. Removing a node is the mirror: run maintenance so its ranges are handed over, then decommission it cleanly; killing it and letting repair cover the absence is the emergency path, not the planned one.

## 3. Several datacentres: copies per datacentre
<!-- bite: 71678f85-249e-4710-af0d-9e753aa222ca -->

`NetworkTopologyStrategy` counts copies per datacentre, which is why [[databases/engines/cassandra/02-modelling-the-data|lesson 02]] wrote the keyspace that way. A modelled setting of 3 copies in `datacenter1` and 2 in `datacenter2` is 5 copies of every partition in total. `LOCAL_QUORUM` then asks for a majority inside the caller's datacentre: 2 local acks in the first datacentre, 2 of 2 in the second, counted in worked example 3. `SimpleStrategy`, which takes one factor for the whole cluster, exists for single-datacentre teaching setups and is not the production multi-datacentre answer; do not carry it into a two-datacentre design by habit. Snitch configuration, the setting that tells a node which datacentre and rack it belongs to, is named here as the piece a live deployment must get right before any of these counts mean anything, and queued for the live run.

## 4. Repair: the copies a returning node must earn back
<!-- bite: 9beb3e37-b50a-4c55-ac8e-2c10b2dcea2e -->

While a node is down, surviving replicas accept writes at lower consistency and keep hints for brief absences. Hints expire. Repair is the durable convergence: `nodetool repair` walks token ranges, exchanges hashes of the data per range, and streams cells where replicas disagree. The modelled count in worked example 4 is the lesson: repair a returning node means covering every range whose replica set includes it, because writes during its absence landed exactly on those ranges' other copies. Repair also governs tombstone safety from [[databases/engines/cassandra/06-how-it-stores-data|lesson 06]]: a tombstone may be dropped only after repair has had its chance to spread the delete, within the grace horizon. Schedule repair on a cadence your deletes and outages demand, and read its progress in `nodetool` output on the live run.

## Worked example 1: five-node replica sets at replication factor 3
<!-- bite: 495a8141-7237-47be-832c-02f50df368d5 -->

**Formula.** Replica set $=$ owner, the first token at or after the partition token, plus the next distinct nodes clockwise until $RF = 3$ members are collected.

**Knowns:** modelled node tokens 0 node-e, 200 node-a, 400 node-b, 600 node-c, 800 node-d. Modelled partition tokens: ada 120, tunde 430, chioma 770.

**Want:** each replica set $= ?$

## Worked example 1 continued: five-node replica sets at replication factor 3
<!-- bite: d4a6575a-d5d3-4b81-9251-c88dfad1499c -->

**Put in the values:** ada 120 walks node-a at 200, node-b at 400, node-c at 600: replicas {node-a, node-b, node-c}. Tunde 430 walks node-c at 600, node-d at 800, node-e at 0 by wrapping. Chioma 770 walks node-d at 800, node-e at 0, node-a at 200. Each set holds $\mathbf{3}$ distinct nodes, and every node appears in at least one modelled set, asserted by the script.

![Modelled replica sets place three sampled partitions across five ring nodes with replication factor three.](images/cass-07-placement5.svg)

## Worked example 2: range widths and a joining node's share
<!-- bite: 7a8053fb-ce90-441f-9790-cb701c39504e -->

**Formula.** Primary range width $=$ token minus the previous token on the ring. A joining node's streamed share $=$ the width of the arc behind its new token.

**Knowns:** five modelled tokens spaced 200 apart on a 1000 token ring. A sixth node joins at token 500, inside the arc previously owned by node-c at 600, whose arc ran from 400.

**Want:** existing range widths, and the joining share $= ?$

## Worked example 2 continued: range widths and a joining node's share
<!-- bite: a6264b32-a0ac-4752-8c31-aa18b967793e -->

**Put in the values:** five ranges of $\mathbf{200}$ tokens each fill the ring: $5 \times 200 = 1000$. The joining node at 500 takes the arc from 400 to 500, width $500 - 400 = \mathbf{100}$ tokens, one tenth of the ring, streamed once from the replicas already holding that arc's partitions. Existing nodes keep balanced fifths in the model; a real vnode ring balances by many small arcs averaging to the same idea.

![Five modelled primary ranges each span 200 of 1000 ring tokens before a sixth node joins.](images/cass-07-range-widths.svg)

## Worked example 3: copies across two datacentres
<!-- bite: 00980a2a-17d2-461c-99fd-1cf4ed3be288 -->

**Formula.** Total copies $=$ sum of per-datacentre replication factors under `NetworkTopologyStrategy`. Local quorum in a datacentre $= \lfloor RF_{dc}/2 \rfloor + 1$ using that datacentre's factor.

**Knowns:** modelled setting `datacenter1` 3, `datacenter2` 2.

**Want:** total copies, and local quorum acks per datacentre $= ?$

## Worked example 3 continued: copies across two datacentres
<!-- bite: 4bbcbadf-bd6c-4173-9bbb-ca1d21c96438 -->

**Put in the values:** total copies $3 + 2 = \mathbf{5}$. Local quorum in `datacenter1` is $\lfloor 3/2 \rfloor + 1 = \mathbf{2}$; in `datacenter2` it is $\lfloor 2/2 \rfloor + 1 = \mathbf{2}$ of its 2. So a `LOCAL_QUORUM` write in the second datacentre needs every local copy, a fact the factor 2 hides until a node goes down, when [[databases/engines/cassandra/05-transactions-and-concurrency|lesson 05]]'s tolerance subtraction, $2 - 2 = 0$, blocks it. Modelled and asserted; real datacentre names, racks and snitch settings are live-run material.

![A modelled NetworkTopologyStrategy setting places five copies split three and two across two datacentres.](images/cass-07-multi-dc.svg)

## Worked example 4: ranges a returning node must repair
<!-- bite: b10a0994-7195-47c8-8a6b-69819c88c224 -->

**Formula.** Repair ranges for a returning node $=$ primary ranges whose replica set includes that node, because writes accepted during its absence landed on the other members of exactly those sets.

**Knowns:** the five-node modelled ring from worked example 1, replication factor 3. Node-c is down during a lunch rush, then returns.

**Want:** the ranges needing repair, counted $= ?$

## Worked example 4 continued: ranges a returning node must repair
<!-- bite: 9c02643b-fb72-4fa6-bcb9-8e3e68b81c8b -->

**Put in the values:** walking each range's replica set, node-c appears in the sets ending at tokens $\mathbf{200}$, $\mathbf{400}$ and $\mathbf{600}$: the ranges owned by node-a, node-b and node-c itself. That is $\mathbf{3}$ of the 5 modelled primary ranges. Repair must cover those 3 ranges on the returning node before its copies are trusted fully; hinted handoff may have covered the first minutes, and everything after hint expiry is repair's job. The script asserts the three-token list, and the diagram marks the two ranges, ending at 0 and 800, whose replica sets never included node-c.

![Modelled repair ranges for a returning node-c cover three of five primary ranges on the ring.](images/cass-07-repair-ranges.svg)

## Common pitfalls
<!-- bite: cf03872a-ea31-4b4d-910c-5eace1e1524e -->

1. **Calling a replica a backup.** Replicas apply your mistakes faithfully and repair spreads them. Backups are [[databases/engines/cassandra/08-backups-and-recovery|lesson 08]], taken off the ring on purpose.
2. **Using `SimpleStrategy` across datacentres.** One cluster-wide factor cannot express per-datacentre copies. Multi-datacentre designs name the topology strategy, section 3.
3. **Skipping repair after an outage.** Hinted handoff expires. Unrepaired ranges disagree silently until a read happens to reconcile them, worked example 4.
4. **Adding nodes and expecting instant balance.** Streaming takes time and network. A node serves its ranges only as they arrive; watch streaming progress instead of assuming it.
5. **Mismatched datacentre and rack settings.** If the snitch labels nodes wrongly, replica sets place copies in the wrong buildings while looking correct in counts. Verify labels on the live run.
6. **Killing nodes as a scaling plan.** Decommission hands ranges over cleanly. Emergency kills are what repair exists to recover from, not a growth strategy.

## Limits: where replication bends
<!-- bite: fb486fe4-93b9-4bcc-b097-6338c45f9c3d -->

- **Replica sets overlap heavily at small factors.** RF 3 on five modelled nodes puts every sampled partition on a majority of seats; placement surprises hide in which ranges share pairs.
- **Local quorum in a small datacentre is brittle.** RF 2 needs both copies at `LOCAL_QUORUM`, tolerance zero, worked example 3.
- **Repair is work with a window.** Ranges repaired today can diverge tomorrow; cadence is an operating decision [[databases/engines/cassandra/09-operating-it|lesson 09]] instruments.
- **One-range models simplify vnodes.** Real nodes hold many interleaved ranges. Shares average out the same way, and the live run records the real shape.

## Check your understanding
<!-- bite: 271fbc7a-8025-4e0f-9d73-19c365112725 -->

Try each one before you open the answer.

1. <!-- q: mcq id="85a2bcf2" -->
   On the modelled five-node ring, chioma's token 770 has replica set:

   - [ ] node-c, node-d, node-e
   - [x] node-d, node-e, node-a
   - [ ] node-a, node-b, node-c
   - [ ] node-e only, by wrapping

   <details><summary>Answer</summary>

   Owner node-d at 800, then node-e at 0 and node-a at 200, worked example 1.
   </details>

2. <!-- q: exact id="3e4a8017" answer="200" -->
   On the modelled 1000-token ring with five nodes, how wide is each primary range in tokens?

   <details><summary>Answer</summary>

   200 tokens: five ranges of 200 fill 1000, worked example 2.
   </details>

3. <!-- q: open id="eddd8510" -->
   A node joins at token 500 in the model. What does it stream, and from whom?

   <details><summary>Answer</summary>

   Model answer: the 100-token arc from 400 to 500 that node-c previously owned as primary, streamed from the surviving replicas holding those partitions, worked example 2.
   </details>

4. <!-- q: exact id="2b953ed7" answer="5" -->
   A keyspace sets datacenter1 to 3 copies and datacenter2 to 2. How many copies of each partition exist in total?

   <details><summary>Answer</summary>

   5 copies: $3 + 2 = 5$, worked example 3.
   </details>

5. <!-- q: open id="2482b4ec" -->
   Node-c returns after a lunch rush outage. Which ranges must repair cover, and why those?

   <details><summary>Answer</summary>

   Model answer: the 3 ranges whose replica sets include node-c, ending at tokens 200, 400 and 600 modelled, because writes during the absence landed on the other members of exactly those sets, worked example 4.
   </details>

## Check your understanding: worked problems
<!-- bite: 710a1f40-9f29-4ad8-8729-cbac31bce26d -->

Fresh arcs, same walk.

1. <!-- q: exact id="141eacaf" answer="150" -->
   A node joins at token 350 on the same modelled ring, in the arc previously owned by the node at 400. How many tokens does it stream as primary?

   <details><summary>Answer</summary>

   150 tokens: its share is its token minus the previous modelled token, $350 - 200 = 150$, worked example 2's subtraction with a fresh join point.
   </details>

2. <!-- q: open id="8854de9f" -->
   On the modelled ring, a partition token is 610 with replication factor 3. Name its replica set by the clockwise walk.

   <details><summary>Answer</summary>

   Model answer: owner node-d at 800, then node-e at 0, then node-a at 200, the same walk as chioma at 770 in worked example 1.
   </details>

3. <!-- q: exact id="d5c9770f" answer="2" -->
   In datacenter2 with factor 2, how many local acknowledgements does `LOCAL_QUORUM` require?

   <details><summary>Answer</summary>

   2: $\lfloor 2/2 \rfloor + 1 = 2$, all of its copies, worked example 3.
   </details>

4. <!-- q: open id="82340b90" -->
   A returning node sat in replica sets of 3 of 5 modelled ranges. State the repair obligation and the role of hints in one sentence each.

   <details><summary>Answer</summary>

   Model answer: repair covers those 3 ranges by exchanging per-range hashes and streaming disagreements. Hints only covered the brief absence at its start; everything after hint expiry is repair's data, worked example 4.
   </details>

## Practice: walk the ring, then break a node
<!-- bite: cba2d37e-fcd9-4e82-b0d8-583923801051 -->

1. On paper, place ada, tunde and chioma on the five-node modelled ring. Predict the three replica sets from worked example 1 before checking.
2. Add the sixth modelled node at 500 on paper. Name the 100-token arc it streams and which replica sets shift.
3. On a live three-node ring if you have one, record `nodetool status` ring shares and one partition's replicas from `nodetool ring`, labelling modelled numbers as modelled.
4. Stop one node, write through the rush at quorum, restart it, and run repair. Record which token ranges `nodetool repair` reports.

**Done when** your sheet shows the three replica sets, a joining share counted in tokens, total copies 5 split 3 and 2, and repair ranges naming the returned node's sets.

## Before moving on
<!-- bite: a8b2318b-8bf6-4f7d-bdbf-f75532a0c847 -->

You are ready for the next note when you can, without looking:

- walk a partition token to its replica set;
- count a joining node's streamed arc;
- name the ranges repair owes a returning node.

**Recap:** replication places copies clockwise from each token owner, counted here as sets of 3 across a five-node modelled ring with 200-token ranges; a joining node streams the arc behind its token, 100 tokens in the model; datacentre factors 3 and 2 make 5 copies with local quorums of 2; and a returning node repairs the 3 ranges whose sets include it.

**Previous:** [[databases/engines/cassandra/05-transactions-and-concurrency|05 — Transactions and Concurrency]].

**Next:** [[databases/engines/cassandra/08-backups-and-recovery|08 — Backups and Recovery]]. Replicas copy your mistakes too, so this lesson builds the way back: snapshots, incremental copies and a replaced node.

## Related
<!-- bite: 8d035f33-d165-44bd-bdef-1913136c1cd0 -->

- Theory counterpart: [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]].
- Consistency counts used here: [[databases/engines/cassandra/05-transactions-and-concurrency|05 — Transactions and Concurrency]].
- Subject home: [[databases/engines/cassandra/index|Cassandra]].

## About this lesson
<!-- bite: 0c045438-48d0-4cac-a420-3381731c79e4 -->

**Level:** Intermediate. Part of the Cassandra subject. Covers token-range placement under `NetworkTopologyStrategy` modelled on five and six nodes, per-datacentre copy counts and `LOCAL_QUORUM` acks, streaming for a joining node, gossip, hinted handoff and repair ranges counted at 3 of 5 for the returning modelled node. Folded in part from the former NoSQL reference sections 5.1 and 5.6, credited here; its linear-scalability slogan is not carried, because placement, hotspots and repair bound real scaling, as the limits state. **Written, not run:** the five-node ring, datacentre settings, snitch labels and `nodetool repair` shapes are Python models asserted in the diagram script, queued for a live multi-node run.
