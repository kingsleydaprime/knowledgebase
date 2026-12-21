---
id: 9f574092-142f-4d0d-bf64-9b86011dd2d1
---

# Newton's Divided-Difference Interpolation

**Newton's divided-difference interpolation builds the same polynomial as Lagrange's, but one term at a time, so adding a data point adds a term instead of starting again.**

## Before you start
<!-- bite: ecdfd560-fc57-4e19-9c99-82f4f2024f57 -->

You should have worked through [[mathematics/07-applied-and-computational/01-numerical-methods/09a-lagrange-interpolation-by-hand|09a — Lagrange Interpolation by Hand]] and [[mathematics/07-applied-and-computational/01-numerical-methods/07-finite-difference-operators|07 — Finite Difference Operators]] (for the forward-difference table).

After this lesson you will be able to:

1. build a divided-difference table and write Newton's interpolating polynomial;
2. use the next term as an error estimate;
3. apply Newton's forward and backward difference formulas on equally spaced data;
4. run Aitken's (Neville's) algorithm as a table;
5. do inverse interpolation.

## What Newton's form is
<!-- bite: da00dbd3-bec2-4ac9-8a04-23ba75bebfdc -->

Lagrange's form rebuilds every weight when you add a point. Can the polynomial be written so that the old work is kept?

Write the interpolating polynomial in nested form:

$P_n(x) = a_0 + a_1(x - x_0) + a_2(x - x_0)(x - x_1) + \dots + a_n(x - x_0)\cdots(x - x_{n-1})$.

The new term $a_n(x - x_0)\cdots(x - x_{n-1})$ is zero at every old node, so adding it does not spoil the fit already made: $P_n = P_{n-1} + (\text{one new term})$.

## Divided differences
<!-- bite: b5ff4ee2-3eb9-4884-8710-fae91b69f2fe -->

The coefficients turn out to be **divided differences**, $a_k = f[x_0, x_1, \dots, x_k]$:

- $f[x_i] = f_i$;
- $f[x_i, x_{i+1}] = \dfrac{f_{i+1} - f_i}{x_{i+1} - x_i}$;
- $f[x_i, \dots, x_{i+k}] = \dfrac{f[x_{i+1}, \dots, x_{i+k}] - f[x_i, \dots, x_{i+k-1}]}{x_{i+k} - x_i}$.

Each entry is "difference of the two entries to its left, divided by the spread of the $x$ values it covers". The nodes need **not** be equally spaced.

## Think of it like this
<!-- bite: f2c67a11-1faa-41b8-8058-b3d097adc030 -->

Think of building a block wall course by course. Each new course sits on the ones below without disturbing them, and you stop when the wall is high enough. Each Newton term is one course: it keeps the fit at all the old points and adds one more, and how much the newest course changes the answer tells you whether another is worth laying.

Where it stops matching: every course makes a wall taller, but good Newton terms get smaller as you go. If they stop shrinking, more points of the same kind will not help.

## Worked example 1: a divided-difference table
<!-- bite: 82f38464-a283-4fcf-b03a-f37da8b7014d -->

**Formula.** As above; the coefficients are the top diagonal of the table.

**What we know:** $(1, 2.0)$, $(2, 3.5)$, $(4, 4.4)$, $(5, 3.2)$. **What we want:** Newton's cubic and its value at $x = 3$.

**Put in the values.**

- First: $(3.5 - 2.0)/1 = 1.5$, $(4.4 - 3.5)/2 = 0.45$, $(3.2 - 4.4)/1 = -1.2$.
- Second: $(0.45 - 1.5)/(4 - 1) = -0.35$, $(-1.2 - 0.45)/(5 - 2) = -0.55$.
- Third: $(-0.55 + 0.35)/(5 - 1) = -0.05$.

$P_3(x) = 2.0 + 1.5(x - 1) - 0.35(x - 1)(x - 2) - 0.05(x - 1)(x - 2)(x - 4)$.

At $x = 3$: $2.0 + 3.0 - 0.7 + 0.1 = \mathbf{4.4}$. The partial sums are $P_1(3) = 5.0$ and $P_2(3) = 4.3$.

## Seeing worked example 1
<!-- bite: 1dcc80c6-8f17-4963-8602-16d91f0b44d7 -->

![The divided-difference table for x = 1, 2, 4, 5 with f = 2.0, 3.5, 4.4, 3.2, set out as a triangle: first differences 1.5, 0.45, −1.2, second −0.35, −0.55, third −0.05. The top diagonal 2, 1.5, −0.35, −0.05 is highlighted as the Newton coefficients.](../../images/geg412-09-ndd.svg)

![The polynomial built one term at a time through the four points: the line through the first two gives 5.0 at x = 3, the quadratic adding x = 4 gives 4.3, the cubic adding x = 5 gives 4.4.](../../images/geg412-09-nested.svg)

## The next term estimates the error
<!-- bite: e077ed4b-1632-4d47-b05d-85cc299da612 -->

The error of $P_n$ is $f(x) - P_n(x) = f[x_0, \dots, x_n, x]\,(x - x_0)\cdots(x - x_n)$: exactly the term you would add next, with $x$ itself as the extra node. Since $f[x_0, \dots, x_n, x] = f^{(n+1)}(\xi)/(n + 1)!$, this is the Lagrange error term in another form.

**In practice:** the size of the last term added is a fair estimate of the error before it was added. In worked example 1, going from $P_2$ to $P_3$ changed the value by 0.1, so $P_2(3) = 4.3$ was good to about $\pm 0.1$. If the terms are not shrinking, more points of the same kind will not help.

## Equal steps: Newton's forward and backward formulas
<!-- bite: 1e59ad1f-de1b-464b-8429-97e72463ce00 -->

With $x_k = x_0 + kh$, divided differences become ordinary ones: $f[x_0, \dots, x_k] = \Delta^k f_0 / (k!\,h^k)$. Write $x = x_0 + sh$ and the polynomial becomes **Newton's forward-difference (Newton–Gregory) formula**:

$P_n = f_0 + s\,\Delta f_0 + \dfrac{s(s - 1)}{2!}\Delta^2 f_0 + \dfrac{s(s - 1)(s - 2)}{3!}\Delta^3 f_0 + \dots$, with $s = (x - x_0)/h$.

Near the **end** of a table, use the **backward** formula from the last point $x_n$, with $s = (x - x_n)/h$ (negative):

$P_n = f_n + s\,\nabla f_n + \dfrac{s(s + 1)}{2!}\nabla^2 f_n + \dfrac{s(s + 1)(s + 2)}{3!}\nabla^3 f_n + \dots$

The forward formula reads the **top** diagonal of the difference table, the backward one the **bottom** diagonal. Choose the one that starts nearest your $x$.

## Worked examples 2 and 3: forward and backward
<!-- bite: 3f75330b-7275-4446-b0ad-086f7c888c24 -->

**Formula.** As above.

**What we know:** $e^x$ to 4 d.p. at $x = 0, 0.1, 0.2, 0.3, 0.4$: $1.0000, 1.1052, 1.2214, 1.3499, 1.4918$. Differences: $\Delta$: $0.1052, 0.1162, 0.1285, 0.1419$; $\Delta^2$: $0.0110, 0.0123, 0.0134$; $\Delta^3$: $0.0013, 0.0011$. **What we want:** $e^{0.05}$ (near the start) and $e^{0.35}$ (near the end).

**Put in the values.**

- **Forward**, $s = 0.05/0.1 = 0.5$: $1 + 0.5(0.1052) + \tfrac{(0.5)(-0.5)}{2}(0.0110) + \tfrac{(0.5)(-0.5)(-1.5)}{6}(0.0013) = \mathbf{1.051306}$. True: 1.051271.
- **Backward**, $s = (0.35 - 0.4)/0.1 = -0.5$: $1.4918 - 0.5(0.1419) + \tfrac{(-0.5)(0.5)}{2}(0.0134) + \tfrac{(-0.5)(0.5)(1.5)}{6}(0.0011) = \mathbf{1.419106}$. True: 1.419068.

Both errors (about $4 \times 10^{-5}$) are at the level of the 4-d.p. data: the table, not the formula, limits the accuracy.

## Seeing worked examples 2 and 3
<!-- bite: 391b6495-baf5-42db-82ba-a30b8450a4ee -->

![The difference table of e to the x at 0 to 0.4. The top diagonal 1.0000, 0.1052, 0.0110, 0.0013 is highlighted for the forward formula, giving e^0.05 ≈ 1.051306; the bottom diagonal 1.4918, 0.1419, 0.0134, 0.0011 is highlighted for the backward formula, giving e^0.35 ≈ 1.419106.](../../images/geg412-09-fwd-bwd.svg)

## Aitken's algorithm
<!-- bite: 5bd5a7e7-cb4f-426e-8af2-13b267607ced -->

Aitken's method builds the same polynomial value by **repeated linear interpolation**, without ever writing the polynomial. With $P_i = f_i$:

$P_{0i} = \dfrac{(x - x_0)P_i - (x - x_i)P_0}{x_i - x_0}$, then $P_{01i} = \dfrac{(x - x_1)P_{0i} - (x - x_i)P_{01}}{x_i - x_1}$, and so on.

Lay it out as a table with columns $x_i$, $x - x_i$, $P_i$, $P_{0i}$, $P_{01i}$, … The last entry is $P_n(x)$, the same number Lagrange or Newton gives. Successive columns settling down show convergence; the change between the last two is an error estimate. (Neville's algorithm is the same idea using neighbouring points.)

## Worked example 4: an Aitken table
<!-- bite: eaa673da-9a62-4b01-b99f-34a381b77dba -->

**Formula.** As above.

**What we know:** $f(x) = 1/(1 + x)$ to 4 d.p. at $x = 0, 1, 2, 3$: $1, 0.5, 0.3333, 0.25$. **What we want:** $f(1.5)$.

**Put in the values** ($x - x_i = 1.5, 0.5, -0.5, -1.5$):

- $P_{01} = \big(1.5(0.5) - 0.5(1)\big)/1 = 0.25$; $P_{02} = \big(1.5(0.3333) + 0.5(1)\big)/2 = 0.499975$; $P_{03} = \big(1.5(0.25) + 1.5(1)\big)/3 = 0.625$.
- $P_{012} = \big(0.5(0.499975) + 0.5(0.25)\big)/1 = 0.374988$; $P_{013} = \big(0.5(0.625) + 1.5(0.25)\big)/2 = 0.34375$.
- $P_{0123} = \big(-0.5(0.34375) + 1.5(0.374988)\big)/1 = \mathbf{0.390606}$.

The true value is $1/2.5 = 0.4$. The last column still moved by 0.016, warning that a cubic through such a curved function is only good to about $\pm 0.01$.

## Seeing worked example 4
<!-- bite: 09245903-1eb8-4677-b6e1-48cd57682cb6 -->

![The Aitken table for 1/(1 + x) at 1.5: columns i, x_i, x − x_i, P_i, then P_0i = 0.25, 0.499975, 0.625, then P_01i = 0.374988, 0.34375, then P_0123 = 0.390606, against the true 0.4.](../../images/geg412-09-neville.svg)

## Worked example 5: inverse interpolation
<!-- bite: 8ce7e23b-84da-4da3-bcfc-55b80ac73efb -->

**Idea.** To find the $x$ where $f$ takes a given value, **swap the roles**: treat $f$ as the input and $x$ as the output, and interpolate $x$ as a function of $f$. It needs $f$ to be monotonic over the data. Two points give the familiar $x = x_0 + (x_1 - x_0)\,\dfrac{y - f_0}{f_1 - f_0}$.

**What we know:** a cup of tea cools: $T = 90, 72.5, 59.4, 49.6$ °C at $t = 0, 5, 10, 15$ min. **What we want:** when $T = 65$ °C.

**Put in the values.**

- **Linear** between $t = 5$ and 10: $t = 5 + 5\,(65 - 72.5)/(59.4 - 72.5) = \mathbf{7.86}$ min.
- **Cubic in $T$**: divided differences of $t$ against $T$ are $-0.285714$, $-0.381679$, $-0.510204$; $0.003136$, $0.005612$; $-0.0000610$. Then $t(65) = 0 + 7.142857 + 0.588 - 0.064 = \mathbf{7.67}$ min.

The curve bends, so the straight line overestimates by about 0.2 min.

## Seeing worked example 5
<!-- bite: 78ff9a80-d4af-4ee7-b2b8-b1181b1ff887 -->

![The cooling data, 90, 72.5, 59.4 and 49.6 °C at 0, 5, 10 and 15 min, with a horizontal line at 65 °C. The straight line between t = 5 and 10 crosses it at 7.86 min; the cubic with t as a function of T crosses it at 7.67 min.](../../images/geg412-09-inverse.svg)

## Your turn: one more forward estimate
<!-- bite: 7268cd51-8a35-4215-a0b3-b74a354d768d -->

Use Newton's forward formula on the $e^x$ table of worked example 2 to estimate $e^{0.15}$, using differences up to $\Delta^3$.

<details><summary>Check</summary>

$s = 1.5$: $1 + 1.5(0.1052) + \tfrac{(1.5)(0.5)}{2}(0.0110) + \tfrac{(1.5)(0.5)(-0.5)}{6}(0.0013) = 1 + 0.1578 + 0.004125 - 0.000081 = \mathbf{1.161844}$. True $e^{0.15} = 1.161834$.

</details>

## Common pitfalls
<!-- bite: 04bb6bd0-18fd-411d-a8cd-ab3c141695d5 -->

1. **Dividing by the wrong spread.** A $k$th divided difference divides by $x_{i+k} - x_i$, the full spread, not by the gap between neighbours.
2. **Using the forward formula near the end of the table**, where $s$ is large and the terms grow. Start from the nearer end.
3. **Wrong sign of $s$** in the backward formula: $s = (x - x_n)/h$ is negative inside the table.
4. **Mixing up $\Delta^k f_0$ and $f[x_0, \dots, x_k]$** when the step is not 1: they differ by $k!\,h^k$.
5. **Inverse interpolation on data that are not monotonic**: $x$ is then not a function of $f$.

## Check your understanding
<!-- bite: cba0848d-aaf7-4d45-9570-8d7cabea3705 -->

Try each one before you open the answer.

1. <!-- q: exact id="889b139b-badd-4bf8-89ae-5402b9ce15d1" answer="-0.35" sigfigs="2" -->
   For the points $(1, 2.0)$, $(2, 3.5)$, $(4, 4.4)$, what is $f[x_0, x_1, x_2]$?

   <details><summary>Answer</summary>

   $(0.45 - 1.5)/(4 - 1) = -0.35$.

   </details>

2. <!-- q: mcq id="7fa3e136-ba8d-48b3-b2ff-fc355efd9447" -->
   What is the main practical advantage of Newton's form over Lagrange's?

   - [ ] It needs equally spaced nodes
   - [x] Adding a node adds one term, and that term estimates the error
   - [ ] It gives a different, more accurate polynomial
   - [ ] It avoids divided differences

   <details><summary>Answer</summary>

   The polynomial is the same; Newton's form extends by one term per node and the newest term shows how much it changed.

   </details>

3. <!-- q: exact id="059cf6fa-a34d-4e64-bc7a-41c4b0b53078" answer="3.5186" sigfigs="5" -->
   $f(3.4) = 0.9735$ and $f(3.6) = 0.9514$. By linear inverse interpolation, where is $f = 0.9604$?

   <details><summary>Answer</summary>

   $x = 3.4 + 0.2 \times (0.9735 - 0.9604)/(0.9735 - 0.9514) = 3.5186$.

   </details>

4. <!-- q: mcq id="ad360f9b-7bf3-454f-b5e3-c4d9e693df55" -->
   You need $f$ at a point just before the last entry of an equally spaced table. Which formula?

   - [ ] Newton forward from the first entry
   - [x] Newton backward from the last entry
   - [ ] Lagrange only
   - [ ] None: it is extrapolation

   <details><summary>Answer</summary>

   Start from the nearer end: the backward formula from $x_n$, with a small negative $s$.

   </details>

5. <!-- q: open id="305428c2-b79a-45e4-b0d9-3fe8c066c3b2" -->
   Aitken's and Newton's methods are used on the same four data points to estimate $f$ at the same $x$. How should the answers compare, and why?

   <details><summary>Answer</summary>

   They should agree (apart from rounding), because both produce the value of the unique cubic through the four points; only the arithmetic route differs.

   </details>

## Before moving on
<!-- bite: 00c4cb5e-4b2e-4f07-82f7-c52bc7297967 -->

You can build Newton's polynomial from a divided-difference table, use the forward and backward formulas, run Aitken's table, and interpolate inversely. **Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/11-numerical-integration/index|11 — Numerical Integration]].

## Related
<!-- bite: 45211d7f-a939-4a64-b566-de0162ecb20d -->

- [[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation-1|Interpolation and Approximation]]: when not to fit a high-degree polynomial
- [[mathematics/07-applied-and-computational/01-numerical-methods/geg-412-question-bank|GEG 412 question bank]]: the Omeprazole, Aitken and inverse-interpolation questions
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: 97ad0a57-d62a-4e57-bbf3-ac63846f1b6f -->

**Level:** Intermediate. **Covers:** divided differences and Newton's interpolating polynomial, its error estimate, Newton's forward and backward formulas, Aitken's algorithm, and inverse interpolation. **Sources:** the GEG 412 (formerly GEG 402) lecture notes on interpolation and the course's past papers.
