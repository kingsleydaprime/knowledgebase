---
id: 04f3fdb5-63bd-49d7-8d52-3363ea665efd
---

# Conic Sections 2: The Ellipse

**An ellipse is a circle stretched in one direction, with two special points inside it.**

## Before you start
<!-- bite: 29c7dc3a-106c-4520-8509-f9ccd2cddb98 -->

- You know the focus, the directrix and the eccentricity: [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/02-conic-sections/01-conic-sections-1|Conic Sections 1]].
- You can find a tangent and a normal from a gradient: [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/02-conic-sections/01-conic-sections-1|Conic Sections 1]].

**What you will be able to do after this lesson:**

1. Find the axes, the foci, the directrices and the eccentricity of an ellipse.
2. Find the equation of an ellipse from two pins and a string.
3. Handle an ellipse that stands up or has moved.
4. Find its tangent and its normal at a point.

## Two pins and a string
<!-- bite: 9e0ced1b-4222-4e07-9472-596d613ed158 -->

Push two pins into a board. Tie a loose string between them. Pull the string tight with a pencil, and move the pencil round. You draw an ellipse. A gardener marks out a flower bed in the same way.

> **An ellipse is the path of a point that moves so that the sum of its distances from two fixed points, the foci, is constant.**

## Seeing the string
<!-- bite: 59532b38-a17b-411c-ad3c-0f258e51b72d -->

**Foci** is the plural of focus. The sum is constant because the string never changes its length.

![Two pins S and S', with a string pulled tight to a pencil at P. The two parts of the string always add up to 10.](../../../images/ell-string.svg)

## Its parts
<!-- bite: b973616e-09a2-4bd0-8b43-d9e93f05be79 -->

- The long way across is the **major axis**, of length $2a$. Half of it, $a$, is the **semi-major axis**.
- The short way across is the **minor axis**, of length $2b$.
- The foci are on the major axis, at a distance $c$ from the centre.

Pull the string to the end of the major axis: its length must be $2a$. Now pull it to the top. By symmetry, each half is $a$. That makes a right triangle with sides $b$ and $c$ and hypotenuse $a$:

$$a^2 = b^2 + c^2$$

![The string at the top of the ellipse. Half of it, a, is the hypotenuse of a right triangle with sides b and c.](../../../images/ell-parts.svg)

## Its equation
<!-- bite: 626868e7-9b3a-44fd-837a-79527b64b1a5 -->

Use the focus and the directrix, with $e < 1$. Put the focus at $S(ae, 0)$ and the directrix at $x = \dfrac ae$.

$$\begin{aligned}
PS^2 &= e^2\,PM^2 &&\text{write each distance with coordinates} \\
(x - ae)^2 + y^2 &= e^2\left(\frac ae - x\right)^2 &&\text{open the brackets} \\
x^2 - 2aex + a^2e^2 + y^2 &= a^2 - 2aex + e^2x^2 &&\text{collect like terms: } -2aex \text{ goes away} \\
x^2(1 - e^2) + y^2 &= a^2(1 - e^2) &&\text{divide both sides by } a^2(1 - e^2) \\
\frac{x^2}{a^2} + \frac{y^2}{a^2(1 - e^2)} &= 1 &&\text{write } b^2 \text{ for } a^2(1 - e^2) \\
\frac{x^2}{a^2} + \frac{y^2}{b^2} &= 1
\end{aligned}$$

And $c = ae$, so $e = \dfrac ca$: how far the foci are from the centre, as a part of $a$.

## The ellipse on one page
<!-- bite: f9b21413-e8fd-4221-ba1e-9d431241e7d3 -->

For $\dfrac{x^2}{a^2} + \dfrac{y^2}{b^2} = 1$ with $a > b$:

| Part | Formula |
| :--- | :--- |
| foci | $(\pm c, 0)$ with $c^2 = a^2 - b^2$ |
| eccentricity | $e = \dfrac ca$, so $b^2 = a^2(1 - e^2)$ |
| directrices | $x = \pm\dfrac ae$ |
| any point, from an angle $\theta$ | $(a\cos\theta, b\sin\theta)$ |
| tangent at $(x_1, y_1)$ | $\dfrac{xx_1}{a^2} + \dfrac{yy_1}{b^2} = 1$, with gradient $-\dfrac{b^2x_1}{a^2y_1}$ |
| line $y = mx + c$ that touches it | $c^2 = a^2m^2 + b^2$ (this $c$ is the line's intercept) |

If the bigger number is under $y^2$, the ellipse **stands up**: the foci are on the $y$ axis. The major axis always goes with the bigger number.

## Worked example 1: all the parts
<!-- bite: 89baa572-0b55-47d7-a79e-c968a2fda06d -->

Find the axes, the foci, the eccentricity and the directrices of $\dfrac{x^2}{25} + \dfrac{y^2}{9} = 1$.

$a^2 = 25$ and $b^2 = 9$, so $a = 5$ and $b = 3$. The axes are $\mathbf{10}$ and $\mathbf{6}$ long. The unknown $c = ?$

$$\begin{aligned}
c^2 &= a^2 - b^2 &&\text{put the values in} \\
&= 25 - 9 &&\text{subtract} \\
&= 16 &&\text{take the positive root} \\
c &= 4
\end{aligned}$$

The foci are $\mathbf{(\pm4, 0)}$, and $e = \dfrac ca = \dfrac45 = \mathbf{0.8}$. The directrices are $x = \pm\dfrac{a}{e} = \pm\dfrac{5}{0.8}$, so $\mathbf{x = \pm6.25}$.

![The ellipse 10 wide and 6 high, with foci at (±4, 0) and the directrices x = ±6.25.](../../../images/ell-ex1.svg)

## Worked example 2: tidy it first
<!-- bite: 9ef50aba-ae67-44cc-933b-3fc5f144bc01 -->

Find the semi-axes and the eccentricity of $4x^2 + 9y^2 = 36$.

The right side must be 1.

$$\begin{aligned}
4x^2 + 9y^2 &= 36 &&\text{divide both sides by 36} \\
\frac{x^2}{9} + \frac{y^2}{4} &= 1
\end{aligned}$$

So $\mathbf{a = 3}$ and $\mathbf{b = 2}$. The unknown $e = ?$

$$\begin{aligned}
e &= \frac{\sqrt{a^2 - b^2}}{a} &&\text{put the values in} \\
&= \frac{\sqrt5}{3} &&\text{work it out} \\
&= \mathbf{0.745}
\end{aligned}$$

![The ellipse 4x² + 9y² = 36, crossing the axes at ±3 and ±2.](../../../images/ell-ex2.svg)

## Worked example 3: a flower bed
<!-- bite: 7bdb0e9e-92a0-48dc-85f3-9bd6581e646f -->

A gardener puts two pegs 6 m apart, and ties a 10 m rope between them. How long and how wide is the bed? Find its equation.

The rope is $2a = 10$, so $a = 5$. The pegs are $2c = 6$ apart, so $c = 3$. The unknown $b = ?$

$$\begin{aligned}
b^2 &= a^2 - c^2 &&\text{put the values in} \\
&= 25 - 9 &&\text{subtract} \\
&= 16 &&\text{take the positive root} \\
b &= 4
\end{aligned}$$

So the bed is $\mathbf{10 \text{ m}}$ long and $\mathbf{8 \text{ m}}$ wide, and its equation is $\mathbf{\dfrac{x^2}{25} + \dfrac{y^2}{16} = 1}$.

![The flower bed, 10 m by 8 m, with pegs 3 m each side of the centre.](../../../images/ell-ex3.svg)

## Worked example 4: moved, and standing up
<!-- bite: 2881b5aa-0bd1-447a-9041-b314172ee633 -->

Find the centre and the foci of $9x^2 + 4y^2 - 18x + 16y - 11 = 0$.

$$\begin{aligned}
9x^2 - 18x + 4y^2 + 16y &= 11 &&\text{take out 9 and 4} \\
9(x^2 - 2x) + 4(y^2 + 4y) &= 11 &&\text{complete both squares: add } 9 \times 1 \text{ and } 4 \times 4 \text{ to both sides} \\
9(x - 1)^2 + 4(y + 2)^2 &= 36 &&\text{divide both sides by 36} \\
\frac{(x - 1)^2}{4} + \frac{(y + 2)^2}{9} &= 1
\end{aligned}$$

The centre is $\mathbf{(1, -2)}$. The bigger number, 9, is under $y$, so the ellipse stands up, with $a = 3$ and $b = 2$. Then $c = \sqrt{9 - 4} = 2.24$, straight up and down from the centre. The foci are $\mathbf{(1, 0.24)}$ and $\mathbf{(1, -4.24)}$.

![A tall ellipse with its centre at (1, −2), and the foci above and below the centre.](../../../images/ell-ex4.svg)

## The gradient of an ellipse
<!-- bite: c38dfa75-ec15-40e3-b511-7e9b933594e8 -->

Take two points on the ellipse, and subtract their equations:

$$\begin{aligned}
\frac{x_2^2 - x_1^2}{a^2} + \frac{y_2^2 - y_1^2}{b^2} &= 0 &&\text{factorise each top} \\
\frac{(x_2 - x_1)(x_2 + x_1)}{a^2} + \frac{(y_2 - y_1)(y_2 + y_1)}{b^2} &= 0 &&\text{rearrange for the gradient of the joining line} \\
\frac{y_2 - y_1}{x_2 - x_1} &= -\frac{b^2(x_1 + x_2)}{a^2(y_1 + y_2)}
\end{aligned}$$

## The formula, and its minus sign
<!-- bite: 8163de76-9514-4d22-bcb7-831331d50111 -->

Slide the second point into the first. The top becomes $2x_1$, the bottom $2y_1$, and the 2s cancel:

$$m = -\frac{b^2x_1}{a^2y_1}$$

The minus sign makes sense: at the top right of the curve, both coordinates are positive and the curve goes down.

![An ellipse with short tangents at eight points. At the top right they slope down.](../../../images/ell-grad.svg)

## Worked example 5: a tangent and a normal
<!-- bite: 8434a381-cfcf-4eb9-bacd-818ae196da0a -->

Find the tangent and the normal to $\dfrac{x^2}{20} + \dfrac{y^2}{5} = 1$ at $(4, 1)$.

$a^2 = 20$ and $b^2 = 5$. The gradient $m = ?$

$$\begin{aligned}
m &= -\frac{b^2x_1}{a^2y_1} &&\text{put the values in} \\
&= -\frac{5 \times 4}{20 \times 1} &&\text{work it out} \\
&= -1
\end{aligned}$$

**Tangent:** $y - 1 = -(x - 4)$, so $\mathbf{y = -x + 5}$.

**Normal**, with gradient 1: $y - 1 = x - 4$, so $\mathbf{y = x - 3}$.

**Check** with the formula: $\dfrac{4x}{20} + \dfrac{y}{5} = 1$. Multiply by 5: $x + y = 5$. ✓

![The ellipse with the tangent y = −x + 5 and the normal y = x − 3 at (4, 1).](../../../images/ell-ex5.svg)

## Worked example 6: tangents with a given gradient
<!-- bite: a1d6a844-d11e-4bf1-813a-04cfc6eb3b37 -->

Find the lines with gradient 1 that touch $\dfrac{x^2}{9} + \dfrac{y^2}{16} = 1$. The unknown intercept $c = ?$

Here the number under $x^2$ is 9 and the number under $y^2$ is 16.

$$\begin{aligned}
c^2 &= a^2m^2 + b^2 &&\text{put 9, 1 and 16 in} \\
&= 9 + 16 &&\text{add} \\
&= 25 &&\text{take the root, both signs} \\
c &= \pm5
\end{aligned}$$

There are two such lines, one on each side: $\mathbf{y = x + 5}$ and $\mathbf{y = x - 5}$.

![A tall ellipse held between the two parallel lines y = x + 5 and y = x − 5.](../../../images/ell-ex6.svg)

## Common pitfalls
<!-- bite: 9b0aebff-247d-42df-aebf-d5b0cf32e0cf -->

1. **Not making the right side 1.** Divide first, then read $a^2$ and $b^2$.
2. **Mixing the two rules.** For the ellipse, $c^2 = a^2 - b^2$, and $a$ is the biggest of the three.
3. **Always putting the foci on the $x$ axis.** Look for the bigger number.
4. **Reading $a^2$ as $a$.** $\dfrac{x^2}{25}$ means $a = 5$.

## Check your understanding
<!-- bite: 9c5f3180-4038-4231-9be4-4829b3eca467 -->

1. <!-- q: mcq id="d1f79897" -->
   Two ellipses have $e = 0.1$ and $e = 0.9$. Which one is nearly a circle?

   - [x] $e = 0.1$
   - [ ] $e = 0.9$
   - [ ] Both
   - [ ] Neither

   <details><summary>Answer</summary>

   $e = \frac ca$. When $e$ is small, the foci are close to the centre, and the curve is nearly round. At $e = 0$ it is a circle.

   </details>

2. <!-- q: mcq id="4a94a498" -->
   Where are the foci of $\dfrac{x^2}{16} + \dfrac{y^2}{25} = 1$?

   - [ ] $(\pm3, 0)$
   - [x] $(0, \pm3)$
   - [ ] $(0, \pm5)$
   - [ ] $(\pm4, 0)$

   <details><summary>Answer</summary>

   25 is bigger and is under $y^2$, so the foci are on the $y$ axis, with $c^2 = 25 - 16 = 9$.

   </details>

3. <!-- q: gap id="12ed7b58" answers="13;5" -->
   For $\dfrac{x^2}{169} + \dfrac{y^2}{144} = 1$, $a =$ ___ and $c =$ ___.

   <details><summary>Answer</summary>

   $a = \sqrt{169} = 13$ and $c = \sqrt{169 - 144} = 5$.

   </details>

4. <!-- q: open id="18f8aa6c" -->
   The Earth goes round the Sun on an ellipse, with the Sun at one focus. Is the Earth always at the same distance from the Sun?

   <details><summary>Answer</summary>

   No. It is nearest at one end of the major axis, at a distance $a - c$, and farthest at the other end, at $a + c$. For the Earth $e$ is only about 0.017, so the path is nearly a circle.

   </details>

## Check your understanding: worked problems
<!-- bite: 7c281457-33fe-41ac-a46f-053123e26f80 -->

1. <!-- q: exact id="9751f8de" answer="0.6" accept="3/5" -->
   Find the eccentricity of $\dfrac{x^2}{100} + \dfrac{y^2}{64} = 1$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   c^2 &= a^2 - b^2 &&\text{put the values in} \\
   &= 100 - 64 &&\text{subtract, and take the positive root} \\
   c &= 6 &&\text{divide by } a = 10 \\
   e &= \mathbf{0.6}
   \end{aligned}$$

   </details>

2. <!-- q: open id="a6cb9cb2" -->
   Find the equation of the ellipse with foci $(\pm12, 0)$ and a major axis 26 long.

   <details><summary>Answer</summary>

   $2a = 26$, so $a = 13$, and $c = 12$.

   $$\begin{aligned}
   b^2 &= a^2 - c^2 &&\text{put the values in} \\
   &= 169 - 144 &&\text{subtract} \\
   &= 25
   \end{aligned}$$

   So it is $\mathbf{\dfrac{x^2}{169} + \dfrac{y^2}{25} = 1}$.

   </details>

3. <!-- q: open id="cc53df29" -->
   Find the tangent and the normal to $\dfrac{x^2}{12} + \dfrac{y^2}{4} = 1$ at $(3, 1)$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   m &= -\frac{b^2x_1}{a^2y_1} &&\text{put the values in} \\
   &= -\frac{4 \times 3}{12 \times 1} &&\text{work it out} \\
   &= -1
   \end{aligned}$$

   Tangent: $\mathbf{y = -x + 4}$. Normal: $\mathbf{y = x - 2}$.

   </details>

4. <!-- q: open id="e201df0e" -->
   Find the centre, the semi-axes and the foci of $x^2 + 4y^2 - 6x + 8y - 3 = 0$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   (x^2 - 6x) + 4(y^2 + 2y) &= 3 &&\text{complete both squares: add 9 and } 4 \times 1 \\
   (x - 3)^2 + 4(y + 1)^2 &= 16 &&\text{divide both sides by 16} \\
   \frac{(x - 3)^2}{16} + \frac{(y + 1)^2}{4} &= 1
   \end{aligned}$$

   The centre is $\mathbf{(3, -1)}$, with $\mathbf{a = 4}$ and $\mathbf{b = 2}$. $c = \sqrt{12} = 3.46$, so the foci are $\mathbf{(6.46, -1)}$ and $\mathbf{(-0.46, -1)}$.

   </details>

## Flashcards
<!-- bite: acab1170-1386-462f-aa19-a6d01475fc93 -->

1. <!-- card: id="fac9028f" --> What is an ellipse, in terms of two points?

   <details><summary>Answer</summary>

   The path of a point whose distances from the two foci have a constant sum, $2a$.

   </details>

2. <!-- card: id="74c36f9f" --> How are $a$, $b$ and $c$ related in an ellipse?

   <details><summary>Answer</summary>

   $a^2 = b^2 + c^2$, with $a$ the biggest.

   </details>

3. <!-- card: id="142a5387" --> What is the eccentricity of an ellipse?

   <details><summary>Answer</summary>

   $e = \dfrac ca$, less than 1.

   </details>

4. <!-- card: id="8ee199e1" --> What is the gradient of $\dfrac{x^2}{a^2} + \dfrac{y^2}{b^2} = 1$ at $(x_1, y_1)$?

   <details><summary>Answer</summary>

   $-\dfrac{b^2x_1}{a^2y_1}$.

   </details>

5. <!-- card: id="ec39886e" --> How do you know that an ellipse stands up?

   <details><summary>Answer</summary>

   The bigger number is under $y^2$.

   </details>

## Before moving on
<!-- bite: 356154ec-24d6-4511-9d67-46c0d6af8b95 -->

You are done when you can, with the lesson closed:

- [ ] Say why the string is $2a$ long.
- [ ] Find the foci, $e$ and the directrices from the equation.
- [ ] Find a tangent, and check it with $\frac{xx_1}{a^2} + \frac{yy_1}{b^2} = 1$.

The string keeps the **sum** of two distances fixed. What if we keep their **difference** fixed instead? You get a curve in two pieces, and a way to find where a sound came from. **Next:** [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/02-conic-sections/03-conic-sections-3|Conic Sections 3]], on the hyperbola.

## Related
<!-- bite: e9fe0822-bd58-42ce-a0a1-ae0fdef5f707 -->

- [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/02-conic-sections/01-conic-sections-1|Conic Sections 1]]: the focus, the directrix and tangents
- [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/01-coordinate-geometry|Coordinate Geometry]]: the circle, which is the ellipse with $a = b$

## About this lesson
<!-- bite: fe3b4234-a64e-46b9-a51e-694abd6ac47a -->

**Level:** Foundation. **Covers:** the ellipse from a string and from a focus and a directrix, its axes, foci, eccentricity and directrices, moved ellipses, and tangents and normals without calculus. Every answer is checked, and every picture drawn, by `scripts/diagrams/conics_103.py`.
