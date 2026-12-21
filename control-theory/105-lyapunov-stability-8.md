---
id: 2b1cd33d-8d51-45cd-bba2-2faa173291af
---

# Lyapunov Stability 8: The Lyapunov Equation, Worked

**The Lyapunov equation $A^T P + P A = -Q$ finds a quadratic $V = x^T P x$ for a linear system automatically.**

## Before you start
<!-- bite: 935f8e15-d2f7-4238-b540-c794710581d4 -->

You should have read [[control-theory/104-lyapunov-stability-7|104 — Lyapunov Stability 7: The Lyapunov Equation and the Indirect Method]], which covered computing that function for linear systems, and why linearisation works. This lesson carries straight on from it.

## What the Lyapunov equation is
<!-- bite: 61788a0c-76d5-4102-989a-d225045c583f -->

Lyapunov Stability 7 found $V$ automatically from the Lyapunov equation. Can you solve it by hand and use it to bound a nonlinear system?

## Worked example 1: solving a fresh 2x2 system by hand
<!-- bite: 80ce312f-80a3-4c7c-9413-324ab257ccac -->

**Formula.** $PA + A^TP = -Q$ with $P = \begin{bmatrix}p_1 & p_2 \\ p_2 & p_3\end{bmatrix}$ symmetric, $Q = I$; then check $P$ positive definite.

**Knowns:** $A = \begin{bmatrix}0 & 1 \\ -3 & -4\end{bmatrix}$ (eigenvalues $-1, -3$).

**Want:** $P$, a positive-definiteness check, and $V$ at $(2, 0)$ $= ?$

## Worked example 1 continued: P from three small equations
<!-- bite: 444e30e7-32d2-4323-bffb-4a4fa3a3de99 -->

**Put in the values:** multiplying out, $A^TP + PA = \begin{bmatrix}-6p_2 & p_1 - 4p_2 - 3p_3 \\ p_1 - 4p_2 - 3p_3 & 2p_2 - 8p_3\end{bmatrix} = \begin{bmatrix}-1 & 0 \\ 0 & -1\end{bmatrix}$. So $-6p_2 = -1$ gives $p_2 = 1/6$; $2p_2 - 8p_3 = -1$ gives $p_3 = 1/6$; then $p_1 = 4p_2 + 3p_3 = 7/6$. Thus $P = \begin{bmatrix}7/6 & 1/6 \\ 1/6 & 1/6\end{bmatrix}$, with $p_1 > 0$ and $\det P = 7/36 - 1/36 = \mathbf{1/6} > 0$: positive definite, confirming stability. At $(2,0)$, $V = (7/6)(4) = \mathbf{4.67}$, and the simulated motion crosses the $V$ ellipses inwards.

![Level ellipses of V for the hand-solved P, with the trajectory from (2, 0) crossing them inwards as V falls from 4.67.](images/ct-w34-60-lyap-solve.svg)

## Worked example 2: both scalar equations
<!-- bite: c82e3a4c-615c-44d3-b2b2-8084a078aabf -->

**Formula.** Continuous scalar $\dot{x} = ax$: $2aP = -Q$. Discrete scalar $x(k+1) = ax(k)$: $(a^2 - 1)P = -Q$.

**Knowns:** continuous $a = -2$, $Q = 1$; discrete $a = 0.25$, $Q = 1$.

**Want:** both $P$ values $= ?$

## Worked example 2 continued: a quarter, and sixteen fifteenths
<!-- bite: fc1f390c-8e5b-4227-994b-a4c31e6443e6 -->

**Put in the values:** continuous, $-4P = -1$ so $P = \mathbf{1/4}$. Discrete, $(0.0625 - 1)P = -1$ so $P = 1/0.9375 = 16/15 = \mathbf{1.067}$. Both positive, matching $ |a| < 1 $ (discrete) and $a < 0$ (continuous). From $x = 1$ the discrete energy $V = (16/15)x^2$ steps $1.067, 0.0667, 0.00417, \ldots$ — each drop exactly $x(k)^2$, the $-Q$ term.

![Bars of the discrete scalar energy V equals P x squared with P equals 16/15 at steps 0 to 5 from x equals 1, dropping by x(k) squared each step.](images/ct-w34-60-scalar-p.svg)

## Worked example 3: the indirect bound with numbers
<!-- bite: 8a571629-9163-471c-92dd-d98f24baeaa6 -->

**Formula.** $\dot{V} = -\|x\|^2 + 2x^TPh(x)$ for $\dot{x} = Ax + h(x)$; negative while $\|h(x)\|/\|x\| < 1/(2\|P\|)$.

**Knowns:** $A = \mathrm{diag}(-1, -2)$ and $h = [0,\ 2x_1^2]^T$, $Q = I$. The Lyapunov equation gives $P = \mathrm{diag}(1/2, 1/4)$, so $\|P\| = 0.5$.

**Want:** $\dot{V}$ at $(1,1)$, $(2,2)$, $(3,3)$, and the guaranteed radius $= ?$

## Worked example 3 continued: negative at (1, 1), positive at (3, 3)
<!-- bite: cf09418b-2640-446b-a0da-e372a3f85ffd -->

**Put in the values:** $\dot{V} = -(x_1^2 + x_2^2) + x_1^2 x_2$. At $(1,1)$: $-2 + 1 = \mathbf{-1}$. At $(2,2)$: $-8 + 8 = \mathbf{0}$. At $(3,3)$: $-18 + 27 = \mathbf{+9}$ — the nonlinear term has won, out at radius $≈ 4.24$. The proof's guarantee: $\|h\|/\|x\| \le 2|x_1| \le 2\|x\|$, which is below $1/(2\|P\|) = 1$ when $\|x\| < \mathbf{0.5}$. So $\dot{V} < 0$ is _proved_ inside radius 0.5, _true_ on a far larger region (the picture's green), and false at $(3,3)$ — all three facts at once, which is exactly the indirect method's character.

![A grid coloured by the sign of V dot for the indirect example: green where V dot is negative, red at the upper corners, with the black guaranteed disc of radius 0.5 around the origin.](images/ct-w34-60-indirect.svg)

## Common pitfalls
<!-- bite: 1a4575de-58d3-44ea-ae6e-c0b546400176 -->

1. **Solving for a non-symmetric $P$.** Take $P$ symmetric; for a stable $A$ the solution is unique and symmetric.
2. **Checking only that $P$ exists.** It must be positive definite.
3. **Using the indirect method at a centre.** Eigenvalues on the axis give no conclusion.
4. **Mixing up the two equations.** Continuous: $PA + A^TP = -Q$. Discrete: $A^TPA - P = -Q$.

## Common pitfalls continued: using the machine
<!-- bite: f5251f49-b10d-4031-97ea-c5810a07f491 -->

5. **Choosing an indefinite or singular $Q$.** The theorem needs $Q$ positive definite; with $Q$ merely semidefinite the same algebra can "solve" for unstable systems into false certificates.
6. **Reading the guaranteed disc as the true basin.** Worked example 3's radius 0.5 is what the _proof_ reaches; $\dot{V}$ really stays negative much farther out. The disc is a floor on knowledge, not a fence around the truth.

## Limits: exact for linear, local for nonlinear
<!-- bite: c4dea6fb-11dc-49e6-a9e8-723161cf720f -->

- **The equation is a linear-systems tool.** For $\dot{x} = Ax$ the test is exact (both directions); for nonlinear systems the same $P$ certifies only a neighbourhood, via the indirect method's bound.
- **Centres stay undecided.** Eigenvalues on the imaginary axis give no indirect verdict, however clean the linear $P$ looks; higher-order terms decide (lesson 90).
- **Conditioning is a practical limit.** For large or stiff $A$, hand and even numerical solutions of $PA + A^TP = -Q$ can lose the positive-definiteness accuracy the verdict rests on; the 2x2 hand method of worked example 1 does not scale by hand.

## Check your understanding: worked problems
<!-- bite: 460455de-deb2-430a-9501-1afdfdf5276f -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="53d7a9d2" answer="0.125" -->
   For $\dot{x} = -4x$ with $Q = 1$, solve $2aP = -1$ ($a = -4$). What is $P$?

   <details><summary>Answer</summary>

   $-8P = -1$, so $P = \mathbf{1/8} = 0.125$.

   </details>

2. <!-- q: exact id="126ec6f8" answer="1.0417" accept="25/24" sigfigs="3" -->
   For $x(k+1) = 0.2x(k)$ with $Q = 1$, solve $(a^2-1)P = -1$. What is $P$?

   <details><summary>Answer</summary>

   $(0.04 - 1)P = -1$, so $P = 1/0.96 = 25/24 \approx \mathbf{1.04}$.

   </details>

3. <!-- q: exact id="8c3e99f8" answer="0.4" -->
   Gradient descent on $f = \tfrac12 x^TQx$ with $Q$ eigenvalues 2 and 5: what is the largest convergent step bound $2/\lambda_{max}$?

   <details><summary>Answer</summary>

   $2/5 = \mathbf{0.4}$. Any $0 < \alpha < 0.4$ converges.

   </details>

4. <!-- q: mcq id="8291cd0f" -->
   A Jacobian has eigenvalues $-1$ and $\pm 2j$. The indirect method concludes:

   - [ ] Locally asymptotically stable
   - [ ] Unstable
   - [x] Nothing: eigenvalues on the imaginary axis
   - [ ] Marginally stable

   <details><summary>Answer</summary>

   Any axis eigenvalue blocks the indirect verdict; the higher-order terms decide via the direct method.

   </details>

## Before moving on
<!-- bite: f3a1fb0d-ee91-4031-b447-64ea99eab232 -->

You can solve the Lyapunov equation, use it as a stability test, and explain the indirect method. That completes stability analysis. **Next:** [[control-theory/106-absolute-stability-1|106 — Absolute Stability 1: The Circle Criterion]], which drops the assumption that the nonlinearity is known and asks what sector bounds alone can guarantee.

## Related
<!-- bite: 4ed823ff-c247-4a9f-9351-f5944bf0f2e2 -->

- Previous: [[control-theory/104-lyapunov-stability-7|104 — Lyapunov Stability 7: The Lyapunov Equation and the Indirect Method]] — computing that function for linear systems, and why linearisation works.
- [[control-theory/73-optimal-control-5|73 — Optimal Control 5: The Discrete Riccati Equation]]: the discrete Lyapunov equation pricing a gain.
- [[control-theory/90-phase-plane-5|90 — Phase Plane 5: Linearising Around an Equilibrium]]: classifying equilibria by linearisation.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: dc1c2faf-b693-4b61-aae0-08f3c502e5e9 -->

**Level:** Advanced. **Covers:** A 2x2 Lyapunov equation solved by hand, both scalar equations, and the indirect bound with numbers.

**Where it sits:** lesson 105 of 119, part 8 of 8 on lyapunov stability.

**Source:** the author's notes from Dahleh, Dahleh and Verghese, *Lectures on Dynamic Systems and Control*, chapter 13 (exercises 13.3, 13.4, 13.6, 13.7 and 13.8), MIT OpenCourseWare 6.241J. Numbers checked in `scripts/diagrams/control_theory.py`.
