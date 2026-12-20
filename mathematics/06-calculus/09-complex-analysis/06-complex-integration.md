---
id: b0b6288c-6f8e-4256-b663-279f67f32a28
---

# Complex Integration

**A complex integral $\int_C f(z)\,dz$ is taken along a path $C$ in the plane: describe the path by $z(t)$, substitute, and integrate $f(z(t))\,z'(t)$ over $t$; the one integral to know by heart is $\oint (z - z_0)^n\,dz$ round a circle, which is $2\pi i$ for $n = -1$ and 0 otherwise, and the ML inequality bounds any integral you cannot compute.**

## Before you start
<!-- bite: bf49a136-662b-4b79-86e4-0b2527635f36 -->

You should have worked through [[mathematics/06-calculus/09-complex-analysis/03-analytic-functions|Analytic Functions]], and be able to integrate polynomials and $e^{kt}$.

After this lesson you will be able to:

1. tell a path, a smooth arc, a contour and a simple closed contour apart;
2. parametrise segments, circles and arcs;
3. evaluate $\int_C f(z)\,dz$ by parametrising;
4. use the key integral $\oint(z - z_0)^n\,dz$;
5. bound an integral with the ML inequality.

## What a complex integral is
<!-- bite: f0b23c0c-e5db-4c0e-97b4-728c529775e0 -->

A **path** (arc) is a curve $z(t) = x(t) + iy(t)$, $a \le t \le b$. It is **smooth** if $z'(t)$ is continuous and never 0. A **contour** is a path made of finitely many smooth pieces joined end to end, such as the sides of a triangle. A **simple closed contour** returns to its start without crossing itself; its **positive** direction is anticlockwise, with the inside on the left. An integral round a closed contour is written $\oint$.

The **contour integral** is defined by $\int_C f(z)\,dz = \int_a^b f(z(t))\,z'(t)\,dt$. Splitting $f = u + iv$ and $dz = dx + i\,dy$ shows it is two real line integrals: $\int_C(u\,dx - v\,dy) + i\int_C(v\,dx + u\,dy)$.

The value does not depend on how you parametrise the same path in the same direction.

## Think of it like this
<!-- bite: 496d8157-24dd-4d45-b3fa-cf5bad5c4841 -->

Think of walking a route across a field while a wind blows. At each step you add up how much the wind pushes along your step. The total depends on the wind and on your route. A complex integral adds up $f(z)$ times each small step $dz$, where both are complex numbers, so multiplying also turns the contribution.

Where it stops matching: for a real wind the total usually depends on the route, but for analytic $f$ (Cauchy's theorem, next lesson) it often does not.

## Properties
<!-- bite: 344c9633-c316-4d31-b114-0cc56a7d82f4 -->

- **Linear:** $\int_C(\alpha f + \beta g)\,dz = \alpha\int_C f\,dz + \beta\int_C g\,dz$.
- **Reversing the direction changes the sign:** $\int_{-C}f\,dz = -\int_C f\,dz$.
- **Adding pieces:** if $C$ is $C_1$ followed by $C_2$, $\int_C = \int_{C_1} + \int_{C_2}$.

**A path integral against a contour integral (2025/26 Q2a):** a path integral is taken along any arc between two points; a contour integral is taken along a contour, a piecewise-smooth curve, and is usually a closed one ($\oint$) traversed in the positive direction.

## Standard parametrisations
<!-- bite: 9a370c67-abc7-4d1f-907f-086b91e024c2 -->

- **Segment from $z_1$ to $z_2$:** $z = z_1 + t(z_2 - z_1)$, $0 \le t \le 1$, so $dz = (z_2 - z_1)\,dt$.
- **Circle $|z - z_0| = \rho$, anticlockwise:** $z = z_0 + \rho e^{i\theta}$, $0 \le \theta \le 2\pi$, so $dz = i\rho e^{i\theta}\,d\theta$.
- **Upper semicircle $|z| = \rho$:** $z = \rho e^{i\theta}$, $0 \le \theta \le \pi$.
- **Horizontal or vertical sides:** use $x$ or $y$ itself: $z = x + ic$ with $dz = dx$, or $z = c + iy$ with $dz = i\,dy$.

**Class example:** from $A(3, 1)$ to $B(5, 7)$ the line is $y = 3x - 8$, so $z = t + i(3t - 8)$, $3 \le t \le 5$. The reverse direction is $z = (5 - T) + i(7 - 3T)$, $0 \le T \le 2$.

## Worked example 1: round a triangle two ways (2025/26 Q2b)
<!-- bite: 8cb95dcc-3993-46ba-82b3-a8b9497286b1 -->

**What we know:** $f(z) = z$, triangle $A(2, 2)$, $B(6, 2)$, $C(6, 3)$. Compare $A \to B \to C$ with $A \to C$.

1. **$AB$:** $z = x + 2i$, $dz = dx$, $2 \le x \le 6$: $\int_2^6(x + 2i)\,dx = \left[\tfrac{x^2}2 + 2ix\right]_2^6 = 16 + 8i$.
2. **$BC$:** $z = 6 + iy$, $dz = i\,dy$, $2 \le y \le 3$: $\int_2^3(6 + iy)\,i\,dy = \left[6iy - \tfrac{y^2}2\right]_2^3 = 6i - \tfrac52$.
3. **$A \to B \to C$:** $16 + 8i - \tfrac52 + 6i = \tfrac{27}2 + 14i$.
4. **$AC$:** $z = 2 + 2i + t(4 + i)$, $dz = (4 + i)\,dt$: $\int_0^1[(2 + 2i) + t(4 + i)](4 + i)\,dt = (2 + 2i)(4 + i) + \tfrac{(4 + i)^2}2 = (6 + 10i) + \tfrac{15 + 8i}2 = \tfrac{27}2 + 14i$.

The two routes agree because $f(z) = z$ is analytic everywhere. Check: $\left[\tfrac{z^2}2\right]_{2 + 2i}^{6 + 3i} = \tfrac{27 + 36i}2 - 4i = \tfrac{27}2 + 14i$.

## Seeing the two routes
<!-- bite: 30a3a2b4-1e6e-4bb0-b29b-c02202ce5165 -->

![The triangle of 2025/26 Q2b: A(2, 2), B(6, 2), C(6, 3). Integrating f(z) = z along A → B → C (blue) and straight along A → C (orange) gives the same value, 27/2 + 14i, because z is analytic everywhere.](../../images/ssg433-triangle.svg)

## When the route matters
<!-- bite: 8c8ccf88-18b1-4188-9135-16ea28904efb -->

Repeat with $f(z) = \bar z$, which is analytic nowhere:

1. **$AB$:** $\int_2^6(x - 2i)\,dx = 16 - 8i$.
2. **$BC$:** $\int_2^3(6 - iy)\,i\,dy = \int_2^3(6i + y)\,dy = \tfrac52 + 6i$.
3. **$A \to B \to C$:** $\tfrac{37}2 - 2i$.
4. **$AC$:** $(4 + i)\int_0^1[(2 - 2i) + t(4 - i)]\,dt = (4 + i)(4 - \tfrac52i) = \tfrac{37}2 - 6i$.

The routes differ by $4i$. For non-analytic integrands, always parametrise each piece of the given path.

## The key integral
<!-- bite: 4377c806-6f5a-41ee-ad05-ce47109a842a -->

**For the circle $|z - z_0| = \rho$ taken anticlockwise, and any whole number $n$:**

- $\oint(z - z_0)^n\,dz = 2\pi i$ if $n = -1$, and $0$ for every other $n$.

**Proof:** put $z - z_0 = \rho e^{i\theta}$, $dz = i\rho e^{i\theta}\,d\theta$. The integral becomes $i\rho^{n+1}\int_0^{2\pi}e^{i(n+1)\theta}\,d\theta$. If $n = -1$ the integrand is 1 and the result is $2\pi i$. Otherwise $\int_0^{2\pi}e^{i(n+1)\theta}\,d\theta = \left[\frac{e^{i(n+1)\theta}}{i(n+1)}\right]_0^{2\pi} = 0$. ∎

The answer does not depend on $\rho$. Almost everything in the next three lessons comes back to this integral.

## The ML inequality
<!-- bite: 4f775381-ba16-4017-a78f-09148c41fbf2 -->

If $|f(z)| \le M$ at every point of $C$ and $C$ has length $L$, then $\left|\int_C f(z)\,dz\right| \le ML$.

It follows from $\left|\int f\,dz\right| \le \int|f|\,|dz|$: the size of a sum is at most the sum of the sizes.

**Class example:** bound $\int_C\frac{dz}{z^2 + 1}$ on the upper semicircle $|z| = 2$.

1. **$M$:** by the triangle inequality, $|z^2 + 1| \ge |z|^2 - 1 = 3$ on $C$, so $\left|\frac1{z^2 + 1}\right| \le \frac13$.
2. **$L$:** half of a circle of radius 2: $L = 2\pi$.
3. **Bound:** $\left|\int_C\right| \le \frac13 \cdot 2\pi = \frac{2\pi}3$.

The ML inequality is how one proves that integrals over large or small arcs vanish in the limit.

## Your turn: an upper semicircle
<!-- bite: 4c74e329-a9e5-456b-bb43-b8ef9f748e12 -->

Evaluate $\int_C\frac{dz}{z}$ along the upper half of $|z| = 1$ from $1$ to $-1$.

<details><summary>Check</summary>

$z = e^{i\theta}$, $0 \le \theta \le \pi$, $dz = ie^{i\theta}\,d\theta$, so $\int_0^\pi\frac{ie^{i\theta}}{e^{i\theta}}\,d\theta = i\pi$. (The full circle gives $2\pi i$, as the key integral says.)

</details>

## Common pitfalls
<!-- bite: 66efb4ee-8faf-4e7f-851c-9a07b7508fe8 -->

1. **Leaving out $z'(t)$.** The integral is $\int f(z(t))\,z'(t)\,dt$; on a vertical side $dz = i\,dy$, not $dy$.
2. **Going round the wrong way.** Positive is anticlockwise; a clockwise contour flips the sign.
3. **Using an antiderivative for $\bar z$ or $|z|$.** They are not analytic; parametrise.
4. **Forgetting the $i$ in $dz = i\rho e^{i\theta}\,d\theta$.** Without it, $\oint dz/z$ comes out as $2\pi$.
5. **Using $|z^2 + 1| \le |z|^2 + 1$ to bound $1/|z^2 + 1|$.** For an upper bound on $|f|$ you need a lower bound on the denominator: $|z|^2 - 1$.

## Check your understanding
<!-- bite: abdec1be-771d-47c3-a131-083cd5a2d060 -->

1. <!-- q: mcq id="57d007f2-0de0-448f-b116-5706ac9546fa" -->
   What is $\oint_{|z - 2| = 3}\frac{dz}{(z - 2)^2}$?

   - [ ] $2\pi i$
   - [x] 0
   - [ ] $4\pi i$
   - [ ] $\pi i$

   <details><summary>Answer</summary>

   The key integral with $n = -2$ is 0.

   </details>

2. <!-- q: mcq id="16d18993-1802-4fe7-97a4-7a712b2c1b81" -->
   On the vertical segment $z = 3 + iy$, $0 \le y \le 1$, what is $dz$?

   - [ ] $dy$
   - [x] $i\,dy$
   - [ ] $3\,dy$
   - [ ] $(3 + i)\,dy$

   <details><summary>Answer</summary>

   $z'(y) = i$, so $dz = i\,dy$.

   </details>

3. <!-- q: open id="6fe23732-d199-4dca-baca-291c485ef450" -->
   Evaluate $\int_C z^2\,dz$ along the segment from 0 to $1 + i$.

   <details><summary>Answer</summary>

   $z = t(1 + i)$, $dz = (1 + i)\,dt$: $\int_0^1 t^2(1 + i)^3\,dt = \frac{(1 + i)^3}3 = \frac{-2 + 2i}3$.

   </details>

## Before moving on
<!-- bite: 2758e387-8177-4159-9013-0dc2b7ae396c -->

You can parametrise contours, evaluate complex integrals and bound them. **Next:** [[mathematics/06-calculus/09-complex-analysis/07-cauchys-theorem-and-integral-formula|Cauchy's Theorem and Integral Formula]], which makes most of these integrals quick.

## Related
<!-- bite: 584f5d71-bbb3-4b39-808a-571c8090f06d -->

- [[mathematics/06-calculus/09-complex-analysis/ssg-433-question-bank|SSG 433 question bank]]: question 2

## About this lesson
<!-- bite: 0105c006-9699-43d1-91c9-2cdf05f43b49 -->

**Level:** Intermediate. **Covers:** paths, contours and orientation, parametrisation, the definition and properties of the contour integral, path dependence for non-analytic integrands, the key integral of $(z - z_0)^n$, and the ML inequality. **Sources:** the SSG 433 class notes (sections 9 and 10) and the 2025/26 paper. Every integral is integrated numerically along its path, and the picture drawn, by `scripts/diagrams/complex_ssg433.py`.
