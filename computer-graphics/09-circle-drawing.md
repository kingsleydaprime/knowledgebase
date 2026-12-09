---
id: b638438e-35cc-4fa8-b880-be87378ae2df
---

# Circle Drawing

A circle has to be drawn on the pixel grid with whole numbers, just like a line.

## Before you start
<!-- bite: 40f55116-6732-497e-ade9-a693e2726f24 -->

You can trace a Bresenham line table ([[computer-graphics/05-line-drawing-and-antialiasing-3|note 05]]), you know the midpoint test ([[computer-graphics/07-line-drawing-and-antialiasing-5|note 07]]), and you know $x^2 + y^2 = r^2$ is a circle.

**After this note you will be able to:**
1. Use eight-way symmetry to draw a full circle from one octant.
2. Trace the midpoint circle algorithm by hand and derive its update rules.
3. Trace Bresenham's circle algorithm and say how it differs from the midpoint one.
4. Say why an ellipse needs two regions and only has four-way symmetry.

## What circle drawing is
<!-- bite: cb3f1606-77aa-47e1-8c83-06b1c017270d -->

Circle drawing is choosing which pixels to light so that they look like a circle, using only whole numbers. Every round button in an app and every wheel in a game needs it. The next lesson, [[computer-graphics/10-polygon-filling|Polygon Filling]], colours in the inside of shapes.

Next: an everyday picture, then the words you need.

## Think of it like this
<!-- bite: 45490b6f-2a46-46c6-9e12-d8ee4eb741c2 -->

A circle looks the same if you flip it left-right, up-down, or across a diagonal. So you only need to draw one-eighth of it carefully — a slice like a pizza wedge — and then copy it eight ways. For each step along that slice you ask the same "which square is closer?" question as with lines.

**Where the analogy stops working.** A pizza wedge is cut from the middle. The circle's eighth is only its crust: the pixels on the edge, never the inside.

## Terms used in circles
<!-- bite: a965ad43-07e9-4c3d-85f6-687e477fce2a -->

1. **Octant**: This is one eighth of the circle, a 45° slice. The algorithms compute the octant from $(0, r)$ to the point where $x = y$.
2. **Eight-way symmetry**: This is the fact that each point $(x, y)$ on a circle centred at the origin gives seven more by swapping and negating coordinates.
3. **Circle function**: This is $f(x, y) = x^2 + y^2 - r^2$. It is negative inside the circle, zero on it, and positive outside.

## 1. Why not just use the equation?
<!-- bite: 17d4c522-7ac1-4545-a0fc-87bc9c8d59f1 -->

Drawing $x^2 + y^2 = r^2$ directly has problems:

- **$y = \pm\sqrt{r^2 - x^2}$ needs a square root per pixel**, and the pixels come out unevenly spaced — big gaps where the circle is steep.
- **The polar form $x = r\cos\theta$, $y = r\sin\theta$ needs trigonometry**, which is slow.

**So, as with lines, use incremental integer algorithms.**

## 2. Eight-way symmetry
<!-- bite: 763c881d-fee0-472d-bcfa-8978343c0684 -->

**Compute one octant — from $(0, r)$ at the top to the 45° point where $x = y$ — and each computed point gives eight.** For centre $(x_c, y_c)$:

```text
(xc + x, yc + y)   (xc - x, yc + y)   (xc + x, yc - y)   (xc - x, yc - y)
(xc + y, yc + x)   (xc - y, yc + x)   (xc + y, yc - x)   (xc - y, yc - x)
```

## 3. The midpoint circle algorithm
<!-- bite: 18a3ab80-e8e6-4aca-8c95-226e3fceb6b5 -->

**Start at $(0, r)$ and move clockwise.** At each step $x$ increases by 1, and you choose between **E** $= (x_k + 1, y_k)$ and **$\mathrm{SE}$** $= (x_k + 1, y_k - 1)$.

**Evaluate the circle function at the midpoint of the two candidates:**

$$p_k = f\!\left(x_k + 1,\; y_k - \tfrac12\right) = (x_k + 1)^2 + \left(y_k - \tfrac12\right)^2 - r^2$$

- **$p_k < 0$**: the midpoint is inside the circle, so E is closer. Plot $(x_k + 1, y_k)$.
- **$p_k \ge 0$**: $\mathrm{SE}$ is closer. Plot $(x_k + 1, y_k - 1)$.

## Seeing the midpoint test on a circle
<!-- bite: 12313063-3981-4bc0-89ec-283ede5b38ae -->

![Midpoint circle algorithm for radius 10, after plotting (3, 10). The two candidates are E (4, 10) and SE (4, 9); the midpoint between them is (4, 9.5). The circle function there is 16 + 90.25 - 100 = 6.25, which is not negative, so the midpoint is outside the circle and SE is plotted. The integer version of the same decision value is p = 6](images/sweep-circle-midpoint.svg)

Radius 10, just after plotting $(3, 10)$. The midpoint $(4, 9.5)$ gives $f = 16 + 90.25 - 100 = 6.25 \ge 0$, so it lies outside the circle and SE is plotted. The integer decision value here is $p = 6$, which the update rule in the next section reaches as $-9 \to -6 \to -1 \to 6$.

## Midpoint circle: the start value and updates
<!-- bite: c34a71b1-18d1-4bf2-8a98-65e3e1e05dad -->

**Start value:** $p_0 = f(1, r - \tfrac12) = \tfrac54 - r$. **For integer $r$, use $p_0 = 1 - r$** (the $\tfrac14$ never changes a sign decision, since everything else is an integer).

**Updates** ($x_{k+1}$, $y_{k+1}$ are the *new* coordinates):

$$p_{k+1} = \begin{cases} p_k + 2x_{k+1} + 1 & \text{E chosen} \\ p_k + 2x_{k+1} + 1 - 2y_{k+1} & \text{SE chosen}\end{cases}$$

**Where they come from:** subtract $f$ at the old midpoint from $f$ at the new one. For E the change is $(x_k + 2)^2 - (x_k + 1)^2 = 2x_k + 3 = 2x_{k+1} + 1$. For $\mathrm{SE}$ there is an extra $(y_k - \tfrac32)^2 - (y_k - \tfrac12)^2 = -2y_k + 2 = -2y_{k+1}$.

## Midpoint circle: the steps
<!-- bite: f8dd0342-956c-4515-90af-ff24bf5dda9a -->
1. Input $r$ and centre $(x_c, y_c)$.
2. Set $x = 0$, $y = r$, $p = 1 - r$. Plot the eight symmetric points.
3. While $x < y$: $x \mathrel{+}= 1$. If $p < 0$, $p \mathrel{+}= 2x + 1$; otherwise $y \mathrel{-}= 1$ and $p \mathrel{+}= 2(x - y) + 1$. Plot the eight points.

## Midpoint circle worked: r = 10, centre at the origin
<!-- bite: dc84d96d-8cb0-4286-b7c5-1bbaf6045c04 -->

$p_0 = 1 - 10 = -9$.

| k | $p_k$ | Choice | Next $(x, y)$ | $p_{k+1}$ |
|---|---|---|---|---|
| start | | | (0, 10) | |
| 0 | −9 | E | (1, 10) | −9 + 2(1) + 1 = −6 |
| 1 | −6 | E | (2, 10) | −6 + 2(2) + 1 = −1 |
| 2 | −1 | E | (3, 10) | −1 + 2(3) + 1 = 6 |
| 3 | 6 | $\mathrm{SE}$ | (4, 9) | 6 + 2(4) + 1 − 2(9) = −3 |
| 4 | −3 | E | (5, 9) | −3 + 2(5) + 1 = 8 |
| 5 | 8 | $\mathrm{SE}$ | (6, 8) | 8 + 2(6) + 1 − 2(8) = 5 |
| 6 | 5 | $\mathrm{SE}$ | (7, 7) | 5 + 2(7) + 1 − 2(7) = 6 |

**Stop at $(7, 7)$ because $x = y$.** Octant pixels: $(0,10), (1,10), (2,10), (3,10), (4,9), (5,9), (6,8), (7,7)$. Mirror them for the full circle.

## Seeing the octant and its mirrors
<!-- bite: dde3af36-4912-412e-9a62-4eb335617174 -->

The dark pixels are the 8 from the table, from (0, 10) round to (7, 7). The algorithm only computes those. Every light pixel is one of them flipped or swapped, which is eight-way symmetry doing the rest of the work.

![Midpoint circle of radius 10: one dark octant of pixels from the top to the 45 degree point, mirrored into seven light copies around the red true circle.](images/midpoint-circle-r10.svg)

## Midpoint circle worked: r = 13
<!-- bite: 757e3702-653c-4917-9aac-edf7ee1c59d1 -->

$p_0 = -12$.

| x | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| y | 13 | 13 | 13 | 13 | 12 | 12 | 12 | 11 | 10 | 9 |
| p | −12 | −9 | −4 | 3 | −12 | −1 | 12 | 5 | 2 | 3 |

The octant ends at $(9, 9)$ on the diagonal.

## Midpoint circle: runnable check
<!-- bite: 54d410f1-ab79-4555-b744-62b3cf643eec -->

```python
# midpoint_circle.py — run: python3 midpoint_circle.py
def midpoint_circle_octant(r):
    x, y, p = 0, r, 1 - r
    pts = [(x, y)]
    while x < y:
        x += 1
        if p < 0:
            p += 2 * x + 1
        else:
            y -= 1
            p += 2 * (x - y) + 1
        pts.append((x, y))
    return pts

def eight_way(xc, yc, pts):
    out = set()
    for x, y in pts:
        out |= {(xc+x, yc+y), (xc-x, yc+y), (xc+x, yc-y), (xc-x, yc-y),
                (xc+y, yc+x), (xc-y, yc+x), (xc+y, yc-x), (xc-y, yc-x)}
    return out

print(midpoint_circle_octant(10))
print(len(eight_way(0, 0, midpoint_circle_octant(10))))
```

**Expected:** `[(0, 10), (1, 10), (2, 10), (3, 10), (4, 9), (5, 9), (6, 8), (7, 7)]`, then `56` — the full-circle pixel count. That is less than $8 \times 8 = 64$ because points on the axes and on the diagonal map onto each other, and the set merges the duplicates.

## 4. Bresenham's circle algorithm
<!-- bite: 916488de-ca52-463b-b7c8-b9448234feb8 -->

**Same structure, but the decision compares the squared distances of the two candidates from the circle:**

$$d = \left[(x+1)^2 + y^2 - r^2\right] + \left[(x+1)^2 + (y-1)^2 - r^2\right]$$

When $d < 0$, E is closer. Simplifying, with $(x, y)$ the pixel just plotted (before moving):

- **Start:** $d_0 = 3 - 2r$.
- **$d < 0$:** next pixel $(x + 1, y)$, and $d \mathrel{+}= 4x + 6$.
- **$d \ge 0$:** next pixel $(x + 1, y - 1)$, and $d \mathrel{+}= 4(x - y) + 10$.

For $r = 10$ it gives the same octant as the midpoint algorithm — and it does so for $r = 5, 10, 13, 17, 40$ (re-run). **Both use only integer additions.**

## Seeing Bresenham's circle decision
<!-- bite: 1eb5386d-8731-45a6-b4b5-d3dc51986ef3 -->

![Bresenham's circle algorithm for radius 10, after plotting (3, 10). For E (4, 10), x squared plus y squared minus r squared is +16: E is outside the circle. For SE (4, 9) it is -3: SE is just inside. Their sum d = 13 is not negative, so SE is nearer and is plotted, and d becomes 13 + 4(3 - 10) + 10 = -5](images/sweep-circle-bresenham.svg)

The same step with Bresenham's decision. E is outside the circle by 16 and SE is inside by 3, so $d = 16 + (-3) = 13 \ge 0$ and SE is plotted: the same pixel the midpoint test chose. From $d_0 = 3 - 20 = -17$ the values run $-17, -11, -1, 13$.

## 5. Ellipses
<!-- bite: b669d4c4-4538-47a3-9e89-ab9d09aaf8de -->

**The midpoint idea also works for ellipses**, but an ellipse has only **four-way symmetry**. Compute one quadrant, **split into two regions at the point where the curve's slope passes −1**: in region 1 (slope shallower than −1) step $x$; in region 2 step $y$ — the same "step the long axis" rule as lines.

## Common pitfalls
<!-- bite: cbf74ffc-90f8-4935-9f47-3fdd9d2775a5 -->

1. **Stopping the octant at the wrong place.** Stop when $x \ge y$; going further duplicates the next octant.
2. **Using $p_0 = 5/4 - r$ with integers.** Use $1 - r$.
3. **Mixing the two start values.** The midpoint algorithm starts at $p_0 = 1 - r$; Bresenham's starts at $d_0 = 3 - 2r$. Their updates differ too.

## Check your understanding
<!-- bite: 43261169-5806-40b0-906a-3892993bd3d6 -->

Try each one before you open the answer.

1. <!-- q: exact id="20e1223c" answer="-11" accept="−11" -->
   For the midpoint circle algorithm with r = 12, what is the starting decision parameter p₀ = 1 − r?

   <details><summary>Answer</summary>

   −11. Use 1 − r instead of 5/4 − r with integers: the ¼ never changes a sign decision.

   </details>

2. <!-- q: mcq id="05b52e70" -->
   The midpoint circle algorithm with r = 8 computes (0, 8), (1, 8), (2, 8), (3, 7), (4, 7), (5, 6) and then stops. Why does it stop there?

   - [x] The next step would take x past y, beyond the 45° line, and symmetry supplies the rest
   - [ ] The decision parameter became positive
   - [ ] A circle of radius 8 only has 6 pixels

   <details><summary>Answer</summary>

   The octant ends at the 45° line, where x would catch up with y. Every other pixel comes from the eight-way mirror images.

   </details>

3. <!-- q: exact id="52edb57e" answer="8" accept="eight" -->
   How many points on the circle do you get from each point computed in one octant?

   <details><summary>Answer</summary>

   8, by eight-way symmetry: swapping and negating the coordinates. An ellipse only has four-way symmetry.

   </details>

## Check your understanding: worked problems
<!-- bite: 2a751c8d-7662-4670-935a-9d9295901e2a -->

Work each one out on paper first, then type your answer.

1. <!-- q: gap id="52fca39a" answers="-4|−4;4" -->
   Fill in the gaps. Midpoint circle with r = 5: p₀ = ___, and the pixel computed at x = 3 has y = ___.

   <details><summary>Answer</summary>

   p₀ = 1 − 5 = −4. x = 1: p < 0, p = −1, y = 5. x = 2: p < 0, p = 4, y = 5. x = 3: p ≥ 0, so y = 4 and p = 4 + 2(3 − 4) + 1 = 3. Pixel (3, 4).

   </details>

2. <!-- q: exact id="6ba23d7f" answer="-13" accept="−13" -->
   Bresenham's circle algorithm with r = 8. What is the start value d₀ = 3 − 2r?

   <details><summary>Answer</summary>

   −13. 3 − 16 = −13.

   </details>

3. <!-- q: grid id="e022fe50" cols="7" rows="7" answer="0,5 1,5 2,5 3,4" given="0,5" axes="true" -->
   Midpoint circle, r = 5, centre at the origin. Light the octant the algorithm computes, from (0, 5) to the 45° point.

   <details><summary>Answer</summary>

   (0,5) (1,5) (2,5) (3,4). p goes −4 → −1 → 4 → 3: y stays for x = 1 and 2, then drops to 4 at x = 3. After that x would pass y, so the octant ends and symmetry does the rest.

   </details>

4. <!-- q: grid id="570bd300" cols="7" rows="7" answer="0,2 0,3 0,4 1,1 1,5 2,0 2,6 3,0 3,6 4,0 4,6 5,1 5,5 6,2 6,3 6,4" given="3,6 4,6 5,5" axes="true" -->
   A circle of radius 3 is centred on pixel (3, 3). Its computed octant is lit: (3,6) (4,6) (5,5). Use eight-way symmetry to light the rest of the circle.

   <details><summary>Answer</summary>

   16 pixels. Relative to the centre the octant is (0,3) (1,3) (2,2). Swapping and negating gives the other seven octants; the points on the axes and on the diagonals coincide with their mirrors, which is why it is 16 and not 24.

   </details>

## Practice — independent task
<!-- bite: 1d617cf2-adce-4aff-a84a-295ac5166cac -->

Write `bresenham_circle_octant(r)` from the rules in section 4, next to `midpoint_circle_octant` above. **Done when** the two return the same octant for $r = 5, 10, 13, 17$ and $40$, and `eight_way` turns the $r = 10$ octant into 56 pixels.

## Before moving on
<!-- bite: c79c215c-e51f-4ac3-921e-e328507d890d -->

You can draw a whole circle from one octant, trace the midpoint and Bresenham circle algorithms, and say why an ellipse needs two regions. **Next:** [[computer-graphics/10-polygon-filling|Polygon Filling]]. A circle so far is only its outline; next you colour in the inside of shapes.

## Related
<!-- bite: 55074018-c13e-4a52-9a75-776b0c6d48ff -->
- [[computer-graphics/07-line-drawing-and-antialiasing-5|Line Drawing 5: the midpoint view]]
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: 8d913885-f60c-4db7-a21c-ba9f06c0f775 -->

**Level:** Intermediate. **Covers:** Drawing circles with integers only: eight-way symmetry, the midpoint and Bresenham circle algorithms, and ellipses.

Part 1 of the course. Builds on the midpoint idea from [[computer-graphics/07-line-drawing-and-antialiasing-5|note 07]]. Polygon filling, which used to share this lesson, is now [[computer-graphics/10-polygon-filling|the next one]].
