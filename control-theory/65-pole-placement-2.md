---
id: 3e64f9fd-4dad-4953-8480-bf4a41a21e06
---

# Pole Placement 2: Placing Poles, Worked

**Pole placement is choosing the state-feedback gains so the closed-loop poles land where you want them.**

## Before you start
<!-- bite: ebed7bf0-4bd2-4251-b55b-ba9cd7d33970 -->

You should have read [[control-theory/64-pole-placement-1|64 — Pole Placement 1: State Feedback and Choosing Poles]], which covered feeding back every state to put the poles exactly where you choose, where to choose, and integral action. This lesson carries straight on from it.

## What pole placement is
<!-- bite: f137a9f3-4b08-443e-9356-d3e905774d59 -->

Pole Placement 1 showed state feedback moving every pole. Can you find the gains yourself, by matching coefficients and by Ackermann's formula?

## Worked example 1: placing a scalar pole
<!-- bite: 51bba2db-e353-4eb8-95c8-edda42951182 -->

**Formula.** For $\dot{x} = ax + u$ with $u = -kx$ the closed-loop pole is $a - k$; set it equal to the target.

**Knowns:** $a = 3$ (unstable), target pole $-2$, starting state $x(0) = 2$.

**Want:** $k$, the closed-loop equation, and $x(1) = ?$

## Worked example 1 continued: placing a scalar pole
<!-- bite: 4c30722e-1f47-4adb-9ef0-974e8eec99c4 -->

**Put in the values:** $3 - k = -2$ gives $k = \mathbf{5}$. The closed loop is $\dot{x} = -2x$, so $x(1) = 2e^{-2} = \mathbf{0.271}$. One gain, one pole, set exactly — the scalar case is coefficient matching with a single coefficient.

![State from 2 decaying as 2 e to minus 2t under a placed pole at minus 2, reaching 0.271 at 1 second, replacing the open-loop growth of the unstable scalar plant.](images/ct-w32-39-scalar-place.svg)

## Worked example 2: placing two poles by matching coefficients
<!-- bite: 23582573-8272-4289-8a28-749bb52229f0 -->

**Formula.** Match $\det(sI - A + BK)$ to the target polynomial $(s - s_1)(s - s_2)$ expanded.

**Knowns:** $A = \begin{bmatrix}0 & 1 \\ -2 & -3\end{bmatrix}$, $B = \begin{bmatrix}0 \\ 1\end{bmatrix}$, target poles $-3 \pm j$, so the target is $s^2 + 6s + 10$.

**Want:** $K = [k_1,\ k_2]$, and the first input from $\mathbf{x} = [0.1,\ 0]^T$ $= ?$

## Worked example 2 continued: placing two poles by matching coefficients
<!-- bite: 1492fb41-8f6f-46a4-8c24-c0a0d6bb857c -->

**Put in the values:** the closed-loop polynomial is $s^2 + (3 + k_2)s + (2 + k_1)$. Matching: $k_2 = 3$ and $k_1 = 8$, so $K = \mathbf{[8,\ 3]}$. First input: $u = -K\mathbf{x} = -8 \times 0.1 = \mathbf{-0.8}$. Small state, small push — gains only bite as hard as the state asks.

![Complex plane showing open-loop poles at minus 1 and minus 2 as grey crosses moving to the blue target poles at minus 3 plus or minus j chosen by coefficient matching.](images/ct-w32-39-match-coeffs.svg)

## Worked example 3: Ackermann's formula by hand on a small case
<!-- bite: 0f1a794a-93db-4a13-920b-81ec726a5864 -->

**Formula.** Ackermann: $K = e_n^T\mathcal{C}^{-1}\phi(A)$, where $\mathcal{C}$ is the controllability matrix, $e_n^T = [0,\ \ldots,\ 1]$, and $\phi$ is the desired characteristic polynomial.

**Knowns:** same $A$ and $B$ as worked example 2, target $\phi(s) = s^2 + 8s + 15$ (poles $-3$, $-5$).

**Want:** $K$ from Ackermann's formula, checked against coefficient matching $= ?$

## Worked example 3 continued: Ackermann's formula by hand on a small case
<!-- bite: 991f7d85-553c-42fe-b7cc-2cfec272cc23 -->

**Put in the values:** $\mathcal{C} = \begin{bmatrix}0 & 1 \\ 1 & -3\end{bmatrix}$, $\mathcal{C}^{-1} = \begin{bmatrix}3 & 1 \\ 1 & 0\end{bmatrix}$, and $\phi(A) = A^2 + 8A + 15I = \begin{bmatrix}13 & 5 \\ -10 & -14\end{bmatrix}$. Then $K = [1,\ 0]\,\phi(A) = \mathbf{[13,\ 5]}$. Matching instead: $3 + k_2 = 8$ and $2 + k_1 = 15$ give the same $\mathbf{[13,\ 5]}$. Two routes, one gain — Ackermann earns its keep when matching by hand gets messy.

![Complex plane with open-loop poles at minus 1 and minus 2 as grey crosses and the Ackermann target poles at minus 3 and minus 5 as blue dots on the real axis.](images/ct-w32-39-ackermann.svg)

## Common pitfalls
<!-- bite: 5b8b3483-78a6-4b38-95db-4978ebc318f0 -->

1. **Placing poles without checking controllability.** If it fails on an unstable mode, no $K$ exists.
2. **Placing poles very far left.** The gains, the effort and the noise all grow; check the actuator command.
3. **Forgetting the offset.** Plain state feedback doesn't track; add an integrator.
4. **Assuming good poles mean good margins.** Check the margins separately.

5. **Placing poles you cannot afford.** Worked example 2's gentle $-0.8$ becomes a saturating push if the poles are moved ten times further; always compute the first input.
6. **Using $S_k$-style indexing from memory.** Plain state feedback has no time index: $K$ is one matrix, and $A - BK$ either has the target eigenvalues or it does not — verify by $\det(sI - A + BK)$.

## Limits: what placement does not promise
<!-- bite: dbac8cfb-1cbd-4bdf-8217-f6839aceb9b0 -->

- **Placement is model-exact.** Gains computed from $A$ place the poles of that $A$; model error moves them, with no margin guarantee.
- **Effort and noise grow with distance moved.** Saturation voids the placement entirely.
- **Margins are not part of the method.** Check them separately, which is why LQR ([[control-theory/78-lqr-1|lesson 78]]) is usually preferred.
- **Full state is required.** Without every state measured, an observer must supply estimates ([[control-theory/66-observers-1|lesson 66]]).

## Check your understanding: worked problems
<!-- bite: 68199d0e-e6b4-4ba4-83fb-146ea7eca1e2 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="28ee796a" answer="0" -->
   Plant $\dot{x} = -x + u$. What gain $k$ in $u = -kx$ puts the pole at $-1$?

   <details><summary>Answer</summary>

   $-1 - k = -1$ gives $k = \mathbf{0}$: the pole is already there, so the correct feedback is none.

   </details>

2. <!-- q: exact id="ad417f70" answer="18" -->
   $A = \begin{bmatrix}0 & 1 \\ -2 & -3\end{bmatrix}$, $B = \begin{bmatrix}0 \\ 1\end{bmatrix}$. To place $s^2 + 9s + 20$, what is $k_1$?

   <details><summary>Answer</summary>

   Closed-loop constant term: $2 + k_1 = 20$, so $k_1 = \mathbf{18}$ (and $k_2 = 6$).

   </details>

3. <!-- q: exact id="7d9858d8" answer="-5" -->
   Plant $\dot{x} = x + 2u$ with $u = -kx$, $k = 3$. Where is the closed-loop pole?

   <details><summary>Answer</summary>

   Pole $= 1 - 2 \times 3 = \mathbf{-5}$.

   </details>

4. <!-- q: mcq id="a8477324" -->
   Why not place every pole fifty times faster than the plant's natural poles?

   - [ ] The characteristic polynomial stops existing
   - [x] Effort, saturation and noise amplification grow with the gains
   - [ ] Poles must stay on the unit circle
   - [ ] Ackermann's formula forbids it

   <details><summary>Answer</summary>

   Fast poles demand large gains: the actuator saturates and measurement noise is amplified, so the placed poles no longer describe the real loop.

   </details>

5. <!-- q: sketch id="9c5d4abd" -->
   Sketch target poles for a specification of damping ratio 0.707 and settling in about 1 second (real part $-4$), and mark where they sit.

   <details><summary>Answer</summary>

   ![Sketch answer: complex plane with target poles at minus 4 plus 4j and minus 4 minus 4j, on the 45 degree lines for damping ratio 0.707 and on the vertical line at real part minus 4 for settling near 1 second.](images/ct-w32-39-sketch-answer.svg)

   What to check:
   - $\zeta = 0.707$ puts the poles on 45 degree lines from the origin.
   - Settling near 1 s needs $\zeta\omega_n = 4$, so the real part is $-4$.
   - Together: $-4 \pm 4j$, that is $s^2 + 8s + 32$.

   </details>

## Before moving on
<!-- bite: c3f01ca7-e84f-40aa-b9e9-be91108b215e -->

You can place poles by hand, choose where to put them, and add integral action. **Next:** [[control-theory/66-observers-1|66 — Observers 1: The Luenberger Observer]], which estimates the states you can't measure so that state feedback works with real sensors.

## Related
<!-- bite: 829c401e-8119-4f78-89d3-23abb37ab4ee -->

- Previous: [[control-theory/64-pole-placement-1|64 — Pole Placement 1: State Feedback and Choosing Poles]] — feeding back every state to put the poles exactly where you choose, where to choose, and integral action.
- [[control-theory/78-lqr-1|78 — LQR 1: The Riccati Solution and Choosing Weights]]: choosing $K$ by optimisation instead.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: b6721f60-b75a-4628-b669-62cc16497444 -->

**Level:** Advanced. **Covers:** Placing a scalar pole, two poles by matching coefficients, and Ackermann's formula by hand.

**Where it sits:** lesson 65 of 122, part 2 of 2 on pole placement, the second of two on what state feedback can do.

**Source:** `[reference]`, assembled from standard control texts. The simulation and gains are checked in `scripts/diagrams/control_theory.py`.
