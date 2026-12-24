---
id: 2b3ab492-f12a-43ca-befe-815c91f7e5c4
---

# Vectors 2: The Line Between Two Points

**The line between two points is every place you can reach by starting at one point and walking part of the way to the other.**

## Before you start
<!-- bite: f789e966-7a8d-48e9-bb90-bf2fa1727feb -->

You can find the vector from A to B as $B - A$, and you know start + journey = destination ([[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1]]). You can scale a vector by a number.

**After this lesson you will be able to:**
1. Explain each piece of $P(t) = A + t(B - A)$, and what $t$ is.
2. Find any point a fraction of the way from A to B, in three steps.
3. Say what happens for $t$ between 0 and 1, above 1 and below 0.
4. Rewrite the formula as a blend, $(1 - t)A + tB$, and name affine and barycentric combinations.
5. Write a line from a start point and a direction, $O + tD$, and solve for where it crosses another line.

## What the line between two points is
<!-- bite: 144b251a-5c0d-447a-85b8-cbcb1706c8da -->

In part 1 we found the journey from $A = (1, 2)$ to $B = (4, 6)$: $B - A = (3, 4)$. But following the whole journey only ever lands you on B. Very often you need every point *between* A and B: to draw the line, to slide something smoothly from A to B, to blend one value into another.

This lesson adds one number, $t$, that does it. The formula it gives, $P(t) = A + t(B - A)$, is one of the most used formulas in all of applied maths.

## Think of it like this
<!-- bite: db93e468-a7af-4096-b1e1-2e9f6f02e05d -->

You're walking from your house to the shop. Someone asks "where are you now?" You could say "I've done a quarter of the trip" or "I'm halfway". That fraction is $t$. If you know where you started, which way the shop is, and what fraction you've walked, anyone can tell exactly where you're standing. **That's the whole formula: start, plus a fraction of the trip.**

**Where the analogy stops working.** A real walk stops at the shop. The formula doesn't: put in "twice the trip" and it happily carries on past the shop, or "minus half" and it goes backwards behind your house.

## Terms used in this lesson
<!-- bite: 0229d792-c3ff-4b64-a602-4ef1c45f8034 -->

1. **Parameter**: This is a number you choose and turn like a dial, which picks out one result from many. Here it is $t$.
2. **Parametric line**: This is a line written as a formula in a parameter, $P(t)$, so that each value of $t$ gives one point on the line.
3. **Segment**: This is the part of a line between two end points, A and B, and no further.
4. **Lerp**: The word is short for **linear interpolation**. This is blending two values by a fraction $t$: $(1 - t)A + tB$.

## The formula, as a sentence
<!-- bite: f2f4c8b0-9f8a-4da1-b2f0-62c3ea1227c2 -->

The formula is

$$P(t) = A + t(B - A)$$

Read it as a sentence: "Start at A, then walk a fraction $t$ of the way toward B." Piece by piece:

1. $A$ is where you begin.
2. $(B - A)$ is the full journey from A to B (head minus tail).
3. $t(B - A)$ is a fraction of that journey. If $t = 0.5$, you take half of it.
4. $A + t(B - A)$ is start + partial journey = where you end up. That's the point $P$.

The next picture draws each piece.

## Seeing the sentence piece by piece
<!-- bite: 13b86882-ba0e-48c9-98cc-13e721e9c2b8 -->

![P(t) = A + t(B − A) in four panels, with A = (1, 2), B = (4, 6) and t = 0.5. 1: A. 2: the journey B − A = (3, 4), an arrow from A to B. 3: half of the journey, (1.5, 2). 4: A plus that half journey lands on P = (2.5, 4)](../../images/sweep-vec-lerp-pieces.svg)

The four pieces, one panel each, using the $A = (1, 2)$ and $B = (4, 6)$ of the next bite and $t = 0.5$. Start at $A$. The whole journey is $B - A = (3, 4)$. Half of it is $(1.5, 2)$. Walk that from $A$ and you reach $P = (2.5, 4)$, the midpoint.

## Putting in our numbers
<!-- bite: 93f7142f-ffae-4935-8cc5-fe287ca397c2 -->

With $A = (1, 2)$ and $B = (4, 6)$, the journey is $B - A = (3, 4)$, so

$$P(t) = (1, 2) + t\,(3, 4) = (1 + 3t,\ 2 + 4t)$$

Notice each coordinate is its own mini-formula: $x = 1 + 3t$ and $y = 2 + 4t$. The formula just does the "start + fraction of the move" idea on every axis at once.

- $t = 0$ gives $(1, 2)$, which is A.
- $t = 0.25$ gives $(1.75, 3)$, a quarter of the way.
- $t = 0.5$ gives $(2.5, 4)$, the midpoint.
- $t = 1$ gives $(4, 6)$, which is B.

## Seeing t on the line
<!-- bite: cd909a3f-8880-4d14-81ee-5c7e428cf326 -->

Every value of $t$ picks one point. The red part is $t$ from 0 to 1. The grey dashes show $t$ outside that range, which we'll come back to.

![The line through A (1, 2) and B (4, 6), with points marked at t = 0 (A), t = 0.25 (1.75, 3), t = 0.5 (2.5, 4), t = 1 (B), t = 1.5 (5.5, 8) past B, and t = minus 0.5 (minus 0.5, 0) behind A.](../../images/vec-line-t.svg)

Since the journey direction $(B - A)$ never changes, only how much of it you take, all the points stay on one straight line.

## What t is
<!-- bite: d0bb85bb-6a4a-4c9b-8880-55b880f90568 -->

$t$ is just a number that says how far along the journey you are. It's a "progress" value, a dial you turn to pick a spot on the line from A to B. Think of it as a fraction of the trip:

- $t = 0$: 0% of the way, so you're still at A.
- $t = 0.25$: a quarter of the way.
- $t = 0.5$: halfway, the midpoint.
- $t = 1$: 100%, so you've arrived at B.

**Where does $t$ come from? You choose it.** It isn't found from the points; it's a free variable. Change $t$ and the point $P$ slides along the line. In animation $t$ is often time (0 at the start, 1 at the end), which is why it's the letter used.

## Why not just B − A?
<!-- bite: ca038dc9-0c66-47b4-b894-7de27eac0859 -->

A fair question: why all this, and not just $B - A$? Because $B - A$ is not a point; it's the journey. It tells you how to get from A to B, but not where you end up until you say where you start.

$B - A = (3, 4)$ means "move 3 right, 4 up". It is not the location of anything on the line.

An everyday version: someone says "the shop is 3 blocks east and 4 blocks north". That's $B - A$. It's useless unless you know where you're starting from. Add your own position and you get the shop's actual address.

## Seeing the journey and the point
<!-- bite: 225ca382-4112-4c4f-9a64-f5fae0c953a4 -->

The point $(3, 4)$ isn't on the line from A to B at all:

![The vector B minus A = (3, 4) drawn from A reaches B, while the point (3, 4) itself sits off the line from A to B.](../../images/vec-journey-not-point.svg)

$B - A$ answers "how far, and which way?". $P(t)$ answers "where am I standing?". To turn a journey into a location you apply it to a starting point, start + journey. That's the "$A\,+$" in the formula.

## Why the t? Why not A + (B − A)?
<!-- bite: d1e43548-9b7e-455b-9d75-f4d9f62e7c1a -->

Then why not just $A + (B - A)$? Try it: $(1, 2) + (3, 4) = (4, 6)$, which is just B. The A cancels out: $A + B - A = B$. You've done the whole trip, so you land at the destination and nothing else.

$t$ lets you do *part* of the trip. Your idea, $A + (B - A)$, is actually the special case $t = 1$; it's already inside the formula. Adding $t$ turns it from "one fixed point" into "any point along the way".

If you only wanted B, you'd just write B. The reason for the formula is to describe the whole line between A and B, so you can ask for the midpoint or the quarter point, or move something smoothly from A to B. You can't do that without a dial for how far you go, and $t$ is that dial.

## In your own words
<!-- bite: d83d4764-c06b-41a1-9f42-f4c6a78c682b -->

When this was first explained to the author, he summed it up like this:

> So B minus A is like the distance away to B from A, and then t is a fraction of distance traveled. Then A is the point you're starting from. Okay, so point P of t is actually A plus the fraction of the distance traveled.

That's it exactly, with one refinement: $B - A$ is distance **and direction** together. The distance alone would be one number (5); $(3, 4)$ also says which way. Tightened up:

1. $A$: the starting point.
2. $B - A$: the full trip, how far and which way.
3. $t$: the fraction of the trip you've completed.
4. $P(t) = A + t(B - A)$: the point where you are after completing that fraction.

And his second summary: **the purpose of $t$ is to describe the points between A and B.** Without $t$ you'd only have the two end points.

## Worked: one-third of the way
<!-- bite: 392da4eb-f066-4c94-81c5-9cc58ccc727c -->

Let's find the point one-third of the way from $A = (2, 1)$ to $B = (8, 7)$. Three steps.

1. **Find the full trip (head minus tail).** $B - A = (8 - 2,\ 7 - 1) = (6, 6)$.
2. **Take the fraction of it.** $\tfrac13 \times (6, 6) = (2, 2)$.
3. **Add it to the start.** $P = (2, 1) + (2, 2) = (4, 3)$.

Sanity check: the whole trip moves 6 right and 6 up, so one-third is 2 right and 2 up. It's closer to A than B, as expected.

![One-third of the way from A (2, 1) to B (8, 7): the full trip is (6, 6), one-third of it is the green arrow (2, 2), and adding it to A lands on P = (4, 3).](../../images/vec-one-third.svg)

## What t does outside 0 to 1
<!-- bite: 68de5ffd-fd08-4af1-82e0-f7b90cbbf22e -->

The formula doesn't stop at B. Look back at the grey dashes in the picture of $t$ on the line:

- $0 \le t \le 1$: points between A and B, the **segment**.
- $t > 1$: beyond B. $t = 2$ is twice the trip; $t = 1.5$ is $(5.5, 8)$.
- $t < 0$: behind A, going backwards. $t = -0.5$ is $(-0.5, 0)$.
- All real $t$: the entire, endless line through A and B.

So when you want just the segment from A to B, you keep $t$ between 0 and 1.

## Using only part of the range
<!-- bite: a47d7bd1-6291-4569-8a00-2211aaac66f7 -->

Running $t$ over only part of 0 to 1 gives only part of the segment. You're still on the same path; you just stop early, or start late.

![The same line from A to B drawn three times: t from 0 to 1 is the whole segment; t from 0 to 0.5 stops at the midpoint (2.5, 4), like a stroke half drawn; t from 0.2 to 0.8 trims both ends, from (1.6, 2.8) to (3.4, 5.2).](../../images/vec-t-ranges.svg)

This is how you split a line into pieces (0 to 0.5 and 0.5 to 1) or trim its ends (0.2 to 0.8). Computer graphics uses it to make a line draw itself on screen, and to cut curves into smaller pieces.

## The same formula as a blend
<!-- bite: 6da22bd6-4994-4c0b-a3de-2ca67f88a16f -->

Multiply out the brackets and the formula takes another shape:

$$P(t) = A + tB - tA = (1 - t)A + tB$$

This reads as a **blend** of the two points. At $t = 0.3$ you get 70% A and 30% B. Check it on our line: $0.7 \times (1, 2) + 0.3 \times (4, 6) = (0.7 + 1.2,\ 1.4 + 1.8) = (1.9, 3.2)$, and the first form gives $(1 + 0.9,\ 2 + 1.2)$, the same point. (The picture of $t$ on the line shows it: $t = 0.3$ sits just past the quarter mark.)

Both forms are identical. The first says "start plus journey", the second says "mix of the two points". This blend is called **linear interpolation**, or **lerp** for short. It works on anything you can add and scale: positions, temperatures, prices, and colours, which [[computer-graphics/12-vectors-in-graphics-2|Vectors in Graphics 2]] blends.

## Affine combinations
<!-- bite: d34df689-e280-4dce-915d-8a6a01ab1d81 -->

There's a name for blends like this. In the blend $(1 - t)A + tB$, the two weights, $(1 - t)$ and $t$, always add up to 1:

$$P = (1-t)P_1 + tP_2,\qquad (1 - t) + t = 1$$

**A sum $\alpha_1P_1 + \alpha_2P_2 + \dots$ with $\alpha_1 + \alpha_2 + \dots = 1$ is an affine combination.** It always gives a point, whatever coordinate system you use. (The *weights* are $\alpha$; $t$ is the parameter. Write "$\alpha_1 + \alpha_2 = 1$", not "$t_1 + t_2 = 1$".)

The picture is the line from earlier: every point on the red segment is an affine combination of A and B with weights between 0 and 1.

## Seeing why the weights must add to 1
<!-- bite: 88424eb0-4eea-4889-b0ef-24023ce7da0c -->

![The line through A = (1, 2) and B = (4, 6). Weights 0.7 and 0.3 give (1.9, 3.2), 0.5 and 0.5 give (2.5, 4), −0.5 and 1.5 give (5.5, 8): all on the line, all adding to 1. Weights 0.7 and 0.7 add to 1.4 and give (3.5, 5.6), off the line](../../images/sweep-vec-affine.svg)

Three pairs of weights that add to $1$ all land on the line through $A$ and $B$, even $-0.5$ and $1.5$, which lands past $B$. The pair $0.7$ and $0.7$ adds to $1.4$, and $0.7A + 0.7B = (3.5, 5.6)$ falls off the line. Adding to $1$ is what keeps the answer a point on the line.

## Affine combinations of three points
<!-- bite: 02d13567-2854-4078-aa58-00a6a12e0a48 -->

The same idea works with three points. Inside a triangle $P_1P_2P_3$, start at $P_1$ and move along the two edges $P_2 - P_1$ and $P_3 - P_1$:

$$P = P_1 + \alpha_2(P_2 - P_1) + \alpha_3(P_3 - P_1) = (1 - \alpha_2 - \alpha_3)P_1 + \alpha_2P_2 + \alpha_3P_3$$

Call $P_1$'s weight $\alpha_1 = 1 - \alpha_2 - \alpha_3$. Then $\alpha_1 + \alpha_2 + \alpha_3 = 1$ always. **This is a barycentric combination**, and the three weights are the point's **barycentric coordinates**.

## Seeing the three weights
<!-- bite: 928bb8cc-ae4a-437c-bccf-950445668b13 -->

Each weight is the area of the small triangle opposite that corner, divided by the whole triangle's area. They always add up to 1.

![Barycentric coordinates: a point P inside triangle with corners A, B and C splits it into three smaller triangles, and each weight is the area of the triangle opposite a corner divided by the whole area.](../../images/barycentric-weights.svg)

When all three weights are between 0 and 1, the point is inside the triangle. If one goes negative, the point is outside, beyond the edge opposite that corner.

## A start and a direction
<!-- bite: 882a8b18-9260-485c-b014-3bde0762d770 -->

You don't always have two points. Sometimes you have one start point $O$ and a direction $D$. The line is the same formula with $D$ in place of $B - A$:

$$P(t) = O + tD$$

To find where this line crosses something, you **solve for $t$**. A line from $O = (0, 1)$ going $D = (1, 0.5)$ crosses the line $x = 4$ when its $x$ part, $0 + t \times 1$, equals 4. So $t = 4$, at the point $(0, 1) + 4 \times (1, 0.5) = (4, 3)$.

## Seeing where it crosses
<!-- bite: 30857b15-3d63-4934-af6b-a20014e93d4e -->

The orange arrow is $D$, one step along the line. Four of those steps reach $x = 4$:

![A line from O (0, 1) in direction D = (1, 0.5) travels until it meets the line x = 4 at t = 4, at the point (4, 3).](../../images/vec-ray-wall.svg)

If only $t > 0$ is allowed, the line starts at $O$ and goes one way only. That half-line is called a **ray**, and [[computer-graphics/33-ray-tracing-and-path-tracing|ray tracing]] is built on finding the smallest positive $t$ where a ray meets something.

## Common pitfalls
<!-- bite: ec0e4de4-c8d7-4cff-a959-db13deb43a00 -->

1. **Writing $A + (B - A)$ and wondering why you only get B.** That's $t = 1$. The $t$ is what gets you the points between.
2. **Using $B - A$ as the point.** It's the journey. Add it to A.
3. **Forgetting to keep $0 \le t \le 1$** when you want the segment, not the whole line.
4. **Mixing up the blend weights.** In $(1 - t)A + tB$, A gets $(1 - t)$, so at small $t$ you're near A.

## Check your understanding
<!-- bite: 96740515-1dfd-4b8e-b85c-63b1aefa91b8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0b9e6639" -->
   In P(t) = A + t(B − A), what does t = 1 give?

   - [ ] A
   - [ ] The midpoint
   - [x] B
   - [ ] A point past B

   <details><summary>Answer</summary>

   B. A + 1·(B − A) = B. You've done the whole trip.

   </details>

2. <!-- q: gap id="2cec5c7e" answers="5;3" -->
   Fill in the gaps. The midpoint of A = (0, 4) and B = (10, 2) is (___, ___).

   <details><summary>Answer</summary>

   (5, 3). B − A = (10, −2). Half of it is (5, −1). A + (5, −1) = (5, 3).

   </details>

3. <!-- q: mcq id="6bb7e411" -->
   A point on the line through A and B has t = −0.5. Where is it?

   - [ ] Between A and B
   - [x] Behind A, on the side away from B
   - [ ] Past B

   <details><summary>Answer</summary>

   Behind A. Negative t walks the journey backwards from A.

   </details>

4. <!-- q: open id="b77fbeb4" -->
   Why do we need t at all? Why not just use A + (B − A)?

   <details><summary>Answer</summary>

   A + (B − A) simplifies to B, so it only ever gives one point. t lets you take part of the trip, so each value of t picks out a different point between A and B. That's what lets you describe the whole line, find the midpoint, or move something smoothly from A to B.

   </details>

5. <!-- q: gap id="e70cfeb7" answers="0.8;0.2" -->
   Fill in the gaps. Written as a blend, P(0.2) = ___ × A + ___ × B.

   <details><summary>Answer</summary>

   0.8 and 0.2. (1 − t)A + tB with t = 0.2. Near the start, A has most of the weight.

   </details>

6. <!-- q: mcq id="f04a4090" -->
   A point has barycentric weights 0.5, 0.7 and −0.2 in a triangle. Where is it?

   - [ ] Inside the triangle
   - [ ] On a corner
   - [x] Outside the triangle

   <details><summary>Answer</summary>

   Outside. The weights add up to 1, but one is negative, so the point is beyond the edge opposite that corner.

   </details>

## Check your understanding: worked problems
<!-- bite: 38630254-dd2d-47f5-b5b6-39baa2f736d8 -->

Work each one out on paper first, then type your answer.

1. <!-- q: gap id="314ee0e2" answers="4;6" -->
   Fill in the gaps. The point a quarter of the way from A = (2, 2) to B = (10, 18) is (___, ___).

   <details><summary>Answer</summary>

   (4, 6). B − A = (8, 16). A quarter of it is (2, 4). (2, 2) + (2, 4) = (4, 6).

   </details>

2. <!-- q: exact id="1da63c8c" answer="0.6" accept="3/5" -->
   A line goes from A = (1, 1) to B = (6, 11). For which t is the point (4, 7)?

   <details><summary>Answer</summary>

   0.6. x = 1 + 5t = 4 gives t = 0.6, and y = 1 + 10 × 0.6 = 7 agrees.

   </details>

3. <!-- q: exact id="765b1d49" answer="3" -->
   A line starts at O = (1, 0) with direction D = (2, 1). For what t does it reach the line y = 3?

   <details><summary>Answer</summary>

   3. y = 0 + t × 1 = 3 gives t = 3, at the point (1, 0) + 3(2, 1) = (7, 3).

   </details>

4. <!-- q: exact id="4f43129b" answer="35" -->
   A tank's temperature is 20 °C at the start of a heating run and 80 °C at the end. Lerping between them, what is it at t = 0.25?

   <details><summary>Answer</summary>

   35 °C. (1 − 0.25) × 20 + 0.25 × 80 = 15 + 20 = 35. Lerp works on any quantity you can add and scale.

   </details>

5. <!-- q: points id="6c51d0d4" xmin="-1" xmax="9" ymin="-1" ymax="9" step="1" snap="0.5" answer="2,1 4,3 6,5 8,7" labels="t=0,t=1/3,t=2/3,t=1" tolerance="0.3" -->
   A = (2, 1) and B = (8, 7). Place the points of the line P(t) = A + t(B − A) for t = 0, 1/3, 2/3 and 1.

   <details><summary>Answer</summary>

   B − A = (6, 6), so each third is (2, 2): (2, 1), (4, 3), (6, 5), (8, 7).

   </details>

## Practice: independent tasks
<!-- bite: 2c2ac9c9-f349-442d-a51f-2140ef75789f -->

1. **Write `lerp(a, b, t)` in Python** for tuples of any length, and use it to print 11 points from $(1, 2)$ to $(4, 6)$ for $t = 0, 0.1, \dots, 1$. **Done when** the 6th point is $(2.5, 4.0)$ and the last is $(4.0, 6.0)$.
2. **Solve for $t$.** Write `cross_x(o, d, x)` that returns the $t$ where $O + tD$ reaches the vertical line at $x$, or `None` when $D$ has no $x$ part. **Done when** `cross_x((0, 1), (1, 0.5), 4)` gives `4.0` and `cross_x((0, 1), (0, 1), 4)` gives `None`.

## Before moving on
<!-- bite: 5a14a7a5-7e84-490f-b120-757aa27eccb5 -->

You can read $P(t) = A + t(B - A)$ as "start plus a fraction of the trip", find any point by the three steps, say what $t$ outside 0 to 1 does, switch to the blend form $(1 - t)A + tB$, and solve $O + tD$ for where a line crosses another. **Next:** [[mathematics/04-linear-algebra/02-vectors/03-vectors-3|Vectors 3: The Dot and Cross Products]]. So far we've only added and scaled vectors. The next question is: how much do two vectors point the same way? That needs a way to multiply them.

## Related
<!-- bite: 720b050a-d54d-4d6e-9339-0b598eb14d53 -->

- [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1]]: points, vectors and $B - A$
- [[mathematics/03-geometry-trigonometry/07-analytic-geometry-3d/01-lines-and-planes|Lines and planes in space]]: the same line formula in 3D, and planes
- [[computer-graphics/12-vectors-in-graphics-2|Vectors in Graphics 2]]: lerp on colours, rays and triangles
- [[mathematics/04-linear-algebra/index|Linear algebra map]]

## About this lesson
<!-- bite: da5026b9-fff3-4094-9fb7-d2118b0f3dbf -->

**Level:** Beginner. **Covers:** the parametric line $P(t) = A + t(B - A)$; what $t$ is and where it comes from; why $B - A$ alone is not a point and why $t$ is needed; finding a fraction of the way; $t$ outside 0 to 1; partial ranges; the blend form and lerp; affine and barycentric combinations; a line from a start and a direction, $O + tD$, and solving for $t$.

Part 2 of 4 on vectors. Built from the author's study conversation on vectors (his two summaries are quoted in "In your own words"). It was part of computer graphics until 2026-12-01, when vectors moved to maths and graphics kept only its own uses.
