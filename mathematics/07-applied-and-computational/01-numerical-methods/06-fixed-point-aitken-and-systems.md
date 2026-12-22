---
id: e69882f8-0696-4689-9ff3-8679eaabcadf
---

# Fixed-Point Iteration, Aitken's Acceleration and Newton for Systems

**Fixed-point iteration solves $f(x) = 0$ by rewriting it as $x = g(x)$ and feeding each answer back in, $x_{n+1} = g(x_n)$, until the value settles.**

## Before you start
<!-- bite: 0721622f-39be-4cc9-b3b2-744aea76c4b9 -->

You should have worked through [[mathematics/07-applied-and-computational/01-numerical-methods/05-root-finding-by-hand|05 — Root Finding by Hand]], and be able to take partial derivatives and solve a 2 × 2 linear system.

After this lesson you will be able to:

1. rewrite $f(x) = 0$ as $x = g(x)$ in a way that converges, using the test $|g'(x)| < 1$;
2. iterate $x_{n+1} = g(x_n)$ and estimate how fast the error falls;
3. apply Aitken's $\Delta^2$ formula to three iterates;
4. carry out Newton–Raphson steps for a pair of non-linear equations using the Jacobian.

## What fixed-point iteration is
<!-- bite: 5af7c2f8-f78b-48e2-b61d-289afff21d26 -->

The methods in [[mathematics/07-applied-and-computational/01-numerical-methods/05-root-finding-by-hand|lesson 05]] attack $f(x) = 0$ directly. Is there a simpler loop, one where each answer is just fed back into a formula?

**Idea.** After the rearrangement, a root $r$ of $f$ is a **fixed point** of $g$, a value that $g$ leaves unchanged: $g(r) = r$. Start from $x_0$ and keep applying $g$.

**Convergence test.** Near the root, $x_{n+1} - r = g(x_n) - g(r) \approx g'(r)(x_n - r)$, so each error is about $g'(r)$ times the one before. The iteration converges if

$$|g'(x)| \le K < 1 \quad \text{on an interval around the root,}$$

and the error then shrinks like $K^n$ (**linear** convergence). Test $|g'|$ **before** iterating: rearrangements of one equation behave very differently. If $g' > 0$ the iterates creep in from one side; if $g' < 0$ they jump from side to side. If $|g'| > 1$ they run away.

## Think of it like this
<!-- bite: 93a1fbcc-fbf7-46ae-b522-ed7b5ef06f69 -->

Think of pressing the cos button on a calculator (in radians) again and again, starting from any number. The display jumps about at first, then settles at 0.739085 and stays there: that is the fixed point of cos, the number with $\cos x = x$. It settles because cos is gentle there: its slope has size 0.67, less than 1, so each press shrinks the gap. Do the same with a steep function such as $x^3$ from 2 and the display explodes.

Where it stops matching: the calculator presses cost nothing, but by hand each step is work, so you test $|g'| < 1$ before starting rather than finding out after twenty steps.

## Seeing the convergence test
<!-- bite: 681f5930-c318-4fd8-a66f-d02982e1671d -->

![Cobweb pictures. Left: x = cube root of (3 − x) from 1. The staircase between the curve and the line y = x spirals in to the root 1.2134 because the slope of g is small, about 0.23. Right: x = 3 − x cubed from 1.2. The staircase spirals outward because the slope of g is about 4.3.](../../images/geg412-03b-cobweb.svg)

## Worked example 1: choosing the rearrangement
<!-- bite: e6c16a12-aafb-4e7e-87f8-7a6656b8da35 -->

**Formula.** The iteration $x = g(x)$ converges near the root if $|g'(x)| < 1$ there.

**What we know:** $x^3 + x - 3 = 0$ has a root in $[1, 2]$; bisection puts it near 1.2. Three rearrangements are

- $g_1(x) = 3 - x^3$, so $g_1'(x) = -3x^2$;
- $g_2(x) = 3/(x^2 + 1)$, so $g_2'(x) = -6x/(x^2 + 1)^2$;
- $g_3(x) = (3 - x)^{1/3}$, so $g_3'(x) = -\tfrac13 (3 - x)^{-2/3}$.

**What we want:** which one to iterate.

**Put in the values** at $x = 1.2$: $|g_1'| = 4.32$, $|g_2'| = 1.21$, $|g_3'| = 0.225$. Only $g_3$ passes: **use $x_{n+1} = (3 - x_n)^{1/3}$**, and expect each error to be roughly a quarter of the last.

## Seeing worked example 1
<!-- bite: 4672b45f-0e7a-4939-9132-e1b529a9ad7f -->

![Bars of the size of g prime at x = 1.2 for the three rearrangements, against a dashed line at 1: 4.32 for 3 − x cubed, 1.21 for 3/(x squared + 1), and 0.23 for the cube root of (3 − x). Only the last is below 1.](../../images/geg412-03b-slopes.svg)

## Worked example 2: iterating
<!-- bite: 52aaee0f-2d49-4257-b9cf-ec4c0a77d8a5 -->

**Formula.** $x_{n+1} = g_3(x_n) = (3 - x_n)^{1/3}$.

**What we know:** $x_0 = 1$; the root is $r = 1.213412$. **What we want:** five iterations and how fast the error falls.


| $n$ | $x_n$ | error $|x_n - r|$ |
|---|---|---|
| 0 | 1 | 0.2134 |
| 1 | 1.259921 | 0.0465 |
| 2 | 1.202790 | 0.0106 |
| 3 | 1.215812 | 0.0024 |
| 4 | 1.212868 | 0.00054 |
| 5 | 1.213535 | 0.00012 |

Each error is about 0.23 times the one before, exactly $|g_3'(r)|$, and the iterates alternate sides because $g_3' < 0$.

## Aitken's Δ² acceleration
<!-- bite: 020b1860-79f2-4016-8512-d55ac48df1b0 -->

**Idea.** If the errors shrink by a constant factor each step, three successive iterates are enough to solve for the limit. With $\Delta x_n = x_{n+1} - x_n$ and $\Delta^2 x_n = x_{n+2} - 2x_{n+1} + x_n$:

$\hat{x} = x_{n+2} - \dfrac{(x_{n+2} - x_{n+1})^2}{x_{n+2} - 2x_{n+1} + x_n}$

**Rules.** You need three iterates, so $x_0$ itself cannot be accelerated: the first Aitken value uses $x_0, x_1, x_2$. It works on any linearly convergent sequence (fixed-point, bisection, regula falsi). Using the accelerated value as the new start of the iteration is **Steffensen's method**.

## Worked example 3: accelerating the cube-root iteration
<!-- bite: 17e9f8e2-02fb-4a0d-963b-5ddf95583307 -->

**Formula.** $\hat{x} = x_2 - (x_2 - x_1)^2/(x_2 - 2x_1 + x_0)$.

**What we know:** $x_0 = 1$, $x_1 = 1.259921$, $x_2 = 1.202790$ from worked example 2. **What we want:** the Aitken value and its error.

**Put in the values:** $x_2 - x_1 = -0.057131$, $x_2 - 2x_1 + x_0 = -0.317052$, so

$\hat{x} = 1.202790 - (0.057131)^2/(-0.317052) = 1.202790 + 0.010295 = \mathbf{1.213084}$.

The error drops from 0.0106 (for $x_2$) to **0.00033**: three cheap iterates and one formula give what the plain iteration needs four more steps to reach.

## Worked example 4: accelerating a slow iteration
<!-- bite: 63edf2f6-02ae-414a-97d9-7a8062f21481 -->

**Formula.** As above.

**What we know:** $x_{n+1} = e^{-x_n}$ from $x_0 = 0.5$ gives $x_1 = 0.606531$, $x_2 = 0.545239$, $x_3 = 0.579703$. The root is 0.567143. **What we want:** the first two Aitken values.

**Put in the values:** from $x_0, x_1, x_2$: $\Delta = -0.061291$, $\Delta^2 = 0.545239 - 1.213061 + 0.5 = -0.167822$, so $\hat{x} = 0.545239 + 0.003757/0.167822 = \mathbf{0.567624}$ (error 0.00048, against 0.022 for $x_2$). From $x_1, x_2, x_3$: $\hat{x} = \mathbf{0.567299}$ (error 0.00016).

## Seeing worked example 4
<!-- bite: 9c285760-25d3-409b-a643-0fd2487b568b -->

![The iterates of x = e to the minus x from 0.5 zig-zag slowly about the root 0.567143: 0.5, 0.607, 0.545, 0.580, 0.560, 0.571. The two Aitken values, 0.567624 and 0.567299, sit almost on the root line.](../../images/geg412-03b-aitken.svg)

## Newton–Raphson for two equations
<!-- bite: 859b3bf3-9b68-42a1-8504-7bad9ebfd80b -->

**Problem.** Solve $f(x, y) = 0$ and $g(x, y) = 0$ together. Linearise both about the current point $(x_n, y_n)$ and solve the linear system for the step:

$J\begin{pmatrix}\Delta x\\ \Delta y\end{pmatrix} = -\begin{pmatrix}f\\ g\end{pmatrix}, \qquad J = \begin{pmatrix} f_x & f_y \\ g_x & g_y \end{pmatrix}$

then $x_{n+1} = x_n + \Delta x$, $y_{n+1} = y_n + \Delta y$. For a 2 × 2 system, Cramer's rule gives $\Delta x = (-f\,g_y + f_y\,g)/\det J$ and $\Delta y = (-g\,f_x + g_x\,f)/\det J$.

It converges quadratically from a good start, and fails if $\det J = 0$ at an iterate. A sketch of the two curves gives the start.

## Worked example 5: two curves
<!-- bite: fa83b563-693a-4d63-80b6-b53c6a22ad15 -->

**Formula.** As above, with $f = x^2 + y - 11$, $g = x + y^2 - 7$, so $J = \begin{pmatrix} 2x & 1 \\ 1 & 2y \end{pmatrix}$.

**What we know:** a sketch shows a crossing near $(3.5, 1.5)$. **What we want:** two Newton steps.

**Put in the values.** Step 1 at $(3.5, 1.5)$: $f = 2.75$, $g = -1.25$, $J = \begin{pmatrix} 7 & 1 \\ 1 & 3 \end{pmatrix}$, $\det J = 20$.
$\Delta x = (-2.75 \times 3 + 1 \times (-1.25))/20 = -0.475$, $\Delta y = (1.25 \times 7 + 2.75)/20 = 0.575$, giving $(3.025, 2.075)$.

Step 2: $f = 0.225625$, $g = 0.330625$, $\det J = 6.05 \times 4.15 - 1 = 24.1075$, giving $\mathbf{(2.999874,\ 2.001386)}$. The exact crossing is $(3, 2)$: the error fell from 0.5 to 0.075 to 0.0014.

## Seeing worked example 5
<!-- bite: 81f9ef18-d493-4b23-be3e-06b101894d01 -->

![The curves x squared + y = 11 and x + y squared = 7 cross at (3, 2). Newton steps from (3.5, 1.5) to (3.025, 2.075) and then to (2.99987, 2.00139), next to the crossing.](../../images/geg412-03b-newton2d.svg)

## Your turn: a curve and a circle
<!-- bite: 83fcc753-950a-4039-963a-af9f4634567f -->

Take one Newton step for $f = x^3 - y = 0$ and $g = x^2 + y^2 - 1 = 0$ (where $y = x^3$ meets the unit circle), starting from $(0.7, 0.7)$.

<details><summary>Check</summary>

$f = 0.343 - 0.7 = -0.357$, $g = 0.49 + 0.49 - 1 = -0.02$. $J = \begin{pmatrix} 3x^2 & -1 \\ 2x & 2y \end{pmatrix} = \begin{pmatrix} 1.47 & -1 \\ 1.4 & 1.4 \end{pmatrix}$, $\det J = 2.058 + 1.4 = 3.458$. $\Delta x = (0.357 \times 1.4 + 0.02)/3.458 = 0.150318$, $\Delta y = (0.02 \times 1.47 - 0.357 \times 1.4)/3.458 = -0.136032$, giving $\mathbf{(0.850318,\ 0.563968)}$. A second step gives $(0.826579, 0.563322)$.

</details>

## Common pitfalls
<!-- bite: 5dc9f281-2016-4977-b95a-98b95ec800c9 -->

1. **Iterating without testing $|g'|$.** The obvious rearrangement ($x = 3 - x^3$ here) is often the divergent one.
2. **Testing $|g'|$ at the wrong place.** Test near the root (use a bracket or a sketch), not at a far-off start.
3. **Aitken sign slips.** The numerator is a square, so always positive; the sign of the correction comes from $\Delta^2$.
4. **Swapping entries of the Jacobian.** Rows are equations ($f$, then $g$); columns are variables ($x$, then $y$).
5. **Forgetting the minus sign** on the right side: the step solves $J\,\Delta = -F$.

## Check your understanding
<!-- bite: 16314eb6-e651-4622-af27-3f9e7f2a578f -->

Try each one before you open the answer.

1. <!-- q: mcq id="5fe7114f-c2bb-40b6-ad50-50537473b566" -->
   Near a root, $|g'(r)| = 0.4$ for an iteration $x = g(x)$. What happens?

   - [x] It converges, each error about 0.4 times the one before
   - [ ] It converges quadratically
   - [ ] It diverges
   - [ ] It cannot be decided without more iterates

   <details><summary>Answer</summary>

   $|g'| < 1$ gives linear convergence with ratio about 0.4.

   </details>

2. <!-- q: exact id="5a335076-2a9b-49ce-a06b-dce0e00824be" answer="0.567624" sigfigs="6" -->
   Apply Aitken to 0.5, 0.606531, 0.545239. What is $\hat{x}$?

   <details><summary>Answer</summary>

   $0.545239 - (-0.061291)^2/(-0.167822) = 0.567624$.

   </details>

3. <!-- q: mcq id="7b9d065c-ac89-4aa6-83bc-f5741f378451" -->
   Which rearrangement of $x^2 + 2x - 5 = 0$ converges near its root 1.449?

   - [ ] $x = \tfrac12(5 - x^2)$
   - [x] $x = \sqrt{5 - 2x}$
   - [ ] $x = 5 - x^2 - x$
   - [ ] None of them

   <details><summary>Answer</summary>

   For $\sqrt{5 - 2x}$, $|g'| = 1/\sqrt{5 - 2x} \approx 0.69 < 1$ near 1.449. For $\tfrac12(5 - x^2)$, $|g'| = x \approx 1.45 > 1$.

   </details>

4. <!-- q: exact id="d3853fd0-cae9-4942-a88e-1af467721100" answer="20" sigfigs="2" -->
   For $f = x^2 + y - 11$ and $g = x + y^2 - 7$, what is $\det J$ at $(3.5, 1.5)$?

   <details><summary>Answer</summary>

   $J = \begin{pmatrix} 7 & 1 \\ 1 & 3 \end{pmatrix}$, so $\det J = 21 - 1 = 20$.

   </details>

5. <!-- q: open id="5562e494-6870-4c33-ab8d-a2d3280df6fa" -->
   Why can Aitken's process not be applied until the third iterate?

   <details><summary>Answer</summary>

   The formula uses three successive values, $x_n$, $x_{n+1}$ and $x_{n+2}$, to estimate the constant error ratio and the limit; with fewer there is nothing to fit. So the first accelerated value comes after $x_2$.

   </details>

## Before moving on
<!-- bite: b7c86757-aa2a-425e-96c0-7da0eaede440 -->

You can build a convergent fixed-point iteration, accelerate it, and solve two non-linear equations together. **Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-1|07 — Linear Systems 1: LU, Pivoting and Cholesky]].

## Related
<!-- bite: 0424f02f-d288-418d-b631-625681f6ed3e -->

- [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-2|Root Finding 2]]: Newton for systems, and how libraries solve them
- [[mathematics/07-applied-and-computational/01-numerical-methods/geg-412-question-bank|GEG 412 question bank]]: Aitken and multi-variable Newton questions
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: 4d5e5f10-4534-444d-9ff4-89730841a43b -->

**Level:** Intermediate. **Covers:** fixed-point iteration and its $|g'| < 1$ test, Aitken's $\Delta^2$ acceleration, and Newton–Raphson for two simultaneous non-linear equations. **Sources:** the GEG 412 (formerly GEG 402) lecture notes on roots and non-linear systems, and the course's past papers.
