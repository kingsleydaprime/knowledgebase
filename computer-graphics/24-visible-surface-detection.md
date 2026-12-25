---
id: 703bb147-2c89-40b0-861b-9225c41838c5
---

# Visible Surface Detection

**Visible surface detection works out which surfaces the viewer can actually see.**

## Before you start
<!-- bite: becefebf-75dd-48fd-b7c4-9421e88fc3e7 -->

You can take a dot product ([[mathematics/04-linear-algebra/02-vectors/03-vectors-3|maths Vectors 3]]), and you know a plane can be written $Ax + By + Cz + D = 0$ with normal $(A, B, C)$.

**After this note you will be able to:**
1. Classify a visibility method as object-space or image-space.
2. Run the depth-buffer algorithm by hand in either depth convention, and update $z$ incrementally.
3. Apply the back-face test, and say what it does *not* solve.
4. Compare painter's, BSP, scan-line, Warnock and ray casting.

## What visible surface detection is
<!-- bite: d3db8553-1352-4b13-ab22-9d996ab12a51 -->

Some surfaces in a 3D scene are hidden behind others. In a game, the wall in front of you has to cover the room behind it, and this lesson shows the methods that make that happen.

Next: an everyday picture, then the words you need.

## Think of it like this
<!-- bite: 27c3e864-5e0e-4960-b851-c297d1320c72 -->

Hold up a book in front of a poster. You can't see the part of the poster behind the book. A computer drawing the scene has to work that out itself. One way: for every dot on the screen, remember how close the nearest thing drawn there so far is, and only paint over it if something new is even closer. Another: paint the far things first and the near things last, like a painter doing the sky before the trees.

**Where the analogy stops working.** The painter's trick breaks when three objects overlap each other in a circle (A over B, B over C, C over A) — there is no "back" to start from. The remember-the-closest trick doesn't care.

## Terms used in visible surface detection
<!-- bite: edb31fbd-85d6-458e-b021-226720e29ea3 -->

1. **Visible surface detection**: This is also known as **hidden surface removal**. This is working out which surfaces are visible from the viewer's position and removing the rest, so the picture is correct.
2. **Object-space method**: This is a method that compares objects or faces with each other in the 3D scene, independent of pixels.
3. **Image-space method**: This is a method that decides visibility pixel by pixel on the screen.
4. **Depth buffer**: This is also known as the **z-buffer**. This is an array the size of the frame buffer storing, for each pixel, the depth of the nearest surface found so far.
5. **Back face**: This is a polygon whose outward normal points away from the viewer.
6. **Z-fighting**: This is flicker where two surfaces are at almost the same depth and limited depth precision makes the test flip between them.

## 1. Two families
<!-- bite: 657db4ed-4007-42e5-8eef-d5b1163d03b8 -->

- **Object-space methods** compare objects or faces with each other: **back-face detection, painter's algorithm, BSP trees.**
- **Image-space methods** decide visibility per pixel: **depth buffer, scan-line method, area subdivision, ray casting.**

## 2. The depth-buffer (z-buffer) method
<!-- bite: 3a4d255d-09e6-4cff-97b6-525c71f6519b -->

**Test the depth of every surface at every pixel, and keep the closest.** Two buffers of the same size:

- The **depth buffer** stores a depth for each $(x, y)$ as surfaces are processed.
- The **frame buffer** stores the colour for each pixel ([[computer-graphics/02-graphics-systems-and-display-hardware|note 02]]).

## The depth-buffer algorithm
<!-- bite: a1fde5e8-869b-49c1-bd1c-6b8918ab5e2e -->

Here is the whole method as pseudocode.

```text
for every pixel (x, y):
    depthBuffer(x, y) = farthest value     # 0 in the "larger z = nearer" convention
    frameBuffer(x, y) = background colour

for each polygon (one at a time):
    for each pixel (x, y) the polygon covers:
        z = depth of the polygon at (x, y)
        if z is nearer than depthBuffer(x, y):   # z > depthBuffer(x, y) in that convention
            depthBuffer(x, y) = z
            frameBuffer(x, y) = surface colour at (x, y)
```

> **State your depth convention.** The SSG 511 notes use **depth 0 as farthest and larger $z$ as nearer**, so the test is `z > depthBuffer`. OpenGL and most systems do the opposite: clear to the maximum and keep the *smaller* $z$. **Both are correct as long as you are consistent.**

**Surfaces are processed one polygon at a time, and each polygon pixel by pixel** — not "one pixel at a time" overall.

## Getting z cheaply
<!-- bite: f29b1275-38f3-4c8f-84a7-dc6a638796da -->

**A polygon lies on a plane, so its depth at any pixel comes from the plane equation:**

$$Ax + By + Cz + D = 0 \quad\Rightarrow\quad z = \frac{-Ax - By - D}{C}$$

**Moving one pixel right changes $z$ by $-A/C$; moving one scan line down ($y - 1$) changes it by $+B/C$.** So $z$ is updated with **one addition per pixel** instead of being recomputed — the same incremental trick as Bresenham.

$$z(x + 1, y) = z(x, y) - \frac{A}{C}\qquad z(x, y - 1) = z(x, y) + \frac{B}{C}$$

## Seeing depth step across a polygon
<!-- bite: d519e870-ae47-4963-a545-bbf61c7f68c9 -->

![Depth across a polygon on the plane x + 2y + 4z - 40 = 0, so z = (40 - x - 2y) / 4. Each pixel to the right subtracts A/C = 0.25 from z; each scan line down adds B/C = 0.5. The grid shows z at x from 0 to 4 and y from 3 down to 0, every value one addition from its neighbour: from 8.5 at (0, 3) to 9 at (4, 0)](images/sweep-plane-depth.svg)

The plane $x + 2y + 4z - 40 = 0$, so $A/C = 0.25$ and $B/C = 0.5$. Each pixel to the right takes 0.25 off $z$, and each line down adds 0.5, so every value in the grid is one addition from its neighbour.

## Worked: two polygons at one pixel
<!-- bite: 21ba605e-c371-4fab-b87f-be6868432b37 -->

At pixel $(5, 5)$, a red polygon has $z = 0.3$ and a blue one $z = 0.7$ (larger = nearer, buffer cleared to 0).

1. Red first: $0.3 > 0$ → store red, depth 0.3.
2. Blue next: $0.7 > 0.3$ → replace with blue, depth 0.7.

**Reverse the order:** blue stores 0.7; red's $0.3 > 0.7$ fails. **Same result — the order of polygons does not matter.**

## Worked example 1: a whole row of pixels, pixel by pixel
<!-- bite: ae5cb376-743d-442a-890d-acfd22d26f43 -->

**Formula.** The depth test from the algorithm above, with the SSG 511 convention: larger $z$ is nearer, buffer cleared to $0$, keep a surface only when its $z$ beats the stored depth.

**Knowns:** one row of $4$ pixels (shown in the picture below as $x = 0$ to $3$). A red polygon arrives with depth stepping up by $0.2$ a pixel: $0.2, 0.4, 0.6, 0.8$. A blue polygon is flat at depth $0.5$ on all four. Draw red first, then blue.

**Unknowns:** the frame-buffer colour and stored depth at each pixel after both polygons $=?$

**Put in the values**, pixel by pixel:

| $x$ | Red ($z$) | Blue ($z$) | Winner | Stored depth |
|---|---|---|---|---|
| 0 | $0.2 > 0$: store red | $0.5 > 0.2$: replace | **blue** | $0.5$ |
| 1 | $0.4 > 0$: store red | $0.5 > 0.4$: replace | **blue** | $0.5$ |
| 2 | $0.6 > 0$: store red | $0.5 > 0.6$? No: keep red | **red** | $0.6$ |
| 3 | $0.8 > 0$: store red | $0.5 > 0.8$? No: keep red | **red** | $0.8$ |

Final row: **blue, blue, red, red**. Draw blue first and every comparison reverses order but not outcome — at $x = 0$ blue's $0.5$ is stored and red's $0.2$ then fails; at $x = 2$ red's $0.6$ replaces it. The winner flips mid-row because red's depth crosses blue's $0.5$ between $x = 1$ and $x = 2$, and the buffer decides that per pixel.

## Seeing the depth buffer at work
<!-- bite: 253a0965-f9b9-4eb5-a60f-e7e6b67cd639 -->

The same idea over a whole patch of pixels. Wherever the two squares overlap, the nearer blue one wins, and it wins whichever order they are drawn in.

![A red square at depth 0.3 and a blue square at depth 0.7 overlap; drawn in either order, the overlap shows blue, the nearer one.](images/zbuffer-two-squares.svg)

## Seeing worked example 1
<!-- bite: 2abbd759-c654-48bd-b707-fd1ed79c23c7 -->

![Z-buffer row of 4 pixels: red depth rises 0.2, 0.4, 0.6, 0.8 left to right and blue is flat at 0.5. The nearer wins at each pixel, giving blue, blue, red, red, with stored depths 0.5, 0.5, 0.6, 0.8 in either draw order](images/curves-24-zbuffer-row.svg)

## Depth buffer: advantages and disadvantages
<!-- bite: f0ad22bf-bd22-49d4-861a-fd23ec74ee4a -->

**Advantages:**
1. Easy to implement, and built into graphics hardware.
2. **Surfaces can be processed in any order, with no sorting.**
3. Handles surfaces that cut through each other.

**Disadvantages:**
1. **Memory:** a depth buffer as large as the frame buffer. At 1920 × 1080 with 4 bytes per depth, $2{,}073{,}600 \times 4 \approx 8.3$ MB.
2. **Depth is computed at every covered pixel**, and work is wasted on pixels that end up hidden (modern GPUs reduce this with early-Z → [[computer-graphics/29-rasterisation|note 29]]).
3. **Limited precision causes z-fighting** where two surfaces are almost at the same depth (the fix is in [[computer-graphics/28-the-transform-pipeline|note 28]]). **Transparency needs extra work.**

## 3. Back-face detection
<!-- bite: f230e55b-d703-47c3-982c-b7db5817a134 -->

**An object-space test.** Each polygon has an outward normal $N$. Let $V$ be the viewing direction (from the eye into the scene). **The polygon is a back face — facing away from the viewer — if $V \cdot N > 0$, so discard it.**

**For a viewer looking down the $-z$ axis**, $V = (0, 0, -1)$ and $V\cdot N = -N_z$, so **a back face has $N_z < 0$** (edge-on when $N_z = 0$).

**For a closed solid, this removes about half the faces cheaply.** It does *not* solve everything: front faces can still hide each other when there are several objects or the shape is concave. **It is a pre-pass, not a full visibility method.**

## Seeing back-face culling
<!-- bite: 99d1e11a-0974-463c-88c5-e4408ed25cec -->

A cube from above. The viewer looks along V. The back face’s normal points the same way as V, so V · N > 0 and it is culled. The front face’s normal points back at the viewer, so it is drawn.

![Top view of a cube with outward normals: the front face has V dot N = -1 and is drawn, the back face has V dot N = 1 and is culled, and the side faces are edge-on.](images/backface-culling.svg)

## Worked example 2: the back-face test on three normals
<!-- bite: 05299743-43e0-4f21-8119-4e9f6defa069 -->

**Formula.** With $V$ pointing into the scene, discard when $V \cdot N > 0$: $V \cdot N = V_xN_x + V_yN_y + V_zN_z$, compared against $0$.

**Knowns:** viewer looking down $-z$, so $V = (0, 0, -1)$. Three outward normals: a front-facing face $N = (0, 0, 1)$, a back-facing face $N = (0.6, 0, -0.8)$, and an edge-on face $N = (1, 0, 0)$.

**Unknowns:** $V \cdot N = ?$ and the verdict (keep / cull / edge-on) for each $=?$

**Put in the values:**

| Face | $N$ | $V \cdot N = (0)(N_x) + (0)(N_y) + (-1)(N_z)$ | Verdict |
|---|---|---|---|
| Front | $(0, 0, 1)$ | $-1$ | **Keep**: $-1 \le 0$, normal points back at the viewer |
| Back | $(0.6, 0, -0.8)$ | $0.8$ | **Cull**: $0.8 > 0$, normal points away, into the scene |
| Edge-on | $(1, 0, 0)$ | $0$ | **Edge-on**: zero-area from here, nothing to draw |

## Seeing worked example 2
<!-- bite: 8492bf51-2a4d-4f23-b76e-764511a5120a -->

![Back-face test schematic in the z-x plane (right is toward the camera, V points into the scene). Front normal (0, 0, 1) gives V dot N = -1 and is kept; back normal (0.6, 0, -0.8) gives 0.8 and is culled; edge-on normal (1, 0, 0) gives 0](images/curves-24-backface-table.svg)

Only the sign decides: the test is cheap precisely because it uses one dot product per face, and it says nothing about front faces hiding each other — the painter and z-buffer examples below are still needed for that.

## 4. The other methods
<!-- bite: 2bd89754-60bc-4da8-85d2-ce444459984e -->

| Method | Type | Idea | Weakness |
|---|---|---|---|
| **Painter's algorithm** (depth sort) | Object space | Sort polygons far to near; paint back to front so nearer ones overwrite farther ones | Sorting cost; **polygons that overlap in a cycle** have no valid order and must be split |
| **BSP trees** | Object space | Split space with planes into a binary tree; then for any eye position, traverse the tree to draw back to front | Building the tree is slow, so best for static scenes (it powered *Doom*-era engines) |
| **Scan-line method** | Image space | On each scan line, find which surfaces overlap each span and show the nearest in each span | Bookkeeping of active edges and surfaces |
| **Area subdivision (Warnock)** | Image space | Split the window into quarters recursively until one surface is clearly visible in each area, or the area is a single pixel | Many subdivisions on complex scenes |
| **Ray casting** | Image space | Shoot a ray through every pixel and take the nearest surface it hits | Cost grows with pixels × objects without an acceleration structure → [[computer-graphics/33-ray-tracing-and-path-tracing\|note 33]] |

## Worked example 3: painter's algorithm, sorted far to near
<!-- bite: 77e15a0e-642e-4419-9fc0-7f3640f5bd5f -->

**Formula.** Sort the polygons by depth far to near (ascending $z$ in the larger-is-nearer convention), then paint in that order so nearer polygons overwrite farther ones where they overlap.

**Knowns:** three overlapping squares at constant depths: A at $z = 0.2$, covering $(0,0)$ to $(5,4)$; B at $z = 0.5$, covering $(3,1)$ to $(8,5)$; C at $z = 0.8$, covering $(4,3)$ to $(9,7)$. Each overlaps the next, and all three meet in the patch $x$ from $4$ to $5$, $y$ from $3$ to $4$.

**Unknowns:** the paint order $=?$, and which square shows in each overlap $=?$

**Put in the values.** Depth table, sorted far to near:

| Paint order | Square | $z$ |
|---|---|---|
| 1 (first, farthest) | A | $0.2$ |
| 2 | B | $0.5$ |
| 3 (last, nearest) | C | $0.8$ |

Paint A, then B over it, then C over both. In the A∩B overlap B shows; in B∩C, C shows; in the triple overlap, C (painted last) shows. One sort, three paints, no per-pixel work — as long as a single depth per polygon is honest, which the next example breaks.

## Seeing worked example 3
<!-- bite: 7226c424-afb2-42a9-997b-592c29a6c607 -->

![Painter's algorithm with three overlapping squares: A at depth 0.2, B at 0.5 and C at 0.8 (larger nearer). The depth table on the right sorts them far to near, and painting A, then B, then C leaves each nearer square covering the farther ones](images/curves-24-painter-order.svg)

## Worked example 4: crossing polygons break the painter's order
<!-- bite: 5d2270b7-b936-47f9-8ef3-113c6ba8de72 -->

**Formula.** Compare depths **at the pixel**: painter's algorithm needs one order for whole polygons, so it can only be right if one polygon is nearer everywhere they overlap. Check the depth ranges first.

**Knowns:** polygon A slants in depth from $z_A = 0.8$ at its left edge ($x = 0$) to $z_A = 0.2$ at its right ($x = 7$), so $z_A(x) = 0.8 - \frac{0.6}{7}x$. Polygon B is flat at $z_B = 0.5$. They overlap across the whole row.

**Unknowns:** where is A nearer, where is B nearer, and does a painter order exist $=?$

**Put in the values.** Set the depths equal and solve:

$$0.8 - \tfrac{0.6}{7}x = 0.5 \;\Rightarrow\; \tfrac{0.6}{7}x = 0.3 \;\Rightarrow\; x = 3.5$$

So for $x < 3.5$, $z_A > 0.5$: **A is nearer** (at $x = 0$, $0.8$ against $0.5$). For $x > 3.5$, $z_A < 0.5$: **B is nearer** (at $x = 7$, $0.2$ against $0.5$). Paint A first and B covers A's left part wrongly; paint B first and A covers B's right part wrongly. **No whole-polygon order is correct** — the polygons must be split at $x = 3.5$ (the picture's red dashed line), or visibility decided per pixel by a z-buffer, which is worked example 1.

## Seeing worked example 4
<!-- bite: 937c1d6a-f876-4cdb-9889-9e10a74533ae -->

![Two crossing polygons: A slants from depth 0.8 on the left to 0.2 on the right, B is flat at 0.5. Left of x = 3.5 A is nearer (orange on top), right of it B is nearer (blue on top), and the depths are equal on the dashed line x = 3.5. No single painter order for the whole polygons is right](images/curves-24-painter-crossing.svg)

## How a BSP tree gives back-to-front order
<!-- bite: 9239af7e-c3f5-4040-827c-f003a2c1cc92 -->

Each node holds a splitting plane (usually a polygon's own plane). Polygons in front go in the front subtree, behind go in the back subtree, and polygons crossing the plane are split. To draw: **at each node, if the eye is in front of the plane, draw the back subtree, then the node's polygon, then the front subtree** (reverse if the eye is behind). The result is a correct painter's order for any viewpoint, with no per-frame sort.

## Warnock's four cases
<!-- bite: 36886430-a5e8-414e-957d-2b2f7f48f3a3 -->

For each area, every polygon is one of: **surrounding** (covers the whole area), **intersecting**, **contained**, or **disjoint**. The area is simple enough to draw directly if all polygons are disjoint (background), there is one intersecting or contained polygon, or there is a surrounding polygon in front of all others. Otherwise split into four and recurse.

## Common pitfalls
<!-- bite: f1b0be59-247b-41da-b396-dfcec5c99c8f -->

1. **Not stating the depth convention** — "nearer" is $z >$ in one and $z <$ in the other.
2. **Thinking back-face culling is enough** — it isn't, for multiple or concave objects.
3. **Getting the back-face sign backwards.** With $V$ pointing *into* the scene, back faces have $V \cdot N > 0$. (Some books use $V$ from the surface to the eye, which flips the sign — check which.)
4. **Calling the painter's algorithm image-space.** It sorts objects; it is object-space.

## Common pitfalls: sorting and clearing
<!-- bite: e0096166-935c-4a21-9a56-667e70d5f4cc -->

5. **Sorting crossing polygons by one depth each.** A slanted polygon has a depth *range*, and when it overlaps another polygon's range (worked example 4: A spans $0.2$–$0.8$ through B's flat $0.5$) no far-to-near order of whole polygons exists. Split the polygons at the crossing, or decide per pixel.
6. **Clearing the depth buffer to the wrong extreme for your convention.** Larger-is-nearer clears to $0$ (or below the farthest depth) and keeps $z >$ stored; smaller-is-nearer clears to the farthest value (or $+\infty$) and keeps $z <$. Clear to $0$ under the second convention and every real surface fails the test — the picture stays background.

## Limits: what each method cannot do
<!-- bite: 37c46973-0b74-441c-b559-d406fc9b1428 -->

- **Painter's algorithm needs an acyclic order.** Crossing polygons, and cycles of overlaps (A over B, B over C, C over A — the everyday picture at the top), have no valid painting order until the polygons are split. Sorting cost also grows with the polygon count.
- **The z-buffer decides visibility, not blending.** Transparent surfaces still need back-to-front drawing on top of it (a transparent pixel is a mix, not a winner), and its limited depth precision is what causes z-fighting between near-coincident surfaces.
- **Back-face culling is a pre-pass only.** It removes roughly half a closed solid's faces and nothing else: front faces of separate or concave objects still hide each other, and then a painter sort, BSP walk, or z-buffer has to finish the job.

## Check your understanding
<!-- bite: b8f10eeb-e605-4a03-8a25-ca36b19e4591 -->

Try each one before you open the answer.

1. <!-- q: mcq id="41cd393a" -->
   Which of these are image-space methods? Choose all that apply.

   - [x] Depth buffer
   - [x] Ray casting
   - [ ] Painter's algorithm
   - [ ] Back-face detection

   <details><summary>Answer</summary>

   Depth buffer and ray casting decide visibility per pixel. The painter's algorithm and back-face detection compare objects, so they are object-space.

   </details>

2. <!-- q: exact id="89d5a68a" answer="-0.5" accept="−0.5|-1/2|−1/2" tolerance="0.001" -->
   A plane has A = 2, B = −1, C = 4. Moving one pixel to the right, how much does z change?

   <details><summary>Answer</summary>

   By −A/C = −0.5. That one addition per pixel replaces recomputing z.

   </details>

3. <!-- q: mcq id="c56177c2" -->
   With "larger z = nearer" and the buffer cleared to 0, pixel (2, 7) gets green at z = 0.6 and then yellow at z = 0.25. What ends up in the frame buffer? And if yellow is drawn first?

   - [x] Green either way
   - [ ] Yellow, then green if the order is swapped
   - [ ] Whichever polygon was drawn last

   <details><summary>Answer</summary>

   Green either way. 0.6 is nearer than 0.25, and the z-buffer keeps the nearest surface at each pixel, so the drawing order doesn't matter.

   </details>

4. <!-- q: exact id="6194e3e8" answer="3" accept="three" -->
   A single cube is viewed from a general direction. How many of its six faces does back-face detection remove?

   <details><summary>Answer</summary>

   Three. And nothing else is needed: a single convex object's front faces never hide each other. Add a second object, or a concave shape, and it is no longer enough.

   </details>

5. <!-- q: gap id="d18a9e0e" answers="z-fighting|z fighting" -->
   Fill in the gap. Flicker where two surfaces are at almost the same depth, caused by limited depth precision, is called ___.

   <details><summary>Answer</summary>

   Z-fighting.

   </details>

6. <!-- q: open id="a00d29e8" -->
   Why can the z-buffer handle two polygons that pass through each other, when the painter's algorithm cannot without splitting?

   <details><summary>Answer</summary>

   It decides per pixel, so each pixel independently keeps whichever surface is nearer there; the painter's algorithm needs one order for whole polygons.

   </details>

## Check your understanding: worked problems
<!-- bite: eaae5587-a5e6-4b97-8687-7ab1500a9ec4 -->

Work each one out on paper first, then type your answer.

1. <!-- q: gap id="25f8fcf3" answers="-0.5|−0.5|-1/2;0.333333333333|1/3" sigfigs="2" -->
   Fill in the gaps. A plane has A = 3, B = 2, C = 6. Moving one pixel right changes z by ___, and moving one scan line down changes it by ___.

   <details><summary>Answer</summary>

   −A/C = −0.50, and +B/C ≈ 0.33.

   </details>

2. <!-- q: exact id="a7b2d4c1" answer="2764800" accept="2,764,800" -->
   A 1280 × 720 depth buffer stores 3 bytes per pixel. How many bytes does it need?

   <details><summary>Answer</summary>

   2,764,800 bytes. 1280 × 720 = 921,600 pixels, × 3.

   </details>

3. <!-- q: mcq id="35804392" -->
   The viewer looks down −z, so V = (0, 0, −1). A polygon's outward normal is N = (0, 0, −1). Is it a back face?

   - [x] Yes: V · N = 1 > 0
   - [ ] No: V · N = −1 < 0

   <details><summary>Answer</summary>

   Yes. $V \cdot N = (-1)(-1) = 1 > 0$, so the face points away from the viewer and is discarded (its $N_z < 0$).

   </details>

4. <!-- q: gap id="1306ed52" answers="B;C;A" -->
   Fill in the gaps. With larger z = nearer, three flat polygons have depths A = 0.8, B = 0.2 and C = 0.5. The painter's algorithm paints far to near in the order ___, ___, ___.

   <details><summary>Answer</summary>

   B, C, A. Farthest first: B (0.2), then C (0.5), then A (0.8) last, so A overwrites wherever it overlaps them.

   </details>

## Practice — independent task
<!-- bite: 2dacd889-25c2-4551-af27-d34dc074d8e1 -->

Write a tiny software z-buffer in Python: a 20 × 20 grid, two overlapping triangles at constant (different) depths, and the "larger = nearer" convention. Print the frame buffer as characters. **Done when** swapping the order you draw the triangles gives an identical picture, and switching to "smaller = nearer" (clear to $+\infty$, test `<`) also gives the same picture once you negate the depths.

## Before moving on
<!-- bite: 97a844aa-48b5-4040-a2b2-d8df2ddd7327 -->

You can now sort polygons far to near and say when no such order exists, run a z-buffer pixel by pixel in either depth convention, and cull back faces with one dot product — knowing what each of those methods still cannot do. **Next:** [[computer-graphics/checkpoint-3|Checkpoint 3: Curves and Visible Surfaces]], the 1-hour test on all of Part 1 ([[computer-graphics/01-introduction-to-computer-graphics|lesson 01]]–[[computer-graphics/24-visible-surface-detection|lesson 24]]), leaning on curves and visible surfaces. Then Part 2 opens with [[computer-graphics/25-how-rendering-works|note 25, How Rendering Works]]: the same visibility question, answered per pixel by rasterisation and per ray by ray tracing.

## Related
<!-- bite: 141dd939-59fb-4d84-9e1d-1ce3ca40efc4 -->
- [[computer-graphics/29-rasterisation|Rasterisation]] — the z-buffer on a GPU
- [[computer-graphics/33-ray-tracing-and-path-tracing|Ray Tracing]] — ray casting grown up
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: aeefad66-932c-41a9-b7f9-5ce83eb54ca1 -->

**Level:** Intermediate. **Covers:** Deciding which surfaces the viewer can actually see: object-space versus image-space methods, the depth buffer worked by hand (including the plane-equation increment), back-face detection, the painter's algorithm, BSP trees, the scan-line method, Warnock's area subdivision, and ray casting.

Part 1 of the course. [[computer-graphics/29-rasterisation|Note 29]] covers the z-buffer as modern GPUs run it (early-Z, depth pre-pass, transparency); [[computer-graphics/28-the-transform-pipeline|note 28]] covers depth precision. **This note is the full classical family of methods.**

Brought to standard on 2026-12-12: four formula-first worked examples, each pictured (a z-buffer row decided pixel by pixel, winner flipping mid-row; the back-face test on three normals; painter's algorithm sorted far to near on three overlapping squares; crossing polygons with no valid painter order, split at $x = 3.5$), with pictures asserted in `scripts/diagrams/cg_more_examples.py` (`curves_lesson_24()`); quiz from 9 to 10 questions; pitfalls from 4 to 6; a limits bite; and the hand-off now names Checkpoint 3 before Part 2.
