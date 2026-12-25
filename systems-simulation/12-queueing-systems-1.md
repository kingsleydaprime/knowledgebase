---
id: bdb76f96-b5e8-4bdb-ada5-92b41b1f2b23
---

# Queueing Systems 1: Configurations and Characteristics

**A queueing system, also called a system of flow, is any system where a customer asks for service from a resource of limited capacity.**

## Before you start
<!-- bite: 3d0a7558-084e-49aa-a51c-d2d08ac4be5c -->

You should have read [[systems-simulation/11-discrete-event-simulation|11 — Discrete-Event Simulation]].

After this lesson you will be able to:

1. say what a queueing system is and why waiting lines form;
2. name the three major events and the three common configurations;
3. describe the seven characteristics of a queueing system.

## What a queueing system is
<!-- bite: 277f66f6-dfb3-4b10-8acc-222532c4d175 -->

[[systems-simulation/11-discrete-event-simulation|Lesson 11]] ran a tiny bank by hand, and a line formed in it. But why do queues form at all? Start with who the customers are. The customer might be a person at a bank, a car at a fuel station, a packet in a router or a part at a machine.

A waiting line forms for two reasons: arrivals are unpredictable, and service often takes longer than the gap between arrivals. If everyone arrived exactly when the server became free, nobody would ever wait.

This lesson describes the shape of a queueing system: its events, its layout and its characteristics. [[systems-simulation/13-queueing-systems-2|Lesson 13]] then covers how customers behave while waiting, and the shorthand for writing a queue down.

## Think of it like this
<!-- bite: c937a74e-670a-4bfe-b48d-f2472da0a580 -->

Think of a popular food stall at lunchtime. Customers arrive whenever they wish, the cook can only plate one meal at a time, and a line grows whenever people arrive faster than meals come off. If every customer arrived exactly as the cook became free, the line would never exist — and real lunchtimes are never that tidy.

That untidiness is the whole subject: unpredictable arrivals meeting a limited server. **Where the analogy stops working.** A cook's speed varies with the order, and customers sometimes walk away from the line entirely. Those variations — random service, leaving customers — are characteristics the next lesson names properly.

## The three major events
<!-- bite: 156b6699-8c6f-41bc-a878-32e1749f57aa -->

Every queueing system has three major events:

1. **Arrival** of a customer.
2. **Servicing** of the customer, which starts when a server is free.
3. **Departure** of the customer when service ends.

These are exactly the events on the event list in [[systems-simulation/11-discrete-event-simulation|lesson 11]].

## Configurations
<!-- bite: 1d15e966-88e1-4e21-b891-7c5ed8f70806 -->

Queues come in three common layouts.

| Configuration | What it looks like | Everyday example |
| --- | --- | --- |
| Single queue, single server | One line feeding one server | A BRT ticket queue |
| Single queue, multiple servers | One line feeding several servers | Banks, supermarkets with one snake line |
| Multiple queues, multiple servers | Each server has its own line | Fuel pumps, ATMs |

![Three queue configurations side by side: one line of customers feeding one server; one line feeding three servers; and three separate lines each feeding its own server.](images/ss-queue-configurations.svg)

The middle layout is usually fairer and faster, because no server sits idle while someone waits in another line. [[systems-simulation/13-queueing-systems-2|Lesson 13]]'s jockeying only happens in the third layout.

## Terms used in queueing systems: the seven characteristics
<!-- bite: 942a8d76-b990-4ed7-8a9a-f3dd2324d9f7 -->

These describe any queueing system.

1. **Calling population:** This is the pool of potential customers. It is **finite** if the number expected is known, such as a doctor with 20 booked appointments, and **infinite** if it isn't, such as a fuel station. In a finite population, arrivals depend on how many are already in the system: once 18 of the 20 patients have come, only 2 more can arrive.
2. **System capacity:** This is the limit on how many customers can be in the system or the waiting line. It is separate from the calling population and is usually finite: a waiting room with 10 chairs.
3. **Customer arrival:** Arrivals are random events, described by arrival times and an arrival rate, and represented by a statistical distribution.
## The seven characteristics: timing and the line
<!-- bite: 82b86b00-adbb-4d46-b9e1-25e37e39d7f5 -->

The other four describe the timing, and how the line itself behaves.

4. **Service time:** This is the time a server needs for one customer. It is also random.
5. **Inter-arrival time:** This is the time between two consecutive arrivals.
6. **Queue behaviour:** This is what customers do while waiting ([[systems-simulation/13-queueing-systems-2|lesson 13]]).
7. **Queue discipline:** This is the order in which waiting customers are picked when a server becomes free ([[systems-simulation/13-queueing-systems-2|lesson 13]]).

## Worked example 1: from an arrival rate to a mean gap
<!-- bite: d3c9683b-2246-4d69-8d95-f5e606ea71c3 -->

**Formula.** Mean inter-arrival time is one hour's worth of time divided by the arrivals in that hour: $\text{mean gap} = \frac{60\ \text{minutes}}{\text{arrivals per hour}}$, the reciprocal of the arrival rate.

**Knowns:** an average of $12$ arrivals per hour. **Want:** the mean inter-arrival time $=?$

## Worked example 1 continued: twelve an hour means five minutes apart, on average
<!-- bite: a8823bd8-4ede-4052-b4b7-60ea4f13d2de -->

**Put in the values:** $60 / 12 = \mathbf{5\ \text{minutes}}$.

Meaning: on average a customer arrives every $5$ minutes. "On average" is doing real work here: real arrivals bunch up and leave gaps, even though the mean gap is $5$ minutes.

## Seeing worked example 1
<!-- bite: a606ccc8-bf88-44a0-87d0-d5388dc2bad0 -->

![An arrival timeline at an average rate of 12 per hour: arrivals fall on average every 5 minutes, at minutes 0, 5, 10, 15, 20, 25 and 30, so the mean gap is 60 divided by 12 equals 5 minutes.](images/ss-10-rate-gap.svg)

## Worked example 2: from a mean service time to a service rate
<!-- bite: 78c7a325-1d4a-45e0-95b9-8f5eeba4ec9a -->

**Formula.** A service rate is the reciprocal of the mean service time, in matching units: $\text{service rate} = 1 / \text{mean service time}$.

**Knowns:** one server's mean service time is $4$ minutes per customer. **Want:** the service rate, in customers per hour $=?$

## Worked example 2 continued: one per four minutes is fifteen an hour
<!-- bite: 632e0494-af09-49e5-b892-651fedd487b7 -->

**Put in the values:** $1 / 4 = 0.25$ customers per minute, and $0.25 \times 60 = \mathbf{15\ \text{customers per hour}}$.

Meaning: working flat out, this server finishes $15$ customers in an hour. Compare that with an arrival rate of $12$ per hour from worked example 1: the server can just keep up on average, which is why waits stay small. [[systems-simulation/16-littles-law-and-the-mm1-queue|Lesson 16]] puts a name and a formula on that comparison.

## Seeing worked example 2
<!-- bite: 77d45dca-ce71-4b4f-b6ec-0361f0d28b3f -->

![One server taking a mean service time of 4 minutes per customer, back to back from minute 0 to 12: a service rate of one customer per 4 minutes, or 15 per hour.](images/ss-10-service-rate.svg)

## Worked example 3: twenty booked, ten chairs
<!-- bite: f9495be2-a621-48e3-9cdd-d92500c9123a -->

**Setup.** A doctor has $20$ booked appointments today (a finite calling population), and the waiting room has $10$ chairs (the system capacity). By mid-morning $18$ patients have arrived, and $8$ chairs are filled.

**Want:** how many more patients can still arrive from the population $=?$, and how many more can the room hold $=?$

## Worked example 3 continued: two different limits, both counted
<!-- bite: 881fcdb8-2996-4355-9165-e7eab5ece15e -->

**Put in the values:**

1. **Population:** $20 - 18 = \mathbf{2}$ patients can still arrive. With a finite population, arrivals depend on how many are already in.
2. **Capacity:** $10 - 8 = \mathbf{2}$ chairs are free, and at $10$ in the room nobody else can wait here, however many are still to come.

Same answer, different reasons: the first $2$ is who is left to come, the second $2$ is how many fit.

## Seeing worked example 3
<!-- bite: e071dcca-8e2f-4a49-80b2-0a9e98d9d1d6 -->

![Two different limits side by side: a calling population of 20 booked patients with 18 arrived leaving 2 who can still arrive, and a waiting room capacity of 10 chairs with 8 filled, full at 10 however large the population is.](images/ss-10-population-capacity.svg)

## Common pitfalls
<!-- bite: 17f9509d-110e-43d7-a48b-e4e6d745fba2 -->

1. **Confusing population with capacity.** The population is who *could* come; capacity is how many *fit*.
2. **Treating arrival rate and inter-arrival time as unrelated.** An average of 12 arrivals per hour means an average gap of 5 minutes.
3. **Assuming service is constant.** In nearly every real queue it is random.

## Common pitfalls continued: averages, capacity and populations
<!-- bite: f7db7486-5779-4d8f-a39e-1b77ff2e1a5b -->

4. **Treating the mean gap as every gap.** A mean of $5$ minutes still allows two arrivals a minute apart, then none for ten (worked example 1).
5. **Confusing capacity with the number of servers.** Capacity limits how many fit in the system; servers are who serves them. Ten chairs and two doctors are different numbers.
6. **Keeping a finite arrival rate constant.** Once $18$ of $20$ booked patients have come, only $2$ arrivals remain possible (worked example 3).

Next lesson covers what happens inside the line: customers who leave, switch lines, or never join, the rules for who goes next, and Kendall's shorthand for writing a queue in a few letters.

## Limits: averages hide the bunching that makes queues
<!-- bite: befc9c4b-d92b-4f49-9ba0-682eb06a4824 -->

- **A mean gap is not a timetable.** Queues form in the bunching the average hides: three arrivals in one minute still queue, even at a polite mean rate.
- **Rates move.** An arrival rate of $12$ per hour over a day can be $30$ at lunchtime and $3$ in the evening; one reciprocal describes one period only.
- **Finite and infinite are modelling choices.** Calling a fuel station's population infinite says the expected number is not known, not that customers are literally endless.

## Check your understanding
<!-- bite: b32cb575-4490-4545-b7fd-ff648183fcd5 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3cfac326" -->
   A row of ATMs where each machine has its own line is which configuration?

   - [ ] Single queue, single server
   - [ ] Single queue, multiple servers
   - [x] Multiple queues, multiple servers
   - [ ] Not a queueing system

   <details><summary>Answer</summary>

   Multiple queues, multiple servers: each ATM is a server with its own line.

   </details>

2. <!-- q: exact id="df0f36d7" answer="4" -->
   Customers arrive at an average rate of 15 per hour. What is the average inter-arrival time, in minutes?

   <details><summary>Answer</summary>

   4 minutes: 60 minutes ÷ 15 arrivals.

   </details>

3. <!-- q: mcq id="b863fed3" -->
   A dentist has 12 appointments booked today. What kind of calling population is this?

   - [x] Finite, because the number of possible customers is known
   - [ ] Infinite, because anyone could walk in
   - [ ] It is the system capacity
   - [ ] It has no calling population

   <details><summary>Answer</summary>

   Finite. With a finite population, arrivals depend on how many are already in the system: once 10 have come, only 2 can still arrive.

   </details>

4. <!-- q: gap id="d510c148" answers="arrival|arrivals;servicing|service;departure|departures" -->
   The three major events in a queueing system are ___, ___ and ___.

   <details><summary>Answer</summary>

   Arrival, servicing (start of service) and departure.

   </details>

5. <!-- q: open id="0a493fdb" -->
   A clinic's waiting room has 8 chairs, and people who find it full go elsewhere. The clinic serves an area of 50,000 people. Which characteristic is the 8 chairs, and which is the 50,000? Why are they different?

   <details><summary>Answer</summary>

   The 8 chairs are the system capacity, the limit on how many can be in the system. The 50,000 people are the calling population, the pool who could come. They are separate: a large population can still be held back by a small waiting room.

   </details>

## Check your understanding: worked problems
<!-- bite: dcde98c4-edba-43d7-8106-f7866fd2d6c5 -->

Formula first, then the values, on each calculable one.

1. <!-- q: exact id="156c424a" answer="3" -->
   Customers arrive at an average rate of $20$ per hour. What is the average inter-arrival time, in minutes?

   <details><summary>Answer</summary>

   Formula: mean gap $= 60 / \text{rate} = 60 / 20 = \mathbf{3}$ minutes.

   </details>

2. <!-- q: exact id="b59bbb27" answer="10" -->
   Arrivals at a kiosk average one every $6$ minutes. What is the arrival rate, in arrivals per hour?

   <details><summary>Answer</summary>

   Formula: rate $= 60 / \text{mean gap} = 60 / 6 = \mathbf{10}$ arrivals per hour — the same reciprocal, read backwards.

   </details>

3. <!-- q: exact id="d2934f08" answer="15" -->
   A server's mean service time is $4$ minutes per customer. What is the service rate, in customers per hour, working flat out?

   <details><summary>Answer</summary>

   Formula: service rate $= 1 / \text{mean service time} = 1/4$ per minute $= 0.25 \times 60 = \mathbf{15}$ customers per hour.

   </details>

4. <!-- q: open id="b33d9aa8" -->
   A theatre has $300$ seats filled from booked tickets, and its foyer can hold $80$ people. Its turnstiles are $12$ in a row, each with its own line. Name the calling population, the system capacity and the configuration, and give one number that is none of those three.

   <details><summary>Answer</summary>

   Calling population: $300$ booked ticket holders (finite — once they have all come, nobody else can arrive). System capacity: $80$, the foyer limit on how many can be in the system. Configuration: multiple queues, multiple servers, since each turnstile has its own line. The number of servers is $12$ turnstiles, which is none of the three characteristics above.

   </details>

## Before moving on
<!-- bite: d12ccc19-04bc-46e7-ad45-fb6ba743f023 -->

You can describe a queueing system's events, configuration and characteristics. **Next:** [[systems-simulation/13-queueing-systems-2|13 — Queueing Systems 2]]: queue behaviour, discipline and Kendall's notation.

## Related
<!-- bite: 28f8f7ce-f34c-4e57-8f7b-e0c2bd170480 -->

- Previous: [[systems-simulation/11-discrete-event-simulation|11 — Discrete-Event Simulation]] — the clock jumping from event to event.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: 522934cd-44ae-43c4-89de-e346902a78d6 -->

**Level:** Beginner. **Covers:** what a queueing system is, the three major events, the three configurations and the seven characteristics.

**Where it sits:** part 1 of 2 on queueing systems.

**Source:** the author's own SSG 418 and SSG 517 study notes, section 2. The diagram comes from `scripts/diagrams/systems_simulation.py`.

Brought to standard on 2026-12-13: a question opening line, an everyday-picture bite, the seven characteristics retitled as the terms list, three formula-first worked examples (an arrival rate turned into a mean gap, a mean service time turned into a service rate, and a population of $20$ traced against a capacity of $10$ chairs) each pictured from `scripts/diagrams/systems_simulation.py`, pitfalls extended from three to six in two bites, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
