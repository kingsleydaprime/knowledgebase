---
id: ff6f5a4d-5f18-4557-8cd8-4b5c03c6f036
---

# Curves 5: B-splines and Other Curve Families

A B-spline is a chain of curve pieces joined smoothly, so you can have many control points and moving one only changes the curve nearby.

## Before you start
<!-- bite: 4679eb30-d914-4b7a-a33a-5a09159c9639 -->

You can write a Bézier curve as a weighted sum of its control points ([[computer-graphics/20-curves-2|Curves 2]]), and you know that moving any one of its control points changes the whole curve.

**After this lesson you will be able to:**
1. Explain local versus global control, and what the B-spline knot vector does.
2. Connect Chaikin's corner cutting ([[computer-graphics/18-chaikins-algorithm|note 18]]) to quadratic B-splines.
3. Name the other common curve families, and sort them into curves that are pulled toward their points and curves that pass through them.

## What this lesson is about
<!-- bite: c615fe7b-2758-4997-a988-3ce26eb6387e -->

A Bézier curve has two limits. **Its degree grows with its control points**: 20 points means a degree-19 polynomial, which is slow and hard to control. And **moving any one control point changes the whole curve**. For a long path, like the outline of a car or a road in a game, both are a problem.

Beside Bézier curves, graphics has a whole family of other curve types that fix one problem or another. B-splines come first, because they fix both.

## Terms used in B-splines
<!-- bite: d588a584-e262-4a4b-8856-50dd855d03b1 -->

1. **Convex hull**: This is the smallest convex shape containing all the control points — the shape a rubber band makes when stretched around them.
2. **Knot vector**: This is the list of non-decreasing numbers $t_0 \le t_1 \le \dots$ that marks where a B-spline's polynomial pieces join.
3. **Order**: This is a B-spline's degree plus 1, written $k$.
4. **Local control**: This is the property that moving one control point only changes the nearby part of the curve.
5. **Approximating and interpolating**: An approximating curve is pulled toward its points; an interpolating curve passes through them.

## 6. B-spline curves
<!-- bite: 70b66c7c-1eca-4bd4-957d-0b4e1261bc7c -->

**A B-spline is built from several polynomial pieces joined smoothly.** It is more flexible than a Bézier curve because **the degree does not have to grow with the number of control points.** It is a weighted sum of the control points with B-spline basis functions $N_{i,k}(t)$:

$$C(t) = \sum_{i=0}^{n} P_i\,N_{i,k}(t),\qquad t_{k-1} \le t \le t_{n+1},\qquad n \ge k - 1$$

- There are $n + 1$ control points. **$k$ is the order, and the degree is $k - 1$.**
- **The knot vector** $t_0 \le t_1 \le \dots \le t_{n+k}$ marks where the pieces join.

## Seeing a B-spline as pieces
<!-- bite: 4eae9b11-f3f2-4d97-87b5-d6867f55ba3a -->

![A quadratic B-spline (order 3) with five control points (0, 0), (2, 4), (5, 5), (7, 1), (10, 3) and knots 0 to 7. The curve is three separate quadratic pieces, for t from 2 to 3, 3 to 4 and 4 to 5, joined smoothly at t = 3, the point (3.5, 4.5), and t = 4, the point (6, 3). Adding a sixth control point would add a fourth piece, still quadratic: the degree does not grow with the number of points](images/sweep-bspline-pieces.svg)

Five control points, order $k = 3$ (degree 2), so the curve is three quadratic pieces, for $t$ from $t_2 = 2$ to $t_5 = 5$, joined smoothly at $t = 3$ and $t = 4$. A sixth point would add a fourth quadratic piece; the degree stays 2.
## The B-spline basis functions (Cox–de Boor)
<!-- bite: 3709572f-2787-4858-8c4d-2d676629765c -->

- **The basis functions come from the Cox–de Boor recursion.** In words: order-1 functions are "1 on their own knot interval, 0 elsewhere", and each higher order blends two neighbouring lower-order functions with linear ramps:

$$N_{i,1}(t) = \begin{cases} 1 & t_i \le t < t_{i+1} \\ 0 & \text{otherwise}\end{cases}$$

$$N_{i,k}(t) = \frac{t - t_i}{t_{i+k-1} - t_i}\,N_{i,k-1}(t) + \frac{t_{i+k} - t}{t_{i+k} - t_{i+1}}\,N_{i+1,k-1}(t)$$

(A term with a zero denominator is taken as 0.)

## Seeing the basis functions
<!-- bite: fb8f0b78-e2b8-4786-98b1-c07c1e28f91b -->

![B-spline basis functions on the knots 0, 1, 2, ..., 7. Top: one function at each order, built by the Cox-de Boor recursion: order 1 is a box, 1 on its own interval; order 2 is a tent that peaks at 1; order 3 is a smooth bump that peaks at 0.75. Bottom: the five order-3 functions for five control points; between t = 2 and t = 5 they always add up to 1, and each is non-zero over only three intervals, which is why moving one control point changes only part of the curve](images/sweep-bspline-basis.svg)

Top: one function at each order, a box, a tent and a smooth bump, each built from two of the order below. Bottom: the five order-3 functions on the knots $0, 1, \dots, 7$. They add to exactly 1 from $t = 2$ to $t = 5$ ($t_{k-1}$ to $t_{n+1}$ with $k = 3$, $n = 4$), and each is non-zero over only three intervals.
## Worked example 1: B-spline weights at $t = 2.5$, by Cox-de Boor
<!-- bite: c2d7afbd-8b2c-4519-b821-bc7346de0572 -->

**Formula.** The Cox–de Boor recursion above: order $1$ is $1$ on its own interval, and $N_{i,k}(t) = \frac{t-t_i}{t_{i+k-1}-t_i}N_{i,k-1}(t) + \frac{t_{i+k}-t}{t_{i+k}-t_{i+1}}N_{i+1,k-1}(t)$.

**Knowns:** the quadratic B-spline ($k = 3$) from the pieces picture — control points $P_0 = (0,0)$, $P_1 = (2,4)$, $P_2 = (5,5)$, $P_3 = (7,1)$, $P_4 = (10,3)$ on knots $0, 1, 2, 3, 4, 5, 6, 7$ — evaluated at $t = 2.5$, in the piece $[2, 3)$.

**Unknowns:** the order-$3$ weights at $t = 2.5 = ?$ (check they add to $1$), and the curve point $=?$

**Put in the values**, order by order. Order $1$: only $N_{2,1} = 1$ (the interval $[2,3)$ contains $2.5$). Order $2$ tents at $2.5$: $N_{1,2} = \frac{1}{2}$ and $N_{2,2} = \frac{1}{2}$ (each halfway down from its peak at a knot), everything else $0$. Order $3$, the three active ones:

$$N_{0,3} = \tfrac{2.5-0}{2-0}(0) + \tfrac{3-2.5}{3-1}\left(\tfrac{1}{2}\right) = \tfrac{1}{8} \qquad N_{1,3} = \tfrac{2.5-1}{3-1}\left(\tfrac{1}{2}\right) + \tfrac{4-2.5}{4-2}\left(\tfrac{1}{2}\right) = \tfrac{3}{4} \qquad N_{2,3} = \tfrac{2.5-2}{4-2}\left(\tfrac{1}{2}\right) + \tfrac{5-2.5}{5-3}(0) = \tfrac{1}{8}$$

Sum check: $\frac{1}{8} + \frac{6}{8} + \frac{1}{8} = 1$ ✓ ($N_{3,3}$ and $N_{4,3}$ are $0$ here — only three weights are ever non-zero for $k = 3$). The point:

$$C(2.5) = \tfrac{1}{8}(0,0) + \tfrac{3}{4}(2,4) + \tfrac{1}{8}(5,5) = \mathbf{\left(\tfrac{17}{8}, \tfrac{29}{8}\right)} \approx (2.125,\ 3.625)$$

## Seeing worked example 1
<!-- bite: c6e98375-b861-4a85-887d-e89760fa55d5 -->

![Quadratic B-spline on knots 0 to 7 with control points (0, 0), (2, 4), (5, 5), (7, 1), (10, 3). At t = 2.5 the Cox-de Boor weights are 1/8 on P0, 3/4 on P1 and 1/8 on P2, shown as bars, and the point is (17/8, 29/8) where the dashed line t = 2.5 meets the curve](images/curves-23-bspline-weights.svg)

$P_3$ and $P_4$ have weight $0$ at $t = 2.5$: moving them would not move this point at all. That is local control, counted.

## Properties of B-splines
<!-- bite: 5f47c619-e8cc-4c38-aa74-07ab9da287d1 -->

What follows from that definition:

- **The maximum order is the number of control points** ("the number of vertices defining the B-spline polygon"). **With that order and suitable knots, the B-spline is a Bézier curve.**
- **Local control:** $N_{i,k}$ is non-zero only on $[t_i, t_{i+k})$, so moving $P_i$ changes only that stretch.
- The basis functions are never negative and sum to 1, so **the curve stays inside the convex hull** of its control points.
- **With distinct knots the curve has continuity $C^{k-2}$.** A cubic B-spline ($k = 4$) is smooth up to the second derivative — why it is the default in modelling tools.
## Seeing local control
<!-- bite: 0780b1ca-b922-49d6-81b5-5578a2571b9c -->

The same seven control points drive both curves. Move P5 up and the whole Bézier curve shifts, while the B-spline only changes near P5. Its left half stays exactly where it was.

![Moving one control point up: the whole Bezier curve changes shape, but the cubic B-spline only changes near the moved point and its left half stays the same.](images/bezier-vs-bspline-local-control.svg)
## Bézier vs B-spline
<!-- bite: ab5804bf-06c0-432a-b459-7f13ed84d9a9 -->

| | Bézier | B-spline |
|---|---|---|
| Degree | Number of control points − 1 | Chosen separately (order $k$) |
| Control | **Global** — one point moves the whole curve | **Local** — one point moves part of it |
| Extra ingredient | None | A knot vector |
| Relationship | | A Bézier is a B-spline with order = number of control points |
## Chaikin's corner cutting and B-splines
<!-- bite: 604e6453-ce43-41b4-a133-6f92a0da6233 -->

In [[computer-graphics/18-chaikins-algorithm|Chaikin's Algorithm]], you saw how cutting corners at $\frac{1}{4}$ and $\frac{3}{4}$ turns a jagged polygon into a smooth curve. **In the limit, Chaikin's corner-cutting curve is mathematically identical to a quadratic uniform B-spline ($k = 3$).** That's why it has local control and stays inside the convex hull.
## NURBS: weights on the control points
<!-- bite: 7f33948c-8232-4446-88e2-8da367b19ea4 -->

**NURBS** are B-splines with a **weight** on each control point. The letters stand for non-uniform rational B-splines: "non-uniform" because the knots can be unevenly spaced, and "rational" because the formula divides by the sum of the weights. A bigger weight pulls the curve harder toward that point.

## Seeing NURBS make a circle
<!-- bite: 43c121e9-dcea-4a5f-bec2-225579cb06a2 -->

The weights buy one thing ordinary Béziers and B-splines can't do: **exact circles and arcs**. A plain quadratic Bézier from $(1, 0)$ through the corner $(1, 1)$ to $(0, 1)$ bulges up to 0.061 outside the true quarter circle. Give the corner a weight of $\sqrt2/2 \approx 0.707$ and it lands exactly on the circle:

![A quarter circle of radius 1. The plain quadratic Bézier (orange) bulges outward up to 0.061; the NURBS with the corner control point (1, 1) weighted root 2 over 2 (red dashes) lies exactly on the true circle.](images/curve-nurbs-quarter-circle.svg)

That's why NURBS are the standard in **CAD** and 3D modelling tools, where a hole has to be exactly round → [[computer-graphics/26-geometry-and-meshes|note 26]].

## Worked example 2: a NURBS point on the exact circle
<!-- bite: 3cedda95-3be2-43a2-8e6b-979a09e2e5de -->

**Formula.** The rational quadratic: $C(t) = \frac{\sum_i w_i B_i^2(t) P_i}{\sum_i w_i B_i^2(t)}$, where $w_i$ is the weight on $P_i$ and $B_i^2$ are the ordinary quadratic weights from [[computer-graphics/20-curves-2|Curves 2]]. The division by the weight sum is the "rational" part — skip it and the point is wrong.

**Knowns:** $P_0 = (1, 0)$ with $w_0 = 1$, $P_1 = (1, 1)$ with $w_1 = \frac{\sqrt{2}}{2} \approx 0.707$, $P_2 = (0, 1)$ with $w_2 = 1$ (the quarter circle above), and $t = \frac{1}{2}$, where the Bézier weights are $\frac{1}{4}, \frac{1}{2}, \frac{1}{4}$.

**Unknowns:** $C\!\left(\frac{1}{2}\right) = ?$ (and is it on the unit circle?)

**Put in the values.** Weighted Bézier weights first: $w_iB_i^2 = 0.25 \times 1 = 0.25$, $0.5 \times 0.707 \approx 0.354$, $0.25 \times 1 = 0.25$. Denominator: $0.25 + 0.354 + 0.25 \approx 0.854$.

$$x = \frac{0.25(1) + 0.354(1) + 0.25(0)}{0.854} \approx \frac{0.604}{0.854} \approx 0.707 \qquad y = \text{the same} \approx 0.707$$

So $C\!\left(\frac{1}{2}\right) \approx \mathbf{\left(\frac{\sqrt{2}}{2}, \frac{\sqrt{2}}{2}\right)}$, whose distance from the origin is $\sqrt{0.5 + 0.5} = 1$ — exactly on the circle, where the plain Bézier point at $t = \frac{1}{2}$ bulges outside it.

## Seeing worked example 2
<!-- bite: 3cd5cd1b-d577-4049-a7e5-1f78ded83ef3 -->

![Quarter circle from (1, 0) via the weighted corner (1, 1) with weight 0.707 to (0, 1). The grey curve is the true quarter circle, the green dashed plain Bezier bulges outside it, and the red NURBS point at t = 1/2 is (0.707, 0.707), on the circle](images/curves-23-nurbs-point.svg)

## Curves that pass through their points
<!-- bite: 014983e6-da2e-4091-926d-51687b1dcbb6 -->

Béziers and B-splines are **pulled toward** their control points. Sometimes you want the opposite: a curve that goes **through** every point you give it, like a camera path through the spots you clicked. Three families do that:

1. **Catmull–Rom splines** pass through every point you give them. Each piece between two points uses the points on either side to set its direction. Handy for animation and camera paths.
2. **Hermite curves** are defined by two end points plus the direction (tangent) at each end, instead of control points. A cubic Bézier is a Hermite curve in disguise: $P_1$ and $P_2$ are the end tangents divided by 3, exactly the end conditions of [[computer-graphics/21-curves-3|Curves 3]].
3. **Polynomial interpolation (Lagrange)** forces one single curve through all the points. It works for a few points, but with many it can wiggle wildly between them.

## Seeing the curve families
<!-- bite: 89707d3f-af44-4d0f-a8d3-febd9bd948f8 -->

![Four panels. Bézier: pulled toward the control points, touches only the two ends. Catmull-Rom: passes through all four points. Hermite: two end points with a tangent arrow at each end. Lagrange through 7 points that are flat except one bump: it passes through all of them but wiggles below zero between them.](images/curve-families.svg)

Look at the Lagrange panel: the data is flat except one bump, and the curve still overshoots below zero between the flat points. That wiggle is why nobody draws long paths with one big polynomial; they chain small pieces, which is the B-spline and Catmull–Rom idea.

## Worked example 3: a Catmull-Rom midpoint
<!-- bite: 303f8e73-f188-459e-8447-5774028a5c9c -->

**Formula.** For the segment from $P_1$ to $P_2$, with neighbours $P_0$ before it and $P_3$ after it:

$$C(t) = \tfrac{1}{2}\Big[2P_1 + (-P_0 + P_2)t + (2P_0 - 5P_1 + 4P_2 - P_3)t^2 + (-P_0 + 3P_1 - 3P_2 + P_3)t^3\Big]$$

At $t = 0$ this is $P_1$ and at $t = 1$ it is $P_2$ — it passes through the segment ends, as promised. At $t = \frac{1}{2}$ the powers collapse to weights $\frac{1}{16}(-1, 9, 9, -1)$ on $(P_0, P_1, P_2, P_3)$.

**Knowns:** $P_0 = (0, 0)$, $P_1 = (2, 4)$, $P_2 = (6, 4)$, $P_3 = (8, 0)$.

**Unknown:** the segment midpoint $C\!\left(\frac{1}{2}\right) = ?$

**Put in the values:**

$$C\!\left(\tfrac{1}{2}\right) = \frac{-1(0,0) + 9(2,4) + 9(6,4) - 1(8,0)}{16} = \frac{(64,\ 72)}{16} = \mathbf{\left(4,\ \tfrac{9}{2}\right)}$$

The midpoint sits at $y = 4.5$, **above** the chord $P_1P_2$ at $y = 4$: the neighbours below set upward tangents at both ends, and the curve bulges with them while still passing through $P_1$ and $P_2$.

## Seeing worked example 3
<!-- bite: ff5a98e6-9472-4673-be31-8405ffeee003 -->

![Catmull-Rom segment from P1 (2, 4) to P2 (6, 4) with neighbours P0 (0, 0) and P3 (8, 0). The curve passes through P1 and P2, its midpoint at t = 1/2 is (4, 4.5) above the chord, and the dashed lines through the neighbours are the tangents at the ends](images/curves-23-catmullrom-mid.svg)

## Worked example 4: Hermite with given tangents
<!-- bite: 69004a53-12e5-483c-8672-ce4c640d9d71 -->

**Formula.** $H(t) = h_{00}P_0 + h_{10}m_0 + h_{01}P_1 + h_{11}m_1$, where $m_0, m_1$ are the tangents (derivatives with respect to $t$) at the ends, and $h_{00} = 2t^3 - 3t^2 + 1$, $h_{10} = t^3 - 2t^2 + t$, $h_{01} = -2t^3 + 3t^2$, $h_{11} = t^3 - t^2$. At $t = \frac{1}{2}$ these are $\frac{1}{2}, \frac{1}{8}, \frac{1}{2}, -\frac{1}{8}$.

**Knowns:** $P_0 = (0, 0)$ with $m_0 = (0, 6)$ (straight up), and $P_1 = (6, 0)$ with $m_1 = (0, -6)$ (straight down).

**Unknown:** $H\!\left(\frac{1}{2}\right) = ?$

**Put in the values**, term by term:

| Term | Working | Contribution |
|---|---|---|
| $h_{00}P_0$ | $\frac{1}{2}(0, 0)$ | $(0, 0)$ |
| $h_{10}m_0$ | $\frac{1}{8}(0, 6)$ | $(0, 0.75)$ |
| $h_{01}P_1$ | $\frac{1}{2}(6, 0)$ | $(3, 0)$ |
| $h_{11}m_1$ | $-\frac{1}{8}(0, -6)$ | $(0, 0.75)$ |

$$H\!\left(\tfrac{1}{2}\right) = \mathbf{(3,\ 1.5)}$$

The two tangent terms add $0.75$ each — note $h_{11}$ is **negative**, and $m_1$ points down, so the product still lifts. The matching cubic Bézier has controls $P_0 + m_0/3 = (0, 2)$ and $P_1 - m_1/3 = (6, 2)$ ([[computer-graphics/21-curves-3|Curves 3]]) and gives the same point: a Hermite curve is a Bézier in disguise, with the tangents as the data.

## Seeing worked example 4
<!-- bite: f3b272dd-ab1c-42cd-95f7-cc4592102259 -->

![Hermite curve from (0, 0) with tangent (0, 6) to (6, 0) with tangent (0, -6), drawn with orange tangent arrows at half length and grey dashed thirds landing on the matching Bezier controls (0, 2) and (6, 2). H(1/2) is (3, 1.5) on the curve](images/curves-23-hermite-mid.svg)

## Worked example 5: Lagrange through three points, at a fresh $x$
<!-- bite: f94b422c-69c8-485c-b032-c8deae445275 -->

**Formula.** Written as $y(x)$ through $(x_i, y_i)$: $y(x) = \sum_i L_i(x)\,y_i$ with $L_i(x) = \prod_{j \ne i} \frac{x - x_j}{x_i - x_j}$. The basis values $L_i(x)$ always add to $1$.

**Knowns:** $(0, 0)$, $(2, 6)$, $(4, 0)$, evaluated at $x = 1$ — a point that is none of the three.

**Unknowns:** $L_0(1), L_1(1), L_2(1) = ?$ and $y(1) = ?$

**Put in the values**, one basis value at a time:

$$L_0(1) = \frac{(1-2)(1-4)}{(0-2)(0-4)} = \frac{3}{8} \qquad L_1(1) = \frac{(1-0)(1-4)}{(2-0)(2-4)} = \frac{3}{4} \qquad L_2(1) = \frac{(1-0)(1-2)}{(4-0)(4-2)} = -\frac{1}{8}$$

Sum check: $\frac{3}{8} + \frac{6}{8} - \frac{1}{8} = 1$ ✓ (one basis value is negative — allowed outside the middle point's neighbourhood, unlike Bézier weights).

$$y(1) = \tfrac{3}{8}(0) + \tfrac{3}{4}(6) - \tfrac{1}{8}(0) = \mathbf{4.5} \qquad \text{so the curve point is } \mathbf{(1,\ 4.5)}$$

## Seeing worked example 5
<!-- bite: dabdf9f6-8aee-436f-94f2-27b12b06846d -->

![The Lagrange quadratic through (0, 0), (2, 6) and (4, 0), with a dashed line at x = 1 meeting it at (1, 4.5). At x = 1 the basis values are 3/8, 3/4 and -1/8, adding to 1](images/curves-23-lagrange-x1.svg)

## Pulled toward, or passing through
<!-- bite: 2bd92019-9a4f-4f54-994a-25a80592118b -->

The main difference to remember:

| Family | Through its points? | Used for |
|---|---|---|
| Bézier | First and last only; pulled toward the rest | Fonts, SVG, design tools, easing |
| B-spline | Pulled toward them; local control | Modelling long smooth curves |
| NURBS | Like B-splines, with weights | CAD, exact circles and arcs |
| Catmull–Rom | Through every point | Animation and camera paths |
| Hermite | Through both ends, with set end directions | Joining curves smoothly, animation |
| Lagrange | Through every point, but wiggles | A few points only |

A one-sentence version for an exam: **Bézier curves and B-splines approximate their control points (the points pull the curve), while Catmull–Rom and Lagrange curves interpolate them (the curve passes through every point).**

## Common pitfalls
<!-- bite: b852da62-cb0d-47a3-9679-53fe2d9b0b39 -->

1. **Expecting a B-spline to pass through its control points.** Like a Bézier, it is pulled toward them.
2. **Forgetting the knot vector** when asked what a B-spline needs that a Bézier doesn't.
3. **Using one high-degree polynomial through many points.** It wiggles. Chain pieces instead.

## Common pitfalls: neighbours, tangents, and denominators
<!-- bite: 6d5cd9fe-132f-4c7e-b07e-07995abf9d4c -->

4. **Mixing up which Catmull-Rom points are the segment.** The segment is the **middle** pair $P_1P_2$; $P_0$ and $P_3$ are the outside neighbours that set the tangents (worked example 3). Using $P_0$ as a segment end draws the wrong piece entirely.
5. **Using a Hermite tangent as a Bézier offset (or dropping its sign).** $m_0$ is the full derivative; the matching Bézier control is $P_0 + m_0/3$. And $h_{11}$ is negative at $t = \frac{1}{2}$ — with $m_1$ pointing down, that minus sign is what lifts the midpoint (worked example 4).
6. **Forgetting to divide a NURBS point by the weight sum.** The weighted numerator alone is not on the curve (worked example 2: numerator $0.604$, point $0.604/0.854$). No division, no exact circle.

## Limits: pieces, tangents, and one big polynomial
<!-- bite: 7ad1b721-17d2-4e6d-8f34-6f1f77abb908 -->

- **B-splines and NURBS usually only approximate.** Except at clamped ends, the curve is pulled toward its control points, not through them — Catmull-Rom, Hermite ends, and Lagrange are the through-points tools above, each with its own price.
- **Catmull-Rom tangents come from the neighbours, for better or worse.** Evenly spaced, clicked points give calm pieces (worked example 3); uneven spacing or a sharp turn in the clicked points can make a piece loop past its neighbours. Nothing in the formula prevents it.
- **Hermite needs tangents supplied.** Wrong or missing $m_0, m_1$ means a wrong curve through the right points — the data is the tangents, not an afterthought.
- **One Lagrange polynomial for many points wiggles between them**, and its basis values go negative outside the points' span (worked example 5, at $x = 1$). Chaining small pieces — the B-spline and Catmull-Rom idea — is the fix this lesson started from.

## Check your understanding
<!-- bite: 8f22eefc-ae6f-4ac2-aaf5-4fbcfeae1076 -->

Try each one before you open the answer.

1. <!-- q: mcq id="b3dc0668" -->
   You move one control point of a long Bézier curve. What happens?

   - [ ] Only the nearby part of the curve changes
   - [x] The whole curve changes (global control)

   <details><summary>Answer</summary>

   The whole curve changes. B-splines fix this with local control.

   </details>

2. <!-- q: open id="9b6e2194" -->
   Why does moving one control point of a cubic B-spline with many points leave most of the curve unchanged?

   <details><summary>Answer</summary>

   Each basis function is non-zero only over k knot intervals, so each control point's weight is zero elsewhere.

   </details>

3. <!-- q: mcq id="1f2a6c3e" -->
   Which curve family is used in CAD because it can draw an exact circle?

   - [ ] Catmull–Rom
   - [x] NURBS
   - [ ] Lagrange

   <details><summary>Answer</summary>

   NURBS. The weight on each control point lets it make exact circles and arcs, which plain Béziers and B-splines can only approximate.

   </details>

4. <!-- q: mcq id="4b9d0e71" -->
   You want a camera path that passes through every point a designer clicks. Which family fits?

   - [ ] Bézier
   - [ ] B-spline
   - [x] Catmull–Rom

   <details><summary>Answer</summary>

   Catmull–Rom, which passes through every point. Bézier and B-splines are only pulled toward their points.

   </details>

5. <!-- q: gap id="8e3c51d7" answers="Hermite" -->
   Fill in the gap. A curve defined by two end points and the direction at each end is a ___ curve.

   <details><summary>Answer</summary>

   Hermite. A cubic Bézier is a Hermite curve in disguise, with P₁ and P₂ set by the end directions divided by 3.

   </details>

## Check your understanding: worked problems
<!-- bite: 98c5adad-f466-47a9-b7fe-71d95363024c -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="c2e9b7d5" answer="4" -->
   A cubic B-spline (order k = 4) has 7 control points. Over how many knot intervals is each basis function non-zero?

   <details><summary>Answer</summary>

   4. $N_{i,k}$ is non-zero only on $[t_i, t_{i+k})$, which is $k = 4$ intervals, whatever the number of control points.

   </details>

2. <!-- q: gap id="1b2ec536" answers="3;17/4|4.25" -->
   Fill in the gaps. A Catmull-Rom segment runs from P1(2, 2) to P2(4, 6), with neighbours P0(0, 2) and P3(6, 2). At t = 1/2 the weights on (P0, P1, P2, P3) are -1/16, 9/16, 9/16, -1/16. The midpoint is (___, ___).

   <details><summary>Answer</summary>

   (3, 17/4). x = (0 + 18 + 36 - 6)/16 = 3. y = (-2 + 18 + 54 - 2)/16 = 68/16 = 17/4 = 4.25. The neighbours at y = 2 drag the tangents, but the segment still passes through P1 and P2.

   </details>

3. <!-- q: gap id="9f71d7e8" answers="5/2|2.5;3/2|1.5" -->
   Fill in the gaps. A Hermite curve goes from P0(0, 0) with tangent m0(4, 0) to P1(4, 4) with tangent m1(0, 4). At t = 1/2 the basis weights are 1/2, 1/8, 1/2, -1/8. H(1/2) = (___, ___).

   <details><summary>Answer</summary>

   (5/2, 3/2). x = 1/2(0) + 1/8(4) + 1/2(4) - 1/8(0) = 2.5. y = 1/2(0) + 1/8(0) + 1/2(4) - 1/8(4) = 2 - 0.5 = 1.5. The negative h11 with an upward m1 pulls y down.

   </details>

4. <!-- q: exact id="7c1358b7" answer="3" -->
   A Lagrange quadratic passes through (0, 0), (1, 3) and (3, 0). What is y at x = 2? The basis values at x = 2 are -1/3, 1 and 1/3.

   <details><summary>Answer</summary>

   3. y = (-1/3)(0) + 1(3) + (1/3)(0) = 3. All of the value at x = 2 comes from the middle point, whose basis value there is exactly 1.

   </details>

5. <!-- q: gap id="5a3dfca0" answers="1/8|0.125;3/4|0.75;1/8|0.125" -->
   Fill in the gaps. For the quadratic B-spline on knots 0, 1, 2, 3, 4, 5, 6, 7 with control points (0, 0), (2, 4), (5, 5), (7, 1), (10, 3), the Cox-de Boor weights at t = 2.5 on P0, P1, P2 are ___, ___ and ___.

   <details><summary>Answer</summary>

   1/8, 3/4 and 1/8, adding to 1. P3 and P4 have weight 0 at t = 2.5 — local control again — and the point is 1/8(0, 0) + 3/4(2, 4) + 1/8(5, 5) = (17/8, 29/8).

   </details>

## Before moving on
<!-- bite: 5fe43261-f02d-4477-b290-87d71d9715e7 -->

You can explain local control and the knot vector, connect Chaikin's algorithm to quadratic B-splines, and sort curve families into "pulled toward" and "passes through". **Next:** [[computer-graphics/24-visible-surface-detection|Visible Surface Detection]]. You can now draw lines, curves and filled shapes, and move them. With many shapes in a 3D scene, some hide others, so the last Part 1 question is which ones to draw.

## Related
<!-- bite: 0929ed5d-3add-478b-98d8-669b3f75e96e -->

- [[computer-graphics/18-chaikins-algorithm|Chaikin's Algorithm]] — corner cutting (the geometric origin of quadratic B-splines)
- [[computer-graphics/19-curves-1|Curves 1]] — Bézier curves from straight lines
- [[computer-graphics/26-geometry-and-meshes|Geometry and Meshes]] — NURBS, subdivision surfaces, the CAD divide
- [[computer-graphics/34-animation-and-simulation|Animation]] — curves as motion paths
- [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-2|Interpolation and splines]]
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: 8453df20-acf4-48b9-9b1f-f5f2c9de4b36 -->

**Level:** Intermediate. **Covers:** why long curves need more than Bézier; B-splines, the knot vector and the Cox–de Boor recursion; local control; NURBS and exact circles; Catmull–Rom, Hermite and Lagrange curves; and approximating versus interpolating curves.

Part 5 of 5 on curves, in Part 1 of the course. The B-spline section comes from the earlier single curves note (Chaikin's corner cutting was moved to [[computer-graphics/18-chaikins-algorithm|note 18]] before Bézier curves); the other curve families were added in November 2026 from the author's study conversation, where he asked what else there is beside Bézier.

Brought to standard on 2026-12-12: one calculable worked example per family the lesson teaches, each pictured (quadratic B-spline weights at $t = 2.5$ by Cox–de Boor, point $\left(\frac{17}{8}, \frac{29}{8}\right)$; a NURBS point on the exact circle; a Catmull-Rom midpoint; a Hermite midpoint with given tangents; a Lagrange value at a fresh $x = 1$), with pictures asserted in `scripts/diagrams/cg_more_examples.py` (`curves_lesson_23()`); quiz from 6 to 10 questions, the new four all calculations on fresh numbers; pitfalls from 3 to 6; a limits bite; and the Chaikin hand-off corrected to lesson 18.
