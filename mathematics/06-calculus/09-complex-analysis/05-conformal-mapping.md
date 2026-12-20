---
id: 38707c99-f669-47fc-90fb-6fa0545bea2f
---

# Conformal Mapping

**An analytic function keeps the angle between any two curves wherever its derivative is not zero, so it maps a right-angled grid to a right-angled grid; such conformal maps carry solutions of Laplace's equation from simple shapes to awkward ones, and the Joukowski map $w = z + a^2/z$, which turns circles into ellipses and aerofoil shapes, is the classic example.**

## Before you start
<!-- bite: be051635-d211-4ccd-b284-8fc47b92fdc1 -->

You should have worked through [[mathematics/06-calculus/09-complex-analysis/04-mapping-by-elementary-functions|Mapping by Elementary Functions]] and [[mathematics/06-calculus/09-complex-analysis/03-analytic-functions|Analytic Functions]] (harmonic functions).

After this lesson you will be able to:

1. say what a conformal map is and when an analytic function is conformal;
2. find the local turn and stretch of a map from $f'(z_0)$;
3. find critical points, where angles are not kept;
4. map circles under the Joukowski map $w = z + a^2/z$;
5. explain how conformal maps solve two-dimensional field problems.

## What conformal mapping is
<!-- bite: 79a8f9af-e62d-47ac-9b67-2b4bf0ab8c02 -->

A map is **conformal** at $z_0$ if it keeps the angle between any two curves crossing at $z_0$: the same size and the same sense (anticlockwise stays anticlockwise).

**The theorem:** if $f$ is analytic at $z_0$ and $f'(z_0) \ne 0$, then $f$ is conformal at $z_0$.

A point where $f'(z_0) = 0$ is a **critical point**; there angles are multiplied, not kept. For $w = z^2$, $f'(0) = 0$, and the right angle between the positive real and imaginary axes becomes the straight angle between the positive and negative real axes.

## Think of it like this
<!-- bite: ec632814-c3db-4fd3-906a-dc769f3511ea -->

Think of a map of the world on flat paper. The Mercator projection stretches Greenland to the size of Africa, yet a ship's compass bearing drawn on it is correct at every point. Sizes change from place to place, but small shapes and angles are kept. That is what a conformal map does.

Where it stops matching: the Mercator map is one fixed map, while any analytic function with non-zero derivative is conformal.

## Why angles are kept
<!-- bite: 1a1341ab-2742-4b3d-86c4-b8cc77079c3d -->

Near $z_0$, $f(z) \approx f(z_0) + f'(z_0)(z - z_0)$. Write $f'(z_0) = |f'(z_0)|e^{i\alpha}$. So a tiny step $dz$ from $z_0$ becomes $dw = f'(z_0)\,dz$:

- every direction is **turned by the same angle** $\alpha = \arg f'(z_0)$;
- every small length is **stretched by the same factor** $|f'(z_0)|$.

Since both curves through $z_0$ are turned by the same $\alpha$, the angle between them is unchanged. This needs $f'(z_0) \ne 0$; if it is 0, $\arg f'(z_0)$ is not defined.

**Example:** $w = z^2$ at $z_0 = 1 + i$: $f'(z_0) = 2 + 2i$, so small shapes there are turned by $45°$ and enlarged by $|2 + 2i| = 2\sqrt2$. The horizontal and vertical directions at $1 + i$ stay at right angles, as the parabolas in the picture of $z^2$ showed.

## How conformal maps solve problems
<!-- bite: 8cc1b3db-b4fe-4609-ac09-1ac6b8882791 -->

The real and imaginary parts of an analytic function are harmonic, and **a harmonic function composed with an analytic map is still harmonic**. So to solve Laplace's equation (steady heat, electrostatics, ideal flow) in an awkward region:

1. find an analytic map from the awkward region to a simple one (a disc, a half-plane, a strip);
2. solve the problem in the simple region, where solutions are known;
3. map the solution back.

The boundary conditions travel with the boundary, because the map takes boundary to boundary.

## The Joukowski map
<!-- bite: 17415483-73e2-42c1-a88d-c9ff8a105797 -->

The map $w = z + \dfrac{a^2}{z}$ (with $a > 0$) is the **Joukowski map**, used in aerofoil theory. Take the circle $|z| = r$, $z = re^{i\theta}$:

1. $w = re^{i\theta} + \dfrac{a^2}{r}e^{-i\theta}$.
2. Real part $u = \left(r + \dfrac{a^2}{r}\right)\cos\theta$; imaginary part $v = \left(r - \dfrac{a^2}{r}\right)\sin\theta$.
3. So the circle becomes the **ellipse** $\dfrac{u^2}{A^2} + \dfrac{v^2}{B^2} = 1$ with semi-axes $A = r + a^2/r$ and $B = |r - a^2/r|$.

**Special case:** for $r = a$, $B = 0$ and the circle flattens to the segment from $-2a$ to $2a$: a flat plate. A circle shifted slightly off the origin maps to an aerofoil shape. The map is conformal except at its critical points $z = \pm a$, where $f'(z) = 1 - a^2/z^2 = 0$.

## Worked example: the image of $|z| = 1$ under $w = z + 4/z$ (2025/26 Q5a)
<!-- bite: 6e7cb0ae-2470-46b8-b25d-195159c48685 -->

**What we know:** $a^2 = 4$, $r = 1$.

1. **Parametrise:** $z = e^{i\theta}$, $0 \le \theta < 2\pi$, so $1/z = e^{-i\theta}$.
2. **Map:** $w = e^{i\theta} + 4e^{-i\theta} = (\cos\theta + i\sin\theta) + 4(\cos\theta - i\sin\theta) = 5\cos\theta - 3i\sin\theta$.
3. **Parts:** $u = 5\cos\theta$, $v = -3\sin\theta$.
4. **Eliminate $\theta$:** $\dfrac{u^2}{25} + \dfrac{v^2}{9} = \cos^2\theta + \sin^2\theta = 1$.
5. **Direction:** as $\theta$ goes from 0 to $\pi/2$, $w$ goes from 5 to $-3i$: the ellipse is traced **clockwise**, although the circle was traced anticlockwise. (Here $r = 1 < a = 2$, so the $a^2/z$ term dominates and reverses the sense.)

**Check with the formula:** $A = 1 + 4 = 5$, $B = |1 - 4| = 3$. ✓

## Seeing the Joukowski map
<!-- bite: ff8ea1cf-004b-412c-a5b1-97b646c49814 -->

![The map w = z + 4/z (2025/26 Q5a): the unit circle |z| = 1 (left) becomes the ellipse u²/25 + v²/9 = 1 (right), with semi-axes 5 and 3. The point z = i goes to w = −3i, so the ellipse is traced clockwise.](../../images/ssg433-joukowski.svg)

## Your turn: a bigger circle
<!-- bite: 92bdcdbc-8426-4732-b1c8-67679de4ad80 -->

Find the image of $|z| = 3$ under $w = z + 4/z$.

<details><summary>Check</summary>

$A = 3 + 4/3 = 13/3$ and $B = 3 - 4/3 = 5/3$, so the ellipse $\dfrac{u^2}{(13/3)^2} + \dfrac{v^2}{(5/3)^2} = 1$, traced anticlockwise this time (since $r > a$).

</details>

## Common pitfalls
<!-- bite: 5684c8a4-df61-4c5a-beff-c64e0ca18945 -->

1. **Calling a map conformal at a critical point.** Check $f'(z_0) \ne 0$ first.
2. **Forgetting $1/e^{i\theta} = e^{-i\theta}$.** This is what makes the $\sin\theta$ terms subtract.
3. **Giving the ellipse without its axes.** State both semi-axes and, if asked, the direction.
4. **Dropping the modulus in $B = |r - a^2/r|$.** A semi-axis is positive; the sign only tells you the direction of travel.

## Check your understanding
<!-- bite: ac6437cc-5163-49c8-be00-9413f6af20bc -->

1. <!-- q: mcq id="620c858d-e919-45ef-a419-8d286819fa29" -->
   At which point is $w = z^2 + 2z$ not conformal?

   - [ ] $z = 0$
   - [x] $z = -1$
   - [ ] $z = 1$
   - [ ] it is conformal everywhere

   <details><summary>Answer</summary>

   $f'(z) = 2z + 2 = 0$ at $z = -1$, a critical point.

   </details>

2. <!-- q: mcq id="66219905-a8fa-43ac-9a63-c5a9d37e2410" -->
   Under $w = z + 1/z$, what is the image of the unit circle?

   - [ ] a circle of radius 2
   - [ ] an ellipse with semi-axes 2 and 1
   - [x] the segment from $-2$ to $2$
   - [ ] the imaginary axis

   <details><summary>Answer</summary>

   $w = e^{i\theta} + e^{-i\theta} = 2\cos\theta$, real and between $-2$ and $2$.

   </details>

3. <!-- q: open id="0226dd7c-094e-44b5-9bcb-5c8ca4d8c889" -->
   By what angle does $w = z^2$ turn small shapes at $z_0 = 1 + i$, and by what factor does it enlarge them?

   <details><summary>Answer</summary>

   $f'(1 + i) = 2 + 2i$, with argument $\pi/4$ and modulus $2\sqrt2$: turned by $45°$, enlarged by $2\sqrt2 \approx 2.83$.

   </details>

## Before moving on
<!-- bite: 8485edfb-d3d5-41e3-a9b6-98e7326d110d -->

You can say where a map is conformal and map circles under the Joukowski map. **Next:** [[mathematics/06-calculus/09-complex-analysis/06-complex-integration|Complex Integration]].

## Related
<!-- bite: 12bea32a-0c59-40c9-a31b-dc992272f2aa -->

- [[mathematics/06-calculus/09-complex-analysis/03-analytic-functions|Analytic Functions]]: harmonic functions and orthogonal level curves
- [[mathematics/06-calculus/09-complex-analysis/ssg-433-question-bank|SSG 433 question bank]]: question 5a

## About this lesson
<!-- bite: 22ab42b3-9650-448e-a4c4-3e4a5b5f05c5 -->

**Level:** Intermediate. **Covers:** conformal maps, the local turn and stretch $f'(z_0)$, critical points, solving Laplace's equation by mapping, and the Joukowski map with the 2025/26 example. **Sources:** the SSG 433 class notes (section 17) and the 2025/26 paper. Every image is checked, and the picture drawn, by `scripts/diagrams/complex_ssg433.py`.
