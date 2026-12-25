---
id: 1cc47624-e826-40bf-ab9a-3a1cd6366887
---

# The M/M/c Queue

**The M/M/c queue is the multi-server version of M/M/1: exponential gaps between arrivals, exponential service, and c identical servers fed by one shared line.**

## Before you start
<!-- bite: 6c1b326f-07fd-48be-b196-817f9aa2cb87 -->

You should have read [[systems-simulation/16-littles-law-and-the-mm1-queue|16 — Little's Law and the M/M/1 Queue]].

After this lesson you will be able to:

1. state the stability condition for c servers;
2. compute P0, the probability of waiting, Lq, Wq, W and L for an M/M/c queue;
3. check the formulas collapse to M/M/1 when c = 1.

## What the M/M/c queue is
<!-- bite: 695c7031-1996-4913-b9d1-6e60195672dc -->

[[systems-simulation/16-littles-law-and-the-mm1-queue|Lesson 16]] handled one server. But what changes with two tellers instead of one? A bank with three tellers and one snake line is M/M/3.

The formulas here are the standard textbook results, often called Erlang C after the probability of waiting. **The author's notebook photos for this part were unreadable, so these were added from standard queueing theory: compare them with your own notes.**

## Think of it like this
<!-- bite: 93e92d32-3151-44af-b5c5-b6a5050aa27b -->

Think of a bank with one snake line feeding three tellers, against the same bank with three separate lines, one per teller. In the snake line nobody stands behind a slow teller while a fast one sits idle: the next free teller takes the front of the line. Pooling the servers into one queue is exactly what makes M/M/c different from three M/M/1 queues side by side.

**Where the analogy stops working.** Real tellers differ in speed and drop out at lunch, while M/M/c assumes c identical servers at one fixed rate $\mu$ each, always working. The formulas buy their exactness with those assumptions.

## Terms used in the M/M/c queue
<!-- bite: 57ea3315-0ad9-441b-b1dd-0babeb6b8a4b -->

1. **Offered load $a$:** This is $\lambda/\mu$, how many servers' worth of work arrives each unit time.
2. **Utilisation per server $\rho$:** This is $a/c = \lambda/(c\mu)$, the busy fraction of one server, and it must be below $1$.
3. **$P_0$:** This is the probability the system is empty, nobody waiting and every server free.
4. **Probability of waiting:** This is also called Erlang C. It is the chance an arrival finds all $c$ servers busy and must queue.

## Terms used in the M/M/c queue: the averages
<!-- bite: 69537ff7-804c-46d4-a9e4-5ea5b24faccb -->

5. **$L_q$ and $W_q$:** These are the average number waiting and the average wait in the queue, linked by $W_q = L_q/\lambda$.
6. **$W$ and $L$:** These add the service back in: $W = W_q + 1/\mu$ and $L = L_q + a$, Little's law from [[systems-simulation/16-littles-law-and-the-mm1-queue|lesson 16]].

## Two loads to keep apart
<!-- bite: 6c386cd1-5e99-4ac4-a35d-024b27a5d827 -->

1. **Offered load:** a = λ/μ. It is how many servers' worth of work arrives. With a = 1.5, the arrivals would keep one and a half servers busy.
2. **Utilisation per server:** ρ = λ/(cμ) = a/c. It must be **less than 1** for the queue to be stable.

## The formulas
<!-- bite: 4f263afe-bd69-49c5-8247-d68038ee9291 -->

1. **Probability the system is empty:**
$$P_0 = \left[\sum_{n=0}^{c-1}\frac{a^n}{n!} + \frac{a^c}{c!}\cdot\frac{1}{1-\rho}\right]^{-1}$$
2. **Probability an arriving customer has to wait** (Erlang C):
$$P(\text{wait}) = \frac{a^c}{c!\,(1-\rho)}\,P_0$$
3. **Average queue length:** $L_q = P(\text{wait})\cdot\dfrac{\rho}{1-\rho}$
4. **Average wait in queue:** $W_q = \dfrac{L_q}{\lambda}$
5. **Average time in system:** $W = W_q + \dfrac{1}{\mu}$
6. **Average number in system:** $L = L_q + a$, which is Little's law again.

## Seeing the formulas: the system they describe
<!-- bite: 52634537-b5c9-48a6-b32e-e80d8368fb8c -->

![The M/M/c system the formulas describe: customers arrive at rate lambda to one shared line, are served by c identical servers each at rate mu, giving offered load a and per-server utilisation rho, and the probability an arrival must wait is the Erlang C probability.](images/ss-15-system.svg)

## Worked example 1: two servers, the corrected example
<!-- bite: 7bf3b757-8ec3-467e-93d4-a1fc4da6ef49 -->

**Formula.** $a = \lambda/\mu$ and $\rho = a/c$ first; then $P_0$ from its sum-plus-last-term form, $P(\text{wait})$, and $L_q = P(\text{wait})\rho/(1-\rho)$.

**Knowns:** $\lambda = 2$ per minute, $\mu = 1.5$ per minute, $c = 2$. **Want:** $a$, $\rho$, $P_0$, $P(\text{wait})$, $L_q$, $W_q = ?$

## Worked example 1 continued: two servers
<!-- bite: be29a56e-800c-4c5a-bb56-2c53f090ae47 -->

λ = 2 per minute, μ = 1.5 per minute, c = 2.

1. a = 2 ÷ 1.5 = 1.333, and ρ = 1.333 ÷ 2 = 0.667, which is below 1, so the queue is stable.
2. The sum has n = 0 and n = 1: 1 + 1.333 = 2.333. The last term is (1.333² ÷ 2!) × 1/(1 − 0.667) = 0.889 × 3 = 2.667. So P0 = 1 ÷ (2.333 + 2.667) = 1 ÷ 5 = 0.2.
3. P(wait) = 2.667 × 0.2 = 0.533. About half of arrivals have to wait.
4. Lq = 0.533 × (0.667 ÷ 0.333) = 0.533 × 2 = 1.07 customers.
5. Wq = 1.07 ÷ 2 = 0.53 minutes.

**Correction:** the source notes work this example as P0 = 1/(1 + 1.333 + 1.778/0.333) = 0.130, which leaves out the 2! in the last term (1.778/0.333 should be 1.778/2 × 3 = 2.667). With the 2! put back, P0 = 0.2 and the figures above follow.

## Seeing worked example 1
<!-- bite: c7f6683d-9225-4fb8-a0f5-02ec885972e7 -->

![The two-server example per minute with lambda 2 and mu 1.5: offered load 1.333, utilisation per server 0.667, empty probability 0.2, waiting probability 0.533, average queue 1.07, and average wait 0.53 minutes.](images/ss-15-two-servers.svg)

## Worked example 2: three servers, a busier bank
<!-- bite: 7ae5f685-71c0-4276-a33c-1d3d5357f977 -->

**Formula.** The same $P_0$ sum, now with three terms ($n = 0, 1, 2$) before the last term.

**Knowns:** $\lambda = 6$ per minute, $\mu = 3$ per minute, $c = 3$. **Want:** $a$, $\rho$, $P_0$, $P(\text{wait})$, $L_q$, $W_q = ?$

## Worked example 2 continued: one in nine moments, empty
<!-- bite: 83f247d8-4d6b-4b69-a2f8-5af76dee8244 -->

**Put in the values:** $a = 6/3 = \mathbf{2}$; $\rho = a/c = 2/3 \approx \mathbf{0.667}$, stable.

1. Sum: $1 + 2 + 2^2/2! = 1 + 2 + 2 = 5$. Last term: $(2^3/3!)/(1 - 2/3) = (8/6)/(1/3) = 4$, so $P_0 = 1/(5 + 4) = \mathbf{1/9 \approx 0.111}$.
2. $P(\text{wait}) = 4 \times 1/9 = \mathbf{4/9 \approx 0.444}$.
3. $L_q = (4/9) \times (0.667/0.333) = \mathbf{8/9 \approx 0.889}$ customers; $W_q = L_q/\lambda \approx \mathbf{0.148}$ minutes, under nine seconds.

## Seeing worked example 2
<!-- bite: 1bc80844-a1bc-4a67-819c-9393f7abc8b0 -->

![A fresh three-server case per minute with lambda 6 and mu 3: offered load 2, utilisation per server two thirds, empty probability one ninth, waiting probability four ninths, average queue eight ninths, and an average wait of 0.148 minutes.](images/ss-15-three-servers.svg)

## Check your understanding: P0 and the chance of waiting
<!-- bite: c4f403ab-ad1f-4b27-8fb1-775ec1b7bcd1 -->

Try each one before you open the answer.

1. <!-- q: exact id="5d7433b7" answer="0.75" -->
   An M/M/2 queue has $\lambda = 6$ and $\mu = 4$ per hour. What is the utilisation $\rho$ of each server?

   <details><summary>Answer</summary>

   Formula: $\rho = \lambda/(c\mu) = 6/(2 \times 4) = \mathbf{0.75}$.

   </details>

2. <!-- q: exact id="ffb04781" answer="0.14286" sigfigs="3" -->
   An M/M/2 queue has $\lambda = 3$ and $\mu = 2$ per hour. What is $P_0$, the chance the system is empty?

   <details><summary>Answer</summary>

   Formula: $a = \lambda/\mu = 1.5$, $\rho = a/c = 0.75$. $P_0 = [1 + 1.5 + \frac{1.5^2}{2!} \cdot \frac{1}{0.25}]^{-1} = [2.5 + 4.5]^{-1} = 1/7 \approx \mathbf{0.143}$.

   </details>

3. <!-- q: exact id="c8838438" answer="0.64286" sigfigs="3" -->
   An M/M/2 queue has $\lambda = 3$ and $\mu = 2$ per hour, so $a = 1.5$, $\rho = 0.75$ and $P_0 = 1/7$. What is $P(\text{wait})$, the chance an arrival has to wait?

   <details><summary>Answer</summary>

   Formula: $P(\text{wait}) = \frac{a^c}{c!\,(1-\rho)} P_0 = \frac{2.25}{2 \times 0.25} \times \frac{1}{7} = 4.5/7 \approx \mathbf{0.643}$.

   </details>


## Worked example 3: how many servers does stability need?
<!-- bite: b992a1d4-9362-4b59-9b2d-009351486acd -->

**Formula.** Stability is $\rho = \lambda/(c\mu) < 1$, rearranged as $c > \lambda/\mu = a$: the server count must beat the offered load.

**Knowns:** $\lambda = 7$ per minute, $\mu = 3$ per minute, so $a = 7/3 \approx 2.33$. **Want:** the fewest stable $c$, and its $P_0$ and $L_q = ?$

## Worked example 3 continued: two is not enough, three is
<!-- bite: db6da4c5-d026-4348-ab04-6db3f8481bbe -->

**Put in the values:** with $c = 2$, $\rho = 7/(2 \times 3) = 7/6 \approx \mathbf{1.17 > 1}$: unstable, the line grows without limit. With $c = 3$, $\rho = 7/9 \approx \mathbf{0.778}$: stable, with $P_0 \approx \mathbf{0.064}$, $P(\text{wait}) \approx 0.611$ and $L_q \approx \mathbf{2.14}$ customers.

## Seeing worked example 3
<!-- bite: 6918636e-732a-4bfe-b732-b8372a443a04 -->

![Stability for lambda 7 and mu 3 per minute, an offered load of 2.33 servers worth of work: two servers give utilisation 1.17 and an unstable growing queue, while three servers give 0.78 and a stable queue with empty probability 0.064 and average queue 2.14.](images/ss-15-stability.svg)

## Check your understanding: how many servers
<!-- bite: 74e67702-6f70-494e-8397-70bf22f64b7c -->

Try each one before you open the answer.

1. <!-- q: exact id="77bbbf9b" answer="3" -->
   Customers arrive at $\lambda = 10$ per hour, and each server handles $\mu = 4$ per hour. What is the smallest number of servers $c$ that keeps the queue stable?

   <details><summary>Answer</summary>

   Formula: stable when $\lambda < c\mu$, so $c > 10/4 = 2.5$. The smallest whole $c$ is $\mathbf{3}$.

   </details>

2. <!-- q: exact id="5d344327" answer="4" -->
   Customers arrive at $\lambda = 12$ per hour, and each server handles $\mu = 4$ per hour. What is the smallest stable $c$?

   <details><summary>Answer</summary>

   Formula: $c > 12/4 = 3$. At $c = 3$, $\rho = 1$ exactly and the queue still grows, so $c = \mathbf{4}$.

   </details>

3. <!-- q: exact id="07427253" answer="0.778" sigfigs="3" -->
   An M/M/3 queue has $\lambda = 7$ and $\mu = 3$ per hour. What is $\rho$?

   <details><summary>Answer</summary>

   Formula: $\rho = \lambda/(c\mu) = 7/9 \approx \mathbf{0.778}$, below 1, so it is stable.

   </details>


## Worked example 4: the sanity check: c = 1
<!-- bite: 8766e3cc-673a-41e9-9475-06f69547f30b -->

With one server the formulas should give M/M/1. With c = 1, a = ρ and the sum is just 1, so P0 = 1 ÷ (1 + ρ/(1 − ρ)) = 1 − ρ. Then P(wait) = ρ/(1 − ρ) × (1 − ρ) = ρ, and Lq = ρ × ρ/(1 − ρ) = ρ²/(1 − ρ). Both match [[systems-simulation/16-littles-law-and-the-mm1-queue|lesson 16]]. ✓ In numbers, with $\lambda = 4$ and $\mu = 6$ per hour: $P_0 = 1/(1 + (2/3)/(1/3)) = \mathbf{1/3}$, $P(\text{wait}) = \mathbf{2/3}$, and $L_q = \mathbf{4/3}$ customers — the M/M/1 answers for the same rates.

## Seeing worked example 4
<!-- bite: 461d748f-e0f0-491f-bba9-4c57b02340c9 -->

![The c equals 1 check with lambda 4 and mu 6 per hour: both the M/M/c and M/M/1 formulas give an empty probability of one third, a waiting probability of two thirds, and an average queue of four thirds.](images/ss-15-c1-check.svg)

## Common pitfalls
<!-- bite: 0a244435-78fb-4cb1-a62f-94a723c60566 -->

1. **Using λ/μ as the stability test.** For c servers it is λ/(cμ) < 1. Two servers can handle a = 1.5, one cannot.
2. **Forgetting the factorials.** Both $a^n/n!$ in the sum and $a^c/c!$ in the last term need them.
3. **Thinking c servers means c times less waiting.** Pooling helps more than that at high load, and less at low load; compute it.

## Common pitfalls continued: loads and tails
<!-- bite: 13b5b3e2-1ae7-4cf0-b65d-b86cd404d8da -->

4. **Testing stability with a instead of rho.** $a = 2.33$ is fine for three servers and fatal for two; only $a/c < 1$ is the test.
5. **Reading P(wait) as the utilisation.** At $\rho = 0.667$ in worked example 1, $P(\text{wait})$ is $0.533$: most arrivals wait less often than the servers are busy, because an arrival between busy moments finds a free server.
6. **Trusting the sum without the last term.** The $a^c/(c!(1-\rho))$ tail is usually the biggest part of the $P_0$ denominator at high load.

That ends the queueing theory. Every one of these formulas assumed random arrival and service times. Next part asks where randomness in a simulation comes from: random numbers, starting with what makes a number "random" at all.

## Limits: identical servers, exponential times, no walls
<!-- bite: 23e414d7-b347-4ead-9f58-e86ff5621ce0 -->

- **Servers are identical here.** A trainee teller beside a veteran is not M/M/c; the pooled rate $c\mu$ assumes every server works at $\mu$.
- **The formulas assume room for everyone.** With a capacity limit or a finite calling population ([[systems-simulation/13-queueing-systems-2|lesson 13]]'s $N$ and $K$), $P(\text{wait})$ changes shape.
- **Near rho 1, small rate errors explode.** A $\mu$ overestimated by a little can move $\rho$ from $0.95$ to over $1$, where the formulas stop giving averages at all.

## Check your understanding
<!-- bite: c9069c67-dcac-41bc-a891-96a440edc2cd -->

Try each one before you open the answer.

1. <!-- q: mcq id="ca7aa7ba" -->
   Customers arrive at λ = 5 per minute, each server handles μ = 2 per minute. What is the fewest servers that keeps the queue stable?

   - [ ] 2
   - [x] 3
   - [ ] 4
   - [ ] 5

   <details><summary>Answer</summary>

   3. Stability needs ρ = λ/(cμ) < 1, so c > 5/2 = 2.5. Two servers give ρ = 1.25; three give 0.83.

   </details>

2. <!-- q: exact id="807c7d24" answer="0.142857" sigfigs="2" accept="1/7" -->
   An M/M/2 queue has λ = 3 per minute and μ = 2 per minute. What is P0, the probability the system is empty?

   <details><summary>Answer</summary>

   1/7 ≈ 0.14. a = 1.5 and ρ = 0.75. The sum is 1 + 1.5 = 2.5. The last term is (1.5²/2!) × 1/(1 − 0.75) = 1.125 × 4 = 4.5. P0 = 1/(2.5 + 4.5) = 1/7.

   </details>

3. <!-- q: exact id="c03cdb04" answer="0.642857" sigfigs="2" accept="9/14" -->
   Same M/M/2 queue: λ = 3, μ = 2 per minute, so a = 1.5, ρ = 0.75 and P0 = 1/7. What is the probability an arriving customer has to wait?

   <details><summary>Answer</summary>

   9/14 ≈ 0.64: P(wait) = a²/(2!(1 − ρ)) × P0 = 2.25/0.5 × 1/7 = 4.5/7.

   </details>

4. <!-- q: exact id="a652bac6" answer="1.928571" sigfigs="2" accept="27/14" -->
   Same M/M/2 queue: ρ = 0.75 and P(wait) = 9/14. What is Lq, the average number waiting?

   <details><summary>Answer</summary>

   About 1.93: Lq = P(wait) × ρ/(1 − ρ) = (9/14) × 3 = 27/14.

   </details>

5. <!-- q: open id="3f881067" -->
   Show that the M/M/c formula for P0 becomes 1 − ρ when c = 1.

   <details><summary>Answer</summary>

   With c = 1, a = λ/μ = ρ. The sum runs from n = 0 to 0, so it is just 1. The last term is ρ¹/1! × 1/(1 − ρ) = ρ/(1 − ρ). So P0 = 1/(1 + ρ/(1 − ρ)) = 1/(1/(1 − ρ)) = 1 − ρ, the M/M/1 result.

   </details>

## Check your understanding: worked problems
<!-- bite: 595f6c8c-3423-4716-995e-7477bc7a5f21 -->

Formula first, then the values, on each calculable one.

1. <!-- q: exact id="2232b633" answer="3" -->
   Customers arrive at $\lambda = 11$ per minute and each server handles $\mu = 4$ per minute. What is the fewest number of servers that keeps the queue stable?

   <details><summary>Answer</summary>

   Formula: stability needs $c > \lambda/\mu = 11/4 = 2.75$, so $c = \mathbf{3}$ servers (two give $\rho = 11/8 > 1$; three give $11/12 < 1$).

   </details>

2. <!-- q: exact id="19588bb9" answer="0.230769" sigfigs="2" accept="3/13" -->
   An M/M/2 queue has $\lambda = 5$ per minute and $\mu = 4$ per minute. What is $P_0$, the probability the system is empty?

   <details><summary>Answer</summary>

   Formula: $a = 5/4 = 1.25$, $\rho = 0.625$. Sum: $1 + 1.25 = 2.25$. Last term: $(1.25^2/2!)/(1 - 0.625) = 0.78125/0.375 \approx 2.083$. So $P_0 = 1/(2.25 + 2.083) \approx \mathbf{0.231}$.

   </details>

3. <!-- q: exact id="481cb1ec" answer="0.480769" sigfigs="2" accept="25/52" -->
   Same M/M/2 queue: $\lambda = 5$, $\mu = 4$ per minute, with $P_0 \approx 0.231$ from the question above. What is the probability an arriving customer has to wait?

   <details><summary>Answer</summary>

   Formula: $P(\text{wait}) = [a^c/(c!(1-\rho))]P_0 \approx 2.083 \times 0.231 \approx \mathbf{0.481}$. About half of arrivals still queue, at $\rho = 0.625$.

   </details>

4. <!-- q: exact id="e7a75b93" answer="0.160256" sigfigs="2" -->
   Same M/M/2 queue: $\lambda = 5$ per minute, $\rho = 0.625$, $P(\text{wait}) \approx 0.481$. What is $W_q$, the average wait in the queue, in minutes?

   <details><summary>Answer</summary>

   Formula: $L_q = P(\text{wait}) \times \rho/(1-\rho) \approx 0.481 \times 1.667 \approx 0.801$ customers, then $W_q = L_q/\lambda \approx 0.801/5 \approx \mathbf{0.160}$ minutes.

   </details>

## Before moving on
<!-- bite: 00f93f18-de30-420e-b5fb-dc7585d4fbad -->

You can test an M/M/c queue for stability and compute its measures. **Next:** [[systems-simulation/18-random-numbers-1|18 — Random Numbers 1]].

## Related
<!-- bite: 7d781e04-720f-4b89-984e-63498a346d08 -->

- Previous: [[systems-simulation/16-littles-law-and-the-mm1-queue|16 — Little's Law and the M/M/1 Queue]] — one server, and the law linking crowd to waiting.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: 0beb6205-7ca0-408a-a22b-192c6ebc518c -->

**Level:** Intermediate. **Covers:** offered load and utilisation, the M/M/c (Erlang C) formulas, a two-server example and the c = 1 check.

**Where it sits:** lesson 17 of 49, the end of part 3 (discrete-event simulation and queues).

**Source:** the author's own SSG 517 study notes, section 3. The formulas are standard queueing theory added in the notes because the notebook photos were unreadable; check them against your own notes. The worked example is corrected as stated above.

Brought to standard on 2026-12-14: a question opening line, an everyday-picture bite and numbered terms lists; the corrected two-server example rebuilt as worked example 1, with a fresh three-server case, a stability-count case, and the c = 1 check in numbers — four formula-first examples each pictured from `scripts/diagrams/systems_simulation.py`, the new Seeing bite also fixing this lesson's two previously lonely formula equations; pitfalls extended from three to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
