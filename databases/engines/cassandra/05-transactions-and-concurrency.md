---
id: 465efba9-aeae-4c27-a18d-062f56270fed
---

# Transactions and Concurrency

**A transaction in Cassandra is a tunable bargain struck per statement: the consistency level, written CL, names how many replicas of a partition must acknowledge a read or a write before it succeeds, chosen from `ONE` up to `ALL` against the replication factor, written RF, the keyspace set in [[databases/engines/cassandra/02-modelling-the-data|lesson 02]].**

## Before you start
<!-- bite: 464ea525-7401-4894-a25d-d67939a92322 -->

You need:

- the seeded tables from [[databases/engines/cassandra/04-indexes|04 — Indexes]], with Suya platter reset to 12 portions for the race in section 3;
- the theory counterparts [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]] for what atomicity bought in a single-server world, and [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]] for quorums and lag. This lesson is Cassandra's replacement bargain: tunable consistency per statement, and lightweight transactions for the one-row races that remain.

**After this lesson you will be able to:**
1. compute the quorum for any replication factor and test the strong-pair rule $W + R > RF$;
2. predict, with nodes down, whether `ONE`, `QUORUM` and `ALL` succeed on a modelled partition;
3. run a lightweight transaction that takes the last portions exactly once, reading its applied flag;
4. state what a batch does and does not make atomic across partitions, correcting the most repeated wrong claim about this engine.

**How to study it:** do the quorum arithmetic on paper before opening each answer. Every partition here is modelled; the live run with a three-node ring is queued and labelled as such.

## What transactions and concurrency in Cassandra are
<!-- bite: bbabe799-0eed-49a9-bcbb-9bbec0abdeae -->

Every node is equal and every write races, so how many copies must agree before Mama trusts an answer, and how do you take the last portions safely? Concurrency control is therefore not a snapshot or a lock manager in the relational sense. Writes land on every replica that answers in time, reads reconcile disagreeing copies by timestamp, and the rare single-row race that genuinely needs compare-and-set is handled by a lightweight transaction, written LWT, which runs a short Paxos round to apply a conditional write to one partition row. Relational-style multi-row transaction isolation is not offered: a logged batch can use the batch log to apply all-or-none eventually across partitions at a performance cost, but isolation is guaranteed only inside one partition, so readers may still see the copies of a dual write at different stages.

## Think of it like this
<!-- bite: 2642e3ff-70a5-48c2-9dae-5e5d2ba9fbb4 -->

Think of each order slip copied to three branch kitchens. `ONE` trusts the first kitchen that answers the phone. `QUORUM` waits until a majority of kitchens confirm, so any later majority must overlap the first. `ALL` waits for every kitchen, and one kitchen closed for the night blocks the whole order. The lightweight transaction is Mama phoning one kitchen and saying: only change the portions count if it still says twelve.

**Where the picture stops working.** Branch kitchens disagree in real time and reconcile later; Cassandra replicas carry timestamps and the newest write wins cell by cell at read time, which paper copies never do. And the phone call to one kitchen is secretly a consensus round among all three, which is why the lightweight transaction is reserved for rare races and would strangle a hot row if used for every order.

## Where we stopped
<!-- bite: 2849f191-2c73-4d48-8591-fa402d600b2f -->

[[databases/engines/cassandra/04-indexes|Lesson 04]] ended with access paths settled: primary keys indexing by construction, secondary indexes earning their keep only on well-spread equality values. This lesson turns to the copies those paths read from: how many must agree, what happens with nodes down, and the one conditional write that keeps the last portions honest.

## Terms used in this lesson
<!-- bite: 640444f3-f3c8-4cfe-aa26-c6c163971cba -->

1. **Replication factor**: This stands for RF. It is the number of copies of each partition the keyspace asks for, set per datacentre by the replication strategy in [[databases/engines/cassandra/02-modelling-the-data|lesson 02]].
2. **Consistency level**: This stands for CL. It is how many replicas must respond for a read or write to succeed, chosen per statement from `ONE` to `ALL`.
3. **Quorum**: This is a strict majority of replicas: $\lfloor RF/2 \rfloor + 1$ responses, the smallest set guaranteed to overlap any other majority.
4. **Lightweight transaction**: This stands for LWT. It is a conditional write on one partition row, applied only if its condition still holds, coordinated by a Paxos round and answered with an applied flag.
5. **Batch**: This is a grouping of statements sent together. A logged batch writes a batch log entry so its statements eventually all land or none do; isolation is guaranteed only inside one partition, and an unlogged batch offers no atomicity promise.
6. **Timestamp reconciliation**: This is the rule that when replicas disagree on a cell, the value with the newest write timestamp wins at read time.

## 1. Tunable consistency: counting acks against copies
<!-- bite: 1e459ba5-dbc5-4ae8-aa77-33fce2fd4143 -->

```cql
SELECT * FROM customer_events WHERE customer_id = 'ada' USING CONSISTENCY QUORUM;
INSERT INTO menu_by_vendor (vendor_id, dish_id, portions_left)
VALUES ('tunde_kitchen', 'suya-platter', 9) USING CONSISTENCY QUORUM;
```

The arithmetic every later statement leans on: quorum $= \lfloor RF/2 \rfloor + 1$. RF 3 needs 2 acks, RF 5 needs 3, RF 1 needs its single copy. A read level and a write level pair is strong when $W + R > RF$: write at `QUORUM` and read at `QUORUM` on RF 3 gives $2 + 2 > 3$, so any read quorum overlaps the write quorum and must meet a replica that saw the write. `ONE` with `ONE` gives $1 + 1$, never greater than 3: fast, available, and free to read stale. `LOCAL_QUORUM` applies the same majority inside one datacentre, which [[databases/engines/cassandra/07-replication-and-scaling|lesson 07]] prices across two datacentres. Hinted handoff and background read repair, named here and taught in [[databases/engines/cassandra/07-replication-and-scaling|lesson 07]], are what eventually carry missed writes to recovering replicas; they are not a substitute for choosing a level honestly.

## 2. Availability is the other side of the same count
<!-- bite: 414bd275-ce74-443a-9438-acbe7699f8db -->

On an RF 3 partition with nodes failing, the levels separate cleanly. With 3 replicas up, every level succeeds. With 2 up, `ALL` fails because it needs 3 acknowledgements, while `QUORUM` and `ONE` succeed. With 1 up, only `ONE` succeeds. The tolerance is the subtraction: RF minus quorum is the failures `QUORUM` survives, $3 - 2 = 1$ modelled node down; `ONE` survives $3 - 1 = 2$. You are never buying consistency for free; you are choosing which failures may block the lunch rush, and the counts above are the price list.

## 3. Lightweight transactions: the last portions, exactly once
<!-- bite: 8b342a90-9a61-4e5f-9103-be520760fc85 -->

Two Mama Put tills read Suya at 12 portions and both try to take 3 for customers at the counter:

```cql
UPDATE menu_by_vendor SET portions_left = 9
WHERE vendor_id = 'tunde_kitchen' AND dish_id = 'suya-platter'
IF portions_left = 12;
```

The answer carries an applied column. The first caller to complete the Paxos round gets applied true and the count becomes 9. The second gets applied false, because the condition no longer holds, and must re-read and decide again. Modelled outcome: exactly one successful take, 3 portions sold, final count 9, never negative and never double-booked. The cost is the round itself: a lightweight transaction is orders of magnitude dearer than a plain write, so it belongs on rare single-row races like a last-portions claim, never on the order path generally. The everyday take uses the partition-local pattern [[databases/engines/cassandra/03-querying|lesson 03]]'s upsert gives you, with the application re-reading on contention, and reserves the Paxos round for the race that must not lose.

Batches deserve the correction plainly. A logged batch first writes its statements to the batch log, so its writes eventually all land or none do, even across partitions; that atomicity is bought with a log write and replay cost, and isolation is guaranteed only inside a single partition. Readers can therefore still observe one table's copy of a dual write before the other, and an unlogged batch makes no all-or-none promise at all. Writers therefore use idempotent upserts, safe to retry whole, and treat multi-table batches as an expensive, non-isolating grouping rather than a relational transaction. Any reference presenting a cross-table batch as an ordinary same-partition batch, with no isolation or cost caveat, is skipping the part that matters.

## Worked example 1: quorum counts and the strong pair
<!-- bite: 3fdd02d0-20e5-4819-97c9-c4c3cb00f335 -->

**Formula.** Quorum $= \lfloor RF/2 \rfloor + 1$. A read-write pair is strong when $W + R > RF$.

**Knowns:** replication factors 1, 3 and 5. Candidate pairs on RF 3: write 2 with read 2, and write 1 with read 1.

**Want:** each quorum, and both pair verdicts $= ?$

## Worked example 1 continued: quorum counts and the strong pair
<!-- bite: 2e433db6-706a-49b9-af07-0d2f6a0b5d1f -->

**Put in the values:**

- RF 1: $\lfloor 1/2 \rfloor + 1 = \mathbf{1}$.
- RF 3: $\lfloor 3/2 \rfloor + 1 = \mathbf{2}$. Pair $2 + 2 = 4 > 3$: $\mathbf{strong}$.
- RF 5: $\lfloor 5/2 \rfloor + 1 = \mathbf{3}$. Pair $3 + 3 = 6 > 5$: strong.
- RF 3 pair $1 + 1 = 2$, not greater than 3: $\mathbf{not\ strong}$, reads may miss the write.

The modelled script asserts all four counts. The overlap argument is the whole proof: two majorities of a 3-set always share a member, so a quorum read cannot miss a quorum write everywhere.

![Modelled quorum counts for replication factors 1, 3 and 5 with the strong read-write pair test.](images/cass-05-quorum-table.svg)

## Worked example 2: how many replicas may be down?
<!-- bite: 10502f22-4e28-41c9-b63d-9d7758c8e92e -->

**Formula.** Tolerated failures $= RF - \text{acks required}$. Required acks are RF for `ALL`, quorum for `QUORUM`, and 1 for `ONE`.

**Knowns:** $RF = 3$. Quorum is 2 from worked example 1.

**Want:** tolerated failures at each level $= ?$

## Worked example 2 continued: how many replicas may be down?
<!-- bite: 46e4bd25-1784-4b66-bba0-2c6944128542 -->

**Put in the values:**

- `ALL`: $3 - 3 = \mathbf{0}$ failures tolerated.
- `QUORUM`: $3 - 2 = \mathbf{1}$ failure tolerated.
- `ONE`: $3 - 1 = \mathbf{2}$ failures tolerated.

That subtraction is the availability price list of section 2, counted on one partition's three modelled replicas. A cluster-wide outage is worse, because different partitions lose different replicas, which is why [[databases/engines/cassandra/07-replication-and-scaling|lesson 07]] models placement before repair.

![Modelled failures tolerated on replication factor 3: the all level tolerates none, quorum one, and the single-copy level two.](images/cass-05-tolerance.svg)

## Worked example 3: nodes down, levels answering
<!-- bite: 4089a391-8f73-4b68-8267-25e5cd724290 -->

**Formula.** A level succeeds when acknowledgements available $\geq$ acks required, with acks available $= \min(\text{nodes up}, RF)$ for this partition.

**Knowns:** one RF 3 partition. Cases: 3 nodes up, 2 up, 1 up.

**Want:** the succeeding levels in each case $= ?$

## Worked example 3 continued: nodes down, levels answering
<!-- bite: 286675a7-28e3-4e23-b5c3-613658c4b838 -->

**Put in the values:**

- 3 up: acks 3, so `ALL`, `QUORUM` and `ONE` all succeed.
- 2 up: acks 2, so `ALL` fails needing 3, while `QUORUM` needing 2 and `ONE` needing 1 succeed.
- 1 up: acks 1, so only `ONE` succeeds.

Modelled verdicts match the tolerance counts of worked example 2 exactly, because they are the same subtraction read from the other side. Choose the level per statement with this table open: payment confirmation reads at a level whose pair is strong, menu browsing at `ONE` where a stale portion count is healed by the next write.

![Modelled acknowledgements as nodes fail: quorum survives two nodes up and only the single-copy level survives one node up.](images/cass-05-up-nodes.svg)

## Worked example 4: the last-portions lightweight transaction
<!-- bite: 9517a26a-2264-4e06-8a7f-2a105ac6f19c -->

**Formula.** The conditional write applies when the stored value still equals the read value: applied $=$ (portions $= 12$) at commit time. Final portions $=$ read value minus the winning take.

**Knowns:** Suya portions read as 12 by two tills. Each plans to set 9 if the count is still 12, taking 3.

**Want:** both applied flags, the final count, and portions taken in all $= ?$

## Worked example 4 continued: the last-portions lightweight transaction
<!-- bite: ebb6b125-80e2-4ea4-b972-f1163ff05f9c -->

**Put in the values:**

- First conditional write: portions still 12, so applied $\mathbf{true}$, count becomes $\mathbf{9}$.
- Second conditional write: portions now 9, condition false, applied $\mathbf{false}$, count unchanged.
- Portions taken in all: $12 - 9 = \mathbf{3}$, exactly one take.

The modelled race matches the diagram script's assertions, and the applied flag is the whole protocol from the caller's side: true means your take landed, false means re-read and compete again. No counter ever went negative, and no lock was held between the read and the write.

![A modelled lightweight transaction races two tills for twelve Suya portions and exactly one conditional write applies.](images/cass-05-lwt-cas.svg)

## Common pitfalls
<!-- bite: 57f1f904-7214-4d23-99d5-80d5dd27889b -->

1. **Reading and writing at `ONE` and calling the result consistent.** The pair $1 + 1$ never exceeds RF 3, worked example 1. Stale reads are the expected outcome, not bad luck.
2. **Using `ALL` for everything.** Zero failures tolerated means one sick replica blocks writes, worked example 2. Reserve `ALL` for the rare statement that truly needs every copy.
3. **Believing a cross-partition batch is a relational transaction.** A logged batch pays for eventual all-or-none through the batch log, but isolation holds only inside one partition. Retry idempotent upserts whole and let copies converge, section 3.
4. **Putting lightweight transactions on the hot order path.** The Paxos round per write strangles throughput. Reserve it for single-row races like last portions.
5. **Ignoring the applied flag.** A lightweight transaction that returns applied false changed nothing. Code that does not branch on it has silently dropped the write.
6. **Choosing one level for the whole application.** Consistency is per statement. Price the payment read and the menu browse separately, worked example 3.

## Limits: where the bargain bends
<!-- bite: 5614c259-d50a-4e3e-86cc-c1aebc4506a1 -->

- **Strong pairs cost availability.** $W + R > RF$ reads and writes block when quorums cannot form, by arithmetic, not by misconfiguration.
- **Lightweight transactions serialise one row.** The Paxos round makes the conditional row a hotspot under contention; retries are part of the design.
- **Eventual copies can be read mid-divergence.** Timestamp reconciliation picks a winner at read time, which means two readers at `ONE` may honestly see different values for a while.
- **No multi-row snapshot.** There is no read timestamp spanning tables. Reports assembling several tables read each at its own moment, as [[databases/engines/cassandra/10-from-a-backend|lesson 10]] states plainly.

## Check your understanding
<!-- bite: bde76fa8-efbf-4008-814e-d7d3ebcfa29b -->

Try each one before you open the answer.

1. <!-- q: mcq id="7f4ed5a2" -->
   On RF 3, which pair is strong?

   - [ ] Write `ONE`, read `ONE`
   - [ ] Write `ONE`, read `QUORUM`
   - [x] Write `QUORUM`, read `QUORUM`
   - [ ] Any pair, because timestamps reconcile everything

   <details><summary>Answer</summary>

   $2 + 2 > 3$ overlaps, worked example 1. The middle pair sums to 3, which is not greater than 3, so it can still miss.
   </details>

2. <!-- q: exact id="bc041d7a" answer="2" -->
   What is the quorum for replication factor 3?

   <details><summary>Answer</summary>

   2 acknowledgements: $\lfloor 3/2 \rfloor + 1 = 2$, worked example 1.
   </details>

3. <!-- q: open id="40f9fc27" -->
   A batch writes a new order to the customer table and to the kitchen board table, then the writer crashes halfway. What may be true when Mama reads?

   <details><summary>Answer</summary>

   Model answer: a reader may transiently see one copy without the other, because isolation holds only inside one partition even when a logged batch eventually lands all-or-none. Idempotent retry writes both again safely, and repair converges replicas, section 3.
   </details>

4. <!-- q: exact id="4cebb426" answer="2" -->
   At `ALL` on RF 3 with one replica down, how many acknowledgements toward success can the write collect?

   <details><summary>Answer</summary>

   2 collected, short of the 3 required, so the write fails: tolerated failures at `ALL` are 0, worked example 2.
   </details>

5. <!-- q: open id="44df160e" -->
   Two tills run the portions lightweight transaction. The second returns applied false. What must its code do, and what must it never do?

   <details><summary>Answer</summary>

   Model answer: re-read the row and decide again from the fresh count, 9 modelled portions. It must never treat the statement as landed or blindly retry the same condition, worked example 4.
   </details>

## Check your understanding: worked problems
<!-- bite: 0db3d74f-ca9a-40ce-8464-8809c6f76eaf -->

Fresh factors and failures, same arithmetic.

1. <!-- q: exact id="deb84ed5" answer="3" -->
   What quorum does replication factor 5 require?

   <details><summary>Answer</summary>

   3: $\lfloor 5/2 \rfloor + 1 = 3$, worked example 1.
   </details>

2. <!-- q: exact id="ed28dbdb" answer="1" -->
   An RF 3 partition has 2 replicas up. At `QUORUM`, how many failures is it tolerating in this case?

   <details><summary>Answer</summary>

   1 failure, of the 1 `QUORUM` tolerates ($3 - 2 = 1$), worked examples 2 and 3.
   </details>

3. <!-- q: open id="05daef50" -->
   State the strong-pair test and apply it to write `ONE`, read `ALL` on RF 3.

   <details><summary>Answer</summary>

   Model answer: strong when $W + R > RF$. Here $1 + 3 = 4 > 3$, so the pair is strong, at the availability cost of needing all 3 replicas for reads.
   </details>

4. <!-- q: exact id="bbd16d11" answer="17" -->
   Portions start at 20 for Jollof. One lightweight transaction conditionally sets them to 17 if still 20 and applies. A rival then tries the same condition. What count does the rival's re-read see?

   <details><summary>Answer</summary>

   17. The first take of 3 landed, so the rival's condition at 20 is false and its applied flag is false, worked example 4's shape.
   </details>

## Practice: price every statement
<!-- bite: eb8b9057-36ea-4664-b4a3-c21b9466c45e -->

1. On paper, list Mama Put's five most sensitive statements. For each, choose a level and write its $W + R > RF$ verdict at RF 3.
2. With a three-node ring if you have one, run writes at `ALL`, `QUORUM` and `ONE` while stopping one node. Record which succeed, predicting the worked example 3 table first.
3. Run the portions race from section 3 with two sessions. Record applied true, applied false, final 9.
4. Write one cross-table order as a logged batch and as an unlogged batch, kill the writer midway if your harness allows it, and record which copies a reader sees at each moment. Then retry idempotently and confirm both land.

**Done when** your sheet shows quorum 2 for RF 3, tolerances 0, 1 and 2, the applied true then false pair ending at 9 portions, and one batch drill recording transient copy visibility.

## Before moving on
<!-- bite: 6917cf0d-74a9-42fb-b9e8-642a109c83f4 -->

You are ready for the next note when you can, without looking:

- compute a quorum and test $W + R > RF$ for any factor;
- predict level success with nodes down from one subtraction;
- branch on an applied flag and state a batch's isolation limit.

**Recap:** consistency is a per-statement count against copies: RF 3 quorum is 2, strong pairs sum past the factor, `ALL` tolerates no failures while `ONE` tolerates two, and the last-portions race ends with one applied true, one false, and 3 portions taken from 12. Batches group writes with logged all-or-none at a cost, and isolation inside one partition only.

**Previous:** [[databases/engines/cassandra/04-indexes|04 — Indexes]].

**Next:** [[databases/engines/cassandra/06-how-it-stores-data|06 — How It Stores Data]]. Underneath the copies: commit log, memtable, SSTables and the compaction that keeps them honest.

## Related
<!-- bite: 6f01b7ac-d9bb-40d8-b1db-254e38fbb25f -->

- Theory counterparts: [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]] and [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]].
- Replication mechanics: [[databases/engines/cassandra/07-replication-and-scaling|07 — Replication and Scaling]] in this subject.
- Subject home: [[databases/engines/cassandra/index|Cassandra]].

## About this lesson
<!-- bite: 9d12a49e-25c1-44f5-8d5a-c8c357df8cda -->

**Level:** Intermediate. Part of the Cassandra subject. Covers tunable consistency with quorum arithmetic and the strong-pair test, failure tolerance per level, lightweight transactions modelled as a portions race ending 12 to 9 with one applied true, and the correction that logged batches give eventual all-or-none across partitions at a cost, with isolation only inside one partition. Folded from the consistency material in the former NoSQL reference sections 5.1 and 5.6, credited here; its cross-table batch example is explicitly not carried as written, because it presents the batch as an ordinary same-partition grouping with no isolation or cost caveat, section 3 states the documented shape instead. **Written, not run:** a three-node live ring demonstrating `ONE`, `QUORUM` and `ALL` under failure is queued in the subject live-run list, and every count here is a Python model asserted in the diagram script.
