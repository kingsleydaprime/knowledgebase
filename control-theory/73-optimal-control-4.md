---
id: 93217070-a901-40e5-847a-4e7532208664
---

# Optimal Control 4: Minimum Energy and Deadbeat, Worked

**Minimum-energy control reaches a target state with the least control effort; deadbeat control reaches it in the fewest possible steps.**

## Before you start
<!-- bite: b8e1df19-2022-4b9d-a73c-ae4716b76edd -->

You should have read [[control-theory/72-optimal-control-3|72 — Optimal Control 3: Minimum-Energy Control and Deadbeat]], which covered reaching a target with the least effort, and the fastest possible discrete controller. This lesson carries straight on from it.

## What minimum-energy and deadbeat control are
<!-- bite: 3129306f-b98f-4f44-a431-21443ce01fd0 -->

Optimal Control 3 solved minimum-energy control on a runaway plant and met deadbeat. Does the plan look the same on a plant that doesn't run away?

## Worked example 1: spreading effort on a cart that only adds
<!-- bite: 496b03f7-f4b0-4a18-a02a-83370e63c01f -->

**Formula.** $J = \tfrac12\sum_{k=0}^{2} u_k^2$ for $x_{k+1} = x_k + u_k$, $x_0 = 0$, target $x_3 = 6$.

**Knowns:** candidates $(2,2,2)$, $(6,0,0)$ and $(3,2,1)$ — each sums to 6.

**Want:** $J$ for each candidate $= ?$

## Worked example 1 continued: spreading effort on a cart that only adds
<!-- bite: b8bdf96a-f940-4208-bfb2-81e500ef2f3e -->

**Put in the values:** equal pushes: $\tfrac12(4+4+4) = \mathbf{6}$. One shove: $\tfrac12 \times 36 = \mathbf{18}$. Decreasing $(3,2,1)$: $\tfrac12(9+4+1) = \mathbf{7}$. Same total push, triple the cost for the shove — squared cost always rewards spreading when every push counts equally.

![Bar chart of costs to move a cart from 0 to 6 in 3 steps: equal pushes of 2 cost 6 in blue, one shove of 6 costs 18 in red, and pushes 3 2 1 cost 7 in orange.](images/ct-w32-43-spread.svg)

## Worked example 2: minimum energy on a stable plant pushes late
<!-- bite: 2122c0f1-8fac-45d9-b224-322d8dba3410 -->

**Formula.** $u_k = -\lambda_{k+1}$, $\lambda_k = 0.5\lambda_{k+1}$, so $u_k = -\lambda_3(0.5)^{2-k}$; substitute into the forward run to find $\lambda_3$.

**Knowns:** $x_{k+1} = 0.5x_k + u_k$, $x_0 = 4$, $N = 3$, target $x_3 = 0$, cost $\tfrac12\sum u_k^2$.

**Want:** $\lambda_3$, the three inputs, and $J$ $= ?$

## Worked example 2 continued: minimum energy on a stable plant pushes late
<!-- bite: 5c9c8f6f-a4ff-4c1e-9bbd-67df63d4df6b -->

**Put in the values:** $x_3 = 0.5 - 1.3125\lambda_3 = 0$ gives $\lambda_3 = \mathbf{0.381}$. Inputs: $(-0.25\lambda_3, -0.5\lambda_3, -\lambda_3) = \mathbf{(-0.095,\ -0.190,\ -0.381)}$, growing towards the end because early pushes decay away on this stable plant — the mirror image of the runaway plant. Cost $J = \tfrac12\sum u_k^2 = \mathbf{0.0952}$, and the forward run $4 \to 1.905 \to 0.762 \to 0$ checks it.

![Bar chart of minimum-energy input magnitudes for a stable plant from 4 to 0 in 3 steps: 0.095, 0.190 and 0.381 increasing towards the end because early pushes decay on their own.](images/ct-w32-43-stable-minenergy.svg)

## Worked example 3: two-state deadbeat in two steps at most
<!-- bite: d9a445f3-ed5b-44ec-a02b-a3a456a74400 -->

**Formula.** Deadbeat: every closed-loop pole at the origin, so $\det(sI - A + BK) = s^2$ for two states.

**Knowns:** $A = \begin{bmatrix}0 & 1 \\ -2 & -3\end{bmatrix}$, $B = \begin{bmatrix}0 \\ 1\end{bmatrix}$ (as a discrete-time system); start $\mathbf{x}_0 = [1,\ 1]^T$.

**Want:** $K$, then the state after one and two steps $= ?$

## Worked example 3 continued: two-state deadbeat in two steps at most
<!-- bite: 7534fb73-f91f-4617-9931-7671d099f5b6 -->

**Put in the values:** $s^2 + (3 + k_2)s + (2 + k_1) = s^2$ gives $k_1 = -2$, $k_2 = -3$, so $K = \mathbf{[-2,\ -3]}$ and $u = -K\mathbf{x} = 2x_1 + 3x_2$. Step 1: $u_0 = 5$, $\mathbf{x}_1 = [1,\ 0]^T$. Step 2: $u_1 = 2$, $\mathbf{x}_2 = \mathbf{[0,\ 0]^T}$. Exactly zero in at most two steps, as promised.

![Bar chart of deadbeat states from [1, 1]: step 0 both states at 1, step 1 first state 1 and second 0, step 2 both zero, blue for the first state and orange for the second.](images/ct-w32-43-deadbeat2.svg)

## Common pitfalls
<!-- bite: 1f565c52-2816-4da4-a493-20c74b5f9eb1 -->

1. **Forgetting that the costate runs backwards.** Here $\lambda$ doubles going *back* in time, which is why the early inputs are big.
2. **Dropping the $\tfrac12$.** It changes the cost's value, not the optimal inputs.
3. **Expecting deadbeat to be cheap.** It's the fastest, not the cheapest.
4. **Using the Gramian formula on an uncontrollable plant.** $G$ is singular, and some targets can't be reached.

5. **Assuming minimum-energy always pushes early.** Worked example 2 pushes late on a stable plant; direction follows the plant's amplification, not a rule of thumb.
6. **Calling deadbeat cheap.** Worked example 3 is fast, not cheap: compare its first push 5 with the minimum-energy plan's gentler start on the same plant in [[control-theory/70-optimal-control-1|lesson 70]].

## Limits: minimum energy and deadbeat
<!-- bite: 4b50ab23-6023-4e74-802e-94297a6b86fd -->

- **Gramian singular means unreachable.** Minimum-energy formulas need controllability on the horizon ([[control-theory/62-controllability-and-observability-1|lesson 62]]).
- **Deadbeat is discrete-time only.** Continuous poles cannot sit at the origin in finite time the same way.
- **Speed costs effort and noise.** Deadbeat's first push is usually the largest demand in the comparison.
- **Fixed-end plans are open loop.** A disturbance after planning invalidates them — [[control-theory/74-optimal-control-5|lesson 74]]'s feedback fix.

## Check your understanding: worked problems
<!-- bite: 593a0836-5a92-45ea-92c9-2415524a36a3 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="19c400d5" answer="1" -->
   $x_{k+1} = 0.5x_k + u_k$ with no input, $x_0 = 8$. What is $x_3$?

   <details><summary>Answer</summary>

   $8 \times 0.5^3 = \mathbf{1}$.

   </details>

2. <!-- q: exact id="be5b2a7b" answer="1.3125" sigfigs="4" -->
   For $x_{k+1} = 0.5x_k + u_k$, $B = R = 1$, $N = 3$: what is $G = 1 + 0.25 + 0.0625$?

   <details><summary>Answer</summary>

   $G = \mathbf{1.3125}$ — the same Gramian sum as worked example 2.

   </details>

3. <!-- q: exact id="ad9feeea" answer="3" -->
   Scalar plant $x_{k+1} = 3x_k + u_k$, deadbeat gain $u_k = -Kx_k$. What is $K$?

   <details><summary>Answer</summary>

   $3 - K = 0$ gives $K = \mathbf{3}$.

   </details>

4. <!-- q: exact id="f0c9b828" answer="18" -->
   $x_{k+1} = 2x_k + u_k$ from $x_0 = 3$ to $x_1 = 0$ in one step, cost $\tfrac12 u_0^2$. What is the cost?

   <details><summary>Answer</summary>

   $u_0 = -6$, so $J = \tfrac12 \times 36 = \mathbf{18}$ — the one-step (deadbeat) cost.

   </details>

5. <!-- q: mcq id="4ba95e8c" -->
   On the runaway plant $x_{k+1} = 2x_k + u_k$, minimum-energy inputs shrink towards the end. Why?

   - [ ] The costate is forgotten
   - [x] Early pushes are amplified by the plant, so they are worth more per unit effort
   - [ ] The Gramian is singular
   - [ ] Deadbeat forbids late pushes

   <details><summary>Answer</summary>

   Each early push is doubled repeatedly before the horizon; squared cost then favours loading the effective early steps.

   </details>

## Before moving on
<!-- bite: 8bf16ae3-c81e-4462-82fb-1846f478a301 -->

You can solve a minimum-energy problem with the recipe or the Gramian, and design a deadbeat gain. **Next:** [[control-theory/74-optimal-control-5|74 — Optimal Control 5: The Discrete Riccati Equation]], which turns the open-loop plan into feedback, by solving for the costate as a gain times the state.

## Related
<!-- bite: e554c506-0566-47b5-81f7-baa604272ceb -->

- Previous: [[control-theory/72-optimal-control-3|72 — Optimal Control 3: Minimum-Energy Control and Deadbeat]] — reaching a target with the least effort, and the fastest possible discrete controller.
- [[control-theory/62-controllability-and-observability-1|62 — Controllability and Observability 1: The Rank Tests]]: why $G$ must be invertible.
- [[control-theory/optimal-control-problem-bank|Optimal control problem bank]]
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 3a3e050b-8796-46a6-8d46-40c97df088fc -->

**Level:** Advanced. **Covers:** Effort spread on a cart that only adds, a stable plant that pushes late, and two-state deadbeat in two steps.

**Where it sits:** lesson 73 of 122, part 4 of 8 on optimal control.

**Source:** the author's optimal-control problem sheets, from F. L. Lewis, *Optimal Control*, section 2.2 (problems 2.2-4 and 2.2-5). Numbers checked in `scripts/diagrams/control_theory.py`.
