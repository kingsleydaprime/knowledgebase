---
id: 99998b5c-b2a1-4a9e-a32e-a5585607b295
---

# Chaikin's Algorithm: Corner Cutting

Chaikin's algorithm turns a sharp, jagged polygon into a smooth curve by repeatedly cutting off every corner at the quarter and three-quarter marks.

## Before you start
<!-- bite: 380dda1b-93a6-4dca-b464-aac7475846fc -->

You can use the line formula $P(t) = A + t(B - A) = (1 - t)A + tB$ to find a point a fraction $t$ of the way from $A$ to $B$ ([[mathematics/04-linear-algebra/02-vectors/02-vectors-2|maths Vectors 2]]).

**After this lesson you will be able to:**
1. Explain how repeated corner cutting turns a polygon into a smooth curve using only the line formula.
2. Run one or more rounds of Chaikin's algorithm by hand on a polygon.
3. Explain why Chaikin's algorithm sits before Bézier curves, and what happens differently for open curves versus closed polygons.

## Think of it like this
<!-- bite: 10d91517-de2b-42c6-a07c-8babedc7d2fd -->

Imagine you have a square wooden block with sharp corners. Take sandpaper and shave off each corner evenly. Now the block is an octagon—still has corners, just softer. Sand those eight corners down again, and you get sixteen gentler corners. Keep going and the sharp wooden block looks completely round.

**Chaikin's algorithm is digital sandpaper.** You start with straight lines between points, chop off every corner at a fixed ratio, throw away the old sharp points, and repeat. You never need curve equations or calculus—just the straight-line formula repeated over and over.

## Terms used in corner cutting
<!-- bite: aeafdedd-a26c-4226-a037-c7f054e2b00b -->

1. **Control polygon**: The starting chain of straight edges joining your points $P_0, P_1, \dots, P_n$.
2. **Corner cutting (subdivision)**: Replacing sharp corners by inserting two new points along every edge and discarding the old vertices.
3. **Round (iteration)**: One full pass of cutting every edge in the current polygon.
4. **Closed polygon vs. open curve**: A closed polygon wraps back from the last point $P_n$ to $P_0$ (like a square); an open curve stops at $P_n$ (like a path from start to finish).

## How Chaikin's algorithm works
<!-- bite: ee278e9e-658b-4050-902c-08a8cfdd7d3b -->

> Class notes only have the heading "curve drawing algorithm: George Chaikin's algorithm"; this is the standard method — **check it against the lecturer's version.**

**Start with a polygon $P_0, P_1, \dots, P_n$. For each edge $P_i P_{i+1}$, make two new points a quarter ($t = \frac{1}{4}$) and three-quarters ($t = \frac{3}{4}$) of the way along:**

$$Q_i = \tfrac{3}{4}P_i + \tfrac{1}{4}P_{i+1},\qquad R_i = \tfrac{1}{4}P_i + \tfrac{3}{4}P_{i+1}$$

Notice both are just the line formula $(1 - t)P_i + tP_{i+1}$ from [[mathematics/04-linear-algebra/02-vectors/02-vectors-2|maths Vectors 2]], evaluated at $t = \frac{1}{4}$ and $t = \frac{3}{4}$.

Replace the old vertices with the new sequence $Q_0, R_0, Q_1, R_1, \dots$ and repeat. **Each round cuts the corners off, doubles the number of edges on a closed polygon, and converges to a smooth curve.**

## Seeing one corner cut
<!-- bite: aee906de-1acf-4b71-ac3a-8f4a0540e5d2 -->

![One round of Chaikin's algorithm on the corner P0 (0, 0), P1 (4, 4), P2 (8, 0). On each edge, Q sits a quarter of the way along and R three quarters: Q0 (1, 1), R0 (3, 3), Q1 (5, 3), R1 (7, 1). Joining Q0, R0, Q1, R1 cuts the sharp corner at P1 off with the short edge from (3, 3) to (5, 3)](images/sweep-chaikin-corner.svg)

One corner, one round: $Q_0 = \tfrac34(0, 0) + \tfrac14(4, 4) = (1, 1)$ and $R_0 = (3, 3)$ on the first edge, $Q_1 = (5, 3)$ and $R_1 = (7, 1)$ on the second. The new path skips $P_1$ and takes the short edge from $(3, 3)$ to $(5, 3)$ instead.

## Worked example: one round on a square
<!-- bite: 66a355e6-bb7f-4a68-ba38-2f2a0edb4ec8 -->

Start with the closed square:
$$P_0 = (0, 0),\quad P_1 = (4, 0),\quad P_2 = (4, 4),\quad P_3 = (0, 4)$$

Because it is closed, there are 4 edges: $P_0 P_1$, $P_1 P_2$, $P_2 P_3$, and the wrap-around edge $P_3 P_0$.

- **Edge $P_0 P_1$** from $(0, 0)$ to $(4, 0)$:
  - $Q_0 = \frac{3}{4}(0, 0) + \frac{1}{4}(4, 0) = (1, 0)$
  - $R_0 = \frac{1}{4}(0, 0) + \frac{3}{4}(4, 0) = (3, 0)$
- **Edge $P_1 P_2$** from $(4, 0)$ to $(4, 4)$:
  - $Q_1 = \frac{3}{4}(4, 0) + \frac{1}{4}(4, 4) = (4, 1)$
  - $R_1 = \frac{1}{4}(4, 0) + \frac{3}{4}(4, 4) = (4, 3)$
- **Edge $P_2 P_3$** from $(4, 4)$ to $(0, 4)$:
  - $Q_2 = \frac{3}{4}(4, 4) + \frac{1}{4}(0, 4) = (3, 4)$
  - $R_2 = \frac{1}{4}(4, 4) + \frac{3}{4}(0, 4) = (1, 4)$
- **Edge $P_3 P_0$** from $(0, 4)$ to $(0, 0)$:
  - $Q_3 = \frac{3}{4}(0, 4) + \frac{1}{4}(0, 0) = (0, 3)$
  - $R_3 = \frac{1}{4}(0, 4) + \frac{3}{4}(0, 0) = (0, 1)$

After round 1, the 4-point square becomes an 8-point octagon: $(1,0), (3,0), (4,1), (4,3), (3,4), (1,4), (0,3), (0,1)$. Round 2 produces 16 points; round 3 produces 32.

## Seeing Chaikin rounds
<!-- bite: b226e5a4-4b81-4f56-aa38-3fd63e56d9b0 -->

Starting from the square, each round cuts every corner off. After three rounds the 32 points already look like a smooth rounded shape.

![Chaikin corner cutting on a square: round 0 has 4 points, round 1 an octagon of 8, round 2 has 16 and round 3 has 32, getting rounder each time.](images/chaikin-rounds.svg)

## Open curves vs. closed polygons
<!-- bite: b5d71ea9-d2aa-4100-8661-908065176ab5 -->

In a **closed polygon**, every vertex is a corner, so every edge $P_i P_{i+1}$ (including $P_n P_0$) gets replaced by $(Q_i, R_i)$. The point count doubles every round: $N \to 2N \to 4N \to \dots$

In an **open curve** (a polyline with $n + 1$ points and $n$ edges, where $P_0$ and $P_n$ are endpoints rather than corners):
- If you apply $Q_i, R_i$ to every edge and drop $P_0$ and $P_n$, the curve **shrinks inward** from both ends ($Q_0$ is $\frac{1}{4}$ along the first edge, $R_{n-1}$ is $\frac{3}{4}$ along the last).
- Usually for open curves, you **keep the original endpoints** $P_0$ and $P_n$ and only cut the interior corners, or pin $P_0$ at the start and $P_n$ at the end of the new list.

## Why it comes before Bézier curves
<!-- bite: 3cf17ad4-ecc8-47cf-b1a6-df76a8244bac -->

In 1974, George Chaikin introduced corner cutting as a fast way to generate curves using only simple arithmetic (no polynomials, no calculus). It sits naturally before Bézier curves for three reasons:

1. **Same building block, simpler idea:** Both Chaikin and Bézier curves are built from repeated linear interpolation (`lerp`). Chaikin applies `lerp` at fixed ratios ($\frac{1}{4}$ and $\frac{3}{4}$) across the whole polygon at once; Bézier curves ([[computer-graphics/19-curves-1|Curves 1]]) apply `lerp` at a variable $t \in [0, 1]$ to trace one point at a time.
2. **Introduces the control polygon:** It shows how a rough cage of straight lines can guide a smooth curve that stays inside the polygon's boundary without passing through the original corners.
3. **Foundation of subdivision and B-splines:** Mathematicians later proved that Chaikin's curve converges to a **quadratic uniform B-spline** ([[computer-graphics/23-curves-5|Curves 5]]), and the same corner-cutting idea scales up to 3D **subdivision surfaces** ([[computer-graphics/26-geometry-and-meshes|Geometry and Meshes]]).

## Common pitfalls
<!-- bite: 20a3212d-0e75-4b35-9a6a-672407ede70b -->

1. **Mixing up the two Chaikin points.** $Q_i$ is a quarter of the way from $P_i$ ($\frac{3}{4}P_i + \frac{1}{4}P_{i+1}$); $R_i$ is three-quarters ($\frac{1}{4}P_i + \frac{3}{4}P_{i+1}$). Notice the larger weight belongs to the closer endpoint.
2. **Forgetting the wrap-around edge on a closed polygon.** A 4-point closed square has 4 edges, not 3—don't forget $P_3 \to P_0$.
3. **Confusing Chaikin with Bézier.** Chaikin's corner cutting converges to a quadratic B-spline, not a Bézier curve—moving one point only affects the nearby corners (local control).

## Check your understanding
<!-- bite: d2b8cd3f-d9a1-4843-8902-89cb50e20554 -->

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

## Practice — independent task
<!-- bite: 1159af80-6e84-4dfe-aaa4-7e41189a4383 -->

1. **Supplementary, Chaikin** — run two rounds by hand on the triangle $(0, 0)$, $(8, 0)$, $(4, 8)$, then write a Python function `chaikin(points, rounds)` for closed polygons. **Done when** your program prints the same 6 points after one round as your hand working, and 12 after two.
2. **The lecturer's version** — check the $\frac{1}{4}$ / $\frac{3}{4}$ rule against your SSG 511 slides ([[computer-graphics/37-ssg-511-question-bank|question bank]]).

## Before moving on
<!-- bite: 893aa978-1db9-40cf-a4ba-a8c23c1bfbdd -->

You can cut corners by hand with Chaikin's algorithm, explain how `lerp` drives it, and distinguish open vs. closed polygons. **Next:** [[computer-graphics/19-curves-1|Curves 1: Bézier Curves from Straight Lines]]. Instead of cutting every edge at fixed $\frac{1}{4}$ and $\frac{3}{4}$ ratios, Bézier curves slide $t$ continuously from $0$ to $1$ to trace a smooth curve directly.

## Related
<!-- bite: bbad17ad-0e66-47b1-8703-09cfdf7c104d -->

- [[mathematics/04-linear-algebra/02-vectors/02-vectors-2|maths Vectors 2]] — the line formula (`lerp`) that Chaikin uses on every edge
- [[computer-graphics/19-curves-1|Curves 1]] — Bézier curves from straight lines
- [[computer-graphics/23-curves-5|Curves 5]] — B-splines (the curve family Chaikin converges to)
- [[computer-graphics/26-geometry-and-meshes|Geometry and Meshes]] — 3D subdivision surfaces built on the same corner-cutting idea
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: 96f36d04-7c94-4987-a474-c81d5e72d4c2 -->

**Level:** Beginner. **Covers:** Chaikin's corner-cutting algorithm ($Q_i$ at $\frac{1}{4}$, $R_i$ at $\frac{3}{4}$), worked square example, open vs. closed polygons, and why it precedes Bézier curves.

Extracted from the curves series and placed before Bézier curves in November 2026 to match the SSG 511 lecture sequence.
