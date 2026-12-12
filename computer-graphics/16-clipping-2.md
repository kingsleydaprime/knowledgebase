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

## Seeing Cyrus–Beck
<!-- bite: 6c2f8a1d-4e7b-4a9c-8d3f-5b1e7a9c2046 -->

![Cyrus-Beck on a diamond-shaped window with corners (4, 0), (8, 4), (4, 8) and (0, 4). The line runs from (1, 1) to (7, 6). Each edge has an outward normal; the line enters across the lower-left edge at t = 2/11, the point (2.09, 1.91), and leaves across the upper-right edge at t = 10/11, the point (6.45, 5.55). The kept part is between them](images/sweep-cyrus-beck.svg)

Each edge gives one $t$ from the formula. The line enters across the edges where $N_i \cdot D < 0$, and the largest of those, $t = 2/11$, is where it really enters; it leaves across the others, and the smallest of those, $t = 10/11$, is where it really leaves. The next bite turns that into the rule; worked example 1 below does the arithmetic in full.

## Cyrus–Beck: classifying each edge
<!-- bite: a84bbb8f-d6dc-4ca3-8374-0f7ba683566f -->

Then classify each edge:
- **$N_i \cdot D < 0$**: entering. Keep the **largest** such $t$ as $t_E$ (start at 0).
- **$N_i \cdot D > 0$**: leaving. Keep the **smallest** such $t$ as $t_L$ (start at 1).
- **$N_i \cdot D = 0$**: parallel to that edge. Reject if the line lies outside it — that is, if $N_i \cdot (P_0 - P_{E_i}) > 0$. If it is inside that half-plane, the edge gives no limit at all.
- **If $t_E > t_L$, reject.** Otherwise the visible part runs from $P(t_E)$ to $P(t_L)$.

The normals must point **out** of the window. For corners listed anticlockwise, the outward normal of the edge from $a$ to $b$ is $(e_y, -e_x)$, where $e = b - a$ — one formula, no judging each edge by eye.

> **Stopping after finding $t$ is the usual incomplete answer.** The classification into entering/leaving and the $t_E > t_L$ test are the algorithm.

## Worked example 1: Cyrus–Beck on a diamond window
<!-- bite: 2b2ce1c9-7a1d-4b5e-9c3f-1a8d2e6b4071 -->

A diamond window with corners $(4, 0)$, $(8, 4)$, $(4, 8)$ and $(0, 4)$, listed anticlockwise, and the line $(1, 1)$ to $(7, 6)$. Four edges, so four crossings to classify — the picture after the working shows which two of them matter.

**Formula.** $t_i = \dfrac{N_i \cdot (P_{E_i} - P_0)}{N_i \cdot D}$, with $D = P_1 - P_0$. Entering edges ($N_i \cdot D < 0$) compete for the largest $t$; leaving edges ($N_i \cdot D > 0$) for the smallest.

**Knowns:** $P_0 = (1, 1)$, $D = (6, 5)$. The edges in order, each with its outward normal $N_i$ and its start corner taken as $P_{E_i}$: $(4,0) \to (8,4)$ with $N = (4, -4)$; $(8,4) \to (4,8)$ with $N = (4, 4)$; $(4,8) \to (0,4)$ with $N = (-4, 4)$; $(0,4) \to (4,0)$ with $N = (-4, -4)$.

**Unknowns:** each $t_i = ?$, then $t_E = ?$, $t_L = ?$ and the two kept points $= ?$

## Worked example 1 continued: the four edges
<!-- bite: 5e8a1d3c-2f4b-4a9e-8c1d-3b7e5a9f6024 -->

**Put in the values.** One row per edge; the numerator uses $P_{E_i} - P_0$, the denominator $D = (6, 5)$:

| Edge | $N_i$ | $N_i \cdot (P_{E_i} - P_0)$ | $N_i \cdot D$ | $t_i$ | Type |
|---|---|---|---|---|---|
| $(4,0) \to (8,4)$ | $(4, -4)$ | $16$ | $4$ | $4$ | Leaving |
| $(8,4) \to (4,8)$ | $(4, 4)$ | $40$ | $44$ | $10/11$ | Leaving |
| $(4,8) \to (0,4)$ | $(-4, 4)$ | $16$ | $-4$ | $-4$ | Entering |
| $(0,4) \to (4,0)$ | $(-4, -4)$ | $-8$ | $-44$ | $2/11$ | Entering |

The first row, slowly: $P_{E_i} - P_0 = (4,0) - (1,1) = (3, -1)$, so $N_i \cdot (P_{E_i} - P_0) = 4 \times 3 + (-4) \times (-1) = 16$, and $N_i \cdot D = 4 \times 6 + (-4) \times 5 = 4$. The other rows are the same two dot products with their own $N_i$.

$t_E = \max(0, -4, 2/11) = \mathbf{2/11}$ and $t_L = \min(1, 4, 10/11) = \mathbf{10/11}$. The wild values $4$ and $-4$ are crossings with the edge *lines extended*, past the segment's own ends — the starting values $0$ and $1$ are exactly what clamp them away. $P(2/11) = (2.09, 1.91)$ and $P(10/11) = (6.45, 5.55)$: **the kept part runs from $(2.09, 1.91)$ to $(6.45, 5.55)$.**

## Seeing worked example 1
<!-- bite: afbee786-4266-4137-80ee-af0e5fbc9f65 -->

![Cyrus-Beck on a diamond-shaped window with corners (4, 0), (8, 4), (4, 8) and (0, 4). The line runs from (1, 1) to (7, 6). Each edge has an outward normal; the line enters across the lower-left edge at t = 2/11, the point (2.09, 1.91), and leaves across the upper-right edge at t = 10/11, the point (6.45, 5.55). The kept part is between them](images/sweep-cyrus-beck.svg)

The same picture as the seeing bite above, now with the table behind it: the two leaving edges ($N_i \cdot D > 0$, on the right) give $t = 4$ and $t = 10/11$, the two entering edges ($N_i \cdot D < 0$, on the left) give $t = -4$ and $t = 2/11$. Only the nearest entering and leaving crossings survive the max/min against $0$ and $1$ — the other two fall on the edge lines extended past the segment, which is why their $t$ values lie outside $[0, 1]$.

## Worked example 2: Cyrus–Beck on a triangle, with a parallel edge
<!-- bite: 9c4f2a7e-1b8d-4e6a-a5c2-7d3b9e1f8056 -->

The case a rectangle method cannot do at all: a triangular window with corners $(0, 0)$, $(6, 0)$ and $(0, 6)$, listed anticlockwise, and a horizontal line $(-1, 2)$ to $(7, 2)$ straight through it. One edge will turn out parallel to the line — watch what the method does with it.

**Formula.** The same $t_i = \dfrac{N_i \cdot (P_{E_i} - P_0)}{N_i \cdot D}$, and the same entering/largest, leaving/smallest rule. $N_i \cdot D = 0$ means parallel: outside that edge's half-plane rejects, inside gives no limit.

**Knowns:** $P_0 = (-1, 2)$, $D = (8, 0)$. Edges with outward normals and start corners as $P_{E_i}$: bottom $(0,0) \to (6,0)$, $N = (0, -6)$, $P_E = (0, 0)$; hypotenuse $(6,0) \to (0,6)$, $N = (6, 6)$, $P_E = (6, 0)$; left edge $(0,6) \to (0,0)$, $N = (-6, 0)$, $P_E = (0, 6)$.

**Unknowns:** each edge's type and $t_i = ?$, then $t_E = ?$, $t_L = ?$ and the kept points $= ?$

## Worked example 2 continued: no limit from the parallel edge
<!-- bite: 4a9e7b2d-8c1f-4d5a-b6e3-2f8a1c7d9045 -->

**Put in the values:**

| Edge | $N_i \cdot (P_{E_i} - P_0)$ | $N_i \cdot D$ | $t_i$ | Type |
|---|---|---|---|---|
| Bottom | $(0, -6) \cdot (1, -2) = 12$ | $0$ | — | Parallel |
| Hypotenuse | $(6, 6) \cdot (7, -2) = 30$ | $48$ | $5/8$ | Leaving |
| Left | $(-6, 0) \cdot (1, 4) = -6$ | $-48$ | $1/8$ | Entering |

The bottom edge is parallel ($N_i \cdot D = 0$), so there is no $t_i$ to compute — and no rejection either, because $N_i \cdot (P_0 - P_{E_i}) = (0, -6) \cdot (-1, 2) = -12 < 0$: the line is *inside* that edge's half-plane. Parallel only rejects when the line is outside.

$t_E = \mathbf{1/8}$ and $t_L = \mathbf{5/8}$, giving $P(1/8) = (0, 2)$ on the left edge and $P(5/8) = (4, 2)$ on the hypotenuse — check: $4 + 2 = 6$, on the hypotenuse. **Kept part: $(0, 2)$ to $(4, 2)$.** Scaling an $N_i$ by any positive number scales both dot products alike and leaves $t_i$ unchanged, so unit normals would give the same table with smaller numbers.

## Seeing worked example 2
<!-- bite: 7d3b9e1f-5a8c-4b2d-9e6f-1c4a7d8b2059 -->

![Cyrus-Beck against a triangular window with corners (0, 0), (6, 0) and (0, 6). The line runs from (-1, 2) to (7, 2). It is parallel to the bottom edge and inside that edge's half-plane, so that edge gives no limit. It enters through the left edge at t = 1/8, the point (0, 2), and leaves through the hypotenuse at t = 5/8, the point (4, 2). The kept part runs from (0, 2) to (4, 2)](images/sweep-cb-triangle.svg)

The orange arrows are the outward normals. The bottom one points straight down, the line runs straight across — perpendicular to the normal, which is exactly $N_i \cdot D = 0$ drawn as a picture.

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

## Worked example 3: Liang–Barsky on the line from Clipping 1
<!-- bite: 6b1d8f4a-3c7e-4a2b-9d5f-8e1a4c7b3062 -->

Now the rectangle version, on the exact line Cohen–Sutherland clipped in worked example 3 of [[computer-graphics/15-clipping-1|Clipping 1]]: $(0, 4)$ to $(6, 8)$ against $[2, 8] \times [2, 6]$. Same kept points, reached in one pass — that is the check that the $p_k$, $q_k$ machinery is doing the same job.

**Formula.** $p_k$, $q_k$ from the table above, then $t_E = \max(0, \text{every entering } q_k/p_k)$ and $t_L = \min(1, \text{every leaving } q_k/p_k)$; reject if $t_E > t_L$.

**Knowns:** window $[2, 8] \times [2, 6]$, $dx = 6$, $dy = 4$.

**Unknowns:** the four $p_k$, $q_k$ and ratios $= ?$, then $t_E = ?$, $t_L = ?$ and the kept points $= ?$

## Worked example 3 continued: the four limits
<!-- bite: 9d66847f-369b-4efd-b431-b7a1ec5554ed -->

**Put in the values:**

| k | Edge | $p_k$ | $q_k$ | $q_k/p_k$ | Type | $t_E$ / $t_L$ after |
|---|---|---|---|---|---|---|
| 1 | Left | −6 | −2 | 1/3 | Entering | $t_E = 1/3$ |
| 2 | Right | 6 | 8 | 4/3 | Leaving | $t_L = 1$ |
| 3 | Bottom | −4 | 2 | −1/2 | Entering | $t_E = 1/3$ |
| 4 | Top | 4 | 2 | 1/2 | Leaving | $t_L = 1/2$ |

$t_E = 1/3 < t_L = 1/2$: accept. The Right edge's $4/3$ never bites because $t_L$ started at $1$, and the Bottom edge's $-1/2$ never bites because $t_E$ started at $0$ — the clamping is doing quiet work in both rows. $P(1/3) = (2, 5.33)$, $P(1/2) = (3, 6)$ — **the Cohen–Sutherland answer from [[computer-graphics/15-clipping-1|Clipping 1]], with no cutting and no recoding.**

## Seeing worked example 3
<!-- bite: 1f8a4c7b-6d3e-4b9a-a2c5-7e8d1b4f5093 -->

![Clipping the line from (0, 4) to (6, 8) against the window x from 2 to 8, y from 2 to 6. The start (0, 4) has code 0001 and the end (6, 8) has code 1000. Cut at the left edge gives (2, 5.33) and cut at the top edge gives (3, 6), both code 0000, so the kept part runs from (2, 5.33) to (3, 6).](images/clip-worked-example.svg)

Both algorithms keep the same red part — the picture from Clipping 1, kept here because the two answers agreeing is the whole point of the example.

## Worked example 4: Liang–Barsky on the several-clips line
<!-- bite: 3e7a9c2b-5d1f-4e8a-b4c6-9f2d5a8e7014 -->

The line that made Cohen–Sutherland come round its loop twice in [[computer-graphics/15-clipping-1|Clipping 1]] (worked example 5 there): $(-1, 5)$ to $(15, 11)$ against the bigger window $[2, 12] \times [2, 8]$.

**Formula.** The same $p_k$, $q_k$ table and $t_E$/$t_L$ clamping as worked example 3.

**Knowns:** $dx = 16$, $dy = 6$.

**Unknowns:** the four ratios $= ?$, then $t_E = ?$, $t_L = ?$ and the kept points $= ?$

## Worked example 4 continued: both ends out, one pass
<!-- bite: 8f2d5a8e-4b6c-4d1a-9e7b-3c8f2a6d9047 -->

**Put in the values:**

| Edge | $p_k$ | $q_k$ | $q_k/p_k$ | Type |
|---|---|---|---|---|
| Left | −16 | −3 | $3/16$ | Entering |
| Right | 16 | 13 | $13/16$ | Leaving |
| Bottom | −6 | 3 | $-1/2$ | Entering |
| Top | 6 | 3 | $1/2$ | Leaving |

$t_E = \max(0, 3/16, -1/2) = \mathbf{3/16}$ (the Left edge), $t_L = \min(1, 13/16, 1/2) = \mathbf{1/2}$ (the Top edge). $P(3/16) = (2, 6.125)$ and $P(1/2) = (7, 8)$: **kept part $(2, 6.125)$ to $(7, 8)$ — the same two points Cohen–Sutherland took two rounds to reach, here with no recomputation between them.** Note the Right edge's $13/16$ loses to the Top edge's $1/2$: the line leaves through the top first, so the right edge never gets a say.

## Seeing worked example 4
<!-- bite: 2a6d9047-9e7b-4c1d-8f2d-5a8e3b7c1096 -->

![Liang-Barsky clips the line from (-1, 5) to (15, 11) against the window x from 2 to 12, y from 2 to 8. The left edge gives tE = 3/16, the point (2, 6.125); the top edge gives tL = 1/2, the point (7, 8). Both ends are found in one pass, with no recoding between cuts. The kept part runs from (2, 6.125) to (7, 8).](images/sweep-lb-several.svg)

## Worked example 5: two rejections, for two different reasons
<!-- bite: 7c1096e3-2b5d-4a8f-9c1e-6d4a7b2f8035 -->

Not every line comes back with points. Against the window $[2, 8] \times [2, 6]$, two lines are rejected — one at the last step of the method, one at the second — and telling the reasons apart is most of what the exam is testing.

**Formula.** Step 2: any $p_k = 0$ with $q_k < 0$ rejects at once. Step 5: after all ratios, $t_E > t_L$ rejects.

**Knowns:** line A $(0, 0)$ to $(1, 5)$, with $dx = 1$, $dy = 5$; line B $(3, 1)$ to $(7, 1)$, with $dx = 4$, $dy = 0$.

**Unknowns:** each line's ratios, $t_E$ and $t_L$, and the step at which it is rejected $=?$

## Worked example 5 continued: entering past the end of the segment
<!-- bite: f07501b6-eaaf-4210-bc4a-b246b805eb9b -->

**Put in the values — line A.** The line runs up the left side of the window and never reaches it:

| Edge | $p_k$ | $q_k$ | $q_k/p_k$ | Type |
|---|---|---|---|---|
| Left | −1 | −2 | $2$ | Entering |
| Right | 1 | 8 | $8$ | Leaving |
| Bottom | −5 | −2 | $2/5$ | Entering |
| Top | 5 | 6 | $6/5$ | Leaving |

$t_E = \max(0, 2, 2/5) = \mathbf{2}$ — the line would enter through the left edge at $t = 2$, but the segment ends at $t = 1$. $t_L = \min(1, 8, 6/5) = 1$. **$t_E = 2 > t_L = 1$: reject at step 5.** Every ratio had to be computed before the method could say so — Cohen–Sutherland rejected this same line instantly, because both end points shared the Left bit.

## Worked example 5 continued: outside and parallel
<!-- bite: 5a8e3b7c-1d9f-4e6a-b2c8-4f7a9d3e6058 -->

**Put in the values — line B.** $(3, 1)$ to $(7, 1)$ is horizontal, so $dy = 0$ and the two horizontal edges get $p_k = 0$:

- Bottom: $p = 0$, $q = y_0 - yw_{min} = 1 - 2 = -1 < 0$. **Parallel and outside → reject at step 2**, before any ratio is formed. Dividing here would be dividing by zero; $q_k < 0$ *is* the answer.
- Top, for completeness: $p = 0$, $q = yw_{max} - y_0 = 5 \ge 0$ — parallel but inside that half-plane, so no limit. (It never matters: the Bottom row already ended the line.)

## Seeing worked example 5
<!-- bite: 9d3e6058-7a4f-4c2b-8e1d-3b6a9f2d7081 -->

![Two lines rejected by Liang-Barsky against the window x from 2 to 8, y from 2 to 6. The line from (0, 0) to (1, 5) never reaches the window: the left edge gives tE = 2 but tL starts at 1, so tE is past tL. The horizontal line from (3, 1) to (7, 1) is parallel to the bottom edge and below it: p = 0 and q = -1, so it is rejected. Nothing of either line is kept.](images/sweep-lb-rejects.svg)

## Worked example 6: Liang–Barsky on a line that only touches a corner
<!-- bite: 4f7a9d3e-8b2c-4d6e-a9f1-5c3b7a2e9064 -->

The boundary case the steps warn about: $(-2, 4)$ to $(6, 8)$ against $[2, 8] \times [2, 6]$. It passes exactly through the window's top-left corner $(2, 6)$ — and nowhere inside.

**Formula.** The same table and clamping; then compare $t_E$ with $t_L$: greater rejects, **equal accepts a single point**.

**Knowns:** $dx = 8$, $dy = 4$.

**Unknowns:** the four ratios $= ?$, then $t_E = ?$, $t_L = ?$ and the kept part $= ?$

## Worked example 6 continued: $t_E = t_L$ is a point, not a rejection
<!-- bite: 8e9064a2-3d5c-4f7a-b1e9-6a4c8b3f2077 -->

**Put in the values:**

| Edge | $p_k$ | $q_k$ | $q_k/p_k$ | Type |
|---|---|---|---|---|
| Left | −8 | −4 | $1/2$ | Entering |
| Right | 8 | 10 | $5/4$ | Leaving |
| Bottom | −4 | 2 | $-1/2$ | Entering |
| Top | 4 | 2 | $1/2$ | Leaving |

$t_E = \max(0, 1/2, -1/2) = \mathbf{1/2}$ and $t_L = \min(1, 5/4, 1/2) = \mathbf{1/2}$. Equal, so the line is **accepted — as the single point $P(1/2) = (2, 6)$, the corner itself.** Before that $t$ the line is left of the window; after it, above the window. Drawing one pixel there is correct; rejecting it would lose the corner.

## Seeing worked example 6
<!-- bite: 3b7a2e90-6f1d-4c8a-9b5e-2d7f4a1c3089 -->

![Liang-Barsky on the line from (-2, 4) to (6, 8) against the window x from 2 to 8, y from 2 to 6. The line touches only the top-left corner (2, 6): the left edge gives tE = 1/2 and the top edge gives tL = 1/2, so the visible part is that single point.](images/sweep-lb-corner.svg)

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

print(liang_barsky(0, 4, 6, 8, 2, 2, 8, 6))     # ((2.0, 5.33...), (3.0, 6.0))  worked example 3
print(liang_barsky(7, 9, 11, 4, 4, 4, 10, 8))   # ((7.8, 8.0), (10.0, 5.25))
print(liang_barsky(1, 5, 4, 1, 4, 4, 10, 8))    # None
print(liang_barsky(-1, 5, 15, 11, 2, 2, 12, 8)) # ((2.0, 6.125), (7.0, 8.0))  worked example 4
print(liang_barsky(0, 0, 1, 5, 2, 2, 8, 6))     # None  worked example 5: tE = 2 > tL = 1
print(liang_barsky(3, 1, 7, 1, 2, 2, 8, 6))     # None  worked example 5: parallel and outside
print(liang_barsky(-2, 4, 6, 8, 2, 2, 8, 6))    # ((2.0, 6.0), (2.0, 6.0))  worked example 6: one point
```

Save it as `liang_barsky.py` and run `python3 liang_barsky.py`. You should see worked example 3's line clipped to $(2, 5.33)$–$(3, 6)$, the line $(7, 9)$–$(11, 4)$ clipped to $(7.8, 8)$–$(10, 5.25)$ against its window, `None` for the near-corner line, worked example 4's $(2, 6.125)$–$(7, 8)$, `None` twice for worked example 5's two rejections, and worked example 6 coming back as the single corner point $(2, 6)$ twice — $t_E = t_L$, accepted.

## Common pitfalls
<!-- bite: dcb7543e-639a-4fe5-9ac7-c5e7d73b5b5b -->

1. **Taking $P_E$ as the intersection point** in Cyrus–Beck. It is any point on the edge.
2. **A stray $t$ in the Cyrus–Beck denominator.** It is $N_i \cdot D$, nothing else.
3. **Flipping the inequality the wrong way** in Liang–Barsky: dividing by negative $p_k$ flips $\le$ to $\ge$, which is why entering edges give lower bounds.
4. **Forgetting the start values** $t_E = 0$ and $t_L = 1$. Without them a line that ends inside the window gets stretched past its own end points — in worked example 3 the Right edge's $4/3$ and the Bottom edge's $-1/2$ are both silenced by the clamping alone.
5. **Dividing by $p_k = 0$.** A parallel edge (worked example 5, line B) has no ratio. Check $q_k$ first: $q_k < 0$ rejects the line, $q_k \ge 0$ gives no limit.
6. **An inward normal in Cyrus–Beck** — usually from listing the corners clockwise and still using $(e_y, -e_x)$. Every entering edge becomes a leaving edge and the answer inverts. List the corners anticlockwise, or flip every normal to point out.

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

4. <!-- q: mcq id="dad7b887-c447-4374-84b0-c55213de4b61" -->
   In Liang–Barsky, one edge gives $p_k = 0$ and $q_k < 0$. What does that mean?

   - [x] The line is parallel to that edge and outside it — reject the whole line
   - [ ] The line is entering through that edge, so $t_E$ takes the value $q_k/p_k$
   - [ ] That edge gives no limit, so carry on with the other three

   <details><summary>Answer</summary>

   Parallel and outside: reject at step 2, before any ratio is formed (worked example 5, line B). No limit is the $p_k = 0$ with $q_k \ge 0$ case — that is how the bottom edge behaved in worked example 2's Cyrus–Beck table.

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

4. <!-- q: gap id="c28f1201-4c6f-45a8-b4ef-a1772982a34b" answers="0.25|1/4;0.75|3/4" -->
   Fill in the gaps. Liang–Barsky: the diagonal line (1, 1) to (9, 9) against the window $[3, 7] \times [3, 7]$. $t_E$ = ___ and $t_L$ = ___.

   <details><summary>Answer</summary>

   $t_E = 1/4$ and $t_L = 3/4$. dx = dy = 8. Left and Bottom both give $t \ge 2/8 = 1/4$ (entering); Right and Top both give $t \le 6/8 = 3/4$ (leaving). The kept part runs corner to corner, from (3, 3) to (7, 7).

   </details>

5. <!-- q: points id="609ac504-e77a-478a-854a-eaaf2fd7508a" xmin="0" xmax="8" ymin="-2" ymax="10" step="1" answer="4,2 4,6" labels="P(t_E),P(t_L)" tolerance="0.2" ghost="1,2 7,2 7,6 1,6" polygon="true" -->
   The window (shown faintly) is [1, 7] × [2, 6]. Clip the vertical line from (4, -1) to (4, 9) with Liang–Barsky, and place the two end points of the visible part: the entering point first, then the leaving point.

   <details><summary>Answer</summary>

   (4, 2) and (4, 6). dx = 0, so Left and Right are parallel with $q = 3 \ge 0$ — no limit, and no division by zero. dy = 10: Bottom gives $t \ge 3/10$, so $P(0.3) = (4, 2)$; Top gives $t \le 7/10$, so $P(0.7) = (4, 6)$.

   </details>

6. <!-- q: gap id="30b9014d-fd9f-4d5e-8996-26038707b962" answers="0.333|1/3;0.333|1/3" -->
   Fill in the gaps. Liang–Barsky: the line (0, 4) to (6, 10) against the window $[2, 8] \times [2, 6]$. $t_E$ = ___ and $t_L$ = ___.

   <details><summary>Answer</summary>

   $t_E = 1/3$ and $t_L = 1/3$ — equal, so this is accepted as a single point, not rejected. dx = dy = 6. Left gives $t \ge 2/6 = 1/3$ (entering) and Top gives $t \le 2/6 = 1/3$ (leaving), so the only visible point is $P(1/3) = (2, 6)$, the window's top-left corner.

   </details>

## Practice — independent tasks
<!-- bite: 275883b0-aeea-4ca0-8c9a-f5b1e2a9d127 -->

1. **Exam Q5b again** — check every line you clipped in [[computer-graphics/15-clipping-1|Clipping 1]] with the Liang–Barsky code above. → [[computer-graphics/37-ssg-511-question-bank|question bank]]
2. **Write `cyrus_beck(p0, p1, polygon)`** for any convex polygon given as corners in anticlockwise order. **Done when** it agrees with `liang_barsky` on a rectangle and clips a line through a triangle correctly.
3. **Compare** your `cohen_sutherland` from Clipping 1 with `liang_barsky` on 1,000 random lines. **Done when** every line matches to within $10^{-9}$.

## Before moving on
<!-- bite: 66f55df4-40dc-4f2a-9865-66b2951018ca -->

You can clip a line with Liang–Barsky, classify Cyrus–Beck edges as entering or leaving — including parallel edges, both kinds of rejection, and a line that only touches a corner — and say how clipping extends to 3D and to curves. **Next:** [[computer-graphics/17-2d-and-3d-transformations-2|2D and 3D Transformations 2: Matrices in 3D]]. The 3D frustum above needs shapes in 3D. Transformations 2 takes the 3 × 3 matrices from [[computer-graphics/14-2d-and-3d-transformations-1|Transformations 1]] up to 4 × 4: one more coordinate, three rotation axes, and planning a move from an object's features.

## Related
<!-- bite: 5ea11992-f3e2-4dc5-a900-9433f93360f8 -->
- [[computer-graphics/28-the-transform-pipeline|The Transform Pipeline]] — clipping in homogeneous clip space
- [[computer-graphics/22-curves-4|Curves 4]] — the de Casteljau split used above
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: 671fbeb2-9f0a-4a77-be26-66baa2ca95b9 -->

**Level:** Intermediate. **Covers:** Parametric clipping: Cyrus–Beck for any convex window, Liang–Barsky for rectangles (six worked examples, each pictured: a diamond and a triangle by Cyrus–Beck; a plain clip, a several-clips line, two rejections and a corner-touch by Liang–Barsky), how they compare with Cohen–Sutherland, and extending clipping to a 3D frustum and to Bézier curves.

Part 1 of the course. The 3D, clip-space version of this lives in [[computer-graphics/28-the-transform-pipeline|note 28]] ("Clip space and NDC") — this note is where the algorithms behind it are worked by hand.
