---
id: 69f0a6a5-86a0-491a-bb61-68d7052444a1
---

# Interpolation and Approximation 1: Polynomials Through Points

**Interpolation is drawing a curve that passes exactly through a set of known points, so you can read off values in between them; approximation is finding a simpler curve that only comes close to the points.**

## Before you start
<!-- bite: 07053e0a-b766-4008-949a-4afeaa7245db -->

You should be comfortable with polynomials, such as $p(x) = 1 + 2x - x^2$, and with putting a number into one. [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1|Floating Point and Error 1]] explains why some ways of computing the same number are safer than others, which matters for the barycentric form here. A calculator helps.

After this part you will be able to:

1. say when to interpolate and when to fit;
2. interpolate between two readings with a straight line;
3. build the Lagrange polynomial through three points and evaluate it by hand;
4. evaluate the same polynomial with the barycentric formula;
5. explain the Runge phenomenon and how Chebyshev points fix it.

## What interpolation is
<!-- bite: ad7cd5fe-d7b3-4452-ad05-7b73c1c6139c -->

How does a weather app say it is 28.5 °C at 2:30 pm when the station only reported at 1 pm and 3 pm?

It interpolates. It has a few exact values and draws a curve through them, then reads the curve at the time you asked about. The same job turns up all over engineering:

| Where | Known points | Value wanted in between |
|---|---|---|
| Steam tables | pressure at 100 °C and 110 °C | pressure at 104 °C |
| Animation | a character's pose at frame 1 and frame 10 | the pose at frame 4 |
| Image resizing | the colours of the old pixels | the colour of a new pixel between them |
| [[mathematics/07-applied-and-computational/01-numerical-methods/11-numerical-integration/02-quadrature-rules-1\|Numerical integration]] | $f$ at a few sample points | the area under the curve through them |

Interpolation trusts every point exactly. When the points are measurements with noise in them, you fit a curve that comes close to them instead; that is part 2.

## Think of it like this
<!-- bite: 3fed0fea-9622-416a-8eca-a503eb2b61ce -->

You are cutting a wooden plank to follow a curved wall. You know the wall's distance from a straight line at a few marks, and you bend a thin strip of wood through those marks, then draw along it. Between the marks you trust the strip to follow the wall.

The strip is the interpolating curve. With marks close together it follows the wall well. Force one stiff piece through many marks spaced evenly along a sharp bend, and it can spring out wildly between them; that is the Runge phenomenon later in this part.

Where the picture stops working: a real strip bends as little as it can, which is a cubic spline (part 2). A single high-degree polynomial is under no such rule, so it can swing far more than any strip of wood would.

## Terms used in this part
<!-- bite: 01fdedc2-d81e-4174-9409-6fa5b1a86ac3 -->

1. **Node**: A node is one of the $x$ values where you know the function, written $x_0, x_1, \dots, x_n$.
2. **Interpolant**: The interpolant is the curve that passes exactly through every known point $(x_i, y_i)$.
3. **Linear interpolation**: Linear interpolation joins two neighbouring points with a straight line and reads values off it.
4. **Lagrange basis polynomial**: A Lagrange basis polynomial $L_i(x)$ is the polynomial that equals $1$ at node $x_i$ and $0$ at every other node.
5. **Barycentric weight**: A barycentric weight $w_i = 1 \big/ \prod_{j \ne i}(x_i - x_j)$ is a number worked out once per node, which makes every later evaluation cheap.
6. **Runge phenomenon**: The Runge phenomenon is the wild swinging of a high-degree interpolant near the ends of a run of equally spaced nodes.
7. **Chebyshev points**: Chebyshev points are nodes crowded towards the ends of the interval, $x_k = \cos(k\pi/n)$, which stop the swinging.

## Two different jobs
<!-- bite: b09565dd-2913-4210-86a6-0c453e0b94c2 -->

Before choosing a method, decide which job you are doing.

1. **Interpolation**: the curve passes exactly through every point. Use it when the data is exact, such as a table of values, control points in a drawing, or values worked out from a known function.
2. **Approximation, or fitting**: the curve passes close to the points, not through them. Use it when the data is noisy, such as measurements and experiments.

> **Interpolating noisy data is a common mistake.** The curve is forced to copy the noise and swings between the points. If your data has error bars, fit; don't interpolate.

## Worked example 1: linear interpolation
<!-- bite: d3071e71-6260-4c36-bee9-2197335f5c31 -->

A station reads 24 °C at 1 pm and 30 °C at 3 pm. Estimate the temperature at 2:30 pm.

What we know: $(x_0, y_0) = (1, 24)$, $(x_1, y_1) = (3, 30)$, $x = 2.5$. What we want: $y = ?$

The straight line through two points is

$$y = y_0 + \frac{y_1 - y_0}{x_1 - x_0}\,(x - x_0).$$

$$\begin{aligned}
\frac{y_1 - y_0}{x_1 - x_0} &= \frac{30 - 24}{3 - 1} &&\text{the slope} \\
&= \frac{6}{2} = 3 \text{ °C per hour} \\
x - x_0 &= 2.5 - 1 = 1.5 &&\text{hours after 1 pm} \\
y &= 24 + 3 \times 1.5 \\
&= 24 + 4.5 = 28.5 \text{ °C}
\end{aligned}$$

So the estimate at 2:30 pm is $28.5$ °C.

![Linear interpolation of temperature: 24 °C at 1 pm and 30 °C at 3 pm joined by a straight line rising 3 °C an hour; at 2:30 pm the line reads 28.5 °C](../../images/sweep-interp-linear-temp.svg)

## Polynomial interpolation
<!-- bite: 3c287a19-89c4-4bfc-bc23-14ffcfe8b10c -->

A straight line uses two points. With more points you use a polynomial of higher degree, and one fact makes this safe to talk about: **through $n + 1$ points with different $x$ values there is exactly one polynomial of degree at most $n$.** Two points fix a line, three fix a parabola, and so on.

The **Lagrange form** writes that polynomial down directly:

$$p(x) = \sum_{i=0}^{n} y_i\,L_i(x), \qquad L_i(x) = \prod_{j \ne i}\frac{x - x_j}{x_i - x_j}.$$

In words: each $L_i$ is $1$ at its own node and $0$ at all the others, so weighting it by $y_i$ and adding puts the curve through every point.

The Lagrange form is easy to write but slow to use: each evaluation costs $O(n^2)$ operations, and adding a point means starting again. [[mathematics/07-applied-and-computational/01-numerical-methods/10-newtons-divided-difference-interpolation|Newton's divided differences]] build the same polynomial one point at a time, and the **barycentric form** (worked example 3) evaluates it in $O(n)$ and is numerically stable. Libraries use the barycentric form.

## Worked example 2: a Lagrange polynomial by hand
<!-- bite: a572908e-6782-41ec-aaf0-cc98c9c3f743 -->

Find the value at $x = 3$ of the polynomial through $(1, 2)$, $(2, 3)$ and $(4, 1)$.

What we know: nodes $1, 2, 4$; values $2, 3, 1$; $x = 3$. What we want: $p(3) = ?$

$$\begin{aligned}
L_0(3) &= \frac{(3 - 2)(3 - 4)}{(1 - 2)(1 - 4)} = \frac{(1)(-1)}{(-1)(-3)} = \frac{-1}{3} \\
L_1(3) &= \frac{(3 - 1)(3 - 4)}{(2 - 1)(2 - 4)} = \frac{(2)(-1)}{(1)(-2)} = \frac{-2}{-2} = 1 \\
L_2(3) &= \frac{(3 - 1)(3 - 2)}{(4 - 1)(4 - 2)} = \frac{(2)(1)}{(3)(2)} = \frac{2}{6} = \frac13 \\
p(3) &= 2L_0(3) + 3L_1(3) + 1L_2(3) \\
&= 2\left(-\tfrac13\right) + 3(1) + 1\left(\tfrac13\right) \\
&= -\tfrac23 + 3 + \tfrac13 \\
&= \tfrac{-2 + 9 + 1}{3} = \tfrac83 \approx 2.667
\end{aligned}$$

Check: the three $L_i(3)$ add to $-\tfrac13 + 1 + \tfrac13 = 1$, as Lagrange basis values always do.

## Seeing Lagrange's building blocks
<!-- bite: 64ee34b4-1c75-4b88-8bca-453dfa6b54b2 -->

![Left: three basis polynomials for the points x = 1, 2, 4, each 1 at its own point and 0 at the other two. Right: p = 2L₀ + 3L₁ + 1L₂ passes through (1, 2), (2, 3), (4, 1), with p(3) = 8/3](../../images/sweep-interp-lagrange.svg)

Through $(1, 2)$, $(2, 3)$, $(4, 1)$: each basis polynomial is $1$ at its own point and $0$ at the others (left), so $p = 2L_0 + 3L_1 + 1L_2$ hits all three (right). At $x = 3$: $L_0 = -\tfrac13$, $L_1 = 1$, $L_2 = \tfrac13$, so $p(3) = \tfrac83$.

## Worked example 3: the barycentric form
<!-- bite: 37860cf3-b8c8-4c3a-bb7f-055ec1a6cb38 -->

Evaluate the same polynomial at $x = 3$ with the barycentric formula.

What we know: nodes $1, 2, 4$; values $2, 3, 1$; $x = 3$. What we want: $p(3) = ?$

The weights and the formula:

$$w_i = \frac{1}{\prod_{j \ne i}(x_i - x_j)}, \qquad p(x) = \frac{\sum_i \dfrac{w_i\,y_i}{x - x_i}}{\sum_i \dfrac{w_i}{x - x_i}}.$$

$$\begin{aligned}
w_0 &= \frac{1}{(1 - 2)(1 - 4)} = \frac{1}{3} \\
w_1 &= \frac{1}{(2 - 1)(2 - 4)} = \frac{1}{-2} = -\frac12 \\
w_2 &= \frac{1}{(4 - 1)(4 - 2)} = \frac{1}{6} \\
x - x_i &= 3 - 1,\ 3 - 2,\ 3 - 4 = 2,\ 1,\ -1 \\
\text{top} &= \frac{\frac13 \times 2}{2} + \frac{-\frac12 \times 3}{1} + \frac{\frac16 \times 1}{-1} \\
&= \frac13 - \frac32 - \frac16 = \frac{2 - 9 - 1}{6} = -\frac43 \\
\text{bottom} &= \frac{\frac13}{2} + \frac{-\frac12}{1} + \frac{\frac16}{-1} \\
&= \frac16 - \frac12 - \frac16 = -\frac12 \\
p(3) &= \frac{-\frac43}{-\frac12} = \frac43 \times 2 = \frac83
\end{aligned}$$

The same $\tfrac83$. The weights were the only $O(n^2)$ work, and they are done once; every new $x$ after that costs only the two short sums.

## The Runge phenomenon
<!-- bite: 7f4bd47d-d97f-46df-9dc8-cf4519f7f470 -->

More points should give a better curve. With equally spaced nodes and a high-degree polynomial, they give a worse one.

Carl Runge showed it in 1901 with the narrow bump

$$f(x) = \frac{1}{1 + 25x^2} \quad\text{on } [-1, 1].$$

Interpolate it at equally spaced nodes and the polynomial swings wildly near the ends. The worst error grows without limit as you add nodes: degree 20 is worse than degree 10, which is worse than degree 5. This is why "fit a higher-degree polynomial" is bad advice.

There are two fixes, and they answer different situations:

1. **Chebyshev points**, when you choose where to sample: crowd the nodes towards the ends (worked example 5). The trouble was never polynomials; it was equally spaced nodes.
2. **Splines**, when the data sits where it sits: use many low-degree pieces instead of one high-degree polynomial (part 2).

## Worked example 4: three points that miss the bump
<!-- bite: db29caa3-7871-4f26-9a31-76443ee7d6c0 -->

Interpolate $f(x) = \dfrac{1}{1 + 25x^2}$ at $x = -1, 0, 1$, and compare with $f$ at $x = 0.5$.

What we know: $f$, the nodes $-1, 0, 1$. What we want: $p(0.5) = ?$ and the error $= ?$

$f$ is even, so the parabola has no $x$ term: $p(x) = a + bx^2$.

$$\begin{aligned}
f(0) &= \frac{1}{1 + 0} = 1 &&\Rightarrow a = 1 \\
f(1) &= \frac{1}{1 + 25} = \frac{1}{26} = 0.03846 \\
a + b &= 0.03846 &&\text{the parabola at } x = 1 \\
b &= 0.03846 - 1 = -0.9615 \\
p(x) &= 1 - 0.9615x^2 \\
p(0.5) &= 1 - 0.9615 \times 0.25 = 1 - 0.2404 = 0.7596 \\
f(0.5) &= \frac{1}{1 + 25 \times 0.25} = \frac{1}{7.25} = 0.1379 \\
\text{error} &= 0.7596 - 0.1379 = 0.6217
\end{aligned}$$

The parabola is exact at all three nodes and wrong by $0.62$ halfway between them, more than four times the true value.

![The narrow bump 1/(1 + 25x²) and the parabola 1 − 0.9615x² through x = −1, 0, 1: both meet at the three points, but at x = 0.5 the bump is 0.138 and the parabola 0.760, an error of 0.62](../../images/sweep-interp-runge-three.svg)

## Seeing Runge, and the Chebyshev fix
<!-- bite: 1317e95f-3f39-4bb9-9ce6-683fc7187aeb -->

![1/(1 + 25x²) with two degree-10 interpolants: through equally spaced points the curve swings up to about 2 near the ends (worst error 1.92); through Chebyshev points it hugs the function (worst error 0.13). Equally spaced worst errors 0.43, 1.92, 60 at degrees 5, 10, 20; Chebyshev 0.64, 0.13, 0.018](../../images/sweep-interp-runge.svg)

Degree 10 through 11 points. Equally spaced: worst error $1.92$, and $0.43$, $1.92$, $60$ at degrees 5, 10, 20. Chebyshev $x_k = \cos(k\pi/10)$: worst error $0.13$, falling to $0.018$ at degree 20 (at degree 5, $0.64$ is a little worse; the payoff comes with degree).

Chebyshev interpolation is close to the best a polynomial of that degree can do, and it is the basis of the `chebfun` package and of spectral methods for differential equations.

## Worked example 5: five Chebyshev points
<!-- bite: 99f6c84d-c8aa-43b2-af5b-aa33d4ef6e27 -->

Find the five Chebyshev points on $[-1, 1]$ and compare them with five equally spaced points.

What we know: five points, so $n = 4$. What we want: $x_0, \dots, x_4 = ?$

$$x_k = \cos\left(\frac{k\pi}{n}\right), \qquad k = 0, 1, \dots, n.$$

$$\begin{aligned}
x_0 &= \cos 0 = 1 \\
x_1 &= \cos\tfrac{\pi}{4} = \cos 45° = 0.7071 \\
x_2 &= \cos\tfrac{\pi}{2} = \cos 90° = 0 \\
x_3 &= \cos\tfrac{3\pi}{4} = \cos 135° = -0.7071 \\
x_4 &= \cos\pi = \cos 180° = -1
\end{aligned}$$

The gaps are $1 - 0.7071 = 0.2929$ at each end and $0.7071 - 0 = 0.7071$ in the middle. Equally spaced points $1, 0.5, 0, -0.5, -1$ have every gap $0.5$. Chebyshev points are equal steps round a half circle, dropped onto the line, so they bunch up at the ends, exactly where Runge's swings start.

![Five Chebyshev points: equal angles 0°, 45°, 90°, 135°, 180° round a half circle dropped onto the line land at 1, 0.7071, 0, −0.7071, −1, gaps 0.29 at the ends and 0.71 in the middle; equally spaced points below at 1, 0.5, 0, −0.5, −1](../../images/sweep-interp-cheb-nodes.svg)

## Common pitfalls when interpolating
<!-- bite: ac09d1b8-62d4-4ff8-80bf-7a2910d46c9d -->

1. **Interpolating noisy measurements.** The curve copies the noise; fit instead (part 2).
2. **One high-degree polynomial through many equally spaced points.** Runge: the ends swing. Use Chebyshev points if you choose the nodes, splines if you don't.
3. **Evaluating the Lagrange form directly in a program.** It costs $O(n^2)$ per point; use the barycentric form, which `scipy.interpolate.BarycentricInterpolator` does.
4. **Reading the curve outside the nodes.** That is extrapolation, a different and much riskier job (part 2).
5. **Two nodes with the same $x$.** The weights divide by $x_i - x_j = 0$; no polynomial passes through two different $y$ values at one $x$.

## Check your understanding
<!-- bite: 53dae5e6-664a-4feb-9201-8a3a81d8f2aa -->

Try each one before you open the answer.

1. <!-- q: mcq id="e9272eea" -->
   A lab records a sensor's voltage every second, and the readings wobble by about $\pm 0.05$ V. You want a smooth curve for the voltage between readings. What should you do?

   - [ ] Interpolate with one polynomial through all the readings
   - [x] Fit a curve that passes close to the readings
   - [ ] Interpolate with Chebyshev points
   - [ ] Join the readings with straight lines and stop

   <details><summary>Answer</summary>

   Fit a curve that passes close to the readings. The data has noise, so a curve forced through every reading would copy the wobble.

   </details>

2. <!-- q: mcq id="83e98b73" -->
   Through how many polynomials of degree at most $3$ can you pass four points with different $x$ values?

   - [ ] None
   - [x] Exactly one
   - [ ] Exactly four
   - [ ] Infinitely many

   <details><summary>Answer</summary>

   Exactly one. Through $n + 1$ points with different $x$ values there is exactly one polynomial of degree at most $n$; here $n = 3$.

   </details>

3. <!-- q: mcq id="ed344be8" -->
   You interpolate $1/(1 + 25x^2)$ at 21 equally spaced points on $[-1, 1]$ instead of 11. What happens to the worst error?

   - [ ] It halves
   - [ ] It stays about the same
   - [x] It grows a lot, mostly near the ends
   - [ ] It becomes zero

   <details><summary>Answer</summary>

   It grows a lot, mostly near the ends. That is the Runge phenomenon: the worst error goes from about $1.92$ at degree 10 to about $60$ at degree 20.

   </details>

4. <!-- q: mcq id="a18207e0" -->
   Why do libraries evaluate interpolating polynomials with the barycentric form?

   - [ ] It gives a different, better polynomial
   - [x] After the weights are worked out once, each evaluation costs $O(n)$, and it is numerically stable
   - [ ] It avoids the Runge phenomenon
   - [ ] It needs no division

   <details><summary>Answer</summary>

   After the weights are worked out once, each evaluation costs $O(n)$, and it is numerically stable. It is the same polynomial; only the way of computing it changes.

   </details>

## Check your understanding: worked problems
<!-- bite: 0c8badc4-843d-482d-8c9e-843d63a0033c -->

1. <!-- q: exact id="0f21667f" answer="44" tolerance="0.01" -->
   A tank holds 20 litres at 08:00 and 80 litres at 12:00, filling steadily. Using linear interpolation, how many litres does it hold at 09:36?

   <details><summary>Answer</summary>

   What we know: $(8, 20)$, $(12, 80)$, $x = 9.6$ (09:36 is $9 + \tfrac{36}{60}$ hours). What we want: $y = ?$

   $$\begin{aligned}
   \text{slope} &= \frac{80 - 20}{12 - 8} = \frac{60}{4} = 15 \text{ litres per hour} \\
   x - x_0 &= 9.6 - 8 = 1.6 \\
   y &= 20 + 15 \times 1.6 = 20 + 24 = 44
   \end{aligned}$$

   So it holds $44$ litres.

   </details>

2. <!-- q: exact id="f1ff6d1b" answer="5" tolerance="0.001" -->
   Find $p(2)$, where $p$ is the parabola through $(0, 1)$, $(1, 2)$ and $(3, 10)$. Use the Lagrange form.

   <details><summary>Answer</summary>

   What we know: nodes $0, 1, 3$; values $1, 2, 10$; $x = 2$. What we want: $p(2) = ?$

   $$\begin{aligned}
   L_0(2) &= \frac{(2 - 1)(2 - 3)}{(0 - 1)(0 - 3)} = \frac{-1}{3} \\
   L_1(2) &= \frac{(2 - 0)(2 - 3)}{(1 - 0)(1 - 3)} = \frac{-2}{-2} = 1 \\
   L_2(2) &= \frac{(2 - 0)(2 - 1)}{(3 - 0)(3 - 1)} = \frac{2}{6} = \frac13 \\
   p(2) &= 1\left(-\tfrac13\right) + 2(1) + 10\left(\tfrac13\right) \\
   &= -\tfrac13 + 2 + \tfrac{10}{3} = \tfrac{-1 + 6 + 10}{3} = 5
   \end{aligned}$$

   So $p(2) = 5$. (The points lie on $p(x) = 1 + x^2$, and $1 + 4 = 5$.)

   </details>

3. <!-- q: exact id="61359c79" answer="0.5" tolerance="0.001" -->
   Four Chebyshev points on $[-1, 1]$ use $n = 3$, so $x_k = \cos(k\pi/3)$. What is the gap between the first two, $x_0 - x_1$?

   <details><summary>Answer</summary>

   What we know: $n = 3$. What we want: $x_0 - x_1 = ?$

   $$\begin{aligned}
   x_0 &= \cos 0 = 1 \\
   x_1 &= \cos\tfrac{\pi}{3} = \cos 60° = 0.5 \\
   x_0 - x_1 &= 1 - 0.5 = 0.5
   \end{aligned}$$

   So the end gap is $0.5$, while the middle gap, $x_1 - x_2 = 0.5 - (-0.5) = 1$, is twice as wide.

   </details>

## Before moving on
<!-- bite: 82fbdb23-6360-4186-bf6d-9d73da9b7700 -->

You can say when to interpolate and when to fit, interpolate with a straight line, build and evaluate a Lagrange polynomial, get the same value from the barycentric form, and explain why equally spaced high-degree interpolation fails and how Chebyshev points fix it. When you cannot choose the nodes, or the data is noisy, one polynomial is the wrong tool. The next part joins low-degree pieces into splines and fits noisy data with least squares.

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation-2|09 — Interpolation and Approximation 2: Splines, Least Squares and Choosing a Fit]]: cubic splines, least squares by hand, outliers, and the danger of extrapolation.

---

## Related
<!-- bite: f39ddd29-2de4-4564-a378-a881afe11a77 -->

- [[mathematics/07-applied-and-computational/01-numerical-methods/09a-lagrange-interpolation-by-hand|Lagrange Interpolation by Hand]] and [[mathematics/07-applied-and-computational/01-numerical-methods/10-newtons-divided-difference-interpolation|Newton's Divided-Difference Interpolation]]: the formulas worked by hand, with the error bound
- [[mathematics/07-applied-and-computational/01-numerical-methods/11-numerical-integration/index|Numerical Integration]]: built on interpolation
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: 4c40c4e8-db48-4d68-99d9-07d1f0f7487a -->

**Level:** Intermediate. **Covers:** interpolation versus fitting, linear interpolation, the Lagrange and barycentric forms, the Runge phenomenon and Chebyshev points. Part 1 of 2 on interpolation and approximation. **Sources:** Trefethen, *Approximation Theory and Approximation Practice*; Burden and Faires, *Numerical Analysis*. Every number in the pictures is computed and checked by `scripts/diagrams/maths_sweep7.py`.
