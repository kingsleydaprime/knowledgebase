---
id: 63c8720a-fda5-4612-a590-988c0500de5f
---

# Operating It

**Operating Elasticsearch is reading a small panel of named signals — health colour, shard assignment reasons, slow-log entries, indexing-pressure counters — and acting on the signal's own words instead of turning dials on suspicion.**

## Before you start
<!-- bite: fd1fda06-48a3-45b5-b5e3-fcb1155d2d26 -->

You need:

- the health probe of lesson 01, the allocation story of lesson 07 and the rebuild drill of lesson 08;
- the theory counterpart first: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]] owns operating discipline in the large — signals before dials, budgets before incidents. This lesson teaches Elasticsearch's own panel: health colours as shard counts, allocation explanation, slow-log thresholds, indexing pressure, and lifecycle policies named for the indexes they fit. It links back instead of re-teaching the discipline.

**After this lesson you will be able to:**

1. read cluster health colours as assigned/unassigned shard counts and name the laptop-normal yellow;
2. use the allocation-explain signal to name why a shard copy refuses placement;
3. set a slow-search threshold mindset: count modelled searches over it, and rank by total time;
4. weather indexing pressure by reading rejections as protection, and place ILM where log-shaped indexes belong — not on Mama Put dishes.

**How to study it:** no cluster was run for this subject, so every panel reading below is a modelled count or a written shape, asserted in `scripts/diagrams/db_engines_elasticsearch.py` where numeric. Signals first, dials last — that order is the lesson.

## What operating Elasticsearch is
<!-- bite: 2082b652-04f7-40f9-946e-b933a5ce143a -->

The cluster is green at lunch and yellow at midnight, searches slow down, and a replica will not place, so which signals do you read first — and which dial do you refuse to touch? The panel's colours are counts: green when every primary and replica shard copy is assigned, yellow when a replica waits unassigned (the normal one-node laptop state when replicas are requested), red when a primary is unassigned or lost and its documents are unavailable. Allocation explain turns a waiting copy's refusal into a sentence naming the deciding signal — same-node awareness, disk watermark, no eligible node. The slow log records searches and index operations over a stated threshold instead of recording everything. Indexing pressure answers overload with backoff rejections the client retries idempotently (lessons 05 and 10), protecting translogs and merges from the burst. ILM (index lifecycle management) phases rollover, storage tier and deletion for indexes shaped like logs.

Mama Put's dishes index touches each signal at teaching scale: green on the laptop at zero replicas, yellow as a deliberate lesson when replicas are requested, red only in drills where a primary is taken away, slow logs counting modelled searches over a stated line. The discipline is the same at any scale; the numbers here stay countable.

## Think of it like this
<!-- bite: 43521d29-d867-4683-9db0-d779a27dd0f4 -->

Think of the shop's morning board. Green chalk means every section of the menu binder and its photocopy are shelved and serving. Yellow means a photocopy is waiting for shelf space that does not exist yet — annoying, not dangerous, and on a one-shop day it is honest arithmetic. Red means an original section is missing from every shelf. When a photocopy will not shelve, the board carries the shelf clerk's note naming the reason ("would duplicate the original's shelf", "shelf full past the red line") instead of leaving you to guess. The slow-ticket spike turns over the day's worst tickets above an agreed minute-count, never the whole day's tickets.

**Where the picture stops working.** A real board is polled by systems, watermarks bite automatically instead of waiting for a clerk, and pressure rejections bounce work back to clients queueing retries. The picture's one durable rule survives intact: read the note the board itself wrote — explain signals, thresholds, counters — before touching anything.

## Where we stopped
<!-- bite: ffa21003-b4d8-499c-a64f-1e95b6978470 -->

Lesson 08 ended with recovery drilled both ways and verification counts green. The index is healthy on paper and recoverable by drill. This lesson operates it: the panel read nightly, before anything is wrong.

## Terms used in this lesson
<!-- bite: c1cc97a8-c925-43cd-af39-58bffcc24016 -->

1. **Cluster health**: This is the colour summary (`status` in the health probe) over assigned and unassigned shard copies: green all assigned, yellow a replica unassigned, red a primary unassigned or lost.
2. **Allocation explain**: This is the per-shard placement verdict signal (`_cluster/allocation/explain` in written shape) naming the deciding reason a copy is assigned where it is or refused everywhere.
3. **Slow log**: This is the append-only record of searches and operations exceeding a stated duration threshold in the index logging settings, read to find expensive shapes instead of all shapes.
4. **Indexing pressure**: This is the node's overload protection: tracked write load (translog and merge pressure among its signals) triggers backoff rejections clients retry, instead of the node collapsing under a burst.
5. **Disk watermark**: This is the usage threshold past which a node stops accepting new shard copies and, at the flood stage, relocates copies away — placement refusals lesson 09 reads by name.
6. **ILM phase**: This is one stage of an index lifecycle policy — hot, warm, cold, frozen, delete — with rollover and tier actions between them, built for log-shaped indexes (below).

## 1. Health colours are shard counts
<!-- bite: a4c31fc3-bc2f-4ce2-8192-c2256f05ae55 -->

Read the colour as arithmetic before reading it as mood. The laptop mapping (lesson 02: one primary, zero replicas, one node) sits green while its single primary is assigned. Request one replica on that node and the same cluster reads yellow — one replica copy unassigned, waiting for a second node — with every document still serving from the primary. Remove the primary's node in a drill (or never assign it) and the colour goes red: documents in that shard are unavailable until a replica promotes or a restore/rebuild (lesson 08) recreates them. The written probe is lesson 01's health read, now interpreted: `status`, assigned and unassigned counts, node counts, in that order of suspicion.

## 2. Allocation explain: refusals with names
<!-- bite: 7dced931-334b-471a-a7f5-b20e58682d5a -->

For any unassigned or unexpectedly placed copy, the allocation-explain request asks the cluster to justify itself shard by shard. Modelled verdicts name three recurring signals. Same-node awareness: a node already holding a copy of the shard is refused, so on one node the replica's verdict is NO everywhere — lesson 07's yellow, explained. Disk watermark: a node above the flood-stage line is refused new copies, and may shed existing ones — full shelves refuse photocopies. No eligible node: version, role or availability filters leave zero candidates. In each case the signal replaces guessing: the fix follows the named reason (add a node, free disk, correct roles), never a blind dial-turn.

```sh
GET /_cluster/allocation/explain
{ "index": "dishes", "shard": 0, "primary": false }
```

## 3. Slow log: thresholds rank work, totals rank shapes
<!-- bite: 90d38a8c-ddf3-4d55-8bc6-cfeb0c21522b -->

The slow log records searches (and, in its sibling settings, index operations) whose duration meets a stated threshold — a written setting family named `index.search.slowlog.threshold.query.warn` in the written shape, its live default and units a queued check. The operating move is counting over the line and ranking by total time: eight modelled searches with two over $100$ ms totalling $380$ ms name the expensive tail without drowning in the six ordinary ones, and across many days the shape with the largest total (calls $\times$ duration) outranks the single slowest call, exactly the total-time discipline of the other engine subjects. Move the threshold and the count moves mechanically; the threshold is a reporting choice, written where the team agrees it, never discovered mid-incident.

## 4. Indexing pressure: rejections as protection
<!-- bite: 61554763-6b33-4c1d-92e4-3559e6a297a5 -->

Under a write burst the node tracks pressure from its translogs and merges among other signals and, past its limits, rejects new indexing work with backoff signals the client library reads as retry-me. Modelled: $10$ bulk requests arrive, $8$ land, $2$ are rejected for idempotent retry under the same document ids (lesson 10's sync writes are built for exactly this). The rejection is the cluster protecting the durability and merge machinery of lesson 06 from being drowned by the burst itself. Operators read rejection counts as a load signal (burst too big, merges behind, nodes too few) and size bursts down; silently dropping writes would be the failure, and rejections-with-names are its opposite.

## 5. ILM: lifecycle policies for log-shaped indexes
<!-- bite: 08defd13-c41a-4a10-8d64-d424b777502f -->

ILM manages indexes by phase: hot (actively written and searched), warm (read-only on cheaper storage), cold and frozen (rarely read, cheapest tiers), delete (aged out by policy) — with rollover by age or size cutting new indexes as old ones move down the phases. This is the right machinery for append-only log indexes, where data is born hot, cools predictably and dies on schedule, and it is named here at exactly that scope. Mama Put's dishes index is none of those things: a small mutable copy, updated by sync and rebuilt from PostgreSQL (lesson 08) whenever it doubts itself. Applying ILM theatre to six dish documents would be operational cosplay; the honest operating note is that log-shaped indexes elsewhere in the estate get policies, and the dish index gets rebuilds.

## Worked example 1: three colours, counted
<!-- bite: d4799944-2126-49e3-bc9d-930f5743d7cf -->

**Formula.** Colour $=$ f(assigned primaries, assigned replicas, unassigned copies). Green $=$ zero unassigned; yellow $=$ a replica unassigned; red $=$ a primary unassigned or lost.

**Knowns:** modelled states — laptop $1$ primary $0$ replicas assigned; same node with $1$ replica requested; a primary taken away in drill.

**Want:** the colour in each state, and the document consequence $= ?$

## Worked example 1 continued: three colours, counted
<!-- bite: fa37d895-c283-48cf-817c-476bca888858 -->

**Put in the values:** all copies assigned names $\mathbf{green}$, documents serving from the single primary. Replica requested on one node names $\mathbf{yellow}$: $\mathbf{1}$ replica unassigned, documents still serving — the lesson 07 placement refusal wearing its panel colour. Primary lost names $\mathbf{red}$: that shard's documents unavailable until promotion, restore or rebuild. Read the counts behind the colour first; the same yellow that is routine on a laptop is a capacity alarm on a grown cluster, and the counts, not the mood, tell you which.

![Health colours as shard-assignment states: green assigned, yellow replica waiting, red primary lost, modelled panel.](images/es-09-health-colours.svg)

## Worked example 2: the refusal, named by signal
<!-- bite: 8108c89f-3f03-4d12-802c-47b7aa377377 -->

**Formula.** Placement verdict $=$ the first deciding signal in allocation order: same-node awareness, then capacity (disk watermark), then eligibility. The explain signal reports it by name per node considered.

**Knowns:** modelled verdicts for the dishes replica shard $0$: one-node laptop; then a two-node cluster whose second node is past its flood-stage watermark.

**Want:** each verdict's named reason $= ?$

## Worked example 2 continued: the refusal, named by signal
<!-- bite: c240b57f-cb53-4005-a5c7-4b44f42028ee -->

**Put in the values:** on the one-node laptop the verdict reads NO with deciding signal $\mathbf{same\ node\ awareness}$ — the only node already holds the primary copy, so the replica has nowhere allowed to go. On the two-node cluster with a flooded second node the verdict reads NO with signal $\mathbf{disk\ watermark}$: the eligible-by-awareness node refuses new copies past the line. The fixes follow the names — add a node for the first, free or add disk for the second — and neither fix is found by turning unrelated dials. A live allocation-explain reply is the queued confirmation of these modelled sentences.

![Allocation-explain verdicts naming their deciding signals: same-node awareness, then disk watermark, modelled sentences.](images/es-09-allocation-explain.svg)

## Worked example 3: two slow searches in eight
<!-- bite: 627df41b-03f8-4f3b-befe-b147ebc02aed -->

**Formula.** Slow count $=$ durations at or over the stated threshold. Slow total $=$ sum of those durations. Rank shapes across days by total time, not by single slowest call.

**Knowns:** modelled durations in milliseconds $[12, 45, 8, 130, 22, 250, 31, 60]$; threshold $100$ ms.

**Want:** slow count, slow total, and the ordinary count $= ?$

## Worked example 3 continued: two slow searches in eight
<!-- bite: 5a0292ea-93bf-4fbc-bc5b-0919dfd513c9 -->

**Put in the values:** durations at or over $100$ are $130$ and $250$: slow count $= \mathbf{2}$ of $8$. Slow total $= 130 + 250 = \mathbf{380}$ ms, one addition after the two comparisons ($12, 45, 8, 22, 31, 60$ all below the line, $\mathbf{6}$ ordinary searches). The slow log's job is exactly this reduction — a day's tail, named — and the threshold is a stated reporting line: set it at $200$ ms and the count becomes $1$ with total $250$, mechanically, which is why the team writes the line down before incidents argue about it.

![Eight modelled searches against a stated 100 ms threshold: two slow, totalling 380 ms, the rest ordinary.](images/es-09-slow-log.svg)

## Worked example 4: ten bursts in, two bounced politely
<!-- bite: d8854a93-5768-40a7-842c-8023cffd4f4a -->

**Formula.** Burst outcome $=$ accepted $+$ rejected $=$ offered, with rejected work retried idempotently under the same document ids. Rejections protect translogs and merges; they are not dropped writes.

**Knowns:** modelled burst — $10$ bulk requests offered to one node under indexing pressure.

**Want:** accepted, rejected, and the retry obligation $= ?$

## Worked example 4 continued: ten bursts in, two bounced politely
<!-- bite: c8b6c550-94ac-4662-a0b9-ceabe50c7192 -->

**Put in the values:** accepted $= \mathbf{8}$, rejected $= \mathbf{2}$, and $8 + 2 = \mathbf{10}$ offered — the sum closes, nothing vanished. The $2$ rejected requests carry the same document ids on retry (lesson 05's per-document honesty, lesson 10's sync design), so a retried landing converges to the same copy instead of duplicating it. The operator reads the $2$ as load evidence — burst size, merge backlog, node count — not as data loss, because the rejection named itself in the reply.

![A burst of ten bulk requests under indexing pressure: eight accepted, two rejected for idempotent retry, modelled.](images/es-09-indexing-pressure.svg)

## Worked example 5: lifecycle phases, and the index they are not for
<!-- bite: 601d712b-8f18-4bb0-8c9d-39f7ef2a5437 -->

**Formula.** Phase order $=$ hot $\rightarrow$ warm $\rightarrow$ cold/frozen $\rightarrow$ delete, advanced by age or rollover size in a lifecycle policy. Applicability $=$ append-only, cooling, expirable data.

**Knowns:** a log-shaped index (born writing, cools to read-only, ages out) versus the dishes index (six mutable documents, sync-updated, rebuildable per lesson 08).

**Want:** the phase count, and the dishes verdict $= ?$

## Worked example 5 continued: lifecycle phases, and the index they are not for
<!-- bite: ba6d2446-1c6b-4949-b608-b06c112e1265 -->

**Put in the values:** the modelled lifecycle walks $\mathbf{4}$ named phases in the timeline (hot, warm, cold, delete; frozen rides between cold and delete in fuller policies) — each transition a policy action on age or size, rollover cutting fresh hot indexes as receipts move down. The dishes verdict: $\mathbf{not\ applied}$. Six documents updated in place and rebuilt on doubt have no cooling curve and no expiry worth a policy; lesson 08's drill is their lifecycle. Naming ILM here, scoped to log shapes, keeps the next operator from either overselling it to the menu or dismissing it for the logs.

![Lifecycle phases for a log-shaped index from hot writing to aged-out deletion, named and scoped, modelled timeline.](images/es-09-ilm-phases.svg)

## Common pitfalls
<!-- bite: 8723899a-a68b-4d65-a357-1f0133132351 -->

1. **Reading yellow as data loss.** Yellow is an unassigned replica count (worked example 1); on one node it is routine. Read assigned/unassigned before reacting.
2. **Guessing placement refusals.** Allocation explain names the deciding signal (worked example 2). Add nodes for awareness refusals, disk for watermark refusals — the fix follows the sentence.
3. **Logging every search to find slow ones.** The slow log exists to record the tail over a stated threshold (worked example 3); everything-recorded is noise, nothing-recorded is blindness. Write the threshold down.
4. **Ranking by the single slowest call.** Total time across calls ranks shapes; one $900$ ms outlier with three calls is a smaller day than $50$ ms $\times$ $10000$ (section 3's discipline, as in every engine subject).
5. **Treating pressure rejections as lost writes.** Rejected-under-pressure work is named and retried idempotently (worked example 4); the failure mode is a client that ignores the rejection, not a cluster that sent it.
6. **Selling ILM to the dish index.** Lifecycle phases fit cooling logs (worked example 5); mutable rebuildable copies get lesson 08 drills instead of phase theatre.

## Limits: where this panel bends
<!-- bite: 354f7a23-725c-49a9-8e44-fd3c2a035a64 -->

- **Every reading is modelled.** No cluster ran for this subject, so health transitions, explain verdicts, slow-log entries and pressure counters are Python-modelled sentences over named mechanisms; live replies on the pinned 8 line are queued checks, setting spellings included.
- **Thresholds are team choices.** $100$ ms in worked example 3 is a stated teaching line, not a vendor default claimed here; production lines are agreed against user-visible budgets and written down.
- **Security operations are named, not taught.** Lesson 01's laptop security-off spelling must never reach production; authenticated users, roles and TLS (transport layer security) are the production panel this lesson points at without deep-teaching.
- **Heap and operating-system tuning stay named.** JVM heap sizing was named in lesson 01; watermarks are read as signals here. Sizing either against a real workload is measurement work beyond this subject's counted examples.

## Check your understanding
<!-- bite: 247632c3-996b-462a-be0a-efe405a6fdcf -->

Try each one before you open the answer.

1. <!-- q: mcq id="e3dc2803" -->
   Your one-node laptop cluster reads yellow after you raise replicas to $1$ on dishes. Documents still serve. What does the panel actually say?

   - [ ] A primary shard was lost
   - [x] One replica copy is unassigned because no second node can hold it — awareness refusing same-node placement
   - [ ] The translog is corrupt
   - [ ] Searches exceed the slow threshold

   <details><summary>Answer</summary>

   Yellow $=$ a replica unassigned, counted (worked examples 1–2). The fix is a second node or zero replicas for the lab, read off the explain signal, not dials.
   </details>

2. <!-- q: mcq id="d19e7280" -->
   Allocation explain for your replica says every candidate node is past flood-stage watermark. What is the matching fix?

   - [ ] Raise the replica count
   - [x] Free disk or add nodes with capacity — the named signal is disk, not placement preference
   - [ ] Lower the slow-log threshold
   - [ ] Force-merge the dishes index

   <details><summary>Answer</summary>

   Worked example 2's verdict: watermark refusals are capacity sentences. Awareness fixes add nodes; watermark fixes add space. The signal chooses.
   </details>

3. <!-- q: mcq id="a168397d" -->
   Durations $[40, 110, 90, 300]$ ms meet a $100$ ms slow threshold. How many enter the slow log?

   - [ ] $1$
   - [x] $2$
   - [ ] $3$
   - [ ] $4$

   <details><summary>Answer</summary>

   $110$ and $300$ meet the line: $\mathbf{2}$ of $4$ — worked example 3's counting at the quiz's durations.
   </details>

4. <!-- q: mcq id="51520e49" -->
   A burst offers $20$ bulk requests; pressure rejects $2$ with backoff signals. What must the client do with the $2$?

   - [ ] Report them as lost data and paginate the on-call
   - [x] Retry them idempotently under the same document ids; the cluster named the rejection to protect its machinery
   - [ ] Send them to PostgreSQL as search documents instead
   - [ ] Raise the heap until they land

   <details><summary>Answer</summary>

   Rejections are protection with names attached (worked example 4 at the quiz's burst: $18$ landed, $2$ for retry). Idempotent retry converges the copy; ignoring the signal is the actual failure.
   </details>

5. <!-- q: mcq id="7588928e" -->
   A proposal applies an ILM policy with rollover and delete phases to Mama Put's six-document dishes index. Verdict?

   - [ ] Required for every Elasticsearch index
   - [x] Wrong tool shape: ILM fits append-only cooling logs; the mutable rebuildable dish copy gets rebuild drills (lesson 08) instead
   - [ ] Fine because all indexes cool eventually
   - [ ] Only workable with $5$ shards

   <details><summary>Answer</summary>

   Scoped machinery (section 5, worked example 5): lifecycle phases serve born-hot-cooling-dying data. Dish documents are updated in place and rebuilt from the record; that is their lifecycle.
   </details>

## Check your understanding: worked problems
<!-- bite: a8b6825b-7e35-43e5-ac9d-f8eb033979de -->

Fresh numbers, same methods. The first two answers are asserted in the diagram script's quiz checks.

1. <!-- q: exact id="50b505cc" answer="2" -->
   Durations $[40, 110, 90, 300]$ ms are tested against a $100$ ms threshold. How many searches meet or exceed it?

   <details><summary>Answer</summary>

   2. $110$ and $300$ only: $\mathbf{2}$ of $4$ — worked example 3's threshold count at the quiz's durations.
   </details>

2. <!-- q: exact id="26db6d05" answer="20" -->
   A modelled burst of $20$ bulk requests lands $18$ and is rejected for retry on the rest. How many were offered in total if $2$ were rejected?

   <details><summary>Answer</summary>

   20. $18 + 2 = \mathbf{20}$ offered — worked example 4's closing sum at the quiz's burst size.
   </details>

3. <!-- q: open id="9a458106" -->
   Health reads red after a drill removes a primary's node while its replica survives elsewhere. State the document consequence and the two named roads back.

   <details><summary>Answer</summary>

   Model answer: red means a primary is unassigned or lost, so that shard's documents are unavailable despite the surviving copy not yet promoted (worked example 1). Roads back: let allocation promote the survivor and assign a replacement copy, or restore/rebuild the index per lesson 08 — then verify by count.
   </details>

4. <!-- q: open id="c94ef6cd" -->
   Allocation explain answers NO on every node with deciding signal same-node awareness, in a two-node cluster that already holds the primary and (somewhere) should hold the replica. What inconsistency does the signal expose, and what do you check first?

   <details><summary>Answer</summary>

   Model answer: awareness NO everywhere on two nodes means the second node's candidacy is being refused for the awareness reason too — i.e. both nodes are considered to hold a copy (possibly a stale copy left from an earlier placement or a same-host grouping). Check first where copies currently sit (shard listing) against the awareness attributes, because the explain verdict says placement bookkeeping, not capacity, is the blocker — worked example 2's signal discipline.
   </details>

## Practice: read the panel nightly
<!-- bite: f08a992b-358a-4616-9a40-ebf6216a960a -->

1. Record health colour with assigned/unassigned counts at replicas $0$ and $1$ on the laptop; name which state is routine and why.
2. Trigger the one-node replica refusal and read its allocation-explain verdict sentence by sentence.
3. Set a slow threshold on a throwaway index, run the eight modelled-duration shapes as real searches of your own design, and count the log entries over your line.
4. Burst-write past comfort on the throwaway index and record rejections; confirm retried items converge under the same ids.

**Done when** yellow is explained as an unassigned-replica count, the refusal's deciding signal is quoted correctly, the slow count matches durations-over-threshold arithmetic, and rejected burst items land on retry with no duplicates.

## Before moving on
<!-- bite: f0e4b6c7-ae70-4d4f-b3a5-d4bcb7274b25 -->

You are ready for the next note when you can, without looking:

- read health colours as shard counts and name the routine laptop yellow;
- follow an allocation refusal to its deciding signal;
- count slow work over a stated threshold and treat pressure rejections as named protection.

**Recap:** operate by signals — health as assignments, explain verdicts naming refusals, slow logs reducing days to their expensive tail over a written threshold, pressure rejections protecting translogs and merges for idempotent retry, and ILM scoped to the log-shaped indexes it fits — modelled panel readings throughout, live cluster replies queued.

**Previous:** [[databases/engines/elasticsearch/08-backups-and-recovery|08 — Backups and Recovery]].

**Next:** [[databases/engines/elasticsearch/10-from-a-backend|10 — From a Backend]]. The search copy meets application code: keeping it in sync by dual write, outbox-adjacent relay and change-data-capture against the rebuild backstop, with REST shapes and the client choice decided aloud.

## Related
<!-- bite: 94b9171b-c835-4602-b7f8-13191ae6a081 -->

- Theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]], signals-before-dials discipline spent on this panel.
- The recovery roads the panel points to: [[databases/engines/elasticsearch/08-backups-and-recovery|08 — Backups and Recovery]].
- Subject home: [[databases/engines/elasticsearch/index|Elasticsearch]].

## About this lesson
<!-- bite: 59fc0172-bb82-4e7d-befe-1c0af0421690 -->

**Level:** Intermediate. Lesson 09 of the Elasticsearch subject. Covers cluster health colours as shard-assignment counts, allocation-explain verdicts (same-node awareness and disk watermarks named), slow-log threshold discipline with total-time ranking, indexing-pressure rejections as protection with idempotent retry, and ILM phases scoped honestly to log-shaped indexes rather than Mama Put's dish copy. Folded from the former NoSQL reference §8.4–§8.5 slices (search as a re-indexable copy; reach for a specialised engine only with measured need and operational capacity) adapted to this panel, and credited here rather than copied. **Modelled throughout, WRITTEN-NOT-RUN for clusters:** health transitions, explain sentences, slow-log counts and pressure outcomes are asserted in `scripts/diagrams/db_engines_elasticsearch.py`; live setting spellings, watermark defaults and explain payloads are queued checks on the pinned 8 line.
