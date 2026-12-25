---
id: bbc81ad4-3999-486e-8692-707a85daee11
kind: exam
minutes: 120
choose: 4
---

# MTH 102 Mock Exam 2

Like Mock 1, this one covers all of MTH 102: limits, continuity, differentiation, maximum and minimum problems, curve sketching, integration, reduction formulae, areas and volumes, and the trapezium and Simpson's rules. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Three limits
<!-- q: open id="73dea96b" marks="6" -->

Find each limit, or say why it doesn't exist: (i) $\displaystyle\lim_{x \to 2}\frac{x^2 + x - 6}{x - 2}$, (ii) $\displaystyle\lim_{x \to 0}\frac{\frac{1}{x + 2} - \frac12}{x}$, (iii) $\displaystyle\lim_{x \to 1}\frac{|x - 1|}{x - 1}$. (6 marks)

<details><summary>Solution</summary>

**(i)** Factorise the top: $x^2 + x - 6 = (x - 2)(x + 3)$. Cancel $x - 2$, and $x + 3$ is left. At $x = 2$, that is $\mathbf{5}$ (2 marks).

**(ii)** Put the top over one bottom first:

$$\begin{aligned}
\frac{1}{x + 2} - \frac12 &= \frac{2 - (x + 2)}{2(x + 2)} &&\text{open the bracket} \\
&= \frac{-x}{2(x + 2)}
\end{aligned}$$

Dividing by $x$ leaves $\dfrac{-1}{2(x + 2)}$. At $x = 0$, that is $\mathbf{-\dfrac14}$ (2 marks).

**(iii)** On the right of 1, $x - 1$ is positive, so the fraction is $1$. On the left, $|x - 1|$ is $-(x - 1)$, so the fraction is $-1$ (1 mark). The two sides don't agree, so the limit **doesn't exist** (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/02-limit-of-function/01-definition|The Limit of a Function]].

</details>

### (b) Broken curves
<!-- q: open id="99713f54" marks="5" -->

Each function is not continuous at one point. Find the point, say what kind of break it is, and say whether one new value can repair it: (i) $f(x) = \dfrac{x^2 - 16}{x - 4}$, (ii) $g(x) = \dfrac{1}{(x - 2)^2}$. (5 marks)

<details><summary>Solution</summary>

**(i)** The bottom is 0 at $x = 4$, so $f(4)$ doesn't exist (1 mark). But $\dfrac{(x - 4)(x + 4)}{x - 4} = x + 4$, which goes to 8. So there is only one point missing: a **removable** break (1 mark). Yes, define $f(4) = \mathbf{8}$ and it is repaired (1 mark).

**(ii)** The bottom is 0 at $x = 2$. Close to 2, the bottom is tiny, so $g$ shoots up without end: an **infinite** break (1 mark). **No** value can repair it, because there is no height for the two sides to meet at (1 mark).

![On the left, the line y = x + 4 with a hole at (4, 8). On the right, y = 1/(x − 2)² shooting up on both sides of x = 2](../../mathematics/images/mth102-m2-breaks.svg)

**Revise:** [[mathematics/06-calculus/02-calculus-1/04-continuity/01-definition|Continuity]].

</details>

### (c) There must be a root
<!-- q: open id="bb7730f6" marks="4" -->

Show that $x^3 + x - 1 = 0$ has a solution between 0 and 1. Name the theorem that you use, and say why it applies. (4 marks)

<details><summary>Solution</summary>

Let $f(x) = x^3 + x - 1$. Then $f(0) = -1$, which is below zero (1 mark), and $f(1) = 1 + 1 - 1 = 1$, which is above zero (1 mark).

$f$ is a polynomial, so it is continuous: it has no breaks (1 mark). To get from below zero to above zero without a jump, it must pass through zero. This is the **Intermediate Value Theorem** (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/04-continuity/01-definition|Continuity]].

</details>

## Question 2

### (a) From first principles
<!-- q: open id="b5f049e5" marks="5" -->

Use the definition of the derivative to differentiate $f(x) = \dfrac1x$. (5 marks)

<details><summary>Solution</summary>

$$f'(x) = \lim_{h \to 0}\frac{f(x + h) - f(x)}{h}$$

This earns (1 mark). Work out the top first:

$$\begin{aligned}
\frac{1}{x + h} - \frac1x &= \frac{x - (x + h)}{x(x + h)} &&\text{open the bracket} \\
&= \frac{-h}{x(x + h)}
\end{aligned}$$

This earns (2 marks). Now divide by $h$, and let $h$ go to 0:

$$\begin{aligned}
f'(x) &= \lim_{h \to 0}\frac{-1}{x(x + h)} &&\text{put } h = 0 \\
&= \mathbf{-\frac{1}{x^2}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/02-calculus-1/06-defining-derivative/01-definition|Defining the Derivative]].

</details>

### (b) Differentiate
<!-- q: open id="f5a78fbc" marks="7" -->

Differentiate: (i) $y = (x^2 + 5)^6$, (ii) $y = e^{2x}\cos x$, (iii) $y = \dfrac{\ln x}{x}$. (7 marks)

<details><summary>Solution</summary>

**(i)** Chain rule. The inside is $x^2 + 5$, and its derivative is $2x$:

$$\frac{dy}{dx} = 6(x^2 + 5)^5 \times 2x = \mathbf{12x(x^2 + 5)^5}$$

This earns (2 marks).

**(ii)** Product rule, with the chain rule for $e^{2x}$:

$$\frac{dy}{dx} = 2e^{2x}\cos x + e^{2x}(-\sin x) = \mathbf{e^{2x}(2\cos x - \sin x)}$$

This earns (2 marks).

**(iii)** Quotient rule:

$$\begin{aligned}
\frac{dy}{dx} &= \frac{f'g - fg'}{g^2} &&\text{put the parts in} \\
&= \frac{\frac1x \cdot x - \ln x \cdot 1}{x^2} &&\text{cancel } x \\
&= \mathbf{\frac{1 - \ln x}{x^2}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]].

</details>

### (c) A slope you choose
<!-- q: open id="cb65a71d" marks="3" -->

At which point of the curve $y = x^2 - 6x + 1$ is the slope equal to 4? (3 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
\frac{dy}{dx} &= 2x - 6 &&\text{put it equal to 4} \\
2x - 6 &= 4 &&\text{add 6 to both sides} \\
2x &= 10 &&\text{divide both sides by 2} \\
x &= 5
\end{aligned}$$

This earns (2 marks). Then $y = 25 - 30 + 1 = -4$. The point is $\mathbf{(5, -4)}$ (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/06-defining-derivative/01-definition|Defining the Derivative]].

</details>

## Question 3

Let $f(x) = 2x^3 - 3x^2 - 12x + 5$.

### (a) Turning points
<!-- q: open id="c99e53c6" marks="6" -->

Find the turning points of $f$, and say which is a maximum and which is a minimum. (6 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
f'(x) &= 6x^2 - 6x - 12 &&\text{put it equal to 0} \\
6x^2 - 6x - 12 &= 0 &&\text{divide both sides by 6} \\
x^2 - x - 2 &= 0 &&\text{factorise} \\
(x - 2)(x + 1) &= 0
\end{aligned}$$

So $x = 2$ or $x = -1$ (3 marks).

- $f(2) = 16 - 12 - 24 + 5 = -15$
- $f(-1) = -2 - 3 + 12 + 5 = 12$

This earns (1 mark). The second derivative is $f''(x) = 12x - 6$. At $x = 2$ it is $18$, so $\mathbf{(2, -15)}$ is a **minimum**. At $x = -1$ it is $-18$, so $\mathbf{(-1, 12)}$ is a **maximum** (2 marks).

**Revise:** [[mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates|Applications of the Derivative]].

</details>

### (b) The biggest and the smallest
<!-- q: open id="8138a439" marks="4" -->

For $-2 \le x \le 4$, find the biggest and the smallest values of $f(x)$. Its turning points are at $(-1, 12)$ and $(2, -15)$. (4 marks)

<details><summary>Solution</summary>

The biggest value can be at a turning point **or** at an end, so check all four (1 mark).

- $f(-2) = -16 - 12 + 24 + 5 = 1$
- $f(4) = 128 - 48 - 48 + 5 = 37$

This earns (2 marks). Compare $1$, $12$, $-15$ and $37$. The biggest is $\mathbf{37}$, at the end $x = 4$. The smallest is $\mathbf{-15}$, at $x = 2$ (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates|Applications of the Derivative]].

</details>

### (c) A fence
<!-- q: open id="8a7b632f" marks="5" -->

You have 200 m of fence for a rectangular garden, and all four sides need fencing. What length and width give the biggest area? Show that it is a maximum. (5 marks)

<details><summary>Solution</summary>

Let the sides be $x$ and $y$. All the way round is $2x + 2y = 200$, so $y = 100 - x$ (1 mark).

$$A = xy = x(100 - x) = 100x - x^2$$

This earns (1 mark).

$$\begin{aligned}
\frac{dA}{dx} &= 100 - 2x &&\text{put it equal to 0} \\
100 - 2x &= 0 &&\text{add } 2x \text{ to both sides} \\
100 &= 2x &&\text{divide both sides by 2} \\
x &= \mathbf{50}
\end{aligned}$$

This earns (1 mark). Then $y = 100 - 50 = 50$. It is a **square** with sides of 50 m, and its area is $\mathbf{2500 \text{ m}^2}$ (1 mark). $\dfrac{d^2A}{dx^2} = -2$, which is negative, so it is a maximum (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates|Applications of the Derivative]].

</details>

## Question 4

### (a) Sketch a quartic
<!-- q: sketch id="875b6b38" marks="9" -->

Find the turning points of $y = x^4 - 2x^2$, and sketch the curve. Show where it meets the $x$-axis. (9 marks)

<details><summary>Solution</summary>

**Where it meets the $x$-axis.** $x^2(x^2 - 2) = 0$, so $x = 0$ or $x = \pm\sqrt2 \approx \pm 1.41$ (2 marks).

**Turning points.** $\dfrac{dy}{dx} = 4x^3 - 4x = 4x(x^2 - 1)$. It is 0 at $x = 0$, $x = 1$ and $x = -1$ (2 marks). The points are $(0, 0)$, $(1, -1)$ and $(-1, -1)$ (1 mark).

**Which kind?** $\dfrac{d^2y}{dx^2} = 12x^2 - 4$. At $x = 0$ it is $-4$, so $\mathbf{(0, 0)}$ is a maximum. At $x = \pm 1$ it is $8$, so $\mathbf{(1, -1)}$ and $\mathbf{(-1, -1)}$ are minimums (2 marks).

![The curve y = x⁴ − 2x², shaped like a W, with a maximum at (0, 0) and minimums at (−1, −1) and (1, −1)](../../mathematics/images/mth102-m2-quartic.svg)

The drawing earns (2 marks).

**What to check in your drawing:**

- It looks like a rounded W, and the left side is the mirror image of the right side.
- It only touches the $x$-axis at 0, and crosses it at $\pm 1.41$.
- Both far ends go up.

**Revise:** [[mathematics/06-calculus/02-calculus-1/10-curve-sketching/01-curve-sketching|Curve Sketching]].

</details>

### (b) Sketch a fraction
<!-- q: sketch id="e5665dc4" marks="6" -->

Sketch $y = \dfrac{x - 1}{x + 2}$. Show both asymptotes and both intercepts, and show that the curve has no turning points. (6 marks)

<details><summary>Solution</summary>

**Asymptotes:** the bottom is 0 at $x = -2$. For a huge $x$, $y$ goes to 1. So they are $\mathbf{x = -2}$ and $\mathbf{y = 1}$ (2 marks).

**Intercepts:** the top is 0 at $x = 1$, which gives $(1, 0)$. At $x = 0$, $y = -\frac12$, which gives $\left(0, -\frac12\right)$ (1 mark).

**Turning points:**

$$\frac{dy}{dx} = \frac{1(x + 2) - 1(x - 1)}{(x + 2)^2} = \frac{3}{(x + 2)^2}$$

The top is 3, so this is never 0. There are **no turning points**, and the curve climbs everywhere (1 mark).

![The curve y = (x − 1)/(x + 2) in two pieces, with dashed lines x = −2 and y = 1, cutting the axes at (1, 0) and (0, −0.5)](../../mathematics/images/mth102-m2-fraction.svg)

The drawing earns (2 marks).

**What to check in your drawing:**

- There are two separate pieces, and neither one crosses $x = -2$.
- The left piece is above $y = 1$, and the right piece is below it.

**Revise:** [[mathematics/06-calculus/02-calculus-1/10-curve-sketching/01-curve-sketching|Curve Sketching]].

</details>

## Question 5

### (a) Substitution
<!-- q: open id="fd4612b6" marks="4" -->

Work out $\displaystyle\int_1^e \frac{\ln x}{x}\,dx$. (4 marks)

<details><summary>Solution</summary>

Let $u = \ln x$, because its derivative, $\dfrac1x$, is there too. So $du = \dfrac1x\,dx$ (1 mark). When $x = 1$, $u = 0$. When $x = e$, $u = 1$ (1 mark).

$$\begin{aligned}
\int_1^e \frac{\ln x}{x}\,dx &= \int_0^1 u\,du &&\text{integrate} \\
&= \left[\frac{u^2}{2}\right]_0^1 &&\text{put the limits in} \\
&= \mathbf{\frac12}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/04-change-of-variables-and-special-methods|Change of Variables]].

</details>

### (b) Integration by parts
<!-- q: open id="27db06e9" marks="4" -->

Work out $\displaystyle\int_0^\pi x\sin x\,dx$. (4 marks)

<details><summary>Solution</summary>

Choose $u = x$ and $dv = \sin x\,dx$. Then $du = dx$ and $v = -\cos x$ (1 mark).

$$\begin{aligned}
\int_0^\pi x\sin x\,dx &= \Big[-x\cos x\Big]_0^\pi + \int_0^\pi \cos x\,dx &&\text{integrate} \\
&= \Big[-x\cos x + \sin x\Big]_0^\pi &&\text{put the limits in} \\
&= (\pi + 0) - (0 + 0) &&\text{subtract} \\
&= \boldsymbol{\pi}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration and Integration by Parts]].

</details>

### (c) Powers of sine
<!-- q: open id="f001d01b" marks="4" -->

You may use $I_n = \dfrac{n - 1}{n}I_{n-2}$ for $I_n = \displaystyle\int_0^{\pi/2}\sin^nx\,dx$. Find $I_4$ and $I_7$. (4 marks)

<details><summary>Solution</summary>

**$I_4$:** 4 is even, so we land on $I_0 = \dfrac{\pi}{2}$ (1 mark).

$$I_4 = \frac34 \cdot \frac12 \cdot \frac{\pi}{2} = \mathbf{\frac{3\pi}{16}}$$

This earns (1 mark).

**$I_7$:** 7 is odd, so we land on $I_1 = 1$ (1 mark).

$$I_7 = \frac67 \cdot \frac45 \cdot \frac23 \cdot 1 = \frac{48}{105} = \mathbf{\frac{16}{35}}$$

This earns (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/06-reduction-formulae|Reduction Formulae]].

</details>

### (d) Partial fractions
<!-- q: open id="17b4af61" marks="3" -->

Find $\displaystyle\int \frac{x + 7}{x^2 - x - 6}\,dx$. (3 marks)

<details><summary>Solution</summary>

The bottom is $(x - 3)(x + 2)$. So $x + 7 = A(x + 2) + B(x - 3)$ (1 mark). Put $x = 3$: $10 = 5A$, so $A = 2$. Put $x = -2$: $5 = -5B$, so $B = -1$ (1 mark).

$$\int \left(\frac{2}{x - 3} - \frac{1}{x + 2}\right)dx = \mathbf{2\ln|x - 3| - \ln|x + 2| + C}$$

This earns (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/02-partial-fractions|Partial Fractions]].

</details>

## Question 6

### (a) An area
<!-- q: open id="f6e61293" marks="4" -->

Find the area between the curve $y = 4 - x^2$ and the $x$-axis. (4 marks)

<details><summary>Solution</summary>

It meets the $x$-axis where $4 - x^2 = 0$, at $x = -2$ and $x = 2$ (1 mark).

$$\begin{aligned}
A &= \int_{-2}^2(4 - x^2)\,dx &&\text{integrate} \\
&= \left[4x - \frac{x^3}{3}\right]_{-2}^2 &&\text{put the limits in} \\
&= \left(8 - \frac83\right) - \left(-8 + \frac83\right) &&\text{open the brackets, then add} \\
&= 16 - \frac{16}{3} &&\text{subtract} \\
&= \mathbf{\frac{32}{3}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/03-applications|Applications of Integration]].

</details>

### (b) The volume of a cone
<!-- q: open id="9769e3ab" marks="5" -->

Spin the line $y = \dfrac34x$, from $x = 0$ to $x = 4$, round the $x$-axis. What shape do you get? Find its volume by integration, and check it with a formula that you know. (5 marks)

<details><summary>Solution</summary>

It is a **cone** lying on its side. Its height is 4, and its radius at the wide end is $\frac34 \times 4 = 3$ (1 mark).

$$\begin{aligned}
V &= \pi\int_a^b y^2\,dx &&\text{put } y = \tfrac34x \\
&= \pi\int_0^4 \frac{9}{16}x^2\,dx &&\text{integrate} \\
&= \pi\left[\frac{3x^3}{16}\right]_0^4 &&\text{put the limits in} \\
&= \mathbf{12\pi}
\end{aligned}$$

This earns (3 marks).

![The line y = ¾x from 0 to 4, spun round the x-axis to make a cone of radius 3 and height 4](../../mathematics/images/mth102-m2-cone.svg)

**Check:** $\dfrac13\pi r^2h = \dfrac13\pi(9)(4) = 12\pi$ ✓ (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/03-applications|Applications of Integration]].

</details>

### (c) How far did the car go?
<!-- q: open id="62e32a5b" marks="6" -->

A car's speed is read every 10 seconds:

| Time (s) | 0 | 10 | 20 | 30 | 40 |
|---|---|---|---|---|---|
| Speed (m/s) | 0 | 8 | 14 | 16 | 10 |

Estimate the distance travelled with (i) the trapezium rule, (ii) Simpson's rule. Why can't you just integrate a formula here? Would Simpson's rule work if the last reading was missing? (6 marks)

<details><summary>Solution</summary>

Distance is the area under the graph of speed against time. The width of each strip is $h = 10$.

**(i)**

$$\begin{aligned}
T &= \frac{h}{2}(y_0 + 2y_1 + 2y_2 + 2y_3 + y_4) &&\text{put the values in} \\
&= 5(0 + 16 + 28 + 32 + 10) &&\text{add, then multiply} \\
&= \mathbf{430 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**(ii)**

$$\begin{aligned}
S &= \frac{h}{3}(y_0 + 4y_1 + 2y_2 + 4y_3 + y_4) &&\text{put the values in} \\
&= \frac{10}{3}(0 + 32 + 28 + 64 + 10) &&\text{add, then multiply} \\
&= \mathbf{446.7 \text{ m}}
\end{aligned}$$

This earns (2 marks).

We only have five readings, and there is no formula to integrate (1 mark). Without the last reading, there would be 3 strips. This form of Simpson's rule needs an **even** number of strips, so it wouldn't work on all of them (1 mark).

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/01-riemann-sums|Riemann Sums]], [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/02-quadrature-rules-1|Simpson's Rule]].

</details>

## About this mock exam

We hold no past paper for MTH 102, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Between them, its six questions touch every topic in the course content. Every number is checked, and every picture drawn, by `scripts/diagrams/mth102_mocks.py`.
