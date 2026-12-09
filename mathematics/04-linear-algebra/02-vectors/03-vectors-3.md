---
id: c25322c4-5d3e-445d-aa19-13e93dd11c80
---

# Vectors 3: The Dot and Cross Products

The dot product turns two vectors into one number that says how much they point the same way, and the cross product turns them into a third vector at right angles to both.

## Before you start
<!-- bite: e5c76de5-168a-4922-bb25-0be309940b70 -->

You can find the length and unit vector of a vector ([[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1]]) and use $P(t) = A + t(B - A)$ ([[mathematics/04-linear-algebra/02-vectors/02-vectors-2|Vectors 2]]). You know what cos of an angle is.

**After this lesson you will be able to:**
1. Work out a dot product, and read its sign: same way, right angle, or opposite.
2. Find the angle between two vectors.
3. Find how far one vector reaches along another (its projection).
4. Work out a cross product, and use it to find a vector at right angles to a triangle.

## What the dot and cross products are
<!-- bite: ab23eb92-6591-44fd-817d-94d4521ddbbf -->

So far we have added vectors and scaled them by a number. We also need to **multiply two vectors together**, and there are two ways, for two different questions.

1. **The dot product** answers "how much do these two vectors point the same way?" Its answer is one number.
2. **The cross product** answers "which direction is at right angles to both of these?" Its answer is a vector.

## Think of it like this
<!-- bite: cc3090da-f10a-4ffd-8c6c-97354a35c22d -->

Hold a torch over a stick. The stick's shadow on the floor is long when the stick lies flat and disappears when the stick stands straight up. **The dot product measures that shadow**: how much of one vector lies along another. Now hold two pencils flat on a table at an angle. A third pencil standing straight up out of the table is at right angles to both. **The cross product finds that third pencil.**

**Where the analogy stops working.** A shadow is never negative, but a dot product can be: when the two vectors point away from each other, the answer goes below zero, and that sign is useful.

## Terms used in this lesson
<!-- bite: 3c665d4b-53a0-4166-ba6e-3ae38bdfcd3e -->

1. **Dot product**: This is also known as the **scalar product**. This is the number $a \cdot b$ you get by multiplying matching parts of two vectors and adding.
2. **Cross product**: This is also known as the **vector product**. This is the vector $a \times b$ that is at right angles to both $a$ and $b$. It only exists in 3D.
3. **Perpendicular**: This is also known as **orthogonal**. This means at a right angle, 90°.
4. **Normal**: This is a vector sticking straight out of a flat surface, at right angles to it.
5. **Projection**: This is the shadow of one vector on another: how much of $a$ lies along $b$.

## The dot product: multiply and add
<!-- bite: 970ae189-9164-4835-910f-9cfef36195a0 -->

The dot product of two vectors is what you get when you multiply their matching parts and add the results:

$$a \cdot b = a_xb_x + a_yb_y \qquad (\text{in 3D, add } a_zb_z)$$

Our example: $a = (3, 4)$, $b = (2, 1)$:

$$a \cdot b = (3 \times 2) + (4 \times 1) = 6 + 4 = 10$$

The answer is one number, not a vector. The picture of what that number means comes in the next two sections.

## What the sign tells you
<!-- bite: bb6011d1-165d-491e-bda6-9d55cd540a98 -->

That one number measures how aligned the two vectors are:

1. **Positive**: they point roughly the same way.
2. **Zero**: they're perpendicular, a right angle.
3. **Negative**: they point roughly opposite ways.

![Three pairs of vectors. (3, 1) and (1, 2) have dot product 5, positive, pointing roughly the same way. (2, 1) and (minus 1, 2) have dot product 0, a right angle. (3, 1) and (minus 2, 1) have dot product minus 5, roughly opposite.](../../images/vec-dot-signs.svg)

Remember this one: **dot product zero means right angle.** It's the fastest perpendicular test there is: $(1, 0) \cdot (0, 5) = 0 + 0 = 0$, so those two are perpendicular.

## The meaning: the angle version
<!-- bite: beec4f28-9910-494e-82ce-4a777babd740 -->

The same number has a second formula, with the angle $\theta$ between the vectors:

$$a \cdot b = |a|\,|b|\cos\theta$$

Think of it as "how much of $a$ lies along $b$, times the length of $b$". It's like the shadow of one vector cast onto the other.

- $\theta = 0^\circ$ (same direction): $\cos = 1$, the biggest possible value.
- $\theta = 90^\circ$: $\cos = 0$, so the dot product is 0.
- $\theta = 180^\circ$ (opposite): $\cos = -1$, the most negative value.

That's where the signs in the last section come from: cos is positive below 90°, zero at 90° and negative past it.

## Finding the angle
<!-- bite: 3c0b6a50-0738-4d8c-a873-1ea6ba9db7df -->

Rearrange the angle version to get the angle from the dot product:

$$\cos\theta = \frac{a \cdot b}{|a|\,|b|}$$

For our example, $|a| = 5$ and $|b| = \sqrt{5} \approx 2.236$, so

$$\cos\theta = \frac{10}{5 \times 2.236} \approx 0.894, \qquad \theta \approx 26.6^\circ$$

![a = (3, 4) and b = (2, 1) with the angle of about 26.6 degrees between them. The green bar is the shadow of a on the line of b, of length 10 over root 5, about 4.47, ending at the point (4, 2).](../../images/vec-dot-angle.svg)

When both vectors are unit vectors, $|a| = |b| = 1$ and the dot product **is** $\cos\theta$, with nothing to divide. That's why so many formulas normalise first.

## Projection: the shadow's length
<!-- bite: 80e7dd70-bee5-4d55-bc1f-3f7ef634ce3c -->

The green bar in that picture is $a$'s shadow on $b$. Its length is how far along $b$ the vector $a$ reaches:

$$\text{shadow length} = \frac{a \cdot b}{|b|} = \frac{10}{\sqrt5} \approx 4.47$$

Shadow length times $|b|$ gives back the 10. Projections answer questions like "how far along this road is that house?" and "what's the closest point on a line to me?". [[mathematics/04-linear-algebra/02-vectors/04-vectors-4|Vectors 4]] turns the shadow into a vector and splits $a$ into a part along $b$ and a part at right angles to it.

So the dot product handles "how aligned are these two?". The next question is "which way is at right angles to both?", and that needs the other product.

## The cross product: a vector at right angles
<!-- bite: eeb3095b-32d3-48d2-bb75-33e2dd9524d7 -->

The cross product of two 3D vectors is a third vector that is perpendicular to both of them:

$$a \times b = (a_yb_z - a_zb_y,\ \ a_zb_x - a_xb_z,\ \ a_xb_y - a_yb_x)$$

To remember it: for the $x$ part, cover the $x$ column and cross-multiply what's left, $y$ with $z$. Then do the same for $y$ and $z$, going round in the order $x \to y \to z \to x$.

Its length is $|a|\,|b|\sin\theta$, so two vectors pointing the same way have a cross product of zero.

## Seeing the cover-and-cross trick
<!-- bite: cad8c2e4-d8d3-4e53-927d-61b3c189399b -->

![The cross product of a = (1, 2, 3) and b = (4, 5, 6), one part at a time. Cover x: 2 × 6 − 3 × 5 = −3. Cover y, going round from z to x: 3 × 4 − 1 × 6 = 6. Cover z: 1 × 5 − 2 × 4 = −3. So a × b = (−3, 6, −3), which has dot product 0 with a and with b](../../images/sweep-vec-cross-cover.svg)

With $a = (1, 2, 3)$ and $b = (4, 5, 6)$. For each part, grey out that column and cross-multiply the two columns left, in the order $x \to y \to z \to x$. For the $y$ part that order is $z$ then $x$, so it is $3 \times 4 - 1 \times 6 = 6$. The answer, $(-3, 6, -3)$, has dot product $0$ with both $a$ and $b$, so it is at right angles to both.

## Worked: at right angles to a triangle
<!-- bite: 8506d9d6-a41c-460c-a356-6ee5575a158d -->

Take the triangle $A = (1, 0, 0)$, $B = (0, 2, 0)$, $C = (0, 0, 2)$. Its two edges from A are:

$$e_1 = B - A = (-1, 2, 0), \qquad e_2 = C - A = (-1, 0, 2)$$

Cross them:

$$e_1 \times e_2 = (2 \cdot 2 - 0 \cdot 0,\ \ 0 \cdot (-1) - (-1) \cdot 2,\ \ (-1) \cdot 0 - 2 \cdot (-1)) = (4, 2, 2)$$

Check it with the dot product: $(4, 2, 2) \cdot e_1 = -4 + 4 + 0 = 0$ and $(4, 2, 2) \cdot e_2 = -4 + 0 + 4 = 0$. Both zero, so it's at right angles to both edges. ✓ Normalised, with length $\sqrt{24} \approx 4.899$, it is about $(0.816, 0.408, 0.408)$. That's the triangle's **normal**.

## Seeing the triangle's normal
<!-- bite: 5a4cbfe9-c7d7-43ba-b63a-9e6cb8700d68 -->

![Triangle A (1, 0, 0), B (0, 2, 0), C (0, 0, 2) drawn in 3D, with edge e1 = (minus 1, 2, 0) in blue, edge e2 = (minus 1, 0, 2) in orange, and their cross product (4, 2, 2) in red, sticking out of the triangle at right angles to both edges.](../../images/vec-cross-normal.svg)

**Order matters here too.** $e_2 \times e_1 = (-4, -2, -2)$: the same line, pointing the other way. In general $b \times a = -(a \times b)$.

**A bonus.** The cross product's length, $\sqrt{24} \approx 4.899$, is twice the triangle's area, so the area is about 2.449. One calculation gives both the direction and the size.

## Common pitfalls
<!-- bite: 002a175a-fd6a-4a8c-90c0-c806389aca91 -->

1. **Dot product as a vector.** $a \cdot b$ is one number. $a \times b$ is the vector.
2. **Reading $a \cdot b$ as $\cos\theta$ when the vectors aren't unit vectors.** Divide by both lengths first.
3. **Swapping the cross product order.** $b \times a = -(a \times b)$, which flips the direction.
4. **Minus signs in the cross product's middle part.** It's $a_zb_x - a_xb_z$, not $a_xb_z - a_zb_x$.
5. **Crossing 2D vectors.** The cross product needs three parts each. Give 2D vectors a $z$ of 0 first.

## Check your understanding
<!-- bite: e03b60bb-3e50-4276-8b09-3afd637b937f -->

Try each one before you open the answer.

1. <!-- q: exact id="282594e1" answer="0" -->
   What is (1, 0) · (0, 5)?

   <details><summary>Answer</summary>

   0. (1 × 0) + (0 × 5) = 0, so the two vectors are perpendicular.

   </details>

2. <!-- q: mcq id="be95a6cb" -->
   Two vectors have a dot product of −7. What does that tell you?

   - [ ] They are perpendicular
   - [ ] They point roughly the same way
   - [x] They point roughly opposite ways

   <details><summary>Answer</summary>

   Roughly opposite. A negative dot product means the angle between them is more than 90°.

   </details>

3. <!-- q: mcq id="4ac1bf64" -->
   What does the cross product of two edges of a triangle give?

   - [ ] The triangle's area as one number
   - [x] A vector at right angles to the triangle: its normal direction
   - [ ] The angle between the edges

   <details><summary>Answer</summary>

   A vector perpendicular to both edges, which is the triangle's normal direction. (Its length is twice the triangle's area, which is a handy extra.)

   </details>

4. <!-- q: mcq id="30c74754" -->
   You swap the order: e₂ × e₁ instead of e₁ × e₂. What happens to the result?

   - [ ] Nothing
   - [x] It points the opposite way
   - [ ] It becomes zero

   <details><summary>Answer</summary>

   It points the opposite way: b × a = −(a × b).

   </details>

5. <!-- q: mcq id="e23a1617" -->
   Two unit vectors have a dot product of 1. What is the angle between them?

   - [x] 0°
   - [ ] 90°
   - [ ] 180°

   <details><summary>Answer</summary>

   0°. For unit vectors the dot product is cos θ, and cos θ = 1 only at 0°: they point exactly the same way.

   </details>

## Check your understanding: worked problems
<!-- bite: 478c7728-3615-4acf-9239-7134aee4964b -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="c8af404b" answer="90" accept="90°" -->
   What is the angle in degrees between (4, 2) and (−1, 2)?

   <details><summary>Answer</summary>

   90°. The dot product is −4 + 4 = 0, and cos θ = 0 means θ = 90°.

   </details>

2. <!-- q: exact id="3fe46815" answer="45" accept="45°" -->
   What is the angle in degrees between a = (1, 0) and b = (3, 3)?

   <details><summary>Answer</summary>

   45°. a · b = 3, |a| = 1, |b| = √18 ≈ 4.243. cos θ = 3 / 4.243 ≈ 0.707, so θ = 45°.

   </details>

3. <!-- q: exact id="bf76e880" answer="2" -->
   How far along b = (0, 4) does a = (5, 2) reach? (Its shadow length, a · b / |b|.)

   <details><summary>Answer</summary>

   2. a · b = 0 + 8 = 8 and |b| = 4, so 8 / 4 = 2. b points straight up, so the shadow is just a's up part.

   </details>

4. <!-- q: gap id="cea65725" answers="0;0;6" -->
   Fill in the gaps. The triangle A = (0, 0, 0), B = (2, 0, 0), C = (0, 3, 0) has edges e₁ = B − A and e₂ = C − A. e₁ × e₂ = (___, ___, ___).

   <details><summary>Answer</summary>

   (0, 0, 6). e₁ = (2, 0, 0), e₂ = (0, 3, 0). x: 0·0 − 0·3 = 0. y: 0·0 − 2·0 = 0. z: 2·3 − 0·0 = 6. The triangle lies flat in the xy-plane, so its normal points straight along z.

   </details>

5. <!-- q: exact id="3a7f2224" answer="3" -->
   Using your answer to the last question, what is the area of that triangle?

   <details><summary>Answer</summary>

   3. The cross product (0, 0, 6) has length 6, which is twice the area, so the area is 3. Check: it's a right-angled triangle with legs 2 and 3, and ½ × 2 × 3 = 3.

   </details>

## Practice: independent tasks
<!-- bite: 9a3c8ce9-0da2-48c9-beb1-6ffe4bb871c7 -->

1. **Write `dot(a, b)` and `cross(a, b)` in Python** for tuples. Check `cross((-1, 2, 0), (-1, 0, 2))` gives `(4, 2, 2)` and that its dot product with both inputs is 0. **Done when** both checks print 0.
2. **Write `angle(a, b)`** that returns the angle in degrees between two vectors of any length, using `dot` and `math.acos`. **Done when** `angle((1, 0), (3, 3))` gives `45.0` and `angle((4, 2), (-1, 2))` gives `90.0`.

## Before moving on
<!-- bite: 6ec3f804-fcaf-42fe-a55a-54ae38e620c8 -->

You can work out a dot product, read its sign, find an angle and a shadow length, and find a vector at right angles to a triangle with a cross product. **Next:** [[mathematics/04-linear-algebra/02-vectors/04-vectors-4|Vectors 4: Vectors with Any Number of Parts]]. Every example so far had 2 or 3 parts, so you could draw it. The same rules work with 50,000 parts, where no picture is possible.

## Related
<!-- bite: ccd8950f-82ea-4a0a-adc7-fcd357b2f8f2 -->

- [[mathematics/04-linear-algebra/02-vectors/02-vectors-2|Vectors 2]]: the line between two points
- [[mathematics/03-geometry-trigonometry/07-analytic-geometry-3d/01-lines-and-planes|Lines and planes in space]]: planes from a normal and a point
- [[computer-graphics/13-vectors-in-graphics-3|Vectors in Graphics 3]]: lighting, reflection and the camera, built from these two products
- [[mathematics/04-linear-algebra/index|Linear algebra map]]

## About this lesson
<!-- bite: b0d1310f-5a98-4f5d-902b-d57370b93f8b -->

**Level:** Beginner → Intermediate. **Covers:** the dot product (component and angle forms, its sign, the angle between vectors, the shadow length); the cross product, a triangle's normal, why order matters, and the area bonus.

Part 3 of 4 on vectors. Built from the author's study conversation on vectors; the dot product example $(3, 4) \cdot (2, 1)$ and the quick check $(1, 0) \cdot (0, 5)$ are the ones from that conversation. It was part of computer graphics until 2026-12-01, when vectors moved to maths and graphics kept lighting, reflection and the camera.
