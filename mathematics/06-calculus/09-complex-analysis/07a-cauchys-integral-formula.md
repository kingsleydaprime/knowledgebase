---
id: 8449ac50-b59a-4f2e-a388-8fc7229f7f96
---

# Cauchy's Integral Formula

**If $f$ is analytic on and inside a simple closed contour $C$ and $z_0$ is inside, then $f(z_0) = \frac{1}{2\pi i}\oint_C\frac{f(z)}{z - z_0}\,dz$, and differentiating gives $f^{(n)}(z_0) = \frac{n!}{2\pi i}\oint_C\frac{f(z)}{(z - z_0)^{n+1}}\,dz$; read backwards, these evaluate closed integrals with a pole by differentiating instead of integrating.**

## Before you start
<!-- bite: ee79da94-28a4-44f9-86d0-f03abf10f329 -->

You should have worked through [[mathematics/06-calculus/09-complex-analysis/07-cauchys-theorem-and-integral-formula|Cauchy's Theorem and Integral Formula]] (deforming contours and the ML inequality from the lesson before it).

After this lesson you will be able to:

1. state Cauchy's integral formula and the formula for derivatives;
2. sketch the proof;
3. evaluate closed integrals with a simple pole by the formula;
4. evaluate closed integrals with a pole of higher order by the derivative formula;
5. handle two poles inside one contour.

## What Cauchy's integral formula is
<!-- bite: 06d2d957-d4d6-4102-a470-f5fcdc985fef -->

**Cauchy's integral formula.** Let $f$ be analytic on and inside a simple closed contour $C$ (anticlockwise) and let $z_0$ be inside $C$. Then

- $f(z_0) = \dfrac{1}{2\pi i}\oint_C\dfrac{f(z)}{z - z_0}\,dz$;
- and for $n = 1, 2, 3, \dots$: $f^{(n)}(z_0) = \dfrac{n!}{2\pi i}\oint_C\dfrac{f(z)}{(z - z_0)^{n+1}}\,dz$.

The values of an analytic function inside a contour are fixed entirely by its values on the contour. And since the right side can be differentiated as often as you like, **an analytic function has derivatives of every order**.

## Think of it like this
<!-- bite: 6645da7b-ba74-4a27-b9c4-ff463fae74c6 -->

Think of a drum skin stretched on a frame. Once you know the height of the frame all the way round, the height of the skin at every point inside is decided. Cauchy's formula says the same about an analytic function: its boundary values decide everything inside.

Where it stops matching: a drum skin only settles to the average shape, while the formula also gives every derivative exactly.

## Why it is true
<!-- bite: 645376f9-247b-4be9-842c-e735c027274d -->

1. Deform $C$ to a small circle $|z - z_0| = \rho$ (allowed: the integrand is analytic between them).
2. Split: $\oint\frac{f(z)}{z - z_0}\,dz = f(z_0)\oint\frac{dz}{z - z_0} + \oint\frac{f(z) - f(z_0)}{z - z_0}\,dz$.
3. The first term is $f(z_0) \cdot 2\pi i$ by the key integral.
4. In the second, $|f(z) - f(z_0)|$ is small for small $\rho$ (continuity), and $|z - z_0| = \rho$; by the ML inequality it is at most $\frac{\max|f(z) - f(z_0)|}{\rho} \cdot 2\pi\rho$, which tends to 0 as $\rho \to 0$.
5. The left side does not depend on $\rho$, so it equals $2\pi i f(z_0)$. ∎

Differentiating under the integral sign with respect to $z_0$ (the Leibniz rule) $n$ times gives the derivative formula.

## Using it to evaluate integrals
<!-- bite: 9476b397-eefe-4c7b-b175-8ad32da486c9 -->

Read the formulas the other way round:

- $\oint_C\dfrac{f(z)}{z - z_0}\,dz = 2\pi i\,f(z_0)$;
- $\oint_C\dfrac{f(z)}{(z - z_0)^{n+1}}\,dz = \dfrac{2\pi i}{n!}f^{(n)}(z_0)$.

**Steps:** find the singular points; decide which are inside $C$; write the integrand as $\frac{f(z)}{(z - z_0)^{n+1}}$ with $f$ analytic inside $C$ (move every other factor into $f$); apply the formula.

## Worked example 1: a simple pole
<!-- bite: aedeb829-34f0-45a4-bcb8-024b5e6e8aa4 -->

**$\oint_{|z| = 3}\dfrac{e^z}{z - 2}\,dz$.**

1. The only singular point is $z_0 = 2$, inside $|z| = 3$.
2. $f(z) = e^z$ is entire.
3. Result: $2\pi i\,e^2$.

On $|z| = 1$ instead, 2 is outside and the integral is 0 (Cauchy–Goursat).

## Worked example 2: hyperbolic sine (class example)
<!-- bite: 688b39a7-87d7-4984-af45-d441815f77da -->

**$\oint_C\dfrac{\sinh z}{z^2 + (\pi/2)^2}\,dz$, where $C$ encloses $i\pi/2$ but not $-i\pi/2$.**

1. **Poles:** $z^2 + (\pi/2)^2 = (z - i\pi/2)(z + i\pi/2)$, so $\pm i\pi/2$.
2. **Choose $f$:** $f(z) = \dfrac{\sinh z}{z + i\pi/2}$, which is analytic inside $C$.
3. **Apply:** $2\pi i\,f(i\pi/2) = 2\pi i\,\dfrac{\sinh(i\pi/2)}{i\pi}$.
4. $\sinh(i\pi/2) = i\sin(\pi/2) = i$, so the result is $2\pi i \cdot \dfrac{i}{i\pi} = 2i$.

**If $C$ encloses both poles,** split with partial fractions or add the two contributions: the second, from $-i\pi/2$, is $2\pi i\frac{\sinh(-i\pi/2)}{-i\pi} = 2i$ as well, so the total is $4i$.

## Worked example 3: a pole of order 3 (2025/26 Q4b)
<!-- bite: 5c717697-f3d7-4236-b458-7a19559b11eb -->

**$\oint_C\dfrac{\cos z}{(z - \pi/4)^3}\,dz$, where $C$ is $|z - \pi/2| = 1$.**

1. **Inside?** $|\pi/4 - \pi/2| = \pi/4 \approx 0.785 < 1$: yes.
2. **Match the formula:** $(z - z_0)^{n+1}$ with $n + 1 = 3$, so $n = 2$; $f(z) = \cos z$, entire.
3. **Derivative:** $f''(z) = -\cos z$, so $f''(\pi/4) = -\frac{1}{\sqrt2}$.
4. **Apply:** $\dfrac{2\pi i}{2!}f''(\pi/4) = \pi i\left(-\dfrac{1}{\sqrt2}\right) = -\dfrac{\pi i}{\sqrt2} \approx -2.221i$.

(The class notes, which use the circle $|z - \pi/4| = 1$, give the same value but drop the minus sign; $f'' = -\cos z$, so the answer is negative.)

## Seeing the contour
<!-- bite: 917c9416-7505-4694-b653-f1d1da9cd218 -->

![Cauchy's integral formula for 2025/26 Q4b: the contour |z − π/2| = 1 is a circle of radius 1 about π/2 ≈ 1.571. The point z₀ = π/4 ≈ 0.785 is 0.785 from the centre, so it is inside, and the integral of cos z/(z − π/4)³ is πi f″(π/4) = −πi/√2.](../../images/ssg433-cauchy-formula.svg)

## Worked example 4: two poles inside (2025/26 Q3c)
<!-- bite: 38f37f8f-b8f7-491f-9682-6754de085197 -->

**$\oint_{|z| = 5}\dfrac{\sin z}{z^2 - 4}\,dz$.**

1. **Poles** at $\pm2$, both inside $|z| = 5$.
2. **Partial fractions:** $\dfrac{1}{z^2 - 4} = \dfrac14\left(\dfrac{1}{z - 2} - \dfrac{1}{z + 2}\right)$.
3. **Each piece** by the formula with $f = \sin z$: $\frac14[2\pi i\sin 2 - 2\pi i\sin(-2)] = \frac14 \cdot 4\pi i\sin 2$.
4. **Result:** $\pi i\sin 2 \approx 2.857i$.

## Your turn: a fourth-order pole
<!-- bite: 3ee582cd-ac93-4bdf-b814-7e770bfb1981 -->

Evaluate $\oint_{|z| = 2}\dfrac{e^{2z}}{(z - 1)^4}\,dz$.

<details><summary>Check</summary>

$n + 1 = 4$, so $n = 3$, with $f = e^{2z}$ and $f''' = 8e^{2z}$. The pole 1 is inside. Result: $\frac{2\pi i}{3!} \cdot 8e^2 = \frac{8\pi i e^2}{3}$.

</details>

## Common pitfalls
<!-- bite: c16900f3-4b61-41f1-a2bd-2d8138a42706 -->

1. **Using $n + 1$ in place of $n$.** For $(z - z_0)^3$, $n = 2$ and you need $f''$ and $2!$.
2. **Leaving a factor that vanishes inside $C$ in $f$.** $f$ must be analytic inside; move only the far-away factors into it.
3. **Dropping signs of derivatives.** $(\cos z)'' = -\cos z$.
4. **Forgetting the $n!$.** The formula has $\frac{2\pi i}{n!}$, not $2\pi i$.

## Check your understanding
<!-- bite: 731b5eda-fdd3-49f8-8a84-ef022cde1f09 -->

1. <!-- q: mcq id="141e2bc9-d221-4d5c-bd87-97c91ee94e72" -->
   What is $\oint_{|z| = 1}\dfrac{\cos z}{z}\,dz$?

   - [x] $2\pi i$
   - [ ] 0
   - [ ] $-2\pi i$
   - [ ] $\pi i$

   <details><summary>Answer</summary>

   $2\pi i\cos 0 = 2\pi i$.

   </details>

2. <!-- q: mcq id="95e73376-d54e-48cb-ae89-47596e02764c" -->
   For $\oint\frac{f(z)}{(z - z_0)^4}\,dz$, which derivative of $f$ do you need?

   - [ ] $f'$
   - [ ] $f''$
   - [x] $f'''$
   - [ ] $f^{(4)}$

   <details><summary>Answer</summary>

   The power is $n + 1 = 4$, so $n = 3$.

   </details>

3. <!-- q: open id="d849e049-406a-4c9e-bb5e-aadbbf0cf426" -->
   State Cauchy's integral formula and the formula for derivatives.

   <details><summary>Answer</summary>

   If $f$ is analytic on and inside a simple closed contour $C$ and $z_0$ is inside $C$: $f(z_0) = \frac{1}{2\pi i}\oint_C\frac{f(z)}{z - z_0}\,dz$ and $f^{(n)}(z_0) = \frac{n!}{2\pi i}\oint_C\frac{f(z)}{(z - z_0)^{n+1}}\,dz$.

   </details>

## Before moving on
<!-- bite: bc3b213f-8e8e-4023-95ec-b84a019fc042 -->

You can evaluate closed integrals with poles of any order. **Next:** [[mathematics/06-calculus/09-complex-analysis/08-taylor-and-laurent-series|Taylor and Laurent Series]].

## Related
<!-- bite: 916b594b-4e30-4a96-a121-9f0f76ebfd05 -->

- [[mathematics/06-calculus/09-complex-analysis/07-cauchys-theorem-and-integral-formula|Cauchy's Theorem]]: deforming contours
- [[mathematics/06-calculus/09-complex-analysis/ssg-433-question-bank|SSG 433 question bank]]: questions 3c, 4a and 4b

## About this lesson
<!-- bite: 0c7d3530-aad0-4298-9c5c-aac514207afd -->

**Level:** Intermediate. **Covers:** Cauchy's integral formula and the formula for derivatives, their proof, and integrals with simple, double and higher-order poles, including two poles in one contour. **Sources:** the SSG 433 class notes (section 13) and the 2025/26 paper. Every integral is integrated numerically round its contour, and the picture drawn, by `scripts/diagrams/complex_ssg433.py`. An optional part beside lesson 07.
