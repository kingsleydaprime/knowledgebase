---
id: 23d79c5b-7b6b-4b33-9d5e-f5b7c8e05364
---

# Direction Cosines

**The direction cosines of a vector are the cosines of the angles that it makes with the x, y and z axes.**

## Before you start
<!-- bite: c463421a-2551-4447-9bcb-b5c736c24ea9 -->

- You can find the length of a vector and its unit vector: [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1]].
- You can use the dot product to find an angle: [[mathematics/04-linear-algebra/02-vectors/03-vectors-3|Vectors 3]].
- You know that the cosine of an angle is adjacent over hypotenuse: [[mathematics/03-geometry-trigonometry/04-trigonometry/01-ratios-and-right-triangles|Trigonometric Ratios]].

**What you will be able to do after this lesson:**

1. Write a vector in space with $\mathbf i$, $\mathbf j$ and $\mathbf k$.
2. Find its direction cosines and the three angles.
3. Find a missing angle from the other two.
4. Turn a size and a direction into components.
5. Find the angle between two lines.

## Three steps instead of two
<!-- bite: b057ed30-fa68-4349-b432-c848b8395632 -->

To meet a friend on the third floor of a building, "walk 2 m east and 3 m north" isn't enough. You must also climb. Space needs three numbers.

> **A vector in three dimensions is $\mathbf a = a_x\mathbf i + a_y\mathbf j + a_z\mathbf k$, where $\mathbf i$, $\mathbf j$ and $\mathbf k$ are the unit vectors along the $x$, $y$ and $z$ axes.**

## Reading i, j and k
<!-- bite: 40baece5-23cb-4270-9580-146e9f3ec5a1 -->

A **unit vector** has length 1, so $\mathbf i$ is one step along $x$. The numbers $a_x$, $a_y$, $a_z$ are the **components**: how many steps to take each way. $2\mathbf i + 3\mathbf j + 6\mathbf k$ and $(2, 3, 6)$ are two ways to write the same vector.

![A box 2 by 3 by 6. The vector (2, 3, 6) runs from one bottom corner to the opposite top corner.](../../images/dcos-box.svg)

## How long is the diagonal?
<!-- bite: 7583d46c-cd3a-465d-a3b6-6251639ce6df -->

Use Pythagoras twice. Across the floor, the diagonal is $\sqrt{a_x^2 + a_y^2}$. Then go up $a_z$, at right angles to the floor:

$$|\mathbf a| = \sqrt{a_x^2 + a_y^2 + a_z^2}$$

For $(2, 3, 6)$ the length is $\sqrt{4 + 9 + 36} = \sqrt{49} = 7$.

A vector along one line has one component, a vector on a page has two, and a vector in space has three. The formula is the same each time, with one more square.

## What direction cosines are
<!-- bite: b52111f2-8ee0-4cf1-a298-6d4205055f86 -->

How do you tell a friend which way a pole leans? You could say how far it is turned away from each axis.

> **If a vector $\mathbf a$ makes the angles $\alpha$, $\beta$ and $\gamma$ with the positive $x$, $y$ and $z$ axes, its direction cosines are $l = \cos\alpha = \dfrac{a_x}{|\mathbf a|}$, $m = \cos\beta = \dfrac{a_y}{|\mathbf a|}$ and $n = \cos\gamma = \dfrac{a_z}{|\mathbf a|}$.**

## Adjacent over hypotenuse, three times
<!-- bite: afc1b9d1-f5cd-4b9a-b7da-a65b7ad76991 -->

It is only "adjacent over hypotenuse", three times. The vector is the hypotenuse each time, and the component on an axis is the adjacent side. $\alpha$, $\beta$, $\gamma$ are the Greek letters alpha, beta and gamma.

![The angles alpha, beta and gamma between a vector and the x, y and z axes.](../../images/dcos-angles.svg)

## They are the unit vector
<!-- bite: 0d4ca1a9-47e4-471d-b137-c53847aebee0 -->

Put the three direction cosines together:

$$(l, m, n) = \left(\frac{a_x}{|\mathbf a|}, \frac{a_y}{|\mathbf a|}, \frac{a_z}{|\mathbf a|}\right) = \frac{\mathbf a}{|\mathbf a|}$$

That is the vector divided by its own length, so it is the **unit vector** in the direction of $\mathbf a$. A unit vector has length 1, so

$$l^2 + m^2 + n^2 = 1$$

This is the most useful fact in the lesson. If you know two of the angles, the third is almost fixed.

## Direction ratios
<!-- bite: e34b679e-2ca1-4411-8bc9-fadd3183b1e5 -->

> **Direction ratios of a line are any three numbers in the same ratio as its direction cosines.**

The numbers $(2, 3, 6)$, $(4, 6, 12)$ and $\left(\frac27, \frac37, \frac67\right)$ all point the same way, so all three are direction ratios of one line. Only the last is the set of direction cosines, because only its squares add up to 1. To go from ratios to cosines, divide by the length.

![Three arrows of lengths 1, 7 and 14 along one line, drawn beside each other.](../../images/dcos-ratios.svg)

## Direction cosines on one page
<!-- bite: 68669c2c-2aab-4306-bf94-b5b5c8117fb6 -->

| You want | Use |
| :--- | :--- |
| the length | $\lvert\mathbf a\rvert = \sqrt{a_x^2 + a_y^2 + a_z^2}$ |
| the direction cosines | $l = \dfrac{a_x}{\lvert\mathbf a\rvert}$, $m = \dfrac{a_y}{\lvert\mathbf a\rvert}$, $n = \dfrac{a_z}{\lvert\mathbf a\rvert}$ |
| the third angle | $l^2 + m^2 + n^2 = 1$ |
| the components from the size | $\mathbf a = \lvert\mathbf a\rvert\,(l, m, n)$ |
| the angle between two lines | $\cos\theta = l_1l_2 + m_1m_2 + n_1n_2$ |

An angle over 90° has a negative cosine. That happens when the component on that axis is negative.

## Worked example 1: the three angles
<!-- bite: 3ed4efa8-2400-4534-9a1b-0e7777779250 -->

Find the direction cosines of $\mathbf a = 2\mathbf i + 3\mathbf j + 6\mathbf k$, and the angles that it makes with the axes.

We know the components, $a_x = 2$, $a_y = 3$, $a_z = 6$. The angles $\alpha, \beta, \gamma = ?$

$$\begin{aligned}
|\mathbf a| &= \sqrt{a_x^2 + a_y^2 + a_z^2} &&\text{put the values in} \\
&= \sqrt{4 + 9 + 36} &&\text{add, and take the root} \\
&= 7
\end{aligned}$$

Divide each component by 7:

$$l = \mathbf{\tfrac27}, \quad m = \mathbf{\tfrac37}, \quad n = \mathbf{\tfrac67}$$

Now take $\cos^{-1}$ of each: $\alpha = \mathbf{73.4°}$, $\beta = \mathbf{64.6°}$, $\gamma = \mathbf{31.0°}$.

**Check:** $\frac{4 + 9 + 36}{49} = 1$. ✓ The biggest component, 6, goes with the smallest angle: the vector is nearest to the $z$ axis.

![The three angles 73.4, 64.6 and 31.0 degrees, each in its own right triangle with hypotenuse 7.](../../images/dcos-ex1.svg)

## Worked example 2: a cable on a mast
<!-- bite: 1a51e089-05ed-4738-bd07-5cdb73ced070 -->

A cable runs from a peg at $A(1, 2, 0)$ to a mast at $B(4, 6, 12)$, in metres. Find its length and its direction cosines.

We know $A$ and $B$. The vector $\overrightarrow{AB} = ?$

$$\begin{aligned}
\overrightarrow{AB} &= B - A &&\text{put the values in} \\
&= (4 - 1,\ 6 - 2,\ 12 - 0) &&\text{subtract} \\
&= (3, 4, 12)
\end{aligned}$$

$$\begin{aligned}
|\overrightarrow{AB}| &= \sqrt{3^2 + 4^2 + 12^2} &&\text{add, and take the root} \\
&= \mathbf{13 \text{ m}}
\end{aligned}$$

So $l = \mathbf{\frac{3}{13}}$, $m = \mathbf{\frac{4}{13}}$ and $n = \mathbf{\frac{12}{13}}$. The angle with the vertical is $\cos^{-1}\frac{12}{13} = \mathbf{22.6°}$.

![A cable from a peg on the ground to the top of a mast. It goes 3 east, 4 north and 12 up.](../../images/dcos-ex2.svg)

## Worked example 3: the missing angle
<!-- bite: 7915b00a-98ef-4775-b4d4-7d31c0546bf9 -->

A rod makes 60° with the $x$ axis and 45° with the $y$ axis. What angle does it make with the $z$ axis?

We know $\alpha = 60°$ and $\beta = 45°$. The angle $\gamma = ?$

$$\begin{aligned}
l^2 + m^2 + n^2 &= 1 &&\text{put } l = \cos 60° \text{ and } m = \cos 45° \text{ in} \\
\tfrac14 + \tfrac12 + n^2 &= 1 &&\text{take } \tfrac34 \text{ from both sides} \\
n^2 &= \tfrac14 &&\text{take the square root, both signs} \\
n &= \pm\tfrac12
\end{aligned}$$

So $\gamma = \mathbf{60°}$ or $\gamma = \mathbf{120°}$. Both are right: the rod can point up or down.

![Two rods at the same angles to x and y. One rises at 60 degrees to the z axis, and the other falls at 120 degrees.](../../images/dcos-ex3.svg)

## Worked example 4: from a size to components
<!-- bite: d059bbeb-1edc-4589-bd0f-b37cf4f001a5 -->

The cable of Worked example 2 pulls with a force of 260 N. Find the parts of the force along the three axes.

We know $|\mathbf F| = 260$ N and $(l, m, n) = \left(\frac{3}{13}, \frac{4}{13}, \frac{12}{13}\right)$. The force $\mathbf F = ?$

$$\begin{aligned}
\mathbf F &= |\mathbf F|\,(l, m, n) &&\text{put the values in} \\
&= 260\left(\tfrac{3}{13}, \tfrac{4}{13}, \tfrac{12}{13}\right) &&260 \div 13 = 20 \\
&= 20\,(3, 4, 12) &&\text{multiply} \\
&= \mathbf{(60, 80, 240) \text{ N}}
\end{aligned}$$

Most of the pull is vertical, as you would expect from a steep cable.

![Three bars: 60 N along x, 80 N along y and 240 N along z.](../../images/dcos-ex4.svg)

## Worked example 5: the angle between two lines
<!-- bite: 26b15171-ad68-4b7a-89c9-ffe99675e1d1 -->

Find the angle between a line with direction ratios $(2, 3, 6)$ and one with direction ratios $(1, 2, 2)$.

First the direction cosines. The lengths are 7 and $\sqrt{1 + 4 + 4} = 3$, so they are $\left(\frac27, \frac37, \frac67\right)$ and $\left(\frac13, \frac23, \frac23\right)$. The angle $\theta = ?$

$$\begin{aligned}
\cos\theta &= l_1l_2 + m_1m_2 + n_1n_2 &&\text{put the values in} \\
&= \tfrac27\cdot\tfrac13 + \tfrac37\cdot\tfrac23 + \tfrac67\cdot\tfrac23 &&\text{multiply} \\
&= \frac{2 + 6 + 12}{21} &&\text{add} \\
&= \frac{20}{21} &&\text{take } \cos^{-1} \\
\theta &= \mathbf{17.8°}
\end{aligned}$$

This is the dot product. For unit vectors, the two lengths are 1, so they disappear from the formula.

![Two arrows from one point, 17.8 degrees apart.](../../images/dcos-ex5.svg)

## Common pitfalls
<!-- bite: bcab3bbd-78ea-4432-b0c5-2fba2091180c -->

1. **Forgetting to divide by the length.** 2, 3 and 6 are direction ratios. $\frac27$, $\frac37$ and $\frac67$ are the cosines.
2. **Adding the angles.** The three angles do **not** add up to 180°. It is the squares of the cosines that add up to 1.
3. **Losing the second answer.** $n^2 = \frac14$ gives $n = +\frac12$ **or** $-\frac12$.
4. **Dropping a minus sign.** $(2, -3, 6)$ makes an angle of more than 90° with the $y$ axis.

## Check your understanding
<!-- bite: c855b8bc-a391-4dd9-9dfc-21a37410b7f4 -->

1. <!-- q: mcq id="52694dfb" -->
   Which set can be the direction cosines of a line?

   - [ ] $\left(\frac12, \frac12, \frac12\right)$
   - [x] $\left(\frac13, \frac23, \frac23\right)$
   - [ ] $(1, 2, 2)$
   - [ ] $\left(\frac13, \frac13, \frac13\right)$

   <details><summary>Answer</summary>

   The squares must add up to 1. $\frac19 + \frac49 + \frac49 = 1$. The first set gives $\frac34$, the third gives 9 and the last gives $\frac13$.

   </details>

2. <!-- q: mcq id="2be5a5bb" -->
   A vector has direction cosines $(0, 0, 1)$. Which way does it point?

   - [ ] Along the $x$ axis
   - [ ] Along the $y$ axis
   - [x] Along the $z$ axis
   - [ ] Equally between all three axes

   <details><summary>Answer</summary>

   $\cos\gamma = 1$ means $\gamma = 0$, so it lies along $z$. The other two angles are 90°, because $\cos 90° = 0$.

   </details>

3. <!-- q: gap id="283f650c" answers="1|one;90|90°|ninety" -->
   For any vector, $l^2 + m^2 + n^2 =$ ___. If $m = 0$, the vector makes an angle of ___ degrees with the $y$ axis.

   <details><summary>Answer</summary>

   The direction cosines form a unit vector, so the squares add up to 1. $\cos^{-1}0 = 90°$.

   </details>

4. <!-- q: open id="6316d35e" -->
   Can a line make 30° with the $x$ axis and 45° with the $y$ axis? Explain.

   <details><summary>Answer</summary>

   No. $\cos^2 30° + \cos^2 45° = 0.75 + 0.5 = 1.25$. That is already more than 1, so $n^2$ would be negative, which is impossible.

   </details>

## Check your understanding: worked problems
<!-- bite: 02952858-1625-4ded-8d64-a6a281293307 -->

1. <!-- q: exact id="7ce6e09b" answer="3" -->
   Find the length of $\mathbf a = 2\mathbf i - \mathbf j + 2\mathbf k$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   |\mathbf a| &= \sqrt{a_x^2 + a_y^2 + a_z^2} &&\text{put the values in} \\
   &= \sqrt{4 + 1 + 4} &&\text{add, and take the root} \\
   &= \mathbf{3}
   \end{aligned}$$

   </details>

2. <!-- q: open id="8ad3eddd" -->
   Find the direction cosines of $4\mathbf i - 4\mathbf j + 7\mathbf k$, and its angle with the $y$ axis.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   |\mathbf a| &= \sqrt{16 + 16 + 49} &&\text{add, and take the root} \\
   &= 9
   \end{aligned}$$

   So the direction cosines are $\left(\frac49, -\frac49, \frac79\right)$. The angle with the $y$ axis is $\cos^{-1}\left(-\frac49\right) = \mathbf{116.4°}$, more than 90° because the $y$ component is negative.

   </details>

3. <!-- q: exact id="05540bca" answer="45" accept="45°" -->
   A line makes 60° with the $x$ axis and 60° with the $y$ axis. Find its acute angle with the $z$ axis, in degrees.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   l^2 + m^2 + n^2 &= 1 &&\text{put } l = m = \cos 60° \text{ in} \\
   \tfrac14 + \tfrac14 + n^2 &= 1 &&\text{take } \tfrac12 \text{ from both sides} \\
   n^2 &= \tfrac12 &&\text{take the positive root} \\
   n &= 0.7071 &&\text{take } \cos^{-1} \\
   \gamma &= \mathbf{45°}
   \end{aligned}$$

   </details>

4. <!-- q: open id="5189e72e" -->
   A force of 90 N acts along the direction of $(1, -2, 2)$. Find its components.

   <details><summary>Answer</summary>

   The length of $(1, -2, 2)$ is 3.

   $$\begin{aligned}
   \mathbf F &= |\mathbf F|\,(l, m, n) &&\text{put the values in} \\
   &= 90\left(\tfrac13, -\tfrac23, \tfrac23\right) &&\text{multiply} \\
   &= \mathbf{(30, -60, 60) \text{ N}}
   \end{aligned}$$

   </details>

5. <!-- q: open id="0a5375b9" -->
   Show that lines with direction ratios $(1, 2, 2)$ and $(2, 1, -2)$ are at right angles.

   <details><summary>Answer</summary>

   Both have length 3.

   $$\begin{aligned}
   \cos\theta &= l_1l_2 + m_1m_2 + n_1n_2 &&\text{put the values in} \\
   &= \frac{2 + 2 - 4}{9} &&\text{add} \\
   &= 0
   \end{aligned}$$

   $\cos\theta = 0$, so $\theta = \mathbf{90°}$.

   </details>

## Flashcards
<!-- bite: b243a195-9c5d-4f09-83d0-c7a81cac426d -->

1. <!-- card: id="5db609d3" --> What are the direction cosines of a vector?

   <details><summary>Answer</summary>

   The cosines of the angles that it makes with the $x$, $y$ and $z$ axes: each component divided by the length.

   </details>

2. <!-- card: id="996d3c89" --> What do the squares of the direction cosines add up to?

   <details><summary>Answer</summary>

   1, because the direction cosines form a unit vector.

   </details>

3. <!-- card: id="1da65d60" --> What are direction ratios?

   <details><summary>Answer</summary>

   Any three numbers in the same ratio as the direction cosines.

   </details>

4. <!-- card: id="88184063" --> How do you find the angle between two lines from their direction cosines?

   <details><summary>Answer</summary>

   $\cos\theta = l_1l_2 + m_1m_2 + n_1n_2$.

   </details>

## Before moving on
<!-- bite: 181258ec-3f5e-4fc3-9862-c73d224669ee -->

You are done when you can, with the lesson closed:

- [ ] Find the three angles for $(2, 3, 6)$.
- [ ] Say why $l^2 + m^2 + n^2 = 1$.
- [ ] Turn "260 N along this cable" into three components.

A set of vectors can point in many directions. When does a new vector really add a new direction, and when is it only a mix of the ones that you have? For that we first need a quick way to solve several equations together. **Next:** [[mathematics/04-linear-algebra/03-systems-of-linear-equations/01-gaussian-elimination|Systems of Linear Equations]].

## Related
<!-- bite: 2784da18-18bb-4b27-8dfb-fe3764dc1315 -->

- [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1]]: length and the unit vector
- [[mathematics/04-linear-algebra/02-vectors/03-vectors-3|Vectors 3]]: the dot product behind the angle between two lines
- [[mathematics/04-linear-algebra/04-vector-spaces/01-vector-spaces|Vector Spaces]]: when vectors are independent

## About this lesson
<!-- bite: 7d7ddab2-1634-4922-b794-42ec7764386c -->

**Level:** Foundation. **Covers:** components in three dimensions with $\mathbf i$, $\mathbf j$, $\mathbf k$, the length of a vector in space, direction cosines, direction ratios, finding a missing angle, and the angle between two lines. Every answer is checked, and every picture drawn, by `scripts/diagrams/applied_103.py`.
