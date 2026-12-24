---
id: fde8507f-8697-4903-9b04-85923d54a9a9
---

# Curves 4: de Casteljau, Splitting and Drawing with Lines

**de Casteljau's algorithm finds a point on a Bézier curve by repeating one simple line step.**

## Before you start
<!-- bite: 5e87a314-f986-4d38-9d66-0904a266c15e -->

You can build a Bézier point in layers ([[computer-graphics/20-curves-2|Curves 2]]), evaluate a cubic and its end velocities ([[computer-graphics/21-curves-3|Curves 3]]), and use the dot product ([[mathematics/04-linear-algebra/02-vectors/03-vectors-3|maths Vectors 3]]).

**After this note you will be able to:**
1. Run de Casteljau by hand and read off the control points of each half.
2. Find the distance from a point to a line segment, with the clamp.
3. Draw a quadratic Bézier with straight lines to a given tolerance, and say how many lines it needs.

## What de Casteljau's algorithm is
<!-- bite: e8441ca7-bed6-4040-9b14-5951ce163c4f -->

de Casteljau's algorithm is the "lerp of lerps" from [[computer-graphics/19-curves-1|Curves 1]], done properly for any number of control points. It's how computers work out Bézier points, because it needs nothing but the line formula.

It also does something the formula can't: as a side effect, it **splits** the curve into two smaller Bézier curves. That's the key to drawing curves on a screen, which can only draw pixels and straight lines. Split the curve until each piece is nearly straight, then draw each piece as a line.

## de Casteljau and splitting
<!-- bite: 496749cc-a816-47b3-b7de-c74d6e9031cb -->

**To find $B(t)$, repeatedly take points a fraction $t$ of the way along each segment:**

$$P_i^{\,r} = (1-t)P_i^{\,r-1} + tP_{i+1}^{\,r-1},\qquad P_i^{\,0} = P_i,\qquad B(t) = P_0^{\,n}$$

It forms a triangle of points; the one at the bottom is $B(t)$. **It is numerically stable and needs only interpolation** — no powers of $t$.
The split picture just below shows this triangle at $t = \tfrac12$; the worked example further down builds it level by level, in orange and green.

## Seeing a split at $t = \tfrac12$
<!-- bite: d605227a-d6fc-460f-89d1-48b3055eee16 -->

![Splitting the cubic P0 (1, 2), P1 (3, 8), P2 (8, 9), P3 (7, 3) at t = 1/2 with de Casteljau. The first half has control points (1, 2), (2, 5), (3.75, 6.75), (5.125, 7): the left edge of the triangle of points. The second half has (5.125, 7), (6.5, 7.25), (7.5, 6), (7, 3): the right edge. Together the two halves are exactly the original curve](images/sweep-bezier-split.svg)

The triangle of points at $t = \tfrac12$ for $P_0(1, 2)$, $P_1(3, 8)$, $P_2(8, 9)$, $P_3(7, 3)$. Its left edge, $(1, 2), (2, 5), (3.75, 6.75), (5.125, 7)$, is the first half's control polygon (blue); its right edge, read from the bottom up, is the second half's (orange).

## Splitting a Bézier curve with de Casteljau
<!-- bite: b89c208f-a6a3-44d2-9b37-4c187b9f8113 -->

**Splitting.** The part of the curve for $t \in [0, s]$ is itself a cubic Bézier. **Its control points are the left edge of the de Casteljau triangle at $t = s$**: $P_0^0, P_0^1, P_0^2, P_0^3$. The second part uses the right edge, read from the bottom up.

**For $s = \tfrac12$ — the "first half" $B_1(t) = B(t/2)$:**

$$Q_0 = P_0,\quad Q_1 = \frac{P_0 + P_1}{2},\quad Q_2 = \frac{P_0 + 2P_1 + P_2}{4},\quad Q_3 = \frac{P_0 + 3P_1 + 3P_2 + P_3}{8}$$

and the second half has control points $Q_3$, $\frac{P_1 + 2P_2 + P_3}{4}$, $\frac{P_2 + P_3}{2}$, $P_3$. **It is still a cubic because replacing $t$ by $t/2$ in a degree-3 polynomial gives another degree-3 polynomial.**
## Worked (b): de Casteljau at t = 1/2
<!-- bite: 537edf1f-0c91-4391-91ff-1035a316211b -->

| Level | Points |
|---|---|
| 0 | (1,2), (3,8), (8,9), (7,3) |
| 1 | (2,5), (5.5,8.5), (7.5,6) |
| 2 | (3.75,6.75), (6.5,7.25) |
| 3 | **(5.125, 7)** |

**$B(\tfrac12) = (5.125, 7)$.** First half's control points (first point of each level): $(1,2), (2,5), (3.75,6.75), (5.125,7)$. Second half (last point of each level, bottom up): $(5.125,7), (6.5,7.25), (7.5,6), (7,3)$. End tangents: $B'(0) = 3(P_1 - P_0) = (6,18)$, $B'(1) = 3(P_3 - P_2) = (-3,-18)$.

Check with the formula: $\frac{(1,2) + 3(3,8) + 3(8,9) + (7,3)}{8} = \frac{(41, 56)}{8} = (5.125, 7)$. ✓
## Seeing de Casteljau at t = ½
<!-- bite: 5ca513ac-95ef-4507-900b-5c1c39139d4b -->

Here is the same curve. Halfway along each dashed side of the control polygon gives the orange points. Halfway along the orange lines gives the green points. Halfway along the green line is B(½), and it sits right on the red curve.

![Cubic Bezier curve in red with its dashed control polygon P0 to P3, the orange and green de Casteljau midpoint levels, and the point B one half where they meet the curve.](images/bezier-de-casteljau.svg)
## Worked example 1: splitting a cubic at $t = \frac{1}{4}$
<!-- bite: 05813ffe-1f48-4688-8398-c264cfd3e799 -->

**Formula.** The de Casteljau levels at $t = \frac{1}{4}$: $P_i^{\,r} = \frac{3}{4}P_i^{\,r-1} + \frac{1}{4}P_{i+1}^{\,r-1}$, level by level. First half: first point of each level. Second half: last point of each level, bottom up.

**Knowns:** $P_0 = (0, 0)$, $P_1 = (0, 4)$, $P_2 = (8, 4)$, $P_3 = (8, 0)$, and $t = \frac{1}{4}$.

**Unknowns:** levels $1$–$3 = ?$, $B\!\left(\frac{1}{4}\right) = ?$, and both halves' control points $=?$

**Put in the values**, one level at a time (exact fractions kept):

| Level | Points |
|---|---|
| 0 | $(0, 0),\ (0, 4),\ (8, 4),\ (8, 0)$ |
| 1 | $\frac{3}{4}(0,0) + \frac{1}{4}(0,4) = \mathbf{(0, 1)}$, $\mathbf{(2, 4)}$, $\mathbf{(8, 3)}$ |
| 2 | $\mathbf{\left(\frac{1}{2}, \frac{7}{4}\right)}$, $\mathbf{\left(\frac{7}{2}, \frac{15}{4}\right)}$ |
| 3 | $\mathbf{\left(\frac{5}{4}, \frac{9}{4}\right)}$ |

First half (first point of each level): $(0, 0),\ (0, 1),\ \left(\frac{1}{2}, \frac{7}{4}\right),\ \left(\frac{5}{4}, \frac{9}{4}\right)$. Second half (last point of each level, bottom up): $\left(\frac{5}{4}, \frac{9}{4}\right),\ \left(\frac{7}{2}, \frac{15}{4}\right),\ (8, 3),\ (8, 0)$. Point counts per level: $4, 3, 2, 1$ — $10$ points in the whole triangle.

## Seeing worked example 1
<!-- bite: 20218de4-c38d-4794-a4d3-d2975a5e2d66 -->

![Splitting the cubic P0 (0, 0), P1 (0, 4), P2 (8, 4), P3 (8, 0) at t = 1/4 with de Casteljau. Level points (0, 1), (2, 4), (8, 3), then (1/2, 7/4), (7/2, 15/4), then B(1/4) (5/4, 9/4). The blue left edge is the first piece and the red right edge, read bottom up, is the second](images/curves-22-split-quarter.svg)

The $\frac{1}{4}$ weights are why the fractions appear: $\frac{3}{4}$ of an even coordinate stays tidy, but $\frac{1}{4}$ of $7$ does not — keep them exact until the end.

## Worked example 2: splitting a quadratic at $t = \frac{1}{3}$
<!-- bite: 63a0d325-27bc-44d9-a38a-de909adfa650 -->

**Formula.** The same levels, but only two rounds for a quadratic: level $1$ has $2$ points, level $2$ the curve point. First piece: first point of each level. Second piece: last point of each level, bottom up.

**Knowns:** $P_0 = (0, 0)$, $P_1 = (3, 6)$, $P_2 = (6, 0)$, and $t = \frac{1}{3}$.

**Unknowns:** level $1 = ?$, $B\!\left(\frac{1}{3}\right) = ?$, and both pieces $=?$

**Put in the values:**

$$\text{Level 1: } \tfrac{2}{3}(0,0) + \tfrac{1}{3}(3,6) = \mathbf{(1, 2)}, \qquad \tfrac{2}{3}(3,6) + \tfrac{1}{3}(6,0) = \mathbf{(4, 4)}$$

$$B\!\left(\tfrac{1}{3}\right) = \tfrac{2}{3}(1,2) + \tfrac{1}{3}(4,4) = \mathbf{\left(2,\ \tfrac{8}{3}\right)}$$

First piece: $(0, 0),\ (1, 2),\ \left(2, \frac{8}{3}\right)$. Second piece: $\left(2, \frac{8}{3}\right),\ (4, 4),\ (6, 0)$. Point counts: $3, 2, 1$ — $6$ in all. Note $B(1/3)$ as fractions, not $2.67$: the pieces' control points are exact only while the thirds are.

## Seeing worked example 2
<!-- bite: 1760ac80-d476-4f49-9916-302973842cc4 -->

![Splitting the quadratic P0 (0, 0), P1 (3, 6), P2 (6, 0) at t = 1/3. Level 1 points (1, 2) and (4, 4), B(1/3) (2, 8/3). The blue first piece is (0, 0), (1, 2), (2, 8/3) and the second piece is (2, 8/3), (4, 4), (6, 0)](images/curves-22-split-third-quad.svg)

## Worked example 3: recursive halves, and counting the pieces
<!-- bite: 83222be9-cd63-4848-abab-78741a619e8d -->

**Formula.** Split at $t = \frac{1}{2}$ (worked (b) above), then split each half at its own $\frac{1}{2}$. Each level of splitting doubles the piece count: $1 \to 2 \to 4$ pieces, with shared endpoints joining them — pieces $+1$ endpoints in all, not $4$ per piece.

**Knowns:** $P_0 = (0, 0)$, $P_1 = (1, 6)$, $P_2 = (7, 6)$, $P_3 = (8, 0)$.

**Unknowns:** $B\!\left(\frac{1}{4}\right)$, $B\!\left(\frac{1}{2}\right)$, $B\!\left(\frac{3}{4}\right) = ?$ (the joins after two levels), and the endpoint count $=?$

**Put in the values.** Weights at $t = \frac{1}{4}$ are $\frac{1}{64}(27, 27, 9, 1)$; at $t = \frac{3}{4}$ they reverse to $\frac{1}{64}(1, 9, 27, 27)$:

$$B\!\left(\tfrac{1}{4}\right) = \frac{27(0,0) + 27(1,6) + 9(7,6) + (8,0)}{64} = \mathbf{\left(\tfrac{49}{32}, \tfrac{27}{8}\right)} \qquad B\!\left(\tfrac{1}{2}\right) = \frac{(0,0) + 3(1,6) + 3(7,6) + (8,0)}{8} = \mathbf{\left(4, \tfrac{9}{2}\right)}$$

$$B\!\left(\tfrac{3}{4}\right) = \mathbf{\left(\tfrac{207}{32}, \tfrac{27}{8}\right)}$$

Two levels of halving: **4 pieces joined by 5 endpoints** ($P_0$, the three $B$ points above, $P_3$). The de Casteljau triangle for one split held $4 + 3 + 2 + 1 = 10$ points; the drawing after two levels needs only the $5$ joins — the rest were scaffolding.

## Seeing worked example 3
<!-- bite: 8886a959-cd0a-42b7-a7a8-b782d940f3ef -->

![Recursive halving of the cubic P0 (0, 0), P1 (1, 6), P2 (7, 6), P3 (8, 0) for drawing. After two levels there are 4 pieces joined by 5 endpoints: B(1/4) (49/32, 27/8), B(1/2) (4, 9/2), B(3/4) (207/32, 27/8), drawn orange against the curve](images/curves-22-recursive-halves.svg)

That count — pieces doubling, endpoints one more — is the flattening loop below, before its distance test even enters.

## Bézier runnable check
<!-- bite: 1e8f5b05-355e-421d-8986-f167bfe2dc70 -->

```python
# bezier.py — run: python3 bezier.py
def lerp(a, b, t):
    return tuple((1 - t) * x + t * y for x, y in zip(a, b))

def de_casteljau(points, t):
    """Return all levels of the de Casteljau triangle; the last level is B(t)."""
    levels = [list(points)]
    while len(levels[-1]) > 1:
        prev = levels[-1]
        levels.append([lerp(prev[i], prev[i + 1], t) for i in range(len(prev) - 1)])
    return levels

levels = de_casteljau([(1, 2), (3, 8), (8, 9), (7, 3)], 0.5)
for level in levels:
    print(level)
first_half = [level[0] for level in levels]
second_half = [level[-1] for level in reversed(levels)]
print("first half:", first_half)
print("second half:", second_half)
q = de_casteljau([(0, 0), (0, 4), (8, 4), (8, 0)], 0.25)
print("t = 1/4 levels:", q)
print("first half:", [level[0] for level in q])
print("second half:", [level[-1] for level in reversed(q)])
print("point counts:", [len(level) for level in q])
```

Save it as `bezier.py` and run `python3 bezier.py`. It prints exactly:

```text
[(1, 2), (3, 8), (8, 9), (7, 3)]
[(2.0, 5.0), (5.5, 8.5), (7.5, 6.0)]
[(3.75, 6.75), (6.5, 7.25)]
[(5.125, 7.0)]
first half: [(1, 2), (2.0, 5.0), (3.75, 6.75), (5.125, 7.0)]
second half: [(5.125, 7.0), (6.5, 7.25), (7.5, 6.0), (7, 3)]
t = 1/4 levels: [[(0, 0), (0, 4), (8, 4), (8, 0)], [(0.0, 1.0), (2.0, 4.0), (8.0, 3.0)], [(0.5, 1.75), (3.5, 3.75)], [(1.25, 2.25)]]
first half: [(0, 0), (0.0, 1.0), (0.5, 1.75), (1.25, 2.25)]
second half: [(1.25, 2.25), (3.5, 3.75), (8.0, 3.0), (8, 0)]
point counts: [4, 3, 2, 1]
```

The first block is worked (b) above, the second is worked example 1 — including its $4, 3, 2, 1$ point counts. (The $t = \frac{1}{3}$ split of worked example 2 is hand work only here: thirds are not exact in binary floating point, so the code would print long decimals for the exact fractions.)
## 8. Drawing a curve with straight lines
<!-- bite: 7e20f6fc-4e7e-4193-ae80-dbb3274fcf8a -->

A screen can draw straight lines fast ([[computer-graphics/05-line-drawing-and-antialiasing-3|Bresenham]]), so the plan is: split the curve until each piece is close enough to straight, then draw each piece as a line. "Close enough" needs a way to measure how far a point is from a line segment, which comes first.

## Distance from a point to a segment
<!-- bite: c34971d1-ca83-4957-9075-5b1b499c7967 -->

**Assumptions:** 2D Euclidean space; segment from $A$ to $B$; point $P$; $A \ne B$ (if $A = B$, the distance is $|P - A|$).

1. Let $\vec{AB} = B - A$ and $\vec{AP} = P - A$.
2. **Project $P$ onto the line through $A$ and $B$:** $t = \frac{\vec{AP}\cdot\vec{AB}}{\vec{AB}\cdot\vec{AB}}$. $t = 0$ is $A$, $t = 1$ is $B$.
3. **A segment stops at its ends, so clamp $t$ to $[0, 1]$.**
4. The closest point is $C = A + t\,\vec{AB}$; the distance is $|P - C|$.

$$t = \frac{(P - A)\cdot(B - A)}{(B - A)\cdot(B - A)},\qquad C = A + \operatorname{clamp}(t, 0, 1)\,(B - A),\qquad d = \lVert P - C\rVert$$

Three cases: nearest to $A$ ($t \le 0$), nearest to $B$ ($t \ge 1$), or the perpendicular foot in between.

## Seeing the three cases
<!-- bite: a8d86b1d-f23a-41e3-90ec-4d27621dfee2 -->

![Segment A(1,1) to B(9,5) with three points: (3,7) is nearest to (5,3) in the middle; (12,2) is nearest to the end B; (0,0) is nearest to the end A.](images/point-segment-distance.svg)

All three cases for the segment $A(1, 1)$ to $B(9, 5)$: $(3, 7)$ projects inside, with $t = 0.5$, onto $(5, 3)$; $(12, 2)$ projects past $B$, so $t$ is clamped to 1; $(0, 0)$ projects before $A$, so $t$ is clamped to 0.
## Worked: distance to the segment A(1,1) to B(9,5)
<!-- bite: ee94b334-705a-4536-b8f2-b16e469e9870 -->

**Worked — segment $A(1,1)$ to $B(9,5)$**, $\vec{AB} = (8,4)$, $|\vec{AB}|^2 = 80$:

| P | t | Clamped | Closest point | Distance |
|---|---|---|---|---|
| (3,7) | 0.5 | 0.5 | (5,3) | $\sqrt{20} = 4.472$ |
| (12,2) | 1.15 | 1 | B (9,5) | $\sqrt{18} = 4.243$ |
| (0,0) | −0.15 | 0 | A (1,1) | $\sqrt2 = 1.414$ |

**Rows 2 and 3 are why the clamp matters:** without it you measure to the infinite line, which is wrong for a segment. (Also: $A = (0,0)$, $B = (4,0)$ gives 1 for $(1,1)$, 5 for $(-3,4)$, and 5 for $(7,4)$.)
## Seeing the three cases
<!-- bite: 7365e27d-2366-4328-add5-18d077382468 -->

The three points from the table. (3, 7) drops onto the middle of the segment. (12, 2) and (0, 0) would land on the line beyond the ends, so the clamp moves them to B and A.

![Segment A(1,1) to B(9,5) with three points: (3,7) is nearest to (5,3) in the middle; (12,2) is nearest to the end B; (0,0) is nearest to the end A.](images/point-segment-distance.svg)
## Flattening a quadratic Bézier to a tolerance
<!-- bite: a458c184-1cf0-4c2b-b040-177931058bb9 -->

**Split the curve until each piece is nearly straight, then draw each piece as a line.** The quadratic's furthest point from its chord $P_1P_3$ is at $t = \tfrac12$, where the tangent is parallel to the chord. That point is $M = (P_1 + 2P_2 + P_3)/4$.

```text
draw_bezier(P1, P2, P3, sigma):
    M = (P1 + 2*P2 + P3) / 4
    if distance(M, segment P1P3) <= sigma:     # the point-to-segment routine above
        draw_line(P1, P3)                      # flat enough
    else:                                      # de Casteljau split at t = 1/2
        A = (P1 + P2) / 2
        B = (P2 + P3) / 2
        draw_bezier(P1, A, M, sigma)           # first half
        draw_bezier(M, B, P3, sigma)           # second half
```
## Flatness, and a worked flattening
<!-- bite: 11cfc308-b377-40e0-8a13-a202f818bc37 -->

**The flatness (maximum distance from the chord) is**

$$\delta = \frac{|P_1 - 2P_2 + P_3|}{4}$$

and **each split in half divides it by 4**, so the recursion always stops. (Equivalently, it is half the distance of $P_2$ from the chord's line — another common flatness test.)

**Worked:** $P_1(0,0)$, $P_2(4,8)$, $P_3(8,0)$. $P_1 - 2P_2 + P_3 = (0,-16)$, so $\delta = 16/4 = 4$ (indeed $P(\tfrac12) = (4,4)$ and the chord midpoint is $(4,0)$). For $\sigma = 0.25$: $4 \to 1 \to 0.25$, **two levels of splitting, giving 4 straight segments.**

## Seeing the flattening
<!-- bite: 3ac05ee3-f63e-4135-ae36-5195ea6f2e37 -->

![Flatness of the curve with P1 (0, 0), P2 (4, 8), P3 (8, 0). The curve's middle point (4, 4) is 4 above the chord's midpoint (4, 0), and the formula |P1 - 2P2 + P3| / 4 = 16 / 4 = 4 agrees. Each split in half divides the flatness by 4: 4, then 1, then 0.25. With a tolerance of 0.25 that takes two levels of splitting, and the curve is drawn as 4 straight segments through (0, 0), (2, 3), (4, 4), (6, 3), (8, 0)](images/sweep-bezier-flatness.svg)

The worked example drawn: the curve's middle point $(4, 4)$ sits $\delta = 4$ above the chord. Two levels of splitting bring the flatness down to $0.25$, and four straight segments through $(0, 0)$, $(2, 3)$, $(4, 4)$, $(6, 3)$ and $(8, 0)$ follow the curve closely.
## Seeing a flattening
<!-- bite: 1d699486-8335-49e8-b995-0fab355d2715 -->

The picture for flattening is a curve split in half at $t = \tfrac12$, which is exactly the de Casteljau picture above: each half is a smaller Bézier, closer to straight than the whole. Flattening just keeps splitting until the flatness is under $\sigma$.

## Common pitfalls
<!-- bite: 8d166a19-8813-443e-b093-5ae50f55d150 -->

1. **Reading the second half from the wrong edge** of the de Casteljau triangle. The first half is the first point of each level; the second half is the last point of each level, from the bottom up.
2. **Not clamping $t$** in the point-to-segment distance, so you measure to the endless line.
3. **Mixing $P_0$–$P_3$ with $P_1$–$P_4$ labels** mid-question. The flattening routine uses $P_1, P_2, P_3$ for a quadratic; say which labels you're using.

## Common pitfalls: splits, counts, and flatness
<!-- bite: 14d5648c-d3b7-48f1-91f3-46ed820a4554 -->

4. **Using the $t = \frac{1}{2}$ half-formulas at a different $t$.** $Q_2 = \frac{P_0 + 2P_1 + P_2}{4}$ is only the second level at $s = \frac{1}{2}$. At $s = \frac{1}{4}$ the level-2 point is $\frac{3}{4}$–$\frac{1}{4}$ blends all the way down (worked example 1: $\left(\frac{1}{2}, \frac{7}{4}\right)$, not a midpoint formula result).
5. **Counting shared endpoints twice.** After two levels of halving there are $4$ pieces and $5$ endpoints, because neighbours share a join (worked example 3). Counting $4$ points per piece minus the scaffolding gives the wrong total to draw by hand.
6. **Reusing the whole curve's flatness after a split.** Each half's flatness is $\delta/4$, not $\delta$ — testing every piece against the original $\delta$ never stops splitting where it should, and testing against $\sigma$ with the old $\delta$ over-splits.

## Limits: splitting to draw
<!-- bite: a4369bfe-00d7-4f23-943f-de95f3643dd6 -->

- **The triangle is scaffolding.** A cubic split costs $4 + 3 + 2 + 1 = 10$ blended points to read off two halves, and recursive drawing pays that at every node. It is stable and simple, not free.
- **The flattening routine above is for a quadratic.** It tests $M = \frac{P_1 + 2P_2 + P_3}{4}$ against the chord $P_1P_3$. A cubic piece needs a flatness test of its own before the same split-and-draw loop applies to it.
- **Tight tolerances still mean many segments.** Flatness quarters per level, so $\sigma$ a thousand times smaller than $\delta$ still costs about five levels — $32$ segments for that piece. The drawing is short straight lines, never the curve itself.

## Check your understanding
<!-- bite: d91ab5bf-27a1-43ed-a1df-1cbf954c0c7c -->

Try each one before you open the answer.

1. <!-- q: exact id="3a5929ee" answer="4" accept="four" -->
   How many line segments does flattening need for a quadratic with δ = 8 at tolerance σ = 0.5?

   <details><summary>Answer</summary>

   8 → 2 → 0.5: two levels of splitting, 4 segments. Each split divides the flatness by 4.

   </details>

2. <!-- q: mcq id="96d71fc8" -->
   You split a cubic Bézier at t = ½ with de Casteljau. Where are the first half's control points?

   - [x] The first point of each level of the triangle
   - [ ] The last point of each level
   - [ ] The middle point of each level

   <details><summary>Answer</summary>

   The first point of each level, read top to bottom (the left edge). The second half uses the last point of each level, read from the bottom up.

   </details>

3. <!-- q: mcq id="47572f9a" -->
   In the distance from a point to a segment, t comes out as 1.4. What do you do?

   - [ ] Use t = 1.4: the closest point is past B
   - [x] Clamp it to 1: the closest point is B itself
   - [ ] Clamp it to 0

   <details><summary>Answer</summary>

   Clamp it to 1. A segment stops at B, so the closest point on it is B. Without the clamp you'd measure to the endless line instead.

   </details>

4. <!-- q: open id="ea343067" -->
   Why does the recursive flattening always stop?

   <details><summary>Answer</summary>

   Because each split in half divides the flatness δ by 4. However big δ starts, after enough splits it falls below any tolerance σ > 0, and then each piece is drawn as one line.

   </details>

## Check your understanding: worked problems
<!-- bite: e3636d37-9bdd-4ff0-ae7f-2b5fb37958c4 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="cccf71ee" answer="3" -->
   A quadratic Bézier has P₁(0, 0), P₂(2, 6), P₃(4, 0). What is its flatness δ = |P₁ − 2P₂ + P₃| / 4?

   <details><summary>Answer</summary>

   3. P₁ − 2P₂ + P₃ = (0, −12), and 12/4 = 3.

   </details>

2. <!-- q: exact id="b1c4e7a2" answer="7" -->
   What is the distance from P = (4, 7) to the segment from A = (0, 0) to B = (8, 0)?

   <details><summary>Answer</summary>

   7. t = ((4, 7) · (8, 0)) / 64 = 0.5, so the closest point is (4, 0), and the distance is 7.

   </details>

3. <!-- q: sketch id="d06e63b4" -->
   Sketch the cubic Bézier with P0(0, 0), P1(2, 0), P2(0, 2), P3(4, 4). Draw the control polygon first, mark B(½), and show the direction the curve leaves P0 and arrives at P3.

   <details><summary>Answer</summary>

   ![The curve starts at the origin heading right towards P1, bends up through B one half at (1.25, 1.25), and arrives at P3 (4,4) coming from the direction of P2.](images/bezier-b9.svg)

   What to check:
   - B(½) = (P0 + 3P1 + 3P2 + P3)/8 = (10, 10)/8 = (1.25, 1.25).
   - The curve leaves P0 along P0→P1 (to the right) and arrives at P3 along P2→P3.
   - It passes through P0 and P3 only, and stays inside the control polygon's hull.

   </details>

4. <!-- q: points id="ceb559fe" xmin="-0.5" xmax="4.5" ymin="-0.5" ymax="4.5" step="0.5" snap="0.25" answer="1,0.5 1.5,2 1.25,1.25" labels="R0,R1,B(½)" tolerance="0.15" ghost="0,0 2,0 0,2 4,4" -->
   The control points P0(0, 0), P1(2, 0), P2(0, 2), P3(4, 4) are shown faintly. Run de Casteljau at t = ½. Place the two second-level points R0 and R1, then B(½).

   <details><summary>Answer</summary>

   The first level is the midpoints (1, 0), (1, 1) and (2, 3). The second level is R0 = (1, 0.5) and R1 = (1.5, 2). Their midpoint is B(½) = (1.25, 1.25), which matches (P0 + 3P1 + 3P2 + P3)/8.

   </details>

5. <!-- q: gap id="8f8ce730" answers="2;8/3|2.667" -->
   Fill in the gaps. Split the quadratic P0(0, 0), P1(3, 6), P2(6, 0) at t = 1/3 by de Casteljau. B(1/3) = (___, ___). Give the second coordinate as a fraction or to three decimals.

   <details><summary>Answer</summary>

   (2, 8/3). Level 1 is (1, 2) and (4, 4). B(1/3) = 2/3(1, 2) + 1/3(4, 4) = (2, 8/3). Keep the third exact — rounding it to 2.67 moves the shared endpoint of both pieces.

   </details>

6. <!-- q: exact id="e1212f6d" answer="10" -->
   In one de Casteljau triangle for a cubic (4 control points), how many points are there in total across all levels?

   <details><summary>Answer</summary>

   10. The levels hold 4, 3, 2 and 1 points: 4 + 3 + 2 + 1 = 10. The triangle is scaffolding for reading off the two halves.

   </details>

## Practice — independent tasks
<!-- bite: 208958e3-ec15-47ee-a2e3-6169d88ea0d2 -->

From SSG 511 — full wording in the [[computer-graphics/37-ssg-511-question-bank|question bank]]:

1. **Exam Q1(c), last part** — the first half's control points for the particle from $(0,0,0)$ to $(4,0,2)$ (the first parts are in [[computer-graphics/21-curves-3|Curves 3]]).
2. **B-9** — $P_0(0,0)$, $P_1(2,0)$, $P_2(0,2)$, $P_3(4,4)$: sketch, de Casteljau $B(\tfrac12)$, sketch the curve with end slopes.
3. **B-10** — the 2D particle with velocities $(6,0)$ and $(-12,0)$, including the second half's control points.
4. **Supplementary 4–5** — point-to-segment distance, and flattening.

**Done when** each $B(\tfrac12)$ agrees between the formula and de Casteljau, and the `bezier.py` script reproduces your halves.

## Before moving on
<!-- bite: 870db173-9d38-44cb-95a9-53fecaf028cd -->

You can run de Casteljau, read off both halves, measure a point's distance to a segment with the clamp, and flatten a quadratic to a tolerance. **Next:** [[computer-graphics/23-curves-5|Curves 5: B-splines and Other Curve Families]]. Every Bézier so far had one big problem: move any control point and the whole curve moves. Part 5 fixes that for long curves, and meets the curves that pass through every point.

## Related
<!-- bite: 3fb80f5f-bf51-4233-9def-28e2d9e1f10f -->
- [[computer-graphics/21-curves-3|Curves 3]] — the cubic and its end conditions
- [[computer-graphics/23-curves-5|Curves 5]] — B-splines and other curve families
- [[computer-graphics/16-clipping-2|Clipping 2]] — curve clipping with the convex hull and de Casteljau splits
- [[computer-graphics/26-geometry-and-meshes|Geometry and Meshes]] — NURBS, subdivision surfaces, the CAD divide
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: 83ba19b6-0a4c-48c7-96d1-bcc957466766 -->

**Level:** Intermediate → Advanced. **Covers:** de Casteljau's algorithm and splitting a Bézier; the de Casteljau worked example and its runnable check; the distance from a point to a segment; and drawing a quadratic Bézier with straight lines to a tolerance.

Part 4 of 5 on curves, in Part 1 of the course. [[computer-graphics/26-geometry-and-meshes|Note 26]] gives the big picture (NURBS, subdivision surfaces, CAD versus real-time). **This part and part 3 are the hand-calculation version that SSG 511 Q1(c) is worth 15 marks on.** This was the single curves note until November 2026; it keeps that note's id, and the other parts were split out of it.

Brought to standard on 2026-12-12: three formula-first worked examples added, each pictured (splitting a cubic at $t = \frac{1}{4}$ in exact fractions; splitting a quadratic at $t = \frac{1}{3}$; recursive halving with piece and endpoint counts $1 \to 2 \to 4$ pieces, $5$ joins), with pictures asserted in `scripts/diagrams/cg_more_examples.py` (`curves_lesson_22()`); the runnable `bezier.py` check extended to the $t = \frac{1}{4}$ split and verified against the lesson's own code block, output printed exactly; quiz from 8 to 10 questions; pitfalls from 3 to 6; and a limits bite.
