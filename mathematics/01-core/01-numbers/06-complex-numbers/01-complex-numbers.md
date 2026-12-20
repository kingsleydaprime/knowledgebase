---
id: 2887fbf3-a6e5-4630-ae23-812adcb04924
---

# Complex Numbers

**A complex number $z = x + iy$, with $i^2 = -1$, is a point $(x, y)$ in a plane; you add, multiply and divide them with ordinary algebra, and every one has a distance from the origin (its modulus) and a direction (its argument), which give the polar form $z = r(\cos\theta + i\sin\theta)$.**

## Before you start
<!-- bite: e1994d60-e75c-40cd-9d7f-bf8236cf0706 -->

You should know [[mathematics/01-core/00-foundations/01-number-systems|the number systems]] and [[mathematics/03-geometry-trigonometry/04-trigonometry/01-ratios-and-right-triangles|sine, cosine and tangent]], including angles in radians.

After this lesson you will be able to:

1. add, subtract, multiply and divide complex numbers in Cartesian form;
2. find the conjugate and the modulus, and use the triangle inequality;
3. plot a complex number in the complex plane;
4. find the argument and the principal argument in any quadrant;
5. move between Cartesian and polar form.

## What complex numbers are
<!-- bite: 81f5978b-61ab-4af9-bc3f-1d403a92e8e7 -->

The equation $x^2 = -1$ has no real solution. We invent a number $i$ with $i^2 = -1$ and allow numbers of the form $z = x + iy$, where $x$ and $y$ are real.

- $x = \operatorname{Re} z$ is the **real part**; $y = \operatorname{Im} z$ is the **imaginary part** (a real number, without the $i$).
- Two complex numbers are equal only when both parts are equal.
- The real numbers are the complex numbers with $y = 0$.

With $i$, every polynomial equation has a solution, and engineers use complex numbers for anything that oscillates: AC circuits, signals and vibrations.

## Think of it like this
<!-- bite: 1d52126b-69e6-4325-abcc-2ce798df8a31 -->

Think of a complex number as an instruction on a map: "go $x$ east, then $y$ north". Adding two instructions means doing one after the other. The real numbers are only the east–west road; complex numbers let you leave the road and use the whole field.

Where it stops matching: on a map nothing corresponds to multiplying two instructions. In the complex plane, multiplying turns and stretches, as the next lesson shows.

## Arithmetic
<!-- bite: 434b12f0-59f8-417a-a985-8da795d8da10 -->

Treat $i$ like a letter and replace $i^2$ by $-1$:

- **Add and subtract** part by part: $(a + ib) \pm (c + id) = (a \pm c) + i(b \pm d)$.
- **Multiply** by expanding: $(a + ib)(c + id) = (ac - bd) + i(ad + bc)$.
- **Powers of $i$** repeat every four: $i, -1, -i, 1, i, \dots$

**The conjugate** of $z = x + iy$ is $\bar z = x - iy$. Its key facts:

- $z + \bar z = 2x$ and $z - \bar z = 2iy$;
- $z\bar z = x^2 + y^2$, a real number that is never negative;
- the conjugate of a sum, product or quotient is the sum, product or quotient of the conjugates.

**Divide** by multiplying top and bottom by the conjugate of the bottom: $\dfrac{z_1}{z_2} = \dfrac{z_1\bar z_2}{z_2\bar z_2} = \dfrac{z_1\bar z_2}{|z_2|^2}$.

## Worked example 1: arithmetic
<!-- bite: fe9a4c2a-1f8e-4157-9f07-eb89161f9bae -->

**What we know:** $z_1 = 3 + 4i$, $z_2 = 1 - 2i$.

1. **Sum:** $z_1 + z_2 = 4 + 2i$.
2. **Product:** $(3 + 4i)(1 - 2i) = 3 - 6i + 4i - 8i^2 = 3 - 2i + 8 = 11 - 2i$.
3. **Conjugate product:** $z_1\bar z_1 = 9 + 16 = 25$.
4. **Quotient:** multiply top and bottom by $\bar z_2 = 1 + 2i$: $\dfrac{(3 + 4i)(1 + 2i)}{1 + 4} = \dfrac{3 + 6i + 4i - 8}{5} = \dfrac{-5 + 10i}{5} = -1 + 2i$.

**Check:** $(-1 + 2i)(1 - 2i) = -1 + 2i + 2i + 4 = 3 + 4i$. ✓

## The complex plane and the modulus
<!-- bite: 621aaae0-5951-4afe-b021-22a3d9a37119 -->

Plot $z = x + iy$ as the point $(x, y)$: the horizontal axis is the **real axis**, the vertical axis the **imaginary axis**. This is the **complex plane** or **Argand diagram**. The conjugate $\bar z$ is the mirror image of $z$ in the real axis.

The **modulus** $|z| = \sqrt{x^2 + y^2}$ is the distance from the origin to $z$. Note $|z|^2 = z\bar z$.

- $|z_1z_2| = |z_1||z_2|$ and $|z_1/z_2| = |z_1|/|z_2|$.
- $|z_1 - z_2|$ is the distance between the points $z_1$ and $z_2$.
- **Triangle inequality:** $|z_1 + z_2| \le |z_1| + |z_2|$ (one side of a triangle is no longer than the other two together), and $\big||z_1| - |z_2|\big| \le |z_1 - z_2|$.

For the numbers above, $|z_1 + z_2| = |4 + 2i| = \sqrt{20} \approx 4.47$, and $|z_1| + |z_2| = 5 + \sqrt5 \approx 7.24$.

## Argument and polar form
<!-- bite: 9f785767-a0a5-45f2-849a-fc32b69a44bf -->

The **argument** $\theta = \arg z$ is the angle from the positive real axis to the line from 0 to $z$, anticlockwise positive. With $r = |z|$, $x = r\cos\theta$ and $y = r\sin\theta$, so

- **polar form:** $z = r(\cos\theta + i\sin\theta)$, often shortened to $r\angle\theta$;
- the argument is not unique: adding $2\pi$ gives the same point, so $\arg z = \operatorname{Arg} z + 2n\pi$;
- the **principal argument** $\operatorname{Arg} z$ is the one value in $-\pi < \operatorname{Arg} z \le \pi$.

$\arg 0$ is not defined.

## Seeing the modulus and argument
<!-- bite: f6e10214-3d5b-430b-9b59-60d7848935de -->

![The complex plane: z = −1 + i√3 sits at the point (−1, √3). Its modulus is the distance 2 from the origin, and its principal argument is the angle 2π/3 (120°) from the positive real axis. The conjugate −1 − i√3 is its mirror image in the real axis.](../../../images/ssg433-argand.svg)

## Worked example 2: modulus and argument (2025/26 Q1b)
<!-- bite: 1f5a818a-4643-4018-a071-55688c987c86 -->

**What we know:** $z = -1 + i\sqrt3$.

1. **Modulus:** $|z| = \sqrt{1 + 3} = 2$.
2. **Quadrant:** $x < 0$, $y > 0$: the second quadrant.
3. **Reference angle:** $\tan^{-1}(\sqrt3/1) = \pi/3$.
4. **Principal argument:** in the second quadrant, $\operatorname{Arg} z = \pi - \pi/3 = 2\pi/3$.
5. **All arguments:** $\arg z = 2\pi/3 + 2n\pi$, $n = 0, \pm1, \pm2, \dots$
6. **Polar form:** $z = 2\left(\cos\frac{2\pi}{3} + i\sin\frac{2\pi}{3}\right)$.

## The quadrant rule
<!-- bite: 1c1213e1-8c5b-4477-9335-3f81c6cf00f5 -->

A calculator's $\tan^{-1}(y/x)$ only returns angles between $-\pi/2$ and $\pi/2$, so it is wrong for points left of the imaginary axis. Find the reference angle $\alpha = \tan^{-1}|y/x|$, then:

| Quadrant | Sign of $x$, $y$ | $\operatorname{Arg} z$ |
| :--- | :--- | :--- |
| first | $+, +$ | $\alpha$ |
| second | $-, +$ | $\pi - \alpha$ |
| third | $-, -$ | $-(\pi - \alpha)$ |
| fourth | $+, -$ | $-\alpha$ |

On the axes: $\operatorname{Arg}$ of a positive real is 0, of a negative real $\pi$, of $iy$ with $y > 0$ it is $\pi/2$, and with $y < 0$ it is $-\pi/2$.

## Seeing the four quadrants
<!-- bite: c5bd7a9a-c0fe-4ce1-b3c6-2b0b8800e54d -->

![Principal argument in each quadrant: 1 + i has Arg π/4; −1 + i has 3π/4; −1 − i has −3π/4; 1 − i has −π/4. A calculator's tan⁻¹(y/x) gives π/4 for −1 − i, which is in the wrong quadrant.](../../../images/ssg433-quadrants.svg)

## Your turn: polar form
<!-- bite: e6d7c9ab-107a-4267-80db-e637a287c87e -->

Write $z = -\sqrt3 + i$ and $w = -2$ in polar form with principal arguments.

<details><summary>Check</summary>

$|z| = \sqrt{3 + 1} = 2$; second quadrant, reference angle $\tan^{-1}(1/\sqrt3) = \pi/6$, so $\operatorname{Arg} z = 5\pi/6$ and $z = 2(\cos\frac{5\pi}{6} + i\sin\frac{5\pi}{6})$. $w$ is on the negative real axis: $|w| = 2$, $\operatorname{Arg} w = \pi$, $w = 2(\cos\pi + i\sin\pi)$.

</details>

## Common pitfalls
<!-- bite: 85ab3bae-a9a9-44a3-8ef9-6e05b8086ab4 -->

1. **Writing $\operatorname{Im} z = iy$.** The imaginary part is the real number $y$.
2. **Using $\tan^{-1}(y/x)$ without checking the quadrant.** For $-1 - i$ it gives $\pi/4$; the answer is $-3\pi/4$.
3. **Forgetting $i^2 = -1$ when expanding.** $(1 + i)^2 = 1 + 2i + i^2 = 2i$, not $2 + 2i$.
4. **Dividing part by part.** $\frac{a + ib}{c + id}$ is not $\frac ac + i\frac bd$; multiply by the conjugate.
5. **Giving an argument outside $(-\pi, \pi]$ as the principal value.** $4\pi/3$ should be $-2\pi/3$.

## Check your understanding
<!-- bite: a8ea26d6-7005-4976-9dd0-12323ff6b961 -->

1. <!-- q: mcq id="eca14ddc-0463-44ce-a845-60e4525e9844" -->
   What is $(2 + i)(3 - i)$?

   - [ ] $6 - i$
   - [x] $7 + i$
   - [ ] $5 + i$
   - [ ] $7 - i$

   <details><summary>Answer</summary>

   $6 - 2i + 3i - i^2 = 6 + i + 1 = 7 + i$.

   </details>

2. <!-- q: mcq id="c71d223b-1e1f-4c72-90ca-664d852b3f6c" -->
   What is the principal argument of $-1 - i$?

   - [ ] $\pi/4$
   - [ ] $5\pi/4$
   - [x] $-3\pi/4$
   - [ ] $3\pi/4$

   <details><summary>Answer</summary>

   Third quadrant, reference angle $\pi/4$: $\operatorname{Arg} = -(\pi - \pi/4) = -3\pi/4$. ($5\pi/4$ is an argument, but not in $(-\pi, \pi]$.)

   </details>

3. <!-- q: open id="a1bff6cb-0fb9-4592-9b5f-a67ccc9598ff" -->
   Find $|z|$, $\operatorname{Arg} z$ and the general $\arg z$ for $z = 1 - i\sqrt3$.

   <details><summary>Answer</summary>

   $|z| = 2$. Fourth quadrant, reference angle $\pi/3$, so $\operatorname{Arg} z = -\pi/3$ and $\arg z = -\pi/3 + 2n\pi$.

   </details>

## Before moving on
<!-- bite: a3a1ec53-07d1-4ed2-aa22-49afd68b75cf -->

You can do complex arithmetic and write any non-zero complex number in polar form. **Next:** [[mathematics/01-core/01-numbers/06-complex-numbers/02-de-moivres-theorem-and-roots-of-unity|De Moivre's Theorem and Roots of Unity]].

## Related
<!-- bite: 2bed48fc-9309-472d-9c06-5ae9d3f8e1d4 -->

- [[mathematics/06-calculus/09-complex-analysis/ssg-433-question-bank|SSG 433 question bank]]: question 1

## About this lesson
<!-- bite: fa9352ca-c23a-49f6-bffd-e2b1f89387ec -->

**Level:** Foundation. **Covers:** complex arithmetic, the conjugate, the complex plane, modulus and the triangle inequality, argument and principal argument, and polar form. **Sources:** the SSG 433 class notes (sections 1 and 2) and the 2025/26 paper. Every value is checked, and both pictures drawn, by `scripts/diagrams/complex_ssg433.py`.
