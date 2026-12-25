---
id: f56f2959-5af4-4b19-9a2a-b2ac76c1b16f
---

# The Mean Value Theorems

**The mean value theorem says that on a smooth trip, at some moment your speed is exactly your average speed.**

## Before you start
<!-- bite: ffb42d30-263a-4a1e-a2d6-b0afa1a7880d -->

- You can differentiate: [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]].
- You know what continuous means: [[mathematics/06-calculus/02-calculus-1/04-continuity/01-definition|Continuity]].
- You know that the slope is 0 at a turning point: [[mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates|Applications]].

**What you will be able to do after this lesson:**

1. Say when Rolle's theorem and the mean value theorem apply, and when they don't.
2. Find the point that each theorem promises.
3. Use them to prove that an equation has only one solution, and to prove an inequality.
4. Use Cauchy's version, for two functions at once.

## What Rolle's theorem is
<!-- bite: 919247a7-51e0-4a9d-bdd0-96744b70165d -->

Throw a stone straight up and catch it at the same height. Somewhere in between, it stopped going up and started coming down. At that moment its speed was 0. That is the whole theorem.

> **Rolle's theorem: if $f$ is continuous on $[a, b]$, differentiable on $(a, b)$, and $f(a) = f(b)$, then there is at least one $c$ between $a$ and $b$ with $f'(c) = 0$.**

Start and finish at the same height, and somewhere the road is flat.

## The hard words, one by one
<!-- bite: 0d8417e4-6815-45c9-b03d-20e57b1906c2 -->

 $[a, b]$ means all the numbers from $a$ to $b$, with both ends. $(a, b)$ is the same without the ends. **Continuous** means no breaks, and **differentiable** means that there is a slope at every point, so no sharp corners.

![A curve that starts at A and ends at B at the same height. At c, between them, the tangent is flat.](../../../images/mvt-rolle.svg)

## Why it must be true
<!-- bite: 261eccc5-b90f-4cf1-972e-8ac7b99c2004 -->

A continuous curve on $[a, b]$ has a highest point and a lowest point. There are only two cases:

- Both are at the ends. The ends have the same height, so the highest and the lowest are equal, and the curve is a flat line. The slope is 0 everywhere.
- One of them is inside. Then it is a turning point, and the slope at a turning point is 0.

Either way, some $c$ inside has $f'(c) = 0$.

## The conditions matter
<!-- bite: ec654170-ff52-42be-8318-845738683fbf -->

Take $f(x) = |x|$ from $-1$ to $1$. Both ends have height 1. But the slope is $-1$ on the left and $1$ on the right, and it is never 0.

Has the theorem failed? No. The curve has a corner at 0, so it is not differentiable there, and the theorem promised nothing.

![The V shape of |x| from −1 to 1. Both ends are at height 1, but at the bottom there is a corner and no slope.](../../../images/mvt-corner.svg)

So always check the three conditions first. In an exam, the check itself carries marks.

## Worked example 1: find the c in Rolle's theorem
<!-- bite: 1b656a28-3167-44af-b58c-99e51ff2a90c -->

**Show that Rolle's theorem applies to $f(x) = x^2 - 6x + 5$ on $[1, 5]$, and find $c$.**

$f$ is a polynomial, so it is continuous and differentiable everywhere. The two ends:

- $f(1) = 1 - 6 + 5 = 0$
- $f(5) = 25 - 30 + 5 = 0$

They are equal, so the theorem applies.

$$\begin{aligned}
f'(c) &= 0 &&\text{differentiate } f \text{, and put } c \text{ in} \\
2c - 6 &= 0 &&\text{add 6 to both sides} \\
2c &= 6 &&\text{divide both sides by 2} \\
c &= \mathbf{3}
\end{aligned}$$

3 is between 1 and 5 ✓. It is the lowest point of the curve in the first picture.

## What the mean value theorem is
<!-- bite: 0390bf4a-d978-4842-ab56-186426c01435 -->

What if the two ends are not at the same height? Then we can't promise a flat place. But we can promise a place that is as steep as the straight line from start to finish.

> **The mean value theorem: if $f$ is continuous on $[a, b]$ and differentiable on $(a, b)$, then there is at least one $c$ between $a$ and $b$ with $f'(c) = \dfrac{f(b) - f(a)}{b - a}$.**

## The tangent and the chord
<!-- bite: 637d2551-d713-4311-8fab-92e5a8a7a39e -->

"Mean" is just the old word for average. The right side is the average slope: how far up, divided by how far along. The straight line that joins the two ends is called the **chord**. So the theorem says: some tangent is parallel to the chord.

![A curve from A to B with the chord joining them. At c, the tangent has the same slope as the chord.](../../../images/mvt-idea.svg)

Rolle's theorem is the case where the chord is flat.

## Why it is true: tilt the picture
<!-- bite: 983b7d70-2bd9-41ea-899e-a58c09533d73 -->

We don't need a new proof. Take the curve, and at every $x$ subtract the height of the chord. What is left starts at 0 and ends at 0. So Rolle's theorem works on it, and somewhere its slope is 0.

At that place, the slope of the curve minus the slope of the chord is 0. So the two slopes are equal, and that is the mean value theorem.

![Left: the curve and its chord. Right: the curve after the chord is subtracted. Both ends are now at 0, and the tangent at c is flat.](../../../images/mvt-tilt.svg)

## Worked example 2: a cubic
<!-- bite: d6b60604-9380-426f-8817-6f480cc57e15 -->

**Find the $c$ of the mean value theorem for $f(x) = x^3 - x$ on $[0, 2]$.**

A polynomial, so both conditions hold. $f(0) = 0$ and $f(2) = 8 - 2 = 6$.

$$\begin{aligned}
f'(c) &= \frac{f(b) - f(a)}{b - a} &&\text{put the values in} \\
3c^2 - 1 &= \frac{6 - 0}{2 - 0} &&\text{work out the right side} \\
3c^2 - 1 &= 3 &&\text{add 1 to both sides} \\
3c^2 &= 4 &&\text{divide both sides by 3} \\
c^2 &= \frac43 &&\text{take the square root of both sides} \\
c &= \pm\frac{2}{\sqrt3}
\end{aligned}$$

$c$ must be between 0 and 2, so throw the negative one away. $c = \dfrac{2}{\sqrt3} = \mathbf{1.155}$. It is the $c$ in the picture of the tangent and the chord above.

## Worked example 3: a square root
<!-- bite: 664fbb81-09b3-42b0-b7c0-3e9c3d19a072 -->

**Find the $c$ of the mean value theorem for $f(x) = \sqrt x$ on $[1, 9]$.**

$\sqrt x$ is continuous on $[1, 9]$, and its derivative $\dfrac{1}{2\sqrt x}$ exists all the way. $f(1) = 1$ and $f(9) = 3$.

$$\begin{aligned}
f'(c) &= \frac{f(b) - f(a)}{b - a} &&\text{put the values in} \\
\frac{1}{2\sqrt c} &= \frac{3 - 1}{9 - 1} &&\text{work out the right side} \\
\frac{1}{2\sqrt c} &= \frac14 &&\text{turn both sides upside down} \\
2\sqrt c &= 4 &&\text{divide both sides by 2} \\
\sqrt c &= 2 &&\text{square both sides} \\
c &= \mathbf{4}
\end{aligned}$$

![The curve √x from A at 1 to B at 9. The tangent at 4 is parallel to the chord.](../../../images/mvt-sqrt.svg)

## Worked example 4: caught without a speed camera
<!-- bite: e7e099ce-1c08-4004-8487-659dd86a0cf4 -->

**A bus passes gate A at 2:00 p.m. and gate B, 126 km away, at 3:24 p.m. The speed limit is 80 km/h. Prove that the bus broke it.**

Let $s(t)$ be the distance from gate A after $t$ hours. The time is 1 hour 24 minutes, which is $1.4$ hours.

$$\begin{aligned}
s'(c) &= \frac{s(b) - s(a)}{b - a} &&\text{put the values in} \\
&= \frac{126 - 0}{1.4 - 0} &&\text{divide} \\
&= \mathbf{90 \text{ km/h}}
\end{aligned}$$

A bus can't jump from place to place, and its speed can't jump either, so the theorem applies. At some moment the speed was exactly 90 km/h, and that is over 80. Nobody saw it, but it happened.

![Two gates on a road, 126 km apart. The bus takes 1.4 hours, an average of 90 km/h.](../../../images/mvt-gates.svg)

## What the slope tells you
<!-- bite: 66d57503-35e7-491d-a3ca-80024828e390 -->

You already use these three facts when you sketch curves. The mean value theorem is the reason why they are true.

- If $f'(x) > 0$ all the way, $f$ is **increasing**.
- If $f'(x) < 0$ all the way, $f$ is **decreasing**.
- If $f'(x) = 0$ all the way, $f$ is **constant**: it never changes.

Why? Pick any two points, $a$ and a bigger $b$. Then $f(b) - f(a) = f'(c)(b - a)$. The bracket $b - a$ is positive, so the change in $f$ has the same sign as the slope.

![Three small graphs. A positive slope climbs, a negative slope falls, and a slope of 0 is a flat line.](../../../images/mvt-signs.svg)

## Worked example 5: exactly one solution
<!-- bite: ebbb9c29-b61d-4d19-9a6d-555a32f67378 -->

**Prove that $x^3 + 3x - 5 = 0$ has exactly one real solution.**

Let $f(x) = x^3 + 3x - 5$. It is a polynomial, so it is continuous and differentiable.

**At least one.** $f(1) = -1$ and $f(2) = 9$. The sign changes, so by the intermediate value theorem $f$ is 0 somewhere between 1 and 2.

**Not two.** Suppose that there were two solutions, $a$ and $b$. Then $f(a) = f(b) = 0$, and Rolle's theorem gives a $c$ between them with $f'(c) = 0$. But

$$f'(c) = 3c^2 + 3$$

and a square is never negative, so this is always at least 3. It can't be 0. So there can't be two solutions, and there is **exactly one**.

![The curve x³ + 3x − 5. It climbs all the way and crosses the axis once, between 1 and 2.](../../../images/mvt-oneroot.svg)

## Worked example 6: prove an inequality
<!-- bite: fd4f0fb6-4106-470d-9733-89601e6bee49 -->

**Prove that $\ln(1 + x) < x$ for every $x > 0$.**

Use $f(t) = \ln(1 + t)$ on $[0, x]$. Its derivative is $\dfrac{1}{1 + t}$, and $f(0) = \ln 1 = 0$.

$$\begin{aligned}
\frac{f(x) - f(0)}{x - 0} &= f'(c) &&\text{put the values in} \\
\frac{\ln(1 + x)}{x} &= \frac{1}{1 + c}
\end{aligned}$$

$c$ is between 0 and $x$, so it is positive, and $1 + c$ is bigger than 1. So the right side is less than 1.

$$\begin{aligned}
\frac{\ln(1 + x)}{x} &< 1 &&\text{multiply both sides by } x \text{, which is positive} \\
\ln(1 + x) &\;\mathbf{< x}
\end{aligned}$$

![The line y = x stays above the curve ln(1 + x) for every positive x.](../../../images/mvt-ln.svg)

## Two functions at once: Cauchy's version
<!-- bite: 4b1e76a8-1d56-4226-83d0-1dc87fb4db20 -->

> **Cauchy's mean value theorem: if $f$ and $g$ are continuous on $[a, b]$ and differentiable on $(a, b)$, and $g'$ is never 0 there, then there is a $c$ between $a$ and $b$ with $\dfrac{f'(c)}{g'(c)} = \dfrac{f(b) - f(a)}{g(b) - g(a)}$.**

Picture two runners on the same track, leaving and stopping together. If one covered 3 times the distance of the other, then at some moment that one was running exactly 3 times as fast.

If $g(x) = x$, then $g'(c) = 1$ and $g(b) - g(a) = b - a$, and you are back at the ordinary mean value theorem.

## Worked example 7: Cauchy's c
<!-- bite: 492a6833-bec8-443b-85ed-c5300ed441b2 -->

**Find the $c$ of Cauchy's theorem for $f(x) = x^3$ and $g(x) = x^2$ on $[1, 2]$.**

Both are polynomials, and $g'(x) = 2x$ is not 0 between 1 and 2.

$$\begin{aligned}
\frac{f'(c)}{g'(c)} &= \frac{f(b) - f(a)}{g(b) - g(a)} &&\text{put the values in} \\
\frac{3c^2}{2c} &= \frac{8 - 1}{4 - 1} &&\text{cancel a } c \text{, and subtract} \\
\frac{3c}{2} &= \frac73 &&\text{multiply both sides by 2} \\
3c &= \frac{14}{3} &&\text{divide both sides by 3} \\
c &= \mathbf{\frac{14}{9}}
\end{aligned}$$

That is about 1.56, which is between 1 and 2 ✓.

![The point with g across and f up moves from (1, 1) to (4, 8). At c = 14/9 its path is parallel to the chord.](../../../images/mvt-cauchy.svg)

## The theorems on one page
<!-- bite: 52b973b1-218c-4ba0-bf7a-1ed6da7000b6 -->

1. **Check the conditions:** continuous on $[a, b]$, differentiable on $(a, b)$. For Rolle, also $f(a) = f(b)$.
2. **Rolle:** solve $f'(c) = 0$.
3. **Mean value theorem:** solve $f'(c) = \dfrac{f(b) - f(a)}{b - a}$.
4. **Cauchy:** solve $\dfrac{f'(c)}{g'(c)} = \dfrac{f(b) - f(a)}{g(b) - g(a)}$.
5. **Keep only a $c$ between $a$ and $b$.**

**Common traps:**

- Using the theorem across a break or a corner, such as $\dfrac1x$ on $[-1, 1]$.
- Keeping a $c$ that is outside the interval.
- Thinking that there is only one $c$. The theorem promises **at least** one.

## Check your understanding
<!-- bite: f93ae8f2-f33a-4d26-92c1-642dda13d609 -->

1. <!-- q: mcq id="df7dfc5a" -->
   Which function meets every condition of Rolle's theorem on $[-2, 2]$?

   - [ ] $|x|$
   - [x] $x^2$
   - [ ] $x^3$
   - [ ] $\dfrac{1}{x^2}$

   <details><summary>Answer</summary>

   $x^2$ is smooth, and it is 4 at both ends. $|x|$ has a corner at 0, $x^3$ has different heights at the ends, and $\frac{1}{x^2}$ has a break at 0.

   </details>

2. <!-- q: gap id="99e9100a" answers="25" -->
   A motorbike covers 100 m in 4 seconds. At some moment its speed was exactly ___ m/s.

   <details><summary>Answer</summary>

   The average speed is $100 \div 4 = 25$ m/s, and the mean value theorem says that the bike had exactly that speed at some moment.

   </details>

3. <!-- q: mcq id="812c7d39" -->
   What does the mean value theorem say about the tangent at $c$?

   - [ ] It is always flat
   - [ ] It passes through both ends of the curve
   - [x] It is parallel to the chord between the two ends
   - [ ] It is at right angles to the chord

   <details><summary>Answer</summary>

   $f'(c)$ is the slope of the tangent, and the right side of the theorem is the slope of the chord. Equal slopes mean parallel lines. The tangent is flat only when the chord is flat.

   </details>

4. <!-- q: open id="976e805e" -->
   For $f(x) = \dfrac1x$ on $[-1, 1]$, the average slope is $\dfrac{1 - (-1)}{2} = 1$, but $f'(x) = -\dfrac{1}{x^2}$ is never 1. Has the mean value theorem failed? Explain.

   <details><summary>Answer</summary>

   No. $\frac1x$ has a break at $x = 0$, which is inside $[-1, 1]$. So it is not continuous there, the conditions don't hold, and the theorem promises nothing.

   </details>

## Check your understanding: worked problems
<!-- bite: 01aae173-269f-417c-95bf-eceea629965f -->

1. <!-- q: exact id="152d02d9" answer="2.5" accept="5/2" -->
   Find the $c$ of the mean value theorem for $f(x) = x^2 + 2x$ on $[1, 4]$.

   <details><summary>Answer</summary>

   $f(1) = 3$ and $f(4) = 24$.

   $$\begin{aligned}
   f'(c) &= \frac{f(b) - f(a)}{b - a} &&\text{put the values in} \\
   2c + 2 &= \frac{24 - 3}{4 - 1} &&\text{work out the right side} \\
   2c + 2 &= 7 &&\text{subtract 2 from both sides} \\
   2c &= 5 &&\text{divide both sides by 2} \\
   c &= \mathbf{2.5}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="f8e8b031" answer="1" -->
   Find the $c$ of Rolle's theorem for $f(x) = x^3 - 3x$ on $[0, \sqrt3]$.

   <details><summary>Answer</summary>

   $f(0) = 0$ and $f(\sqrt3) = 3\sqrt3 - 3\sqrt3 = 0$, so the theorem applies.

   $$\begin{aligned}
   f'(c) &= 0 &&\text{differentiate, and put } c \text{ in} \\
   3c^2 - 3 &= 0 &&\text{add 3 to both sides} \\
   3c^2 &= 3 &&\text{divide both sides by 3} \\
   c^2 &= 1 &&\text{take the square root of both sides} \\
   c &= \pm1
   \end{aligned}$$

   Only $\mathbf{c = 1}$ is between 0 and $\sqrt3$.

   </details>

3. <!-- q: exact id="6f9eacbd" answer="2" -->
   Find the $c$ of the mean value theorem for $f(x) = \dfrac1x$ on $[1, 4]$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   f'(c) &= \frac{f(b) - f(a)}{b - a} &&\text{put the values in} \\
   -\frac{1}{c^2} &= \frac{\frac14 - 1}{4 - 1} &&\text{subtract on the top} \\
   -\frac{1}{c^2} &= \frac{-\frac34}{3} &&\text{divide} \\
   -\frac{1}{c^2} &= -\frac14 &&\text{drop both minus signs, and turn both sides upside down} \\
   c^2 &= 4 &&\text{take the positive square root} \\
   c &= \mathbf{2}
   \end{aligned}$$

   </details>

4. <!-- q: mcq id="6f73479e" -->
   Which $c$ does the mean value theorem give for $f(x) = x^3$ on $[0, 3]$?

   - [ ] $1.5$
   - [x] $\sqrt3$
   - [ ] $-\sqrt3$
   - [ ] $3$

   <details><summary>Answer</summary>

   $$\begin{aligned}
   f'(c) &= \frac{f(b) - f(a)}{b - a} &&\text{put the values in} \\
   3c^2 &= \frac{27 - 0}{3 - 0} &&\text{divide} \\
   3c^2 &= 9 &&\text{divide both sides by 3} \\
   c^2 &= 3 &&\text{take the positive square root} \\
   c &= \mathbf{\sqrt3}
   \end{aligned}$$

   </details>

5. <!-- q: open id="153d1867" -->
   Use the mean value theorem to prove that $\sin x < x$ for every $x > 0$ up to $\dfrac\pi2$.

   <details><summary>Answer</summary>

   Use $f(t) = \sin t$ on $[0, x]$. $f(0) = 0$ and $f'(t) = \cos t$.

   $$\begin{aligned}
   \frac{f(x) - f(0)}{x - 0} &= f'(c) &&\text{put the values in} \\
   \frac{\sin x}{x} &= \cos c
   \end{aligned}$$

   $c$ is between 0 and $\frac\pi2$, where cosine is less than 1. So $\frac{\sin x}{x} < 1$, and multiplying both sides by the positive $x$ gives $\mathbf{\sin x < x}$.

   </details>

## Flashcards
<!-- bite: 03567f9b-ef61-408a-a6d1-e526c3313b5a -->

1. <!-- card: id="806ce5a4" --> What are the three conditions of Rolle's theorem?

   <details><summary>Answer</summary>

   $f$ is continuous on $[a, b]$, differentiable on $(a, b)$, and $f(a) = f(b)$.

   </details>

2. <!-- card: id="aaa9ed87" --> What does the mean value theorem promise?

   <details><summary>Answer</summary>

   At least one $c$ between $a$ and $b$ with $f'(c) = \dfrac{f(b) - f(a)}{b - a}$.

   </details>

3. <!-- card: id="964a27c4" --> What does the mean value theorem mean in a picture?

   <details><summary>Answer</summary>

   Some tangent between the two ends is parallel to the chord that joins them.

   </details>

4. <!-- card: id="e2b8fe5e" --> How do you prove that an equation has only one solution?

   <details><summary>Answer</summary>

   Show a change of sign, so there is at least one. Then show that $f'$ is never 0, so Rolle's theorem doesn't allow two.

   </details>

5. <!-- card: id="c6feed17" --> What is Cauchy's mean value theorem?

   <details><summary>Answer</summary>

   Some $c$ between $a$ and $b$ has $\dfrac{f'(c)}{g'(c)} = \dfrac{f(b) - f(a)}{g(b) - g(a)}$.

   </details>

## Before moving on
<!-- bite: ee28f119-b981-46ae-9cac-6cf6552d2b23 -->

You are done when you can, with the lesson closed:

- [ ] State Rolle's theorem and the mean value theorem with their conditions.
- [ ] Find $c$ for $x^3 - x$ on $[0, 2]$.
- [ ] Prove that $x^3 + 3x - 5 = 0$ has exactly one solution.
- [ ] Say why $|x|$ on $[-1, 1]$ doesn't break Rolle's theorem.

We have just seen that the sign of $f'$ tells you whether a curve climbs or falls. **Next:** [[mathematics/06-calculus/02-calculus-1/10-curve-sketching/01-curve-sketching|Curve Sketching]], which uses that to draw a whole graph from its equation.

## Related
<!-- bite: cbc65a60-f483-43be-b828-9643600aabed -->

- [[mathematics/06-calculus/02-calculus-1/11-lhopitals-rule/01-lhopitals-rule|L'Hôpital's Rule]]: Cauchy's version is the reason why it works
- [[mathematics/06-calculus/03-calculus-2/07-mean-value-theorems-for-integrals|Mean Value Theorems for Integrals]]: the same idea for areas

## About this lesson
<!-- bite: ede15b9f-ac3f-42ef-8815-0dd1a55bc001 -->

**Level:** Foundation. **Covers:** Rolle's theorem, the mean value theorem and Cauchy's mean value theorem, with their conditions, finding $c$, and using them to prove that a solution is the only one and to prove inequalities. Every answer is checked, and every picture drawn, by `scripts/diagrams/calculus_117.py`.
