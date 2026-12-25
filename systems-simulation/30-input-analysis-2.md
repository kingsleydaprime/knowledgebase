---
id: 026023f6-920c-47b0-9614-caba6bc6bd43
---

# Input Analysis 2: Choosing a Distribution

**Choosing a distribution is step 2 of input analysis: picking the distribution that describes the data from a short list that covers nearly every simulation input.**

## Before you start
<!-- bite: 6444fa9d-ce7c-4f2c-a81d-f25cf46b86e9 -->

You should have read [[systems-simulation/29-input-analysis-1|29 — Input Analysis 1]].

After this lesson you will be able to:

1. ask the five questions that guide the choice of a distribution;
2. match common discrete and continuous distributions to their typical uses;
3. explain the link between Poisson counts and exponential gaps.

## What choosing a distribution means
<!-- bite: f968e3e4-ac6c-4b43-b855-e4b16fc224f7 -->

[[systems-simulation/29-input-analysis-1|Lesson 29]] gave the four steps of input analysis. But counts or times, lots of data or none: which distribution fits? There are dozens, and five questions narrow them to a shortlist. This lesson gives that list, the questions that narrow it down, and one link between two distributions that the whole of queueing rests on.

## Think of it like this
<!-- bite: 975662d2-b70b-4af3-a28c-bd648be2c00b -->

Think of choosing a key for a lock. You do not try every key on the ring: you look at the lock — its shape, its size, whether it is a padlock or a door lock — and two or three keys remain. The five questions in this lesson are that look at the lock: discrete or continuous, one variable or several, how much data, which experts, and what the process itself suggests.

**Where the analogy stops working.** A wrong key simply will not turn, while a wrong distribution turns smoothly and runs the whole simulation with quietly wrong tails. That is why the choice is followed by a goodness‑of‑fit test in [[systems-simulation/29-input-analysis-1|lesson 29]]'s step 4, not by confidence.

## Terms used in choosing a distribution
<!-- bite: f7e13ec0-9a29-4905-b200-ef1e76be3940 -->

1. **Discrete data:** This is data taking separate values, such as a count of arrivals per minute.
2. **Continuous data:** This is data taking any value in a range, such as a travel time in minutes.
3. **Poisson distribution:** This is the distribution of a count of independent arrivals in a fixed interval, written Poisson($\lambda$).
4. **Exponential gaps:** These are the times between Poisson arrivals, exponential with mean $1/\lambda$.

## Terms used in choosing a distribution: fallbacks
<!-- bite: 0a609ecc-edf1-4041-ab65-19b0d9cd1227 -->

5. **Triangular distribution:** This is a continuous distribution fixed by a minimum, a most likely value and a maximum, for expert estimates.
6. **Empirical distribution:** This is sampling directly from the data itself when no standard curve fits.

## The five questions
<!-- bite: 3d338452-2d81-489d-b163-0739e7cf299b -->

1. Is the data **discrete** (separate values, such as a count) or **continuous** (any value in a range, such as a time)?
2. Is it **univariate** (one variable) or **multivariate** (several that move together)?
3. How much data is there?
4. Are there experts you can ask about its nature?
5. If there is very little data, can you still guess a reasonable distribution from what you know about the process?

## Discrete distributions
<!-- bite: e350acba-2b75-4031-b1a6-d9367ad3ba49 -->

| Distribution | Typical use |
| --- | --- |
| Bernoulli(p) | One trial: success or failure. Does this part pass inspection? |
| Binomial(n, p) | Number of successes in n trials. How many of 20 parts pass? |
| Geometric(p) | Number of trials until the first success. How many calls until one answers? |
| Negative binomial | Number of trials until a fixed number of successes |
| Poisson(λ) | Count of arrivals in a time interval. How many cars per minute? |
| Empirical | The sample distribution taken from the data itself |

## Continuous distributions
<!-- bite: d554c9de-09f8-4f78-b09c-9c746f4e130b -->

| Distribution | Typical use |
| --- | --- |
| Uniform | Only the minimum and maximum are known |
| Triangular | Minimum, maximum and most likely value are known |
| Exponential(λ) | Inter-arrival times of a Poisson process; time between failures |
| Normal | Heights, weights, sample means, averages and sums |
| Beta | Data bounded between two limits, such as a fraction |
| Gamma, Weibull, Gumbel, lognormal | Reliability data, and job or repair times |
| Empirical | The sample distribution taken from the data itself |

## Worked example 1: fifteen arrivals an hour, counted two ways
<!-- bite: 5878433e-a3fc-4677-80d3-e06ec31ef051 -->

**Formula.** If the count per interval is Poisson($\lambda$), the gaps are exponential with mean $1/\lambda$ in the same time unit: mean gap $= 60/\lambda$ minutes when $\lambda$ is per hour.

**Knowns:** $\lambda = 15$ arrivals per hour. **Want:** the count distribution and the mean gap $=?$

## Worked example 1 continued: the Poisson-exponential link
<!-- bite: 24bf9a88-8f9a-4dc8-a881-52177388bf6a -->

**If the number of arrivals in an interval is Poisson, then the time between arrivals is exponential.** They are two descriptions of the same random process: one counts, one measures gaps. With λ = 12 arrivals per hour, the count per hour is Poisson(12) and the gap between arrivals is exponential with mean 1/12 hour = 5 minutes.

That is why M in Kendall's notation ([[systems-simulation/13-queueing-systems-2|lesson 13]]) means both "Poisson arrivals" and "exponential inter-arrival times".

## Seeing worked example 1
<!-- bite: b24902e1-37c8-47a3-9565-405ed14a1587 -->

![The Poisson-exponential link at 15 arrivals per hour: counting arrivals in one hour gives a Poisson count with mean 15, while measuring the gaps between the same arrivals gives exponential gaps with mean 60 divided by 15 equals 4 minutes, which is why M means both in queueing notation.](images/ss-28-poisson-link.svg)

## Worked example 2: matching data to a distribution
<!-- bite: ee5ff9ea-d952-4456-9735-f9c0f4ba2217 -->

**Setup.** Run the five questions on each input in the lesson's matching list and name the distribution it lands on.

1. **Vehicles per minute:** a count (discrete), independent arrivals — **Poisson**.
2. **Passengers per vehicle:** a small count with a fixed maximum — **binomial** or **empirical**.

## Worked example 2 continued: matching data to a distribution
<!-- bite: 4c4b875e-c2cc-4e73-84e5-2977059bcec1 -->

Some examples of the thinking:

1. **Vehicles arriving per minute at a junction:** a count, so discrete; arrivals happen independently, so **Poisson**.
2. **Passengers per vehicle:** a small count with a fixed maximum, so **binomial** or **empirical**.
3. **Travel speed:** continuous and roughly symmetric, so **normal**, or **lognormal** if it can't go below zero.
4. **Trip duration or repair time:** continuous, positive and skewed, so **gamma**, **Weibull** or **lognormal**.
5. **A brand-new process with no data:** ask an expert for the minimum, maximum and most likely time, and use **triangular**.

## Seeing worked example 2
<!-- bite: 213fdb3d-22fd-42d9-a5d2-7c5f94920343 -->

![Choosing a distribution by the kind of data first: a count of arrivals points to Poisson, a time between arrivals to exponential, and an expert minimum, most likely value and maximum to triangular.](images/ss-28-choose-flow.svg)

## Worked example 3: an expert's triangular, drawn
<!-- bite: f87ba417-f4c0-45a7-9a5e-af78622c1002 -->

**Formula.** Triangular(min, mode, max): probability rises linearly from $0$ at the minimum to a peak at the mode, then falls to $0$ at the maximum, enclosing area $1$.

**Knowns:** an expert gives minimum $5$, most likely $8$, maximum $20$ minutes for a new repair. **Want:** the distribution and its peak $=?$

## Worked example 3 continued: peak height from the area
<!-- bite: a160a28e-d23b-4441-b0e8-b3827c24a6d4 -->

**Put in the values:** the triangle has base $20 - 5 = 15$ and area $1$, so its peak height is $2/15 \approx \mathbf{0.133}$ at the mode $8$. The distribution is Triangular$(5, 8, 20)$ — all the expert's knowledge used, including the asymmetry toward long repairs.

## Seeing worked example 3
<!-- bite: ab602e13-8451-48fb-b603-156fd6c484eb -->

![The triangular distribution on 5 to 20 minutes with most likely value 8: probability rises linearly from 0 at the minimum 5 to its peak at the mode 8, then falls linearly to 0 at the maximum 20, enclosing total area 1.](images/ss-28-triangular.svg)

## Worked example 4: three airport inputs matched
<!-- bite: da591b45-4f48-4d65-b4e7-2186790caabd -->

**Setup.** Match three inputs for an airport taxi model, one question at a time.

1. **Passengers per shuttle:** a bounded count, at most the seats — **binomial** or **empirical**.
2. **Taxi speed:** continuous, roughly symmetric — **normal**, or **lognormal** if it cannot go below zero.
3. **Journey time:** continuous, positive and skewed — **gamma**, **Weibull** or **lognormal**.

## Seeing worked example 4
<!-- bite: e9870bef-9441-4d73-8ac3-2910a21c6e8c -->

![Matching three airport inputs to distributions: passengers per shuttle is a bounded count so binomial or empirical, taxi speed is continuous and roughly symmetric so normal or lognormal, and journey time is continuous, positive and skewed so gamma, Weibull or lognormal.](images/ss-28-matching.svg)

## Common pitfalls
<!-- bite: 3a60c219-d8ae-4a0a-9d37-6aca2ea6479b -->

1. **Using a continuous distribution for counts.** Customers per hour are whole numbers.
2. **Normal for times that must be positive.** A normal can go negative; lognormal or gamma can't.
3. **Forgetting the empirical option.** If nothing fits, sample from the data itself.
4. **Choosing by familiarity.** A comfortable normal for journey times invents negative journeys; the process, not habit, picks the family (worked example 4).
5. **Splitting Poisson from exponential.** Count data and gap data from the same arrivals are one process (worked example 1); modelling them with unrelated families double‑counts the randomness.
6. **Using triangular for measured data.** Triangular is for expert minima, modes and maxima; with real samples, fit and test instead ([[systems-simulation/29-input-analysis-1|lesson 29]] and [[systems-simulation/31-input-analysis-3|lesson 31]]).

This lesson assumed tidy data. Real data is often thin, lumpy, changing over time or correlated. Next lesson handles those four problems.

## Limits: a shortlist is a starting point, not a proof
<!-- bite: 5909cdb5-3b50-4cc1-96b2-f2db4a73cd66 -->

- **The five questions narrow, they do not settle.** Two honest modellers can land on gamma and lognormal for the same repair times; the goodness‑of‑fit test adjudicates.
- **Poisson needs independence.** Bursty arrivals — a train disgorging a crowd — break the Poisson/exponential link, however neat the mean gap looks.
- **Expert ranges are opinions.** A triangular from one expert (worked example 3) encodes one person's calm and optimism; sensitivity analysis in [[systems-simulation/31-input-analysis-3|lesson 31]] prices that risk.

## Check your understanding
<!-- bite: 07f213d6-b5f6-468b-8078-dce8d1f635fd -->

Try each one before you open the answer.

1. <!-- q: mcq id="564ae751" -->
   Calls arrive at a help desk as a Poisson process, averaging 20 per hour. What is the distribution of the time between calls?

   - [ ] Poisson with mean 20
   - [x] Exponential with mean 3 minutes
   - [ ] Normal with mean 3 minutes
   - [ ] Uniform from 0 to 6 minutes

   <details><summary>Answer</summary>

   Exponential with mean 60/20 = 3 minutes. Poisson counts go with exponential gaps.

   </details>

2. <!-- q: mcq id="7a8f2d21" -->
   A new machine has never run. An engineer says it will take at least 4 minutes per part, at most 10, and most likely 6. Which distribution should you use?

   - [ ] Uniform(4, 10)
   - [x] Triangular(4, 6, 10)
   - [ ] Exponential with mean 6
   - [ ] Poisson(6)

   <details><summary>Answer</summary>

   Triangular, since you know the minimum, the most likely value and the maximum. Uniform throws away the "most likely 6".

   </details>

3. <!-- q: mcq id="b2498875" -->
   Which distribution fits "the number of defective parts in a box of 25, when each part is defective with probability 0.04"?

   - [ ] Geometric
   - [x] Binomial(25, 0.04)
   - [ ] Exponential
   - [ ] Normal

   <details><summary>Answer</summary>

   Binomial: the number of successes (here, defects) in a fixed number of independent trials.

   </details>

4. <!-- q: open id="d8fd3d30" -->
   For an urban traffic model, name one discrete and one continuous input, and suggest a distribution for each.

   <details><summary>Answer</summary>

   For example. Discrete: vehicles arriving per minute, Poisson. Continuous: trip duration, gamma or lognormal (or the time between vehicles, exponential; or speed, normal).

   </details>

5. <!-- q: mcq id="cfc5c74e" -->
   Which of these is NOT one of the questions that guide the choice of a distribution?

   - [ ] Is the data discrete or continuous?
   - [ ] How much data is available?
   - [ ] Are there experts to ask?
   - [x] Which simulation software will be used?

   <details><summary>Answer</summary>

   The software doesn't decide the distribution; the data and the process do.

   </details>

## Check your understanding: worked problems
<!-- bite: 6f2a2d72-cd73-487c-924f-7f49f1ddddce -->

Match the process first, then compute, on each one.

1. <!-- q: exact id="b3b9669f" answer="2" -->
   Calls arrive as a Poisson process averaging $30$ per hour. What is the mean time between calls, in minutes?

   <details><summary>Answer</summary>

   Formula: exponential mean gap $= 60/\lambda = 60/30 = \mathbf{2}$ minutes. Poisson counts and exponential gaps are the same process.

   </details>

2. <!-- q: mcq id="d73a737a" -->
   A new pump has never run. An engineer says it takes at least $2$ minutes, at most $14$, and most likely $5$. Which distribution should you use, and why?

   - [ ] Uniform$(2, 14)$, because only bounds matter
   - [x] Triangular$(2, 5, 14)$, because the most likely value is known too
   - [ ] Exponential with mean $5$
   - [ ] Poisson$(5)$

   <details><summary>Answer</summary>

   Triangular: minimum, mode and maximum are exactly its three parameters, and uniform would throw away the "most likely $5$".

   </details>

3. <!-- q: mcq id="564d8dc1" -->
   A box holds $20$ bolts, each independently defective with probability $0.1$. Which distribution gives the number of defectives?

   - [ ] Geometric
   - [x] Binomial$(20, 0.1)$
   - [ ] Exponential
   - [ ] Normal

   <details><summary>Answer</summary>

   Binomial: a count of successes in a fixed number of independent trials, here defects among $20$ bolts.

   </details>

4. <!-- q: open id="d161f89e" -->
   For a hospital outpatients model, name one discrete and one continuous input, suggest a distribution for each, and give the question that decided it.

   <details><summary>Answer</summary>

   For example. Discrete: patients arriving per hour — a count, so Poisson, with exponential gaps between them. Continuous: consultation time — positive, skewed and bounded below by zero, so gamma or lognormal rather than a normal that could go negative. The deciding questions are the first of the five (discrete or continuous) and the physical process behind each variable.

   </details>

## Before moving on
<!-- bite: 1fd0e2db-d4a4-4b95-82e8-82e8a4eb5a3f -->

You can choose a distribution from the questions and the two tables, and explain the Poisson–exponential link. **Next:** [[systems-simulation/31-input-analysis-3|31 — Input Analysis 3]]: four common data challenges.

## Related
<!-- bite: 0c774457-8be0-4399-aa54-fa8c1bf456eb -->

- Previous: [[systems-simulation/29-input-analysis-1|29 — Input Analysis 1]] — garbage in, garbage out, and the four steps.
- [[systems-simulation/index|Systems simulation map]]
- [[mathematics/index|Mathematics]]: probability distributions in depth.

## About this lesson
<!-- bite: 075a5b41-eab1-44ca-84c1-0001bce9ecc4 -->

**Level:** Beginner to intermediate. **Covers:** the five questions, common discrete and continuous distributions, the Poisson–exponential link, and examples of matching data to a distribution.

**Where it sits:** part 2 of 3 on input analysis.

**Source:** the author's own SSG 517 study notes, sections 6 and 9 (Q3).

Brought to standard on 2026-12-14: a question opening line, an everyday-picture bite and numbered terms lists; four worked examples (the Poisson–exponential link at 15 per hour, matching inputs through the five questions, an expert triangular drawn to its peak, and three airport inputs matched) each pictured from `scripts/diagrams/systems_simulation.py`; pitfalls extended from three to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
