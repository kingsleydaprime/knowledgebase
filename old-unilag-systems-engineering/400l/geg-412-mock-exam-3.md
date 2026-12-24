---
id: 448f77dc-def3-5779-96cb-35ecbcca90e6
kind: exam
minutes: 120
---

# GEG 412 Mock Exam 3

This is a full practice paper in the format of the 2025/2026 GEG 412 (Numerical Methods in Engineering) exam, with new questions. Take it after Mocks 1 and 2. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **all 3 questions**. Each question carries 20 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 40 minutes a question. Carry six significant figures and round only the final answer. Show your working: most of the marks are in the steps. Worked answers open after you submit; mark your working against them honestly.

## Question 1

### (a) Errors, conditioning and stability
<!-- q: open id="f20cb3ef" marks="5" -->

(i) What is the difference between an ill-conditioned problem and an unstable method? (ii) A method has an error of $0.0480$ with step $h = 0.2$ and $0.0121$ with step $h = 0.1$. Find its order of accuracy. (5 marks)

<details><summary>Solution</summary>

**(i) (2 marks)** An **ill-conditioned problem** turns a small change in the input into a big change in the answer, whichever method you use. An **unstable method** adds growing errors of its own, even when the problem is a good one. You can replace a bad method, but you can't replace the problem.

**(ii) (3 marks)** The error behaves like $Ch^p$. Divide one error by the other, and $C$ cancels:

$$\begin{aligned}
\frac{0.0480}{0.0121} &= \left(\frac{0.2}{0.1}\right)^p \\
3.966942 &= 2^p \\
p &= \frac{\ln 3.966942}{\ln 2} = 1.988 \approx \mathbf{2}
\end{aligned}$$

The method is second order: halving the step cuts the error to about a quarter.

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/02-why-numerical-methods-2|02 — Why Numerical Methods 2: Conditioning, Stability and Order]].

</details>

### (b) A four-method relay
<!-- q: open id="c28a9b48" marks="9" -->

Find the root of $f(x) = e^x + x - 4$ on $[0.5, 1.5]$ in four approximations, using bisection, regula falsi, the secant and Newton–Raphson once each, in that order. Quote the size of the last step as your error limit. (9 marks)

<details><summary>Solution</summary>

**Check the interval (1 mark).** $f(0.5) = -1.851279$ and $f(1.5) = 1.981689$. The sign changes, so there is a root inside.

**Bisection (1 mark).** $x_1 = \dfrac{0.5 + 1.5}{2} = 1$, and $f(1) = -0.281718$. The root is now in $[1, 1.5]$.

**Regula falsi on $[1, 1.5]$ (2 marks).**

$$x_2 = \frac{1(1.981689) - 1.5(-0.281718)}{1.981689 - (-0.281718)} = 1.062233, \qquad f(x_2) = -0.044943$$

**The secant through $x_1$ and $x_2$ (2 marks).**

$$x_3 = 1.062233 - \frac{-0.044943(1.062233 - 1)}{-0.044943 - (-0.281718)} = 1.074046, \qquad f(x_3) = 0.001244$$

**Newton–Raphson (2 marks).** $f'(x) = e^x + 1$, so $f'(1.074046) = 3.927198$.

$$x_4 = 1.074046 - \frac{0.001244}{3.927198} = \mathbf{1.073729}$$

**Error limit (1 mark).** $|x_4 - x_3| = 0.00032$. The true root is $1.073729$, so the real error is far smaller still.

![Distance from the root after each method, on a scale where each line is ten times smaller: bisection 0.074, regula falsi 0.011, the secant 0.00032 and Newton 0.00000004](../../mathematics/images/geg412-m3-relay.svg)

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/05-root-finding-by-hand|05 — Root Finding by Hand: Bisection, Regula Falsi, Newton and Secant]].

</details>

### (c) A cold room
<!-- q: open id="9fcf17ab" marks="6" -->

A cold room in Mile 12 market is switched on. Its temperature is $30$ °C at $0$ hours, $22$ °C at $2$ hours, $13$ °C at $5$ hours and $11.4$ °C at $6$ hours. Use Newton's divided-difference formula with all four points to estimate the temperature at $3$ hours. (6 marks)

<details><summary>Solution</summary>

**The table (3 marks, 1 for each column of differences).**

| $t$ | $T$ | first | second | third |
| :--- | :--- | :--- | :--- | :--- |
| 0 | 30 | | | |
| 2 | 22 | −4 | | |
| 5 | 13 | −3 | 0.2 | |
| 6 | 11.4 | −1.6 | 0.35 | 0.025 |

For example, the first second difference is $\dfrac{-3 - (-4)}{5 - 0} = 0.2$, and the third difference is $\dfrac{0.35 - 0.2}{6 - 0} = 0.025$.

**Formula (1 mark).** Use the top number of each column:

$$T(t) = 30 - 4t + 0.2t(t - 2) + 0.025t(t - 2)(t - 5)$$

**Put in $t = 3$ (2 marks).**

$$\begin{aligned}
T(3) &= 30 - 4(3) + 0.2(3)(1) + 0.025(3)(1)(-2) \\
&= 30 - 12 + 0.6 - 0.15 \\
&= \mathbf{18.45} \text{ °C}
\end{aligned}$$

![The cold room's four readings, 30, 22, 13 and 11.4 degrees, with the smooth curve through them. At 3 hours the curve reads 18.45 degrees](../../mathematics/images/geg412-m3-coldroom.svg)

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/14-newtons-divided-difference-interpolation|14 — Newton's Divided-Difference Interpolation]].

</details>

## Question 2

### (a) Elimination with partial pivoting
<!-- q: open id="4be429c6" marks="7" -->

Use Gaussian elimination with partial pivoting to solve

$$\begin{aligned} x + 2y + 3z &= 14 \\ 4x + 2y - z &= 5 \\ 2x - 6y + 2z &= -4 \end{aligned}$$

Say each time which rows you swap, and why. (7 marks)

<details><summary>Solution</summary>

**Column 1 (3 marks).** The biggest number in column 1 is $4$, so swap rows 1 and 2. Then do $R_2 - 0.25R_1$ and $R_3 - 0.5R_1$:

$$\left(\begin{array}{ccc|c} 4 & 2 & -1 & 5 \\ 1 & 2 & 3 & 14 \\ 2 & -6 & 2 & -4 \end{array}\right) \to \left(\begin{array}{ccc|c} 4 & 2 & -1 & 5 \\ 0 & 1.5 & 3.25 & 12.75 \\ 0 & -7 & 2.5 & -6.5 \end{array}\right)$$

**Column 2 (2 marks).** Ignore the sign: $7$ is bigger than $1.5$, so swap rows 2 and 3. The multiplier is $1.5/(-7) = -0.214286$, so add $0.214286$ times the new row 2 to row 3:

$$\left(\begin{array}{ccc|c} 4 & 2 & -1 & 5 \\ 0 & -7 & 2.5 & -6.5 \\ 0 & 0 & 3.785714 & 11.357143 \end{array}\right)$$

**Work back up (2 marks).**

- $z = \dfrac{11.357143}{3.785714} = \mathbf{3}$
- $y = \dfrac{-6.5 - 2.5(3)}{-7} = \mathbf{2}$
- $x = \dfrac{5 - 2(2) + 3}{4} = \mathbf{1}$

**Check** in the first equation: $1 + 2(2) + 3(3) = 14$.

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/08-elimination-and-iterative-solvers|08 — Linear Systems by Hand: Elimination with Pivoting, Jacobi and Gauss–Seidel]].

</details>

### (b) The biggest eigenvalue
<!-- q: open id="2fe22cd1" marks="6" -->

Two floors of a building sway according to the matrix $A = \begin{pmatrix} 5 & 2 \\ 2 & 2 \end{pmatrix}$. Starting from $\mathbf{v}_0 = (1, 0)$, use two steps of the power method to estimate the biggest eigenvalue, using the Rayleigh quotient $\lambda \approx \dfrac{\mathbf{v}^T A\mathbf{v}}{\mathbf{v}^T\mathbf{v}}$ after each step. Then find the exact eigenvalues and comment. (6 marks)

<details><summary>Solution</summary>

The power method multiplies by $A$ again and again. Each time, the vector turns closer to the eigenvector of the biggest eigenvalue.

**Step 1 (2 marks).** $\mathbf{v}_1 = A\mathbf{v}_0 = (5, 2)$ and $A\mathbf{v}_1 = (29, 14)$.

$$\lambda \approx \frac{5(29) + 2(14)}{5^2 + 2^2} = \frac{173}{29} = 5.965517$$

**Step 2 (2 marks).** $\mathbf{v}_2 = (29, 14)$ and $A\mathbf{v}_2 = (173, 86)$.

$$\lambda \approx \frac{29(173) + 14(86)}{29^2 + 14^2} = \frac{6221}{1037} = \mathbf{5.999036}$$

**Exact (1 mark).** $\lambda^2 - 7\lambda + 6 = 0$, so $\lambda = \mathbf{6}$ and $\mathbf{1}$.

**Comment (1 mark).** Two steps are already within $0.001$ of $6$. It is this fast because the other eigenvalue is six times smaller, so its share of the vector shrinks by a factor of $6$ at every step.

![The vector turns from 0 degrees to 21.8 and then 25.8 degrees, almost onto the eigenvector at 26.6 degrees](../../mathematics/images/geg412-m3-power.svg)

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/09-eigenvalues-1|09 — Eigenvalues 1: the Power Method and the QR Algorithm]].

</details>

### (c) Filling a tank
<!-- q: open id="44b8797f" marks="7" -->

Water runs into a leaking tank, and its depth $y$ (in metres) obeys $\dfrac{dy}{dt} = 2 - 0.5y$, with $y(0) = 1$ and $t$ in hours. Estimate the depth after half an hour with one step of (i) Euler's method and (ii) the fourth-order Runge–Kutta method. (iii) The exact depth is $4 - 3e^{-0.5t}$. Compare the two errors. (7 marks)

<details><summary>Solution</summary>

**(i) Euler (1 mark).** $y(0.5) = 1 + 0.5(2 - 0.5) = \mathbf{1.75}$ m.

**(ii) Runge–Kutta (4 marks).** With $h = 0.5$, half a step is $0.25$.

- $k_1 = 2 - 0.5(1) = 1.5$
- $k_2 = 2 - 0.5(1 + 0.25 \times 1.5) = 1.3125$
- $k_3 = 2 - 0.5(1 + 0.25 \times 1.3125) = 1.335938$
- $k_4 = 2 - 0.5(1 + 0.5 \times 1.335938) = 1.166016$

$$y(0.5) = 1 + \frac{0.5}{6}\big[1.5 + 2(1.3125) + 2(1.335938) + 1.166016\big] = \mathbf{1.663574} \text{ m}$$

**(iii) Errors (2 marks).** The exact depth is $4 - 3e^{-0.25} = 1.663598$ m.

- Euler is wrong by $0.0864$ m, about 9 cm.
- Runge–Kutta is wrong by $0.000023$ m, much less than a millimetre.

Runge–Kutta did four times the work and was thousands of times more accurate.

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/17-euler-heun-and-rk4-by-hand|17 — Euler, Heun and Runge–Kutta 4 by Hand]].

</details>

## Question 3

### (a) Three equations and three boundaries
<!-- q: open id="4d2cac0d" marks="6" -->

(i) Say whether each equation is elliptic, parabolic or hyperbolic: $2u_{xx} + 3u_{xy} + u_{yy} = 0$; $u_{xx} + 6u_{xy} + 9u_{yy} = 0$; $4u_{xx} + 2u_{xy} + u_{yy} = 0$. (ii) A metal rod can have an end held at $0$ °C, an end wrapped in foam, or an end losing heat to moving air. Name the type of boundary condition in each case. (6 marks)

<details><summary>Solution</summary>

**(i) (3 marks, 1 each)** Work out $b^2 - 4ac$, where $a$, $b$ and $c$ are the numbers in front of $u_{xx}$, $u_{xy}$ and $u_{yy}$.

- $3^2 - 4(2)(1) = 1$, which is above zero: **hyperbolic**.
- $6^2 - 4(1)(9) = 0$: **parabolic**.
- $2^2 - 4(4)(1) = -12$, which is below zero: **elliptic**.

**(ii) (3 marks, 1 each)**

- Held at $0$ °C: **Dirichlet**, because the value itself is given.
- Wrapped in foam: **Neumann**, because no heat passes, so the slope $\partial u/\partial x = 0$ is given.
- Losing heat to moving air: **Robin**, because the slope depends on the temperature at that end.

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/18-partial-differential-equations-1|18 — Partial Differential Equations 1: Classifying and Finite Differences]], [[mathematics/07-applied-and-computational/01-numerical-methods/19-finite-differences-for-pdes-by-hand|19 — Finite Differences for PDEs by Hand]].

</details>

### (b) A cooling rod
<!-- q: open id="ce5a24c9" marks="8" -->

A rod $0.5$ m long obeys $\dfrac{\partial u}{\partial t} = \alpha\dfrac{\partial^2 u}{\partial x^2}$ with $\alpha = 1 \times 10^{-4}$ m²/s. Both ends are kept at $0$ °C. At the inside nodes $x = 0.1,\ 0.2,\ 0.3,\ 0.4$ m the temperature starts at $30,\ 60,\ 90,\ 60$ °C. Use the explicit finite difference method with $\Delta t = 40$ s to find the temperatures after $80$ s. What is the biggest time step you could use safely? (8 marks)

<details><summary>Solution</summary>

**Formula (2 marks).** With $r = \dfrac{\alpha\,\Delta t}{\Delta x^2}$:

$$u_i^{j+1} = r\,u_{i-1}^j + (1 - 2r)\,u_i^j + r\,u_{i+1}^j$$

$$r = \frac{10^{-4}(40)}{0.1^2} = 0.4$$

So each new value is $0.4$ of the left neighbour, $0.2$ of itself and $0.4$ of the right neighbour.

**After 40 s (2 marks).**

- $u_1 = 0.4(0) + 0.2(30) + 0.4(60) = 30$
- $u_2 = 0.4(30) + 0.2(60) + 0.4(90) = 60$
- $u_3 = 0.4(60) + 0.2(90) + 0.4(60) = 66$
- $u_4 = 0.4(90) + 0.2(60) + 0.4(0) = 48$

**After 80 s (2 marks).**

- $u_1 = 0.4(0) + 0.2(30) + 0.4(60) = \mathbf{30}$
- $u_2 = 0.4(30) + 0.2(60) + 0.4(66) = \mathbf{50.4}$
- $u_3 = 0.4(60) + 0.2(66) + 0.4(48) = \mathbf{56.4}$
- $u_4 = 0.4(66) + 0.2(48) + 0.4(0) = \mathbf{36}$

**The biggest safe step (2 marks).** The method is stable only if $r \le \tfrac12$:

$$\Delta t \le \frac{\Delta x^2}{2\alpha} = \frac{0.01}{2 \times 10^{-4}} = \mathbf{50} \text{ s}$$

![The rod's temperature along its length: 30, 60, 90, 60 at the start, 30, 60, 66, 48 after 40 seconds and 30, 50.4, 56.4, 36 after 80 seconds. The peak flattens first](../../mathematics/images/geg412-m3-rod.svg)

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/19-finite-differences-for-pdes-by-hand|19 — Finite Differences for PDEs by Hand]].

</details>

### (c) Finite elements by hand
<!-- q: open id="1a01829c" marks="6" -->

Solve $-u'' = 6$ on $[0, 1]$ with $u(0) = u(1) = 0$, using the finite element method with three equal straight-line elements. Compare your answer at $x = \tfrac13$ with the exact solution $u = 3x(1 - x)$. (6 marks)

<details><summary>Solution</summary>

**Set up (2 marks).** Each element has width $h = \tfrac13$, so there are two unknowns: $u_1$ at $x = \tfrac13$ and $u_2$ at $x = \tfrac23$. For equal elements the numbers are

$$K_{ii} = \frac{2}{h} = 6, \qquad K_{12} = K_{21} = -\frac{1}{h} = -3, \qquad f_i = 6h = 2$$

**The system (1 mark).**

$$\begin{pmatrix} 6 & -3 \\ -3 & 6 \end{pmatrix}\begin{pmatrix} u_1 \\ u_2 \end{pmatrix} = \begin{pmatrix} 2 \\ 2 \end{pmatrix}$$

**Solve (2 marks).** Both rows look the same with $u_1$ and $u_2$ swapped, so $u_1 = u_2$. Then $6u_1 - 3u_1 = 2$, so $u_1 = u_2 = \mathbf{0.6667}$.

**Compare (1 mark).** The exact value is $3 \times \tfrac13 \times \tfrac23 = 0.6667$, the same. The nodes are exact, but between them the straight lines cut the corner: at $x = 0.5$ the elements give $0.6667$ and the exact value is $0.75$.

![Three straight-line elements joining 0, 0.667, 0.667 and 0 under the exact curve. They meet the curve at every node, but at the middle the curve reaches 0.75 and the elements only 0.667](../../mathematics/images/geg412-m3-elements.svg)

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/18-partial-differential-equations-2|18 — Partial Differential Equations 2: Finite Volumes, Finite Elements and Checking]].

</details>

## About this mock exam

The format (2 hours, answer all three questions, 20 marks each) follows the 2023/2024 and 2025/2026 papers. The questions are ours. Between them, Mocks 3 and 4 test every topic in the GEG 412 outline, including eigenvalues, finite elements and multi-variable Newton–Raphson, which those two papers left out. Every number is checked in `scripts/diagrams/geg412_mocks.py`, which also draws the pictures.
