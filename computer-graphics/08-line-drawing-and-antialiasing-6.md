---
id: 2d32215d-d958-4a2d-a7c6-e3000dbb052e
---

# Line Drawing and Antialiasing 6: Antialiasing

**Antialiasing is softening the jagged, staircase edges of lines and shapes drawn on a pixel grid, so they look smooth.**

## Before you start
<!-- bite: ec4d1417-46bf-4588-a4f4-1796634476cc -->

You can draw a line with Bresenham ([[computer-graphics/05-line-drawing-and-antialiasing-3|parts 3]] and [[computer-graphics/06-line-drawing-and-antialiasing-4|06]]) and you have seen the staircase it leaves on a slanted line. You know a pixel can be shown at in-between brightness, not just on or off ([[computer-graphics/02-graphics-systems-and-display-hardware|note 02]]).

**After this lesson you will be able to:**
1. Explain why jaggies happen.
2. Explain four antialiasing methods, and work out a pixel's shade by area sampling, supersampling or Wu's line.
3. State the trade-off antialiasing makes.

## What this part is about
<!-- bite: 7681f940-537a-49bb-b1af-61923673c4e2 -->

Every line in parts 1 to 5 was drawn with pixels that are fully on or fully off, and that is why a slanted line looks like a staircase. Look closely at the text on any screen and you'll see the fix: the edge pixels are in-between shades. This part explains why the staircase appears, and the four ways to soften it.

## Think of it like this
<!-- bite: a293b643-d3ac-4f8f-9bbc-617971b06c2b -->

Draw a slanted line on squared paper by colouring whole squares, then step back: it looks like stairs. Now, instead of colouring a square fully or not at all, shade it lightly when the line only clips its corner and darkly when the line runs right through it. Step back again, and your eye blends the shades into a smooth line.

**Where the analogy stops working.** On paper you can see how much of each square the line covers. The computer has to measure that coverage, by working out areas or by testing several points inside each pixel, and that costs extra work for every pixel.

## Terms used in antialiasing
<!-- bite: c1ee4778-04c2-4066-bab5-15a06af4b913 -->

1. **Aliasing**: This is the jagged, stair-step look of a smooth edge drawn on a pixel grid, caused by sampling a continuous shape at too few points.
2. **Jaggies**: This is the everyday name for those stair steps.
3. **Antialiasing**: This is any technique that reduces aliasing, usually by shading edge pixels with in-between intensities.
4. **Coverage**: This is the fraction of a pixel's area that the line or shape covers, from 0 (none) to 1 (all of it).
5. **Sample**: This is one test point inside a pixel. Supersampling takes several per pixel and checks whether each is inside the shape.

## Antialiasing
<!-- bite: 6868ee9b-4c80-4e59-b2b2-1fa37400f3cd -->

**Antialiasing is a set of techniques that reduce the jagged, stair-step look of lines and edges that should be smooth.**

**Why jaggies happen.** A line is continuous, but the screen is a grid with limited resolution. Scan conversion samples the shape at only a few points, so smooth edges become staircases. The same problem shows up as crawling or flickering edges in animation, and odd patterns on fine detail. **The cause is the output device not having enough resolution to show the shape exactly** — the raster weakness from [[computer-graphics/01-introduction-to-computer-graphics|note 01]]. → [[computer-graphics/25-how-rendering-works|Rendering as sampling]] for the signal-processing view.

## Four antialiasing methods
<!-- bite: 7ba72a38-e25c-4792-84e3-59904978c8eb -->

1. **Higher resolution.** More, smaller pixels make smaller steps. It works, but costs memory and time.
2. **Area sampling** (shading the in-between pixels). **Set each pixel's intensity in proportion to how much of it the line covers.** A line covering 30% of a pixel gives it 30% of the line's intensity — shades of grey on a monochrome screen, or shades of the line colour. **Wu's line algorithm** is the well-known example.
3. **Supersampling.** Compute the image at higher resolution (say 4 samples per pixel), then average each pixel's samples. Simple and works for any shape, but cost multiplies with the sample count. **MSAA** is the cheaper hardware version that takes extra samples only near edges → [[computer-graphics/29-rasterisation|note 29]].
4. **Pixel phasing** (smoothing). The output device shifts pixel positions by fractions of a pixel, adjusting dot size and horizontal alignment so lines and curves land more exactly.

**Trade-off:** antialiased lines look smoother but also **softer (fuzzier)**, and need more computation.

## Seeing antialiasing
<!-- bite: ff1dcc10-0d72-4944-b042-d7cc3dd7813c -->

The same line twice. On the left each pixel is fully on or off, so you see stairs. On the right each pixel is shaded by how much of it the line covers, so the edge looks smooth, though a little softer.

![The same line drawn twice: on the left in solid on-or-off pixels with visible stair steps; on the right with each pixel shaded by how much of it the line covers, which looks smoother.](images/antialiasing-compare.svg)

## Seeing supersampling
<!-- bite: bc894d56-49f0-458f-8012-0128d56aae75 -->

Supersampling, step by step, on a patch of six pixels with a red edge running through it. Left: each pixel has 4 sample points, and the blue ones are inside the shape. Right: each pixel's shade is the fraction of its samples inside. The bottom-left pixel has 3 of 4 inside, so it gets $3/4 = 75\%$ intensity.

![Supersampling with 4 samples per pixel on a 3 by 2 patch of pixels crossed by a red edge. Left: the sample points, blue where inside the shape. Right: each pixel shaded by its fraction of samples inside: 0/4, 1/4, 4/4 on the top row and 3/4, 4/4, 4/4 on the bottom row.](images/supersampling-2x2.svg)

## Area sampling worked: an edge across three pixels
<!-- bite: f846c0d1-ad4a-434c-a177-b12b7b846f2c -->

A shape fills everything below the edge $y = \tfrac14 x + \tfrac14$. Find the shade of pixels $(0, 0)$, $(1, 0)$ and $(2, 0)$, with full intensity $255$ (one byte per pixel, [[computer-graphics/02-graphics-systems-and-display-hardware|note 02]]).

**Formula.** Inside one pixel the covered part is a trapezoid: a flat bottom, two straight sides, and the edge on top. Its width is 1, so

$$\text{coverage} = \frac{h_{\text{left}} + h_{\text{right}}}{2}, \qquad \text{shade} = \text{coverage} \times 255$$

**Knowns:** the edge's height at the pixel sides: $y(0) = 0.25$, $y(1) = 0.5$, $y(2) = 0.75$, $y(3) = 1$. **Unknowns:** coverage $= ?$, shade $= ?$

| Pixel | $h_{\text{left}}$, $h_{\text{right}}$ | Coverage | Shade |
|---|---|---|---|
| (0, 0) | 0.25, 0.5 | $\tfrac{0.75}{2} = \tfrac38$ | $255 \times 0.375 = 95.6 \to 96$ |
| (1, 0) | 0.5, 0.75 | $\tfrac{1.25}{2} = \tfrac58$ | $255 \times 0.625 = 159.4 \to 159$ |
| (2, 0) | 0.75, 1 | $\tfrac{1.75}{2} = \tfrac78$ | $255 \times 0.875 = 223.1 \to 223$ |

## Seeing the coverage
<!-- bite: 6bd6db52-679f-4c44-9729-34129d844c07 -->

The blue part of each pixel is the trapezoid under the red edge. Its area is the average of the two red heights on its sides. On the right, each pixel takes that fraction of 255, so the edge fades in smoothly instead of jumping from off to on.

![Area sampling under the edge y = x/4 + 1/4. Three pixels in a row; the edge's height is 0.25, 0.5, 0.75 and 1 at their sides. The blue trapezoids under the edge cover 3/8, 5/8 and 7/8. On the right, the three pixels shaded 96, 159 and 223 out of 255.](images/area-sampling-edge-x4-1-4.svg)

## Supersampling worked: 9 samples per pixel
<!-- bite: 267c99f0-b223-4311-95be-1d98ca462dd1 -->

A shape fills everything below the edge $y = \tfrac12 x + 0.2$. Shade the 3 × 2 patch of pixels with 9 samples per pixel, a 3 × 3 grid at $\tfrac16$, $\tfrac12$ and $\tfrac56$ of the way across and up.

**Formula.** $\text{shade} = \dfrac{\text{samples inside}}{9}$. A sample $(x, y)$ is inside when $y < \tfrac12 x + 0.2$.

**Knowns:** the edge; sample rows at $y = 0.17$, $0.5$, $0.83$. **Unknown:** the count in each pixel $= ?$ For pixel $(0, 0)$, put each sample column's $x$ into the edge and count the samples below it:

| Sample $x$ | Edge height there | Samples below it |
|---|---|---|
| $\tfrac16 = 0.17$ | $0.08 + 0.2 = 0.28$ | 0.17 → 1 |
| $\tfrac12 = 0.5$ | $0.25 + 0.2 = 0.45$ | 0.17 → 1 |
| $\tfrac56 = 0.83$ | $0.42 + 0.2 = 0.62$ | 0.17, 0.5 → 2 |

Total $4$, so the shade is $\tfrac49 = 0.44$. The other pixels count the same way (picture below).

## Seeing 9 samples against the exact area
<!-- bite: 152f7ee8-dbfc-447b-8e68-1e396fa59203 -->

Each count is written over the exact covered area. They are close: $\tfrac49 = 0.44$ against $0.45$, and $\tfrac89 = 0.89$ against $0.91$. More samples get closer, at more cost.

**Look at the top middle pixel.** The edge clips only its bottom-right corner, a triangle $0.4$ wide and $0.2$ tall: $\tfrac12 \times 0.4 \times 0.2 = 0.04$. That sliver falls between the samples, so the count is 0. Supersampling can miss detail thinner than the gap between its samples.

![Supersampling with 9 samples per pixel under the edge y = x/2 + 0.2 on a 3 by 2 patch. Left: the samples, blue below the red edge. Right: the counts 0/9, 0/9, 4/9 on the top row and 4/9, 8/9, 9/9 on the bottom row, each with its exact area: 0, 0.04, 0.45 and 0.45, 0.91, 1.](images/supersampling-9-samples.svg)

## Wu's line worked: (0, 0) to (5, 2)
<!-- bite: aae006c5-e598-4a4c-a207-5ced002ddacc -->

**Wu's line algorithm** is area sampling made cheap for a gentle line. In each column it finds the exact $y$, which sits between two pixel rows, and shares the intensity between those two pixels: the closer pixel gets more.

**Formula.** Split $y$ into its whole part and its fraction $f$. The lower pixel $(x, \lfloor y \rfloor)$ gets $1 - f$; the upper pixel $(x, \lfloor y \rfloor + 1)$ gets $f$.

**Knowns:** $(0, 0)$ to $(5, 2)$, so $m = \tfrac25 = 0.4$ and $y = 0.4x$. **Unknowns:** the two pixels and their shares in each column $= ?$

| $x$ | $y = 0.4x$ | $f$ | Lower pixel | Upper pixel |
|---|---|---|---|---|
| 0 | 0 | 0 | (0, 0) 100% | none |
| 1 | 0.4 | 0.4 | (1, 0) 60% | (1, 1) 40% |
| 2 | 0.8 | 0.8 | (2, 0) 20% | (2, 1) 80% |
| 3 | 1.2 | 0.2 | (3, 1) 80% | (3, 2) 20% |
| 4 | 1.6 | 0.6 | (4, 1) 40% | (4, 2) 60% |
| 5 | 2 | 0 | (5, 2) 100% | none |

## Seeing Wu's line
<!-- bite: 9a3d4840-9504-4252-92ef-e065fbdeec6c -->

**Check it: every column adds to 100%.** $60 + 40$, $20 + 80$, $80 + 20$, $40 + 60$. So the line has the same total brightness all along, it is only spread over two pixels where it passes between them.

Bresenham would light just the darker pixel of each pair. Wu lights both, and the lighter one fills in the step.

![Wu's line from (0,0) to (5,2). A red line with a dot at each column's exact y: 0, 0.4, 0.8, 1.2, 1.6, 2. The pixels on each side of the dot are shaded by their share: column 0 (0,0) 100%; column 1 (1,0) 60% and (1,1) 40%; column 2 (2,0) 20% and (2,1) 80%; column 3 (3,1) 80% and (3,2) 20%; column 4 (4,1) 40% and (4,2) 60%; column 5 (5,2) 100%.](images/wu-0-0-to-5-2.svg)

## Common pitfalls
<!-- bite: 735617e8-81a3-46f8-b6b1-3214a93aae96 -->

1. **Thinking antialiasing removes the steps.** The pixels are still there; the in-between shades only make the eye blend them.
2. **Forgetting the cost.** Supersampling with 4 samples does about 4 times the work per pixel.
3. **Expecting sharper lines.** Antialiased lines are smoother but slightly softer (fuzzier).
4. **Using one height for a pixel's coverage.** The edge changes height across the pixel. Average the two side heights, and check that neither goes above 1 (the top of the pixel) or below 0.
5. **Giving Wu's upper pixel $1 - f$.** The upper pixel gets $f$: when $y = 1.2$, the line is close to row 1, so $(x, 1)$ gets 80%, not 20%. The two shares must add to 100%.

## Check your understanding
<!-- bite: b7186c4b-12cb-41bc-a08e-32e7a5d91c02 -->

Try each one before you open the answer.

1. <!-- q: mcq id="90e019ec" -->
   A line covers 30% of a pixel. With area sampling, what intensity does that pixel get?

   - [ ] Full intensity
   - [x] 30% of the line's intensity
   - [ ] Zero, because the line covers less than half

   <details><summary>Answer</summary>

   30%. Area sampling sets each pixel's intensity in proportion to how much of it the line covers. Wu's line algorithm is the well-known example.

   </details>

2. <!-- q: exact id="cc625a67" answer="0.5" accept="50%|1/2|2/4|50" -->
   A pixel is supersampled with 4 samples, and 2 of them fall inside the shape. What intensity does it get, as a fraction of full?

   <details><summary>Answer</summary>

   0.5 (50%). The shade is the fraction of samples inside: 2/4.

   </details>

3. <!-- q: mcq id="ce9ecf3f" -->
   What causes jaggies?

   - [x] The screen samples a smooth shape at too few points, on a grid of limited resolution
   - [ ] Rounding errors that pile up in DDA
   - [ ] Lines drawn with integers instead of floating point

   <details><summary>Answer</summary>

   Too few samples on a limited grid. Even a perfect Bresenham line has stair steps, because each pixel is fully on or off. Rounding drift is a different problem (part 2).

   </details>

4. <!-- q: mcq id="66062ff2" -->
   What do you give up when you antialias a line?

   - [ ] The line no longer reaches its end points
   - [x] The line looks slightly softer, and it costs more computation
   - [ ] Nothing: it is free and only improves the picture

   <details><summary>Answer</summary>

   Some sharpness and some speed. The in-between shades soften the edge, and working out coverage or extra samples is extra work per pixel.

   </details>

5. <!-- q: open id="6468399f" -->
   Define antialiasing, and describe two methods of achieving it.

   <details><summary>Answer</summary>

   Antialiasing is any technique that reduces the jagged, stair-step look (aliasing) of edges drawn on a pixel grid. Area sampling shades each pixel in proportion to how much of it the line covers (Wu's algorithm). Supersampling computes the image at a higher resolution, several samples per pixel, then averages them. Others: a higher-resolution display, and pixel phasing, which shifts pixel positions by fractions of a pixel.

   </details>

6. <!-- q: exact id="d3134fc9" answer="0.7" accept="7/10|70%|70" -->
   A shape fills everything below the edge y = x/5 + 1/5. What fraction of pixel (2, 0) does it cover? (The pixel runs from x = 2 to x = 3 and from y = 0 to y = 1.)

   <details><summary>Answer</summary>

   0.7. The edge's height is y(2) = 0.4 + 0.2 = 0.6 on the left side and y(3) = 0.6 + 0.2 = 0.8 on the right. The covered part is a trapezoid of width 1, so coverage = (0.6 + 0.8) ÷ 2 = 0.7.

   </details>

7. <!-- q: exact id="2259564c" answer="140" -->
   A shape fills everything below the edge y = x/10 + 0.3. Full intensity is 255. With area sampling, what shade does pixel (2, 0) get, rounded to a whole number?

   <details><summary>Answer</summary>

   140. The heights are y(2) = 0.2 + 0.3 = 0.5 and y(3) = 0.3 + 0.3 = 0.6. Coverage = (0.5 + 0.6) ÷ 2 = 0.55. Shade = 0.55 × 255 = 140.25, which rounds to 140.

   </details>

8. <!-- q: exact id="6961adcb" answer="5" accept="5/9" -->
   A shape fills everything below the edge y = x/4 + 0.4. Pixel (0, 0) is supersampled with 9 samples, at x and y each equal to 1/6, 1/2 and 5/6. A sample is inside when its y is below the edge. How many samples are inside?

   <details><summary>Answer</summary>

   5. Put each sample x into the edge. At x = 1/6 the edge is 0.04 + 0.4 = 0.44: only the sample at y = 0.17 is below, 1. At x = 1/2 it is 0.125 + 0.4 = 0.525: y = 0.17 and 0.5 are below, 2. At x = 5/6 it is 0.21 + 0.4 = 0.61: again 2. Total 1 + 2 + 2 = 5, so the shade is 5/9 = 0.56.

   </details>

9. <!-- q: gap id="978381b9" answers="25|25%;75|75%" -->
   Wu's algorithm draws the line (0, 0) to (4, 3). Fill in the gaps, as percentages. In column x = 1, pixel (1, 0) gets ___% and pixel (1, 1) gets ___%.

   <details><summary>Answer</summary>

   m = 3/4, so at x = 1 the exact y is 0.75. The fraction is f = 0.75. The lower pixel (1, 0) gets 1 − f = 25%, and the upper pixel (1, 1) gets f = 75%. They add to 100%.

   </details>

10. <!-- q: exact id="781282d3" answer="8294400" accept="8,294,400|8 294 400" -->
    A 1920 × 1080 image is supersampled with 4 samples per pixel. How many samples must be tested for one frame?

    <details><summary>Answer</summary>

    8,294,400. The screen has 1920 × 1080 = 2,073,600 pixels, and each takes 4 samples: 2,073,600 × 4 = 8,294,400. That is 4 times the work of one sample per pixel, which is why the cost multiplies with the sample count.

    </details>

## Practice: independent task
<!-- bite: 3f2b8058-5487-4dcd-973d-ff22fc7934f9 -->

**Antialias your Bresenham line.** For the line $(0, 0)$ to $(13, 5)$, give every pixel in a 15 × 7 grid a shade from 4 samples (at the quarter points) per pixel, using a line 1 pixel wide. Print the grid as numbers from 0 to 4. Count a sample as inside when it is within half a pixel of the line segment. **Done when** your bottom row ($y = 0$) starts `4 2 1 0`, the numbers rise to 3 or 4 along the line and fall to 0 away from it, and printed as shades it looks like the right-hand picture in "Seeing antialiasing".

## Before moving on
<!-- bite: 7a417b49-00e9-4c5f-bf04-128c77bc6baf -->

You can explain why jaggies happen, describe four ways to soften them, and work out a pixel's shade from coverage, from samples, or by Wu's split. That finishes line drawing. **Next:** [[computer-graphics/09-circle-drawing|Circle Drawing]], where the midpoint idea from part 5 draws curves.

## Related
<!-- bite: b087abd8-e669-422e-9ca7-f5fcb9682d60 -->

- [[computer-graphics/29-rasterisation|Rasterisation]] — MSAA and the modern versions of these methods
- [[computer-graphics/25-how-rendering-works|How Rendering Works]] — rendering as sampling, the signal-processing view
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: ec78e688-7adc-4523-8b70-6989cd26cf21 -->

**Level:** Intermediate. **Covers:** Why aliasing happens, and four antialiasing methods: higher resolution, area sampling, supersampling and pixel phasing, with their trade-off. Worked: area sampling of an edge (trapezoid coverage to a 0–255 shade), supersampling with 9 samples against the exact area, and Wu's line split column by column.

**Checked:** the three worked examples are asserted step by step (exact fractions, and the exact areas by fine integration) before their pictures are drawn by `scripts/diagrams/cg_more_examples.py`. The quiz answers were checked with the same code.

Part 6 of 6 on line drawing and antialiasing, in Part 1 of the course.
