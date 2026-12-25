---
id: c39dd4b2-0788-4621-88f9-57d57af1906b
---

# Measuring a Queue 2: A Hand Simulation

**A hand simulation is a discrete-event simulation done on paper, where you are the clock and the event list.**

## Before you start
<!-- bite: b638b377-fb32-4fa3-a97c-77d771347f06 -->

You should have read [[systems-simulation/14-measuring-a-queue-1|14 — Measuring a Queue 1]].

After this lesson you will be able to:

1. hand-simulate a single-server FIFO queue from a list of arrivals and service times;
2. compute mean delay, mean time in system and utilisation from the table;
3. draw the run on a timeline.

## What a hand simulation is
<!-- bite: 38ea46a5-f379-4621-9908-dab0c2b6b81e -->

[[systems-simulation/14-measuring-a-queue-1|Lesson 14]] gave the formulas for each customer and for the whole run. But can you run a simulation with paper and a pen? You can. It is slow, but it shows exactly what a simulation program does, and it is a favourite exam question: "here are arrival and service times, find the mean delay and the utilisation".

The method uses only the rules from [[systems-simulation/14-measuring-a-queue-1|lesson 14]]. Work down the table one customer at a time, because each customer's start depends on the one before.

## Think of it like this
<!-- bite: c2f3a556-bbee-411e-b9cb-eb5c1110aaa3 -->

Think of a referee keeping score with a notebook instead of relying on memory. Play by play, in order, she writes down what happened and what the score is now, because the next entry depends on the last one. Skipping ahead to the end of the match and working backwards would lose the plot.

A hand simulation is that notebook for a queue: you are the clock, moving one customer at a time, writing each start and departure before you touch the next. **Where the analogy stops working.** A referee watches a match that already happened, while your table invents the match from arrival and service times you were given. One wrong entry early on, and every later row inherits the error.

## Terms used in a hand simulation
<!-- bite: 10a57a67-d16d-4cca-9302-00654b28df74 -->

1. **Hand simulation:** This is a discrete-event simulation done on paper, one customer at a time, using the rules from [[systems-simulation/14-measuring-a-queue-1|14 — Measuring a Queue 1]].
2. **FIFO:** This is first in, first out: serve customers in order of arrival, which is the order of the table here.
3. **Timeline:** This is the run drawn against time, one row per customer, with waiting and service shown as bars.
4. **Busy time and utilisation:** These are from [[systems-simulation/14-measuring-a-queue-1|lesson 14]]: busy time is the service times added up, and utilisation is busy time divided by the total run time $T$.

## Worked example 1: the data
<!-- bite: 660aa9b6-d34c-42eb-9b8d-8642c83ee381 -->

Four customers, one server, served in order of arrival (FIFO). Times are in minutes.

| Customer | Arrival | Service time |
| --- | --- | --- |
| 1 | 2 | 4 |
| 2 | 5 | 3 |
| 3 | 6 | 5 |
| 4 | 10 | 2 |

## Worked example 1 continued: filling in the table
<!-- bite: d710614b-dbdc-454c-826d-ded8b64135e5 -->

For each customer: start = max(arrival, previous departure), departure = start + service, delay = start − arrival, time in system = departure − arrival.

| Customer | Arrival | Service starts | Service time | Departure | Delay | Time in system |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 2 | 2 | 4 | 6 | 0 | 4 |
| 2 | 5 | 6 | 3 | 9 | 1 | 4 |
| 3 | 6 | 9 | 5 | 14 | 3 | 8 |
| 4 | 10 | 14 | 2 | 16 | 4 | 6 |

Customer 1 finds the server free and starts at once. Customer 2 arrives at 5 but must wait until 6, when customer 1 leaves. Customer 3 arrives at 6, but customer 2 now has the server until 9. Customer 4 arrives at 10 and waits until 14.

## Check your understanding: filling in the table
<!-- bite: 0155433b-0f93-4e28-b5e6-18771dfe3595 -->

Try each one before you open the answer.

1. <!-- q: exact id="9e6cf24e" answer="3" -->
   One server. Customers arrive at minutes 0, 1 and 5 and need 3, 2 and 4 minutes. At what minute does customer 2 start service?

   <details><summary>Answer</summary>

   Customer 1 runs 0 to 3. Customer 2 starts at $\max(1, 3) = \mathbf{3}$.

   </details>

2. <!-- q: exact id="f7205dda" answer="9" -->
   One server. Customers arrive at minutes 0, 1 and 5 and need 3, 2 and 4 minutes. At what minute does customer 3 depart?

   <details><summary>Answer</summary>

   Customer 1 runs 0 to 3, customer 2 runs 3 to 5. Customer 3 starts at $\max(5, 5) = 5$ and departs at $5 + 4 = \mathbf{9}$.

   </details>

3. <!-- q: exact id="2e63ca4c" answer="3" -->
   One server. Customers arrive at minutes 1, 2 and 3 and need 4, 1 and 2 minutes. What is customer 3's delay, in minutes?

   <details><summary>Answer</summary>

   Customer 1 runs 1 to 5, customer 2 runs 5 to 6, customer 3 starts at 6. Delay $= 6 - 3 = \mathbf{3}$ minutes.

   </details>


## Worked example 1 continued: reading off the measures
<!-- bite: 1ff71a57-2bef-4469-b3f5-22faf7c72827 -->

1. **Mean delay** = (0 + 1 + 3 + 4) ÷ 4 = 8 ÷ 4 = **2 minutes**.
2. **Mean time in system** = (4 + 4 + 8 + 6) ÷ 4 = 22 ÷ 4 = **5.5 minutes**.
3. **Busy time** B = 4 + 3 + 5 + 2 = **14 minutes**.
4. **Utilisation** = B ÷ T = 14 ÷ 16 = **0.875**, taking T = 16, when the last customer leaves.

So the server was busy 87.5% of the time. The only idle time was minutes 0 to 2, before anyone arrived.

## Seeing worked example 1
<!-- bite: 6902be80-b5c6-4088-afdd-b621b5b94c5e -->

The same run, drawn against time. Each row is a customer: the grey bar is waiting, the blue bar is service.

![A timeline of the four-customer hand simulation from minute 0 to 16: customer 1 is served from 2 to 6 with no wait; customer 2 waits from 5 to 6 and is served 6 to 9; customer 3 waits 6 to 9 and is served 9 to 14; customer 4 waits 10 to 14 and is served 14 to 16.](images/ss-hand-simulation.svg)

Notice the blue bars sit end to end from minute 2 to 16: once the server starts, it never rests. The grey bars grow down the page, because each customer inherits the backlog of the one before.

## Check your understanding: reading off the measures
<!-- bite: 05772f58-c8d3-4aff-88a1-4864503a8b17 -->

Try each one before you open the answer.

1. <!-- q: exact id="9cb812da" answer="0.667" sigfigs="3" -->
   A hand simulation gives delays of 0, 2 and 0 minutes for three customers. What is the mean delay, in minutes?

   <details><summary>Answer</summary>

   Formula: mean delay $= (0 + 2 + 0)/3 \approx \mathbf{0.667}$ minutes.

   </details>

2. <!-- q: exact id="554e46ed" answer="0.75" -->
   The server is busy for 9 minutes, and the last departure is at minute 12. Taking $T = 12$, what is the utilisation?

   <details><summary>Answer</summary>

   Formula: $\rho = B/T = 9/12 = \mathbf{0.75}$.

   </details>

3. <!-- q: exact id="d1f0f71b" answer="4" -->
   Three customers spend 3, 4 and 5 minutes in the system. What is the mean time in the system, in minutes?

   <details><summary>Answer</summary>

   Formula: mean $= (3 + 4 + 5)/3 = \mathbf{4}$ minutes.

   </details>


## Worked example 2: an idle minute in the middle
<!-- bite: e9853269-1366-41a4-a7e9-12dfb25febb8 -->

**Formula.** Start $= \max(\text{arrival}, \text{previous departure})$; departure $=$ start $+$ service; delay $=$ start $-$ arrival; time in system $=$ departure $-$ arrival.

**Knowns:** one server, FIFO, arrivals at $0$, $4$, $5$, $12$ minutes with service times $3$, $6$, $2$, $1$ minutes. **Want:** the full table, the means, $B$, $\rho$ and idle time $=?$

## Worked example 2 continued: the server rests from 3 to 4
<!-- bite: bea600a7-6f53-42f3-a4c7-3cbb8d7924f4 -->

| Customer | Arrival | Starts | Service | Departure | Delay | Time in system |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 0 | 0 | 3 | 3 | 0 | 3 |
| 2 | 4 | 4 | 6 | 10 | 0 | 6 |
| 3 | 5 | 10 | 2 | 12 | 5 | 7 |
| 4 | 12 | 12 | 1 | 13 | 0 | 1 |

**Put in the values:** mean delay $(0 + 0 + 5 + 0)/4 = \mathbf{1.25}$ minutes; mean time in system $(3 + 6 + 7 + 1)/4 = \mathbf{4.25}$ minutes; $B = 3 + 6 + 2 + 1 = \mathbf{12}$ minutes; with $T = 13$, $\rho = 12/13 \approx \mathbf{0.923}$, and the only idle minute is $3$ to $4$, between customers $1$ and $2$.

## Seeing worked example 2
<!-- bite: 905af797-3e2b-47cf-902c-0027672aa4ff -->

![A timeline of the second hand simulation from minute 0 to 13: customer 1 is served 0 to 3, the server is idle 3 to 4, customer 2 is served 4 to 10, customer 3 waits 5 to 10 and is served 10 to 12, and customer 4 is served 12 to 13, giving a mean delay of 1.25 minutes and a utilisation of 12 busy minutes out of 13.](images/ss-13-idle-gap-hand.svg)

## Worked example 3: the same run, two choices of T
<!-- bite: 84b0dca4-a90f-44eb-b55a-d47bd3865ae0 -->

**Formula.** The same table rules; then $\rho = B/T$, where the choice of $T$ is part of the answer.

**Knowns:** arrivals at $2$, $3$, $9$ minutes, service times $5$, $2$, $2$ minutes, one server FIFO. **Want:** the table, the means, and $\rho$ with $T$ taken two ways $=?$

## Worked example 3 continued: 0.818 or 0.75, both honest
<!-- bite: f0b21be8-e3ad-49fa-9a3b-be995df04410 -->

**Put in the values:** customer $1$ goes $2$ to $7$ (delay $0$); customer $2$ waits $3$ to $7$, goes $7$ to $9$ (delay $4$, time in system $6$); customer $3$ arrives at $9$ just as the server frees, goes $9$ to $11$ (delay $0$).

Mean delay $(0 + 4 + 0)/3 \approx \mathbf{1.33}$ minutes; mean time in system $(5 + 6 + 2)/3 \approx \mathbf{4.33}$ minutes; $B = \mathbf{9}$ minutes.

With $T = 11$ (the last departure), $\rho = 9/11 \approx \mathbf{0.818}$. With a $12$-minute horizon, $\rho = 9/12 = \mathbf{0.75}$. The work is identical; only the clock you divide by changed, so state your $T$.

## Seeing worked example 3
<!-- bite: 5e56e9c1-1a03-421e-96b5-682dd98c7a95 -->

![A timeline of the horizon hand simulation from minute 0 to 12: customer 1 is served 2 to 7, customer 2 waits 3 to 7 and is served 7 to 9, and customer 3 is served 9 to 11 with no wait, so busy time is 9 minutes whether utilisation is taken over 11 minutes to the last departure or 12 minutes to the horizon.](images/ss-13-horizon.svg)

## Common pitfalls
<!-- bite: 584b1b9e-1b08-4d4b-9542-7cb343400db7 -->

1. **Computing customers out of order.** Each start depends on the previous departure, so go down the table.
2. **Using the wrong T for utilisation.** Use the run's total time, here 16, not the busy time.
3. **Forgetting idle time at the start.** The server is idle until the first arrival.
4. **Forgetting idle time in the middle.** A gap between a departure and the next arrival (worked example 2) is idle too, not just the opening minutes.
5. **Quoting utilisation without its T.** Worked example 3 gives $0.818$ and $0.75$ for the same work; name the $T$ you divided by.
6. **Averaging before the table is complete.** One early arithmetic slip moves every later start, so finish the rows first and check each departure against the next start.

A hand simulation measures one run. Next lesson gives the formulas that predict the long-run averages for the most common queue, M/M/1, and the one law that connects all of them: Little's law.

## Limits: one exact table, still only one run
<!-- bite: c708280e-8e13-4a70-8673-e2f2043bce3c -->

- **The table is exact for its data and silent about other days.** Different arrivals would give a different table; long-run averages need either many runs or the formulas of the next lesson.
- **T is a choice, not a fact.** Last departure and fixed horizon are both defensible, as worked example 3 shows, and they give different utilisations.
- **Paper does not scale.** Four customers teach the method; a real day's thousands are why the computer version exists.

## Check your understanding
<!-- bite: 460fa9af-5ca1-4b76-adf3-2f1568ad02c7 -->

Try each one before you open the answer.

1. <!-- q: exact id="95b28be2" answer="8" -->
   One server, FIFO. Customers arrive at minutes 1, 3, 4 and 10 with service times 3, 4, 2 and 2. At what minute does customer 3 start service?

   <details><summary>Answer</summary>

   8. Customer 1 is served 1–4, customer 2 is served 4–8, so customer 3, who arrived at 4, starts at 8.

   </details>

2. <!-- q: exact id="12dea822" answer="1.25" -->
   Same data: arrivals 1, 3, 4, 10 and service times 3, 4, 2, 2, one server, FIFO. What is the mean delay, in minutes?

   <details><summary>Answer</summary>

   1.25. Delays are 0 (starts at 1), 1 (starts at 4), 4 (starts at 8) and 0 (arrives at 10, after customer 3 left at 10). Sum 5, divided by 4.

   </details>

3. <!-- q: exact id="ecfaee4d" answer="4" -->
   Same data: arrivals 1, 3, 4, 10 and service times 3, 4, 2, 2, one server, FIFO. What is the mean time in system, in minutes?

   <details><summary>Answer</summary>

   4. Times in system are 3 (1 to 4), 5 (3 to 8), 6 (4 to 10) and 2 (10 to 12). Sum 16, divided by 4.

   </details>

4. <!-- q: exact id="38c6260f" answer="0.916667" sigfigs="2" accept="11/12" -->
   Same data: arrivals 1, 3, 4, 10 and service times 3, 4, 2, 2, one server, FIFO. The run ends when the last customer leaves, at minute 12. What is the server's utilisation?

   <details><summary>Answer</summary>

   11/12 ≈ 0.92. Busy time is 3 + 4 + 2 + 2 = 11 minutes out of 12. The only idle minute is 0 to 1.

   </details>

5. <!-- q: sketch id="3a85514e" -->
   One server, FIFO. Customers arrive at minutes 1, 3, 4 and 10 with service times 3, 4, 2 and 2. Draw the run on a timeline from 0 to 12, one row per customer, showing waiting and service.

   <details><summary>Answer</summary>

   ![A timeline of the quiz run from minute 0 to 12: customer 1 is served 1 to 4; customer 2 waits 3 to 4 and is served 4 to 8; customer 3 waits 4 to 8 and is served 8 to 10; customer 4 is served 10 to 12 with no wait.](images/ss-hand-simulation-quiz.svg)

   What to check:
   - customer 1's service from 1 to 4, with no wait;
   - customer 2 waiting 3 to 4, then served 4 to 8;
   - customer 3 waiting 4 to 8, then served 8 to 10;
   - customer 4 served 10 to 12 with no wait, because the server became free exactly as they arrived.

   </details>

## Check your understanding: worked problems
<!-- bite: 58a792d1-e4b6-4f38-9913-bc655a71170e -->

Fill each table down, customer by customer, before typing an answer.

1. <!-- q: exact id="da3add41" answer="8" -->
   One server, FIFO. Customers arrive at minutes $2$, $4$ and $5$ with service times $3$, $3$ and $4$ minutes. At what minute does customer $3$ start service?

   <details><summary>Answer</summary>

   Customer $1$: $2$ to $5$. Customer $2$: starts at $\max(4, 5) = 5$, departs $8$. Customer $3$ starts at $\max(5, 8) = \mathbf{8}$ minutes.

   </details>

2. <!-- q: exact id="a6a9bc92" answer="1.333333" sigfigs="2" accept="4/3" -->
   Same data as the question above: arrivals $2$, $4$, $5$ and service times $3$, $3$, $4$ minutes, one server FIFO. What is the mean delay, in minutes?

   <details><summary>Answer</summary>

   Delays are $0$ (starts at $2$), $1$ (starts at $5$, arrived at $4$) and $3$ (starts at $8$, arrived at $5$). Mean delay $= (0 + 1 + 3)/3 \approx \mathbf{1.33}$ minutes.

   </details>

3. <!-- q: exact id="2366f853" answer="0.5" accept="1/2" -->
   One server, FIFO: customers arrive at minutes $0$ and $10$, with service times $4$ and $2$ minutes. The run ends when the last customer leaves. What is the utilisation?

   <details><summary>Answer</summary>

   Departures are at $4$ and $12$, so $T = 12$. Busy time $B = 4 + 2 = 6$, and $\rho = B/T = 6/12 = \mathbf{0.5}$. The server idles from $4$ to $10$.

   </details>

4. <!-- q: sketch id="929be40d" -->
   One server, FIFO. Customers arrive at minutes $0$ and $2$ with service times $5$ and $1$ minutes. Draw the run on a timeline from $0$ to $6$, one row per customer, showing waiting and service.

   <details><summary>Answer</summary>

   ![A timeline of the sketch question from minute 0 to 6: customer 1 is served 0 to 5 with no wait, and customer 2 waits 2 to 5 and is served 5 to 6.](images/ss-13-sketch-answer.svg)

   What to check:
   - customer 1's service from 0 to 5, with no wait;
   - customer 2 waiting 2 to 5, then served 5 to 6;
   - the blue service bars sitting end to end from 0 to 6.

   </details>

## Before moving on
<!-- bite: 38c18abf-1850-4f8d-aea3-c6031c422f87 -->

You can hand-simulate a single-server queue and read off its measures. **Next:** [[systems-simulation/16-littles-law-and-the-mm1-queue|16 — Little's Law and the M/M/1 Queue]].

## Related
<!-- bite: 6e06bc74-7d5b-44cf-8c4f-ac1632162ced -->

- Previous: [[systems-simulation/14-measuring-a-queue-1|14 — Measuring a Queue 1]] — the per-customer and whole-run measures this table uses.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: 448b365e-5b5e-4b25-ac15-2aebaababb1f -->

**Level:** Beginner. **Covers:** a full four-customer hand simulation, its measures, and its timeline.

**Where it sits:** part 2 of 2 on measuring a queue.

**Source:** the author's own SSG 418 and SSG 517 study notes, section 3. The quiz data is added for this lesson, and the timelines come from `scripts/diagrams/systems_simulation.py`, which checks the numbers.

Brought to standard on 2026-12-14: a question opening line, an everyday-picture bite and a numbered terms list, the original four-customer run rebuilt as worked example 1 (data, table, measures, timeline) with two further formula-first hand simulations (an idle minute mid-run, and one run read with two choices of $T$) each pictured from `scripts/diagrams/systems_simulation.py`, pitfalls extended from three to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
