---
id: 6eae70c9-7d8a-4b0b-938a-fed8d7d644bf
---

# Replication and Scaling 1: Replicas, Sentinel and Cluster

**Replication in Redis is a primary streaming its write commands to replicas that replay them asynchronously; scaling out shards the key space into 16384 hash slots spread over primaries, each with its own replicas.**

## Before you start
<!-- bite: 8034bcd1-c665-4d16-b276-18237ef7e01f -->

You need:

- the single-node fluency of [[databases/engines/redis/01-installing-redis-and-connecting|lesson 01]] to [[databases/engines/redis/11-how-it-stores-data-2|lesson 11]], including the snapshot and AOF trails that replicas copy;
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

[[databases/engines/redis/10-how-it-stores-data-1|Lesson 10]] ended with one node, its snapshot and day-book configured, and a memory cap whose eviction policy we measured. That node is still a single point of failure with a single thread's ceiling. This lesson designs the copies and shards around it — on paper, modelled, and queued for the live list.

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

A replica connects to its primary, receives a snapshot (the RDB trail of [[databases/engines/redis/10-how-it-stores-data-1|lesson 10]], streamed), then replays every write command in order. Nothing waits for the replica: the primary acknowledges the writer on its own execution, so a client that then reads from the replica (read-your-writes off, `READONLY` routing in cluster clients) can miss its own write until replay passes it. The lag is priced exactly as in the theory lesson: entries behind divided by replay rate. The modelling discipline matters more than the numbers: every freshness promise in this lesson is a lag statement ("visible within about its replay delay"), never an instant.

## 2. Sentinel: failover by majority vote
<!-- bite: 196a4393-eed2-4702-9fb8-de42cf46aa7e -->

Sentinels watch the primary. When a quorum of them agree it is down, one promotes the most up-to-date replica, reconfigures the rest to follow it, and clients discover the new primary through the Sentinels. The arithmetic is the theory lesson's: 3 Sentinels need 2 votes, 5 need 3; a 2-Sentinel setup needs both, so losing one watcher stops failover — odd numbers are not superstition. During promotion, writes pause briefly and reads may land on the old primary (refused) or a trailing replica (stale); nothing in Sentinel makes copies current, it only re-aims the service at the freshest survivor.

## 3. Cluster: 16384 slots and the redirect
<!-- bite: 27b5f1ff-b81e-4ec7-b35c-ccf97c498372 -->

Cluster mode partitions the key space: each key's CRC16 (a 16-bit cyclic redundancy checksum of the key name) modulo 16384 names its slot, and slots are assigned in ranges to primaries (the modelled three-way split: 5461, 5462 and 5461 slots summing to 16384). A client asking the wrong node gets a redirect to the owner: connections are cheap, wrong-node requests are a round trip each. Multi-key commands and Lua scripts must name keys in one slot — the server refuses cross-slot scripts. The minimum honest cluster is three primaries each with a replica (six nodes), because three primaries are what quorum over slot ranges tolerates losing one of.

This is also where [[databases/engines/redis/06-indexes-1|lesson 06]]'s naming discipline pays a second dividend: hash tags. Keys sharing `{ada}` take their slot from the tag's hash, so `{ada}:cart`, `{ada}:orders` and `{ada}:session` land on one node and can be scripted and transacted together, while `session:ada` without braces hashes whole and may land anywhere — worked example 3 models the documented rule.

## 4. What was not run, stated plainly
<!-- bite: d38f6270-6fdf-43aa-abd2-2f04dccb142b -->

No replica, Sentinel or cluster was started for this subject. The scratch server answered `ERR This instance has cluster support disabled` to `CLUSTER KEYSLOT`, which is quoted here as the boundary: slot numbers for specific keys, failover timings, redirect behaviour and replica lag under load are all unverified shapes. The diagram script models the documented arithmetic (slot range sums, lag division, majority counts, the hash-tag rule as a Python function of the key name). The live list queues the multi-node runs in order; until then, every sentence in this lesson beginning "a replica..." is design intent, and the About says so in the subject's standard form.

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

## Before moving on
<!-- bite: c29d5f4c-0c35-404a-909d-9f91af3067bf -->

You can explain replica lag, Sentinel failover and Cluster slots. **Next:** [[databases/engines/redis/13-replication-and-scaling-2|13 — Replication and Scaling 2: Replicas, Sentinel and Cluster, Worked]], which counts the stale window, splits the slots, keeps one customer in one slot and counts failover votes.

## Related
<!-- bite: 88ced9bb-693c-4d0e-93f1-a16496d350da -->

- Theory counterpart: [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]], for copies, lag and quorums as ideas.
- Script legality by slot: [[databases/engines/redis/08-transactions-and-concurrency-1|08 — Transactions and Concurrency 1: MULTI, WATCH and Lua]].
- Subject home: [[databases/engines/redis/index|Redis]].

## About this lesson
<!-- bite: 393b4392-92c8-4ec6-bd04-f7bca2a48e6e -->

**Level:** Intermediate. Part of the Redis subject, part 1 of 2 on replication and scaling. Covers async primary-to-replica replication with priced lag, Sentinel majority promotion, Redis Cluster's 16384 hash slots with redirects, and hash tags co-locating related keys, all as labelled Python models. Folded from the former NoSQL reference section 4.7 (cluster slots, the 16384 split and the six-node minimum) — the reference carries no replica or Sentinel section, so those shapes are this lesson's modelled design from the theory counterpart [[databases/32-replication-and-scaling-1|Replication and Scaling]], credited here rather than copied. Not run against any multi-node Redis: no replica, Sentinel or cluster was started, the standalone scratch server answered `ERR This instance has cluster support disabled` to `CLUSTER KEYSLOT`, and slot numbers, failover timing and redirect behaviour are queued for the first live run in the subject's live-check list. Lag, slot-range, majority and hash-tag counts are asserted models in `scripts/diagrams/db_engines_redis.py`; lesson commands still pin `redis:7` for the single-node work they build on. Boundary spellings of the slot ranges (which primary holds slot 5461) are settled by the same live run.
