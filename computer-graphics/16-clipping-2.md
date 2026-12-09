---
id: 4f8fe5a8-0f6b-429e-b3c8-98c33e4aabfc
---

# Clipping 2: Cyrus–Beck and Liang–Barsky

Parametric clipping finds the visible part of a line as a range of one number, $t$, in one pass.

## Before you start
<!-- bite: eb2ce9a2-b39d-4c70-9839-9d112d2bed8c -->

You can clip a line with Cohen–Sutherland ([[computer-graphics/15-clipping-1|Clipping 1]]), take a dot product, and write a line as $P(t) = P_0 + t(P_1 - P_0)$ ([[mathematics/04-linear-algebra/02-vectors/02-vectors-2|maths Vectors 2]]).

**After this note you will be able to:**
1. Explain Cyrus–Beck: entering and leaving edges, $t_E$ and $t_L$.
2. Clip a line with Liang–Barsky and get the same answer as Cohen–Sutherland.
3. Say why Liang–Barsky is Cyrus–Beck for a rectangle, and when to use each method.
4. Describe how to clip against a 3D frustum and how to clip a Bézier curve.

## What parametric clipping is
<!-- bite: 8ab807e5-fe89-4207-b8a7-c6688cd5f80b -->

Parametric clipping writes the line with a number $t$ that runs from 0 at one end to 1 at the other, and turns every window edge into a limit on $t$. The visible part is whatever range of $t$ is left once all the limits are applied. Unlike [[computer-graphics/15-clipping-1|Cohen–Sutherland]], it never cuts and re-tests: both ends are found in one pass.

Next: an everyday picture, then the words you need.

## Think of it like this
<!-- bite: cdb5d125-e0b6-49b5-8e27-a4157d27271b -->

Walk along the line with a stopwatch that reads 0 at the start and 1 at the end. Each edge of the window tells you one thing: either "you can't be inside before time …" or "you must be out by time …". Keep the latest "not before" and the earliest "out by". If "not before" comes after "out by", you were never inside.

**Where the analogy stops working.** A walk through a room can go in, out, and in again if the room is L-shaped. These methods assume one way in and one way out, which is only true for convex windows.

## Terms used in parametric clipping
<!-- bite: 2ec4a97a-0aad-4b86-a51d-2c751cc6d1f2 -->

1. **Parametric line**: This is a line written as $P(t) = P_0 + t(P_1 - P_0)$, so $t = 0$ is the start, $t = 1$ is the end, and values between are points on the segment.
2. **Outward normal**: This is a vector perpendicular to a window edge, pointing out of the window.
3. **Entering / leaving**: These describe whether a line, travelling from $P_0$ to $P_1$, is crossing a window edge from outside to inside (entering) or inside to outside (leaving).

## 1. Cyrus–Beck
<!-- bite: 4cf62ec7-e03e-49d3-937c-9e9c45df3391 -->

**A parametric method that works for any convex window, not just rectangles.** (Spelled *Cyrus–Beck*, not "Cyrus Back".)

Write the line as $P(t) = P_0 + tD$, with $D = P_1 - P_0$ and $t \in [0, 1]$. **For each window edge $i$, take an outward normal $N_i$ and any point $P_{E_i}$ on that edge** — any point on the edge, *not* an intersection with your line. The sign of $N_i \cdot (P - P_{E_i})$ tells you where $P$ is: **$> 0$ outside, $< 0$ inside, $= 0$ on the edge.**

**The crossing is where that dot product is zero.** Solving for $t$:

$$t_i = \frac{N_i \cdot (P_{E_i} - P_0)}{N_i \cdot D} \;=\; \frac{-N_i\cdot(P_0 - P_{E_i})}{N_i \cdot D}$$

## Seeing Cyrus–Beck on a diamond window
<!-- bite: afbee786-4266-4137-80ee-af0e5fbc9f65 -->

![Cyrus-Beck on a diamond-shaped window with corners (4, 0), (8, 4), (4, 8) and (0, 4). The line runs from (1, 1) to (7, 6). Each edge has an outward normal; the line enters across the lower-left edge at t = 2/11, the point (2.09, 1.91), and leaves across the upper-right edge at t = 10/11, the point (6.45, 5.55). The kept part is between them](images/sweep-cyrus-beck.svg)

Each edge gives one $t$ from the formula. The line enters across the edges where $N_i \cdot D < 0$, and the largest of those, $t = 2/11$, is where it really enters; it leaves across the others, and the smallest of those, $t = 10/11$, is where it really leaves.

## Cyrus–Beck: classifying each edge
<!-- bite: a84bbb8f-d6dc-4ca3-8374-0f7ba683566f -->

Then classify each edge:
- **$N_i \cdot D < 0$**: entering. Keep the **largest** such $t$ as $t_E$ (start at 0).
- **$N_i \cdot D > 0$**: leaving. Keep the **smallest** such $t$ as $t_L$ (start at 1).
- **$N_i \cdot D = 0$**: parallel to that edge. Reject if the line lies outside it.
- **If $t_E > t_L$, reject.** Otherwise the visible part runs from $P(t_E)$ to $P(t_L)$.

> **Stopping after finding $t$ is the usual incomplete answer.** The classification into entering/leaving and the $t_E > t_L$ test are the algorithm.

## 2. Liang–Barsky
<!-- bite: af5ee131-a62c-493a-bfaf-a97cc601e46d -->

**Liang–Barsky is a parametric method for rectangular windows: turn each window edge into a limit on $t$, and the visible part is the range of $t$ that satisfies all four.**

Let $dx = x_1 - x_0$, $dy = y_1 - y_0$, so $P(t) = (x_0 + t\,dx,\; y_0 + t\,dy)$. A point is inside when

$$xw_{min} \le x_0 + t\,dx \le xw_{max}\qquad\text{and}\qquad yw_{min} \le y_0 + t\,dy \le yw_{max}$$

**Each of the four inequalities rearranges into $t\,p_k \le q_k$.** For the left edge, $x_0 + t\,dx \ge xw_{min}$ becomes $-t\,dx \le x_0 - xw_{min}$:

| k | Edge | $p_k$ | $q_k$ |
|---|---|---|---|
| 1 | Left | $-dx$ | $x_0 - xw_{min}$ |
| 2 | Right | $dx$ | $xw_{max} - x_0$ |
| 3 | Bottom | $-dy$ | $y_0 - yw_{min}$ |
| 4 | Top | $dy$ | $yw_{max} - y_0$ |

## Seeing Liang–Barsky
<!-- bite: e1a11c47-38e0-4b3d-ad85-24f3a99c30f5 -->

![Liang-Barsky on the line from (-1,7) to (11,1) against the window x 0 to 8, y 2 to 6: it enters at t = 1/6, the point (1, 6) on the top edge, and leaves at t = 3/4, the point (8, 2.5) on the right edge](images/paper-m2-q5-liang-barsky.svg)

The line from $(-1, 7)$ to $(11, 1)$ against the window $x$ from 0 to 8, $y$ from 2 to 6. The four limits leave $t$ from $1/6$ to $3/4$, so the kept part runs from $(1, 6)$ on the top edge to $(8, 2.5)$ on the right edge.

## Liang–Barsky: what $p_k$ tells you
<!-- bite: ca5d6b89-3ed6-41b9-b6bb-df92a6259e7f -->

- **$p_k = 0$**: parallel to that edge. If $q_k < 0$ it is outside — reject. Otherwise no limit.
- **$p_k < 0$**: entering. The limit is $t \ge q_k/p_k$ (the inequality flips when dividing by a negative).
- **$p_k > 0$**: leaving. The limit is $t \le q_k/p_k$.

## Liang–Barsky: the steps
<!-- bite: 8d8fd23c-63fe-4858-bda1-ccc144659a84 -->
1. Compute $p_k$, $q_k$ for the four edges.
2. Any $p_k = 0$ with $q_k < 0$ → reject.
3. $t_E = \max(0,\; q_k/p_k \text{ for every } p_k < 0)$.
4. $t_L = \min(1,\; q_k/p_k \text{ for every } p_k > 0)$.
5. **$t_E > t_L$ → reject.** Otherwise the clipped line is $P(t_E)$ to $P(t_L)$. (Equal means it only touches the window at one point, such as a corner.)

## Liang–Barsky worked: line (0,4) to (6,8)
<!-- bite: 9d66847f-369b-4efd-b431-b7a1ec5554ed -->

Window $[2, 8] \times [2, 6]$, $dx = 6$, $dy = 4$.

| k | Edge | $p_k$ | $q_k$ | $q_k/p_k$ | Type | $t_E$ / $t_L$ after |
|---|---|---|---|---|---|---|
| 1 | Left | −6 | −2 | 1/3 | Entering | $t_E = 1/3$ |
| 2 | Right | 6 | 8 | 4/3 | Leaving | $t_L = 1$ |
| 3 | Bottom | −4 | 2 | −1/2 | Entering | $t_E = 1/3$ |
| 4 | Top | 4 | 2 | 1/2 | Leaving | $t_L = 1/2$ |

$t_E = 1/3 < t_L = 1/2$: accept. $P(1/3) = (2, 5.33)$, $P(1/2) = (3, 6)$ — **the Cohen–Sutherland answer from [[computer-graphics/15-clipping-1|Clipping 1]].**

Here is that line against the window. Both algorithms keep the same red part:

![The line from (0,4) to (6,8) crosses the window (2,8) by (2,6); only the part from (2, 5.33) to (3, 6) is kept.](images/clip-worked-example.svg)

## Liang–Barsky worked: two rejections, and the several-clips line
<!-- bite: f07501b6-eaaf-4210-bc4a-b246b805eb9b -->

**Two rejections (same window, $[2, 8] \times [2, 6]$):**
- $(0,0)$ to $(1,5)$: Left gives $p = -1$, $q = -2$, $r = 2$, so $t_E = 2$. Right gives $t_L = \min(1, 8) = 1$. $2 > 1$ → reject.
- $(3,1)$ to $(7,1)$: $dy = 0$, so Bottom has $p = 0$, $q = 1 - 2 = -1 < 0$. Parallel and outside → reject.

**Worked — the several-clips line from Clipping 1:** $(-1,5)$ to $(15,11)$, window $[2,12] \times [2,8]$, $dx = 16$, $dy = 6$. Ratios: Left $3/16$ (entering), Right $13/16$ (leaving), Bottom $-1/2$ (entering), Top $1/2$ (leaving). $t_E = 3/16$, $t_L = 1/2$ → $(2, 6.125)$ to $(7, 8)$. **Same as Cohen–Sutherland, with no repeated recomputation.**

## Why Liang–Barsky is faster, and how it relates to Cyrus–Beck
<!-- bite: 40c92d4c-3217-4d1a-9029-7156b5d0b7c6 -->

**Cohen–Sutherland may intersect, recompute a code and repeat several times for one line. Liang–Barsky does four divisions, keeps two numbers, and computes the end points once.**

**Liang–Barsky *is* Cyrus–Beck for an axis-aligned rectangle.** The outward normals are $(-1,0)$, $(1,0)$, $(0,-1)$, $(0,1)$, so the dot products collapse into $p_k$ and $q_k$: for the left edge, $N\cdot D = (-1,0)\cdot(dx,dy) = -dx = p_1$.

| | Cohen–Sutherland | Liang–Barsky | Cyrus–Beck |
|---|---|---|---|
| Window | Rectangle | Rectangle | Any convex shape |
| Main tool | 4-bit region codes | $p_k$, $q_k$, then $t_E$, $t_L$ | Dot products with edge normals, then $t_E$, $t_L$ |
| Intersections | Possibly several per line | Two, once, at the end | Two, once, at the end |
| Best when | Most lines are clearly in or out | Many lines need clipping | The window isn't a rectangle |

> **Exam tip:** use the method the question names (SSG 511 Q5 names Cohen–Sutherland). **Liang–Barsky is the ideal way to check your answer**, because it is an independent calculation of the same clipped line.

## 3. Clipping against a 3D view frustum
<!-- bite: edbe0bc4-e70b-4c7d-9279-be6170f410e1 -->

**The view frustum is a truncated pyramid with six planes: left, right, bottom, top, near, far.** Extend Cohen–Sutherland to 3D:

1. Use a **6-bit region code**, one bit per plane, set when the point is outside that plane.
2. Accept if both codes are 000000; reject if their AND is not 000000.
3. Otherwise pick an outside end point and a plane named by one of its 1 bits, and intersect. With $P(t) = P_0 + t(P_1 - P_0)$ and a plane such as $x = xw$: $t = (xw - x_0)/(x_1 - x_0)$, then $y$ and $z$ follow from the same $t$.
4. Replace the end point, recompute its code, repeat.

**It is much simpler after the perspective transformation.** In the canonical view volume the planes become $x = \pm1$, $y = \pm1$, $z = \pm1$; in homogeneous clip coordinates the test is $-w \le x, y, z \le w$ — exactly what GPUs do → [[computer-graphics/28-the-transform-pipeline|note 28]]. **Cyrus–Beck with six planes also works, because the frustum is convex.**

## 4. Clipping a Bézier curve against a rectangle
<!-- bite: 0d96418c-23c2-412d-b27a-85ad53d83f2c -->

**Use the convex-hull property** (the curve always lies inside the hull of its control points) **and de Casteljau splitting** → [[computer-graphics/22-curves-4|note 22]]:

1. If the control points' bounding box is entirely inside the window, draw the whole curve.
2. If it is entirely outside, discard the curve.
3. Otherwise split at $t = \tfrac12$ and repeat on each half.
4. When a piece is flat enough (or about a pixel long), treat it as a straight line and clip it with Cohen–Sutherland.

## Runnable check
<!-- bite: 05330f2e-ec98-4e06-8ac0-81ef71e60d69 -->

```python
# liang_barsky.py — run: python3 liang_barsky.py
def liang_barsky(x0, y0, x1, y1, xmin, ymin, xmax, ymax):
    dx, dy = x1 - x0, y1 - y0
    tE, tL = 0.0, 1.0
    for p, q in [(-dx, x0 - xmin), (dx, xmax - x0), (-dy, y0 - ymin), (dy, ymax - y0)]:
        if p == 0:
            if q < 0:
                return None          # parallel and outside
        elif p < 0:
            tE = max(tE, q / p)      # entering
        else:
            tL = min(tL, q / p)      # leaving
    if tE > tL:
        return None
    return (x0 + tE * dx, y0 + tE * dy), (x0 + tL * dx, y0 + tL * dy)

print(liang_barsky(0, 4, 6, 8, 2, 2, 8, 6))     # ((2.0, 5.33...), (3.0, 6.0))
print(liang_barsky(7, 9, 11, 4, 4, 4, 10, 8))   # ((7.8, 8.0), (10.0, 5.25))
print(liang_barsky(1, 5, 4, 1, 4, 4, 10, 8))    # None
```

## Common pitfalls
<!-- bite: dcb7543e-639a-4fe5-9ac7-c5e7d73b5b5b -->

1. **Taking $P_E$ as the intersection point** in Cyrus–Beck. It is any point on the edge.
2. **A stray $t$ in the Cyrus–Beck denominator.** It is $N_i \cdot D$, nothing else.
3. **Flipping the inequality the wrong way** in Liang–Barsky: dividing by negative $p_k$ flips $\le$ to $\ge$, which is why entering edges give lower bounds.
4. **Forgetting the start values** $t_E = 0$ and $t_L = 1$. Without them a line that ends inside the window gets stretched past its own end points.

## Check your understanding
<!-- bite: 1c451629-7440-4190-b58c-9957c9be1a0d -->

Try each one before you open the answer.

1. <!-- q: mcq id="661d658a" -->
   Why does Liang–Barsky start $t_E$ at 0 and $t_L$ at 1?

   - [x] The segment only exists for t in [0, 1], and the edges can only shrink that range
   - [ ] Because the window is 1 unit wide
   - [ ] To avoid dividing by zero

   <details><summary>Answer</summary>

   The segment itself only exists for t ∈ [0, 1]; the edges can only shrink that range.

   </details>

2. <!-- q: gap id="0b2e7c36" answers="6|six" -->
   Fill in the gap. To clip against a 3D view frustum, Cohen–Sutherland uses a ___-bit region code, one bit per plane.

   <details><summary>Answer</summary>

   6: left, right, bottom, top, near and far.

   </details>

3. <!-- q: open id="1821f8d6" -->
   Why can Cyrus–Beck not clip against an L-shaped window?

   <details><summary>Answer</summary>

   The method relies on each edge's inside being a half-plane and the window being their intersection — true only for convex shapes. An L-shape can make a line enter, leave and enter again.

   </details>

## Check your understanding: worked problems
<!-- bite: 15235de2-451e-4600-bbb2-c5dc92b34005 -->

Work each one out on paper first, then type your answer.

1. <!-- q: gap id="a01b2c83" answers="0.25|1/4;0.75|3/4" -->
   Fill in the gaps. Liang–Barsky: the line (0, 5) to (20, 5) against the window $[5, 15] \times [0, 10]$. $t_E$ = ___ and $t_L$ = ___.

   <details><summary>Answer</summary>

   dx = 20. Left: t ≥ 5/20 = 0.25. Right: t ≤ 15/20 = 0.75. The clipped line runs from (5, 5) to (15, 5).

   </details>

2. <!-- q: mcq id="4e7b2d90" -->
   Cyrus–Beck. A window edge has outward normal $N = (1, 0)$. The line's direction is $D = (-4, 2)$. Is the line entering or leaving through this edge?

   - [x] Entering, because N · D = −4 is negative
   - [ ] Leaving, because N · D = −4 is negative
   - [ ] Parallel, because N · D = 0

   <details><summary>Answer</summary>

   Entering. N · D = 1 × (−4) + 0 × 2 = −4 < 0. The line moves against the outward normal, so it crosses from outside to inside, and its t is a candidate for $t_E$.

   </details>

3. <!-- q: points id="96a8d85c" xmin="0" xmax="9" ymin="0" ymax="9" step="1" answer="2,5.333 3,6" labels="P(t_E),P(t_L)" tolerance="0.2" ghost="2,2 8,2 8,6 2,6" polygon="true" -->
   The window (shown faintly) is [2, 8] × [2, 6]. Clip the line from (0, 4) to (6, 8) with Liang–Barsky, and place the two end points of the visible part: the entering point first, then the leaving point.

   <details><summary>Answer</summary>

   (2, 5.33) and (3, 6). dx = 6 and dy = 4. Left gives t ≥ 1/3; Top gives t ≤ 1/2. P(1/3) = (2, 5.33) and P(1/2) = (3, 6), the same answer as Cohen–Sutherland.

   </details>

## Practice — independent tasks
<!-- bite: 275883b0-aeea-4ca0-8c9a-f5b1e2a9d127 -->

1. **Exam Q5b again** — check every line you clipped in [[computer-graphics/15-clipping-1|Clipping 1]] with the Liang–Barsky code above. → [[computer-graphics/37-ssg-511-question-bank|question bank]]
2. **Write `cyrus_beck(p0, p1, polygon)`** for any convex polygon given as corners in anticlockwise order. **Done when** it agrees with `liang_barsky` on a rectangle and clips a line through a triangle correctly.
3. **Compare** your `cohen_sutherland` from Clipping 1 with `liang_barsky` on 1,000 random lines. **Done when** every line matches to within $10^{-9}$.

## Before moving on
<!-- bite: 66f55df4-40dc-4f2a-9865-66b2951018ca -->

You can clip a line with Liang–Barsky, classify Cyrus–Beck edges as entering or leaving, and say how clipping extends to 3D and to curves. **Next:** [[computer-graphics/17-2d-and-3d-transformations-2|2D and 3D Transformations 2: Matrices in 3D]]. The 3D frustum above needs shapes in 3D. Transformations 2 takes the 3 × 3 matrices from [[computer-graphics/14-2d-and-3d-transformations-1|Transformations 1]] up to 4 × 4: one more coordinate, three rotation axes, and planning a move from an object's features.

## Related
<!-- bite: 5ea11992-f3e2-4dc5-a900-9433f93360f8 -->
- [[computer-graphics/28-the-transform-pipeline|The Transform Pipeline]] — clipping in homogeneous clip space
- [[computer-graphics/22-curves-4|Curves 4]] — the de Casteljau split used above
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: 671fbeb2-9f0a-4a77-be26-66baa2ca95b9 -->

**Level:** Intermediate. **Covers:** Parametric clipping: Cyrus–Beck for any convex window, Liang–Barsky for rectangles, how they compare with Cohen–Sutherland, and extending clipping to a 3D frustum and to Bézier curves.

Part 1 of the course. The 3D, clip-space version of this lives in [[computer-graphics/28-the-transform-pipeline|note 28]] ("Clip space and NDC") — this note is where the algorithms behind it are worked by hand.
