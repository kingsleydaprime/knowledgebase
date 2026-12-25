---
id: 929ea6a2-6472-4917-97d8-f3207944a617
kind: exam
minutes: 120
choose: 4
---

# MTH 102 Mock Exam 1

This mock covers all of MTH 102: limits, continuity, differentiation, maximum and minimum problems, curve sketching, integration, reduction formulae, areas and volumes, and the trapezium and Simpson's rules. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Three limits
<!-- q: open id="778b7a34" marks="6" -->

Find each limit: (i) $\displaystyle\lim_{x \to 3}\frac{x^2 - 9}{x - 3}$, (ii) $\displaystyle\lim_{x \to 0}\frac{\sqrt{x + 9} - 3}{x}$, (iii) $\displaystyle\lim_{x \to \infty}\frac{3x^2 + 1}{x^2 - 2x}$. (6 marks)

<details><summary>Solution</summary>

**(i)** Putting $x = 3$ gives $\frac00$, so there is something to cancel. Factorise the top:

$$\begin{aligned}
\lim_{x \to 3}\frac{x^2 - 9}{x - 3} &= \lim_{x \to 3}\frac{(x - 3)(x + 3)}{x - 3} &&\text{cancel } x - 3 \\
&= \lim_{x \to 3}(x + 3) &&\text{put } x = 3 \\
&= \mathbf{6}
\end{aligned}$$

This earns (2 marks).

**(ii)** It is $\frac00$ again. Multiply the top and the bottom by $\sqrt{x + 9} + 3$. The top becomes $(x + 9) - 9 = x$.

$$\begin{aligned}
\lim_{x \to 0}\frac{\sqrt{x + 9} - 3}{x} &= \lim_{x \to 0}\frac{x}{x(\sqrt{x + 9} + 3)} &&\text{cancel } x \\
&= \lim_{x \to 0}\frac{1}{\sqrt{x + 9} + 3} &&\text{put } x = 0 \\
&= \mathbf{\frac16}
\end{aligned}$$

This earns (2 marks).

**(iii)** Divide the top and the bottom by $x^2$, the highest power in the bottom:

$$\begin{aligned}
\lim_{x \to \infty}\frac{3x^2 + 1}{x^2 - 2x} &= \lim_{x \to \infty}\frac{3 + \frac{1}{x^2}}{1 - \frac2x} &&\text{a number over a huge } x \text{ goes to 0} \\
&= \mathbf{3}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/02-calculus-1/02-limit-of-function/01-definition|The Limit of a Function]], [[mathematics/06-calculus/02-calculus-1/10-curve-sketching/01-curve-sketching|Curve Sketching]].

</details>

### (b) Join the two pieces
<!-- q: open id="fc9841a1" marks="4" -->

A function is $f(x) = kx + 1$ for $x \le 2$, and $f(x) = x^2 + k$ for $x > 2$. Find the number $k$ that makes $f$ continuous at $x = 2$. (4 marks)

<details><summary>Solution</summary>

Continuous means that you can draw it through $x = 2$ without lifting your pen. So the two pieces must reach the same height there (1 mark).

- From the left, the height is $2k + 1$.
- From the right, the height gets close to $2^2 + k = 4 + k$.

Finding both earns (1 mark).

$$\begin{aligned}
2k + 1 &= 4 + k &&\text{subtract } k \text{ from both sides} \\
k + 1 &= 4 &&\text{subtract 1 from both sides} \\
k &= \mathbf{3}
\end{aligned}$$

This earns (2 marks). Both pieces then reach a height of 7.

![Two pieces, y = 3x + 1 up to x = 2 and y = x² + 3 after it, meeting at (2, 7)](../../mathematics/images/mth102-m1-join.svg)

**Revise:** [[mathematics/06-calculus/02-calculus-1/04-continuity/01-definition|Continuity]].

</details>

### (c) From first principles
<!-- q: open id="b808b1df" marks="5" -->

Use the definition of the derivative to differentiate $f(x) = x^2 + 3x$. (5 marks)

<details><summary>Solution</summary>

The definition is

$$f'(x) = \lim_{h \to 0}\frac{f(x + h) - f(x)}{h}$$

This earns (1 mark). First find the top:

$$\begin{aligned}
f(x + h) - f(x) &= (x + h)^2 + 3(x + h) - x^2 - 3x &&\text{open the brackets} \\
&= x^2 + 2xh + h^2 + 3x + 3h - x^2 - 3x &&\text{cancel} \\
&= 2xh + h^2 + 3h
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
f'(x) &= \lim_{h \to 0}\frac{2xh + h^2 + 3h}{h} &&\text{divide each term by } h \\
&= \lim_{h \to 0}(2x + h + 3) &&\text{let } h \text{ go to 0} \\
&= \mathbf{2x + 3}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/02-calculus-1/06-defining-derivative/01-definition|Defining the Derivative]].

</details>

## Question 2

### (a) Differentiate
<!-- q: open id="ccc14015" marks="8" -->

Differentiate: (i) $y = x^3\sin x$, (ii) $y = \dfrac{2x}{x^2 + 1}$, (iii) $y = \ln(3x^2 + 1)$. (8 marks)

<details><summary>Solution</summary>

**(i)** Two things multiplied, so use the **product rule**: $\dfrac{dy}{dx} = f'g + fg'$.

$$\frac{dy}{dx} = \mathbf{3x^2\sin x + x^3\cos x}$$

This earns (2 marks).

**(ii)** One thing over another, so use the **quotient rule** (1 mark):

$$\begin{aligned}
\frac{dy}{dx} &= \frac{f'g - fg'}{g^2} &&\text{put the parts in} \\
&= \frac{2(x^2 + 1) - 2x(2x)}{(x^2 + 1)^2} &&\text{open the brackets} \\
&= \frac{2x^2 + 2 - 4x^2}{(x^2 + 1)^2} &&\text{collect like terms} \\
&= \mathbf{\frac{2 - 2x^2}{(x^2 + 1)^2}}
\end{aligned}$$

This earns (3 marks).

**(iii)** Something is inside the $\ln$, so use the **chain rule**. The derivative of $\ln u$ is $\dfrac1u$, and the derivative of the inside is $6x$:

$$\frac{dy}{dx} = \frac{1}{3x^2 + 1} \times 6x = \mathbf{\frac{6x}{3x^2 + 1}}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]].

</details>

### (b) A tangent
<!-- q: open id="72cbfda6" marks="3" -->

Find the equation of the tangent to $y = x^3 - 2x$ at the point where $x = 2$. (3 marks)

<details><summary>Solution</summary>

**The point:** $y = 2^3 - 2(2) = 8 - 4 = 4$, so it is $(2, 4)$.

**The slope:** $\dfrac{dy}{dx} = 3x^2 - 2$, and at $x = 2$ it is $3(4) - 2 = 10$ (1 mark).

$$\begin{aligned}
y - y_1 &= m(x - x_1) &&\text{put the values in} \\
y - 4 &= 10(x - 2) &&\text{open the bracket} \\
y - 4 &= 10x - 20 &&\text{add 4 to both sides} \\
y &= \mathbf{10x - 16}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/02-calculus-1/06-defining-derivative/01-definition|Defining the Derivative]], [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]].

</details>

### (c) A moving bicycle
<!-- q: open id="91a41a52" marks="4" -->

A bicycle's distance from a gate after $t$ seconds is $s = t^3 - 6t^2 + 9t$ metres. When is it at rest? Find its acceleration at each of those times. (4 marks)

<details><summary>Solution</summary>

**Speed is the rate of change of distance,** so differentiate. "At rest" means that the velocity is 0.

$$\begin{aligned}
v &= \frac{ds}{dt} = 3t^2 - 12t + 9 &&\text{put it equal to 0} \\
3t^2 - 12t + 9 &= 0 &&\text{divide both sides by 3} \\
t^2 - 4t + 3 &= 0 &&\text{factorise} \\
(t - 1)(t - 3) &= 0
\end{aligned}$$

So it is at rest at $t = \mathbf{1}$ second and $t = \mathbf{3}$ seconds (2 marks).

**Acceleration** is the rate of change of velocity: $a = 6t - 12$ (1 mark). At $t = 1$ it is $6 - 12 = \mathbf{-6}$ m/s², and at $t = 3$ it is $18 - 12 = \mathbf{6}$ m/s² (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/06-defining-derivative/01-definition|Defining the Derivative]], [[mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates|Applications of the Derivative]].

</details>

## Question 3

### (a) The biggest box
<!-- q: open id="ac090df0" marks="8" -->

A square sheet of card has sides of 12 cm. You cut a square of side $x$ cm from each corner, and fold up the sides to make an open box. Find the $x$ that gives the biggest volume, and find that volume. (8 marks)

<details><summary>Solution</summary>

![A 12 by 12 square with a small square of side x cut from each corner, leaving a base with sides 12 − 2x](../../mathematics/images/mth102-m1-box.svg)

The base has sides of $12 - 2x$, and the height is $x$. So the volume is $V = x(12 - 2x)^2$ (2 marks). Open the bracket:

$$V = x(144 - 48x + 4x^2) = 144x - 48x^2 + 4x^3$$

This earns (1 mark). Now find where the slope is 0:

$$\begin{aligned}
\frac{dV}{dx} &= 144 - 96x + 12x^2 &&\text{put it equal to 0} \\
12x^2 - 96x + 144 &= 0 &&\text{divide both sides by 12} \\
x^2 - 8x + 12 &= 0 &&\text{factorise} \\
(x - 2)(x - 6) &= 0
\end{aligned}$$

This earns (2 marks). $x = 6$ would cut the whole sheet away, so the volume would be 0. That leaves $x = \mathbf{2}$ cm (1 mark).

**Is it a maximum?** $\dfrac{d^2V}{dx^2} = 24x - 96$, and at $x = 2$ it is $-48$. Negative means a cap, so yes (1 mark).

$$V = 2(12 - 4)^2 = 2 \times 64 = \mathbf{128 \text{ cm}^3}$$

This earns (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates|Applications of the Derivative]].

</details>

### (b) Spreading oil
<!-- q: open id="5007d5b8" marks="4" -->

Oil spills on the ground and spreads in a circle. The radius grows at 0.5 m/s. How fast is the area growing when the radius is 4 m? (4 marks)

<details><summary>Solution</summary>

The area is $A = \pi r^2$. Both $A$ and $r$ change with time, so differentiate both sides with respect to $t$:

$$\begin{aligned}
\frac{dA}{dt} &= 2\pi r\,\frac{dr}{dt} &&\text{put } r = 4 \text{ and } \tfrac{dr}{dt} = 0.5 \\
&= 2\pi \times 4 \times 0.5 &&\text{multiply} \\
&= 4\pi \approx \mathbf{12.57 \text{ m}^2/\text{s}}
\end{aligned}$$

The formula earns (2 marks), and the answer earns (2 marks).

**Revise:** [[mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates|Applications of the Derivative]].

</details>

### (c) Flat isn't enough
<!-- q: open id="c2625a32" marks="3" -->

"If $f'(a) = 0$, then the curve has a maximum or a minimum at $x = a$." Give an example that shows this is false, and say what the curve does there. (3 marks)

<details><summary>Solution</summary>

Take $y = x^3$ (1 mark). Its slope is $3x^2$, which is 0 at $x = 0$ (1 mark). But the slope is positive before 0 and positive after 0. So the curve climbs, goes flat for a moment, and carries on climbing. It is a **point of inflection**, not a maximum or a minimum (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates|Applications of the Derivative]], [[mathematics/06-calculus/02-calculus-1/10-curve-sketching/01-curve-sketching|Curve Sketching]].

</details>

## Question 4

### (a) Sketch a cubic
<!-- q: sketch id="d0dfb4a5" marks="10" -->

Sketch $y = x^3 - 6x^2 + 9x$. Show where it meets the axes, its turning points and its point of inflection. (10 marks)

<details><summary>Solution</summary>

**Where it meets the axes.** $y = x(x^2 - 6x + 9) = x(x - 3)^2$. So it meets the $x$-axis at $x = 0$ and $x = 3$ (2 marks).

**Turning points.**

$$\begin{aligned}
\frac{dy}{dx} &= 3x^2 - 12x + 9 &&\text{put it equal to 0} \\
3x^2 - 12x + 9 &= 0 &&\text{divide both sides by 3} \\
x^2 - 4x + 3 &= 0 &&\text{factorise} \\
(x - 1)(x - 3) &= 0
\end{aligned}$$

At $x = 1$, $y = 1 - 6 + 9 = 4$. At $x = 3$, $y = 27 - 54 + 27 = 0$ (3 marks).

**Which kind?** $\dfrac{d^2y}{dx^2} = 6x - 12$. At $x = 1$ it is $-6$, so $\mathbf{(1, 4)}$ is a maximum. At $x = 3$ it is $6$, so $\mathbf{(3, 0)}$ is a minimum (2 marks).

**Inflection.** $6x - 12 = 0$ at $x = 2$, and the sign changes there. $y = 8 - 24 + 18 = 2$, so it is $\mathbf{(2, 2)}$ (1 mark).

![The cubic y = x³ − 6x² + 9x, through (0, 0), with a maximum at (1, 4), an inflection at (2, 2) and a minimum at (3, 0) that touches the axis](../../mathematics/images/mth102-m1-cubic.svg)

The drawing earns (2 marks).

**What to check in your drawing:**

- It crosses the $x$-axis at 0, but only touches it at 3.
- It comes from the bottom left and leaves at the top right.
- All three points are labelled.

**Revise:** [[mathematics/06-calculus/02-calculus-1/10-curve-sketching/01-curve-sketching|Curve Sketching]].

</details>

### (b) Asymptotes
<!-- q: open id="8c4c75d1" marks="5" -->

For the curve $y = \dfrac{2x + 1}{x - 3}$, find both asymptotes and the points where it cuts the axes. (5 marks)

<details><summary>Solution</summary>

**Vertical:** the bottom is 0 at $x = 3$, and the top isn't. So $\mathbf{x = 3}$ (1 mark).

**Horizontal:** for a huge $x$, divide the top and the bottom by $x$: $\dfrac{2 + \frac1x}{1 - \frac3x}$ goes to 2. So $\mathbf{y = 2}$ (2 marks).

**Cutting the $x$-axis:** the top is 0, so $2x + 1 = 0$ and $x = -\frac12$. The point is $\left(-\frac12, 0\right)$ (1 mark).

**Cutting the $y$-axis:** at $x = 0$, $y = \dfrac{1}{-3}$. The point is $\left(0, -\frac13\right)$ (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/10-curve-sketching/01-curve-sketching|Curve Sketching]].

</details>

## Question 5

### (a) A definite integral
<!-- q: open id="c1fd70e4" marks="3" -->

Work out $\displaystyle\int_0^2(3x^2 - 4x + 5)\,dx$. (3 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
\int_0^2(3x^2 - 4x + 5)\,dx &= \Big[x^3 - 2x^2 + 5x\Big]_0^2 &&\text{put the limits in} \\
&= (8 - 8 + 10) - 0 &&\text{add} \\
&= \mathbf{10}
\end{aligned}$$

Integrating earns (2 marks), and the answer earns (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration and Integration by Parts]].

</details>

### (b) Substitution
<!-- q: open id="51151d0b" marks="4" -->

Work out $\displaystyle\int_0^1 x(x^2 + 1)^3\,dx$. (4 marks)

<details><summary>Solution</summary>

Let $u = x^2 + 1$, so $du = 2x\,dx$ and $x\,dx = \dfrac{du}{2}$ (1 mark). When $x = 0$, $u = 1$. When $x = 1$, $u = 2$ (1 mark).

$$\begin{aligned}
\int_0^1 x(x^2 + 1)^3\,dx &= \frac12\int_1^2 u^3\,du &&\text{integrate} \\
&= \frac12\left[\frac{u^4}{4}\right]_1^2 &&\text{put the limits in} \\
&= \frac12\left(4 - \frac14\right) &&\text{subtract, then halve} \\
&= \mathbf{\frac{15}{8}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/04-change-of-variables-and-special-methods|Change of Variables]].

</details>

### (c) Integration by parts
<!-- q: open id="4cdab904" marks="4" -->

Find $\int xe^{2x}\,dx$. (4 marks)

<details><summary>Solution</summary>

Choose $u = x$ and $dv = e^{2x}\,dx$. Then $du = dx$ and $v = \dfrac{e^{2x}}{2}$ (1 mark).

$$\begin{aligned}
\int u\,dv &= uv - \int v\,du &&\text{put the parts in} \\
\int xe^{2x}\,dx &= \frac{xe^{2x}}{2} - \int \frac{e^{2x}}{2}\,dx &&\text{integrate} \\
&= \mathbf{\frac{xe^{2x}}{2} - \frac{e^{2x}}{4} + C}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration and Integration by Parts]].

</details>

### (d) Partial fractions
<!-- q: open id="26202d70" marks="4" -->

Find $\displaystyle\int \frac{5}{(x - 1)(x + 4)}\,dx$. (4 marks)

<details><summary>Solution</summary>

Split it: $\dfrac{5}{(x - 1)(x + 4)} = \dfrac{A}{x - 1} + \dfrac{B}{x + 4}$. Multiply both sides by the whole bottom:

$$5 = A(x + 4) + B(x - 1)$$

This earns (1 mark). Put $x = 1$: $5 = 5A$, so $A = 1$. Put $x = -4$: $5 = -5B$, so $B = -1$ (1 mark).

$$\int \left(\frac{1}{x - 1} - \frac{1}{x + 4}\right)dx = \mathbf{\ln|x - 1| - \ln|x + 4| + C}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/02-partial-fractions|Partial Fractions]].

</details>

## Question 6

### (a) A reduction formula
<!-- q: open id="92063f0d" marks="5" -->

Let $I_n = \displaystyle\int_0^1 x^ne^x\,dx$. Show that $I_n = e - nI_{n-1}$ for $n \ge 1$, and use it to find $I_2$. (5 marks)

<details><summary>Solution</summary>

By parts, with $u = x^n$ and $dv = e^x\,dx$. Then $du = nx^{n-1}\,dx$ and $v = e^x$ (1 mark).

$$\begin{aligned}
I_n &= \Big[x^ne^x\Big]_0^1 - n\int_0^1 x^{n-1}e^x\,dx &&\text{put the limits in, and name the integral} \\
&= e - nI_{n-1}
\end{aligned}$$

This earns (2 marks). The easy one is $I_0 = \displaystyle\int_0^1 e^x\,dx = e - 1$. Then:

- $I_1 = e - 1(e - 1) = 1$
- $I_2 = e - 2(1) = \mathbf{e - 2} \approx 0.718$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/06-reduction-formulae|Reduction Formulae]].

</details>

### (b) An area and a volume
<!-- q: open id="e72fe97d" marks="6" -->

(i) Find the area between $y = 2x$ and $y = x^2$. (ii) The region under $y = \sqrt{x}$ from $x = 0$ to $x = 4$ is spun round the $x$-axis. Find the volume. (6 marks)

<details><summary>Solution</summary>

**(i)** They meet where $x^2 = 2x$, which is at $x = 0$ and $x = 2$. Between them, the line is on top (1 mark).

$$\begin{aligned}
A &= \int_0^2(2x - x^2)\,dx &&\text{integrate} \\
&= \left[x^2 - \frac{x^3}{3}\right]_0^2 &&\text{put the limits in} \\
&= 4 - \frac83 &&\text{subtract} \\
&= \mathbf{\frac43}
\end{aligned}$$

This earns (2 marks).

![The region between the line y = 2x and the curve y = x² from 0 to 2, shaded](../../mathematics/images/mth102-m1-area.svg)

**(ii)** Each slice is a thin disc of radius $y = \sqrt{x}$:

$$\begin{aligned}
V &= \pi\int_a^b y^2\,dx &&\text{put } y^2 = x \\
&= \pi\int_0^4 x\,dx &&\text{integrate} \\
&= \pi\left[\frac{x^2}{2}\right]_0^4 &&\text{put the limits in} \\
&= \mathbf{8\pi}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/03-applications|Applications of Integration]].

</details>

### (c) Two estimates
<!-- q: open id="14f9ab81" marks="4" -->

Estimate $\displaystyle\int_0^4 \frac{1}{1 + x}\,dx$ with 4 strips, using (i) the trapezium rule, (ii) Simpson's rule. Give 4 decimal places. The true value is $\ln 5 = 1.6094$. Which rule did better? (4 marks)

<details><summary>Solution</summary>

Each strip has a width of $h = 1$. The heights are:

| $x$ | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| $y$ | 1 | 0.5 | 0.3333 | 0.25 | 0.2 |

This earns (1 mark).

**Trapezium rule:** the two ends once, and the middle ones twice.

$$T = \frac{h}{2}\big(y_0 + 2y_1 + 2y_2 + 2y_3 + y_4\big) = \frac12(1 + 1 + 0.6667 + 0.5 + 0.2) = \mathbf{1.6833}$$

This earns (1 mark).

**Simpson's rule:** the pattern is 1, 4, 2, 4, 1.

$$S = \frac{h}{3}\big(y_0 + 4y_1 + 2y_2 + 4y_3 + y_4\big) = \frac13(1 + 2 + 0.6667 + 1 + 0.2) = \mathbf{1.6222}$$

This earns (1 mark). Simpson's is closer. It is off by about 0.013, and the trapezium rule is off by about 0.074 (1 mark).

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/01-riemann-sums|Riemann Sums]], [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/02-quadrature-rules-1|Simpson's Rule]].

</details>

## About this mock exam

We hold no past paper for MTH 102, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Between them, its six questions touch every topic in the course content. Every number is checked, and every picture drawn, by `scripts/diagrams/mth102_mocks.py`.
