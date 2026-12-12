---
id: 99998b5c-b2a1-4a9e-a32e-a5585607b295
---

# Chaikin's Algorithm: Corner Cutting

Chaikin's algorithm turns a sharp, jagged polygon into a smooth curve by repeatedly cutting off every corner at the quarter and three-quarter marks.

## Before you start
<!-- bite: 380dda1b-93a6-4dca-b464-aac7475846fc -->

You can use the line formula $P(t) = A + t(B - A) = (1 - t)A + tB$ to find a point a fraction $t$ of the way from $A$ to $B$ ([[mathematics/04-linear-algebra/02-vectors/02-vectors-2|maths Vectors 2]]).

That formula is all this lesson needs: every new point below is the line formula at $t = \frac{1}{4}$ or $t = \frac{3}{4}$. Work through the examples with a pen — running Chaikin by hand is the skill, and the code at the end only checks it.

**After this lesson you will be able to:**
1. Explain how repeated corner cutting turns a polygon into a smooth curve using only the line formula.
2. Run one or more rounds of Chaikin's algorithm by hand on a polygon, closed or open.
3. Explain why Chaikin's algorithm sits before Bézier curves, and what happens differently for open curves versus closed polygons.
4. Run Chaikin's algorithm in code and check its output against your hand working.

## What Chaikin's algorithm is
<!-- bite: be07e96b-2113-47b6-8b21-efbddc238396 -->

Chaikin's algorithm (George Chaikin, 1974) is a way of turning a chain of straight edges into a smooth curve by repeatedly cutting off every corner and throwing the old points away. One round does no curve work at all: on every edge it marks the quarter and three-quarter points, with the line formula, then joins those new points in order. Repeat, and the corners keep shrinking until the polyline looks smooth; the limit is a quadratic uniform B-spline ([[computer-graphics/23-curves-5|Curves 5]]), though nothing in this lesson needs that fact to run the rounds.

Your class notes head this "curve drawing algorithm: George Chaikin's algorithm" — this is that algorithm, at the standard quarter and three-quarter marks.

Next: an everyday picture, then the words you need.

## Think of it like this
<!-- bite: 10d91517-de2b-42c6-a07c-8babedc7d2fd -->

Imagine you have a square wooden block with sharp corners. Take sandpaper and shave off each corner evenly. Now the block is an octagon—still has corners, just softer. Sand those eight corners down again, and you get sixteen gentler corners. Keep going and the sharp wooden block looks completely round.

**Chaikin's algorithm is digital sandpaper.** You start with straight lines between points, chop off every corner at a fixed ratio, throw away the old sharp points, and repeat. You never need curve equations or calculus—just the straight-line formula repeated over and over.

**Where the analogy stops working.** Sanding is your choice of how much to take, and every pass only shrinks the block. Chaikin takes exactly a quarter and three-quarters from *every* edge at once, and in the first round the new points still lie exactly on the old edges — the shape only starts to leave its original outline from round 2 on (worked example 3).

## Terms used in corner cutting
<!-- bite: aeafdedd-a26c-4226-a037-c7f054e2b00b -->

1. **Control polygon**: This is the starting chain of straight edges joining your points $P_0, P_1, \dots, P_n$.
2. **Corner cutting (subdivision)**: This is replacing sharp corners by inserting two new points along every edge and discarding the old vertices.
3. **Round (iteration)**: This is one full pass of cutting every edge in the current polygon.
4. **Closed polygon vs. open curve**: This is the difference between a chain that wraps back from the last point $P_n$ to $P_0$ (like a square) and one that stops at $P_n$ (like a path from start to finish).

## The rule for one edge
<!-- bite: ee278e9e-658b-4050-902c-08a8cfdd7d3b -->

**Start with a polygon $P_0, P_1, \dots, P_n$. For each edge $P_i P_{i+1}$, make two new points a quarter ($t = \frac{1}{4}$) and three-quarters ($t = \frac{3}{4}$) of the way along:**

$$Q_i = \tfrac{3}{4}P_i + \tfrac{1}{4}P_{i+1},\qquad R_i = \tfrac{1}{4}P_i + \tfrac{3}{4}P_{i+1}$$

Notice both are just the line formula $(1 - t)P_i + tP_{i+1}$ from [[mathematics/04-linear-algebra/02-vectors/02-vectors-2|maths Vectors 2]], evaluated at $t = \frac{1}{4}$ and $t = \frac{3}{4}$. The bigger weight stays with the nearer end: $Q_i$ keeps $\frac{3}{4}$ of $P_i$ because it sits a quarter of the way *from* $P_i$.

Replace the old vertices with the new sequence $Q_0, R_0, Q_1, R_1, \dots$ and repeat. **Each round cuts the corners off, doubles the number of edges on a closed polygon, and converges to a smooth curve.**

## Worked example 1: one open corner, one round
<!-- bite: 24e41d88-d245-455c-bb20-7bb6b4137831 -->

**Formula.** On each edge $P_iP_{i+1}$: $Q_i = \frac{3}{4}P_i + \frac{1}{4}P_{i+1}$ (a quarter along) and $R_i = \frac{1}{4}P_i + \frac{3}{4}P_{i+1}$ (three quarters along).

**Knowns:** an open corner $P_0 = (0, 0)$, $P_1 = (4, 4)$, $P_2 = (8, 0)$ — two edges, $P_0P_1$ and $P_1P_2$, and no wrap-around edge, because the chain is open.

**Unknowns:** $Q_0 = ?$, $R_0 = ?$, $Q_1 = ?$, $R_1 = ?$

![One round of Chaikin's algorithm on the corner P0 (0, 0), P1 (4, 4), P2 (8, 0). On each edge, Q sits a quarter of the way along and R three quarters: Q0 (1, 1), R0 (3, 3), Q1 (5, 3), R1 (7, 1). Joining Q0, R0, Q1, R1 cuts the sharp corner at P1 off with the short edge from (3, 3) to (5, 3)](images/sweep-chaikin-corner.svg)

The picture labels the answers — work the values first, then compare.

## Worked example 1 continued: the four new points
<!-- bite: 5c99b07f-5ea6-4ceb-a0e9-fa44268d4073 -->

**Put in the values:**

$$Q_0 = \tfrac34(0, 0) + \tfrac14(4, 4) = \mathbf{(1, 1)} \qquad R_0 = \tfrac14(0, 0) + \tfrac34(4, 4) = \mathbf{(3, 3)}$$

$$Q_1 = \tfrac34(4, 4) + \tfrac14(8, 0) = \mathbf{(5, 3)} \qquad R_1 = \tfrac14(4, 4) + \tfrac34(8, 0) = \mathbf{(7, 1)}$$

The new polyline is $(1, 1), (3, 3), (5, 3), (7, 1)$. The sharp corner $P_1$ is gone, replaced by the short edge from $(3, 3)$ to $(5, 3)$. Notice $P_0$ and $P_2$ have vanished too — worked example 4 deals with those endpoints properly.

A closed polygon works exactly the same way on every edge at once — that is the next example, and its trap is the wrap-around edge.

## Worked example 2: a closed square, one round
<!-- bite: 66a355e6-bb7f-4a68-ba38-2f2a0edb4ec8 -->

**Formula.** The same $Q_i$ and $R_i$ on every edge — and because the square is closed, the last edge wraps from $P_3$ back to $P_0$.

**Knowns:** the closed square $P_0 = (0, 0)$, $P_1 = (4, 0)$, $P_2 = (4, 4)$, $P_3 = (0, 4)$. Four edges: $P_0P_1$, $P_1P_2$, $P_2P_3$, and the wrap-around edge $P_3P_0$.

**Unknowns:** the eight new points $Q_0, R_0, \dots, Q_3, R_3 = ?$

## Worked example 2 continued: the eight points
<!-- bite: 3464f0d1-dd64-475e-ac87-20cf3d3585ab -->

**Put in the values.** First edge in full, then the other three the same way:

$$Q_0 = \tfrac34(0, 0) + \tfrac14(4, 0) = \mathbf{(1, 0)} \qquad R_0 = \tfrac14(0, 0) + \tfrac34(4, 0) = \mathbf{(3, 0)}$$

| Edge | $Q$ (a quarter along) | $R$ (three quarters along) |
|---|---|---|
| $P_1P_2$: $(4, 0) \to (4, 4)$ | $\frac34(4,0) + \frac14(4,4) = \mathbf{(4, 1)}$ | $\frac14(4,0) + \frac34(4,4) = \mathbf{(4, 3)}$ |
| $P_2P_3$: $(4, 4) \to (0, 4)$ | $\frac34(4,4) + \frac14(0,4) = \mathbf{(3, 4)}$ | $\frac14(4,4) + \frac34(0,4) = \mathbf{(1, 4)}$ |
| $P_3P_0$ (wrap): $(0, 4) \to (0, 0)$ | $\frac34(0,4) + \frac14(0,0) = \mathbf{(0, 3)}$ | $\frac14(0,4) + \frac34(0,0) = \mathbf{(0, 1)}$ |

The 4-point square becomes an 8-point octagon: $(1, 0), (3, 0), (4, 1), (4, 3), (3, 4), (1, 4), (0, 3), (0, 1)$. Every new point still lies on a square edge — round 1 can only mark points along edges that already exist.

## Seeing worked example 2
<!-- bite: e29d1239-f818-43ae-abca-04647472f1d9 -->

![One round of Chaikin's algorithm on the closed square (0, 0), (4, 0), (4, 4), (0, 4). The eight new points (1, 0), (3, 0), (4, 1), (4, 3), (3, 4), (1, 4), (0, 3), (0, 1) lie on the square's edges and join into an octagon. The left edge, drawn red dashed, is the wrap edge from P3 (0, 4) back to P0 (0, 0): a closed square has 4 edges, not 3](images/sweep-chaikin-square.svg)

The red dashed left edge is the one people forget: $Q_3 = (0, 3)$ is a quarter of the way *down* from $P_3$, because on the wrap edge the direction of travel is $P_3 \to P_0$. Count the edges before you count the points.

Round 2 cuts the octagon's corners the same way — but now one of its edges is diagonal, off the square's boundary. That changes where the new points land, which is the next example.

## Worked example 3: a second round on the square
<!-- bite: 9abefe95-4eb1-4cbf-a080-105bf070d228 -->

**Formula.** The same $Q$ and $R$ rule, applied to the round-1 octagon's edges. The output replaces the octagon entirely.

**Knowns:** the round-1 points $(1, 0), (3, 0), (4, 1), (4, 3), (3, 4), (1, 4), (0, 3), (0, 1)$ from worked example 2. Two edges to work: the bottom edge $(1, 0) \to (3, 0)$, still on the square's side, and the diagonal cut edge $(3, 0) \to (4, 1)$.

**Unknowns:** $Q$ and $R$ on each of those two edges $= ?$; and the total point count after round 2 $=?$

## Worked example 3 continued: inside the square now
<!-- bite: 1b155720-e306-4cf8-b6c7-fe05e8af8454 -->

**Put in the values:**

$$Q = \tfrac34(1, 0) + \tfrac14(3, 0) = \mathbf{(1.5, 0)} \qquad R = \tfrac14(1, 0) + \tfrac34(3, 0) = \mathbf{(2.5, 0)}$$

$$Q = \tfrac34(3, 0) + \tfrac14(4, 1) = \mathbf{(3.25, 0.25)} \qquad R = \tfrac14(3, 0) + \tfrac34(4, 1) = \mathbf{(3.75, 0.75)}$$

Eight edges, two points each: **round 2 has 16 points**. The bottom edge's points stay on $y = 0$, but the diagonal's points sit *inside* the square — $(3.25, 0.25)$ is on the octagon's cut edge, not on the square. From round 2 on, the polyline leaves the original boundary and heads inward, and the old point $(3, 0)$ is thrown away like every other round-1 point.

## Seeing worked example 3
<!-- bite: b226e5a4-4b81-4f56-aa38-3fd63e56d9b0 -->

![A second round of Chaikin's algorithm on the square from the first round's octagon: 8 points become 16. The bottom edge (1, 0) to (3, 0) stays on the square's side, giving (1.5, 0) and (2.5, 0). The diagonal edge (3, 0) to (4, 1), drawn orange dashed, gives (3.25, 0.25) and (3.75, 0.75), which lie inside the square, off its boundary. The old point (3, 0) is thrown away](images/sweep-chaikin-round2.svg)

Follow the orange dashed edge: its quarter and three-quarter points never touch the square's sides. Keep rounding for a few more rounds — round 3 makes 32 points, round 4 makes 64 — and the 16-gon already looks like a smooth rounded shape. That is the convergence the rule promises, with no curve equation anywhere.

## Worked example 4: an open curve, endpoints first
<!-- bite: 840073dc-648d-4468-8af6-4fd373d3809f -->

**Formula.** The same $Q_i$ and $R_i$ on each open edge (still no wrap-around), but an open curve's endpoints are not corners. Two treatments: drop them with the interior points, or pin $P_0$ and $P_n$ at the start and end of the new list.

**Knowns:** the same open corner as worked example 1: $P_0 = (0, 0)$, $P_1 = (4, 4)$, $P_2 = (8, 0)$.

**Unknowns:** the new list with endpoints dropped $= ?$; and with endpoints kept $=?$

## Worked example 4 continued: keep them, or shrink
<!-- bite: da77c59c-9ba4-4817-81e7-3f2e3311383c -->

**Put in the values.** Dropping the endpoints gives exactly worked example 1's answer:

$$(1, 1),\ (3, 3),\ (5, 3),\ (7, 1)$$

The curve now *starts* at $(1, 1)$, a quarter of the way along the first edge, and *ends* at $(7, 1)$. Do that every round and the curve shrinks inward from both ends, round after round.

**Keeping the endpoints** pins $P_0$ at the front and $P_2$ at the back, and cuts only the interior corner:

$$\mathbf{(0, 0)},\ (1, 1),\ (3, 3),\ (5, 3),\ (7, 1),\ \mathbf{(8, 0)}$$

Still starts and ends where the corner did, and $P_1$ is still cut off. That kept-endpoints version is the usual treatment for an open curve; a closed polygon has no endpoints to keep, which is why worked examples 2 and 3 never pin anything.

## Seeing worked example 4
<!-- bite: 183eb0d2-d082-4ee9-a061-1449eebb4435 -->

![Chaikin's algorithm on the open corner P0 (0, 0), P1 (4, 4), P2 (8, 0). Applying the rule to both edges and dropping the endpoints gives (1, 1), (3, 3), (5, 3), (7, 1): the curve shrinks in from both ends, shown by the red dashed segments. Keeping the original endpoints gives (0, 0), (1, 1), (3, 3), (5, 3), (7, 1), (8, 0), the blue polyline, which still starts and ends where the corner did](images/sweep-chaikin-open.svg)

The red dashed segments are the shrinkage: quarter of the first edge and quarter of the last edge, lost at the two ends. If your curve visibly creeps away from its starting point each round, you dropped the endpoints by accident.

## Open curves vs. closed polygons
<!-- bite: b5d71ea9-d2aa-4100-8661-908065176ab5 -->

In a **closed polygon**, every vertex is a corner, so every edge $P_i P_{i+1}$ (including $P_n P_0$) gets replaced by $(Q_i, R_i)$. The point count doubles every round: $N \to 2N \to 4N \to \dots$, and every old point is discarded.

In an **open curve** (a polyline with $n + 1$ points and $n$ edges, where $P_0$ and $P_n$ are endpoints rather than corners), you usually **keep the original endpoints** $P_0$ and $P_n$ and only cut the interior corners (worked example 4). With endpoints kept, $n$ edges give $2n$ new points plus the 2 pinned ends; with endpoints dropped, the curve shrinks inward from both ends.

## Worked example 5: a closed triangle with halves
<!-- bite: eba733ec-8659-4e4e-8fdb-5e9d8606cc03 -->

**Formula.** The same $Q$ and $R$ rule on every edge, wrap edge included — but this time the sloping edges give halves, which is where hand working slips.

**Knowns:** the closed triangle $P_0 = (-4, 0)$, $P_1 = (4, 0)$, $P_2 = (0, 6)$: negative coordinates on the base, and height $6$ on the sloping edges.

**Unknowns:** the six new points $=?$

## Worked example 5 continued: six exact points
<!-- bite: 90c000bf-834b-43eb-93fa-26b4457a18c3 -->

**Put in the values.** One sloping edge in full, then all three edges in a table:

$$Q_1 = \tfrac34(4, 0) + \tfrac14(0, 6) = \mathbf{(3, 1.5)} \qquad R_1 = \tfrac14(4, 0) + \tfrac34(0, 6) = \mathbf{(1, 4.5)}$$

| Edge | $Q$ (a quarter along) | $R$ (three quarters along) |
|---|---|---|
| $P_0P_1$: $(-4, 0) \to (4, 0)$ | $\frac34(-4,0) + \frac14(4,0) = \mathbf{(-2, 0)}$ | $\frac14(-4,0) + \frac34(4,0) = \mathbf{(2, 0)}$ |
| $P_1P_2$: $(4, 0) \to (0, 6)$ | $\mathbf{(3, 1.5)}$ (above) | $\mathbf{(1, 4.5)}$ (above) |
| $P_2P_0$ (wrap): $(0, 6) \to (-4, 0)$ | $\frac34(0,6) + \frac14(-4,0) = \mathbf{(-1, 4.5)}$ | $\frac14(0,6) + \frac34(-4,0) = \mathbf{(-3, 1.5)}$ |

The six points are $(-2, 0), (2, 0), (3, 1.5), (1, 4.5), (-1, 4.5), (-3, 1.5)$. The halves are exact: a quarter of a height of 6 is $1.5$, and three quarters is $4.5$. Writing $(3, 2)$ for $(3, 1.5)$ is not rounding to a tidy answer — it moves the point off the edge.

## Seeing worked example 5
<!-- bite: 2b20b64e-c037-45e1-8f3b-94bcfba0289d -->

![One round of Chaikin's algorithm on the closed triangle (-4, 0), (4, 0), (0, 6). The six new points are (-2, 0), (2, 0), (3, 1.5), (1, 4.5), (-1, 4.5), (-3, 1.5): the sloping edges give exact halves like (3, 1.5), which are the true quarter and three-quarter points, not roundings](images/sweep-chaikin-triangle.svg)

Negative base coordinates change nothing about the rule — each coordinate is blended on its own. What changes is only the temptation to round the halves away.

## Why it comes before Bézier curves
<!-- bite: 3cf17ad4-ecc8-47cf-b1a6-df76a8244bac -->

In 1974, George Chaikin introduced corner cutting as a fast way to generate curves using only simple arithmetic (no polynomials, no calculus). It sits naturally before Bézier curves for three reasons:

1. **Same building block, simpler idea:** Both Chaikin and Bézier curves are built from repeated linear interpolation (`lerp`). Chaikin applies `lerp` at fixed ratios ($\frac{1}{4}$ and $\frac{3}{4}$) across the whole polygon at once; Bézier curves ([[computer-graphics/19-curves-1|Curves 1]]) apply `lerp` at a variable $t \in [0, 1]$ to trace one point at a time.
2. **Introduces the control polygon:** It shows how a rough cage of straight lines can guide a smooth curve that stays inside the polygon's boundary without passing through the original corners.
3. **Foundation of subdivision and B-splines:** Mathematicians later proved that Chaikin's curve converges to a **quadratic uniform B-spline** ([[computer-graphics/23-curves-5|Curves 5]]), and the same corner-cutting idea scales up to 3D **subdivision surfaces** ([[computer-graphics/26-geometry-and-meshes|Geometry and Meshes]]).

## Runnable check
<!-- bite: 4627abbb-f5f1-46ee-ba46-f702336bfb00 -->

The rounds above are one small function. Run it and check its output against the hand working — every list below is a worked example you have already done:

```python
# chaikin.py — run: python3 chaikin.py
def lerp(a, b, t):
    return ((1 - t) * a[0] + t * b[0], (1 - t) * a[1] + t * b[1])

def chaikin(points, rounds, closed=True):
    pts = list(points)
    for _ in range(rounds):
        edges = [(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))] if closed \
            else [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
        pts = [p for a, b in edges for p in (lerp(a, b, 0.25), lerp(a, b, 0.75))]
    return pts

def clean(p):
    return tuple(int(v) if v == int(v) else round(v, 2) for v in p)

def show(name, pts):
    print(name, [clean(p) for p in pts])

square = [(0, 0), (4, 0), (4, 4), (0, 4)]
show('square round 1:', chaikin(square, 1))
r2 = chaikin(square, 2)
print('square round 2:', len(r2), 'points; points 3 and 4 are', clean(r2[2]), 'and', clean(r2[3]))
show('open corner, endpoints dropped:', chaikin([(0, 0), (4, 4), (8, 0)], 1, closed=False))
show('triangle round 1:', chaikin([(-4, 0), (4, 0), (0, 6)], 1))
```

Save it as `chaikin.py` and run `python3 chaikin.py`. You should see:

```
square round 1: [(1, 0), (3, 0), (4, 1), (4, 3), (3, 4), (1, 4), (0, 3), (0, 1)]
square round 2: 16 points; points 3 and 4 are (3.25, 0.25) and (3.75, 0.75)
open corner, endpoints dropped: [(1, 1), (3, 3), (5, 3), (7, 1)]
triangle round 1: [(-2, 0), (2, 0), (3, 1.5), (1, 4.5), (-1, 4.5), (-3, 1.5)]
```

Worked examples 2, 3, 4 and 5, all checking out — including the triangle's exact halves, which the code produces with no rounding at all.

## Common pitfalls
<!-- bite: 20a3212d-0e75-4b35-9a6a-672407ede70b -->

1. **Mixing up the two Chaikin points.** $Q_i$ is a quarter of the way from $P_i$ ($\frac{3}{4}P_i + \frac{1}{4}P_{i+1}$); $R_i$ is three-quarters ($\frac{1}{4}P_i + \frac{3}{4}P_{i+1}$). Notice the larger weight belongs to the closer endpoint.
2. **Forgetting the wrap-around edge on a closed polygon.** A 4-point closed square has 4 edges, not 3—don't forget $P_3 \to P_0$.
3. **Confusing Chaikin with Bézier.** Chaikin's corner cutting converges to a quadratic B-spline, not a Bézier curve—moving one point only affects the nearby corners (local control).

## Common pitfalls: rounds and endpoints
<!-- bite: c15677d8-9f6b-4e85-a71d-1f80804911f9 -->

4. **Keeping the old points.** The new list is only $Q$ and $R$ points — the polygon's vertices are discarded every round (worked examples 2 and 3). Keeping them doubles nothing, leaves every corner in place, and the limit curve wrongly passes through the original corners.
5. **Dropping an open curve's endpoints without noticing.** Applying the bare rule to an open polyline shrinks it a quarter-edge from each end, every round (worked example 4). Pin $P_0$ and $P_n$, or accept and state the shrinkage.
6. **Reading $Q$ and $R$ left-to-right instead of along the edge.** $Q$ is a quarter of the way *from $P_i$*, in the direction of travel. On the wrap edge $P_3 \to P_0$, going down the left side, $Q_3 = (0, 3)$ is the upper point (worked example 2) — labelling by screen position swaps every $Q$ and $R$ on reversed edges.

## Limits: what corner cutting cannot do
<!-- bite: e599ae41-9703-4b08-881a-5dd8f8ae207e -->

- **It never passes through the original corners.** On a closed polygon every vertex is discarded in round 1 and cut further every round after, so the limit curve stays strictly inside the starting polygon, corners included. If a curve must pass through every given point, that is a different tool — the interpolating families of [[computer-graphics/23-curves-5|Curves 5]].
- **The point count doubles every round.** A 4-point square is 4096 points after 10 rounds, and drawing implementations stop after a few rounds and join the points with straight segments. The smoothness you see is short segments, not the limit curve itself.
- **One fixed ratio means one curve family.** Quarter and three-quarters, everywhere, always: the limit is always the same quadratic B-spline shape, with no handle for "pass through here" or "leave in this direction". That control is what Bézier curves add next.

## Check your understanding
<!-- bite: d2b8cd3f-d9a1-4843-8902-89cb50e20554 -->

Try each one before you open the answer.

1. <!-- q: mcq id="9c3f1a20" -->
   Why does $Q_i = \frac{3}{4}P_i + \frac{1}{4}P_{i+1}$ sit closer to $P_i$ than to $P_{i+1}$?

   - [x] Because $P_i$ has the larger weight ($\frac{3}{4}$), so the blend stays 75% toward $P_i$
   - [ ] Because $P_{i+1}$ is always at the origin
   - [ ] Because $t = \frac{3}{4}$ in the line formula $(1-t)P_i + tP_{i+1}$

   <details><summary>Answer</summary>

   Because $P_i$ has the larger weight ($\frac{3}{4}$). In the line formula $(1-t)P_i + tP_{i+1}$, $Q_i$ is $t = \frac{1}{4}$ of the way from $P_i$ to $P_{i+1}$.

   </details>

2. <!-- q: mcq id="7e1d4b82" -->
   Which smooth curve family does Chaikin's corner-cutting algorithm converge to in the limit?

   - [ ] A cubic Bézier curve
   - [x] A quadratic uniform B-spline
   - [ ] A Lagrange interpolating polynomial

   <details><summary>Answer</summary>

   A quadratic uniform B-spline.

   </details>

3. <!-- q: mcq id="5f8f6dd0" -->
   An open Chaikin curve is rounded by applying $Q$ and $R$ to every edge and dropping the original endpoints each round. What happens to the curve's ends?

   - [ ] Nothing: the new $Q$ and $R$ points regenerate the same endpoints
   - [x] They shrink inward, losing a quarter of the first and last edges each round
   - [ ] They grow outward, past the original endpoints

   <details><summary>Answer</summary>

   They shrink inward: the new start is $Q_0$, a quarter along the first edge, and the new end is $R_{n-1}$, three quarters along the last (worked example 4). Keep the endpoints pinned if the curve must still start and end where it did.

   </details>

4. <!-- q: mcq id="1dcf8864" -->
   After one round on a closed polygon, where are the original vertices?

   - [ ] Kept, sitting between each $Q$ and $R$ pair
   - [x] Thrown away: the new polygon is only the $Q$ and $R$ points on the old edges
   - [ ] Moved to the midpoints of the old edges

   <details><summary>Answer</summary>

   Thrown away. A round replaces every vertex with the $Q$ and $R$ points on its two edges (worked examples 2 and 3), so no original corner survives into the next round — which is why the limit curve never passes through them.

   </details>

## Check your understanding: worked problems
<!-- bite: ec200cfb-f410-4709-9153-5b4fc150b9da -->

Work each one out on paper first, then type your answer.

1. <!-- q: gap id="5d7e2a90" answers="1;0;3;0" -->
   Fill in the gaps. One round of Chaikin on the edge from (0, 0) to (4, 0) gives Q = (___, ___) and R = (___, ___).

   <details><summary>Answer</summary>

   Q = ¾(0, 0) + ¼(4, 0) = (1, 0). R = ¼(0, 0) + ¾(4, 0) = (3, 0).

   </details>

2. <!-- q: exact id="a6f04c18" answer="24" -->
   A closed polygon has 6 corners. How many points does it have after two rounds of Chaikin's algorithm?

   <details><summary>Answer</summary>

   24. Each round turns every edge into two points, doubling the count: 6 → 12 → 24.

   </details>

3. <!-- q: sketch id="e7b3f6a2" -->
   Draw the closed square (0, 0), (4, 0), (4, 4), (0, 4) and one round of Chaikin's corner cutting on it. Label the new points.

   <details><summary>Answer</summary>

   ![Chaikin corner cutting on a square: round 0 has 4 points, round 1 an octagon of 8, round 2 has 16 and round 3 has 32, getting rounder each time.](images/chaikin-rounds.svg)

   What to check:
   - The 8 new points are (1, 0), (3, 0), (4, 1), (4, 3), (3, 4), (1, 4), (0, 3), (0, 1).
   - Each is a quarter or three-quarters of the way along an edge.
   - Joined in order they make an octagon: every corner of the square has been cut off.

   </details>

4. <!-- q: gap id="9a226f65" answers="2;3;-2;1" -->
   Fill in the gaps. One round of Chaikin on the edge from (4, 4) to (-4, 0) gives Q = (___, ___) and R = (___, ___).

   <details><summary>Answer</summary>

   Q = ¾(4, 4) + ¼(-4, 0) = (3 - 1, 3 + 0) = (2, 3). R = ¼(4, 4) + ¾(-4, 0) = (1 - 3, 1 + 0) = (-2, 1). $Q$ is the point nearer $(4, 4)$, the edge's start — direction decides which is which, even with negatives in play.

   </details>

5. <!-- q: points id="d1006c13" xmin="0" xmax="8" ymin="0" ymax="4" step="1" answer="2,1 6,3" labels="Q,R" tolerance="0.2" ghost="0,0 8,4" -->
   The edge from (0, 0) to (8, 4) is shown faintly. Place $Q$, a quarter of the way along it, and $R$, three quarters of the way along it.

   <details><summary>Answer</summary>

   Q = ¾(0, 0) + ¼(8, 4) = (2, 1). R = ¼(0, 0) + ¾(8, 4) = (6, 3).

   </details>

6. <!-- q: gap id="f658ef2b" answers="3.75;3.25;3.25;3.75" -->
   Fill in the gaps. After round 1 on the square (0, 0), (4, 0), (4, 4), (0, 4), round 2 cuts the round-1 edge from (4, 3) to (3, 4). Its Q = (___, ___) and R = (___, ___).

   <details><summary>Answer</summary>

   Q = ¾(4, 3) + ¼(3, 4) = (3 + 0.75, 2.25 + 1) = (3.75, 3.25). R = ¼(4, 3) + ¾(3, 4) = (1 + 2.25, 0.75 + 3) = (3.25, 3.75). Both sit on that diagonal edge, inside the square — round-2 points are no longer on the original boundary (worked example 3).

   </details>

## Practice — independent tasks
<!-- bite: 1159af80-6e84-4dfe-aaa4-7e41189a4383 -->

1. **Supplementary, Chaikin** — run two rounds by hand on the closed triangle $(0, 0)$, $(8, 0)$, $(4, 8)$: all six points after round 1, then just the first edge and the count after round 2. **Done when** your round-1 points are $(2, 0), (6, 0), (7, 2), (5, 6), (3, 6), (1, 2)$, and round 2 starts $(3, 0), (5, 0)$ with 12 points in all. Check with `chaikin()` from the runnable check.
2. **Keep the endpoints in code** — extend `chaikin()` with a `keep_endpoints` option for open curves: pin the first and last points around the $Q$/$R$ points each round. **Done when** it prints $(0, 0), (1, 1), (3, 3), (5, 3), (7, 1), (8, 0)$ for the corner $(0, 0), (4, 4), (8, 0)$ — worked example 4's kept list, not its shrunken one.

## Before moving on
<!-- bite: 893aa978-1db9-40cf-a4ba-a8c23c1bfbdd -->

You can cut corners by hand with Chaikin's algorithm — one round or two, closed or open — say which points are $Q$ and which are $R$ by direction of travel, pin an open curve's endpoints instead of letting it shrink, and check code against hand working. **Next:** [[computer-graphics/19-curves-1|Curves 1: Bézier Curves from Straight Lines]]. Instead of cutting every edge at fixed $\frac{1}{4}$ and $\frac{3}{4}$ ratios, Bézier curves slide $t$ continuously from $0$ to $1$ to trace a smooth curve directly.

## Related
<!-- bite: bbad17ad-0e66-47b1-8703-09cfdf7c104d -->

- [[mathematics/04-linear-algebra/02-vectors/02-vectors-2|maths Vectors 2]] — the line formula (`lerp`) that Chaikin uses on every edge
- [[computer-graphics/19-curves-1|Curves 1]] — Bézier curves from straight lines
- [[computer-graphics/23-curves-5|Curves 5]] — B-splines (the curve family Chaikin converges to)
- [[computer-graphics/26-geometry-and-meshes|Geometry and Meshes]] — 3D subdivision surfaces built on the same corner-cutting idea
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: 96f36d04-7c94-4987-a474-c81d5e72d4c2 -->

**Level:** Beginner. **Covers:** Chaikin's corner-cutting algorithm ($Q_i$ at $\frac{1}{4}$, $R_i$ at $\frac{3}{4}$) in five worked examples, each pictured (one open corner; a closed square in one round and in a second round, where points leave the original boundary; an open curve with endpoints kept and dropped; a closed triangle with exact halves), open vs. closed polygons, why it precedes Bézier curves, and a runnable check of the hand arithmetic.

Extracted from the curves series and placed before Bézier curves in November 2026 to match the SSG 511 lecture sequence. Brought to standard on 2026-12-12: the five formula-first worked examples with pictures asserted in `scripts/diagrams/cg_sweep.py` (`chaikin_corner`, `chaikin_square`, `chaikin_round2`, `chaikin_open`, `chaikin_triangle`), a runnable check verified against them, the quiz taken from 5 to 10 questions, pitfalls from 3 to 6, and a limits bite. The quarter/three-quarter rule is the standard one, matching the lecture heading in the class notes.
