---
id: d6a8a1da-ea85-4cfd-8232-a553be10fd51
---

# Phase Plane 2: The Equilibria of Linear Systems

Lesson 84 drew portraits by arrows and isoclines — what shapes are possible, and what decides between them?

## Before you start
<!-- bite: ce10980b-3c56-4381-bcb2-2a31128177fe -->

You should have read [[control-theory/84-phase-plane-1|84 — Phase Plane 1: Trajectories, Vector Fields and Isoclines]], and be able to find the eigenvalues and eigenvectors of a 2×2 matrix ([[control-theory/56-state-space-2|56 — State Space 2: Solution, Eigenvalues and Conversions]]).

After this lesson you will be able to:

1. classify the equilibrium of $\dot{x} = Ax$ from the eigenvalues of $A$;
2. sketch each portrait, including which eigenvector trajectories hug near the origin;
3. handle the special cases: repeated eigenvalues and zero eigenvalues;
4. explain why these linear results hold everywhere, but only locally for nonlinear systems.

## What classifying linear equilibria is
<!-- bite: 9dfaa8c1-1a21-46a0-8bd3-64defe0ffe80 -->

Lesson 84 drew portraits by brute force. Before going back to nonlinear systems, it pays to know every shape a *linear* system can make, because near an equilibrium, a nonlinear system usually looks just like its linearisation (lesson 86). So this catalogue is the vocabulary for describing any equilibrium.

For $\dot{x} = Ax$ with $A$ a 2×2 matrix, the solution from $x_0$ is $x(t) = Me^{J_rt}M^{-1}x_0$, where $M$ holds the eigenvectors and $J_r$ is the **real Jordan form** of $A$. Depending on the eigenvalues, $J_r$ is one of three shapes:

$$\begin{bmatrix}\lambda_1 & 0 \\ 0 & \lambda_2\end{bmatrix} \text{ (real, distinct)}, \quad \begin{bmatrix}\lambda & k \\ 0 & \lambda\end{bmatrix} \text{ (real, repeated)}, \quad \begin{bmatrix}\alpha & -\beta \\ \beta & \alpha\end{bmatrix} \text{ (complex } \alpha \pm j\beta)$$

## Seeing a system look like its linearisation
<!-- bite: e5fa11f8-ad88-4cfb-8f35-f834459119e3 -->

![The damped pendulum, purple, and its linearisation at the bottom, grey dashed, from the same starts. Close in, starts 0.2 from the origin, they are indistinguishable. Far out, starts 2.5 rad, they part company and one trajectory goes over the top.](images/sweep-near-equilibrium.svg)

The damped pendulum (purple) and its linearisation at the bottom (grey dashed), from the same starting points. Close in, on the left, they can't be told apart: the grey lies under the purple, and both are the same spiral. Far out, on the right, they separate. One of the real pendulum's trajectories even swings over the top, something the linear model can't do.

So near an equilibrium, a linear portrait is a faithful picture of the nonlinear one. That's why the catalogue of linear portraits comes first.

## Think of it like this
<!-- bite: ec418f24-3c87-409c-bee6-62c1ccbf1ef1 -->

Think of the origin as a plughole and the trajectories as water. Water can drain straight in (a **node**), swirl round as it drains (a **focus**), circle for ever without draining (a **centre**), or come in from two sides and shoot off along the other two, like water hitting a ridge (a **saddle**). Turn every arrow round and draining becomes gushing: an unstable node or focus.

**Where the analogy stops working.** Real water always drains in the end. Here a saddle's water, apart from one exact line, always leaves, and a centre's never drains at all.

## Terms used in linear equilibria
<!-- bite: 5e6db1a5-3de5-443c-8c07-908bdf14ebc2 -->

1. **Node**: This is an equilibrium whose trajectories all enter or leave along eigenvector directions without turning — decided by two real eigenvalues of the same sign.
2. **Saddle point**: This is an equilibrium with real eigenvalues of opposite signs: trajectories arrive along one eigenvector and leave along the other. It is always unstable.
3. **Focus**: This is an equilibrium with complex eigenvalues whose trajectories spiral — in if the real part is negative, out if positive.
4. **Centre**: This is the marginal case of complex eigenvalues on the imaginary axis, $\alpha = 0$: closed elliptical orbits, sustained oscillation with no convergence.

## Case 1: two different real eigenvalues
<!-- bite: 4a6f6957-f6f2-45eb-b557-6d9b6167bad4 -->

Change coordinates to $z = M^{-1}x$, along the eigenvectors. The system splits in two independent equations:

$$\dot{z}_1 = \lambda_1z_1, \quad \dot{z}_2 = \lambda_2z_2 \quad\Longrightarrow\quad z_1 = z_{10}e^{\lambda_1t},\ z_2 = z_{20}e^{\lambda_2t}$$

Eliminate $t$ and every trajectory is a curve $z_2 = Cz_1^{\lambda_2/\lambda_1}$. The portrait depends on the signs of the eigenvalues.

**Stable node** ($\lambda_2 < \lambda_1 < 0$): both terms die, so every trajectory heads into the origin. $e^{\lambda_2t}$ dies faster, so $\lambda_2$ is the **fast** eigenvalue and $v_2$ the fast eigenvector. Near the origin, trajectories are **tangent to the slow eigenvector** $v_1$ (the fast part has already gone); far away, they run **parallel to the fast eigenvector** $v_2$.

**Unstable node** ($\lambda_2 > \lambda_1 > 0$): the same shapes with the arrows reversed.

## Seeing a stable node
<!-- bite: c9a4479f-56c9-4942-95db-a3840c4910c2 -->

![A stable node: A = [-3 2; 2 -3], eigenvalues -1, slow, eigenvector [1, 1], and -5, fast, eigenvector [1, -1]. Far out the trajectories run parallel to the fast eigenvector; close in they enter tangent to the slow one](images/sweep-stable-node.svg)

A stable node with $\lambda_1 = -1$ (slow, blue line) and $\lambda_2 = -5$ (fast, orange line). Follow any purple trajectory in from the edge. At first it runs roughly parallel to the orange line: far out, the fast part is large and changing quickly. Then it bends and enters the origin along the blue line: the fast part has died, and only the slow part is left.

Every trajectory here is one of the curves $z_2 = Cz_1^{5}$ in eigenvector coordinates, which is why they all flatten onto the slow line.

## Case 1: the saddle
<!-- bite: cba9f3e7-759a-4061-806b-50db5332e779 -->

**Saddle point** ($\lambda_2 < 0 < \lambda_1$): one term dies and the other grows. Trajectories are hyperbola-like curves that come in along the **stable eigenvector** $v_2$ and leave along the **unstable eigenvector** $v_1$.

There are exactly four special trajectories: two along $v_2$ heading *into* the origin (the **stable trajectories**) and two along $v_1$ heading *out* (the **unstable** ones). Start anywhere else and you eventually leave. A saddle is always unstable.

## Case 2: complex eigenvalues
<!-- bite: eafc2f20-e778-4610-a7aa-7dd14dfcf2e5 -->

With $\lambda = \alpha \pm j\beta$, switch to polar coordinates in the $z$ plane, $r = \sqrt{z_1^2 + z_2^2}$, $\theta = \tan^{-1}(z_2/z_1)$:

$$\dot{r} = \alpha r,\ \ \dot\theta = \beta \quad\Longrightarrow\quad r(t) = r_0e^{\alpha t},\ \ \theta(t) = \theta_0 + \beta t$$

The angle turns steadily, and the radius grows or shrinks: a logarithmic spiral. The real part $\alpha$ decides which:

1. **$\alpha < 0$, stable focus**: the spiral winds into the origin. The suspension (lesson 55) is one.
2. **$\alpha > 0$, unstable focus**: the spiral winds out.
3. **$\alpha = 0$, centre**: $r$ stays at $r_0$, so trajectories are closed circles (ellipses in the original coordinates). The frictionless pendulum, linearised, is one.

## The six portraits
<!-- bite: d8109e08-b830-4873-849f-c0df21450fd1 -->

![Six phase portraits of linear systems: a stable node with trajectories entering tangent to the slow eigenvector; an unstable node with the same shapes leaving; a saddle with trajectories arriving along one eigenvector and leaving along the other; a stable focus spiralling in; an unstable focus spiralling out; and a centre of closed ellipses.](images/ct-pp-six-types.svg)

## Case 3: repeated eigenvalues
<!-- bite: 759ce50e-fd14-46c8-abcf-0b464e479935 -->

With $\lambda_1 = \lambda_2 = \lambda \ne 0$, the Jordan form has a $k$ that is 0 or 1:

1. **$k = 0$** (two independent eigenvectors): both modes decay at the same rate, so there's no fast or slow direction and every trajectory is a **straight line** into (or out of) the origin. Sometimes called a **star node**.
2. **$k = 1$** (only one eigenvector): $z_1 = e^{\lambda t}(z_{10} + kz_{20}t)$, $z_2 = z_{20}e^{\lambda t}$. Trajectories curve and all become tangent to the single eigenvector: a **degenerate node**.

Either way it's a stable node if $\lambda < 0$ and unstable if $\lambda > 0$.

## Case 4: zero eigenvalues
<!-- bite: 53e53728-3728-4f44-b059-8e7afbe81c51 -->

A zero eigenvalue means $A$ is singular, so **every vector in its null space is an equilibrium**: there's a whole line of them.

1. **One zero eigenvalue** ($\lambda_1 = 0$, $\lambda_2 \ne 0$): $z_1$ stays constant and $z_2 = z_{20}e^{\lambda_2t}$. Trajectories are straight lines that **converge onto** the line of equilibria if $\lambda_2 < 0$, or **leave it** if $\lambda_2 > 0$.
2. **Both zero** ($\dot{z}_1 = z_2$, $\dot{z}_2 = 0$): $z_1 = z_{10} + z_{20}t$, $z_2 = z_{20}$. Every trajectory off the equilibrium line **moves parallel to it**, drifting away linearly.

## The summary
<!-- bite: a3e00277-6535-44bb-a289-1ac5c3abd666 -->

Six types of isolated equilibrium:

1. Stable node.
2. Unstable node.
3. Saddle.
4. Stable focus.
5. Unstable focus.
6. Centre.

The type depends on the eigenvalues: **any eigenvalue with a positive real part means unstable; all real parts negative means stable.**

Remember this one: **for a linear system these results hold globally**, across the whole plane. **For a nonlinear system they only hold locally**, near the equilibrium, and lesson 86 shows exactly when even that fails.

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

## Check your understanding
<!-- bite: 19c03f6c-ba4b-4746-b5f4-dd3623226b49 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1c8a4e59" -->
   $A = \begin{bmatrix}1 & 2 \\ 3 & 0\end{bmatrix}$ has eigenvalues 3 and −2. What is the equilibrium?

   - [ ] Stable node
   - [ ] Unstable node
   - [x] Saddle point
   - [ ] Centre

   <details><summary>Answer</summary>

   One positive and one negative real eigenvalue: a saddle. (Quick check: $\det A = -6 < 0$ always means a saddle.)

   </details>

2. <!-- q: mcq id="7e2f0b36" -->
   $A = \begin{bmatrix}-1 & 2 \\ -2 & -1\end{bmatrix}$. What is the equilibrium?

   - [x] Stable focus
   - [ ] Unstable focus
   - [ ] Centre
   - [ ] Stable node

   <details><summary>Answer</summary>

   Eigenvalues $-1 \pm 2j$: complex with negative real part, so a stable focus.

   </details>

3. <!-- q: mcq id="d40b9c72" -->
   $A = \begin{bmatrix}-1 & 0 \\ 0 & -3\end{bmatrix}$. Near the origin, trajectories are tangent to which axis?

   - [x] The $x_1$ axis, the slow eigenvector (eigenvalue −1)
   - [ ] The $x_2$ axis, the fast eigenvector (eigenvalue −3)
   - [ ] Neither; they spiral
   - [ ] The line $x_1 = x_2$

   <details><summary>Answer</summary>

   The $x_2$ part dies three times faster, so near the origin only the $x_1$ part is left: trajectories become tangent to the slow eigenvector, the $x_1$ axis.

   </details>

4. <!-- q: gap id="a3e57c18" answers="centre|center;0" -->
   $A = \begin{bmatrix}0 & 1 \\ -4 & 0\end{bmatrix}$ has eigenvalues $\pm 2j$, so the origin is a ___, and the real part of the eigenvalues is ___.

   <details><summary>Answer</summary>

   A centre; real part 0. Trajectories are closed ellipses.

   </details>

5. <!-- q: open id="6f9d2e04" -->
   $A = \begin{bmatrix}0 & 0 \\ 0 & -2\end{bmatrix}$. Describe its equilibria and its trajectories.

   <details><summary>Answer</summary>

   Eigenvalues 0 and −2. The whole $x_1$ axis is a line of equilibria (the null space of $A$). Every trajectory keeps its $x_1$ value and moves straight down or up onto that axis, since $x_2 = x_{20}e^{-2t}$ decays.

   </details>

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
<!-- bite: 5069af22-4ebe-415f-bf1c-5cdfd7cd6db1 -->

You can classify any linear equilibrium and sketch its portrait. **Next:** [[control-theory/86-phase-plane-3|86 — Phase Plane 3: Linearising Around an Equilibrium]], which uses this catalogue to classify the equilibria of nonlinear systems, and finds where it breaks.

## Related
<!-- bite: b6ee4c71-f860-44e5-8c46-13b5260df02b -->
- Previous: [[control-theory/84-phase-plane-1|84 — Phase Plane 1: Trajectories, Vector Fields and Isoclines]] — this lesson names the shapes its arrows were drawing.


- [[control-theory/56-state-space-2|56 — State Space 2: Solution, Eigenvalues and Conversions]]: eigenvalues as poles.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 405cc412-04fb-4976-9d64-df04a9bf4a02 -->

**Level:** Advanced. **Covers:** the real Jordan form, nodes, saddles, foci and centres, repeated and zero eigenvalues, and the six types of equilibrium.

It carries three formula-first worked examples (a stable node, a saddle and a stable focus tracked point by point), each pictured, plus a runnable check and a pictured sketch question.

**Where it sits:** lesson 85 of 105, part 2 of 3 on phase plane.

**Source:** the author's nonlinear-control lecture notes, F. Abdollahi, *Nonlinear Control*, lecture 2, slides 12 to 25. Portraits computed in `scripts/diagrams/control_theory.py`.
