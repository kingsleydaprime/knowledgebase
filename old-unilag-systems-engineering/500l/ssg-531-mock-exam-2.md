---
id: 1cc34956-6474-437e-bca6-24c3cc820f52
kind: exam
minutes: 120
choose: 4
---

# SSG 531 Mock Exam 2

This is a second full paper for SSG 531, with new questions on every topic in the course. Sit it closed book, on paper, in one go.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all working for calculations: method marks are in the steps, not only the final figure. Draw neat diagrams where a question asks for one. The app counts your best four questions. Worked answers open after you submit; mark long answers against them honestly.

## Question 1

### (a) A node
<!-- q: open id="a40c71e2" marks="5" -->

For $\dot{x} = \begin{bmatrix}-4 & 1 \\ 2 & -3\end{bmatrix}x$, find the eigenvalues and eigenvectors, classify the origin, and say which eigenvector is the slow one. (5 marks)

<details><summary>Solution</summary>

$\lambda^2 + 7\lambda + 10 = 0$, so $\lambda = \mathbf{-2}$ and $\mathbf{-5}$ (2 marks).

- $\lambda = -2$: $-2v_1 + v_2 = 0$, so $v = (1, 2)$.
- $\lambda = -5$: $v_1 + v_2 = 0$, so $v = (1, -1)$.

(1 mark for both.) Both eigenvalues are real and negative, so the origin is a **stable node** (1 mark). $e^{-2t}$ dies more slowly than $e^{-5t}$, so $(1, 2)$ is the **slow** eigenvector (1 mark).

**Revise:** [[control-theory/89-phase-plane-3|89 — Phase Plane 3: The Equilibria of Linear Systems]].

</details>

### (b) Sketch the node
<!-- q: sketch id="5be9d083" marks="4" -->

Sketch the phase portrait of $\dot{x} = \begin{bmatrix}-4 & 1 \\ 2 & -3\end{bmatrix}x$, showing both eigenvectors and at least four trajectories. (4 marks)

<details><summary>Solution</summary>

Both eigenvector lines drawn (1 mark), all arrows inwards (1 mark), and trajectories that end tangent to the slow line (2 marks).

![Stable node with the slow line along (1, 2) and the fast line along (1, -1). Every trajectory bends to come into the origin along the slow line](../../control-theory/images/ct-531-m2-node.svg)

**What to check in your drawing:**

- Straight lines through the origin along $(1, 2)$ and $(1, -1)$.
- Every arrow points towards the origin.
- Near the origin, the curves are tangent to $(1, 2)$.
- Far out, the curves run nearly parallel to $(1, -1)$.
- No two trajectories cross.

**Revise:** [[control-theory/90-phase-plane-4|90 — Phase Plane 4: Linear Equilibria, Worked]].

</details>

### (c) A saddle
<!-- q: sketch id="e31f6a94" marks="6" -->

For $\dot{x} = \begin{bmatrix}1 & 2 \\ 3 & -4\end{bmatrix}x$, find the eigenvalues and eigenvectors, classify the origin, and sketch the portrait. State which starting points reach the origin. (6 marks)

<details><summary>Solution</summary>

$\lambda^2 + 3\lambda - 10 = 0$, so $\lambda = \mathbf{2}$ and $\mathbf{-5}$ (1 mark). The signs differ, so the origin is a **saddle** (1 mark).

- $\lambda = 2$: $-v_1 + 2v_2 = 0$, so $v = (2, 1)$, the way out.
- $\lambda = -5$: $6v_1 + 2v_2 = 0$, so $v = (1, -3)$, the way in.

(1 mark.) Only starts on the line $x_2 = -3x_1$ reach the origin. Every other start is carried away along $(2, 1)$ (1 mark).

**The drawing (2 marks).**

![Saddle with trajectories coming in along (1, -3), turning near the origin and leaving along (2, 1)](../../control-theory/images/ct-531-m2-saddle.svg)

**What to check in your drawing:**

- Arrows go in along $(1, -3)$ and out along $(2, 1)$.
- The other trajectories come in near the first line, bend, and leave near the second.
- None of them touches the origin.

**Revise:** [[control-theory/89-phase-plane-3|89 — Phase Plane 3: The Equilibria of Linear Systems]], [[control-theory/90-phase-plane-4|90 — Phase Plane 4: Linear Equilibria, Worked]].

</details>

## Question 2

A mass on a buckled spring has $\dot{x}_1 = x_2$ and $\dot{x}_2 = 9x_1 - x_1^3 - 2x_2$, where $x_1$ is its position and $x_2$ its velocity.

### (a) Equilibria
<!-- q: open id="0d72c5b8" marks="3" -->

Find all the equilibrium points. (3 marks)

<details><summary>Solution</summary>

$\dot{x}_1 = 0$ gives $x_2 = 0$ (1 mark). Then $x_1(9 - x_1^2) = 0$ (1 mark), so the equilibria are $\mathbf{(0, 0)}$, $\mathbf{(3, 0)}$ and $\mathbf{(-3, 0)}$ (1 mark).

**Revise:** [[control-theory/92-phase-plane-6|92 — Phase Plane 6: Linearising, Worked]].

</details>

### (b) Jacobians
<!-- q: open id="c8164e3d" marks="3" -->

Find the Jacobian, and evaluate it at each equilibrium. (3 marks)

<details><summary>Solution</summary>

$$J = \begin{bmatrix}0 & 1 \\ 9 - 3x_1^2 & -2\end{bmatrix} \quad \text{(1 mark)}$$

$$J(0,0) = \begin{bmatrix}0 & 1 \\ 9 & -2\end{bmatrix} \text{ (1 mark)}, \qquad J(\pm3,0) = \begin{bmatrix}0 & 1 \\ -18 & -2\end{bmatrix} \text{ (1 mark)}$$

**Revise:** [[control-theory/91-phase-plane-5|91 — Phase Plane 5: Linearising Around an Equilibrium]].

</details>

### (c) Classify them
<!-- q: open id="92fa07d6" marks="5" -->

Classify each equilibrium, and say whether the result holds for the nonlinear system. (5 marks)

<details><summary>Solution</summary>

**At $(0,0)$:** $\lambda^2 + 2\lambda - 9 = 0$, so $\lambda = -1 \pm \sqrt{10} = \mathbf{2.16}$ and $\mathbf{-4.16}$ (1 mark): a **saddle** (1 mark).

**At $(\pm3, 0)$:** $\lambda^2 + 2\lambda + 18 = 0$, so $\lambda = -1 \pm j\sqrt{17} = \mathbf{-1 \pm 4.12j}$ (1 mark): **stable foci** (1 mark).

No eigenvalue is on the imaginary axis, so all three results hold for the nonlinear system, near each point (1 mark).

**Revise:** [[control-theory/92-phase-plane-6|92 — Phase Plane 6: Linearising, Worked]].

</details>

### (d) Where does it settle?
<!-- q: open id="7413be5f" marks="4" -->

The energy $V = \tfrac12x_2^2 - \tfrac92x_1^2 + \tfrac14x_1^4$ falls whenever the mass moves. Show that $\dot{V} = -2x_2^2$. Use $V$ to say where the mass settles when it is released from rest at $x_1 = 1$. (4 marks)

<details><summary>Solution</summary>

$\dot{V} = x_2\dot{x}_2 + (-9x_1 + x_1^3)\dot{x}_1 = x_2(9x_1 - x_1^3 - 2x_2) - x_2(9x_1 - x_1^3) = \mathbf{-2x_2^2}$ (1 mark).

At the start, $V = -4.5 + 0.25 = \mathbf{-4.25}$ (1 mark). To cross to the other side the mass must pass $x_1 = 0$, where $V = \tfrac12x_2^2 \ge 0$. $V$ starts negative and never rises, so it can't cross (1 mark). It settles at $\mathbf{(3, 0)}$ (1 mark).

![The start (1, 0) winds into the stable focus at (3, 0), and its mirror image winds into (-3, 0). The dashed separatrix runs into the saddle and divides the plane](../../control-theory/images/ct-531-m2-bistable.svg)

**Revise:** [[control-theory/92-phase-plane-6|92 — Phase Plane 6: Linearising, Worked]], [[control-theory/91-phase-plane-5|91 — Phase Plane 5: Linearising Around an Equilibrium]].

</details>

## Question 3

Consider $\dot{x}_1 = 4x_1 + x_2 - x_1(x_1^2 + x_2^2)$ and $\dot{x}_2 = -3x_1 + 4x_2 - x_2(x_1^2 + x_2^2)$. Its only equilibrium is the origin.

### (a) The theorem
<!-- q: open id="3f8d20ca" marks="4" -->

State the Poincaré–Bendixson theorem. (4 marks)

<details><summary>Solution</summary>

Suppose a closed, bounded set $M$ in the plane (1 mark) is such that

1. it contains no equilibrium, or only one, whose Jacobian has eigenvalues with positive real parts (1 mark); and
2. every trajectory that starts in $M$ stays in $M$ (1 mark).

Then $M$ contains a periodic solution (1 mark).

**Revise:** [[control-theory/95-limit-cycles-3|95 — Limit Cycles 3: Proving They Exist or Don't]].

</details>

### (b) Prove a closed orbit exists
<!-- q: open id="b6e5194d" marks="7" -->

Classify the origin. Then use $V = x_1^2 + x_2^2$ to find a disc $V \le c$ that no trajectory can leave, and state your conclusion. (7 marks)

<details><summary>Solution</summary>

**The origin (2 marks).** $J = \begin{bmatrix}4 & 1 \\ -3 & 4\end{bmatrix}$, so $(\lambda - 4)^2 = -3$ and $\lambda = \mathbf{4 \pm 1.73j}$: an **unstable focus**. Condition 1 holds.

**The flow across $V = c$ (3 marks).**

$$f \cdot \nabla V = 2x_1f_1 + 2x_2f_2 = 8(x_1^2 + x_2^2) - 4x_1x_2 - 2(x_1^2 + x_2^2)^2 = 8c - 4x_1x_2 - 2c^2$$

Since $|2x_1x_2| \le x_1^2 + x_2^2 = c$, we have $-4x_1x_2 \le 2c$, so $f \cdot \nabla V \le 10c - 2c^2$.

**The disc (1 mark).** This is $\le 0$ when $c \ge 5$. No trajectory can leave the disc $V \le \mathbf{5}$, of radius $2.24$. Condition 2 holds.

**Conclusion (1 mark).** There is at least one **closed orbit** inside the disc.

**Revise:** [[control-theory/95-limit-cycles-3|95 — Limit Cycles 3: Proving They Exist or Don't]], [[control-theory/96-limit-cycles-4|96 — Limit Cycles 4: Existence Tests, Worked]].

</details>

### (c) Narrow it down
<!-- q: open id="18c9f7a3" marks="4" -->

Show that trajectories cross the circle $V = 3$ only outwards or along it, and give the ring that must hold a closed orbit. (4 marks)

<details><summary>Solution</summary>

Also $-4x_1x_2 \ge -2c$, so $f \cdot \nabla V \ge 6c - 2c^2 = 2c(3 - c)$ (2 marks). At $c = 3$ this is $0$, so on that circle $f \cdot \nabla V \ge 0$: the flow is outwards or along it (1 mark).

So the ring $3 \le x_1^2 + x_2^2 \le 5$, between radii $\mathbf{1.73}$ and $\mathbf{2.24}$, traps trajectories. It holds no equilibrium, so it holds a closed orbit (1 mark).

![The closed orbit lies between dashed circles of radius 1.73 and 2.24, with one trajectory winding out to it from near the origin and one winding in from outside](../../control-theory/images/ct-531-m2-ring.svg)

**Revise:** [[control-theory/95-limit-cycles-3|95 — Limit Cycles 3: Proving They Exist or Don't]].

</details>

## Question 4

An oscillator obeys $\ddot{x} + 2(x^2 - 9)\dot{x} + x = 0$.

### (a) What a relaxation oscillation is
<!-- q: open id="d92b46e0" marks="4" -->

Say what a relaxation oscillation is. For this oscillator, say for which $x$ the damping term feeds energy in and for which it takes energy out. (4 marks)

<details><summary>Solution</summary>

It is a periodic motion made of long, slow phases and short, fast jumps (2 marks). It appears when the damping coefficient is large.

The damping coefficient $2(x^2 - 9)$ is negative for $|x| < 3$, where energy is **fed in** (1 mark), and positive for $|x| > 3$, where energy is **taken out** (1 mark).

**Revise:** [[control-theory/97-lienards-equation-1|97 — Liénard's Equation 1: The Transformation and When a Cycle Exists]], [[control-theory/98-lienards-equation-2|98 — Liénard's Equation 2: Relaxation Oscillations, Worked]].

</details>

### (b) Folds and jumps
<!-- q: open id="46a1ce78" marks="5" -->

Write the system in the Liénard plane. Find the folds of the curve $y = F(x)$, and the points where the fast jumps land. (5 marks)

<details><summary>Solution</summary>

$F(x) = \int_0^x 2(s^2 - 9)\,ds = \tfrac23x^3 - 18x$, so $\dot{x} = y - \tfrac23x^3 + 18x$ and $\dot{y} = -x$ (2 marks).

**Folds (1 mark).** $F'(x) = 2x^2 - 18 = 0$ gives $x = \pm3$, with $F(3) = 18 - 54 = -36$ and $F(-3) = 36$.

**Landing points (2 marks).** The jump from $(3, -36)$ keeps $y$ almost constant: $\tfrac23x^3 - 18x = -36$, or $x^3 - 27x + 54 = (x - 3)^2(x + 6) = 0$. So it lands at $\mathbf{(-6, -36)}$. By symmetry, the other goes from $(-3, 36)$ to $\mathbf{(6, 36)}$.

**Revise:** [[control-theory/98-lienards-equation-2|98 — Liénard's Equation 2: Relaxation Oscillations, Worked]].

</details>

### (c) Sketch the waveform
<!-- q: sketch id="fb037d12" marks="4" -->

Sketch $x$ against time for two cycles. Mark the values of $x$ where each jump starts and ends, and label the slow and fast parts. (4 marks)

<details><summary>Solution</summary>

Right levels, $\pm6$ and $\pm3$ (2 marks); slow drifts and steep jumps in the right order (2 marks).

![x against time: a slow fall from 6 to 3, a near-vertical drop to -6, a slow rise to -3 and a near-vertical rise back to 6](../../control-theory/images/ct-531-m2-waveform.svg)

**What to check in your drawing:**

- $x$ drifts slowly from $6$ down to $3$, then drops almost straight down to $-6$.
- It drifts slowly up to $-3$, then jumps up to $6$.
- The two halves have the same shape, upside down.
- The jumps take far less time than the drifts.

**Revise:** [[control-theory/98-lienards-equation-2|98 — Liénard's Equation 2: Relaxation Oscillations, Worked]].

</details>

### (d) What sets the size
<!-- q: open id="6ae8501c" marks="2" -->

The coefficient 2 is changed to 20. Say what happens to the amplitude, and why. (2 marks)

<details><summary>Solution</summary>

The amplitude stays at about **6** (1 mark). The folds stay at $x = \pm3$, because $F'(x) = 20(x^2 - 9)$ is zero at the same places, and the folds fix the landing points (1 mark).

**Revise:** [[control-theory/98-lienards-equation-2|98 — Liénard's Equation 2: Relaxation Oscillations, Worked]].

</details>

## Question 5

### (a) A discrete Lyapunov equation
<!-- q: open id="2c70d9fb" marks="6" -->

For $x(k+1) = Ax(k)$ with $A = \begin{bmatrix}0 & 1 \\ 0 & 0.5\end{bmatrix}$, solve $A^TPA - P = -I$ and decide the stability of the origin. Then check that $V = x^TPx$ falls by $\|x\|^2$ in the first step from $x = (2, 1)$. (6 marks)

<details><summary>Solution</summary>

Let $P = \begin{bmatrix}p_1 & p_2 \\ p_2 & p_3\end{bmatrix}$. Multiplying out, $A^TPA = \begin{bmatrix}0 & 0 \\ 0 & p_1 + p_2 + 0.25p_3\end{bmatrix}$ (1 mark). Matching entries:

- $-p_1 = -1$, so $p_1 = 1$
- $-p_2 = 0$, so $p_2 = 0$
- $p_1 + p_2 - 0.75p_3 = -1$, so $p_3 = 2/0.75 = \tfrac83$

$$P = \begin{bmatrix}1 & 0 \\ 0 & 8/3\end{bmatrix} \quad \text{(2 marks)}$$

$P$ is positive definite, so the origin is **asymptotically stable** (1 mark).

**Check (2 marks).** $V(2, 1) = 4 + 2.667 = 6.667$. The next state is $Ax = (1, 0.5)$, where $V = 1 + 0.667 = 1.667$. The drop is $\mathbf{5}$, and $\|x\|^2 = 4 + 1 = 5$.

**Revise:** [[control-theory/105-lyapunov-stability-7|105 — Lyapunov Stability 7: The Lyapunov Equation and the Indirect Method]], [[control-theory/106-lyapunov-stability-8|106 — Lyapunov Stability 8: The Lyapunov Equation, Worked]].

</details>

### (b) Step size for gradient descent
<!-- q: open id="8b5f3ea7" marks="5" -->

Gradient descent runs on $f = \tfrac12x^TQx$ with $Q = \begin{bmatrix}5 & 2 \\ 2 & 2\end{bmatrix}$. Find the largest step size for which it converges, and describe how it behaves at $\alpha = 0.3$. (5 marks)

<details><summary>Solution</summary>

Each step is $x(k+1) = (I - \alpha Q)x(k)$ (1 mark). The eigenvalues of $Q$ come from $\lambda^2 - 7\lambda + 6 = 0$: $\lambda = \mathbf{1}$ and $\mathbf{6}$ (1 mark). It converges for $0 < \alpha < 2/\lambda_{max} = 2/6 = \mathbf{0.333}$ (1 mark).

At $\alpha = 0.3$ the two factors are $1 - 0.3 = 0.7$ and $1 - 1.8 = -0.8$ (1 mark). Both have size below 1, so it converges, but the negative one makes it zig-zag across the steep direction (1 mark).

**Revise:** [[control-theory/105-lyapunov-stability-7|105 — Lyapunov Stability 7: The Lyapunov Equation and the Indirect Method]].

</details>

### (c) A cycle hidden in a potential
<!-- q: open id="e07c62d4" marks="4" -->

A system is $\dot{x}_1 = x_1(4 - r^2) - 3x_2$, $\dot{x}_2 = x_2(4 - r^2) + 3x_1$, with $r^2 = x_1^2 + x_2^2$. Split it into a gradient part and a turning part, give the potential $P(r)$, and use them to describe the limit cycle. (4 marks)

<details><summary>Solution</summary>

**The split (1 mark).** The gradient part is $\big(x_1(4 - r^2),\ x_2(4 - r^2)\big)$, along the radius. The remainder $(-3x_2,\ 3x_1)$ is at right angles to it, and turns the state at 3 rad/s.

**The potential (1 mark).** $\dot{r} = r(4 - r^2)$, so $P = -\int_0^r s(4 - s^2)\,ds = \mathbf{-2r^2 + \tfrac14r^4}$.

**The cycle (2 marks).** $P$ is lowest where $-4r + r^3 = 0$, at $r = 2$, where $P = -4$. The gradient part brings every start except the origin to that ring, and the turning part carries it round. So there is a **stable limit cycle of radius 2**, with period $2\pi/3 = \mathbf{2.09}$ time units.

**Revise:** [[control-theory/107-gradient-system-decomposition|107 — Gradient System Decomposition]].

</details>

## Question 6

### (a) Circle, then Popov
<!-- q: open id="59d4a81e" marks="9" -->

A stable plant $G(s) = \dfrac{8}{(s+1)(s+3)}$ is in a negative feedback loop with a static nonlinearity in the sector $[0, 12]$. (i) Find $G(3j)$ and show that the circle criterion can't certify the loop. (ii) Find the bound that $\omega = 3$ puts on the Popov multiplier $q$. (iii) Show that $q = 0.25$ certifies the loop at every frequency. (9 marks)

<details><summary>Solution</summary>

**(i)** $(1 + 3j)(3 + 3j) = -6 + 12j$, so

$$G(3j) = \frac{8}{-6 + 12j} = \frac{8(-6 - 12j)}{180} = \mathbf{-0.267 - 0.533j} \quad \text{(2 marks)}$$

The circle criterion needs the locus to stay right of $-1/12 = -0.083$. $-0.267$ is left of it, so there is **no guarantee** (1 mark).

**(ii)** Popov needs $\mathrm{Re}\,G - \omega q\,\mathrm{Im}\,G + 1/b > 0$. At $\omega = 3$: $-0.267 + 3q(0.533) + 0.083 > 0$, so $q > 0.183/1.6 = \mathbf{0.115}$ (2 marks).

**(iii)** With $D = (1 + \omega^2)(9 + \omega^2)$, $\mathrm{Re}\,G = 8(3 - \omega^2)/D$ and $\mathrm{Im}\,G = -32\omega/D$ (1 mark). So

$$\mathrm{Re}\,G - \omega q\,\mathrm{Im}\,G = \frac{24 - 8\omega^2 + 32q\omega^2}{D} = \frac{24}{D} \quad \text{at } q = 0.25 \quad \text{(2 marks)}$$

That is positive at every frequency, and so is $1/12$. The loop is **absolutely stable** (1 mark).

![With q = 0 the curve crosses the line at -1/12. With q = 0.25 the whole curve stays to the right of it](../../control-theory/images/ct-531-m2-popov.svg)

**Revise:** [[control-theory/108-absolute-stability-1|108 — Absolute Stability 1: The Circle Criterion]], [[control-theory/109-absolute-stability-2|109 — Absolute Stability 2: The Popov Criterion]].

</details>

### (b) Envelope balance with a saturation
<!-- q: open id="ca90f37b" marks="6" -->

A saturation of slope 1 and limit 1 drives $L(s) = \dfrac{K}{(s+2)^3}$ in a negative feedback loop. Its equivalent gain is $N(A) = 1$ for $A \le 1$, then falls: $N(2) = 0.609$, $N(2.5) = 0.495$, $N(3) = 0.416$. Find the frequency of a possible oscillation, and what envelope balance predicts for $K = 128$ and for $K = 48$. (6 marks)

<details><summary>Solution</summary>

**Frequency (2 marks).** Each lag must give $-60°$: $\tan^{-1}(\omega/2) = 60°$, so $\omega_c = 2\sqrt3 = \mathbf{3.46}$ rad/s. There $|2 + j\omega_c| = 4$, so $|L| = K/64$.

**$K = 128$ (3 marks).** $|L| = 2$, so balance needs $N(A) = 1/2 = 0.5$ (1 mark). From the values given, that is just below $A = 2.5$: $\mathbf{A \approx 2.48}$ (1 mark). $N$ falls as $A$ grows, so smaller swings grow and larger ones shrink: a **stable** oscillation (1 mark).

**$K = 48$ (1 mark).** $|L| = 0.75$, so balance needs $N = 1.33$. $N$ is never above 1, so **no oscillation** is predicted.

**Revise:** [[control-theory/110-envelope-methods|110 — Envelope Methods]].

</details>

## About this mock exam

No SSG 531 past paper is held in this vault, so every question here is ours. The format (2 hours, any four of six, 15 marks each) follows other 500 Level Systems Engineering papers, such as SSG 518 and SSG 535, and isn't confirmed for SSG 531. Every topic in the course outline is tested at least once. Every number is asserted in `scripts/diagrams/control_testing.py` (`checks_531_mock2`), which also draws the six answer pictures.
