---
id: 5014f6db-38f7-445e-9a65-5aa3f840ea60
---

# Little's Law and the M/M/1 Queue

**Little's law links the average number in a queue to the arrival rate and the average time spent there, and the M/M/1 formulas give the exact long-run averages of a single-server queue with exponential gaps and service.**

## Before you start
<!-- bite: 20d71f32-3b04-42c4-876d-ace969871573 -->

You should have read [[systems-simulation/15-measuring-a-queue-2|15 — Measuring a Queue 2]].

After this lesson you will be able to:

1. state and use Little's law, for the whole system and for the queue alone;
2. use the M/M/1 formulas for ρ, L, Lq, W, Wq and P0;
3. explain why these formulas are used to check simulations.

## What Little's law and the M/M/1 formulas are
<!-- bite: 2ca687af-1ebd-4954-a896-436440f1784a -->

A hand simulation ([[systems-simulation/15-measuring-a-queue-2|lesson 15]]) measures one particular run. But can one law link crowd size to waiting time for every run? For some queues there are exact formulas for the averages over a very long run. **Little's law** works for almost any queue. The **M/M/1 formulas** work only for the classic single-server one.

They matter for simulation in a specific way: when a formula exists, you can run your simulation on that case and check it gives the formula's answer. That is a validation test ([[systems-simulation/34-verification-and-validation-2|lesson 34]]).

## Think of it like this
<!-- bite: 3ef9c0d0-cd28-447f-9bac-a0ce5bbfae9f -->

Think of shoppers in a supermarket. People stream in at the door, wander the aisles for a while, and stream out at the tills. At any moment the store holds some number of shoppers. That number is never mysterious: the faster people arrive, and the longer each one stays, the fuller the store gets.

Little's law is that intuition with the numbers filled in, and it works for queues exactly as for shops. **Where the analogy stops working.** A shop is not in steady state at opening time — it fills up from empty — and Little's law speaks of long-run averages, not of the first five minutes after the doors open.

## Terms used in Little's law and M/M/1
<!-- bite: 29e6235d-8871-4342-ac32-3fc026bec5cd -->

1. **Arrival rate $\lambda$:** This is how many customers arrive per unit time, such as $20$ per hour.
2. **Service rate $\mu$:** This is how many customers one server can finish per unit time, such as $5$ per hour.
3. **Average number in system $L$:** This is the mean total in the queue and in service together, and $L_q$ is the mean in the queue alone.
4. **Average time in system $W$:** This is the mean stay from arrival to departure, and $W_q$ is the mean wait in the queue alone.

## Terms used in Little's law and M/M/1: stability
<!-- bite: e4a2d8fc-c3e1-4972-9362-36ae0f2e07c7 -->

5. **Utilisation $\rho$:** This is the arrival rate divided by the service rate, $\lambda/\mu$, the fraction of time the server is busy.
6. **$P_0$:** This is the probability the system is empty, no queue and nobody being served.
7. **Steady state:** This is the long-run behaviour when the queue is stable, $\rho < 1$, so averages settle instead of growing forever.

## Little's law
<!-- bite: 7b9ff1c1-429a-4ec3-a13e-b3787f4247e6 -->

**The average number of customers in the system equals the arrival rate times the average time each customer spends in the system.**

$$L = \lambda W$$

The same law works for the queue alone: $L_q = \lambda W_q$, the average number waiting equals the arrival rate times the average wait.

It holds whatever the arrival and service distributions are, so it needs no special assumptions. Example: a shop gets 20 customers an hour and each spends 0.3 hours inside, so on average 20 × 0.3 = 6 customers are in the shop.

## Seeing Little's law
<!-- bite: 6cba5763-c508-4327-be96-5ecff69f1741 -->

![Little's law for a shop: customers arrive at 20 per hour, each stays on average 0.3 hours, so on average 20 times 0.3 equals 6 customers are inside, drawn as six shoppers in the shop.](images/ss-14-littles-law.svg)

## Worked example 1: six shoppers on average
<!-- bite: 47606cc1-54cf-4519-990a-3058d2a098b4 -->

**Formula.** $L = \lambda W$: average number in system equals arrival rate times average time in system. Rearranged, nothing is needed here because $L$ is already the subject.

**Knowns:** $\lambda = 20$ customers per hour, $W = 0.3$ hours. **Want:** $L = ?$

## Worked example 1 continued: the shop holds six, on average
<!-- bite: c7669aa3-778e-49f6-8f4a-429b66b2e150 -->

**Put in the values:** $L = 20 \times 0.3 = \mathbf{6}$ customers.

Meaning: over a long period the shop holds six shoppers at a typical moment — sometimes four, sometimes nine, six on average. The same law applied to the queue alone is $L_q = \lambda W_q$.

## Check your understanding: Little's law
<!-- bite: d93edaab-6aad-42ee-a0e4-c0f34e3bc414 -->

Try each one before you open the answer.

1. <!-- q: exact id="24848d87" answer="3" -->
   Customers arrive at $\lambda = 12$ per hour and each spends $W = 0.25$ hours in the system. What is $L$, the average number in the system?

   <details><summary>Answer</summary>

   Formula: $L = \lambda W = 12 \times 0.25 = \mathbf{3}$ customers.

   </details>

2. <!-- q: exact id="ec65f54f" answer="5" -->
   A system holds $L = 10$ customers on average, and each spends $W = 2$ hours in it. What is the arrival rate $\lambda$, per hour?

   <details><summary>Answer</summary>

   Formula: $L = \lambda W$, rearranged $\lambda = L/W = 10/2 = \mathbf{5}$ per hour.

   </details>

3. <!-- q: exact id="1a0be349" answer="1" -->
   Arrivals come at $\lambda = 6$ per hour, and each waits $W_q = 10$ minutes in the queue. What is $L_q$, the average number waiting?

   <details><summary>Answer</summary>

   Formula: $L_q = \lambda W_q$. Match units: $10$ minutes $= 1/6$ hour, so $L_q = 6 \times 1/6 = \mathbf{1}$.

   </details>


## The M/M/1 formulas
<!-- bite: 84289ea6-3b6e-424b-84e8-3c5917fff2d6 -->

Here λ is the arrival rate and μ the service rate, both per unit time. The queue is only stable if the server is fast enough: **ρ = λ/μ must be less than 1**, or the line grows forever.

1. **Utilisation:** $\rho = \dfrac{\lambda}{\mu}$
2. **Average number in system:** $L = \dfrac{\rho}{1-\rho}$
3. **Average number in queue:** $L_q = \dfrac{\rho^2}{1-\rho}$
4. **Average time in system:** $W = \dfrac{1}{\mu-\lambda}$
5. **Average wait in queue:** $W_q = \dfrac{\rho}{\mu-\lambda}$
6. **Probability the system is empty:** $P_0 = 1-\rho$

## Worked example 2: the pharmacy, in per-minute units
<!-- bite: 87dcfcae-86b6-47b2-aefd-7934213f9c3f -->

**Formula.** $\rho = \lambda/\mu$, $L_q = \rho^2/(1-\rho)$, $W_q = \rho/(\mu-\lambda)$, then check $L_q = \lambda W_q$.

**Knowns:** $\lambda = 10$ per hour $= 1/6$ per minute; mean service $3$ minutes, so $\mu = 1/3$ per minute. **Want:** $\rho$, $L_q$ and $W_q = ?$

## Worked example 2 continued: the pharmacy numbers
<!-- bite: eeda01b4-4e45-4036-bfe5-7eeb4a6aaf75 -->

From the Arena textbook: customers arrive at 10 per hour, so λ = 1/6 per minute. Service averages 3 minutes, so μ = 1/3 per minute.

1. ρ = (1/6) ÷ (1/3) = 0.5.
2. Lq = 0.5² ÷ (1 − 0.5) = 0.25 ÷ 0.5 = 0.5 customers waiting on average.
3. Wq = 0.5 ÷ (1/3 − 1/6) = 0.5 ÷ (1/6) = 3 minutes.
4. Check with Little's law: Lq = λ Wq = (1/6) × 3 = 0.5. ✓

The Arena run gave about a 3-minute wait and about 50% utilisation, so the simulation and the theory agree within sampling error. That agreement is evidence the model is built right.

## Seeing worked example 2
<!-- bite: 3051efc7-14f0-4b21-9080-d7ad20d6c5d9 -->

![The pharmacy M/M/1 numbers per minute: arrival rate one sixth, service rate one third, utilisation one half, average queue half a customer, average wait 3 minutes, checked by Little's law.](images/ss-14-pharmacy.svg)

## Worked example 3: a fresh M/M/1, lambda 3 against mu 5
<!-- bite: 077d7294-e111-4186-9833-88ac8c767a33 -->

**Formula.** $\rho = \lambda/\mu$; $L = \rho/(1-\rho)$; $L_q = \rho^2/(1-\rho)$; $W = 1/(\mu-\lambda)$; $W_q = \rho/(\mu-\lambda)$; $P_0 = 1-\rho$.

**Knowns:** $\lambda = 3$ per hour, $\mu = 5$ per hour. **Want:** all six measures $=?$

## Worked example 3 continued: busy 60 percent of the time
<!-- bite: b9301145-b284-4c7c-81c9-76cd05a13c47 -->

**Put in the values:** $\rho = 3/5 = \mathbf{0.6}$.

1. $L = 0.6/(1 - 0.6) = \mathbf{1.5}$ customers in the system on average.
2. $L_q = 0.6^2/0.4 = \mathbf{0.9}$ customers waiting on average.
3. $W = 1/(5 - 3) = 0.5$ hours $= \mathbf{30}$ minutes; $W_q = 0.6/2 = 0.3$ hours $= \mathbf{18}$ minutes.
4. $P_0 = 1 - 0.6 = \mathbf{0.4}$.

Check: $L_q = \lambda W_q = 3 \times 0.3 = 0.9$. ✓

## Seeing worked example 3
<!-- bite: 8dd3f3a8-313c-478f-8954-95d10538626f -->

![A fresh M/M/1 case per hour with lambda 3 and mu 5: utilisation 0.6, average in system 1.5, average queue 0.9, average time in system 30 minutes, and an empty probability of 0.4.](images/ss-14-mm1-case.svg)

## Check your understanding: the M/M/1 formulas
<!-- bite: b043af3e-771a-4823-9071-f3d50c7c4735 -->

Try each one before you open the answer.

1. <!-- q: exact id="af2d53b1" answer="0.8" -->
   An M/M/1 queue has $\lambda = 4$ and $\mu = 5$ per hour. What is the utilisation $\rho$?

   <details><summary>Answer</summary>

   Formula: $\rho = \lambda/\mu = 4/5 = \mathbf{0.8}$.

   </details>

2. <!-- q: exact id="2b61984e" answer="3" -->
   An M/M/1 queue has $\lambda = 3$ and $\mu = 4$ per hour. What is $L$, the average number in the system?

   <details><summary>Answer</summary>

   Formula: $\rho = 3/4 = 0.75$, then $L = \rho/(1 - \rho) = 0.75/0.25 = \mathbf{3}$.

   </details>

3. <!-- q: exact id="694c5ae2" answer="20" -->
   An M/M/1 queue has $\lambda = 9$ and $\mu = 12$ per hour. What is $W$, the average time in the system, in minutes?

   <details><summary>Answer</summary>

   Formula: $W = 1/(\mu - \lambda) = 1/3$ hour $= \mathbf{20}$ minutes.

   </details>


## Why the queue explodes near ρ = 1
<!-- bite: 6876b5ef-8cdc-459b-82ee-2ffa29233235 -->

The formula $L = \rho/(1-\rho)$ has $1 - \rho$ underneath, so as utilisation creeps towards 1 the queue grows without limit.

![A curve of the average number in an M/M/1 system against utilisation: L is 1 at rho 0.5, 4 at rho 0.8 and 9 at rho 0.9, rising steeply towards infinity as rho approaches 1.](images/ss-mm1-curve.svg)

Read three points off it: at 50% busy there is 1 customer on average, at 80% there are 4, at 90% there are 9. Going from 80% to 90% busy more than doubles the crowd. This is why a server that is "only" 90% busy can still have long queues.

## Worked example 4: at rho 0.9, nine in the system
<!-- bite: e2d73238-a1e8-4181-902c-19563261a82d -->

**Formula.** The same six, with $\lambda = 9$ per hour and $\mu = 10$ per hour.

**Knowns:** $\rho = 9/10 = 0.9$. **Want:** $L$, $L_q$, $W$, $W_q$ and $P_0 = ?$

## Worked example 4 continued: one server, barely keeping up
<!-- bite: 1675688b-902b-42e3-8214-8efb4868b6eb -->

**Put in the values:** $L = 0.9/0.1 = \mathbf{9}$ customers; $L_q = 0.81/0.1 = \mathbf{8.1}$ waiting; $W = 1/(10 - 9) = \mathbf{1}$ hour; $W_q = 0.9/1 = 0.9$ hours $= \mathbf{54}$ minutes; $P_0 = \mathbf{0.1}$.

Compare worked example 3: utilisation rose from $0.6$ to $0.9$, and the average wait tripled from $18$ to $54$ minutes. Near-full servers are the dangerous ones.

## Seeing worked example 4
<!-- bite: 49b755c4-94a2-4867-b88e-cfa7b0c40e14 -->

![Bars for the average number in an M/M/1 system at three utilisations: rho 0.5 gives L 1, rho 0.8 gives L 4, and rho 0.9 gives L 9, so the last step more than doubles the crowd.](images/ss-14-rho-bars.svg)

## Common pitfalls
<!-- bite: 5c8f9559-5e91-4e98-bf13-6b61f18419f9 -->

1. **Mixing units.** λ and μ must be per the same time unit, per minute or per hour, not one of each.
2. **Using the formulas when ρ ≥ 1.** The queue has no steady state; it just grows.
3. **Using M/M/1 for non-exponential times.** With normal or constant service, the formulas don't hold, and simulation (or M/G/1) is the tool.
4. **Mixing W and Wq.** W includes service; Wq is waiting only. W = Wq + 1/μ.
5. **Pairing the wrong halves of Little's law.** $L$ goes with $W$ and $L_q$ with $W_q$; $L = \lambda W_q$ mixes a crowd with only its waiting part.
6. **Rounding ρ early.** With $\rho = 0.9$, rounding to $1$ makes every $1 - \rho$ formula divide by zero; carry the fraction until the end.

Many systems have more than one server. Next lesson extends these formulas to c servers sharing one line: the M/M/c queue.

## Limits: exact averages, narrow assumptions
<!-- bite: afe05335-266d-44d8-aafb-96a46721f3c2 -->

- **Little's law is about long-run averages.** At opening time, or in one short hand-simulated run, the actual crowd need not equal $\lambda W$.
- **M/M/1 assumes exponential everything.** Constant or normal service times break the $\rho^2/(1-\rho)$ queue length, however correct $\rho$ looks.
- **Steady state needs rho below 1.** At or above it there is no average to predict: the queue simply grows.

## Check your understanding
<!-- bite: d2333dbd-eb93-4c8f-82b5-be10f240507d -->

Try each one before you open the answer.

1. <!-- q: exact id="a445279d" answer="3" -->
   A clinic receives 12 patients an hour, and each spends on average 0.25 hours there. By Little's law, how many patients are in the clinic on average?

   <details><summary>Answer</summary>

   3: L = λW = 12 × 0.25.

   </details>

2. <!-- q: exact id="c96c9e25" answer="0.666667" sigfigs="2" accept="2/3" -->
   An M/M/1 queue has λ = 4 per hour and μ = 6 per hour. What is the utilisation ρ?

   <details><summary>Answer</summary>

   2/3 ≈ 0.67: ρ = λ/μ = 4/6.

   </details>

3. <!-- q: exact id="3538859a" answer="2" -->
   An M/M/1 queue has λ = 4 per hour and μ = 6 per hour. What is L, the average number in the system?

   <details><summary>Answer</summary>

   2: L = ρ/(1 − ρ) = (2/3)/(1/3).

   </details>

4. <!-- q: exact id="944688bf" answer="20" -->
   An M/M/1 queue has λ = 4 per hour and μ = 6 per hour. What is Wq, the average wait in the queue, in minutes?

   <details><summary>Answer</summary>

   20 minutes. Wq = ρ/(μ − λ) = (2/3)/2 = 1/3 hour. Check with Little's law: Lq = ρ²/(1 − ρ) = 4/3, and Lq/λ = (4/3)/4 = 1/3 hour.

   </details>

5. <!-- q: mcq id="013600a0" -->
   An M/M/1 queue has λ = 10 per hour and μ = 8 per hour. What happens?

   - [ ] L = ρ/(1 − ρ) gives a sensible average
   - [x] ρ = 1.25 is above 1, so the queue grows without limit and has no steady state
   - [ ] The server is idle 25% of the time
   - [ ] The formulas work if you swap λ and μ

   <details><summary>Answer</summary>

   ρ = 10/8 = 1.25. Customers arrive faster than they can be served, so the line keeps growing and the formulas don't apply.

   </details>

6. <!-- q: open id="06b325d3" -->
   Why are the M/M/1 formulas useful even when the real system isn't M/M/1?

   <details><summary>Answer</summary>

   They let you check the simulation. Run the model with exponential inputs, compare its averages with the formulas, and if they agree within sampling error, the model's logic is probably right. Then change the inputs to the real, non-exponential ones, where only simulation gives the answer.

   </details>

## Check your understanding: worked problems
<!-- bite: ba41a367-fed2-40da-a8de-fc47e5378567 -->

Formula first, then the values, with units matched on each one.

1. <!-- q: exact id="01fb9126" answer="0.5" accept="1/2" -->
   A system holds $L = 8$ customers on average, with arrivals at $\lambda = 16$ per hour. By Little's law, what is the average time in the system $W$, in hours?

   <details><summary>Answer</summary>

   Formula: $L = \lambda W$, rearranged $W = L/\lambda = 8/16 = \mathbf{0.5}$ hours.

   </details>

2. <!-- q: exact id="71e620bf" answer="0.5" accept="1/2" -->
   An M/M/1 queue has $\lambda = 2$ per hour and $\mu = 4$ per hour. What is $L_q$, the average number waiting?

   <details><summary>Answer</summary>

   Formula: $\rho = \lambda/\mu = 0.5$, then $L_q = \rho^2/(1-\rho) = 0.25/0.5 = \mathbf{0.5}$ customers.

   </details>

3. <!-- q: exact id="267e105d" answer="15" -->
   Same M/M/1 queue: $\lambda = 2$ per hour, $\mu = 4$ per hour. What is $W_q$, the average wait in the queue, in minutes?

   <details><summary>Answer</summary>

   Formula: $W_q = \rho/(\mu-\lambda) = 0.5/2 = 0.25$ hours $= \mathbf{15}$ minutes. Check: $L_q = \lambda W_q = 2 \times 0.25 = 0.5$. ✓

   </details>

4. <!-- q: mcq id="0fda76bf" -->
   A queue is quoted with $\lambda = 60$ per hour and $\mu = 2$ per minute. What is $\rho$?

   - [ ] $30$, so the queue is hopeless
   - [x] $0.5$, once both rates share a unit
   - [ ] $2$, so it is just unstable
   - [ ] $1/30$, almost always empty

   <details><summary>Answer</summary>

   $0.5$. Convert first: $60$ per hour is $1$ per minute, so $\rho = 1/2$. The $30$ comes from dividing an hourly rate by a per-minute rate, which is the units trap.

   </details>

## Before moving on
<!-- bite: f81fd90c-c8a2-44d7-b61f-326fd41e1107 -->

You can use Little's law and the M/M/1 formulas, and explain why utilisation near 1 is dangerous. **Next:** [[systems-simulation/17-the-mmc-queue|17 — The M/M/c Queue]].

## Related
<!-- bite: 5fdab3db-c985-46c8-89d3-370e144d0b40 -->

- Previous: [[systems-simulation/15-measuring-a-queue-2|15 — Measuring a Queue 2]] — a full hand simulation and its measures.
- [[systems-simulation/index|Systems simulation map]]
- [[operations-research/18-queueing-theory|Queueing Theory]]: the same formulas from the operations research side.

## About this lesson
<!-- bite: cd689b66-0946-4833-8ddb-70e301608724 -->

**Level:** Beginner to intermediate. **Covers:** Little's law, the M/M/1 formulas, the pharmacy check, and why queues explode near full utilisation.

**Where it sits:** in part 3 (discrete-event simulation and queues).

**Source:** the author's own SSG 418 and SSG 517 study notes, section 3. The curve comes from `scripts/diagrams/systems_simulation.py`.

Brought to standard on 2026-12-14: a question opening line, an everyday-picture bite and numbered terms lists; four formula-first worked examples (Little's law for a shop, the pharmacy, a fresh M/M/1 with lambda 3 against mu 5, and a rho-0.9 case) each pictured from `scripts/diagrams/systems_simulation.py`, the first Seeing bite also fixing this lesson's previously lonely Little's-law equation; pitfalls extended from four to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 6 to 10 questions.
