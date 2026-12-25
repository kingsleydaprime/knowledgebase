---
id: 7e676754-2745-4ac4-a1ae-8f3c6dfe84fe
---

# Operating It 2: Throttles, Alarms and Cost, Worked

**Throttles, alarms and cost in DynamoDB can each be read as numbers: request rates against capacity, alarm thresholds, and a monthly bill.**

## Before you start
<!-- bite: 4f530914-ed98-42f5-9397-16fa292cc818 -->

You should have read [[databases/engines/dynamodb/14-operating-it-1|14 — Operating It 1: Throttles, Alarms and Cost]], which covered throttle signals, headroom and alarms, cost levers, and what DynamoDB Local cannot show. This lesson carries straight on from it.

## What the operating numbers are
<!-- bite: 8809b004-7eb6-401c-83b0-c85d77682d99 -->

Operating It 1 gave you throttles, alarms and cost levers. What do they look like in numbers?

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

**Knowns:** modelled base items $26$. `ByStatus` carries entries for the $8$ order items only, [[databases/engines/dynamodb/06-indexes-1|lesson 06]].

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
3. **Banking adaptive smoothing in the alarm maths.** [[databases/engines/dynamodb/12-replication-and-scaling|Lesson 12]]'s excess trace excludes it deliberately. A design that needs the borrowing to land is a design scheduled to throttle.
4. **TTL as a delete job in disguise.** Stamp expiry at write time per item kind. A periodic sweeper reintroduces scan-shaped writes the service attribute exists to replace.
5. **Dense indexes by reflex.** Putting index keys on every item kind grows entries from $8$ toward $26$ in the model, paid on every write forever, [[databases/engines/dynamodb/06-indexes-1|lesson 06]]'s bill restated as an operating leak.
6. **Quoting modelled units as service constants.** Abstract rates in this lesson size alarm conversations. Real thresholds arrive with the first live panel, queued below.

## Limits: where this panel bends
<!-- bite: d3a85bd3-8c7a-4bf0-8f9e-64d40f397e98 -->

- **No live panel stands behind these pages.** Metric families, alarm shapes and Contributor Insights ranking are documented service shapes; Local emits none of them, and every trace is Python-modelled and labelled.
- **Smoothing constants move.** Burst and adaptive behaviour may absorb modelled excess in a real minute or not; the operating habit taught here survives either way because it watches outcomes, throttles and headroom, not promised windows.
- **On-demand spikes have their own ceilings.** Section 3's lever buys shape flexibility, not infinity; a launch-day ramp meets service limits of its own, first-live-run territory before a launch depends on it.
- **Contributor Insights names talkers, not causes.** The ranking starts the redesign conversation; the key design that silences a top talker is [[databases/engines/dynamodb/02-modelling-the-data-1|lesson 02]] work revisited with evidence.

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
<!-- bite: d50a187e-7847-49df-8e89-8f95590d60dc -->

You are ready for the next note when you can, without looking:

- recite throttle, headroom and contributor signals in alarm order;
- price one modelled throttled minute by excess times duration;
- name the four cost levers with their modelled counts.

**Recap:** watch throttles above zero, headroom as a shrinking fraction, and contributor rankings for hot keys; pull capacity shape, TTL, sparsity or size levers by evidence. The panel is service-side, the discipline is portable, and Local shows none of it.

**Previous:** [[databases/engines/dynamodb/14-operating-it-1|14 — Operating It 1: Throttles, Alarms and Cost]].

**Next:** [[databases/engines/dynamodb/16-from-a-backend-1|16 — From a Backend 1: The Client, Idempotency and Streams]]. The whole subject meets application code: SDK v3 command shapes, idempotent writes, a stream consumer and endpoint configuration, all labelled written-not-run and queued live.

## Related
<!-- bite: 32a07398-b38b-4fcb-9e22-ca417d9b3267 -->
- Previous: [[databases/engines/dynamodb/14-operating-it-1|14 — Operating It 1: Throttles, Alarms and Cost]] — throttle signals, headroom and alarms, cost levers, and what DynamoDB Local cannot show.

- Theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]].
- Capacity shapes under the signals: [[databases/engines/dynamodb/10-how-it-stores-data-1|10 — How It Stores Data 1: Capacity Units and Partitions]].
- Subject home: [[databases/engines/dynamodb/index|DynamoDB]].

## About this lesson
<!-- bite: 7ae18e15-a256-44ca-8574-4d2db6fc4296 -->

**Level:** Intermediate. Part of the DynamoDB subject, part 2 of 2 on operating it, after [[databases/engines/dynamodb/13-backups-and-recovery|13 — Backups and Recovery]] and [[databases/35-operating-a-database-1|Operating a Database]] in the databases subject. Covers throttle-event signals, consumed-against-provisioned headroom and alarm habits, Contributor Insights as modelled top-talker ranking over the canonical seed, and cost levers with their proved counts: provisioned against on-demand units from [[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]], TTL expiry, sparse GSIs saving $18$ modelled entries, and lean items under [[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]]'s ceilings. The eventual-consistency slice folded from the former NoSQL reference §8.4 is credited in plain text rather than linked because that file is deleted at merge, with the correction carried in-lesson that operating signals decide consistency and capacity per read and per table, rather than eventual being an engine fate. Written-not-run throughout: no Local image was present locally, nothing was pulled, Local emits no metrics panel, alarm and metric spellings follow the documented service shapes, burst and adaptive constants are refused as unbanked, and every trace is Python-modelled in `scripts/diagrams/db_engines_dynamodb.py` and asserted before drawing.
