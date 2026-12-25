---
id: 96789bc2-3e3a-44ee-a85d-55f5411ad0ef
---

# Spheres

**Every point on a sphere is the same distance from its centre, and that one sentence, written with Pythagoras' theorem, is the sphere's equation.**

## Before you start
<!-- bite: b95d0b37-98c7-43cb-ac1e-f3feecf53fa9 -->

- You can find the distance between two points in space, and write the equation of a plane: [[mathematics/03-geometry-trigonometry/07-analytic-geometry-3d/01-lines-and-planes|Lines and Planes in Space]].
- You know the circle's equation, and how to complete the square: [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/01-coordinate-geometry|Coordinate Geometry]].

**What you will be able to do after this lesson:**

1. Write the equation of a sphere.
2. Read the centre and the radius off an equation.
3. Find the plane that just touches a sphere at a point.
4. Find where a line or a plane cuts a sphere.

## What a sphere is
<!-- bite: bb24fc88-3a02-4fed-ab36-8b6f91f276b4 -->

> **A sphere is the set of all points in space that are at a fixed distance, the radius, from a fixed point, the centre.**

Think of a hollow football. The **sphere** is only the skin. The air inside is not part of it, just as a circle is only the line and not the space inside.

Let the centre be $C(a, b, c)$, the radius be $r$, and $P(x, y, z)$ be any point on the skin. The distance from $C$ to $P$ is always $r$. Write that distance with Pythagoras, and square both sides:

$$(x - a)^2 + (y - b)^2 + (z - c)^2 = r^2$$

![A sphere with its centre C(a, b, c), a point P(x, y, z) on its skin, and the radius r between them.](../../images/sph-what.svg)

## Inside, on, or outside?
<!-- bite: 5c770e81-809e-46b0-b6ee-968faa13bf5d -->

Put a point into the left side of the equation. It gives the square of the point's distance from the centre.

- **less than $r^2$**: inside
- **equal to $r^2$**: on the sphere
- **more than $r^2$**: outside

For the sphere $x^2 + y^2 + z^2 = 9$, the point $(1, 2, 2)$ gives $1 + 4 + 4 = 9$, so it is on it. The point $(1, 1, 1)$ gives 3, so it is inside.

![Three points: one inside the sphere, one on it and one outside it.](../../images/sph-where.svg)

## The general equation
<!-- bite: acff5071-1faa-4c46-a65d-3808f8e3b467 -->

Open the brackets, and every sphere looks like this:

$$x^2 + y^2 + z^2 + 2ux + 2vy + 2wz + d = 0$$

- The centre is $(-u, -v, -w)$: **halve** the numbers in front of $x$, $y$ and $z$, and change their signs.
- The radius is $r = \sqrt{u^2 + v^2 + w^2 - d}$.

Two checks before you start: the numbers in front of $x^2$, $y^2$ and $z^2$ must all be **the same** (divide, if they aren't 1), and there must be no $xy$, $yz$ or $zx$ term. If $u^2 + v^2 + w^2 - d$ is negative, there is no sphere at all.

## Planes that touch, and planes that cut
<!-- bite: 86939fb9-90cf-4d3e-8eae-4d82811df317 -->

A plane near a sphere does one of three things. Let $p$ be the distance from the centre to the plane.

- $p > r$: it misses.
- $p = r$: it just touches, at one point. It is a **tangent plane**.
- $p < r$: it cuts, and the cut is a **circle** of radius $\sqrt{r^2 - p^2}$.

> **The tangent plane at a point of a sphere is at right angles to the radius drawn to that point.**

So the radius $\overrightarrow{CP}$ is the plane's normal, and you already know how to write a plane from a point and a normal. If $p = 0$, the plane goes through the centre, and the cut is a **great circle**, the biggest one possible. The equator is one.

![A plane that misses the sphere, one that touches it, and one that cuts it in a circle.](../../images/sph-planes.svg)

## The method on one page
<!-- bite: 5672d4c7-edfc-4568-91f2-86dcc37e5d87 -->

1. **Centre and radius given:** put them into $(x - a)^2 + (y - b)^2 + (z - c)^2 = r^2$.
2. **Ends of a diameter given:** the centre is their midpoint, and the radius is half the distance between them.
3. **General equation given:** halve and change signs for the centre. Then $r = \sqrt{u^2 + v^2 + w^2 - d}$.
4. **Tangent plane at $P$:** the normal is $\mathbf n = P - C$. The plane is $\mathbf n\cdot\mathbf r = \mathbf n\cdot P$.
5. **Plane and sphere:** find the distance $p$ from the centre to the plane, and compare it with $r$.
6. **Line and sphere:** put the line's $x$, $y$, $z$ into the sphere, and solve for $t$. Two answers: it cuts. One: it touches. None: it misses.

## Worked example 1: from the centre and the radius
<!-- bite: 692ac338-b242-405f-a53e-82502d3c8737 -->

Find the equation of the sphere with centre $(1, -2, 3)$ and radius 4, in the general form.

$$\begin{aligned}
(x - a)^2 + (y - b)^2 + (z - c)^2 &= r^2 &&\text{put the values in} \\
(x - 1)^2 + (y + 2)^2 + (z - 3)^2 &= 16 &&\text{open the brackets} \\
x^2 - 2x + 1 + y^2 + 4y + 4 + z^2 - 6z + 9 &= 16 &&\text{take 16 from both sides, and add the numbers} \\
\mathbf{x^2 + y^2 + z^2 - 2x + 4y - 6z - 2} &= \mathbf{0}
\end{aligned}$$

![The sphere with centre (1, −2, 3) and radius 4.](../../images/sph-ex1.svg)

## Worked example 2: find the centre and the radius
<!-- bite: d56a49fb-f99a-4c6b-9afb-60026aed4cad -->

Find the centre and the radius of $x^2 + y^2 + z^2 - 4x + 6y - 2z - 11 = 0$.

**Match it with the general form:** $2u = -4$, $2v = 6$, $2w = -2$ and $d = -11$. So $u = -2$, $v = 3$ and $w = -1$.

**Centre:** $(-u, -v, -w) = \mathbf{(2, -3, 1)}$. The unknown $r = ?$

$$\begin{aligned}
r &= \sqrt{u^2 + v^2 + w^2 - d} &&\text{put the values in} \\
&= \sqrt{4 + 9 + 1 + 11} &&\text{add} \\
&= \sqrt{25} &&\text{take the root} \\
&= \mathbf{5}
\end{aligned}$$

![The sphere with centre (2, −3, 1) and radius 5.](../../images/sph-ex2.svg)

## Worked example 3: from the ends of a diameter
<!-- bite: bd1a97d9-4d97-434e-87c7-a2631b24aa0d -->

$A(1, 0, 2)$ and $B(5, 4, 4)$ are the ends of a diameter. Find the sphere.

**Centre**, the midpoint: $\left(\frac{1 + 5}{2}, \frac{0 + 4}{2}, \frac{2 + 4}{2}\right) = (3, 2, 3)$.

**Radius**, the distance from the centre to $A$. The unknown $r = ?$

$$\begin{aligned}
r &= \sqrt{(3 - 1)^2 + (2 - 0)^2 + (3 - 2)^2} &&\text{subtract, and square} \\
&= \sqrt{4 + 4 + 1} &&\text{add, and take the root} \\
&= 3
\end{aligned}$$

**The sphere:** $\mathbf{(x - 3)^2 + (y - 2)^2 + (z - 3)^2 = 9}$.

![A diameter from A to B, with the centre (3, 2, 3) halfway along it.](../../images/sph-ex3.svg)

## Worked example 4: a tangent plane
<!-- bite: 3bdaaade-3297-492d-a0fd-389d127dfad9 -->

Find the tangent plane to $(x - 1)^2 + (y - 2)^2 + (z - 2)^2 = 9$ at the point $P(3, 3, 4)$.

**Is $P$ on the sphere?** $2^2 + 1^2 + 2^2 = 9$. ✓

**The normal** is the radius: $\mathbf n = P - C = (3 - 1, 3 - 2, 4 - 2) = (2, 1, 2)$.

$$\begin{aligned}
\mathbf n\cdot\mathbf r &= \mathbf n\cdot P &&\text{put the values in} \\
2x + y + 2z &= 2 \times 3 + 1 \times 3 + 2 \times 4 &&\text{multiply, and add} \\
\mathbf{2x + y + 2z} &= \mathbf{17}
\end{aligned}$$

**Check:** the distance from the centre is $\frac{|2 + 2 + 4 - 17|}{3} = 3$, the radius. ✓

![A tangent plane at P, at right angles to the radius (2, 1, 2).](../../images/sph-ex4.svg)

## Worked example 5: a plane that cuts
<!-- bite: ef1037f2-55c1-44c4-8155-2f9d389bb33c -->

The plane $2x + 2y + z = 9$ meets the sphere $x^2 + y^2 + z^2 = 25$. Find the radius and the centre of the circle.

**Distance from the centre $(0, 0, 0)$.** The unknown $p = ?$

$$\begin{aligned}
p &= \frac{|\mathbf n\cdot C - 9|}{|\mathbf n|} &&\text{put the values in} \\
&= \frac{|0 - 9|}{\sqrt{4 + 4 + 1}} &&\text{take the root, and divide} \\
&= 3
\end{aligned}$$

3 is less than 5, so it cuts.

$$\begin{aligned}
\text{circle's radius} &= \sqrt{r^2 - p^2} &&\text{put the values in} \\
&= \sqrt{25 - 9} &&\text{subtract, and take the root} \\
&= \mathbf{4}
\end{aligned}$$

**The circle's centre** is 3 steps from the origin along the unit normal $\left(\frac23, \frac23, \frac13\right)$: $\mathbf{(2, 2, 1)}$.

![The sphere cut 3 units from its centre, giving a right triangle with sides 3, 4 and 5.](../../images/sph-ex5.svg)

## Worked example 6: a line through a sphere
<!-- bite: e74f504f-6ea7-4c15-b269-a945b754660b -->

Where does the line $\mathbf r = (0, 5, 6) + t(1, -3, -4)$ meet the sphere $x^2 + y^2 + z^2 = 9$?

On the line, $x = t$, $y = 5 - 3t$ and $z = 6 - 4t$. The unknown $t = ?$

$$\begin{aligned}
x^2 + y^2 + z^2 &= 9 &&\text{put the line in} \\
t^2 + (5 - 3t)^2 + (6 - 4t)^2 &= 9 &&\text{open the brackets} \\
t^2 + 25 - 30t + 9t^2 + 36 - 48t + 16t^2 &= 9 &&\text{collect like terms} \\
26t^2 - 78t + 61 &= 9 &&\text{take 9 from both sides} \\
26t^2 - 78t + 52 &= 0 &&\text{divide both sides by 26} \\
t^2 - 3t + 2 &= 0 &&\text{factorise} \\
(t - 1)(t - 2) &= 0 &&\text{read off the roots} \\
t &= 1 \text{ or } 2
\end{aligned}$$

At $t = 1$ the point is $\mathbf{(1, 2, 2)}$, and at $t = 2$ it is $\mathbf{(2, -1, -2)}$.

![A line that goes into the sphere at one point and comes out at another.](../../images/sph-ex6.svg)

## Common pitfalls
<!-- bite: b88bbb66-70d8-4036-9cf4-84b09cdd4cde -->

1. **Forgetting to change the signs** when reading the centre. $(x + 2)^2$ means that the centre is at $-2$.
2. **Forgetting to halve.** In $x^2 - 4x$, the centre's $x$ is 2, not 4.
3. **Giving $r^2$ as the radius.** Take the root.
4. **Not dividing first.** $2x^2 + 2y^2 + 2z^2 = 18$ has radius 3, not $\sqrt{18}$.

## Check your understanding
<!-- bite: c0973ec2-c0f9-4f69-b384-a96f6c7cd6f7 -->

1. <!-- q: mcq id="f3f23fac" -->
   What is the centre of $(x + 1)^2 + (y - 4)^2 + z^2 = 36$?

   - [ ] $(1, -4, 0)$
   - [x] $(-1, 4, 0)$
   - [ ] $(1, 4, 0)$
   - [ ] $(-1, 4, 36)$

   <details><summary>Answer</summary>

   Change the sign inside each bracket. $z^2$ is $(z - 0)^2$.

   </details>

2. <!-- q: mcq id="bd64d860" -->
   A plane is 5 units from the centre of a sphere of radius 5. What does it do?

   - [ ] It misses the sphere
   - [x] It touches the sphere at one point
   - [ ] It cuts it in a circle of radius 5
   - [ ] It passes through the centre

   <details><summary>Answer</summary>

   The distance equals the radius, so it is a tangent plane.

   </details>

3. <!-- q: gap id="2670d0e0" answers="radius;great" -->
   A tangent plane is at right angles to the ___ at the point of contact. A plane through the centre cuts the sphere in a ___ circle.

   <details><summary>Answer</summary>

   The first fact gives you the plane's normal. The second circle has the same radius as the sphere.

   </details>

4. <!-- q: open id="39197293" -->
   Why is $x^2 + y^2 + 2z^2 = 4$ not a sphere?

   <details><summary>Answer</summary>

   The numbers in front of $x^2$, $y^2$ and $z^2$ are not all the same. The $z$ direction is squashed, so it is an ellipsoid.

   </details>

## Check your understanding: worked problems
<!-- bite: 6b98e89f-defa-4b60-968b-87c57ad22f85 -->

1. <!-- q: open id="f499d8a7" -->
   Find the equation of the sphere with centre $(2, 0, -1)$ that passes through $(4, 3, 5)$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   r^2 &= (4 - 2)^2 + (3 - 0)^2 + (5 + 1)^2 &&\text{add and subtract inside the brackets} \\
   &= 2^2 + 3^2 + 6^2 &&\text{square, and add} \\
   &= 49
   \end{aligned}$$

   $\mathbf{(x - 2)^2 + y^2 + (z + 1)^2 = 49}$.

   </details>

2. <!-- q: open id="93612508" -->
   Find the centre and the radius of $x^2 + y^2 + z^2 + 2x - 8y + 4z + 5 = 0$.

   <details><summary>Answer</summary>

   $u = 1$, $v = -4$, $w = 2$ and $d = 5$. The centre is $\mathbf{(-1, 4, -2)}$.

   $$\begin{aligned}
   r &= \sqrt{u^2 + v^2 + w^2 - d} &&\text{put the values in} \\
   &= \sqrt{1 + 16 + 4 - 5} &&\text{add, subtract, and take the root} \\
   &= \mathbf{4}
   \end{aligned}$$

   </details>

3. <!-- q: open id="808ff8b0" -->
   Find the tangent plane to $x^2 + y^2 + z^2 = 49$ at $(2, 3, 6)$.

   <details><summary>Answer</summary>

   The centre is the origin, so the normal is $(2, 3, 6)$.

   $$\begin{aligned}
   \mathbf n\cdot\mathbf r &= \mathbf n\cdot P &&\text{put the values in} \\
   2x + 3y + 6z &= 4 + 9 + 36 &&\text{add} \\
   \mathbf{2x + 3y + 6z} &= \mathbf{49}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="d9d34070" answer="12" -->
   A plane is 5 units from the centre of a sphere of radius 13. Find the radius of the circle in which it cuts the sphere.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{circle's radius} &= \sqrt{r^2 - p^2} &&\text{put the values in} \\
   &= \sqrt{169 - 25} &&\text{subtract, and take the root} \\
   &= \mathbf{12}
   \end{aligned}$$

   </details>

5. <!-- q: open id="440f1922" -->
   Where does the line $\mathbf r = (-3, 1, 2) + t(1, 0, 0)$ meet the sphere $x^2 + y^2 + z^2 = 9$?

   <details><summary>Answer</summary>

   On the line, $x = t - 3$, $y = 1$ and $z = 2$.

   $$\begin{aligned}
   (t - 3)^2 + 1 + 4 &= 9 &&\text{take 5 from both sides} \\
   (t - 3)^2 &= 4 &&\text{take the root of both sides} \\
   t - 3 &= \pm2
   \end{aligned}$$

   $x = t - 3$, so the points are $\mathbf{(2, 1, 2)}$ and $\mathbf{(-2, 1, 2)}$.

   </details>

## Flashcards
<!-- bite: 5efe31c6-a7f7-454c-8d7e-69c07ecbddfb -->

1. <!-- card: id="61ba25eb" --> What is a sphere?

   <details><summary>Answer</summary>

   The set of all points in space at a fixed distance (the radius) from a fixed point (the centre).

   </details>

2. <!-- card: id="cca0776f" --> State the equation of a sphere with centre $(a, b, c)$ and radius $r$.

   <details><summary>Answer</summary>

   $(x - a)^2 + (y - b)^2 + (z - c)^2 = r^2$

   </details>

3. <!-- card: id="04d9caad" --> Centre of $x^2 + y^2 + z^2 + 2ux + 2vy + 2wz + d = 0$?

   <details><summary>Answer</summary>

   $(-u, -v, -w)$

   </details>

4. <!-- card: id="bb7fa78f" --> Radius of $x^2 + y^2 + z^2 + 2ux + 2vy + 2wz + d = 0$?

   <details><summary>Answer</summary>

   $\sqrt{u^2 + v^2 + w^2 - d}$

   </details>

5. <!-- card: id="e0d96933" --> What is the normal of a tangent plane to a sphere?

   <details><summary>Answer</summary>

   The radius drawn to the point of contact.

   </details>

6. <!-- card: id="fb483692" --> What is a great circle?

   <details><summary>Answer</summary>

   The cut made by a plane through the centre. It is the biggest circle on the sphere.

   </details>

## Before moving on
<!-- bite: 953c040c-1219-480f-8f2e-46fbcf4d2c8d -->

You are done when you can, with the lesson closed:

- [ ] Read the centre and the radius off a general equation.
- [ ] Find a tangent plane.
- [ ] Say what a plane does to a sphere, from its distance to the centre.

Change one plus sign in the sphere's equation to a minus and you get a cooling tower. **Next:** [[mathematics/03-geometry-trigonometry/07-analytic-geometry-3d/02-quadric-surfaces|Quadric Surfaces]].

## Related
<!-- bite: d6f2cc3a-ce73-4125-92b3-efe62275f381 -->

- [[mathematics/04-linear-algebra/02-vectors/03-vectors-3|Vectors 3]]: the dot product used for the planes

## About this lesson
<!-- bite: bb92d471-b764-44d1-8e28-2fc1ff3c19d2 -->

**Level:** Foundation. Read it after lines and planes. **Covers:** the equation of a sphere in both forms, points inside and outside, diameters, tangent planes, and cuts by planes and lines. Every answer is checked, and every picture drawn, by `scripts/diagrams/statics_113.py`.
