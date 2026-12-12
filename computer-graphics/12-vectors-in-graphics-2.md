---
id: 35b54ee3-7d93-47db-b75a-633756ad42ab
---

# Vectors in Graphics 2: Lerp, Rays and Triangles

Graphics uses the line formula $P(t) = A + t(B - A)$ to draw strokes, blend colours, aim rays and fill triangles.

## Before you start
<!-- bite: 9c73bc7a-8f0f-4fe3-902c-3b3b25b977aa -->

This lesson uses the line formula without teaching it again. You need [[mathematics/04-linear-algebra/02-vectors/02-vectors-2|Vectors 2]] from the maths subject: $P(t) = A + t(B - A)$, what $t$ is, the blend form $(1 - t)A + tB$ (lerp), barycentric weights, and $O + tD$.

**After this lesson you will be able to:**
1. Find the points at the ends of the part of a segment that is drawn, and say where graphics uses only part of the range of $t$.
2. Lerp between two colours.
3. Write a ray as $O + tD$, solve it for $t$, and pick the hit that the camera sees.
4. Blend a triangle's corner colours with barycentric weights, and check that the weights add up to 1.

## What this lesson is
<!-- bite: 48d98929-d14f-42be-aba3-854beca4c754 -->

Maths Vectors 2 gave you one formula, $P(t) = A + t(B - A)$, and its blend form, $(1 - t)A + tB$. Graphics uses that formula more than any other. This lesson goes through its four big jobs: drawing part of a line, blending colours, aiming rays, and filling triangles.

## Where part of the range is used
<!-- bite: 349b10ab-36a8-4156-a190-11857cd1abb1 -->

Running $t$ over only part of 0 to 1 draws only part of the line:

1. **Drawing or animating a stroke.** To make a line "draw itself", you increase the end value of $t$ from 0 to 1 over time. At the halfway moment, only $t = 0$ to 0.5 is drawn. SVG line-drawing animations work this way.
2. **Splitting.** A line or curve can be cut at $t = 0.5$ into two pieces, one for 0 to 0.5 and one for 0.5 to 1. Software does this to break curves into smaller ones ([[computer-graphics/22-curves-4|Curves 4]]).
3. **Trimming.** Cutting off the start or end of a path, for example 0.2 to 0.8, to leave gaps near the end points.
4. **Clipping.** [[computer-graphics/16-clipping-2|Liang–Barsky clipping]] (you meet it in lesson 16) works out the range of $t$ that stays inside the window, and draws only that range.

## Worked: trimming a stroke, t = 0.2 to 0.8
<!-- bite: 33da2bc7-b52a-4512-8a43-c3155b525ba1 -->

A stroke runs from $A = (2, 2)$ to $B = (12, 10)$. Only the middle part is drawn, from $t = 0.2$ to $t = 0.8$. Where does the drawn part start and end?

**Formula.** A point on the segment is $P(t) = A + t(B - A)$.

**Knowns:** $A = (2, 2)$, $B = (12, 10)$, the two ends $t = 0.2$ and $t = 0.8$. The trip from $A$ to $B$ is $B - A = (10, 8)$.

**Unknowns:** $P(0.2) = ?$, $P(0.8) = ?$

**Put in the values:**

| $t$ | $A + t(B - A)$ | $P(t)$ |
|---|---|---|
| 0.2 | $(2, 2) + 0.2 \times (10, 8)$ | **$(4, 3.6)$** |
| 0.8 | $(2, 2) + 0.8 \times (10, 8)$ | **$(10, 8.4)$** |

So the drawn stroke runs from $(4, 3.6)$ to $(10, 8.4)$, with a gap cut off at each end. That is trimming: the same formula, run over only part of its range.

## Seeing the trimmed stroke
<!-- bite: 06705c27-5382-4908-8971-57bb0a045013 -->

![The segment from A (2, 2) to B (12, 10) drawn in grey dashes, with the middle part from P(0.2) = (4, 3.6) to P(0.8) = (10, 8.4) drawn in orange. The grey dashed ends are the trimmed-off parts.](images/vec-trimmed-stroke.svg)

## Lerp on colours
<!-- bite: 0987b199-5ad4-4430-a849-7bb7fd749bc5 -->

A colour is a vector of three numbers, so the blend form of the line formula blends colours. Every gradient you've seen on a button is this formula, worked out once per pixel.

## Worked: red to blue at t = 0.3
<!-- bite: 336fa092-f909-4466-abed-870c0c20568e -->

**Formula.** The blend form is $(1 - t)A + tB$, which is the same as $A + t(B - A)$: start at $A$, then add the fraction $t$ of the trip to $B$.

**Knowns:** $A = (255, 0, 0)$ (red), $B = (0, 0, 255)$ (blue), $t = 0.3$. The trip is $B - A = (-255, 0, 255)$: red falls by 255, green stays at 0, blue rises by 255.

**Unknown:** the blended colour $= ?$

**Put in the values**, one channel at a time:

| Channel | Start | $t \times$ trip | Result |
|---|---|---|---|
| R | 255 | $0.3 \times (-255) = -76.5$ | $255 - 76.5 = 178.5$ |
| G | 0 | $0.3 \times 0 = 0$ | $0$ |
| B | 0 | $0.3 \times 255 = 76.5$ | $76.5$ |

The colour is **$(178.5, 0, 76.5)$**: 70 percent red and 30 percent blue, because $t = 0.3$ is 30 percent of the way from red to blue. A screen that stores whole numbers would have to round the two halves; the exact blend is the number to keep for the next step of a calculation.

## Seeing red to blue
<!-- bite: 26eb7d4d-85f8-43c0-b499-88dadd971eba -->

![A strip blending red at t = 0 into blue at t = 1, with t = 0.3 marked at the colour (178.5, 0, 76.5), 70 percent red and 30 percent blue.](images/vec-lerp-colours.svg)

## Worked: halfway between two colours
<!-- bite: b1bd0a37-a92d-4b84-8d16-958606f24419 -->

What if the two colours are not pure red and blue, and $t$ is exactly a half?

**Formula.** As before, $A + t(B - A)$. At $t = 0.5$ this is just the average of the two colours, channel by channel: $\frac{A + B}{2}$.

**Knowns:** $A = (40, 80, 120)$, $B = (200, 40, 0)$, $t = 0.5$. The trip is $B - A = (160, -40, -120)$.

**Unknown:** the blended colour $= ?$

**Put in the values.** Half the trip is $(80, -20, -60)$. Add it to the start:

$$(40, 80, 120) + (80, -20, -60) = \mathbf{(120, 60, 60)}$$

Check it the other way: $(40 + 200)/2 = 120$, $(80 + 40)/2 = 60$, $(120 + 0)/2 = 60$. Every channel is halfway, including green, which went *down* from 80 to 40 on the way.

## Seeing halfway between two colours
<!-- bite: a9662fc1-c784-4618-aa18-f7a9546ef64d -->

![A strip blending from (40, 80, 120) at t = 0 to (200, 40, 0) at t = 1, with t = 0.5 marked at the colour (120, 60, 60).](images/vec-lerp-halfway-colour.svg)

## Rays: the line formula, aimed
<!-- bite: cbed66c6-912c-47c9-917c-e9bf4ba56ec3 -->

A ray in ray tracing is the line from a start point and a direction, $P(t) = O + tD$, from [[mathematics/04-linear-algebra/02-vectors/02-vectors-2|maths Vectors 2]]. $O$ is the camera (or a point on a surface) and $D$ is the direction the ray is sent.

To find where the ray hits something, you **solve for $t$**: write the thing it hits as an equation, such as $x = 4$ for a wall, and solve.

## Worked: a ray hitting the wall x = 4
<!-- bite: 8571026e-8aef-469e-b0f4-25752b734b16 -->

**Formula.** The ray is $P(t) = O + tD$.

**Knowns:** $O = (0, 1)$, $D = (1, 0.5)$, and the wall is the line $x = 4$.

**Unknowns:** $t = ?$ at the wall, and then the hit point $P(t) = ?$

**Rearrange.** Take the $x$ part of the formula only, since the wall fixes $x$:

$$0 + t \times 1 = 4$$

Divide both sides by 1: $t = 4$.

**Put in the values** in the formula again:

$$P(4) = (0, 1) + 4 \times (1, 0.5) = (0 + 4, 1 + 2) = \mathbf{(4, 3)}$$

The ray hits the wall at $t = 4$, at the point $(4, 3)$. One warning: $t = 4$ is not the distance travelled, because $D$ is not a unit vector. $|D| = \sqrt{1^2 + 0.5^2} \approx 1.12$, so the ray travelled $4 \times 1.12 \approx 4.47$. The $t$ counts steps of $D$; it is a distance only when $|D| = 1$.

## Seeing the ray hitting the wall
<!-- bite: b12a153c-b37e-4940-96da-6445d4d05e2c -->

![A ray from O (0, 1) in direction D = (1, 0.5) travels until it hits the wall x = 4 at t = 4, at the point (4, 3).](images/vec-ray-wall.svg)

## Worked: a ray going down and to the left
<!-- bite: a9d0ae75-76b2-4b18-9d0e-eca30bf800fe -->

Now the direction points the other way, so the signs matter.

**Formula.** The ray is $P(t) = O + tD$, and the wall is $x = 1$.

**Knowns:** $O = (5, 4)$, $D = (-1, -0.5)$, wall $x = 1$.

**Unknowns:** $t = ?$ at the wall, and then the hit point $P(t) = ?$

**Rearrange.** The $x$ part is $5 + t \times (-1) = 1$. Subtract 5 from both sides: $-t = -4$. Divide both sides by $-1$: $t = 4$. Getting $-t = -4$ right is the whole case here: forget the minus sign and you get $t = -4$, a hit behind the camera.

**Put in the values:**

$$P(4) = (5, 4) + 4 \times (-1, -0.5) = (5 - 4, 4 - 2) = \mathbf{(1, 2)}$$

The ray travelled down and to the left and reached the wall at $t = 4$, at $(1, 2)$.

## Seeing the downward ray
<!-- bite: c9ac56be-9f37-499a-8711-8a7af8383310 -->

![A ray from O (5, 4) in direction D = (-1, -0.5) going down and to the left, hitting the wall x = 1 when 5 - t = 1, so t = 4, at the point (1, 2).](images/vec-ray-negative-direction.svg)

## Which hit the camera sees
<!-- bite: 6a43648f-b5f0-46f4-986f-1f281e389e28 -->

A ray only goes forward, so only $t > 0$ counts: a hit at negative $t$ is behind the camera. And when a ray crosses several things, the nearest one hides the others. So every intersection test in [[computer-graphics/33-ray-tracing-and-path-tracing|ray tracing]] comes down to one rule: **keep the smallest positive $t$**.

**Formula.** Among all the hits on this ray, the camera sees the smallest $t$ with $t > 0$.

**Knowns:** one ray meets a sphere at $t = -2$ and at $t = 3$, and a wall at $t = 5$.

**Unknown:** the hit the camera sees $= ?$

**Put in the values**, one candidate at a time:

| Hit | $t$ | Counts? | Why |
|---|---|---|---|
| Sphere, far side | $-2$ | No | Negative: behind the camera |
| Sphere, near side | $3$ | Yes | Forward, and smaller than the remaining hit |
| Wall | $5$ | Yes, but farther | $3 < 5$, so the sphere hides it |

The camera sees the sphere at **$t = 3$**. The hit at $-2$ is thrown away even though $-2$ is the smallest number in the list: the rule is smallest *positive*, not smallest.

## Seeing the nearest positive hit
<!-- bite: e0c6c30f-8327-411f-ad8d-0b415d54f416 -->

![One ray meets a sphere at t = -2 and t = 3 and a wall at t = 5, marked on a t axis. The hit at t = -2 is crossed out in red because it is behind the camera. Of the forward hits, t = 3 is smallest, so the camera sees the sphere there.](images/vec-ray-nearest-hit.svg)

## Blending across a triangle
<!-- bite: 293bddf1-0c35-4c98-9c8c-41e29b526207 -->

Every pixel inside a triangle needs a colour, but you're only given the colours at the three corners. Barycentric weights from [[mathematics/04-linear-algebra/02-vectors/02-vectors-2|maths Vectors 2]] do the blending: a pixel with weights $\alpha_1, \alpha_2, \alpha_3$ gets

$$\text{colour} = \alpha_1 C_1 + \alpha_2 C_2 + \alpha_3 C_3$$

Texture positions and normals are blended the same way → [[computer-graphics/29-rasterisation|Rasterisation]].

## Worked: red, green and blue corners
<!-- bite: d3944e0f-6526-4519-b5b9-67b33b21f667 -->

**Formula.** $\text{colour} = \alpha_1 C_1 + \alpha_2 C_2 + \alpha_3 C_3$, where $\alpha_1$ belongs to corner 1, $\alpha_2$ to corner 2 and $\alpha_3$ to corner 3, in that order.

**Knowns:** $C_1 = (255, 0, 0)$ (red), $C_2 = (0, 255, 0)$ (green), $C_3 = (0, 0, 255)$ (blue), and the pixel's weights are $0.5, 0.3, 0.2$. Check the sum first: $0.5 + 0.3 + 0.2 = 1$, good.

**Unknown:** the pixel's colour $= ?$

**Put in the values.** Each corner contributes its weight times its colour:

| Corner | Contribution |
|---|---|
| Red, weight 0.5 | $0.5 \times (255, 0, 0) = (127.5, 0, 0)$ |
| Green, weight 0.3 | $0.3 \times (0, 255, 0) = (0, 76.5, 0)$ |
| Blue, weight 0.2 | $0.2 \times (0, 0, 255) = (0, 0, 51)$ |

Add the three rows channel by channel: **$(127.5, 76.5, 51)$**. The pixel is nearest the red corner, so red is its biggest channel.

## Seeing the red, green and blue blend
<!-- bite: 83b4be98-26f0-4577-a2ad-16ea310715c7 -->

![Barycentric coordinates: a point P inside triangle with corners A, B and C splits it into three smaller triangles, and each weight is the area of the triangle opposite a corner divided by the whole area.](images/barycentric-weights.svg)

## Worked: three different corner colours
<!-- bite: 7c55bf02-db31-4250-94d0-efb80099267d -->

**Formula.** As before, $\text{colour} = \alpha_1 C_1 + \alpha_2 C_2 + \alpha_3 C_3$.

**Knowns:** $C_1 = (200, 100, 0)$, $C_2 = (0, 100, 200)$, $C_3 = (100, 0, 100)$, with weights $0.25, 0.5, 0.25$. Sum check: $0.25 + 0.5 + 0.25 = 1$, good.

**Unknown:** the pixel's colour $= ?$

**Put in the values:**

| Corner | Contribution |
|---|---|
| $C_1$, weight 0.25 | $0.25 \times (200, 100, 0) = (50, 25, 0)$ |
| $C_2$, weight 0.5 | $0.5 \times (0, 100, 200) = (0, 50, 100)$ |
| $C_3$, weight 0.25 | $0.25 \times (100, 0, 100) = (25, 0, 25)$ |

Add channel by channel: R $= 50 + 0 + 25 = 75$, G $= 25 + 50 + 0 = 75$, B $= 0 + 100 + 25 = 125$. The colour is **$(75, 75, 125)$**. Unlike pure red, green and blue, every channel here is fed by more than one corner.

## Seeing the mixed-colour blend
<!-- bite: 56f5513a-75e5-43a4-b046-2fe7bcbcfecd -->

![A triangle with corner colours (200, 100, 0), (0, 100, 200) and (100, 0, 100). A pixel with weights 0.25, 0.5 and 0.25 is blended channel by channel to (75, 75, 125): a quarter of the first colour, half of the second and a quarter of the third.](images/vec-barycentric-mixed-colours.svg)

## Worked: a pixel on an edge
<!-- bite: a621a00d-bb9b-412e-9035-eb9ceaf14913 -->

**Formula.** As before, $\text{colour} = \alpha_1 C_1 + \alpha_2 C_2 + \alpha_3 C_3$.

**Knowns:** $C_1 = (255, 0, 0)$ (red), $C_2 = (0, 255, 0)$ (green), $C_3 = (0, 0, 255)$ (blue), and the pixel sits on the edge between $C_1$ and $C_2$ with weights $0.5, 0.5, 0$. Sum check: $0.5 + 0.5 + 0 = 1$, good.

**Unknown:** the pixel's colour $= ?$

**Put in the values:**

| Corner | Contribution |
|---|---|
| Red, weight 0.5 | $0.5 \times (255, 0, 0) = (127.5, 0, 0)$ |
| Green, weight 0.5 | $0.5 \times (0, 255, 0) = (0, 127.5, 0)$ |
| Blue, weight 0 | $0 \times (0, 0, 255) = (0, 0, 0)$ |

Add channel by channel: **$(127.5, 127.5, 0)$**. A pixel on an edge is just a lerp between that edge's two corners, at $t = 0.5$ here, and the third corner contributes nothing. That is why the colour has no blue in it at all.

## Seeing the edge pixel
<!-- bite: 6bce729b-60e5-4e14-846f-6a2a94ce9d71 -->

![A pixel on the edge between the red corner and the green corner, with barycentric weights 0.5, 0.5 and 0. The blue corner contributes nothing, so the colour is halfway between red and green: (127.5, 127.5, 0), with no blue.](images/vec-barycentric-edge.svg)

## The big picture
<!-- bite: e6d4ccc1-5b21-4d3a-8575-eb9f88f52cb9 -->

You've now seen one formula do four jobs: draw part of a segment, blend a colour, aim a ray, fill a triangle. Even DDA from [[computer-graphics/03-line-drawing-and-antialiasing-1|lesson 03]] is this formula in disguise: stepping $t$ up by $1/\text{steps}$ each time, and rounding $P(t)$ to a pixel.

**In short:** pick a start, pick a direction and distance, and $t$ controls how far along that direction you go.

## Common pitfalls
<!-- bite: e51b7d28-2c24-4838-9b9a-f3490ab008b4 -->

1. **Keeping the first hit found instead of the nearest.** The ray test must compare every hit and keep the smallest positive $t$.
2. **Counting hits at negative $t$.** They're behind the camera. They can still be the smallest number in the list, which is why the rule says smallest *positive*.
3. **Barycentric weights that don't add up to 1.** The colour comes out too bright or too dark. Check $\alpha_1 + \alpha_2 + \alpha_3 = 1$ before blending.
4. **Letting $t$ leave 0 to 1 on a segment or a colour.** Below 0 or above 1, $P(t)$ is past $A$ or past $B$, not between them, and a lerped colour can go below 0 or above 255. Extending a line is fine for a ray, which is meant to run on, but a stroke, a trim and a colour blend must stay inside their range.
5. **Reading $t$ as a distance when $D$ is not a unit vector.** $t$ counts steps of $D$, so the distance is $t|D|$, not $t$, unless $|D| = 1$. Comparing hits on the same ray by $t$ is still right, because they share $D$.
6. **Losing track of which weight belongs to which corner.** $\alpha_1$ goes with $C_1$, $\alpha_2$ with $C_2$ and $\alpha_3$ with $C_3$. Swap two weights and the pixel gets a different colour entirely, no matter how carefully you then add the channels.

## Check your understanding
<!-- bite: 3298ee42-7387-41a7-afca-010c8fe174c2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="d3f14785" -->
   An SVG path animation is halfway through drawing itself. Which range of t is drawn?

   - [ ] 0.5 to 1
   - [x] 0 to 0.5
   - [ ] 0.25 to 0.75

   <details><summary>Answer</summary>

   0 to 0.5. The end value of t grows from 0 to 1 over the animation, so halfway through, the first half is drawn.

   </details>

2. <!-- q: mcq id="9b80f526" -->
   A ray meets a box at t = −1 and t = 6, and a ball at t = 2.5. What does the camera see along this ray?

   - [ ] The box, at t = −1
   - [x] The ball, at t = 2.5
   - [ ] The box, at t = 6

   <details><summary>Answer</summary>

   The ball. t = −1 is behind the camera, so it doesn't count. Of the forward hits, 2.5 is the smallest, so the ball is in front of the box.

   </details>

3. <!-- q: open id="335e9ee2" -->
   A triangle's corners are white, white and black. Without working out numbers, describe how the colour changes across the triangle when it's filled with barycentric weights.

   <details><summary>Answer</summary>

   It fades smoothly from white along the edge joining the two white corners to black at the third corner. Each pixel's colour is a weighted blend of the corners, so the nearer a pixel is to the black corner, the bigger that corner's weight and the darker the pixel.

   </details>

4. <!-- q: mcq id="485e251a" -->
   A pixel has barycentric weights 0.7, 0.2 and 0.2. What goes wrong if you blend with them as they are?

   - [x] The colour comes out too bright, because the weights add up to more than 1
   - [ ] The colour comes out too dark, because the weights add up to more than 1
   - [ ] Nothing: the weights can add up to anything

   <details><summary>Answer</summary>

   Too bright. The weights add up to 1.1, so every corner colour is counted 10 percent too much in total. Barycentric weights must add up to exactly 1: check $\alpha_1 + \alpha_2 + \alpha_3 = 1$ before blending.

   </details>

## Check your understanding: worked problems
<!-- bite: c4c6bf13-470d-4abf-b82b-cdc2def60e64 -->

Work each one out on paper first, then type your answer.

1. <!-- q: gap id="dbeee735" answers="200;100;100" -->
   Fill in the gaps. Lerping from the colour (100, 200, 0) to (250, 50, 150) at t = 2/3 gives (___, ___, ___).

   <details><summary>Answer</summary>

   (200, 100, 100). The trip is (150, −150, 150), and two-thirds of it is (100, −100, 100). Add it to the start: (100 + 100, 200 − 100, 0 + 100).

   </details>

2. <!-- q: exact id="b5168dc1" answer="2" -->
   A ray starts at O = (0, 0, 0) with direction D = (0, 0, −1). A floor-to-ceiling wall stands at z = −2. For what t does the ray hit it?

   <details><summary>Answer</summary>

   2. The z part is 0 + t × (−1) = −2, so t = 2, at the point (0, 0, −2). It's positive, so the wall is in front of the camera.

   </details>

3. <!-- q: gap id="25acaffc" answers="153;51;51" -->
   Fill in the gaps. A triangle has corner colours (255, 0, 0), (0, 255, 0) and (0, 0, 255). A pixel has barycentric weights 0.6, 0.2 and 0.2. Its colour is (___, ___, ___).

   <details><summary>Answer</summary>

   (153, 51, 51). Each corner adds its weight times its colour: 0.6 × 255 = 153 red, 0.2 × 255 = 51 green, 0.2 × 255 = 51 blue.

   </details>

4. <!-- q: gap id="5f781456" answers="50;100;150" -->
   Fill in the gaps. Lerping from the colour (0, 100, 200) to (200, 100, 0) at t = 1/4 gives (___, ___, ___).

   <details><summary>Answer</summary>

   (50, 100, 150). The trip is (200, 0, -200), and a quarter of it is (50, 0, -50). Add it to the start: (0 + 50, 100 + 0, 200 - 50). Green does not change, because both colours have the same green.

   </details>

5. <!-- q: exact id="0cd127e0" answer="4" -->
   A ray starts at O = (2, 3) with direction D = (0.5, -1). It hits the floor y = -1. For what t does the ray hit it?

   <details><summary>Answer</summary>

   4. The y part is 3 + t × (-1) = -1, so subtract 3 from both sides to get -t = -4, then divide by -1: t = 4, at the point (4, -1). It is positive, so the floor is in front of the camera.

   </details>

6. <!-- q: gap id="87e9b63e" answers="25;100;25" -->
   Fill in the gaps. A triangle has corner colours (100, 0, 0), (0, 200, 0) and (0, 0, 100). A pixel has barycentric weights 0.25, 0.5 and 0.25. Its colour is (___, ___, ___).

   <details><summary>Answer</summary>

   (25, 100, 25). Each corner adds its weight times its colour: 0.25 × 100 = 25 red, 0.5 × 200 = 100 green, 0.25 × 100 = 25 blue. The weights add up to 1, so the blend is safe.

   </details>

## Practice: independent tasks
<!-- bite: f98f984c-3226-495a-8ed4-158e457dd503 -->

1. **Make a gradient.** Use a `lerp(a, b, t)` function (from the maths Vectors 2 practice) to print 5 colours from black $(0, 0, 0)$ to orange $(255, 165, 0)$. **Done when** the middle one is $(127.5, 82.5, 0)$.
2. **Nearest hit.** Write `nearest(ts)` that takes a list of hit values of $t$ and returns the smallest positive one, or `None`. **Done when** `nearest([-2, 3, 5])` gives `3` and `nearest([-1, -4])` gives `None`.

## Before moving on
<!-- bite: 539dfc4f-8b96-4748-905c-ad9bc747358a -->

You can say where graphics uses part of the range of $t$, lerp a colour, solve a ray for $t$ and keep the nearest positive hit, and blend a triangle's corner colours with barycentric weights. **Next:** [[computer-graphics/13-vectors-in-graphics-3|Vectors in Graphics 3: Lighting, Normals and the Camera]], which uses the dot and cross products from maths Vectors 3 to light a surface and point a camera.

## Related
<!-- bite: a63513ec-2da4-461d-88ef-d22112892acf -->

- [[mathematics/04-linear-algebra/02-vectors/02-vectors-2|Vectors 2 (maths)]]: the line between two points
- [[computer-graphics/19-curves-1|Curves 1]]: the same formula, used three times, makes a curve
- [[computer-graphics/16-clipping-2|Clipping 2]]: Liang–Barsky works with the range of $t$
- [[computer-graphics/29-rasterisation|Rasterisation]]: barycentric blending, pixel by pixel
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: c2d0da6a-b438-445b-9fa7-db8607d86122 -->

**Level:** Beginner. **Covers:** partial ranges of $t$ (strokes, splitting, trimming, clipping); lerp on colours; rays $O + tD$ solved for $t$ and the nearest positive hit; barycentric blending of corner colours; DDA as the line formula (nine worked examples: three for $P(t)$ and lerp, three for rays, three for barycentric blending).

Part 2 of 3 on vectors in graphics, in Part 1 of the course. Until 2026-12-01 this was "Vectors 2" and taught the line formula from scratch; that now lives in [[mathematics/04-linear-algebra/02-vectors/02-vectors-2|maths Vectors 2]], and this lesson keeps what graphics does with it.
