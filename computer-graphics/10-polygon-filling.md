---
id: 9a7f0e3c-2fd3-49d2-8dd8-b4fef6b8ee75
---

# Polygon Filling

Filling a polygon means colouring every pixel inside its outline.

## Before you start
<!-- bite: e8e9d815-51ec-40d2-93d1-b8cff965d7c9 -->

You have drawn lines ([[computer-graphics/05-line-drawing-and-antialiasing-3|note 05]]) and circles ([[computer-graphics/09-circle-drawing|note 09]]) as outlines, and you can find where a line crosses a horizontal line from its slope.

**After this note you will be able to:**
1. Fill a polygon with the scan-line algorithm, handling vertices correctly.
2. Speed the scan-line fill up with an edge table.
3. Choose between flood fill and boundary fill, and between 4- and 8-connected.

## What polygon filling is
<!-- bite: 437d646b-f9df-49ad-8d87-7e959839bf1d -->

Polygon filling is colouring in the inside of a shape once its outline is drawn. Every coloured shape in a drawing program, and every "paint bucket" click, is a fill. There are two ways to do it, and this lesson works through both.

Next: an everyday picture, then the words you need.

## Think of it like this
<!-- bite: cc0ba4a1-2448-4b8c-8212-b7dd5d46b8ed -->

Filling is colouring in. Either you go row by row like a printer, colouring between the points where the row crosses the outline (scan-line), or you drop a tin of paint inside and let it spread until it hits the edge (seed fill).

**Where the analogy stops working.** Paint that spreads diagonally can squeeze through a gap where two outline pixels only touch at a corner. Real paint wouldn't; an 8-connected fill does.

## Terms used in filling
<!-- bite: 09f5fba2-1ed0-43e8-ad24-4fc5e1a5e38c -->

1. **Scan line**: This is one horizontal row of pixels, at a fixed $y$.
2. **Edge table**: This is a list of a polygon's edges, each stored with its top $y$, its $x$ at the bottom, and its inverse slope $dx/dy$.
3. **Active edge table**: This is the subset of edges that cross the current scan line.
4. **Seed**: This is the one pixel inside the region from which a flood or boundary fill starts.
5. **4-connected**: This describes moving to the four neighbours up, down, left and right.
6. **8-connected**: This describes moving to those four plus the four diagonal neighbours.

## 1. Two ways to fill
<!-- bite: cf784cbf-df4d-47dd-9800-9e2780ef5699 -->

**Filling a polygon means colouring every pixel inside it.** Two families:

- **Scan-line fill** works from the edges, one horizontal line at a time.
- **Seed fill** (flood fill and boundary fill) starts from one inside pixel and spreads outwards.

## 2. The scan-line algorithm
<!-- bite: c523f024-1ba8-4a2e-8677-68209c3c2ea9 -->

For each scan line $y$ from the polygon's lowest to highest point:

1. Find where the scan line crosses the polygon's edges.
2. Sort the crossings by $x$.
3. **Pair them up — 1st with 2nd, 3rd with 4th — and fill between each pair.** This is the **odd–even rule**: inside between crossings 1 and 2, outside between 2 and 3, inside between 3 and 4.

## Scan-line algorithm: details that matter
<!-- bite: b4f28f6b-1a50-4e4e-8d3c-d017ab6edcab -->

1. **Horizontal edges are ignored.** The edges next to them cover those pixels.
2. **Shared vertices.** A vertex shared by two edges would be counted twice. If the two edges lie on *opposite* sides of the scan line (the outline passes through), count it once. If both lie on the *same* side (a peak or valley), count it twice or not at all. **The common trick: include an edge's lower end, exclude its upper end** — this handles both cases automatically.
3. **Coherence for speed.** Keep an **edge table** with each edge's top $y$, its $x$ at the bottom, and its inverse slope $dx/dy$. On the next scan line, an edge's crossing moves by exactly its inverse slope, **so you add it instead of recomputing.** The edges crossing the current line form the **active edge table**.

## Scan-line worked: a triangle
<!-- bite: 83a7b8e9-052a-4fa4-a4aa-0486479c191d -->

**Worked — triangle $(2,2)$, $(10,2)$, $(6,8)$, scan line $y = 3$:**
- Left edge: $dx/dy = (6 - 2)/(8 - 2) = 0.667$, so it crosses at $x = 2 + 0.667 = 2.67$.
- Right edge: $dx/dy = (6 - 10)/(8 - 2) = -0.667$, so $x = 10 - 0.667 = 9.33$.
- **Fill pixels $x = 3$ to $9$.** (The bottom edge $y = 2$ is horizontal, so it is ignored.)

As a picture:

![Triangle (2,2), (10,2), (6,8) with scan line y = 3 crossing its edges at x = 2.67 and x = 9.33; pixels 3 to 9 on that row are filled.](images/scanline-triangle.svg)

## Edge table worked: a whole triangle
<!-- bite: 57c99311-0cdf-4a1a-811c-37ecc67c4656 -->

Fill every row of the triangle $A(2, 1)$, $B(10, 3)$, $C(4, 9)$. No edge is horizontal, so all three go in the edge table.

**Formula.** Each edge is kept from its lower end $y_{\min}$ up to, but not including, its upper end $y_{\max}$. Its slope step is $\dfrac{dx}{dy} = \dfrac{x_{\text{top}} - x_{\text{bottom}}}{y_{\text{top}} - y_{\text{bottom}}}$.

| Edge | $y_{\min}$ | $x$ at $y_{\min}$ | $y_{\max}$ (left out) | $dx/dy$ |
|---|---|---|---|---|
| AB | 1 | 2 | 3 | $8/2 = 4$ |
| BC | 3 | 10 | 9 | $-6/6 = -1$ |
| CA | 1 | 2 | 9 | $2/8 = 0.25$ |

**Unknowns:** the crossings on every row $= ?$, then the pixels $= ?$

## Edge table worked: row by row
<!-- bite: c3c01597-bf46-465c-be8c-e63b7504fc93 -->

**Formula.** Next crossing: $x_{\text{new}} = x + \dfrac{dx}{dy}$. Fill from the left crossing rounded **up** to the right crossing rounded **down**.

| $y$ | Active edges | Crossings | Fill $x$ |
|---|---|---|---|
| 1 | AB, CA | 2, 2 | 2 to 2 |
| 2 | AB, CA | 2 + 0.25 = 2.25, 2 + 4 = 6 | 3 to 6 |
| 3 | CA, BC | 2.25 + 0.25 = 2.5, 10 | 3 to 10 |
| 4 | CA, BC | 2.75, 10 − 1 = 9 | 3 to 9 |
| 5 | CA, BC | 3, 8 | 3 to 8 |
| 6 | CA, BC | 3.25, 7 | 4 to 7 |
| 7 | CA, BC | 3.5, 6 | 4 to 6 |
| 8 | CA, BC | 3.75, 5 | 4 to 5 |
| 9 | none | | |

**Total:** $1 + 4 + 8 + 7 + 6 + 4 + 3 + 2 = 35$ pixels.

## What happened at B and at the top
<!-- bite: 6a425f44-bbd1-4483-8db7-360feb0ff8ce -->

**At B (y = 3).** AB reaches its upper end, so it leaves the active edge table. BC starts at its lower end, so it joins. The outline passes *through* B, and B is counted once, by BC alone. That is the lower-end-in, upper-end-out rule doing its job.

**At C (y = 9).** C is the upper end of both BC and CA, so both have left. Row 9 has no crossings and nothing is filled. Leaving the top out is deliberate: a shape sitting on top of this one fills that row, so the shared edge is never painted twice.

## Seeing the edge table at work
<!-- bite: b57810f8-c5c1-4742-8944-e666ed6406e5 -->

Each orange number pair is one row's two crossings. Every step up adds the edge's $dx/dy$: CA's crossing creeps right by 0.25 a row, BC's drops back by 1.

![Scan-line fill of the triangle A(2,1), B(10,3), C(4,9): 35 pixels. Each row lists its crossings: 2, 2; 2.25, 6; 2.5, 10; 2.75, 9; 3, 8; 3.25, 7; 3.5, 6; 3.75, 5; none at the top. Row 3, where AB leaves and BC joins, is drawn lighter.](images/scanline-edge-table-triangle.svg)

## Concave worked: a notch with a valley
<!-- bite: c1bbf4f6-8010-4434-85aa-8b2572ff8a65 -->

Fill the notch $(1, 1)$, $(11, 1)$, $(11, 8)$, $(6, 4)$, $(1, 8)$. The bottom edge is horizontal, so it is ignored.

| Edge | $y_{\min}$ | $x$ at $y_{\min}$ | $y_{\max}$ | $dx/dy$ |
|---|---|---|---|---|
| right side | 1 | 11 | 8 | 0 |
| $(6,4)$ up to $(11,8)$ | 4 | 6 | 8 | $5/4 = 1.25$ |
| $(6,4)$ up to $(1,8)$ | 4 | 6 | 8 | $-5/4 = -1.25$ |
| left side | 1 | 1 | 8 | 0 |

**Unknown:** the spans on each row $= ?$

The valley $(6, 4)$ is the **lower end of two edges**, so on row 4 it is counted twice.

## Concave worked: row by row
<!-- bite: 0404c7e5-3902-46e0-a326-3781fbc3b7d3 -->

| $y$ | Crossings, sorted | Pairs | Fill $x$ |
|---|---|---|---|
| 1 to 3 | 1, 11 | (1, 11) | 1 to 11 |
| 4 | 1, 6, 6, 11 | (1, 6), (6, 11) | 1 to 11 |
| 5 | 1, 6 − 1.25 = 4.75, 6 + 1.25 = 7.25, 11 | (1, 4.75), (7.25, 11) | 1 to 4, 8 to 11 |
| 6 | 1, 3.5, 8.5, 11 | (1, 3.5), (8.5, 11) | 1 to 3, 9 to 11 |
| 7 | 1, 2.25, 9.75, 11 | (1, 2.25), (9.75, 11) | 1 to 2, 10 to 11 |
| 8 | none (all upper ends) | | |

**Total:** $3 \times 11 + 11 + 8 + 6 + 4 = 62$ pixels.

## What if the valley is counted once?
<!-- bite: c2d98411-7683-43c1-9525-79526ecc8431 -->

Row 4 would have the crossings 1, 6, 11: three of them. Pairing fills 1 to 6, and 11 is left with no partner, so pixels 7 to 10 stay empty. An odd number of crossings on a row always means a vertex was miscounted.

## Seeing the notch fill
<!-- bite: 61e01dae-8bd2-43df-b78f-9f9c67b68a8d -->

Above the valley every row has four crossings and two spans. The gap between the spans is the notch.

![Scan-line fill of the concave notch (1,1) (11,1) (11,8) (6,4) (1,8): 62 pixels. Crossings per row: 1, 11 for rows 1 to 3; 1, 6, 6, 11 at the valley row 4; 1, 4.75, 7.25, 11; 1, 3.5, 8.5, 11; 1, 2.25, 9.75, 11; none on row 8.](images/scanline-concave-notch.svg)

## 3. Flood fill
<!-- bite: da2c0f45-8f6e-49ef-86b0-a789f27f037b -->

**Replace every connected pixel of the old (interior) colour with the new colour, starting from a seed.** It stops wherever the colour is not the old colour. **Use it when the region has no single-colour boundary** — recolouring an area of an image.

```text
flood_fill(x, y, old, new):      # needs old != new, or it never ends
    if getpixel(x, y) != old: return
    setpixel(x, y, new)
    flood_fill(x + 1, y, old, new)
    flood_fill(x - 1, y, old, new)
    flood_fill(x, y + 1, old, new)
    flood_fill(x, y - 1, old, new)
```

## 4. Boundary fill
<!-- bite: 29b77fbd-6352-4496-84ee-3b99bb8a7ce0 -->

**Start from a seed inside and fill until you reach the boundary colour.** The boundary must be a single colour.

```text
boundary_fill(x, y, fill, boundary):
    c = getpixel(x, y)
    if c != boundary and c != fill:
        setpixel(x, y, fill)
        boundary_fill(x + 1, y, fill, boundary)
        boundary_fill(x - 1, y, fill, boundary)
        boundary_fill(x, y + 1, fill, boundary)
        boundary_fill(x, y - 1, fill, boundary)
```

| | Flood fill | Boundary fill |
|---|---|---|
| Stops when | Colour is no longer the old interior colour | Colour is the boundary colour |
| Needs | A region of one interior colour | An outline of one boundary colour |
| Typical use | Recolouring part of an image | Filling a drawn shape |

## 5. 4-connected versus 8-connected
<!-- bite: af51ec93-1028-42b2-91af-631094e1263f -->

**This is which neighbours the fill spreads to** — what "4-connected polygons, 8-connected polygons" in class notes means.

**The key difference is leaking.** A boundary drawn as a diagonal line has pixels that touch only at corners:

```text
 . . . # .        A 4-connected fill cannot step diagonally,
 . . # . .        so it stays on its side of this line.
 . # . . .        An 8-connected fill steps through the
 # . . . .        corner gaps and leaks out.
```

- **A 4-connected fill is safe with an 8-connected boundary.**
- **An 8-connected fill needs a 4-connected boundary** (no diagonal gaps). It is useful for thin shapes a 4-connected fill would miss.

> **The recursive versions overflow the stack on large regions** — a 1000 × 1000 region is a million nested calls. In practice use an explicit stack or queue, or fill whole horizontal runs at once (a **span fill**).

## Seeing 4- and 8-connected
<!-- bite: cbfc05d7-52f0-4f56-8a30-0a9637fb8072 -->

Left and middle: the neighbours each kind of fill spreads to from the dark pixel. Right: a boundary drawn as a diagonal line touches only at corners, so an 8-connected fill slips through the gaps (red).

![Three panels: the four up-down-left-right neighbours of a pixel, the eight neighbours including diagonals, and a diagonal boundary where an 8-connected fill leaks through the corner gaps.](images/fill-4-vs-8-connected.svg)

## Seed fill worked: a diamond outline
<!-- bite: 04c238ee-7d28-47b1-a85c-a1eb66e53701 -->

A 7 × 7 canvas holds a diamond outline: every pixel with $|x - 3| + |y - 3| = 3$. Boundary fill from the seed $(3, 3)$. The canvas edge stops the fill too.

**Formula.** Inside the outline: $|x - 3| + |y - 3| \le 2$. Outside it: $|x - 3| + |y - 3| \ge 4$.

**Knowns:** canvas $7 \times 7 = 49$ pixels, boundary $4 \times 3 = 12$ pixels. **Unknowns:** pixels filled 4-connected $= ?$ and 8-connected $= ?$

## Seed fill worked: counting
<!-- bite: b5bd291f-c8fa-46a7-85da-e1db33eb5aad -->

**Inside.** Row by row from $y = 1$ to $y = 5$: $1 + 3 + 5 + 3 + 1 = 13$ pixels.

**Outside.** $49 - 12 - 13 = 24$ pixels, six in each corner.

**4-connected:** the fill cannot step diagonally, and every straight step out of the inside hits the boundary. **It fills 13.**

**8-connected:** from $(3, 1)$ it steps diagonally to $(2, 0)$, between the boundary pixels $(2, 1)$ and $(3, 0)$. The same happens at all four corners. **It fills $13 + 24 = 37$.**

## Seeing the diamond fills
<!-- bite: 98864f75-0301-42c9-9f6d-02257bfca22e -->

Same outline, same seed. Only the neighbours differ, and the 8-connected fill paints the whole canvas except the outline.

![Boundary fill inside the diamond |x − 3| + |y − 3| = 3 on a 7 by 7 canvas from the seed (3, 3). Left, 4-connected: the 13 pixels inside. Right, 8-connected: 37 pixels, the 13 inside plus all 24 outside, leaked through the corner gaps.](images/fill-diamond-4-vs-8.svg)

## Common pitfalls
<!-- bite: 95f8a95e-90c7-4575-b3ca-85f168ee7fa6 -->

1. **Counting every shared vertex twice** in scan-line fill — peaks then break the odd–even pairing.
2. **Flood fill with old == new** never terminates.
3. **Recursive fill on a big region** — stack overflow.
4. **An 8-connected fill inside a diagonal outline** — it leaks out through the corner gaps.
5. **Rounding the left crossing down.** A crossing at 2.25 rounded down colours pixel 2, which is outside. Round the left crossing up and the right one down.
6. **Keeping an edge on its top row.** Leave each edge out at its upper end. Then a pass-through vertex like B counts once and a peak counts zero times, without any special case.
7. **Expecting the top row to be filled.** With upper ends left out, the row through the highest vertex is empty. That is on purpose: a shape above fills it.

## Check your understanding
<!-- bite: 7edaf3c5-a2f8-4d1d-b5fa-405ce190b392 -->

Try each one before you open the answer.

1. <!-- q: gap id="c134ce8f" answers="1;7" -->
   Fill in the gaps. Triangle (0, 0), (9, 0), (3, 6), scan line y = 2. Work out where the line crosses the two slanted edges, then fill between them: pixels x = ___ to x = ___.

   <details><summary>Answer</summary>

   1 to 7. The left edge has dx/dy = 3/6 = 0.5, so x = 0 + 2 × 0.5 = 1. The right edge has dx/dy = −6/6 = −1, so x = 9 − 2 = 7. The bottom edge y = 0 is horizontal and ignored.

   </details>

2. <!-- q: mcq id="9c5a65a5" -->
   You fill inside a circle drawn with an 8-connected outline using an 8-connected flood fill. What might happen?

   - [ ] Nothing, it fills perfectly
   - [x] It leaks through the corner gaps of the diagonal parts and fills the outside
   - [ ] It fills only the outline

   <details><summary>Answer</summary>

   It can leak through the corner gaps of the diagonal parts of the outline and fill the outside. A 4-connected fill is safe with an 8-connected boundary.

   </details>

3. <!-- q: open id="b6ce134d" -->
   A scan line passes exactly through a vertex where the outline goes up then down (a peak). How should that crossing be counted, and what goes wrong if you count it once?

   <details><summary>Answer</summary>

   Twice (or zero times). Counting once leaves an odd number of crossings, so the pairing shifts and the span outside the shape gets filled.

   </details>

4. <!-- q: mcq id="7d3e91a4" -->
   You want to turn a blue sky in a photo orange. The sky has no outline drawn round it; it is just a patch of blue pixels. Which fill fits?

   - [x] Flood fill, replacing the blue starting from a seed in the sky
   - [ ] Boundary fill, stopping at the boundary colour
   - [ ] Scan-line fill from the sky's edge table

   <details><summary>Answer</summary>

   Flood fill. It stops wherever the colour is no longer the old colour (blue), so it needs no outline. Boundary fill needs an outline of one colour, and scan-line fill needs the polygon's edges.

   </details>

5. <!-- q: mcq id="c41f08b2" -->
   Which of these pixels is NOT a 4-connected neighbour of the pixel (5, 5)?

   - [ ] (5, 6)
   - [ ] (4, 5)
   - [x] (6, 6)

   <details><summary>Answer</summary>

   (6, 6). It touches (5, 5) only at a corner, so it is a diagonal neighbour: 8-connected, not 4-connected. The 4-connected neighbours are (5, 6), (5, 4), (4, 5) and (6, 5).

   </details>

6. <!-- q: gap id="f6d17fd9" answers="2;6" -->
   Fill in the gaps. Triangle (0, 0), (8, 0), (4, 8), scan line y = 4. The scan-line fill colours pixels x = ___ to x = ___.

   <details><summary>Answer</summary>

   2 to 6. The left edge has dx/dy = 0.5, so it crosses at x = 0 + 4 × 0.5 = 2. The right edge has dx/dy = −0.5, so x = 8 − 2 = 6.

   </details>

7. <!-- q: gap id="5be0c7d2" answers="5;3;2;7" -->
   Fill in the gaps. A polygon edge runs from (3, 2) to (9, 5). Its edge-table entry has a top y of ___, x at the bottom = ___ and dx/dy = ___. On scan line y = 4 it crosses at x = ___.

   <details><summary>Answer</summary>

   The top y is 5 and x at the bottom is 3, because (3, 2) is the lower end. dx/dy = (9 − 3)/(5 − 2) = 6/3 = 2. At y = 4 the crossing is 3 + (4 − 2) × 2 = 7.

   </details>

8. <!-- q: exact id="e81a46f3" answer="4.75" -->
   An active edge crosses scan line y = 4 at x = 5.5. Its inverse slope dx/dy is −0.75. Where does it cross scan line y = 5?

   <details><summary>Answer</summary>

   4.75. Moving up one row adds dx/dy to the crossing: 5.5 + (−0.75) = 4.75. No need to recompute from the edge's end points.

   </details>

9. <!-- q: exact id="0d93b27a" answer="6" accept="six" -->
   A scan line crosses a concave polygon at x = 2, 4.5, 7.2 and 10 (already sorted). How many pixels on that row does the scan-line fill colour?

   <details><summary>Answer</summary>

   6. Pair 1st with 2nd and 3rd with 4th. The first pair fills 2 to 4 (4.5 rounded down): 3 pixels. The second fills 8 (7.2 rounded up) to 10: 3 pixels. 3 + 3 = 6.

   </details>

10. <!-- q: gap id="9f2c64e1" answers="5;17" -->
    Fill in the gaps. A 5 × 5 canvas (x and y from 0 to 4) has a diamond outline: every pixel with |x − 2| + |y − 2| = 2. A boundary fill starts at (2, 2) and also stops at the canvas edge. A 4-connected fill colours ___ pixels and an 8-connected fill colours ___.

    <details><summary>Answer</summary>

    5 and 17. The outline is 4 × 2 = 8 pixels. Inside it, |x − 2| + |y − 2| ≤ 1, is 1 + 3 + 1 = 5 pixels, and a 4-connected fill stays there. Outside is 25 − 8 − 5 = 12 pixels. The 8-connected fill slips diagonally through the corner gaps, from (2, 1) to (1, 0) for one, so it fills 5 + 12 = 17.

    </details>

## Practice — independent task
<!-- bite: 9dd24df8-f696-4eb2-93fe-1759f66e0dcd -->

Write `scanline_fill(vertices)` returning the set of filled pixels, using an edge table and the lower-end-included rule. **Done when** the triangle $(2,2)$, $(10,2)$, $(6,8)$ fills $x = 3$ to $9$ on $y = 3$, and a concave "W" shape fills correctly through its valleys.

## Before moving on
<!-- bite: abc80d17-48b0-4dbb-823e-47558696b0cb -->

You can fill a polygon row by row with the scan-line algorithm, pick between flood and boundary fill, and say when an 8-connected fill leaks. **Next:** [[computer-graphics/11-vectors-in-graphics-1|Vectors in Graphics 1: Points, Directions and w]]. So far every shape has been pixels worked out one at a time. To move, cut and bend whole shapes, graphics stores their corners as vectors. Read [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|maths Vectors 1]]–[[mathematics/04-linear-algebra/02-vectors/03-vectors-3|3]] first if vectors are new to you.

## Related
<!-- bite: 6122bc58-9981-451b-9c8a-0f5b29558fdc -->
- [[computer-graphics/09-circle-drawing|Circle Drawing]] — the lesson before, which this one used to share
- [[computer-graphics/29-rasterisation|Rasterisation]] — the modern triangle-coverage approach (edge functions) that replaced scan-line fill in hardware
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: 5612ad58-c4cd-4dc6-a6b8-d1a4f3b8d98e -->

**Level:** Intermediate. **Covers:** Colouring the inside of shapes: scan-line fill with edge tables and the vertex rule, flood fill, boundary fill, and 4- versus 8-connectivity. Worked: one scan line of a triangle; a whole triangle row by row from its edge table (an edge swap at a pass-through vertex, an empty top row); a concave notch with a valley counted twice; a 4- and 8-connected boundary fill of a diamond (13 against 37 pixels).

**Checked:** the three newer worked examples are asserted before their pictures are drawn by `scripts/diagrams/cg_more_examples.py` (every crossing in exact fractions, every span, the 35 and 62 pixel totals, every filled pixel inside the shape, and both seed-fill counts). The quiz answers were checked with the same code.

Part 1 of the course. It was the second half of the old "Circles and Polygon Filling" lesson, split so each fits one sitting.
