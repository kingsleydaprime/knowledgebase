---
id: 156f528d-b315-4dd9-b67f-c116601de7ec
---

# Conic Sections 3: The Hyperbola

**A hyperbola is a curve in two separate pieces, which open away from each other and get closer and closer to two straight lines.**

## Before you start
<!-- bite: 55f84cdc-e530-4f43-b6a1-360f9de38f47 -->

- You know the ellipse and its foci: [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/02-conic-sections/02-conic-sections-2|Conic Sections 2]].
- You can find a tangent and a normal from a gradient: [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/02-conic-sections/01-conic-sections-1|Conic Sections 1]].

**What you will be able to do after this lesson:**

1. Find the vertices, the foci, the eccentricity and the asymptotes of a hyperbola.
2. Use it to find where a sound came from.
3. Find its tangent and its normal, and those of $xy = k$.
4. Name a conic from its equation.

## Who heard it first?
<!-- bite: 56b6325a-a0e5-42ba-9b22-9f4faccfa1f9 -->

A gun goes off somewhere in the night. Ada hears it first, and Bola, on the other side of town, hears it 2 seconds later. So the gun is nearer to Ada by exactly 2 seconds of sound. All the places where that is true lie on one curve.

> **A hyperbola is the path of a point that moves so that the difference of its distances from two fixed points, the foci, is constant.**

## Two branches
<!-- bite: 811cd2fe-7e59-4cfd-82bb-5e428807e82d -->

The **difference** is the bigger distance minus the smaller. The ellipse kept the sum, and the hyperbola keeps the difference. It has two pieces, called **branches**: one for the points nearer to Ada, and one for those nearer to Bola.

![Two foci, and the two branches. From a point on the right branch, the distance to the far focus minus the distance to the near one is always 8.](../../../images/hyp-def.svg)

## Its equation
<!-- bite: 37f4fe31-e7df-4055-8aa1-df7faedd9744 -->

Use the focus $(ae, 0)$ and the directrix $x = \dfrac ae$ again. The algebra of the ellipse didn't use $e < 1$, so we can start from its result:

$$\begin{aligned}
\frac{x^2}{a^2} + \frac{y^2}{a^2(1 - e^2)} &= 1 &&\text{now } e > 1 \text{, so } 1 - e^2 \text{ is negative: turn it round} \\
\frac{x^2}{a^2} - \frac{y^2}{a^2(e^2 - 1)} &= 1 &&\text{write } b^2 \text{ for } a^2(e^2 - 1) \\
\frac{x^2}{a^2} - \frac{y^2}{b^2} &= 1
\end{aligned}$$

Put $c = ae$, the distance from the centre to a focus. Then $b^2 = c^2 - a^2$, so

$$c^2 = a^2 + b^2$$

Compare the ellipse, where $c^2 = a^2 - b^2$. Here $c$ is the biggest of the three.

## The lines that it never reaches
<!-- bite: 239c796a-6017-4fd7-9660-41515cee546c -->

Far from the centre, $x$ and $y$ are huge, and the 1 on the right side hardly matters. Then $\dfrac{x^2}{a^2} \approx \dfrac{y^2}{b^2}$, so $y \approx \pm\dfrac bax$.

> **An asymptote is a straight line that a curve gets closer and closer to, but never meets. The hyperbola has two: $y = \dfrac bax$ and $y = -\dfrac bax$.**

To sketch one, draw a box $2a$ wide and $2b$ high round the centre. Its diagonals are the asymptotes. Start each branch where the box touches the $x$ axis, and bend it towards the diagonals.

![The box, its two diagonals, and the two branches bending towards them.](../../../images/hyp-box.svg)

## The hyperbola on one page
<!-- bite: ffdf5876-c70c-4688-b822-257616282af8 -->

For $\dfrac{x^2}{a^2} - \dfrac{y^2}{b^2} = 1$:

| Part | Formula |
| :--- | :--- |
| vertices | $(\pm a, 0)$ |
| foci | $(\pm c, 0)$ with $c^2 = a^2 + b^2$ |
| eccentricity | $e = \dfrac ca$, more than 1 |
| directrices | $x = \pm\dfrac ae$ |
| asymptotes | $y = \pm\dfrac bax$ |
| tangent at $(x_1, y_1)$ | $\dfrac{xx_1}{a^2} - \dfrac{yy_1}{b^2} = 1$, with gradient $\dfrac{b^2x_1}{a^2y_1}$ |

The gradient comes from the ellipse's, with $-b^2$ in place of $b^2$. $a^2$ is always under the **positive** term, even when it is the smaller number. If $y^2$ is the positive term, the branches open up and down.

## Worked example 1: all the parts
<!-- bite: a2816b44-cfb4-45d8-a734-ff3008f89b5d -->

Find the vertices, foci, eccentricity, directrices and asymptotes of $\dfrac{x^2}{16} - \dfrac{y^2}{9} = 1$.

$a = 4$ and $b = 3$. The unknown $c = ?$

$$\begin{aligned}
c^2 &= a^2 + b^2 &&\text{put the values in} \\
&= 16 + 9 &&\text{add, and take the positive root} \\
c &= 5
\end{aligned}$$

- Vertices $\mathbf{(\pm4, 0)}$, foci $\mathbf{(\pm5, 0)}$.
- $e = \dfrac ca = \dfrac54 = \mathbf{1.25}$.
- Directrices: $x = \pm\dfrac{4}{1.25}$, so $\mathbf{x = \pm3.2}$.
- Asymptotes: $\mathbf{y = \pm\frac34x}$.

![The hyperbola with vertices (±4, 0), foci (±5, 0) and the asymptotes y = ±¾x.](../../../images/hyp-ex1.svg)

## Worked example 2: tidy it first
<!-- bite: bfaaa08d-a770-450e-90d1-c00e01308f66 -->

Find the eccentricity and the asymptotes of $9x^2 - 4y^2 = 36$.

$$\begin{aligned}
9x^2 - 4y^2 &= 36 &&\text{divide both sides by 36} \\
\frac{x^2}{4} - \frac{y^2}{9} &= 1
\end{aligned}$$

So $a = 2$ and $b = 3$. The unknown $e = ?$

$$\begin{aligned}
e &= \frac{\sqrt{a^2 + b^2}}{a} &&\text{put the values in} \\
&= \frac{\sqrt{13}}{2} &&\text{work it out} \\
&= \mathbf{1.80}
\end{aligned}$$

The asymptotes are $\mathbf{y = \pm\frac32x}$.

![The hyperbola 9x² − 4y² = 36, with steep asymptotes y = ±1.5x.](../../../images/hyp-ex2.svg)

## Worked example 3: where was the bang?
<!-- bite: e0dba978-518a-49e0-b9ab-082e47a40194 -->

Ada and Bola stand 1000 m apart. Ada hears a bang 2 s before Bola. Sound travels at 340 m/s. Find the curve that the bang is on.

Put the origin halfway between them, so $c = 500$. The difference of the distances is $2 \times 340 = 680$ m.

At a vertex, the distances to the foci are $c + a$ and $c - a$, so the difference is $2a$. So $2a = 680$ and $a = \mathbf{340}$. The unknown $b^2 = ?$

$$\begin{aligned}
b^2 &= c^2 - a^2 &&\text{put the values in} \\
&= 250\,000 - 115\,600 &&\text{subtract} \\
&= 134\,400
\end{aligned}$$

So the curve is $\mathbf{\dfrac{x^2}{115\,600} - \dfrac{y^2}{134\,400} = 1}$, and only the branch nearer to Ada. A third listener gives a second curve, and the bang is where the two cross. Ships once found their place at sea like this, with radio in place of sound.

![Ada and Bola at ±500 m, and the branch on Ada's side where the bang must be.](../../../images/hyp-ex3.svg)

## Worked example 4: a tangent and a normal
<!-- bite: 29f50972-943c-4652-ba4c-a32f1aff7b28 -->

Find the tangent and the normal to $\dfrac{x^2}{8} - \dfrac{y^2}{4} = 1$ at $(4, 2)$. The gradient $m = ?$

$$\begin{aligned}
m &= \frac{b^2x_1}{a^2y_1} &&\text{put the values in} \\
&= \frac{4 \times 4}{8 \times 2} &&\text{work it out} \\
&= 1
\end{aligned}$$

**Tangent:** $y - 2 = x - 4$, so $\mathbf{y = x - 2}$.

**Normal**, with gradient $-1$: $y - 2 = -(x - 4)$, so $\mathbf{y = -x + 6}$.

![The right branch with the tangent y = x − 2 and the normal y = −x + 6 at (4, 2).](../../../images/hyp-ex4.svg)

## The rectangular hyperbola
<!-- bite: f435ff0d-4b03-4042-b259-2ce86f08d18f -->

> **A rectangular hyperbola is one whose asymptotes are at right angles.**

That happens when $a = b$. Turn it by 45° so that the asymptotes become the axes, and its equation is very simple:

$$xy = k$$

You know this curve. If ₦12,000 is shared between $x$ people and each gets $y$ thousand, then $xy = 12$. More people, less each, but never zero.

## The gradient of xy = k
<!-- bite: fedd260f-7c69-4181-bd4e-96291882c279 -->

For two points on it, $\dfrac{y_2 - y_1}{x_2 - x_1} = \dfrac{\frac{k}{x_2} - \frac{k}{x_1}}{x_2 - x_1} = -\dfrac{k}{x_1x_2}$. Slide them together: the gradient is $-\dfrac{k}{x_1^2} = -\dfrac{y_1}{x_1}$.

![The curve xy = 12, with rectangles of area 12 under three of its points.](../../../images/hyp-rect.svg)

## Worked example 5: a tangent to xy = 12
<!-- bite: 3fe3832e-2bc5-4d59-88c5-4db8b1f7bfcf -->

Find the tangent and the normal to $xy = 12$ at $(2, 6)$. The gradient $m = ?$

$$\begin{aligned}
m &= -\frac{y_1}{x_1} &&\text{put the values in} \\
&= -\tfrac62 &&\text{divide} \\
&= -3
\end{aligned}$$

**Tangent:** $y - 6 = -3(x - 2)$, so $\mathbf{y = -3x + 12}$.

**Normal**, with gradient $\frac13$: $y - 6 = \frac13(x - 2)$, so $\mathbf{x - 3y + 16 = 0}$.

The tangent cuts the axes at $(4, 0)$ and $(0, 12)$, and $(2, 6)$ is exactly halfway between. That is true at every point of $xy = k$.

![The curve xy = 12 with its tangent at (2, 6), which cuts the axes at (4, 0) and (0, 12).](../../../images/hyp-ex5.svg)

## Which conic is it?
<!-- bite: 0325bec9-5bd5-4985-9488-2dfed5ae5085 -->

For $Ax^2 + By^2 + Dx + Ey + F = 0$, look only at $A$ and $B$:

| $A$ and $B$ | Curve |
| :--- | :--- |
| equal | circle |
| one of them is 0 | parabola |
| same sign, not equal | ellipse |
| opposite signs | hyperbola |

Then complete the squares to find where it is. (Now and then an equation gives only a point, two lines, or nothing at all, such as $x^2 + y^2 + 1 = 0$.)

![Four small graphs: a circle, a parabola, an ellipse and a hyperbola, each with the signs of A and B.](../../../images/con-which.svg)

## Worked example 6: name it and find it
<!-- bite: b175d1ac-dbb8-4890-81f3-664312a2b96e -->

What curve is $4x^2 - y^2 - 8x - 4y - 4 = 0$? Find its centre and its asymptotes.

4 and $-1$ have opposite signs, so it is a **hyperbola**.

$$\begin{aligned}
4(x^2 - 2x) - (y^2 + 4y) &= 4 &&\text{complete both squares: add } 4 \times 1 \text{, and take away 4} \\
4(x - 1)^2 - (y + 2)^2 &= 4 &&\text{divide both sides by 4} \\
(x - 1)^2 - \frac{(y + 2)^2}{4} &= 1
\end{aligned}$$

The centre is $\mathbf{(1, -2)}$, with $a = 1$ and $b = 2$. The asymptotes go through the centre with gradients $\pm2$: $\mathbf{y + 2 = \pm2(x - 1)}$.

![The hyperbola with its centre at (1, −2), between two asymptotes of gradient ±2.](../../../images/hyp-ex6.svg)

## Common pitfalls
<!-- bite: 501f06ad-a145-49ab-b492-70938c12b49b -->

1. **Using the ellipse's rule.** Hyperbola: $c^2 = a^2 + b^2$. Ellipse: $c^2 = a^2 - b^2$.
2. **Giving $a$ to the bigger number.** In a hyperbola, $a^2$ is under the positive term.
3. **Signs when completing the square.** In $-(y^2 + 4y)$, adding 4 inside the bracket takes 4 **away** from the side.
4. **Joining the branches.** No point of $\frac{x^2}{a^2} - \frac{y^2}{b^2} = 1$ lies between $x = -a$ and $x = a$.

## Check your understanding
<!-- bite: 519b2bcc-5001-4f5b-b95a-272a57ee8732 -->

1. <!-- q: mcq id="a6dbc104" -->
   A point moves so that the difference of its distances from two points is constant. What does it draw?

   - [ ] A parabola
   - [ ] An ellipse
   - [x] A hyperbola
   - [ ] A straight line, always

   <details><summary>Answer</summary>

   The sum fixed gives an ellipse, and the difference fixed gives a hyperbola.

   </details>

2. <!-- q: mcq id="712bf216" -->
   Which curve is $3x^2 + 3y^2 - 6x + 1 = 0$?

   - [x] A circle
   - [ ] A parabola
   - [ ] An ellipse that is not a circle
   - [ ] A hyperbola

   <details><summary>Answer</summary>

   The numbers in front of $x^2$ and $y^2$ are equal.

   </details>

3. <!-- q: gap id="35ed0d3d" answers="13;12/5|2.4" -->
   For $\dfrac{x^2}{25} - \dfrac{y^2}{144} = 1$, $c =$ ___, and one asymptote is $y =$ ___ $x$.

   <details><summary>Answer</summary>

   $c = \sqrt{25 + 144} = 13$, and $\dfrac ba = \dfrac{12}{5}$.

   </details>

4. <!-- q: open id="9ee3d2b3" -->
   Can the eccentricity of a hyperbola be 0.7? Why?

   <details><summary>Answer</summary>

   No. $e = \dfrac ca$ and $c^2 = a^2 + b^2$, so $c$ is always bigger than $a$ and $e$ is always more than 1. With $e = 0.7$ the curve is an ellipse.

   </details>

## Check your understanding: worked problems
<!-- bite: 7121e1fa-a119-4ac4-afc7-fc7d8d434050 -->

1. <!-- q: open id="5613a991" -->
   Find the foci, the eccentricity and the asymptotes of $\dfrac{x^2}{64} - \dfrac{y^2}{36} = 1$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   c^2 &= a^2 + b^2 &&\text{put the values in} \\
   &= 64 + 36 &&\text{add, and take the positive root} \\
   c &= 10
   \end{aligned}$$

   Foci $\mathbf{(\pm10, 0)}$, $e = \frac{10}{8} = \mathbf{1.25}$, asymptotes $\mathbf{y = \pm\frac34x}$.

   </details>

2. <!-- q: open id="fc25c1d7" -->
   A hyperbola has foci $(\pm10, 0)$ and vertices $(\pm6, 0)$. Find its equation.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   b^2 &= c^2 - a^2 &&\text{put the values in} \\
   &= 100 - 36 &&\text{subtract} \\
   &= 64
   \end{aligned}$$

   So it is $\mathbf{\dfrac{x^2}{36} - \dfrac{y^2}{64} = 1}$.

   </details>

3. <!-- q: open id="c95feb1a" -->
   Find the tangent and the normal to $\dfrac{x^2}{6} - \dfrac{y^2}{2} = 1$ at $(3, 1)$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   m &= \frac{b^2x_1}{a^2y_1} &&\text{put the values in} \\
   &= \frac{2 \times 3}{6 \times 1} &&\text{work it out} \\
   &= 1
   \end{aligned}$$

   Tangent: $\mathbf{y = x - 2}$. Normal: $\mathbf{y = -x + 4}$.

   </details>

4. <!-- q: open id="e1f09f7f" -->
   Find the tangent to $xy = 16$ at $(8, 2)$, and where it cuts the axes.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   m &= -\frac{y_1}{x_1} &&\text{put the values in} \\
   &= -\tfrac14
   \end{aligned}$$

   So $y - 2 = -\frac14(x - 8)$, which gives $\mathbf{y = -\frac14x + 4}$. It cuts the axes at $\mathbf{(16, 0)}$ and $\mathbf{(0, 4)}$.

   </details>

5. <!-- q: open id="3b1548da" -->
   Name the curve $x^2 - 4y^2 + 2x + 16y - 19 = 0$, and find its centre and vertices.

   <details><summary>Answer</summary>

   1 and $-4$ have opposite signs, so it is a **hyperbola**.

   $$\begin{aligned}
   (x^2 + 2x) - 4(y^2 - 4y) &= 19 &&\text{complete both squares: add 1, and take away } 4 \times 4 \\
   (x + 1)^2 - 4(y - 2)^2 &= 4 &&\text{divide both sides by 4} \\
   \frac{(x + 1)^2}{4} - (y - 2)^2 &= 1
   \end{aligned}$$

   The centre is $\mathbf{(-1, 2)}$ and $a = 2$, so the vertices are $\mathbf{(1, 2)}$ and $\mathbf{(-3, 2)}$.

   </details>

## Flashcards
<!-- bite: 1bc342e3-3d57-410b-ac71-625284fe6d6e -->

1. <!-- card: id="7b48827f" --> What is a hyperbola, in terms of two points?

   <details><summary>Answer</summary>

   The path of a point whose distances from the two foci have a constant difference, $2a$.

   </details>

2. <!-- card: id="53b840af" --> How are $a$, $b$ and $c$ related in a hyperbola?

   <details><summary>Answer</summary>

   $c^2 = a^2 + b^2$, with $c$ the biggest.

   </details>

3. <!-- card: id="640ffcc1" --> What is an asymptote?

   <details><summary>Answer</summary>

   A straight line that a curve gets closer and closer to, but never meets.

   </details>

4. <!-- card: id="eef58d50" --> What are the asymptotes of $\dfrac{x^2}{a^2} - \dfrac{y^2}{b^2} = 1$?

   <details><summary>Answer</summary>

   $y = \pm\dfrac bax$.

   </details>

5. <!-- card: id="bcbc7ec1" --> What is a rectangular hyperbola?

   <details><summary>Answer</summary>

   One whose asymptotes are at right angles, such as $xy = k$.

   </details>

6. <!-- card: id="7c98a57d" --> How do you name a conic from $A$ and $B$ in $Ax^2 + By^2 + \ldots = 0$?

   <details><summary>Answer</summary>

   Equal: circle. One is 0: parabola. Same sign: ellipse. Opposite signs: hyperbola.

   </details>

## Before moving on
<!-- bite: 5442be35-4f27-4e2b-9d8b-83eee98748a0 -->

You are done when you can, with the lesson closed:

- [ ] Sketch a hyperbola from its box and its diagonals.
- [ ] Find the curve that a bang lies on from two arrival times.
- [ ] Name a conic from its equation, then find its centre.

Every shape so far was made from points and distances. The other way to describe a triangle or a hill is by its **angles**. **Next:** [[mathematics/03-geometry-trigonometry/04-trigonometry/01-ratios-and-right-triangles|Trigonometric Ratios]].

## Related
<!-- bite: c9225253-7109-41ca-ad47-eae726f035c3 -->

- [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/02-conic-sections/01-conic-sections-1|Conic Sections 1]]: eccentricity, tangents and normals
- [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/02-conic-sections/02-conic-sections-2|Conic Sections 2]]: the ellipse, the hyperbola's twin

## About this lesson
<!-- bite: 0670e1b7-6d7d-4f3e-9c54-c314ccfae94e -->

**Level:** Foundation. **Covers:** the hyperbola from two foci and from a focus and a directrix, asymptotes, moved hyperbolas, the rectangular hyperbola, tangents and normals without calculus, and naming a conic from its equation. Every answer is checked, and every picture drawn, by `scripts/diagrams/conics_103.py`.
