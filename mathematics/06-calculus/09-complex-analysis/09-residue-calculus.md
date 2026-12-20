---
id: 0fb0794a-54e0-4dda-a86a-f4a170519028
---

# Residue Calculus

**The residue of $f$ at an isolated singular point is the coefficient of $1/(z - z_0)$ in its Laurent series; the residue theorem says $\oint_C f\,dz = 2\pi i$ times the sum of the residues inside $C$, and with the substitution $z = e^{i\theta}$ it also evaluates real integrals such as $\int_0^{2\pi}\frac{d\theta}{2 + \sin\theta} = \frac{2\pi}{\sqrt3}$.**

## Before you start
<!-- bite: 88cceaca-431b-4380-b81c-c001ad4ad8bb -->

You should have worked through [[mathematics/06-calculus/09-complex-analysis/08-taylor-and-laurent-series|Taylor and Laurent Series]] and [[mathematics/06-calculus/09-complex-analysis/07a-cauchys-integral-formula|Cauchy's Integral Formula]].

After this lesson you will be able to:

1. say what a pole of order $m$ is and find the order;
2. compute residues at simple poles, at poles of higher order, and from a Laurent series;
3. evaluate closed contour integrals with the residue theorem;
4. turn $\int_0^{2\pi}R(\cos\theta, \sin\theta)\,d\theta$ into a contour integral and evaluate it;
5. use the standard result $\int_0^{2\pi}\frac{d\theta}{a + b\sin\theta} = \frac{2\pi}{\sqrt{a^2 - b^2}}$.

## What residues are
<!-- bite: 5787b863-f41b-4fac-8300-3cfcb5859a1d -->

A singular point $z_0$ is **isolated** if $f$ is analytic in some punctured disc $0 < |z - z_0| < R$. There $f$ has a Laurent series, and its coefficient $a_{-1}$ is the **residue**, $\operatorname{Res}_{z_0}f$.

Why that one coefficient? Integrate the Laurent series term by term round a small circle: by the key integral every power gives 0 except $(z - z_0)^{-1}$, which gives $2\pi i$. So $\oint f\,dz = 2\pi i\,a_{-1}$.

If the principal part ends at $(z - z_0)^{-m}$, $z_0$ is a **pole of order $m$** (a simple pole when $m = 1$). If it never ends, $z_0$ is an **essential singularity** (for example $e^{1/z}$ at 0).

## Think of it like this
<!-- bite: d6543c9e-6436-4451-a19a-2ed65ae4fbbe -->

Think of the residue as each singular point's "charge". A closed contour is a fence; the total flux through it is $2\pi i$ times the charge it encloses, whatever its shape. You never have to walk the fence; you only count what is inside and add up the charges.

Where it stops matching: physical charges are real numbers, but residues are complex.

## The residue theorem
<!-- bite: d5205dc0-88a0-4743-9019-f9b06a9c103d -->

**If $f$ is analytic on and inside a simple closed contour $C$ (anticlockwise) except at finitely many singular points $z_1, \dots, z_n$ inside $C$, then $\oint_C f\,dz = 2\pi i\sum_k\operatorname{Res}_{z_k}f$.**

**Proof:** put a small circle round each $z_k$. By the extended Cauchy theorem, $\oint_C$ is the sum of the integrals round the small circles, and each is $2\pi i$ times that point's residue. ∎

It contains everything in the last two lessons: the partial-fraction coefficients and Cauchy's formula are special cases.

## Computing residues
<!-- bite: bd4870b3-8a64-4279-9c69-77a720c74af4 -->

- **Simple pole:** $\operatorname{Res}_{z_0}f = \lim_{z\to z_0}(z - z_0)f(z)$.
- **Simple pole of $g/h$**, with $g(z_0) \ne 0$, $h(z_0) = 0$ and $h'(z_0) \ne 0$: $\operatorname{Res} = \dfrac{g(z_0)}{h'(z_0)}$.
- **Pole of order $m$:** $\operatorname{Res} = \dfrac{1}{(m - 1)!}\lim_{z\to z_0}\dfrac{d^{m-1}}{dz^{m-1}}\left[(z - z_0)^mf(z)\right]$.
- **Any isolated singular point:** expand in a Laurent series and read off $a_{-1}$. This is often fastest for poles of high order and the only way for essential singularities.

**Order of a pole:** if $f = g/h$ with $g(z_0) \ne 0$ and $h$ has a zero of order $m$ at $z_0$, the pole has order $m$.

## Worked example 1: simple poles
<!-- bite: 28d0f92c-8b42-470f-863e-e32ccc097341 -->

**$\oint_{|z| = 2}\dfrac{3z + 2}{z(z - 1)(z - 3)}\,dz$.**

1. **Poles:** 0, 1, 3. Inside $|z| = 2$: 0 and 1.
2. **Res at 0:** $\lim z f(z) = \dfrac{2}{(-1)(-3)} = \dfrac23$.
3. **Res at 1:** $\lim(z - 1)f(z) = \dfrac{5}{(1)(-2)} = -\dfrac52$.
4. **Theorem:** $2\pi i\left(\dfrac23 - \dfrac52\right) = 2\pi i\left(-\dfrac{11}6\right) = -\dfrac{11\pi i}3$.

**With $g/h$ (2025/26 Q3c):** for $\frac{\sin z}{z^2 - 4}$, $h' = 2z$, so $\operatorname{Res}_2 = \frac{\sin 2}{4}$ and $\operatorname{Res}_{-2} = \frac{\sin(-2)}{-4} = \frac{\sin 2}{4}$. Round $|z| = 5$: $2\pi i \cdot \frac{\sin 2}{2} = \pi i\sin 2$.

## Worked example 2: a pole of order 3 (2025/26 Q3d)
<!-- bite: 12c861a0-f316-4466-8151-ab62d13d61ce -->

**$\oint_{|z| = 1}\dfrac{dz}{z^2\sin z}$.**

1. **Singular points:** $z = 0$ and the other zeros of $\sin z$, $\pm\pi, \pm2\pi, \dots$ Only 0 is inside the unit circle.
2. **Order:** $z^2\sin z = z^3\left(1 - \frac{z^2}{6} + \dots\right)$ has a zero of order 3, so 0 is a pole of order 3.
3. **Laurent series:** $\dfrac{1}{z^2\sin z} = z^{-3}\left(1 - \dfrac{z^2}6 + \dots\right)^{-1} = z^{-3}\left(1 + \dfrac{z^2}6 + \dots\right) = z^{-3} + \dfrac16z^{-1} + \dots$
4. **Residue:** $a_{-1} = \dfrac16$.
5. **Integral:** $2\pi i \cdot \dfrac16 = \dfrac{\pi i}3$.

Here the Laurent series is much faster than differentiating $\frac{z^3}{z^2\sin z}$ twice. (It uses $\frac{1}{1 - u} = 1 + u + \dots$ with $u = z^2/6$.)

## Real trigonometric integrals
<!-- bite: 8b93feec-deed-4c72-b97e-00686ea42f51 -->

To evaluate $\int_0^{2\pi}R(\cos\theta, \sin\theta)\,d\theta$, let $z = e^{i\theta}$. As $\theta$ runs from 0 to $2\pi$, $z$ goes once anticlockwise round $|z| = 1$, and

- $d\theta = \dfrac{dz}{iz}$;
- $\cos\theta = \dfrac12\left(z + \dfrac1z\right)$;
- $\sin\theta = \dfrac1{2i}\left(z - \dfrac1z\right)$.

The integral becomes $\oint_{|z| = 1}$ of a rational function of $z$: find its poles inside the unit circle and use the residue theorem.

**Standard result,** for $a > |b|$: $\int_0^{2\pi}\dfrac{d\theta}{a + b\sin\theta} = \dfrac{2\pi}{\sqrt{a^2 - b^2}}$, and the same with $\cos\theta$.

## Worked example 3: the exam integral (2025/26 Q4d)
<!-- bite: 67e403cb-4603-4f57-a66f-2799fe64a5bd -->

**Show that $\int_0^{2\pi}\dfrac{d\theta}{2 + \sin\theta} = \dfrac{2\pi}{\sqrt3}$.**

1. **Substitute:** $\dfrac{1}{2 + \frac{1}{2i}(z - 1/z)}\cdot\dfrac{dz}{iz}$. Multiply top and bottom by $2iz$: $\dfrac{2\,dz}{4iz + z^2 - 1}$. So the integral is $\oint_{|z|=1}\dfrac{2\,dz}{z^2 + 4iz - 1}$.
2. **Poles:** $z^2 + 4iz - 1 = 0$ gives $z = \dfrac{-4i \pm \sqrt{-16 + 4}}{2} = i(-2 \pm \sqrt3)$.
3. **Inside?** $z_1 = i(\sqrt3 - 2)$ has $|z_1| \approx 0.268 < 1$: inside. $z_2 = -i(2 + \sqrt3)$ has $|z_2| \approx 3.732$: outside.
4. **Residue at $z_1$:** the bottom is $(z - z_1)(z - z_2)$, so $\operatorname{Res} = \dfrac{2}{z_1 - z_2} = \dfrac{2}{2\sqrt3\,i} = \dfrac{1}{\sqrt3\,i}$.
5. **Theorem:** $2\pi i \cdot \dfrac{1}{\sqrt3\,i} = \dfrac{2\pi}{\sqrt3} \approx 3.6276$. ∎

## Seeing the poles
<!-- bite: 52a648c4-6f9c-4188-a87a-28a50f6ae523 -->

![The real integral of 2025/26 Q4d turned into a contour integral: with z = e^(iθ) the range 0 to 2π becomes the unit circle. The integrand 2/(z² + 4iz − 1) has poles at i(√3 − 2) ≈ −0.268i, inside the circle, and −i(2 + √3) ≈ −3.732i, outside it; only the inside pole counts.](../../images/ssg433-trig-poles.svg)

## The general case $a + b\sin\theta$
<!-- bite: 85ae4de9-f169-4f4b-aa34-93cc50ecda64 -->

The same steps with $a$ and $b$ give the integrand $\dfrac{2}{bz^2 + 2aiz - b}$. Its roots are $z = \dfrac{i\left(-a \pm \sqrt{a^2 - b^2}\right)}{b}$; for $a > |b|$ only $z_1 = \dfrac{i\left(-a + \sqrt{a^2 - b^2}\right)}{b}$ is inside the unit circle. Its residue is $\dfrac{2}{b(z_1 - z_2)} = \dfrac{1}{i\sqrt{a^2 - b^2}}$, so the integral is $\dfrac{2\pi}{\sqrt{a^2 - b^2}}$. With $a = 2$, $b = 1$ this is the exam answer again.

## Your turn: a cosine integral
<!-- bite: a8fe9eec-89fe-49df-a78d-77a91f438415 -->

Evaluate $\int_0^{2\pi}\dfrac{d\theta}{5 + 3\cos\theta}$.

<details><summary>Check</summary>

With $z = e^{i\theta}$ the integral becomes $\oint\frac{2\,dz}{i(3z^2 + 10z + 3)} = \oint\frac{2\,dz}{i(3z + 1)(z + 3)}$. Only $z = -\frac13$ is inside; its residue is $\frac{2}{i \cdot 3 \cdot \frac83} = \frac{1}{4i}$. The integral is $2\pi i \cdot \frac{1}{4i} = \frac\pi2$, which matches $\frac{2\pi}{\sqrt{25 - 9}}$.

</details>

## Common pitfalls
<!-- bite: b7d3604c-0c15-43a2-b442-675c3ea8aacd -->

1. **Adding residues of poles outside the contour.** Check $|z_k|$ against the radius for each pole.
2. **Calling every pole simple.** $\frac{1}{z^2\sin z}$ has a pole of order 3 at 0, not 2.
3. **Forgetting the $\frac{1}{iz}$ from $d\theta$.** It changes the poles and the answer.
4. **Using $g/h'$ at a pole that is not simple.** That shortcut is only for simple poles.

## Check your understanding
<!-- bite: d99b8193-fea5-41df-870f-2af4d01da9df -->

1. <!-- q: mcq id="2f9e09bf-708b-4875-b5b3-d9a078272cff" -->
   What is the residue of $\dfrac{e^z}{z^2}$ at $z = 0$?

   - [ ] 0
   - [x] 1
   - [ ] $\frac12$
   - [ ] $e$

   <details><summary>Answer</summary>

   $\frac{e^z}{z^2} = \frac{1}{z^2} + \frac1z + \frac12 + \dots$, so $a_{-1} = 1$.

   </details>

2. <!-- q: mcq id="b842a33c-bc9f-4c53-8599-1bbd59473237" -->
   What is the order of the pole of $\dfrac{1}{z^2\sin z}$ at $z = 0$?

   - [ ] 1
   - [ ] 2
   - [x] 3
   - [ ] it is not a pole

   <details><summary>Answer</summary>

   $z^2\sin z = z^3(1 - z^2/6 + \dots)$ has a zero of order 3.

   </details>

3. <!-- q: open id="1812619e-9cf1-49f2-8b93-0e61f7bfec6e" -->
   Evaluate $\oint_{|z| = 2}\dfrac{e^z}{z^2 + 1}\,dz$.

   <details><summary>Answer</summary>

   Poles at $\pm i$, both inside. $\operatorname{Res}_i = \frac{e^i}{2i}$ and $\operatorname{Res}_{-i} = \frac{e^{-i}}{-2i}$. Sum: $\frac{e^i - e^{-i}}{2i} = \sin 1$. Integral: $2\pi i\sin 1$.

   </details>

## Before moving on
<!-- bite: 8b947619-efad-433c-b915-b86c00ccf956 -->

You can find residues and evaluate closed contour integrals and real trigonometric integrals with them. That completes the complex-analysis topics of SSG 433; test yourself on the [[mathematics/06-calculus/09-complex-analysis/ssg-433-question-bank|SSG 433 question bank]]. **Next:** [[mathematics/06-calculus/10-fourier-and-transforms/01-fourier-series-1|Fourier Series 1: Periodic Functions]].

## Related
<!-- bite: ce6ba3c7-732d-492c-937a-5063f25a11ec -->

- [[mathematics/06-calculus/09-complex-analysis/08-taylor-and-laurent-series|Taylor and Laurent Series]]: where residues come from
- [[mathematics/06-calculus/09-complex-analysis/ssg-433-question-bank|SSG 433 question bank]]: questions 3c, 3d and 4d

## About this lesson
<!-- bite: abc91652-0863-4b9c-95cc-5deb73e39e20 -->

**Level:** Intermediate. **Covers:** isolated singular points, poles and their order, residues by limits, by $g/h'$, by the derivative formula and by Laurent series, the residue theorem, and real integrals $\int_0^{2\pi}R(\cos\theta, \sin\theta)\,d\theta$ including the general $a + b\sin\theta$ result. **Sources:** the SSG 433 class notes (sections 14 and 16) and the 2025/26 paper. Every integral is integrated numerically round its contour or over $[0, 2\pi]$, and the picture drawn, by `scripts/diagrams/complex_ssg433.py`.
