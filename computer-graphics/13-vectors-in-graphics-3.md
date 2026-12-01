---
id: 2b3eee8b-2e65-4ceb-ad47-8f5e204b927f
---

# Vectors in Graphics 3: Lighting, Normals and the Camera

Graphics uses the dot product to light surfaces and the cross product to find which way triangles and cameras face.

## Before you start
<!-- bite: 535d1127-8b10-4e19-b7ac-5c07ef9508d5 -->

This lesson uses the dot and cross products without teaching them again. You need [[mathematics/04-linear-algebra/02-vectors/03-vectors-3|Vectors 3]] from the maths subject: $a \cdot b$ and its sign, $a \cdot b = |a|\,|b|\cos\theta$, the cross product and a triangle's normal. Unit vectors are in [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1]].

**After this lesson you will be able to:**
1. Use $\max(0, N \cdot L)$ for diffuse lighting, and say why $N$ and $L$ must be unit vectors.
2. Use $R = 2(N \cdot L)N - L$ for the reflection direction.
3. Use a dot product to skip triangles facing away from the camera.
4. Say why the order of a triangle's corners decides its front, and build a camera's axes with cross products.

## What this lesson is
<!-- bite: 17fe7097-0990-4478-a580-9930224a80ca -->

Maths Vectors 3 gave you two products. The dot product says how much two vectors point the same way; the cross product finds a direction at right angles to two others. Graphics runs on both: the dot product decides how bright every surface is, and the cross product decides which way every triangle and the camera face.

## Why it matters: lighting
<!-- bite: 892e01a0-d8c7-4c75-bd6a-4a1daafc9e10 -->

Every surface has a **normal** $N$, the direction it faces. $L$ points from the surface toward the light. Both are unit vectors (length 1), so $N \cdot L$ is just $\cos$ of the angle between them, and it tells you how directly the light hits:

- Facing the light: $N \cdot L = 1$, full brightness.
- At a slant: between 0 and 1, dimmer.
- Sideways: 0, no light.
- Facing away: negative. Light can't be negative, so we clamp it to 0.

This is **Lambert's law** of diffuse lighting:

$$\text{brightness} = \max(0,\ N \cdot L)$$

## Seeing Lambert lighting
<!-- bite: 681a1400-2e89-43d4-a879-e7f9d57b43cc -->

The same surface, lit from four directions. The strip's colour is the material colour times $\max(0, N \cdot L)$:

![Diffuse lighting with N pointing straight up. Light overhead: N dot L = 1, brightness 1. Light 60 degrees up: 0.866. Light 30 degrees up: 0.5. Light below the surface: N dot L is negative, about minus 0.342, so the brightness is 0.](images/vec-lambert.svg)

This is why the side of a ball away from the lamp goes dark, and why the sun at noon heats the ground more than the sun at sunset.

## Why normalising matters
<!-- bite: d653f7a0-3a85-4724-aa5b-86bb2d755bc2 -->

The lighting formula only works when $N$ and $L$ have length 1. Suppose someone forgets, and $N = (0, 2)$ instead of $(0, 1)$. With the light overhead, $N \cdot L = 2$: **twice as bright as possible**, which shows up on screen as a blown-out white patch.

That's why normalising is essential for lighting. A normal that has been scaled by a transformation must be normalised again before it's used ([[computer-graphics/27-the-transform-pipeline|note 27]] has the full story).

## Reflection: where the shine goes
<!-- bite: e70f80ef-0cef-44b7-bfda-2e6489d79569 -->

Shiny surfaces reflect the light like a mirror. The reflected direction $R$ is $L$ flipped over the normal, and the dot product builds it:

$$R = 2(N \cdot L)N - L$$

Worked: $N = (0, 1)$ and $L = (-0.6, 0.8)$. Then $N \cdot L = 0.8$, so $2(N \cdot L)N = (0, 1.6)$, and

$$R = (0, 1.6) - (-0.6, 0.8) = (0.6,\ 0.8)$$

The same angle to $N$ as $L$, on the other side.

## Seeing the reflection
<!-- bite: 103a3fb4-617e-4b4e-8191-6c063850212a -->

$(N \cdot L)N$ is $L$'s shadow on the normal. Doubling it and taking $L$ away swings $L$ over to the other side:

![Reflecting L = (minus 0.6, 0.8) about N = (0, 1). N dot L = 0.8, so 2(N dot L)N = (0, 1.6), and R = 2(N dot L)N minus L = (0.6, 0.8), the mirror image of L.](images/vec-reflection.svg)

**Phong specular lighting** compares $R$ with the direction to the viewer, again with a dot product: the closer they line up, the brighter the shiny highlight. [[computer-graphics/29-shading-and-lighting|Shading and lighting]] builds on this.

## Back-face culling
<!-- bite: 180ed1b6-a539-4c23-9c71-8381bba4f9cf -->

A triangle whose normal points away from the camera can't be seen: it's on the back of the model. The sign of a dot product spots it. With $V$ pointing from the triangle toward the camera:

$$N \cdot V < 0 \ \Rightarrow\ \text{facing away, skip it}$$

Worked: a triangle with normal $(0, 0, 1)$, and the camera in the direction $V = (0, 0, -1)$. $N \cdot V = -1$, negative, so the triangle is skipped. On a closed model about half the triangles face away, so one multiply-and-add each throws away half the work → [[computer-graphics/24-visible-surface-detection|note 24]].

## Which side is the front
<!-- bite: 57866c21-e4b1-4d8f-97d5-cbc176ae8b0d -->

The normal of a triangle is the cross product of two of its edges, $e_1 \times e_2$ ([[mathematics/04-linear-algebra/02-vectors/03-vectors-3|maths Vectors 3]]). Swap the order and it points the other way: $e_2 \times e_1 = -(e_1 \times e_2)$.

![Triangle A (1, 0, 0), B (0, 2, 0), C (0, 0, 2) drawn in 3D, with edge e1 = (minus 1, 2, 0) in blue, edge e2 = (minus 1, 0, 2) in orange, and their cross product (4, 2, 2) in red, sticking out of the triangle at right angles to both edges.](images/vec-cross-normal.svg)

That's why 3D models list every triangle's corners in a fixed order, usually **anticlockwise when seen from the front**. The order decides which way the normal points, so it decides which side counts as the front. Get one triangle's order wrong and back-face culling throws away a triangle you should see, leaving a hole in the model.

## The cross product builds a camera
<!-- bite: 7d443759-8d3b-461a-95a3-0ab5dd9ef203 -->

A camera needs three directions at right angles: forward, right and up. You know which way it looks (forward $f$) and roughly which way is up. One cross product gives the third: right $= f \times \text{up}$.

For a camera looking down $f = (0, 0, -1)$ with up $= (0, 1, 0)$:

$$f \times \text{up} = (0 \cdot 0 - (-1) \cdot 1,\ \ (-1) \cdot 0 - 0 \cdot 0,\ \ 0 \cdot 1 - 0 \cdot 0) = (1, 0, 0)$$

which is straight right, as it should be. A second cross product, right $\times f$, makes the true up exactly perpendicular. The [[computer-graphics/27-the-transform-pipeline|view matrix]] is built from these three.

## Where vectors show up: the whole picture
<!-- bite: ac552e84-5ff4-4ea7-9781-eb0255dcfbb8 -->

Across the three parts, here is every place you've seen vectors working in graphics:

1. **Positions and movements**: $B - A$ to find the journey, $A + \vec{v}$ to apply it.
2. **Transformations**: points as $(x, y, z, 1)$ and directions as $(x, y, z, 0)$, multiplied by $4 \times 4$ matrices → [[computer-graphics/17-2d-and-3d-transformations-2|note 17]].
3. **Lines, animation and colour**: $P(t) = A + t(B - A)$, and lerp.
4. **Ray tracing**: $P(t) = O + tD$, solved for the smallest positive $t$.
5. **Inside triangles**: barycentric weights blend colours, texture positions and normals.
6. **Lighting**: $\max(0, N \cdot L)$ for diffuse light and $R = 2(N \cdot L)N - L$ for shine.
7. **Facing**: cross products for normals and camera axes, dot products for culling.

## Common pitfalls
<!-- bite: fc6d70af-32e2-4d19-99e4-e4f47c7be356 -->

1. **Lighting with unnormalised vectors.** $N \cdot L$ is only $\cos\theta$ when both have length 1.
2. **Forgetting the $\max(0, \dots)$.** Without it, surfaces facing away from the light get negative light and come out darker than black.
3. **$L$ pointing the wrong way.** $L$ points from the surface **to** the light. Pointing it from the light to the surface flips every sign, and the lit side goes dark.
4. **Mixed corner orders in one model.** Some normals point in, culling removes visible triangles, and the model shows holes.

## Check your understanding
<!-- bite: 49bde028-2a19-4829-91e4-2068fb0440f0 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ed58d20a" -->
   A surface's normal points straight up and the light is directly below the surface. What does Lambert's law give?

   - [ ] 1
   - [ ] −1
   - [x] 0

   <details><summary>Answer</summary>

   0. N · L = −1, and max(0, −1) = 0: no light reaches a surface facing away.

   </details>

2. <!-- q: open id="ebbfbbfc" -->
   Why must N and L be unit vectors before working out N · L for lighting?

   <details><summary>Answer</summary>

   Because N · L = |N| |L| cos θ. Only when both lengths are 1 is it equal to cos θ, which runs from −1 to 1. A normal of length 2 would make the surface up to twice as bright as possible.

   </details>

3. <!-- q: mcq id="3e0aa231" -->
   A modeller lists one triangle's corners clockwise when every other triangle is anticlockwise. What goes wrong?

   - [ ] Nothing: the order doesn't matter
   - [x] Its normal points inward, so culling may remove it and leave a hole
   - [ ] The triangle is drawn twice

   <details><summary>Answer</summary>

   Its normal points the wrong way. The cross product of its edges flips sign, so the renderer thinks its front faces into the model, and back-face culling throws it away when it should be seen.

   </details>

## Check your understanding: worked problems
<!-- bite: 88740da2-19a3-40db-8b51-39a7d3dab6d1 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="bb9ef241" answer="0.6" accept="3/5" -->
   A surface has normal N = (0, 1) and the light direction is L = (0.8, 0.6). What diffuse brightness does max(0, N · L) give?

   <details><summary>Answer</summary>

   0.6. N · L = 0 × 0.8 + 1 × 0.6 = 0.6, which is positive, so the brightness is 0.6.

   </details>

2. <!-- q: gap id="a4f2dc56" answers="0.8;0.6" -->
   Fill in the gaps. N = (0, 1) and L = (−0.8, 0.6). The reflection R = 2(N · L)N − L is (___, ___).

   <details><summary>Answer</summary>

   (0.8, 0.6). N · L = 0.6, so 2(N · L)N = (0, 1.2), and (0, 1.2) − (−0.8, 0.6) = (0.8, 0.6).

   </details>

3. <!-- q: mcq id="6b210fc7" -->
   A triangle has normal N = (0, 1, 0). The direction from it to the camera is V = (0.6, −0.8, 0). Is it drawn?

   - [ ] Yes: N · V is positive
   - [x] No: N · V = −0.8, so it faces away

   <details><summary>Answer</summary>

   No. N · V = 0 × 0.6 + 1 × (−0.8) + 0 = −0.8. Negative means the triangle faces away from the camera, so it's culled.

   </details>

4. <!-- q: gap id="446df977" answers="1;0;0" -->
   Fill in the gaps. A camera looks along f = (0, 0, −1) with up = (0, 1, 0). Its right direction, f × up, is (___, ___, ___).

   <details><summary>Answer</summary>

   (1, 0, 0). x: 0·0 − (−1)·1 = 1. y: (−1)·0 − 0·0 = 0. z: 0·1 − 0·0 = 0. Straight right.

   </details>

5. <!-- q: sketch id="aed8708f" -->
   Draw a flat surface with its normal N = (0, 1). Draw a light direction L at 45° up and to the left of N. Then draw where the reflection R goes, and write the diffuse brightness max(0, N · L).

   <details><summary>Answer</summary>

   ![Reflecting a light direction about a normal pointing straight up: L comes in up and to the left, R leaves up and to the right at the same angle.](images/vec-reflection.svg)

   What to check:
   - L = (−0.707, 0.707), so N · L ≈ 0.707: the brightness is about 0.71.
   - R = 2(0.707)(0, 1) − L = (0.707, 0.707): up and to the right, the mirror image of L.
   - L and R make the same angle, 45°, with N.

   </details>

## Practice: independent tasks
<!-- bite: 93cc5168-c593-423c-9d40-c4897c5a6c24 -->

1. **Shade a ball in text.** For each point $(x, y)$ on a $21 \times 21$ grid inside the unit circle, the normal of a sphere is $(x, y, \sqrt{1 - x^2 - y^2})$. Print a character for $\max(0, N \cdot L)$ with $L = (0.577, 0.577, 0.577)$, using `" .:-=+*#%@"` from dark to bright. **Done when** the top-right of the ball is brightest and the bottom-left is dark.
2. **Cull a cube.** Write the 12 triangles of a unit cube with anticlockwise corners, find each normal with a cross product, and count how many face a camera at $(3, 2, 5)$. **Done when** exactly 6 triangles (3 faces) are kept.

## Before moving on
<!-- bite: 949321fa-1f07-4783-837b-6118917b7f3a -->

You can light a surface with $\max(0, N \cdot L)$, reflect with $R = 2(N \cdot L)N - L$, cull triangles that face away, say why corner order sets the front, and build a camera's axes with cross products. **Next:** [[computer-graphics/14-2d-and-3d-transformations-1|2D and 3D Transformations 1]]. You've been moving one point at a time by adding vectors. A real shape has thousands of points, and it needs to move, turn and resize all at once. Matrices do that, using the $w$ from part 1.

## Related
<!-- bite: ee2f46b0-5041-453b-a6d1-046b7ea27848 -->

- [[mathematics/04-linear-algebra/02-vectors/03-vectors-3|Vectors 3 (maths)]]: the dot and cross products
- [[computer-graphics/29-shading-and-lighting|Shading and Lighting]]: Lambert, Phong and Blinn–Phong in full
- [[computer-graphics/24-visible-surface-detection|Visible Surface Detection]]: back-face culling
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: 2cffbfee-25be-4dbd-845b-9b4a9dcbdb02 -->

**Level:** Beginner → Intermediate. **Covers:** Lambert's $\max(0, N \cdot L)$ and why normalising matters; the reflection vector $R = 2(N \cdot L)N - L$; back-face culling; winding order and the front of a triangle; camera axes from cross products; a summary of where vectors show up in graphics.

Part 3 of 3 on vectors in graphics, in Part 1 of the course. Until 2026-12-01 this was "Vectors 3" and also taught the dot and cross products; those now live in [[mathematics/04-linear-algebra/02-vectors/03-vectors-3|maths Vectors 3]], and this lesson keeps what graphics builds from them.
