---
id: e7d783a9-c2d6-47e5-ae53-447b526f0171
kind: exam
minutes: 120
choose: 4
---

# SSG 531 Mock Exam 1

This mock covers the whole SSG 531 course: phase planes, linearisation, limit cycles, Liénard's equation, relaxation oscillations, gradient system decomposition, the circle and Popov criteria, and envelope methods. Sit it closed book, on paper, in one go.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all working for calculations: method marks are in the steps, not only the final figure. Draw neat diagrams where a question asks for one. The app counts your best four questions. Worked answers open after you submit; mark long answers against them honestly.

## Question 1

A damped oscillator has $\dot{x}_1 = x_2$ and $\dot{x}_2 = -10x_1 - 2x_2$.

### (a) Isoclines
<!-- q: open id="1f6c02d9" marks="5" -->

Derive the equation of the isocline on which trajectories have slope $m$. Give the isoclines for $m = 0$, $m = 3$ and $m = -12$, and say where trajectories cross vertically. (5 marks)

<details><summary>Solution</summary>

The slope of a trajectory is

$$m = \frac{dx_2}{dx_1} = \frac{\dot{x}_2}{\dot{x}_1} = \frac{-10x_1 - 2x_2}{x_2} \quad \text{(1 mark)}$$

Make $x_2$ the subject: $mx_2 = -10x_1 - 2x_2$, so

$$x_2 = -\frac{10}{m + 2}\,x_1 \quad \text{(1 mark)}$$

- $m = 0$: $x_2 = \mathbf{-5x_1}$
- $m = 3$: $x_2 = \mathbf{-2x_1}$
- $m = -12$: $x_2 = \mathbf{x_1}$

(2 marks for all three, 1 for two.) Trajectories cross vertically where $\dot{x}_1 = 0$, which is the $x_1$-axis, $x_2 = 0$ (1 mark).

**Revise:** [[control-theory/87-phase-plane-1|87 — Phase Plane 1: Trajectories, Vector Fields and Isoclines]].

</details>

### (b) Classify the origin
<!-- q: open id="7a90be34" marks="4" -->

Find the eigenvalues of the system and classify the equilibrium at the origin. (4 marks)

<details><summary>Solution</summary>

$A = \begin{bmatrix}0 & 1 \\ -10 & -2\end{bmatrix}$ (1 mark). The characteristic equation is $\lambda^2 + 2\lambda + 10 = 0$ (1 mark), so

$$\lambda = -1 \pm \sqrt{1 - 10} = \mathbf{-1 \pm 3j} \quad \text{(1 mark)}$$

Complex with a negative real part: a **stable focus** (1 mark).

**Revise:** [[control-theory/89-phase-plane-3|89 — Phase Plane 3: The Equilibria of Linear Systems]].

</details>

### (c) Sketch the trajectory
<!-- q: sketch id="c25d7f18" marks="6" -->

Sketch the trajectory that starts at $(1, 0)$. Show the direction of motion and the isoclines $m = 0$ and $m = 3$. For this start, $x_1(t) = e^{-t}(\cos 3t + \tfrac13\sin 3t)$ and $x_2(t) = -\tfrac{10}{3}e^{-t}\sin 3t$. Use them to mark the first two crossings of the $x_1$-axis after the start. (6 marks)

<details><summary>Solution</summary>

**Direction (1 mark).** At $(1, 0)$, $\dot{x} = (0, -10)$: straight down, so the motion is clockwise.

**Crossings (2 marks).** $x_2 = 0$ when $\sin 3t = 0$, at $t = \pi/3$ and $2\pi/3$. There $x_1 = -e^{-\pi/3} = \mathbf{-0.351}$ and $x_1 = e^{-2\pi/3} = \mathbf{0.123}$. Each half turn shrinks the swing to 0.351 of what it was.

**The drawing (3 marks).**

![The trajectory from (1, 0) spiralling clockwise into the origin, crossing the x2-axis at -1.68 and the x1-axis at -0.35 and then 0.12, flat where it meets the m = 0 isocline](../../control-theory/images/ct-531-m1-focus.svg)

**What to check in your drawing:**

- It leaves $(1, 0)$ vertically downwards.
- The arrows run clockwise.
- It is flat where it crosses the line $x_2 = -5x_1$, and has slope 3 on $x_2 = -2x_1$.
- It crosses the $x_1$-axis vertically, at about $-0.35$ and then $0.12$.
- It spirals into the origin and never crosses itself.

**Revise:** [[control-theory/88-phase-plane-2|88 — Phase Plane 2: Vector Fields and Isoclines, Worked]].

</details>

## Question 2

A damped pendulum has $\dot{x}_1 = x_2$ and $\dot{x}_2 = -8\sin x_1 - 2x_2$, where $x_1$ is its angle from hanging straight down, in radians.

### (a) Equilibria
<!-- q: open id="e8b14a06" marks="3" -->

Find all the equilibrium points, and say which physical positions they are. (3 marks)

<details><summary>Solution</summary>

$\dot{x}_1 = 0$ gives $x_2 = 0$ (1 mark). Then $\sin x_1 = 0$, so $x_1 = k\pi$ for whole numbers $k$ (1 mark). Even $k$ is the pendulum hanging straight down, and odd $k$ is it balanced upright (1 mark).

**Revise:** [[control-theory/91-phase-plane-5|91 — Phase Plane 5: Linearising Around an Equilibrium]].

</details>

### (b) The Jacobian
<!-- q: open id="39d7c5fb" marks="4" -->

Find the Jacobian of the system, and evaluate it at $(0, 0)$ and at $(\pi, 0)$. (4 marks)

<details><summary>Solution</summary>

$$J = \begin{bmatrix}0 & 1 \\ -8\cos x_1 & -2\end{bmatrix} \quad \text{(2 marks)}$$

$$J(0,0) = \begin{bmatrix}0 & 1 \\ -8 & -2\end{bmatrix} \text{ (1 mark)}, \qquad J(\pi,0) = \begin{bmatrix}0 & 1 \\ 8 & -2\end{bmatrix} \text{ (1 mark)}$$

The sign changes because $\cos\pi = -1$.

**Revise:** [[control-theory/91-phase-plane-5|91 — Phase Plane 5: Linearising Around an Equilibrium]].

</details>

### (c) Classify both
<!-- q: open id="b1063ea7" marks="5" -->

Classify the equilibria at $(0, 0)$ and $(\pi, 0)$, and state what Lyapunov's first method concludes about each one in the nonlinear system. (5 marks)

<details><summary>Solution</summary>

**At $(0,0)$:** $\lambda^2 + 2\lambda + 8 = 0$, so $\lambda = -1 \pm j\sqrt7 = \mathbf{-1 \pm 2.65j}$ (1 mark). A **stable focus** (1 mark).

**At $(\pi,0)$:** $\lambda^2 + 2\lambda - 8 = 0$, so $(\lambda - 2)(\lambda + 4) = 0$ and $\lambda = \mathbf{2}$ and $\mathbf{-4}$ (1 mark). A **saddle** (1 mark).

**First method (1 mark):** neither has an eigenvalue on the imaginary axis, so both verdicts carry over. Hanging down is locally asymptotically stable, and upright is unstable.

**Revise:** [[control-theory/92-phase-plane-6|92 — Phase Plane 6: Linearising, Worked]].

</details>

### (d) Without damping
<!-- q: open id="5c8e2f91" marks="3" -->

The damping term $-2x_2$ is removed. Find the eigenvalues at $(0, 0)$, and explain what the first method can and can't say now. (3 marks)

<details><summary>Solution</summary>

$\lambda^2 + 8 = 0$, so $\lambda = \pm j\sqrt8 = \mathbf{\pm2.83j}$ (1 mark). The linear system has a centre, with eigenvalues on the imaginary axis, so the first method gives **no conclusion** (1 mark). The higher-order terms decide, so use an energy function, Lyapunov's direct method. Here energy is conserved, so the origin is stable but not asymptotically stable (1 mark).

**Revise:** [[control-theory/91-phase-plane-5|91 — Phase Plane 5: Linearising Around an Equilibrium]], [[control-theory/105-lyapunov-stability-7|105 — Lyapunov Stability 7: The Lyapunov Equation and the Indirect Method]].

</details>

## Question 3

### (a) A system in polar form
<!-- q: open id="f4a7093c" marks="6" -->

For the system

$$\dot{x}_1 = x_1(16 - x_1^2 - x_2^2) - 2x_2, \qquad \dot{x}_2 = 2x_1 + x_2(16 - x_1^2 - x_2^2)$$

show that $\dot{r} = r(16 - r^2)$, given that $\dot\theta = 2$. Find the limit cycle, its type and its period. (6 marks)

<details><summary>Solution</summary>

From $r^2 = x_1^2 + x_2^2$, $r\dot{r} = x_1\dot{x}_1 + x_2\dot{x}_2$ (1 mark). The terms $-2x_1x_2$ and $+2x_1x_2$ cancel, leaving $r\dot{r} = r^2(16 - r^2)$, so $\dot{r} = r(16 - r^2)$ (2 marks).

$\dot{r} = 0$ away from the origin gives $\mathbf{r = 4}$ (1 mark).

**Type (1 mark):** at $r = 3$, $\dot{r} = 3(7) = +21$; at $r = 5$, $\dot{r} = 5(-9) = -45$. Both sides move towards $r = 4$, so it is a **stable** limit cycle.

**Period (1 mark):** $T = 2\pi/\dot\theta = 2\pi/2 = \mathbf{3.14}$ time units.

**Revise:** [[control-theory/94-limit-cycles-2|94 — Limit Cycles 2: Limit Cycles, Worked]].

</details>

### (b) Bendixson's criterion
<!-- q: open id="80c5d1be" marks="4" -->

State Bendixson's criterion, and use it to show that $\dot{x}_1 = x_2 - 3x_1$, $\dot{x}_2 = -x_1 - x_2^3$ has no limit cycle. (4 marks)

<details><summary>Solution</summary>

**Statement (2 marks).** In a simply connected region (one with no holes), if the divergence $\partial f_1/\partial x_1 + \partial f_2/\partial x_2$ doesn't change sign and isn't zero over any patch, the region contains no closed orbit.

**Applying it (2 marks).** The divergence is $-3 - 3x_2^2$, which is at most $-3$, so it is negative everywhere. The whole plane is simply connected, so there is **no limit cycle anywhere**.

**Revise:** [[control-theory/95-limit-cycles-3|95 — Limit Cycles 3: Proving They Exist or Don't]].

</details>

### (c) The three kinds of limit cycle
<!-- q: sketch id="2d6be947" marks="5" -->

With the aid of sketches, describe the three kinds of limit cycle. State one way a limit cycle differs from the closed orbits of a linear centre. (5 marks)

<details><summary>Solution</summary>

1. **Stable:** trajectories inside and outside both spiral onto it (1 mark).
2. **Unstable:** trajectories inside and outside both spiral away from it (1 mark).
3. **Semi-stable:** trajectories approach it from one side and leave it on the other (1 mark).

**Against a centre (1 mark):** a limit cycle is isolated, with no other closed orbit next to it, and its size comes from the system. A linear centre has a closed orbit through every point, and the starting state picks the size.

**Sketches (1 mark).**

![Three panels, each with a green circle for the cycle. Stable: both blue trajectories wind onto it. Unstable: both wind away from it. Semi-stable: the outside one winds onto it and the inside one winds away](../../control-theory/images/ct-531-m1-cycles.svg)

**What to check in your drawing:**

- Each panel has one closed curve, with a trajectory inside and one outside.
- Stable: both arrows lead to the curve.
- Unstable: both arrows lead away from it.
- Semi-stable: one leads to it, one leads away. Either side may be the attracting one.

**Revise:** [[control-theory/93-limit-cycles-1|93 — Limit Cycles 1: Stable, Unstable and Semi-Stable]].

</details>

## Question 4

An electronic oscillator obeys $\ddot{x} + 3(x^2 - 4)\dot{x} + x = 0$.

### (a) Reading off Liénard's functions
<!-- q: open id="96fa30c8" marks="3" -->

Write the equation in the form $\ddot{x} + f(x)\dot{x} + g(x) = 0$. State $f$ and $g$, and find $F(x) = \int_0^x f(s)\,ds$. (3 marks)

<details><summary>Solution</summary>

$f(x) = 3(x^2 - 4) = 3x^2 - 12$ (1 mark) and $g(x) = x$ (1 mark). Integrating, $F(x) = \mathbf{x^3 - 12x}$ (1 mark).

**Revise:** [[control-theory/97-lienards-equation-1|97 — Liénard's Equation 1: The Transformation and When a Cycle Exists]].

</details>

### (b) The Liénard transformation
<!-- q: open id="0be7d452" marks="3" -->

Use $y = \dot{x} + F(x)$ to turn the equation into two first-order equations. (3 marks)

<details><summary>Solution</summary>

From the definition, $\dot{x} = y - F(x) = \mathbf{y - x^3 + 12x}$ (1 mark).

Differentiate: $\dot{y} = \ddot{x} + F'(x)\dot{x} = \ddot{x} + f(x)\dot{x}$ (1 mark). By the equation this equals $-g(x)$, so $\dot{y} = \mathbf{-x}$ (1 mark).

**Revise:** [[control-theory/97-lienards-equation-1|97 — Liénard's Equation 1: The Transformation and When a Cycle Exists]].

</details>

### (c) Does a limit cycle exist?
<!-- q: open id="a7215e8d" marks="4" -->

Check the conditions of Liénard's theorem, and state your conclusion. (4 marks)

<details><summary>Solution</summary>

- $f(x) = 3x^2 - 12$ is even, and $g(x) = x$. (1 mark)
- $F(x) = x^3 - 12x$ is odd, and it is negative just right of the origin, for example $F(1) = -11$. (1 mark)
- For $x > 0$, $F(x) = x(x^2 - 12)$ crosses zero exactly once, at $x = \sqrt{12} = 3.46$, and then grows without bound, for example $F(5) = 65$. (1 mark)

All the conditions hold, so there is **one limit cycle, and it is stable**: every start except the origin is drawn to it (1 mark).

**Revise:** [[control-theory/98-lienards-equation-2|98 — Liénard's Equation 2: Relaxation Oscillations, Worked]].

</details>

### (d) The relaxation oscillation
<!-- q: sketch id="d3089b6f" marks="5" -->

The oscillation is of the relaxation type. Find the folds of the curve $y = x^3 - 12x$ and the points where the fast jumps land, and sketch the cycle on the $x$–$y$ plane, marking the slow and fast parts. (5 marks)

<details><summary>Solution</summary>

**Folds (1 mark).** $F'(x) = 3x^2 - 12 = 0$ gives $x = \pm2$, with $F(2) = -16$ and $F(-2) = 16$.

**Landing points (2 marks).** A jump happens at almost constant $y$. From $(2, -16)$, solve $x^3 - 12x = -16$, which is $(x - 2)^2(x + 4) = 0$. So it lands at $\mathbf{(-4, -16)}$. By symmetry the other jump goes from $(-2, 16)$ to $\mathbf{(4, 16)}$. The amplitude is therefore about 4.

**The drawing (2 marks).**

![The grey cubic with the cycle on it: slow down the right branch from (4, 16) to the fold at (2, -16), a fast jump left to (-4, -16), slow up the left branch to the fold at (-2, 16), and a fast jump right to (4, 16)](../../control-theory/images/ct-531-m1-relaxation.svg)

**What to check in your drawing:**

- The cubic has its low fold at $(2, -16)$ and its high fold at $(-2, 16)$.
- The slow parts lie on the two outer branches: down the right one (because $\dot{y} = -x < 0$) and up the left one.
- The fast jumps are horizontal, and leave from the folds.
- The cycle runs clockwise.

**Revise:** [[control-theory/98-lienards-equation-2|98 — Liénard's Equation 2: Relaxation Oscillations, Worked]].

</details>

## Question 5

### (a) Solve a Lyapunov equation
<!-- q: open id="64e19fa2" marks="6" -->

For $\dot{x} = Ax$ with $A = \begin{bmatrix}0 & 1 \\ -4 & -5\end{bmatrix}$, solve $A^TP + PA = -I$ for a symmetric $P$, and use it to decide the stability of the origin. (6 marks)

<details><summary>Solution</summary>

Let $P = \begin{bmatrix}p_1 & p_2 \\ p_2 & p_3\end{bmatrix}$. Multiplying out gives three equations (2 marks):

1. $-8p_2 = -1$
2. $p_1 - 5p_2 - 4p_3 = 0$
3. $2p_2 - 10p_3 = -1$

From (1), $p_2 = 0.125$. From (3), $p_3 = (0.25 + 1)/10 = 0.125$. From (2), $p_1 = 0.625 + 0.5 = 1.125$.

$$P = \begin{bmatrix}1.125 & 0.125 \\ 0.125 & 0.125\end{bmatrix} \quad \text{(2 marks)}$$

$p_1 > 0$ and $\det P = 0.140625 - 0.015625 = 0.125 > 0$, so $P$ is positive definite (1 mark). The origin is **globally asymptotically stable** (1 mark).

**Revise:** [[control-theory/106-lyapunov-stability-8|106 — Lyapunov Stability 8: The Lyapunov Equation, Worked]].

</details>

### (b) Gradient decomposition
<!-- q: open id="cb50273e" marks="6" -->

Split $\dot{x} = Ax$ with $A = \begin{bmatrix}-3 & 5 \\ -1 & -2\end{bmatrix}$ into a gradient part $-\nabla P$ and a turning part. Give the potential $P(x)$, and use the split to decide the stability of the origin. (6 marks)

<details><summary>Solution</summary>

**The split (2 marks).** $S = \tfrac12(A + A^T)$ and $K = \tfrac12(A - A^T)$:

$$S = \begin{bmatrix}-3 & 2 \\ 2 & -2\end{bmatrix}, \qquad K = \begin{bmatrix}0 & 3 \\ -3 & 0\end{bmatrix}$$

**The potential (1 mark).** $P = -\tfrac12x^TSx = \mathbf{\tfrac32x_1^2 - 2x_1x_2 + x_2^2}$, and then $-\nabla P = Sx$.

**Stability (3 marks).** Take $V = \tfrac12\|x\|^2$. Since $x^TKx = 0$, the turning part adds nothing, and $\dot{V} = x^TSx$ (1 mark). $S$ has $-3 < 0$ and $\det S = 6 - 4 = 2 > 0$, so it is negative definite (eigenvalues $-0.44$ and $-4.56$) (1 mark). So $\dot{V} < 0$ away from the origin, and the origin is **globally asymptotically stable** (1 mark).

**Revise:** [[control-theory/107-gradient-system-decomposition|107 — Gradient System Decomposition]].

</details>

### (c) Why a gradient system can't oscillate
<!-- q: open id="17f8a6d0" marks="3" -->

Explain why a pure gradient system $\dot{x} = -\nabla P(x)$ can never have a limit cycle. (3 marks)

<details><summary>Solution</summary>

Along any motion $\dot{P} = \nabla P \cdot \dot{x} = -\|\nabla P\|^2$, which is negative everywhere except at equilibria (1 mark). Going once round a closed orbit brings the state back to where it started, so $P$ must come back to the same value (1 mark). But $P$ has been falling all the way round, so it can't. No closed orbit exists (1 mark).

**Revise:** [[control-theory/107-gradient-system-decomposition|107 — Gradient System Decomposition]].

</details>

## Question 6

### (a) The circle criterion
<!-- q: open id="4ea3bc75" marks="8" -->

A stable plant $G(s) = \dfrac{12}{(s+2)^2}$ is in a negative feedback loop with an unknown static nonlinearity in the sector $[0, b]$. Show that $\mathrm{Re}\,G(j\omega) = \dfrac{12(4 - \omega^2)}{(4 + \omega^2)^2}$ and find its smallest value. Then say what the circle criterion concludes for $b = 2$ and for $b = 4$. Support your answer with a sketch of the Nyquist locus. (8 marks)

<details><summary>Solution</summary>

**Real part (2 marks).** $(2 + j\omega)^2 = (4 - \omega^2) + 4j\omega$, whose squared size is $(4 + \omega^2)^2$. Multiply top and bottom by the conjugate:

$$G(j\omega) = \frac{12\left[(4 - \omega^2) - 4j\omega\right]}{(4 + \omega^2)^2}$$

and the real part is as given.

**Smallest value (2 marks).** Let $u = \omega^2$. Setting the derivative of $(4 - u)/(4 + u)^2$ to zero gives $-(4 + u) - 2(4 - u) = 0$, so $u = 12$ and $\omega = 3.46$ rad/s. Then

$$\mathrm{Re}\,G = \frac{12(-8)}{16^2} = \mathbf{-0.375}$$

**The test (1 mark).** For a sector $[0, b]$, the locus must stay to the right of the line $\mathrm{Re}\,z = -1/b$.

- **$b = 2$:** the line is at $-0.5$. $-0.375 > -0.5$, so the locus stays clear, and the loop is **absolutely stable** (1 mark).
- **$b = 4$:** the line is at $-0.25$. The locus crosses it, so the criterion gives **no guarantee**. That does not mean the loop is unstable (1 mark).

**The sketch (1 mark).**

![The Nyquist locus of 12 over (s + 2) squared, from 3 at zero frequency, through -1.5j at 2 rad/s, to its leftmost point at real part -0.375, then into the origin. The line at -1/2 is clear of it and the line at -1/4 cuts it](../../control-theory/images/ct-531-m1-circle.svg)

**What to check in your drawing:**

- It starts at $3$ on the real axis and ends at the origin.
- It crosses the imaginary axis at $-1.5j$, when $\omega = 2$.
- Its leftmost point is between the lines at $-1/2$ and $-1/4$.

**Revise:** [[control-theory/108-absolute-stability-1|108 — Absolute Stability 1: The Circle Criterion]].

</details>

### (b) Envelope balance with a relay
<!-- q: open id="b8d64c13" marks="5" -->

A relay switching at $\pm2$ drives $L(s) = \dfrac{20}{s(s+2)(s+5)}$ in a negative feedback loop. The relay's equivalent gain is $N(A) = 4M/(\pi A)$. Find the frequency and amplitude of the oscillation that envelope balance predicts, and say whether the oscillation is stable. (5 marks)

<details><summary>Solution</summary>

**Frequency (2 marks).** The denominator at $s = j\omega$ is $-7\omega^2 + j\omega(10 - \omega^2)$. The phase is $-180°$ when the imaginary part is zero: $\omega_c = \sqrt{10} = \mathbf{3.16}$ rad/s.

**Loop gain there (1 mark).** $|L(j\omega_c)| = 20/(7 \times 10) = 0.286$.

**Amplitude (1 mark).** Balance needs $N(A)|L| = 1$, so

$$A = \frac{4M}{\pi}|L| = \frac{4 \times 2}{\pi} \times 0.286 = \mathbf{0.728}$$

**Stability (1 mark).** $N(A)$ falls as $A$ grows. A smaller swing has balance gain above 1 and grows; a larger one has it below 1 and shrinks. So the oscillation is **stable**.

**Revise:** [[control-theory/110-envelope-methods|110 — Envelope Methods]].

</details>

### (c) What Popov adds
<!-- q: open id="59a02ec6" marks="2" -->

State the Popov condition for a sector $[0, b]$, and say why it can certify a loop that the circle criterion can't. (2 marks)

<details><summary>Solution</summary>

Find a real number $q$ such that $\mathrm{Re}\left[(1 + j\omega q)G(j\omega)\right] + 1/b > 0$ at every frequency (1 mark). The free multiplier $q$ tilts the boundary line, and $q = 0$ is just the circle criterion's half-plane test. So Popov passes everything that test passes, and sometimes more (1 mark).

**Revise:** [[control-theory/109-absolute-stability-2|109 — Absolute Stability 2: The Popov Criterion]].

</details>

## About this mock exam

No SSG 531 past paper is held in this vault, so every question here is ours. The format (2 hours, any four of six, 15 marks each) follows other 500 Level Systems Engineering papers, such as SSG 518 and SSG 535, and isn't confirmed for SSG 531. Every topic in the course outline is tested at least once. Every number is asserted in `scripts/diagrams/control_testing.py` (`checks_531_mock1`), which also draws the four answer pictures.
