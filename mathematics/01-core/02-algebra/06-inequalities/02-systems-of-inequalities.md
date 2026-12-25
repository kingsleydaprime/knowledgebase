---
id: 6b10d699-bc8a-4482-9788-c4396f29f5a8
---

# Inequalities 2: Systems with Two Unknowns

**A system of inequalities is a group of inequalities that must all be true at the same time.**

## Before you start
<!-- bite: b13e3a7f-8dd4-4b3a-b2d3-571170ac5e97 -->

- You can solve an inequality with one unknown: [[mathematics/01-core/02-algebra/06-inequalities/01-inequalities-in-one-unknown|Inequalities 1: One Unknown]].
- You can solve two equations together: [[mathematics/01-core/02-algebra/02-linear-equations/01-linear-equations|Linear Equations]].

**What you will be able to do after this lesson:**

1. Draw the region for an inequality with two unknowns.
2. Draw the region for a system, and find its corners.
3. Tell when a system has no solution, or a region that never ends.
4. Turn a story about limited time or materials into a system.

## What a system in two unknowns is
<!-- bite: 6f5d7864-6d7f-4ba0-a421-e619ade97829 -->

Mama Nkechi makes meat pies and puff-puff. She has only so much cooking time, and only so much flour. Which mixtures can she make?

Let $x$ be the trays of meat pies and $y$ the trays of puff-puff. Each limit gives one inequality with both letters in it. A mixture is possible only if it obeys the time limit **and** the flour limit.

One mixture is a pair of numbers, such as 3 trays and 2 trays, written $(3, 2)$. A pair is a point on a graph. So the answer to a system is not one number or a stretch of a line. It is a whole **area** of points on the graph.

## Think of it like this
<!-- bite: e4251b8d-bef9-40bd-9b2c-3bf0d7a74840 -->

Think of a goat tied up inside a compound with several straight fences. Each fence says "you can be on this side of me, but not on that side". The goat can stand anywhere that every fence agrees to.

Each inequality is one fence, and the goat's patch is the answer.

**Where the picture stops matching.** A real fence stops somewhere, but the lines here go on forever in both directions. And sometimes the fences don't close up, so the patch goes on forever too.

## Terms used in systems of inequalities
<!-- bite: abf111ce-4038-4b6e-963a-271cd29691dd -->

1. **Boundary line**: This is the "fence". You get it by changing the inequality sign to $=$. For $x + 2y \le 6$, the boundary line is $x + 2y = 6$.
2. **Half-plane**: This is everything on one side of a straight line. A **plane** is the flat surface you draw on, and a line cuts it into two halves.
3. **Test point**: This is a point you put into the inequality to find out which side is allowed.
4. **Feasible region**: This is also known as the **solution region**. This is the area where every inequality is true. "Feasible" just means "possible".
5. **Vertex**: This is also known as a **corner point**. This is a corner of the region, where two boundary lines meet. More than one vertex are called vertices.

## How to draw one inequality
<!-- bite: 9f8ab576-05cb-48f1-851d-29791fc5bb5f -->

1. **Change the sign to $=$** to get the boundary line.
2. **Find two points on the line.** The easiest are where it crosses the axes: put $x = 0$ and find $y$, then put $y = 0$ and find $x$.
3. **Draw the line.** Make it **solid** for $\le$ or $\ge$, because points on the line are allowed. Make it **dashed** for $<$ or $>$, because they aren't.
4. **Test a point** that is not on the line. $(0, 0)$ is the easiest.
5. **Shade.** If the test comes out true, the allowed side is the one with your test point. If it comes out false, it is the other side.

In this lesson we shade the side we **want**. Some books and lecturers shade the side they *don't* want, so that the answer stays clean. Both are fine, but always write on your graph which one you did.

## Worked example 1: a solid line
<!-- bite: 88838e9d-6e73-481c-b7f5-afef80678e0f -->

**Draw the region $x + 2y \le 6$.**

**The boundary line** is $x + 2y = 6$. Where does it cross the axes?

Put $x = 0$:

$$\begin{aligned}
x + 2y &= 6 &&\text{put } x = 0 \\
0 + 2y &= 6 &&\text{add} \\
2y &= 6 &&\text{divide both sides by 2} \\
y &= 3
\end{aligned}$$

Put $y = 0$:

$$\begin{aligned}
x + 2y &= 6 &&\text{put } y = 0 \\
x + 2(0) &= 6 &&\text{multiply} \\
x + 0 &= 6 &&\text{add} \\
x &= 6
\end{aligned}$$

So the line goes through $(0, 3)$ and $(6, 0)$. The sign is $\le$, so it is solid.

**Test $(0, 0)$:** $0 + 2(0) = 0$, and $0 \le 6$ is true. So the allowed side is the side with $(0, 0)$.

![The solid line x + 2y = 6 through (0, 3) and (6, 0). The side below it, containing the test point (0, 0), is shaded.](../../../images/ineq2-ex1.svg)

## Worked example 2: a dashed line through the origin
<!-- bite: 0966f1eb-54bb-4b39-a6a0-4481d00c34eb -->

**Draw the region $y > 2x$.**

**The boundary line** is $y = 2x$. When $x = 0$, $y = 0$. So it passes through $(0, 0)$, which is also called the **origin**. We need a second point, so take $x = 2$, and then $y = 2(2) = 4$.

The line goes through $(0, 0)$ and $(2, 4)$. The sign is $>$, so it is dashed.

**We can't test $(0, 0)$,** because it is on the line. Test $(0, 3)$ instead. The inequality becomes $3 > 2(0)$, which is $3 > 0$. That is true, so the allowed side is the one with $(0, 3)$.

![The dashed line y = 2x through (0, 0) and (2, 4). The side above and to the left of it, containing the test point (0, 3), is shaded.](../../../images/ineq2-ex2.svg)

## How to solve a system
<!-- bite: 32ac980d-ecce-48be-8772-a0342a004ce3 -->

Now we put the fences together.

1. Draw each inequality on the **same** graph.
2. Keep only the area where **all** the shadings overlap. That is the feasible region.
3. Find each vertex, by solving the two boundary lines that meet there.
4. Check: pick a point inside your region and put it in every inequality. All of them must be true.

> **The solution set of a system of inequalities is the set of all points that satisfy every inequality in the system.**

You have already met everything in that sentence. "Satisfy" means "make it true". So: all the points that make every one of the inequalities true, and nothing else.

## Worked example 3: a region with three corners
<!-- bite: 30901096-94a9-41a9-99e1-4ae444782f38 -->

**Draw the region for $x + y \le 6$, $y \le 2x$ and $y \ge 0$, and find its vertices.**

**The three lines:**

- $x + y = 6$ goes through $(0, 6)$ and $(6, 0)$. Test $(0, 0)$: $0 \le 6$ is true, so keep the side with the origin.
- $y = 2x$ goes through $(0, 0)$ and $(2, 4)$. Test $(3, 0)$: $0 \le 6$ is true, so keep the side with $(3, 0)$.
- $y = 0$ is the $x$-axis. Keep everything on it and above it.

![Three graphs. First: x + y ≤ 6 shaded alone. Second: y ≤ 2x added, and only the overlap is shaded. Third: y ≥ 0 added, leaving a triangle with corners (0, 0), (6, 0) and (2, 4).](../../../images/ineq2-ex3.svg)

**The vertices.** Two are on the $x$-axis: $(0, 0)$ and $(6, 0)$. The third is where $x + y = 6$ meets $y = 2x$:

$$\begin{aligned}
x + y &= 6 &&\text{put } 2x \text{ in place of } y \\
x + 2x &= 6 &&\text{add} \\
3x &= 6 &&\text{divide both sides by 3} \\
x &= 2
\end{aligned}$$

$$\begin{aligned}
y &= 2x &&\text{put } x = 2 \\
y &= 2(2) &&\text{multiply} \\
y &= 4
\end{aligned}$$

So the vertices are $\mathbf{(0, 0)}$, $\mathbf{(6, 0)}$ and $\mathbf{(2, 4)}$.

**Check a point inside,** $(3, 1)$: $3 + 1 = 4 \le 6$, true. $1 \le 2(3) = 6$, true. $1 \ge 0$, true. ✓

## Worked example 4: when it doesn't close up, or isn't there
<!-- bite: 7024c651-4eac-4e9a-a1f2-eee91eddb8c6 -->

**No solution.** Look at $x + y \le 2$ and $x + y \ge 5$. The first says the total is at most 2. The second says the same total is at least 5. No pair of numbers can do both. The two lines are parallel, and the shadings face away from each other, so there is **no feasible region**.

**A region that never ends.** Now take $x \ge 1$, $y \ge 2$ and $x + y \ge 5$. All three say "at least", so nothing stops $x$ and $y$ from growing. We call this region **unbounded**. It still has vertices:

- $x = 1$ meets $x + y = 5$: $1 + y = 5$, so $y = 4$, giving $\mathbf{(1, 4)}$.
- $y = 2$ meets $x + y = 5$: $x + 2 = 5$, so $x = 3$, giving $\mathbf{(3, 2)}$.

![Two graphs. Left: x + y ≤ 2 and x + y ≥ 5, two parallel lines shaded away from each other, with no overlap. Right: x ≥ 1, y ≥ 2 and x + y ≥ 5, a region with corners (1, 4) and (3, 2) that goes on forever up and to the right.](../../../images/ineq2-ex4.svg)

A region that is closed in on all sides, like the triangle in example 3, is called **bounded**.

## Worked example 5: from a picture back to the inequalities
<!-- bite: c1a123eb-2324-458b-b47b-c9fab6d03202 -->

Exams also give you the region and ask for the inequalities.

![A shaded region with corners (0, 0), (4, 0), (4, 2) and (0, 4). Its sides are the two axes, the upright line x = 4, and the slanting line through (0, 4) and (8, 0).](../../../images/ineq2-ex5.svg)

Take one side at a time.

- **The left side** is the $y$-axis, and the region is to its right: $\mathbf{x \ge 0}$.
- **The bottom side** is the $x$-axis, and the region is above it: $\mathbf{y \ge 0}$.
- **The upright line** crosses the $x$-axis at 4, and the region is to its left: $\mathbf{x \le 4}$.
- **The slanting line** goes through $(0, 4)$ and $(8, 0)$.

For the slanting line, use this fact: a line that crosses the $x$-axis at $a$ and the $y$-axis at $b$ is $\frac{x}{a} + \frac{y}{b} = 1$. Here $a = 8$ and $b = 4$.

$$\begin{aligned}
\frac{x}{a} + \frac{y}{b} &= 1 &&\text{put the values in} \\
\frac{x}{8} + \frac{y}{4} &= 1 &&\text{multiply every term by 8} \\
x + 2y &= 8
\end{aligned}$$

Which side? $(0, 0)$ is in the region, and it gives $0 + 0 = 0$, which is less than 8. So it is $\mathbf{x + 2y \le 8}$.

## Worked example 6: Mama Nkechi's kitchen
<!-- bite: 702a819a-52ab-42a1-a20c-fe2bc47d9210 -->

Now back to the kitchen. A tray of meat pies takes 2 hours to make and 1 kg of flour. A tray of puff-puff takes 1 hour and 1 kg of flour. She has **10 hours** and **7 kg of flour**. Which mixtures can she make?

**Step 1: put it in a table.**

| | Meat pies ($x$ trays) | Puff-puff ($y$ trays) | She has |
|---|---|---|---|
| Hours | 2 each | 1 each | 10 |
| Flour (kg) | 1 each | 1 each | 7 |

**Step 2: one inequality for each row.** She can't use more than she has, so the sign is $\le$.

- Hours: $2x + y \le 10$
- Flour: $x + y \le 7$
- She can't make a negative number of trays: $x \ge 0$ and $y \ge 0$. Nobody tells you this one, but it is always there in a story like this.

**Step 3: find where the two slanting lines meet.** Subtract the flour line from the hours line:

$$\begin{aligned}
(2x + y) - (x + y) &= 10 - 7 &&\text{open the brackets} \\
2x + y - x - y &= 10 - 7 &&\text{take } y \text{ from } y \\
2x - x &= 10 - 7 &&\text{subtract on both sides} \\
x &= 3
\end{aligned}$$

$$\begin{aligned}
x + y &= 7 &&\text{put } x = 3 \\
3 + y &= 7 &&\text{subtract 3 from both sides} \\
y &= 4
\end{aligned}$$

**Step 4: list the vertices.** $(0, 0)$, $(5, 0)$, $\mathbf{(3, 4)}$ and $(0, 7)$.

## Seeing Mama Nkechi's region
<!-- bite: 21c1582c-ad2f-48d6-9750-31da674784de -->

![The region for 2x + y ≤ 10, x + y ≤ 7, x ≥ 0 and y ≥ 0, with corners (0, 0), (5, 0), (3, 4) and (0, 7). The point (2, 3) is inside it and (4, 3) is outside.](../../../images/ineq2-ex6.svg)

**Can she make 2 trays of meat pies and 3 of puff-puff?** The point $(2, 3)$ is inside. Hours: $2(2) + 3 = 7 \le 10$. Flour: $2 + 3 = 5 \le 7$. Yes, and she has 3 hours and 2 kg left over.

**Can she make 4 and 3?** The flour is fine: $4 + 3 = 7 \le 7$. But the hours are $2(4) + 3 = 11$, which is more than 10. **No.** Passing one limit is not enough.

At $(3, 4)$ she uses all 10 hours and all 7 kg. Nothing is wasted. Is that the mixture that makes her the most money? The system can't tell us, because it only says what is *possible*, not what is *best*. Finding the best point is called linear programming.

## Common pitfalls and traps
<!-- bite: 00c88a03-8125-4118-b143-be7482495241 -->

1. **Shading the wrong side** because "$\le$ means below". That fails for $x - y \le 3$. Always use a test point.
2. **Testing a point on the line.** It tells you nothing about the two sides.
3. **Drawing a solid line for $<$ or $>$.** It must be dashed.
4. **Forgetting $x \ge 0$ and $y \ge 0$** in a story about things you count or measure.
5. **Listing a crossing that is outside the region as a vertex.** In example 6 the hours line crosses the $y$-axis at $(0, 10)$, but that needs 10 kg of flour. Check every crossing in every inequality.

## Check your understanding
<!-- bite: 7352e04a-5cf2-43d6-a25a-f92859941d0b -->

1. <!-- q: mcq id="43aa1fa1" -->
   Which boundary line should be drawn dashed?

   - [ ] $x + y \le 4$
   - [x] $3x - y > 6$
   - [ ] $y \ge 2$
   - [ ] $x \le 0$

   <details><summary>Answer</summary>

   $3x - y > 6$. The sign $>$ doesn't allow equality, so points on the line are not part of the answer.

   </details>

2. <!-- q: mcq id="750275e9" -->
   Which points satisfy both $x + y \le 5$ and $y \ge x$? Choose all that apply.

   - [x] $(1, 3)$
   - [ ] $(3, 1)$
   - [ ] $(3, 4)$
   - [x] $(0, 5)$

   <details><summary>Answer</summary>

   $(1, 3)$: $4 \le 5$ and $3 \ge 1$, both true. $(0, 5)$: $5 \le 5$ and $5 \ge 0$, both true. $(3, 1)$ fails $y \ge x$. $(3, 4)$ fails the first, since $7 > 5$.

   </details>

3. <!-- q: open id="20104c36" -->
   Why can't you use $(0, 0)$ to test which side of $y = 3x$ to shade? What would you do instead?

   <details><summary>Answer</summary>

   Putting $x = 0$ in $y = 3x$ gives $y = 0$, so $(0, 0)$ is on the line. It is on neither side, so it can't tell you which side is allowed. Use any point off the line, such as $(1, 0)$ or $(0, 1)$.

   </details>

4. <!-- q: gap id="efdb5c92" answers="unbounded" -->
   A feasible region that goes on forever in some direction is called ___.

   <details><summary>Answer</summary>

   Unbounded. A region closed in on all sides is bounded.

   </details>

## Check your understanding: worked problems
<!-- bite: 3565f233-afed-4335-bae4-070344389543 -->

1. <!-- q: points id="ec7b0fa9" xmin="0" xmax="8" ymin="0" ymax="8" step="1" snap="1" answer="0,0 4,0 2,4 0,6" -->
   Place the four vertices of the region $x + y \le 6$, $2x + y \le 8$, $x \ge 0$, $y \ge 0$.

   <details><summary>Answer</summary>

   Subtract the first line from the second: $x = 2$, and then $y = 6 - 2 = 4$, so $(2, 4)$ is a vertex. On the $x$-axis, $2x \le 8$ stops you first, at $(4, 0)$. On the $y$-axis, $x + y \le 6$ stops you first, at $(0, 6)$. The last is $(0, 0)$.

   </details>

2. <!-- q: sketch id="df6df153" -->
   Sketch the region $x + 3y \le 9$, $y \ge x - 1$ and $x \ge 0$. Mark its vertices.

   <details><summary>Answer</summary>

   Where the slanting lines meet:

   $$\begin{aligned}
   x + 3y &= 9 &&\text{put } x - 1 \text{ in place of } y \\
   x + 3(x - 1) &= 9 &&\text{open the bracket} \\
   x + 3x - 3 &= 9 &&\text{add the } x \text{ terms} \\
   4x - 3 &= 9 &&\text{add 3 to both sides} \\
   4x &= 12 &&\text{divide both sides by 4} \\
   x &= 3
   \end{aligned}$$

   Then $y = 3 - 1 = 2$. On the $y$-axis the two lines cross at $(0, 3)$ and $(0, -1)$.

   ![A triangle with corners (0, −1), (3, 2) and (0, 3), between the lines y = x − 1 and x + 3y = 9 and the y-axis.](../../../images/ineq2-quiz.svg)

   **What to check in your drawing:**

   - All three lines are solid.
   - $x + 3y = 9$ goes through $(0, 3)$ and $(9, 0)$.
   - $y = x - 1$ goes through $(0, -1)$ and $(1, 0)$.
   - The shaded part is the triangle with vertices $(0, -1)$, $(3, 2)$ and $(0, 3)$.

   </details>

3. <!-- q: mcq id="13123b5b" -->
   A tailor sews $x$ shirts and $y$ gowns. A shirt takes 2 hours and a gown takes 5 hours. She has at most 40 hours, and must sew at least 6 items in all. Which system fits?

   - [ ] $2x + 5y \ge 40$ and $x + y \le 6$
   - [x] $2x + 5y \le 40$ and $x + y \ge 6$
   - [ ] $5x + 2y \le 40$ and $x + y \ge 6$
   - [ ] $2x + 5y \le 40$ and $x + y \le 6$

   <details><summary>Answer</summary>

   "At most 40 hours" is $2x + 5y \le 40$. "At least 6 items" is $x + y \ge 6$. We also need $x \ge 0$ and $y \ge 0$.

   </details>

4. <!-- q: exact id="81d054b0" answer="6" -->
   The lines $3x + y = 18$ and $x + y = 10$ meet at a vertex of a region. What is the $y$-value there?

   <details><summary>Answer</summary>

   Subtract the second line from the first: $2x = 8$, so $x = 4$. Put it in the second line: $4 + y = 10$, so $y = \mathbf{6}$.

   </details>

## Flashcards
<!-- bite: e637908d-19a3-494e-af33-a5580651bff3 -->

1. <!-- card: id="d3ba66b2" --> What is a feasible region?

   <details><summary>Answer</summary>

   The area where every inequality in the system is true. It is also known as the solution region.

   </details>

2. <!-- card: id="45df4477" --> When is a boundary line solid, and when is it dashed?

   <details><summary>Answer</summary>

   Solid for $\le$ and $\ge$. Dashed for $<$ and $>$.

   </details>

3. <!-- card: id="27243b60" --> How do you find a vertex of a region exactly?

   <details><summary>Answer</summary>

   Solve the equations of the two boundary lines that meet there, then check the point in all the other inequalities.

   </details>

4. <!-- card: id="316189e4" --> What is the equation of a line crossing the $x$-axis at $a$ and the $y$-axis at $b$?

   <details><summary>Answer</summary>

   $\dfrac{x}{a} + \dfrac{y}{b} = 1$

   </details>

## Before moving on
<!-- bite: 16cb5947-661e-4ed3-8417-88c1f308ad21 -->

You are done when you can, with the lesson closed:

- [ ] Draw one inequality, choosing solid or dashed and the right side.
- [ ] Draw a system of three inequalities and find every vertex.
- [ ] Turn a story with two limits into a system.

You now know every mixture Mama Nkechi *can* make. **Next:** which one earns her the most? That is linear programming, and it starts from exactly this kind of region: [[operations-research/03-the-geometry-of-linear-programs|The Geometry of Linear Programs]].

## Related
<!-- bite: c5e9450e-e308-4d4e-b6e2-eeb4e8281218 -->

- [[mathematics/01-core/02-algebra/06-inequalities/01-inequalities-in-one-unknown|Inequalities 1: One Unknown]]
- [[operations-research/03-the-geometry-of-linear-programs|The Geometry of Linear Programs]]

## About this lesson
<!-- bite: f4b65f0b-ca3c-41f5-a648-746b541f028d -->

**Level:** Foundation. Part 2 of 2 on inequalities. **Covers:** half-planes, boundary lines and test points, systems in two unknowns, vertices, empty and unbounded regions, reading inequalities from a graph, and word problems. Every answer is checked, and every picture drawn, by `scripts/diagrams/inequalities.py`.
