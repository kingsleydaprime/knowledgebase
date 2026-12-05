---
id: 35b54ee3-7d93-47db-b75a-633756ad42ab
---

# Vectors in Graphics 2: Lerp, Rays and Triangles

Graphics uses the line formula $P(t) = A + t(B - A)$ to draw strokes, blend colours, aim rays and fill triangles.

## Before you start
<!-- bite: 9c73bc7a-8f0f-4fe3-902c-3b3b25b977aa -->

This lesson uses the line formula without teaching it again. You need [[mathematics/04-linear-algebra/02-vectors/02-vectors-2|Vectors 2]] from the maths subject: $P(t) = A + t(B - A)$, what $t$ is, the blend form $(1 - t)A + tB$ (lerp), barycentric weights, and $O + tD$.

**After this lesson you will be able to:**
1. Say where graphics uses only part of the range of $t$.
2. Lerp between two colours.
3. Write a ray as $O + tD$ and pick the hit that the camera sees.
4. Blend a triangle's corner colours with barycentric weights.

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

## Lerp on colours
<!-- bite: 0987b199-5ad4-4430-a849-7bb7fd749bc5 -->

A colour is a vector of three numbers, so the blend form of the line formula blends colours. From red $(255, 0, 0)$ to blue $(0, 0, 255)$ at $t = 0.3$:

$$0.7 \times (255, 0, 0) + 0.3 \times (0, 0, 255) = (178.5,\ 0,\ 76.5)$$

![A strip blending red at t = 0 into blue at t = 1, with t = 0.3 marked at the colour (178.5, 0, 76.5), 70 percent red and 30 percent blue.](images/vec-lerp-colours.svg)

Every gradient you've seen on a button is this formula, worked out once per pixel.

## Rays: the line formula, aimed
<!-- bite: cbed66c6-912c-47c9-917c-e9bf4ba56ec3 -->

A ray in ray tracing is the line from a start point and a direction, $P(t) = O + tD$, from [[mathematics/04-linear-algebra/02-vectors/02-vectors-2|maths Vectors 2]]. $O$ is the camera (or a point on a surface) and $D$ is the direction the ray is sent.

To find where the ray hits something, you **solve for $t$**. A ray from $O = (0, 1)$ going $D = (1, 0.5)$ hits the wall $x = 4$ when $0 + t \times 1 = 4$, so $t = 4$, at the point $(4, 3)$.

![A ray from O (0, 1) in direction D = (1, 0.5) travels until it hits the wall x = 4 at t = 4, at the point (4, 3).](images/vec-ray-wall.svg)

## Which hit the camera sees
<!-- bite: 6a43648f-b5f0-46f4-986f-1f281e389e28 -->

A ray only goes forward, so only $t > 0$ counts: a hit at negative $t$ is behind the camera. And when a ray crosses several things, the nearest one hides the others. So every intersection test in [[computer-graphics/33-ray-tracing-and-path-tracing|ray tracing]] comes down to one rule: **keep the smallest positive $t$**.

For example, a ray meets a sphere at $t = -2$ and $t = 3$, and a wall at $t = 5$. The hit at $-2$ is behind the camera; of the rest, $t = 3$ is nearest. The camera sees the sphere.

## Blending across a triangle
<!-- bite: 293bddf1-0c35-4c98-9c8c-41e29b526207 -->

Every pixel inside a triangle needs a colour, but you're only given the colours at the three corners. Barycentric weights from [[mathematics/04-linear-algebra/02-vectors/02-vectors-2|maths Vectors 2]] do the blending: a pixel with weights $\alpha_1, \alpha_2, \alpha_3$ gets

$$\text{colour} = \alpha_1 C_1 + \alpha_2 C_2 + \alpha_3 C_3$$

![Barycentric coordinates: a point P inside triangle with corners A, B and C splits it into three smaller triangles, and each weight is the area of the triangle opposite a corner divided by the whole area.](images/barycentric-weights.svg)

Worked: corners red $(255, 0, 0)$, green $(0, 255, 0)$ and blue $(0, 0, 255)$, and a pixel with weights $0.5, 0.3, 0.2$. Its colour is $(0.5 \times 255,\ 0.3 \times 255,\ 0.2 \times 255) = (127.5, 76.5, 51)$. Texture positions and normals are blended the same way → [[computer-graphics/29-rasterisation|Rasterisation]].

## The big picture
<!-- bite: e6d4ccc1-5b21-4d3a-8575-eb9f88f52cb9 -->

You've now seen one formula do four jobs: draw part of a segment, blend a colour, aim a ray, fill a triangle. Even DDA from [[computer-graphics/03-line-drawing-and-antialiasing-1|lesson 03]] is this formula in disguise: stepping $t$ up by $1/\text{steps}$ each time, and rounding $P(t)$ to a pixel.

**In short:** pick a start, pick a direction and distance, and $t$ controls how far along that direction you go.

## Common pitfalls
<!-- bite: e51b7d28-2c24-4838-9b9a-f3490ab008b4 -->

1. **Keeping the first hit found instead of the nearest.** The ray test must compare every hit and keep the smallest positive $t$.
2. **Counting hits at negative $t$.** They're behind the camera.
3. **Barycentric weights that don't add up to 1.** The colour comes out too bright or too dark. Check $\alpha_1 + \alpha_2 + \alpha_3 = 1$.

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

**Level:** Beginner. **Covers:** partial ranges of $t$ (strokes, splitting, trimming, clipping); lerp on colours; rays $O + tD$ and the nearest positive hit; barycentric blending of corner colours; DDA as the line formula.

Part 2 of 3 on vectors in graphics, in Part 1 of the course. Until 2026-12-01 this was "Vectors 2" and taught the line formula from scratch; that now lives in [[mathematics/04-linear-algebra/02-vectors/02-vectors-2|maths Vectors 2]], and this lesson keeps what graphics does with it.
