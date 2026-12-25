---
id: 7a9191e7-cdd0-461e-a68c-648ff6bf236b
---

# Replication and Scaling 2: Replicas, Sentinel and Cluster, Worked

**Redis replicas copy a primary, Sentinel promotes a replica when the primary fails, and Cluster splits keys across 16384 hash slots.**

## Before you start
<!-- bite: 1bf105fd-2434-400c-8fed-b325f4eb3c77 -->

You should have read [[databases/engines/redis/12-replication-and-scaling-1|12 — Replication and Scaling 1: Replicas, Sentinel and Cluster]], which covered replicas, Sentinel and Redis Cluster. This lesson carries straight on from it.

## What replicas, Sentinel and Cluster do
<!-- bite: 2e5543f7-df5e-4662-80c8-9f02de22befd -->

Replication and Scaling 1 gave you replicas, Sentinel and Cluster. Can you put numbers on the stale window, the slots and the votes?

## Worked example 1: the two-second stale window
<!-- bite: bdcd0c9b-c8f0-408b-a5c7-a607e8a23606 -->

**Formula.** Replay seconds $=$ entries behind $\div$ replay rate. A replica read before replay passes the write is stale; after, fresh — on this model.

**Knowns:** modelled $4000$ entries behind, modelled $2000$ entries per second replay. No replica was run; the rates are the stated model.

**Want:** seconds to catch up, and the freshness of a read 1 second after the write $= ?$

## Worked example 1 continued: the two-second stale window
<!-- bite: 9ef736b9-4f94-45d7-a28f-c38939e35ddd -->

**Put in the values:** catch-up $= 4000 \div 2000 = \mathbf{2\ seconds}$ on the model. A read at $t = 1$ second is still behind the write — **stale**; a read at $t = 2$ seconds sees it. That two-second window is the entire consistency story a replica read can honestly tell: async replication trades freshness for speed in exactly the lag the arithmetic prices. Application reads that must see their own writes stay on the primary or retry until the replica passes them; [[databases/engines/redis/18-from-a-backend-1|lesson 18]] routes accordingly.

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
2. **Calling a replica a backup.** A replica faithfully replays your mistakes at replay speed, including `FLUSHDB`. Backups are snapshots taken off the replication path ([[databases/engines/redis/14-backups-and-recovery-1|lesson 14]]).
3. **Deploying two Sentinels.** Majority of 2 is 2: lose one watcher and failover stops. Odd numbers (3, 5) are the affordable tolerance.
4. **Cross-slot scripts in cluster mode.** A Lua script naming keys in different slots is refused. Hash-tag the keys that must act together at naming time (worked example 3).
5. **Expecting the redirect to be free.** Wrong-node requests cost a round trip each. Client libraries track the slot map; raw connections pay per redirect.
6. **Quoting slot numbers from this lesson as observed.** The ranges are modelled; the standalone scratch server refuses `KEYSLOT`. Live numbers are queued, not carried.

## Limits: where this scaling bends
<!-- bite: b863014a-b4cf-4e52-85ff-b506afb35704 -->

- **Everything multi-node here is modelled.** Lag rates, promotion timing, redirect counts and slot numbers await the live runs listed in the About. The arithmetic shapes are the lesson; the constants are placeholders with labels.
- **A replica is not a backup, again.** Replication propagates deletes and corruption faithfully. [[databases/engines/redis/14-backups-and-recovery-1|Lesson 14]]'s snapshots off the path are the recovery story.
- **Cluster trades multi-key freedom for scale.** Cross-slot transactions and scripts are refused; the data model must be designed around slots (hash tags) before the cluster exists.
- **Failover has a stale-and-refused window.** During promotion, writes pause and replica reads trail. Clients retry; nothing here promises continuity, only convergence.
- **One thread per node still.** Cluster multiplies threads by adding nodes; a single hot key still serialises on its primary. Hot-key splitting is a modelling job ([[databases/engines/redis/06-indexes-1|lesson 06]]), not a cluster feature.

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
3. Rename your [[databases/engines/redis/06-indexes-1|lesson 06]] keys with hash tags for every customer's co-located set (`{ada}:cart`, `{ada}:orders`, `{ada}:session`) and check each family's slot source by the documented rule.
4. Write the live-run checklist for your own cluster: `KEYSLOT` the tagged keys, kill a primary mid-write-load, time the promotion, and read one replica during the window. (This is queued work, not done-when for today.)

**Done when** the lag window is priced in seconds, the vote table tolerates exactly one watcher loss, every co-located family carries one tag, and the live checklist is written down as queued — not claimed as run.

## Before moving on
<!-- bite: 5feddb21-87e9-4247-a74b-387fa8773c3f -->

You are ready for the next note when you can, without looking:

- price a replica's stale window in seconds and name which reads may use it;
- count Sentinel majorities and slot-range sums without a server;
- tag keys so scripts stay legal, and recite what has not been run yet.

**Recap:** replicas replay async with a priced lag; Sentinels promote by majority; Cluster shards 16384 slots over primaries with redirects, tamed by hash tags — every multi-node number in this lesson is a labelled model awaiting its first live run.

**Previous:** [[databases/engines/redis/12-replication-and-scaling-1|12 — Replication and Scaling 1: Replicas, Sentinel and Cluster]].

**Next:** [[databases/engines/redis/14-backups-and-recovery-1|14 — Backups and Recovery 1: RDB and AOF Backups]]. The paper trails of [[databases/engines/redis/10-how-it-stores-data-1|lesson 10]] become a recovery practice: snapshot files copied and loaded, AOF restarts counted, and the honest absence of a point-in-time dial.

## Related
<!-- bite: b8cade14-9256-4d3b-9267-fe982c317c88 -->
- Previous: [[databases/engines/redis/12-replication-and-scaling-1|12 — Replication and Scaling 1: Replicas, Sentinel and Cluster]] — replicas, Sentinel and Redis Cluster.

- Theory counterpart: [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]], for copies, lag and quorums as ideas.
- Script legality by slot: [[databases/engines/redis/08-transactions-and-concurrency-1|08 — Transactions and Concurrency 1: MULTI, WATCH and Lua]].
- Subject home: [[databases/engines/redis/index|Redis]].

## About this lesson
<!-- bite: 821f3a8b-abe8-476d-aa0c-8074b6046c8b -->

**Level:** Intermediate. Part of the Redis subject, part 2 of 2 on replication and scaling. Covers async primary-to-replica replication with priced lag, Sentinel majority promotion, Redis Cluster's 16384 hash slots with redirects, and hash tags co-locating related keys, all as labelled Python models. Folded from the former NoSQL reference section 4.7 (cluster slots, the 16384 split and the six-node minimum) — the reference carries no replica or Sentinel section, so those shapes are this lesson's modelled design from the theory counterpart [[databases/32-replication-and-scaling-1|Replication and Scaling]], credited here rather than copied. Not run against any multi-node Redis: no replica, Sentinel or cluster was started, the standalone scratch server answered `ERR This instance has cluster support disabled` to `CLUSTER KEYSLOT`, and slot numbers, failover timing and redirect behaviour are queued for the first live run in the subject's live-check list. Lag, slot-range, majority and hash-tag counts are asserted models in `scripts/diagrams/db_engines_redis.py`; lesson commands still pin `redis:7` for the single-node work they build on. Boundary spellings of the slot ranges (which primary holds slot 5461) are settled by the same live run.
