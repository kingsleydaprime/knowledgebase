---
id: c4163fba-3e65-4b32-9c7f-54677d930974
---

# Replication and Scaling

**Replication in MongoDB is a replica set: one primary accepting writes and streaming its operation log to secondaries that can take over, electing a new primary by majority vote when the old one goes silent.**

## Before you start
<!-- bite: 9166e9eb-95bb-4fe2-b5d2-795788c1118c -->

You need:

- the transaction promise from [[databases/engines/mongodb/05-transactions-and-concurrency|05 — Transactions and Concurrency]] and its replica-set requirement, which this lesson finally builds;
- the theory counterpart: [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]] for copies, lag and partitions as ideas. This lesson teaches MongoDB's replica sets and shard routing, and links back instead of repeating the theory.

**After this lesson you will be able to:**

1. initiate a single-node replica set for transactions, and sketch a three-member set;
2. count election majorities and say which member losses a set survives;
3. state the stale-read window for a secondary read on modelled lag;
4. choose a shard key shape, hashed against range, with modelled distribution counts.

**How to study it:** predict majorities, lag seconds and shard counts before each example. No server, replica set or sharded cluster was run while writing, so topologies are taught as shapes to build and counts are Python models asserted in the diagram script, with every live claim queued.

## What replication and scaling in MongoDB are
<!-- bite: 9fa6fa2d-eb40-4eab-9730-ee9b73c544c7 -->

One server is one kitchen, so how do copies elect a leader when it falls, and how does sharding spread the notebook across many kitchens? Scaling beyond one set is sharding: data split by a shard key across several replica sets called shards, with routers directing each query to the shards it needs and config servers recording where chunks live. Replication answers "survive a loss and read from copies"; sharding answers "one set is no longer enough room or write capacity". They compose, and confusing them is the beginner's expensive mistake.

## Think of it like this
<!-- bite: 944000c5-f442-4e13-9551-a36b5729300d -->

Think of a replica set as three Mama Put branches keeping the same notebook in sync. The branch holding the pen writes; the others copy. If the pen branch closes, the remaining branches vote a new pen-holder from among themselves, and a tie or a missing majority means no branch may pretend to hold the pen. Sharding is a bigger decision: the notebook itself is split by customer, each branch keeping some customers' pages whole.

**Where the picture stops working.** Paper copies never need an election, never lag by thousands of entries, and never route a question to the wrong branch because a router read a stale map. Copies, votes and routing maps are machinery paper never had, and each machinery has a failure shape this lesson counts.

## Where we stopped
<!-- bite: 38da04dd-e24d-4336-96aa-439f65b17f64 -->

Lesson 06 ended inside one server's files: journal promises, checkpoints, and modelled block sizes. Lesson 05's transactions are still owed their replica set. This lesson builds that set, counts its elections, and then splits the data across shards, all as modelled shapes because no cluster was run while writing.

## Terms used in this lesson
<!-- bite: b002a392-ad0f-49a2-98c3-6451b69f9dd5 -->

1. **Replica set**: This is a group of members holding copies of the same data, with one primary and the rest secondaries, plus optional non-data voters.
2. **Primary**: This is the member accepting writes and streaming them to secondaries.
3. **Secondary**: This is a member copying the primary's operation log and able, by read preference, to serve reads that may lag.
4. **Election**: This is the vote by which a majority of voting members choose a new primary when detection says the old one is silent.
5. **Arbiter**: This is a voting member holding no data, used only to make a voting count odd without a third data copy.

## More terms used in this lesson
<!-- bite: 165200a8-53ef-4c48-b364-45457d2c408d -->

6. **Oplog**: This is the operation log a primary streams to secondaries, the replication form of lesson 06's journal idea across members.
7. **Shard**: This is one replica set of a sharded cluster, holding a subset of the data.
8. **Shard key**: This is the field or fields whose values decide which shard holds a document.
9. **Router**: This is the `mongos` process clients talk to in a sharded cluster, directing queries by shard key to shards.
10. **Chunk**: This is a contiguous range of shard-key values stored on one shard; splits and balances move chunks.

## 1. A replica set you can transact on, then one you can lose a member from
<!-- bite: 5ce11986-20be-498c-a986-c3af18be9b94 -->

Transactions from lesson 05 need a replica set, even a one-member one. The development shape is: start `mongod` with a replica-set name, then initiate a set whose single member is that server. Host names differ between a laptop install, one container and a Docker network, so the initiation document below is a shape to adapt, queued for the first live run:

```javascript
rs.initiate({
  _id: "rs0",
  members: [{ _id: 0, host: "localhost:27017" }]
})
```

Once initiated, your connection is talking to a primary, and lesson 05's session transaction becomes runnable. A production-shaped set has three data-bearing members on separate machines: one primary, two secondaries. Writes stream from primary to secondaries through the oplog. An arbiter may replace a third data copy where only the vote is needed cheaply; it holds no data, cannot become primary, and does nothing for durability, a bargain to state plainly before choosing it.

## 2. Elections, majorities and read preference
<!-- bite: c74c8867-219c-430d-b90c-4b32702b234c -->

When secondaries stop hearing heartbeats from the primary, with an election timeout on the order of ten seconds by default assumption to verify live, the survivors vote. A candidate needs a majority of voting members: 2 of 3, 3 of 5. That arithmetic is why sets come in odd voting sizes, and why a two-member set is a trap: losing either member leaves one vote against a majority of two, no election is possible, and the survivor cannot legitimately write as primary. Failover in practice takes tens of seconds across detection and election; treat that as a modelled expectation, never a promise to a customer.

Reads choose their member by read preference: `primary` only, `primaryPreferred`, `secondary` only, or `secondaryPreferred` with primary fallback, and `nearest` for the closest eligible member. Secondary reads buy capacity and spend freshness: a write just committed on the primary may be absent from a lagging secondary, and lesson 11's stale-window thinking applies unchanged. Write concern, from lesson 05, is the writer's side of the same budget: majority acknowledgement waits for copies lesson 04 of this subject counted at 2 of 3.

## 3. Sharding anatomy: shards, routers, config servers
<!-- bite: d028d945-77bb-4759-bdd9-36d312920dd2 -->

A sharded cluster is three roles. Each **shard** is a replica set holding its chunks. **Config servers**, themselves a replica set in any serious deployment, store the routing map: which chunk ranges live where. **Routers** learn that map and direct each query: a query carrying the shard key goes to the shards owning its range; a query without it is broadcast and merged. Clients connect to a router exactly as to a server, which is sharding's great kindness and its great hiding of costs: scatter-gather queries look like single queries while touching every shard.

Enabling sharding on a collection declares its shard key, and the splits that follow are automatic: chunks split as they grow past a configured size and the balancer moves them. Automatic does not mean free. A bad key bakes hotspots and unshardable ranges into the cluster's shape, and changing a key later is a migration, not a setting.

## 4. Choosing the key: hashed spread against range order
<!-- bite: caaef867-8dd0-491b-9c3a-3b82484b42a5 -->

A **hashed** shard key sends each key value to a shard by a hash of the value, spreading values evenly while surrendering range order on that field. A **range** key preserves order: neighbouring values sit in neighbouring chunks, range questions on the key touch few shards, and monotonically increasing values, such as timestamps, march onto the current newest chunk, concentrating every new write on one shard until a split relieves it. Low-cardinality keys such as order status are bad keys under either shape: few distinct values mean few chunks and one hot shard owns that status forever.

Mama Put's teaching choice is a hashed customer-based key for an orders-shaped collection at scale: customers are many, orders for one customer follow that customer's hash to one shard, and the menu's cross-customer reports remain scatter-gather questions they always were. The worked examples count a modelled stand-in hash, labelled as such, because MongoDB's own hashing was never run here.

## Worked example 1: majority arithmetic decides survivability
<!-- bite: a8383e43-9145-4eed-bee7-d0151d3508f9 -->

**Formula.** Majority $= \lfloor n / 2 \rfloor + 1$ for $n$ voting members; a set tolerates losing any minority of voters and no more.

**Knowns:** voting sets of sizes 1, 2, 3, 5 and 7 are compared. An arbiter counts as a voter holding no data.

**Want:** majorities, and the trap size $= ?$

## Worked example 1 continued: majority arithmetic decides survivability
<!-- bite: 6a95462b-a299-4071-9f6f-49e82a21e1ff -->

**Put in the values:** majorities are 1 of 1, **2 of 2**, **2 of 3**, **3 of 5** and **4 of 7**. The 2-member set needing both votes tolerates losing **none**: it looks redundant and elects nobody after one loss. Three voters tolerate one loss, five tolerate two, seven tolerate three, by the same subtraction. An arbiter changes the count without holding data: two data members plus one arbiter elects at 2 of 3, and survives one data loss for voting, while holding only one copy of the data. No cluster was run; the votes are arithmetic over stated member lists, queued for your first initiated set.

![Election majorities by voting members, modelled arithmetic: three needs two, five needs three, seven needs four.](images/mongo-07-majority.svg)

## Worked example 2: the stale window on a secondary
<!-- bite: fdae278e-7cfa-4e99-a7cb-f94e0eb9025a -->

**Formula.** Replay seconds $=$ oplog entries behind divided by entries replayed per second; reads before that horizon are stale on the model.

**Knowns:** a modelled secondary sits 4,000 entries behind, replaying at a modelled 2,000 entries per second.

**Want:** seconds to catch up, and the verdict for a read at 1 second $= ?$

## Worked example 2 continued: the stale window on a secondary
<!-- bite: 91f0afeb-8c18-4bc7-a7c1-051ef0659487 -->

**Put in the values:** catch-up takes $4000 / 2000 = \mathbf{2}$ seconds on the model. A read 1 second after the write is **stale**; a read at 2 seconds sees it. The rates are modelled, the shape is the lesson: secondary reads trade this window for capacity, and read-your-own-write questions must stay on the primary or wait the window out. The relational subject counted the same window in records per second; the vocabulary changed, the subtraction did not.

![A modelled secondary lag window: a read at one second is stale, catch-up at two seconds sees the write.](images/mongo-07-lag-window.svg)

## Worked example 3: hashed spread on a stand-in hash
<!-- bite: bdd6a781-5378-44df-b8af-2ca185ce6061 -->

**Formula.** Modelled shard $=$ stand-in hash of the customer identifier modulo $3$; distribution counts documents per modelled shard.

**Knowns:** the 8 seed orders carry customer identifiers 1, 1, 2, 3, 3, 4, 1 and 3. A larger modelled pattern cycles 5,000 orders over the same five customers. The hash here is a labelled Python stand-in, not MongoDB's hashing.

**Want:** per-shard counts for the seed orders, and for the 5,000-order pattern $= ?$

## Worked example 3 continued: hashed spread on a stand-in hash
<!-- bite: 126981f0-53c2-427e-95d1-e8f42fe62724 -->

**Put in the values:** the 8 seed orders spread, on this stand-in hash, as **[1, 6, 1]** across the three modelled shards. The 5,000-order pattern spreads as **[2000, 2000, 1000]**. No shard holds everything, and no shard is promised equal share: hashing spreads by value, and with only five customer values the buckets inherit those values' frequencies, which is why the lesson's claim is spread, never balance to the document. MongoDB's real hashed key distributes by its own hash; your live bucket counts will differ from this model's while serving the same design point.

![Modelled hashed spread of the 8 seed orders across three shards under a stand-in hash: 1, 6 and 1.](images/mongo-07-hashed-spread.svg)

## Worked example 4: a rising range key concentrates writes
<!-- bite: c74efc6b-0852-4936-9557-7f2e45d61844 -->

**Formula.** Range routing sends each increasing value to the current highest chunk; writes before any split land on that one shard, so routed counts are $[0, 0, 8]$ for 8 sequential values on the model.

**Knowns:** 8 modelled orders arrive with increasing creation values. Chunk boundaries on the model name three ranges, the newest being shard 2's.

**Want:** routed counts across the three shards $= ?$

## Worked example 4 continued: a rising range key concentrates writes
<!-- bite: b2d7589d-401c-4175-87da-b4ebbdc1ef2c -->

**Put in the values:** all **8** sequential writes route to the current highest range: counts **[0, 0, 8]**. Splits eventually move older chunks away, but tomorrow's writes still land on today's newest shard, so the hotspot travels rather than dissolves; a compound key prefixing hashed or customer value before time is the usual teaching answer, at the price of losing pure time ranges. The reference material's warning stands verbatim in spirit: monotonic fields alone make poor shard keys, and low-cardinality fields like status make worse ones. Counts are a routing model; chunk layouts on a live cluster are its to confirm.

![Modelled range routing of eight increasing values: all eight land on the current highest range.](images/mongo-07-range-hot.svg)

## Common pitfalls
<!-- bite: c5b001e6-d53f-4c53-8b26-3b30fd4d3255 -->

1. **Building a two-member replica set for safety.** It needs both votes to elect or commit majority writes, so one loss stops legitimate writes entirely.
2. **Reading your own write from a secondary.** Lag windows, modelled at 2 seconds in worked example 2, make fresh writes invisible. Primary reads or patience, stated in code.
3. **Sharding before replication works.** Shards are replica sets; a sharded cluster on unreplicated members multiplies failure shapes instead of removing them.
4. **Choosing status or timestamps alone as shard keys.** Few values hotspot under any shape; rising values hotspot on the newest chunk. Cardinality and growth pattern decide keys.
5. **Broadcasting every query.** A query without the shard key touches all shards through the router. Key-carrying access patterns keep routing cheap.
6. **Expecting an arbiter to hold data.** It votes and nothing more: no copy, no primary eligibility, no durability contribution.

## Limits: where replication and scaling bend
<!-- bite: d368ff4c-d2f2-4e9c-a012-f87f88e424d0 -->

- **Majority arithmetic is unforgiving.** Odd voting counts and majority survival are exact; failover durations taught here are modelled expectations, since no election was run or timed.
- **Lag is a property of load, not a setting.** The 4,000-entry window is a modelled rate example; a busy primary stretches it, and secondary freshness must be measured live.
- **Hashed spread is not balance.** Few key values make lumpy buckets, as the model's [2000, 2000, 1000] shows; keys need cardinality before they need hashing.
- **Chunk splits move the hotspot, not cure it.** Range keys on rising fields need compound or hashed prefixes at real scale.
- **Every topology claim is unwitnessed.** Initiation documents, router behaviour and chunk movement are shapes queued for a cluster built on the pinned line.

## Check your understanding
<!-- bite: a42f4d98-7f6a-4f0e-9c75-b99af742d798 -->

Try each one before you open the answer.

1. <!-- q: exact id="ec2d3a38" answer="2" -->
   A three-voting-member set elects its primary with how many votes?

   <details><summary>Answer</summary>

   2. Majority is $\lfloor 3 / 2 \rfloor + 1 = 2$, the first row of worked example 1's table.
   </details>

2. <!-- q: mcq id="a6ca0b8e" -->
   Why is a two-member replica set dangerous despite having a copy on another machine?

   - [ ] Copies never replicate in a two-member set
   - [x] It needs 2 of 2 votes, so losing either member prevents any election
   - [ ] Secondaries cannot store documents
   - [ ] Arbiters are forbidden in small sets

   <details><summary>Answer</summary>

   One surviving member holds one vote against a majority of two. Redundancy of storage without a majority of votes cannot elect a writer, however complete the survivor's copy is.
   </details>

3. <!-- q: open id="be65394e" -->
   A backend reads a just-placed order from a secondary with a secondary-preferred preference and finds nothing. Using worked example 2's model, explain, and name the fix.

   <details><summary>Answer</summary>

   Model answer: the secondary is inside its replay window; at 4,000 entries behind and 2,000 a second, reads in the first 2 seconds are stale. Read-your-write paths belong on the primary, or the code must tolerate and retry the window.
   </details>

4. <!-- q: exact id="57a69e24" answer="8" -->
   On the modelled range routing of worked example 4, how many of the 8 sequential writes land on shard 2, the current highest range?

   <details><summary>Answer</summary>

   8. Counts are $[0, 0, 8]$: rising values chase the newest chunk, concentrating writes until a split moves old data, never new arrivals.
   </details>

5. <!-- q: mcq id="cd09f418" -->
   Which key choice spreads Mama Put orders by customer while giving up range order on the customer field?

   - [ ] Status alone
   - [ ] Creation time alone
   - [x] A hashed customer-based key
   - [ ] The order total

   <details><summary>Answer</summary>

   Hashed customer spreads by value across shards, as the modelled [2000, 2000, 1000] pattern shows at larger scale, at the price of range semantics on that field. Status is too coarse, and time alone hotspots.
   </details>

## Check your understanding: worked problems
<!-- bite: c25f0c69-c172-4063-b357-33e99e9c4b64 -->

Fresh clusters, same arithmetic. The first two answers are asserted in the diagram script's quiz checks.

1. <!-- q: exact id="d9e062d3" answer="4" -->
   A voting set grows to 7 members. What majority elects a primary?

   <details><summary>Answer</summary>

   4. $\lfloor 7 / 2 \rfloor + 1 = 4$, tolerating the loss of any 3 voters and no more.
   </details>

2. <!-- q: exact id="e5c2503f" answer="3" -->
   A modelled secondary is 9,000 entries behind, replaying 3,000 entries per second. How many seconds until it catches up?

   <details><summary>Answer</summary>

   3. $9000 / 3000 = 3$ seconds on the model, and reads inside that window are stale.
   </details>

3. <!-- q: open id="f1e6c3ae" -->
   Name the three roles of a sharded cluster and the job of each in one clause.

   <details><summary>Answer</summary>

   Model answer: shards, which are replica sets holding chunks; config servers, holding the routing map; and routers, which direct each query by shard key to the owning shards. Topology shapes here are modelled and queued live.
   </details>

4. <!-- q: open id="fe4a2cdb" -->
   A team shards orders by status and finds one shard taking nearly all writes. Name the key fault and the two key properties it lacked.

   <details><summary>Answer</summary>

   Model answer: cardinality and spread. Status has a handful of distinct values, so few chunks exist and one shard owns the hot value; a good key is high-cardinality and even under the access pattern, hashed or compound as discussed.
   </details>

## Practice: initiate, elect, route — on paper first
<!-- bite: 6103f2e1-75f7-4065-940e-d3eed6f23cc2 -->

1. Initiate the single-node replica set from section 1 on your first live server, adapting the host to your run, and confirm lesson 05's transaction now runs.
2. On paper, list majorities for sets of 1, 2, 3, 5 and 7, and mark which losses each survives; then extend to three members live if you build them, and record a real election's duration beside the model.
3. Recompute worked example 2 with a lag and rate you can read live, and write the window beside the model's 2 seconds.
4. Route the 8 seed orders by a hashed customer key on paper using any stated stand-in, then compare the spread shape with worked example 3's [1, 6, 1].

**Done when** your single-node set transacts, your majority table matches the formula at every size, your stale window carries a measured rate, and your routing counts are labelled with the hash that produced them.

## Before moving on
<!-- bite: 317167ad-68de-4f11-b1d3-b7fffb4fbf34 -->

You are ready for the next note when you can, without looking:

- state majorities for odd and even voting counts, and name the two-member trap;
- turn entries-behind and replay rate into a stale-read window;
- argue hashed against range keys from cardinality and growth, with counts.

**Recap:** a replica set streams the oplog from primary to secondaries and elects by majority; secondaries sell freshness for capacity inside a lag window; sharding splits by shard key across replica-set shards behind routers and config servers; and key choice is a cardinality decision. Topologies and elections here are modelled shapes awaiting a built cluster.

**Previous:** [[databases/engines/mongodb/06-how-it-stores-data|06 — How It Stores Data]].

**Next:** [[databases/engines/mongodb/08-backups-and-recovery|08 — Backups and Recovery]]. Copies protect against member loss; backups protect against losing the copies themselves, and against your own mistakes.

## Related
<!-- bite: 5cabe689-2ec2-4eba-802c-dd75d6212b90 -->

- Theory counterpart: [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]].
- Durability spending that replication presupposes: [[databases/engines/mongodb/05-transactions-and-concurrency|05 — Transactions and Concurrency]] and [[databases/engines/mongodb/06-how-it-stores-data|06 — How It Stores Data]].
- The same lag and quorum arithmetic in the relational engine: [[databases/engines/postgresql/07-replication-and-scaling|PostgreSQL 07 — Replication and Scaling]].
- Subject home: [[databases/engines/mongodb/index|MongoDB]].

## About this lesson
<!-- bite: 0f13233e-8d9b-44a3-9844-0b30415ebfec -->

**Level:** Intermediate. Lesson 07 of the MongoDB subject. Covers replica-set initiation including the single-node set transactions require, primary and secondary roles, arbiters, election majorities, read preferences, sharding anatomy with shards, routers and config servers, and hashed against range shard keys. Folded from the former NoSQL reference sections 3.9 on replica sets and 3.10 on sharding, adapted to Mama Put and credited here, with one reference error corrected rather than carried: its range-key example was labelled hashed, and this lesson keeps the two shapes distinct. Written, not run: majorities, a modelled 2-second lag window, stand-in-hash spreads [1, 6, 1] and [2000, 2000, 1000], and range-routing counts [0, 0, 8] are Python models asserted in `scripts/diagrams/db_engines_mongodb.py`; no replica set, election, router or chunk movement was observed, and building the described topologies is queued for the first live runs on the pinned `mongo:7`.
