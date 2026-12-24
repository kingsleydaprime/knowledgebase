---
id: a43a6c3e-b232-4936-9a43-7d883ec78bb0
kind: reference
---

# GEG 412 Question Bank

Past questions for GEG 412 Numerical Methods in Engineering (taught before 2025 as GEG 402, and earlier as SSG 401 Numerical Methods II), with worked answers. Each question points to the lesson that teaches it. Calculation answers sit in a hidden "Check" block.

**How to use this:** attempt each question closed-book, on paper, then open the Check block. If you are off, go to the linked lesson. Carry six significant figures and round only the final answer.

**Paper format:** 2 hours, answer all questions (three questions of about 20 marks each in 2023/24 and 2025/26). Older GEG 402 papers asked for any three of four.

**To sit a whole paper against the clock:** the 2025/26 and 2023/24 papers are also [[old-unilag-systems-engineering/400l/geg-412-mock-exam-1|Mock Exam 1]] and [[old-unilag-systems-engineering/400l/geg-412-mock-exam-2|Mock Exam 2]], with full working.

**What comes up every year:** a root-finding relay with an Aitken step; an interpolation question (Lagrange, divided differences, forward differences, Aitken or inverse); Jacobi, Gauss–Seidel or elimination on a 3 × 3 system; Euler, improved Euler or RK4; and an explicit finite-difference PDE with its dimensionless numbers, often followed by Crank–Nicolson.

---

## 2025/26 paper

The wording below is summarised from a photograph of the paper; two lines were hard to read, as noted.

### Question 1

- **(A)** Discuss replacing analytical models with discrete computation, and the penalties it brings. → [[mathematics/07-applied-and-computational/01-numerical-methods/01-why-numerical-methods-1|01 — Why Numerical Methods 1: Two Kinds of Error]]

  <details><summary>Check</summary>

  Discretisation replaces the continuous domain by nodes (a mesh), derivatives by finite differences (truncated Taylor series) and integrals by sums, giving algebraic equations a computer can solve when no analytical solution exists (non-linear or variable coefficients, awkward geometry). Penalties: truncation (discretisation) error, round-off error and its propagation, possible instability or oscillation, the need to check consistency and convergence, and cost: finer meshes mean more operations and memory, and explicit time steps shrink with the mesh.

  </details>

- **(B)** Why are "hybrid" root-finding methods used? Use two hybrid algorithms, two iterations each, on $\sin x = e^{-x}$ over $I = [1.2, 1.4]$, then apply Aitken's acceleration. → [[mathematics/07-applied-and-computational/01-numerical-methods/05-root-finding-by-hand|05]], [[mathematics/07-applied-and-computational/01-numerical-methods/06-fixed-point-aitken-and-systems|06]]

  <details><summary>Check</summary>

  Hybrids join a bracketing method (bisection or regula falsi: sure, slow, Intermediate Value Theorem) to an open method (secant or Newton: fast, Mean Value Theorem, can diverge) to get reliability and speed together. **But check the interval:** $f(x) = \sin x - e^{-x}$ gives $f(1.2) = 0.6308$ and $f(1.4) = 0.7389$, both positive, so there is no sign change and no root in $[1.2, 1.4]$ as printed. The roots are $x = 0.588533$ and $x = 3.096364$. Say this, then work on a bracket such as $[0.5, 0.7]$ (bisection then secant, and bisection then Newton), finishing with Aitken on your last three iterates. Ask your lecturer which interval was intended.

  </details>

- **(C)** Use Newton's interpolation to find $x$ if $f(3.4) = 0.9735$, $f(3.6) = 0.9514$ and $f(x) = 0.9604$. → [[mathematics/07-applied-and-computational/01-numerical-methods/14-newtons-divided-difference-interpolation|14]]

  <details><summary>Check</summary>

  Inverse interpolation (linear, since two points are given): $x = 3.4 + 0.2 \times (0.9735 - 0.9604)/(0.9735 - 0.9514) = \mathbf{3.5186}$.

  </details>

### Question 2

- **(A)** The forces in a truss satisfy $8F_1 - 3F_2 + 2F_3 = 20$, $4F_1 + 11F_2 - F_3 = 33$, $-2F_1 + 5F_2 + 10F_3 = -9$. Use Gauss–Seidel for two iterations from zero. → [[mathematics/07-applied-and-computational/01-numerical-methods/08-elimination-and-iterative-solvers|08]]

  <details><summary>Check</summary>

  The system is diagonally dominant ($8 > 5$, $11 > 5$, $10 > 7$). Iteration 1: $F_1 = 2.5$, $F_2 = 2.090909$, $F_3 = -1.445455$. Iteration 2: $F_1 = 3.645455$, $F_2 = 1.542975$, $F_3 = -0.942397$.

  </details>

- **(B)** Coffee cools as $dT/dt = -0.07(T - 25)$, $T(0) = 90$ °C. Use Euler with $h = 1$ min to find $T(5)$. → [[mathematics/07-applied-and-computational/01-numerical-methods/17-euler-heun-and-rk4-by-hand|17]]

  <details><summary>Check</summary>

  $T_1 = 85.45$, $T_2 = 81.2185$, $T_3 = 77.2832$, $T_4 = 73.6234$, $T_5 = \mathbf{70.2197}$ °C. The exact $25 + 65e^{-0.35} = 70.8047$ °C, so Euler is 0.58 °C low.

  </details>

- **(C)** A skydiver obeys $dv/dt = g - (c/m)v$ with $m = 75$ kg, $c = 15$ kg/s, $g = 9.81$ m/s², $v(0) = 0$. Use RK4 with $h = 1$ s to find $v(5)$. → [[mathematics/07-applied-and-computational/01-numerical-methods/17-euler-heun-and-rk4-by-hand|17]]

  <details><summary>Check</summary>

  Step 1: $k_1 = 9.81$, $k_2 = 8.829$, $k_3 = 8.9271$, $k_4 = 8.02458$, $v(1) = 8.891130$. Continuing: $v(5) = \mathbf{31.0052}$ m/s, against the exact $49.05(1 - e^{-1}) = 31.0055$.

  </details>

### Question 3

- **(A)** For $u_t + 2u_x - 0.5u_{xx} = 0$ (coefficients as read from the photograph), $u(0, t) = u(1, t) = 0$, $u(x, 0) = x(1 - x)$, set up an explicit scheme and discuss "tracking and containment" with $\Delta x = 0.2$, $\Delta t = 0.001$. → [[mathematics/07-applied-and-computational/01-numerical-methods/19-finite-differences-for-pdes-by-hand|19]]

  <details><summary>Check</summary>

  Courant $C = 2(0.001)/0.2 = 0.01$, diffusion $r = 0.5(0.001)/0.04 = 0.0125$, cell Peclet $Pe = 2(0.2)/0.5 = 0.8$. Scheme: $u_i^{j+1} = u_i^j - \tfrac C2(u_{i+1}^j - u_{i-1}^j) + r(u_{i+1}^j - 2u_i^j + u_{i-1}^j)$. Tracking: $C \le 1$, so the scheme follows the advected information. Containment: $r \le \tfrac12$, stable, and $Pe \le 2$, no wiggles. The cost: $r$ is so small that reaching any useful time takes very many steps.

  </details>

- **(B)** Use Crank–Nicolson for $T_t = 0.04T_{xx}$ with $T(x, 0) = 100x$ for $0 \le x \le 1$, $100(2 - x)$ for $1 \le x \le 2$, and $T(0, t) = T(2, t) = 0$. (The step sizes were not legible.) → [[mathematics/07-applied-and-computational/01-numerical-methods/19-finite-differences-for-pdes-by-hand|19]]

  <details><summary>Check</summary>

  $-rT_{i-1}^{j+1} + (2 + 2r)T_i^{j+1} - rT_{i+1}^{j+1} = rT_{i-1}^j + (2 - 2r)T_i^j + rT_{i+1}^j$ with $r = 0.04\Delta t/\Delta x^2$. For example, $\Delta x = 0.5$, $\Delta t = 6.25$ gives $r = 1$; interior values start at 50, 100, 50; one step gives 35.714, 42.857, 35.714; a second gives 17.347, 26.531, 17.347.

  </details>

---

## 2023/24 paper (GEG 402)

### Question 1 (20 marks)

In a competition like the 4 × 400 m relay race, four numerical algorithms are selected and organised to obtain the fastest and best estimate of the root of $f(x) = xe^x - 2$ on $I = [0, 1.5]$ in four approximations.

- **(i)** As a team technical adviser, with very brief explanation, select and strategically position four numerical methods for the ultimate prize. Each algorithm will compute an estimate.
- **(ii)** Compute your final approximation and quantify the error. → [[mathematics/07-applied-and-computational/01-numerical-methods/05-root-finding-by-hand|05]]

  <details><summary>Check</summary>

  Order: bisection (safe start, confirms the sign change), regula falsi (still bracketed, closer), secant (fast, no derivative), Newton–Raphson (fastest finish from a good start). $f(0) = -2$, $f(1.5) = 4.72$. Bisection: 0.75, $f = -0.412250$, so the root is in $[0.75, 1.5]$. Regula falsi: 0.810214. Secant from 0.75 and 0.810214: 0.856116. Newton: **0.852615**. The true root is 0.852606, so the error is about $9.5 \times 10^{-6}$; the last step, 0.0035, is a safe bound to quote.

  </details>

- **(iii)** Use Aitken's interpolation algorithm to approximate $f(2.37)$, given $f(2.1) = 0.9735$, $f(2.3) = 0.9604$ and $f(2.4) = 0.9514$. → [[mathematics/07-applied-and-computational/01-numerical-methods/14-newtons-divided-difference-interpolation|14]]

  <details><summary>Check</summary>

  $P_{01} = 0.955815$, $P_{02} = 0.953610$, $P_{012} = \mathbf{0.954272}$.

  </details>

### Question 2 (20 marks)

- **(i)** Use the augmented matrix approach with adequate pivoting strategy to solve $x + 5y + 4z = 25$; $2x + 0.5y + z = 6$; $5x + 2y - 3z = 0$. → [[mathematics/07-applied-and-computational/01-numerical-methods/08-elimination-and-iterative-solvers|08]]

  <details><summary>Check</summary>

  Pivot on 5 (third row) for $x$, then on the largest remaining $y$ entry. $x = 0.878261$, $y = 2.382609$, $z = 3.052174$.

  </details>

- **(ii)** Show that if the fourth-order Runge–Kutta method is used to integrate $y' = x + y$, $y(0) = 1$, with $\Delta x = 0.1$, then $y(0.2) = 1.242805$. → [[mathematics/07-applied-and-computational/01-numerical-methods/17-euler-heun-and-rk4-by-hand|17]]

  <details><summary>Check</summary>

  Step 1: $k_1 = 1$, $k_2 = 1.1$, $k_3 = 1.105$, $k_4 = 1.2105$; $y(0.1) = 1.110342$. Step 2: $k_1 = 1.210342$, $k_2 = 1.320859$, $k_3 = 1.326385$, $k_4 = 1.442980$; $y(0.2) = 1.242805$ ✓.

  </details>

- **(iii)** Use the improved Euler method to solve $y' = 1 + x^2$, $y(1) = -2$, and find $y(1.01)$, $y(1.02)$ and $y(1.03)$. → [[mathematics/07-applied-and-computational/01-numerical-methods/17-euler-heun-and-rk4-by-hand|17]]

  <details><summary>Check</summary>

  With $h = 0.01$: $y(1.01) = -1.979900$, $y(1.02) = -1.959597$, $y(1.03) = -1.939091$.

  </details>

### Question 3 (20 marks)

The normalised space–time evolution of two competing species in a closed habitat is governed by $\dfrac{\partial u_1}{\partial t} = 2\dfrac{\partial u_1}{\partial x} - \dfrac{\partial u_2}{\partial x}$ (1) and $\dfrac{\partial u_2}{\partial t} = -3\dfrac{\partial u_1}{\partial x} + 2\dfrac{\partial u_2}{\partial x}$ (2). By alternating forward and backward differencing between (1) and (2) on the time axis, while enforcing strict forward differencing on the space axis, show that the explicit solutions take the form $u^1_{i,j+1} = \omega_1 u^1_{i,j} + \dots$ and $u^2_{i,j+1} = \omega_5 \dots + \omega_8 \dots$, where some $\omega$ depend on the Courant numbers $\nu_{k,l}$ (species $k$, equation $l$). $0 \le x \le 1$, $t \ge 0$, $u_1(0, t) = u_2(0, t) = 1$, $u_1(x, 0) = 1 - x$, $u_2(x, 0) = 1 - 2x$, $\Delta x = 0.1$, $\Delta t = 0.01$.

(i) Find the four Courant numbers and explain how to ensure computational equity between the species. (ii) Compute the eight $\omega$ and examine conservation of life in the habitat. (iii) If there is no life before the origin of time, obtain $u^1_{i,1}$ and $u^2_{i,1}$; why is (ii) contradicted? (iv) Hence obtain the values at the first nodes. → [[mathematics/07-applied-and-computational/01-numerical-methods/19-finite-differences-for-pdes-by-hand|19]]

<details><summary>Check (one consistent reading; the printed subscripts are hard to read)</summary>

$\Delta t/\Delta x = 0.1$, so $\nu_{1,1} = 2(0.1) = 0.2$, $\nu_{2,1} = -0.1$, $\nu_{1,2} = -0.3$, $\nu_{2,2} = 0.2$. Equity: choose $\Delta t$ so the species' Courant numbers in their own equations are equal (here both 0.2), so neither species' information travels faster on the grid.

Equation (1), forward in time and space: $u^1_{i,j+1} = 0.8u^1_{i,j} + 0.2u^1_{i+1,j} + 0.1u^2_{i,j} - 0.1u^2_{i+1,j}$. Equation (2), using the new $u^1$ level: $u^2_{i,j+1} = 0.3u^1_{i,j+1} - 0.3u^1_{i+1,j+1} + 0.8u^2_{i,j} + 0.2u^2_{i+1,j}$. In each, the $\omega$ add to 1, so a uniform population stays uniform: "life" is conserved. A scheme that reaches back to level $j - 1$ reads zeros there when there was no life before $t = 0$, so the weights on the remaining terms no longer add to 1 and conservation fails at the first step. Even without that, the slopes of the starting profiles change species 2: $u^1_{i,1} = 1 - x_i$ is unchanged, but $u^2_{i,1} = 0.99 - 2x_i$ has lost 0.01 at every node, because weights that add to 1 protect only a uniform population. With this reading, $u^1_{1,1} = 0.90$ and $u^2_{1,1} = 0.79$, $u^2_{3,1} = 0.39$.

</details>

---

## Earlier papers, by topic

From GEG 402 papers 2013/14 to 2018/19 (finals and mid-semester tests) and SSG 401 papers 2009/10 to 2015/16. Only the questions that differ from those above are listed.

### Roots of equations → [[mathematics/07-applied-and-computational/01-numerical-methods/05-root-finding-by-hand|05]], [[mathematics/07-applied-and-computational/01-numerical-methods/06-fixed-point-aitken-and-systems|06]]

1. Bisection on $x^2 - 5x + 2$ in $[0, 1]$, four steps; state three stopping criteria. (2015/16 mid-semester)
2. Newton on $e^{-x} - x$ from $x_0 = 0.1$; compare with fixed-point iteration $x = e^{-x}$ from 0.5. (2014/15, 2016/17)
3. Show that $x_{n+1} = \tfrac12(x_n + 2/x_n)$ is Newton's method for $\sqrt 2$, and iterate. (2013/14)
4. Multi-variable Newton: the intersection of $y = x^3$ and $x^2 + y^2 = 1$ from $(0.7, 0.7)$. (SSG 401)
5. What is the difference between finding a root and finding an optimum? (2014/15)

<details><summary>Check</summary>

1. Midpoints 0.5, 0.25, 0.375, 0.4375; root 0.438447. Stop on step size, residual, relative step, or an iteration cap.
2. Newton: 0.522523, 0.566778, 0.567143. Fixed point: 0.606531, 0.545239 (slow, alternating).
3. For $f = x^2 - 2$, $x - f/f' = x - (x^2 - 2)/(2x) = \tfrac12(x + 2/x)$. From 1: 1.5, 1.416667, 1.414216, 1.414214.
4. $J = \begin{pmatrix} 3x^2 & -1 \\ 2x & 2y \end{pmatrix}$. Two steps: $(0.850318, 0.563968)$, then $(0.826579, 0.563322)$.
5. A root solves $f(x) = 0$; an optimum solves $f'(x) = 0$ (a root of the derivative), then the second derivative says maximum or minimum.

</details>

### Linear systems → [[mathematics/07-applied-and-computational/01-numerical-methods/08-elimination-and-iterative-solvers|08]]

1. Gaussian elimination with partial pivoting: $2x_1 + x_2 - x_3 = 1$; $x_1 - 2x_2 + 3x_3 = 9$; $3x_1 - x_2 + 5x_3 = 14$. (2014/15)
2. Gauss–Seidel, three iterations: $5x_1 - 2x_2 + 3x_3 = -1$; $-3x_1 + 9x_2 + x_3 = 2$; $2x_1 - x_2 - 7x_3 = 3$. (2018/19)

<details><summary>Check</summary>

1. $x_1 = 29/15 = 1.9333$, $x_2 = -23/15 = -1.5333$, $x_3 = 4/3 = 1.3333$.
2. $(-0.2, 0.155556, -0.507937)$, $(0.166984, 0.334321, -0.428622)$, $(0.190901, 0.333481, -0.421668)$; exact $(0.186120, 0.331230, -0.422712)$.

</details>

### Interpolation → [[mathematics/07-applied-and-computational/01-numerical-methods/13-lagrange-interpolation-by-hand|13]], [[mathematics/07-applied-and-computational/01-numerical-methods/14-newtons-divided-difference-interpolation|14]]

1. Lagrange: $f(3.4)$ from $f(1) = 2.7182$, $f(3) = 2.4979$, $f(5) = 2.0674$. (2014/15, 2018/19 mid-semester)
2. Lagrange: $\ln 2.75$ from $\ln 2 = 0.69315$, $\ln 2.5 = 0.91629$, $\ln 3 = 1.09861$. (2013/14)
3. Newton forward: $f(6.8)$ from $f(6.0) = 1.7918$, $f(6.5) = 1.8718$, $f(7.0) = 1.9218$, $f(7.5) = 1.9718$. (2018/19 mid-semester)
4. Divided differences: $P(21.4)$ from $P(20) = 17.535$, $P(21) = 18.650$, $P(22) = 19.827$, $P(23) = 21.068$. (2015/16 mid-semester)
5. Omeprazole dose against body weight: 12, 18, 24, 30 kg → 20, 25, 30, 40 mg. Find the dose at 25 kg by divided differences, then by Aitken, and explain the difference. (2017/18, 2018/19)
6. Derive the Newton–Gregory forward formula and show $E = 1 + \Delta = (1 - \nabla)^{-1}$. (SSG 401) → [[mathematics/07-applied-and-computational/01-numerical-methods/10-finite-difference-operators|10]]

<details><summary>Check</summary>

1. **2.4286**. 2. **1.012553** (true 1.011601). 3. $s = 1.6$: **1.9035**. 4. **19.1132**.
5. Coefficients 20, 0.833333, 0, 0.003858; dose **31.18 mg**. Aitken gives the same cubic, so the same value: any difference is rounding. That is the point of the question.
6. See [[mathematics/07-applied-and-computational/01-numerical-methods/10-finite-difference-operators|10]], worked example 1, and the forward formula in [[mathematics/07-applied-and-computational/01-numerical-methods/14-newtons-divided-difference-interpolation|14]].

</details>

### Ordinary differential equations → [[mathematics/07-applied-and-computational/01-numerical-methods/17-euler-heun-and-rk4-by-hand|17]]

1. A motor obeys $20 = 0.02\,d\omega/dt + 0.06\omega$, $\omega(0) = 0$. Euler with $h = 0.4$ s to $t = 0.8$ s. (2018/19)
2. $y' + 2y = 2 - e^{-4t}$, $y(0) = 1$: Euler with $h = 0.1$, two steps. (2017/18)
3. RK4 on $y' = 2y$, $y(0) = 1$, $h = 0.2$, two steps. (2017/18)
4. RK4 on $u' = -2tu^2$, $u(0) = 1$, $h = 0.2$, one step. (2015/16, 2016/17)
5. Improved Euler for $y' = y + x$, $y(0) = 1$, $h = 0.1$, to $y(0.3)$; compare with the exact $2e^x - x - 1$. (2013/14)
6. Euler, improved Euler and RK4 for one step each on $y' = 1 + y^2$, $y(0) = 0$, $h = 0.1$, with relative errors against $\tan x$. (SSG 401)

<details><summary>Check</summary>

1. $\omega' = (20 - 0.06\omega)/0.02$: $\omega(0.4) = 400$, $\omega(0.8) = 320$ rad/s. The exact value is 303.09: $h$ is large compared with the time constant (0.33 s).
2. 0.9, then 0.852968.
3. 1.491733, then 2.225268 (exact 1.491825, 2.225541).
4. **0.961533** (exact $1/(1 + t^2) = 0.961538$).
5. 1.11, 1.24205, 1.398465; exact 1.399718, error 0.00125.
6. Euler: 0.1. Improved Euler: 0.1005. RK4: 0.100335. $\tan 0.1 = 0.100335$: relative errors 0.33%, 0.16% and under $10^{-6}$.

</details>

### Partial differential equations → [[mathematics/07-applied-and-computational/01-numerical-methods/19-finite-differences-for-pdes-by-hand|19]]

1. Classify parabolic, elliptic and hyperbolic equations with an example of each, and define Dirichlet, Neumann and Robin conditions. (2018/19)
2. $U_t = U_{xx}$, $U = 2x$ for $x \le \tfrac12$ and $2(1 - x)$ after, ends at 0: explicit method with $\delta x = 0.1$, $r = 0.1$, first time step. (SSG 401, GEG 402)
3. Convection–diffusion–reaction with $\Delta x = 0.1$, $\Delta t = 0.005$: compute the Courant, diffusion, Peclet and reaction numbers. (2018/19, 2014/15)
4. Crank–Nicolson for the same rod with $\delta x = 0.1$, written as $AU = b$ and solved by Gaussian elimination. (2017/18, SSG 401)

<details><summary>Check</summary>

1. $b^2 - 4ac < 0$ elliptic (Laplace), $= 0$ parabolic (heat), $> 0$ hyperbolic (wave). Dirichlet gives the value, Neumann the normal derivative (flux), Robin a combination.
2. Weights 0.1, 0.8, 0.1. Values at $x = 0.1$ to 0.4 stay 0.2, 0.4, 0.6, 0.8 (the data are linear there); the centre falls from 1 to $0.1(0.8) + 0.8(1) + 0.1(0.8) = 0.96$.
3. Use $C = v\Delta t/\Delta x$, $r = D\Delta t/\Delta x^2$, $Pe = v\Delta x/D$ and reaction number $\kappa\Delta t$ with the paper's coefficients; check $C \le 1$, $r \le \tfrac12$, $Pe \le 2$.
4. Each interior node gives $-ru_{i-1}' + (2 + 2r)u_i' - ru_{i+1}' = ru_{i-1} + (2 - 2r)u_i + ru_{i+1}$; use symmetry about $x = \tfrac12$ to halve the system, then eliminate.

</details>

## Related

- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]
- [[old-unilag-systems-engineering/400l/geg-412-numerical-methods-in-engineering|GEG 412 course page]]
