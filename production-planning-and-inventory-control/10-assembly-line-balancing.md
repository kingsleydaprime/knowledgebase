---
id: 1185c25a-f72a-4c3f-8e94-614ddee03030
---

# Assembly Line Balancing

**Line balancing assigns the tasks of an assembly line to workstations so that each station's work fits inside the cycle time, precedence is respected, and the number of stations (and the idle time) is as small as possible.**

## Before you start
<!-- bite: 1e0f1a32-2bd9-4143-894c-bde9d477c6ad -->

You should have worked through [[production-planning-and-inventory-control/09-capacity-planning|Capacity Planning]] and [[production-planning-and-inventory-control/01-production-and-production-systems|Production and Production Systems]] (mass production lines).

After this lesson you will be able to:

1. compute the cycle time from available time and required output;
2. compute the theoretical minimum number of stations;
3. assign tasks to stations with the largest-candidate rule;
4. compute line efficiency and balance delay.

## What line balancing is
<!-- bite: b5db8243-0fb6-41f8-b404-fad7155f5a54 -->

An assembly line is a chain of **workstations**; a product moves from one to the next at a steady pace. The work is split into **tasks** (work elements), each with a time and a set of **precedence** constraints (task D cannot start until B is done).

The **cycle time** $C$ is the time each station has per unit: one finished unit leaves the line every $C$ minutes. **Balancing** groups tasks into stations so no station exceeds $C$ and the number of stations is as small as possible.

## Think of it like this
<!-- bite: 5f1e3140-8d12-4219-81e1-20c2036e162e -->

Think of five friends making 40 jollof rice packs for a party in an assembly line: one scoops rice, one adds chicken, one adds plantain, one closes the pack, one labels it. If scooping takes twice as long as the others, everyone else waits for the scooper: the line moves at the pace of its slowest station.

Where it stops matching: friends would just help the scooper. On a real line, tasks are fixed to stations by tools and space, so the work has to be divided well from the start.

## The formulas
<!-- bite: aa1d732c-dbd6-43ab-af89-781f13dd9b13 -->

- Cycle time $C = \text{available production time} / \text{required output}$
- Theoretical minimum stations $N_{\min} = \sum t / C$, rounded **up**
- Efficiency $= \sum t / (N \times C)$, where $N$ is the actual number of stations
- **Balance delay** $= 1 - \text{efficiency}$: the share of paid station time that is idle

## The largest-candidate rule
<!-- bite: 2b10ed31-bf5b-44b0-be69-5437453cb42b -->

1. List the tasks in descending order of time.
2. For the current station, look down the list for the **largest task** that (a) has all its predecessors already assigned and (b) fits in the time left at the station.
3. Assign it, subtract its time, and repeat step 2.
4. When nothing fits, open a new station and go back to step 2.
5. Stop when every task is assigned.

## Worked example: seven tasks
<!-- bite: 31b75ae5-fcbb-4b5c-9e08-e2a2d8f1eb10 -->

A line must make 40 units in a 480-minute shift. The tasks:

| Task | A | B | C | D | E | F | G |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Time (min) | 5 | 3 | 4 | 6 | 4 | 5 | 7 |
| Predecessors | none | A | A | B | C | D, E | F |

**Cycle time.** $C = 480/40 = 12$ minutes.

**Minimum stations.** $\sum t = 34$, so $N_{\min} = 34/12 = 2.83$, rounded up to 3.

## Worked example, continued: assigning the tasks
<!-- bite: 6b3b9985-9861-46ad-9d61-58e147630d96 -->

Descending order: G 7, D 6, A 5, F 5, C 4, E 4, B 3.

- **Station 1** (12 min). Only A is available: assign A (7 left). Now B and C are available; the largest that fits is C (4): 3 left. Then B (3): 0 left. Station 1 = A, C, B, 12 minutes.
- **Station 2** (12 min). Available: D (6) and E (4). Assign D (6 left), then E (2 left). F needs both D and E, which are now done, but F (5) does not fit. Station 2 = D, E, 10 minutes.
- **Station 3** (12 min). Assign F (7 left), then G (0 left). Station 3 = F, G, 12 minutes.

Three stations, the theoretical minimum.

## Seeing the balance
<!-- bite: eaf94e6d-6f20-48bc-8e7f-590dc3cf2d79 -->

![Precedence diagram for seven tasks A to G with times in minutes; with a 12-minute cycle the largest-candidate rule puts A, C, B in station 1, D, E in station 2 and F, G in station 3](images/ssg439-line-balance.svg)

The arrows are the precedence constraints; the shaded boxes are the stations.

**Efficiency.** $34/(3 \times 12) = 34/36 = 94.4$ %. **Balance delay** $= 5.6$ %: station 2 idles 2 minutes in every cycle.

## Your turn
<!-- bite: 6e026646-8eb7-4fe9-b2bc-ded3bdc34049 -->

The same line must now make 48 units a shift. What is the cycle time, and the minimum number of stations?

<details><summary>Answer</summary>

$C = 480/48 = 10$ minutes. $N_{\min} = 34/10 = 3.4$, rounded up to 4. (Station 1 can no longer hold A, C and B together.)

</details>

## Common pitfalls
<!-- bite: b6b96bfb-b23e-437f-8b52-40a22219aaef -->

- Rounding $N_{\min}$ down. You cannot have 2.83 stations, and 2 cannot hold 34 minutes of work at 12 a station.
- Assigning a task whose predecessors are not yet assigned.
- Choosing a cycle time shorter than the longest single task: that task can never fit in a station.

## Check your understanding
<!-- bite: 4e941e10-6808-452f-bff1-43a71202a6c5 -->

1. <!-- q: exact id="3c4a10a5-1518-4aea-8b99-5de77bc608b6" answer="6" -->
   A line must produce 80 units in 480 minutes. What is the cycle time, in minutes?

   <details><summary>Answer</summary>

   $480/80 = 6$ minutes.

   </details>

2. <!-- q: mcq id="4bcec157-3397-40e6-9278-66423b4c3448" -->
   Total task time is 50 minutes, the cycle time is 12 minutes, and the line uses 5 stations. What is the balance delay?

   - [ ] 5.6 %
   - [x] 16.7 %
   - [ ] 83.3 %
   - [ ] 20 %

   <details><summary>Answer</summary>

   Efficiency $= 50/(5 \times 12) = 83.3$ %, so balance delay $= 16.7$ %.

   </details>

3. <!-- q: open id="33b8cab0-4ab9-4e70-b8c0-40bffd6ce7bc" -->
   Why must the number of stations be rounded up?

   <details><summary>Answer</summary>

   Each station can hold at most one cycle time of work, so fewer stations than $\sum t / C$ cannot hold all the work.

   </details>

## Before moving on
<!-- bite: 06119df0-e4df-46a1-9a53-0f0021ff5f36 -->

You can balance a line and judge how well it is balanced. **Next:** [[production-planning-and-inventory-control/11-inventory-in-manufacturing-and-distribution|11 — Inventory in Manufacturing and Distribution]], where the subject turns to stock.

## Related
<!-- bite: 5813d258-4866-4946-af78-2110c9bd04e8 -->

- [[production-planning-and-inventory-control/09-capacity-planning|Capacity Planning]]: capacity at the level of the whole plant
- [[facility-planning/index|Facility Planning]]: product layouts and assembly lines

## About this lesson
<!-- bite: a1888e2d-1a09-4bb3-a218-bd1a78856270 -->

**Level:** Intermediate. **Covers:** cycle time, theoretical minimum stations, the largest-candidate rule, efficiency and balance delay. **Sources:** the SSG 439 PPC notes (line balancing formulas); the worked example is added, and its numbers are checked and the picture drawn by `scripts/diagrams/ppc_ssg439.py`.
