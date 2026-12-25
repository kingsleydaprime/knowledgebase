---
id: e0b5fe12-e143-4119-9de1-5abaf0d71106
---

# Replication and Scaling

**Scaling in DynamoDB is the service spreading hashed partitions across its fleet, smoothing hot partitions adaptively, publishing item changes to streams, and, as a separate service feature, replicating whole tables across regions as Global Tables.**

## Before you start
<!-- bite: 1b3f1683-7792-4b87-b821-4e929f009c23 -->

You need:

- partitions, adaptive capacity and pages from [[databases/engines/dynamodb/10-how-it-stores-data-1|10 — How It Stores Data 1: Capacity Units and Partitions]];
- the theory counterpart: [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]] for replicas, lag and scale-out in the large. This lesson teaches DynamoDB's service-side scaling, streams as its change feed and Global Tables as its multi-region shape, and links back instead of repeating replication theory. Everything beyond the modelled partition spread is labelled service-only where Local cannot show it.

**After this lesson you will be able to:**

1. model how hashed partition keys spread the seed's items, and say why the service's own hash stays undisclosed;
2. explain adaptive capacity on a hot customer partition in abstract units, without quoting moving constants as guarantees;
3. trace a write through a stream record to a consumer checkpoint, as a labelled model;
4. state precisely what Global Tables add across regions, and that DynamoDB Local does not have them, so no local run can prove the behaviour.

**How to study it:** keep the word modelled in front of every number here. This is the subject's most service-heavy lesson and its least runnable one, by design and by the honesty rules of [[databases/engines/dynamodb/01-installing-dynamodb-local-and-connecting|lesson 01]].

## What replication and scaling in DynamoDB are
<!-- bite: e8e9ed47-6b26-4542-8d1b-6306dde21cd1 -->

One table on one laptop taught the shapes, so how does the service spread Mama Put across partitions and regions, publish every change, and where does Local simply stop? There is no replica you promote, no shard map you administer and no cluster membership to re-form: partition placement is the service's, streams are an ordered change feed per shard with iterator-based consumption, and Global Tables maintain multi-region copies whose reads trail writes inside a lag window. Each behaviour has a Local boundary stated in this lesson: streams in Local behave differently or are absent depending on version and configuration, and Global Tables are absent from Local altogether. The production target is the service shape; the modelling here is Python over the canonical seed, asserted in `scripts/diagrams/db_engines_dynamodb.py`.

## Think of it like this
<!-- bite: b81b5bdd-dd2b-47aa-a2d8-3904ceabc494 -->

Think of the cold store grown to a chain. Each cabinet, a partition, sits in some warehouse by hash label, and the chain's head office lends staff from quiet warehouses to a busy one at lunch, adaptive capacity in aprons. Streams are the chain's fax log: every slip change is faxed in order to whoever subscribed. Global Tables are the other branches keeping their own cabinets in step, each branch's copy a moment behind the head office's, never a committee voting on the truth.

**Where the picture stops working.** Real branches re-count stock and argue. The service's replication is timed by its own machinery, its lag windows move, and Local contains no chain at all, just the rehearsal counter from [[databases/engines/dynamodb/01-installing-dynamodb-local-and-connecting|lesson 01]]. Every lag figure in this lesson is a labelled model trace, not a measurement, and the honest sentence is the one that says so every time.

## Where we stopped
<!-- bite: bf1af8f6-fd7b-44ea-aa39-ec13a14da9f5 -->

[[databases/engines/dynamodb/10-how-it-stores-data-1|Lesson 10]] priced items inside partitions and named adaptive smoothing without banking its constants. This lesson follows those partitions outward: spread across a modelled fleet, a hot partition borrowing modelled slack, writes fanning out to a modelled stream, and copies landing in modelled regions.

## Terms used in this lesson
<!-- bite: 168ffd5d-4e05-4fac-bccf-dba727d0ac61 -->

1. **Partition spread**: This is the distribution of items across partitions by hashing partition keys. Distinct keys spread; one shared key concentrates by design.
2. **Adaptive capacity**: This is the service behaviour lending a hot partition spare throughput over time. [[databases/engines/dynamodb/10-how-it-stores-data-1|Lesson 10]] named it; this lesson models it in abstract units only.
3. **Stream**: This is the per-table change feed of item writes, put, update and delete records consumers read through shard iterators. Local's stream behaviour differs or is absent, queued live.
4. **Shard iterator**: This is the resumable position token a stream consumer carries through a shard, checkpointed after handling, advanced record by record.
5. **Global Table**: This is a multi-region replication feature of the AWS service, absent in DynamoDB Local. Replica regions trail the primary inside a lag window.
6. **Lag window**: This is the modelled interval during which a replica or index copy may answer with pre-write data. Windows in this lesson are model traces, not measured service constants.

## 1. Hashing spreads keys; shared keys concentrate
<!-- bite: 8b4c2c36-6fbf-4661-b47c-22caaf3429fb -->

The service hashes the partition key to choose the partition; the hash function is undisclosed, so the spread counts here come from a stated Python stand-in, md5 over the key modulo $4$ modelled partitions. Over the seed's $18$ distinct partition keys the model places $3$, $6$, $8$ and $9$ of the $26$ items across its four modelled partitions, worked example 1, and [[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]] counted the same model by distinct keys at $2$, $6$, $5$ and $5$ PKs. Neither set of numbers is an AWS observation. What the model proves is the transferable shape: ten customer and dish keys plus seven payment order keys cannot occupy one partition under any sane hash, while Ada's $4$ items necessarily share hers. Scaling out, in this engine, is the service adding partitions behind the same API, and scaling pain is concentrated keys, never table size as such.

## 2. Hot partitions and adaptive borrowing, modelled
<!-- bite: 67b5be23-fa92-45f8-bef0-1ebae1df8e28 -->

Give Chioma's partition a lunch-rush modelled demand of $300$ abstract read units per second against a modelled $100$ budget for its partition, excess $200$, and let the model lend the excess from quiet partitions over time, worked example 2. That sentence is the whole honest content available without a service account: adaptive capacity exists as documented behaviour, its windows and ceilings move service-side, and Local cannot demonstrate it. The design responses that do not depend on constants are taught as the durable craft: spread write-heavy keys by design where a pattern allows, such as time-bucketed order keys for a celebrity-scale customer, read strongly only where the question pays, and monitor concentration with [[databases/engines/dynamodb/14-operating-it-1|lesson 14]]'s contributor signals rather than hoping the lending arrives.

## 3. Streams: the change feed
<!-- bite: 023c8f93-6544-46b0-8b26-da0276dff65e -->

With streams enabled on the service shape, each write emits a record carrying the item's keys and, per the configured view, its new image, old image, or both, ordered within a shard. Consumers hold a shard iterator, read records in batches, handle them, and checkpoint by advancing the iterator, so a crashed consumer resumes and replays rather than losing the change, the at-least-once discipline [[databases/engines/dynamodb/16-from-a-backend-1|lesson 16]] builds its worker on. Loading the seed's $26$ items with streams on would emit $26$ modelled records in the Python model, worked example 3. In DynamoDB Local, streams behave differently or are absent, version-dependently: this subject models the service feed in Python, labels every stream claim verify-on-first-live-run, and teaches consumers against records, not against a local stream that may not exist on your build.

## 4. Global Tables: regions, service-only
<!-- bite: 409a3d1d-76f3-46a7-99b0-40c77f428cc2 -->

Global Tables replicate one table across AWS regions, each region holding a full copy, writes landing in any region and propagating to the others inside a lag window, with conflict handling by the service's documented rules for its version. Reads in a replica region may therefore answer stale inside the window, worked example 4's modelled trace, and a read-your-own-write across regions is a design problem to be routed, not a default to assume. The Local boundary is absolute for teaching purposes: Global Tables are absent in DynamoDB Local, there is no container flag in this subject's shapes that conjures them, and every multi-region claim here is labelled service-only and queued for a first live run with a real account, which these pages never call.

## Worked example 1: the modelled spread of 26 items
<!-- bite: 89fc1e91-897e-4354-89f0-6b29b4d8412f -->

**Formula.** Modelled partition $=$ md5 of partition key, first $8$ hex digits, modulo $4$. Items per partition $=$ count of seed items whose key maps there.

**Knowns:** $26$ seed items over $18$ distinct partition keys. The Python hash stand-in is stated in section 1; AWS's hash is undisclosed and not modelled as known.

**Want:** items in each of the $4$ modelled partitions $= ?$

## Worked example 1 continued: the modelled spread of 26 items
<!-- bite: aa5fcf0f-8056-43a8-99b3-a3ba9ff14ad1 -->

**Put in the values:**

$$\begin{aligned}
\text{partition 0} &= 3 &&\text{modelled items} \\
\text{partition 1} &= 6 &&\text{add the modelled counts} \\
\text{partition 2} &= 8 &&\text{running total 17} \\
\text{partition 3} &= 9 &&\text{running total 26} \\
\text{check} &: 3 + 6 + 8 + 9 = 26 &&\text{equals the seed item count}
\end{aligned}$$

The Python model spreads the seed as $\mathbf{3}$, $\mathbf{6}$, $\mathbf{8}$ and $\mathbf{9}$ items, summing to the full $\mathbf{26}$. Unevenness is expected and harmless at this scale; the lesson is that distinct keys spread under any hash while Ada's $4$ items stay glued to partition `CUSTOMER#1`'s modelled home, which is where [[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]]'s ceiling conversation begins.

![Modelled spread of 26 seed items across four partitions under a Python hash only.](images/dy-07-partition-spread.svg)

## Worked example 2: a hot partition borrowing modelled slack
<!-- bite: 00964804-a460-4fe4-ab04-9a576c9be7d3 -->

**Formula.** Modelled excess $=$ hot demand $-$ modelled budget, in abstract units per second. These units are the lesson's model currency, not RCU constants.

**Knowns:** modelled hot demand $300$ abstract units per second on Chioma's partition at lunch. Modelled partition budget $100$ abstract units per second.

**Want:** excess the model must lend or throttle $= ?$

## Worked example 2 continued: a hot partition borrowing modelled slack
<!-- bite: b5ec2eab-0d2a-456c-95bf-2fd8be708f88 -->

**Put in the values:**

$$\begin{aligned}
\text{excess} &= 300 - 100 &&\text{subtract the budget} \\
&= 200 &&\text{abstract units per second}
\end{aligned}$$

The model excess is $\mathbf{200}$ abstract units per second, the amount adaptive borrowing would absorb in the trace or throttling would refuse without it. No AWS partition constant is quoted, because none is banked in this subject: [[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]] named the behaviour, this trace gives it arithmetic shape, and [[databases/engines/dynamodb/14-operating-it-1|lesson 14]] watches for its failure signature in throttle metrics when a real table eventually runs.

![Adaptive capacity model showing hot demand exceeding a modelled partition budget by 200.](images/dy-07-adaptive-capacity.svg)

## Worked example 3: seed load as stream records
<!-- bite: af3d87ce-7d0e-4883-8cf3-f51297d30a3e -->

**Formula.** Modelled stream records $=$ modelled seed writes with streams on, one record per write in this shape.

**Knowns:** the seed load writes $26$ items. Streams are modelled on for the trace; Local's stream behaviour is different or absent and queued live, section 3.

**Want:** modelled records emitted $= ?$

## Worked example 3 continued: seed load as stream records
<!-- bite: f7aeb1a6-414a-4f9b-a721-9da9f8e39857 -->

**Put in the values:**

$$\begin{aligned}
\text{records} &= 26 &&\text{one per modelled seed write}
\end{aligned}$$

The model emits $\mathbf{26}$ stream records for the seed load, each carrying its item's keys and images per the configured view. A consumer handling a batch of $3$ modelled records and checkpointing advances its shard iterator by $3$ positions in the model, [[databases/engines/dynamodb/16-from-a-backend-1|lesson 16]]'s worker arithmetic. None of this was read from a Local stream run; the feed shape is the service's documented form, queued for first live verification.

![Streams modelled as a change feed emitting one record per seed write.](images/dy-07-streams-feed.svg)

## Worked example 4: one write, three regions, one stale read
<!-- bite: c13789d6-8552-43a4-a810-5feff4044f45 -->

**Formula.** Modelled region copies $=$ primary $(1)$ $+$ replica regions in the trace $(2)$. Inside the modelled lag window, replica reads answer the pre-write value in the trace.

**Knowns:** modelled trace regions are one primary and two replicas. One modelled write lands in the primary. Global Tables are service-only and absent in Local, section 4.

**Want:** total modelled copies, and replica answer inside the window $= ?$

## Worked example 4 continued: one write, three regions, one stale read
<!-- bite: 636bac30-98f8-43b1-b9b3-85d975b93381 -->

**Put in the values:**

$$\begin{aligned}
\text{copies} &= 1 + 2 &&\text{primary plus two replicas} \\
&= 3 &&\text{result} \\
\text{replica read in window} &= \text{stale} &&\text{pre-write value, modelled}
\end{aligned}$$

The trace holds $\mathbf{3}$ modelled copies, and a replica read inside the lag window answers $\mathbf{stale}$ in the model: portions $12$ where the primary already holds $10$ after [[databases/engines/dynamodb/08-transactions-and-concurrency-1|lesson 08]]'s take. That single stale answer is the whole multi-region reading discipline [[databases/engines/dynamodb/16-from-a-backend-1|lesson 16]] inherits: route read-your-own-write to the primary path or accept eventual regional truth, and never discover the window in production.

![Global Tables modelled across primary and replica regions with Local labelled absent.](images/dy-07-global-tables.svg)

## Common pitfalls
<!-- bite: 0a6e76ac-49b0-4260-a849-9736808f1cd7 -->

1. **Quoting the modelled spread as AWS partitioning.** The hash is Python md5 in this lesson and undisclosed in the service. Shapes transfer; counts $3$, $6$, $8$, $9$ do not.
2. **Banking adaptive capacity as guaranteed headroom.** It is a smoothing behaviour with moving service constants. Designs needing its exact excess are designs planning to throttle.
3. **Assuming Local streams match the service feed.** Local streams behave differently or are absent version-dependently. Consumers here are built against modelled records and queued live.
4. **Calling Global Tables a Local feature.** They are absent in Local. Any multi-region claim in this subject is service-only, labelled, and queued for a first live run on a real account.
5. **Reading a replica as the primary inside the lag.** Worked example 4's stale $12$ against a landed $10$ is the normal window state. Route freshness-critical reads deliberately.
6. **Treating scale-out as free of key design.** The service adds partitions behind the API, but one shared key still concentrates in one partition. Hash spread helps distinct keys only.

## Limits: where this scaling story bends
<!-- bite: 3b8ef718-1872-4d00-9426-d717dac3f4d0 -->

- **No live multi-region run stands behind this lesson.** Partition placement, adaptive windows, stream delivery and Global Tables lag are service behaviours modelled in Python over the seed and queued for live verification; Local's absence from Global Tables is the one boundary asserted from the stand-in's known scope.
- **Stream ordering is per shard, not per table promise.** Consumers must tolerate the documented ordering scope and handle records idempotently, [[databases/engines/dynamodb/16-from-a-backend-1|lesson 16]], because replay after a crash is the designed path, not an anomaly.
- **Global Tables version rules belong to the service.** Conflict behaviour across regions follows the service's documented version in force at deployment, a first-live-run check, never a constant quoted here.
- **Adaptive smoothing is not a capacity plan.** Provision at the honest baseline, [[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]], and treat borrowed slack as weather, not climate.

## Check your understanding
<!-- bite: 0015ecd4-3020-4635-9ee1-8ac33c52c184 -->

Try each one before you open the answer.

1. <!-- q: mcq id="799920d5" -->
   Why do Ada's $4$ items necessarily share one partition in any conforming placement?

   - [ ] The hash function sorts by customer number
   - [x] Items sharing a partition key value hash to the same partition by definition
   - [ ] Adaptive capacity groups related items for convenience
   - [ ] The LSI co-locates them

   <details><summary>Answer</summary>

   Shared key, shared partition, section 1. The modelled spread moves distinct keys apart; it can never split `CUSTOMER#1`'s items from each other.
   </details>

2. <!-- q: mcq id="9c1236c1" -->
   What may a stream consumer assume after crashing mid-batch and resuming from its checkpoint?

   - [ ] Exactly the unhandled suffix, no duplicates ever
   - [x] Replay of not-yet-checkpointed records; handling must be idempotent
   - [ ] Loss of the whole shard
   - [ ] Records are reordered alphabetically

   <details><summary>Answer</summary>

   Replay with idempotent handling, section 3. The checkpoint advances only after handling, so the resume point re-offers the unfinished batch by design.
   </details>

3. <!-- q: mcq id="2abe8fa4" -->
   A replica-region read returns portions $12$ moments after a primary take to $10$. In this subject's terms the read is?

   - [ ] Corrupt; the replica must be rebuilt
   - [ ] Impossible under Global Tables
   - [x] Stale inside the modelled lag window, the expected trace state
   - [ ] Proof the write failed

   <details><summary>Answer</summary>

   Expected and modelled, worked example 4. Freshness-critical reads route to the primary path deliberately instead of discovering the window in anger.
   </details>

4. <!-- q: mcq id="43140b2f" -->
   Which scaling claim can DynamoDB Local not demonstrate for this subject?

   - [ ] A partition neighbourhood query returning $3$ orders
   - [ ] A conditional portions decrement
   - [x] Global Tables replication across regions
   - [ ] A table create with GSIs declared

   <details><summary>Answer</summary>

   Global Tables are absent in Local, section 4. The other shapes are at least rehearsable locally, streams with the caveats of section 3.
   </details>

5. <!-- q: mcq id="d9696f08" -->
   Your hot partition wants $300$ abstract units against a modelled $100$ budget on a provisioned table. The honest plan is?

   - [ ] Quote adaptive capacity as guaranteeing the $200$ excess
   - [x] Provision the honest baseline, watch throttle signals, and remove hot-key concentration by design if it persists
   - [ ] Switch the hash function to spread the one key
   - [ ] Move the hot customer to a scan-only design

   <details><summary>Answer</summary>

   Baseline plus monitoring plus design, worked example 2's moral. The $200$ excess is a model trace of lending, never a bankable constant.
   </details>

## Check your understanding: worked problems
<!-- bite: fb035404-6af5-4644-bcd1-c987b0e79375 -->

Fresh traces, same models. Exact answers are Python-modelled, labelled in each answer.

1. <!-- q: exact id="9dccfd78" answer="26" -->
   In the modelled seed load with streams on, one record per write: how many stream records does loading all $26$ items emit?

   <details><summary>Answer</summary>

   26: one modelled record per modelled write, worked example 3. Local stream behaviour is queued live and may differ.
   </details>

2. <!-- q: exact id="8b5f6d31" answer="200" -->
   A modelled hot key wants $250$ abstract units per second against a modelled $50$ budget. What is the modelled excess?

   <details><summary>Answer</summary>

   200: $250 - 50 = \mathbf{200}$ abstract units per second, worked example 2 at the quiz's sizes. Abstract units only; no AWS constant is claimed.
   </details>

3. <!-- q: open id="d0d1eb33" -->
   A consumer handles $5$ modelled stream records, checkpoints, crashes, and resumes. State what replays and what handling property the replay demands.

   <details><summary>Answer</summary>

   Model answer: records handled before the checkpoint do not replay; the resume re-offers only the post-checkpoint batch, and handling must be idempotent so a replayed record never double-applies, section 3. The modelled checkpoint advanced by the handled count, as in worked example 3's batch of $3$.
   </details>

4. <!-- q: open id="6abbf697" -->
   In the three-region modelled trace, a write lands in the primary and a replica read follows inside the lag window. State the copy count, the replica answer's freshness, and the Local boundary in one breath.

   <details><summary>Answer</summary>

   Model answer: $1 + 2 = \mathbf{3}$ modelled copies; the replica answer is stale, pre-write, inside the window; Global Tables are service-only and absent in Local, worked example 4.
   </details>

## Practice: trace the service story
<!-- bite: 4f2a9d34-158a-4625-a432-365a8862ae77 -->

1. Recompute the modelled spread check $3 + 6 + 8 + 9$ from the picture, and state in one sentence why the hash is Python's.
2. Trace a hot-key excess with your own modelled budget and demand, labelling every unit abstract.
3. List the $26$ modelled stream records a seed load would emit by kind, $5$, $6$, $8$, $7$, and mark where a consumer checkpoint of $3$ leaves the iterator.
4. Write the three-region trace for a portions take, naming the stale value a replica would answer inside its window.

**Done when** every number carries its modelled label, the spread sums to $26$, the stream kinds sum to $26$, and the Global Tables trace ends with the words service-only, absent in Local.

## Before moving on
<!-- bite: afeae3c2-4927-416e-bfcb-6035cec3eb50 -->

You are ready for the next note when you can, without looking:

- explain spread by distinct keys against concentration by shared key;
- trace one write through stream, checkpoint and replica lag in the model;
- recite the Local boundaries for streams and Global Tables without hedging them away.

**Recap:** the service hashes keys across partitions and lends hot partitions slack, streams publish every change for checkpointed consumers, and Global Tables replicate across regions with lag, service-only. Local rehearses the counter moving; the warehouse chain is modelled here and verified live elsewhere.

**Previous:** [[databases/engines/dynamodb/11-how-it-stores-data-2|11 — How It Stores Data 2: Capacity Units and Partitions, Worked]].

**Next:** [[databases/engines/dynamodb/13-backups-and-recovery|13 — Backups and Recovery]]. Copies stop being regional and become temporal: point-in-time recovery, on-demand backup, restore drills counted item by item.

## Related
<!-- bite: 2b8f2a2e-cf34-4c18-96db-2cf915fea593 -->

- Theory counterpart: [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]].
- Partition ceilings underneath: [[databases/engines/dynamodb/10-how-it-stores-data-1|10 — How It Stores Data 1: Capacity Units and Partitions]].
- Subject home: [[databases/engines/dynamodb/index|DynamoDB]].

## About this lesson
<!-- bite: e299d67b-0f27-4b9f-b589-586b1ac3e0c3 -->

**Level:** Intermediate. Part of the DynamoDB subject, after [[databases/engines/dynamodb/10-how-it-stores-data-1|10 — How It Stores Data 1: Capacity Units and Partitions]] and [[databases/32-replication-and-scaling-1|Replication and Scaling]] in the databases subject. Covers AWS-side partition spreading as a labelled Python hash model, adaptive capacity in abstract units with no bankable constants, DynamoDB Streams as the change feed with shard-iterator checkpoints, and Global Tables modelled as service-only and absent in DynamoDB Local. The eventual-consistency slice folded from the former NoSQL reference §8.4 is credited in plain text rather than linked because that file is deleted at merge, and the lesson corrects any reading of it as a lag guarantee: lag windows here are model traces, quoted as such, never measured service constants. Written-not-run throughout: no Local image was present locally, nothing was pulled, no AWS account was called, stream behaviour in Local is flagged version-dependent and queued live, and every figure is asserted in Python in `scripts/diagrams/db_engines_dynamodb.py` before drawing.
