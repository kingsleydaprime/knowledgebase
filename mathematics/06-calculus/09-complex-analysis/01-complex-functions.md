---
id: 2f9d4bbe-979c-49b1-bab8-03e52efec877
---

# Complex Functions

**A complex function $w = f(z) = u(x, y) + iv(x, y)$ takes each point of a region of the complex plane to another complex number; its limits must agree from every direction, and the exponential, trigonometric, hyperbolic and logarithm functions extend to complex $z$ with some surprises: $e^z$ repeats every $2\pi i$, $\sin z$ is unbounded, and $\ln z$ has infinitely many values.**

## Before you start
<!-- bite: 35dadb69-e66f-4f9a-9214-5b43a482e53e -->

You should have worked through [[mathematics/01-core/01-numbers/06-complex-numbers/02-de-moivres-theorem-and-roots-of-unity|De Moivre's Theorem and Roots of Unity]] (Euler's formula), and know [[mathematics/06-calculus/02-calculus-1/02-limit-of-function/01-definition|limits]] and the [[mathematics/03-geometry-trigonometry/04-trigonometry/05-hyperbolic-functions|hyperbolic functions]].

After this lesson you will be able to:

1. describe and sketch circles, discs, annuli and half-planes in the complex plane;
2. say what a domain and a simply connected region are;
3. split a complex function into real and imaginary parts $u$ and $v$;
4. show that a limit does not exist by using two paths;
5. evaluate $e^z$, $\sin z$, $\cos z$, $\sinh z$, $\cosh z$ and $\ln z$ for complex $z$.

## What a complex function is
<!-- bite: 4398d9bc-46d4-4852-b149-589fac4750ae -->

A **complex function** $f$ assigns to each $z$ in a set $D$ (its domain of definition) one complex number $w = f(z)$. Writing $z = x + iy$ and splitting the answer gives two real functions of two real variables: $f(z) = u(x, y) + iv(x, y)$.

**Example:** for $f(z) = z^2$, $(x + iy)^2 = x^2 - y^2 + 2ixy$, so $u = x^2 - y^2$ and $v = 2xy$.

Because the input and output are both planes, you cannot draw the graph of $f$ as a curve. Instead you picture $f$ as a **mapping** from the $z$-plane to the $w$-plane, and you describe the regions it acts on.

## Think of it like this
<!-- bite: 88fc1d6c-f876-4838-9366-8d7ffbebf1d3 -->

Think of a sheet of rubber with a grid drawn on it. A complex function lifts every point of the sheet and puts it down somewhere else on a second sheet, stretching and turning the grid. A well-behaved function does this smoothly, without tearing.

Where it stops matching: a real sheet cannot be laid down twice over itself, but $z^2$ covers the $w$-plane twice, since $z$ and $-z$ land on the same point.

## Regions in the complex plane
<!-- bite: 7daec186-b8c0-4938-b7a7-528414ad4879 -->

$|z - z_0|$ is the distance from $z$ to $z_0$, so sets defined by it are circles and discs:

| Set | Meaning |
| :--- | :--- |
| $\lvert z - z_0\rvert = \rho$ | circle, centre $z_0$, radius $\rho$ |
| $\lvert z - z_0\rvert < \rho$ | open disc (a **neighbourhood** of $z_0$) |
| $\lvert z - z_0\rvert \le \rho$ | closed disc (includes the edge) |
| $\rho_1 < \lvert z - z_0\rvert < \rho_2$ | open annulus (a ring) |
| $\operatorname{Re} z > a$, $\operatorname{Im} z < b$ | half-planes |

**In Cartesian form:** $|z - (a + ib)| = \rho$ is $(x - a)^2 + (y - b)^2 = \rho^2$.

A **domain** is an open set that is connected (any two points can be joined by a path inside it). A domain is **simply connected** if it has no holes, so every closed curve in it can shrink to a point without leaving it. A disc is simply connected; an annulus is **multiply connected**.

## Worked example 1: sketching regions (2025/26 Q3a)
<!-- bite: 427966fa-cb8d-40cc-b829-dc08e9965c3c -->

1. **$|z| = 2$:** the points at distance 2 from 0: the circle $x^2 + y^2 = 4$. Only the edge.
2. **$|z - 3| = 5$:** the circle of centre 3 and radius 5, $(x - 3)^2 + y^2 = 25$. It passes through $-2$ and $8$ on the real axis.
3. **$3 \le |z - 1| \le 5$:** the ring between the circles of radius 3 and 5 about 1, **both circles included** because of $\le$. It is a closed annulus, not simply connected.

## Seeing the regions
<!-- bite: acaa40c7-deb8-4286-aef2-76138dacfe84 -->

![The three regions of 2025/26 Q3a: the circle |z| = 2 (centre 0, radius 2); the circle |z − 3| = 5 (centre 3, radius 5); and the closed annulus 3 ≤ |z − 1| ≤ 5 (centre 1, between radii 3 and 5, both edges included).](../../images/ssg433-regions.svg)

## Limits and continuity
<!-- bite: 2c311f44-5258-44a0-8c9a-1252b2113975 -->

$\lim_{z \to z_0} f(z) = L$ means $f(z)$ gets as close to $L$ as you like for all $z$ close enough to $z_0$: for every $\varepsilon > 0$ there is $\delta > 0$ with $|f(z) - L| < \varepsilon$ whenever $0 < |z - z_0| < \delta$.

In the plane, $z$ can approach $z_0$ from **every direction** and along any curve, and the limit must be the same for all of them. That is much stronger than the real case, where there are only two sides.

**To show a limit does not exist,** find two paths that give different values.

$f$ is **continuous** at $z_0$ if $f(z_0)$ is defined and $\lim_{z\to z_0}f(z) = f(z_0)$. Sums, products, quotients (where the bottom is not 0) and compositions of continuous functions are continuous.

## Worked example 2: a limit that does not exist
<!-- bite: dadac6d6-5f3e-4e9b-95e8-14ac64ceecd0 -->

**Does $\lim_{z\to0}\bar z/z$ exist?**

1. **Along the real axis** ($z = x$): $\bar z/z = x/x = 1$.
2. **Along the imaginary axis** ($z = iy$): $\bar z/z = -iy/(iy) = -1$.
3. Two paths give different values, so **the limit does not exist**.

(Along the line $y = x$ it would give $-i$, a third value.)

## The exponential
<!-- bite: 68904fca-77d3-4ed4-8939-efbe6c9264c7 -->

Define $e^z = e^{x + iy} = e^x(\cos y + i\sin y)$. This agrees with $e^x$ for real $z$ and with Euler's formula for imaginary $z$.

- $|e^z| = e^x$ and $\arg e^z = y$, so $e^z$ is **never 0**.
- $e^{z_1}e^{z_2} = e^{z_1 + z_2}$, and $(e^z)' = e^z$ (the complex derivative comes in the next lesson).
- **Period $2\pi i$:** $e^{z + 2\pi i} = e^z$. Every value except 0 is taken exactly once in the strip $-\pi < y \le \pi$, the **fundamental region**.

**Example:** $e^{1 + i\pi/2} = e(\cos\frac\pi2 + i\sin\frac\pi2) = ei$.

## Trigonometric and hyperbolic functions
<!-- bite: e6377a88-5e26-4081-8c9d-14352a2db817 -->

From Euler's formula, for complex $z$ define

- $\cos z = \dfrac{e^{iz} + e^{-iz}}{2}$ and $\sin z = \dfrac{e^{iz} - e^{-iz}}{2i}$;
- $\cosh z = \dfrac{e^z + e^{-z}}{2}$ and $\sinh z = \dfrac{e^z - e^{-z}}{2}$.

They obey the usual identities and derivatives, and are linked by $\cos iz = \cosh z$, $\sin iz = i\sinh z$, $\cosh iz = \cos z$, $\sinh iz = i\sin z$.

**Real and imaginary parts:** $\sin z = \sin x\cosh y + i\cos x\sinh y$ and $\cos z = \cos x\cosh y - i\sin x\sinh y$.

**The surprise:** $|\sin z|^2 = \sin^2x + \sinh^2y$, which grows without limit as $|y|$ grows. So $\sin z$ and $\cos z$ are **unbounded**: $|\sin 2i| = \sinh 2 \approx 3.627$.

**Zeros:** $\sin z = 0$ only at $z = n\pi$; $\sinh z = 0$ at $z = n\pi i$ and $\cosh z = 0$ at $z = (n + \frac12)\pi i$.

## The logarithm
<!-- bite: 1d21da11-9e41-4b31-965f-387a4beacdc7 -->

Solve $e^w = z$ for $w$. With $z = re^{i\theta}$ and $w = u + iv$: $e^u = r$ and $v = \theta + 2n\pi$. So

- $\ln z = \ln|z| + i\arg z = \ln r + i(\theta + 2n\pi)$, which has **infinitely many values**;
- the **principal value** $\operatorname{Ln} z = \ln|z| + i\operatorname{Arg} z$ uses $-\pi < \operatorname{Arg} z \le \pi$.

$\operatorname{Ln} z$ is not continuous across the negative real axis, where $\operatorname{Arg}$ jumps from $\pi$ to $-\pi$. That line is the **branch cut**. Off it, $(\operatorname{Ln} z)' = 1/z$.

**General powers** are defined through the logarithm: $z^c = e^{c\ln z}$, so they are many-valued too.

## Worked example 3: logarithms and a power
<!-- bite: 6b7d9b3b-ae37-43a8-8120-58bcc74ea1ed -->

1. **$\ln(-4)$:** $|-4| = 4$, $\arg = \pi + 2n\pi$. So $\ln(-4) = \ln 4 + i(2n + 1)\pi \approx 1.386294 + (2n + 1)\pi i$; the principal value is $\operatorname{Ln}(-4) = 1.386294 + \pi i$.
2. **$\operatorname{Ln}(3 - 4i)$:** $|3 - 4i| = 5$; fourth quadrant, $\operatorname{Arg} = -\tan^{-1}(4/3) = -0.927295$. So $\operatorname{Ln}(3 - 4i) = 1.609438 - 0.927295i$.
3. **$\ln i$:** $|i| = 1$, so $\ln i = i(\frac\pi2 + 2n\pi)$.
4. **$i^i$:** principal value $e^{i\operatorname{Ln} i} = e^{i \cdot i\pi/2} = e^{-\pi/2} \approx 0.2079$, a real number.

## Your turn: solving $e^z = 1 + i\sqrt3$
<!-- bite: fa8a1d84-7dce-4953-9737-073fc978a933 -->

Find every $z$ with $e^z = 1 + i\sqrt3$.

<details><summary>Check</summary>

$|1 + i\sqrt3| = 2$ and $\operatorname{Arg} = \pi/3$, so $z = \ln(1 + i\sqrt3) = \ln 2 + i(\frac\pi3 + 2n\pi)$, about $0.693 + i(1.047 + 2n\pi)$.

</details>

## Common pitfalls
<!-- bite: e4986270-6813-45d5-9c73-0f96097009ad -->

1. **Calling a circle a disc.** $|z| = 2$ is only the edge; $|z| \le 2$ is the filled disc.
2. **Testing a limit along one path only.** Agreement along two paths does not prove a limit exists; disagreement proves it does not.
3. **Assuming $|\sin z| \le 1$.** That is only true for real $z$.
4. **Treating $\ln z$ as single-valued.** Give $\ln r + i(\theta + 2n\pi)$, or say you mean the principal value.
5. **Writing $\operatorname{Ln}(z_1z_2) = \operatorname{Ln} z_1 + \operatorname{Ln} z_2$.** It can fail by $2\pi i$ when the arguments add past $\pi$.

## Check your understanding
<!-- bite: 01e60a99-4df3-4918-a376-d575a78540ee -->

1. <!-- q: mcq id="ad421139-c3f3-4845-8347-968d2443865f" -->
   Which set is a closed annulus?

   - [ ] $|z - 1| = 3$
   - [ ] $1 < |z| < 3$
   - [x] $3 \le |z - 1| \le 5$
   - [ ] $\operatorname{Re} z \ge 0$

   <details><summary>Answer</summary>

   A ring between two circles with both edges included ($\le$ on both sides).

   </details>

2. <!-- q: mcq id="444ee616-8c47-48ff-b211-29f038262798" -->
   What is $|e^{2 + 5i}|$?

   - [x] $e^2$
   - [ ] $e^5$
   - [ ] $e^7$
   - [ ] 1

   <details><summary>Answer</summary>

   $|e^z| = e^x$, and $x = 2$.

   </details>

3. <!-- q: open id="450b5fd6-c167-4216-a03b-98f4a937a67d" -->
   Find all values of $\ln(-1)$ and its principal value.

   <details><summary>Answer</summary>

   $|-1| = 1$ and $\arg(-1) = \pi + 2n\pi$, so $\ln(-1) = (2n + 1)\pi i$. The principal value is $\operatorname{Ln}(-1) = \pi i$.

   </details>

## Before moving on
<!-- bite: b9bd7562-2113-41cb-bf82-c9f9e3b8290d -->

You can describe regions, test limits, and evaluate the elementary functions of a complex variable. **Next:** [[mathematics/06-calculus/09-complex-analysis/02-the-cauchy-riemann-equations|The Cauchy–Riemann Equations]], when such a function has a derivative.

## Related
<!-- bite: 0f01e0a4-73d3-4392-b33a-e459637e257f -->

- [[mathematics/01-core/01-numbers/06-complex-numbers/01-complex-numbers|Complex Numbers]]: modulus and argument
- [[mathematics/06-calculus/09-complex-analysis/ssg-433-question-bank|SSG 433 question bank]]: question 3a

## About this lesson
<!-- bite: 316a1a24-0e0a-4ed5-995a-bc0d507135dd -->

**Level:** Intermediate. **Covers:** complex functions as $u + iv$, regions, domains and connectedness, limits along paths, continuity, and the exponential, trigonometric, hyperbolic and logarithm functions with principal values. **Sources:** the SSG 433 class notes (sections 4, 5 and 8) and the 2025/26 paper. Every value is checked, and the picture drawn, by `scripts/diagrams/complex_ssg433.py`.
