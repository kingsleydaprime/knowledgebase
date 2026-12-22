---
id: eefc71af-dc4d-4745-8c29-0d809648671f
kind: exam
minutes: 120
choose: 4
---

# SSG 531 Mock Exam 3

This is a third full paper for SSG 531, with new questions on every topic in the course. Sit it closed book, on paper, in one go.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all working for calculations: method marks are in the steps, not only the final figure. Draw neat diagrams where a question asks for one. The app counts your best four questions. Worked answers open after you submit; mark long answers against them honestly.

## Question 1

### (a) Repeated eigenvalues
<!-- q: open id="b17e0c95" marks="5" -->

For $\dot{x} = \begin{bmatrix}-3 & 1 \\ 0 & -3\end{bmatrix}x$, find the eigenvalues and all the eigenvectors, classify the origin, and say how the portrait would change if the entry 1 were 0. (5 marks)

<details><summary>Solution</summary>

$(\lambda + 3)^2 = 0$, so $\lambda = \mathbf{-3}$, twice (1 mark). $(A + 3I)v = 0$ gives $v_2 = 0$, so the only eigenvector direction is $(1, 0)$ (1 mark).

One eigenvector and $\lambda < 0$: a **stable degenerate node** (1 mark). Every trajectory comes into the origin tangent to the $x_1$-axis (1 mark).

With 0 in place of 1, every vector is an eigenvector. All trajectories are straight lines into the origin: a **stable star node** (1 mark).

**Revise:** [[control-theory/89-phase-plane-3|89 — Phase Plane 3: The Equilibria of Linear Systems]].

</details>

### (b) A zero eigenvalue
<!-- q: open id="60fd9b2a" marks="6" -->

For $\dot{x} = \begin{bmatrix}-1 & 2 \\ 2 & -4\end{bmatrix}x$, find the eigenvalues and eigenvectors, describe all the equilibria, and find where a trajectory from $(5, 0)$ ends up. (6 marks)

<details><summary>Solution</summary>

Trace $-5$, determinant $4 - 4 = 0$, so $\lambda = \mathbf{0}$ and $\mathbf{-5}$ (1 mark).

- $\lambda = 0$: $-v_1 + 2v_2 = 0$, so $v = (2, 1)$.
- $\lambda = -5$: $4v_1 + 2v_2 = 0$, so $v = (1, -2)$.

(2 marks.) $A$ is singular, so **every point on the line $x_2 = \tfrac12x_1$ is an equilibrium** (1 mark).

Split the start: $(5, 0) = 2(2, 1) + 1(1, -2)$. The first part stays and the second dies as $e^{-5t}$ (1 mark). So it ends at $2(2, 1) = \mathbf{(4, 2)}$ (1 mark).

**Revise:** [[control-theory/89-phase-plane-3|89 — Phase Plane 3: The Equilibria of Linear Systems]].

</details>

### (c) Sketch it
<!-- q: sketch id="d5284ec7" marks="4" -->

Sketch the phase portrait of $\dot{x} = \begin{bmatrix}-1 & 2 \\ 2 & -4\end{bmatrix}x$, including the trajectory from $(5, 0)$. (4 marks)

<details><summary>Solution</summary>

The line of equilibria (1 mark), parallel straight trajectories (2 marks), and the end point $(4, 2)$ (1 mark).

![A line of equilibria through the origin with slope one half. Straight parallel trajectories run onto it from both sides, and the one from (5, 0) ends at (4, 2)](../../control-theory/images/ct-531-m3-line.svg)

**What to check in your drawing:**

- The line $x_2 = \tfrac12x_1$ is marked as equilibria.
- Every trajectory is a straight line of slope $-2$.
- The arrows point towards the line from both sides, and stop on it.
- The trajectory from $(5, 0)$ stops at $(4, 2)$.

**Revise:** [[control-theory/89-phase-plane-3|89 — Phase Plane 3: The Equilibria of Linear Systems]], [[control-theory/90-phase-plane-4|90 — Phase Plane 4: Linear Equilibria, Worked]].

</details>

## Question 2

A circuit has $\dot{x}_1 = x_2 - (x_1^3 - 5x_1)$ and $\dot{x}_2 = -x_1 - x_2$, where $x_1$ is a voltage and $x_2$ a current.

### (a) Equilibria
<!-- q: open id="4e9c13f8" marks="3" -->

Find all the equilibrium points. (3 marks)

<details><summary>Solution</summary>

$\dot{x}_2 = 0$ gives $x_2 = -x_1$ (1 mark). Put this in the first equation: $-x_1 - x_1^3 + 5x_1 = 0$, so $x_1(4 - x_1^2) = 0$ (1 mark). The equilibria are $\mathbf{(0, 0)}$, $\mathbf{(2, -2)}$ and $\mathbf{(-2, 2)}$ (1 mark).

**Revise:** [[control-theory/91-phase-plane-5|91 — Phase Plane 5: Linearising Around an Equilibrium]].

</details>

### (b) Classify them
<!-- q: open id="a7d6052b" marks="6" -->

Find the Jacobian and classify each equilibrium. (6 marks)

<details><summary>Solution</summary>

$$J = \begin{bmatrix}5 - 3x_1^2 & 1 \\ -1 & -1\end{bmatrix} \quad \text{(2 marks)}$$

**At $(0,0)$:** $\begin{bmatrix}5 & 1 \\ -1 & -1\end{bmatrix}$, trace 4, determinant $-4$. $\lambda = 2 \pm \sqrt8 = \mathbf{4.83}$ and $\mathbf{-0.83}$: a **saddle** (2 marks).

**At $(2,-2)$ and $(-2,2)$:** $\begin{bmatrix}-7 & 1 \\ -1 & -1\end{bmatrix}$, trace $-8$, determinant 8. $\lambda = -4 \pm \sqrt8 = \mathbf{-1.17}$ and $\mathbf{-6.83}$: **stable nodes** (2 marks).

**Revise:** [[control-theory/91-phase-plane-5|91 — Phase Plane 5: Linearising Around an Equilibrium]].

</details>

### (c) A bistable circuit
<!-- q: open id="38b0fe61" marks="3" -->

Explain why this circuit can store one bit, and what the separatrix does. (3 marks)

<details><summary>Solution</summary>

It has two stable equilibria, $(2, -2)$ and $(-2, 2)$, so it can rest at either one: it is **bistable**. One stands for 0 and the other for 1 (1 mark). The **separatrix** is made of the trajectories that run into the saddle. It divides the plane into the starts that end at one node and the starts that end at the other (1 mark). A brief pulse that pushes the state across it changes the stored bit (1 mark).

![The cubic and the dashed line cross at three equilibria: stable nodes at (2, -2) and (-2, 2) with a saddle between them. Trajectories end at one node or the other](../../control-theory/images/ct-531-m3-bistable.svg)

**Revise:** [[control-theory/91-phase-plane-5|91 — Phase Plane 5: Linearising Around an Equilibrium]].

</details>

### (d) When linearisation is silent
<!-- q: open id="f1c4792d" marks="3" -->

For $\dot{x}_1 = -2x_2 + x_1(x_1^2 + x_2^2)$, $\dot{x}_2 = 2x_1 + x_2(x_1^2 + x_2^2)$, show that linearising at the origin decides nothing, then find the true stability from $r\dot{r} = x_1\dot{x}_1 + x_2\dot{x}_2$. (3 marks)

<details><summary>Solution</summary>

The Jacobian at the origin is $\begin{bmatrix}0 & -2 \\ 2 & 0\end{bmatrix}$, with eigenvalues $\mathbf{\pm2j}$. They are on the imaginary axis, so there is no conclusion (1 mark).

The $x_1x_2$ terms cancel, leaving $r\dot{r} = r^4$, so $\dot{r} = r^3$ (1 mark). That is positive for every $r > 0$, so the origin is **unstable** (1 mark).

**Revise:** [[control-theory/91-phase-plane-5|91 — Phase Plane 5: Linearising Around an Equilibrium]], [[control-theory/92-phase-plane-6|92 — Phase Plane 6: Linearising, Worked]].

</details>

## Question 3

### (a) Two limit cycles
<!-- q: open id="85ea3bd0" marks="6" -->

A system has $\dot{r} = r(r^2 - 4)(9 - r^2)$ and $\dot\theta = 4$. Find its limit cycles, the type of each, and their period. State the stability of the origin. (6 marks)

<details><summary>Solution</summary>

$\dot{r} = 0$ for $r > 0$ at $\mathbf{r = 2}$ and $\mathbf{r = 3}$ (1 mark). Check the sign in each gap (2 marks):

- $r = 1$: $1(-3)(8) = -24$, inwards.
- $r = 2.5$: $2.5(2.25)(2.75) = +15.5$, outwards.
- $r = 4$: $4(12)(-7) = -336$, inwards.

At $r = 2$ trajectories leave on both sides: **unstable**. At $r = 3$ they arrive from both sides: **stable** (1 mark). The period of both is $2\pi/4 = \mathbf{1.57}$ time units (1 mark). Inside $r = 2$ everything shrinks to the origin, so the origin is **asymptotically stable** (1 mark).

**Revise:** [[control-theory/94-limit-cycles-2|94 — Limit Cycles 2: Limit Cycles, Worked]].

</details>

### (b) Sketch the portrait
<!-- q: sketch id="1b67cf49" marks="4" -->

Sketch the phase portrait of $\dot{r} = r(r^2 - 4)(9 - r^2)$, $\dot\theta = 4$, with one trajectory in each region. (4 marks)

<details><summary>Solution</summary>

Two circles of the right radius and type (2 marks), and a correct trajectory in each region (2 marks).

![A dashed unstable cycle of radius 2 inside a solid stable cycle of radius 3. One trajectory falls from just inside radius 2 to the origin, one goes from just outside it to radius 3, and one comes in from outside to radius 3](../../control-theory/images/ct-531-m3-cycles.svg)

**What to check in your drawing:**

- Circles of radius 2 (unstable, dashed) and 3 (stable).
- Inside 2, the trajectory winds in to the origin.
- Between 2 and 3, it winds out to radius 3.
- Outside 3, it winds in to radius 3.
- All of them turn anticlockwise, because $\dot\theta > 0$.

**Revise:** [[control-theory/94-limit-cycles-2|94 — Limit Cycles 2: Limit Cycles, Worked]].

</details>

### (c) The index theorem
<!-- q: open id="ce20a5f7" marks="5" -->

State what the index theorem says about the equilibria inside a closed orbit. Use it to decide whether a closed orbit can surround (i) one saddle only, and (ii) two nodes, one focus and two saddles. (5 marks)

<details><summary>Solution</summary>

A node or a focus has index $+1$, and a saddle has index $-1$ (1 mark). If a closed orbit surrounds $N$ nodes and foci and $S$ saddles, all hyperbolic, then $N - S = 1$. So there is always at least one equilibrium inside (2 marks).

(i) $N - S = 0 - 1 = -1 \ne 1$: **impossible** (1 mark).

(ii) $N - S = 3 - 2 = 1$: **allowed** (1 mark). The theorem doesn't say such an orbit exists, only that it isn't ruled out.

**Revise:** [[control-theory/95-limit-cycles-3|95 — Limit Cycles 3: Proving They Exist or Don't]], [[control-theory/96-limit-cycles-4|96 — Limit Cycles 4: Existence Tests, Worked]].

</details>

## Question 4

### (a) Small and large mu
<!-- q: sketch id="974d8e1b" marks="6" -->

The Van der Pol oscillator is $\ddot{x} + \mu(x^2 - 1)\dot{x} + x = 0$. Sketch $x$ against time in the steady state for a small $\mu$ (0.1) and a large $\mu$ (10), and compare the two amplitudes, shapes and periods. (6 marks)

<details><summary>Solution</summary>

- **Amplitude (1 mark):** about 2 for both.
- **Shape (2 marks):** nearly a sine for small $\mu$; slow drifts and fast jumps for large $\mu$, a relaxation oscillation.
- **Period (1 mark):** close to $2\pi = 6.28$ for small $\mu$, and much longer for large $\mu$.

**The sketch (2 marks).**

![Two waveforms of amplitude 2. For mu = 0.1 it is nearly a sine of period about 6.3. For mu = 10 it drifts slowly from 2 to 1, drops to -2, and has a period about three times as long](../../control-theory/images/ct-531-m3-waveforms.svg)

**What to check in your drawing:**

- Both swing between about $+2$ and $-2$.
- The small-$\mu$ curve is smooth and even.
- The large-$\mu$ curve drifts from $2$ to $1$, drops to $-2$, drifts to $-1$, and jumps back to $2$.
- The large-$\mu$ period is clearly longer.

**Revise:** [[control-theory/98-lienards-equation-2|98 — Liénard's Equation 2: Relaxation Oscillations, Worked]].

</details>

### (b) The cycle for mu = 6
<!-- q: open id="2df15a90" marks="5" -->

For $\mu = 6$, use the Liénard transformation to write $\ddot{x} + 6(x^2 - 1)\dot{x} + x = 0$ as two first-order equations. Find the folds of $y = F(x)$ and where the jumps land. (5 marks)

<details><summary>Solution</summary>

$F(x) = \int_0^x 6(s^2 - 1)\,ds = 2x^3 - 6x$ (1 mark). With $y = \dot{x} + F(x)$: $\dot{x} = \mathbf{y - 2x^3 + 6x}$ and $\dot{y} = \mathbf{-x}$ (1 mark).

**Folds (1 mark).** $F'(x) = 6x^2 - 6 = 0$ gives $x = \pm1$: $(1, -4)$ and $(-1, 4)$.

**Landings (2 marks).** $2x^3 - 6x = -4$ is $2(x - 1)^2(x + 2) = 0$, so the jump from $(1, -4)$ lands at $\mathbf{(-2, -4)}$. By symmetry the other lands at $\mathbf{(2, 4)}$.

**Revise:** [[control-theory/97-lienards-equation-1|97 — Liénard's Equation 1: The Transformation and When a Cycle Exists]], [[control-theory/98-lienards-equation-2|98 — Liénard's Equation 2: Relaxation Oscillations, Worked]].

</details>

### (c) No cycle here
<!-- q: open id="b40e76cd" marks="4" -->

The sign in the damping is changed, giving $\ddot{x} + (x^2 + 1)\dot{x} + x = 0$. Show which of Liénard's conditions fails, and prove that there is no limit cycle. (4 marks)

<details><summary>Solution</summary>

$F(x) = \tfrac13x^3 + x$ is **positive** just right of the origin, and never crosses zero for $x > 0$. The theorem needs it negative there, with one crossing, so it doesn't apply (2 marks).

That alone proves nothing, so use Bendixson. With $\dot{x}_1 = x_2$ and $\dot{x}_2 = -x_1 - (x_1^2 + 1)x_2$, the divergence is $-(x_1^2 + 1) \le -1$. It is negative over the whole plane, which has no holes, so there is **no closed orbit** (2 marks).

**Revise:** [[control-theory/97-lienards-equation-1|97 — Liénard's Equation 1: The Transformation and When a Cycle Exists]], [[control-theory/95-limit-cycles-3|95 — Limit Cycles 3: Proving They Exist or Don't]].

</details>

## Question 5

### (a) How far the indirect method reaches
<!-- q: open id="09c3f6be" marks="7" -->

For $\dot{x}_1 = -2x_1 + x_2^2$, $\dot{x}_2 = -4x_2$, use the linear part $A$ to solve $A^TP + PA = -I$. Find $\dot{V}$ for $V = x^TPx$, and the radius inside which $\|h(x)\|/\|x\| < 1/(2\|P\|)$ guarantees $\dot{V} < 0$. Then find the sign of $\dot{V}$ at $(3, 3)$ and at $(5, 5)$, and explain what they say about the guarantee. (7 marks)

<details><summary>Solution</summary>

$A = \mathrm{diag}(-2, -4)$ and $h = (x_2^2,\ 0)$. The equation gives $-4p_1 = -1$ and $-8p_3 = -1$, so $P = \mathrm{diag}(\tfrac14, \tfrac18)$ (2 marks).

$\dot{V} = -\|x\|^2 + 2x^TPh = \mathbf{-(x_1^2 + x_2^2) + \tfrac12x_1x_2^2}$ (1 mark).

**The guarantee (2 marks).** $\|P\| = \tfrac14$, so the bound is $1/(2 \times 0.25) = 2$. Here $\|h\|/\|x\| = x_2^2/\|x\| \le \|x\|$, so $\dot{V} < 0$ is guaranteed for $\|x\| < \mathbf{2}$.

**The two points (2 marks).** At $(3,3)$: $-18 + 13.5 = \mathbf{-4.5}$, still falling, although it is outside radius 2. At $(5,5)$: $-50 + 62.5 = \mathbf{+12.5}$, rising. So the guarantee is cautious: the true region is bigger than the disc, but it doesn't go on for ever.

**Revise:** [[control-theory/105-lyapunov-stability-7|105 — Lyapunov Stability 7: The Lyapunov Equation and the Indirect Method]], [[control-theory/106-lyapunov-stability-8|106 — Lyapunov Stability 8: The Lyapunov Equation, Worked]].

</details>

### (b) A split that decides nothing
<!-- q: open id="7f52b8d3" marks="4" -->

For $A = \begin{bmatrix}-1 & 4 \\ 0 & -1\end{bmatrix}$, find the symmetric part $S$ and the skew-symmetric part $K$. Say what the split proves about $\dot{x} = Ax$, and what the true stability is. (4 marks)

<details><summary>Solution</summary>

$$S = \begin{bmatrix}-1 & 2 \\ 2 & -1\end{bmatrix}, \qquad K = \begin{bmatrix}0 & 2 \\ -2 & 0\end{bmatrix} \quad \text{(2 marks)}$$

$\det S = 1 - 4 = -3 < 0$ (eigenvalues $1$ and $-3$), so $S$ isn't negative definite and the split **proves nothing**. For example, at $(1, 1)$, $x^TSx = +2$, so the distance grows there (1 mark).

$A$ is triangular with eigenvalues $-1$ and $-1$, so the system is **asymptotically stable** (1 mark). Solving the Lyapunov equation would prove it.

**Revise:** [[control-theory/107-gradient-system-decomposition|107 — Gradient System Decomposition]].

</details>

### (c) Find the potential
<!-- q: open id="c69a04e2" marks="4" -->

Show that $\dot{x}_1 = -4x_1^3 + 2x_2$, $\dot{x}_2 = 2x_1 - 6x_2$ is a pure gradient system, and find its potential. (4 marks)

<details><summary>Solution</summary>

$\partial f_1/\partial x_2 = 2$ and $\partial f_2/\partial x_1 = 2$. They are equal, so it is a **pure gradient system** (1 mark).

Integrate $-f_1 = 4x_1^3 - 2x_2$ with respect to $x_1$: $P = x_1^4 - 2x_1x_2 + c(x_2)$ (1 mark). Then $\partial P/\partial x_2 = -2x_1 + c'(x_2)$ must equal $-f_2 = -2x_1 + 6x_2$, so $c = 3x_2^2$ (1 mark).

$$P = \mathbf{x_1^4 - 2x_1x_2 + 3x_2^2} \quad \text{(1 mark)}$$

**Revise:** [[control-theory/107-gradient-system-decomposition|107 — Gradient System Decomposition]].

</details>

## Question 6

Parts (a) to (c) use the stable plant $G(s) = \dfrac{12}{(s+1)(s+2)(s+3)}$ in a negative feedback loop with an unknown static nonlinearity in the sector $[0, b]$.

### (a) The circle criterion
<!-- q: open id="e8d1570f" marks="3" -->

Find $G(2j)$, and say what the circle criterion concludes for $b = 4$. (3 marks)

<details><summary>Solution</summary>

The denominator is $(6 - 6\omega^2) + j\omega(11 - \omega^2)$, which is $-18 + 14j$ at $\omega = 2$ (1 mark). So

$$G(2j) = \frac{12(-18 - 14j)}{520} = \mathbf{-0.415 - 0.323j} \quad \text{(1 mark)}$$

For $b = 4$ the locus must stay right of $-1/4$. $-0.415$ is left of it, so the criterion gives **no guarantee** (1 mark).

**Revise:** [[control-theory/108-absolute-stability-1|108 — Absolute Stability 1: The Circle Criterion]].

</details>

### (b) Popov on the same loop
<!-- q: open id="30a7ec5d" marks="5" -->

Show that the Popov criterion with $q = 0.5$ certifies the loop for $b = 4$. You may use $\mathrm{Re}\,G = 72(1 - u)/D$ and $\mathrm{Im}\,G = -12\omega(11 - u)/D$, where $u = \omega^2$ and $D = (1+u)(4+u)(9+u) = u^3 + 14u^2 + 49u + 36$. (5 marks)

<details><summary>Solution</summary>

The condition is $\mathrm{Re}\,G - \omega q\,\mathrm{Im}\,G + \tfrac14 > 0$ (1 mark). With $q = 0.5$, multiply by $D > 0$:

$$72(1 - u) + 6u(11 - u) + \tfrac14D > 0 \quad \text{(1 mark)}$$

Collect the terms: $\tfrac14u^3 - \tfrac52u^2 + \tfrac{25}{4}u + 81$ (1 mark), which is

$$\tfrac14u(u - 5)^2 + 81 \quad \text{(1 mark)}$$

Since $u \ge 0$, this is at least 81, so the condition holds at every frequency. The loop is **absolutely stable for $b = 4$** (1 mark).

**Revise:** [[control-theory/109-absolute-stability-2|109 — Absolute Stability 2: The Popov Criterion]].

</details>

### (c) A sector too wide
<!-- q: open id="a25b9fc4" marks="3" -->

Show that no multiplier $q$ works for $b = 6$. (3 marks)

<details><summary>Solution</summary>

At $\omega = \sqrt{11}$ the denominator is $6 - 66 = -60$, purely real, so $G = 12/(-60) = \mathbf{-0.2}$ (1 mark). $\mathrm{Im}\,G = 0$ there, so the $q$ term disappears (1 mark). The Popov value is $-0.2 + \tfrac16 = \mathbf{-0.033} < 0$ whatever $q$ is, so the criterion **can't certify** this sector (1 mark).

**Revise:** [[control-theory/109-absolute-stability-2|109 — Absolute Stability 2: The Popov Criterion]].

</details>

### (d) Which oscillation is stable?
<!-- q: open id="5c0f84b6" marks="4" -->

In a different loop, the balance gain $B(A) = N(A)|L(j\omega_c)|$ is 0.6 at $A = 1$, 1.0 at $A = 1.5$, 1.4 at $A = 2.5$, 1.0 at $A = 4$ and 0.7 at $A = 6$. Say which amplitudes can oscillate and which of them is stable. Then say what happens to swings that start at $A = 1.2$, $2.5$ and $5$. (4 marks)

<details><summary>Solution</summary>

Oscillation needs $B = 1$: at $\mathbf{A = 1.5}$ and $\mathbf{A = 4}$ (1 mark). A swing grows where $B > 1$ and shrinks where $B < 1$.

- At $A = 1.5$, $B$ crosses 1 upwards. Smaller swings shrink and larger ones grow, both away from it: **unstable**.
- At $A = 4$, $B$ crosses 1 downwards. Smaller swings grow and larger ones shrink, both towards it: **stable**.

(1 mark for both.) From $1.2$ the swing dies away. From $2.5$ it grows to 4, and from $5$ it shrinks to 4 (2 marks).

![Balance gain against amplitude, rising through 1 at A = 1.5 (unstable) and falling through 1 at A = 4 (stable). Arrows show swings below 1.5 shrinking, and swings between 1.5 and 4 or above 4 moving to 4](../../control-theory/images/ct-531-m3-balance.svg)

**Revise:** [[control-theory/110-envelope-methods|110 — Envelope Methods]].

</details>

## About this mock exam

No SSG 531 past paper is held in this vault, so every question here is ours. The format (2 hours, any four of six, 15 marks each) follows other 500 Level Systems Engineering papers, such as SSG 518 and SSG 535, and isn't confirmed for SSG 531. Every topic in the course outline is tested at least once. Every number is asserted in `scripts/diagrams/control_testing.py` (`checks_531_mock3`), which also draws the five answer pictures.
