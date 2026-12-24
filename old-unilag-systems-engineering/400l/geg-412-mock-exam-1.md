---
id: 78d4904b-f425-58a3-a980-14bd1ddf1cd0
kind: exam
minutes: 120
---

# GEG 412 Mock Exam 1

This is the real GEG 412 (Numerical Methods in Engineering) exam paper from 2025/2026. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **all 3 questions**. Each question carries 20 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 40 minutes a question. Carry six significant figures and round only the final answer. Show your working: most of the marks are in the steps. Before you use an interval in a root-finding question, check that it holds a root; if it doesn't, say so and choose one that does. Worked answers open after you submit; mark your working against them honestly.

## Question 1

### (a) From a model to a computation
<!-- q: open id="c9c7464a" marks="5" -->

Discuss what it means to replace an analytical model with discrete computation, and the penalties it brings. (5 marks)

<details><summary>Solution</summary>

**What it means (2 marks).** An analytical model gives a formula that is true at every point. Many real problems have no such formula, because they are non-linear or have an awkward shape. Discrete computation replaces the smooth region with separate points, called **nodes**. Derivatives become differences between nodes and integrals become sums. What is left is ordinary arithmetic, which a computer can do.

**The penalties (3 marks, 1 each for any three):**

1. **Truncation error:** a difference is only the first few terms of a Taylor series, and the rest is cut off.
2. **Round-off error:** the computer keeps a fixed number of digits, and the small losses add up.
3. **Instability:** with a badly chosen step, errors grow at every step until the answer is nonsense.
4. **Cost:** a finer mesh is more accurate but needs more arithmetic and memory.
5. **Checking:** you must show that the answer settles as the mesh gets finer.

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/01-why-numerical-methods-1|01 — Why Numerical Methods 1: Two Kinds of Error]], [[mathematics/07-applied-and-computational/01-numerical-methods/02-why-numerical-methods-2|02 — Why Numerical Methods 2: Conditioning, Stability and Order]].

</details>

### (b) Hybrid root finding
<!-- q: open id="2ca58dd3" marks="10" -->

Why are "hybrid" root-finding methods used? Use two hybrid algorithms, with two iterations each, on $\sin x = e^{-x}$ over $I = [1.2, 1.4]$. Then apply Aitken's acceleration. (10 marks)

<details><summary>Solution</summary>

**Why hybrids (2 marks).** A bracketing method, such as bisection or regula falsi, always keeps the root trapped, but it is slow. An open method, such as the secant or Newton–Raphson, is fast, but it can run away from a poor start. A hybrid starts with the first kind and finishes with the second, so it is both safe and fast.

**Check the interval (2 marks).** Let $f(x) = \sin x - e^{-x}$.

- $f(1.2) = 0.932039 - 0.301194 = 0.630845$
- $f(1.4) = 0.985450 - 0.246597 = 0.738853$

Both are positive, so there is no sign change, and there is no root in $[1.2, 1.4]$. The nearest root is lower down. Try $[0.5, 0.7]$:

- $f(0.5) = -0.127105$
- $f(0.7) = 0.147632$

The sign changes, so this interval holds a root.

![The curve sin x minus e to the minus x crosses zero at 0.5885, inside the interval 0.5 to 0.7. Over the printed interval, 1.2 to 1.4, the curve stays well above zero](../../mathematics/images/geg412-m1-root.svg)

**Hybrid 1: bisection, then the secant (2 marks).**

1. Bisection: $x_1 = \dfrac{0.5 + 0.7}{2} = 0.6$, and $f(0.6) = 0.015831$.
2. Secant through $0.5$ and $0.6$:

$$x_2 = 0.6 - \frac{0.015831(0.6 - 0.5)}{0.015831 - (-0.127105)} = \mathbf{0.588925}$$

**Hybrid 2: regula falsi, then Newton–Raphson (2 marks).**

1. Regula falsi on $[0.5, 0.7]$:

$$x_1 = \frac{0.5(0.147632) - 0.7(-0.127105)}{0.147632 - (-0.127105)} = 0.592528, \qquad f(x_1) = 0.005533$$

2. Newton, with $f'(x) = \cos x + e^{-x}$, so $f'(0.592528) = 1.382459$:

$$x_2 = 0.592528 - \frac{0.005533}{1.382459} = \mathbf{0.588526}$$

**Aitken (2 marks).** Take the last three values of Hybrid 1: $0.5,\ 0.6,\ 0.588925$.

$$\hat{x} = x_2 - \frac{(x_2 - x_1)^2}{x_2 - 2x_1 + x_0} = 0.588925 - \frac{(-0.011075)^2}{-0.111075} = \mathbf{0.590029}$$

The true root is $0.588533$, so here Aitken made the answer slightly worse. That is not a slip. Aitken's formula assumes the error shrinks by the same factor each time, and two different methods in a row don't do that. Regula falsi used alone does: its values $0.7,\ 0.592528,\ 0.588669$ give $\hat{x} = 0.588525$, which is about 17 times closer than $0.588669$. Give the root as $\mathbf{0.5885}$.

Full marks also go to other sensible brackets and other pairs of methods, worked correctly.

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/05-root-finding-by-hand|05 — Root Finding by Hand: Bisection, Regula Falsi, Newton and Secant]], [[mathematics/07-applied-and-computational/01-numerical-methods/06-fixed-point-aitken-and-systems|06 — Fixed-Point Iteration, Aitken's Acceleration and Newton for Systems]].

</details>

### (c) Interpolating backwards
<!-- q: open id="2d261181" marks="5" -->

Use Newton's interpolation to find $x$ if $f(3.4) = 0.9735$, $f(3.6) = 0.9514$ and $f(x) = 0.9604$. (5 marks)

<details><summary>Solution</summary>

This is **inverse interpolation**: you know the value of $f$ and want the $x$ that gives it. Two points are given, so use a straight line.

**Formula (1 mark).** $f(x) = f(x_0) + (x - x_0)\,f[x_0, x_1]$

**The divided difference (2 marks).**

$$f[x_0, x_1] = \frac{0.9514 - 0.9735}{3.6 - 3.4} = \frac{-0.0221}{0.2} = -0.1105$$

**Rearrange for $x$, then put in the values (2 marks).**

$$\begin{aligned}
x &= x_0 + \frac{f(x) - f(x_0)}{f[x_0, x_1]} \\
x &= 3.4 + \frac{0.9604 - 0.9735}{-0.1105} \\
x &= 3.4 + 0.118552 \\
x &= \mathbf{3.5186}
\end{aligned}$$

**Check:** $0.9604$ is between the two given values, and $3.5186$ is between $3.4$ and $3.6$.

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/14-newtons-divided-difference-interpolation|14 — Newton's Divided-Difference Interpolation]].

</details>

## Question 2

### (a) Forces in a truss
<!-- q: open id="9d4a8866" marks="6" -->

The forces in a truss satisfy

$$\begin{aligned} 8F_1 - 3F_2 + 2F_3 &= 20 \\ 4F_1 + 11F_2 - F_3 &= 33 \\ -2F_1 + 5F_2 + 10F_3 &= -9 \end{aligned}$$

Use the Gauss–Seidel method for two iterations, starting from zero. (6 marks)

<details><summary>Solution</summary>

**Check that it will settle (1 mark).** In each row the diagonal number is bigger than the other two added together: $8 > 5$, $11 > 5$ and $10 > 7$. The system is diagonally dominant, so Gauss–Seidel converges.

**Formulas (1 mark).** Make each force the subject of its own row, and always use the newest values:

$$F_1 = \frac{20 + 3F_2 - 2F_3}{8}, \qquad F_2 = \frac{33 - 4F_1 + F_3}{11}, \qquad F_3 = \frac{-9 + 2F_1 - 5F_2}{10}$$

**Iteration 1 (2 marks).**

- $F_1 = \dfrac{20 + 0 - 0}{8} = 2.5$
- $F_2 = \dfrac{33 - 4(2.5) + 0}{11} = 2.090909$
- $F_3 = \dfrac{-9 + 2(2.5) - 5(2.090909)}{10} = -1.445455$

**Iteration 2 (2 marks).**

- $F_1 = \dfrac{20 + 3(2.090909) - 2(-1.445455)}{8} = \mathbf{3.645455}$
- $F_2 = \dfrac{33 - 4(3.645455) + (-1.445455)}{11} = \mathbf{1.542975}$
- $F_3 = \dfrac{-9 + 2(3.645455) - 5(1.542975)}{10} = \mathbf{-0.942397}$

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/08-elimination-and-iterative-solvers|08 — Linear Systems by Hand: Elimination with Pivoting, Jacobi and Gauss–Seidel]].

</details>

### (b) A cup of coffee
<!-- q: open id="3f40c4f1" marks="6" -->

Coffee cools as $\dfrac{dT}{dt} = -0.07(T - 25)$, with $T(0) = 90$ °C and $t$ in minutes. Use Euler's method with $h = 1$ minute to find $T(5)$. (6 marks)

<details><summary>Solution</summary>

**Formula (1 mark).** $T_{n+1} = T_n + h\,f(T_n)$, with $h = 1$:

$$T_{n+1} = T_n - 0.07(T_n - 25)$$

**The five steps (4 marks).**

- $T_1 = 90 - 0.07(65) = 85.45$
- $T_2 = 85.45 - 0.07(60.45) = 81.2185$
- $T_3 = 81.2185 - 0.07(56.2185) = 77.2832$
- $T_4 = 77.2832 - 0.07(52.2832) = 73.6234$
- $T_5 = 73.6234 - 0.07(48.6234) = 70.2197$

**Answer (1 mark).** $T(5) = \mathbf{70.22}$ °C.

The exact answer is $25 + 65e^{-0.35} = 70.80$ °C, so Euler is $0.58$ °C too low. The coffee cools more slowly as it gets cooler, but Euler keeps the faster rate from the start of each minute.

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/17-euler-heun-and-rk4-by-hand|17 — Euler, Heun and Runge–Kutta 4 by Hand]].

</details>

### (c) A skydiver
<!-- q: open id="456d3731" marks="8" -->

A skydiver's speed obeys $\dfrac{dv}{dt} = g - \dfrac{c}{m}v$, with $m = 75$ kg, $c = 15$ kg/s, $g = 9.81$ m/s² and $v(0) = 0$. Use the fourth-order Runge–Kutta method with $h = 1$ s to find $v(5)$. (8 marks)

<details><summary>Solution</summary>

**Formula (2 marks).** $c/m = 15/75 = 0.2$, so $f(v) = 9.81 - 0.2v$. With $h = 1$:

$$k_1 = f(v), \quad k_2 = f\!\left(v + \tfrac12 k_1\right), \quad k_3 = f\!\left(v + \tfrac12 k_2\right), \quad k_4 = f(v + k_3)$$

$$v_{\text{new}} = v + \tfrac16(k_1 + 2k_2 + 2k_3 + k_4)$$

**The first second (3 marks).**

- $k_1 = 9.81 - 0.2(0) = 9.81$
- $k_2 = 9.81 - 0.2(4.905) = 8.829$
- $k_3 = 9.81 - 0.2(4.4145) = 8.9271$
- $k_4 = 9.81 - 0.2(8.9271) = 8.02458$
- $v(1) = \tfrac16(9.81 + 17.658 + 17.8542 + 8.02458) = 8.891130$

**The other four seconds (2 marks).**

| $t$ (s) | $k_1$ | $k_2$ | $k_3$ | $k_4$ | $v$ at the end (m/s) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 to 2 | 8.031774 | 7.228597 | 7.308914 | 6.569991 | 16.170595 |
| 2 to 3 | 6.575881 | 5.918293 | 5.984052 | 5.379071 | 22.130535 |
| 3 to 4 | 5.383893 | 4.845504 | 4.899343 | 4.404025 | 27.010136 |
| 4 to 5 | 4.407973 | 3.967175 | 4.011255 | 3.605722 | 31.005229 |

**Answer (1 mark).** $v(5) = \mathbf{31.01}$ m/s.

The exact answer is $49.05(1 - e^{-1}) = 31.0055$ m/s, so RK4 is wrong by only $0.0003$ m/s.

![The skydiver's speed rises from 0 through 8.89, 16.17, 22.13 and 27.01 to 31.01 metres per second at 5 seconds. The five Runge–Kutta points lie on the exact curve, which levels off towards 49.05](../../mathematics/images/geg412-m1-skydiver.svg)

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/17-euler-heun-and-rk4-by-hand|17 — Euler, Heun and Runge–Kutta 4 by Hand]].

</details>

## Question 3

### (a) Tracking and containment
<!-- q: open id="bf41443d" marks="10" -->

For $\dfrac{\partial u}{\partial t} + 2\dfrac{\partial u}{\partial x} - 0.5\dfrac{\partial^2 u}{\partial x^2} = 0$ with $u(0, t) = u(1, t) = 0$ and $u(x, 0) = x(1 - x)$, set up an explicit scheme and discuss "tracking and containment" with $\Delta x = 0.2$ and $\Delta t = 0.001$. (10 marks)

<details><summary>Solution</summary>

**The scheme (3 marks).** Use a forward difference in time and central differences in space, then make $u_i^{j+1}$ the subject:

$$u_i^{j+1} = u_i^j - \frac{C}{2}\left(u_{i+1}^j - u_{i-1}^j\right) + r\left(u_{i+1}^j - 2u_i^j + u_{i-1}^j\right)$$

**The numbers that judge the grid (3 marks).** Here $v = 2$ and $D = 0.5$.

- Courant number: $C = \dfrac{v\,\Delta t}{\Delta x} = \dfrac{2(0.001)}{0.2} = \mathbf{0.01}$
- Diffusion number: $r = \dfrac{D\,\Delta t}{\Delta x^2} = \dfrac{0.5(0.001)}{0.04} = \mathbf{0.0125}$
- Cell Peclet number: $Pe = \dfrac{v\,\Delta x}{D} = \dfrac{2(0.2)}{0.5} = \mathbf{0.8}$

**Tracking (1 mark).** $C \le 1$, so in one step the flow crosses less than one cell. The scheme can follow what the flow carries.

**Containment (1 mark).** $r \le \tfrac12$, so errors shrink instead of growing. $Pe \le 2$ as well, so central differences don't make the answer wiggle.

**The first step (1 mark).** At the inside nodes, $u$ starts at $0.16,\ 0.24,\ 0.24,\ 0.16$. For the first one:

$$u_1^1 = 0.16 - 0.005(0.24 - 0) + 0.0125(0.24 - 0.32 + 0) = 0.1578$$

The four new values are $0.1578,\ 0.2386,\ 0.2394,\ 0.1602$. The values on the left fall faster than those on the right, because the flow carries $u$ to the right.

**The cost (1 mark).** The step is very small. To reach $t = 1$ takes $1000$ steps. The diffusion limit would allow $\Delta t = 0.04$, which is 40 times bigger.

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/19-finite-differences-for-pdes-by-hand|19 — Finite Differences for PDEs by Hand]].

</details>

### (b) Crank–Nicolson for a rod
<!-- q: open id="89af44d9" marks="10" -->

Use the Crank–Nicolson method for $\dfrac{\partial T}{\partial t} = 0.04\dfrac{\partial^2 T}{\partial x^2}$, with $T(x, 0) = 100x$ for $0 \le x \le 1$, $T(x, 0) = 100(2 - x)$ for $1 \le x \le 2$, and $T(0, t) = T(2, t) = 0$. Take $\Delta x = 0.5$ and $\Delta t = 6.25$, and march two time steps. (10 marks)

<details><summary>Solution</summary>

**The scheme (2 marks).** With $r = \dfrac{0.04\,\Delta t}{\Delta x^2}$:

$$-r\,T_{i-1}^{j+1} + (2 + 2r)\,T_i^{j+1} - r\,T_{i+1}^{j+1} = r\,T_{i-1}^j + (2 - 2r)\,T_i^j + r\,T_{i+1}^j$$

**The grid (2 marks).** $r = \dfrac{0.04(6.25)}{0.25} = 1$. The inside nodes are at $x = 0.5,\ 1,\ 1.5$ and start at $50,\ 100,\ 50$. With $r = 1$ the scheme becomes

$$-T_{i-1}^{j+1} + 4T_i^{j+1} - T_{i+1}^{j+1} = T_{i-1}^j + T_{i+1}^j$$

**Step 1 (3 marks).** The rod is the same on both sides of the middle, so $T_3 = T_1$.

- Node 1: $4T_1 - T_2 = 0 + 100 = 100$
- Node 2: $-2T_1 + 4T_2 = 50 + 50 = 100$

From node 1, $T_2 = 4T_1 - 100$. Put this into node 2:

$$\begin{aligned}
-2T_1 + 4(4T_1 - 100) &= 100 \\
14T_1 &= 500 \\
T_1 &= \mathbf{35.714} \\
T_2 &= 4(35.714286) - 100 = \mathbf{42.857}
\end{aligned}$$

**Step 2 (3 marks).** Use the new values on the right.

- Node 1: $4T_1 - T_2 = 42.857143$
- Node 2: $-2T_1 + 4T_2 = 2(35.714286) = 71.428571$

So $14T_1 = 71.428571 + 4(42.857143) = 242.857143$, which gives $T_1 = \mathbf{17.347}$ and $T_2 = \mathbf{26.531}$.

![The rod's temperature at the start is a tent, 50, 100, 50. After one Crank–Nicolson step it is 35.7, 42.9, 35.7, and after two it is 17.3, 26.5, 17.3](../../mathematics/images/geg412-m1-rod.svg)

An explicit scheme would be unstable here, because it needs $r \le \tfrac12$. Crank–Nicolson stays stable at any $r$.

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/19-finite-differences-for-pdes-by-hand|19 — Finite Differences for PDEs by Hand]].

</details>

## About this mock exam

These are the questions of the 2025/2026 paper, taken from a photograph of it, so the wording is close but not exact. In Question 3(a) the numbers $2$ and $0.5$ are the best reading of a line that was hard to see. In Question 3(b) the step sizes could not be read, so we chose them. The split of marks between the parts is ours, and so are the worked answers. The interval in Question 1(b) is the one printed on the paper. Every number is checked in `scripts/diagrams/geg412_mocks.py`, which also draws the pictures.
