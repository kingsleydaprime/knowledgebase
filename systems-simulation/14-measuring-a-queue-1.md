---
id: cbe51eb7-d2a6-46ad-89cb-8c2c1198b7bf
---

# Measuring a Queue 1: The Performance Measures

**The performance measures of a queue are the numbers you judge it by: how long customers wait, how long they spend in total, and how busy the server is.**

## Before you start
<!-- bite: fb35497c-37da-4925-9ece-4d229926ae6f -->

You should have read [[systems-simulation/13-queueing-systems-2|13 — Queueing Systems 2]].

After this lesson you will be able to:

1. compute a customer's inter-arrival time, delay, departure time and time in system;
2. compute mean delay, mean time in system, busy time and utilisation;
3. work out when a customer starts service.

## What the performance measures are
<!-- bite: 3808b7c6-51ab-4b22-bbb0-f6fc4874617e -->

[[systems-simulation/13-queueing-systems-2|Lesson 13]] gave the shorthand for a queue. But how long does each customer actually spend in it? We work that out from each customer's arrival, start, service and departure times. Managers care about them because waiting costs customers and idle servers cost money.

This lesson gives the formulas for one customer, then for the whole run. [[systems-simulation/15-measuring-a-queue-2|Lesson 15]] applies them to a full table by hand, which is a likely exam question.

## Think of it like this
<!-- bite: b7e04a4a-6db2-4fa6-9060-e8945de86063 -->

Think of timing a friend's whole trip through a busy market. You note when she walks in, when a stallholder finally serves her, how long the serving takes, and when she walks out. From those four notes you can say how long she waited, how long she spent inside altogether, and whether the stallholder was busy the whole time you watched.

A queue's performance measures are those same four notes, taken for every customer. **Where the analogy stops working.** One friend's trip is one sample: the stallholder who looked idle while you watched may be flat out an hour later. The measures of a whole run average over everyone, which is why the run measures come after the per-customer ones.

## Terms used in measuring a queue
<!-- bite: a8bca936-b2c8-4082-ab14-b33a5b3228af -->

1. **Inter-arrival time:** This is the gap between one customer's arrival and the previous customer's arrival.
2. **Delay:** This is also called waiting time. It is how long a customer waits before service starts, from arrival to service start.
3. **Departure time:** This is when a customer's service ends and they leave the system.
4. **Time in system:** This is also called residence time. It is the whole stay, from arrival to departure, which is delay plus service time.

## Terms used in measuring a queue: the whole run
<!-- bite: e8a9474b-0923-49d5-91e1-eae477e66fd0 -->

5. **Busy time:** This is the sum of all the service times in a run, the total time the server spent working.
6. **Utilisation:** This is the fraction of the run the server spends busy, busy time divided by the total run time.
7. **Idle time:** This is the rest of the run, total time minus busy time, when the server has nobody to serve.

## The four times for each customer
<!-- bite: 757e8d85-7ba6-446f-adf7-cc70df3ba7c5 -->

Each customer i has four times recorded: an **arrival** time, a **service start** time, a **service time** (how long service takes) and a **departure** time.

The rule that ties them together: **a customer starts service at the later of their own arrival time and the moment the previous customer leaves.** In symbols, start_i = max(arrival_i, dep_(i−1)), for one server serving in order of arrival.

## The measures for one customer
<!-- bite: b383b9d4-1151-4612-b821-463d2fd6c7ff -->

1. **Inter-arrival time**, $a_i = (\text{arrival of } i) - (\text{arrival of } i-1)$.
2. **Delay** (wait in queue), $w_i = (\text{start of service of } i) - (\text{arrival of } i)$.
3. **Departure time**, dep_i = start of service of i + service time of i.
4. **Time in system** (residence time) = departure of i − arrival of i, which equals delay + service time.

*Notation warning:* some texts use d for both delay and departure. Use your own symbols in an exam, such as w for delay and dep for departure, so the marker can follow you.

## The measures for the whole run
<!-- bite: bc4ad7f0-ccb3-4e28-abb8-b83b73e7c857 -->

For n customers over a simulation time T:

1. **Mean delay** = sum of the delays ÷ n.
2. **Mean time in system** = sum of the times in system ÷ n.
3. **Busy time**, B = sum of all service times.
4. **Utilisation**, ρ = B ÷ T.
5. **Idle time** = T − B.

Utilisation is always between 0 and 1. It is the proportion of time the server is busy: 0.75 means busy three quarters of the time.

## Worked example 1: two customers, four times each
<!-- bite: 06f6251b-957b-464b-ba48-146675557f66 -->

**Formula.** Each customer starts at the later of their arrival and the previous departure, and leaves one service time later: $\text{start}_i = \max(\text{arrival}_i, \text{dep}_{i-1})$, $\text{dep}_i = \text{start}_i + \text{service}_i$. Then delay is start minus arrival, and time in system is departure minus arrival.

**Knowns:** customer $1$ arrives at $1$ and needs $3$ minutes; customer $2$ arrives at $2$ and needs $4$ minutes; the run ends when customer $2$ leaves. **Want:** each delay and time in system $=?$, the two means $=?$, and $B$, $T$, $\rho = ?$

## Worked example 1 continued: customer by customer
<!-- bite: bd1576ef-c2b4-47ea-8674-7a42093a77fd -->

Two customers. Customer 1 arrives at 1 and needs 3 minutes. Customer 2 arrives at 2 and needs 4 minutes. The run ends when customer 2 leaves.

1. Customer 1 starts at max(1, nobody before) = 1, so its delay is 0 and it departs at 1 + 3 = 4. Time in system: 3.
2. Customer 2 starts at max(2, 4) = 4, so its delay is 4 − 2 = 2 and it departs at 4 + 4 = 8. Time in system: 6.
3. Mean delay = (0 + 2) ÷ 2 = 1. Mean time in system = (3 + 6) ÷ 2 = 4.5.
4. Busy time B = 3 + 4 = 7. Taking T = 8, utilisation = 7 ÷ 8 = 0.875.

## Seeing worked example 1
<!-- bite: 52b1cc85-344a-4985-a671-febcdcde9e54 -->

![A timeline of the two-customer example from minute 0 to 8: customer 1 is served 1 to 4 with no wait, customer 2 waits 2 to 4 and is served 4 to 8, giving a mean delay of 1 minute, a mean time in system of 4.5 minutes, and a utilisation of 7 busy minutes out of 8.](images/ss-12-two-customers.svg)

## Check your understanding: one customer
<!-- bite: 4c05be39-fce3-485a-a984-9ada7a20947d -->

Try each one before you open the answer.

1. <!-- q: exact id="5591a92b" answer="5" -->
   A customer arrives at minute 4 and starts service at minute 9. What is their delay, in minutes?

   <details><summary>Answer</summary>

   Formula: delay $=$ start $-$ arrival $= 9 - 4 = \mathbf{5}$ minutes.

   </details>

2. <!-- q: exact id="d3e8be2f" answer="15" -->
   A customer starts service at minute 9 and needs 6 minutes. At what minute do they depart?

   <details><summary>Answer</summary>

   Formula: departure $=$ start $+$ service $= 9 + 6 = \mathbf{15}$.

   </details>

3. <!-- q: exact id="0f92d68f" answer="9" -->
   A customer arrives at minute 3, starts service at minute 8 and needs 4 minutes. What is their time in the system, in minutes?

   <details><summary>Answer</summary>

   Formula: time in system $=$ delay $+$ service $= (8 - 3) + 4 = \mathbf{9}$ minutes.

   </details>


## Worked example 2: nobody arrives until minute 3
<!-- bite: 3c7a7ae8-1e81-4286-b76c-6bc9c2d3ec8d -->

**Formula.** The same start and departure lines, then the run measures: mean delay is the delays added up divided by $n$, busy time $B$ is the service times added up, and $\rho = B/T$.

**Knowns:** customer $1$ arrives at $3$, service $2$ minutes; customer $2$ arrives at $4$, service $2$ minutes; $T = 7$, when the last customer leaves. **Want:** the means, $B$, $\rho$ and idle time $=?$

## Worked example 2 continued: idle first, then a wait
<!-- bite: e8090eec-6a3a-41fb-ac53-613c40ac6c5d -->

**Put in the values:**

1. **Customer 1:** starts at $3$, departs at $3 + 2 = 5$; delay $0$, time in system $2$.
2. **Customer 2:** starts at $\max(4, 5) = 5$, departs at $7$; delay $5 - 4 = 1$, time in system $3$.
3. **Means:** mean delay $(0 + 1)/2 = \mathbf{0.5}$ minutes; mean time in system $(2 + 3)/2 = \mathbf{2.5}$ minutes.
4. **Run totals:** $B = 2 + 2 = \mathbf{4}$, $\rho = 4/7 \approx \mathbf{0.571}$, idle time $7 - 4 = \mathbf{3}$ minutes — all of it before the first arrival.

## Seeing worked example 2
<!-- bite: bb48d2a6-312f-43dd-9683-99f641e68198 -->

![A timeline of a run whose first customer arrives at minute 3: customer 1 is served 3 to 5, customer 2 waits 4 to 5 and is served 5 to 7, the server is idle for the first 3 minutes, and utilisation over the 7 minute run is 4 busy minutes out of 7.](images/ss-12-idle-start.svg)

## Worked example 3: three customers, and the gaps between them
<!-- bite: 1109dc77-12a0-4ae1-aef3-6a582f641793 -->

**Formula.** Inter-arrival time $a_i = \text{arrival}_i - \text{arrival}_{i-1}$, with the same start rule on top.

**Knowns:** arrivals at $0$, $2$ and $9$ minutes; service times $4$, $1$ and $3$ minutes; $T = 12$. **Want:** the inter-arrival times, delays, means, $B$ and $\rho = ?$

## Worked example 3 continued: one wait, then a long idle gap
<!-- bite: 4e307421-d6a1-477f-9c43-38a78b876b1c -->

**Put in the values:**

1. **Gaps:** $a_2 = 2 - 0 = \mathbf{2}$ minutes, $a_3 = 9 - 2 = \mathbf{7}$ minutes.
2. **Customer 1:** $0$ to $4$, delay $0$. **Customer 2:** starts at $\max(2, 4) = 4$, departs $5$, delay $2$, time in system $3$.
3. **Customer 3:** arrives $9$, server free since $5$, so $9$ to $12$, delay $0$, time in system $3$.
4. **Means and totals:** mean delay $(0 + 2 + 0)/3 = \mathbf{0.667}$ minutes; mean time in system $(4 + 3 + 3)/3 \approx \mathbf{3.33}$ minutes; $B = 4 + 1 + 3 = \mathbf{8}$, $\rho = 8/12 = \mathbf{0.667}$, idle $4$ minutes.

## Seeing worked example 3
<!-- bite: a7db6f21-de78-433b-b298-fa8cdd617315 -->

![A timeline of three customers arriving at 0, 2 and 9 with service times 4, 1 and 3: customer 1 is served 0 to 4, customer 2 waits 2 to 4 and is served 4 to 5, the server is idle until customer 3 arrives at 9 and is served 9 to 12, giving a mean delay of two thirds of a minute.](images/ss-12-three-customers.svg)

## Check your understanding: the whole run
<!-- bite: 08dbe758-a704-4b6e-a29f-b7ad623f7a2f -->

Try each one before you open the answer.

1. <!-- q: exact id="786fcb08" answer="2" -->
   Four customers have delays of 0, 3, 5 and 0 minutes. What is the average delay, in minutes?

   <details><summary>Answer</summary>

   Formula: average delay $= \sum w_i / N = (0 + 3 + 5 + 0)/4 = \mathbf{2}$ minutes.

   </details>

2. <!-- q: exact id="448dd3ee" answer="0.75" -->
   A server is busy for 18 minutes of a 24-minute run. What is its utilisation?

   <details><summary>Answer</summary>

   Formula: utilisation $=$ busy time $/ T = 18/24 = \mathbf{0.75}$.

   </details>

3. <!-- q: exact id="191e8eca" answer="7" -->
   Three customers spend 4, 7 and 10 minutes in the system. What is the average time in the system, in minutes?

   <details><summary>Answer</summary>

   Formula: average $= (4 + 7 + 10)/3 = \mathbf{7}$ minutes.

   </details>


## Common pitfalls
<!-- bite: ec6354ba-fbca-4a47-ac33-872dd1077c2c -->

1. **Starting service at arrival when the server is busy.** Always take the later of arrival and the previous departure.
2. **Mixing delay and time in system.** Delay is waiting only; time in system adds the service.
3. **Dividing busy time by the wrong T.** T is the whole simulation time, not the sum of service times.
4. **A utilisation above 1.** It can't happen; recheck the busy time.
5. **Using an inter-arrival time as a delay.** The gap between arrivals says nothing about waiting until the previous customer leaves; both are needed.
6. **Counting the first arrival as an inter-arrival time.** There is no customer 0; the time from minute 0 to the first arrival is opening idle time, not a gap between arrivals.

Those runs had two and three customers. Next lesson runs a full four-customer table, the format exams use, and draws it on a timeline.

## Limits: one table is one run, not a long-run average
<!-- bite: 2d27d875-c983-4397-aa52-207a64d26130 -->

- **Hand measures describe this list of customers only.** Change one arrival and every later start can move, so a single small table shows the method, not the queue's long-run behaviour.
- **Utilisation depends on where T ends.** Stopping the clock at the last departure, as here, is one convention; a fixed evening horizon would give a smaller, also honest, number.
- **Means hide the worst customer.** A mean delay of $0.667$ minutes in worked example 3 still contains one customer who waited $2$ minutes.

## Check your understanding
<!-- bite: 8bdcfb49-d8ed-4d1d-b819-b08420b9f49a -->

Try each one before you open the answer.

1. <!-- q: exact id="30f2efb2" answer="7" -->
   The previous customer leaves at minute 7. The next customer arrived at minute 5. At what minute does the next customer start service, with one server?

   <details><summary>Answer</summary>

   7: the later of their arrival (5) and the previous departure (7). They wait 2 minutes.

   </details>

2. <!-- q: exact id="338ccc46" answer="11" -->
   A customer arrives at minute 4, starts service at minute 6 and has a service time of 5 minutes. At what minute do they depart?

   <details><summary>Answer</summary>

   11: start of service + service time = 6 + 5.

   </details>

3. <!-- q: exact id="0bc0bba1" answer="7" -->
   Same customer: arrives at 4, starts at 6, service time 5. How long are they in the system, in minutes?

   <details><summary>Answer</summary>

   7: departure − arrival = 11 − 4, or delay + service time = 2 + 5.

   </details>

4. <!-- q: exact id="c2d6c5c7" answer="0.75" accept="3/4|75%" -->
   Over a 40-minute run, a server's service times add up to 30 minutes. What is its utilisation?

   <details><summary>Answer</summary>

   0.75: busy time ÷ total time = 30 ÷ 40. It was idle for 10 minutes.

   </details>

5. <!-- q: gap id="0c451664" answers="delay;time in system|residence time" -->
   Start of service minus arrival is the customer's ___. Departure minus arrival is the customer's ___.

   <details><summary>Answer</summary>

   Delay (wait in queue), then time in system (residence time).

   </details>

6. <!-- q: open id="2b629b91" -->
   Why must utilisation always be between 0 and 1?

   <details><summary>Answer</summary>

   It is the fraction of the run the server spends busy: busy time divided by total time. A single server can't be busy for longer than the run lasts, so busy time is at most T, and it can't be negative.

   </details>

## Check your understanding: worked problems
<!-- bite: 304d8fc2-42e9-428d-b89f-b1ce288200b7 -->

Formula first, then the values, on each calculable one.

1. <!-- q: exact id="a5a4ac69" answer="9" -->
   One server, served in order of arrival. The previous customer leaves at minute $9$; the next customer arrived at minute $3$. At what minute does the next start service?

   <details><summary>Answer</summary>

   Formula: $\text{start} = \max(3, 9) = \mathbf{9}$ minutes. They waited $6$ minutes.

   </details>

2. <!-- q: exact id="52db6e4c" answer="1.333333" sigfigs="2" accept="4/3" -->
   One server, FIFO: arrivals at $0$, $1$ and $9$ minutes, service times $4$, $6$ and $1$ minutes. What is the mean delay, in minutes?

   <details><summary>Answer</summary>

   Formula: start $= \max(\text{arrival}, \text{previous departure})$. Delays: customer $1$ starts at $0$, delay $0$; customer $2$ starts at $4$, delay $3$; customer $3$ starts at $10$, delay $1$. Mean delay $= (0 + 3 + 1)/3 \approx \mathbf{1.33}$ minutes.

   </details>

3. <!-- q: exact id="d02c7c88" answer="0.625" sigfigs="2" accept="5/8" -->
   Over a $40$-minute run a server's service times add up to $25$ minutes. What is the utilisation?

   <details><summary>Answer</summary>

   Formula: $\rho = B/T = 25/40 = \mathbf{0.625}$. Idle time is $40 - 25 = 15$ minutes.

   </details>

4. <!-- q: open id="b26f2db7" -->
   The same server, same customers: one analyst takes $T$ as the last departure time, another takes $T$ as a fixed 60-minute evening. Both compute utilisation honestly. Why do their numbers differ, and which question does each answer?

   <details><summary>Answer</summary>

   Busy time $B$ is the same either way, but $T$ is not: dividing by the shorter last-departure time gives the busy fraction while the run was active, while dividing by $60$ gives the busy fraction over the whole evening, including the quiet tail after everyone left. Neither is wrong; they answer different questions, so a report must say which $T$ it used.

   </details>

## Before moving on
<!-- bite: 0ea5aaa3-ebd7-427c-9969-126f5392805e -->

You can compute each customer's delay, departure and time in system, and the run's mean delay and utilisation. **Next:** [[systems-simulation/15-measuring-a-queue-2|15 — Measuring a Queue 2]]: a full hand simulation.

## Related
<!-- bite: 48f4a1de-f540-4a64-99fd-f9f70f56d12f -->

- Previous: [[systems-simulation/13-queueing-systems-2|13 — Queueing Systems 2]] — queue behaviour, discipline and Kendall's notation.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: db23bd1f-b796-4814-a798-3cae24364bbf -->

**Level:** Beginner. **Covers:** the four recorded times, the per-customer measures, the run measures, the start-of-service rule, and a two-customer example.

**Where it sits:** part 1 of 2 on measuring a queue.

**Source:** the author's own SSG 418 and SSG 517 study notes, section 3. The two-customer example is added for this lesson.

Brought to standard on 2026-12-14: a question opening line, an everyday-picture bite and numbered terms lists, three formula-first worked examples (the original two customers, a run idle until minute 3, and three customers with a 7-minute arrival gap) each pictured from `scripts/diagrams/systems_simulation.py`, pitfalls extended from four to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 6 to 10 questions.
