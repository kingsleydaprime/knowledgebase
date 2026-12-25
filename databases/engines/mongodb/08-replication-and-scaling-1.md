---
id: 81e59e87-2a38-4d21-8954-3dc10f878a9f
---

# Replication and Scaling 1: Replica Sets and Sharding

**Replication in MongoDB is a replica set: one primary accepting writes and streaming its operation log to secondaries that can take over, electing a new primary by majority vote when the old one goes silent.**

## Before you start
<!-- bite: 3e691289-e895-4e1f-8ee1-4cfcbe3757f7 -->

You need:

- the transaction promise from [[databases/engines/mongodb/06-transactions-and-concurrency|06 — Transactions and Concurrency]] and its replica-set requirement, which this lesson finally builds;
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

[[databases/engines/mongodb/07-how-it-stores-data|Lesson 07]] ended inside one server's files: journal promises, checkpoints, and modelled block sizes. [[databases/engines/mongodb/06-transactions-and-concurrency|Lesson 06]]'s transactions are still owed their replica set. This lesson builds that set, counts its elections, and then splits the data across shards, all as modelled shapes because no cluster was run while writing.

## Terms used in this lesson
<!-- bite: b002a392-ad0f-49a2-98c3-6451b69f9dd5 -->

1. **Replica set**: This is a group of members holding copies of the same data, with one primary and the rest secondaries, plus optional non-data voters.
2. **Primary**: This is the member accepting writes and streaming them to secondaries.
3. **Secondary**: This is a member copying the primary's operation log and able, by read preference, to serve reads that may lag.
4. **Election**: This is the vote by which a majority of voting members choose a new primary when detection says the old one is silent.
5. **Arbiter**: This is a voting member holding no data, used only to make a voting count odd without a third data copy.

## More terms used in this lesson
<!-- bite: 165200a8-53ef-4c48-b364-45457d2c408d -->

6. **Oplog**: This is the operation log a primary streams to secondaries, the replication form of [[databases/engines/mongodb/07-how-it-stores-data|lesson 07]]'s journal idea across members.
7. **Shard**: This is one replica set of a sharded cluster, holding a subset of the data.
8. **Shard key**: This is the field or fields whose values decide which shard holds a document.
9. **Router**: This is the `mongos` process clients talk to in a sharded cluster, directing queries by shard key to shards.
10. **Chunk**: This is a contiguous range of shard-key values stored on one shard; splits and balances move chunks.

## 1. A replica set you can transact on, then one you can lose a member from
<!-- bite: 5ce11986-20be-498c-a986-c3af18be9b94 -->

Transactions from [[databases/engines/mongodb/06-transactions-and-concurrency|lesson 06]] need a replica set, even a one-member one. The development shape is: start `mongod` with a replica-set name, then initiate a set whose single member is that server. Host names differ between a laptop install, one container and a Docker network, so the initiation document below is a shape to adapt, queued for the first live run:

```javascript
rs.initiate({
  _id: "rs0",
  members: [{ _id: 0, host: "localhost:27017" }]
})
```

Once initiated, your connection is talking to a primary, and [[databases/engines/mongodb/06-transactions-and-concurrency|lesson 06]]'s session transaction becomes runnable. A production-shaped set has three data-bearing members on separate machines: one primary, two secondaries. Writes stream from primary to secondaries through the oplog. An arbiter may replace a third data copy where only the vote is needed cheaply; it holds no data, cannot become primary, and does nothing for durability, a bargain to state plainly before choosing it.

## 2. Elections, majorities and read preference
<!-- bite: c74c8867-219c-430d-b90c-4b32702b234c -->

When secondaries stop hearing heartbeats from the primary, with an election timeout on the order of ten seconds by default assumption to verify live, the survivors vote. A candidate needs a majority of voting members: 2 of 3, 3 of 5. That arithmetic is why sets come in odd voting sizes, and why a two-member set is a trap: losing either member leaves one vote against a majority of two, no election is possible, and the survivor cannot legitimately write as primary. Failover in practice takes tens of seconds across detection and election; treat that as a modelled expectation, never a promise to a customer.

Reads choose their member by read preference: `primary` only, `primaryPreferred`, `secondary` only, or `secondaryPreferred` with primary fallback, and `nearest` for the closest eligible member. Secondary reads buy capacity and spend freshness: a write just committed on the primary may be absent from a lagging secondary, and [[databases/engines/mongodb/11-operating-it|lesson 11]]'s stale-window thinking applies unchanged. Write concern, from [[databases/engines/mongodb/06-transactions-and-concurrency|lesson 06]], is the writer's side of the same budget: majority acknowledgement waits for copies lesson 05 of this subject counted at 2 of 3.

## 3. Sharding anatomy: shards, routers, config servers
<!-- bite: d028d945-77bb-4759-bdd9-36d312920dd2 -->

A sharded cluster is three roles. Each **shard** is a replica set holding its chunks. **Config servers**, themselves a replica set in any serious deployment, store the routing map: which chunk ranges live where. **Routers** learn that map and direct each query: a query carrying the shard key goes to the shards owning its range; a query without it is broadcast and merged. Clients connect to a router exactly as to a server, which is sharding's great kindness and its great hiding of costs: scatter-gather queries look like single queries while touching every shard.

Enabling sharding on a collection declares its shard key, and the splits that follow are automatic: chunks split as they grow past a configured size and the balancer moves them. Automatic does not mean free. A bad key bakes hotspots and unshardable ranges into the cluster's shape, and changing a key later is a migration, not a setting.

## 4. Choosing the key: hashed spread against range order
<!-- bite: caaef867-8dd0-491b-9c3a-3b82484b42a5 -->

A **hashed** shard key sends each key value to a shard by a hash of the value, spreading values evenly while surrendering range order on that field. A **range** key preserves order: neighbouring values sit in neighbouring chunks, range questions on the key touch few shards, and monotonically increasing values, such as timestamps, march onto the current newest chunk, concentrating every new write on one shard until a split relieves it. Low-cardinality keys such as order status are bad keys under either shape: few distinct values mean few chunks and one hot shard owns that status forever.

Mama Put's teaching choice is a hashed customer-based key for an orders-shaped collection at scale: customers are many, orders for one customer follow that customer's hash to one shard, and the menu's cross-customer reports remain scatter-gather questions they always were. The worked examples count a modelled stand-in hash, labelled as such, because MongoDB's own hashing was never run here.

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

## Before moving on
<!-- bite: 5720f219-9a86-42df-9f21-ea21389ca91f -->

You can explain replica sets, elections, read preference and shard keys. **Next:** [[databases/engines/mongodb/09-replication-and-scaling-2|09 — Replication and Scaling 2: Replica Sets and Sharding, Worked]], which counts majorities, the stale window and where hashed and range keys put writes.

## Related
<!-- bite: ea81f1e7-1030-40d2-9105-f556998bfdbf -->

- Theory counterpart: [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]].
- Durability spending that replication presupposes: [[databases/engines/mongodb/06-transactions-and-concurrency|06 — Transactions and Concurrency]] and [[databases/engines/mongodb/07-how-it-stores-data|07 — How It Stores Data]].
- The same lag and quorum arithmetic in the relational engine: [[databases/engines/postgresql/07-replication-and-scaling|PostgreSQL 07 — Replication and Scaling]].
- Subject home: [[databases/engines/mongodb/index|MongoDB]].

## About this lesson
<!-- bite: dd577512-967e-4873-9611-e78b8de18dbd -->

**Level:** Intermediate. Part of the MongoDB subject, part 1 of 2 on replication and scaling. Covers replica-set initiation including the single-node set transactions require, primary and secondary roles, arbiters, election majorities, read preferences, sharding anatomy with shards, routers and config servers, and hashed against range shard keys. Folded from the former NoSQL reference sections 3.9 on replica sets and 3.10 on sharding, adapted to Mama Put and credited here, with one reference error corrected rather than carried: its range-key example was labelled hashed, and this lesson keeps the two shapes distinct. Written, not run: majorities, a modelled 2-second lag window, stand-in-hash spreads [1, 6, 1] and [2000, 2000, 1000], and range-routing counts [0, 0, 8] are Python models asserted in `scripts/diagrams/db_engines_mongodb.py`; no replica set, election, router or chunk movement was observed, and building the described topologies is queued for the first live runs on the pinned `mongo:7`.
