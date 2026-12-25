---
id: b54866ad-6a0b-4539-94a2-8f96ceb8c10e
---

# PERT 2: The Chance of Finishing on Time

**The chance of finishing on time comes from treating the project's finish as a normal distribution, with the critical path's expected time as its mean and its summed variances as its spread.**

## Before you start
<!-- bite: 7856a972-0a83-4a60-86b8-df686b524e75 -->

You should have read [[planning-and-scheduling/19-pert-1|19 — PERT 1]].

After this lesson you will be able to:

1. follow the five steps of a PERT problem on one page;
2. find a project's expected time and its variance from the critical path;
3. turn a target date into a Z score and read off the probability;
4. solve the PERT question that has appeared in three papers.

## What this lesson does
<!-- bite: f1c2b8a4-cdb6-4968-9a70-dde7dfa09b93 -->

"What's the chance the whole fence is done in 21 days?" — how does a deadline become a probability?

Last lesson gave each activity a mean and a variance. Now the owner asks: "What's the chance the whole thing is done in 21 days?" To answer, we treat the project's finish time as uncertain too, find its mean and spread, and ask how far 21 days sits from the mean.

## Think of it like this
<!-- bite: 0e09e75b-768e-484f-9438-7acbe739382f -->

Think of a weather forecast that says rain is likely around mid-afternoon, give or take an hour. "Likely around three" is a mean; "give or take an hour" is a spread; and "what is the chance it has rained by four?" is answered by asking how far four sits from the mean, in units of that spread — a Z score.

PERT treats the project finish the same way. The critical path's expected times add to a project mean, their variances add to a project spread, and any deadline becomes a how-many-spreads-away question with a probability attached.

**Where the analogy stops working.** Weather around a mean is one process; a project finish is the sum of many activity durations along one chosen path, treated as normal by approximation. And unlike weather, the project's own path can change its mind — the subject of [[planning-and-scheduling/21-pert-3|lesson 21]].

## Terms used in PERT probabilities
<!-- bite: bcebaca8-e19e-4c16-aa3f-bfab5a86d0fd -->

1. **Expected project time ($T_e$)**: This is the sum of the expected times along the critical path found by running CPM on the $t_e$ values.
2. **Project variance ($V_p$)**: This is the sum of the variances of the critical-path activities only. Its square root, $\sigma_p = \sqrt{V_p}$, is the project's standard deviation.
3. **Z score**: This is how many project standard deviations a target time $T$ sits from $T_e$: $Z = (T - T_e)/\sqrt{V_p}$.
4. **$\Phi(Z)$**: This is the normal-table value for $Z$, the probability of finishing by $T$. For negative $Z$, read $1 - \Phi(|Z|)$.

## PERT on one page
<!-- bite: f84ba77a-f765-4b63-ae4f-22d5e280fecc -->

1. **Every activity:** $t_e = \frac{o + 4m + p}{6}$ and $V = \left(\frac{p - o}{6}\right)^2$, from [[planning-and-scheduling/19-pert-1|lesson 19]]. A fraction such as $\frac{49}{9}$ is fine to keep.
2. **Critical path:** run CPM with the $t_e$ values. The longest path's total is the expected project time $T_e$.
3. **Project spread:** add the variances of the critical-path activities only, $V_p = \sum V$, then $\sigma = \sqrt{V_p}$. Add variances, never standard deviations.
4. **Z score:** for a target time $T$, $Z = \frac{T - T_e}{\sigma}$. Read the probability from the Z table.
5. **Shortcuts:** $T = T_e$ gives exactly $0.5$, no table needed. "More than $T$" or "late" is $1 -$ the table value. "20% later" means $T = 1.2\,T_e$; "50% later" means $T = 1.5\,T_e$.

## Reading the Z table
<!-- bite: c8b9a48a-9587-44c9-9028-3862479e0929 -->

The table gives the chance of finishing by $T$ for each Z. For a negative Z (a target before $T_e$), take $1 -$ the value for the positive Z, so the chance is under $0.5$.

A few values to recognise: $Z = 1.0$ gives $0.8413$, $Z = 1.64$ gives $0.9495$ and $Z = 1.96$ gives $0.9750$.

## Seeing the Z formula as a curve
<!-- bite: d6216888-718e-4f78-92d6-2b563e9425fd -->

![A normal curve centred on the expected time of 20 days with standard deviation 2.357; the area to the left of 21 days is shaded and labelled 0.66](images/ps-normal-21.svg)

That shaded area *is* $\Phi(Z)$ for $T = 21$: everything the project finish could be, up to the deadline, measured in standard deviations from the centre at $T_e = 20$. Every probability below is an area like this one.

## Worked example 1: the A to J project from three papers
<!-- bite: 00cb7ef5-5b1c-4635-ae7e-3bc59f8e3b0b -->

**Formula.** $T_e = \sum t_e$ and $V_p = \sum V$ over the critical path only, then $Z = (T - T_e)/\sqrt{V_p}$ and $P = \Phi(Z)$.

**Knowns:** the ten activities A to J with their three estimates in the next section's table.

**Want:** $T_e$, $V_p$, and the chances of finishing in $21$, $24$ and $30$ days $=$ ?

## The worked example: the data
<!-- bite: f867ce16-5d21-4853-bdd0-cff19524950f -->

This question appears in 2019/20 and 2023/24. Ten activities, days:

| Activity | A | B | C | D | E | F | G | H | I | J |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| After | - | A | A | A | B | C | D | C, G | E | F, I, H |
| a | 1 | 1 | 2 | 1 | 2 | 4 | 1 | 2 | 4 | 3 |
| m | 2 | 1 | 6 | 4 | 2 | 5 | 3 | 8 | 6 | 3 |
| b | 3 | 1 | 10 | 7 | 2 | 6 | 5 | 14 | 8 | 3 |
| $t_e$ | 2 | 1 | 6 | 4 | 2 | 5 | 3 | 8 | 6 | 3 |
| V | 0.111 | 0 | 1.778 | 1.0 | 0 | 0.111 | 0.444 | 4.0 | 0.444 | 0 |

## Steps 1 and 2: the critical path
<!-- bite: 88829b43-c2b8-4339-b0e3-5425d7efb453 -->

Step 1 is the bottom two rows of the table. For H: $t_e = (2 + 32 + 14)/6 = 8$ and $V = (12/6)^2 = 4$.

Step 2, run CPM on the $t_e$ values. With four paths, list them:

1. A-B-E-I-J = 2 + 1 + 2 + 6 + 3 = 14
2. A-C-F-J = 2 + 6 + 5 + 3 = 16
3. A-C-H-J = 2 + 6 + 8 + 3 = 19
4. A-D-G-H-J = 2 + 4 + 3 + 8 + 3 = **20**

The critical path is **A-D-G-H-J**, and $T_e =$ **20 days**.

## Step 3: the project's spread
<!-- bite: 6771ef3f-1149-4278-b3f5-4b89e8a92111 -->

Add the variances of A, D, G, H and J only:

$V_p = 0.111 + 1.0 + 0.444 + 4.0 + 0 =$ **5.556**

So the project's standard deviation is √5.556 = **2.357 days**.

## Step 4: three probabilities
<!-- bite: 7fe445c5-7d49-40ee-81b3-6240524d3f41 -->

**Finish in 21 days?** Z = (21 − 20) / 2.357 = 0.42, so P = Φ(0.42) = **0.66**, about 66%.

![A normal curve centred on the expected time of 20 days with standard deviation 2.357; the area to the left of 21 days is shaded and labelled 0.66](images/ps-normal-21.svg)

**Finish in 20% more than expected?** That is 1.2 × 20 = 24 days. Z = (24 − 20) / 2.357 = 1.70, so P = **0.955**, about 95.5%.

**Finish in 50% more than expected?** That is 30 days. Z = 10 / 2.357 = 4.24, off the end of the table, so P is **about 1**: practically certain.

Notice what the first answer says. Even one day more than expected gives only a 66% chance. Planning to the expected time is planning to a coin toss.

## Worked example 2: a fresh four-activity PERT project
<!-- bite: fa83b44b-b8ef-4d42-8db0-c5d51c0d7c4e -->

**Formula.** $t_e = (a + 4m + b)/6$, $V = ((b - a)/6)^2$ per activity; then CPM on the $t_e$ values, add variances on the critical path only, and $Z = (T - T_e)/\sqrt{V_p}$.

**Knowns:** A ($a{=}1, m{=}2, b{=}3$) starts the project. B ($2, 4, 6$) and C ($1, 5, 9$) both follow A. D ($2, 3, 4$) follows B and C.

**Want:** $T_e$, $V_p$, the standard deviation, and the chance of finishing by day $12$ $=$ ?

## Worked example 2 continued: paths, spread and Z
<!-- bite: ed159fd6-941f-4096-b1c5-ed59f72f4e38 -->

| Activity | $t_e$ | $V$ | Working |
|---|---|---|---|
| A | $(1 + 8 + 3)/6 = 2$ | $(2/6)^2 = 0.111$ | |
| B | $(2 + 16 + 6)/6 = 4$ | $(4/6)^2 = 0.444$ | |
| C | $(1 + 20 + 9)/6 = 5$ | $(8/6)^2 = 1.778$ | |
| D | $(2 + 12 + 4)/6 = 3$ | $(2/6)^2 = 0.111$ | |

Paths on expected times: A-B-D $= 2 + 4 + 3 = 9$ days and A-C-D $= 2 + 5 + 3 = \mathbf{10}$ **days**, so the critical path is A-C-D with $T_e = 10$.

$V_p = 0.111 + 1.778 + 0.111 = \mathbf{2.0}$, so $\sigma_p = \sqrt{2.0} = 1.414$ days. For day $12$: $Z = (12 - 10)/1.414 = 1.41$, and $\Phi(1.41) \approx \mathbf{0.92}$ — about a $92\%$ chance.

## Seeing worked example 2 continued
<!-- bite: a5624b1e-8305-472c-94de-d63d017c8f65 -->

![A normal curve centred on the expected time of 10 days with standard deviation 1.41, the area below 12 days shaded and labelled with probability 0.92](images/ps-normal-mini.svg)

Meaning: two extra days over the expected $10$ buy a jump from a coin toss to about nine chances in ten, because this project's spread is small. The curve's shaded area is the answer, drawn.

## Worked example 3: a deadline before the expected time
<!-- bite: 87f49a9d-3fe4-4451-9314-1f3460e0b604 -->

**The rule in words.** A target below $T_e$ gives a negative $Z$, and the probability comes from $1 - \Phi(|Z|)$ — it must land below $0.5$.

**Knowns:** worked example 2's project, $T_e = 10$, $V_p = 2.0$, $\sigma_p = 1.414$. Target $T = 9$ days.

**Want:** the chance of finishing by day $9$ $=$ ?

| Quantity | Working | Value |
|---|---|---|
| $Z$ | $(9 - 10)/1.414 = -0.71$ | $-0.71$ |
| $P$ | $\Phi(-0.71) = 1 - \Phi(0.71)$ | $\mathbf{0.24}$ |

About a $24\%$ chance: one day earlier than expected cuts the odds from even money to roughly one in four. Reading the negative $Z$ as positive ($0.76$) would promise the opposite of the truth.

## Common pitfalls
<!-- bite: e97fb336-38a1-4720-80ee-68376d7c553c -->

1. **Adding all the variances.** Only the critical path's.
2. **Adding standard deviations.** Add variances, then take the square root once.
3. **Forgetting the square root in Z.** Divide by $\sqrt{V_p}$, not $V_p$.
4. **Reading a negative Z as positive.** For T below $T_e$ the probability is under 0.5.
5. **Adding variances from the $t_e$ table's wrong column.** $V_p$ sums the critical activities' *variances*, recomputed or read from the $V$ row — never their standard deviations, and never their $t_e$ values.
6. **Promising $T_e$ as a safe date.** Finishing by the expected time is a coin toss ($Z = 0$, $P = 0.5$) by construction; a promised date needs $Z > 0$ room, priced in [[planning-and-scheduling/21-pert-3|lesson 21]].

That covers the classic question. The next lesson handles the variations: when other paths matter too, and how to find the date for a given confidence.

## Limits: a normal curve is an approximation with a chosen path
<!-- bite: 0432f3b5-4305-4ac8-8d67-23842721efc7 -->

- **Normality is assumed for the sum.** Adding many activity durations tends toward a normal shape, but a short critical path or very skewed activities bend that assumption.
- **The critical path is treated as fixed.** $V_p$ is computed on the path that is longest in expected times, as if it were certainly the path that finishes last. When another path is nearly as long, that assumption overstates the chance — [[planning-and-scheduling/21-pert-3|lesson 21]].
- **Variances add only if durations vary independently.** Shared causes — the same rain delaying two activities — make the true spread wider than $\sqrt{V_p}$.

## Check your understanding
<!-- bite: b3847dbc-4ad8-40ed-b191-baaaf3be0a6d -->

Try each one before you open the answer.

1. <!-- q: exact id="1e7d4b90" answer="0.8413" sigfigs="2" -->
   A project's critical path has expected time 30 days and variance 9. What is the probability of finishing within 33 days?

   <details><summary>Answer</summary>

   0.8413. σ = 3, Z = (33 − 30) / 3 = 1, and Φ(1) = 0.8413.

   </details>

2. <!-- q: exact id="c4a29f61" answer="0.1587" sigfigs="2" -->
   A project's critical path has expected time 30 days and variance 9. What is the probability of finishing within 27 days?

   <details><summary>Answer</summary>

   0.1587. Z = (27 − 30) / 3 = −1, so P = 1 − 0.8413.

   </details>

3. <!-- q: exact id="8b52e0d3" answer="5" -->
   A critical path has three activities with standard deviations 3, 4 and 0 days. What is the project's standard deviation?

   <details><summary>Answer</summary>

   5 days. Add the variances: 9 + 16 + 0 = 25, then take the square root. Adding the standard deviations (7) is wrong.

   </details>

4. <!-- q: mcq id="5f0c3a7e" -->
   A project has expected time 40 days. What is the chance of finishing within exactly 40 days?

   - [ ] 0
   - [x] 0.5
   - [ ] 0.8413
   - [ ] 1

   <details><summary>Answer</summary>

   0.5. Z = 0, which sits in the middle of the normal curve.

   </details>

5. <!-- q: open id="d96e1b24" -->
   Why are only the critical path's variances added to get the project variance?

   <details><summary>Answer</summary>

   Because the project's finish is taken to be set by the critical path, so its uncertainty is the uncertainty of the activities on that path. Activities off the path have float, so their variation is assumed not to reach the finish. (This assumption fails when another path is nearly as long, which is the next lesson.)

   </details>

## Check your understanding: worked problems
<!-- bite: 6aab8274-3223-4beb-a99a-ca4b688ca65c -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="71d1638f" answer="0.9099" sigfigs="3" -->
   A project's critical path has expected times 4, 6 and 5 days and variances 1, 4 and 0. Using Φ(1.34) = 0.9099, what is the probability of finishing within 18 days?

   <details><summary>Answer</summary>

   **0.9099**. $T_e = 4 + 6 + 5 = 15$ and $V_p = 1 + 4 + 0 = 5$, so $\sigma_p = \sqrt{5} \approx 2.24$. $Z = (18 - 15)/2.24 \approx 1.34$, and $\Phi(1.34) = 0.9099$.

   </details>

2. <!-- q: exact id="af8befff" answer="10" -->
   A critical path has three activities with standard deviations 6, 8 and 0 days. What is the project's standard deviation?

   <details><summary>Answer</summary>

   **10 days**. Add variances, then take one square root: $\sqrt{36 + 64 + 0} = \sqrt{100} = 10$. Adding the standard deviations would give the wrong $14$.

   </details>

## Before moving on
<!-- bite: 830bba8e-7d0a-4236-9131-1a0c38ee58db -->

You can solve a full PERT probability question. **Next:** [[planning-and-scheduling/21-pert-3|21 — PERT 3: All Paths and Deadlines for a Given Confidence]].

## Related
<!-- bite: 53574a84-e715-4d4b-b0c6-6dbf39b5895d -->

- Previous: [[planning-and-scheduling/19-pert-1|19 — PERT 1]] — the per-activity means and variances added up here.
- [[planning-and-scheduling/index|Planning and scheduling map]]

## About this lesson
<!-- bite: aae19187-4742-4ec9-a813-a79c5b064fb8 -->

**Level:** Intermediate. **Covers:** PERT on one page (steps, formulas and shortcuts), $T_e$ and $V_p$, Z scores, and the A to J question from three papers, plus a fresh four-activity project and a deadline-before-expected case.

**Where it sits:** in part 5 (PERT). Part 2 of 4 on PERT.

**Source:** the author's own SSG 513 study notes, section 5. The curve comes from `scripts/diagrams/planning_scheduling.py`, which also checks every number. Brought to standard on 2026-12-13: an everyday picture, a terms list, a Seeing bite beside the Z formula, the A–J question labelled as worked example 1, two further asserted examples (one with a new normal-curve picture), pitfalls extended from four to six, a limits section, and a worked-problems set. Existing quiz ids are unchanged.
