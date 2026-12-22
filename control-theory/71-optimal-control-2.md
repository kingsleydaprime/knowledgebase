---
id: 8d4a6441-3262-4501-9e7c-1c87b348c9fa
---

# Optimal Control 2: The Discrete Recipe, Worked

**Discrete optimal control finds the input sequence that minimises a cost over a horizon, with a state equation run forwards and a costate run backwards.**

## Before you start
<!-- bite: c6378810-1449-4b52-8244-e93306558087 -->

You should have read [[control-theory/70-optimal-control-1|70 — Optimal Control 1: The Performance Index and the Discrete Recipe]], which covered choosing the inputs that make a cost smallest, and the Hamiltonian recipe solved on a two-step problem. This lesson carries straight on from it.

## What the discrete recipe is
<!-- bite: 19f59934-9834-4bf5-9518-634a980fbcda -->

Optimal Control 1 built the Hamiltonian recipe and solved one problem. Can you score plans, run the costate backwards and handle both kinds of end?

## Worked example 1: scoring fresh candidate plans
<!-- bite: c4f943a2-c3c2-4f1c-bebc-a3b1ee4aedf6 -->

**Formula.** $J = \tfrac12\sum u_k^2 + 5x_3^2$ for $x_{k+1} = x_k + u_k$, $x_0 = 6$, $N = 3$.

**Knowns:** three constant-input candidates: $u = -2$, $u = -1$ and $u = -1.6$ at every step.

**Want:** $J$ for each candidate $= ?$

## Worked example 1 continued: scoring fresh candidate plans
<!-- bite: f7a75758-c08a-4b8f-9f00-b0c339e694f9 -->

**Put in the values:** $u = -2$: $x_3 = 0$, $J = 1.5 \times 4 = \mathbf{6.0}$. $u = -1$: $x_3 = 3$, $J = 1.5 + 45 = \mathbf{46.5}$. $u = -1.6$: $x_3 = 1.2$, $J = 3.84 + 7.2 = \mathbf{11.04}$. The optimum between them, $u = -1.935$, gives $J = \mathbf{5.81}$ — stopping just short of zero beats arriving exactly, because the last effort costs more than the penalty it removes.

![Bar chart of candidate costs for reaching near zero from 6 in 3 steps: constant inputs minus 2 cost 6.0, minus 1 cost 46.5 dominated by the terminal penalty, and minus 1.6 cost 11.04.](images/ct-w32-42-candidates.svg)

## Worked example 2: running the costate backwards with numbers
<!-- bite: 8f9b534a-948f-4c22-a306-25363465e363 -->

**Formula.** $H^k = \tfrac12(x_k^2 + 2u_k^2) + \lambda_{k+1}(0.5x_k + u_k)$; costate $\lambda_k = x_k + 0.5\lambda_{k+1}$; stationarity $u_k = -\lambda_{k+1}/2$.

**Knowns:** free final state with $\phi = 2x_3^2$ and $x_3 = 0.5$.

**Want:** $\lambda_3$, $u_2$, $x_2$, then $\lambda_2$, $u_1$, $x_1$ working backwards $= ?$

## Worked example 2 continued: running the costate backwards with numbers
<!-- bite: bcc81f7d-1fab-4b9b-8ea4-ae669fac9505 -->

**Put in the values:** $\lambda_3 = 4x_3 = \mathbf{2}$, so $u_2 = \mathbf{-1}$; the plant then needs $x_2 = \mathbf{3}$ to land on $0.5$. Next: $\lambda_2 = 3 + 0.5 \times 2 = \mathbf{4}$, $u_1 = \mathbf{-2}$, $x_1 = \mathbf{10}$. Prices grow going backwards (2, 4, 12 in the picture) because early states carry more of the remaining cost.

![Bar chart of costates swept backwards from the free end: lambda3 equals 2 in grey, lambda2 equals 4 in blue and lambda1 equals 12 in orange, prices growing as the sweep runs back.](images/ct-w32-42-backward.svg)

## Worked example 3: free end versus fixed end
<!-- bite: 25c69bb5-013a-4233-af4e-533eb1f7b721 -->

**Formula.** Free final state: $\lambda_N = \partial\phi/\partial x_N$. Fixed final state: $x_N$ is prescribed and $\lambda_N$ is whatever the earlier equations require.

**Knowns:** terminal cost $\phi(x_N) = 2x_N^2$, candidate end $x_N = 0.5$.

**Want:** $\lambda_N$ if the end is free, and what changes if $x_N = 0.5$ is fixed $= ?$

## Worked example 3 continued: free end versus fixed end
<!-- bite: 2bb8ecb4-d770-4b8f-b8d4-581c139d68cb -->

**Put in the values:** free end: $\lambda_N = 4x_N = \mathbf{2}$ — the slope of the terminal parabola at the end point. Fixed end: $x_N = 0.5$ is a constraint instead, and $\lambda_N$ is solved from the rest of the system; it need not equal 2. Same end point, different boundary condition, different price.

![Terminal parabola phi equals 2 x squared with its tangent at x equals 0.5 marked in orange: the slope there is 2, which is the free-end costate lambda at N.](images/ct-w32-42-boundary.svg)

## Common pitfalls
<!-- bite: 9b52ef1f-7e27-4801-af8e-128b2e720431 -->

1. **Running the costate forwards.** $\lambda_k$ depends on $\lambda_{k+1}$: it runs from the end backwards.
2. **Taking the first stationary point.** Check every candidate's cost, as in the table.
3. **Forgetting the final boundary condition.** Fixed $x_N$ and free $x_N$ give different conditions.
4. **Using a cost that's linear in $u$.** Stationarity then has no $u$ in it, and there's no minimum without input limits.

5. **Sweeping prices forwards.** Worked example 2 runs 12, 4, 2 backwards; forwards there is nothing to start from at step 0.
6. **Comparing candidates by effort alone.** Worked example 1: $u = -2$ has the highest effort of the three listed yet the lowest $J$ among them, because the terminal penalty dominates.

## Limits: the discrete recipe
<!-- bite: 9e374650-e8c5-4a28-bdad-bca8abd0d39f -->

- **Stationarity finds candidates, not always the optimum.** Check every candidate's cost, as [[control-theory/70-optimal-control-1|lesson 70]]'s bilinear table does.
- **Linear-in-input costs have no stationary input.** They need input bounds and bang-bang structure instead.
- **Two-point boundary problem.** State runs forwards, costate backwards; guessing $\lambda_k = S_kx_k$ ([[control-theory/74-optimal-control-5|lesson 74]]) is the linear-quadratic escape.
- **The cost is a modelling choice.** Different weights give different optima; $J$ encodes what you value, not a fact of nature.

## Check your understanding: worked problems
<!-- bite: e60a9abc-7bc7-404f-95a2-44dc1eb0b06e -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="222eaa0e" answer="1" -->
   $x_{k+1} = x_k + u_k$, $x_0 = 2$, $N = 2$, inputs $u_0 = u_1 = -1$, cost $J = \tfrac12\sum u_k^2 + 5x_2^2$. What is $J$?

   <details><summary>Answer</summary>

   $x_2 = 0$, so the terminal term vanishes and $J = \tfrac12(1 + 1) = \mathbf{1}$.

   </details>

2. <!-- q: exact id="0904befd" answer="12" -->
   Terminal cost $\phi = 3x_N^2$, free end, $x_N = 2$. What is $\lambda_N$?

   <details><summary>Answer</summary>

   $\lambda_N = \partial\phi/\partial x_N = 6x_N = \mathbf{12}$.

   </details>

3. <!-- q: mcq id="e8e18df0" -->
   For $H^k = \tfrac12(x_k^2 + 2u_k^2) + \lambda_{k+1}(0.5x_k + u_k)$, stationarity gives:

   - [ ] $u_k = -2\lambda_{k+1}$
   - [x] $u_k = -\lambda_{k+1}/2$
   - [ ] $u_k = x_k$
   - [ ] $u_k = -0.5x_k$

   <details><summary>Answer</summary>

   $\partial H/\partial u_k = 2u_k + \lambda_{k+1} = 0$, so $u_k = \mathbf{-\lambda_{k+1}/2}$.

   </details>

4. <!-- q: exact id="883f6a1b" answer="-1.5" -->
   Stationarity for $\tfrac12 R u_k^2 + \lambda_{k+1} B u_k$ with $R = 4$, $B = 2$, $\lambda_{k+1} = 3$: what is $u_k$?

   <details><summary>Answer</summary>

   $Ru_k + B\lambda_{k+1} = 0$ gives $u_k = -2 \times 3 / 4 = \mathbf{-1.5}$.

   </details>

## Practice: the vector version
<!-- bite: ee9b491a-00c0-4b28-a1c2-922943edbc8e -->

Lewis problem 2.1-2: the bilinear system $x_{k+1} = Ax_k + Dx_ku_k + bu_k$ with $x_k \in \mathbb{R}^n$, a scalar input, and $J = \tfrac12x_N^TS_Nx_N + \tfrac12\sum(x_k^TQx_k + ru_k^2)$. Form the Hamiltonian and show that the optimal control is $u_k = -(b + Dx_k)^T\lambda_{k+1}/r$, then write the state and costate equations with $u_k$ eliminated.

**Done when:** your costate equation matches $\lambda_k = Qx_k + A^T\lambda_{k+1} - (b + Dx_k)^T\lambda_{k+1}\,D^T\lambda_{k+1}/r$. The [[control-theory/optimal-control-problem-bank|problem bank]] has the check.

## Before moving on
<!-- bite: 7a685d69-8060-4103-9461-dfcd5ae1f14c -->

You can write the Hamiltonian, the three equations and the boundary conditions, and solve a two-step problem. **Next:** [[control-theory/72-optimal-control-3|72 — Optimal Control 3: Minimum-Energy Control and Deadbeat]], which solves the fixed-final-state problem in closed form for a linear plant.

## Related
<!-- bite: 6f6fdc49-74d2-4368-a9f5-77536eaa20b5 -->

- Previous: [[control-theory/70-optimal-control-1|70 — Optimal Control 1: The Performance Index and the Discrete Recipe]] — choosing the inputs that make a cost smallest, and the Hamiltonian recipe solved on a two-step problem.
- [[operations-research/08-dynamic-programming|Dynamic Programming]]: the other road to the same answers.
- [[control-theory/optimal-control-problem-bank|Optimal control problem bank]]: every problem from the sheets.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 6e12a2c1-9cf0-4cb3-95ea-eb17e9dbc356 -->

**Level:** Advanced. **Covers:** Candidate plans scored, the costate run backwards with numbers, and a free end against a fixed end.

**Where it sits:** lesson 71 of 122, part 2 of 8 on optimal control.

**Source:** the author's optimal-control problem sheets, from F. L. Lewis, *Optimal Control*, chapter 2 (problems 2.1-1, 2.1-2, 2.2-6). Numbers and the cost curve are checked in `scripts/diagrams/control_theory.py`.
