---
id: b7b7bae1-150c-5229-9d44-9d39f0df9f04
kind: exam
minutes: 120
---

# GEG 412 Mock Exam 2

This is the real 2023/2024 exam paper, sat when the course was called GEG 402. Take it after Mock 1. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **all 3 questions**. Each question carries 20 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 40 minutes a question. Carry six significant figures and round only the final answer. Show your working: most of the marks are in the steps. Worked answers open after you submit; mark your working against them honestly.

## Question 1

In a competition like the $4 \times 400$ m relay race, four numerical algorithms are selected and organised to obtain the fastest and best estimate of the root of $f(x) = xe^x - 2$ on $I = [0, 1.5]$ in four approximations.

### (a) Picking the team
<!-- q: open id="3deb95bd" marks="6" -->

As the team's technical adviser, select four numerical methods and put them in the best order to win. Explain each choice very briefly. Each algorithm will compute one estimate. (6 marks)

<details><summary>Solution</summary>

**The order and the reasons (1 mark each):**

1. **Bisection** runs first. It only needs a sign change, so it can't fail.
2. **Regula falsi** runs second. It still keeps the root trapped, and it usually jumps closer than bisection.
3. **The secant** runs third. It is fast, and it needs no derivative, only the last two estimates.
4. **Newton–Raphson** runs last. It is the fastest of all when it starts close to the root, and by now the others have brought it close.

**The idea behind the order (2 marks).** Safe methods go first, while you are far from the root. Fast methods go last, once you are near it. If Newton ran first from a poor start, it could be thrown far away.

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/05-root-finding-by-hand|05 — Root Finding by Hand: Bisection, Regula Falsi, Newton and Secant]].

</details>

### (b) Running the race
<!-- q: open id="fbc94d44" marks="9" -->

Compute your final approximation and quantify the error. (9 marks)

<details><summary>Solution</summary>

**Check the interval (1 mark).** $f(0) = -2$ and $f(1.5) = 1.5e^{1.5} - 2 = 4.722534$. The sign changes, so there is a root inside.

**Runner 1, bisection (1 mark).** $x_1 = \dfrac{0 + 1.5}{2} = 0.75$, and $f(0.75) = -0.412250$. The sign now changes between $0.75$ and $1.5$.

**Runner 2, regula falsi on $[0.75, 1.5]$ (2 marks).**

$$x_2 = \frac{0.75(4.722534) - 1.5(-0.412250)}{4.722534 - (-0.412250)} = 0.810214, \qquad f(x_2) = -0.178322$$

**Runner 3, the secant through $x_1$ and $x_2$ (2 marks).**

$$x_3 = 0.810214 - \frac{-0.178322(0.810214 - 0.75)}{-0.178322 - (-0.412250)} = 0.856116, \qquad f(x_3) = 0.015295$$

**Runner 4, Newton–Raphson (2 marks).** $f'(x) = (x + 1)e^x$, so $f'(0.856116) = 4.369294$.

$$x_4 = 0.856116 - \frac{0.015295}{4.369294} = \mathbf{0.852615}$$

**The error (1 mark).** The last step was $|0.852615 - 0.856116| = 0.0035$. The true root is $0.852606$, so the real error is only about $9.5 \times 10^{-6}$. In the exam you don't have the true root, so quote $0.0035$ as a safe limit.

![Distance from the root after each runner, on a scale where each line is ten times smaller: bisection 0.1, regula falsi 0.042, the secant 0.0035 and Newton 0.0000095](../../mathematics/images/geg412-m2-relay.svg)

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/05-root-finding-by-hand|05 — Root Finding by Hand: Bisection, Regula Falsi, Newton and Secant]].

</details>

### (c) Aitken's interpolation
<!-- q: open id="310d70e3" marks="5" -->

Use Aitken's interpolation algorithm to approximate $f(2.37)$, given $f(2.1) = 0.9735$, $f(2.3) = 0.9604$ and $f(2.4) = 0.9514$. (5 marks)

<details><summary>Solution</summary>

Aitken's method joins points two at a time with straight lines, then joins the results.

**Formula (1 mark).**

$$P_{0k} = \frac{(x - x_0)f_k - (x - x_k)f_0}{x_k - x_0}, \qquad P_{012} = \frac{(x - x_1)P_{02} - (x - x_2)P_{01}}{x_2 - x_1}$$

**The two lines from $x_0$ (2 marks).** Here $x - x_0 = 0.27$, $x - x_1 = 0.07$ and $x - x_2 = -0.03$.

$$P_{01} = \frac{0.27(0.9604) - 0.07(0.9735)}{0.2} = 0.955815$$

$$P_{02} = \frac{0.27(0.9514) + 0.03(0.9735)}{0.3} = 0.953610$$

**Join them (2 marks).**

$$P_{012} = \frac{0.07(0.953610) + 0.03(0.955815)}{0.1} = \mathbf{0.954272}$$

This is between $f(2.3)$ and $f(2.4)$, as it should be.

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/14-newtons-divided-difference-interpolation|14 — Newton's Divided-Difference Interpolation]].

</details>

## Question 2

### (a) Elimination with pivoting
<!-- q: open id="bab9c7ca" marks="8" -->

Use the augmented matrix approach, with a suitable pivoting strategy, to solve $x + 5y + 4z = 25$, $2x + 0.5y + z = 6$ and $5x + 2y - 3z = 0$. (8 marks)

<details><summary>Solution</summary>

**Partial pivoting** means that before you clear a column, you move the row with the biggest number in that column to the top. This avoids dividing by a small number.

**Column 1 (3 marks).** The biggest is $5$, so row 3 goes to the top:

$$\left(\begin{array}{ccc|c} 5 & 2 & -3 & 0 \\ 2 & 0.5 & 1 & 6 \\ 1 & 5 & 4 & 25 \end{array}\right)$$

Now $R_2 - 0.4R_1$ and $R_3 - 0.2R_1$:

$$\left(\begin{array}{ccc|c} 5 & 2 & -3 & 0 \\ 0 & -0.3 & 2.2 & 6 \\ 0 & 4.6 & 4.6 & 25 \end{array}\right)$$

**Column 2 (2 marks).** Below the first row the biggest is $4.6$, so swap rows 2 and 3. The multiplier is $-0.3/4.6 = -0.065217$, so add $0.065217$ times the new row 2 to row 3:

$$\left(\begin{array}{ccc|c} 5 & 2 & -3 & 0 \\ 0 & 4.6 & 4.6 & 25 \\ 0 & 0 & 2.5 & 7.630435 \end{array}\right)$$

**Work back up (3 marks).**

- $z = \dfrac{7.630435}{2.5} = \mathbf{3.052174}$
- $y = \dfrac{25 - 4.6(3.052174)}{4.6} = \mathbf{2.382609}$
- $x = \dfrac{0 - 2(2.382609) + 3(3.052174)}{5} = \mathbf{0.878261}$

**Check** in the first equation: $0.878261 + 5(2.382609) + 4(3.052174) = 25.000$.

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/08-elimination-and-iterative-solvers|08 — Linear Systems by Hand: Elimination with Pivoting, Jacobi and Gauss–Seidel]].

</details>

### (b) Runge–Kutta
<!-- q: open id="2627a342" marks="7" -->

Show that if the fourth-order Runge–Kutta method is used to integrate $y' = x + y$, $y(0) = 1$, with $\Delta x = 0.1$, then $y(0.2) = 1.242805$. (7 marks)

<details><summary>Solution</summary>

**Formula (1 mark).** With $f(x, y) = x + y$ and $h = 0.1$:

$$y_{\text{new}} = y + \frac{h}{6}(k_1 + 2k_2 + 2k_3 + k_4)$$

Here $k_1$ is the slope at the start, $k_2$ and $k_3$ are slopes halfway, and $k_4$ is the slope at the end.

**Step 1, from $x = 0$, $y = 1$ (3 marks).**

- $k_1 = 0 + 1 = 1$
- $k_2 = 0.05 + (1 + 0.05 \times 1) = 1.1$
- $k_3 = 0.05 + (1 + 0.05 \times 1.1) = 1.105$
- $k_4 = 0.1 + (1 + 0.1 \times 1.105) = 1.2105$
- $y(0.1) = 1 + \dfrac{0.1}{6}(1 + 2.2 + 2.21 + 1.2105) = 1.110342$

**Step 2, from $x = 0.1$, $y = 1.110342$ (3 marks).**

- $k_1 = 0.1 + 1.110342 = 1.210342$
- $k_2 = 0.15 + (1.110342 + 0.05 \times 1.210342) = 1.320859$
- $k_3 = 0.15 + (1.110342 + 0.05 \times 1.320859) = 1.326385$
- $k_4 = 0.2 + (1.110342 + 0.1 \times 1.326385) = 1.442980$
- $y(0.2) = 1.110342 + \dfrac{0.1}{6}(1.210342 + 2.641718 + 2.652769 + 1.442980) = \mathbf{1.242805}$

This is the value asked for.

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/17-euler-heun-and-rk4-by-hand|17 — Euler, Heun and Runge–Kutta 4 by Hand]].

</details>

### (c) Improved Euler
<!-- q: open id="314f7e3f" marks="5" -->

Use the improved Euler method to solve $y' = 1 + x^2$, $y(1) = -2$, and find $y(1.01)$, $y(1.02)$ and $y(1.03)$. (5 marks)

<details><summary>Solution</summary>

**Formula (1 mark).** $y_{n+1} = y_n + \dfrac{h}{2}\big[f(x_n, y_n) + f(x_{n+1}, y^*_{n+1})\big]$, with $h = 0.01$. Here $f = 1 + x^2$ has no $y$ in it, so you don't need the first guess $y^*$: just average the slopes at the two ends.

**The slopes (1 mark).** $f(1) = 2$, $f(1.01) = 2.0201$, $f(1.02) = 2.0404$, $f(1.03) = 2.0609$.

**The steps (3 marks).**

- $y(1.01) = -2 + 0.005(2 + 2.0201) = \mathbf{-1.979900}$
- $y(1.02) = -1.9798995 + 0.005(2.0201 + 2.0404) = \mathbf{-1.959597}$
- $y(1.03) = -1.959597 + 0.005(2.0404 + 2.0609) = \mathbf{-1.939091}$

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/17-euler-heun-and-rk4-by-hand|17 — Euler, Heun and Runge–Kutta 4 by Hand]].

</details>

## Question 3

The normalised space–time evolution of two competing species in a closed habitat is governed by

$$\frac{\partial u_1}{\partial t} = 2\frac{\partial u_1}{\partial x} - \frac{\partial u_2}{\partial x} \quad (1) \qquad\qquad \frac{\partial u_2}{\partial t} = -3\frac{\partial u_1}{\partial x} + 2\frac{\partial u_2}{\partial x} \quad (2)$$

for $0 \le x \le 1$ and $t \ge 0$, with $u_1(0, t) = u_2(0, t) = 1$, $u_1(x, 0) = 1 - x$ and $u_2(x, 0) = 1 - 2x$. Take $\Delta x = 0.1$ and $\Delta t = 0.01$.

Alternate forward and backward differencing between (1) and (2) on the time axis, and use strict forward differencing on the space axis. The explicit solutions then take the form

$$u^1_{i,j+1} = \omega_1 u^1_{i,j} + \omega_2 u^1_{i+1,j} + \omega_3 u^2_{i,j} + \omega_4 u^2_{i+1,j}$$

$$u^2_{i,j+1} = \omega_5 u^1_{i,j+1} + \omega_6 u^1_{i+1,j+1} + \omega_7 u^2_{i,j} + \omega_8 u^2_{i+1,j}$$

where $u^k_{i,j}$ is species $k$ at place $i$ and time level $j$. The $\omega$ depend on the Courant numbers $\nu_{k,l}$ of species $k$ in equation $l$.

### (a) The Courant numbers
<!-- q: open id="3fd6564e" marks="5" -->

Find the four Courant numbers, and explain how to ensure computational equity between the species. (5 marks)

<details><summary>Solution</summary>

**Formula (1 mark).** $\nu_{k,l} = (\text{coefficient of species } k \text{ in equation } l) \times \dfrac{\Delta t}{\Delta x}$, and $\dfrac{\Delta t}{\Delta x} = \dfrac{0.01}{0.1} = 0.1$.

**The four numbers (2 marks).**

- $\nu_{1,1} = 2(0.1) = \mathbf{0.2}$
- $\nu_{2,1} = -1(0.1) = \mathbf{-0.1}$
- $\nu_{1,2} = -3(0.1) = \mathbf{-0.3}$
- $\nu_{2,2} = 2(0.1) = \mathbf{0.2}$

**Equity (2 marks).** The Courant number says how many cells a species' news crosses in one time step. To treat both species fairly, use the same grid and time step for both, chosen so that each has the same Courant number in its own equation. Here $\nu_{1,1} = \nu_{2,2} = 0.2$, so neither species moves faster on the grid than the other. All four are also below $1$ in size.

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/19-finite-differences-for-pdes-by-hand|19 — Finite Differences for PDEs by Hand]].

</details>

### (b) The eight weights
<!-- q: open id="757ca7b1" marks="7" -->

Show how the two explicit forms come from the equations, compute the eight $\omega$, and examine the conservation of life in the habitat. (7 marks)

<details><summary>Solution</summary>

**Equation (1), forward in time (2 marks).**

$$\frac{u^1_{i,j+1} - u^1_{i,j}}{\Delta t} = 2\,\frac{u^1_{i+1,j} - u^1_{i,j}}{\Delta x} - \frac{u^2_{i+1,j} - u^2_{i,j}}{\Delta x}$$

Multiply by $\Delta t$ and collect the terms:

$$u^1_{i,j+1} = (1 - \nu_{1,1})u^1_{i,j} + \nu_{1,1}u^1_{i+1,j} - \nu_{2,1}u^2_{i,j} + \nu_{2,1}u^2_{i+1,j}$$

**Equation (2), using the new level of species 1 (2 marks).** Species 1 is already known at level $j + 1$, so equation (2) looks back from there:

$$u^2_{i,j+1} = -\nu_{1,2}u^1_{i,j+1} + \nu_{1,2}u^1_{i+1,j+1} + (1 - \nu_{2,2})u^2_{i,j} + \nu_{2,2}u^2_{i+1,j}$$

**The weights (2 marks).**

| $\omega_1$ | $\omega_2$ | $\omega_3$ | $\omega_4$ | $\omega_5$ | $\omega_6$ | $\omega_7$ | $\omega_8$ |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0.8 | 0.2 | 0.1 | −0.1 | 0.3 | −0.3 | 0.8 | 0.2 |

![Which old values feed each new one. The new value of species 1 takes 0.8 and 0.2 of itself and 0.1 and minus 0.1 of species 2, all from the old level. The new value of species 2 takes 0.8 and 0.2 of itself from the old level, and 0.3 and minus 0.3 of species 1 from the new level](../../mathematics/images/geg412-m2-weights.svg)

**Conservation of life (1 mark).** $\omega_1 + \omega_2 + \omega_3 + \omega_4 = 0.8 + 0.2 + 0.1 - 0.1 = 1$, and $\omega_5 + \omega_6 + \omega_7 + \omega_8 = 0.3 - 0.3 + 0.8 + 0.2 = 1$. Each species' own weights add to $1$ and the other species' weights cancel. So if both populations are the same everywhere, they stay exactly as they are: the scheme neither creates nor destroys life.

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/19-finite-differences-for-pdes-by-hand|19 — Finite Differences for PDEs by Hand]].

</details>

### (c) The first time level
<!-- q: open id="747da049" marks="5" -->

If there is no life before the origin of time, obtain $u^1_{i,1}$ and $u^2_{i,1}$. Why is the result of part (b) contradicted? (5 marks)

<details><summary>Solution</summary>

**What the condition means (1 mark).** No life before $t = 0$ means there is nothing at level $j = -1$. So the first step can only use the starting values, $u^1_{i,0} = 1 - x_i$ and $u^2_{i,0} = 1 - 2x_i$.

**Species 1 (1 mark).** The next node is $0.1$ further on, so $u^1$ falls by $0.1$ and $u^2$ falls by $0.2$ from one node to the next:

$$u^1_{i,1} = (1 - x_i) + 0.2(-0.1) - 0.1(-0.2) = \mathbf{1 - x_i}$$

**Species 2 (1 mark).** The new $u^1$ also falls by $0.1$ from node to node:

$$u^2_{i,1} = (1 - 2x_i) - 0.3(-0.1) + 0.2(-0.2) = \mathbf{0.99 - 2x_i}$$

**The contradiction (2 marks).** Species 1 hasn't changed, but species 2 has lost $0.01$ at every node. Life was not conserved, although the weights add to $1$. The reason is that weights adding to $1$ protect only a population that is the same everywhere. Here the populations slope, so there is a flow between nodes, and species 1's slope drains species 2. A scheme that reaches back to level $-1$ has the same trouble for another reason: it reads zeros there, so its remaining weights no longer add to $1$.

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/19-finite-differences-for-pdes-by-hand|19 — Finite Differences for PDEs by Hand]].

</details>

### (d) The first nodes
<!-- q: open id="3c8b1479" marks="3" -->

Hence obtain the values of both species at the first inside node, $x = 0.1$, and at $x = 0.3$, after one time step. (3 marks)

<details><summary>Solution</summary>

At $x = 0.1$, the two weighted sums give (2 marks):

- $u^1_{1,1} = 0.8(0.9) + 0.2(0.8) + 0.1(0.8) - 0.1(0.6) = \mathbf{0.90}$
- $u^2_{1,1} = 0.3(0.9) - 0.3(0.8) + 0.8(0.8) + 0.2(0.6) = \mathbf{0.79}$

At $x = 0.3$, the short forms from part (c) give (1 mark):

- $u^1_{3,1} = 1 - 0.3 = \mathbf{0.70}$
- $u^2_{3,1} = 0.99 - 0.6 = \mathbf{0.39}$

The short forms also give $0.90$ and $0.79$ at $x = 0.1$, so the two ways agree.

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/19-finite-differences-for-pdes-by-hand|19 — Finite Differences for PDEs by Hand]].

</details>

## About this mock exam

These are the questions of the 2023/2024 GEG 402 paper. The marks for each whole question are the paper's; the split between the parts is ours, and so are the worked answers. The small letters in Question 3 were hard to read, so the two explicit forms printed there are one reading that fits the rest of the question. The paper asked only for the values "at the first nodes", and we chose $x = 0.1$ and $x = 0.3$. Every number is checked in `scripts/diagrams/geg412_mocks.py`, which also draws the pictures.
