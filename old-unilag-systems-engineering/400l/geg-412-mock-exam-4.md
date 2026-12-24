---
id: 363272cb-13ba-581a-9380-90da15d02281
kind: exam
minutes: 120
---

# GEG 412 Mock Exam 4

This is a second full practice paper in the format of the 2025/2026 GEG 412 (Numerical Methods in Engineering) exam, with new questions. Take it last. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **all 3 questions**. Each question carries 20 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 40 minutes a question. Carry six significant figures and round only the final answer. Show your working: most of the marks are in the steps. Worked answers open after you submit; mark your working against them honestly.

## Question 1

### (a) Fixed-point iteration and Aitken
<!-- q: open id="73676d1d" marks="8" -->

The equation $e^x - x - 3 = 0$ has a root near $x = 1.5$. (i) It can be rearranged as $x = e^x - 3$ or as $x = \ln(x + 3)$. Show which one will converge. (ii) Do three iterations of the good one from $x_0 = 1$. (iii) Apply Aitken's acceleration to $x_1$, $x_2$ and $x_3$. (8 marks)

<details><summary>Solution</summary>

**(i) The test (3 marks).** The iteration $x = g(x)$ converges if $|g'(x)| < 1$ near the root.

- $g(x) = e^x - 3$ has $g'(x) = e^x$, and $g'(1.5) = 4.48$. This is bigger than $1$, so it **runs away**.
- $g(x) = \ln(x + 3)$ has $g'(x) = \dfrac{1}{x + 3}$, and $g'(1.5) = 0.222$. This is smaller than $1$, so it **converges**.

**(ii) Three iterations (3 marks).**

- $x_1 = \ln(1 + 3) = 1.386294$
- $x_2 = \ln(1.386294 + 3) = 1.478485$
- $x_3 = \ln(1.478485 + 3) = 1.499285$

**(iii) Aitken (2 marks).**

$$\hat{x} = x_3 - \frac{(x_3 - x_2)^2}{x_3 - 2x_2 + x_1} = 1.499285 - \frac{(0.020800)^2}{-0.071390} = \mathbf{1.505345}$$

The true root is $1.505241$. The error of $x_3$ was $0.0060$, and Aitken cut it to $0.0001$.

![The iteration x = ln(x + 3) drawn as stairs. Starting at 1, each step climbs between the curve and the line y = x, through 1.386, 1.478 and 1.499, towards the crossing at 1.505](../../mathematics/images/geg412-m4-stairs.svg)

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/06-fixed-point-aitken-and-systems|06 — Fixed-Point Iteration, Aitken's Acceleration and Newton for Systems]].

</details>

### (b) Two curves
<!-- q: open id="36335daa" marks="7" -->

A circular pipe $x^2 + y^2 = 4$ meets a parabolic channel $y = x^2 - 1$. Starting from $(1.5, 1.3)$, do one step of the multi-variable Newton–Raphson method to find where they cross. Then check your answer in both equations. (7 marks)

<details><summary>Solution</summary>

**Write both as "equals zero" (1 mark).** $f = x^2 + y^2 - 4$ and $g = x^2 - y - 1$.

**The Jacobian (2 marks).** This is the table of slopes, with one row for each equation:

$$J = \begin{pmatrix} 2x & 2y \\ 2x & -1 \end{pmatrix} = \begin{pmatrix} 3 & 2.6 \\ 3 & -1 \end{pmatrix}, \qquad \det J = 3(-1) - 2.6(3) = -10.8$$

**The values at the start (1 mark).** $f = 2.25 + 1.69 - 4 = -0.06$ and $g = 2.25 - 1.3 - 1 = -0.05$.

**The step (2 marks).** Solve $J\begin{pmatrix} \Delta x \\ \Delta y \end{pmatrix} = \begin{pmatrix} 0.06 \\ 0.05 \end{pmatrix}$ with Cramer's rule:

$$\Delta x = \frac{0.06(-1) - 2.6(0.05)}{-10.8} = 0.017593, \qquad \Delta y = \frac{3(0.05) - 3(0.06)}{-10.8} = 0.002778$$

The new point is $\mathbf{(1.517593,\ 1.302778)}$.

**Check (1 mark).** Now $f = 0.00032$ and $g = 0.00031$, both almost zero. The exact crossing is $(1.517490,\ 1.302776)$.

![The circle of radius 2 and the parabola y = x squared minus 1 cross at about (1.517, 1.303). One Newton step moves the starting point (1.5, 1.3) almost exactly onto the crossing](../../mathematics/images/geg412-m4-curves.svg)

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/06-fixed-point-aitken-and-systems|06 — Fixed-Point Iteration, Aitken's Acceleration and Newton for Systems]].

</details>

### (c) Difference operators
<!-- q: open id="0314829b" marks="5" -->

(i) Use $\Delta = E - 1$ and $\nabla = 1 - E^{-1}$ to show that $\Delta = E\nabla$. (ii) A table of a cubic polynomial at equal steps reads $2,\ 2,\ ?,\ 26,\ 62$. Find the missing value. (5 marks)

<details><summary>Solution</summary>

**(i) (2 marks)** Put in the definition of $\nabla$ and multiply out:

$$E\nabla = E(1 - E^{-1}) = E - 1 = \Delta$$

In words: stepping forward one place and then looking back is the same as looking forward from where you were.

**(ii) (3 marks)** For a cubic, the fourth difference is zero. Since $\Delta^4 = (E - 1)^4$:

$$\begin{aligned}
f_4 - 4f_3 + 6f_2 - 4f_1 + f_0 &= 0 \\
62 - 4(26) + 6f_2 - 4(2) + 2 &= 0 \\
6f_2 - 48 &= 0 \\
f_2 &= \mathbf{8}
\end{aligned}$$

**Check:** the first differences are $0, 6, 18, 36$, the second are $6, 12, 18$ and the third are $6, 6$. The third differences are equal, as they should be for a cubic.

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/10-finite-difference-operators|10 — Finite Difference Operators]].

</details>

## Question 2

### (a) Jacobi and Gauss–Seidel
<!-- q: open id="84655163" marks="9" -->

(i) Rearrange these equations so that an iterative method is sure to converge, and say why:

$$\begin{aligned} x - 7y + 2z &= -4 \\ 2x + y + 9z &= 12 \\ 8x + y - z &= 8 \end{aligned}$$

(ii) From zero, do two iterations of the Jacobi method. (iii) From zero, do two iterations of the Gauss–Seidel method. (iv) The exact answer is $x = y = z = 1$. Which method is closer? (9 marks)

<details><summary>Solution</summary>

**(i) (2 marks)** Put the biggest number of each row on the diagonal, so the third equation goes first:

$$\begin{aligned} 8x + y - z &= 8 \\ x - 7y + 2z &= -4 \\ 2x + y + 9z &= 12 \end{aligned}$$

Now $8 > 1 + 1$, $7 > 1 + 2$ and $9 > 2 + 1$. The system is **diagonally dominant**, so both methods converge.

**The formulas (1 mark).**

$$x = \frac{8 - y + z}{8}, \qquad y = \frac{4 + x + 2z}{7}, \qquad z = \frac{12 - 2x - y}{9}$$

**(ii) Jacobi (2 marks).** Use only the values from the iteration before.

| Iteration | $x$ | $y$ | $z$ |
| :--- | :--- | :--- | :--- |
| 1 | 1 | 0.571429 | 1.333333 |
| 2 | 1.095238 | 1.095238 | 1.047619 |

**(iii) Gauss–Seidel (3 marks).** Use each new value as soon as you have it.

| Iteration | $x$ | $y$ | $z$ |
| :--- | :--- | :--- | :--- |
| 1 | 1 | 0.714286 | 1.031746 |
| 2 | 1.039683 | 1.014739 | 0.989544 |

For example, in iteration 1, $y = \dfrac{4 + 1 + 0}{7} = 0.714286$ already uses the new $x = 1$.

**(iv) (1 mark)** **Gauss–Seidel** is closer. Its biggest error is $0.040$, and Jacobi's is $0.095$.

![The biggest error after each iteration. Jacobi goes 1, 0.43, 0.095. Gauss–Seidel goes 1, 0.29, 0.040, so it is lower each time](../../mathematics/images/geg412-m4-iterations.svg)

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-1|07 — Linear Systems 1: LU, Pivoting and Cholesky]], [[mathematics/07-applied-and-computational/01-numerical-methods/08-elimination-and-iterative-solvers|08 — Linear Systems by Hand: Elimination with Pivoting, Jacobi and Gauss–Seidel]].

</details>

### (b) Improved Euler
<!-- q: open id="82cdb24f" marks="6" -->

Use the improved Euler method with $h = 0.2$ to find $y(0.4)$ for $y' = y - t^2$, $y(0) = 1$. The exact solution is $y = t^2 + 2t + 2 - e^t$. Find the error. (6 marks)

<details><summary>Solution</summary>

**Formula (1 mark).** Guess with Euler, then average the slopes at the two ends:

$$y^* = y_n + h\,f(t_n, y_n), \qquad y_{n+1} = y_n + \frac{h}{2}\big[f(t_n, y_n) + f(t_{n+1}, y^*)\big]$$

**Step 1, to $t = 0.2$ (2 marks).**

- Slope at the start: $1 - 0 = 1$, so $y^* = 1 + 0.2(1) = 1.2$
- Slope at the end: $1.2 - 0.04 = 1.16$
- $y(0.2) = 1 + 0.1(1 + 1.16) = 1.216$

**Step 2, to $t = 0.4$ (2 marks).**

- Slope at the start: $1.216 - 0.04 = 1.176$, so $y^* = 1.216 + 0.2(1.176) = 1.4512$
- Slope at the end: $1.4512 - 0.16 = 1.2912$
- $y(0.4) = 1.216 + 0.1(1.176 + 1.2912) = \mathbf{1.46272}$

**Error (1 mark).** The exact value is $0.16 + 0.8 + 2 - e^{0.4} = 1.468175$, so the error is $\mathbf{0.0055}$.

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/17-euler-heun-and-rk4-by-hand|17 — Euler, Heun and Runge–Kutta 4 by Hand]].

</details>

### (c) A tap
<!-- q: open id="dd83f0bf" marks="5" -->

A tap gives $12$ litres a minute when opened $1$ turn, $20$ at $2$ turns and $30$ at $4$ turns. Use Lagrange interpolation to estimate the flow at $3$ turns. (5 marks)

<details><summary>Solution</summary>

**Formula (1 mark).** $f(x) = L_0f_0 + L_1f_1 + L_2f_2$, where each weight $L$ is $1$ at its own point and $0$ at the others.

**The weights at $x = 3$ (3 marks, 1 each).**

$$\begin{aligned}
L_0 &= \frac{(3 - 2)(3 - 4)}{(1 - 2)(1 - 4)} = \frac{-1}{3} \\
L_1 &= \frac{(3 - 1)(3 - 4)}{(2 - 1)(2 - 4)} = \frac{-2}{-2} = 1 \\
L_2 &= \frac{(3 - 1)(3 - 2)}{(4 - 1)(4 - 2)} = \frac{2}{6} = \frac13
\end{aligned}$$

They add to $1$, which is a quick check.

**The flow (1 mark).** $f(3) = -\tfrac13(12) + 1(20) + \tfrac13(30) = -4 + 20 + 10 = \mathbf{26}$ litres a minute.

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-1|12 — Interpolation and Approximation 1: Polynomials Through Points]], [[mathematics/07-applied-and-computational/01-numerical-methods/13-lagrange-interpolation-by-hand|13 — Lagrange Interpolation by Hand]].

</details>

## Question 3

### (a) Pollution in a canal
<!-- q: open id="644421ae" marks="7" -->

Waste is carried along a canal at $v = 0.4$ m/s while it spreads with $D = 0.02$ m²/s, so $u_t + vu_x = Du_{xx}$. Three grids are suggested for an explicit scheme with central differences in space:

| Grid | $\Delta x$ (m) | $\Delta t$ (s) |
| :--- | :--- | :--- |
| A | 0.2 | 0.2 |
| B | 0.05 | 0.1 |
| C | 0.1 | 0.2 |

Find the Courant, diffusion and cell Peclet numbers for each grid, and say which grid to use. How could you make grid A usable? (7 marks)

<details><summary>Solution</summary>

**Formulas (1 mark).** $C = \dfrac{v\,\Delta t}{\Delta x}$, $r = \dfrac{D\,\Delta t}{\Delta x^2}$ and $Pe = \dfrac{v\,\Delta x}{D}$. You need $C \le 1$, $r \le \tfrac12$ and $Pe \le 2$.

**The numbers (3 marks, 1 for each grid).**

| Grid | $C$ | $r$ | $Pe$ | Verdict |
| :--- | :--- | :--- | :--- | :--- |
| A | 0.4 | 0.1 | 4 | $Pe$ is too big, so the answer wiggles |
| B | 0.8 | 0.8 | 1 | $r$ is too big, so it is unstable |
| C | 0.8 | 0.4 | 2 | passes all three |

**The choice (1 mark).** Use **grid C**.

**Fixing grid A (2 marks).** Use an **upwind** difference for the flow term, $u_x \approx \dfrac{u_i - u_{i-1}}{\Delta x}$, which looks only at where the water is coming from. The wiggles go. The price is some extra smearing, because the upwind difference is only first-order accurate.

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/19-finite-differences-for-pdes-by-hand|19 — Finite Differences for PDEs by Hand]].

</details>

### (b) Crank–Nicolson with a big step
<!-- q: open id="38268347" marks="8" -->

A rod $0.4$ m long has $\alpha = 1 \times 10^{-4}$ m²/s and both ends at $0$ °C. At $x = 0.1,\ 0.2,\ 0.3$ m its temperature starts at $60,\ 80,\ 60$ °C. (i) Use one Crank–Nicolson step with $\Delta t = 100$ s to find the new temperatures. (ii) Show what the explicit scheme gives after three steps of the same size, and explain what went wrong. (8 marks)

<details><summary>Solution</summary>

**The grid (1 mark).** $r = \dfrac{\alpha\,\Delta t}{\Delta x^2} = \dfrac{10^{-4}(100)}{0.01} = 1$.

**(i) Crank–Nicolson (4 marks).** With $r = 1$ the scheme is

$$-u_{i-1}^{j+1} + 4u_i^{j+1} - u_{i+1}^{j+1} = u_{i-1}^j + u_{i+1}^j$$

The rod is the same on both sides of the middle, so $u_3 = u_1$.

- Node 1: $4u_1 - u_2 = 0 + 80 = 80$
- Node 2: $-2u_1 + 4u_2 = 60 + 60 = 120$

From node 1, $u_2 = 4u_1 - 80$. Then:

$$\begin{aligned}
-2u_1 + 4(4u_1 - 80) &= 120 \\
14u_1 &= 440 \\
u_1 &= \mathbf{31.43} \text{ °C} \\
u_2 &= 4(31.428571) - 80 = \mathbf{45.71} \text{ °C}
\end{aligned}$$

**(ii) The explicit scheme (3 marks).** With $r = 1$ it becomes $u_i^{j+1} = u_{i-1}^j - u_i^j + u_{i+1}^j$.

| Step | $u_1$ | $u_2$ | $u_3$ |
| :--- | :--- | :--- | :--- |
| 0 | 60 | 80 | 60 |
| 1 | 20 | 40 | 20 |
| 2 | 20 | 0 | 20 |
| 3 | −20 | 40 | −20 |

The rod can't fall below $0$ °C when its ends are at $0$ °C and it started warm, so this is nonsense. The explicit scheme is stable only for $r \le \tfrac12$. At $r = 1$ the middle weight, $1 - 2r = -1$, is negative, so errors flip sign and grow. Crank–Nicolson is stable at any $r$.

![The middle of the rod over three steps of 100 seconds. Crank–Nicolson falls smoothly, 80, 45.7, 24.5, 13.5. The explicit scheme jumps 80, 40, 0, 40](../../mathematics/images/geg412-m4-rod.svg)

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/19-finite-differences-for-pdes-by-hand|19 — Finite Differences for PDEs by Hand]].

</details>

### (c) Finite differences or finite elements
<!-- q: open id="32bc88c1" marks="5" -->

An engineer must find the stress in a steel plate with a round hole in it. (i) Would you use finite differences or finite elements? Give two reasons. (ii) Finite elements start from the weak form. Derive it for $-u'' = f$ on $[0, 1]$ with $u(0) = u(1) = 0$. (5 marks)

<details><summary>Solution</summary>

**(i) (2 marks, 1 for each reason)** Use **finite elements**. Any two of these:

- The elements can be triangles of any size, so they fit round the hole. A finite difference grid is made of squares and cuts the hole into steps.
- You can use small elements near the hole, where the stress changes fast, and big ones elsewhere.
- Conditions on the edges of the plate fit in naturally.
- There is good theory for estimating the error.

**(ii) (3 marks)** Multiply by a test function $v$ that is zero at both ends, and integrate:

$$-\int_0^1 u''\,v\,dx = \int_0^1 f\,v\,dx$$

Integrate the left side by parts:

$$-\big[u'\,v\big]_0^1 + \int_0^1 u'\,v'\,dx = \int_0^1 f\,v\,dx$$

The bracket is zero, because $v(0) = v(1) = 0$. What is left is the weak form:

$$\int_0^1 u'\,v'\,dx = \int_0^1 f\,v\,dx$$

It needs only first derivatives, so $u$ can be built from straight-line pieces.

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/18-partial-differential-equations-2|18 — Partial Differential Equations 2: Finite Volumes, Finite Elements and Checking]].

</details>

## About this mock exam

The format (2 hours, answer all three questions, 20 marks each) follows the 2023/2024 and 2025/2026 papers. The questions are ours. Between them, Mocks 3 and 4 test every topic in the GEG 412 outline. Every number is checked in `scripts/diagrams/geg412_mocks.py`, which also draws the pictures.
