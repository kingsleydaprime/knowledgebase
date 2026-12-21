---
id: 3838d161-c5a2-48c0-8226-a9241e8e6325
---

# Quadrature Rules 1: Simpson's Rules and Gaussian Quadrature

**Quadrature is working out an integral by adding the function's values at a few chosen points, each times a weight; choosing the points and weights well gives far more accuracy for the same work.**

## Before you start
<!-- bite: 2f65430d-c441-44b9-b793-a157c5345b6a -->

[[mathematics/07-applied-and-computational/01-numerical-methods/11-numerical-integration/01-riemann-sums|Riemann Sums]] gave you the midpoint and trapezoidal rules and showed their errors have opposite signs. [[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation-1|Interpolation and Approximation 1]] built polynomials through points; every rule here integrates one of those polynomials. A calculator in radians mode helps.

After this part you will be able to:

1. say why most integrals in practice have to be done numerically;
2. apply Simpson's 1/3 rule and its composite form by hand;
3. predict how fast Simpson's error shrinks, and check it;
4. use Simpson's 3/8 rule when the number of strips is odd;
5. apply two-point Gaussian quadrature on any interval.

## What quadrature is
<!-- bite: 4655e776-d3b9-4cdf-a885-7d890ea6d7a7 -->

How does a structural engineering program find the stiffness of a curved beam element when nobody can integrate its formula by hand?

It uses quadrature: it evaluates the integrand at a handful of well-chosen points and adds them up with weights. Most integrals have no formula. $\int e^{-x^2}\,dx$, $\int \frac{\sin x}{x}\,dx$ and $\int\sqrt{1 + x^3}\,dx$ have none, and often $f$ is not a formula at all but a table of measurements or the output of a simulation.

| Where | What gets integrated |
|---|---|
| [[continuum-mechanics/13-computational-methods-and-fem\|Finite elements]] | every element's stiffness matrix, the biggest user of quadrature |
| [[machine-learning/04-probability-and-statistics/index\|Probability]] | expectations and normalising constants |
| [[mathematics/07-applied-and-computational/01-numerical-methods/12-ordinary-differential-equations-1\|ODE solvers]] | the derivative over each time step |
| Mechanics | areas, volumes, centroids and moments of inertia |
| [[computer-graphics/index\|Rendering]] | the light arriving at each pixel from every direction |

## Think of it like this
<!-- bite: fb7be256-b87a-4cec-8109-78fee98c5d3e -->

You want the average height of the people in a hall, and you may only measure a few. Measuring the first five people by the door is like the trapezoidal rule: easy, but the sample might be biased. Picking five people from carefully chosen spots across the hall, and counting some of them more than others, gets a far better average from the same five measurements.

Gaussian quadrature is that second plan. It chooses both where to measure and how much each measurement counts, so the same number of evaluations gives a much better answer.

Where the picture stops working: people in a hall are random, so no choice of spots is exact. For a polynomial of low enough degree, Gauss's spots give the exact integral every time.

## Terms used in this part
<!-- bite: cfeedd36-eef1-42fe-8efe-30028177d425 -->

1. **Quadrature rule**: A quadrature rule approximates $\int_a^b f(x)\,dx$ by $\sum w_i f(x_i)$, a weighted sum of function values.
2. **Node**: A node is one of the points $x_i$ where the rule evaluates $f$.
3. **Weight**: A weight $w_i$ is the number each function value is multiplied by.
4. **Newton–Cotes rule**: A Newton–Cotes rule uses equally spaced nodes and integrates the polynomial through them exactly.
5. **Composite rule**: A composite rule cuts the interval into many strips and applies a simple rule on each.
6. **Degree of exactness**: The degree of exactness is the highest polynomial degree the rule integrates with no error.
7. **Gaussian quadrature**: Gaussian quadrature chooses the nodes and the weights, so $n$ points are exact up to degree $2n - 1$.

## Newton–Cotes rules
<!-- bite: a8ce73a5-ce9e-49ca-aa89-4124003377b6 -->

The Newton–Cotes idea is one sentence: put a polynomial through equally spaced values of $f$, and integrate the polynomial exactly. It is [[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation-1|interpolation]] with an integral on top.

With step $h$ and values $f_0, f_1, \dots, f_n$:

| Rule | Polynomial on each piece | Formula | Error |
|---|---|---|---|
| Midpoint | constant | $(b - a)\,f\!\left(\frac{a + b}{2}\right)$ per strip | $O(h^2)$ |
| Trapezoidal | straight line | $\frac{h}{2}(f_0 + 2f_1 + \cdots + 2f_{n-1} + f_n)$ | $O(h^2)$ |
| Simpson's 1/3 | parabola through 3 points | $\frac{h}{3}(f_0 + 4f_1 + 2f_2 + 4f_3 + \cdots + 4f_{n-1} + f_n)$ | $O(h^4)$ |
| Simpson's 3/8 | cubic through 4 points | $\frac{3h}{8}(f_0 + 3f_1 + 3f_2 + 2f_3 + 3f_4 + \cdots + f_n)$ | $O(h^4)$ |

Simpson's 1/3 rule needs an even number of strips, because it uses them in pairs. The 3/8 rule needs a multiple of three, and is mainly used to mop up when the count is odd: one 3/8 panel of three strips, and 1/3 panels on the rest.

**Don't use high-order Newton–Cotes.** Above about degree 8 some weights go negative and the rule becomes unstable: the Runge phenomenon again, in integral form. Use composite low-order rules or Gaussian quadrature instead.

## Why Simpson's rule is free accuracy
<!-- bite: 20a89e77-de05-44d0-b383-e6b725d5c50b -->

Simpson's rule uses exactly the same function values as the trapezoidal rule with the same strips, and gains two orders of accuracy: halving $h$ cuts its error by $2^4 = 16$, not $4$.

It also gets a bonus degree. It fits a parabola through three points, yet it integrates cubics exactly, because the cubic's extra error is odd about the middle point and cancels between the two halves. You get one degree more than you paid for.

There is a neat way to see where it comes from. [[mathematics/07-applied-and-computational/01-numerical-methods/11-numerical-integration/01-riemann-sums|Riemann Sums]] showed that on smooth curves the midpoint error is about half the trapezoidal error with the opposite sign. So the blend that cancels them is

$$S = \frac{2M + T}{3}.$$

In words: two parts midpoint to one part trapezoid. Written out over each pair of strips, that blend is exactly Simpson's 1/3 rule.

## Worked example 1: Simpson against the trapezoid
<!-- bite: f59c65e2-3578-4429-8f76-5df726553d9c -->

Estimate $\int_0^\pi \sin x\,dx$ with four strips, by the trapezoidal rule and by Simpson's 1/3 rule. The exact value is $2$.

What we know: $f = \sin x$, $a = 0$, $b = \pi$, $n = 4$. What we want: $T = ?$ and $S = ?$

$$\begin{aligned}
h &= \frac{\pi - 0}{4} = \frac{\pi}{4} = 0.785398 \\
f_0, f_1, f_2, f_3, f_4 &= \sin 0,\ \sin\tfrac{\pi}{4},\ \sin\tfrac{\pi}{2},\ \sin\tfrac{3\pi}{4},\ \sin\pi \\
&= 0,\ 0.70711,\ 1,\ 0.70711,\ 0 \\
T &= h\left(\tfrac{f_0}{2} + f_1 + f_2 + f_3 + \tfrac{f_4}{2}\right) \\
&= 0.785398 \times (0 + 0.70711 + 1 + 0.70711 + 0) \\
&= 0.785398 \times 2.41421 = 1.89612 \\
S &= \frac{h}{3}\left(f_0 + 4f_1 + 2f_2 + 4f_3 + f_4\right) \\
&= 0.261799 \times (0 + 2.82843 + 2 + 2.82843 + 0) \\
&= 0.261799 \times 7.65685 = 2.00456
\end{aligned}$$

Same five values of $\sin x$. The trapezoid is under by $0.104$; Simpson is over by $0.0046$, more than twenty times closer.

![sin x from 0 to π with the same five points: the trapezoid's straight tops give 1.8961, under by 0.104; Simpson's two parabolas hug the curve and give 2.0046, over by 0.0046](../../../images/sweep-quad-simpson.svg)

## Worked example 2: halving Simpson's step
<!-- bite: e074aa6b-efa6-4f5c-bcd6-78755d5da1ca -->

Simpson's rule on $\int_0^\pi \sin x\,dx$ gives $2.09440$ with $n = 2$, $2.00456$ with $n = 4$ and $2.000269$ with $n = 8$. How fast does the error shrink?

What we know: the three estimates, exact $= 2$. What we want: each error $= ?$ and each ratio $= ?$

First check the $n = 2$ value: $h = \frac{\pi}{2}$, so

$$S_2 = \frac{\pi/2}{3}\left(0 + 4 \times 1 + 0\right) = \frac{\pi}{6} \times 4 = 2.09440.$$

$$\begin{aligned}
e_2 &= 2.09440 - 2 = 0.09440 \\
e_4 &= 2.00456 - 2 = 0.00456 \\
e_8 &= 2.000269 - 2 = 0.000269 \\
e_2 / e_4 &= 0.09440 / 0.00456 = 20.7 \\
e_4 / e_8 &= 0.00456 / 0.000269 = 16.9
\end{aligned}$$

The ratio settles towards $16 = 2^4$ as the strips get thinner: Simpson is $O(h^4)$. With $n = 2$ the strips are still too wide for the pattern to be exact.

## Worked example 3: Simpson's 3/8 rule
<!-- bite: 94a29910-74e4-4cd0-98b5-ddf3d1713ee0 -->

Estimate $\int_0^3 x^3\,dx$ with three strips. The exact value is $\frac{3^4}{4} = 20.25$.

What we know: $f = x^3$, $a = 0$, $b = 3$, $n = 3$. What we want: the estimate $= ?$

Three strips is odd, so the 1/3 rule cannot be used; three is a multiple of three, so the 3/8 rule can.

$$\begin{aligned}
h &= \frac{3 - 0}{3} = 1 \\
f_0, f_1, f_2, f_3 &= 0,\ 1,\ 8,\ 27 \\
\text{estimate} &= \frac{3h}{8}\left(f_0 + 3f_1 + 3f_2 + f_3\right) \\
&= \frac38\left(0 + 3 + 24 + 27\right) \\
&= \frac38 \times 54 = 20.25
\end{aligned}$$

Exact, because the 3/8 rule fits a cubic through four points, and $x^3$ is a cubic.

## Gaussian quadrature
<!-- bite: db9acc01-57bf-4c06-b638-826d60afc172 -->

Newton–Cotes fixes the points and chooses only the weights. Gauss chooses the points too:

$$\int_{-1}^{1} f(x)\,dx \approx \sum_{i=1}^{n} w_i\,f(x_i).$$

With $n$ points there are $2n$ free numbers, $n$ nodes and $n$ weights, so the rule can be made exact for polynomials up to degree $2n - 1$. Newton–Cotes with $n$ points only reaches about degree $n$.

| Points $n$ | Nodes $x_i$ | Weights $w_i$ | Exact up to degree |
|---|---|---|---|
| 1 | $0$ | $2$ | 1 |
| 2 | $\pm\frac{1}{\sqrt3} = \pm 0.57735$ | $1, 1$ | 3 |
| 3 | $0,\ \pm\sqrt{0.6} = \pm 0.77460$ | $\frac89,\ \frac59, \frac59$ | 5 |

The nodes are the roots of the Legendre polynomial $P_n$. Programs compute them by the Golub–Welsch algorithm, which is an eigenvalue problem ([[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues-2|Eigenvalues 2]]).

**Function evaluations are usually the whole cost**, so twice the degree for the same count is a big win. This is why finite-element codes integrate with Gauss points: a 2 × 2 grid of Gauss points is enough for a quadratic element in 2D.

## Seeing Gauss beat the trapezoid
<!-- bite: 8071a823-0360-4d08-a6b7-d108638bcaa7 -->

![f(x) = x³ + x² + 1 on [−1, 1], true area 8/3. Two Gauss points at ±0.577 with weight 1 each give 1.141 + 1.526 = 2.667, exact; the trapezoid through the ends −1 and 1 gives 4](../../../images/sweep-quad-gauss.svg)

Two evaluations each on $\int_{-1}^{1}(x^3 + x^2 + 1)\,dx = \tfrac83$. The trapezoid uses the ends: $\tfrac22\,(1 + 3) = 4$. Gauss uses $x = \pm\tfrac{1}{\sqrt3} = \pm 0.577$ with weights $1$: $1.141 + 1.526 = 2.667$, exact. Two points are exact for this cubic, degree $2n - 1 = 3$.

## Gauss on any interval
<!-- bite: 90f863d4-7036-4ff9-b2bd-8a5e24a1845b -->

The table is for $[-1, 1]$. For $\int_a^b f(x)\,dx$, stretch and shift the nodes onto $[a, b]$:

$$x = \frac{b - a}{2}\,t + \frac{a + b}{2}, \qquad \int_a^b f(x)\,dx \approx \frac{b - a}{2}\sum_i w_i\,f(x_i).$$

In words: map each table node $t_i$ to its place in $[a, b]$, evaluate $f$ there, and multiply the weighted sum by half the interval's width.

**Variants for awkward integrands:** Gauss–Laguerre for $\int_0^\infty$ with an $e^{-x}$ factor, Gauss–Hermite for an $e^{-x^2}$ factor (used for Gaussian expectations in ML and in the [[robotics/14-state-estimation-and-filtering|unscented Kalman filter]]), and Gauss–Chebyshev.

**Gauss–Kronrod** adds $n + 1$ points to an $n$-point Gauss rule while reusing the originals, giving a more accurate estimate and so an error estimate for free. `scipy.integrate.quad` (the QUADPACK library) is built on it.

## Worked example 4: two-point Gauss on [1, 3]
<!-- bite: 9685db90-a0a1-44eb-9001-5a42a8e06e46 -->

Estimate $\int_1^3 \frac{1}{x}\,dx$ with two-point Gauss, and compare with the trapezoid's two points. The exact value is $\ln 3 = 1.09861$.

What we know: $f = \frac1x$, $a = 1$, $b = 3$, $t = \pm 0.57735$, $w = 1, 1$. What we want: the estimate $= ?$

$$\begin{aligned}
\frac{b - a}{2} &= \frac{3 - 1}{2} = 1, \qquad \frac{a + b}{2} = \frac{1 + 3}{2} = 2 \\
x_1 &= 1 \times (-0.57735) + 2 = 1.42265 \\
x_2 &= 1 \times 0.57735 + 2 = 2.57735 \\
f(x_1) &= \frac{1}{1.42265} = 0.70291 \\
f(x_2) &= \frac{1}{2.57735} = 0.38800 \\
\text{Gauss} &= 1 \times (1 \times 0.70291 + 1 \times 0.38800) = 1.09091 \\
\text{Gauss} - \ln 3 &= 1.09091 - 1.09861 = -0.0077 \\
\text{Trapezoid} &= \frac{3 - 1}{2}\left(f(1) + f(3)\right) = 1 \times (1 + 0.33333) = 1.33333 \\
\text{Trapezoid} - \ln 3 &= 1.33333 - 1.09861 = +0.2347
\end{aligned}$$

Two evaluations each: Gauss is about thirty times closer, only because it chose where to look.

![1/x from 1 to 3: Gauss samples at x = 1.423 and 2.577 with weight 1 each, 0.7029 + 0.3880 = 1.0909, off by 0.0077; the trapezoid's dashed chord through the ends gives 1.3333, off by 0.235](../../../images/sweep-quad-gauss-interval.svg)

## Common pitfalls with quadrature rules
<!-- bite: 88d7fad4-3f51-4d66-8e7f-62ad9618a9eb -->

1. **Simpson's 1/3 rule with an odd number of strips.** It works in pairs. Use one 3/8 panel for three of the strips, or change $n$.
2. **Mixing up the 1/3 weights.** The pattern is $1, 4, 2, 4, \dots, 2, 4, 1$: fours on odd-numbered points, twos on even inner ones.
3. **Using the $[-1, 1]$ Gauss nodes on another interval unchanged.** Map them with $x = \frac{b - a}{2}t + \frac{a + b}{2}$, and multiply by $\frac{b - a}{2}$.
4. **High-degree Newton–Cotes.** Negative weights make it unstable; use composite rules or Gauss.
5. **Not testing the rule.** Integrate a polynomial your rule should get exactly, such as $x^3$ for Simpson, and check you get it to machine precision. It catches bugs at once.

## Check your understanding
<!-- bite: 90ed5566-7cb9-4301-a0d5-041e3a472dfe -->

Try each one before you open the answer.

1. <!-- q: mcq id="8bb3d354" -->
   Simpson's rule and the trapezoidal rule use the same five function values. Why is Simpson's usually far more accurate?

   - [ ] It evaluates the function at extra hidden points
   - [x] It fits parabolas instead of straight lines, so its error is $O(h^4)$ rather than $O(h^2)$
   - [ ] It uses Gauss points
   - [ ] It only works on polynomials

   <details><summary>Answer</summary>

   It fits a parabola through each group of three points instead of a straight line through each pair, so its error is $O(h^4)$. The function values are the same; only the weights change.

   </details>

2. <!-- q: mcq id="0dfe2ca3" -->
   You halve the step of a composite Simpson's rule on a smooth function. By about how much does the error shrink?

   - [ ] 2 times
   - [ ] 4 times
   - [ ] 8 times
   - [x] 16 times

   <details><summary>Answer</summary>

   About 16 times. Simpson's error is $O(h^4)$, and $2^4 = 16$.

   </details>

3. <!-- q: mcq id="4dd76664" -->
   Up to what polynomial degree is a three-point Gaussian rule exact?

   - [ ] 2
   - [ ] 3
   - [x] 5
   - [ ] 6

   <details><summary>Answer</summary>

   Degree 5. An $n$-point Gauss rule is exact up to degree $2n - 1 = 5$, because it has $2n = 6$ free numbers.

   </details>

4. <!-- q: mcq id="87f6d622" -->
   You have measurements at 7 equally spaced points, so 6 strips. Which rule can you use on all of them at once?

   - [x] Simpson's 1/3 rule, since 6 strips is even
   - [ ] Only the 3/8 rule
   - [ ] Two-point Gauss
   - [ ] None; you need an odd number of strips

   <details><summary>Answer</summary>

   Simpson's 1/3 rule, since 6 strips is even. (The 3/8 rule would also work, since 6 is a multiple of 3, but the 1/3 rule is a little more accurate.) Gauss needs values at its own points, which a table at equal spacing does not have.

   </details>

## Check your understanding: worked problems
<!-- bite: d1f726ed-2bf0-426e-a0f3-5445f3e75d94 -->

1. <!-- q: exact id="996c0c64" answer="4" tolerance="0.0001" -->
   Estimate $\int_0^2 x^3\,dx$ with Simpson's 1/3 rule and two strips.

   <details><summary>Answer</summary>

   What we know: $f = x^3$, $a = 0$, $b = 2$, $n = 2$. What we want: $S = ?$

   $$\begin{aligned}
   h &= 1 \\
   f_0, f_1, f_2 &= 0, 1, 8 \\
   S &= \frac{1}{3}(0 + 4 \times 1 + 8) = \frac{12}{3} = 4
   \end{aligned}$$

   So $S = 4$, which is exact: $\int_0^2 x^3\,dx = \frac{16}{4} = 4$. Simpson integrates cubics exactly.

   </details>

2. <!-- q: exact id="8ed8e446" answer="0.7469" tolerance="0.0005" -->
   Estimate $\int_0^1 e^{-x^2}\,dx$ with Simpson's 1/3 rule and two strips. Give 4 decimal places.

   <details><summary>Answer</summary>

   What we know: $f = e^{-x^2}$, $a = 0$, $b = 1$, $n = 2$. What we want: $S = ?$

   $$\begin{aligned}
   h &= 0.5 \\
   f_0 &= e^{0} = 1 \\
   f_1 &= e^{-0.25} = 0.77880 \\
   f_2 &= e^{-1} = 0.36788 \\
   S &= \frac{0.5}{3}(1 + 4 \times 0.77880 + 0.36788) \\
   &= 0.166667 \times 4.48308 = 0.74718
   \end{aligned}$$

   So $S = 0.7472$, within $0.0004$ of the true $0.746824$, from three function values.

   </details>

3. <!-- q: exact id="6c55a438" answer="6.2222" tolerance="0.0005" -->
   Estimate $\int_0^2 x^4\,dx$ with two-point Gauss. Give 4 decimal places, and compare with the exact value $\frac{32}{5} = 6.4$.

   <details><summary>Answer</summary>

   What we know: $f = x^4$, $a = 0$, $b = 2$, $t = \pm 0.57735$. What we want: the estimate $= ?$

   $$\begin{aligned}
   \frac{b - a}{2} &= 1, \qquad \frac{a + b}{2} = 1 \\
   x_1 &= 1 - 0.57735 = 0.42265, \qquad x_1^4 = 0.03191 \\
   x_2 &= 1 + 0.57735 = 1.57735, \qquad x_2^4 = 6.19031 \\
   \text{estimate} &= 1 \times (0.03191 + 6.19031) = 6.22222
   \end{aligned}$$

   So the estimate is $6.2222$, under the exact $6.4$ by $0.178$. Two-point Gauss is exact only up to degree 3, and $x^4$ is degree 4.

   </details>

## Before moving on
<!-- bite: dd4c3ca2-5ef3-476d-9b01-a73b26c51fbf -->

You can apply Simpson's 1/3 and 3/8 rules by hand, explain where Simpson's extra accuracy comes from, check its $O(h^4)$ rate, and use two-point Gauss on any interval. These rules use the same spacing everywhere. The next part spends effort only where the function is hard, deals with singular and high-dimensional integrals, and looks at differentiation, the operation that goes the other way.

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/11-numerical-integration/02-quadrature-rules-2|Quadrature Rules 2: Adaptive, Monte Carlo and Numerical Differentiation]]: adaptive Simpson, singularities, Monte Carlo and the central difference.

---

## Related
<!-- bite: 19287f9a-0735-470d-ada4-87c14d7c6973 -->

- [[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation-1|Interpolation and Approximation 1]]: quadrature rules are integrated interpolants
- [[mathematics/07-applied-and-computational/01-numerical-methods/13a-finite-differences-for-pdes-by-hand|Finite Differences for PDEs by Hand]] and [[continuum-mechanics/13-computational-methods-and-fem|FEM]]: the biggest users of Gauss points
- [[mathematics/07-applied-and-computational/01-numerical-methods/11-numerical-integration/index|Numerical Integration]]

## About this lesson
<!-- bite: 52172e01-ba40-463d-9185-bab2f047fef3 -->

**Level:** Intermediate. **Covers:** Newton–Cotes rules, Simpson's 1/3 and 3/8 rules and their error, Gaussian quadrature and how to move it onto any interval, and Gauss–Kronrod. Part 1 of 2 on quadrature rules. **Sources:** Burden and Faires, *Numerical Analysis*; Davis and Rabinowitz, *Methods of Numerical Integration*. Every number in the pictures is computed and checked by `scripts/diagrams/maths_sweep7.py`.
