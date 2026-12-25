---
id: 456e0417-3f69-4481-b894-09bbdfa9b206
---

# Queueing Systems 2: Behaviour, Discipline and Kendall's Notation

**Queue behaviour is what customers do while they wait, queue discipline is the rule for who is served next, and Kendall's notation is a few letters that describe a whole queueing system.**

## Before you start
<!-- bite: d01a15ab-5c3d-4500-afd8-820b8fe73295 -->

You should have read [[systems-simulation/12-queueing-systems-1|12 — Queueing Systems 1]].

After this lesson you will be able to:

1. tell balking, reneging and jockeying apart;
2. name five queue disciplines;
3. read and write Kendall's notation, such as M/M/1 or M/D/2/10.

## What queue behaviour and discipline are
<!-- bite: fe56a3b8-6785-4131-94d5-6122788ff3b7 -->

[[systems-simulation/12-queueing-systems-1|Lesson 12]] described a queue from the outside. But who goes next, and how do we write it all down? This lesson looks inside the line: first three things impatient customers do, then the rules for who is served next, then **Kendall's notation**, so "M/M/1" tells another analyst exactly what you mean.

## Think of it like this
<!-- bite: 9361be66-fee1-4c9b-9e2b-8e9ffbc73ed3 -->

Think of the queue for a popular bus in the evening. Some people see the line stretching round the corner and walk to another stop instead. Some join, watch two buses pass without stopping for them, and give up. Some, seeing a shorter line at the next stop's shelter, quietly move across to it.

Everyone in that queue is behaving, and the system is quietly choosing who gets served by its own rule. **Where the analogy stops working.** Real bus queues also have priorities nobody wrote down — the elderly, the person with a baby — while a queue discipline like FIFO is one stated rule applied to everyone. The notation ahead can only record the rule you actually state.

## Terms used in queue behaviour and discipline
<!-- bite: d772d635-c02d-442b-b44b-e3448f69aa3c -->

1. **Balking:** This is a customer seeing the line too long and never joining it.
2. **Reneging:** This is a customer joining the line and then leaving before service.
3. **Jockeying:** This is a customer leaving one line to join another they think is faster.
4. **Queue discipline:** This is the rule for choosing the next customer when a server becomes free.
5. **FIFO:** This is first in, first out: serve in order of arrival.
6. **Kendall's notation:** This is a short code, written $A/B/c/N/K$, that describes a whole queueing system in a few slots.

## Queue behaviour
<!-- bite: 54302f25-1501-4349-84ee-494f6f55f315 -->

1. **Balking:** the customer sees the line is too long and never joins.
2. **Reneging:** the customer joins, feels the line is moving too slowly, and leaves.
3. **Jockeying:** the customer leaves one line to join another they think is faster. This only makes sense when there are several queues.

At a fuel station: the driver who sees six cars and drives past has balked; the driver who waits ten minutes then leaves has reneged; the driver who moves to the next pump's shorter line is jockeying.

## Queue discipline
<!-- bite: 70b3b96b-a27f-4ab3-8ed4-c256f14445f1 -->

The rule for choosing the next customer when a server becomes free:

1. **FIFO, first in first out:** serve in order of arrival. This is the default, and it is the queue data structure.
2. **LIFO, last in first out:** serve the newest first, like plates on a stack.
3. **SIRO, service in random order:** pick anyone at random.
4. **SPT, shortest processing time first:** serve the quickest job next.
5. **PR, service by priority:** serve the most important first, such as emergencies in a hospital.

## Kendall's notation
<!-- bite: 092c0cab-b8f1-45e9-a94a-8a04d5156bfd -->

A queue is written **A/B/c/N/K**:

| Letter | Meaning |
| --- | --- |
| A | Inter-arrival time distribution |
| B | Service time distribution |
| c | Number of servers |
| N | System capacity |
| K | Size of the calling population |

The letters used for distributions:

1. **M:** exponential (the M is for "Markovian", or memoryless). Exponential gaps between arrivals mean the arrivals form a Poisson process.
2. **D:** deterministic, a constant time.
3. **G:** general, any distribution.
4. **$E_k$:** Erlang with $k$ phases.

When N and K are infinite you leave them off and write just A/B/c.

## Reading some examples
<!-- bite: 242fb7f5-4603-4d61-938f-2d1d82355a8d -->

1. **M/M/1:** exponential inter-arrival times, exponential service times, one server, unlimited capacity and population. The classic queue of [[systems-simulation/16-littles-law-and-the-mm1-queue|lesson 16]].
2. **M/D/2:** exponential arrivals, constant service time, two servers.
3. **M/G/1:** exponential arrivals, any service distribution, one server. [[systems-simulation/39-arena-3|Lesson 39]] uses it for a bank with normal service times.
4. **M/M/3/10:** exponential arrivals and service, three servers, at most 10 customers in the system.
5. **M/M/1/∞/50:** one server, unlimited capacity, a calling population of 50.

## Worked example 1: decoding $M/M/3/10$, slot by slot
<!-- bite: 5f18c39b-5d8d-4144-9a25-9e789430375a -->

**Template.** A queue is written $A/B/c/N/K$: arrival distribution, service distribution, number of servers, system capacity, calling population. Slots left off at the end are infinite.

**Knowns:** the code $M/M/3/10$. **Want:** one phrase per slot $=?$

## Worked example 1 continued: reading the four slots that are written
<!-- bite: 55f1064d-0af4-418a-8791-405483e3bb8c -->

**Put in the slots:**

1. **$A = M$:** exponential inter-arrival times, so Poisson arrivals.
2. **$B = M$:** exponential service times.
3. **$c = 3$:** three servers.
4. **$N = 10$:** at most $10$ customers in the system. **$K$ is left off:** the calling population is infinite.

Meaning: three exponential servers behind exponential arrivals, with room for ten in total and no stated limit on who may come.

## Seeing worked example 1
<!-- bite: dd70e646-d12c-4da2-9877-e994c6cdac32 -->

![Kendall notation A/B/c/N/K read slot by slot for the code M/M/3/10 with an infinite calling population: exponential arrivals, exponential service, three servers, capacity of 10, and unlimited population.](images/ss-11-kendall-slots.svg)

## Worked example 2: encoding a fresh queue, $M/D/3/20$
<!-- bite: 6c1dabf8-ff71-4967-a4d0-cbe088891a97 -->

**Template.** The same $A/B/c/N/K$, filled left to right; trailing infinite slots are left off.

**Knowns:** Poisson arrivals; every service takes exactly the same time; $3$ servers at one shared line; room for $20$ in the system; unlimited calling population. **Want:** the code $=?$

## Worked example 2 continued: four slots filled, the fifth left off
<!-- bite: f97f482a-720e-48fd-a0b2-0378e42b4f91 -->

**Put in the slots:** $A = M$ (Poisson arrivals are exponential gaps), $B = D$ (constant service), $c = 3$, $N = 20$, and $K$ left off because the population is infinite.

Assembled: $\mathbf{M/D/3/20}$. Reading it back: exponential arrivals, constant service, three servers, twenty places, unlimited population.

## Worked example 3: FIFO against SPT on three waiting jobs
<!-- bite: 84e16476-72f3-4929-b97c-877c38b8be6c -->

**Formula.** Departures on one server accumulate: each departure is the previous departure plus the next job's service time. The discipline only chooses the order of those additions.

**Knowns:** three jobs are already waiting at minute $0$, in arrival order $A$ ($6$ minutes), $B$ ($2$), $C$ ($4$). **Want:** the serving order and departures under FIFO and under SPT $=?$

## Worked example 3 continued: same jobs, same finish, different waits
<!-- bite: 89a46153-82ec-49d6-922c-032d36f84e54 -->

**Put in the values:**

1. **FIFO ($A, B, C$):** $A$ departs at $6$, $B$ at $6 + 2 = \mathbf{8}$, $C$ at $8 + 4 = \mathbf{12}$.
2. **SPT ($B, C, A$):** $B$ departs at $\mathbf{2}$, $C$ at $2 + 4 = \mathbf{6}$, $A$ at $6 + 6 = \mathbf{12}$.

The last departure is $12$ either way — the same work — but $B$ waits $6$ minutes under FIFO and none under SPT, while $A$ is delayed by the swap. A discipline redistributes waiting; it does not remove work.

## Seeing worked example 3
<!-- bite: 41135b32-c7ac-49b6-a779-ea013c00a0c5 -->

![One server with three waiting customers A needing 6 minutes, B needing 2 and C needing 4: under FIFO they depart at 6, 8 and 12, while under shortest processing time first B, C and A depart at 2, 6 and 12.](images/ss-11-discipline-order.svg)

## Worked example 4: three drivers at a fuel station
<!-- bite: fd8c9b40-7bf9-4ace-87eb-69ebf95a08d1 -->

**Setup.** Three pumps, each with its own line. Classify each driver by what they do, before any notation.

1. **Driver 1** sees six cars at the nearest pump and drives past without stopping. **Balking:** never joined.
2. **Driver 2** joins the middle line, waits ten minutes as it barely moves, and leaves for another station. **Reneging:** joined, then left.

## Worked example 4 continued: the third driver joins another line
<!-- bite: d42f9b84-2cce-4977-a9dc-2b47cb55fc1a -->

3. **Driver 3** leaves the middle line and joins the far pump's shorter line. **Jockeying:** switched lines, which needs at least two lines to exist.

The test in each case is joined-or-not and stayed-or-switched: balking never joins, reneging joins then leaves the system, jockeying joins another line instead.

## Seeing worked example 4
<!-- bite: 2efc5761-a5b4-457d-8426-259a08cff6d1 -->

![Three impatient drivers at a fuel station: a driver who sees six cars and drives past has balked, a driver who waits ten minutes and then leaves has reneged, and a driver who moves to the next pump shorter line has jockeyed.](images/ss-11-fuel-behaviour.svg)

## Common pitfalls
<!-- bite: 929ef363-8559-45a8-8e0d-733b49ee4e1f -->

1. **Mixing up balking and reneging.** Balking never joins; reneging joins, then leaves.
2. **Jockeying with one queue.** It needs at least two lines to switch between.
3. **Reading M as "many".** M means exponential (memoryless).
4. **Forgetting N and K default to infinity** when they are left off.
5. **Dropping a middle slot.** Only trailing infinite slots may be left off; $M/M/10$ would mean ten servers, not a capacity of ten.
6. **Applying a discipline to jobs in service.** A discipline chooses the next waiting customer when a server frees; in worked example 3 all three were already waiting.

We can now describe a queue fully. Next lesson gives the numbers to judge one by: delay, time in system and utilisation, and how to compute each from arrival and service times.

## Limits: a code names the shapes, not the rates
<!-- bite: 7709417f-9b07-49c7-b626-7cca5a083205 -->

- **$M/M/2$ carries no numbers.** It says exponential arrivals and service with two servers, but not how fast either is; the rates belong to the measures in [[systems-simulation/14-measuring-a-queue-1|lesson 14]].
- **SPT needs known service times.** Shortest-processing-time first can only be applied when the jobs' times are known before service starts, which is often false.
- **Behaviour is simplified into three moves.** Real customers also complain, ask to be served out of turn, or wait happily; the model keeps only balk, renege and jockey.

## Check your understanding
<!-- bite: a1ea1e93-e61d-4e56-8a2c-76ca13843c22 -->

Try each one before you open the answer.

1. <!-- q: mcq id="d27c9c30" -->
   A customer waits in a supermarket line for 15 minutes, gets fed up and walks out without buying. What is this?

   - [ ] Balking
   - [x] Reneging
   - [ ] Jockeying
   - [ ] LIFO

   <details><summary>Answer</summary>

   Reneging: joining, then leaving before service. Balking would be never joining at all.

   </details>

2. <!-- q: mcq id="52b4d310" -->
   A hospital emergency room treats the most seriously ill patient first, whatever their arrival time. Which discipline is this?

   - [ ] FIFO
   - [ ] SIRO
   - [ ] SPT
   - [x] PR

   <details><summary>Answer</summary>

   PR, service by priority.

   </details>

3. <!-- q: open id="f1628cf0" -->
   Write out in words what M/D/3/20 means.

   <details><summary>Answer</summary>

   Exponential inter-arrival times (so Poisson arrivals), constant (deterministic) service times, three servers, and room for at most 20 customers in the system. The calling population is infinite, since K is left off.

   </details>

4. <!-- q: exact id="d89c4ce3" answer="M/M/2" accept="m/m/2" -->
   A post office has two counters and one shared line. Arrivals are Poisson and service times are exponential. There is no limit on the line or the population. Write it in Kendall's notation.

   <details><summary>Answer</summary>

   M/M/2: M for exponential gaps between arrivals, M for exponential service, 2 servers. N and K are infinite, so they are left off.

   </details>

5. <!-- q: mcq id="a5380f69" -->
   In which configuration can jockeying happen?

   - [ ] Single queue, single server
   - [ ] Single queue, multiple servers
   - [x] Multiple queues, multiple servers
   - [ ] Any of them

   <details><summary>Answer</summary>

   Only with multiple queues: there must be another line to move to.

   </details>

## Check your understanding: worked problems
<!-- bite: 3ea61cfb-30c6-4048-88d0-0d3a9afa7605 -->

Fill the slots, or run the order, before you open the answer.

1. <!-- q: exact id="55227cd6" answer="G/M/1" accept="g/m/1" -->
   A workshop has one shared bench. Jobs arrive with exponential gaps, and service times follow any distribution at all. There is no limit on the queue or the population. Write it in Kendall's notation.

   <details><summary>Answer</summary>

   $\mathbf{G/M/1}$: $G$ for a general (any) service distribution, $M$ for exponential arrival gaps, $1$ server, and $N$ and $K$ infinite so left off.

   </details>

2. <!-- q: mcq id="6c1f7398" -->
   In $D/M/2/15/100$, what does the $15$ mean?

   - [ ] Fifteen servers
   - [x] Room for at most $15$ customers in the system
   - [ ] Fifteen arrivals per hour
   - [ ] A calling population of $15$

   <details><summary>Answer</summary>

   The fourth slot is $N$, the system capacity: at most $15$ in the system. The $2$ is the servers and the $100$ is the calling population.

   </details>

3. <!-- q: exact id="e3919330" answer="1" -->
   Three jobs are already waiting for one server at minute $0$: $X$ needs $5$ minutes, $Y$ needs $1$ minute and $Z$ needs $4$ minutes. Under SPT, at what minute does the first job depart?

   <details><summary>Answer</summary>

   SPT serves the shortest first: $Y$ ($1$ minute), departing at $0 + 1 = \mathbf{1}$. Then $Z$ would depart at $1 + 4 = 5$ and $X$ at $5 + 5 = 10$.

   </details>

4. <!-- q: open id="1f1ea218" -->
   At a multi-pump fuel station: (a) a driver sees the lines, judges them too long and drives on; (b) a driver joins a line, waits, and leaves without buying; (c) a driver in a long line moves to a shorter pump line. Name the behaviour in each case and the test that decides it.

   <details><summary>Answer</summary>

   (a) Balking — the test is whether the customer ever joined: no. (b) Reneging — joined, then left before service. (c) Jockeying — left one line for another, which needs at least two lines at the station.

   </details>

## Before moving on
<!-- bite: b08de0a9-e262-46b1-9321-5b6b9092c931 -->

You can name queue behaviours and disciplines, and read and write Kendall's notation. **Next:** [[systems-simulation/14-measuring-a-queue-1|14 — Measuring a Queue 1]]: the performance measures and how to compute them.

## Related
<!-- bite: 908e9947-8829-4aa7-b6df-a2298a6aa5dd -->

- Previous: [[systems-simulation/12-queueing-systems-1|12 — Queueing Systems 1]] — configurations and the seven characteristics of a queue.
- [[systems-simulation/index|Systems simulation map]]
- [[dsa/index|Data Structures and Algorithms]]: FIFO is the queue, LIFO the stack.

## About this lesson
<!-- bite: bc828ad0-08de-4964-a688-f4a60e500649 -->

**Level:** Beginner. **Covers:** balking, reneging and jockeying, five queue disciplines, and Kendall's A/B/c/N/K notation.

**Where it sits:** part 2 of 2 on queueing systems.

**Source:** the author's own SSG 418 and SSG 517 study notes, sections 2 and 3. The fuel station illustration and the extra Kendall examples are added for this lesson.

Brought to standard on 2026-12-13: a question opening line, an everyday-picture bite and a numbered terms list, four worked examples ($M/M/3/10$ decoded slot by slot, a fresh queue encoded as $M/D/3/20$, FIFO against SPT traced on three waiting jobs, and three fuel-station drivers classified) each pictured from `scripts/diagrams/systems_simulation.py`, pitfalls extended from four to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
