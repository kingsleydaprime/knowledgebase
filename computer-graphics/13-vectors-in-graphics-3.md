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

## Worked: light at a slant
<!-- bite: 008f184d-13d7-4d84-8596-d728f03de242 -->

Surface normal $N = (0, 1)$; light $L = (0.6, 0.8)$, up and to the right; material $(200, 100, 0)$. Brightness and lit colour?

**Formula.** $\text{brightness} = \max(0, N \cdot L)$, then material × brightness. ($|L| = \sqrt{0.6^2 + 0.8^2} = 1$, so both are unit.)

**Knowns:** $N = (0, 1)$, $L = (0.6, 0.8)$, material $(200, 100, 0)$.

**Unknowns:** brightness $= ?$, lit colour $= ?$

**Put in the values**, one part of the dot product at a time:

| Part | Working | Result |
|---|---|---|
| $x$ part | $0 \times 0.6$ | $0$ |
| $y$ part | $1 \times 0.8$ | $0.8$ |
| Brightness | $\max(0, 0 + 0.8)$ | **0.8** |
| Lit colour | $(200, 100, 0) \times 0.8$ | **$(160, 80, 0)$** |

80 percent of full brightness — every channel scales by 0.8.

## Seeing the slanted light
<!-- bite: 473a67d1-34fc-4550-9c45-349930f47beb -->

![Lambert lighting at a slant: the normal N = (0, 1) straight up, the light direction L = (0.6, 0.8) up and to the right. N dot L is 0.8, so the brightness is 0.8 and the material colour (200, 100, 0) becomes (160, 80, 0).](images/vec-lambert-slant.svg)

## Worked: light behind the surface
<!-- bite: 2a716c3c-168b-476c-92ab-165d36ac1262 -->

Same surface, but the light is below it: $N = (0, 1)$, $L = (0.6, -0.8)$. Brightness?

**Formula.** $\text{brightness} = \max(0, N \cdot L)$ — the $\max$ is what stops negative light.

**Knowns:** $N = (0, 1)$, $L = (0.6, -0.8)$ (unit length), material $(200, 100, 0)$.

**Unknowns:** $N \cdot L = ?$, brightness $= ?$

**Put in the values:**

| Part | Working | Result |
|---|---|---|
| $x$ part | $0 \times 0.6$ | $0$ |
| $y$ part | $1 \times (-0.8)$ | $-0.8$ |
| Brightness | $\max(0, 0 + (-0.8))$ | **0** |

Negative means the light faces away from the surface. $\max(0, -0.8) = 0$, so the lit colour is $(200, 100, 0) \times 0 = (0, 0, 0)$: black. Without the $\max$ it would be *darker than black*.

## Seeing light from behind
<!-- bite: 022fc74d-07cb-4f6e-8b94-32873c75b2d3 -->

![Lambert lighting with the light behind the surface: the normal N = (0, 1) up, the light direction L = (0.6, -0.8) down and to the right, under the surface. N dot L is -0.8, so max(0, N dot L) is 0 and the strip is black.](images/vec-lambert-behind.svg)

## Why normalising matters
<!-- bite: d653f7a0-3a85-4724-aa5b-86bb2d755bc2 -->

The lighting formula only works when $N$ and $L$ have length 1, because $N \cdot L = |N|\,|L|\cos\theta$: only with both lengths equal to 1 is the dot product just $\cos\theta$, which runs from −1 to 1. That's why normalising is essential for lighting. A normal that has been scaled by a transformation must be normalised again before it's used ([[computer-graphics/28-the-transform-pipeline|note 28]] has the full story). The next example shows what goes wrong when it isn't.

## Worked: the normal that was not normalised
<!-- bite: 221eece6-d8a2-403e-8da2-0e5ff5c97c69 -->

A normal scaled to $N = (0, 2)$ (was $(0, 1)$), overhead light $L = (0, 1)$, material $(200, 100, 0)$. Lit without normalising: brightness, and what should it be?

**Formula.** $\max(0, N \cdot L)$ needs unit $N$; normalise by dividing by its length.

**Knowns:** raw $N = (0, 2)$, $L = (0, 1)$, material $(200, 100, 0)$.

**Unknowns:** unnormalised brightness $=?$, normalised brightness $=?$

**Put in the values:**

| Step | Working | Result |
|---|---|---|
| Dot product, raw | $0 \times 0 + 2 \times 1$ | $2$ |
| Brightness, raw | $\max(0, 2)$ | **2** |
| Normalised $N$ | $\sqrt{0^2 + 2^2} = 2$, so $(0, 2) \div 2$ | $(0, 1)$ |
| Brightness, normalised | $\max(0, 0 \times 0 + 1 \times 1)$ | **1** |

Brightness 2 is a blown-out patch — $(400, 200, 0)$ clips at 255. Normalised: brightness 1, colour unchanged.

## Seeing the blown-out strip
<!-- bite: 7fae6714-295e-4013-aef0-c63570bbdda6 -->

![Why the normal must be normalised before lighting: with the raw normal (0, 2) and overhead light (0, 1), N dot L is 2 and the strip is blown out to (255, 200, 0) after clipping. With the normalised normal (0, 1), N dot L is 1 and the strip keeps the material colour (200, 100, 0).](images/vec-lambert-long-normal.svg)

## Reflection: where the shine goes
<!-- bite: e70f80ef-0cef-44b7-bfda-2e6489d79569 -->

Shiny surfaces reflect the light like a mirror. The reflected direction $R$ is $L$ flipped over the normal, and the dot product builds it:

$$R = 2(N \cdot L)N - L$$

$(N \cdot L)N$ is $L$'s shadow on the normal: the part of $L$ pointing along $N$. Doubling that shadow and taking $L$ away swings $L$ over to the other side of $N$, at the same angle. **Phong specular lighting** compares $R$ with the direction to the viewer, again with a dot product: the closer they line up, the brighter the shiny highlight. [[computer-graphics/30-shading-and-lighting|Shading and lighting]] builds on this.

## Worked: reflecting about an upward normal
<!-- bite: 33a42312-4a48-4b2d-8aad-730cfbab371c -->

The surface faces up, $N = (0, 1)$. Light arrives from up and to the left, $L = (-0.6, 0.8)$ — remember $L$ points from the surface *to* the light, so $R$ is where it bounces to. Where does the shine go?

**Formula.** $R = 2(N \cdot L)N - L$.

**Knowns:** $N = (0, 1)$, $L = (-0.6, 0.8)$, both unit length.

**Unknown:** $R = ?$

**Put in the values**, in the order the formula works them out:

| Step | Working | Result |
|---|---|---|
| $N \cdot L$ | $0 \times (-0.6) + 1 \times 0.8$ | $0.8$ |
| $2(N \cdot L)N$ | $2 \times 0.8 \times (0, 1)$ | $(0, 1.6)$ |
| $R$ | $(0, 1.6) - (-0.6, 0.8)$ | **$(0.6, 0.8)$** |

$R = (0.6, 0.8)$: up and to the right, the mirror image of $L$. Same angle to $N$ as $L$, on the other side.

## Seeing the reflection
<!-- bite: 103a3fb4-617e-4b4e-8191-6c063850212a -->

![Reflecting L = (minus 0.6, 0.8) about N = (0, 1). N dot L = 0.8, so 2(N dot L)N = (0, 1.6), and R = 2(N dot L)N minus L = (0.6, 0.8), the mirror image of L.](images/vec-reflection.svg)

## Worked: reflecting about a slanted normal
<!-- bite: 934cff72-85e1-4439-bbc2-5a9e53db6a2e -->

Not every surface faces straight up. This one faces up and to the right, $N = (0.6, 0.8)$, and the light is overhead, $L = (0, 1)$. Where does the shine bounce?

**Formula.** $R = 2(N \cdot L)N - L$ — same formula, fewer 0s and 1s to lean on.

**Knowns:** $N = (0.6, 0.8)$, $L = (0, 1)$, both unit length.

**Unknown:** $R = ?$

**Put in the values:**

$$N \cdot L = 0.6 \times 0 + 0.8 \times 1 = 0.8, \qquad 2(N \cdot L)N = 1.6 \times (0.6, 0.8) = (0.96, 1.28)$$

$$R = (0.96, 1.28) - (0, 1) = \mathbf{(0.96, 0.28)}$$

Mostly right, slightly up: bounced off a surface tilted toward it, so it leaves flatter than it arrived. (Flipping $L$'s $x$ only works for an upward $N$.) Check: $|R| = 1$, still unit.

## Seeing the slanted reflection
<!-- bite: 466752f1-63ef-4933-8a2d-f2169706da5d -->

![Reflecting L = (0, 1) about the slanted normal N = (0.6, 0.8) on its tilted surface: N dot L = 0.8, so 2(N dot L)N = (0.96, 1.28) dashed, and R = (0.96, 0.28) leaves mostly to the right.](images/vec-reflect-slanted.svg)

## Worked: grazing light, reflecting along the surface
<!-- bite: ba38f202-b497-4531-9de7-8e99becce803 -->

Edge case: light skims along the surface. $N = (0, 1)$, $L = (1, 0)$ along the surface. Brightness, and reflection?

**Formula.** Brightness $= \max(0, N \cdot L)$ and $R = 2(N \cdot L)N - L$.

**Knowns:** $N = (0, 1)$, $L = (1, 0)$.

**Unknowns:** brightness $=?$, $R = ?$

**Put in the values:**

| Step | Working | Result |
|---|---|---|
| $N \cdot L$ | $0 \times 1 + 1 \times 0$ | $0$ |
| Brightness | $\max(0, 0)$ | **0** |
| $2(N \cdot L)N$ | $2 \times 0 \times (0, 1)$ | $(0, 0)$ |
| $R$ | $(0, 0) - (1, 0)$ | **$(-1, 0)$** |

With the shadow term gone, $R = -L$: straight back along the surface, and no diffuse light either.

## Seeing the grazing reflection
<!-- bite: db449679-7334-4cad-a97c-b05651c017b7 -->

![Reflecting a grazing light: the normal N = (0, 1) up, the light direction L = (1, 0) along the surface to the right. N dot L is 0, so R = 2(N dot L)N minus L is just minus L, (-1, 0), back along the surface to the left.](images/vec-reflect-grazing.svg)

## Back-face culling
<!-- bite: 180ed1b6-a539-4c23-9c71-8381bba4f9cf -->

A triangle whose normal points away from the camera can't be seen: it's on the back of the model. The sign of a dot product spots it. With $V$ pointing from the triangle toward the camera:

$$N \cdot V < 0 \ \Rightarrow\ \text{facing away, skip it}$$

On a closed model about half the triangles face away, so one multiply-and-add each throws away half the work → [[computer-graphics/24-visible-surface-detection|note 24]]. Only the sign matters here, so neither $N$ nor $V$ needs to be normalised for this test.

## Worked: one plate facing the camera, one facing away
<!-- bite: 669b961a-b16d-417c-9535-24717e4bc67c -->

Seen from the side, a plate is a line segment with a normal sticking out of it. The camera is off in direction $V = (0.6, 0.8)$ from the plate. One plate has $N = (0, 1)$; the same plate flipped has $N = (0, -1)$. Which one is drawn?

**Formula.** Drawn if $N \cdot V \ge 0$; culled if $N \cdot V < 0$.

**Knowns:** $V = (0.6, 0.8)$, and the two normals above.

**Unknowns:** the sign of $N \cdot V$ in each case.

**Put in the values:**

| Plate | $N \cdot V$ | Sign | Verdict |
|---|---|---|---|
| $N = (0, 1)$ | $0 \times 0.6 + 1 \times 0.8 = 0.8$ | positive | **drawn** |
| $N = (0, -1)$ | $0 \times 0.6 + (-1) \times 0.8 = -0.8$ | negative | **culled** |

Same plate, same camera: flipping the normal flipped the sign. That is the whole test — the front face is the side the normal points out of, and the camera can only see a face whose normal reaches back toward it.

## Seeing which face is culled
<!-- bite: f936f463-e1dd-4a0c-ab33-00d978a3c656 -->

![Back-face culling seen from the side: on the left the plate normal N = (0, 1) and V = (0.6, 0.8) to the camera give N dot V = 0.8, positive, so the front face is drawn. On the right the flipped normal (0, -1) gives N dot V = -0.8, negative, so the back face is culled and crossed out.](images/vec-cull-facing.svg)

## Which side is the front
<!-- bite: 57866c21-e4b1-4d8f-97d5-cbc176ae8b0d -->

The normal of a triangle is the cross product of two of its edges, $e_1 \times e_2$ ([[mathematics/04-linear-algebra/02-vectors/03-vectors-3|maths Vectors 3]]). Swap the order and it points the other way: $e_2 \times e_1 = -(e_1 \times e_2)$.

That's why 3D models list every triangle's corners in a fixed order, usually **anticlockwise when seen from the front**. The order decides which way the normal points, so it decides which side counts as the front. Get one triangle's order wrong and back-face culling throws away a triangle you should see, leaving a hole in the model.

## Worked: swapping two corners flips the normal
<!-- bite: 3fca996c-2ef7-4703-ad94-6cdd6460db28 -->

Triangle $A = (1, 0, 0)$, $B = (0, 2, 0)$, $C = (0, 0, 2)$, with edges $e_1 = B - A$, $e_2 = C - A$. Normal? And swapped round?

**Formula.** Normal $= e_1 \times e_2$, component by component (each component: two products of edge parts, subtracted).

**Knowns:** $A = (1, 0, 0)$, $B = (0, 2, 0)$, $C = (0, 0, 2)$.

**Unknown:** $e_1 \times e_2 = ?$

**Put in the values.** First the edges, using point subtraction from lesson 11:

$$e_1 = B - A = (-1, 2, 0), \qquad e_2 = C - A = (-1, 0, 2)$$

| Component | $e_1 \times e_2$ working | Result |
|---|---|---|
| $x$ | $2 \times 2 - 0 \times 0$ | $4$ |
| $y$ | $0 \times (-1) - (-1) \times 2$ | $2$ |
| $z$ | $(-1) \times 0 - 2 \times (-1)$ | $2$ |

Normal **$(4, 2, 2)$** (check: it dots to 0 with $e_1$).

## Seeing the flipped normal
<!-- bite: 49b5b47e-b533-476a-a3f4-8c97fabe429c -->

![Triangle A (1, 0, 0), B (0, 2, 0), C (0, 0, 2) drawn in 3D, with edge e1 = (minus 1, 2, 0) in blue, edge e2 = (minus 1, 0, 2) in orange, and their cross product (4, 2, 2) in red, sticking out of the triangle at right angles to both edges.](images/vec-cross-normal.svg)

## Worked: swapped corners, flipped normal
<!-- bite: 0e31d6ba-58ff-4cc1-8d36-3ca0e3a48836 -->

List the same triangle's corners the other way round and the two edges swap roles: now $e_1$ and $e_2$ trade places.

**Formula.** $e_2 \times e_1 = -(e_1 \times e_2)$: swapping negates every component.

**Put in the values:** $e_2 \times e_1 = \mathbf{(-4, -2, -2)}$, the normal $(4, 2, 2)$ negated. It now points *into* the triangle, so back-face culling throws this triangle away when seen from the $(4, 2, 2)$ side — a hole in the model from one mistyped corner order.

## The cross product builds a camera
<!-- bite: 7d443759-8d3b-461a-95a3-0ab5dd9ef203 -->

A camera needs three directions at right angles: forward, right and up. You know which way it looks (forward $f$) and roughly which way is up. One cross product gives the third: right $= f \times \text{up}$. A second cross product, right $\times f$, makes the true up exactly perpendicular. The [[computer-graphics/28-the-transform-pipeline|view matrix]] is built from these three.

## Worked: building a camera looking along x
<!-- bite: 45cda182-5997-4266-811d-acf727785341 -->

Camera looking along $f = (1, 0, 0)$ ($+x$), up hint $(0, 1, 0)$. Build right and true up.

**Formula.** right $= f \times \text{up}$, then true up $=$ right $\times f$. Each cross product is worked out component by component, as in the last example.

**Knowns:** $f = (1, 0, 0)$, up hint $= (0, 1, 0)$.

**Unknowns:** right $=?$, true up $=?$

**Put in the values:**

| Cross product | Working | Result |
|---|---|---|
| right $= f \times \text{up}$ | $(0 \times 0 - 0 \times 1,\ 0 \times 0 - 1 \times 0,\ 1 \times 1 - 0 \times 0)$ | **$(0, 0, 1)$** |
| true up $=$ right $\times f$ | $(0 \times 0 - 1 \times 0,\ 1 \times 1 - 0 \times 0,\ 0 \times 0 - 0 \times 1)$ | **$(0, 1, 0)$** |

All at right angles (each pair dots to 0). True up = hint here, since the hint was already perpendicular; a slanted hint would be replaced by this second cross product.

## Seeing the camera axes
<!-- bite: 11d3e3da-2734-4908-88a9-0d1105eee8a3 -->

![Camera axes drawn obliquely: the camera at the origin looks forward along f = (1, 0, 0) to the right, up is (0, 1, 0) upward, and right = f cross up = (0, 0, 1) goes down and to the left. A second cross product, right cross f, gives the true up (0, 1, 0).](images/vec-camera-axes.svg)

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

1. **Lighting with unnormalised vectors.** $N \cdot L$ is only $\cos\theta$ when both have length 1. Renormalise a normal after any transformation that scaled it.
2. **Forgetting the $\max(0, \dots)$.** Without it, surfaces facing away from the light get negative light and come out darker than black.
3. **$L$ pointing the wrong way.** $L$ points from the surface **to** the light. Pointing it from the light to the surface flips every sign, and the lit side goes dark.
4. **Mixed corner orders in one model.** Some normals point in, culling removes visible triangles, and the model shows holes.
5. **$V$ pointing the wrong way in culling.** $V$ must point from the triangle **to the camera**. Using the camera's forward direction instead flips the sign, and the test culls the faces you can see and keeps the ones you can't.
6. **A camera up hint parallel to $f$.** Looking straight along the hint makes $f \times \text{up} = (0, 0, 0)$: there is no right direction to build. Pick a hint that isn't parallel to where the camera looks.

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

6. <!-- q: gap id="b0488b4b" answers="4;1" -->
   Fill in the gaps. A normal was scaled to N = (0, 0, 4) and not renormalised, with light L = (0, 0, 1). N · L before renormalising is ___, and the brightness after renormalising N to unit length is ___.

   <details><summary>Answer</summary>

   4, then 1. Before: N · L = 0 + 0 + 4 × 1 = 4, four times the maximum possible brightness. The length of N is 4, so renormalised N = (0, 0, 1), and then N · L = 1.

   </details>

7. <!-- q: gap id="da43a6a1" answers="0.6;-0.8" -->
   Fill in the gaps. N = (1, 0) and L = (0.6, 0.8). The reflection R = 2(N · L)N − L is (___, ___).

   <details><summary>Answer</summary>

   (0.6, −0.8). N · L = 1 × 0.6 + 0 × 0.8 = 0.6, so 2(N · L)N = (1.2, 0), and (1.2, 0) − (0.6, 0.8) = (0.6, −0.8). Here the surface faces right instead of up, so the bounce comes out to the right and down.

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
- [[computer-graphics/30-shading-and-lighting|Shading and Lighting]]: Lambert, Phong and Blinn–Phong in full
- [[computer-graphics/24-visible-surface-detection|Visible Surface Detection]]: back-face culling
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: 2cffbfee-25be-4dbd-845b-9b4a9dcbdb02 -->

**Level:** Beginner → Intermediate. **Covers:** Lambert's $\max(0, N \cdot L)$ and why normalising matters; the reflection vector $R = 2(N \cdot L)N - L$; back-face culling; winding order and the front of a triangle; camera axes from cross products; a summary of where vectors show up in graphics (nine worked examples: three for Lambert lighting, three for reflection, three for facing and the camera).

Part 3 of 3 on vectors in graphics, in Part 1 of the course. Until 2026-12-01 this was "Vectors 3" and also taught the dot and cross products; those now live in [[mathematics/04-linear-algebra/02-vectors/03-vectors-3|maths Vectors 3]], and this lesson keeps what graphics builds from them.
