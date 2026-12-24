---
id: 375629d4-8134-4c83-89e7-b53ab1fa7bdd
---

# Line Drawing and Antialiasing 5: The Midpoint View and Drawing Shapes

**The midpoint algorithm is Bresenham seen another way: test the point halfway between the two candidate pixels, and see which side of the line it falls on.**

## Before you start
<!-- bite: 934f540f-3e3b-4865-acfa-67c7f77a628d -->

You can trace Bresenham for any slope and direction ([[computer-graphics/06-line-drawing-and-antialiasing-4|part 4]]), and you know that a regular shape's corners can sit on a circle, using $\cos$ and $\sin$.

**After this lesson you will be able to:**
1. Explain the midpoint test and why it gives the same pixels as Bresenham.
2. Compare DDA, Bresenham and the midpoint algorithm.
3. Build a polygon and a regular $n$-gon from the line function, and draw dashed lines.

## What this part is about
<!-- bite: 5de6c9f2-6759-472b-83f7-807bec2499c5 -->

Parts 3 and 4 chose between two pixels by comparing two distances. There is a second way to ask the same question, and it is worth learning because the next lesson, circles, is built on it. Then we put the line function to work: once you can draw one line, you can draw any shape made of lines, solid or dashed.

## Think of it like this
<!-- bite: 34d7ae70-37c4-4085-a589-e33b87cf288d -->

Two pixels are fighting to be part of the line. Instead of measuring how far each one is from the line, put a pin exactly halfway between them. If the line passes below the pin, the bottom pixel wins; if above, the top one wins. Same answer as measuring, less work.

**Where the analogy stops working.** You can see which side of a pin a line passes. The computer finds out by putting the pin's coordinates into the line's equation and looking at the sign of the answer.

## Terms used in this part
<!-- bite: 9bf809a4-69ea-44e4-b4bb-b1774711d4cb -->

1. **Midpoint**: This is the point $M$ exactly halfway between the two candidate pixels, $(x_k + 1,\; y_k + \tfrac12)$ for a gentle line.
2. **Line function**: This is $F(x, y)$, the line's equation rearranged so it equals 0 on the line. Its sign tells you which side of the line a point is on.
3. **Polygon**: This is a closed shape made of straight sides, drawn by joining each corner (vertex) to the next.
4. **Regular n-gon**: This is a polygon with $n$ equal sides and equal angles, like a hexagon ($n = 6$). Its vertices lie on a circle.

## The midpoint line algorithm
<!-- bite: 04dafa87-8f3d-4f1f-989b-562fee5a94a4 -->

**Same result, different way of seeing it.** Write the line as $F(x, y) = dy\,x - dx\,y + dx\,b = 0$.

Points above the line give $F < 0$. Points below the line give $F > 0$.

**Evaluate $F$ at the midpoint between the two candidates**, $M = (x_k + 1,\; y_k + \tfrac12)$:

- $F(M) < 0$: the midpoint is above the line, so the line is nearer the lower pixel — plot $(x_k + 1, y_k)$.
- $F(M) \ge 0$: plot $(x_k + 1, y_k + 1)$.

Now make a whole-number score out of it. Multiply $F(M)$ by 2, and call the answer $d$: $d = 2F(M)$.

The start value is $d_0 = 2dy - dx$ — the same start value as Bresenham's $p_0$ in part 3.

After a lower pixel, add $2dy$. After an upper pixel, add $2(dy - dx)$. Open that bracket before you use it: $2(dy - dx) = 2dy - 2dx$. Then add that.

**For lines it is exactly Bresenham. Its advantage is that it extends to circles and ellipses** → [[computer-graphics/09-circle-drawing|note 09]].

## Seeing the midpoint test
<!-- bite: cda7ae38-01c6-4b4f-ad98-196d707a7c1a -->

The green dot is $M$, halfway between the two candidates. On the left the line passes below $M$, so $F(M) < 0$ and the lower pixel is chosen. On the right it passes above $M$, so $F(M) \ge 0$ and the upper pixel is chosen. The chosen pixel has the orange outline.

![The midpoint test. Left: the red line passes below the green midpoint M, so F(M) is negative and the lower candidate is chosen. Right: the line passes above M, so F(M) is zero or more and the upper candidate is chosen.](images/midpoint-test.svg)

## Midpoint worked: (2, 1) to (9, 4), with F(M) at every step
<!-- bite: 945c6f70-6a30-4d08-8624-11dda8746485 -->

**Knowns:** start $(2, 1)$, end $(9, 4)$. **Unknowns:** $F(x, y) = ?$, then $F(M)$ at each step.

Subtract the $x$ values: $dx = 9 - 2 = 7$. Subtract the $y$ values: $dy = 4 - 1 = 3$. Compare: $dy < dx$, so the line is gentle. Divide: $m = dy/dx = 3/7$.

Now find the constant $dx\,b$. First find $b$. The start point is on the line, so $b = y_0 - m x_0$. Put the start point $(2, 1)$ and $m = 3/7$ in: $b = 1 - \tfrac37(2)$. Multiply: $\tfrac37(2) = \tfrac67$. Subtract: $b = 1 - \tfrac67 = \tfrac17$. Now multiply by $dx$: $dx\,b = 7 \cdot \tfrac17 = 1$.

Put $dy = 3$, $dx = 7$ and $dx\,b = 1$ into $F(x, y) = dy\,x - dx\,y + dx\,b$. That gives $F(x, y) = 3x - 7y + 1$.

## Midpoint worked: checking $F$ on the end points
<!-- bite: 25983355-1d48-42ee-8c25-6c1cc60b7a27 -->

**Check it on the end points.** Put $x = 2$, $y = 1$ in: $F(2, 1) = 3(2) - 7(1) + 1$. Multiply: $3(2) = 6$ and $7(1) = 7$. Subtract: $6 - 7 = -1$. Add: $-1 + 1 = 0$. Now put $x = 9$, $y = 4$ in: $F(9, 4) = 3(9) - 7(4) + 1$. Multiply: $3(9) = 27$ and $7(4) = 28$. Subtract: $27 - 28 = -1$. Add: $-1 + 1 = 0$. Both end points lie on the line.

In the table, each $F(M)$ is worked in the same order: multiply $dy$ by the $x$ of $M$, multiply $dx$ by the $y$ of $M$, subtract, then add 1. Row 0, spelled out: $3(3) = 9$; $7(1.5) = 10.5$; $9 - 10.5 = -1.5$; $-1.5 + 1 = -0.5$. Every other row does the same four operations.

## Midpoint worked: the table, (2, 1) to (9, 4)
<!-- bite: d6759661-9005-4447-a9c5-a82b0c361593 -->

| k | Last pixel | $M$ | $F(M)$ | Next pixel |
|---|---|---|---|---|
| 0 | (2, 1) | (3, 1.5) | 9 − 10.5 = −1.5, then −1.5 + 1 = −0.5 | lower (3, 1) |
| 1 | (3, 1) | (4, 1.5) | 12 − 10.5 = 1.5, then 1.5 + 1 = 2.5 | upper (4, 2) |
| 2 | (4, 2) | (5, 2.5) | 15 − 17.5 = −2.5, then −2.5 + 1 = −1.5 | lower (5, 2) |
| 3 | (5, 2) | (6, 2.5) | 18 − 17.5 = 0.5, then 0.5 + 1 = 1.5 | upper (6, 3) |
| 4 | (6, 3) | (7, 3.5) | 21 − 24.5 = −3.5, then −3.5 + 1 = −2.5 | lower (7, 3) |
| 5 | (7, 3) | (8, 3.5) | 24 − 24.5 = −0.5, then −0.5 + 1 = 0.5 | upper (8, 4) |
| 6 | (8, 4) | (9, 4.5) | 27 − 31.5 = −4.5, then −4.5 + 1 = −3.5 | lower (9, 4) |

## Seeing F(M) on the grid
<!-- bite: 41f92ba8-3066-49e5-bba5-09014ea7530c -->

Each green dot is a midpoint $M$. Where the red line passes below the dot, $F(M)$ is negative and the pixel stays on its row. Where it passes above, $F(M) \ge 0$ and the pixel moves up (orange outline).

## Doubling $F(M)$ gives Bresenham's $p$
<!-- bite: 89ded321-5f24-4371-a37d-df974e88d61a -->

**Now double every $F(M)$** — multiply each value by 2, one at a time: $-0.5 \times 2 = -1$. $2.5 \times 2 = 5$. $-1.5 \times 2 = -3$. $1.5 \times 2 = 3$. $-2.5 \times 2 = -5$. $0.5 \times 2 = 1$. $-3.5 \times 2 = -7$.

That list — $-1, 5, -3, 3, -5, 1, -7$ — is $d = 2F(M)$. Check it against Bresenham's $p$ for this line, operation by operation. Start value: multiply, $2dy = 2(3) = 6$; subtract, $d_0 = 6 - 7 = -1$. After a lower pixel: add $2dy = 6$ (already multiplied above). After an upper pixel: multiply, $2dx = 2(7) = 14$; subtract, $2dy - 2dx = 6 - 14 = -8$; add $-8$. Same numbers, every step.

Doubling clears the halves, so the computer never needs a fraction.

![The midpoint algorithm from (2,1) to (9,4). Green dots mark the midpoint tested at each step; F(M) is written under each column: −0.5, 2.5, −1.5, 1.5, −2.5, 0.5, −3.5. After each F(M) of 0 or more, the next pixel moves up and is outlined in orange.](images/midpoint-2-1-to-9-4.svg)

## DDA vs Bresenham vs midpoint
<!-- bite: ed862a86-5bd7-4a0d-880d-406bd4801db8 -->

| Algorithm | Arithmetic | Main idea | Notes |
|---|---|---|---|
| DDA | Floating point | Step the long axis, add slope increments, round | Simple but slow; error builds up |
| Bresenham | Integers only | Decision parameter picks the closer pixel | Fast and exact |
| Midpoint | Integers only | Test the midpoint of the two candidates | Same as Bresenham for lines; generalises to circles |

## From lines to shapes
<!-- bite: 4f6c00e5-a5fa-4b17-a40a-f7355bda213b -->

**A polygon is a set of lines.** Call the line function for each pair of consecutive vertices, and for the last vertex back to the first — the `% n` closes the shape:

```python
def draw_polygon(vertices, draw_line):
    n = len(vertices)
    for i in range(n):
        x0, y0 = vertices[i]
        x1, y1 = vertices[(i + 1) % n]
        draw_line(x0, y0, x1, y1)
```

**A regular $n$-gon's vertices lie on a circle, spaced $360°/n$ apart:**

$$x_i = x_c + r\cos\!\left(\theta_0 + i\,\tfrac{360°}{n}\right),\qquad y_i = y_c + r\sin\!\left(\theta_0 + i\,\tfrac{360°}{n}\right),\qquad i = 0,\dots,n-1$$

Round each vertex to integers before passing it to the line function. A hexagon has $n = 6$, so the vertices are 60° apart.

## Seeing a hexagon built from lines
<!-- bite: aefbd5b9-0002-4534-8c3a-abad85b03c82 -->

Here is a small hexagon: centre $(10, 10)$, radius 8, $\theta_0 = 0$. The six vertices are 60° apart; rounded to whole pixels they are $(18,10)$, $(14,17)$, $(6,17)$, $(2,10)$, $(6,3)$ and $(14,3)$. Each pair is then joined by one Bresenham line.

![A regular hexagon on a pixel grid, centred at (10, 10) with radius 8. The six computed vertices (18,10), (14,17), (6,17), (2,10), (6,3) and (14,3) are outlined in orange, joined by six blue Bresenham lines.](images/hexagon-from-lines.svg)

## Polygon worked: a pentagon pointing up
<!-- bite: d651c19c-d84a-43b0-a93c-68594126fb38 -->

**Knowns:** $n = 5$, centre $(10, 10)$, $r = 8$, $\theta_0 = 90°$ (the first vertex straight up). **Unknowns:** the angle step $= ?$, the five vertices $= ?$

Divide: angle step $= 360°/5 = 72°$. Put each angle into $x_i = 10 + 8\cos\theta$ and $y_i = 10 + 8\sin\theta$ — multiply first, then add, then round to the nearest whole pixel:

| i | $\theta$ | $x$ | $y$ | Vertex |
|---|---|---|---|---|
| 0 | 90° | 10 + 8(0) = 10 + 0 = 10 | 10 + 8(1) = 10 + 8 = 18 | (10, 18) |
| 1 | 162° | 10 + 8(−0.951) = 10 − 7.608 = 2.39 | 10 + 8(0.309) = 10 + 2.472 = 12.47 | (2, 12) |
| 2 | 234° | 10 + 8(−0.588) = 10 − 4.704 = 5.30 | 10 + 8(−0.809) = 10 − 6.472 = 3.53 | (5, 4) |
| 3 | 306° | 10 + 8(0.588) = 10 + 4.704 = 14.70 | 10 + 8(−0.809) = 10 − 6.472 = 3.53 | (15, 4) |
| 4 | 378° − 360° = 18° | 10 + 8(0.951) = 10 + 7.608 = 17.61 | 10 + 8(0.309) = 10 + 2.472 = 12.47 | (18, 12) |

Then five line calls: $(10,18)\to(2,12)$, $(2,12)\to(5,4)$, $(5,4)\to(15,4)$, $(15,4)\to(18,12)$, and $(18,12)\to(10,18)$, the one `% n` adds to close the shape.

## Seeing the pentagon
<!-- bite: eee6f95b-6d3c-475d-bffb-c8a146ded0ab -->

$\theta_0 = 90°$ puts one vertex on top and makes the bottom side flat. **Check the rounding by symmetry:** the shape is a mirror image about $x = 10$, so the rounded vertices must be too. $2$ and $18$ are both 8 from 10; $5$ and $15$ are both 5 from 10. If one side had rounded differently, you would have made a slip.

![A regular pentagon on a pixel grid, centred at (10, 10) with radius 8, first vertex straight up. The five rounded vertices (10,18), (2,12), (5,4), (15,4) and (18,12) are outlined in orange and joined by five blue Bresenham lines; the bottom side is flat.](images/pentagon-from-lines.svg)

## Dashed (styled) lines
<!-- bite: 0809b9f1-87b2-47cb-8295-733e949db7df -->

**Count pixels along the line, and plot one only when its position in the repeating pattern falls in the "on" part:**

```python
def dashed_pixels(pixels, on=4, off=3):
    """Keep `on` pixels, skip `off` pixels, and repeat."""
    return [p for k, p in enumerate(pixels) if k % (on + off) < on]
```

For a horizontal line of 14 pixels ($x = 0$ to $13$) with on = 4, off = 3, this keeps $x = 0$–$3$ and $x = 7$–$10$. To toggle styles, add an option that either plots every pixel or applies this filter. **For a rectangle, decide whether the pattern restarts at each corner or carries on around it** — and say which.

## Seeing the dash pattern
<!-- bite: 2adf0432-0e64-4573-9ac4-d1007e089fc8 -->

The same 14-pixel line. The orange number above each pixel is its position in the pattern, $k \bmod 7$. Positions 0 to 3 are "on" and get drawn; 4, 5 and 6 are "off" and are skipped.

![A 14-pixel horizontal line with on = 4 and off = 3. Above each pixel is k mod 7: 0 1 2 3 4 5 6 0 1 2 3 4 5 6. Pixels 0 to 3 and 7 to 10 are drawn in blue; 4 to 6 and 11 to 13 are left empty.](images/dashed-line-4-3.svg)

## Dashes worked: a sloped line, (0, 0) to (11, 4)
<!-- bite: 138f39a0-b677-426b-85c2-33a4a5b917fe -->

**Knowns:** $(0, 0)$ to $(11, 4)$, on $= 3$, off $= 2$. **Unknowns:** Bresenham's pixels, $k \bmod 5$ for each, which are drawn.

**Step 1, the pixels.** Subtract the $x$ values: $dx = 11 - 0 = 11$. Subtract the $y$ values: $dy = 4 - 0 = 4$. Find $p_0$: multiply, $2dy = 2(4) = 8$; subtract, $p_0 = 8 - 11 = -3$. Stay update: $2dy = 8$ (already multiplied), add $+8$. Go-up update: multiply, $2dx = 2(11) = 22$; subtract, $8 - 22 = -14$; add $-14$. The 12 pixels are $(0,0)$ $(1,0)$ $(2,1)$ $(3,1)$ $(4,1)$ $(5,2)$ $(6,2)$ $(7,3)$ $(8,3)$ $(9,3)$ $(10,4)$ $(11,4)$.

**Step 2, the pattern.** It repeats every $3 + 2 = 5$ pixels. Number the pixels $k = 0, 1, \dots, 11$ in the order they are drawn and keep those with $k \bmod 5 < 3$:

| $k$ | 0–2 | 3–4 | 5–7 | 8–9 | 10–11 |
|---|---|---|---|---|---|
| $k \bmod 5$ | 0 1 2 | 3 4 | 0 1 2 | 3 4 | 0 1 |
| | on | off | on | off | on |
| Pixels | (0,0) (1,0) (2,1) | (3,1) (4,1) | (5,2) (6,2) (7,3) | (8,3) (9,3) | (10,4) (11,4) |

## Seeing the sloped dashes
<!-- bite: 07f8a7ea-08c5-4c3b-b7f8-17da4155a7fa -->

**$k$ counts pixels along the line, not $x$.** On this gentle line the two happen to match, because there is one pixel per column. On a steep line there is one pixel per row, so counting $x$ would put the dashes in the wrong place. Count the list Bresenham gives you.

A dash of 3 pixels also looks a little longer on a slope than on a flat line, because a diagonal step is $\sqrt{2} \approx 1.41$ pixels long, not 1.

![A dashed line from (0,0) to (11,4) with on = 3 and off = 2. Each of Bresenham's 12 pixels carries its k mod 5: 0 1 2 3 4 0 1 2 3 4 0 1. Pixels with 0, 1 or 2 are drawn in blue; pixels with 3 or 4, at (3,1), (4,1), (8,3) and (9,3), are skipped.](images/dashed-sloped-0-0-to-11-4.svg)

## Common pitfalls
<!-- bite: abf01d3f-2f53-44c9-9cd4-5716c42d5438 -->

1. **Mixing up the midpoint signs.** With $F = dy\,x - dx\,y + dx\,b$, a point *above* the line gives $F < 0$. So $F(M) < 0$ means the line is below $M$: choose the lower pixel.
2. **Forgetting to close the polygon.** The last vertex joins back to the first; that is what `% n` does.
3. **Drawing vertices before rounding.** Round each vertex to whole pixels first, then pass it to the line function.
4. **Not saying where the dash pattern restarts** on a rectangle: at each corner, or carried on around it.
5. **Leaving out the constant $dx\,b$** when the line doesn't start at the origin. Check $F$ on the start and end points: both must give 0.
6. **Cutting vertices down instead of rounding.** `int(17.61)` gives 17, but the nearest pixel is 18. Round, then check the symmetry. Also make sure your calculator is in degrees when you use 72° or 60°.
7. **Counting dash positions by $x$.** Count pixels in the order the line function draws them; on a steep line $x$ hardly changes.

## Check your understanding
<!-- bite: 617ea04c-8f5e-4fca-9f59-e8d4ef7a2650 -->

Try each one before you open the answer.

1. <!-- q: mcq id="65967441" -->
   For a gentle line, the line function at the midpoint is F(M) = −3. Which pixel does the midpoint algorithm plot next?

   - [x] The lower one, $(x_k + 1, y_k)$
   - [ ] The upper one, $(x_k + 1, y_k + 1)$
   - [ ] Both, because the line is close to M

   <details><summary>Answer</summary>

   The lower one. F(M) < 0 means M is above the line, so the line is nearer the lower candidate.

   </details>

2. <!-- q: exact id="e32c336c" answer="-2" accept="−2" -->
   The midpoint algorithm draws (0, 0) to (8, 3). What is its starting value d₀ = 2dy − dx?

   <details><summary>Answer</summary>

   −2. Subtract the $x$ values: $dx = 8 - 0 = 8$. Subtract the $y$ values: $dy = 3 - 0 = 3$. Multiply: $2dy = 2(3) = 6$. Subtract: $d_0 = 6 - 8 = -2$. It is the same start value as Bresenham's $p_0$, because for lines the two algorithms are the same.

   </details>

3. <!-- q: mcq id="d769eb54" -->
   Which line algorithm extends naturally to drawing circles and ellipses?

   - [ ] DDA
   - [ ] Bresenham's distance comparison
   - [x] The midpoint algorithm

   <details><summary>Answer</summary>

   The midpoint algorithm. Testing the sign of a function at the midpoint works for any curve with an equation, such as x² + y² − r² for a circle.

   </details>

4. <!-- q: exact id="ec31b841" answer="45" -->
   You draw a regular octagon (8 sides) from its vertices on a circle. How many degrees apart are the vertices?

   <details><summary>Answer</summary>

   45. The vertices are spaced 360°/n apart, and 360/8 = 45.

   </details>

5. <!-- q: grid id="ddafc0e5" cols="12" rows="1" answer="0,0 1,0 2,0 5,0 6,0 7,0 10,0 11,0" axes="true" -->
   A horizontal line of 12 pixels (x = 0 to 11) is drawn dashed with on = 3, off = 2. Light the pixels that are drawn.

   <details><summary>Answer</summary>

   x = 0, 1, 2, 5, 6, 7, 10, 11. The pattern repeats every 3 + 2 = 5 pixels, and a pixel is kept when k mod 5 < 3.

   </details>

6. <!-- q: gap id="fbb7774a" answers="0;3" -->
   The midpoint algorithm draws (1, 2) to (7, 5), with F(x, y) = dy·x − dx·y + dx·b. Fill in the gaps. At the first midpoint, M = (2, 2.5), F(M) = ___, so the next pixel is (2, ___).

   <details><summary>Answer</summary>

   Subtract the $x$ values: $dx = 7 - 1 = 6$. Subtract the $y$ values: $dy = 5 - 2 = 3$. Find $b$: multiply, $\tfrac12(1) = 0.5$; subtract, $b = 2 - 0.5 = 1.5$. Multiply: $dx \cdot b = 6 \times 1.5 = 9$. So $F(x, y) = 3x - 6y + 9$. Put $M = (2, 2.5)$ in: $F(2, 2.5) = 3(2) - 6(2.5) + 9$. Multiply: $3(2) = 6$ and $6(2.5) = 15$. Subtract: $6 - 15 = -9$. Add: $-9 + 9 = 0$. That is 0 or more (the line passes exactly through $M$), so take the upper pixel: $(2, 3)$.

   </details>

7. <!-- q: gap id="93112601" answers="-5|−5;-1|−1;3" -->
   The midpoint algorithm draws (0, 0) to (9, 2). Fill in the gaps. d₀ = ___, d₁ = ___, d₂ = ___.

   <details><summary>Answer</summary>

   Subtract the $x$ values: $dx = 9 - 0 = 9$. Subtract the $y$ values: $dy = 2 - 0 = 2$. Multiply: $2dy = 2(2) = 4$. Subtract: $d_0 = 4 - 9 = -5$. Negative, so take the lower pixel. Add the stay update, $2dy = 4$ (already multiplied): $d_1 = -5 + 4 = -1$. Negative again, so take the lower pixel again. Add 4 again: $d_2 = -1 + 4 = 3$.

   </details>

8. <!-- q: gap id="d8163759" answers="27;27" -->
   A regular octagon has centre (20, 20), radius 10 and θ₀ = 0°. Fill in the gaps. Vertex i = 1, rounded to whole pixels, is (___, ___).

   <details><summary>Answer</summary>

   Divide: angle step $= 360°/8 = 45°$. Add it to $\theta_0 = 0°$: vertex 1 is at $45°$. For $x$: multiply, $10 \cos 45° = 7.07$; add, $x = 20 + 7.07 = 27.07$; round, $27$. For $y$: multiply, $10 \sin 45° = 7.07$; add, $y = 20 + 7.07 = 27.07$; round, $27$. Vertex 1 is $(27, 27)$.

   </details>

9. <!-- q: grid id="db560655" cols="8" rows="3" answer="0,0 1,0 3,1 4,1 6,2 7,2" line="0,0 7,2" axes="true" -->
   The line (0, 0) to (7, 2) is drawn dashed with on = 2, off = 1. Light the pixels that are drawn.

   <details><summary>Answer</summary>

   (0,0) (1,0) (3,1) (4,1) (6,2) (7,2). Bresenham gives (0,0) (1,0) (2,1) (3,1) (4,1) (5,1) (6,2) (7,2). Its start value: multiply, $2dy = 2(2) = 4$; subtract, $p_0 = 4 - 7 = -3$. Add the pattern parts: on + off $= 2 + 1 = 3$, so the pattern repeats every 3 pixels. Keep $k \bmod 3 < 2$. So $k = 2$ and $k = 5$ are skipped — at $(2,1)$ and $(5,1)$.

   </details>

10. <!-- q: exact id="6a8af807" answer="14" -->
    A line of 20 pixels is drawn dashed with on = 5, off = 3. How many pixels are drawn?

    <details><summary>Answer</summary>

    14. Add the pattern parts: on + off $= 5 + 3 = 8$, so the pattern repeats every 8 pixels. $k = 0$–$4$ is one full dash of 5 pixels. $k = 8$–$12$ is a second full dash of 5. $k = 16$–$19$ is a third dash cut short at 4 pixels. Add them one at a time: $5 + 5 = 10$, then $10 + 4 = 14$.

    </details>

## Practice: independent tasks
<!-- bite: 21eb6801-a109-4cef-b222-a536a1c83080 -->

1. **A regular hexagon** centred at $(100, 100)$, radius 50, from six vertices you compute yourself.
2. **A dashed rectangle** with vertices $(50,50)$, $(200,50)$, $(200,150)$, $(50,150)$ and a toggle between solid and dashed.
3. **A DDA-versus-Bresenham viewer** that draws the same line both ways in different colours (or offset), so you can compare end points and smoothness. Try a line thousands of pixels long and look for part 2's drift.

All of these are collected, with the rest of the paper, in the [[computer-graphics/37-ssg-511-question-bank|question bank]].

## Before moving on
<!-- bite: 54089328-aeba-47ec-a38c-855cdc19d3fd -->

You can explain the midpoint test, compare the three line algorithms, and build polygons and dashed lines from the line function. **Next:** [[computer-graphics/08-line-drawing-and-antialiasing-6|Line Drawing and Antialiasing 6: Antialiasing]]. Every line in these five parts has a staircase edge; the last part makes it look smooth.

## Related
<!-- bite: c99b1cf6-3736-4687-90d0-7dc70dd06e73 -->

- [[computer-graphics/09-circle-drawing|Circle Drawing]] — where the midpoint idea earns its keep
- [[computer-graphics/08-line-drawing-and-antialiasing-6|Line Drawing and Antialiasing 6]] — antialiasing
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: 9fadddd7-b798-4a48-a876-64377889f489 -->

**Level:** Intermediate. **Covers:** The midpoint line algorithm and how it matches Bresenham, worked with $F(M)$ at every step; a comparison of the three line algorithms; polygons and regular $n$-gons from the line function (a hexagon and a pentagon worked); and dashed lines, flat and sloped.

Part 5 of 6 on line drawing and antialiasing, in Part 1 of the course.

**Checked:** the three extra worked examples (midpoint, pentagon, sloped dashes) are asserted step by step before their pictures are drawn by `scripts/diagrams/cg_more_examples.py`, which also checks that $2F(M)$ equals Bresenham's $p$ at every step. The quiz answers were checked with the same code.
