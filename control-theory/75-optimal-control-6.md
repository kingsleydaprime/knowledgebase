---
id: 8c61051e-3aa6-4816-8c93-05f9c97c77c1
---

# Optimal Control 6: The Riccati Equation, Worked

**The Riccati equation, swept backwards from the final time, gives the optimal feedback gain at every step of a linear-quadratic problem.**

## Before you start
<!-- bite: 39569e3b-370c-448b-bb67-1ea148ba4422 -->

You should have read [[control-theory/74-optimal-control-5|74 — Optimal Control 5: The Discrete Riccati Equation]], which covered turning an optimal plan into feedback with the Riccati sweep, and pricing a fixed gain. This lesson carries straight on from it.

## What the Riccati sweep is
<!-- bite: a971644f-ce04-4c95-9511-ddbf7240fc79 -->

Optimal Control 5 swept the Riccati equation and priced fixed gains. Can you run the sweep on a stable plant and price a gain that pushes too hard?

## Worked example 1: one Riccati step on a stable plant
<!-- bite: 8cb3ce1f-f485-4d03-8d01-e3b03e19dc42 -->

**Formula.** Scalar: $K_k = AS_{k+1}/(S_{k+1} + R)$ and $S_k = Q + A^2\big[S_{k+1} - S_{k+1}^2/(S_{k+1} + R)\big]$.

**Knowns:** $A = 0.5$, $Q = 2$, $R = 1$, $S_{k+1} = 3$.

**Want:** $K_k$ and $S_k$ $= ?$

## Worked example 1 continued: one Riccati step on a stable plant
<!-- bite: 38049feb-1651-412a-a027-30fd1139be0e -->

**Put in the values:** $K_k = 0.5 \times 3/4 = \mathbf{0.375}$. Then $S_k = 2 + 0.25(3 - 9/4) = 2 + 0.1875 = \mathbf{2.1875}$. One backward step, no state needed — exactly the offline sweep.

![Bar chart of one Riccati step with A equals 0.5, Q equals 2, R equals 1 and S next equals 3: S next 3 in grey, Q 2 in orange, and computed S k equals 2.1875 in blue with gain 0.375.](images/ct-w32-44-one-step.svg)

## Worked example 2: pricing a state with the cost-to-go
<!-- bite: 35726d26-c5ea-47d3-a631-0bfe1329115f -->

**Formula.** Best remaining cost from step $k$ is $J_k^* = \tfrac12 x_k^T S_k x_k$; scalar: $\tfrac12 S_k x_k^2$.

**Knowns:** $S_k = 2.1875$ from worked example 1, state $x_k = 4$.

**Want:** $J_k^*$ $= ?$

## Worked example 2 continued: pricing a state with the cost-to-go
<!-- bite: 2c0592da-6380-4ff9-bc4f-a68b1045f559 -->

**Put in the values:** $J_k^* = 0.5 \times 2.1875 \times 16 = \mathbf{17.5}$. That is the exact bill for being at 4 with this many steps left — not an estimate, because $S_k$ was built by the sweep to make it so.

![Cost-to-go parabola one half times 2.1875 times x squared: at x equals 4 the price marked in orange is 17.5, and the curve is symmetric about the origin.](images/ct-w32-44-cost-to-go.svg)

## Worked example 3: the steady sweep on a stable plant
<!-- bite: 9a505712-3fb3-4171-bf6d-886df81d2dee -->

**Formula.** Steady state: $S = Q + A^2 S/(S + R)$ (scalar, $B = 1$).

**Knowns:** $A = 0.5$, $Q = 1$, $R = 1$, long horizon.

**Want:** steady $S$, the gain $K$, and the closed-loop pole $= ?$

## Worked example 3 continued: the steady sweep on a stable plant
<!-- bite: 63f823ca-5d4a-459c-a0b1-ac65bda30ae3 -->

**Put in the values:** $S = 1 + 0.25S/(S + 1)$ rearranges to $S^2 - 0.25S - 1 = 0$, so $S = \mathbf{1.133}$. Gain $K = 0.5S/(S + 1) = \mathbf{0.266}$, closed-loop pole $0.5 - 0.266 = \mathbf{0.234}$, inside the unit circle. On this stable plant the steady gain is gentle — no golden-ratio drama needed.

![Cobweb picture of the steady Riccati step 1 plus 0.25 S over (S plus 1) for a stable plant: the curve crosses the diagonal at S equals 1.133, giving gain 0.266.](images/ct-w32-44-steady.svg)

## Worked example 4: pricing an over-aggressive fixed gain with Lyapunov
<!-- bite: ebb9e2b5-6852-4b5f-b5e9-7888a8f95db7 -->

**Formula.** Fixed gain $K$ on $x_{k+1} = 2x_k + u_k$, $Q = R = 1$: steady price $S = (1 + K^2)/(1 - (2 - K)^2)$ from $S = A_c^2S + 1 + K^2$.

**Knowns:** candidate gains $K = 1.618$ (optimal), $K = 2$ (deadbeat) and $K = 2.5$ (over-aggressive).

**Want:** the price of each, and the lesson $= ?$

## Worked example 4 continued: pricing an over-aggressive fixed gain with Lyapunov
<!-- bite: 0f0bce34-604a-4566-8b07-1806b3ccef19 -->

**Put in the values:** $K = 1.618$: $S = 4.236/1 = \mathbf{4.236}$ (the Riccati optimum). $K = 2$: $S = 5/1 = \mathbf{5}$. $K = 2.5$: $S = 7.25/0.75 = \mathbf{9.667}$. Pushing past deadbeat towards the stability edge ($K = 3$) makes the price explode, because the closed-loop pole $-0.5$ rings longer and effort is charged every step.

![Lyapunov price curve S equals (1 plus K squared) over (1 minus (2 minus K) squared) for fixed gains between 1 and 3: minimum 4.236 at K equals 1.618, deadbeat K equals 2 costs 5, and K equals 2.5 costs 9.67.](images/ct-w32-44-lyapunov-price.svg)

## Common pitfalls
<!-- bite: 0a2d4fea-3e34-40de-beb2-3dcde8df629b -->

1. **Forgetting the $\tfrac12$ in $S_N$.** A terminal cost $5x_N^2$ means $S_N = 10$.
2. **Sweeping forwards.** $S$ starts at $N$ and runs back to 0.
3. **Using $K_k$ with $S_k$.** The gain at step $k$ uses $S_{k+1}$.
4. **Thinking feedback and the open-loop plan differ in cost.** With no disturbance they give the same inputs; feedback just also copes when things go wrong.

5. **Using $S_k$ in the gain at step $k$.** Worked example 1: $K_k$ uses $S_{k+1} = 3$, giving 0.375; $S_k$ is the output, not the input, of the step.
6. **Forgetting the half in $S_N$.** A terminal $5x_N^2$ means $S_N = 10$; halving errors here poison every gain downstream.

## Limits: Riccati sweeps
<!-- bite: 623766c3-5cfc-4dd9-8dbf-86d4459b51df -->

- **The sweep is for linear plants with quadratic costs.** Nonlinear or non-quadratic problems need other methods (dynamic programming, [[control-theory/74-optimal-control-5|lesson 74]]'s relatives).
- **Steady gains need a long horizon.** Near the end, gains change each step ([[control-theory/72-optimal-control-3|lesson 72]]'s tables show this).
- **Pricing is not tuning.** Lyapunov prices a gain you chose; Riccati chooses the best one for the given weights — weights remain your judgement.
- **Continuous time has its own Riccati equation**, [[control-theory/76-optimal-control-7|lesson 76]], with different algebra.

## Check your understanding: worked problems
<!-- bite: ba09a93e-5189-46bf-b179-4f0c68c64834 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="4d456216" answer="10" -->
   Terminal cost is $5x_N^2$ written as $\tfrac12 x_N^T S_N x_N$. What is $S_N$?

   <details><summary>Answer</summary>

   $\tfrac12 S_N = 5$, so $S_N = \mathbf{10}$.

   </details>

2. <!-- q: exact id="c596d8a5" answer="0.5" -->
   Plant $x_{k+1} = x_k + u_k$, $Q = R = 1$, $S_{k+1} = 1$. What is $K_k = S_{k+1}/(S_{k+1} + 1)$?

   <details><summary>Answer</summary>

   $K_k = 1/2 = \mathbf{0.5}$.

   </details>

3. <!-- q: exact id="43196dd9" answer="1.5" -->
   Same plant and weights, $S_{k+1} = 1$. What is $S_k = 1 + S_{k+1} - S_{k+1}^2/(S_{k+1} + 1)$?

   <details><summary>Answer</summary>

   $S_k = 1 + 1 - 1/2 = \mathbf{1.5}$.

   </details>

4. <!-- q: mcq id="cc39e448" -->
   In which direction does the Riccati sweep run?

   - [ ] Forwards, with the state
   - [x] Backwards from $S_N$, needing no state
   - [ ] From both ends meet in the middle
   - [ ] It does not run; $S$ is guessed

   <details><summary>Answer</summary>

   Backwards from the known $S_N$: the offline half of the solution, after which the plant runs forwards with $u_k = -K_kx_k$.

   </details>

## Before moving on
<!-- bite: 31f21b9f-1955-4b23-9a52-e9543d872c3f -->

You can sweep the Riccati equation, build the feedback, and price any gain. **Next:** [[control-theory/76-optimal-control-7|76 — Optimal Control 7: Continuous Time and the Euler–Lagrange Equations]], the same recipe for continuous-time plants, because real plants evolve continuously and the discrete sums become integrals there.

## Related
<!-- bite: 240c452d-095c-4633-8a0a-a1170e444213 -->

- Previous: [[control-theory/74-optimal-control-5|74 — Optimal Control 5: The Discrete Riccati Equation]] — turning an optimal plan into feedback with the Riccati sweep, and pricing a fixed gain.
- [[control-theory/68-kalman-filter-1|68 — The Kalman Filter 1: Predict, Update and Tuning]]: the dual Riccati equation.
- [[operations-research/08-dynamic-programming|Dynamic Programming]]: the cost-to-go is Bellman's value function.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 9ce2b5b9-fa34-4773-b7a5-dbd2af20f87d -->

**Level:** Advanced. **Covers:** One Riccati step, a state priced by the cost-to-go, the steady sweep, and an over-aggressive gain priced with Lyapunov.

**Where it sits:** lesson 75 of 122, part 6 of 8 on optimal control.

**Source:** the author's optimal-control problem sheets, from F. L. Lewis, *Optimal Control*, section 2.2 (problems 2.2-2, 2.2-3 and 2.2-4c). Numbers checked in `scripts/diagrams/control_theory.py`.
