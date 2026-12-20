---
id: 3b610fb1-a62c-47ce-a082-16e9cdeb8fd7
---

# De Moivre's Theorem and Roots of Unity

**In polar form, multiplying complex numbers multiplies their moduli and adds their arguments; so $(\cos\theta + i\sin\theta)^n = \cos n\theta + i\sin n\theta$ (De Moivre's theorem), powers become easy, and the $n$th roots of any non-zero number are $n$ points equally spaced round a circle.**

## Before you start
<!-- bite: a4c4b320-0455-4590-bd6a-931869b76cf8 -->

You should have worked through [[mathematics/01-core/01-numbers/06-complex-numbers/01-complex-numbers|Complex Numbers]] (polar form and the principal argument) and know the addition formulas for sine and cosine, from [[mathematics/03-geometry-trigonometry/04-trigonometry/02-graphs-and-identities|Graphs and Identities]].

After this lesson you will be able to:

1. multiply and divide in polar form;
2. use Euler's formula $e^{i\theta} = \cos\theta + i\sin\theta$;
3. prove De Moivre's theorem by induction and by the binomial expansion;
4. raise a complex number to a power;
5. find all $n$th roots of a complex number, and the roots of unity.

## What De Moivre's theorem is
<!-- bite: f589953e-e302-4589-a1b1-46b79840a8cd -->

**De Moivre's theorem** says that for any whole number $n$, $(\cos\theta + i\sin\theta)^n = \cos n\theta + i\sin n\theta$. Raising a point on the unit circle to the $n$th power multiplies its angle by $n$.

It turns a power, which would take many multiplications in Cartesian form, into one multiplication of an angle. Run backwards, it gives roots. It also produces formulas such as $\cos 3\theta = 4\cos^3\theta - 3\cos\theta$.

## Think of it like this
<!-- bite: ef4183ec-349b-40fc-a70f-23d11c5d05bf -->

Think of the hand of a clock. Multiplying by $\cos\theta + i\sin\theta$ turns the hand by $\theta$ without changing its length. Doing it $n$ times turns it by $n\theta$. Taking an $n$th root asks the reverse: which turn, done $n$ times, lands on the target? There are $n$ answers, because turning a full circle extra lands in the same place.

Where it stops matching: a clock hand has fixed length, but a general complex number also stretches by its modulus each time.

## Products, quotients and Euler's formula
<!-- bite: c05e230a-f9e0-43b3-9640-ca34d22d623b -->

For $z_1 = r_1(\cos\theta_1 + i\sin\theta_1)$ and $z_2 = r_2(\cos\theta_2 + i\sin\theta_2)$, expanding and using the addition formulas gives

- $z_1z_2 = r_1r_2\left[\cos(\theta_1 + \theta_2) + i\sin(\theta_1 + \theta_2)\right]$: multiply moduli, add arguments;
- $z_1/z_2 = (r_1/r_2)\left[\cos(\theta_1 - \theta_2) + i\sin(\theta_1 - \theta_2)\right]$: divide moduli, subtract arguments.

**Euler's formula** $e^{i\theta} = \cos\theta + i\sin\theta$ explains why: angles add like exponents. It comes from the power series of $e^x$ with $x = i\theta$: the even powers of $i\theta$ are real and give the series of $\cos\theta$; the odd powers carry an $i$ and give $i$ times the series of $\sin\theta$. So $z = re^{i\theta}$ is the **exponential form**.

## De Moivre's theorem: proof by induction
<!-- bite: fcc5bec3-43ab-46a3-a12f-0897c9846b43 -->

**Claim:** $(\cos\theta + i\sin\theta)^n = \cos n\theta + i\sin n\theta$ for every whole number $n \ge 1$.

1. **$n = 1$:** both sides are $\cos\theta + i\sin\theta$.
2. **Assume** it holds for $n = k$.
3. **Then** $(\cos\theta + i\sin\theta)^{k+1} = (\cos k\theta + i\sin k\theta)(\cos\theta + i\sin\theta)$.
4. **Expand:** $= (\cos k\theta\cos\theta - \sin k\theta\sin\theta) + i(\sin k\theta\cos\theta + \cos k\theta\sin\theta)$.
5. **Addition formulas:** $= \cos(k + 1)\theta + i\sin(k + 1)\theta$, so it holds for $k + 1$. ∎

For negative $n$, use $(\cos\theta + i\sin\theta)^{-1} = \cos\theta - i\sin\theta = \cos(-\theta) + i\sin(-\theta)$. With Euler's formula the whole proof is one line: $(e^{i\theta})^n = e^{in\theta}$.

## Worked example 1: proof by the binomial expansion (2025/26 Q1c)
<!-- bite: 282ec9f5-be2d-43a8-b356-272fcd7ce500 -->

Write $c = \cos\theta$, $s = \sin\theta$. The binomial theorem expands $(c + is)^n = \sum_{k=0}^{n}\binom nk c^{n-k}(is)^k$.

**For $n = 3$:**

1. $(c + is)^3 = c^3 + 3c^2(is) + 3c(is)^2 + (is)^3 = c^3 + 3ic^2s - 3cs^2 - is^3$.
2. **Real part:** $c^3 - 3cs^2$. **Imaginary part:** $3c^2s - s^3$.
3. **Compare** with the multiple-angle formulas: $\cos 3\theta = 4c^3 - 3c = c^3 - 3c(1 - c^2) = c^3 - 3cs^2$ and $\sin 3\theta = 3s - 4s^3 = 3s(c^2 + s^2) - 4s^3 = 3c^2s - s^3$.
4. Both parts match, so $(c + is)^3 = \cos 3\theta + i\sin 3\theta$.

**In general,** the even terms ($k$ even, where $i^k = \pm1$) give the real part and the odd terms the imaginary part; comparing each with the expansion of $\cos n\theta$ and $\sin n\theta$, or finishing by induction as above, proves the theorem for every $n$.

## Using it the other way: multiple angles
<!-- bite: aff43997-8595-4a10-ad43-fcb6af6620e8 -->

Since De Moivre is true, expanding $(c + is)^n$ gives formulas for $\cos n\theta$ and $\sin n\theta$.

**For $n = 4$:** $(c + is)^4 = c^4 + 4ic^3s - 6c^2s^2 - 4ics^3 + s^4$, so

- $\cos 4\theta = c^4 - 6c^2s^2 + s^4$;
- $\sin 4\theta = 4c^3s - 4cs^3$.

Replacing $s^2$ by $1 - c^2$ writes $\cos 4\theta$ in cosines only: $\cos 4\theta = 8c^4 - 8c^2 + 1$.

## Worked example 2: powers
<!-- bite: 8c92ce8c-7a16-4a7c-8efb-56da9a7253d4 -->

**Find $(1 + i)^8$.**

1. Polar form: $|1 + i| = \sqrt2$, $\operatorname{Arg} = \pi/4$, so $1 + i = \sqrt2\,e^{i\pi/4}$.
2. Power: $(\sqrt2)^8e^{i8\pi/4} = 16e^{2\pi i} = 16$.

**Find $(-1 + i\sqrt3)^6$.** It is $2e^{i2\pi/3}$, so the power is $2^6e^{i4\pi} = 64$.

Multiplying out $(1 + i)^8$ in Cartesian form takes seven multiplications; in polar form it is two lines.

## Roots of a complex number
<!-- bite: bf2abe76-be2c-427b-b9ae-05fcbdffb248 -->

To solve $w^n = z$ with $z = re^{i\theta}$: write $w = \rho e^{i\phi}$. Then $\rho^ne^{in\phi} = re^{i\theta}$, so $\rho = r^{1/n}$ and $n\phi = \theta + 2k\pi$. That gives the **$n$ distinct roots**

- $w_k = r^{1/n}e^{i(\theta + 2k\pi)/n}$, for $k = 0, 1, \dots, n - 1$.

$k = n$ gives the same point as $k = 0$ again. The roots lie on the circle of radius $r^{1/n}$, spaced $2\pi/n$ apart: the corners of a regular $n$-sided polygon.

## Worked example 3: the cube roots of 8i
<!-- bite: 787740ae-41ae-4a1a-9af3-39b44be45112 -->

1. **Polar form:** $8i = 8e^{i\pi/2}$.
2. **Modulus of each root:** $8^{1/3} = 2$.
3. **Arguments:** $(\pi/2 + 2k\pi)/3$ for $k = 0, 1, 2$: $\pi/6$, $5\pi/6$, $3\pi/2$ (that is, $-\pi/2$).
4. **Roots:** $2(\cos\frac\pi6 + i\sin\frac\pi6) = \sqrt3 + i$; $2(\cos\frac{5\pi}6 + i\sin\frac{5\pi}6) = -\sqrt3 + i$; $2e^{-i\pi/2} = -2i$.

**Check:** $(-2i)^3 = -8i^3 = 8i$. ✓

## Seeing the cube roots
<!-- bite: c915a249-38c9-4979-8035-da10474b56c7 -->

![The three cube roots of 8i: √3 + i, −√3 + i and −2i. They lie on the circle of radius 2, 120° apart, the first at angle π/6, a third of 8i's angle π/2.](../../../images/ssg433-roots.svg)

## Roots of unity
<!-- bite: 45d9afa9-5b73-4866-958b-6ddad54eae58 -->

The $n$th roots of 1 are $\omega_k = e^{2k\pi i/n}$, $k = 0, \dots, n - 1$, equally spaced round the unit circle starting at 1.

- **Cube roots of unity:** $1$, $\omega = -\tfrac12 + \tfrac{\sqrt3}2i$ and $\omega^2 = -\tfrac12 - \tfrac{\sqrt3}2i$.
- **Their sum is 0** for any $n \ge 2$: they are a geometric series, $\sum\omega^k = (1 - \omega^n)/(1 - \omega) = 0$ because $\omega^n = 1$. For the cube roots, $1 + \omega + \omega^2 = 0$.
- **Every root of $z$** is one root times a root of unity: $w_k = w_0\,\omega^k$. In the cube roots of 8i, each is the previous one turned by $2\pi/3$.

## Your turn: fourth roots of −16
<!-- bite: 1be5f0d1-53c8-4937-8b3f-8e1af21783cb -->

Find all solutions of $w^4 = -16$.

<details><summary>Check</summary>

$-16 = 16e^{i\pi}$. Modulus $16^{1/4} = 2$; arguments $(\pi + 2k\pi)/4 = \pi/4, 3\pi/4, 5\pi/4, 7\pi/4$. The roots are $\sqrt2(1 + i)$, $\sqrt2(-1 + i)$, $\sqrt2(-1 - i)$ and $\sqrt2(1 - i)$: the corners of a square.

</details>

## Common pitfalls
<!-- bite: a7041e1f-3296-4c58-9936-579ce0ca6ce9 -->

1. **Giving only one root.** $w^n = z$ has $n$ roots; list $k = 0$ to $n - 1$.
2. **Dividing $\theta$ by $n$ but forgetting $2k\pi/n$.** That finds only the first root.
3. **Taking the $n$th root of the modulus wrongly.** The roots have modulus $r^{1/n}$, not $r/n$.
4. **Expanding $(c + is)^n$ with $i^2 = +1$.** Every $i^2$ gives a minus sign: $(is)^2 = -s^2$.
5. **Calling induction finished at "assume true for $k$".** Show the $k + 1$ step with the addition formulas.

## Check your understanding
<!-- bite: 5a0cfe4c-2e96-404e-8a92-bc9f666fba5f -->

1. <!-- q: mcq id="d4d09b19-02bf-421d-a263-eebf76204dfb" -->
   What is $(\cos\frac\pi9 + i\sin\frac\pi9)^3$?

   - [ ] $\cos\frac{\pi}{27} + i\sin\frac{\pi}{27}$
   - [x] $\frac12 + \frac{\sqrt3}2i$
   - [ ] $3\cos\frac\pi9 + 3i\sin\frac\pi9$
   - [ ] $-\frac12 + \frac{\sqrt3}2i$

   <details><summary>Answer</summary>

   By De Moivre it is $\cos\frac\pi3 + i\sin\frac\pi3 = \frac12 + \frac{\sqrt3}2i$.

   </details>

2. <!-- q: mcq id="4f5e0dc3-afac-479a-8707-3a50c3eef16f" -->
   How many distinct fifth roots does $3 - 4i$ have?

   - [ ] 1
   - [ ] 2
   - [x] 5
   - [ ] infinitely many

   <details><summary>Answer</summary>

   Every non-zero complex number has exactly $n$ distinct $n$th roots.

   </details>

3. <!-- q: open id="9df7e79f-d136-48ad-a40b-29460816e31c" -->
   Use De Moivre's theorem and the binomial expansion to show that $\sin 3\theta = 3\sin\theta - 4\sin^3\theta$.

   <details><summary>Answer</summary>

   The imaginary part of $(c + is)^3$ is $3c^2s - s^3$. With $c^2 = 1 - s^2$, that is $3s - 3s^3 - s^3 = 3s - 4s^3$. By De Moivre it equals $\sin 3\theta$.

   </details>

## Before moving on
<!-- bite: 4f35c601-298f-4deb-a4b9-e48a657f0b95 -->

You can raise complex numbers to powers and find all their roots. **Next:** complex functions, in [[mathematics/06-calculus/09-complex-analysis/01-complex-functions|Complex Functions]].

## Related
<!-- bite: 4ea2bdf6-18b2-49b5-9948-647ea3fa6289 -->

- [[mathematics/01-core/01-numbers/06-complex-numbers/01-complex-numbers|Complex Numbers]]: polar form and the argument
- [[mathematics/06-calculus/09-complex-analysis/ssg-433-question-bank|SSG 433 question bank]]: question 1

## About this lesson
<!-- bite: 20ac7cf5-4f64-43a8-b591-125fbc77ca66 -->

**Level:** Foundation. **Covers:** products and quotients in polar form, Euler's formula, De Moivre's theorem with proofs by induction and by the binomial expansion, multiple-angle formulas, powers, $n$th roots and roots of unity. **Sources:** the SSG 433 class notes (sections 2 and 3) and the 2025/26 paper. Every value is checked, and the picture drawn, by `scripts/diagrams/complex_ssg433.py`.
