---
id: 7a9191e7-cdd0-461e-a68c-648ff6bf236b
---

# Replication and Scaling

**Replication in Redis is a primary streaming its write commands to replicas that replay them asynchronously; scaling out shards the key space into 16384 hash slots spread over primaries, each with its own replicas.**

## Before you start
<!-- bite: 1bf105fd-2434-400c-8fed-b325f4eb3c77 -->

You need:

- the single-node fluency of lessons 01 to 06, including the snapshot and AOF trails that replicas copy;
- the theory counterpart first: [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]] for copies, lag, quorums and why a replica is not a backup. This lesson teaches Redis's three scaling shapes — async replicas, Sentinel failover, Cluster slots — and links back instead of repeating that theory.

**After this lesson you will be able to:**

1. describe async primary-to-replica replication and price its stale-read window with lag arithmetic;
2. explain Sentinel's majority promotion and what a replica read can promise during failover;
3. split a key space across 16384 hash slots and use hash tags to co-locate related keys for scripts;
4. state exactly which parts of this lesson are modelled in Python and queued for a first live multi-node run.

**How to study it:** this is the one lesson in the subject with no scratch server behind its multi-node claims, because `CLUSTER KEYSLOT` itself refuses on a standalone node (the scratch server answered "cluster support disabled" when asked). Every number below is a labelled Python model asserted in the diagram script. Read it as the design you will verify live, not as observed behaviour.

## What replication and scaling in Redis are
<!-- bite: d0c5278e-d25b-43b7-82fd-dfa5cb5a2aa6 -->

One node is one ceiling and one point of failure, so how do replicas, Sentinel and Cluster raise it without raising the lies? A replica is a copy that trails the primary by however long replay takes — reads on it are fast and may be stale, writes belong to the primary. Sentinel is the watcher trio that notices a primary's death, agrees by majority, and promotes a replica, rewriting clients' aim at the new primary. Cluster is the sharded form: the server itself (not a proxy) routes each key to the node owning its slot, answering with a redirect when you guessed wrong, and multi-key commands and scripts only work inside one node's slots — the constraint hash tags exist to satisfy. [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]] owns the general theory of lag and quorums; this lesson is those ideas wearing Redis names, with the honesty banner that none of it ran here.

## Think of it like this
<!-- bite: fd414dcd-eef1-4aca-a878-41c5ba6dc10b -->

Think of the primary as the head cook calling orders; replicas are stations repeating each call as they hear it. A station's board trails the pass by seconds: read a station's board and you may see last minute's order. Sentinel is three expediters watching the pass; when the head cook stops calling, any two agree on who steps in and point the whole kitchen at the new voice. Cluster is opening three kitchens, each owning a slice of the order pad by a numbered slot system, with related slips stapled by a hash tag so one cook can still handle a whole customer's stack.

**Where the picture stops working.** Paper boards do not resync by replaying commands, and kitchens do not vote. The modelled arithmetic below — lag seconds, slot ranges, vote majorities — is where the picture hands over to counting.

## Where we stopped
<!-- bite: cb4251b2-8c8f-4d7a-9341-9f2978669e6b -->

Lesson 06 ended with one node, its snapshot and day-book configured, and a memory cap whose eviction policy we measured. That node is still a single point of failure with a single thread's ceiling. This lesson designs the copies and shards around it — on paper, modelled, and queued for the live list.

## Terms used in this lesson
<!-- bite: 0aa40da4-1321-497e-86b5-cb6216f60bcb -->

1. **Primary**: This is the node accepting writes, such as the head cook's pass. Every write in a replica set starts here.
2. **Replica**: This is a node replaying the primary's write stream asynchronously, such as a station board trailing by seconds. Replica reads may be stale by the lag.
3. **Replication lag**: This is how far behind a replica is, priced as entries behind divided by replay rate, such as 4000 entries at 2000 per second taking 2 seconds.
4. **Sentinel**: This is a watcher process that monitors primaries, agrees by majority on failure, and promotes a replica to primary when the old one is unreachable.
5. **Hash slot**: This is one of 16384 numbered buckets a key hashes into, such as slot ranges 0–5460 held by one primary in a three-primary cluster.

## More terms used in this lesson
<!-- bite: 0af7590f-8e67-4caa-b1d3-9f8ecb8a7bdc -->

6. **Hash tag**: This is the `{...}` substring of a key that decides its slot instead of the whole key, such as `{ada}` in `{ada}:cart` and `{ada}:orders` landing on one node.
7. **Quorum**: This is the majority that must agree, such as 2 of 3 Sentinels agreeing to promote, or 3 of 5. Losing quorum means no promotion.
8. **Redirect**: This is the cluster's answer sending a client to the node owning the key's slot, which cluster-capable clients follow automatically.

## 1. Replicas: async copies with a priced lag
<!-- bite: 180d6a20-4f58-41e9-9a9b-24debb6dd85e -->

A replica connects to its primary, receives a snapshot (the RDB trail of lesson 06, streamed), then replays every write command in order. Nothing waits for the replica: the primary acknowledges the writer on its own execution, so a client that then reads from the replica (read-your-writes off, `READONLY` routing in cluster clients) can miss its own write until replay passes it. The lag is priced exactly as in the theory lesson: entries behind divided by replay rate. The modelling discipline matters more than the numbers: every freshness promise in this lesson is a lag statement ("visible within about its replay delay"), never an instant.

## 2. Sentinel: failover by majority vote
<!-- bite: 196a4393-eed2-4702-9fb8-de42cf46aa7e -->

Sentinels watch the primary. When a quorum of them agree it is down, one promotes the most up-to-date replica, reconfigures the rest to follow it, and clients discover the new primary through the Sentinels. The arithmetic is the theory lesson's: 3 Sentinels need 2 votes, 5 need 3; a 2-Sentinel setup needs both, so losing one watcher stops failover — odd numbers are not superstition. During promotion, writes pause briefly and reads may land on the old primary (refused) or a trailing replica (stale); nothing in Sentinel makes copies current, it only re-aims the service at the freshest survivor.

## 3. Cluster: 16384 slots and the redirect
<!-- bite: 27b5f1ff-b81e-4ec7-b35c-ccf97c498372 -->

Cluster mode partitions the key space: each key's CRC16 (a 16-bit cyclic redundancy checksum of the key name) modulo 16384 names its slot, and slots are assigned in ranges to primaries (the modelled three-way split: 5461, 5462 and 5461 slots summing to 16384). A client asking the wrong node gets a redirect to the owner: connections are cheap, wrong-node requests are a round trip each. Multi-key commands and Lua scripts must name keys in one slot — the server refuses cross-slot scripts. The minimum honest cluster is three primaries each with a replica (six nodes), because three primaries are what quorum over slot ranges tolerates losing one of.

This is also where lesson 04's naming discipline pays a second dividend: hash tags. Keys sharing `{ada}` take their slot from the tag's hash, so `{ada}:cart`, `{ada}:orders` and `{ada}:session` land on one node and can be scripted and transacted together, while `session:ada` without braces hashes whole and may land anywhere — worked example 3 models the documented rule.

## 4. What was not run, stated plainly
<!-- bite: d38f6270-6fdf-43aa-abd2-2f04dccb142b -->

No replica, Sentinel or cluster was started for this subject. The scratch server answered `ERR This instance has cluster support disabled` to `CLUSTER KEYSLOT`, which is quoted here as the boundary: slot numbers for specific keys, failover timings, redirect behaviour and replica lag under load are all unverified shapes. The diagram script models the documented arithmetic (slot range sums, lag division, majority counts, the hash-tag rule as a Python function of the key name). The live list queues the multi-node runs in order; until then, every sentence in this lesson beginning "a replica..." is design intent, and the About says so in the subject's standard form.

## Worked example 1: the two-second stale window
<!-- bite: bdcd0c9b-c8f0-408b-a5c7-a607e8a23606 -->

**Formula.** Replay seconds $=$ entries behind $\div$ replay rate. A replica read before replay passes the write is stale; after, fresh — on this model.

**Knowns:** modelled $4000$ entries behind, modelled $2000$ entries per second replay. No replica was run; the rates are the stated model.

**Want:** seconds to catch up, and the freshness of a read 1 second after the write $= ?$

## Worked example 1 continued: the two-second stale window
<!-- bite: 9ef736b9-4f94-45d7-a28f-c38939e35ddd -->

**Put in the values:** catch-up $= 4000 \div 2000 = \mathbf{2\ seconds}$ on the model. A read at $t = 1$ second is still behind the write — **stale**; a read at $t = 2$ seconds sees it. That two-second window is the entire consistency story a replica read can honestly tell: async replication trades freshness for speed in exactly the lag the arithmetic prices. Application reads that must see their own writes stay on the primary or retry until the replica passes them; lesson 10 routes accordingly.

![A write is invisible on a replica until replay passes it: stale at one second, visible at two, on the model.](images/rd-07-lag-window.svg)

## Worked example 2: splitting 16384 slots three ways
<!-- bite: 2e1b0644-379b-40a6-9708-df92cf262b7d -->

**Formula.** Slot ranges sum to the space: $5461 + 5462 + 5461 = 16384$. Losing the middle primary leaves the other two ranges, $5461 + 5461$ slots, while its $5462$ await takeover by its replica.

**Knowns:** three primaries, ranges starting at 0, 5461 and 10923 (modelled ranges per the documented split; no cluster ran, and `CLUSTER KEYSLOT` on the standalone scratch server answered cluster support disabled).

**Want:** the total, and slots still held if the middle primary is lost before takeover $= ?$

## Worked example 2 continued: splitting 16384 slots three ways
<!-- bite: c8f5ebf0-1940-4570-bc2a-3f7ceb8d2539 -->

**Put in the values:** total $= 5461 + 5462 + 5461 = \mathbf{16384}$ slots, the whole space exactly once. Lose the middle primary and, until its replica takes its range over, the surviving primaries hold $5461 + 5461 = \mathbf{10922}$ slots between them, with $16384 - 10922 = 5462$ slots dark. A third of the key space goes dark with the primary, which is why every primary in a real cluster carries a replica ready to take its range.

![The 16384 hash slots split across three primaries, 5461, 5462 and 5461 slots each, modelled.](images/rd-07-slot-ranges.svg)

## Worked example 3: one customer, one slot home
<!-- bite: 0fc618ea-f810-4c6f-a9f5-28422759f1ca -->

**Formula.** Slot source $=$ the `{...}` tag's hash when the key carries one, else the whole key's hash (documented rule, modelled here as a Python function of the name; CRC16 values queued live).

**Knowns:** keys `{ada}:cart`, `{ada}:orders` and `session:ada`.

**Want:** the slot source for each, and which pairs can share one cluster script $= ?$

## Worked example 3 continued: one customer, one slot home
<!-- bite: 7837c25f-8e11-425e-8174-6730fed35144 -->

**Put in the values:** both tagged keys take their slot from $\mathbf{ada}$, so they land on one node and may share a script or transaction; `session:ada` takes its slot from the $\mathbf{whole\ key}$ and may live on any node. The braces are therefore a design decision written into names: tag the keys that must act together (a customer's cart, orders and session), and leave the rest untagged for spread. The model asserts the documented grouping rule; the numeric slot for `ada` awaits a cluster-mode `KEYSLOT` on the live list.

![Hash tags put one customer's keys on one cluster node: both tagged keys slot from ada.](images/rd-07-hash-tags.svg)

## Worked example 4: who can promote, counted in votes
<!-- bite: bc14e2e2-4e93-434b-8088-cd96b36856a5 -->

**Formula.** Majority $= \lfloor n/2 \rfloor + 1$ for $n$ voters. Promotion needs a Sentinel majority; cluster availability needs a majority of primaries holding quorum over slot ranges.

**Knowns:** modelled Sentinel sets of $3$ and $5$; a three-primary cluster losing one primary.

**Want:** votes to promote in each Sentinel set, and primaries remaining $= ?$

## Worked example 4 continued: who can promote, counted in votes
<!-- bite: c7167413-bc63-4fd7-b39e-17b4ddbbcfaa -->

**Put in the values:** 3 Sentinels need $\mathbf{2}$ votes; 5 need $\mathbf{3}$ — majority arithmetic with no server run behind it. The three-primary cluster losing one primary keeps $\mathbf{2}$ primaries, a majority able to keep the cluster serving (with the lost range taken over by its replica). Lose two of three primaries and no majority remains: slots stay assigned but unserved, the quorum wall the theory lesson priced. Odd voter counts are what make "lose one, keep going" affordable at all.

![Votes needed to promote: two of three Sentinels, three of five, by majority arithmetic.](images/rd-07-majorities.svg)

## Common pitfalls
<!-- bite: 5443f6a3-dce7-431b-8fa4-b969bec28ffe -->

1. **Reading your own write from a replica.** Async replay makes the just-written value invisible there until it passes (worked example 1). Fresh-path reads go to the primary, or wait out the lag on purpose.
2. **Calling a replica a backup.** A replica faithfully replays your mistakes at replay speed, including `FLUSHDB`. Backups are snapshots taken off the replication path (lesson 08).
3. **Deploying two Sentinels.** Majority of 2 is 2: lose one watcher and failover stops. Odd numbers (3, 5) are the affordable tolerance.
4. **Cross-slot scripts in cluster mode.** A Lua script naming keys in different slots is refused. Hash-tag the keys that must act together at naming time (worked example 3).
5. **Expecting the redirect to be free.** Wrong-node requests cost a round trip each. Client libraries track the slot map; raw connections pay per redirect.
6. **Quoting slot numbers from this lesson as observed.** The ranges are modelled; the standalone scratch server refuses `KEYSLOT`. Live numbers are queued, not carried.

## Limits: where this scaling bends
<!-- bite: b863014a-b4cf-4e52-85ff-b506afb35704 -->

- **Everything multi-node here is modelled.** Lag rates, promotion timing, redirect counts and slot numbers await the live runs listed in the About. The arithmetic shapes are the lesson; the constants are placeholders with labels.
- **A replica is not a backup, again.** Replication propagates deletes and corruption faithfully. Lesson 08's snapshots off the path are the recovery story.
- **Cluster trades multi-key freedom for scale.** Cross-slot transactions and scripts are refused; the data model must be designed around slots (hash tags) before the cluster exists.
- **Failover has a stale-and-refused window.** During promotion, writes pause and replica reads trail. Clients retry; nothing here promises continuity, only convergence.
- **One thread per node still.** Cluster multiplies threads by adding nodes; a single hot key still serialises on its primary. Hot-key splitting is a modelling job (lesson 04), not a cluster feature.

## Check your understanding
<!-- bite: edec8133-9e3b-4ed9-a989-598c06f3a361 -->

Try each one before you open the answer.

1. <!-- q: mcq id="b58020dd" -->
   A replica is 4000 entries behind and replays 2000 entries per second (modelled). A read lands 1 second after a write. What does it see?

   - [ ] The write, because replicas are current
   - [x] Possibly not the write; replay needs 2 seconds on this model
   - [ ] An error
   - [ ] The write, because the primary acknowledged it

   <details><summary>Answer</summary>

   Possibly not. Catch-up is $4000 \div 2000 = \mathbf{2}$ seconds; at 1 second the write has not reached the replica — worked example 1 (modelled rates).
   </details>

2. <!-- q: open id="0a9664c4" -->
   Why does a two-Sentinel setup fail its purpose when one Sentinel dies?

   <details><summary>Answer</summary>

   Model answer: majority of 2 is $\lfloor 2/2 \rfloor + 1 = 2$, so the survivor alone cannot reach quorum to promote. Odd counts (3 needing 2, 5 needing 3) are what tolerate a loss — worked example 4.
   </details>

3. <!-- q: exact id="090ed943" answer="3" -->
   A replica trails by 9000 entries at a modelled 3000 entries per second. How many seconds to catch up?

   <details><summary>Answer</summary>

   3. $9000 \div 3000 = \mathbf{3}$ seconds of replay on the model, worked example 1's division with fresh numbers.
   </details>

4. <!-- q: mcq id="30a24c0f" -->
   Which pair of keys may share one Lua script in cluster mode?

   - [ ] `session:ada` and `{ada}:cart`
   - [x] `{ada}:cart` and `{ada}:orders`
   - [ ] `dish:1` and `dish:2`
   - [ ] Any two keys, scripts route automatically

   <details><summary>Answer</summary>

   The tagged pair: both take their slot from `ada`, so one node owns both and the script is legal. Untagged `dish:1` and `dish:2` hash independently and can land on different primaries — worked example 3.
   </details>

5. <!-- q: open id="d67b80e1" -->
   What is the status of every multi-node claim in this lesson, and where does verification live?

   <details><summary>Answer</summary>

   Model answer: modelled in Python (lag division, slot sums, majority counts, the hash-tag rule), with the standalone scratch server's `KEYSLOT` refusal as the quoted boundary. Real replica, Sentinel and cluster runs are queued in the subject's live-check list; nothing multi-node here was observed.
   </details>

## Check your understanding: worked problems
<!-- bite: 46f5fb5b-8164-4fed-ad0f-356d3d443469 -->

Fresh numbers, same methods. The first two answers are asserted in the diagram script's quiz checks.

1. <!-- q: exact id="e146f901" answer="3" -->
   Entries behind: 9000. Replay rate: a modelled 3000 per second. Seconds to catch up?

   <details><summary>Answer</summary>

   3. $9000 \div 3000 = \mathbf{3}$ seconds on the model, worked example 1.
   </details>

2. <!-- q: exact id="75aa89ad" answer="3" -->
   Five Sentinels watch a primary. How many votes promote a replica?

   <details><summary>Answer</summary>

   3. Majority $= \lfloor 5/2 \rfloor + 1 = \mathbf{3}$, worked example 4's arithmetic.
   </details>

3. <!-- q: open id="abf7f645" -->
   A three-primary cluster (ranges 5461, 5462, 5461) loses its middle primary with no replica yet promoted. Which slots are unserved, and what restores them?

   <details><summary>Answer</summary>

   Model answer: the middle range's 5462 slots answer nothing until its replica is promoted to take the range over (then the cluster serves all 16384 again). The other two ranges keep serving throughout — worked example 2.
   </details>

4. <!-- q: open id="dd37c653" -->
   A customer's cart and session must be updated by one script in cluster mode. Name the keys after the hash-tag rule, and say what breaks without tags.

   <details><summary>Answer</summary>

   Model answer: `{ada}:cart` and `{ada}:session` — both slot from `ada`, so one node owns both and the script runs. Untagged `cart:ada` and `session:ada` hash whole and may sit on different primaries, where the cross-slot script is refused — worked example 3.
   </details>

## Practice: design the copies (model, then queue)
<!-- bite: d137579c-5d45-4e13-9437-f84926577f22 -->

1. On paper: price your expected lag (entries behind ÷ replay rate) for a lunch-rush minute, and mark which reads may go to replicas.
2. Draw the Sentinel vote table for 3 watchers; confirm losing any one still promotes, and losing two does not.
3. Rename your lesson 04 keys with hash tags for every customer's co-located set (`{ada}:cart`, `{ada}:orders`, `{ada}:session`) and check each family's slot source by the documented rule.
4. Write the live-run checklist for your own cluster: `KEYSLOT` the tagged keys, kill a primary mid-write-load, time the promotion, and read one replica during the window. (This is queued work, not done-when for today.)

**Done when** the lag window is priced in seconds, the vote table tolerates exactly one watcher loss, every co-located family carries one tag, and the live checklist is written down as queued — not claimed as run.

## Before moving on
<!-- bite: 5feddb21-87e9-4247-a74b-387fa8773c3f -->

You are ready for the next note when you can, without looking:

- price a replica's stale window in seconds and name which reads may use it;
- count Sentinel majorities and slot-range sums without a server;
- tag keys so scripts stay legal, and recite what has not been run yet.

**Recap:** replicas replay async with a priced lag; Sentinels promote by majority; Cluster shards 16384 slots over primaries with redirects, tamed by hash tags — every multi-node number in this lesson is a labelled model awaiting its first live run.

**Previous:** [[databases/engines/redis/06-how-it-stores-data|06 — How It Stores Data]].

**Next:** [[databases/engines/redis/08-backups-and-recovery|08 — Backups and Recovery]]. The paper trails of lesson 06 become a recovery practice: snapshot files copied and loaded, AOF restarts counted, and the honest absence of a point-in-time dial.

## Related
<!-- bite: b8cade14-9256-4d3b-9267-fe982c317c88 -->

- Theory counterpart: [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]], for copies, lag and quorums as ideas.
- Script legality by slot: [[databases/engines/redis/05-transactions-and-concurrency|05 — Transactions and Concurrency]].
- Subject home: [[databases/engines/redis/index|Redis]].

## About this lesson
<!-- bite: 821f3a8b-abe8-476d-aa0c-8074b6046c8b -->

**Level:** Intermediate. Lesson 07 of the Redis subject. Covers async primary-to-replica replication with priced lag, Sentinel majority promotion, Redis Cluster's 16384 hash slots with redirects, and hash tags co-locating related keys, all as labelled Python models. Folded from the former NoSQL reference section 4.7 (cluster slots, the 16384 split and the six-node minimum) — the reference carries no replica or Sentinel section, so those shapes are this lesson's modelled design from the theory counterpart [[databases/32-replication-and-scaling-1|Replication and Scaling]], credited here rather than copied. Not run against any multi-node Redis: no replica, Sentinel or cluster was started, the standalone scratch server answered `ERR This instance has cluster support disabled` to `CLUSTER KEYSLOT`, and slot numbers, failover timing and redirect behaviour are queued for the first live run in the subject's live-check list. Lag, slot-range, majority and hash-tag counts are asserted models in `scripts/diagrams/db_engines_redis.py`; lesson commands still pin `redis:7` for the single-node work they build on. Boundary spellings of the slot ranges (which primary holds slot 5461) are settled by the same live run.
