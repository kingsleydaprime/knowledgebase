---
id: 1634be5d-f435-46c8-923b-83d8506c2a8d
---

# Teaching-Learning-Based Optimisation

**Teaching-learning-based optimisation (TLBO) is a search method that treats candidate answers as a class of learners, improved each iteration by a teacher phase and a learner phase.**

## Before you start
<!-- bite: 25abc425-c403-4f44-bc69-bf7c689f22c9 -->

You should have read [[bio-inspired-computing/07-particle-swarm-optimisation|07 — Particle Swarm Optimisation]]: a population of candidate answers that improves together.

After this lesson you will be able to:

1. explain the two phases of TLBO and the terms greedy selection, learning partner and bounding;
2. carry out a teacher-phase update and a learner-phase update by hand;
3. decide whether to keep or reject each new answer, and clip it to the bounds.

## What TLBO is
<!-- bite: 4fb96787-4f2a-48fe-8cc6-09a7bc490515 -->

How does a class get better? The teacher lifts the class average, and students learn from each other. TLBO, from Rao and colleagues in 2011, copies both. Each learner's score on the objective function is its "grade". Each iteration has two phases:

1. **Teacher phase:** the best learner becomes the **teacher** and pulls everyone towards itself and away from the class average.
2. **Learner phase:** each learner picks a random classmate, its **learning partner**, and moves towards the partner if the partner is better, or away from it if it is worse.

Unlike PSO or a genetic algorithm, TLBO has **no algorithm-specific parameters** to tune: only the class size and the number of iterations.

## Think of it like this
<!-- bite: b78bb3b0-d4cc-4003-9acd-9f8eacfc62dd -->

A teacher who knows the subject well spends a lesson on the topics where the class average is weakest; every student moves a little towards the teacher's level. After class, students compare notes in pairs: whoever knows less copies from whoever knows more. Nobody throws away what they already know unless the new version is better.

## The key terms
<!-- bite: 9e486a80-3124-434b-9cec-8a45e9b36793 -->

1. **Teacher:** the learner with the best score this iteration.
2. **Mean:** the average of all learners, component by component.
3. **Teaching factor $T_F$:** 1 or 2, picked at random each time. It decides how much the mean is subtracted.
4. **Learning partner:** the random other learner used in the learner phase.
5. **Greedy selection:** a new answer replaces the old one only if it scores better.
6. **Bounding (corner bounding):** a component that leaves its bounds is clipped back to the nearest bound.

## The two update rules
<!-- bite: 5e208e5a-5621-44e8-af92-893b55c3af92 -->

For a learner $X$, with fresh random numbers $r$ between 0 and 1 for each component:

1. **Teacher phase:** $X_{\text{new}} = X + r\,(X_{\text{teacher}} - T_F \times \text{Mean})$.
2. **Learner phase**, with partner $X_p$:
   - if $X$ is better than $X_p$: $X_{\text{new}} = X + r\,(X - X_p)$ (move away from the weaker partner);
   - otherwise: $X_{\text{new}} = X + r\,(X_p - X)$ (move towards the stronger partner).

After each update: clip to the bounds, evaluate, and keep $X_{\text{new}}$ only if it is better (greedy selection).

## The running example
<!-- bite: df30b826-a199-4e83-85b6-bea8fc590a70 -->

Minimise $f = x_1^2 + x_2^2$ on $-10 \le x_1, x_2 \le 10$ with a class of four learners:

| Learner | $x_1$ | $x_2$ | $f$ |
|---|---|---|---|
| 1 | 2 | 3 | 13 |
| 2 | −1 | 4 | 17 |
| 3 | 1 | −1 | 2 |
| 4 | 4 | 2 | 20 |

Learner 3 has the lowest $f$, so it is the **teacher**. The class **mean** is $\left(\tfrac{2 - 1 + 1 + 4}{4}, \tfrac{3 + 4 - 1 + 2}{4}\right) = (1.5,\ 2.0)$.

## Worked example 1: the teacher phase with $T_F = 1$
<!-- bite: b4ecd4fa-c103-4be2-80ce-57f0efb5f80c -->

**Formula.** $X_{\text{new}} = X + r\,(X_{\text{teacher}} - T_F \times \text{Mean})$, then keep it if better.

**What we know:** learner 1 $= (2, 3)$ with $f = 13$; teacher $(1, -1)$; mean $(1.5, 2)$; $T_F = 1$; $r = (0.5, 0.4)$. **What we want:** learner 1's new position, and whether it is kept.

**Put in the values:** the step is $(0.5(1 - 1.5),\ 0.4(-1 - 2)) = (-0.25,\ -1.2)$, so $X_{\text{new}} = \mathbf{(1.75,\ 1.8)}$. Its score is $3.0625 + 3.24 = \mathbf{6.3025} < 13$, so it is **kept**.

## Worked example 2: the teacher phase with $T_F = 2$
<!-- bite: 521b785b-b6cc-4482-b366-71323ce0765f -->

**Formula.** The same rule; $T_F = 2$ subtracts twice the mean, so the step is bigger.

**What we know:** learner 4 $= (4, 2)$ with $f = 20$; the same teacher and mean; $T_F = 2$; $r = (0.3, 0.5)$. **What we want:** learner 4's new position, and whether it is kept.

**Put in the values:** the step is $(0.3(1 - 3),\ 0.5(-1 - 4)) = (-0.6,\ -2.5)$, so $X_{\text{new}} = \mathbf{(3.4,\ -0.5)}$. Its score is $11.56 + 0.25 = \mathbf{11.81} < 20$, so it is **kept**.

## Seeing worked examples 1 and 2
<!-- bite: c648ce45-d9c0-4a49-8e4b-e214fb5223c0 -->

![Teacher phase: the teacher (1, -1) pulls learner 1 from (2, 3) to (1.75, 1.8) and learner 4 from (4, 2) to (3.4, -0.5); the class mean is (1.5, 2).](images/bi-08-we1-teacher.svg)

## Worked example 3: the learner phase, towards a better partner
<!-- bite: c630fb28-3387-406b-9920-24236ed61679 -->

**Formula.** The partner is better, so $X_{\text{new}} = X + r\,(X_p - X)$.

**What we know:** learner 2 $= (-1, 4)$ with $f = 17$; its partner is learner 3, $(1, -1)$ with $f = 2$; $r = (0.6, 0.5)$. **What we want:** learner 2's new position, and whether it is kept.

**Put in the values:** $X_{\text{new}} = (-1 + 0.6(2),\ 4 + 0.5(-5)) = \mathbf{(0.2,\ 1.5)}$, with $f = 0.04 + 2.25 = \mathbf{2.29} < 17$, so it is **kept**.

## Worked example 4: the learner phase, rejected
<!-- bite: ce1260c9-83e5-4364-a8f4-bcd0ffa6429b -->

**Formula.** The learner is better than its partner, so $X_{\text{new}} = X + r\,(X - X_p)$; greedy selection then decides.

**What we know:** learner 3 $= (1, -1)$ with $f = 2$; its partner is the new learner 1, $(1.75, 1.8)$ with $f = 6.30$; $r = (0.9, 0.8)$. **What we want:** learner 3's candidate, and whether it is kept.

**Put in the values:** $X_{\text{new}} = (1 + 0.9(-0.75),\ -1 + 0.8(-2.8)) = \mathbf{(0.325,\ -3.24)}$, with $f = 0.106 + 10.498 = \mathbf{10.60}$. That is worse than 2, so it is **rejected** and learner 3 stays at $(1, -1)$.

If a step had pushed a component outside its bounds, say $x_1 = 9 + 2.5 = 11.5$ on $[-10, 10]$, bounding would clip it to $10$ before evaluating.

## Seeing worked examples 3 and 4
<!-- bite: 306d1490-6c88-44ce-88e5-201e80d9a00d -->

![Learner phase: learner 2 at (-1, 4) copies from its better partner (1, -1) and moves to (0.2, 1.5), score 2.29; learner 3 tries to move away from a worse partner, lands at (0.325, -3.24), scores 10.6 and is rejected.](images/bi-08-we3-learner.svg)

## Your turn: a teacher-phase step
<!-- bite: 0f7023b9-aec8-41a9-9482-ead5068e50e9 -->

A learner at $(3, 1)$ (so $f = 10$) has the teacher $(1, -1)$ and mean $(1.5, 2)$, with $T_F = 1$ and $r = (0.2, 0.5)$. Find its new position and score, and say whether it is kept.

<details><summary>Check</summary>

Step $(0.2(1 - 1.5),\ 0.5(-1 - 2)) = (-0.1,\ -1.5)$, so $X_{\text{new}} = (2.9,\ -0.5)$ with $f = 8.41 + 0.25 = 8.66 < 10$. Kept.

</details>

## Seeing a whole run
<!-- bite: e19c00ce-a2eb-464f-929e-b80755581e8f -->

Repeat both phases for every learner, iteration after iteration. In this seeded run, six learners minimise $(x_1 - 1)^2 + (x_2 + 2)^2$ on $[-5, 5]$; the best score in the class never gets worse, because of greedy selection, and falls close to 0 within a few iterations.

![A seeded run of six learners on the same function: the best score in the class falls towards 0.](images/bi-08-convergence.svg)

## Common pitfalls and limits
<!-- bite: 05d500ff-4088-442d-a226-03a131b73dae -->

1. **Using the old teacher or mean after updates.** Recompute the teacher and the mean from the current class each time they are needed.
2. **Getting the learner-phase direction backwards.** Move towards a better partner, away from a worse one.
3. **Skipping greedy selection.** Without it the class can get worse; with it, the best score never rises.
4. **Forgetting to clip before evaluating.** An answer outside the bounds is not allowed.
5. **Picking yourself as a partner.** The learning partner must be a different learner.
6. **Expecting a guarantee.** TLBO is a metaheuristic like PSO; it usually finds a very good answer, not a proven best.

## Check your understanding
<!-- bite: 7c74cc7a-0770-4090-8980-88dcd3ea37ef -->

Try each one before you open the answer.

1. <!-- q: mcq id="8b2f4e61-3a9c-4d07-b5e2-6c1a9f3d8e72" -->
   In the teacher phase, who acts as the teacher?

   - [ ] A random learner
   - [x] The learner with the best score
   - [ ] The learner closest to the mean
   - [ ] The learner with the worst score

   <details><summary>Answer</summary>

   The learner with the best score. It pulls the rest of the class towards itself.

   </details>

2. <!-- q: exact id="3e6a9d17-c2b5-4f48-8a01-9d7e2c5b4f36" answer="3.4" -->
   One component of a learner is $5$. The teacher's value is $2$, the class mean is $3$, $T_F = 2$ and $r = 0.4$. What is the new value?

   <details><summary>Answer</summary>

   $5 + 0.4(2 - 2 \times 3) = 5 + 0.4(-4) = 3.4$.

   </details>

3. <!-- q: mcq id="a5c1e8f3-6d2b-4a97-9f40-3b8e7d1c2a65" -->
   In the learner phase, a learner is better than its partner. Which way does it move?

   - [ ] Towards the partner
   - [x] Away from the partner
   - [ ] Towards the teacher
   - [ ] It doesn't move

   <details><summary>Answer</summary>

   Away from the partner: $X_{\text{new}} = X + r(X - X_p)$. It already knows more, so it pushes further in its own direction.

   </details>

4. <!-- q: mcq id="d4f7b2a9-1e8c-4b56-a3d0-7c9e5f2b8a14" -->
   What is greedy selection?

   - [x] Keeping a new answer only if it scores better than the old one
   - [ ] Always keeping the new answer
   - [ ] Keeping the answer closest to the teacher
   - [ ] Keeping the answer with the biggest step

   <details><summary>Answer</summary>

   Keeping a new answer only if it is better. It is why the best score in the class never gets worse.

   </details>

5. <!-- q: open id="f1b6d3e8-4c7a-4e29-8b05-2a9f6c3d7e81" -->
   Why is TLBO said to have no algorithm-specific parameters, and why does that matter?

   <details><summary>Answer</summary>

   Apart from the class size and the number of iterations, there is nothing to tune: no inertia or acceleration factors as in PSO, and no crossover or mutation rates as in a genetic algorithm. That matters because badly tuned parameters are a common reason a metaheuristic does poorly.

   </details>

## Before moving on
<!-- bite: 9f37baf6-65d5-4274-a3f8-5b70a70005cb -->

You can run both phases of TLBO by hand, apply greedy selection and bounding, and explain why it needs no tuning. **Next:** [[bio-inspired-computing/09-programming-bio-inspired-algorithms|09 — Programming Bio-Inspired Algorithms]].

## Related
<!-- bite: 4d600420-24cf-4821-844c-c5f7de9d62ea -->

- Previous: [[bio-inspired-computing/07-particle-swarm-optimisation|07 — Particle Swarm Optimisation]].
- [[artificial-intelligence/03-heuristic-search/11-genetic-algorithms|Genetic Algorithms]]: another population search.
- [[bio-inspired-computing/index|Bio-Inspired Computing]]

## About this lesson
<!-- bite: d727ccc4-0499-4474-8397-5f7b32a4eeea -->

**Level:** Intermediate. **Covers:** the teacher and learner phases, the teaching factor, learning partners, greedy selection, bounding, and a full run.

**Source:** the author's SSG 438 study notes on TLBO. The worked examples use fresh numbers. Every number is asserted in `scripts/diagrams/bio_inspired_ssg438.py`, which also runs the seeded class and draws the pictures.
