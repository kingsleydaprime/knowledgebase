---
id: d1693c8b-22fa-45d0-b0d0-9a01f679e59a
---

# Mapping by Elementary Functions

**A complex function $w = f(z)$ can be pictured as a mapping that carries curves and regions of the $z$-plane to curves and regions of the $w$-plane; linear maps shift, turn and scale, $z^2$ doubles angles and turns lines into parabolas, $1/z$ turns lines into circles, and $e^z$ turns strips into wedges.**

## Before you start
<!-- bite: 91760b68-4db2-48fa-9216-3d677ae88079 -->

You should have worked through [[mathematics/06-calculus/09-complex-analysis/03-analytic-functions|Analytic Functions]] and [[mathematics/06-calculus/09-complex-analysis/01-complex-functions|Complex Functions]] (the exponential and the regions).

After this lesson you will be able to:

1. find the image of a point, line or circle under a given map;
2. describe the linear map $w = az + b$ as a turn, a stretch and a shift;
3. map lines and sectors under $w = z^2$;
4. map lines under $w = 1/z$;
5. map strips under $w = e^z$.

## What a mapping is
<!-- bite: 066a1a16-e3c5-4291-92e5-0e87693665f0 -->

Because $w = f(z)$ takes a point of one plane to a point of another, you study it by watching what happens to shapes. The **image** of a set $S$ is the set of all $f(z)$ with $z$ in $S$.

**The method:** describe the curve with a parameter (or with an equation in $x$ and $y$), compute $u$ and $v$ along it, and eliminate the parameter to get an equation in $u$ and $v$.

Mappings let engineers move a hard problem (flow round an awkward shape) to an easy one (flow round a circle or in a half-plane), solve it there, and map back. The next lesson develops that idea.

## Think of it like this
<!-- bite: 47b9e7c9-9038-4e44-9f23-625685df518b -->

A mapping is like a projector shining a slide onto a curved wall. Each point on the slide lands at one spot on the wall; straight lines on the slide may land as curves, and a square may come out stretched or bent. To know the projection, you track a few lines and see where they fall.

Where it stops matching: a projector's distortion comes from the wall, while here it comes from the rule $f$, and some rules fold the slide over itself.

## The linear map $w = az + b$
<!-- bite: cc2c4c54-9a4c-4630-bc94-a5715ae49846 -->

Write $a = |a|e^{i\alpha}$. Then $w = az + b$ does three things in order:

1. **turns** every point about 0 by the angle $\alpha$;
2. **scales** distances from 0 by $|a|$;
3. **shifts** by $b$.

Shapes keep their form: lines go to lines, circles to circles, and angles are kept.

**Example:** $w = (1 + i)z + 2$. Here $|1 + i| = \sqrt2$ and $\arg(1 + i) = \pi/4$: turn by 45°, scale by $\sqrt2$, shift by 2. The point $z = 1$ goes to $w = 3 + i$; the unit circle goes to the circle of radius $\sqrt2$ about 2.

## The map $w = z^2$
<!-- bite: 45ae0184-6ab1-4f2f-9543-b0c41d6a1545 -->

In polar form $z = re^{i\theta}$ gives $w = r^2e^{2i\theta}$: moduli are **squared** and arguments **doubled**.

- The quarter-plane $0 \le \theta \le \pi/2$ opens out to the upper half-plane $0 \le \arg w \le \pi$.
- The upper half-plane $\operatorname{Im} z > 0$ already covers the whole $w$-plane except the ray $w \ge 0$; the lower half adds nothing new, since $z$ and $-z$ land on the same $w$.

**In Cartesian form,** $u = x^2 - y^2$ and $v = 2xy$:

- **the line $x = c$** ($c \ne 0$): $u = c^2 - y^2$, $v = 2cy$. Eliminating $y = v/(2c)$ gives the parabola $u = c^2 - \dfrac{v^2}{4c^2}$, opening to the left. For $c = 1$: $u = 1 - v^2/4$.
- **the line $y = c$**: $u = x^2 - c^2$, $v = 2cx$, giving $u = \dfrac{v^2}{4c^2} - c^2$, opening to the right. For $c = 1$: $u = v^2/4 - 1$.

## Seeing $w = z^2$
<!-- bite: 315f2510-e3a6-474e-9d00-8d2dcfc9d8aa -->

![The map w = z²: a grid of lines in the first quadrant (left) becomes two families of parabolas in the upper half plane (right). The vertical line x = 1 becomes u = 1 − v²/4 and the horizontal line y = 1 becomes u = v²/4 − 1; the grid stays at right angles.](../../images/ssg433-z-squared.svg)

## The map $w = 1/z$
<!-- bite: 5944bd4d-cfb9-44e3-98cd-c1e7c4cf202f -->

In polar form $w = \frac1r e^{-i\theta}$: the modulus is inverted and the argument negated. Points inside the unit circle go outside and the other way round; the unit circle goes to itself (reflected in the real axis).

**Lines and circles go to lines and circles.** For example, **the line $x = 1$**: $z = 1 + iy$ gives $w = \dfrac{1 - iy}{1 + y^2}$, and one can check that $\left|w - \tfrac12\right| = \tfrac12$ for every $y$. So the line becomes the circle of centre $\frac12$ and radius $\frac12$ (missing only the point 0, which the line reaches only "at infinity").

## The map $w = e^z$
<!-- bite: d3b0c206-c250-4125-ae09-3d2c119791fc -->

$w = e^x e^{iy}$: the real part $x$ sets the modulus $e^x$ and the imaginary part $y$ sets the argument.

- **A vertical line** $x = c$ goes to the circle $|w| = e^c$. The line $x = 0$ goes to the unit circle.
- **A horizontal line** $y = c$ goes to the ray from 0 at angle $c$.
- **The strip** $0 < y < \pi$ goes to the upper half-plane $\operatorname{Im} w > 0$.
- **The fundamental strip** $-\pi < y \le \pi$ covers every $w \ne 0$ once.

**Example:** $e^{-0.3 + 2i}$ has argument 2, between 0 and $\pi$, so it lies in the upper half-plane.

## Worked example: the image of a line under $z^2$
<!-- bite: 0bf1940f-0839-409e-9a3d-42d9709212ca -->

**Find the image of the line $y = 1$ under $w = z^2$, and where $z = 2 + i$ goes.**

1. On the line, $z = x + i$, so $w = x^2 - 1 + 2ix$: $u = x^2 - 1$, $v = 2x$.
2. Eliminate $x = v/2$: $u = v^2/4 - 1$, a parabola opening to the right with vertex at $w = -1$.
3. $z = 2 + i$ gives $w = 4 - 1 + 4i = 3 + 4i$. Check: $u = 3$, $v^2/4 - 1 = 16/4 - 1 = 3$. ✓

## Your turn: a horizontal line under $1/z$
<!-- bite: 351efc37-aa0c-440f-8ed4-a9ec7aeed00f -->

Find the image of the line $y = 1$ under $w = 1/z$. (Hint: guess a circle, then check.)

<details><summary>Check</summary>

$w = \dfrac{x - i}{x^2 + 1}$, so $u = \dfrac{x}{x^2 + 1}$, $v = \dfrac{-1}{x^2 + 1}$. Then $u^2 + (v + \tfrac12)^2 = \dfrac{x^2}{(x^2 + 1)^2} + \dfrac{(x^2 - 1)^2}{4(x^2 + 1)^2} = \dfrac{(x^2 + 1)^2}{4(x^2 + 1)^2} = \tfrac14$. The image is the circle of centre $-\tfrac i2$ and radius $\tfrac12$ (without 0).

</details>

## Common pitfalls
<!-- bite: 57bb7b25-ddca-4d40-b03f-7c00549a64a9 -->

1. **Mapping only a few points and joining them with straight lines.** Images of lines are usually curves; derive the equation.
2. **Forgetting that $z^2$ doubles angles.** A quarter-plane opens to a half-plane, not a quarter of the $w$-plane.
3. **Losing the sign in $1/z$.** It negates the argument as well as inverting the modulus.
4. **Treating $e^z$ as one-to-one.** Points $2\pi i$ apart land on the same $w$.

## Check your understanding
<!-- bite: 5c38a969-c96c-4e55-8e8b-c7f3ed08730c -->

1. <!-- q: mcq id="fa136c70-3a2e-4c44-b5e0-0565026005ad" -->
   Under $w = iz$, what happens to the plane?

   - [ ] it is reflected in the real axis
   - [x] it is turned by 90° anticlockwise
   - [ ] it is doubled in size
   - [ ] it is shifted up by 1

   <details><summary>Answer</summary>

   $i = e^{i\pi/2}$ has modulus 1 and argument $\pi/2$: a quarter turn, no scaling, no shift.

   </details>

2. <!-- q: mcq id="951b7809-f0f0-4d34-97f1-87f7abaeeb7c" -->
   What is the image of the line $x = 0$ under $w = e^z$?

   - [ ] the real axis
   - [x] the unit circle
   - [ ] the imaginary axis
   - [ ] the point 1

   <details><summary>Answer</summary>

   $e^{iy}$ has modulus 1 for every $y$, so the imaginary axis wraps round the unit circle.

   </details>

3. <!-- q: open id="80c73b8c-551c-489b-a96b-ad6d7e034c28" -->
   What region does the sector $0 \le \arg z \le \pi/4$, $|z| \le 2$ map to under $w = z^2$?

   <details><summary>Answer</summary>

   Moduli are squared and arguments doubled: the sector $0 \le \arg w \le \pi/2$, $|w| \le 4$, a quarter-disc of radius 4.

   </details>

## Before moving on
<!-- bite: 589ae0ea-b7cb-4f20-bdda-80d458419478 -->

You can find images of lines, circles and regions under the elementary maps. **Next:** [[mathematics/06-calculus/09-complex-analysis/05-conformal-mapping|Conformal Mapping]], why analytic maps keep angles, and the Joukowski map.

## Related
<!-- bite: 8f1348b9-44ad-42f1-a804-47fffa6c678f -->

- [[mathematics/06-calculus/09-complex-analysis/01-complex-functions|Complex Functions]]: the exponential and its period
- [[mathematics/01-core/01-numbers/06-complex-numbers/02-de-moivres-theorem-and-roots-of-unity|De Moivre's Theorem]]: multiplying arguments

## About this lesson
<!-- bite: 115748c8-b259-4ec9-997e-5bf55505d001 -->

**Level:** Intermediate. **Covers:** images of points, lines, circles and regions; the linear map; $w = z^2$, $w = 1/z$ and $w = e^z$. **Sources:** standard complex analysis, written for the SSG 433 mapping topic (the class notes treat only the Joukowski map, which is in the next lesson). Every image is checked, and the picture drawn, by `scripts/diagrams/complex_ssg433.py`.
