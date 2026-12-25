---
id: dbfb137a-30c9-463e-a5c6-b40e112a9256
---

# PERT 3: All Paths and Deadlines for a Given Confidence

**The careful chance of meeting a deadline multiplies every path's own chance of finishing in time, instead of using the critical path alone.**

## Before you start
<!-- bite: 6ba5a20c-7e28-4a16-896b-2298ff2e7024 -->

You should have read [[planning-and-scheduling/20-pert-2|20 — PERT 2]].

After this lesson you will be able to:

1. explain why a near-critical path can matter as much as the critical one;
2. find the probability that all paths finish by a date;
3. find the time that gives a stated level of confidence.

## What all-paths PERT is
<!-- bite: 77e3f23c-1ddc-42b1-ba70-3007a70dfa4b -->

Can only the critical path make you late? No. Basic PERT in [[planning-and-scheduling/20-pert-2|lesson 20]] looks at the critical path alone, but a shorter path with a wide spread of times can run over too.

All-paths PERT gives every path its own chance of finishing by the deadline. Multiplying those chances treats the paths as independent, and that is the one assumption to keep in mind.

## Lesson exercise: lesson 20's method on a computer installation
<!-- bite: 8d0ade93-b342-4699-91e3-ca2b98abcb5d -->

Warm up with [[planning-and-scheduling/20-pert-2|lesson 20]]'s method before the new idea. A computer system's installation, times in weeks, with the columns given as **a, b, m** (watch the order):

| Activity | After | a | b | m |
|---|---|---|---|---|
| A Prepare facilities | none | 4 | 7 | 5 |
| B Train programmers | none | 6 | 10 | 8 |
| C Install hardware | A | 4 | 4 | 4 |
| D Prepare test data | B | 1 | 3 | 2 |
| E Prepare files | B | 2 | 4 | 2 |
| F Test and debug | C, D | 3 | 7 | 4 |
| G Train clerical staff | E | 2 | 2 | 2 |
| H Implement system | F, G | 3 | 6 | 4 |

Draw the arrow diagram, find the expected completion time, and the chance of finishing within $20$ weeks.

<details><summary>Check</summary>

$t_e$: A $5.17$, B $8$, C $4$, D $2$, E $2.33$, F $4.33$, G $2$, H $4.17$. Paths: B-D-F-H $= \mathbf{18.5}$; A-C-F-H $= 17.67$; B-E-G-H $= 16.5$. Expected completion: **18.5 weeks**.

$V_p = V_B + V_D + V_F + V_H = 0.444 + 0.111 + 0.444 + 0.25 = 1.25$, so $\sigma = 1.118$. $Z = \frac{20 - 18.5}{1.118} = 1.34$, giving **0.910, about 91%**.

![Assignment 2 arrow diagram with expected times: the critical path B, D, F, H through events 1, 3, 4, 6, 7 is orange, 18.5 weeks](images/ps-ax2.svg)

Notice A-C-F-H at $17.67$ is less than a week behind. This lesson shows why a near-critical path like that lowers the true chance.

</details>

## What goes wrong with "critical path only"
<!-- bite: 65209a84-c37c-423b-be80-10233b0f6fc2 -->

The critical path says 84% — but a second path, one day shorter with a bigger spread, is also waiting to be late. What is the real chance?

Last lesson we used only the critical path. That assumes the other paths have so much float they can never be late. Usually true. But picture two paths, one expected at 23 days with a small spread, and one at 22 days with a big spread. The second is "non-critical", yet it can easily run past 25 days. The project is only done when **every** path is done.

So the careful answer is: find each path's chance of finishing in time, using that path's own mean and variance, and **multiply** them. Multiplying is right if the paths are treated as independent, meaning one path running late tells you nothing about another.

## Think of it like this
<!-- bite: aa78bc8d-dbb7-4ccd-9490-a93dcdc62d6c -->

Think of a convoy that is only "arrived" when its slowest vehicle arrives. The lead truck is reliably almost-fast, but a second vehicle, usually a little quicker on average, breaks down often and sometimes takes far longer than the lead truck. Watching only the lead truck's arrival time tells you the convoy is fine $84\%$ of the time; watching every vehicle tells the truth, because the convoy waits for all of them.

A project is that convoy: every path must finish, so the chance of finishing is the chance that *each* path finishes — multiplied together.

**Where the analogy stops working.** Convoy vehicles' delays are mostly independent; project paths often share activities, so one shared activity running late drags several paths at once. Multiplying then *understates* the risk slightly, and the honest answer says the paths were treated as independent, as the multiplication assumes.

## Terms used in all-paths PERT
<!-- bite: 12936dd8-b99d-4f3e-8554-c685142f8a5c -->

1. **Near-critical path**: This is a path slightly shorter than the critical path in expected time, but with enough variance to finish late just as often.
2. **Path probability**: This is one path's own chance of finishing by the deadline, from its own mean and variance: $\Phi(Z)$ with that path's numbers.
3. **Joint probability**: This is the chance that *all* paths finish by the deadline, the product of the path probabilities when treated as independent.
4. **Confidence deadline**: This is the date $T = T_e + Z\sigma$ chosen so the stated confidence (such as $95\%$ at $Z = 1.64$) is met, rounded up to whole time units.

## Worked example 1: the e-library project, all four paths
<!-- bite: ac92df1d-41eb-4ed7-b535-03a06ae53a26 -->

**Formula.** For each path: $Z = (T - \text{path mean})/\sqrt{\text{path variance}}$, $P_{\text{path}} = \Phi(Z)$. Joint chance $= \prod P_{\text{path}}$ over all paths, treated as independent.

**Knowns:** the e-library activities with expected times and variances, and the deadline $T = 25$ days, in the next section.

**Want:** each path's probability, and the chance all finish by day $25$ $=$ ?

## The worked example: e-library
<!-- bite: 911567e7-37e1-46d6-bdb4-d46915888f0a -->

The 2024/25 paper (Question 3b) gives this project, already turned into expected times and variances (days):

| Activity | A | B | C | D | E | F | G | H | I | J | K |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| After | - | - | A | A | B | C, D | E | G | F, G | H | I, J |
| $t_e$ | 5 | 6 | 3 | 5 | 4 | 2 | 1 | 4 | 3 | 1 | 7 |
| V | 1.778 | 0.111 | 0.111 | 1.000 | 1.000 | 0.111 | 0 | 0.111 | 0.444 | 0 | 2.778 |

The critical path is **B-E-G-H-J-K**, with $T_e = 6 + 4 + 1 + 4 + 1 + 7 =$ **23 days** and $V_p = 4.0$. The question asks: what is the chance the project is done by $T_e + 2 =$ **25 days**?

## Every path on its own
<!-- bite: 3007dd7c-514e-485b-9222-dbf73b582772 -->

There are four paths. For each, add its own $t_e$ values and its own variances, then find Z for 25 days.

| Path | Mean | Variance | Z | Probability |
| --- | --- | --- | --- | --- |
| A-C-F-I-K | 20 | 5.222 | 2.19 | 0.9857 |
| A-D-F-I-K | 22 | 6.111 | 1.21 | 0.8875 |
| B-E-G-H-J-K | 23 | 4.000 | 1.00 | 0.8413 |
| B-E-G-I-K | 21 | 4.333 | 1.92 | 0.9727 |

Look at A-D-F-I-K. It is a day shorter than the critical path, but its variance is bigger, so its chance (0.8875) is not far above the critical path's (0.8413).

## Multiplying them
<!-- bite: a412b168-72f3-4d20-9551-5e3df1f35cca -->

All four paths must be done by day 25:

P = 0.9857 × 0.8875 × 0.8413 × 0.9727 = **0.716**, about 71.6%.

The critical path alone said 84%. The true chance is lower, because there are four ways to be late, not one. Using only the critical path makes a manager overconfident, and the overconfidence grows with the number of near-critical paths.

## Worked example 2: the shorter path with the bigger spread
<!-- bite: f08bccf0-222f-4b7f-9cd3-a88f56cbec27 -->

**Formula.** Per path, $Z = (T - \text{mean})/\sqrt{\text{variance}}$ and $P = \Phi(Z)$; then multiply the two path probabilities, treating the paths as independent.

**Knowns:** path X has mean $23$ days and variance $1$. Path Y is one day shorter on average, mean $22$, but its variance is $9$. The deadline is $T = 25$ days. $\Phi(1) = 0.8413$ and $\Phi(2) = 0.9772$.

**Want:** each path's chance, the joint chance, and what critical-path-only would have claimed $=$ ?

## Worked example 2 continued: multiplying the two chances
<!-- bite: 346732cd-648b-44c9-82cb-9cfb02e787e4 -->

| Path | Mean | Variance | $Z = (25 - \text{mean})/\sigma$ | Probability |
|---|---|---|---|---|
| X (critical) | $23$ | $1$ ($\sigma = 1$) | $(25 - 23)/1 = 2$ | $0.9772$ |
| Y (near-critical) | $22$ | $9$ ($\sigma = 3$) | $(25 - 22)/3 = 1$ | $0.8413$ |

Joint chance: $0.9772 \times 0.8413 = \mathbf{0.822}$, about $82\%$.

![Two overlapping normal curves for path finish times: a narrow blue curve with mean 23 and variance 1, and a wide green curve with mean 22 and variance 9, with a red deadline line at 25 days; the wide shorter path has far more area past the deadline than the narrow critical path](images/ps-two-paths-normal.svg)

Critical-path-only would have promised $97.7\%$. The shorter path Y, invisible in that answer, drags the true chance down to about $82\%$ — exactly the overconfidence [[planning-and-scheduling/20-pert-2|lesson 20]] warned about, now with numbers and a picture.

## The deadline for a given confidence
<!-- bite: 1077ccd4-e36e-418e-b65b-860522887d72 -->

The other common twist runs the Z formula backwards. Instead of "what is the chance of finishing by T?" the client asks "what date can you promise with 95% confidence?"

**Start from the expected time and add as many standard deviations as the confidence requires.**

$$T = T_e + Z \times \sigma$$

For 95% confidence, Z = 1.64 (the table value giving 0.9495; 1.645 is more exact). Using the A to J project of [[planning-and-scheduling/20-pert-2|lesson 20]], with $T_e = 20$ and $\sigma = 2.357$:

T = 20 + 1.64 × 2.357 = 23.9, so promise **24 days**.

Round up, not down: rounding down drops you below the confidence you promised.

## All-paths PERT on one page
<!-- bite: db540e5c-3247-4347-888b-8b4dcf4e1a19 -->

1. **List every path** from start to finish.
2. **For each path**, add its own $t_e$ values (its mean) and its own variances.
3. **Z for each path** $= \frac{T - \text{mean}}{\sqrt{\text{variance}}}$. Read each probability from the table.
4. **Chance that all finish by T** $=$ the path probabilities multiplied together.
5. **A date for a given confidence:** $T = T_e + Z \times \sigma$, with $Z = 1.64$ for 95%. Round up.

**Traps:** the product is always below the critical path's own chance, so the critical path alone is overconfident. Multiplying treats the paths as independent; shared activities make it an approximation.

## Worked example 3: promising a date at 95% confidence
<!-- bite: 685b06e9-5216-4d5b-b154-01022f729892 -->

**Formula.** $T = T_e + Z\sigma$, with $Z = 1.64$ for $95\%$ confidence, then round the result up.

**Knowns:** a fresh project with $T_e = 30$ days and $\sigma = 4$ days (project variance $16$).

**Want:** the date to promise at $95\%$ confidence $=$ ?

| Quantity | Working | Value |
|---|---|---|
| $Z\sigma$ allowance | $1.64 \times 4$ | $6.56$ days |
| Computed date | $30 + 6.56$ | $36.56$ days |
| **Promised date** | Round *up* | $\mathbf{37}$ **days** |

Meaning: the expected $30$ days is a coin toss, but day $37$ carries about $95\%$ confidence — seven whole days bought with the round-up. Promising day $36$ instead would quietly drop below the promised confidence, exactly what the rule above forbids.

## Common pitfalls
<!-- bite: da0f4d16-d0c1-462a-bd63-5d21c3bf27f7 -->

1. **Using the critical path's variance for every path.** Each path has its own variance.
2. **Adding path probabilities.** Paths must *all* finish, so multiply.
3. **Rounding a promised date down.** It lowers the confidence.
4. **Forgetting the independence assumption.** Paths that share activities are not truly independent; state that you treat them as independent.
5. **Multiplying probabilities for different deadlines.** Every path probability in the product must use the *same* target date $T$; mixing deadlines multiplies chances of different promises.
6. **Enumerating only the paths you drew first.** A path hiding behind a shared activity (as A-D-F-I-K hides behind A-C-F-I-K in worked example 1) still gets its own probability or the product is too optimistic.

Next lesson takes PERT into two more exam twists: using it on costs, and three estimates written as algebra.

## Limits: multiplying is a model, not a law
<!-- bite: e3a4225a-797e-4e56-8f03-2e1a028e0bdf -->

- **Shared activities break independence.** Paths sharing a long activity succeed and fail together more than the product assumes, so the multiplied chance can be pessimistic where paths overlap heavily. State the assumption, as the method requires.
- **Enumerating paths explodes.** A large network has far more paths than a hand calculation can list. All-paths PERT is a careful small-network correction, not a routine for big diagrams.
- **A confidence deadline is only as good as $T_e$ and $\sigma$.** Both come from estimated three-point ranges ([[planning-and-scheduling/19-pert-1|lesson 19]]); a promised date built on optimistic ranges promises confidence the estimates never earned.

## Check your understanding
<!-- bite: d7d2cfb0-7e3d-4445-9123-9e59f17b7284 -->

Try each one before you open the answer.

1. <!-- q: exact id="a7f3b2c1" answer="0.912" sigfigs="2" -->
   A project has two independent paths. Path 1: mean 22 days, variance 4. Path 2: mean 23 days, variance 1. What is the probability both finish within 25 days? (Φ(1.5) = 0.9332, Φ(2) = 0.9772.)

   <details><summary>Answer</summary>

   0.912. Path 1: Z = (25 − 22)/2 = 1.5, P = 0.9332. Path 2: Z = (25 − 23)/1 = 2, P = 0.9772. Both: 0.9332 × 0.9772 = 0.912.

   </details>

2. <!-- q: exact id="4e09d6a8" answer="44.92" sigfigs="3" accept="44.935|45" -->
   A project has expected time 40 weeks and standard deviation 3 weeks. Using Z = 1.64, what completion time gives 95% confidence?

   <details><summary>Answer</summary>

   44.92 weeks: 40 + 1.64 × 3. Promise 45 weeks.

   </details>

3. <!-- q: mcq id="c2d18e5f" -->
   The critical path alone gives an 84% chance of finishing on time. With all paths included the answer is 72%. Why is it lower?

   - [ ] The critical path was calculated wrong
   - [x] Every path must finish in time, so each extra path that might run late lowers the joint chance
   - [ ] Adding paths increases the expected time
   - [ ] The variances were added instead of multiplied

   <details><summary>Answer</summary>

   The project needs all paths done. Each extra path is another way to be late, so the product of the probabilities is lower than any one of them.

   </details>

4. <!-- q: open id="6b85f0e3" -->
   A path is two days shorter than the critical path but has a much bigger variance. Explain why a manager should not ignore it.

   <details><summary>Answer</summary>

   Its large spread means it has a real chance of running past the deadline, possibly as large as the critical path's. Since the project finishes only when every path finishes, a high-variance near-critical path can delay the project, and ignoring it overstates the chance of finishing on time.

   </details>

## Check your understanding: worked problems
<!-- bite: ce1abc82-194f-4004-973f-1842e5225abd -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="0d6d864c" answer="0.8221" sigfigs="3" -->
   A project has two independent paths and a deadline of 26 days. Path 1: mean 20 days, variance 9. Path 2: mean 24 days, variance 4. Given Φ(2) = 0.9772 and Φ(1) = 0.8413, what is the probability both paths finish within 26 days?

   <details><summary>Answer</summary>

   **0.8221**. Path 1: $Z = (26 - 20)/3 = 2$, $P = 0.9772$. Path 2: $Z = (26 - 24)/2 = 1$, $P = 0.8413$. Both, treated as independent: $0.9772 \times 0.8413 \approx 0.822$.

   </details>

2. <!-- q: exact id="99653167" answer="57" -->
   A project has expected time 50 weeks and standard deviation 5 weeks. Using Z = 1.28 for 90% confidence, what whole-week date should be promised?

   <details><summary>Answer</summary>

   **57 weeks**. $T = 50 + 1.28 \times 5 = 56.4$, rounded *up* to $57$ weeks. Rounding down to $56$ would drop below the promised confidence.

   </details>

## Before moving on
<!-- bite: 9eba0dd0-af0a-47f0-8295-edef7f1628c1 -->

You can find the all-paths probability and the deadline for a stated confidence. **Next:** [[planning-and-scheduling/22-pert-4|22 — PERT 4: PERT on Costs and Estimates With a Parameter]].

## Related
<!-- bite: f2f5e126-4f5c-461c-b2a0-ef0fa92b6955 -->

- Previous: [[planning-and-scheduling/20-pert-2|20 — PERT 2]] — the critical-path-only probability this lesson corrects.
- [[planning-and-scheduling/index|Planning and scheduling map]]

## About this lesson
<!-- bite: 8ea79f67-1b25-4152-acdc-a6143ed52e85 -->

**Level:** Intermediate. **Covers:** the all-paths probability with the 2024/25 e-library question, and the deadline for a given confidence, plus a two-path case pictured and a fresh 95% promise date.

**Where it sits:** in part 5 (PERT). Part 3 of 4 on PERT.

**Source:** the author's own SSG 513 study notes, sections 5 and 9.3. The e-library paths were recomputed in `scripts/diagrams/planning_scheduling.py`. The column labels on that paper read a, b, C; they are read here by size as optimistic, most likely and pessimistic. Brought to standard on 2026-12-13: an everyday picture, a terms list, the e-library question labelled as worked example 1, a pictured two-path example (its curve also sits beside the deadline formula), a fresh confidence-deadline example, pitfalls extended from four to six, a limits section, and a worked-problems set. Existing quiz ids are unchanged. The opening lesson exercise is Assignment 2, asserted by `class_exercises()`.
