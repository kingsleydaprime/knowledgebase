---
id: c1d72e9f-ca0a-429a-8cc9-378a34c29968
---

# Sequencing and Gantt Charts

**Sequencing decides the order in which waiting jobs are processed: priority rules such as shortest processing time and earliest due date do it at one machine, Johnson's rule does it optimally for two machines in series, and a Gantt chart draws the result against time.**

## Before you start
<!-- bite: 7d9c83af-a505-4c00-a380-1d3a0ff9a089 -->

You should have worked through [[production-planning-and-inventory-control/03-routing-loading-and-scheduling|Routing, Loading and Scheduling]] and [[production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection|Dispatching, Follow-up and Inspection]].

After this lesson you will be able to:

1. state the common priority rules (FCFS, SPT, EDD, CR, slack);
2. compute flow time and lateness for a sequence and compare rules;
3. apply Johnson's rule to two machines and find the makespan;
4. draw and read a Gantt chart, and give its limitations.

## What sequencing is
<!-- bite: 9d9f36df-2553-4403-bfa5-033e3bd9c3bc -->

When several jobs wait for the same machine, someone must decide which goes first. **Sequencing** is that decision. Its measures:

- **flow time** of a job: the time from now until it is finished;
- **lateness** (tardiness): how far past its due date it finishes, or zero if on time;
- **makespan**: the time until the last job is finished.

## Think of it like this
<!-- bite: a3072478-9418-45e8-9cf4-692bac6c127d -->

Think of a barber with five customers waiting. Serving the quick trims first gets most people out fast (that is SPT). Serving whoever has to leave soonest keeps the fewest people late (that is EDD). Serving in order of arrival is fair but rarely best (that is FCFS).

Where it stops matching: machines do not complain, so the rule is chosen purely on what the plant is measured by: average time in the shop, late deliveries, or finishing everything early.

## The priority rules
<!-- bite: 38e575b2-cd53-4b10-8a2f-019589b01ae5 -->

| Rule | Next job is the one with | Good at |
| :--- | :--- | :--- |
| FCFS | the earliest arrival | fairness, simplicity |
| SPT | the shortest processing time | minimising mean flow time and work in progress |
| EDD | the earliest due date | minimising maximum lateness |
| CR | the smallest critical ratio (time to due date ÷ work remaining) | jobs falling behind; $CR < 1$ means behind schedule |
| ST | the least slack (time to due date − work remaining) | similar to CR |
| LWR, FOR | the least work, or fewest operations, remaining | clearing nearly finished jobs |

Others: slack per operation (ST/O) and next queue (NQ, send the job to the shortest queue at its next machine).

## Worked example 1: one machine, three rules
<!-- bite: 9a6223b0-813c-43d2-a6fb-99f47f4c5200 -->

Five jobs wait at a machine at day 0:

| Job | A | B | C | D | E |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Processing (days) | 6 | 2 | 8 | 3 | 9 |
| Due day | 8 | 6 | 18 | 15 | 25 |

**FCFS (A, B, C, D, E).** Finish days 6, 8, 16, 19, 28. Lateness: A 0, B $8 - 6 = 2$, C 0, D $19 - 15 = 4$, E $28 - 25 = 3$.

**SPT (B, D, A, C, E).** Finish days 2, 5, 11, 19, 28. Lateness: B 0, D 0, A $11 - 8 = 3$, C $19 - 18 = 1$, E 3.

**EDD (B, A, D, C, E).** Finish days 2, 8, 11, 19, 28. Lateness: B 0, A 0, D 0, C 1, E 3.

## Worked example 1, continued: comparing the rules
<!-- bite: d5087662-8bbc-4947-a2f2-c6c48162653f -->

| Rule | Mean flow time | Mean lateness | Max lateness | Jobs late |
| :--- | ---: | ---: | ---: | ---: |
| FCFS | $77/5 = 15.4$ | $9/5 = 1.8$ | 4 | 3 |
| SPT | $65/5 = 13.0$ | $7/5 = 1.4$ | 3 | 3 |
| EDD | $68/5 = 13.6$ | $4/5 = 0.8$ | 3 | 2 |

SPT gives the shortest mean flow time, as it always does on one machine. EDD gives the least lateness and the fewest late jobs. FCFS is worst on every measure here.

The **critical ratios** at day 0 are A $8/6 = 1.33$, B $6/2 = 3.0$, C $18/8 = 2.25$, D $15/3 = 5.0$, E $25/9 = 2.78$. A has the lowest, so CR would start with A; CR is recomputed each time a job finishes.

## Johnson's rule for two machines
<!-- bite: 09001bf3-43ea-4447-9006-070832825804 -->

Every job goes through machine 1, then machine 2 (a two-machine flow shop). Johnson's rule finds the order with the smallest makespan:

1. list each job's times on both machines;
2. find the smallest time left in the list;
3. if it is on machine 1, put that job as early as possible; if on machine 2, as late as possible;
4. cross the job out and repeat until all are placed.

The logic: start with a job that keeps machine 1 short (so machine 2 starts soon), end with a job that keeps machine 2 short (so it finishes soon after machine 1).

## Worked example 2: Johnson's rule
<!-- bite: aa46f62d-91e2-48a8-a0d5-2044b891a876 -->

| Job | J1 | J2 | J3 | J4 | J5 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Machine 1 (days) | 5 | 1 | 9 | 3 | 10 |
| Machine 2 (days) | 2 | 6 | 7 | 8 | 4 |

- Smallest is 1 (J2, machine 1): J2 first.
- Next 2 (J1, machine 2): J1 last.
- Next 3 (J4, machine 1): J4 second.
- Next 4 (J5, machine 2): J5 fourth (last free place from the end).
- J3 fills the middle.

Sequence: **J2, J4, J3, J5, J1**.

## Worked example 2, continued: the makespan
<!-- bite: 4dfc7f12-f924-49d4-ab29-e18723985aca -->

Machine 2 starts each job when both machine 1 has finished it and machine 2 is free.

| Job | M1 start–end | M2 start–end |
| :--- | :--- | :--- |
| J2 | 0–1 | 1–7 |
| J4 | 1–4 | 7–15 |
| J3 | 4–13 | 15–22 |
| J5 | 13–23 | 23–27 |
| J1 | 23–28 | 28–30 |

Makespan **30 days**. In the plain order J1 to J5 it is 34 days. No order can beat 30: machine 1 needs $5 + 1 + 9 + 3 + 10 = 28$ days in all, and whichever job comes last still needs at least 2 days on machine 2 after that.

## Seeing the Gantt chart
<!-- bite: 668ce053-2bce-473b-a588-cea428114ada -->

![Gantt chart of Johnson's sequence J2, J4, J3, J5, J1 on two machines: machine 1 runs without a gap to day 28; machine 2 waits only at the start and finishes on day 30](images/ssg439-johnson-gantt.svg)

A **Gantt chart** shows one row per machine (or task) and a bar for each job against a time axis. Gaps are idle time; overlaps show what runs at once. Here machine 2 is idle only 3 days in total.

## Limitations of the Gantt chart
<!-- bite: d3dcc6c4-47c3-4ae8-8abd-dcb763414bc1 -->

1. It must be redrawn whenever the plan changes.
2. It does not show the dependencies between tasks clearly.
3. It becomes unwieldy for large, complex projects.
4. It shows no cost or resource detail.
5. It cannot show uncertainty in task durations.
6. Updating it by hand takes time.

Network methods (CPM, PERT) were invented to cover limitations 2 and 5.

## Common pitfalls
<!-- bite: 315e0e14-f239-47dc-995b-59dcd7ff7e68 -->

- In Johnson's rule, placing a machine 2 minimum *first*. Machine 2 minima go to the *end*.
- Computing lateness as negative for early jobs. Lateness here is $\max(0, \text{finish} - \text{due})$.
- Forgetting that machine 2 cannot start a job before machine 1 has finished it.

## Check your understanding
<!-- bite: e2f5e95d-f1ec-4fbf-9f12-4c4898b9bfaa -->

1. <!-- q: mcq id="6da89237-0461-40e3-8bfd-10c99d93ac5c" -->
   On a single machine, which rule always gives the smallest mean flow time?

   - [ ] FCFS
   - [x] SPT
   - [ ] EDD
   - [ ] CR

   <details><summary>Answer</summary>

   Shortest processing time: short jobs leave quickly and stop the others waiting behind them.

   </details>

2. <!-- q: mcq id="7fc69beb-d8cc-471c-a50e-8e9dc33494ca" -->
   A job is due in 6 days and has 8 days of work left. What is its critical ratio and what does it mean?

   - [x] 0.75: it is behind schedule
   - [ ] 1.33: it is ahead of schedule
   - [ ] 0.75: it is ahead of schedule
   - [ ] 2: it is on schedule

   <details><summary>Answer</summary>

   $CR = 6/8 = 0.75 < 1$: it cannot finish on time without help.

   </details>

3. <!-- q: open id="fb2c9de4-1cec-4906-9981-2046b5b9c1a2" -->
   Give three limitations of the Gantt chart.

   <details><summary>Answer</summary>

   Any three of: must be redrawn when plans change; does not show dependencies clearly; unwieldy for big projects; no cost or resource detail; cannot show uncertain durations; slow to update by hand.

   </details>

## Before moving on
<!-- bite: f675526a-090a-43db-8a24-d6ff38b09b83 -->

You can order jobs at one or two machines and draw the result. **Next:** [[production-planning-and-inventory-control/06-demand-types|06 — Demand Types]], where planning turns to what customers will want.

## Related
<!-- bite: 71739159-c7d4-4201-9482-0a9e0aa6a9da -->

- [[production-planning-and-inventory-control/01-production-and-production-systems|Production and Production Systems]]: flow shops and job shops
- [[planning-and-scheduling/index|Planning and Scheduling]]: networks (CPM, PERT) that fix the Gantt chart's blind spots

## About this lesson
<!-- bite: 868a9ae0-964b-4cee-a83b-595566c83761 -->

**Level:** Intermediate. **Covers:** sequencing measures, priority rules (FCFS, SPT, EDD, CR, slack and others), Johnson's two-machine rule, the Gantt chart and its limitations (SSG 439 2023/24 Q5c). **Sources:** the SSG 439 class notes and the IARE PPC notes; every number and the Gantt chart are checked and drawn by `scripts/diagrams/ppc_ssg439.py`.
