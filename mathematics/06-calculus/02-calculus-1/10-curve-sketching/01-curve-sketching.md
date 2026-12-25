---
id: 3468fb75-30ee-4dba-95b7-da2932452362
---

# Curve Sketching

**Curve sketching is drawing the shape of a graph from a few important points, without plotting dozens of them.**

## Before you start
<!-- bite: 06afa7ce-e9f1-49b7-aaab-95564bfc6bac -->

- You can differentiate powers, products and fractions: [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]].
- You can find a maximum and a minimum: [[mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates|Applications of the Derivative]].

**What you will be able to do after this lesson:**

1. Say where a curve goes up, goes down and turns.
2. Say which way a curve bends, and find where the bend changes.
3. Find the lines that a curve gets close to but never settles on.
4. Put it all together and sketch a curve, step by step.

## What curve sketching is
<!-- bite: ad622d11-6762-4137-ad6e-068fe1deb8bf -->

How would you draw $y = x^3 - 3x + 2$? You could plot $x = 1, 2, 3$ and join the points, but you would miss anything interesting at $x = 1.5$. So we ask better questions. Where does it cut the axes? Where does it turn? What does it do far away?

> **Curve sketching is the use of a function's intercepts, derivatives and asymptotes to draw the main features of its graph.**

It sounds like a lot, but every hard word there is a small idea. An **intercept** is a point where the curve cuts an axis. A **derivative** tells you the slope. An **asymptote** is a line that the curve gets closer and closer to; we will meet it properly soon. The **main features** are the parts worth noticing, such as a peak.

A sketch isn't to scale. It must show the right shape, with the important points labelled.

## Think of it like this
<!-- bite: d2ad66e9-a215-40c8-97c7-3273e57be407 -->

Ask a bus driver about the road from Lagos to Ibadan, and you won't get the height of every metre. You'll hear: "It climbs, there's a hilltop here, then it goes down to a bridge, then it climbs again." From that, you can draw the road.

A curve is the same. The hilltops and the valleys are the main story, and what lies between them is just going up or coming down.

**Where the picture stops matching.** A road can't jump, and it can't go up forever. A curve can do both, and the lines called asymptotes show us where.

## What the first derivative tells you
<!-- bite: 1ebac48c-9f3c-4e53-b3a7-4838a8bf351a -->

The first derivative, $f'(x)$ or $\dfrac{dy}{dx}$, is the slope. Walk along the curve from left to right:

- $f'(x) > 0$: the slope is positive, so you are **climbing**. The curve is **increasing**.
- $f'(x) < 0$: the slope is negative, so you are **going down**. The curve is **decreasing**.
- $f'(x) = 0$: the ground is flat. This is a **stationary point**.

A flat point between a climb and a drop is a **maximum**, a hilltop. Between a drop and a climb it is a **minimum**, a valley. Together they are called **turning points**.

![A curve with a hilltop and a valley. It climbs up to the hilltop, where the slope is 0, goes down to the valley, where the slope is 0 again, and then climbs.](../../../images/curve-slope.svg)

## What the second derivative tells you
<!-- bite: a2594282-ba78-4b57-9724-2620bb391ce2 -->

The second derivative, $f''(x)$ or $\dfrac{d^2y}{dx^2}$, is what you get when you differentiate twice. It tells you which way the curve **bends**.

- $f''(x) > 0$: it bends upwards, like a **cup** that holds water. We say it is **concave up**.
- $f''(x) < 0$: it bends downwards, like a **cap**. We say it is **concave down**.

## Seeing maximum and minimum in a cup and a cap
<!-- bite: 83dfe27b-aea4-4a87-ad69-3a594975a76e -->

![Two curves. The one on the left is shaped like a cup, with f'' positive. The one on the right is shaped like a cap, with f'' negative.](../../../images/curve-cup-cap.svg)

The picture gives a quick test at a flat point. A flat point in a **cup** is at the bottom, so $f'' > 0$ means **minimum**. A flat point in a **cap** is at the top, so $f'' < 0$ means **maximum**. It feels backwards at first (positive for a minimum?), so remember the cup.

If $f'' = 0$ at the flat point, the test doesn't tell you anything. Check the slope a little before and a little after.

## Where the bend changes
<!-- bite: 9807ea97-44df-4ba5-859c-0fc4424036ca -->

> **A point of inflection is a point on a curve where the concavity changes.**

In plain words, it is where a cup becomes a cap, or a cap becomes a cup. If you were riding a bicycle along the curve, it is the moment when you stop leaning one way and start leaning the other.

## Finding a point of inflection
<!-- bite: 56f9ffcb-e72e-4784-8f1c-72826d16f01b -->

Solve $f''(x) = 0$. Then **check that the sign of $f''$ really changes** from one side to the other.

Why check? Look at $y = x^4$. Its second derivative is $12x^2$, which is 0 at $x = 0$. But $12x^2$ is positive on both sides, so it is a cup before and a cup after. Nothing changed, and there is no point of inflection.

![On the left, y = x³ is a cap before 0 and a cup after 0, so 0 is a point of inflection. On the right, y = x⁴ is a cup on both sides, so 0 is not one.](../../../images/curve-inflection.svg)

## What an asymptote is
<!-- bite: cd328bc5-d6fc-40cb-a9a3-4f1e9b89bf4f -->

> **An asymptote is a straight line that a curve gets as close to as you like, as the curve goes off to infinity.**

"Goes off to infinity" just means it keeps going and never stops. Think of walking halfway to a wall, then half of what is left, then half again. You get as close as you like, but you never arrive.

## Seeing the three kinds of asymptote
<!-- bite: 29cf08d9-6e5f-441e-ac5f-e61b354670f9 -->

1. A **vertical asymptote** stands up, like $x = 2$. The curve shoots up or down beside it.
2. A **horizontal asymptote** lies flat, like $y = 1$. The curve settles towards it far to the right or left.
3. A **slant asymptote** leans, like $y = x$.

![Three graphs. The first has a vertical dashed line x = 2, and the curve shoots up and down beside it. The second has a flat dashed line y = 1, and the curve settles towards it. The third has a slanting dashed line y = x, and the curve hugs it far away.](../../../images/curve-asymptotes.svg)

## Finding the asymptotes
<!-- bite: 11c1abb8-ff5b-4d70-90f2-ef59cfe7111a -->

**Vertical:** find where the bottom of the fraction is 0, while the top is not 0. For $y = \dfrac{x + 1}{x - 2}$, the bottom is 0 at $x = 2$, and the top is 3 there. So $x = 2$ is a vertical asymptote.

**Horizontal:** ask what $y$ does when $x$ is huge. We write this as a **limit at infinity**, $\displaystyle\lim_{x \to \infty} y$. The trick is to divide the top and the bottom by the highest power of $x$ in the **bottom**:

$$\begin{aligned}
\lim_{x \to \infty} \frac{x + 1}{x - 2} &= \lim_{x \to \infty} \frac{1 + \frac{1}{x}}{1 - \frac{2}{x}} &&\text{a number over a huge } x \text{ goes to 0} \\
&= \frac{1 + 0}{1 - 0} &&\text{divide} \\
&= \mathbf{1}
\end{aligned}$$

So $y = 1$ is a horizontal asymptote. Try it: at $x = 1000$, $y = \dfrac{1001}{998} = 1.003$.

**Slant:** if $y$ is a straight line plus a piece that dies away, the line is the asymptote. In $y = x + \dfrac{4}{x}$, the $\dfrac{4}{x}$ goes to 0 when $x$ is huge, so the curve hugs $y = x$.

A polynomial, such as $x^3 - 3x + 2$, has no asymptotes at all.

## The steps
<!-- bite: 563a4935-ac18-49ba-8f54-70ebde96287d -->

1. **Intercepts.** Put $x = 0$ to find where it cuts the $y$-axis. Put $y = 0$ to find where it cuts the $x$-axis.
2. **Asymptotes.** Is there an $x$ that makes a bottom 0? What happens when $x$ is huge?
3. **Turning points.** Solve $\dfrac{dy}{dx} = 0$. Find the $y$ of each point.
4. **Which kind?** Use $\dfrac{d^2y}{dx^2}$: positive means minimum, negative means maximum.
5. **Inflection.** Solve $\dfrac{d^2y}{dx^2} = 0$, and check that the sign changes.
6. **The far ends.** Does the curve go up or down, far to the left and far to the right?
7. **Draw.** Mark the points, draw the asymptotes as dashed lines, and join everything with a smooth curve.

## Worked example 1: a parabola
<!-- bite: ff0b5441-46c7-4cf6-bc3b-78a6e8c1a8d2 -->

**Sketch $y = x^2 - 4x + 3$.**

**Intercepts.** At $x = 0$, $y = 3$. For $y = 0$, factorise: $(x - 1)(x - 3) = 0$, so $x = 1$ or $x = 3$.

**Turning point.**

$$\begin{aligned}
\frac{dy}{dx} &= 2x - 4 &&\text{put the slope equal to 0} \\
2x - 4 &= 0 &&\text{add 4 to both sides} \\
2x &= 4 &&\text{divide both sides by 2} \\
x &= 2
\end{aligned}$$

At $x = 2$, $y = 2^2 - 4(2) + 3 = 4 - 8 + 3 = -1$. The point is $\mathbf{(2, -1)}$.

**Which kind?** $\dfrac{d^2y}{dx^2} = 2$, which is positive. A cup, so it is a **minimum**.

![The parabola y = x² − 4x + 3, cutting the x-axis at 1 and 3 and the y-axis at 3, with its lowest point at (2, −1).](../../../images/curve-ex1.svg)

## Worked example 2: a cubic, finding the points
<!-- bite: 8034e1b5-f7ba-4c46-999b-97d68f15fa10 -->

**Sketch $y = x^3 - 3x + 2$.**

**Intercepts.** At $x = 0$, $y = 2$. For $y = 0$, try small numbers. $x = 1$ gives $1 - 3 + 2 = 0$, so $(x - 1)$ is a factor. Taking it out gives $(x - 1)(x^2 + x - 2)$, and that is $(x - 1)(x - 1)(x + 2)$. So the curve meets the $x$-axis at $x = 1$ and $x = -2$.

**Turning points.**

$$\begin{aligned}
\frac{dy}{dx} &= 3x^2 - 3 &&\text{put the slope equal to 0} \\
3x^2 - 3 &= 0 &&\text{add 3 to both sides} \\
3x^2 &= 3 &&\text{divide both sides by 3} \\
x^2 &= 1 &&\text{take the square root} \\
x &= 1 \text{ or } x = -1
\end{aligned}$$

- At $x = 1$, $y = 1 - 3 + 2 = 0$. The point is $\mathbf{(1, 0)}$.
- At $x = -1$, $y = -1 + 3 + 2 = 4$. The point is $\mathbf{(-1, 4)}$.

## Worked example 2: the bend, and the drawing
<!-- bite: 2eb0e95b-ebee-4f5c-96a6-c1a199c39233 -->

We have the curve $y = x^3 - 3x + 2$ with $\dfrac{dy}{dx} = 3x^2 - 3$, so $\dfrac{d^2y}{dx^2} = 6x$.

**Which kind?**

- At $x = 1$, $6x = 6$. Positive, a cup: $(1, 0)$ is a **minimum**.
- At $x = -1$, $6x = -6$. Negative, a cap: $(-1, 4)$ is a **maximum**.

**Inflection.** $6x = 0$ at $x = 0$. It is negative before 0 and positive after, so the bend does change. The point is $\mathbf{(0, 2)}$.

**The far ends.** When $x$ is huge, $x^3$ beats everything else. So the curve goes up forever on the right, and down forever on the left.

![The cubic y = x³ − 3x + 2, coming up from the bottom left through (−2, 0), up to a maximum at (−1, 4), down through the inflection at (0, 2) to a minimum at (1, 0) that touches the axis, then up.](../../../images/curve-ex2.svg)

At $x = 1$ the curve only **touches** the axis and turns back. That always happens when a bracket is squared, as $(x - 1)^2$ is here.

## Worked example 3: a flat point that isn't a turning point
<!-- bite: cdef6d38-274f-453a-b566-fe50f3989d1a -->

**Sketch $y = x^4 - 4x^3$.**

**Intercepts.** $x^3(x - 4) = 0$, so $x = 0$ or $x = 4$.

**Stationary points.** $\dfrac{dy}{dx} = 4x^3 - 12x^2 = 4x^2(x - 3)$. This is 0 at $x = 0$ and $x = 3$. The points are $(0, 0)$ and $(3, -27)$.

**Which kind?** $\dfrac{d^2y}{dx^2} = 12x^2 - 24x = 12x(x - 2)$.

- At $x = 3$: $12(3)(1) = 36$. Positive, so $\mathbf{(3, -27)}$ is a **minimum**.
- At $x = 0$: it is 0, so the test can't tell. Look at the slope on both sides. At $x = -1$, $4(1)(-4) = -16$. At $x = 1$, $4(1)(-2) = -8$. It goes down before **and** after, so $(0, 0)$ is **not** a turning point.

**Inflection.** $12x(x - 2)$ is 0 at $x = 0$ and $x = 2$. It is positive before 0, negative between them and positive after 2. The bend changes at both, so $\mathbf{(0, 0)}$ and $\mathbf{(2, -16)}$ are points of inflection.

![The curve y = x⁴ − 4x³. It comes down from the left, goes flat for a moment at (0, 0), carries on down through (2, −16) to a minimum at (3, −27), then climbs through (4, 0).](../../../images/curve-ex3.svg)

## Worked example 4: a fraction
<!-- bite: 950451e1-fb38-42a0-bfbb-e36ec62685ca -->

**Sketch $y = \dfrac{x + 1}{x - 2}$.**

**Intercepts.** At $x = 0$, $y = \dfrac{1}{-2} = -\dfrac12$. A fraction is 0 when its top is 0, so $x = -1$.

**Asymptotes.** We found them above: $x = 2$ and $y = 1$.

**Turning points.** Use the quotient rule:

$$\begin{aligned}
\frac{dy}{dx} &= \frac{1(x - 2) - 1(x + 1)}{(x - 2)^2} &&\text{open the brackets} \\
&= \frac{x - 2 - x - 1}{(x - 2)^2} &&\text{collect like terms} \\
&= \frac{-3}{(x - 2)^2}
\end{aligned}$$

The top is $-3$, and it is never 0. So there are **no turning points**. The bottom is a square, so it is positive, and the slope is always negative. The curve goes down everywhere.

**Beside $x = 2$.** At $x = 1.9$, $y = \dfrac{2.9}{-0.1} = -29$: it dives down on the left. At $x = 2.1$, $y = \dfrac{3.1}{0.1} = 31$: it comes from high up on the right.

![The curve y = (x + 1)/(x − 2) in two pieces, with dashed lines x = 2 and y = 1. The left piece passes through (−1, 0) and (0, −0.5) and dives down beside x = 2. The right piece comes down from high up and flattens towards y = 1.](../../../images/curve-ex4.svg)

## Worked example 5: a slant asymptote
<!-- bite: 7ab82f15-b7b3-4ae1-a161-9f9e4152a87b -->

**Sketch $y = x + \dfrac{4}{x}$.**

**Intercepts and asymptotes.** $x$ can't be 0, so the curve never cuts the $y$-axis, and $x = 0$ is a vertical asymptote. For large $x$, the $\dfrac{4}{x}$ dies away, so $y = x$ is a slant asymptote. For $y = 0$ we would need $x^2 = -4$, which is impossible, so it never cuts the $x$-axis either.

**Turning points.** Write $\dfrac{4}{x}$ as $4x^{-1}$:

$$\begin{aligned}
\frac{dy}{dx} &= 1 - \frac{4}{x^2} &&\text{put the slope equal to 0} \\
1 - \frac{4}{x^2} &= 0 &&\text{multiply both sides by } x^2 \\
x^2 - 4 &= 0 &&\text{add 4 to both sides} \\
x^2 &= 4 &&\text{take the square root} \\
x &= 2 \text{ or } x = -2
\end{aligned}$$

The points are $\mathbf{(2, 4)}$ and $\mathbf{(-2, -4)}$.

**Which kind?** $\dfrac{d^2y}{dx^2} = \dfrac{8}{x^3}$. At $x = 2$ it is $1$, so $(2, 4)$ is a **minimum**. At $x = -2$ it is $-1$, so $(-2, -4)$ is a **maximum**.

![The curve y = x + 4/x in two pieces. The right piece has a lowest point at (2, 4), and the left piece has a highest point at (−2, −4). Both hug the dashed line y = x far away.](../../../images/curve-ex5.svg)

Yes, the minimum is **higher** than the maximum. They are on two separate pieces, and "minimum" only means lowest in its own neighbourhood.

## Worked example 6: a curve with e in it
<!-- bite: da7a086a-b3e3-48ab-afc4-16e42293b003 -->

**Sketch $y = xe^{-x}$ for $x \ge 0$.** This is roughly the shape of a medicine's level in your blood after you swallow a tablet.

**Start and far end.** At $x = 0$, $y = 0$. For large $x$, $e^{-x}$ shrinks much faster than $x$ grows, so $y$ goes to 0. The line $y = 0$ is a horizontal asymptote.

**Turning point.** Use the product rule:

$$\begin{aligned}
\frac{dy}{dx} &= 1 \cdot e^{-x} + x \cdot (-e^{-x}) &&\text{take out } e^{-x} \\
&= e^{-x}(1 - x)
\end{aligned}$$

$e^{-x}$ is never 0, so $1 - x = 0$ and $x = 1$. The point is $(1, e^{-1})$, or $\mathbf{(1, 0.368)}$.

**The bend.** Using the product rule again, $\dfrac{d^2y}{dx^2} = e^{-x}(x - 2)$. At $x = 1$ it is negative, so $(1, 0.368)$ is a **maximum**. It changes sign at $x = 2$, so $\mathbf{(2, 0.271)}$ is a point of inflection.

![The curve y = xe^(−x), rising quickly from 0 to a peak at (1, 0.368), then falling through the inflection at (2, 0.271) and flattening towards 0.](../../../images/curve-ex6.svg)

## Common pitfalls and traps
<!-- bite: 927d37b6-c4d3-411a-9f71-9192aea7ab39 -->

1. **Stopping at $\dfrac{dy}{dx} = 0$.** A flat point can be a maximum, a minimum or neither. Always say which.
2. **Mixing up the test.** Positive $\dfrac{d^2y}{dx^2}$ is a **minimum**. Think of the cup.
3. **Putting $x$ into the wrong equation.** To get the height of a point, use $y$, not $\dfrac{dy}{dx}$.
4. **Calling every $\dfrac{d^2y}{dx^2} = 0$ an inflection.** The sign must change.
5. **Joining the curve across a vertical asymptote.** The two pieces never meet.
6. **Forgetting the labels.** An unlabelled sketch loses marks, even when its shape is perfect.

## Check your understanding
<!-- bite: df7c7029-fd76-40b6-bedb-00cc74c71fee -->

1. <!-- q: mcq id="30e676b7" -->
   On a stretch of a curve, $f'(x) > 0$ and $f''(x) < 0$. What is the curve doing there?

   - [ ] Going down, and bending like a cup
   - [x] Going up, and bending like a cap
   - [ ] Going up, and bending like a cup
   - [ ] Going down, and bending like a cap

   <details><summary>Answer</summary>

   $f' > 0$ means climbing. $f'' < 0$ means a cap. It is like the last part of a climb, just before the hilltop.

   </details>

2. <!-- q: mcq id="197386c1" -->
   Which of these must be true at a point of inflection?

   - [ ] The slope is 0
   - [ ] The curve cuts the $x$-axis
   - [x] The curve changes from a cup to a cap, or from a cap to a cup
   - [ ] The curve has a maximum

   <details><summary>Answer</summary>

   A point of inflection is only about the bend changing. The slope there can be anything.

   </details>

3. <!-- q: gap id="f100291d" answers="5;3" -->
   The curve $y = \dfrac{3x - 2}{x - 5}$ has the vertical asymptote $x =$ ___ and the horizontal asymptote $y =$ ___.

   <details><summary>Answer</summary>

   The bottom is 0 at $x = 5$. For huge $x$, divide the top and the bottom by $x$: $\dfrac{3 - \frac2x}{1 - \frac5x}$ goes to $\dfrac31 = 3$.

   </details>

4. <!-- q: open id="f257d97b" -->
   A friend says: "The curve $y = x + \dfrac{9}{x}$ has a minimum at $y = 6$ and a maximum at $y = -6$. That's impossible, because a maximum must be higher than a minimum." What would you tell them?

   <details><summary>Answer</summary>

   The curve is in two separate pieces, one on each side of $x = 0$. $6$ is the lowest value of the right-hand piece, and $-6$ is the highest value of the left-hand piece. Maximum and minimum compare a point only with its neighbours, not with the whole curve.

   </details>

## Check your understanding: worked problems
<!-- bite: 7a17c51a-141e-4d01-a150-6143a9612c38 -->

1. <!-- q: exact id="129e74b3" answer="-9" -->
   What is the lowest value of $y = x^2 - 6x$?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \frac{dy}{dx} &= 2x - 6 &&\text{put it equal to 0 and solve} \\
   x &= 3 &&\text{put it into } y = x^2 - 6x \\
   y &= 3^2 - 6(3) &&\text{work it out} \\
   &= \mathbf{-9}
   \end{aligned}$$

   </details>

2. <!-- q: mcq id="c41d2032" -->
   Where are the turning points of $y = x^3 - 12x$?

   - [x] A maximum at $(-2, 16)$ and a minimum at $(2, -16)$
   - [ ] A minimum at $(-2, 16)$ and a maximum at $(2, -16)$
   - [ ] A maximum at $(-2, 0)$ and a minimum at $(2, 0)$
   - [ ] A minimum at $(4, 16)$ only

   <details><summary>Answer</summary>

   $\dfrac{dy}{dx} = 3x^2 - 12 = 0$ gives $x^2 = 4$, so $x = \pm 2$. The heights are $8 - 24 = -16$ and $-8 + 24 = 16$. $\dfrac{d^2y}{dx^2} = 6x$ is negative at $-2$ (maximum) and positive at $2$ (minimum).

   </details>

3. <!-- q: gap id="b3781d38" answers="2;-16" -->
   The point of inflection of $y = x^3 - 6x^2$ is ( ___ , ___ ).

   <details><summary>Answer</summary>

   $\dfrac{dy}{dx} = 3x^2 - 12x$ and $\dfrac{d^2y}{dx^2} = 6x - 12$. This is 0 at $x = 2$, and it changes from negative to positive there. The height is $2^3 - 6(2^2) = 8 - 24 = -16$.

   </details>

4. <!-- q: sketch id="375d5981" -->
   Sketch $y = 3x^2 - x^3$. Label the points where it meets the axes, the turning points and the point of inflection.

   <details><summary>Answer</summary>

   ![The curve y = 3x² − x³, coming down from the top left to a minimum at (0, 0), up through the inflection at (1, 2) to a maximum at (2, 4), then down through (3, 0).](../../../images/curve-quiz.svg)

   **Intercepts:** $x^2(3 - x) = 0$, so $x = 0$ and $x = 3$. **Turning points:** $\dfrac{dy}{dx} = 6x - 3x^2 = 3x(2 - x)$, so $x = 0$ and $x = 2$, at $(0, 0)$ and $(2, 4)$. **Kind:** $\dfrac{d^2y}{dx^2} = 6 - 6x$ is $6$ at $x = 0$ (minimum) and $-6$ at $x = 2$ (maximum). **Inflection:** $6 - 6x = 0$ at $x = 1$, which is $(1, 2)$.

   **What to check in your drawing:**

   - It touches the $x$-axis at $(0, 0)$ and turns, and crosses it at $(3, 0)$.
   - The hilltop is at $(2, 4)$.
   - The far left goes up and the far right goes down.

   </details>

## Flashcards
<!-- bite: 3ce9e9bf-eeba-49cd-8833-05f9728bd3e4 -->

1. <!-- card: id="5a5d6f91" --> What does the sign of the first derivative tell you?

   <details><summary>Answer</summary>

   Positive: the curve is climbing. Negative: it is going down. Zero: it is flat.

   </details>

2. <!-- card: id="6dced1d8" --> At a flat point, the second derivative is positive. Which kind of point is it?

   <details><summary>Answer</summary>

   A minimum. Positive means a cup, and the flat part of a cup is its bottom.

   </details>

3. <!-- card: id="fdecf338" --> What is a point of inflection?

   <details><summary>Answer</summary>

   A point where the bend of the curve changes, from cup to cap or from cap to cup.

   </details>

4. <!-- card: id="ae4e5ac2" --> How do you find a vertical asymptote?

   <details><summary>Answer</summary>

   Find where the bottom of the fraction is 0 and the top isn't.

   </details>

5. <!-- card: id="8003706a" --> How do you find a horizontal asymptote?

   <details><summary>Answer</summary>

   See what $y$ goes to when $x$ is huge. Divide the top and the bottom by the highest power of $x$ in the bottom.

   </details>

## Before moving on
<!-- bite: acd7968f-5f63-491a-90c6-59dae05aa50c -->

You are done when you can, with the lesson closed:

- [ ] List the seven steps.
- [ ] Sketch $y = x^3 - 3x + 2$ with every point labelled.
- [ ] Find both asymptotes of $y = \dfrac{x + 1}{x - 2}$.

When we looked for asymptotes, we asked what a fraction does when its top and bottom are both huge, and we divided by a power of $x$ to find out. What if there are no powers to divide by, as in $\dfrac{x}{e^x}$? **Next:** [[mathematics/06-calculus/02-calculus-1/11-lhopitals-rule/01-lhopitals-rule|L'Hôpital's Rule]], which settles limits like that by differentiating.

## Related
<!-- bite: 2767450e-43e5-45dc-8fbc-e5cb15751cf8 -->

- [[mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates|Applications of the Derivative]]
- [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]]

## About this lesson
<!-- bite: 3d6a839e-6558-488a-81bd-513aa891ac41 -->

**Level:** Foundation. **Covers:** increasing and decreasing, concavity, points of inflection, vertical, horizontal and slant asymptotes, limits at infinity, and sketching polynomials, fractions and a curve with an exponential. Every number is checked, and every picture drawn, by `scripts/diagrams/calculus_100.py`.
