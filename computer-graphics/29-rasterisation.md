---
id: 3303b4e3-a51c-4382-b559-1cc94fc3d3c6
---

# Rasterisation

**Rasterisation is turning shapes, almost always triangles, into the coloured pixels you see on the screen.**

## Before you start
<!-- bite: 9b30a314-6424-4ffa-8a59-b1f397743ff3 -->

You have rasterised before, one shape at a time: lines by DDA and Bresenham ([[computer-graphics/03-line-drawing-and-antialiasing-1|lessons 03–08]]), circles and filled polygons by scan-line ([[computer-graphics/10-polygon-filling|lesson 10]]). [[computer-graphics/28-the-transform-pipeline|Lesson 28]] handed you triangles whose corners are already on the screen ([[computer-graphics/28-the-transform-pipeline|lesson 28]]), and [[computer-graphics/24-visible-surface-detection|lesson 24]]'s question — which surface is in front — returns here as the depth test you will run per pixel. The dot product in [[computer-graphics/13-vectors-in-graphics-3|lesson 13]] is the cross product behind the edge test, in disguise.

**After this lesson you will be able to:**
1. Test pixel centres against a triangle's three edge functions, including a centre exactly on an edge.
2. Turn edge values into barycentric weights and interpolate a colour by hand.
3. Correct an interpolation for perspective, and run the z-buffer test step by step.
4. Blend two transparent colours in a stated order and show why the order changes the result.

## What rasterisation is
<!-- bite: 74c62e87-05fa-4c95-a9c0-7b8f73269e5a -->

[[computer-graphics/28-the-transform-pipeline|Lesson 28]] left every triangle's corners at screen positions. Who fills in the pixels between them? The rasteriser does. Nearly every 3D game and app draws its pictures this way, many times every second.

You have done this already. DDA and Bresenham ([[computer-graphics/03-line-drawing-and-antialiasing-1|notes 03–08]]) rasterise lines, and the midpoint circle and scan-line fill ([[computer-graphics/09-circle-drawing|notes 09]]–[[computer-graphics/10-polygon-filling|10]]) rasterise circles and polygons. Each one answers the same question: which pixels does this shape cover? A GPU asks that question for triangles, millions of times a frame. What is new in this lesson is how it answers fast: edge functions, barycentric weights and the depth test.

Next: why triangles.

## Think of it like this
<!-- bite: 342fb76a-f695-4f3b-a604-19bcf8e4a388 -->

Colouring in a triangle with crayons: you do not calculate the whole shape at once, you move along each row and colour the squares that fall inside the outline, judging by which side of each edge the square's centre sits. Rasterisation is that colouring-in, mechanised to millions of triangles a frame — with one extra job a crayon never had: remembering, per square, how far away the colour came from.

**Where the analogy stops working.** A crayon stroke is judged by eye at the edge. The hardware test is three sign checks per pixel centre, stepped by addition, and a centre exactly on an edge is a deliberate, arbitrary rule — get it inconsistent between two neighbouring triangles and a seam of gaps or double-drawn pixels appears.

## Terms used in rasterisation
<!-- bite: 48434550-72aa-4dc2-84ed-2686437cd051 -->

1. **Rasterisation**: This is turning a shape — almost always a triangle already projected to the screen — into the set of pixel centres it covers, with a colour for each.
2. **Fragment**: This is one covered pixel together with everything interpolated to it: colour attributes, depth, texture coordinates. A fragment is a *candidate* pixel; the depth test decides whether it becomes one.
3. **Edge function**: This is the 2D cross product of an edge with the vector from the edge's start to a test point. Its sign says which side of the edge the point is on; a point inside a triangle passes all three.
4. **Barycentric coordinates**: These are three weights $\lambda_0, \lambda_1, \lambda_2$, summing to 1, saying how much each corner contributes to a point inside the triangle. The weight for a corner is the area of the sub-triangle opposite it, over the whole area.

## Terms used in rasterisation: depth and blending
<!-- bite: d954bfa6-e388-403c-8a29-400a81d7fba3 -->

5. **Attribute**: This is any per-vertex quantity carried across the triangle and interpolated per fragment — colour, normal, texture coordinates, depth.
6. **Z-buffer (depth buffer)**: This is a per-pixel store of the nearest depth seen so far. A fragment replaces itself only if it is nearer than the stored depth.
7. **Blending**: This is compositing a transparent fragment over what is already drawn, $C = \alpha_{\text{src}} C_{\text{src}} + (1 - \alpha_{\text{src}}) C_{\text{dst}}$. Because the formula is not commutative, transparent fragments must arrive back-to-front.
8. **Early-Z**: This is testing depth before running the fragment shader, so hidden fragments cost nothing. Writing depth or using `discard` in the shader disables it.

## Why triangles
<!-- bite: cd5da7cd-2ccd-4e68-b2c3-6a7fe3857b2c -->

**Everything is triangles**, and the reasons are all practical:

**Always planar.** Three points define a plane; four might not.

**Always convex.** No self-intersection, no ambiguous interior.

**Simple interpolation** — barycentric coordinates work directly.

**Any polygon decomposes into triangles**, and any surface approximates as a mesh.

**So hardware only has to do one thing well**, and it does.

## Finding covered pixels
<!-- bite: aada3ed4-bfb7-441f-8de6-ace2f36f4597 -->

**The naive approach — compute the triangle's bounding box, test every pixel inside it.**

**The test uses edge functions.** For an edge from $\mathbf{a}$ to $\mathbf{b}$ and a point $\mathbf{p}$:

$$E(\mathbf{p}) = (\mathbf{b}_x - \mathbf{a}_x)(\mathbf{p}_y - \mathbf{a}_y) - (\mathbf{b}_y - \mathbf{a}_y)(\mathbf{p}_x - \mathbf{a}_x)$$

**That's the 2D cross product — its sign tells you which side of the line $\mathbf{p}$ is on.**

> **A point is inside the triangle iff all three edge functions have the same sign.** Three cross products, three sign checks. **That's the entire coverage test.**
>
> **And it's incremental:** $E$ is linear, so stepping one pixel right adds a constant. **The inner loop is three additions and three sign tests** — which is why this maps so beautifully to hardware, and why Pineda's 1988 formulation replaced scanline algorithms ([[computer-graphics/10-polygon-filling|note 10]] works the scan-line polygon fill by hand, and [[computer-graphics/03-line-drawing-and-antialiasing-1|notes 03–08]] the line algorithms that came before).

## Seeing the edge functions
<!-- bite: 43de87b0-f36b-43bc-bb28-e7c49742b340 -->

![Rasterising the triangle (1, 1), (9, 3), (4, 8) with edge functions. A pixel is covered when its centre gives a positive or zero value for all three edges. The pixel centred at (4.5, 4.5) gives 21, 15 and 14, all positive, so it is inside. The centre (7.5, 6.5) gives 31, -10 and 29: the second edge is negative, so it is outside. 28 pixel centres are inside, close to the triangle's area of 25](images/sweep-edge-functions.svg)

The three edge functions at two pixel centres. $(4.5, 4.5)$ gives 21, 15 and 14, all positive, so it is covered. $(7.5, 6.5)$ gives $-10$ on the edge from $(9, 3)$ to $(4, 8)$, so it is not. 28 pixel centres pass, close to the triangle's area of 25.

## Worked example 1: filling a triangle by hand
<!-- bite: 5ccc9ac2-1c7b-4f78-b2c5-4caa48b737f4 -->

**Formula.** For each edge $\mathbf{a} \to \mathbf{b}$: $E(\mathbf{p}) = (b_x - a_x)(p_y - a_y) - (b_y - a_y)(p_x - a_x)$. A pixel centre $\mathbf{p}$ is covered when all three $E$ values are zero or positive (winding dependent — this triangle is listed so the interior is positive).

**Knowns:** triangle $A(0,0)$, $B(6,0)$, $C(0,6)$, edges $AB$, $BC$, $CA$ in that order. Three pixel centres: $(0.5, 0.5)$, $(5.5, 0.5)$, $(5.5, 1.5)$.

**Unknowns:** the three edge values at each centre $=?$; covered or not $=?$; total covered centres in the $6 \times 6$ block $=?$

![Filling the triangle (0, 0), (6, 0), (0, 6) by edge functions. A pixel centre is covered when all three edge values are zero or positive. Centre (0.5, 0.5) gives 3, 30, 3: inside. Centre (5.5, 0.5) gives 3, 0, 33: the middle edge is exactly 0, the centre lies on the hypotenuse, and zero counts as covered. Centre (5.5, 1.5) gives 9, -6, 33: outside. 21 pixel centres pass, close to the triangle area of 18](images/part2-raster-edge-fill.svg)

## Worked example 1 continued: the centre exactly on the edge
<!-- bite: 8206da63-5ed4-4487-8d87-f3f4358e291f -->

**Put in the values.** Edge $AB$ is horizontal: $E_{AB}(\mathbf{p}) = 6p_y$. Edge $BC$: $E_{BC}(\mathbf{p}) = -6(p_y) - 6(p_x - 6) = 36 - 6(p_x + p_y)$. Edge $CA$: $E_{CA}(\mathbf{p}) = 6p_x$.

| Centre | $E_{AB} = 6p_y$ | $E_{BC} = 36 - 6(p_x+p_y)$ | $E_{CA} = 6p_x$ | Verdict |
|---|---|---|---|---|
| $(0.5, 0.5)$ | $\mathbf{3}$ | $\mathbf{30}$ | $\mathbf{3}$ | all positive: **covered** |
| $(5.5, 0.5)$ | $\mathbf{3}$ | $\mathbf{0}$ | $\mathbf{33}$ | zero counts: **covered, on the edge** |
| $(5.5, 1.5)$ | $\mathbf{9}$ | $\mathbf{-6}$ | $\mathbf{33}$ | one negative: **outside** |

The middle centre is the case to remember: $p_x + p_y = 6$ is exactly the hypotenuse line $x + y = 6$, so $E_{BC} = 0$. Treating zero as outside instead would drop every on-edge centre — here $(5.5, 0.5)$, $(0.5, 5.5)$ and three more along the diagonal — and leave seams between triangles that share an edge.

Count the whole $6 \times 6$ block: centres $(i + 0.5, j + 0.5)$ pass when $i + j + 1 \le 6$, i.e. $i + j \le 5$: $6 + 5 + 4 + 3 + 2 + 1 = \mathbf{21}$ pixels. The triangle's area is $\frac{1}{2} \times 6 \times 6 = 18$, so $21$ covered centres for an area of $18$ — close, with the surplus living exactly on those zero-edge centres.

## How real hardware finds covered pixels
<!-- bite: 02af848c-7d24-4834-a679-cc1bea7242e0 -->

**Real hardware refines this:** tile-based traversal (test 8×8 blocks before individual pixels), hierarchical rejection, and **fragments processed in 2×2 quads** — because screen-space derivatives for texture filtering need neighbouring pixels. **That quad requirement is why a thin triangle wastes up to 75% of the shading work**, and it's a real cost of highly tessellated geometry.

## Barycentric coordinates
<!-- bite: bac1d020-90a4-478e-be27-cd8072fd8960 -->

**The edge functions give you interpolation for free.**

$$\mathbf{p} = \lambda_0\mathbf{v}_0 + \lambda_1\mathbf{v}_1 + \lambda_2\mathbf{v}_2, \qquad \lambda_0+\lambda_1+\lambda_2 = 1$$

**The $\lambda$ values are the normalised edge functions** — the areas of the sub-triangles.

**Interpolate any per-vertex attribute** — colour, normal, texture coordinates, anything:

$$\text{attr}(\mathbf{p}) = \lambda_0 a_0 + \lambda_1 a_1 + \lambda_2 a_2$$

## Seeing barycentric weights
<!-- bite: 6da40356-b3f1-45e7-b6d4-bf927c72dbc0 -->

Point P splits the triangle into three smaller ones. Each corner’s weight is the area of the triangle opposite it, divided by the whole. The nearer P is to a corner, the bigger that corner’s weight.

![A triangle with a point P inside, splitting it into three shaded triangles; the weights are 0.33 for A, 0.30 for B and 0.37 for C, each the area opposite that corner over the whole area.](images/barycentric-weights.svg)

## Worked example 2: interpolating a colour at one pixel
<!-- bite: 61994a25-000a-447d-92b8-e5531457c329 -->

**Formula.** $\text{attr}(\mathbf{p}) = \lambda_0 a_0 + \lambda_1 a_1 + \lambda_2 a_2$, where each $\lambda$ is its edge function at $\mathbf{p}$ divided by the same edge function at the opposite corner (the whole triangle's area-scaled value).

**Knowns:** the triangle of worked example 1 — $A(0,0)$ red $(255, 0, 0)$, $B(6,0)$ green $(0, 255, 0)$, $C(0,6)$ blue $(0, 0, 255)$ — and the pixel centre $P(1.5, 1.5)$. Its edge values from worked example 1's formulas: $E_{AB} = 9$, $E_{BC} = 18$, $E_{CA} = 9$; at the opposite corners those edges read $36$ each.

**Unknowns:** $\lambda_A, \lambda_B, \lambda_C = ?$; the pixel colour $= ?$

![Barycentric colour at pixel centre (1.5, 1.5) in the triangle (0, 0), (6, 0), (0, 6) with red, green and blue corners. The weights are 0.5 for A, 0.25 for B and 0.25 for C, so the colour is (127.5, 63.75, 63.75): half-strength red with quarter green and blue](images/part2-raster-barycentric-colour.svg)

## Worked example 2 continued: nearer the corner, bigger its weight
<!-- bite: c4b2c14d-04f2-40b5-a0f0-373a2cde1ad6 -->

**Put in the values.** $\lambda_A$ uses edge $BC$ (opposite $A$): $18 / 36 = \mathbf{0.5}$. $\lambda_B$ uses edge $CA$: $9 / 36 = \mathbf{0.25}$. $\lambda_C$ uses edge $AB$: $9 / 36 = \mathbf{0.25}$. Check: $0.5 + 0.25 + 0.25 = 1$. ✓

Colour, channel by channel: red $= 0.5 \times 255 + 0.25 \times 0 + 0.25 \times 0 = \mathbf{127.5}$; green $= 0.25 \times 255 = \mathbf{63.75}$; blue $= \mathbf{63.75}$. Pixel colour: **(127.5, 63.75, 63.75)**.

$P$ sits halfway along the diagonal from $A$ toward the $BC$ edge, so $A$'s weight is double the others — nearness to a corner is exactly what the opposite-edge area measures. Every attribute in the pipeline (colour here, normals and texture coordinates in [[computer-graphics/30-shading-and-lighting|lesson 30]]–[[computer-graphics/31-textures-and-sampling|lesson 31]]) is this same weighted sum per fragment.

## Perspective-correct interpolation
<!-- bite: 451aa33d-f49b-4824-8adb-d3aad65e0ced -->

**The subtlety that produces a very recognisable bug if you miss it.**

**Linear interpolation in *screen* space is wrong**, because the perspective divide is nonlinear. A texture on a floor stretching to the horizon should compress with distance; naive interpolation spreads it evenly.

**The fix — interpolate attribute/$w$ and $1/w$ linearly, then divide:**

$$\text{attr} = \frac{\lambda_0 \frac{a_0}{w_0} + \lambda_1\frac{a_1}{w_1} + \lambda_2\frac{a_2}{w_2}}{\lambda_0\frac{1}{w_0} + \lambda_1\frac{1}{w_1} + \lambda_2\frac{1}{w_2}}$$

> **Why it works: $1/w$ *is* linear in screen space, even though $w$ isn't.** So you interpolate the things that are linear and divide at the end.
>
> **The classic symptom of getting this wrong is the original PlayStation's warping textures** — it had no perspective correction in hardware, and floor and wall textures visibly swim as the camera moves. **A very recognisable look, and now you know its cause.**

**Modern hardware does this automatically.** In GLSL, `noperspective` opts out; `flat` disables interpolation entirely (useful for integer IDs, which must not be interpolated).

## Worked example 3: the midpoint that straight lines get wrong
<!-- bite: ead9c321-b2dd-4d8c-b55b-0572417d0a9d -->

**Formula.** Correct: $\text{attr} = \dfrac{\sum \lambda_i \, a_i / w_i}{\sum \lambda_i / w_i}$. Naive: $\sum \lambda_i a_i$ in screen space.

**Knowns:** one edge of a textured triangle. Near end: attribute $a = 0$, depth $w = 1$. Far end: $a = 12$, $w = 4$. The screen midpoint has $\lambda = 0.5, 0.5$.

**Unknowns:** naive attribute $= ?$; corrected attribute $= ?$

![Perspective-correct interpolation along one edge. Near end attribute 0 at w = 1, far end attribute 12 at w = 4. At the screen midpoint, straight interpolation gives 6. Interpolating attribute over w and 1 over w then dividing gives 1.5 over 0.625 = 2.4, correctly pulled toward the near end](images/part2-raster-perspective-correct.svg)

## Worked example 3 continued: 6 against 2.4
<!-- bite: dba6ec85-6a1b-46b6-830e-a2d6350b5794 -->

**Put in the values.** Naive: $0.5 \times 0 + 0.5 \times 12 = \mathbf{6}$ — halfway in *screen* space treated as halfway in the attribute.

Corrected: numerator $= 0.5 \times (0/1) + 0.5 \times (12/4) = 0 + 1.5 = \mathbf{1.5}$. Denominator $= 0.5 \times (1/1) + 0.5 \times (1/4) = 0.5 + 0.125 = \mathbf{0.625}$. Corrected attribute $= 1.5 / 0.625 = \mathbf{2.4}$.

The midpoint on screen is *not* halfway to the far end in the world — perspective compresses the far half, so the screen midpoint is only $2.4/12 = 20\%$ of the way along the attribute. Straight interpolation spreading the attribute evenly is exactly the PlayStation texture swim from the bite above, in one number.

## The z-buffer
<!-- bite: b85ff33d-fc80-41ac-97db-7b86b865d279 -->

**Solving visibility: which surface is nearest?**

```text
for each fragment:
    if depth < zbuffer[x][y]:
        zbuffer[x][y] = depth
        colour[x][y] = shaded_colour
```

**Per-pixel, order-independent, trivially parallel.** Catmull, 1974.

**Depth across a triangle is linear in screen space**, so it is stepped incrementally: from the plane $Ax + By + Cz + D = 0$, one pixel right changes $z$ by $-A/C$. **Depth conventions differ** — this pseudocode keeps the *smaller* $z$; many textbooks clear to 0 and keep the *larger*. Both are fine if consistent. The full family of visibility methods (back-face detection, painter's, BSP trees, Warnock, the scan-line method) is in [[computer-graphics/24-visible-surface-detection|note 24]].

## Worked example 4: three fragments, one pixel
<!-- bite: aef5b3be-74bc-4873-a2ca-19d319de18cd -->

**Formula.** `if depth < zbuffer[x][y]: store depth and colour.` Smaller depth is nearer in this convention; the buffer is cleared to $1.0$ before the frame.

**Knowns:** one pixel, cleared depth $1.0$. Three opaque fragments arrive in this order: red at depth $0.6$, blue at $0.3$, green at $0.45$.

**Unknowns:** the stored colour and depth after each arrival $= ?$; the final pixel $= ?$

![The z-buffer at one pixel. Cleared to 1.0, far. Red at depth 0.6 passes and is stored. Blue at 0.3 is nearer: passes and replaces red. Green at 0.45 is farther than the stored 0.3: fails and is discarded. The pixel ends blue however the three fragments arrived](images/part2-raster-zbuffer-steps.svg)

## Worked example 4 continued: nearer replaces, farther is discarded
<!-- bite: a57e6454-9cbe-40f0-b01d-b54c2470c227 -->

**Put in the values:**

| Arrival | Depth | Test vs stored | Stored after |
|---|---|---|---|
| (cleared) | — | — | depth $\mathbf{1.0}$ |
| red | $0.6$ | $0.6 < 1.0$: pass | $\mathbf{0.6}$, colour red |
| blue | $0.3$ | $0.3 < 0.6$: pass | $\mathbf{0.3}$, colour blue |
| green | $0.45$ | $0.45 < 0.3$ false: **fail** | $\mathbf{0.3}$, colour blue |

Final pixel: **blue**, stored depth $0.3$. Note what did not happen: nobody sorted the three fragments. Blue wins because $0.3$ is the smallest depth on arrival order red–blue–green; run them green–red–blue and the same blue ends stored, with different intermediate writes. That order-independence for opaque surfaces is the entire reason the z-buffer displaced sorting — and its limit for transparent surfaces is worked example 5.

## Why the z-buffer won
<!-- bite: 3de17100-b738-4d06-ba16-1fbd5c5b2f26 -->

> **The z-buffer won because it needs no sorting.** The alternative — the painter's algorithm, drawing back to front — **fails on mutually overlapping triangles**, where no valid order exists. And sorting is $O(n\log n)$ per frame with global knowledge, which is exactly what rasterisation is trying to avoid.
>
> **The cost is memory and bandwidth**, which was prohibitive in 1974 and is trivial now.

## Early-Z
<!-- bite: 170f8126-2ba3-4417-afd0-98a58cf6b4ec -->

**Early-Z** is the important optimisation: **test depth *before* running the fragment shader.** Rejected fragments cost nothing.

**But it's disabled if the shader writes `gl_FragDepth` or uses `discard`**, because the hardware can no longer know the depth in advance. **A single `discard` for alpha testing can therefore cost you a large fraction of your fill rate** — a real and non-obvious performance trap.

**A depth pre-pass** renders geometry depth-only first, then the real pass gets perfect early-Z rejection. **Worth it when shading is expensive.**

## Transparency
<!-- bite: dca3caf5-2a3f-4630-9243-acc77da5a887 -->

**The z-buffer's weakness, and it's fundamental.**

**Transparent surfaces must be blended in order**, because blending isn't commutative:

$$C = \alpha_{\text{src}}C_{\text{src}} + (1-\alpha_{\text{src}})C_{\text{dst}}$$

**So you must sort back-to-front** — reintroducing exactly the problem the z-buffer solved, and it fails on intersecting transparent geometry for the same reason the painter's algorithm did.

**The practical approaches:**

## Seeing why blending order matters
<!-- bite: 03c8a41a-cb5d-4af5-8a7b-93ab0088118d -->

![Blending two half-transparent layers over white, in both orders. Red first, then blue on top: white becomes (1, 0.5, 0.5), then (0.5, 0.25, 0.75), a blue-purple. Blue first, then red on top: (0.5, 0.5, 1), then (0.75, 0.25, 0.5), a red-purple. Same two layers, different colour, so transparent surfaces must be drawn in order, back to front](images/sweep-blend-order.svg)

The same two half-transparent layers over white, in both orders. Red then blue gives $(0.5, 0.25, 0.75)$; blue then red gives $(0.75, 0.25, 0.5)$. Swap the order and the colour changes, so transparent surfaces must be sorted.

## Worked example 5: blending with unequal alphas
<!-- bite: 5f61cabc-ca97-491a-9646-b220429f3cd1 -->

**Formula.** $C = \alpha_{\text{src}} C_{\text{src}} + (1 - \alpha_{\text{src}}) C_{\text{dst}}$, applied per channel, once per layer in arrival order.

**Knowns:** a white background $(1, 1, 1)$; a red layer $(1, 0, 0)$ with $\alpha = 0.5$; a blue layer $(0, 0, 1)$ with $\alpha = 0.25$. (The picture above used $\alpha = 0.5$ for both; unequal alphas are the everyday case.)

**Unknowns:** the result red-first $= ?$; blue-first $= ?$

![Blending order with unequal alphas over white. Red (alpha 0.5) then blue (alpha 0.25): white to (1, 0.5, 0.5) to (0.75, 0.375, 0.625). Blue then red: white to (0.75, 0.75, 1) to (0.875, 0.375, 0.5). The red and blue channels both differ, so transparent order matters](images/part2-raster-blend-fresh.svg)

## Worked example 5 continued: two orders, two colours
<!-- bite: c123a8c5-3877-459f-8487-20cc35f6f2f3 -->

**Put in the values.** Red first: over white, $C = 0.5(1,0,0) + 0.5(1,1,1) = (1, 0.5, 0.5)$. Then blue at $\alpha = 0.25$: $C = 0.25(0,0,1) + 0.75(1, 0.5, 0.5) = \mathbf{(0.75,\ 0.375,\ 0.625)}$.

Blue first: over white, $C = 0.25(0,0,1) + 0.75(1,1,1) = (0.75, 0.75, 1)$. Then red at $\alpha = 0.5$: $C = 0.5(1,0,0) + 0.5(0.75, 0.75, 1) = \mathbf{(0.875,\ 0.375,\ 0.5)}$.

Red channel $0.75$ against $0.875$, blue $0.625$ against $0.5$ — the later layer always contributes more of itself, so whichever transparent surface is drawn last wins its share. That asymmetry is why transparent objects are sorted back-to-front, and why intersecting transparent geometry, which has no valid order, defeats the z-buffer's trick entirely.

## Transparency: what most games do
<!-- bite: 6a2f3c12-bf56-4917-a1ea-f9c5bd6c8b51 -->

**Sort per object**, accept errors within objects. **What most games do**, and why transparent objects sometimes render in the wrong order.

**Alpha testing** — binary cut-out, no blending, works with the z-buffer. **Foliage and fences.** Costs early-Z.

**Order-independent transparency** — depth peeling (multiple passes), or weighted-blended OIT (an approximation in one pass). **Correct-ish, more expensive.**

**Premultiplied alpha** is worth adopting: store $(\alpha R, \alpha G, \alpha B, \alpha)$. **Blending becomes associative**, filtering doesn't produce dark fringes at edges, and compositing composes correctly. **It's simply the better representation** and the fringing artefact from non-premultiplied alpha is extremely common.

## Antialiasing
<!-- bite: a89e34ed-8a67-4b54-bd31-404edc29a4b5 -->

**A pixel is an area, not a point** — so a hard in/out coverage test aliases. → [[computer-graphics/25-how-rendering-works|Rendering as sampling]]

The classical, per-line methods — area sampling (Wu's lines), supersampling and pixel phasing — are in [[computer-graphics/08-line-drawing-and-antialiasing-6|note 08]]. The modern ones:

| Technique | How | Cost |
|---|---|---|
| **SSAA** | render bigger, downsample | **brutal** — 4× everything |
| **MSAA** | multiple *coverage/depth* samples, **one shading sample** | moderate |
| **FXAA/SMAA** | post-process edge detection and blur | **cheap**, blurry |
| **TAA** | accumulate over frames with jitter and motion vectors | **cheap, excellent — and ghosts** |
| DLSS/FSR | learned upscaling from a lower-resolution jittered render | needs hardware/model |

## Why MSAA, and why the industry moved to TAA
<!-- bite: c81254f5-b449-4829-b310-24ab54e77d3d -->

> **MSAA is the elegant one:** it recognises that **edge aliasing is a geometry problem, not a shading problem.** Sample coverage at 4 or 8 points per pixel but shade once — most of the quality of SSAA for a fraction of the cost.
>
> **It fails on deferred rendering** (the G-buffer would need multisampling throughout, which is prohibitive), and **doesn't help shader aliasing** — specular highlights and alpha-tested foliage still shimmer. **That's why the industry moved to TAA** despite its ghosting artefacts, and why upscalers like DLSS are essentially TAA with a learned reconstruction.

## Deferred shading
<!-- bite: 55fe9440-b8f1-4f4d-aa61-9e6fb4314dee -->

**A structural alternative worth knowing.**

**Forward rendering:** rasterise and shade in one pass. **Cost is $O(\text{objects} \times \text{lights})$**, and it wastes shading on fragments later overdrawn.

**Deferred:** rasterise into a **G-buffer** (position/depth, normal, albedo, roughness), then a second full-screen pass shades using it.

> **Cost becomes $O(\text{objects}) + O(\text{pixels}\times\text{lights})$** — **and shading happens exactly once per visible pixel**, which decouples light count from geometry complexity. **Hundreds of lights become feasible.**

## The costs of deferred shading
<!-- bite: 8e3e8a84-374a-4f07-9f29-098ccf2347e5 -->

**The costs:** heavy bandwidth (the G-buffer is several full-screen textures), **MSAA is impractical**, transparency needs a separate forward pass, and material variety is limited by what fits in the G-buffer.

**Forward+ / clustered forward** is the modern compromise: a depth pre-pass, then bin lights into screen-space tiles or 3D clusters so each fragment only evaluates nearby lights. **Keeps MSAA and material flexibility, scales to many lights.** This is what most current engines use.

## Practical notes
<!-- bite: 8fa2cda3-13f8-4073-a3ee-379200a32126 -->

**Cull before rasterising.** Frustum and backface culling are nearly free. → [[computer-graphics/28-the-transform-pipeline|Culling]]

**Minimise overdraw.** Draw roughly front-to-back for opaque geometry so early-Z rejects more; back-to-front for transparent.

**Avoid `discard` and depth writes in shaders** unless necessary — they disable early-Z.

**Watch for tiny triangles.** Quad-based shading means sub-pixel triangles waste up to 75% of their work. **This is why extreme tessellation has diminishing returns**, and what Nanite's software rasteriser for small triangles addresses.

## More practical notes on rasterisation
<!-- bite: 10dc988d-8d63-4c63-afb6-4ed0c12746e7 -->

**Batch draw calls.** Each has CPU overhead and a potential pipeline flush. Instancing, texture atlases, and indirect drawing.

**Use premultiplied alpha.**

**Profile with a graphics debugger** — RenderDoc is excellent and free. **It shows you every draw call, every bound resource, and the state of every buffer** — the equivalent of `perf` for rendering.

## Common pitfalls
<!-- bite: fe6330fd-6650-4621-9f97-ac4b861aa897 -->

1. **Testing corners instead of pixel centres.** Coverage is decided at the pixel centre. A corner test misses pixels the shape covers mostly but whose centre it misses, and invents pixels barely touched — the staircase of [[computer-graphics/03-line-drawing-and-antialiasing-1|lesson 03]], at triangle scale.
2. **Treating zero edge values inconsistently.** Worked example 1's on-edge centres are covered by the $\ge 0$ rule. Two triangles sharing an edge must agree, or the seam shows gaps (one side drops it) or double-drawn pixels (both keep it).
3. **Interpolating attributes straight in screen space.** Without the $a/w$ and $1/w$ correction, texture coordinates swim as the camera moves (worked example 3: $6$ against the correct $2.4$). `noperspective` is a deliberate opt-out, not a default.

## Common pitfalls: depth and blending
<!-- bite: ba13f7b6-2c23-4f0d-ba87-fe8de6e6eccc -->

4. **Mixing depth conventions.** Smaller-is-nearer with a clear of $1.0$, or larger-is-nearer with a clear of $0$: either works, mixing them stores the farthest surface and the picture inverts. Clear value and comparison must match.
5. **Drawing transparent surfaces in submission order.** Blending is not commutative (worked example 5), so transparency sorts back-to-front — the sorting problem the z-buffer exists to avoid, back again for exactly the surfaces that need blending.
6. **Adding `discard` without counting the cost.** Writing `gl_FragDepth` or discarding disables early-Z, so fragments that would have been rejected hidden now run the full shader. Alpha-tested foliage is the classic case.

## Limits: what per-pixel tests cannot fix
<!-- bite: 39e93744-37a7-475c-bc25-9eddf03e205a -->

- **A hard in/out test aliases by construction.** A pixel is an area ([[computer-graphics/25-how-rendering-works|lesson 25]]); one centre test per pixel gives jagged edges that MSAA, TAA and the other techniques in this lesson only soften, each with its own artefact.
- **Depth precision is a budget.** The z-buffer resolves depth as $1/z$ ([[computer-graphics/28-the-transform-pipeline|lesson 28]]): distant near-equal surfaces z-fight no matter how correct the test is, until reversed-Z or a pushed-out near plane buys precision back.
- **Tiny triangles waste their quad.** Fragments shade in $2 \times 2$ quads for texture derivatives, so a sub-pixel triangle pays for up to four fragments — extreme tessellation stops paying once triangles drop below pixel size.

## Practice — independent tasks
<!-- bite: ef6859af-3956-42c9-8749-24b9a733604a -->

1. **Edge-test a fresh triangle** — $A(0,0)$, $B(8,0)$, $C(0,4)$; test centre $(3.5, 1.5)$. **Done when** the three edge values are $E_{AB} = 12$, $E_{BC} = 6$, $E_{CA} = 14$ — all positive, so covered.
2. **Z-buffer in reverse arrival** — cleared to $1.0$; yellow at $0.8$, purple at $0.2$, pink at $0.5$ arrive in that order. **Done when** purple is stored last (yellow passes, purple replaces, pink fails against $0.2$) with final depth $0.2$.

## Check your understanding
<!-- bite: f33796b2-71c7-463f-a552-c5a594d9b37b -->

Try each one before you open the answer.

1. <!-- q: mcq id="8d04277d" -->
   Why does hardware draw everything as triangles? Choose all that apply.

   - [x] A triangle is always planar
   - [x] A triangle is always convex
   - [x] Barycentric interpolation works directly
   - [ ] Triangles never need clipping

   <details><summary>Answer</summary>

   The first three, plus any polygon breaks into triangles. Triangles still get clipped at the near plane.

   </details>

2. <!-- q: gap id="741697cd" answers="three|3;same" -->
   Fill in the gap. A point is inside a triangle exactly when all ___ edge functions have the ___ sign.

   <details><summary>Answer</summary>

   Three, same. That's the entire coverage test: three cross products and three sign checks.

   </details>

3. <!-- q: mcq id="8022c3db" -->
   Floor textures on the original PlayStation visibly swim as the camera moves. Why?

   - [ ] It had no z-buffer
   - [x] It had no perspective-correct interpolation
   - [ ] Its textures had no mipmaps

   <details><summary>Answer</summary>

   No perspective correction. The fix is to interpolate attribute/w and 1/w linearly, then divide, because 1/w is linear in screen space.

   </details>

4. <!-- q: mcq id="d93fc923" -->
   A fragment shader uses `discard` for alpha-tested leaves. What does that cost?

   - [x] Early-Z is disabled, so hidden fragments get shaded anyway
   - [ ] Nothing
   - [ ] The leaves lose their colour

   <details><summary>Answer</summary>

   It disables early-Z, because the hardware can no longer know the depth in advance. That can cost a big share of your fill rate.

   </details>

5. <!-- q: open id="94cb021e" -->
   Why can't the z-buffer handle transparent surfaces the way it handles opaque ones?

   <details><summary>Answer</summary>

   Blending isn't commutative, so transparent surfaces must be blended in order, back to front. That reintroduces sorting, which is exactly what the z-buffer avoided, and it still fails on intersecting transparent geometry.

   </details>

## Check your understanding: worked problems
<!-- bite: 5e19a027-5fdc-4454-a329-dcbf9cd98239 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="033bc35a" answer="4" -->
   Triangle $A(0,0)$, $B(4,0)$, $C(0,4)$, edges in that order. What is $E_{BC}$ at the pixel centre $(2.5, 0.5)$?

   <details><summary>Answer</summary>

   $E_{BC} = (0-4)(0.5-0) - (4-0)(2.5-4) = -2 - 4 \times (-1.5) = -2 + 6 = 4$. Positive, like the other two edges there — the centre is inside.

   </details>

2. <!-- q: exact id="e943488e" answer="127.5" -->
   A fragment has barycentric weights $0.25, 0.5, 0.25$ at corners coloured red, green and blue (channels $0$–$255$). What is its green channel?

   <details><summary>Answer</summary>

   Green lives only at corner $B$, weight $0.5$: $0.5 \times 255 = 127.5$. The full colour is $(63.75, 127.5, 63.75)$.

   </details>

3. <!-- q: exact id="26734cd9" answer="2.666667" sigfigs="2" -->
   Perspective-correct interpolation at a screen midpoint ($\lambda = 0.5, 0.5$): near end $a = 0$, $w = 1$; far end $a = 8$, $w = 2$. What is the attribute?

   <details><summary>Answer</summary>

   Numerator $= 0.5 \times 0 + 0.5 \times (8/2) = 2$. Denominator $= 0.5 \times 1 + 0.5 \times (1/2) = 0.75$. Attribute $= 2 / 0.75 \approx 2.67$ — not the naive $4$.

   </details>

4. <!-- q: exact id="450391f4" answer="0.7" -->
   A depth buffer uses the larger-is-nearer convention, cleared to $0$. Fragments arrive at depths $0.4$, $0.7$, $0.5$. What depth ends stored?

   <details><summary>Answer</summary>

   $0.4$ passes (stored), $0.7$ is larger so passes and replaces, $0.5$ is not larger than $0.7$ and fails. Stored: **0.7**.

   </details>

5. <!-- q: exact id="c29ae54c" answer="0.6" -->
   Blend colour $(0, 1, 0)$ with $\alpha = 0.5$ over destination $(0.2, 0.2, 0.2)$. What is the result's green channel?

   <details><summary>Answer</summary>

   $C_g = 0.5 \times 1 + (1 - 0.5) \times 0.2 = 0.5 + 0.1 = 0.6$.

   </details>

---

## Before moving on
<!-- bite: 8edf8911-2dbb-4668-901f-c4da9fae3365 -->

Rasterisation tells you which pixels a triangle covers, but not what colour they should be. **Next:** [[computer-graphics/30-shading-and-lighting|Shading and Lighting]], working out that colour from the lights, the material and where the viewer stands.

## Related
<!-- bite: ec2e0843-63f7-43f2-bc13-92283344bc04 -->
- [[computer-graphics/30-shading-and-lighting|Shading and Lighting]] — computing the colour
- [[computer-graphics/32-the-gpu-graphics-pipeline|The GPU Graphics Pipeline]] — how this runs in hardware
- [[computer-graphics/28-the-transform-pipeline|The Transform Pipeline]] — what feeds this
- [[computer-graphics/24-visible-surface-detection|Visible Surface Detection]] — the classical visibility methods
- [[computer-graphics/03-line-drawing-and-antialiasing-1|Line Drawing]] — DDA and Bresenham, in six parts
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: 92422afb-8efb-4d6a-8e7d-fd92dfe64e79 -->

**Level:** Intermediate → Advanced. **Covers:** Turning triangles into pixels. Edge functions, the z-buffer, and why interpolation needs a perspective correction, in five worked examples (a triangle filled centre by centre including an on-edge centre, barycentric colour from edge values, the screen midpoint corrected from $6$ to $2.4$, three fragments through one z-buffer cell, blending with unequal alphas in both orders), each pictured in `scripts/diagrams/cg_part2.py` (`raster_edge_fill`, `raster_barycentric_colour`, `raster_perspective_correct`, `raster_zbuffer_steps`, `raster_blend_order_fresh`). Brought to standard: Before you start, an everyday picture, numbered terms, pitfalls and limits, and the quiz taken from 5 to 10 questions with a worked-problems set.
