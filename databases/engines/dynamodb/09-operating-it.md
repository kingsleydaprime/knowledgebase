---
id: 5646f276-5f29-4066-9e4b-801235ab86cd
---

# Operating It

**Operating DynamoDB is watching service metrics for throttling and headroom, alarming before customers feel either, and pulling the lever the evidence names: capacity shape, key design, item size or index sparsity.**

## Before you start
<!-- bite: 83d50a1f-e5b7-4164-8d05-6d86d7b9d2e8 -->

You need:

- capacity units, provisioned against on-demand and adaptive smoothing from [[databases/engines/dynamodb/06-how-it-stores-data|06 — How It Stores Data]], with their models labelled;
- the theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]] for operating discipline in the large. This lesson teaches DynamoDB's own signals, throttle metrics, capacity alarms, Contributor Insights and cost levers, and links back instead of repeating operations theory. All signals are service-side; Local exposes none of this panel, and every trace here is modelled.

**After this lesson you will be able to:**

1. read throttle signals and consumed-against-provisioned headroom, and name the first move each one asks for;
2. cost a modelled throttling minute in abstract units and say why the constants stay unbanked;
3. use Contributor Insights naming, as a modelled top-talker count, to find hot keys by evidence;
4. recite the cost levers, on-demand against provisioned, TTL expiry and sparse GSIs, with their modelled counts.

**How to study it:** for each signal, predict the verdict before reading it, provisioned too small, key too hot, or design too fat. Models are Python over the canonical seed; alarm spellings and metric names follow the documented service shapes and are queued live.

## What operating DynamoDB is
<!-- bite: 4fb987ef-591e-4e09-b5c2-802d70ba1863 -->

The table is designed, guarded, priced in units and backed up on paper, so what do you watch at 3 a.m., and which lever do you pull first when the bill or the throttles move? The service reports per-table and per-index read and write throttle events, consumed capacity against provisioned, latency and errors; alarms sit on those metrics; Contributor Insights, a named service feature, ranks the items and partitions doing the talking. There is no slow log to tune, no vacuum to schedule and no disk to fill in your accounts, because the managed bargain of lesson 06 moved those duties to the service. What remains yours is exactly the design surface this subject has been building: keys, sizes, indexes, consistency choices and the capacity shape that pays for them.

## Think of it like this
<!-- bite: 18f0a117-6e36-4bb8-81b2-66aa54bd84e2 -->

Think of the cold-store chain's head office watching a wall of lamps. A throttle lamp means the staff at a cabinet are refusing your slips faster than you may file them. A headroom lamp means the till is eating the bought allowance. Contributor Insights is the office naming, politely, which customer folders the staff touch most. You do not mend cabinets; you change how much staff you rent, how fat the folders are, and which folders exist.

**Where the picture stops working.** Lamps here are metrics with sampling, lag and moving service constants behind them, and the friendly office lends staff adaptively in ways lesson 07 refused to bank. The operating craft is therefore evidence-shaped: read the lamp, count the modelled excess, pull the named lever, and watch the lamp again, never quoting a smoothed constant as a promise.

## Where we stopped
<!-- bite: 4f189138-3112-4567-8b23-b09634bf08bf -->

Lesson 08 left copies filed and counted inside the service. This lesson watches that service breathe: throttles, headroom, top talkers and levers, every figure a labelled model over stated rates and the canonical seed.

## Terms used in this lesson
<!-- bite: bd97649b-aad6-4deb-af31-084e9561159c -->

1. **Throttle events**: These are service counts of requests refused for exceeding capacity, such as read and write throttle events per table or index. Rising above zero is the first alarm in this lesson.
2. **Consumed capacity**: This is the capacity actually used, read and write units consumed, compared against the provisioned rate where one is bought.
3. **Provisioned throughput**: This is the bought RCU and WCU per second from lesson 06. Headroom is provisioned minus consumed.
4. **Alarm**: This is an automated watch on a metric threshold, such as throttle events above zero or consumed above a stated fraction of provisioned, that summons a human or a scaling action.
5. **Contributor Insights**: This is the named service feature ranking top talkers, items and keys by access, used here as modelled top-talker counts.
6. **TTL**: This stands for time to live attribute expiry. Items carrying an expired TTL timestamp are deleted by the service over time, a storage-cost lever in section 3.

## More terms used in this lesson
<!-- bite: 80a540d3-60be-4ee2-b084-3d8035535ef3 -->

7. **Hot partition**: This is a partition receiving disproportionate traffic because its key is shared, lesson 07's modelled concentration, visible through contributor signals before it is felt as throttles.
8. **Sparse GSI cost lever**: This is the saving from index entries existing only where key attributes exist, modelled in lesson 04 as $8$ entries against $18$ absent items.

## 1. Throttle signals: the lamp that speaks first
<!-- bite: ca248fc2-19cb-49a5-b8f6-c97c362a23a2 -->

Read throttle events broken out by read and write, per table and per index in the documented metric families, as the panel's first lamp. A non-zero reading is never weather to admire; it is work refused, and its shape names the lever. Demand above provisioned everywhere points at the capacity shape, section 4. Throttles concentrated while table headroom looks ample point at a hot partition, section 2's contributor evidence. Throttles on one index only point at that index's own capacity and key design, lesson 04's separate-table consequence. The modelled minute in worked example 1, demand $14$ against bought $10$ for $60$ seconds, refuses $240$ abstract units in the trace, an arithmetic shape for sizing the alarm conversation, not an AWS constant. Burst and adaptive smoothing may absorb parts of such a minute in the service; the alarm exists so nobody has to discover which parts they absorbed from customer complaints.

## 2. Headroom, alarms and contributor evidence
<!-- bite: 30ceea2b-a6ac-4aba-91d7-d2bc47d89a88 -->

Headroom is provisioned minus consumed at the same moment, worked example 2's $10 - 8 = 2$ abstract units, and the alarm habit is to watch its approach rather than its exhaustion: consumed pinned near provisioned for an hour is a capacity decision arriving early, while consumed collapsing nightly is bought idle the on-demand argument of lesson 06 should reclaim. Contributor Insights then names the talkers behind the shape: in the seed model, `DISH#1` and partition `CUSTOMER#1` each join $3$ orders, the modelled top counts of worked example 3, and a real deployment reads its own ranked list to find the celebrity order key or the over-eager status partition before redesigning it. Evidence first, lever second, is the whole operating order of this lesson.

## 3. Cost levers, each with its modelled count
<!-- bite: d3e441ce-0cd1-43b2-820c-743f219913f4 -->

Four levers, named with the counts this subject has already proved. Capacity shape: steady baselines provision, spikes go on-demand, lesson 06's units-only argument with alarm evidence deciding the switch rather than fashion. TTL: stamp expiring items, sessions, pending-payment husks, short-lived holds, with an expiry attribute so the service deletes them over time and storage stops paying for the dead; expiry timing is per item design, never a bulk delete job. Sparse GSIs: index keys only on kinds the question serves, $8$ entries not $26$, $18$ modelled index entries never written, stored or maintained, lesson 04. Item size and consistency: lean items round to fewer blocks in lesson 06's ceilings, and eventual reads halve read units where the question tolerates them. Each lever is a design decision with a standing count, which is why operating this engine is mostly modelling, done before the bill and before the throttle alike.

## 4. What Local cannot show you here
<!-- bite: 4a38c73d-1a31-4f41-add8-ed34ecddef79 -->

DynamoDB Local bills no units, throttles nothing, emits no CloudWatch panel and ranks no contributors. Every metric name, alarm threshold and insight ranking in this lesson is therefore the documented service shape, modelled in Python and queued for the first live run on the pinned service shapes. The discipline transfers intact: read signals before verdicts, count excess before pulling levers, and never quote lesson 07's abstract units as service constants in an incident channel.

## Worked example 1: one throttled minute, modelled
<!-- bite: d81ac1ac-e7e5-41ad-9d10-bffda10d0d7e -->

**Formula.** Modelled throttled units $=$ excess rate $\times$ duration, excess $=$ demand $-$ provisioned, in abstract units per second.

**Knowns:** stated modelled demand $14$ abstract units per second, provisioned $10$, duration $60$ seconds. Burst and adaptive effects are deliberately excluded from the trace and named as smoothing that a real service may add.

**Want:** excess rate and throttled units $= ?$

## Worked example 1 continued: one throttled minute, modelled
<!-- bite: 17fc1965-ce7e-4e63-812a-249df0cddd7f -->

**Put in the values:**

$$\begin{aligned}
\text{excess} &= 14 - 10 &&\text{subtract provisioned from demand} \\
&= 4 &&\text{abstract units per second} \\
\text{throttled} &= 4 \times 60 &&\text{multiply by the minute} \\
&= 240 &&\text{abstract units refused in the model}
\end{aligned}$$

The trace refuses $\mathbf{240}$ abstract units in the minute. Read it as the alarm's sizing arithmetic: a throttle lamp sustained at this modelled excess refuses a quarter-thousand units an hour's conversation compressed into a minute, $240 \times 60 = \mathbf{14400}$ if sustained, which is why the lamp gets an alarm and not a weekly glance.

![Throttle signal table and modelled excess of 4 units per second over 60 seconds.](images/dy-09-throttle-signals.svg)

## Worked example 2: headroom before exhaustion
<!-- bite: 5af5e38d-2a4a-4d0d-99b7-dd563ad6afea -->

**Formula.** Headroom $=$ provisioned $-$ consumed, at the same moment, in the stated model rates.

**Knowns:** stated provisioned $10$ abstract units per second. Stated consumed $8$ at the reading moment.

**Want:** headroom $= ?$

## Worked example 2 continued: headroom before exhaustion
<!-- bite: 930c5c10-6fcd-4730-a82a-f4a2567c611a -->

**Put in the values:**

$$\begin{aligned}
\text{headroom} &= 10 - 8 &&\text{subtract consumed from provisioned} \\
&= 2 &&\text{abstract units per second}
\end{aligned}$$

Headroom is $\mathbf{2}$ abstract units per second, one fifth of the bought rate, $2 \div 10 = 0.2$ in the model, close enough to the edge that the alarm conversation starts now rather than at zero. The fraction, not the absolute $2$, is the portable habit: every table watches its own consumed share approaching its bought share.

![Provisioned headroom modelled as provisioned 10, consumed 8 and headroom 2.](images/dy-09-capacity-headroom.svg)

## Worked example 3: top talkers by modelled joins
<!-- bite: 523fe8ac-f766-49f0-a1d8-5339379feab2 -->

**Formula.** Modelled accesses for a key $=$ seed orders joining that key.

**Knowns:** `DISH#1` joins orders $1$, $3$, $6$. Partition `CUSTOMER#1` joins orders $1$, $2$, $8$. The next dish by this count, `DISH#4` Suya, joins orders $2$ and $7$.

**Want:** the top modelled counts $= ?$

## Worked example 3 continued: top talkers by modelled joins
<!-- bite: ae5da6fb-2027-4668-b2bf-52048b2b312c -->

**Put in the values:**

$$\begin{aligned}
\text{DISH\#1} &= 3 &&\text{orders 1, 3, 6} \\
\text{CUSTOMER\#1} &= 3 &&\text{orders 1, 2, 8} \\
\text{DISH\#4 next} &= 2 &&\text{orders 2, 7}
\end{aligned}$$

The modelled top talkers tie at $\mathbf{3}$ joins each, `DISH#1` and `CUSTOMER#1`, with Suya next at $\mathbf{2}$. Contributor Insights in the service ranks real access the same way, by counted talkers, which is the evidence that separates a hot key worth redesigning from a hot minute worth only capacity. At seed scale both tie harmlessly; at lunch scale the tie-breaker is the incident.

![Contributor Insights modelled top talkers DISH#1 and CUSTOMER#1 at three joins each.](images/dy-09-contributor-insights.svg)

## Worked example 4: the sparse lever, counted
<!-- bite: 02f4fb45-baa6-458b-863d-ec5dbdf03a54 -->

**Formula.** Index entries avoided by sparsity $=$ base items $-$ items carrying the index keys.

**Knowns:** modelled base items $26$. `ByStatus` carries entries for the $8$ order items only, lesson 04.

**Want:** entries present and avoided $= ?$

## Worked example 4 continued: the sparse lever, counted
<!-- bite: eb351c22-f54d-4916-b594-a77c5f928b94 -->

**Put in the values:**

$$\begin{aligned}
\text{present} &= 8 &&\text{order entries} \\
\text{avoided} &= 26 - 8 &&\text{subtract from base items} \\
&= 18 &&\text{modelled entries never maintained}
\end{aligned}$$

Sparsity keeps $\mathbf{8}$ modelled entries and avoids $\mathbf{18}$, every avoided entry a write never tripled, a unit never rounded, an index item never stored. Price the lever in entries before pricing it in currency: $18$ avoided entries per seed-shaped table is the standing argument, and TTL plus capacity shape join it in the same ledger.

![Cost levers priced in modelled counts led by the sparse GSI saving 18 entries.](images/dy-09-cost-levers.svg)

## Common pitfalls
<!-- bite: 85ac1be2-4aa3-4377-8076-b781f079a9fb -->

1. **Alarm velocity, not existence.** A throttle lamp checked weekly is an archaeology tool. Alarm on throttles above zero and consumed share approaching provisioned, worked examples 1 and 2 at stated thresholds.
2. **Pulling capacity for a hot key.** If one partition talks $3$ modelled times the next, buying table-wide rate pays every partition for one key's behaviour. Contributor evidence first, lever second.
3. **Banking adaptive smoothing in the alarm maths.** Lesson 07's excess trace excludes it deliberately. A design that needs the borrowing to land is a design scheduled to throttle.
4. **TTL as a delete job in disguise.** Stamp expiry at write time per item kind. A periodic sweeper reintroduces scan-shaped writes the service attribute exists to replace.
5. **Dense indexes by reflex.** Putting index keys on every item kind grows entries from $8$ toward $26$ in the model, paid on every write forever, lesson 04's bill restated as an operating leak.
6. **Quoting modelled units as service constants.** Abstract rates in this lesson size alarm conversations. Real thresholds arrive with the first live panel, queued below.

## Limits: where this panel bends
<!-- bite: d3a85bd3-8c7a-4bf0-8f9e-64d40f397e98 -->

- **No live panel stands behind these pages.** Metric families, alarm shapes and Contributor Insights ranking are documented service shapes; Local emits none of them, and every trace is Python-modelled and labelled.
- **Smoothing constants move.** Burst and adaptive behaviour may absorb modelled excess in a real minute or not; the operating habit taught here survives either way because it watches outcomes, throttles and headroom, not promised windows.
- **On-demand spikes have their own ceilings.** Section 3's lever buys shape flexibility, not infinity; a launch-day ramp meets service limits of its own, first-live-run territory before a launch depends on it.
- **Contributor Insights names talkers, not causes.** The ranking starts the redesign conversation; the key design that silences a top talker is lesson 02 work revisited with evidence.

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

## Check your understanding: worked problems
<!-- bite: e6b192e1-7358-4c7a-a02d-648c8209f310 -->

Fresh stated rates, same alarm arithmetic. All modelled in abstract units.

1. <!-- q: exact id="49863b70" answer="240" -->
   Demand runs $4$ abstract units per second above provisioned for $60$ seconds in the model. How many units are throttled in the trace?

   <details><summary>Answer</summary>

   240: $4 \times 60 = \mathbf{240}$ abstract units, worked example 1. Smoothing is excluded from the trace by design and named in the lesson.
   </details>

2. <!-- q: exact id="4e53f722" answer="20" -->
   Provisioned is $50$ abstract units per second and consumed reads $30$ at the same moment in the model. What is the headroom?

   <details><summary>Answer</summary>

   20: $50 - 30 = \mathbf{20}$ abstract units per second, worked example 2 at calmer rates.
   </details>

3. <!-- q: open id="ec8112bf" -->
   A top-talker list for a bigger modelled day reads: one order key $40$ joins, next key $5$ joins. State the verdict and first lever.

   <details><summary>Answer</summary>

   Model answer: the $40$-join key is a hot partition by evidence, $40 \div 5 = 8$ times the next talker in this trace; first lever is key redesign for that pattern, with capacity bought only if the whole table's headroom also goes, sections 1 and 2, worked example 3's ranking read at incident scale.
   </details>

4. <!-- q: open id="11578bb3" -->
   A dense-index proposal would put `ByStatus` keys on all $26$ modelled items. State present entries under sparse and dense designs, and the avoided count.

   <details><summary>Answer</summary>

   Model answer: sparse present $\mathbf{8}$, dense present $\mathbf{26}$, avoided by sparsity $26 - 8 = \mathbf{18}$ entries never maintained, worked example 4. The dense proposal pays those $18$ on writes forever for questions no pattern asks.
   </details>

## Practice: read the modelled panel
<!-- bite: 978a0275-f733-47ab-879b-173c0468762c -->

1. From a stated demand and provisioned pair you invent, compute one throttled minute and one sustained hour in abstract units, labelling the smoothing exclusion.
2. State headroom and its fraction for consumed $36$ of provisioned $40$ in a fresh model, and write the alarm sentence it deserves.
3. Rank the seed's keys by modelled joins and name the top tie and the next key.
4. For Mama Put, write the four cost levers as one ledger row each: lever, modelled count, first evidence that would pull it.

**Done when** every rate carries the word abstract or modelled, headroom is stated as a subtraction and a fraction, the top tie names its orders, and no service constant appears anywhere in your notes.

## Before moving on
<!-- bite: 0feeed8b-cbf0-42bf-89c5-0c456c1b5ef9 -->

You are ready for the next note when you can, without looking:

- recite throttle, headroom and contributor signals in alarm order;
- price one modelled throttled minute by excess times duration;
- name the four cost levers with their modelled counts.

**Recap:** watch throttles above zero, headroom as a shrinking fraction, and contributor rankings for hot keys; pull capacity shape, TTL, sparsity or size levers by evidence. The panel is service-side, the discipline is portable, and Local shows none of it.

**Previous:** [[databases/engines/dynamodb/08-backups-and-recovery|08 — Backups and Recovery]].

**Next:** [[databases/engines/dynamodb/10-from-a-backend|10 — From a Backend]]. The whole subject meets application code: SDK v3 command shapes, idempotent writes, a stream consumer and endpoint configuration, all labelled written-not-run and queued live.

## Related
<!-- bite: ef45d98d-adf0-4399-ab87-e96353cb73d6 -->

- Theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]].
- Capacity shapes under the signals: [[databases/engines/dynamodb/06-how-it-stores-data|06 — How It Stores Data]].
- Subject home: [[databases/engines/dynamodb/index|DynamoDB]].

## About this lesson
<!-- bite: 4ce4b4a3-e6ec-4598-ab9d-cdab4dac93c2 -->

**Level:** Intermediate. Lesson 09 of the DynamoDB subject, after [[databases/engines/dynamodb/08-backups-and-recovery|08 — Backups and Recovery]] and [[databases/35-operating-a-database-1|Operating a Database]] in the databases subject. Covers throttle-event signals, consumed-against-provisioned headroom and alarm habits, Contributor Insights as modelled top-talker ranking over the canonical seed, and cost levers with their proved counts: provisioned against on-demand units from lesson 06, TTL expiry, sparse GSIs saving $18$ modelled entries, and lean items under lesson 06's ceilings. The eventual-consistency slice folded from the former NoSQL reference §8.4 is credited in plain text rather than linked because that file is deleted at merge, with the correction carried in-lesson that operating signals decide consistency and capacity per read and per table, rather than eventual being an engine fate. Written-not-run throughout: no Local image was present locally, nothing was pulled, Local emits no metrics panel, alarm and metric spellings follow the documented service shapes, burst and adaptive constants are refused as unbanked, and every trace is Python-modelled in `scripts/diagrams/db_engines_dynamodb.py` and asserted before drawing.
