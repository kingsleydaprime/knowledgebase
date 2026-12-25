---
id: 4b7b1583-83d6-4319-bc4a-8cdc7a47fda1
kind: exam
minutes: 120
choose: 4
---

# GEG 128 Mock Exam 1

This mock covers all of GEG 128: the definite integral, the fundamental theorems, the methods of integration, areas, volumes and lengths, improper integrals, reduction formulae, mean value theorems, numerical integration, and moments of inertia. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) An area from thin rectangles
<!-- q: open id="58da9404" marks="6" -->

Use $n$ thin rectangles of equal width, each as tall as the line at its right-hand edge, to find $\displaystyle\int_0^2 3x\,dx$ from the definition. You may use $1 + 2 + \cdots + n = \dfrac{n(n + 1)}{2}$. Check your answer with the area of a triangle. (6 marks)

<details><summary>Solution</summary>

Cut the stretch from 0 to 2 into $n$ equal parts. Each part is $\dfrac2n$ wide (1 mark). The right-hand edge of rectangle number $k$ is at $x = \dfrac{2k}{n}$, so its height is $3 \times \dfrac{2k}{n} = \dfrac{6k}{n}$ (1 mark).

$$\begin{aligned}
\text{total} &= \sum_{k=1}^n \text{height} \times \text{width} &&\text{put them in} \\
&= \sum_{k=1}^n \frac{6k}{n} \times \frac2n &&\text{take out what doesn't change} \\
&= \frac{12}{n^2}(1 + 2 + \cdots + n) &&\text{use the formula for the sum} \\
&= \frac{12}{n^2} \times \frac{n(n + 1)}{2} &&\text{cancel} \\
&= 6\left(1 + \frac1n\right)
\end{aligned}$$

This earns (2 marks). As $n$ grows without end, $\dfrac1n$ goes to 0, so the integral is $\mathbf{6}$ (1 mark).

**Check:** the region is a triangle with base 2 and height $3 \times 2 = 6$. Its area is $\frac12 \times 2 \times 6 = 6$ ✓ (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration and Integration by Parts]].

</details>

### (b) Using the fundamental theorems
<!-- q: open id="4036f79b" marks="6" -->

(i) Work out $\displaystyle\int_1^3\left(x^2 + \frac{4}{x^2}\right)dx$. (ii) Find $\dfrac{d}{dx}\displaystyle\int_1^x (2t + 5)^3\,dt$. (iii) Find $\dfrac{d}{dx}\displaystyle\int_0^{x^3} \sin t\,dt$. (6 marks)

<details><summary>Solution</summary>

**(i)** Write $\dfrac{4}{x^2}$ as $4x^{-2}$.

$$\begin{aligned}
\int_1^3(x^2 + 4x^{-2})\,dx &= \left[\frac{x^3}{3} - \frac4x\right]_1^3 &&\text{put the limits in} \\
&= \left(9 - \frac43\right) - \left(\frac13 - 4\right) &&\text{subtract} \\
&= \mathbf{\frac{34}{3}}
\end{aligned}$$

This earns (3 marks).

**(ii)** Differentiating undoes the integral, so swap $t$ for $x$: $\mathbf{(2x + 5)^3}$ (1 mark).

**(iii)** The top limit is $x^3$, not $x$. So swap $t$ for $x^3$, and then multiply by the derivative of $x^3$ (the chain rule): $\mathbf{3x^2\sin(x^3)}$ (2 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration and Integration by Parts]], [[mathematics/06-calculus/03-calculus-2/07-mean-value-theorems-for-integrals|Mean Value Theorems for Integrals]].

</details>

### (c) Filling a tank
<!-- q: open id="640922d4" marks="3" -->

Water runs into a tank at a rate of $r(t) = 6t + 2$ litres per minute, where $t$ is in minutes. How much water runs in between $t = 1$ and $t = 3$? (3 marks)

<details><summary>Solution</summary>

A rate times a tiny time gives a tiny amount of water. Adding up all the tiny amounts is an integral (1 mark).

$$\begin{aligned}
V &= \int_1^3(6t + 2)\,dt &&\text{integrate} \\
&= \Big[3t^2 + 2t\Big]_1^3 &&\text{put the limits in} \\
&= (27 + 6) - (3 + 2) &&\text{subtract} \\
&= \mathbf{28 \text{ litres}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration and Integration by Parts]].

</details>

## Question 2

### (a) By parts
<!-- q: open id="d4ee5ab6" marks="5" -->

Work out $\displaystyle\int_1^4 \frac{\ln x}{\sqrt{x}}\,dx$. (5 marks)

<details><summary>Solution</summary>

This is $\ln x$ times $x^{-1/2}$, a product of two things, so use integration by parts. Choose $u = \ln x$, because it gets simpler when you differentiate it (1 mark).

- $u = \ln x$, so $du = \dfrac1x\,dx$.
- $dv = x^{-1/2}\,dx$, so $v = 2x^{1/2}$ (1 mark).

$$\begin{aligned}
\int u\,dv &= uv - \int v\,du &&\text{put the parts in} \\
\int_1^4 x^{-1/2}\ln x\,dx &= \Big[2\sqrt{x}\ln x\Big]_1^4 - \int_1^4 2x^{1/2} \cdot \frac1x\,dx &&\text{put the limits in; tidy the last part} \\
&= 4\ln 4 - \int_1^4 2x^{-1/2}\,dx &&\text{integrate} \\
&= 4\ln 4 - \Big[4\sqrt{x}\Big]_1^4 &&\text{put the limits in} \\
&= 4\ln 4 - (8 - 4) &&\text{subtract} \\
&= \mathbf{4\ln 4 - 4 \approx 1.545}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration and Integration by Parts]].

</details>

### (b) Partial fractions
<!-- q: open id="e12213b8" marks="5" -->

Find $\displaystyle\int \frac{7x - 1}{(x + 2)(x - 3)}\,dx$. (5 marks)

<details><summary>Solution</summary>

Split it into two simple fractions:

$$\frac{7x - 1}{(x + 2)(x - 3)} = \frac{A}{x + 2} + \frac{B}{x - 3}$$

Multiply both sides by the whole bottom: $7x - 1 = A(x - 3) + B(x + 2)$ (1 mark).

- Put $x = -2$: $-15 = -5A$, so $A = 3$ (1 mark).
- Put $x = 3$: $20 = 5B$, so $B = 4$ (1 mark).

$$\int\left(\frac{3}{x + 2} + \frac{4}{x - 3}\right)dx = \mathbf{3\ln|x + 2| + 4\ln|x - 3| + C}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/02-partial-fractions|Partial Fractions]].

</details>

### (c) A change of variable
<!-- q: open id="08093924" marks="5" -->

Work out $\displaystyle\int_0^1 \frac{x}{(x^2 + 1)^2}\,dx$. (5 marks)

<details><summary>Solution</summary>

The bracket is the awkward part, so call it $u$. Let $u = x^2 + 1$. Then $du = 2x\,dx$, so $x\,dx = \frac12\,du$ (1 mark).

The limits must change too. When $x = 0$, $u = 1$. When $x = 1$, $u = 2$ (1 mark).

$$\begin{aligned}
\int_0^1 \frac{x}{(x^2 + 1)^2}\,dx &= \int_1^2 \frac12u^{-2}\,du &&\text{integrate} \\
&= \left[-\frac{1}{2u}\right]_1^2 &&\text{put the limits in} \\
&= -\frac14 + \frac12 &&\text{add} \\
&= \mathbf{\frac14}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/04-change-of-variables-and-special-methods|Change of Variables]].

</details>

## Question 3

### (a) Finite or endless?
<!-- q: open id="75230bb5" marks="8" -->

Work out each integral, or show that it diverges: (i) $\displaystyle\int_1^\infty \frac{3}{x^4}\,dx$, (ii) $\displaystyle\int_3^\infty \frac{1}{x - 2}\,dx$, (iii) $\displaystyle\int_0^8 \frac{1}{\sqrt[3]{x}}\,dx$. (8 marks)

<details><summary>Solution</summary>

**(i)** Stop at an ordinary number $b$, and then let $b$ grow without end.

$$\begin{aligned}
\int_1^\infty 3x^{-4}\,dx &= \lim_{b \to \infty}\left[-\frac{1}{x^3}\right]_1^b &&\text{put the limits in} \\
&= \lim_{b \to \infty}\left(-\frac{1}{b^3} + 1\right) &&\tfrac{1}{b^3} \text{ goes to 0} \\
&= \mathbf{1}
\end{aligned}$$

This earns (3 marks).

**(ii)** $\displaystyle\int_3^b \frac{1}{x - 2}\,dx = \Big[\ln(x - 2)\Big]_3^b = \ln(b - 2) - \ln 1 = \ln(b - 2)$ (1 mark). As $b$ grows, this grows forever, though slowly. So the integral **diverges** (1 mark).

**(iii)** At $x = 0$ the curve is endlessly tall. So start at a small number $t$, and let $t$ shrink to 0 (1 mark).

$$\begin{aligned}
\int_0^8 x^{-1/3}\,dx &= \lim_{t \to 0^+}\left[\frac32x^{2/3}\right]_t^8 &&\text{put the limits in; } 8^{2/3} = 4 \\
&= \lim_{t \to 0^+}\left(6 - \frac32t^{2/3}\right) &&t^{2/3} \text{ goes to 0} \\
&= \mathbf{6}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/05-improper-integrals|Improper Integrals]].

</details>

### (b) Build a reduction formula
<!-- q: open id="a8a8a566" marks="7" -->

Let $I_n = \displaystyle\int_0^1 x^ne^{-x}\,dx$. Show that $I_n = nI_{n-1} - \dfrac1e$ for $n \ge 1$, and use it to find $I_2$. (7 marks)

<details><summary>Solution</summary>

Use integration by parts. Choose $u = x^n$, so the power goes down by 1.

- $u = x^n$, so $du = nx^{n-1}\,dx$.
- $dv = e^{-x}\,dx$, so $v = -e^{-x}$ (1 mark).

$$\begin{aligned}
\int u\,dv &= uv - \int v\,du &&\text{put the parts in} \\
I_n &= \Big[-x^ne^{-x}\Big]_0^1 + \int_0^1 nx^{n-1}e^{-x}\,dx &&\text{put the limits in; take } n \text{ out} \\
&= -\frac1e + n\int_0^1 x^{n-1}e^{-x}\,dx &&\text{the last integral is } I_{n-1} \\
&= nI_{n-1} - \frac1e
\end{aligned}$$

This earns (3 marks). Now start at the bottom step and climb:

- $I_0 = \displaystyle\int_0^1 e^{-x}\,dx = \Big[-e^{-x}\Big]_0^1 = 1 - \frac1e$ (1 mark).
- $I_1 = 1 \times I_0 - \dfrac1e = 1 - \dfrac2e$ (1 mark).
- $I_2 = 2I_1 - \dfrac1e = 2 - \dfrac4e - \dfrac1e = \mathbf{2 - \dfrac5e \approx 0.161}$ (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/06-reduction-formulae|Reduction Formulae]].

</details>

## Question 4

### (a) A curve and a line
<!-- q: open id="4cce9cb5" marks="5" -->

Find the area between the curve $y = 6x - x^2$ and the line $y = 2x$. (5 marks)

<details><summary>Solution</summary>

They meet where $6x - x^2 = 2x$. So $4x - x^2 = 0$, which is $x(4 - x) = 0$. That gives $x = 0$ and $x = 4$ (2 marks). Between them the curve is on top (try $x = 1$: 5 against 2).

$$\begin{aligned}
A &= \int_a^b(\text{top} - \text{bottom})\,dx &&\text{put them in} \\
&= \int_0^4(6x - x^2 - 2x)\,dx &&\text{tidy, then integrate} \\
&= \left[2x^2 - \frac{x^3}{3}\right]_0^4 &&\text{put the limits in} \\
&= 32 - \frac{64}{3} &&\text{subtract} \\
&= \mathbf{\frac{32}{3}}
\end{aligned}$$

This earns (3 marks).

![The curve y = 6x − x² and the line y = 2x, meeting at (0, 0) and (4, 8), with the area between them shaded](../../mathematics/images/geg128-m1-area.svg)

**Revise:** [[mathematics/06-calculus/03-calculus-2/03-applications|Applications of Integration]].

</details>

### (b) A vase
<!-- q: open id="297789f2" marks="5" -->

The region under $y = x^2 + 1$, from $x = 0$ to $x = 1$, is spun round the $x$-axis to make the shape of a vase lying on its side. Find its volume. (5 marks)

<details><summary>Solution</summary>

Cut the shape into thin round slices. Each slice has radius $y$, so its face has area $\pi y^2$ (1 mark).

$$\begin{aligned}
V &= \pi\int_a^b y^2\,dx &&\text{put the curve in} \\
&= \pi\int_0^1(x^2 + 1)^2\,dx &&\text{open the bracket} \\
&= \pi\int_0^1(x^4 + 2x^2 + 1)\,dx &&\text{integrate} \\
&= \pi\left[\frac{x^5}{5} + \frac{2x^3}{3} + x\right]_0^1 &&\text{put the limits in} \\
&= \pi\left(\frac15 + \frac23 + 1\right) &&\text{add} \\
&= \mathbf{\frac{28\pi}{15} \approx 5.86}
\end{aligned}$$

Opening the bracket earns (1 mark), integrating earns (1 mark), and the answer earns (2 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/03-applications|Applications of Integration]].

</details>

### (c) The length of a curve
<!-- q: open id="45323415" marks="5" -->

Find the length of the curve $y = \frac13(x^2 + 2)^{3/2}$ from $x = 0$ to $x = 3$. (Hint: $x^4 + 2x^2 + 1$ is a perfect square.) (5 marks)

<details><summary>Solution</summary>

First differentiate, with the chain rule: $\dfrac{dy}{dx} = \frac13 \times \frac32(x^2 + 2)^{1/2} \times 2x = x\sqrt{x^2 + 2}$ (1 mark). Square it: $\left(\dfrac{dy}{dx}\right)^2 = x^2(x^2 + 2) = x^4 + 2x^2$ (1 mark).

$$\begin{aligned}
s &= \int_a^b \sqrt{1 + \left(\tfrac{dy}{dx}\right)^2}\,dx &&\text{put the parts in} \\
&= \int_0^3 \sqrt{x^4 + 2x^2 + 1}\,dx &&\text{it is } (x^2 + 1)^2 \\
&= \int_0^3(x^2 + 1)\,dx &&\text{integrate} \\
&= \left[\frac{x^3}{3} + x\right]_0^3 &&\text{put the limits in} \\
&= \mathbf{12}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/03-applications|Applications of Integration]].

</details>

## Question 5

### (a) The average height
<!-- q: open id="adefdd04" marks="5" -->

Find the average value of $f(x) = x^2 - 2x + 3$ on $[0, 3]$, and every point $c$ in that stretch where $f$ is equal to it. (5 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
\bar{f} &= \frac{1}{b - a}\int_a^b f(x)\,dx &&\text{put the values in} \\
&= \frac13\int_0^3(x^2 - 2x + 3)\,dx &&\text{integrate} \\
&= \frac13\left[\frac{x^3}{3} - x^2 + 3x\right]_0^3 &&\text{put the limits in} \\
&= \frac13(9 - 9 + 9) &&\text{work it out} \\
&= \mathbf{3}
\end{aligned}$$

This earns (3 marks). Now find where the height is 3:

$$\begin{aligned}
c^2 - 2c + 3 &= 3 &&\text{subtract 3 from both sides} \\
c^2 - 2c &= 0 &&\text{factorise} \\
c(c - 2) &= 0
\end{aligned}$$

So $\mathbf{c = 0}$ and $\mathbf{c = 2}$. Both are in the stretch (2 marks).

![The curve y = x² − 2x + 3 from 0 to 3, with a flat dashed line at height 3 that touches it at x = 0 and x = 2](../../mathematics/images/geg128-m1-average.svg)

**Revise:** [[mathematics/06-calculus/03-calculus-2/07-mean-value-theorems-for-integrals|Mean Value Theorems for Integrals]].

</details>

### (b) How far did the keke go?
<!-- q: open id="d577ea83" marks="6" -->

A keke (a three-wheeled taxi) moves from one stop to the next. Its speed is read every 10 seconds. Estimate the distance with (i) the trapezium rule, (ii) Simpson's rule. (iii) The speed curve bends downwards all the way, like a hill. Is the trapezium answer too big or too small? (6 marks)

| Time (s) | 0 | 10 | 20 | 30 | 40 | 50 | 60 |
|---|---|---|---|---|---|---|---|
| Speed (m/s) | 0 | 4 | 7 | 9 | 8 | 5 | 0 |

<details><summary>Solution</summary>

Distance is the area under the speed curve. There are 6 strips, each $h = 10$ s wide (1 mark).

**(i)**

$$\begin{aligned}
T &= \frac h2\big(y_0 + 2(y_1 + y_2 + y_3 + y_4 + y_5) + y_6\big) &&\text{put the values in} \\
&= 5\big(0 + 2(4 + 7 + 9 + 8 + 5) + 0\big) &&\text{add} \\
&= 5 \times 66 &&\text{multiply} \\
&= \mathbf{330 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**(ii)** 6 is an even number of strips, so Simpson's rule works.

$$\begin{aligned}
S &= \frac h3\big(y_0 + 4(y_1 + y_3 + y_5) + 2(y_2 + y_4) + y_6\big) &&\text{put the values in} \\
&= \frac{10}{3}\big(0 + 4(18) + 2(15) + 0\big) &&\text{add} \\
&= \frac{10}{3} \times 102 &&\text{multiply} \\
&= \mathbf{340 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**(iii)** **Too small.** The trapezium rule joins the points with straight lines, and under a hill those lines pass below the curve (1 mark).

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/01-riemann-sums|Riemann Sums]], [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/02-quadrature-rules-1|Simpson's Rule and Gaussian Quadrature]].

</details>

### (c) Trap an integral
<!-- q: open id="fe90edb9" marks="4" -->

Without integrating, show that $\displaystyle\int_1^2 \frac{10}{1 + x^2}\,dx$ is between 2 and 5. (4 marks)

<details><summary>Solution</summary>

As $x$ grows, the bottom grows, so the curve only goes down. Its highest point is at the start, and its lowest is at the end:

- $M = \dfrac{10}{1 + 1} = 5$ (1 mark).
- $m = \dfrac{10}{1 + 4} = 2$ (1 mark).

$$\begin{aligned}
m(b - a) \le \int_a^b f(x)\,dx &\le M(b - a) &&\text{put the values in; } b - a = 1 \\
\mathbf{2} \le \int_1^2 \frac{10}{1 + x^2}\,dx &\le \mathbf{5}
\end{aligned}$$

This earns (2 marks). A computer gives 3.22, which is inside.

**Revise:** [[mathematics/06-calculus/03-calculus-2/07-mean-value-theorems-for-integrals|Mean Value Theorems for Integrals]].

</details>

## Question 6

### (a) Where the formula comes from
<!-- q: open id="b76144c1" marks="5" -->

A rectangle is $b$ wide and $h$ tall. Show by integration that its second moment of area about the flat line through its centre is $\dfrac{bh^3}{12}$. (5 marks)

<details><summary>Solution</summary>

Measure the height $y$ from the centre line. Cut the rectangle into flat strips, each $b$ wide and $dy$ thick. One strip has area $dA = b\,dy$ (1 mark). The strips run from $y = -\dfrac h2$ at the bottom to $y = \dfrac h2$ at the top (1 mark).

$$\begin{aligned}
I &= \int y^2\,dA &&\text{put the strip in} \\
&= \int_{-h/2}^{h/2} by^2\,dy &&\text{integrate} \\
&= b\left[\frac{y^3}{3}\right]_{-h/2}^{h/2} &&\text{put the limits in} \\
&= \frac b3\left(\frac{h^3}{8} + \frac{h^3}{8}\right) &&\text{add, then multiply} \\
&= \mathbf{\frac{bh^3}{12}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[statics/07-moments-of-inertia|Moments of Inertia]].

</details>

### (b) A hollow steel tube
<!-- q: open id="f9e819d5" marks="10" -->

A rectangular steel tube holds up the wall above a door. Its end is 80 mm wide and 120 mm tall on the outside. The hole inside is 60 mm wide and 80 mm tall, exactly in the middle. Find (i) its second moment of area about the flat line through its centre, (ii) its radius of gyration about that line, (iii) its second moment of area about its bottom edge. (10 marks)

<details><summary>Solution</summary>

![A hollow rectangle 80 mm by 120 mm with a hole 60 mm by 80 mm in the middle, and a dashed line through the centre](../../mathematics/images/geg128-m1-tube.svg)

**(i)** Both rectangles have the same centre line, so work out the full rectangle and take the hole away.

$$\begin{aligned}
I_c &= \frac{BH^3}{12} - \frac{bh^3}{12} &&\text{put the values in} \\
&= \frac{80 \times 120^3}{12} - \frac{60 \times 80^3}{12} &&\text{work each one out} \\
&= 11\,520\,000 - 2\,560\,000 &&\text{subtract} \\
&= \mathbf{8\,960\,000 \text{ mm}^4}
\end{aligned}$$

This earns (4 marks).

**(ii)** The steel has area $A = 80 \times 120 - 60 \times 80 = 9600 - 4800 = 4800$ mm² (1 mark).

$$k = \sqrt{\frac{I_c}{A}} = \sqrt{\frac{8\,960\,000}{4800}} = \sqrt{1866.7} = \mathbf{43.2 \text{ mm}}$$

This earns (2 marks).

**(iii)** From the centre to the bottom edge is $d = 60$ mm (1 mark). Use the parallel-axis theorem:

$$\begin{aligned}
I &= I_c + Ad^2 &&\text{put the values in} \\
&= 8\,960\,000 + 4800 \times 3600 &&\text{multiply} \\
&= 8\,960\,000 + 17\,280\,000 &&\text{add} \\
&= \mathbf{26\,240\,000 \text{ mm}^4}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[statics/07-moments-of-inertia|Moments of Inertia]].

</details>

## About this mock exam

We hold no past paper for GEG 128, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Between them, its six questions touch every topic in the course outline. Every number is checked, and every picture drawn, by `scripts/diagrams/geg128_mocks.py`.
