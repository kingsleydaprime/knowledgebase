---
id: f0872671-69e4-42e5-8115-742557a67d96
kind: exam
minutes: 120
choose: 4
---

# GEG 128 Mock Exam 2

This mock covers all of GEG 128: the definite integral, the fundamental theorems, the methods of integration, areas, volumes and lengths, improper integrals, reduction formulae, mean value theorems, numerical integration, and moments of inertia. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) A curved area from rectangles
<!-- q: open id="6b049313" marks="6" -->

Use $n$ thin rectangles of equal width, each as tall as the curve at its right-hand edge, to find $\displaystyle\int_0^1 6x^2\,dx$ from the definition. You may use $1^2 + 2^2 + \cdots + n^2 = \dfrac{n(n + 1)(2n + 1)}{6}$. Check your answer with the fundamental theorem. (6 marks)

<details><summary>Solution</summary>

Each rectangle is $\dfrac1n$ wide (1 mark). The right-hand edge of rectangle number $k$ is at $x = \dfrac kn$, so its height is $\dfrac{6k^2}{n^2}$ (1 mark).

$$\begin{aligned}
\text{total} &= \sum_{k=1}^n \text{height} \times \text{width} &&\text{put them in} \\
&= \sum_{k=1}^n \frac{6k^2}{n^2} \times \frac1n &&\text{take out what doesn't change} \\
&= \frac{6}{n^3}(1^2 + 2^2 + \cdots + n^2) &&\text{use the formula for the sum} \\
&= \frac{6}{n^3} \times \frac{n(n + 1)(2n + 1)}{6} &&\text{cancel, and share out the } n\text{s} \\
&= \left(1 + \frac1n\right)\left(2 + \frac1n\right)
\end{aligned}$$

This earns (2 marks). As $n$ grows without end, $\dfrac1n$ goes to 0, so the integral is $1 \times 2 = \mathbf{2}$ (1 mark).

**Check:** $\displaystyle\int_0^1 6x^2\,dx = \Big[2x^3\Big]_0^1 = 2$ ✓ (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration and Integration by Parts]].

</details>

### (b) Pieces of an integral
<!-- q: open id="8dc35ae4" marks="5" -->

You are told only that $\displaystyle\int_0^5 f(x)\,dx = 12$ and $\displaystyle\int_0^2 f(x)\,dx = 7$. Find (i) $\displaystyle\int_2^5 f(x)\,dx$, (ii) $\displaystyle\int_0^5\big(2f(x) + 3\big)\,dx$, (iii) $\displaystyle\int_5^2 f(x)\,dx$. (5 marks)

<details><summary>Solution</summary>

**(i)** The area from 0 to 5 is the area from 0 to 2 plus the area from 2 to 5. So $\displaystyle\int_2^5 f(x)\,dx = 12 - 7 = \mathbf{5}$ (2 marks).

**(ii)** Split the sum into two integrals. Doubling every height doubles the area, and the 3 adds a rectangle 5 wide and 3 tall:

$$\int_0^5\big(2f(x) + 3\big)\,dx = 2 \times 12 + 3 \times 5 = \mathbf{39}$$

This earns (2 marks).

**(iii)** The limits are the ones in (i), but the other way round. Since $F(2) - F(5)$ is the negative of $F(5) - F(2)$, the sign changes: $\mathbf{-5}$ (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration and Integration by Parts]].

</details>

### (c) The top of an integral
<!-- q: open id="e5c08b5a" marks="4" -->

Let $F(x) = \displaystyle\int_0^x (t^2 - 4t + 3)\,dt$. Without integrating, find the two values of $x$ where $F$ has a turning point, and say which one is the maximum. Then find the value of $F$ there. (4 marks)

<details><summary>Solution</summary>

Differentiating undoes the integral: $F'(x) = x^2 - 4x + 3$ (1 mark). A turning point has slope 0, and $x^2 - 4x + 3 = (x - 1)(x - 3)$, so $\mathbf{x = 1}$ and $\mathbf{x = 3}$ (1 mark).

Just before $x = 1$ the slope is positive (at 0 it is 3). Just after, it is negative (at 2 it is $-1$). Up and then down means that $x = 1$ is the **maximum** (1 mark).

$$F(1) = \left[\frac{t^3}{3} - 2t^2 + 3t\right]_0^1 = \frac13 - 2 + 3 = \mathbf{\frac43}$$

This earns (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/07-mean-value-theorems-for-integrals|Mean Value Theorems for Integrals]].

</details>

## Question 2

### (a) Divide first
<!-- q: open id="fb2e2723" marks="5" -->

Work out $\displaystyle\int_0^1 \frac{2x^2 + 3x + 5}{x + 1}\,dx$. (5 marks)

<details><summary>Solution</summary>

The power on top is bigger than the power at the bottom, so divide first. $2x^2 + 3x + 5$ divided by $x + 1$ is $2x + 1$, with 4 left over:

$$\frac{2x^2 + 3x + 5}{x + 1} = 2x + 1 + \frac{4}{x + 1}$$

This earns (2 marks). Check it: $(2x + 1)(x + 1) + 4 = 2x^2 + 3x + 1 + 4$ ✓.

$$\begin{aligned}
\int_0^1\left(2x + 1 + \frac{4}{x + 1}\right)dx &= \Big[x^2 + x + 4\ln(x + 1)\Big]_0^1 &&\text{put the limits in; } \ln 1 = 0 \\
&= \mathbf{2 + 4\ln 2 \approx 4.773}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/02-partial-fractions|Partial Fractions]].

</details>

### (b) By parts, twice
<!-- q: open id="9dd05ed9" marks="6" -->

Work out $\displaystyle\int_0^{\pi/2} x^2\sin x\,dx$. (6 marks)

<details><summary>Solution</summary>

Choose $u = x^2$, because differentiating brings the power down. So $du = 2x\,dx$, and $dv = \sin x\,dx$ gives $v = -\cos x$ (1 mark).

$$\begin{aligned}
\int u\,dv &= uv - \int v\,du &&\text{put the parts in} \\
\int_0^{\pi/2} x^2\sin x\,dx &= \Big[-x^2\cos x\Big]_0^{\pi/2} + \int_0^{\pi/2} 2x\cos x\,dx &&\text{the bracket is 0 at both ends} \\
&= 2\int_0^{\pi/2} x\cos x\,dx
\end{aligned}$$

This earns (2 marks). There is still an $x$, so do it again, with $u = x$, $du = dx$, $dv = \cos x\,dx$ and $v = \sin x$:

$$\begin{aligned}
2\int_0^{\pi/2} x\cos x\,dx &= 2\left(\Big[x\sin x\Big]_0^{\pi/2} - \int_0^{\pi/2}\sin x\,dx\right) &&\text{put the limits in; integrate } \sin x \\
&= 2\left(\frac{\pi}{2} - 1\right) &&\text{multiply} \\
&= \mathbf{\pi - 2 \approx 1.142}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration and Integration by Parts]].

</details>

### (c) The top is the derivative
<!-- q: open id="a43fb338" marks="4" -->

Work out $\displaystyle\int_0^{\pi/2} \frac{\cos x}{1 + \sin x}\,dx$. (4 marks)

<details><summary>Solution</summary>

The top, $\cos x$, is the derivative of the bottom. So let $u = 1 + \sin x$, which gives $du = \cos x\,dx$ (1 mark). When $x = 0$, $u = 1$. When $x = \dfrac{\pi}{2}$, $u = 2$ (1 mark).

$$\begin{aligned}
\int_0^{\pi/2} \frac{\cos x}{1 + \sin x}\,dx &= \int_1^2 \frac1u\,du &&\text{integrate} \\
&= \Big[\ln u\Big]_1^2 &&\text{put the limits in} \\
&= \mathbf{\ln 2 \approx 0.693}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/04-change-of-variables-and-special-methods|Change of Variables]].

</details>

## Question 3

### (a) A sine swap
<!-- q: open id="b3bdcb7d" marks="5" -->

Use $x = 4\sin\theta$ to work out $\displaystyle\int_0^2 \frac{1}{\sqrt{16 - x^2}}\,dx$. (5 marks)

<details><summary>Solution</summary>

$x = 4\sin\theta$ gives $dx = 4\cos\theta\,d\theta$ (1 mark). The square root becomes

$$\sqrt{16 - 16\sin^2\theta} = \sqrt{16\cos^2\theta} = 4\cos\theta$$

This earns (1 mark). When $x = 0$, $\theta = 0$. When $x = 2$, $\sin\theta = \frac12$, so $\theta = \dfrac{\pi}{6}$ (1 mark).

$$\begin{aligned}
\int_0^2 \frac{1}{\sqrt{16 - x^2}}\,dx &= \int_0^{\pi/6} \frac{4\cos\theta}{4\cos\theta}\,d\theta &&\text{cancel} \\
&= \int_0^{\pi/6} 1\,d\theta &&\text{integrate} \\
&= \mathbf{\frac{\pi}{6}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/04-change-of-variables-and-special-methods|Change of Variables]].

</details>

### (b) The half-angle swap
<!-- q: open id="d86d4f87" marks="5" -->

Use $t = \tan\dfrac x2$ to work out $\displaystyle\int_0^{\pi/2} \frac{1}{1 + \sin x}\,dx$. You may use $\sin x = \dfrac{2t}{1 + t^2}$ and $dx = \dfrac{2}{1 + t^2}\,dt$. (5 marks)

<details><summary>Solution</summary>

Tidy the bottom first:

$$1 + \sin x = 1 + \frac{2t}{1 + t^2} = \frac{1 + t^2 + 2t}{1 + t^2} = \frac{(1 + t)^2}{1 + t^2}$$

This earns (2 marks). When $x = 0$, $t = 0$. When $x = \dfrac{\pi}{2}$, $t = \tan\dfrac{\pi}{4} = 1$ (1 mark).

$$\begin{aligned}
\int_0^{\pi/2} \frac{1}{1 + \sin x}\,dx &= \int_0^1 \frac{1 + t^2}{(1 + t)^2} \cdot \frac{2}{1 + t^2}\,dt &&\text{cancel} \\
&= \int_0^1 2(1 + t)^{-2}\,dt &&\text{integrate} \\
&= \left[-\frac{2}{1 + t}\right]_0^1 &&\text{put the limits in} \\
&= -1 + 2 &&\text{add} \\
&= \mathbf{1}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/04-change-of-variables-and-special-methods|Change of Variables]].

</details>

### (c) Two improper integrals
<!-- q: open id="098e080b" marks="5" -->

Work out each integral, or show that it diverges: (i) $\displaystyle\int_0^\infty xe^{-x^2}\,dx$, (ii) $\displaystyle\int_0^3 \frac{1}{3 - x}\,dx$. (5 marks)

<details><summary>Solution</summary>

**(i)** Let $u = x^2$, so $x\,dx = \frac12\,du$. This gives $\displaystyle\int xe^{-x^2}\,dx = -\frac12e^{-x^2}$ (1 mark).

$$\begin{aligned}
\int_0^\infty xe^{-x^2}\,dx &= \lim_{b \to \infty}\left[-\frac12e^{-x^2}\right]_0^b &&\text{put the limits in} \\
&= \lim_{b \to \infty}\left(\frac12 - \frac12e^{-b^2}\right) &&e^{-b^2} \text{ goes to 0} \\
&= \mathbf{\frac12}
\end{aligned}$$

This earns (2 marks).

**(ii)** The bottom is 0 at $x = 3$, so the curve is endlessly tall there. Stop at $b$, a little before 3:

$$\int_0^b \frac{1}{3 - x}\,dx = \Big[-\ln(3 - x)\Big]_0^b = \ln 3 - \ln(3 - b)$$

This earns (1 mark). As $b$ gets close to 3, $3 - b$ shrinks to 0, and $-\ln(3 - b)$ grows forever. So the integral **diverges** (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/05-improper-integrals|Improper Integrals]].

</details>

## Question 4

### (a) Prove it, then use it
<!-- q: open id="9fb6d9f6" marks="10" -->

Let $I_n = \displaystyle\int_0^{\pi/2}\sin^nx\,dx$. (i) Show that $I_n = \dfrac{n - 1}{n}I_{n-2}$ for $n \ge 2$. (ii) Use it to work out $\displaystyle\int_0^{\pi/2}\sin^4x\cos^2x\,dx$. (10 marks)

<details><summary>Solution</summary>

**(i)** Take one sine away from the others: $\sin^nx = \sin^{n-1}x \cdot \sin x$. Now use parts:

- $u = \sin^{n-1}x$, so $du = (n - 1)\sin^{n-2}x\cos x\,dx$ (1 mark).
- $dv = \sin x\,dx$, so $v = -\cos x$ (1 mark).

$$\begin{aligned}
\int u\,dv &= uv - \int v\,du &&\text{put the parts in} \\
I_n &= \Big[-\sin^{n-1}x\cos x\Big]_0^{\pi/2} + (n - 1)\int_0^{\pi/2}\sin^{n-2}x\cos^2x\,dx &&\text{the bracket is 0 at both ends} \\
&= (n - 1)\int_0^{\pi/2}\sin^{n-2}x\cos^2x\,dx &&\text{use } \cos^2x = 1 - \sin^2x \\
&= (n - 1)\int_0^{\pi/2}(\sin^{n-2}x - \sin^nx)\,dx &&\text{name the two integrals} \\
&= (n - 1)(I_{n-2} - I_n)
\end{aligned}$$

This earns (3 marks). $I_n$ is on both sides, so collect it:

$$\begin{aligned}
I_n + (n - 1)I_n &= (n - 1)I_{n-2} &&\text{add the left side} \\
nI_n &= (n - 1)I_{n-2} &&\text{divide both sides by } n \\
I_n &= \frac{n - 1}{n}I_{n-2}
\end{aligned}$$

This earns (1 mark).

**(ii)** Swap the $\cos^2x$ for $1 - \sin^2x$:

$$\int_0^{\pi/2}\sin^4x(1 - \sin^2x)\,dx = I_4 - I_6$$

This earns (1 mark). Start from $I_0 = \displaystyle\int_0^{\pi/2}1\,dx = \frac{\pi}{2}$ and climb:

- $I_4 = \dfrac34 \cdot \dfrac12 \cdot \dfrac{\pi}{2} = \dfrac{3\pi}{16}$ (1 mark).
- $I_6 = \dfrac56 \cdot I_4 = \dfrac{5\pi}{32}$ (1 mark).

$$I_4 - I_6 = \frac{6\pi}{32} - \frac{5\pi}{32} = \mathbf{\frac{\pi}{32}}$$

This earns (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/06-reduction-formulae|Reduction Formulae]].

</details>

### (b) A weighted average
<!-- q: open id="21e7d09f" marks="5" -->

(i) Find the number $c$ in $[0, 2]$ such that $\displaystyle\int_0^2 f(x)g(x)\,dx = f(c)\int_0^2 g(x)\,dx$, where $f(x) = x^2$ and the weight is $g(x) = x$. (ii) The plain average of $x^2$ on $[0, 2]$ is $\frac43$. Why is the weighted average, $f(c)$, bigger? (5 marks)

<details><summary>Solution</summary>

**(i)** The left side is $\displaystyle\int_0^2 x^2 \cdot x\,dx = \left[\frac{x^4}{4}\right]_0^2 = 4$ (1 mark). On the right, $\displaystyle\int_0^2 x\,dx = \left[\frac{x^2}{2}\right]_0^2 = 2$ (1 mark).

$$\begin{aligned}
4 &= f(c) \times 2 &&\text{divide both sides by 2} \\
f(c) &= 2 &&f(c) = c^2 \text{; take the square root} \\
c &= \mathbf{\sqrt2 \approx 1.414}
\end{aligned}$$

This earns (2 marks). The other root, $-\sqrt2$, is outside the stretch.

**(ii)** The weight $x$ is bigger on the right, which is where $x^2$ is also bigger. So **the big values count more**, and they pull the average up from $\frac43$ to 2 (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/07-mean-value-theorems-for-integrals|Mean Value Theorems for Integrals]].

</details>

## Question 5

### (a) Two leaves
<!-- q: open id="002732f1" marks="5" -->

Find the total area enclosed by the curve $y = x^3$ and the line $y = 4x$. (5 marks)

<details><summary>Solution</summary>

They meet where $x^3 = 4x$. So $x(x^2 - 4) = 0$, which gives $x = -2$, $0$ and $2$ (2 marks).

There are two pieces, one on each side of 0, and they are the same size. From 0 to 2 the line is on top (try $x = 1$: 4 against 1). So work out one piece and double it (1 mark).

$$\begin{aligned}
A &= 2\int_0^2(4x - x^3)\,dx &&\text{integrate} \\
&= 2\left[2x^2 - \frac{x^4}{4}\right]_0^2 &&\text{put the limits in} \\
&= 2(8 - 4) &&\text{multiply} \\
&= \mathbf{8}
\end{aligned}$$

This earns (2 marks). If you integrate straight from $-2$ to 2, you get 0, because the two pieces cancel.

![The curve y = x³ and the line y = 4x, meeting at x = −2, 0 and 2, with two equal pieces shaded between them](../../mathematics/images/geg128-m2-leaves.svg)

**Revise:** [[mathematics/06-calculus/03-calculus-2/03-applications|Applications of Integration]].

</details>

### (b) A ring-shaped cake
<!-- q: open id="b18f8532" marks="5" -->

The region between $y = 4x - x^2$ and the $x$-axis is spun round the **$y$-axis**, which makes the shape of a ring-shaped cake. Find its volume with cylindrical shells. (5 marks)

<details><summary>Solution</summary>

The curve meets the $x$-axis where $x(4 - x) = 0$, so the region runs from $x = 0$ to $x = 4$ (1 mark). A shell is a thin tube. Cut it open and lay it flat: it is $2\pi x$ long, $y$ tall and $dx$ thick (1 mark).

$$\begin{aligned}
V &= 2\pi\int_a^b xy\,dx &&\text{put the curve in} \\
&= 2\pi\int_0^4(4x^2 - x^3)\,dx &&\text{integrate} \\
&= 2\pi\left[\frac{4x^3}{3} - \frac{x^4}{4}\right]_0^4 &&\text{put the limits in} \\
&= 2\pi\left(\frac{256}{3} - 64\right) &&\text{subtract, then multiply} \\
&= \mathbf{\frac{128\pi}{3} \approx 134.0}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/03-applications|Applications of Integration]].

</details>

### (c) A hanging rope
<!-- q: open id="1be5cfb9" marks="5" -->

A rope hangs between two poles in the shape $y = \frac12(e^x + e^{-x})$, where $x$ and $y$ are in metres. The poles are at $x = -\ln 3$ and $x = \ln 3$. Find the length of the rope. (Hint: $1 + \left(\dfrac{dy}{dx}\right)^2$ is a perfect square.) (5 marks)

<details><summary>Solution</summary>

$\dfrac{dy}{dx} = \frac12(e^x - e^{-x})$ (1 mark). Square it and add 1:

$$1 + \frac14(e^{2x} - 2 + e^{-2x}) = \frac14(e^{2x} + 2 + e^{-2x}) = \left(\frac12(e^x + e^{-x})\right)^2$$

This earns (2 marks). The two halves of the rope are the same, so work out the right half and double it.

$$\begin{aligned}
s &= 2\int_0^{\ln 3} \sqrt{1 + \left(\tfrac{dy}{dx}\right)^2}\,dx &&\text{put the square in; the root undoes it} \\
&= 2\int_0^{\ln 3} \frac12(e^x + e^{-x})\,dx &&\text{integrate} \\
&= \Big[e^x - e^{-x}\Big]_0^{\ln 3} &&\text{put the limits in; } e^{\ln 3} = 3 \\
&= 3 - \frac13 &&\text{subtract} \\
&= \mathbf{\frac83 \approx 2.67 \text{ m}}
\end{aligned}$$

This earns (2 marks). It makes sense: the poles are $2\ln 3 \approx 2.20$ m apart, and a rope that hangs down must be longer than that.

![A rope hanging between two poles at x = −1.10 and x = 1.10, lowest at height 1 in the middle](../../mathematics/images/geg128-m2-rope.svg)

**Revise:** [[mathematics/06-calculus/03-calculus-2/03-applications|Applications of Integration]].

</details>

## Question 6

### (a) Two looks, two answers
<!-- q: open id="3c425bb8" marks="6" -->

You may look at the curve $y = e^x$ in only two places. Estimate $\displaystyle\int_0^1 e^x\,dx$ with (i) the trapezium rule with one strip, (ii) two-point Gauss, which looks at $x = \dfrac{a + b}{2} \pm \dfrac{b - a}{2} \times 0.57735$. (iii) The true value is $e - 1 = 1.7183$. Find both errors, and say why Gauss does better. Use 4 decimal places. (6 marks)

<details><summary>Solution</summary>

**(i)** One strip has width $h = 1$, and its two edges are at 0 and 1:

$$T = \frac h2(y_0 + y_1) = \frac12(1 + 2.7183) = \mathbf{1.8591}$$

This earns (2 marks).

**(ii)** The middle is 0.5, so Gauss looks at $x = 0.5 \pm 0.5 \times 0.57735$, which is $0.21132$ and $0.78868$ (1 mark). Both looks count the same:

$$\begin{aligned}
G &= \frac{b - a}{2}\big(f(x_1) + f(x_2)\big) &&\text{put the values in} \\
&= \frac12(1.2353 + 2.2005) &&\text{add, then halve} \\
&= \mathbf{1.7179}
\end{aligned}$$

This earns (1 mark).

**(iii)** The errors are $1.8591 - 1.7183 = \mathbf{0.1408}$ and $1.7183 - 1.7179 = \mathbf{0.0004}$ (1 mark). The trapezium rule must look at the two ends. Gauss **chooses the best places to look**, inside the strip, so its mistakes nearly cancel (1 mark).

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/01-riemann-sums|Riemann Sums]], [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/02-quadrature-rules-1|Simpson's Rule and Gaussian Quadrature]].

</details>

### (b) A triangular roof end
<!-- q: open id="13f047fb" marks="6" -->

The end of a small wooden roof is a triangle with a base of 120 mm and a height of 90 mm. (i) Find its second moment of area about the flat line through its centroid, using $I_c = \dfrac{bh^3}{36}$. (ii) Use the parallel-axis theorem to find it about the base, and check that it agrees with $\dfrac{bh^3}{12}$. (iii) Find the radius of gyration about the centroid line. (6 marks)

<details><summary>Solution</summary>

![A triangle with base 120 mm and height 90 mm, and a dashed line through its centroid, 30 mm above the base](../../mathematics/images/geg128-m2-triangle.svg)

**(i)**

$$I_c = \frac{bh^3}{36} = \frac{120 \times 90^3}{36} = \mathbf{2\,430\,000 \text{ mm}^4}$$

This earns (1 mark).

**(ii)** The area is $A = \frac12 \times 120 \times 90 = 5400$ mm². The centroid of a triangle is one third of the way up, so $d = 30$ mm (1 mark).

$$\begin{aligned}
I &= I_c + Ad^2 &&\text{put the values in} \\
&= 2\,430\,000 + 5400 \times 900 &&\text{multiply, then add} \\
&= \mathbf{7\,290\,000 \text{ mm}^4}
\end{aligned}$$

This earns (2 marks). **Check:** $\dfrac{120 \times 90^3}{12} = 7\,290\,000$ ✓ (1 mark).

**(iii)**

$$k = \sqrt{\frac{I_c}{A}} = \sqrt{\frac{2\,430\,000}{5400}} = \sqrt{450} = \mathbf{21.2 \text{ mm}}$$

This earns (1 mark).

**Revise:** [[statics/07-moments-of-inertia|Moments of Inertia]].

</details>

### (c) A gate bar
<!-- q: open id="1c744d23" marks="3" -->

A thin bar has a mass of 4 kg and is 1.5 m long. It swings about one end, like the bar across a car park. Find its moment of inertia about that end, using $I = \dfrac{ML^2}{3}$, and its radius of gyration. (3 marks)

<details><summary>Solution</summary>

$$I = \frac{ML^2}{3} = \frac{4 \times 1.5^2}{3} = \frac{9}{3} = \mathbf{3 \text{ kg m}^2}$$

This earns (1 mark). For a mass, the radius of gyration uses $M$ in place of the area:

$$k = \sqrt{\frac IM} = \sqrt{\frac34} = \mathbf{0.866 \text{ m}}$$

This earns (2 marks). So the bar is as hard to turn as one 4 kg lump held 0.866 m from the hinge.

**Revise:** [[statics/07-moments-of-inertia|Moments of Inertia]].

</details>

## About this mock exam

We hold no past paper for GEG 128, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Between them, its six questions touch every topic in the course outline. Every number is checked, and every picture drawn, by `scripts/diagrams/geg128_mocks.py`.
