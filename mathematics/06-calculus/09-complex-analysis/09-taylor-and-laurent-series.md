---
id: e5b97dc8-768c-4530-8b99-cb0621715c00
---

# Taylor and Laurent Series

**An analytic function equals its Taylor series $\sum\frac{f^{(n)}(z_0)}{n!}(z - z_0)^n$ in the largest disc about $z_0$ that contains no singular point, so the radius of convergence is the distance to the nearest singularity; near a singular point, a Laurent series with negative powers takes over, and its coefficient of $1/(z - z_0)$ is the residue.**

## Before you start
<!-- bite: 7297b0fc-a273-43d2-8c3c-b29a07946ef0 -->

You should have worked through [[mathematics/06-calculus/09-complex-analysis/08-cauchys-integral-formula|Cauchy's Integral Formula]], and know the geometric series and the [[mathematics/01-core/02-algebra/09-binomial-theorem/01-the-binomial-theorem-1|binomial theorem]].

After this lesson you will be able to:

1. write the Taylor and Maclaurin series of an analytic function;
2. find the radius of convergence from the nearest singular point;
3. build series from known ones by substitution, differentiation and multiplication;
4. test a series for absolute convergence with the ratio and root tests;
5. find a Laurent series in an annulus and read off its residue.

## What Taylor and Laurent series are
<!-- bite: 918137dd-56e1-4541-90bd-cb225d42b9b9 -->

**Taylor's theorem.** If $f$ is analytic in the disc $|z - z_0| < R$, then for every $z$ in it, $f(z) = \sum_{n=0}^{\infty}a_n(z - z_0)^n$ with $a_n = \dfrac{f^{(n)}(z_0)}{n!}$. The series about $z_0 = 0$ is the **Maclaurin series**.

The **radius of convergence** is the distance from $z_0$ to the nearest singular point of $f$: the series converges inside that circle and diverges outside it.

A **Laurent series** allows negative powers, $\sum_{n=-\infty}^{\infty}a_n(z - z_0)^n$, and represents $f$ in an **annulus** $r < |z - z_0| < R$ free of singular points, even when $z_0$ itself is singular.

## Think of it like this
<!-- bite: cee57415-ffa1-4d21-bd83-0e0944497bb0 -->

Think of describing a road by standing at one spot and listing how it bends: the direction here, the curvature here, the change in curvature, and so on. For an analytic function that list describes the road exactly, but only up to the first pothole, the nearest singular point. Past it, the description fails, however many terms you add.

Where it stops matching: a real road can surprise you without a pothole, while for an analytic function the series fails only because of a singular point somewhere in the plane, even if not on the real line.

## Standard series
<!-- bite: 4ec7b248-89f1-4631-b02f-35149f0eec55 -->

Memorise these Maclaurin series; most others are built from them.

| Function | Series | Valid for |
| :--- | :--- | :--- |
| $\dfrac{1}{1 - z}$ | $1 + z + z^2 + \dots = \sum z^n$ | $\lvert z\rvert < 1$ |
| $\dfrac{1}{(1 - z)^2}$ | $1 + 2z + 3z^2 + \dots = \sum(n + 1)z^n$ | $\lvert z\rvert < 1$ |
| $e^z$ | $1 + z + \dfrac{z^2}{2!} + \dots = \sum\dfrac{z^n}{n!}$ | all $z$ |
| $\sin z$ | $z - \dfrac{z^3}{3!} + \dfrac{z^5}{5!} - \dots$ | all $z$ |
| $\cos z$ | $1 - \dfrac{z^2}{2!} + \dfrac{z^4}{4!} - \dots$ | all $z$ |

The second comes from differentiating the first. Replacing $z$ by $3z$ in it gives $\frac{1}{(1 - 3z)^2} = \sum(n + 1)3^nz^n$ for $|3z| < 1$.

## Worked example 1: a Maclaurin series (2025/26 Q5b)
<!-- bite: fb236f0e-296b-4966-bef0-e8668cb1fb40 -->

**Find the Maclaurin series of $\dfrac{z}{(1 - 3z)^2}$ and its radius of convergence.**

1. **Known series:** $\dfrac{1}{(1 - 3z)^2} = \sum_{n=0}^\infty(n + 1)3^nz^n$.
2. **Multiply by $z$:** $\sum_{n=0}^\infty(n + 1)3^nz^{n+1}$. Rename $m = n + 1$: $\sum_{m=1}^\infty m\,3^{m-1}z^m$.
3. **First terms:** $z + 6z^2 + 27z^3 + 108z^4 + \dots$
4. **Radius:** the only singular point is $z = 1/3$, at distance $\frac13$ from 0, so $R = \frac13$.

## Worked example 2: a Taylor series about −1 (2025/26 Q5c)
<!-- bite: a4d605a9-276a-48b6-8d45-d203b4f4ccff -->

**Expand $f(z) = \dfrac{z^2 + z}{(1 - z)^2}$ about $z = -1$.**

1. **Shift:** let $w = z + 1$, so $z = w - 1$. Then $z^2 + z = z(z + 1) = (w - 1)w$ and $1 - z = 2 - w$.
2. **Rewrite:** $f = \dfrac{w(w - 1)}{(2 - w)^2}$.
3. **Known series:** $\dfrac{1}{(2 - w)^2} = \dfrac14\cdot\dfrac{1}{(1 - w/2)^2} = \dfrac14\sum(n + 1)\left(\dfrac w2\right)^n$.
4. **Multiply by $w^2 - w$** and collect: the coefficient of $w^k$ is $\dfrac{k - 2}{2^{k+1}}$ for $k \ge 1$.
5. **Result:** $f = -\tfrac14(z + 1) + 0\cdot(z + 1)^2 + \tfrac1{16}(z + 1)^3 + \tfrac1{16}(z + 1)^4 + \tfrac3{64}(z + 1)^5 + \dots$
6. **Radius:** the singular point is $z = 1$, at distance 2 from $-1$, so $R = 2$.

## Seeing the radius of convergence
<!-- bite: 77f76da5-a237-4f7b-b303-d52eb6655b9f -->

![Radius of convergence for 2025/26 Q5c: the Taylor series of (z² + z)/(1 − z)² about z = −1 converges in the largest disc about −1 that avoids the singularity at z = 1, so the radius is the distance 2.](../../images/ssg433-disc.svg)

## Convergence tests
<!-- bite: cb7560d1-3ae4-47f5-a085-f5a0a52e7c50 -->

For a series $\sum a_n$ of complex numbers, both tests look at sizes $|a_n|$:

- **Ratio test:** $L = \lim|a_{n+1}/a_n|$;
- **Root test:** $L = \lim|a_n|^{1/n}$.

In both, $L < 1$ means the series **converges absolutely** (so it converges), $L > 1$ means it diverges, and $L = 1$ decides nothing. The root test suits terms with an $n$th power, such as $(\dots)^{n^2}$.

## Worked example 3: absolute convergence (2025/26 Q5d)
<!-- bite: 4fd7a444-936d-47d5-9c42-790681f38900 -->

**For which $\alpha$ does $\sum\left(\dfrac{\alpha n}{\alpha n + 1}\right)^{n^2}i^n$ converge absolutely?**

1. **Size of a term:** $|i^n| = 1$, so $|a_n| = \left|\dfrac{\alpha n}{\alpha n + 1}\right|^{n^2}$.
2. **Root test:** $|a_n|^{1/n} = \left|\dfrac{\alpha n}{\alpha n + 1}\right|^n = \left|1 + \dfrac{1}{\alpha n}\right|^{-n}$.
3. **Limit:** $\left(1 + \dfrac{1}{\alpha n}\right)^n \to e^{1/\alpha}$, so $L = e^{-1/\alpha}$.
4. **$\alpha > 0$:** $L = e^{-1/\alpha} < 1$, so the series **converges absolutely**.
5. **$\alpha < 0$:** $L = e^{1/|\alpha|} > 1$, so it diverges.

## Laurent series
<!-- bite: 8cc09f51-f962-4f12-bfd8-b6bcd85da4a4 -->

If $f$ is analytic in the annulus $r < |z - z_0| < R$, then $f(z) = \sum_{n=-\infty}^{\infty}a_n(z - z_0)^n$ there. The negative powers form the **principal part**.

- Different annuli about the same point give **different** Laurent series.
- If $z_0$ is an isolated singular point and the annulus is $0 < |z - z_0| < R$, the coefficient $a_{-1}$ is the **residue** of $f$ at $z_0$, which the next lesson uses.
- Find Laurent series from known series, not from the coefficient formula: substitute, use geometric series, divide.

## Worked example 4: one function, two annuli
<!-- bite: 3d1c706f-f653-4fb3-a01a-78e779031e2d -->

**Expand $f(z) = \dfrac{1}{z(1 - z)}$ about 0.** The singular points are 0 and 1.

1. **In $0 < |z| < 1$:** $\dfrac1z\cdot\dfrac{1}{1 - z} = \dfrac1z(1 + z + z^2 + \dots) = \dfrac1z + 1 + z + z^2 + \dots$ The residue at 0 is 1.
2. **In $|z| > 1$:** now $|1/z| < 1$, so write $\dfrac{1}{1 - z} = -\dfrac1z\cdot\dfrac{1}{1 - 1/z} = -\dfrac1z\left(1 + \dfrac1z + \dots\right)$. Then $f = -\dfrac{1}{z^2} - \dfrac{1}{z^3} - \dots$

**$e^{1/z}$ about 0:** substitute $1/z$ in the series of $e^z$: $1 + \frac1z + \frac{1}{2!z^2} + \dots$, valid for $z \ne 0$, with residue 1.

## Seeing the two annuli
<!-- bite: cace1fad-da13-4d18-9e3f-8d336321ccb6 -->

![Where each series of 1/(z(1 − z)) holds: the punctured disc 0 < |z| < 1, inside, between the two singularities 0 and 1, gets one Laurent series, and the outside |z| > 1 gets another. A Laurent series lives in an annulus that contains no singularity.](../../images/ssg433-laurent.svg)

## Your turn: a Taylor series about 1
<!-- bite: 63071584-237e-43a6-9d51-a31b7597fd27 -->

Expand $1/z$ about $z = 1$ and give its radius of convergence.

<details><summary>Check</summary>

$\dfrac1z = \dfrac{1}{1 + (z - 1)} = \sum(-1)^n(z - 1)^n = 1 - (z - 1) + (z - 1)^2 - \dots$ The singular point 0 is at distance 1, so $R = 1$.

</details>

## Common pitfalls
<!-- bite: ca2488b2-a635-4a2d-824c-964e48eec636 -->

1. **Taking the radius from the real line only.** $\frac{1}{1 + z^2}$ has radius 1 about 0 because of the poles at $\pm i$, even though it is smooth for real $z$.
2. **Using a geometric series outside its disc.** $\sum z^n$ needs $|z| < 1$; for $|z| > 1$ expand in powers of $1/z$.
3. **Dropping the shift.** A Taylor series about $z_0$ is in powers of $(z - z_0)$, not $z$.
4. **Reading the residue from the wrong annulus.** The residue at $z_0$ comes from the series valid in $0 < |z - z_0| < R$.

## Check your understanding
<!-- bite: b7cc8af8-0fe3-417e-a774-2b218efb7777 -->

1. <!-- q: mcq id="53331798-4153-4083-a322-bc1dfa1c7f02" -->
   What is the radius of convergence of the Maclaurin series of $\dfrac{1}{z - 2i}$?

   - [ ] 1
   - [x] 2
   - [ ] 4
   - [ ] infinite

   <details><summary>Answer</summary>

   The only singular point, $2i$, is at distance 2 from 0.

   </details>

2. <!-- q: mcq id="bdd085ac-a384-4c9e-b7f0-04b92948fa00" -->
   What is the coefficient of $z^3$ in the Maclaurin series of $\dfrac{z}{(1 - 3z)^2}$?

   - [ ] 9
   - [ ] 18
   - [x] 27
   - [ ] 108

   <details><summary>Answer</summary>

   The coefficient of $z^m$ is $m\,3^{m-1}$; for $m = 3$ it is $3 \cdot 9 = 27$.

   </details>

3. <!-- q: open id="1b5f213f-12cf-4d36-af58-62dbc150d692" -->
   Use the root test to show that $\sum\left(\dfrac{n}{n + 1}\right)^{n^2}$ converges.

   <details><summary>Answer</summary>

   $|a_n|^{1/n} = \left(\frac{n}{n + 1}\right)^n = \left(1 + \frac1n\right)^{-n} \to e^{-1} < 1$, so it converges absolutely.

   </details>

## Before moving on
<!-- bite: 6a94a0e7-7955-4481-b6c2-c4cceb5e4249 -->

You can expand analytic functions in Taylor and Laurent series and find where they converge. **Next:** [[mathematics/06-calculus/09-complex-analysis/10-residue-calculus|Residue Calculus]].

## Related
<!-- bite: c7555efd-1857-4b6e-a613-97dc333281ee -->

- [[mathematics/06-calculus/08-real-analysis/07-taylor-and-maclaurin-series-1|Taylor and Maclaurin Series 1]] (real case)
- [[mathematics/06-calculus/09-complex-analysis/ssg-433-question-bank|SSG 433 question bank]]: question 5

## About this lesson
<!-- bite: 746c2d17-d205-4e92-b0ff-a056c4260baf -->

**Level:** Intermediate. **Covers:** Taylor and Maclaurin series, the radius of convergence as the distance to the nearest singular point, building series from standard ones, the ratio and root tests, and Laurent series in different annuli. **Sources:** the SSG 433 class notes (section 15) and the 2025/26 paper. Every coefficient is computed with exact fractions and every sum checked against the function, and both pictures drawn, by `scripts/diagrams/complex_ssg433.py`.
