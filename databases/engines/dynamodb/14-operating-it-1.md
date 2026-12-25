---
id: 5646f276-5f29-4066-9e4b-801235ab86cd
---

# Operating It 1: Throttles, Alarms and Cost

**Operating DynamoDB is watching service metrics for throttling and headroom, alarming before customers feel either, and pulling the lever the evidence names: capacity shape, key design, item size or index sparsity.**

## Before you start
<!-- bite: 83d50a1f-e5b7-4164-8d05-6d86d7b9d2e8 -->

You need:

- capacity units, provisioned against on-demand and adaptive smoothing from [[databases/engines/dynamodb/10-how-it-stores-data-1|10 — How It Stores Data 1: Capacity Units and Partitions]], with their models labelled;
- the theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]] for operating discipline in the large. This lesson teaches DynamoDB's own signals, throttle metrics, capacity alarms, Contributor Insights and cost levers, and links back instead of repeating operations theory. All signals are service-side; Local exposes none of this panel, and every trace here is modelled.

**After this lesson you will be able to:**

1. read throttle signals and consumed-against-provisioned headroom, and name the first move each one asks for;
2. cost a modelled throttling minute in abstract units and say why the constants stay unbanked;
3. use Contributor Insights naming, as a modelled top-talker count, to find hot keys by evidence;
4. recite the cost levers, on-demand against provisioned, TTL expiry and sparse GSIs, with their modelled counts.

**How to study it:** for each signal, predict the verdict before reading it, provisioned too small, key too hot, or design too fat. Models are Python over the canonical seed; alarm spellings and metric names follow the documented service shapes and are queued live.

## What operating DynamoDB is
<!-- bite: 4fb987ef-591e-4e09-b5c2-802d70ba1863 -->

The table is designed, guarded, priced in units and backed up on paper, so what do you watch at 3 a.m., and which lever do you pull first when the bill or the throttles move? The service reports per-table and per-index read and write throttle events, consumed capacity against provisioned, latency and errors; alarms sit on those metrics; Contributor Insights, a named service feature, ranks the items and partitions doing the talking. There is no slow log to tune, no vacuum to schedule and no disk to fill in your accounts, because the managed bargain of [[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]] moved those duties to the service. What remains yours is exactly the design surface this subject has been building: keys, sizes, indexes, consistency choices and the capacity shape that pays for them.

## Think of it like this
<!-- bite: 18f0a117-6e36-4bb8-81b2-66aa54bd84e2 -->

Think of the cold-store chain's head office watching a wall of lamps. A throttle lamp means the staff at a cabinet are refusing your slips faster than you may file them. A headroom lamp means the till is eating the bought allowance. Contributor Insights is the office naming, politely, which customer folders the staff touch most. You do not mend cabinets; you change how much staff you rent, how fat the folders are, and which folders exist.

**Where the picture stops working.** Lamps here are metrics with sampling, lag and moving service constants behind them, and the friendly office lends staff adaptively in ways [[databases/engines/dynamodb/12-replication-and-scaling|lesson 12]] refused to bank. The operating craft is therefore evidence-shaped: read the lamp, count the modelled excess, pull the named lever, and watch the lamp again, never quoting a smoothed constant as a promise.

## Where we stopped
<!-- bite: 4f189138-3112-4567-8b23-b09634bf08bf -->

[[databases/engines/dynamodb/13-backups-and-recovery|Lesson 13]] left copies filed and counted inside the service. This lesson watches that service breathe: throttles, headroom, top talkers and levers, every figure a labelled model over stated rates and the canonical seed.

## Terms used in this lesson
<!-- bite: bd97649b-aad6-4deb-af31-084e9561159c -->

1. **Throttle events**: These are service counts of requests refused for exceeding capacity, such as read and write throttle events per table or index. Rising above zero is the first alarm in this lesson.
2. **Consumed capacity**: This is the capacity actually used, read and write units consumed, compared against the provisioned rate where one is bought.
3. **Provisioned throughput**: This is the bought RCU and WCU per second from [[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]]. Headroom is provisioned minus consumed.
4. **Alarm**: This is an automated watch on a metric threshold, such as throttle events above zero or consumed above a stated fraction of provisioned, that summons a human or a scaling action.
5. **Contributor Insights**: This is the named service feature ranking top talkers, items and keys by access, used here as modelled top-talker counts.
6. **TTL**: This stands for time to live attribute expiry. Items carrying an expired TTL timestamp are deleted by the service over time, a storage-cost lever in section 3.

## More terms used in this lesson
<!-- bite: 80a540d3-60be-4ee2-b084-3d8035535ef3 -->

7. **Hot partition**: This is a partition receiving disproportionate traffic because its key is shared, [[databases/engines/dynamodb/12-replication-and-scaling|lesson 12]]'s modelled concentration, visible through contributor signals before it is felt as throttles.
8. **Sparse GSI cost lever**: This is the saving from index entries existing only where key attributes exist, modelled in [[databases/engines/dynamodb/06-indexes-1|lesson 06]] as $8$ entries against $18$ absent items.

## 1. Throttle signals: the lamp that speaks first
<!-- bite: ca248fc2-19cb-49a5-b8f6-c97c362a23a2 -->

Read throttle events broken out by read and write, per table and per index in the documented metric families, as the panel's first lamp. A non-zero reading is never weather to admire; it is work refused, and its shape names the lever. Demand above provisioned everywhere points at the capacity shape, section 4. Throttles concentrated while table headroom looks ample point at a hot partition, section 2's contributor evidence. Throttles on one index only point at that index's own capacity and key design, [[databases/engines/dynamodb/06-indexes-1|lesson 06]]'s separate-table consequence. The modelled minute in worked example 1, demand $14$ against bought $10$ for $60$ seconds, refuses $240$ abstract units in the trace, an arithmetic shape for sizing the alarm conversation, not an AWS constant. Burst and adaptive smoothing may absorb parts of such a minute in the service; the alarm exists so nobody has to discover which parts they absorbed from customer complaints.

## 2. Headroom, alarms and contributor evidence
<!-- bite: 30ceea2b-a6ac-4aba-91d7-d2bc47d89a88 -->

Headroom is provisioned minus consumed at the same moment, worked example 2's $10 - 8 = 2$ abstract units, and the alarm habit is to watch its approach rather than its exhaustion: consumed pinned near provisioned for an hour is a capacity decision arriving early, while consumed collapsing nightly is bought idle the on-demand argument of [[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]] should reclaim. Contributor Insights then names the talkers behind the shape: in the seed model, `DISH#1` and partition `CUSTOMER#1` each join $3$ orders, the modelled top counts of worked example 3, and a real deployment reads its own ranked list to find the celebrity order key or the over-eager status partition before redesigning it. Evidence first, lever second, is the whole operating order of this lesson.

## 3. Cost levers, each with its modelled count
<!-- bite: d3e441ce-0cd1-43b2-820c-743f219913f4 -->

Four levers, named with the counts this subject has already proved. Capacity shape: steady baselines provision, spikes go on-demand, [[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]]'s units-only argument with alarm evidence deciding the switch rather than fashion. TTL: stamp expiring items, sessions, pending-payment husks, short-lived holds, with an expiry attribute so the service deletes them over time and storage stops paying for the dead; expiry timing is per item design, never a bulk delete job. Sparse GSIs: index keys only on kinds the question serves, $8$ entries not $26$, $18$ modelled index entries never written, stored or maintained, [[databases/engines/dynamodb/06-indexes-1|lesson 06]]. Item size and consistency: lean items round to fewer blocks in [[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]]'s ceilings, and eventual reads halve read units where the question tolerates them. Each lever is a design decision with a standing count, which is why operating this engine is mostly modelling, done before the bill and before the throttle alike.

## 4. What Local cannot show you here
<!-- bite: 4a38c73d-1a31-4f41-add8-ed34ecddef79 -->

DynamoDB Local bills no units, throttles nothing, emits no CloudWatch panel and ranks no contributors. Every metric name, alarm threshold and insight ranking in this lesson is therefore the documented service shape, modelled in Python and queued for the first live run on the pinned service shapes. The discipline transfers intact: read signals before verdicts, count excess before pulling levers, and never quote [[databases/engines/dynamodb/12-replication-and-scaling|lesson 12]]'s abstract units as service constants in an incident channel.

## Check your understanding
<!-- bite: 0e79a994-dab5-4309-9acb-1c812549d6c1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f55cc06a" -->
   Throttle events rise above zero while table headroom looks ample. The likeliest named lever is?

   - [ ] Buy more provisioned rate immediately, no questions asked
   - [x] Inspect contributor evidence for a hot partition concentrating the demand
   - [ ] Enable TTL on the whole table
   - [ ] Restore from the latest backup

   <details><summary>Answer</summary>

   Contributor evidence first. Throttles beside ample headroom are the hot-partition signature of section 2, and capacity bought table-wide pays every partition for one key.
   </details>

2. <!-- q: mcq id="6b1a8871" -->
   Consumed sits at $8$ of a stated $10$ provisioned for an hour. The operating verdict is?

   - [ ] Healthy forever; $8$ is below $10$
   - [x] Headroom $2$, one fifth remaining; start the capacity conversation now
   - [ ] Throttled already, by $2$
   - [ ] Ready to move everything to on-demand tonight

   <details><summary>Answer</summary>

   Headroom $\mathbf{2}$, worked example 2. Approaching the edge on a sustained share is the alarm habit, because exhaustion arrives as customer-visible refusals.
   </details>

3. <!-- q: mcq id="4fcb06fe" -->
   Which lever removes storage cost for dead pending-payment husks by itself?

   - [ ] A sparse GSI on payments
   - [ ] Strongly consistent reads
   - [x] A TTL expiry attribute stamped at write time
   - [ ] An on-demand backup before penalties

   <details><summary>Answer</summary>

   TTL, section 3. The service deletes expired items over time, so storage stops paying for the dead without any sweeper writes from the application.
   </details>

4. <!-- q: mcq id="896399fe" -->
   In the seed model, which keys tie as top talkers at $3$ joins each?

   - [ ] `DISH#4` and `DISH#6`
   - [x] `DISH#1` and partition `CUSTOMER#1`
   - [ ] `ORDER#3` and `ORDER#7`
   - [ ] Every key, uniformly

   <details><summary>Answer</summary>

   `DISH#1` through orders $1$, $3$, $6$ and `CUSTOMER#1` through orders $1$, $2$, $8$, worked example 3. Suya is next at $2$, the modelled ranking Contributor Insights would surface.
   </details>

5. <!-- q: mcq id="4c06a5d8" -->
   What can DynamoDB Local show an operator of this lesson's panel?

   - [ ] Throttle events and consumed capacity
   - [ ] Contributor Insights rankings
   - [x] None of it; the whole panel is service-side, modelled here and queued live
   - [ ] Provisioned headroom at the same rates

   <details><summary>Answer</summary>

   None of it, section 4. Local bills nothing and emits no service panel, so the subject models the traces in Python and labels them every time.
   </details>

## Before moving on
<!-- bite: 0feeed8b-cbf0-42bf-89c5-0c456c1b5ef9 -->

You can read throttles, set alarms and pick a cost lever. **Next:** [[databases/engines/dynamodb/15-operating-it-2|15 — Operating It 2: Throttles, Alarms and Cost, Worked]], which models a throttled minute, headroom, the top talkers and the sparse-index lever.

## Related
<!-- bite: ef45d98d-adf0-4399-ab87-e96353cb73d6 -->

- Theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]].
- Capacity shapes under the signals: [[databases/engines/dynamodb/10-how-it-stores-data-1|10 — How It Stores Data 1: Capacity Units and Partitions]].
- Subject home: [[databases/engines/dynamodb/index|DynamoDB]].

## About this lesson
<!-- bite: 4ce4b4a3-e6ec-4598-ab9d-cdab4dac93c2 -->

**Level:** Intermediate. Part of the DynamoDB subject, part 1 of 2 on operating it, after [[databases/engines/dynamodb/13-backups-and-recovery|13 — Backups and Recovery]] and [[databases/35-operating-a-database-1|Operating a Database]] in the databases subject. Covers throttle-event signals, consumed-against-provisioned headroom and alarm habits, Contributor Insights as modelled top-talker ranking over the canonical seed, and cost levers with their proved counts: provisioned against on-demand units from [[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]], TTL expiry, sparse GSIs saving $18$ modelled entries, and lean items under [[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]]'s ceilings. The eventual-consistency slice folded from the former NoSQL reference §8.4 is credited in plain text rather than linked because that file is deleted at merge, with the correction carried in-lesson that operating signals decide consistency and capacity per read and per table, rather than eventual being an engine fate. Written-not-run throughout: no Local image was present locally, nothing was pulled, Local emits no metrics panel, alarm and metric spellings follow the documented service shapes, burst and adaptive constants are refused as unbanked, and every trace is Python-modelled in `scripts/diagrams/db_engines_dynamodb.py` and asserted before drawing.
