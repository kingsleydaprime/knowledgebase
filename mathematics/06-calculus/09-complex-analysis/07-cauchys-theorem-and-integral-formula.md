---
id: 962bd5fd-15d4-487b-bf4b-201710846016
---

# Cauchy's Theorem and Integral Formula

**If $f$ is analytic on and inside a simple closed contour, $\oint f\,dz = 0$ (the Cauchy–Goursat theorem); so a contour can be shrunk or stretched without changing the integral as long as it crosses no singular point, integrals of analytic functions depend only on their endpoints, and closed integrals of rational functions reduce to $2\pi i$ times the partial-fraction coefficients of the enclosed poles.**

## Before you start
<!-- bite: 138da147-e09b-496d-81d5-f8223d9a9f1e -->

You should have worked through [[mathematics/06-calculus/09-complex-analysis/06-complex-integration|Complex Integration]] (the key integral) and know [[mathematics/06-calculus/03-calculus-2/02-partial-fractions|partial fractions]].

After this lesson you will be able to:

1. state the Cauchy–Goursat theorem and sketch its proof;
2. deform a contour, and use the extended theorem for regions with holes;
3. evaluate $\oint$ of a rational function by partial fractions, with contours in either direction;
4. use antiderivatives for analytic integrands;
5. decide which poles a contour encloses.

The second half of the topic, Cauchy's integral formula, is in the optional part 07a, Cauchy's Integral Formula, which follows this lesson.

## What Cauchy's theorem is
<!-- bite: fc925c6e-45d8-4c36-bd22-607144258ea5 -->

**The Cauchy–Goursat theorem.** If $f$ is analytic at every point on and inside a simple closed contour $C$, then $\oint_C f(z)\,dz = 0$.

So for analytic functions, closed integrals vanish. Everything interesting comes from the points where $f$ is **not** analytic, the singular points, and the rest of complex integration is about handling them.

## Think of it like this
<!-- bite: f3cfb940-8f2e-4c46-8303-bfc85472d435 -->

Think of walking round a closed loop on a hillside and adding up every rise and fall. You end where you started, so the total change in height is zero, whatever loop you choose. An analytic function behaves like the smooth hillside. A singular point is like a well with no bottom inside the loop: then the loop can come back with a non-zero total.

Where it stops matching: on a real hill every closed loop gives zero, but a complex function's well (a pole) can give $2\pi i$ times something.

## Proof sketch
<!-- bite: e8ebfce6-b5e8-48fe-a129-986efce98cdb -->

**Cauchy's version** assumes $f'$ is continuous. Write $\oint f\,dz = \oint(u\,dx - v\,dy) + i\oint(v\,dx + u\,dy)$ and apply Green's theorem, $\oint(P\,dx + Q\,dy) = \iint(Q_x - P_y)\,dA$, to each:

1. real part: $\iint(-v_x - u_y)\,dA = 0$, because $u_y = -v_x$;
2. imaginary part: $\iint(u_x - v_y)\,dA = 0$, because $u_x = v_y$.

Both vanish by the Cauchy–Riemann equations. **Goursat** later proved the theorem without assuming $f'$ continuous, which is why it carries both names.

## Deforming a contour
<!-- bite: b0505b2b-14fd-46cd-b9bc-7ab50ed90809 -->

Suppose $C_1$ and $C_2$ are simple closed contours, both anticlockwise, with $C_2$ inside $C_1$, and $f$ is analytic in the region between them. Then $\oint_{C_1}f\,dz = \oint_{C_2}f\,dz$.

So **a contour can be shrunk or stretched without changing the integral, as long as it never passes over a singular point.**

**Consequence:** for any simple closed contour $C$ round $z_0$, anticlockwise, $\oint_C\frac{dz}{z - z_0} = 2\pi i$, because $C$ can be shrunk to a small circle about $z_0$, where the key integral applies. The same holds for every power: $\oint_C(z - z_0)^n\,dz = 0$ for $n \ne -1$.

## The extended theorem
<!-- bite: ab5bee7b-d0f6-4663-aec3-1ea2a8e5a8bb -->

**For a region with holes:** let $C$ be an outer contour and $C_1, \dots, C_n$ contours inside it, all anticlockwise, not overlapping, with $f$ analytic in the region inside $C$ and outside every $C_k$. Then $\oint_C f\,dz = \sum_k\oint_{C_k}f\,dz$.

In practice: draw a small circle round each singular point inside $C$; the integral round $C$ is the sum of the integrals round the small circles.

## Worked example 1: round a square (class examples)
<!-- bite: dbb34c5f-ce03-4cb4-961b-03747da4d40e -->

**$C$ is the square of side 4 centred at the origin, anticlockwise.**

1. **$\oint_C\frac{3}{z + i}\,dz$:** the only singular point is $z = -i$, which is inside (the square reaches 2 in each direction). The integral is $3 \cdot 2\pi i = 6\pi i$.
2. **$\oint_C\frac{3z}{z + i}\,dz$:** write $\frac{3z}{z + i} = 3 - \frac{3i}{z + i}$. The constant 3 integrates to 0 (it is entire), and the second term gives $-3i \cdot 2\pi i = 6\pi$.
3. **$\oint_C\frac{e^z}{z - 5}\,dz$:** the singular point 5 is outside the square, so $\frac{e^z}{z - 5}$ is analytic on and inside $C$, and the integral is **0**.

## Worked example 2: several contours (2025/26 Q2c)
<!-- bite: 6177ea56-7119-4d5e-af25-e5a74afb31d9 -->

**What we know:** $f(z) = \dfrac{4z^2 + 11z - 3}{z^3 + 2z^2 - z - 2}$, integrated round three contours: $A$ round $z = 1$ (anticlockwise), $B$ round $z = -1$ (clockwise), $C$ round $z = -2$ (anticlockwise), as in the class figure.

1. **Factorise:** $z^3 + 2z^2 - z - 2 = z^2(z + 2) - (z + 2) = (z - 1)(z + 1)(z + 2)$.
2. **Partial fractions:** $f = \dfrac{2}{z - 1} + \dfrac{5}{z + 1} - \dfrac{3}{z + 2}$ (cover-up: at $z = 1$, $\frac{4 + 11 - 3}{2 \cdot 3} = 2$; at $z = -1$, $\frac{4 - 11 - 3}{(-2)(1)} = 5$; at $z = -2$, $\frac{16 - 22 - 3}{(-3)(-1)} = -3$).
3. **Each enclosed term** gives $2\pi i$ times its coefficient, with a minus sign for a clockwise contour; terms whose pole is outside give 0.
4. **$A$:** $2 \cdot 2\pi i = 4\pi i$. **$B$ (clockwise):** $-5 \cdot 2\pi i = -10\pi i$. **$C$:** $-3 \cdot 2\pi i = -6\pi i$.
5. **Total:** $4\pi i - 10\pi i - 6\pi i = -12\pi i$.

If your paper's figure encloses different poles, apply the same rule to the poles it encloses.

## Seeing the contours
<!-- bite: 647f5787-fa67-49f7-94d5-ed89398d4359 -->

![Partial fractions with several contours (as in 2025/26 Q2c): f = 2/(z − 1) + 5/(z + 1) − 3/(z + 2). Contour A runs anticlockwise round z = 1 (+4πi), contour B clockwise round z = −1 (−10πi), contour C anticlockwise round z = −2 (−6πi): a total of −12πi.](../../images/ssg433-contours.svg)

## Worked example 3: poles inside and outside (2025/26 Q3b)
<!-- bite: c32035e3-2c53-40ea-96f0-04ba252e5bb4 -->

**$\oint_{|z| = 2}\left[\dfrac{4}{z - 1} - \dfrac{5}{z + 4}\right]dz$.**

1. $|1| = 1 < 2$: the pole at 1 is inside.
2. $|-4| = 4 > 2$: the pole at $-4$ is outside, so that term is analytic on and inside the circle and gives 0.
3. **Result:** $4 \cdot 2\pi i = 8\pi i$.

## Antiderivatives and path independence
<!-- bite: 62667e51-c8b1-4c4b-95f5-fbd2f8fae69f -->

If $f$ is analytic in a simply connected domain $D$, then $\int_{z_1}^{z_2}f\,dz$ is the same along every path in $D$, and equals $F(z_2) - F(z_1)$ for any $F$ with $F' = f$.

**Why:** two paths from $z_1$ to $z_2$ form a closed contour, whose integral is 0 by Cauchy–Goursat.

**Class example:** $\int_{1+i}^{3+4i}z^2\,dz = \left[\tfrac{z^3}3\right]_{1+i}^{3+4i}$. Since $(3 + 4i)^3 = -117 + 44i$ and $(1 + i)^3 = -2 + 2i$, the result is $\frac{-115 + 42i}{3} = -\frac{115}3 + 14i$.

## Worked example 4: along a circle (2025/26 Q4c)
<!-- bite: 93918537-fd99-47d8-9621-51d6d406c1fa -->

**$\int(4z^2 - 3iz)\,dz$ from $3 + 4i$ to $4 - 3i$ along $|z| = 5$.**

1. The integrand is a polynomial, so entire: the path along the circle does not matter.
2. **Antiderivative:** $F(z) = \frac43z^3 - \frac32iz^2$.
3. **Powers:** $(4 - 3i)^2 = 7 - 24i$, $(4 - 3i)^3 = -44 - 117i$; $(3 + 4i)^2 = -7 + 24i$, $(3 + 4i)^3 = -117 + 44i$.
4. $F(4 - 3i) = \frac43(-44 - 117i) - \frac32i(7 - 24i) = -\frac{176}3 - 156i - \frac{21}2i - 36$.
5. $F(3 + 4i) = \frac43(-117 + 44i) - \frac32i(-7 + 24i) = -156 + \frac{176}3i + \frac{21}2i + 36$.
6. **Subtract:** $F(4 - 3i) - F(3 + 4i) = \frac{76}3 - \frac{707}3i \approx 25.33 - 235.67i$.

## Your turn: a rational function
<!-- bite: 8f336973-2318-49cf-a89e-edeaa66e4dc1 -->

Evaluate $\oint_{|z| = 3}\dfrac{4z^2 + 11z - 3}{(z - 1)(z + 1)(z + 2)}\,dz$, anticlockwise.

<details><summary>Check</summary>

All three poles are inside $|z| = 3$. By the partial fractions above, the integral is $2\pi i(2 + 5 - 3) = 8\pi i$.

</details>

## Common pitfalls
<!-- bite: 636f75a2-c30d-4a15-87b3-d5d0df7290dd -->

1. **Applying Cauchy–Goursat with a singular point inside.** Check every point where the denominator is 0.
2. **Ignoring direction.** A clockwise contour contributes $-2\pi i$ times the coefficient.
3. **Using an antiderivative across a branch cut or round a hole.** Path independence needs analyticity in a simply connected domain containing the path.
4. **Mis-locating a pole.** Compare $|z_0 - \text{centre}|$ with the radius; draw a sketch.

## Check your understanding
<!-- bite: 91029808-2b26-4613-8320-556cd791a764 -->

1. <!-- q: mcq id="f0e1e82a-a558-4a54-89b0-97eec7a12062" -->
   What is $\oint_{|z| = 1}\dfrac{dz}{z - 3}$?

   - [ ] $2\pi i$
   - [ ] $-2\pi i$
   - [x] 0
   - [ ] $6\pi i$

   <details><summary>Answer</summary>

   The pole at 3 is outside the unit circle, so the integrand is analytic on and inside it.

   </details>

2. <!-- q: mcq id="fcbf9b71-a958-403e-9878-de388c174418" -->
   A contour goes **clockwise** once round $z = 2$ only. What is $\oint\dfrac{3}{z - 2}\,dz$?

   - [ ] $6\pi i$
   - [x] $-6\pi i$
   - [ ] 0
   - [ ] $3\pi i$

   <details><summary>Answer</summary>

   $3 \cdot 2\pi i$, with the sign flipped for the clockwise direction.

   </details>

3. <!-- q: open id="cc190c54-41b0-4487-adfe-001b3cc1320c" -->
   State the Cauchy–Goursat theorem and its extended form for a region with holes.

   <details><summary>Answer</summary>

   If $f$ is analytic on and inside a simple closed contour $C$, $\oint_C f\,dz = 0$. Extended: if $C$ is an outer contour, $C_1, \dots, C_n$ non-overlapping contours inside it, all anticlockwise, and $f$ is analytic in the region inside $C$ and outside the $C_k$, then $\oint_C f\,dz = \sum_k\oint_{C_k}f\,dz$.

   </details>

## Before moving on
<!-- bite: ac98181d-cb51-457f-9125-e30b221236a6 -->

You can decide when closed integrals vanish and evaluate them with partial fractions. **Next:** [[mathematics/06-calculus/09-complex-analysis/07a-cauchys-integral-formula|07a — Cauchy's Integral Formula]].

## Related
<!-- bite: 9ef60c6b-2343-47fa-b729-1d7ad885a20b -->

- [[mathematics/06-calculus/07-vector-calculus/06-greens-theorem|Green's Theorem]]: used in the proof
- [[mathematics/06-calculus/09-complex-analysis/ssg-433-question-bank|SSG 433 question bank]]: questions 2c, 3b, 4a and 4c

## About this lesson
<!-- bite: acdaff98-7b45-4d10-a47b-a6ff35e44a81 -->

**Level:** Intermediate. **Covers:** the Cauchy–Goursat theorem with Cauchy's proof, deforming contours, the extended theorem, closed integrals by partial fractions with contours in either direction, and antiderivatives and path independence. **Sources:** the SSG 433 class notes (sections 11 and 12) and the 2025/26 paper. Every integral is integrated numerically round its contour, and the picture drawn, by `scripts/diagrams/complex_ssg433.py`. Cauchy's integral formula is in the optional part 07a.
