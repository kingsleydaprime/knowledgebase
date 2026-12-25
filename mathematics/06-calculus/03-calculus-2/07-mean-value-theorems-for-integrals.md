---
id: 1aa385cc-e4cc-41e5-a8e3-5c9b51277b8a
---

# Mean Value Theorems for Integrals

**The mean value theorem for integrals says that a smooth curve must, at some point, be exactly as high as its own average.**

## Before you start
<!-- bite: 39b74a47-3a2d-4a45-8a60-1df69378fee8 -->

- You can work out an integral with limits: [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration and Integration by Parts]].
- You know what continuous means, and the Intermediate Value Theorem: [[mathematics/06-calculus/02-calculus-1/04-continuity/01-definition|Continuity]].

**What you will be able to do after this lesson:**

1. Find the average value of a function.
2. State the theorem, and find the point $c$ that it promises.
3. Trap an integral between two numbers without working it out.
4. Differentiate an integral.

## What the average value of a function is
<!-- bite: 8945125e-7996-4548-8144-7bf984ecf442 -->

You know how to average five numbers: add them, then divide by five. But how do you average a **curve**? The temperature in Lagos changes every second. There are endlessly many values, so you can't add them one by one.

Adding up endlessly many values is exactly what an integral does. So we integrate, and then divide by how long the stretch is.

> **The average value of $f$ on $[a, b]$ is $\displaystyle\bar{f} = \frac{1}{b - a}\int_a^b f(x)\,dx$.**

Read it slowly: "add up everything between $a$ and $b$, then share it out over the width". $[a, b]$ is the stretch from $a$ to $b$, and $\bar{f}$ is said "f bar". The average is also called the **mean**.

## Think of it like this
<!-- bite: 6620238b-6bbb-4547-9779-7eb61005bff3 -->

You pour garri into a tray, and it lands in a heap: high in the middle and low at the sides. Now shake the tray gently until the garri is flat. No garri came in and none went out. It only spread itself out.

The flat height is the average height. The heap and the flat layer hold the same amount.

## Seeing the garri shaken flat
<!-- bite: 38b2b036-808a-46a4-a384-d049315b7229 -->

![On the left, a heap of garri under a curve. On the right, the same amount spread flat into a rectangle with the same width. The two areas are equal.](../../images/mvt-garri.svg)

So the average value is the height of the **rectangle** that has the same width and the same area as the space under the curve.

**Where the picture stops matching.** Garri can't be negative. A function can dip below the axis, and there it takes away from the total.

## Worked example 1: an average height
<!-- bite: 98477cfb-7ed9-4404-ab4e-37d32de94d61 -->

**Find the average value of $f(x) = x^2$ on $[0, 3]$.**

$$\begin{aligned}
\bar{f} &= \frac{1}{b - a}\int_a^b f(x)\,dx &&\text{put the values in} \\
&= \frac{1}{3 - 0}\int_0^3 x^2\,dx &&\text{integrate} \\
&= \frac13\left[\frac{x^3}{3}\right]_0^3 &&\text{put the limits in} \\
&= \frac13 \times 9 &&\text{multiply} \\
&= \mathbf{3}
\end{aligned}$$

The curve starts at 0 and ends at 9. You might guess 4.5 for the average, but it stays low for most of the way, which pulls the average down to 3.

![The curve y = x² from 0 to 3 with the area under it, 9, and a rectangle with height 3 and width 3, whose area is also 9.](../../images/mvt-ex1.svg)

## Worked example 2: an average temperature
<!-- bite: 80178880-ed43-4c7b-b2e6-66f52e5f5fc6 -->

**From 6 a.m. to 6 p.m., the temperature is $T = 25 + 9\sin\dfrac{\pi t}{12}$ °C, where $t$ is the number of hours after 6 a.m. Find the average.**

$$\begin{aligned}
\bar{T} &= \frac{1}{12}\int_0^{12}\left(25 + 9\sin\frac{\pi t}{12}\right)dt &&\text{integrate} \\
&= \frac{1}{12}\left[25t - \frac{108}{\pi}\cos\frac{\pi t}{12}\right]_0^{12} &&\text{put the limits in} \\
&= \frac{1}{12}\left(300 + \frac{108}{\pi} + \frac{108}{\pi}\right) &&\text{add} \\
&= \frac{1}{12}\left(300 + \frac{216}{\pi}\right) &&\text{divide} \\
&= 25 + \frac{18}{\pi} \approx \mathbf{30.7\ °C}
\end{aligned}$$

The $108$ came from dividing 9 by $\dfrac{\pi}{12}$, because the inside is a straight line. The temperature goes from 25 up to 34 and back.

![The temperature curve from 6 a.m. to 6 p.m., rising from 25 to 34 at noon and falling back, with a flat line at the average, 30.7.](../../images/mvt-ex2.svg)

## The theorem
<!-- bite: 29937174-6186-4dd7-b700-fec920e23638 -->

In Worked example 2, the temperature started below the average and rose above it. Did it hit exactly 30.7 at some moment? Of course. It can't jump from 30 to 32 without passing through 30.7.

> **The mean value theorem for integrals: if $f$ is continuous on $[a, b]$, then there is at least one number $c$ in $[a, b]$ such that $\displaystyle\int_a^b f(x)\,dx = f(c)(b - a)$.**

Don't let the long grammar worry you:

- **Continuous** means no breaks or jumps, so you can draw it without lifting your pen.
- $c$ is a place on the stretch, and $f(c)$ is the height of the curve there.
- $f(c)(b - a)$ is height times width, a rectangle.

So it says: somewhere, the curve is exactly as high as its average.

## Why it must be true
<!-- bite: f231f0ee-f708-438a-9163-6d3ccdd039d2 -->

Let $m$ be the lowest height of the curve on the stretch, and $M$ the highest. The area is bigger than the short rectangle and smaller than the tall one:

$$m(b - a) \le \int_a^b f(x)\,dx \le M(b - a)$$

Divide by the width $b - a$, and the average lies between $m$ and $M$. The curve visits both heights. With no jumps, it must also visit every height in between (the Intermediate Value Theorem), and the average is one of them.

![A curve with a short rectangle that reaches its lowest point, a tall one that reaches its highest point, and one in between that has the same area as the curve.](../../images/mvt-why.svg)

## How to find c
<!-- bite: 06255a9a-9bcd-4dc8-92e9-e42e51eff4e2 -->

1. Find the average value $\bar{f}$.
2. Write $f(c) = \bar{f}$.
3. Solve for $c$.
4. Keep only the answers that lie between $a$ and $b$.

There can be more than one $c$. The theorem promises **at least** one.

## Worked example 3: one answer
<!-- bite: 5f070290-c6f2-44c6-ae57-937918aba2ae -->

**Find the $c$ that the theorem promises for $f(x) = x^2$ on $[0, 3]$.**

From Worked example 1, the average is 3.

$$\begin{aligned}
f(c) &= \bar{f} &&\text{put the values in} \\
c^2 &= 3 &&\text{take the square root} \\
c &= \sqrt3 \text{ or } c = -\sqrt3 &&\text{keep the one between 0 and 3} \\
c &= \mathbf{\sqrt3} \approx 1.73
\end{aligned}$$

$-\sqrt3$ is a real solution of the equation, but it is outside the stretch, so we throw it away.

![The curve y = x² and the flat line y = 3, which cross at x = 1.73.](../../images/mvt-ex3.svg)

## Worked example 4: two answers
<!-- bite: e2eba9eb-4955-4883-b92f-0477fa05067e -->

**Find every $c$ for $f(x) = 6x - x^2$ on $[0, 6]$.**

$$\begin{aligned}
\bar{f} &= \frac16\int_0^6(6x - x^2)\,dx &&\text{integrate} \\
&= \frac16\left[3x^2 - \frac{x^3}{3}\right]_0^6 &&\text{put the limits in} \\
&= \frac16(108 - 72) &&\text{subtract, then divide} \\
&= 6
\end{aligned}$$

$$\begin{aligned}
6c - c^2 &= 6 &&\text{bring everything to one side} \\
c^2 - 6c + 6 &= 0 &&\text{use the quadratic formula} \\
c &= \frac{6 \pm \sqrt{36 - 24}}{2} &&\text{simplify} \\
c &= 3 \pm \sqrt3
\end{aligned}$$

So $c \approx \mathbf{1.27}$ or $c \approx \mathbf{4.73}$. Both lie between 0 and 6, so both count.

![The hill-shaped curve y = 6x − x² and the flat line y = 6, which cross twice, at 1.27 and 4.73.](../../images/mvt-ex4.svg)

## When there is a jump
<!-- bite: eeaa0a0d-db87-46a5-b011-e9de3096cfe1 -->

The word **continuous** isn't there for decoration. Suppose a machine makes 1 item an hour for the first hour, then 3 items an hour for the second. The average is 2 items an hour.

![A step: height 1 from 0 to 1, then height 3 from 1 to 2. The dashed average line at 2 passes through the gap and never touches the graph.](../../images/mvt-jump.svg)

But at no moment did it run at 2. It jumped from 1 to 3. There is no $c$, because the function has a break. So check for breaks before you use the theorem.

## Worked example 5: trap an integral
<!-- bite: bd6b6be6-9822-446f-99ee-8a7febd40910 -->

The lowest and highest heights can trap an integral that you can't work out.

**Show that $\displaystyle\int_0^2 \sqrt{1 + x^3}\,dx$ is between 2 and 6.**

$1 + x^3$ grows as $x$ grows, so the lowest height is at $x = 0$ and the highest is at $x = 2$:

- $m = \sqrt{1 + 0} = 1$
- $M = \sqrt{1 + 8} = 3$

$$\begin{aligned}
m(b - a) \le \int_a^b f(x)\,dx &\le M(b - a) &&\text{put the values in} \\
1(2) \le \int_0^2 \sqrt{1 + x^3}\,dx &\le 3(2) &&\text{multiply} \\
\mathbf{2} \le \int_0^2 \sqrt{1 + x^3}\,dx &\le \mathbf{6}
\end{aligned}$$

A computer gives 3.24, which is inside.

![The curve y = √(1 + x³) from 0 to 2, with a rectangle of area 2 below it and a rectangle of area 6 above it.](../../images/mvt-ex5.svg)

## Differentiating an integral
<!-- bite: 9a119fbc-eaf5-4a69-9f39-9c5ccec47dbd -->

Let $A(x)$ be the area from a fixed start $a$ up to a moving end $x$:

$$A(x) = \int_a^x f(t)\,dt$$

How fast does the area grow as the end moves? Move it by a tiny $h$. The new strip is $h$ wide, and by the theorem its area is exactly $f(c) \times h$, for some $c$ between $x$ and $x + h$. So the growth for each step is $f(c)$. As $h$ shrinks to 0, $c$ is squeezed onto $x$, and we get

$$\frac{d}{dx}\int_a^x f(t)\,dt = f(x)$$

This is the **first fundamental theorem of calculus**. In words: differentiating undoes integrating. (The $t$ is only a stand-in letter, because $x$ is already busy being the end.)

## Seeing the area grow
<!-- bite: 6cb6bcdc-0eec-4a96-ad78-b02c580d1520 -->

![The area under a curve from a to x, and a thin extra strip from x to x + h, whose height is about f(x).](../../images/mvt-strip.svg)

The orange strip is what you gain when the end moves by $h$. Its height is about $f(x)$, so a tall curve adds area fast and a low curve adds it slowly.

## Worked example 6: two derivatives
<!-- bite: 7c3024ed-d20e-46dc-aa03-5abc60cdb788 -->

**(i) Differentiate $\displaystyle\int_1^x \sqrt{t^4 + 5}\,dt$.** Swap $t$ for $x$, and stop. There is nothing to integrate:

$$\frac{d}{dx}\int_1^x \sqrt{t^4 + 5}\,dt = \mathbf{\sqrt{x^4 + 5}}$$

The 1 doesn't matter. Starting somewhere else changes the area by a fixed amount, and a fixed amount has derivative 0.

**(ii) Differentiate $\displaystyle\int_0^{x^2} \cos t\,dt$.** The end is $x^2$, not $x$, so use the chain rule and multiply by the derivative of the end:

$$\begin{aligned}
\frac{d}{dx}\int_0^{x^2} \cos t\,dt &= \cos(x^2) \times \frac{d}{dx}(x^2) &&\text{differentiate the end} \\
&= \mathbf{2x\cos(x^2)}
\end{aligned}$$

**Check:** the integral is $\sin(x^2)$, and its derivative is $2x\cos(x^2)$ ✓.

## The second theorem: a weighted average
<!-- bite: 6b2e8b72-68ed-4f20-88b0-02a68d6be36a -->

In a course, the exam may count more than the test. That's a **weighted** average: each value has a weight, $g(x)$, that says how much it counts.

> **If $f$ is continuous and $g(x) \ge 0$ on $[a, b]$, then there is a $c$ in $[a, b]$ such that $\displaystyle\int_a^b f(x)g(x)\,dx = f(c)\int_a^b g(x)\,dx$.**

It is the same idea as before, with weights. If every weight is 1, you get the first theorem back.

**Worked example 7: find $c$ for $f(x) = x$ with weight $g(x) = x^2$ on $[0, 1]$.** The left side is $\displaystyle\int_0^1 x^3\,dx = \frac14$. On the right, $\displaystyle\int_0^1 x^2\,dx = \frac13$.

$$\begin{aligned}
\frac14 &= f(c) \times \frac13 &&f(c) = c \text{; multiply both sides by 3} \\
c &= \mathbf{\frac34}
\end{aligned}$$

The plain average of $x$ is $\frac12$. The weight $x^2$ counts the big values more, so the answer moved up to $\frac34$.

## Common pitfalls and traps
<!-- bite: 75301da1-06b7-471b-bd6f-ec399fd59aad -->

1. **Forgetting to divide by the width.** The integral is the total. The average is the total divided by $b - a$.
2. **Averaging the two ends.** For $x^2$ on $[0, 3]$, that gives 4.5, but the average is 3.
3. **Keeping a $c$ outside the stretch.** It must be between $a$ and $b$.
4. **Mixing up $c$ and $f(c)$.** $c$ is **where**, and $f(c)$ is **how high**.
5. **Integrating before you differentiate.** For $\dfrac{d}{dx}\displaystyle\int_a^x f(t)\,dt$, just swap the letter.
6. **Forgetting the chain rule** when the end isn't plain $x$.

## Check your understanding
<!-- bite: b2c835b3-2826-4e29-a00f-655aacd8889a -->

1. <!-- q: mcq id="f7fca551" -->
   The area under a curve from $x = 2$ to $x = 7$ is 40. What is the average height of the curve?

   - [ ] 40
   - [x] 8
   - [ ] 20
   - [ ] 5.7

   <details><summary>Answer</summary>

   The width is $7 - 2 = 5$, and $40 \div 5 = 8$.

   </details>

2. <!-- q: open id="33858c34" -->
   A car's average speed on a journey was 80 km/h, and its speed changed smoothly the whole time. Must it have been going at exactly 80 km/h at some moment? Why?

   <details><summary>Answer</summary>

   Yes. Speed changes without jumps, so it is continuous. The average lies between the lowest and the highest speeds, and the car can't get from one to the other without passing through every speed between them.

   </details>

3. <!-- q: mcq id="05ad6d94" -->
   Why does the theorem need $f$ to be continuous?

   - [ ] Because a function with a jump has no area
   - [x] Because a function with a jump can skip over its average height
   - [ ] Because $c$ must be 0
   - [ ] Because only continuous functions are positive

   <details><summary>Answer</summary>

   A step from 1 to 3 has an average of 2, but it is never at 2.

   </details>

4. <!-- q: gap id="b37d87a5" answers="x^3+1|x^{3}+1|1+x^3" -->
   $\dfrac{d}{dx}\displaystyle\int_4^x (t^3 + 1)\,dt =$ ___

   <details><summary>Answer</summary>

   Swap $t$ for $x$: $x^3 + 1$. The 4 doesn't matter.

   </details>

## Check your understanding: worked problems
<!-- bite: 46ea733c-2ade-41ea-85de-4d0282733a8b -->

1. <!-- q: exact id="91b509c6" answer="13" -->
   Find the average value of $f(x) = 3x^2$ on $[1, 3]$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \bar{f} &= \frac{1}{3 - 1}\int_1^3 3x^2\,dx &&\text{integrate} \\
   &= \frac12\Big[x^3\Big]_1^3 &&\text{put the limits in} \\
   &= \frac12(27 - 1) &&\text{subtract, then halve} \\
   &= \mathbf{13}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="d947ee15" answer="4" -->
   Find the number $c$ that the theorem promises for $f(x) = 2x + 1$ on $[1, 7]$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \bar{f} &= \frac16\Big[x^2 + x\Big]_1^7 &&\text{put the limits in} \\
   &= \frac16(56 - 2) &&\text{subtract, then divide} \\
   &= 9
   \end{aligned}$$

   Then $2c + 1 = 9$, so $2c = 8$ and $c = \mathbf{4}$. For a straight line, it is always the middle.

   </details>

3. <!-- q: exact id="377ceda8" answer="0.637" tolerance="0.001" -->
   Find the average value of $\sin x$ on $[0, \pi]$, to 3 decimal places.

   <details><summary>Answer</summary>

   $$\bar{f} = \frac{1}{\pi}\Big[-\cos x\Big]_0^\pi = \frac{1}{\pi}(1 + 1) = \frac{2}{\pi} = \mathbf{0.637}$$

   </details>

4. <!-- q: mcq id="4449502b" -->
   What is $\dfrac{d}{dx}\displaystyle\int_0^{3x} e^{t^2}\,dt$?

   - [ ] $e^{9x^2}$
   - [x] $3e^{9x^2}$
   - [ ] $3e^{x^2}$
   - [ ] $6xe^{9x^2}$

   <details><summary>Answer</summary>

   Put the end, $3x$, in place of $t$: $e^{(3x)^2} = e^{9x^2}$. Then multiply by the derivative of the end, which is 3.

   </details>

## Flashcards
<!-- bite: 5bbccefe-76d3-4c22-bc00-cbf7a38d4c50 -->

1. <!-- card: id="e86e2611" --> What is the average value of $f$ on $[a, b]$?

   <details><summary>Answer</summary>

   $\dfrac{1}{b - a}\displaystyle\int_a^b f(x)\,dx$: the area divided by the width.

   </details>

2. <!-- card: id="2a423717" --> What does the mean value theorem for integrals say?

   <details><summary>Answer</summary>

   If $f$ is continuous on $[a, b]$, then somewhere between $a$ and $b$ it is exactly as high as its average.

   </details>

3. <!-- card: id="0d8a97ab" --> How do you find $c$?

   <details><summary>Answer</summary>

   Find the average, put $f(c)$ equal to it, solve, and keep the answers between $a$ and $b$.

   </details>

4. <!-- card: id="830f943b" --> What is $\dfrac{d}{dx}\displaystyle\int_a^x f(t)\,dt$?

   <details><summary>Answer</summary>

   $f(x)$. This is the first fundamental theorem of calculus.

   </details>

## Before moving on
<!-- bite: edde1c7b-7f92-40f4-9d59-1d87b55bd282 -->

You are done when you can, with the lesson closed:

- [ ] Find the average of $x^2$ on $[0, 3]$, and the $c$ that goes with it.
- [ ] Give an example with a jump where there is no $c$.
- [ ] Differentiate $\int_0^{x^2}\cos t\,dt$.

Here we shared out an area evenly over a width. But a designer choosing a beam needs to know more than how much material there is: it also matters how **far away** the material sits. **Next:** [[statics/07-moments-of-inertia|Moments of Inertia]], where each slice counts by the square of its distance.

## Related
<!-- bite: 0e7d9476-a699-4620-b61d-b920ec9219e9 -->

- [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration and Integration by Parts]]
- [[mathematics/06-calculus/03-calculus-2/03-applications|Applications of Integration]]
- [[mathematics/06-calculus/02-calculus-1/04-continuity/01-definition|Continuity]]

## About this lesson
<!-- bite: a4883d35-d2be-4b58-b624-9be55c9b9d0b -->

**Level:** Foundation. **Covers:** the average value, the first and second mean value theorems for integrals, bounds, and the first fundamental theorem of calculus. Every number is checked, and every picture drawn, by `scripts/diagrams/integrals_100.py`.
