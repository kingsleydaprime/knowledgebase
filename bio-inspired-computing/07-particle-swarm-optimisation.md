---
id: 2982f285-74fd-42dc-bd47-18f8d01b8238
---

# Particle Swarm Optimisation

**Particle swarm optimisation (PSO) is a search method in which a swarm of candidate answers moves through the search space, each one pulled towards its own best find and the swarm's best find.**

## Before you start
<!-- bite: 8b4b6699-e477-4be6-b1e1-5a67f404bcba -->

You should know what an optimisation problem is: find the $x$ that makes $f(x)$ as small (or as large) as possible within its bounds. [[artificial-intelligence/03-heuristic-search/07-hill-climbing-1|Hill Climbing 1]] is a good first search method to have met.

After this lesson you will be able to:

1. explain swarm intelligence and the three pulls on a particle;
2. update a particle's velocity and position by hand, and keep the personal and swarm bests;
3. run one iteration of a small swarm, clamp a particle to its bounds, and choose the parameters.

## What swarm intelligence is
<!-- bite: 3cb9bf76-8947-4ec5-a7ad-d9e78da4e226 -->

How does a flock of birds find food that none of them can see? Each bird remembers where it did best and watches where the flock did best. That is **swarm intelligence**: the clever group behaviour that comes from many simple agents following local rules, with no leader. Ants find the shortest path to food; birds flock without colliding; fish school to confuse predators.

It rests on **self-organisation**: positive feedback spreads good finds, negative feedback stops the group piling up, randomness keeps it exploring, and many interactions share what each agent knows. **Particle swarm optimisation (PSO)**, from Kennedy and Eberhart in 1995, turns the flock into a search method.

## Think of it like this
<!-- bite: 1dd223a5-c8cf-4433-85e7-e190be72d6da -->

You and some friends are searching a dark field for the lowest point. Each of you keeps walking the way you were going, but you also drift back towards the lowest spot **you** have found, and towards the lowest spot **anyone** has shouted about.

Those are the three pulls on every particle:

1. **Inertia (audacious):** keep going the way you were moving.
2. **Personal best (conservative):** return towards your own best position, $P_b$.
3. **Swarm best (sheep-like):** move towards the best position the whole swarm has found, $P_g$.

## The two update equations
<!-- bite: 7dfbf9b4-c39b-4c7b-9dcc-c5105f14b2b6 -->

Each particle $i$ has a position $x_i$ (a candidate answer) and a velocity $v_i$. For every component $j$:

1. **Velocity:** $v_{ij} \leftarrow w\,v_{ij} + c_1 r_1 (P_{b,ij} - x_{ij}) + c_2 r_2 (P_{g,j} - x_{ij})$.
2. **Position:** $x_{ij} \leftarrow x_{ij} + v_{ij}$, using the new velocity.

Here $w$ is the **inertia weight** (often 0.9, falling to 0.4), $c_1$ and $c_2$ are the **acceleration factors** (often 1.5 to 2), and $r_1$, $r_2$ are fresh random numbers between 0 and 1 for each component.

## The algorithm
<!-- bite: 488f5a72-0c4f-4b97-8540-8f1ca0862a32 -->

1. Place each particle at random: $x = L + \text{rand} \times (U - L)$ for each component, and give it a small random velocity.
2. Evaluate $f$ at every particle. Set each particle's $P_b$ to where it is, and $P_g$ to the best of them.
3. For each particle, update the velocity, then the position, then clamp it to the bounds.
4. Evaluate again. If a particle beats its $P_b$, update $P_b$; if any $P_b$ beats $P_g$, update $P_g$.
5. Repeat from step 3 until the iterations run out or $f$ stops improving. Report $P_g$.

## Worked example 1: one particle moves
<!-- bite: 08de336a-381b-45ee-91b3-9987d0873215 -->

**Formula.** $v \leftarrow w\,v + c_1 r_1 (P_b - x) + c_2 r_2 (P_g - x)$, then $x \leftarrow x + v$.

**What we know:** $x = (3, -2)$, $v = (0.5, 1.0)$, $P_b = (2, -1)$, $P_g = (1, 1)$, $w = 0.7$, $c_1 = c_2 = 1.5$, $r_1 = (0.4, 0.6)$, $r_2 = (0.5, 0.2)$. **What we want:** the new velocity and position.

**Put in the values:**

- $v_1 = 0.7(0.5) + 1.5(0.4)(2 - 3) + 1.5(0.5)(1 - 3) = 0.35 - 0.6 - 1.5 = \mathbf{-1.75}$
- $v_2 = 0.7(1.0) + 1.5(0.6)(-1 + 2) + 1.5(0.2)(1 + 2) = 0.7 + 0.9 + 0.9 = \mathbf{2.5}$
- $x = (3 - 1.75,\ -2 + 2.5) = \mathbf{(1.25,\ 0.5)}$

## Seeing worked example 1
<!-- bite: 30a8a95d-edae-4333-836a-95865822a74c -->

![Worked example 1: the particle at (3, -2) is pulled by its own best (2, -1) and the swarm best (1, 1); with its old velocity it moves to (1.25, 0.5).](images/bi-07-we1-update.svg)

## Worked example 2: updating the bests
<!-- bite: 1c424d65-b746-4581-a6a7-f37ccd3d1fa6 -->

**Formula.** Minimising: if $f(x) < f(P_b)$, set $P_b = x$; if $f(P_b) < f(P_g)$, set $P_g = P_b$.

**What we know:** the particle of worked example 1, minimising $f = x_1^2 + x_2^2$. It is now at $(1.25, 0.5)$. **What we want:** its new $P_b$ and the swarm's $P_g$.

**Put in the values:** $f(1.25, 0.5) = 1.5625 + 0.25 = \mathbf{1.8125}$. The old $P_b$ scored $f(2, -1) = 5$, so $P_b \leftarrow (1.25, 0.5)$. The old $P_g$ scored $f(1, 1) = 2$, and $1.8125 < 2$, so $P_g \leftarrow \mathbf{(1.25,\ 0.5)}$ as well.

## Seeing worked example 2
<!-- bite: 32d06d21-725f-493d-93af-6e2246e7b549 -->

![Worked example 2: on f = x1 squared plus x2 squared, the new position (1.25, 0.5) scores 1.8125, better than the old own best (5) and the old swarm best (2), so it becomes both.](images/bi-07-we2-bests.svg)

## Worked example 3: one iteration of a swarm
<!-- bite: a26c5ad5-c17f-4e8f-a305-f8776c25b4f3 -->

**Formula.** At the start each particle stands still and $P_b = x$, so only the swarm term acts: $v = c_2 r_2 (P_g - x)$.

**What we know:** minimise $f = (x - 2)^2$ with three particles at $x = -4, 1, 4.5$, so $f = 36, 1, 6.25$ and $P_g = 1$. Take $c_2 = 1.5$ and $r_2 = 0.5, 0.3, 0.8$. **What we want:** the new positions and scores.

**Put in the values:**

- Particle 1: $v = 1.5(0.5)(1 + 4) = 3.75$, so $x = \mathbf{-0.25}$, $f = \mathbf{5.06}$.
- Particle 2: it is the swarm best, so $v = 0$ and it stays at $x = 1$, $f = 1$.
- Particle 3: $v = 1.5(0.8)(1 - 4.5) = -4.2$, so $x = \mathbf{0.3}$, $f = \mathbf{2.89}$.

Particles 1 and 3 both improve, so both update their $P_b$. Nobody beats 1, so $P_g$ stays at 1 for now.

## Seeing worked example 3
<!-- bite: 6f69c69c-944d-4a48-acde-b15188667017 -->

![Worked example 3: on f = (x - 2) squared, particle 1 jumps from -4 to -0.25 and particle 3 from 4.5 to 0.3, both towards the swarm best at 1; particle 2 is the swarm best and stays.](images/bi-07-we3-swarm.svg)

## Worked example 4: hitting the wall
<!-- bite: 85345435-07ef-4089-811d-9af369cb09cd -->

**Formula.** After the position update, clamp: $x \leftarrow \min(U, \max(L, x))$.

**What we know:** one component with bounds $[-5, 5]$: $x = 4.6$, $v = 1.0$, $P_b = 4.8$, $P_g = 4.9$, $w = 0.9$, $c_1 = c_2 = 1.5$, $r_1 = 0.7$, $r_2 = 0.9$. **What we want:** the new position.

**Put in the values:** $v = 0.9(1.0) + 1.5(0.7)(0.2) + 1.5(0.9)(0.3) = 0.9 + 0.21 + 0.405 = \mathbf{1.515}$. Then $x = 4.6 + 1.515 = 6.115$, outside the box, so it is clamped to $\mathbf{5}$. Many codes also set that velocity component to 0, so the particle doesn't keep pushing at the wall.

## Seeing worked example 4
<!-- bite: 36bf1e78-197c-4e46-afce-d86ef1a8c88f -->

![Worked example 4: the update would take the particle from 4.6 to 6.115, past the upper bound of 5, so its position is clamped to 5.](images/bi-07-we4-clamp.svg)

## Your turn: one velocity update
<!-- bite: 1551488d-b0f1-4755-8778-1d562ed5556a -->

A particle has $x = 1.0$, $v = 0.2$, $P_b = 1.5$ and $P_g = 3.0$, with $w = 0.9$, $c_1 = c_2 = 2$, $r_1 = 0.5$ and $r_2 = 0.25$. Find the new velocity and position.

<details><summary>Check</summary>

$v = 0.9(0.2) + 2(0.5)(0.5) + 2(0.25)(2.0) = 0.18 + 0.5 + 1.0 = 1.68$, and $x = 1.0 + 1.68 = 2.68$.

</details>

## Seeing a whole run
<!-- bite: e1053556-b4ed-465b-9e1f-9be03758c31d -->

Run the loop many times and the swarm closes in. In this seeded run, six particles minimise $(x_1 - 1)^2 + (x_2 + 2)^2$ on $[-5, 5]$; the best score falls in steps each time some particle finds a better spot, and reaches about $0.0008$ after 30 iterations, very close to the true minimum of 0 at $(1, -2)$.

![A seeded run of six particles on f = (x1 - 1) squared + (x2 + 2) squared: the best score found falls towards 0 as the swarm closes on (1, -2).](images/bi-07-convergence.svg)

## Choosing the parameters
<!-- bite: c9cfeefa-3bab-4315-b32d-7f2adc528094 -->

1. **Inertia $w$:** high (0.9) explores widely; low (0.4) settles down. Many runs start high and lower it each iteration.
2. **Acceleration $c_1$, $c_2$:** a bigger $c_1$ trusts each particle's own memory; a bigger $c_2$ follows the crowd and converges faster but risks a local optimum.
3. **Swarm size:** 20 to 50 particles is common; hand-worked examples use 3 to 5.
4. **Stopping:** a fixed number of iterations, or when $P_g$ stops improving.

## Common pitfalls and limits
<!-- bite: 5f557ac4-1658-48ee-b340-9e45fb65f9a9 -->

1. **Using the old velocity in the position update.** Update $v$ first, then use the new $v$ to move $x$.
2. **Reusing one random number for every component.** Draw $r_1$ and $r_2$ afresh for each component of each particle.
3. **Getting the sign of $(P - x)$ backwards.** The pull points from where the particle is towards the best: $P - x$, not $x - P$.
4. **Forgetting to clamp.** A particle outside the bounds is not a valid answer.
5. **Updating $P_g$ to a worse point.** $P_g$ only ever changes to something better.
6. **Expecting a guarantee.** PSO is a metaheuristic: fast and usually good, but it can settle on a local optimum. Run it several times.

## Check your understanding
<!-- bite: 0f553053-da6e-498e-bc4c-64400dbad1df -->

Try each one before you open the answer.

1. <!-- q: mcq id="0f8b1c7e-0c64-4a0b-9a6e-5d2f8f1b7c31" -->
   Which term in the velocity update makes a particle copy the swarm?

   - [ ] $w\,v$
   - [ ] $c_1 r_1 (P_b - x)$
   - [x] $c_2 r_2 (P_g - x)$
   - [ ] $x + v$

   <details><summary>Answer</summary>

   $c_2 r_2 (P_g - x)$, the "sheep-like" pull towards the swarm best. $w\,v$ is inertia and $c_1 r_1 (P_b - x)$ is the pull back to the particle's own best.

   </details>

2. <!-- q: exact id="6a3e2d51-2b0f-4f19-8b77-1a4c9e3d2f60" answer="0.8" -->
   A particle sits at $x = 2.0$, which is also its personal best and the swarm best. Its velocity is $1.0$ and $w = 0.8$. What is its new velocity?

   <details><summary>Answer</summary>

   $0.8$. Both pull terms are zero because $P_b - x = P_g - x = 0$, so only inertia is left: $0.8 \times 1.0$.

   </details>

3. <!-- q: exact id="c91e7f04-5d6a-4b2e-a3f8-7e0b1d9c4a25" answer="3" -->
   A particle at rest at $x = 0$ has $P_b = 1$ and $P_g = 2$, with $c_1 = c_2 = 2$, $r_1 = r_2 = 0.5$ and $w = 0.5$. What is its new velocity?

   <details><summary>Answer</summary>

   $0.5(0) + 2(0.5)(1 - 0) + 2(0.5)(2 - 0) = 0 + 1 + 2 = 3$.

   </details>

4. <!-- q: mcq id="4d7b9a2c-8e1f-4c63-b05a-2f9e6c8d1a47" -->
   After a move, a particle's score is better than its personal best but worse than the swarm best. What changes?

   - [x] Only its personal best
   - [ ] Only the swarm best
   - [ ] Both bests
   - [ ] Neither

   <details><summary>Answer</summary>

   Only its personal best. The swarm best changes only when some particle beats it.

   </details>

5. <!-- q: open id="e2a5c8f1-7b3d-4e90-9c16-8a4f2d7b0e53" -->
   Why do many PSO runs start with a high inertia weight and lower it as they go?

   <details><summary>Answer</summary>

   A high inertia lets particles keep moving and explore the whole space early on. Lowering it later lets them slow down and settle on the best region, so the run explores first and then exploits.

   </details>

## Before moving on
<!-- bite: f14b6224-9eeb-4c09-8482-595ddf09cfdf -->

You can update a particle by hand, keep the bests, clamp to the bounds and choose the parameters. **Next:** [[bio-inspired-computing/08-teaching-learning-based-optimisation|08 — Teaching-Learning-Based Optimisation]], another population search, modelled on a classroom.

## Related
<!-- bite: d499187d-f787-4a75-9372-bf4c315a5b70 -->

- [[artificial-intelligence/03-heuristic-search/11-genetic-algorithms|Genetic Algorithms]]: a population search modelled on evolution.
- [[machine-learning/11-other-architectures/06-self-organising-systems-3|Self-Organising Systems 3]]: swarm intelligence and ant colonies.
- [[bio-inspired-computing/index|Bio-Inspired Computing]]

## About this lesson
<!-- bite: 63f69ab4-d3b9-4c34-92f1-f4d74587264d -->

**Level:** Intermediate. **Covers:** swarm intelligence, the three pulls on a particle, the velocity and position updates, personal and swarm bests, clamping to bounds, parameters, and a full run.

**Source:** the author's SSG 438 study notes on swarm intelligence and PSO. The worked examples use fresh numbers. Every number is asserted in `scripts/diagrams/bio_inspired_ssg438.py`, which also runs the seeded swarm and draws the pictures.
