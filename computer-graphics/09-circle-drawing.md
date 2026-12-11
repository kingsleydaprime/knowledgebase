---
id: b638438e-35cc-4fa8-b880-be87378ae2df
---

# Circle Drawing

A circle has to be drawn on the pixel grid with whole numbers, just like a line.

## Before you start
<!-- bite: 40f55116-6732-497e-ade9-a693e2726f24 -->

You can trace a Bresenham line table ([[computer-graphics/05-line-drawing-and-antialiasing-3|note 05]]), you know the midpoint test ([[computer-graphics/07-line-drawing-and-antialiasing-5|note 07]]), and you know $x^2 + y^2 = r^2$ is a circle.

**After this note you will be able to:**
1. Use eight-way symmetry to draw a full circle from one octant, at any centre.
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

## Midpoint circle worked: r = 6, centre at (8, 7)
<!-- bite: 0afe1f16-e8dd-4e17-bfd7-2f6d0bd167f7 -->

Most circles on a screen are not centred at $(0, 0)$. Draw the circle of radius 6 centred at $(8, 7)$.

**Formula.** Run the algorithm as if the centre were $(0, 0)$, then add the centre to each of the eight mirrors: $(x_c \pm x,\ y_c \pm y)$ and $(x_c \pm y,\ y_c \pm x)$.

**Knowns:** $r = 6$, $(x_c, y_c) = (8, 7)$, $p_0 = 1 - 6 = -5$. **Unknowns:** the octant $= ?$, then its screen pixels $= ?$

| k | $p_k$ | Choice | Next $(x, y)$ | $p_{k+1}$ |
|---|---|---|---|---|
| start | | | (0, 6) | |
| 0 | −5 | E | (1, 6) | −5 + 2(1) + 1 = −2 |
| 1 | −2 | E | (2, 6) | −2 + 2(2) + 1 = 3 |
| 2 | 3 | $\mathrm{SE}$ | (3, 5) | 3 + 2(3) + 1 − 2(5) = 0 |
| 3 | 0 | $\mathrm{SE}$ | (4, 4) | 0 + 2(4) + 1 − 2(4) = 1 |

**Stop at $(4, 4)$ because $x = y$.** The octant is $(0,6), (1,6), (2,6), (3,5), (4,4)$, still around $(0, 0)$. Next it moves to the screen.

## Moving the octant to the centre (8, 7)
<!-- bite: ed39b391-db0d-4e37-b931-15ed4132ea6e -->

Each octant point gives eight screen pixels: swap and negate it, then add the centre $(8, 7)$. For $(3, 5)$:

| Mirror | $(x_c + x, y_c + y)$ | $(x_c - x, y_c + y)$ | $(x_c + x, y_c - y)$ | $(x_c - x, y_c - y)$ |
|---|---|---|---|---|
| Pixel | (11, 12) | (5, 12) | (11, 2) | (5, 2) |
| **Mirror** | $(x_c + y, y_c + x)$ | $(x_c - y, y_c + x)$ | $(x_c + y, y_c - x)$ | $(x_c - y, y_c - x)$ |
| **Pixel** | (13, 10) | (3, 10) | (13, 4) | (3, 4) |

Do the same for the other four octant points. The whole circle is 32 pixels: $5 \times 8 = 40$, less the copies that land on each other at $(0, 6)$ and $(4, 4)$.

## Seeing the circle moved to its centre
<!-- bite: 0a4e6e0a-4bf6-4984-a802-4e1c718be0df -->

The dark pixels are the octant, shifted up and right by $(8, 7)$. The orange outlines are the eight pixels that come from the single point $(3, 5)$: one in each octant, all the same distance from the green centre.

![Midpoint circle of radius 6 centred at (8, 7): 32 pixels around a red true circle. Dark: the octant (0,6) (1,6) (2,6) (3,5) (4,4) moved to the centre. Orange outlines: the eight copies of (3, 5) at (11,12), (5,12), (11,2), (5,2), (13,10), (3,10), (13,4) and (3,4).](images/midpoint-circle-r6-centre-8-7.svg)

## Midpoint circle worked: r = 9, ties and the last step
<!-- bite: a8315580-1875-4aaa-a0f3-f125674a0c0d -->

Two things can surprise you on a circle of radius 9: $p$ lands exactly on 0, and the last step crosses the 45° line.

**Formula.** $p_0 = 1 - r$. $p < 0$: E, $p \mathrel{+}= 2x_{k+1} + 1$. $p \ge 0$: $\mathrm{SE}$, $p \mathrel{+}= 2x_{k+1} + 1 - 2y_{k+1}$.

**Knowns:** $r = 9$, $p_0 = 1 - 9 = -8$. **Unknown:** the octant $= ?$

| k | $p_k$ | Choice | Next $(x, y)$ | $p_{k+1}$ |
|---|---|---|---|---|
| start | | | (0, 9) | |
| 0 | −8 | E | (1, 9) | −8 + 2(1) + 1 = −5 |
| 1 | −5 | E | (2, 9) | −5 + 2(2) + 1 = 0 |
| 2 | 0 | $\mathrm{SE}$ | (3, 8) | 0 + 2(3) + 1 − 2(8) = −9 |
| 3 | −9 | E | (4, 8) | −9 + 2(4) + 1 = 0 |
| 4 | 0 | $\mathrm{SE}$ | (5, 7) | 0 + 2(5) + 1 − 2(7) = −3 |
| 5 | −3 | E | (6, 7) | −3 + 2(6) + 1 = 10 |
| 6 | 10 | $\mathrm{SE}$ | (7, 6) | |

## The two ties and the last step, r = 9
<!-- bite: e44682c2-de62-4a9a-b3c0-27cd04d2a9f9 -->

**The ties.** At $k = 2$ and $k = 4$, $p = 0$: the midpoint sits exactly on the circle. The rule says $p \ge 0$ means $\mathrm{SE}$, so $y$ drops both times.

**The last step.** $(6, 7)$ still has $x < y$, so the loop runs once more and lands on $(7, 6)$, where $x > y$. That is $(6, 7)$ with its coordinates swapped, so eight-way symmetry already gives it. The octant is the 7 pixels from $(0, 9)$ to $(6, 7)$.

## Seeing the ties and the last step
<!-- bite: 2d7f249f-76b0-48d1-999a-eafef23093db -->

The value under each pixel is its $p$, the one that picks the next pixel. Orange values are 0 or more, and the pixel after each one has dropped a row. The grey outline is $(7, 6)$: past the dashed 45° line, so it adds nothing new.

![Midpoint circle of radius 9: the octant (0,9) (1,9) (2,9) (3,8) (4,8) (5,7) (6,7) along a red quarter circle, with p = −8, −5, 0, −9, 0, −3, 10 under the pixels. p = 0 at (2,9) and (4,8) counts as zero or more, so y drops. The last step lands on (7,6), past the dashed 45 degree line, drawn as a grey outline because it is (6,7) swapped.](images/midpoint-circle-r9.svg)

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

## Bresenham circle worked: r = 7
<!-- bite: 0ab4f448-c99a-4085-989b-7dde263e7c5b -->

**Formula.** $d_0 = 3 - 2r$. With $(x, y)$ the pixel just plotted: $d < 0$, go to $(x + 1, y)$ and $d \mathrel{+}= 4x + 6$; $d \ge 0$, go to $(x + 1, y - 1)$ and $d \mathrel{+}= 4(x - y) + 10$.

**Knowns:** $r = 7$, $d_0 = 3 - 2(7) = -11$. **Unknown:** the octant $= ?$

| Plotted $(x, y)$ | $d$ | Choice | Next $(x, y)$ | New $d$ |
|---|---|---|---|---|
| (0, 7) | −11 | E | (1, 7) | −11 + 4(0) + 6 = −5 |
| (1, 7) | −5 | E | (2, 7) | −5 + 4(1) + 6 = 5 |
| (2, 7) | 5 | $\mathrm{SE}$ | (3, 6) | 5 + 4(2 − 7) + 10 = −5 |
| (3, 6) | −5 | E | (4, 6) | −5 + 4(3) + 6 = 13 |
| (4, 6) | 13 | $\mathrm{SE}$ | (5, 5) | 13 + 4(4 − 6) + 10 = 15 |

**Stop at $(5, 5)$ because $x = y$.** Octant: $(0,7), (1,7), (2,7), (3,6), (4,6), (5,5)$.

## Bresenham against midpoint, r = 7
<!-- bite: fa71e64f-5222-47e2-b959-65535ef0f356 -->

The midpoint algorithm gives the same six pixels from $p = -6, -3, 2, -3, 6$: different numbers, same signs, same choices.

**Watch the $x$ and $y$ in the update.** Bresenham's update uses the pixel *before* the move (the row's first column). The midpoint update uses the pixel *after* it. Mixing them up is the usual exam slip.

## Seeing Bresenham's circle, r = 7
<!-- bite: b074f37d-010f-4378-9581-2ea8a43a62cc -->

Each value under a pixel is the $d$ worked out there. Negative (black) keeps the next pixel on the same row; zero or more (orange) drops it a row, and that dropped pixel has an orange outline.

![Bresenham circle of radius 7: the octant (0,7) (1,7) (2,7) (3,6) (4,6) (5,5) along a red quarter circle, ending on the dashed 45 degree line. Under each pixel its d: −11, −5, 5, −5, 13, 15. Negative: stay on the row. Zero or more: drop a row.](images/bresenham-circle-r7.svg)

## 5. Ellipses
<!-- bite: b669d4c4-4538-47a3-9e89-ab9d09aaf8de -->

**The midpoint idea also works for ellipses**, but an ellipse has only **four-way symmetry**. Compute one quadrant, **split into two regions at the point where the curve's slope passes −1**: in region 1 (slope shallower than −1) step $x$; in region 2 step $y$ — the same "step the long axis" rule as lines.

## Common pitfalls
<!-- bite: cbf74ffc-90f8-4935-9f47-3fdd9d2775a5 -->

1. **Stopping the octant at the wrong place.** Stop when $x \ge y$; going further duplicates the next octant.
2. **Using $p_0 = 5/4 - r$ with integers.** Use $1 - r$.
3. **Mixing the two start values.** The midpoint algorithm starts at $p_0 = 1 - r$; Bresenham's starts at $d_0 = 3 - 2r$. Their updates differ too.
4. **Treating $p = 0$ as E.** Zero means the midpoint is exactly on the circle, and the rule is $p \ge 0 \Rightarrow \mathrm{SE}$. So $y$ drops.
5. **Starting at the centre's coordinates.** Run the octant around $(0, 0)$ with $p_0 = 1 - r$, and add $(x_c, y_c)$ only when you plot. The decision values never see the centre.
6. **Keeping a pixel past the diagonal as new.** If the last step lands where $x > y$, like $(7, 6)$ for $r = 9$, it is the previous pixel swapped. It is already one of the mirrors.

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

5. <!-- q: exact id="51e143a4" answer="6" accept="six" -->
   Midpoint circle with r = 7, centre at the origin, p₀ = 1 − r. What is y for the pixel the algorithm computes at x = 4?

   <details><summary>Answer</summary>

   6. p₀ = −6. x = 1: p < 0, so E, y = 7, p = −6 + 2(1) + 1 = −3. x = 2: E, y = 7, p = −3 + 5 = 2. x = 3: p ≥ 0, so SE, y = 6, p = 2 + 2(3) + 1 − 2(6) = −3. x = 4: p < 0, so E, y stays 6. Pixel (4, 6).

   </details>

6. <!-- q: gap id="a6f87d07" answers="-9|−9;-3|−3;7" -->
   Bresenham's circle algorithm with r = 6 starts at (0, 6) with d₀ = 3 − 2r. Each step uses the pixel just plotted: d < 0 adds 4x + 6, d ≥ 0 adds 4(x − y) + 10. Fill in the gaps: d₀ = ___, the d at (1, 6) is ___, and the d at (2, 6) is ___.

   <details><summary>Answer</summary>

   d₀ = 3 − 12 = −9. It is negative, so the next pixel is (1, 6) and d = −9 + 4(0) + 6 = −3. Still negative, so the next pixel is (2, 6) and d = −3 + 4(1) + 6 = 7. Now d ≥ 0, so the pixel after that drops to (3, 5).

   </details>

7. <!-- q: gap id="2d4100f6" answers="13;12" -->
   A circle is centred at (20, 15). Its octant, computed around the origin, contains the point (3, 7). Fill in the gaps for the mirror that swaps the coordinates and subtracts both from the centre, (20 − y, 15 − x): x = ___, y = ___.

   <details><summary>Answer</summary>

   x = 20 − 7 = 13 and y = 15 − 3 = 12, so the pixel is (13, 12). This mirror swaps the coordinates and negates both, then adds the centre.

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

**Level:** Intermediate. **Covers:** Drawing circles with integers only: eight-way symmetry, the midpoint and Bresenham circle algorithms, and ellipses. Worked: the midpoint octant for r = 10, 13, 9 (two p = 0 ties and a last step past the diagonal) and an off-centre r = 6 circle at (8, 7) mirrored to the screen; Bresenham's octant for r = 7 with every d.

**Checked:** the three newer worked examples are asserted step by step (every p or d, the eight mirrors of (3, 5), the 32-pixel count, every pixel within half a pixel of the circle, and Bresenham and midpoint agreeing for r = 7) before their pictures are drawn by `scripts/diagrams/cg_more_examples.py`. The quiz answers were checked with the same code.

Part 1 of the course. Builds on the midpoint idea from [[computer-graphics/07-line-drawing-and-antialiasing-5|note 07]]. Polygon filling, which used to share this lesson, is now [[computer-graphics/10-polygon-filling|the next one]].
