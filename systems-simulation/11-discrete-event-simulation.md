---
id: 6e708829-7d8c-485e-b160-a6ae24376e58
---

# Discrete-Event Simulation

**Discrete-event simulation (DES) models a system as a sequence of events in time order, each one changing the state at an instant.**

## Before you start
<!-- bite: ade937bf-a4b2-4acc-8527-8ed69eff7b6e -->

You should have read [[systems-simulation/10-the-simulation-study-2|10 — The Simulation Study 2]].

After this lesson you will be able to:

1. define event, state variable, clock and event list;
2. explain how the clock jumps from event to event;
3. step through a small event list by hand.

## What discrete-event simulation is
<!-- bite: e4e059b8-c456-4a25-a158-b5637f829d67 -->

[[systems-simulation/09-the-simulation-study-1|Lesson 09]] and [[systems-simulation/10-the-simulation-study-2|lesson 10]] laid out the whole study. But inside the model, why tick every second when nothing changes? Between events the state stays put, so the simulation skips straight to the next event.

That skipping is why a model can cover weeks of a real bank in a few seconds: if the next customer arrives in 7 minutes, the computer jumps 7 minutes in one step. This lesson gives the four building blocks, then runs a tiny example by hand.

## Think of it like this
<!-- bite: 1f9b37b7-043f-4dde-9ae7-431e2baa9ed9 -->

Think of the floor display in a lift. It sits showing "3" for a while, then changes to "6", then to "1". Nobody needs the display to tick through every fraction of a second in between, because the floor number is not changing then. You only look again when something has happened.

Discrete-event simulation is that display with a memory: the clock jumps straight to the next change, because between changes the state just stays put. **Where the analogy stops working.** A real lift moves smoothly between floors, so its true position does change between display changes. In a discrete-event model the state really is constant between events, because the model only contains events — that is an assumption, and it is the model's to own.

## Terms used in discrete-event simulation: the four building blocks
<!-- bite: 8512efe5-ea4c-4251-aac5-63ba24bf736a -->

1. **Event:** This is an instant that may change the state of the system, such as an arrival, the start of service, a departure, a breakdown or a repair.
2. **State variable:** This is one of the variables that together completely describe the system at a moment. Their values are the state.
3. **Clock:** This keeps track of simulation time and triggers events. Simulation time is not wall-clock time: a model can run much faster than real life.
4. **Event list:** This is a list of when each future event will happen, in increasing time order.

## The traffic light
<!-- bite: 642e24d9-6f4d-423c-ba04-52717bb4ba69 -->

The standard small example. The state variable is the light's colour, and its value at any moment completely describes the state. The events are switch to red, switch to yellow and switch to green. Between switches the light just stays one colour, so the simulation only needs to visit the switch times.

## How the clock moves
<!-- bite: fdf523e0-9050-4bfb-af82-52a66aee2400 -->

The whole method is one loop:

1. Look at the event list and take the event with the earliest time.
2. Move the clock straight to that time.
3. Run the event: change the state instantly.
4. Remove it from the list, and add any new events it causes (an arrival schedules the next arrival).
5. Repeat until a stopping time or condition.

## Worked example 1: a one-teller bank, by hand
<!-- bite: 6869cf09-e5bf-4561-bfa2-202837f4896b -->

**Formula.** For one teller serving in arrival order, each customer starts at the later of their arrival and the previous departure, and leaves one service time after starting: $\text{start}_i = \max(\text{arrival}_i, \text{dep}_{i-1})$, $\text{dep}_i = \text{start}_i + \text{service}_i$.

**Knowns:** arrivals at minutes $0$, $3$ and $4$; each service takes $5$ minutes. **Want:** each departure time $=?$, and the clock times the simulation actually visits.

## Worked example 1 continued: the event list, event by event
<!-- bite: f538539f-85f3-4327-9abe-feb1dcb69d35 -->

The state is the number in the system and whether the teller is busy, traced event by event:

| Clock | Event | What happens | In system | Teller | Event list after |
| --- | --- | --- | --- | --- | --- |
| 0 | Arrival 1 | Teller free, so service starts | 1 | Busy | arrive 3, depart 1 at 5 |
| 3 | Arrival 2 | Teller busy, so 2 waits | 2 | Busy | arrive 4, depart 1 at 5 |
| 4 | Arrival 3 | Teller busy, so 3 waits | 3 | Busy | depart 1 at 5 |
| 5 | Departure 1 | 2 starts service | 2 | Busy | depart 2 at 10 |
| 10 | Departure 2 | 3 starts service | 1 | Busy | depart 3 at 15 |
| 15 | Departure 3 | Queue empty | 0 | Idle | (empty) |

Notice the clock went 0, 3, 4, 5, 10, 15. It never visited minutes 1, 2, 6 to 9 or 11 to 14, because nothing happened then. Each departure scheduled the next customer's departure, 5 minutes later.

## Seeing worked example 1
<!-- bite: d5a63163-977c-4bc9-8625-ba4509d0b6b8 -->

![A timeline of the one-teller bank from minute 0 to 15: customer 1 is served 0 to 5 with no wait, customer 2 waits 3 to 5 and is served 5 to 10, and customer 3 waits 4 to 10 and is served 10 to 15, so the clock visits only the event minutes.](images/ss-09-bank-timeline.svg)

## Check your understanding: the event list
<!-- bite: df3f2fb0-4a16-4468-9ca8-14c20e636134 -->

Try each one before you open the answer.

1. <!-- q: exact id="b0b7b0f5" answer="9" -->
   The clock reads 7. The event list holds an arrival at 12, a departure at 9 and an arrival at 15. What does the clock read after it jumps to the next event?

   <details><summary>Answer</summary>

   The clock always jumps to the earliest time on the event list: $\min(12, 9, 15) = \mathbf{9}$.

   </details>

2. <!-- q: exact id="e6089407" answer="2" -->
   One teller is serving one customer, and nobody is waiting. At clock 11 a new customer arrives. How many customers are in the system just after that arrival?

   <details><summary>Answer</summary>

   The one in service stays, and the new arrival waits: $1 + 1 = \mathbf{2}$.

   </details>

3. <!-- q: exact id="ec1677a5" answer="8" -->
   One teller. Customers arrive at minutes 0, 2 and 6, and each needs 4 minutes of service. At what minute does customer 2 depart?

   <details><summary>Answer</summary>

   Customer 1 is served 0 to 4. Customer 2 starts at $\max(2, 4) = 4$ and departs at $4 + 4 = \mathbf{8}$.

   </details>


## Worked example 2: a traffic light, traced by its switches
<!-- bite: cee79075-5cc4-477e-a944-49c18f7bcb19 -->

**Setup.** The state variable is the light's colour. Green lasts $20$ minutes, then yellow for $3$, then red for $20$, then green again, starting green at minute $0$.

1. **Switch to yellow at minute $20$:** green $0$–$20$ is over.
2. **Switch to red at minute $23$:** yellow lasted $23 - 20 = 3$ minutes.
3. **Switch to green at minute $43$:** red lasted $43 - 23 = 20$ minutes.

**Want:** the state at any minute — green before $20$, yellow $20$–$23$, red $23$–$43$ — with no ticking through the minutes in between.

## Seeing worked example 2
<!-- bite: d0e1e26e-d80a-4745-8d54-15a941d5e9a0 -->

![A traffic light state trace from minute 0 to 46: green from 0 to 20, yellow from 20 to 23, red from 23 to 43, then green again; the colour changes only at the three switch events.](images/ss-09-traffic-light.svg)

## Worked example 3: an idle teller, the clock jumps the gap
<!-- bite: afc51fd7-1633-417f-ac69-540834317af7 -->

**Formula.** The same two lines: $\text{start}_i = \max(\text{arrival}_i, \text{dep}_{i-1})$, $\text{dep}_i = \text{start}_i + \text{service}_i$.

**Knowns:** customer $1$ arrives at $0$ and needs $4$ minutes; customer $2$ arrives at $10$ and needs $3$. **Want:** both departures $=?$

## Worked example 3 continued: six idle minutes, one jump
<!-- bite: c2aeae8a-dea9-4792-9d33-4457b4048f51 -->

**Put in the values:**

1. **Customer 1:** starts at $0$, departs at $0 + 4 = \mathbf{4}$.
2. **Customer 2:** starts at $\max(10, 4) = \mathbf{10}$, departs at $10 + 3 = \mathbf{13}$.

The teller is idle from $4$ to $10$, a gap of $6$ minutes, and the simulation visits neither $5$, $6$, $7$, $8$ nor $9$: with an empty event list except the next arrival, the clock jumps straight there.

## Seeing worked example 3
<!-- bite: cf7174f7-6cfe-45fb-aa46-f06e1f07dd8e -->

![A timeline of a bank with an idle gap from minute 0 to 13: customer 1 is served 0 to 4, the teller is idle from 4 to 10 while the clock jumps to the next arrival, and customer 2 is served 10 to 13 with no wait.](images/ss-09-idle-bank.svg)

## Worked example 4: a machine that breaks down
<!-- bite: 0651eb37-f334-48cb-9812-875b12aa5602 -->

**Formula.** Downtime for one breakdown is $\text{repair done} - \text{breakdown}$. The state variable is whether the machine is running or down.

**Knowns:** the machine runs from $0$; it breaks down at $6$ and is repaired by $9$; it breaks down again at $15$ and is repaired by $18$. **Want:** the state at minute $7$, and the downtime each time.

## Worked example 4 continued: down at minute 7, down for 3 minutes
<!-- bite: f8eef714-16ab-4c2e-b314-d019127475da -->

**Put in the values:**

1. **At minute $7$:** between the breakdown at $6$ and the repair at $9$, so the machine is **down**.
2. **First downtime:** $9 - 6 = \mathbf{3}$ minutes. **Second downtime:** $18 - 15 = \mathbf{3}$ minutes.

Nothing changes at minutes $1$ to $5$ or $10$ to $14$: the machine just runs, and the clock skips over all of it.

## Seeing worked example 4
<!-- bite: d6a2aaf8-f05a-4e5d-9ec5-182ed00cc847 -->

![A machine state trace from minute 0 to 24: running 0 to 6, down for repair 6 to 9, running 9 to 15, down again 15 to 18, then running to 24, with each repair taking 3 minutes.](images/ss-09-breakdown.svg)

## Check your understanding: clock jumps and breakdowns
<!-- bite: e61d37ef-12bb-49af-9836-005f9964360b -->

Try each one before you open the answer.

1. <!-- q: exact id="6b3e9613" answer="7" -->
   A teller finishes a customer at minute 10, and the next arrival is at minute 17. How many minutes is the teller idle?

   <details><summary>Answer</summary>

   Nothing happens between the two events, so the clock jumps: idle time $= 17 - 10 = \mathbf{7}$ minutes.

   </details>

2. <!-- q: exact id="aeec8756" answer="18" -->
   A machine breaks down at minute 12 and the repair takes 4 minutes. A job arrives at minute 13 and needs 2 minutes on the machine. At what minute does the job leave?

   <details><summary>Answer</summary>

   The machine is back at $12 + 4 = 16$, so the job runs 16 to $16 + 2 = \mathbf{18}$.

   </details>

3. <!-- q: exact id="9ec54901" answer="36" -->
   The last customer left at minute 22. The next one arrives at minute 30 to an idle teller and needs 6 minutes of service. At what minute does this customer depart?

   <details><summary>Answer</summary>

   The clock jumps from 22 to 30. Service starts at once, so departure is $30 + 6 = \mathbf{36}$.

   </details>


## Common pitfalls
<!-- bite: 42eddd4a-a088-4a86-b899-996bb7e8584f -->

1. **Ticking through every time unit.** That is not discrete-event; the clock jumps.
2. **Confusing simulation time with real time.** A 15-minute bank day may take a millisecond to simulate.
3. **Forgetting the events an event causes.** A service start must schedule its departure, or the customer never leaves.

## Common pitfalls continued: ties, idleness and the horizon
<!-- bite: 4c3135d9-e2a2-43d6-96bd-9c64d002a894 -->

4. **Running simultaneous events in an unstated order.** If an arrival and a departure share a minute, the model must say which runs first; the count in the system differs between the two orders.
5. **Letting an empty list stop the clock.** When the teller goes idle, the next arrival is still on the list, and the clock must jump to it (worked example 3).
6. **Counting events past the stopping time.** A run that ends at minute $60$ should not quietly include a departure scheduled for minute $75$.

Every example so far has been a queue, and that is no accident: queues are the most common thing simulated. Next lesson describes queueing systems properly.

## Limits: constant between events is an assumption
<!-- bite: 6bc23aae-58f4-46ce-b2da-3fadf64043fc -->

- **Smooth change is invisible here.** A tank level rising between events does not exist in a discrete-event model; modelling it needs the continuous kind from [[systems-simulation/07-types-and-components-of-simulation-models|lesson 07]].
- **Ties need a stated rule.** Two events at one minute have an order in any real system, and the model must pick the same one on purpose.
- **The event list is only as complete as the scheduling.** Forget to schedule the departure a service start causes, and that customer never leaves, however long the clock runs.

## Check your understanding
<!-- bite: dd45a75f-9ac6-4927-9a87-04131235aeab -->

Try each one before you open the answer.

1. <!-- q: mcq id="2962cee1" -->
   An event list holds: depart at 12, arrive at 9, breakdown at 15. The clock is at 8. What happens next?

   - [ ] The clock moves to 12 and the departure runs
   - [x] The clock jumps to 9 and the arrival runs
   - [ ] The clock moves to 9, then ticks one minute at a time
   - [ ] All three events run at once

   <details><summary>Answer</summary>

   The clock jumps to 9, the earliest time on the list, and the arrival runs. The list is kept in increasing time order.

   </details>

2. <!-- q: exact id="8fb079dc" answer="12" -->
   A one-teller bank: customers arrive at minutes 0, 2 and 3, and each service takes 4 minutes. Customers are served in order of arrival. At what minute does the third customer leave?

   <details><summary>Answer</summary>

   12. Customer 1 is served from 0 to 4. Customer 2 arrived at 2, waits, and is served from 4 to 8. Customer 3 arrived at 3, waits, and is served from 8 to 12.

   </details>

3. <!-- q: gap id="2a6d8345" answers="clock;event list" -->
   The ___ keeps track of simulation time, and the ___ holds the times of future events in increasing order.

   <details><summary>Answer</summary>

   The clock, then the event list.

   </details>

4. <!-- q: open id="946a57cd" -->
   For a traffic light, name the state variable and the events.

   <details><summary>Answer</summary>

   The state variable is the light's colour; its value completely describes the state. The events are switch to red, switch to yellow and switch to green.

   </details>

5. <!-- q: open id="2987a5a4" -->
   Why can a discrete-event simulation cover a month of a factory's operation in a few seconds?

   <details><summary>Answer</summary>

   Nothing changes between events, so the clock jumps straight from one event to the next instead of stepping through every second. A month with a few thousand events needs only a few thousand steps, each one fast for a computer.

   </details>

## Check your understanding: worked problems
<!-- bite: 259e6ff2-5ade-4ffd-96cb-b5ae0e4f7ec4 -->

Run each clock by hand before you open the answer.

1. <!-- q: exact id="e23a4722" answer="11" -->
   A one-teller bank, served in order of arrival: customers arrive at minutes $0$, $5$ and $6$, and each service takes $3$ minutes. At what minute does the third customer leave?

   <details><summary>Answer</summary>

   Formula: $\text{start}_i = \max(\text{arrival}_i, \text{dep}_{i-1})$, $\text{dep}_i = \text{start}_i + 3$. Customer $1$: $0$ to $3$. Customer $2$: $\max(5, 3) = 5$ to $8$. Customer $3$: $\max(6, 8) = 8$ to $\mathbf{11}$.

   </details>

2. <!-- q: exact id="c2605d62" answer="8" -->
   A teller finishes a customer at minute $12$. The next arrival is at minute $20$. For how many minutes is the teller idle, and the clock jumping over empty time?

   <details><summary>Answer</summary>

   Formula: idle gap $=$ next arrival $-$ previous departure $= 20 - 12 = \mathbf{8}$ minutes. The simulation visits minute $12$, then jumps straight to $20$.

   </details>

3. <!-- q: mcq id="a5374c27" -->
   An event list holds: repair-done at $25$, breakdown at $25$, next arrival at $31$. The clock is at $20$, and the model runs the breakdown first at a tie. What is the state at minute $26$?

   - [ ] Running, because the repair also happened
   - [x] Down, because breakdown ran first at $25$ and no repair is complete yet
   - [ ] The simulation has stopped
   - [ ] Both events are still waiting to run

   <details><summary>Answer</summary>

   Down. At the tie at minute $25$ the stated order runs the breakdown first, so the machine is down from $25$ until its repair finishes; the repair-done event at the same minute belongs to the earlier breakdown. A tie at one minute needs the model's stated order.

   </details>

4. <!-- q: exact id="2e3ad828" answer="23" -->
   A traffic light starts green at minute $0$. Green lasts $20$ minutes and yellow lasts $3$ minutes. At what minute does it switch to red?

   <details><summary>Answer</summary>

   Formula: switch to red $=$ green end $+$ yellow length $= 20 + 3 = \mathbf{23}$. The simulation jumps $0 \to 20 \to 23$ and never visits the minutes in between.

   </details>

5. <!-- q: open id="bd377f75" -->
   A machine runs, breaks down at minute $15$, is repaired by minute $18$, and breaks down again at $19$. Name the state variable, list the events in order, and give the state at minute $17$.

   <details><summary>Answer</summary>

   State variable: running or down. Events: breakdown at $15$, repair done at $18$, breakdown at $19$. At minute $17$ the machine is **down**, between the breakdown and its repair — and the clock visits only $15$, $18$ and $19$, never the quiet minutes in between.

   </details>

## Before moving on
<!-- bite: 09d65cf0-f220-4f48-b3f9-34ecf0f31ac6 -->

You can name the four building blocks and step a small event list by hand. **Next:** [[systems-simulation/12-queueing-systems-1|12 — Queueing Systems 1]].

## Related
<!-- bite: 6465f345-5287-416a-bb66-c1968be53310 -->

- Previous: [[systems-simulation/10-the-simulation-study-2|10 — The Simulation Study 2]] — the ten steps, the challenges, and choosing software.
- [[systems-simulation/index|Systems simulation map]]
- [[operations-research/18-queueing-theory|Queueing Theory]]: the formulas behind queues, from the operations research side.

## About this lesson
<!-- bite: 48629771-2e89-4595-9bc3-167eecbe73fc -->

**Level:** Beginner. **Covers:** what discrete-event simulation is, event, state variable, clock and event list, the traffic light, the clock loop, and a hand-run bank example.

**Where it sits:** lesson 11 of 49, the start of part 3 (discrete-event simulation and queues).

**Source:** the author's own SSG 418 and SSG 517 study notes, sections E and 2. The hand-run bank example is added for this lesson.

Brought to standard on 2026-12-13: a question opening line, an everyday-picture bite, the four building blocks retitled as the terms list, four formula-first worked examples (the one-teller bank event trace, a traffic light's switches, an idle teller's clock jump, and a breaking-down machine) each pictured from `scripts/diagrams/systems_simulation.py`, pitfalls extended from three to six in two bites, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 10 questions.
