---
id: 00cb3b53-f005-41af-b859-2440a9f656a0
---

# Conic Sections 1: The Parabola

**A parabola is the path of a point that stays as far from a fixed point as it is from a fixed line.**

## Before you start
<!-- bite: dc42f5aa-4b9c-4cad-aeb7-1b8697ada95d -->

- You can find distances, gradients and the equation of a line: [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/01-coordinate-geometry|Coordinate Geometry]].
- You can complete the square, and solve a quadratic equation.

**What you will be able to do after this lesson:**

1. Say what the conic sections are, and tell them apart by one number.
2. Find the focus and the directrix of a parabola from its equation.
3. Find the equation of a parabola from its shape.
4. Find the tangent and the normal at a point.

## Cut a cone
<!-- bite: b3b86257-484b-4817-81bc-e481a126ac23 -->

Take a cone of ice cream (upside down, and empty). Cut it straight across: the edge of the cut is a circle. Tilt the knife a little: a stretched circle. Tilt it until it is parallel to the side of the cone: the cut never closes. Tilt it even more: it opens wider.

> **A conic section is a curve that you get when a flat plane cuts a cone.**

## Four ways to cut
<!-- bite: 75524dd4-7a35-4fcc-906c-889253a7017d -->

A **section** is a cut, and a **plane** is a flat sheet. The three curves after the circle are the **ellipse**, the **parabola** and the **hyperbola**.

![Four cuts through a cone: a circle, an ellipse, a parabola and a hyperbola.](../../../images/con-cuts.svg)

## One number tells them apart
<!-- bite: 0ef768ff-3e05-4037-86f8-932f671c97b4 -->

All three curves can be drawn with one rule. Fix a point $S$, the **focus**, and a line, the **directrix**. Let $P$ be a point that moves, and $PM$ its shortest distance to the line.

> **A conic is the path of a point $P$ that moves so that $\dfrac{PS}{PM} = e$, where $e$ is a constant called the eccentricity.**

## Less than 1, exactly 1, more than 1
<!-- bite: 12687d3b-2526-4382-9193-091181fd4959 -->

| $e$ | Curve |
| :--- | :--- |
| less than 1 | ellipse |
| exactly 1 | parabola |
| more than 1 | hyperbola |

"Eccentric" means "off-centre", or a bit odd. The nearer $e$ is to 0, the rounder the curve. This lesson is about $e = 1$.

![Three curves with the same focus and the same directrix, for e = 0.5, 1 and 2.](../../../images/con-ecc.svg)

## What a parabola is
<!-- bite: a7981be7-4cba-4a25-9237-eaaf5c6223de -->

> **A parabola is the path of a point that is always the same distance from a fixed point, the focus, and from a fixed line, the directrix.**

Picture a goat that must stay as far from the river (a line) as from its shed (a point). The track that it wears into the grass is a parabola.

The point halfway between them is on the curve. It is the turning point, and it is called the **vertex**. The line through the focus and the vertex is the **axis**: the curve is the same on both sides of it.

![A parabola with its focus, directrix and vertex. From three points, the distance to the focus equals the distance to the line.](../../../images/par-def.svg)

## Its equation
<!-- bite: 7bb22ad6-c747-4f5f-bdd3-00778cb88851 -->

Put the vertex at the origin, the focus at $S(a, 0)$, and the directrix at $x = -a$. Let $P(x, y)$ be any point on the curve.

$$\begin{aligned}
PS &= PM &&\text{write each distance with coordinates} \\
\sqrt{(x - a)^2 + y^2} &= x + a &&\text{square both sides} \\
(x - a)^2 + y^2 &= (x + a)^2 &&\text{open the brackets} \\
x^2 - 2ax + a^2 + y^2 &= x^2 + 2ax + a^2 &&\text{take } x^2 \text{ and } a^2 \text{ from both sides, and add } 2ax \\
y^2 &= 4ax
\end{aligned}$$

So one number, $a$, fixes the whole curve. It is the distance from the vertex to the focus.

## The parabola on one page
<!-- bite: aa013a7e-a8e1-40f3-93a6-bfb853b8d123 -->

For $y^2 = 4ax$:

| Part | Where |
| :--- | :--- |
| vertex | $(0, 0)$ |
| focus | $(a, 0)$ |
| directrix | $x = -a$ |
| width through the focus (the **latus rectum**) | $4a$ |
| any point, from a number $t$ | $(at^2, 2at)$ |
| tangent at $(x_1, y_1)$ | $yy_1 = 2a(x + x_1)$, with gradient $\dfrac{2a}{y_1}$ |
| normal at $(x_1, y_1)$ | gradient $-\dfrac{y_1}{2a}$ |
| line $y = mx + c$ that touches it | $c = \dfrac am$ |

$x^2 = 4ay$ is the same curve standing up, with its focus at $(0, a)$. With the vertex at $(h, k)$, use $(y - k)^2 = 4a(x - h)$.

## Worked example 1: read the equation
<!-- bite: 891264a5-f6ad-4fa8-9991-3368ba3b05a1 -->

Find the focus, the directrix and the latus rectum of $y^2 = 12x$. The unknown $a = ?$

$$\begin{aligned}
4a &= 12 &&\text{divide both sides by 4} \\
a &= 3
\end{aligned}$$

So the focus is $\mathbf{(3, 0)}$, the directrix is $\mathbf{x = -3}$, and the latus rectum is $4a = \mathbf{12}$ long.

**Check with a point:** $(3, 6)$ is on the curve, since $36 = 12 \times 3$. It is 6 from the focus, and $3 + 3 = 6$ from the line. ✓

![The curve y² = 12x, its focus at (3, 0), its directrix x = −3, and the latus rectum from (3, −6) to (3, 6).](../../../images/par-ex1.svg)

## Worked example 2: a satellite dish
<!-- bite: 215281f9-9fe2-4cf1-81d4-c7023ea51ae1 -->

A dish is 4 m wide and 0.5 m deep. Its cross-section is a parabola. The signal is gathered at the focus. How far from the bottom of the dish must the receiver sit?

Put the bottom at the origin, with the dish opening upwards: $x^2 = 4ay$. The rim is the point $(2, 0.5)$. The unknown $a = ?$

$$\begin{aligned}
x^2 &= 4ay &&\text{put } x = 2 \text{ and } y = 0.5 \text{ in} \\
4 &= 4a(0.5) &&\text{multiply} \\
4 &= 2a &&\text{divide both sides by 2} \\
a &= \mathbf{2 \text{ m}}
\end{aligned}$$

![The dish, 4 m wide and 0.5 m deep. Signals come straight down and all bounce to the focus, 2 m up.](../../../images/par-ex2.svg)

## Worked example 3: a moved parabola
<!-- bite: 9df9bf5e-cb8e-491c-9e86-c21ff7ea6b60 -->

Find the vertex, the focus and the directrix of $y^2 - 4y - 8x + 12 = 0$.

Put the $y$ terms together, and complete the square. The unknown form is $(y - k)^2 = 4a(x - h)$.

$$\begin{aligned}
y^2 - 4y - 8x + 12 &= 0 &&\text{move everything without } y \text{ to the right} \\
y^2 - 4y &= 8x - 12 &&\text{add 4 to both sides, to complete the square} \\
(y - 2)^2 &= 8x - 8 &&\text{take out 8} \\
(y - 2)^2 &= 8(x - 1)
\end{aligned}$$

So the vertex is $\mathbf{(1, 2)}$ and $4a = 8$, so $a = 2$. The focus is 2 to the right of the vertex, $\mathbf{(3, 2)}$, and the directrix is 2 to the left, $\mathbf{x = -1}$.

![The parabola moved 1 right and 2 up, with its vertex (1, 2), focus (3, 2) and directrix x = −1.](../../../images/par-ex3.svg)

## What tangents and normals are
<!-- bite: e97d4079-5f29-4c35-9a94-d86001725cf8 -->

> **The tangent to a curve at a point is the straight line that just touches the curve there and has the same gradient. The normal is the line through that point at right angles to the tangent.**

Lay a ruler against a bowl: the ruler is a tangent. A pencil standing straight out of the bowl at that spot is a normal.

Perpendicular gradients multiply to $-1$. So if the tangent has gradient $m$, the normal has gradient $-\dfrac1m$.

![A curve with its tangent and its normal at one point, meeting at 90 degrees.](../../../images/par-tannorm.svg)

## The gradient, without calculus
<!-- bite: 5d77fb28-6f32-45fe-a246-a2093a06b017 -->

Take two points $(x_1, y_1)$ and $(x_2, y_2)$ on $y^2 = 4ax$, and join them. Subtract the two equations:

$$\begin{aligned}
y_2^2 - y_1^2 &= 4a(x_2 - x_1) &&\text{factorise the left side} \\
(y_2 - y_1)(y_2 + y_1) &= 4a(x_2 - x_1) &&\text{divide both sides by } (x_2 - x_1)(y_2 + y_1) \\
\frac{y_2 - y_1}{x_2 - x_1} &= \frac{4a}{y_1 + y_2}
\end{aligned}$$

## From a chord to a tangent
<!-- bite: 71597821-b1c4-4612-91b2-f1357f4e1381 -->

Now slide the second point into the first, so $y_2$ becomes $y_1$. The joining line becomes the tangent, with gradient $\dfrac{4a}{2y_1} = \dfrac{2a}{y_1}$.

If you know calculus, differentiate $y^2 = 4ax$ instead: $2y\dfrac{dy}{dx} = 4a$ gives the same.

![Three lines from one point of the parabola to nearer and nearer points, turning into the tangent.](../../../images/par-chord.svg)

## Worked example 4: a tangent and a normal
<!-- bite: ff839b64-08da-4f7d-84d2-f69a09f35258 -->

Find the tangent and the normal to $y^2 = 8x$ at $(2, 4)$.

$4a = 8$, so $a = 2$. The gradient $m = ?$

$$\begin{aligned}
m &= \frac{2a}{y_1} &&\text{put the values in} \\
&= \frac44 &&\text{divide} \\
&= 1
\end{aligned}$$

**Tangent**, through $(2, 4)$:

$$\begin{aligned}
y - y_1 &= m(x - x_1) &&\text{put the values in} \\
y - 4 &= x - 2 &&\text{add 4 to both sides} \\
y &= \mathbf{x + 2}
\end{aligned}$$

**Normal**, with gradient $-1$:

$$\begin{aligned}
y - y_1 &= -\frac1m(x - x_1) &&\text{put the values in} \\
y - 4 &= -(x - 2) &&\text{open the bracket, and add 4} \\
y &= \mathbf{-x + 6}
\end{aligned}$$

![The curve y² = 8x with the tangent y = x + 2 and the normal y = −x + 6 at (2, 4).](../../../images/par-ex4.svg)

## Worked example 5: where does the normal go?
<!-- bite: 080a3c36-db83-4b0a-b4cd-1e141d01cb35 -->

Where does the normal of Worked example 4 meet the parabola again?

Both $y = 6 - x$ and $y^2 = 8x$ are true there. The unknown $x = ?$

$$\begin{aligned}
y^2 &= 8x &&\text{put } y = 6 - x \text{ in} \\
(6 - x)^2 &= 8x &&\text{open the bracket} \\
36 - 12x + x^2 &= 8x &&\text{take } 8x \text{ from both sides} \\
x^2 - 20x + 36 &= 0 &&\text{factorise} \\
(x - 2)(x - 18) &= 0
\end{aligned}$$

$x = 2$ is where we started. So the other point has $x = 18$ and $y = 6 - 18 = -12$: the point $\mathbf{(18, -12)}$.

![The normal leaves (2, 4), crosses the inside of the parabola, and meets it again at (18, −12).](../../../images/par-ex5.svg)

## Worked example 6: make a line touch
<!-- bite: f88c9f9f-96e7-4861-9b21-7c93e84dc1e8 -->

Find the line with gradient 2 that touches $y^2 = 16x$, and the point where it touches.

Let the line be $y = 2x + c$. The unknown $c = ?$

$$\begin{aligned}
y^2 &= 16x &&\text{put } y = 2x + c \text{ in} \\
(2x + c)^2 &= 16x &&\text{open the bracket, and take } 16x \text{ from both sides} \\
4x^2 + (4c - 16)x + c^2 &= 0 &&\text{to touch, the two answers must be equal: } B^2 - 4AC = 0 \\
(4c - 16)^2 - 16c^2 &= 0 &&\text{open the bracket, and collect like terms} \\
256 - 128c &= 0 &&\text{add } 128c \text{ to both sides, then divide by 128} \\
c &= 2
\end{aligned}$$

So the line is $\mathbf{y = 2x + 2}$. The rule $c = \dfrac am = \dfrac42 = 2$ gives it at once. Then $4x^2 - 8x + 4 = 0$, so $x = 1$ and $y = 4$: it touches at $\mathbf{(1, 4)}$.

![Three lines of gradient 2 near y² = 16x: one crosses it twice, one misses it, and y = 2x + 2 touches it at (1, 4).](../../../images/par-ex6.svg)

## Common pitfalls
<!-- bite: 338526a7-1523-4878-a16e-0fcd35f9b432 -->

1. **Taking $4a$ for $a$.** In $y^2 = 12x$, $a$ is 3, not 12.
2. **Turning the curve the wrong way.** $y^2 = 4ax$ lies on its side. $x^2 = 4ay$ stands up.
3. **Forgetting that the vertex moved.** For $(y - 2)^2 = 8(x - 1)$, count the focus from $(1, 2)$, not from the origin.
4. **Using the tangent's gradient for the normal.** Turn it over **and** change its sign.

## Check your understanding
<!-- bite: f1d8f843-eb9b-42e1-98e9-10a3298f91f0 -->

1. <!-- q: mcq id="fbef2e0b" -->
   A point moves so that its distance to a fixed point equals its distance to a fixed line. What does it draw?

   - [ ] An ellipse
   - [x] A parabola
   - [ ] A hyperbola
   - [ ] A circle

   <details><summary>Answer</summary>

   Equal distances mean $e = 1$, and that is the parabola.

   </details>

2. <!-- q: mcq id="78bb6f6b" -->
   Which way does $x^2 = 20y$ open?

   - [x] Up
   - [ ] Down
   - [ ] Left
   - [ ] Right

   <details><summary>Answer</summary>

   $x^2$ is never negative, so $y$ is never negative. The curve sits above the $x$ axis and opens up.

   </details>

3. <!-- q: gap id="990d4ddb" answers="5;-5" -->
   For $y^2 = 20x$, the focus is at (___, 0) and the directrix is $x =$ ___.

   <details><summary>Answer</summary>

   $4a = 20$, so $a = 5$.

   </details>

4. <!-- q: open id="cb7ed847" -->
   Why do torches and car headlamps use a mirror shaped like a parabola?

   <details><summary>Answer</summary>

   A lamp at the focus sends light to every part of the mirror, and all of it leaves parallel to the axis. So the beam goes straight ahead instead of spreading out. It is the satellite dish, run backwards.

   </details>

## Check your understanding: worked problems
<!-- bite: 798bf844-0083-4a39-b1c9-d7a5f6a1d834 -->

1. <!-- q: open id="9aa1fd1a" -->
   Find the vertex, focus and directrix of $x^2 = 6y$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   4a &= 6 &&\text{divide both sides by 4} \\
   a &= 1.5
   \end{aligned}$$

   The curve opens upwards: the vertex is $\mathbf{(0, 0)}$, the focus is $\mathbf{(0, 1.5)}$, and the directrix is $\mathbf{y = -1.5}$.

   </details>

2. <!-- q: open id="e55fe079" -->
   A parabola has its vertex at the origin, its axis along the $x$ axis, and it passes through $(4, 8)$. Find its equation and its focus.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   y^2 &= 4ax &&\text{put } x = 4 \text{ and } y = 8 \text{ in} \\
   64 &= 16a &&\text{divide both sides by 16} \\
   a &= 4
   \end{aligned}$$

   So the equation is $\mathbf{y^2 = 16x}$ and the focus is $\mathbf{(4, 0)}$.

   </details>

3. <!-- q: open id="0c3ef9d0" -->
   Find the tangent and the normal to $y^2 = 4x$ at $(4, 4)$.

   <details><summary>Answer</summary>

   $a = 1$.

   $$\begin{aligned}
   m &= \frac{2a}{y_1} &&\text{put the values in} \\
   &= \tfrac12
   \end{aligned}$$

   Tangent: $y - 4 = \frac12(x - 4)$, so $\mathbf{y = \frac12x + 2}$. Normal, with gradient $-2$: $y - 4 = -2(x - 4)$, so $\mathbf{y = -2x + 12}$.

   </details>

4. <!-- q: open id="0a89abf1" -->
   Find the vertex and the focus of $y^2 + 6y - 4x + 1 = 0$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   y^2 + 6y &= 4x - 1 &&\text{add 9 to both sides, to complete the square} \\
   (y + 3)^2 &= 4x + 8 &&\text{take out 4} \\
   (y + 3)^2 &= 4(x + 2)
   \end{aligned}$$

   The vertex is $\mathbf{(-2, -3)}$. $a = 1$, so the focus is $\mathbf{(-1, -3)}$.

   </details>

5. <!-- q: exact id="8ce91eda" answer="3" -->
   The line $y = x + c$ touches $y^2 = 12x$. Find $c$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   c &= \frac am &&\text{put } a = 3 \text{ and } m = 1 \text{ in} \\
   &= \mathbf{3}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: b427c4ab-5288-49db-8d26-d52df633399c -->

1. <!-- card: id="d29843ed" --> What is a conic section?

   <details><summary>Answer</summary>

   A curve that you get when a flat plane cuts a cone.

   </details>

2. <!-- card: id="4cb13e47" --> What is the eccentricity of a conic?

   <details><summary>Answer</summary>

   The constant ratio: distance to the focus over distance to the directrix.

   </details>

3. <!-- card: id="70b241ed" --> Which conics have $e < 1$, $e = 1$ and $e > 1$?

   <details><summary>Answer</summary>

   Ellipse, parabola, hyperbola.

   </details>

4. <!-- card: id="70f340cc" --> Where are the focus and the directrix of $y^2 = 4ax$?

   <details><summary>Answer</summary>

   Focus $(a, 0)$, directrix $x = -a$.

   </details>

5. <!-- card: id="980cba14" --> What is the gradient of the tangent to $y^2 = 4ax$ at $(x_1, y_1)$?

   <details><summary>Answer</summary>

   $\dfrac{2a}{y_1}$.

   </details>

6. <!-- card: id="e5050cee" --> What is a normal?

   <details><summary>Answer</summary>

   The line through a point of a curve, at right angles to the tangent there.

   </details>

## Before moving on
<!-- bite: 70a90f1d-c1fa-4306-93ef-f6fd911d0b37 -->

You are done when you can, with the lesson closed:

- [ ] Get $y^2 = 4ax$ from "same distance from the point and the line".
- [ ] Find the focus of a moved parabola by completing the square.
- [ ] Find a tangent and a normal.

With $e = 1$ the goat can walk away for ever. What if it must always stay nearer to the shed than to the river? Then its track closes up. **Next:** [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/02-conic-sections/02-conic-sections-2|Conic Sections 2]], on the ellipse.

## Related
<!-- bite: 18a76928-6bfc-4c9f-be11-c162148ae307 -->

- [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/01-coordinate-geometry|Coordinate Geometry]]: lines, circles and perpendicular gradients
- [[rigid-body-dynamics/01-kinematics-of-a-particle/02-kinematics-of-a-particle-2|Kinematics of a Particle 2]]: the path of a thrown ball is a parabola

## About this lesson
<!-- bite: 83e6651d-a0dd-46c9-bf36-6c89973a15b1 -->

**Level:** Foundation. **Covers:** the conic sections and eccentricity, the parabola with its focus, directrix and latus rectum, moved parabolas, and tangents and normals without calculus. Every answer is checked, and every picture drawn, by `scripts/diagrams/conics_103.py`.
