---
id: 08147c59-b715-45d2-810e-b215a951c486
---

# Operating It 1: Health, Allocation, Slow Log and ILM

**Operating Elasticsearch is reading a small panel of named signals — health colour, shard assignment reasons, slow-log entries, indexing-pressure counters — and acting on the signal's own words instead of turning dials on suspicion.**

## Before you start
<!-- bite: e4fc3717-9bec-4774-a7d3-b4623e402986 -->

You need:

- the health probe of lesson 01, the allocation story of lesson 11 and the rebuild drill of lesson 12;
- the theory counterpart first: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]] owns operating discipline in the large — signals before dials, budgets before incidents. This lesson teaches Elasticsearch's own panel: health colours as shard counts, allocation explanation, slow-log thresholds, indexing pressure, and lifecycle policies named for the indexes they fit. It links back instead of re-teaching the discipline.

**After this lesson you will be able to:**

1. read cluster health colours as assigned/unassigned shard counts and name the laptop-normal yellow;
2. use the allocation-explain signal to name why a shard copy refuses placement;
3. set a slow-search threshold mindset: count modelled searches over it, and rank by total time;
4. weather indexing pressure by reading rejections as protection, and place ILM where log-shaped indexes belong — not on Mama Put dishes.

**How to study it:** no cluster was run for this subject, so every panel reading below is a modelled count or a written shape, asserted in `scripts/diagrams/db_engines_elasticsearch.py` where numeric. Signals first, dials last — that order is the lesson.

## What operating Elasticsearch is
<!-- bite: 2082b652-04f7-40f9-946e-b933a5ce143a -->

The cluster is green at lunch and yellow at midnight, searches slow down, and a replica will not place, so which signals do you read first — and which dial do you refuse to touch? The panel's colours are counts: green when every primary and replica shard copy is assigned, yellow when a replica waits unassigned (the normal one-node laptop state when replicas are requested), red when a primary is unassigned or lost and its documents are unavailable. Allocation explain turns a waiting copy's refusal into a sentence naming the deciding signal — same-node awareness, disk watermark, no eligible node. The slow log records searches and index operations over a stated threshold instead of recording everything. Indexing pressure answers overload with backoff rejections the client retries idempotently (lessons 08 and 15), protecting translogs and merges from the burst. ILM (index lifecycle management) phases rollover, storage tier and deletion for indexes shaped like logs.

Mama Put's dishes index touches each signal at teaching scale: green on the laptop at zero replicas, yellow as a deliberate lesson when replicas are requested, red only in drills where a primary is taken away, slow logs counting modelled searches over a stated line. The discipline is the same at any scale; the numbers here stay countable.

## Think of it like this
<!-- bite: 43521d29-d867-4683-9db0-d779a27dd0f4 -->

Think of the shop's morning board. Green chalk means every section of the menu binder and its photocopy are shelved and serving. Yellow means a photocopy is waiting for shelf space that does not exist yet — annoying, not dangerous, and on a one-shop day it is honest arithmetic. Red means an original section is missing from every shelf. When a photocopy will not shelve, the board carries the shelf clerk's note naming the reason ("would duplicate the original's shelf", "shelf full past the red line") instead of leaving you to guess. The slow-ticket spike turns over the day's worst tickets above an agreed minute-count, never the whole day's tickets.

**Where the picture stops working.** A real board is polled by systems, watermarks bite automatically instead of waiting for a clerk, and pressure rejections bounce work back to clients queueing retries. The picture's one durable rule survives intact: read the note the board itself wrote — explain signals, thresholds, counters — before touching anything.

## Where we stopped
<!-- bite: ffa21003-b4d8-499c-a64f-1e95b6978470 -->

Lesson 12 ended with recovery drilled both ways and verification counts green. The index is healthy on paper and recoverable by drill. This lesson operates it: the panel read nightly, before anything is wrong.

## Terms used in this lesson
<!-- bite: c1cc97a8-c925-43cd-af39-58bffcc24016 -->

1. **Cluster health**: This is the colour summary (`status` in the health probe) over assigned and unassigned shard copies: green all assigned, yellow a replica unassigned, red a primary unassigned or lost.
2. **Allocation explain**: This is the per-shard placement verdict signal (`_cluster/allocation/explain` in written shape) naming the deciding reason a copy is assigned where it is or refused everywhere.
3. **Slow log**: This is the append-only record of searches and operations exceeding a stated duration threshold in the index logging settings, read to find expensive shapes instead of all shapes.
4. **Indexing pressure**: This is the node's overload protection: tracked write load (translog and merge pressure among its signals) triggers backoff rejections clients retry, instead of the node collapsing under a burst.
5. **Disk watermark**: This is the usage threshold past which a node stops accepting new shard copies and, at the flood stage, relocates copies away — placement refusals lesson 13 reads by name.
6. **ILM phase**: This is one stage of an index lifecycle policy — hot, warm, cold, frozen, delete — with rollover and tier actions between them, built for log-shaped indexes (below).

## 1. Health colours are shard counts
<!-- bite: a4c31fc3-bc2f-4ce2-8192-c2256f05ae55 -->

Read the colour as arithmetic before reading it as mood. The laptop mapping (lesson 02: one primary, zero replicas, one node) sits green while its single primary is assigned. Request one replica on that node and the same cluster reads yellow — one replica copy unassigned, waiting for a second node — with every document still serving from the primary. Remove the primary's node in a drill (or never assign it) and the colour goes red: documents in that shard are unavailable until a replica promotes or a restore/rebuild (lesson 12) recreates them. The written probe is lesson 01's health read, now interpreted: `status`, assigned and unassigned counts, node counts, in that order of suspicion.

## 2. Allocation explain: refusals with names
<!-- bite: 7dced931-334b-471a-a7f5-b20e58682d5a -->

For any unassigned or unexpectedly placed copy, the allocation-explain request asks the cluster to justify itself shard by shard. Modelled verdicts name three recurring signals. Same-node awareness: a node already holding a copy of the shard is refused, so on one node the replica's verdict is NO everywhere — lesson 11's yellow, explained. Disk watermark: a node above the flood-stage line is refused new copies, and may shed existing ones — full shelves refuse photocopies. No eligible node: version, role or availability filters leave zero candidates. In each case the signal replaces guessing: the fix follows the named reason (add a node, free disk, correct roles), never a blind dial-turn.

```sh
GET /_cluster/allocation/explain
{ "index": "dishes", "shard": 0, "primary": false }
```

## 3. Slow log: thresholds rank work, totals rank shapes
<!-- bite: 90d38a8c-ddf3-4d55-8bc6-cfeb0c21522b -->

The slow log records searches (and, in its sibling settings, index operations) whose duration meets a stated threshold — a written setting family named `index.search.slowlog.threshold.query.warn` in the written shape, its live default and units a queued check. The operating move is counting over the line and ranking by total time: eight modelled searches with two over $100$ ms totalling $380$ ms name the expensive tail without drowning in the six ordinary ones, and across many days the shape with the largest total (calls $\times$ duration) outranks the single slowest call, exactly the total-time discipline of the other engine subjects. Move the threshold and the count moves mechanically; the threshold is a reporting choice, written where the team agrees it, never discovered mid-incident.

## 4. Indexing pressure: rejections as protection
<!-- bite: 61554763-6b33-4c1d-92e4-3559e6a297a5 -->

Under a write burst the node tracks pressure from its translogs and merges among other signals and, past its limits, rejects new indexing work with backoff signals the client library reads as retry-me. Modelled: $10$ bulk requests arrive, $8$ land, $2$ are rejected for idempotent retry under the same document ids (lesson 15's sync writes are built for exactly this). The rejection is the cluster protecting the durability and merge machinery of lesson 10 from being drowned by the burst itself. Operators read rejection counts as a load signal (burst too big, merges behind, nodes too few) and size bursts down; silently dropping writes would be the failure, and rejections-with-names are its opposite.

## 5. ILM: lifecycle policies for log-shaped indexes
<!-- bite: 08defd13-c41a-4a10-8d64-d424b777502f -->

ILM manages indexes by phase: hot (actively written and searched), warm (read-only on cheaper storage), cold and frozen (rarely read, cheapest tiers), delete (aged out by policy) — with rollover by age or size cutting new indexes as old ones move down the phases. This is the right machinery for append-only log indexes, where data is born hot, cools predictably and dies on schedule, and it is named here at exactly that scope. Mama Put's dishes index is none of those things: a small mutable copy, updated by sync and rebuilt from PostgreSQL (lesson 12) whenever it doubts itself. Applying ILM theatre to six dish documents would be operational cosplay; the honest operating note is that log-shaped indexes elsewhere in the estate get policies, and the dish index gets rebuilds.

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
   - [x] Wrong tool shape: ILM fits append-only cooling logs; the mutable rebuildable dish copy gets rebuild drills (lesson 12) instead
   - [ ] Fine because all indexes cool eventually
   - [ ] Only workable with $5$ shards

   <details><summary>Answer</summary>

   Scoped machinery (section 5, worked example 5): lifecycle phases serve born-hot-cooling-dying data. Dish documents are updated in place and rebuilt from the record; that is their lifecycle.
   </details>

## Before moving on
<!-- bite: 930f2739-dd0e-41b0-af17-b57d78a248f4 -->

You can read cluster health, ask why a shard is unassigned, use the slow log and write an ILM policy. **Next:** [[databases/engines/elasticsearch/14-operating-it-2|14 — Operating It 2: Health, Allocation, Slow Log and ILM, Worked]], which reads each one on numbers: colours, a refusal, slow searches, bounced bursts and lifecycle phases.

## Related
<!-- bite: 3c4b96b3-5dbc-4fdf-bbaf-abcee0ac455f -->

- Theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]], signals-before-dials discipline spent on this panel.
- The recovery roads the panel points to: [[databases/engines/elasticsearch/12-backups-and-recovery|12 — Backups and Recovery]].
- Subject home: [[databases/engines/elasticsearch/index|Elasticsearch]].

## About this lesson
<!-- bite: c173cb47-b967-4568-8325-a8b8f7671d98 -->

**Level:** Intermediate. Lesson 13 of the Elasticsearch subject, part 1 of 2 on operating it. Covers cluster health colours as shard-assignment counts, allocation-explain verdicts (same-node awareness and disk watermarks named), slow-log threshold discipline with total-time ranking, indexing-pressure rejections as protection with idempotent retry, and ILM phases scoped honestly to log-shaped indexes rather than Mama Put's dish copy. Folded from the former NoSQL reference §8.4–§8.5 slices (search as a re-indexable copy; reach for a specialised engine only with measured need and operational capacity) adapted to this panel, and credited here rather than copied. **Modelled throughout, WRITTEN-NOT-RUN for clusters:** health transitions, explain sentences, slow-log counts and pressure outcomes are asserted in `scripts/diagrams/db_engines_elasticsearch.py`; live setting spellings, watermark defaults and explain payloads are queued checks on the pinned 8 line.
