---
id: f389f948-39a9-4051-83f2-44ebcef70630
---

# Phase Plane 4: Linear Equilibria, Worked

**A linear system's equilibrium takes one of six shapes, set by the eigenvalues of its system matrix.**

## Before you start
<!-- bite: 27aec2a5-20d1-40cb-a9de-c595acc010ba -->

You should have read [[control-theory/89-phase-plane-3|89 — Phase Plane 3: The Equilibria of Linear Systems]], which covered the six shapes a linear system's portrait can take. This lesson carries straight on from it.

## What a linear equilibrium's shape is
<!-- bite: 0ea581e1-5268-4c11-b67d-2050368751ff -->

Phase Plane 3 named the six shapes a linear portrait can take. Can you classify fresh systems and sketch them from the eigenvalues?

## Worked example 1: a fresh stable node
<!-- bite: 36ef1eea-3000-4578-83c7-27527d3d57c5 -->

In words first: two decay rates, two straight-line directions — trajectories far out run parallel to the fast one, close in they hug the slow one.

**Formula.** Eigenvalues from $\det(A - \lambda I) = 0$; eigenvector for $\lambda$ from $(A - \lambda I)v = 0$; near-origin tangency follows the eigenvalue closest to zero.

**Knowns:** $A = \begin{bmatrix}-2 & 1\\0 & -3\end{bmatrix}$.

**Want:** eigenvalues, both eigenvectors, and the near/far behaviour $= ?$

## Worked example 1 continued: a fresh stable node
<!-- bite: dbd27db0-d51a-4c41-ad41-b038a09a3654 -->

**Put in the values:** eigenvalues $\mathbf{-2}$ and $\mathbf{-3}$ (upper triangular). For $-2$: $(A + 2I)v = 0$ gives $v = (1, 0)$, the slow direction along the $x_1$ axis. For $-3$: $v = (1, -1)$, the fast direction. Both negative, so a **stable node**: far out trajectories run parallel to $(1, -1)$; near the origin the fast part $e^{-3t}$ is gone and all curves arrive tangent to the $x_1$ axis.

![Stable node portrait with slow eigenvector along the horizontal axis and fast eigenvector along (1, minus 1).](images/ct-w33-52-we1-stable-node.svg)

## Worked example 2: a fresh saddle
<!-- bite: 9289a79c-52a0-4829-be98-58dad11c2002 -->

In words first: one direction decays, the other grows — almost every start is eventually thrown out.

**Formula.** Same recipe: characteristic polynomial, then one eigenvector per eigenvalue.

**Knowns:** $A = \begin{bmatrix}0 & 1\\2 & -1\end{bmatrix}$.

**Want:** eigenvalues, eigenvectors, and which starts reach the origin $= ?$

## Worked example 2 continued: a fresh saddle
<!-- bite: 8c352966-8e92-4977-9cda-e1d156e8bd04 -->

**Put in the values:** $\det(A - \lambda I) = \lambda^2 + \lambda - 2 = 0$ gives $\lambda = \mathbf{1, -2}$: opposite signs, a **saddle**. Eigenvectors: $(1, 1)$ for $+1$ (unstable, trajectories leave along it), $(1, -2)$ for $-2$ (stable, trajectories arrive along it). Only starts exactly on the $(1, -2)$ line reach the origin; every other start bends away along $(1, 1)$. $\det A = -2 < 0$ was the giveaway before any eigenvector was computed.

![Saddle portrait with trajectories arriving along the stable eigenvector (1, minus 2) and leaving along (1,1).](images/ct-w33-52-we2-saddle.svg)

## Worked example 3: a fresh stable focus, point by point
<!-- bite: 8337908e-e1d4-42f9-a1a5-6d99ee277abd -->

In words first: the radius decays exponentially while the angle turns steadily — a logarithmic spiral with a calculable timetable.

**Formula.** For $\lambda = \alpha \pm j\beta$: $r(t) = r_0e^{\alpha t}$, $\theta(t) = \theta_0 + \beta t$.

**Knowns:** $A = \begin{bmatrix}-1 & 3\\-3 & -1\end{bmatrix}$, start $(1, 0)$.

**Want:** eigenvalues, the period, and the state at $t = 1$ s $= ?$

## Worked example 3 continued: a fresh stable focus, point by point
<!-- bite: 5d3a63f7-bebb-44f6-8db6-5570929ba789 -->

**Put in the values:** $\lambda = \mathbf{-1 \pm 3j}$ (stable focus), period $2\pi/3 = \mathbf{2.09}$ s. At $t = 1$: $r = e^{-1} = 0.368$, $\theta = 3$ rad, so $x(1) = 0.368(\cos 3, \sin 3) = \mathbf{(-0.36,\ 0.05)}$. The runnable check prints the same spiral at $t = 0, 0.5, 1, 2$ — radius and angle each doing exactly what the formula said.

![Stable focus spiral from (1,0) passing through (minus 0.36, 0.05) at 1 second.](images/ct-w33-52-we3-stable-focus.svg)

## Runnable check: focus points from the formula
<!-- bite: 073cdbdb-bffa-4fdd-9d0e-6a78166042da -->

Worked example 3 evaluated at four times, plus the node of worked example 1 checked at $t = 1$. Save as `focus_points.py` and run `python3 focus_points.py` from the folder containing it:

```python
import math
# Focus of WE3 from (1,0): radius e^-t, angle 3t. Print the t=1 point.
for T in (0.0, 0.5, 1.0, 2.0):
    r = math.exp(-T); print(f"t={T}: x1={r*math.cos(3*T):+.3f} x2={r*math.sin(3*T):+.3f}")
# Node of WE1 from (2,1) at t=1: x2 = e^-3 and x1 = 3e^-2 - e^-3
print("node check t=1:", 3*math.exp(-2)-math.exp(-3), math.exp(-3))
```

You should see:

```text
t=0.0: x1=+1.000 x2=+0.000
t=0.5: x1=+0.043 x2=+0.605
t=1.0: x1=-0.364 x2=+0.052
t=2.0: x1=+0.130 x2=-0.038
node check t=1: 0.35621878134197416 0.049787068367863944
```

The $t = 1$ point $(-0.364, 0.052)$ is the red dot in the picture, and the node check gives $x_1 = 3e^{-2} - e^{-3} = 0.356$, $x_2 = e^{-3} = 0.050$ for a start at $(2, 1)$.

## Common pitfalls
<!-- bite: 62a0cdf4-ffa2-44b9-996a-1e76b70fd77a -->

1. **Mixing up slow and fast eigenvectors.** Near a stable node, trajectories hug the *slow* one.
2. **Calling a saddle "partly stable".** Unless you start exactly on the stable line, you leave. It's unstable.
3. **Reading a centre as stable.** It's only marginally stable: closed orbits, no convergence.
4. **Missing the line of equilibria.** A zero eigenvalue means infinitely many equilibria, not one.

## Common pitfalls continued: repeated and marginal cases
<!-- bite: 94984f5a-d813-42f7-8dcb-1e99264c3780 -->

5. **Confusing a star node with a degenerate node.** Repeated $\lambda$ with two eigenvectors ($k = 0$) gives straight-line trajectories; with one eigenvector ($k = 1$) every trajectory curves to be tangent to it. Same eigenvalue, different portraits.
6. **Classifying from the trace alone.** Trace tells you the sum of real parts, not whether they are real or complex. The discriminant $\mathrm{tr}^2 - 4\det$ decides node against focus; both numbers, always.

## Limits: a linear catalogue with a local licence
<!-- bite: 6bfc977d-c9c2-4802-94d9-9789838cbb34 -->

- **Global for linear, local for nonlinear.** These six portraits hold over the whole plane only because the system *is* $\dot{x} = Ax$. Around a nonlinear equilibrium they describe a neighbourhood (next lesson), and fail exactly at centres.
- **Zero eigenvalues break isolation.** A zero eigenvalue means a whole line (or plane) of equilibria, so "the type of the equilibrium" stops making sense — classify the flow onto the line instead (main text, Case 4).
- **Defective cases need care.** A repeated eigenvalue with one eigenvector is a measure-zero knife-edge: round the matrix slightly and it splits into a node or a focus. Treat exact repetitions as idealisations.

## Check your understanding: worked problems
<!-- bite: f8077686-a18d-4466-be2a-49afbcda1787 -->

Work each one out on paper first, then type your answer. Draw the last one on paper before opening its answer picture.

1. <!-- q: exact id="d0aa47be" answer="-0.25" -->
   $A = \begin{bmatrix}0 & 1\\-9 & -0.5\end{bmatrix}$ has complex eigenvalues. What is their real part?

   <details><summary>Answer</summary>

   The characteristic polynomial is $s^2 + 0.5s + 9$, whose roots have real part $-0.5/2 = \mathbf{-0.25}$: a stable focus.

   </details>

2. <!-- q: mcq id="52aa4bc0" -->
   $A = \begin{bmatrix}2 & 0\\0 & -5\end{bmatrix}$. What is the equilibrium at the origin?

   - [ ] Stable node
   - [x] Saddle point
   - [ ] Stable focus
   - [ ] Centre

   <details><summary>Answer</summary>

   Eigenvalues $+2$ and $-5$: opposite signs, so a saddle — arrivals along the $x_2$ axis, departures along $x_1$.

   </details>

3. <!-- q: mcq id="44f069a7" -->
   $A = \begin{bmatrix}-3 & 0\\0 & -3\end{bmatrix}$ (repeated eigenvalue $-3$, two independent eigenvectors). What do trajectories look like?

   - [ ] Spirals into the origin
   - [x] Straight lines into the origin (a star node)
   - [ ] Closed ellipses
   - [ ] Hyperbolas leaving the origin

   <details><summary>Answer</summary>

   Both modes decay at the same rate with no preferred direction, so every trajectory is a straight line in: a star node.

   </details>

4. <!-- q: exact id="4df092db" answer="-0.505" sigfigs="3" -->
   $A = \begin{bmatrix}-0.5 & 2\\-2 & -0.5\end{bmatrix}$ has eigenvalues $-0.5 \pm 2j$. From $(2, 0)$, the radius is $2e^{-0.5t}$ and the angle is $2t$. What is $x_1$ at $t = 1$ s?

   <details><summary>Answer</summary>

   $r(1) = 2e^{-0.5} = 1.213$, angle $2$ rad, so $x_1 = 1.213\cos 2 = \mathbf{-0.505}$.

   </details>

5. <!-- q: sketch id="9d07cd54" -->
   Sketch the portrait for $A = \begin{bmatrix}1 & 1\\0 & -2\end{bmatrix}$ near the origin.

   <details><summary>Answer</summary>

   ![Sketch answer saddle portrait with unstable direction along the horizontal axis and stable direction (1, minus 3).](images/ct-w33-52-sketch-answer.svg)

   What to check:

   - Eigenvalues $+1$ and $-2$: a saddle (determinant $-2 < 0$).
   - Departures along the $x_1$ axis (eigenvector $(1,0)$ for $+1$); arrivals only along the $(1, -3)$ line.
   - Hyperbola-like curves elsewhere, bending from the blue line towards the red axis.

   </details>

## Before moving on
<!-- bite: b4ec8a7e-fd83-4b40-90fd-33a2f12dc0bd -->

You can classify any linear equilibrium and sketch its portrait. **Next:** [[control-theory/91-phase-plane-5|91 — Phase Plane 5: Linearising Around an Equilibrium]], which uses this catalogue to classify the equilibria of nonlinear systems, and finds where it breaks.

## Related
<!-- bite: ecec32da-b024-418a-9af4-65f747198618 -->
- Previous: [[control-theory/89-phase-plane-3|89 — Phase Plane 3: The Equilibria of Linear Systems]] — the six shapes a linear system's portrait can take.


- [[control-theory/57-state-space-2|57 — State Space 2: Solution, Eigenvalues and Conversions]]: eigenvalues as poles.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 7a790907-83f5-429d-8ef7-76d705953702 -->

**Level:** Advanced. **Covers:** A fresh stable node, a fresh saddle, and a stable focus point by point.

It carries three formula-first worked examples (a stable node, a saddle and a stable focus tracked point by point), each pictured, plus a runnable check and a pictured sketch question.

**Where it sits:** lesson 90 of 122, part 4 of 6 on phase plane.

**Source:** the author's nonlinear-control lecture notes, F. Abdollahi, *Nonlinear Control*, lecture 2, slides 12 to 25. Portraits computed in `scripts/diagrams/control_theory.py`.
