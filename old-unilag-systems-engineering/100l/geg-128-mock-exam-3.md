---
id: 145ddce2-7503-496a-972f-9dd697891635
kind: exam
minutes: 120
choose: 4
---

# GEG 128 Mock Exam 3

This mock covers all of GEG 128: the definite integral, the fundamental theorems, the methods of integration, areas, volumes and lengths, improper integrals, reduction formulae, mean value theorems, numerical integration, and moments of inertia. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Too big and too small
<!-- q: open id="858b162c" marks="6" -->

Estimate $\displaystyle\int_0^4(16 - x^2)\,dx$ with 4 rectangles of equal width, using (i) the height at each left-hand edge, (ii) the height at each right-hand edge. (iii) Find the exact value. (iv) What happens to the two estimates as you use more and more rectangles? (6 marks)

<details><summary>Solution</summary>

Each rectangle is 1 wide. The heights at $x = 0, 1, 2, 3, 4$ are 16, 15, 12, 7 and 0 (1 mark).

**(i)** Left-hand edges: $1 \times (16 + 15 + 12 + 7) = \mathbf{50}$ (1 mark).

**(ii)** Right-hand edges: $1 \times (15 + 12 + 7 + 0) = \mathbf{34}$ (1 mark).

**(iii)**

$$\int_0^4(16 - x^2)\,dx = \left[16x - \frac{x^3}{3}\right]_0^4 = 64 - \frac{64}{3} = \mathbf{\frac{128}{3} \approx 42.67}$$

This earns (2 marks).

**(iv)** The curve goes down, so the left-hand rectangles stick out above it and the right-hand ones stay below it. With more rectangles, **both close in on 42.67**. That shared number is what the definite integral means (1 mark).

![Two pictures of y = 16 − x² from 0 to 4. On the left, 4 rectangles that stick out above the curve, total 50. On the right, rectangles that stay below it, total 34](../../mathematics/images/geg128-m3-sums.svg)

**Revise:** [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration and Integration by Parts]], [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/01-riemann-sums|Riemann Sums]].

</details>

### (b) An integral is not always an area
<!-- q: open id="00938876" marks="5" -->

Work out (i) $\displaystyle\int_0^3(2x - 4)\,dx$, (ii) $\displaystyle\int_0^3|2x - 4|\,dx$. Why are the two answers different? (5 marks)

<details><summary>Solution</summary>

**(i)** $\displaystyle\int_0^3(2x - 4)\,dx = \Big[x^2 - 4x\Big]_0^3 = 9 - 12 = \mathbf{-3}$ (2 marks).

**(ii)** The two bars mean "make it positive". $2x - 4$ is 0 at $x = 2$: it is negative before, and positive after. So split the integral there, and change the sign of the first part:

$$\begin{aligned}
\int_0^3|2x - 4|\,dx &= \int_0^2(4 - 2x)\,dx + \int_2^3(2x - 4)\,dx &&\text{integrate each one} \\
&= \Big[4x - x^2\Big]_0^2 + \Big[x^2 - 4x\Big]_2^3 &&\text{put the limits in} \\
&= 4 + \big(-3 - (-4)\big) &&\text{add} \\
&= \mathbf{5}
\end{aligned}$$

This earns (2 marks). In (i), the 4 below the axis counts as $-4$, and $-4 + 1 = -3$. In (ii), **both parts count as positive**, and $4 + 1 = 5$ (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration and Integration by Parts]].

</details>

### (c) Find the hidden function
<!-- q: open id="e62b6697" marks="4" -->

For every $x$, $\displaystyle\int_0^x f(t)\,dt = x^3 + 2x$. Find $f(x)$, and then find $\displaystyle\int_1^2 f(x)\,dx$. (4 marks)

<details><summary>Solution</summary>

Differentiate both sides. On the left, differentiating undoes the integral, so $\mathbf{f(x) = 3x^2 + 2}$ (2 marks).

You already have an antiderivative, $x^3 + 2x$, so put the limits into it:

$$\int_1^2 f(x)\,dx = \Big[x^3 + 2x\Big]_1^2 = 12 - 3 = \mathbf{9}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration and Integration by Parts]], [[mathematics/06-calculus/03-calculus-2/07-mean-value-theorems-for-integrals|Mean Value Theorems for Integrals]].

</details>

## Question 2

### (a) A bottom that won't factorise
<!-- q: open id="a791649f" marks="7" -->

Find $\displaystyle\int \frac{3x^2 + 2x + 3}{(x + 1)(x^2 + 1)}\,dx$. (7 marks)

<details><summary>Solution</summary>

$x^2 + 1$ has no real roots, so it can't be split. A bottom like that needs $Bx + C$ on top:

$$\frac{3x^2 + 2x + 3}{(x + 1)(x^2 + 1)} = \frac{A}{x + 1} + \frac{Bx + C}{x^2 + 1}$$

This earns (1 mark). Multiply both sides by the whole bottom: $3x^2 + 2x + 3 = A(x^2 + 1) + (Bx + C)(x + 1)$ (1 mark).

- Put $x = -1$: $4 = 2A$, so $A = 2$ (1 mark).
- Compare the $x^2$ terms: $3 = A + B$, so $B = 1$ (1 mark).
- Put $x = 0$: $3 = A + C$, so $C = 1$ (1 mark).

Split the second fraction in two, so each part is one you know:

$$\int\left(\frac{2}{x + 1} + \frac{x}{x^2 + 1} + \frac{1}{x^2 + 1}\right)dx = \mathbf{2\ln|x + 1| + \tfrac12\ln(x^2 + 1) + \tan^{-1}x + C}$$

This earns (2 marks). For the middle one, the top is half the derivative of the bottom.

**Revise:** [[mathematics/06-calculus/03-calculus-2/02-partial-fractions|Partial Fractions]], [[mathematics/06-calculus/03-calculus-2/04-change-of-variables-and-special-methods|Change of Variables]].

</details>

### (b) Only one thing to integrate
<!-- q: open id="fa39b4f1" marks="4" -->

Work out $\displaystyle\int_0^1 \tan^{-1}x\,dx$. (Hint: use parts, with $u = \tan^{-1}x$ and $dv = dx$. The derivative of $\tan^{-1}x$ is $\dfrac{1}{1 + x^2}$.) (4 marks)

<details><summary>Solution</summary>

$u = \tan^{-1}x$ gives $du = \dfrac{1}{1 + x^2}\,dx$, and $dv = dx$ gives $v = x$ (1 mark).

$$\begin{aligned}
\int u\,dv &= uv - \int v\,du &&\text{put the parts in} \\
\int_0^1 \tan^{-1}x\,dx &= \Big[x\tan^{-1}x\Big]_0^1 - \int_0^1 \frac{x}{1 + x^2}\,dx &&\tan^{-1}1 = \tfrac{\pi}{4} \text{; integrate} \\
&= \frac{\pi}{4} - \left[\frac12\ln(1 + x^2)\right]_0^1 &&\text{put the limits in} \\
&= \mathbf{\frac{\pi}{4} - \frac12\ln 2 \approx 0.439}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration and Integration by Parts]].

</details>

### (c) An exponential at the bottom
<!-- q: open id="084f70c7" marks="4" -->

Work out $\displaystyle\int_0^{\ln 3} \frac{e^x}{1 + e^x}\,dx$. (4 marks)

<details><summary>Solution</summary>

Let $u = 1 + e^x$, so $du = e^x\,dx$ (1 mark). When $x = 0$, $u = 1 + 1 = 2$. When $x = \ln 3$, $u = 1 + 3 = 4$ (1 mark).

$$\begin{aligned}
\int_0^{\ln 3} \frac{e^x}{1 + e^x}\,dx &= \int_2^4 \frac1u\,du &&\text{integrate} \\
&= \ln 4 - \ln 2 &&\text{subtracting logs divides} \\
&= \mathbf{\ln 2 \approx 0.693}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/04-change-of-variables-and-special-methods|Change of Variables]].

</details>

## Question 3

### (a) A root inside a bracket
<!-- q: open id="b66fb793" marks="4" -->

Work out $\displaystyle\int_1^4 \frac{1}{\sqrt{x}(1 + \sqrt{x})}\,dx$. (4 marks)

<details><summary>Solution</summary>

Let $u = 1 + \sqrt{x}$. Then $du = \dfrac{1}{2\sqrt{x}}\,dx$, so $\dfrac{1}{\sqrt{x}}\,dx = 2\,du$ (1 mark). When $x = 1$, $u = 2$. When $x = 4$, $u = 3$ (1 mark).

$$\begin{aligned}
\int_1^4 \frac{1}{\sqrt{x}(1 + \sqrt{x})}\,dx &= \int_2^3 \frac2u\,du &&\text{integrate} \\
&= \Big[2\ln u\Big]_2^3 &&\text{put the limits in} \\
&= \mathbf{2\ln\frac32 \approx 0.811}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/04-change-of-variables-and-special-methods|Change of Variables]].

</details>

### (b) The endless trumpet
<!-- q: open id="befc6a8c" marks="6" -->

The curve $y = \dfrac1x$, from $x = 1$ to infinity, is spun round the $x$-axis. It makes a trumpet that never ends. (i) Show that its volume is finite, and find it. (ii) Show that the flat area under the curve is **not** finite. (6 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
V &= \pi\int_a^b y^2\,dx &&\text{put the curve in} \\
&= \lim_{b \to \infty}\pi\int_1^b x^{-2}\,dx &&\text{integrate} \\
&= \lim_{b \to \infty}\pi\left[-\frac1x\right]_1^b &&\text{put the limits in} \\
&= \lim_{b \to \infty}\pi\left(1 - \frac1b\right) &&\tfrac1b \text{ goes to 0} \\
&= \mathbf{\pi}
\end{aligned}$$

Setting it up earns (1 mark), and the answer earns (2 marks).

**(ii)** $\displaystyle\int_1^b \frac1x\,dx = \Big[\ln x\Big]_1^b = \ln b$ (1 mark). As $b$ grows, $\ln b$ grows forever, so the area **diverges** (1 mark).

Squaring makes the difference: when $x$ is big, $\dfrac{1}{x^2}$ shrinks much faster than $\dfrac1x$ (1 mark).

![A trumpet shape round the x-axis that gets thinner and thinner as x grows, with a volume of π](../../mathematics/images/geg128-m3-trumpet.svg)

**Revise:** [[mathematics/06-calculus/03-calculus-2/05-improper-integrals|Improper Integrals]], [[mathematics/06-calculus/03-calculus-2/03-applications|Applications of Integration]].

</details>

### (c) Compare, then work it out
<!-- q: open id="5adc6ffd" marks="5" -->

(i) Without integrating $\dfrac{1}{x^3 + x}$, show that $\displaystyle\int_1^\infty \frac{1}{x^3 + x}\,dx$ converges. (ii) Use $\dfrac{1}{x^3 + x} = \dfrac1x - \dfrac{x}{x^2 + 1}$ to find its value. (5 marks)

<details><summary>Solution</summary>

**(i)** For $x \ge 1$, $x^3 + x$ is bigger than $x^3$. A bigger bottom makes a smaller fraction, so $0 < \dfrac{1}{x^3 + x} < \dfrac{1}{x^3}$ (1 mark). The area under $\dfrac{1}{x^3}$ from 1 onwards is finite, because the power 3 is more than 1. Our area is smaller, so it **converges** (1 mark).

**(ii)**

$$\begin{aligned}
\int_1^b\left(\frac1x - \frac{x}{x^2 + 1}\right)dx &= \left[\ln x - \frac12\ln(x^2 + 1)\right]_1^b &&\text{join the logs} \\
&= \left[\frac12\ln\frac{x^2}{x^2 + 1}\right]_1^b &&\text{put the limits in} \\
&= \frac12\ln\frac{b^2}{b^2 + 1} - \frac12\ln\frac12
\end{aligned}$$

This earns (2 marks). As $b$ grows, $\dfrac{b^2}{b^2 + 1}$ goes to 1, and $\ln 1 = 0$. And $-\ln\frac12 = \ln 2$, so the value is $\mathbf{\frac12\ln 2 \approx 0.347}$ (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/05-improper-integrals|Improper Integrals]], [[mathematics/06-calculus/03-calculus-2/02-partial-fractions|Partial Fractions]].

</details>

## Question 4

### (a) Powers of a logarithm
<!-- q: open id="01e8b227" marks="8" -->

Let $J_n = \displaystyle\int_1^e x(\ln x)^n\,dx$. Show that $J_n = \dfrac{e^2}{2} - \dfrac n2J_{n-1}$ for $n \ge 1$, and use it to find $J_2$. (8 marks)

<details><summary>Solution</summary>

Use parts. Choose $u = (\ln x)^n$, so the power goes down by 1.

- $u = (\ln x)^n$, so $du = \dfrac{n(\ln x)^{n-1}}{x}\,dx$ (1 mark).
- $dv = x\,dx$, so $v = \dfrac{x^2}{2}$ (1 mark).

$$\begin{aligned}
\int u\,dv &= uv - \int v\,du &&\text{put the parts in} \\
J_n &= \left[\frac{x^2}{2}(\ln x)^n\right]_1^e - \int_1^e \frac{x^2}{2} \cdot \frac{n(\ln x)^{n-1}}{x}\,dx &&\text{use } \ln e = 1,\ \ln 1 = 0 \text{; cancel an } x \\
&= \frac{e^2}{2} - \frac n2\int_1^e x(\ln x)^{n-1}\,dx &&\text{the last integral is } J_{n-1} \\
&= \frac{e^2}{2} - \frac n2J_{n-1}
\end{aligned}$$

This earns (2 marks). Now start at the bottom step and climb:

- $J_0 = \displaystyle\int_1^e x\,dx = \frac{e^2 - 1}{2}$ (1 mark).
- $J_1 = \dfrac{e^2}{2} - \dfrac12J_0 = \dfrac{e^2}{2} - \dfrac{e^2 - 1}{4} = \dfrac{e^2 + 1}{4}$ (1 mark).
- $J_2 = \dfrac{e^2}{2} - \dfrac22J_1 = \dfrac{e^2}{2} - \dfrac{e^2 + 1}{4} = \mathbf{\dfrac{e^2 - 1}{4} \approx 1.597}$ (2 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/06-reduction-formulae|Reduction Formulae]].

</details>

### (b) Down the stairs
<!-- q: open id="9dc3b1ae" marks="3" -->

You may use $I_n = \dfrac{n - 1}{n}I_{n-2}$ for $I_n = \displaystyle\int_0^{\pi/2}\sin^nx\,dx$. Find $\displaystyle\int_0^{\pi/2}\sin^{11}x\,dx$ and $\displaystyle\int_0^{\pi}\sin^4x\,dx$. (Careful with the second top limit.) (3 marks)

<details><summary>Solution</summary>

11 is odd, so we land on $I_1 = 1$:

$$I_{11} = \frac{10}{11} \cdot \frac89 \cdot \frac67 \cdot \frac45 \cdot \frac23 \cdot 1 = \mathbf{\frac{256}{693}}$$

This earns (1 mark). For the second one, 4 is even, so $I_4 = \dfrac34 \cdot \dfrac12 \cdot \dfrac{\pi}{2} = \dfrac{3\pi}{16}$ (1 mark). From 0 to $\pi$, the sine curve is two matching halves, so double it: $2 \times \dfrac{3\pi}{16} = \mathbf{\dfrac{3\pi}{8}}$ (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/06-reduction-formulae|Reduction Formulae]].

</details>

### (c) The promised point
<!-- q: open id="dcb14638" marks="4" -->

Find the average value of $f(x) = \sqrt{x}$ on $[0, 9]$, and the number $c$ that the mean value theorem for integrals promises. Why is the theorem allowed here? (4 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
\bar{f} &= \frac{1}{b - a}\int_a^b f(x)\,dx &&\text{put the values in} \\
&= \frac19\int_0^9 x^{1/2}\,dx &&\text{integrate} \\
&= \frac19\left[\frac23x^{3/2}\right]_0^9 &&\text{put the limits in; } 9^{3/2} = 27 \\
&= \frac19 \times 18 &&\text{multiply} \\
&= \mathbf{2}
\end{aligned}$$

This earns (2 marks). Then $\sqrt{c} = 2$, so $\mathbf{c = 4}$, which is between 0 and 9 ✓ (1 mark). The theorem is allowed because $\sqrt{x}$ is **continuous** on $[0, 9]$: you can draw it without lifting your pen (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/07-mean-value-theorems-for-integrals|Mean Value Theorems for Integrals]].

</details>

## Question 5

### (a) A root and a line
<!-- q: open id="f92a25d4" marks="5" -->

Find the area between $y = \sqrt{x}$ and $y = \dfrac x2$. (5 marks)

<details><summary>Solution</summary>

They meet where $\sqrt{x} = \dfrac x2$. Square both sides: $x = \dfrac{x^2}{4}$, so $x^2 - 4x = 0$, which gives $x = 0$ and $x = 4$ (2 marks). Between them $\sqrt{x}$ is on top (try $x = 1$: 1 against $\frac12$).

$$\begin{aligned}
A &= \int_a^b(\text{top} - \text{bottom})\,dx &&\text{put them in} \\
&= \int_0^4\left(x^{1/2} - \frac x2\right)dx &&\text{integrate} \\
&= \left[\frac23x^{3/2} - \frac{x^2}{4}\right]_0^4 &&\text{put the limits in} \\
&= \frac{16}{3} - 4 &&\text{subtract} \\
&= \mathbf{\frac43}
\end{aligned}$$

This earns (3 marks).

![The curve y = √x and the line y = x/2, meeting at (0, 0) and (4, 2), with the area between them shaded](../../mathematics/images/geg128-m3-area.svg)

**Revise:** [[mathematics/06-calculus/03-calculus-2/03-applications|Applications of Integration]].

</details>

### (b) A bowl with a cone cut out
<!-- q: open id="bbc59d91" marks="5" -->

The region in part (a) is between $y = \sqrt{x}$ and $y = \dfrac x2$, from $x = 0$ to $x = 4$. Spin it round the $x$-axis, and find the volume. (Hint: take the inside solid away from the outside one.) (5 marks)

<details><summary>Solution</summary>

**The outside solid** comes from $y = \sqrt{x}$:

$$V_1 = \pi\int_0^4 y^2\,dx = \pi\int_0^4 x\,dx = \pi\left[\frac{x^2}{2}\right]_0^4 = 8\pi$$

This earns (2 marks). **The inside solid** comes from $y = \dfrac x2$:

$$V_2 = \pi\int_0^4 \frac{x^2}{4}\,dx = \pi\left[\frac{x^3}{12}\right]_0^4 = \frac{16\pi}{3}$$

This earns (2 marks). It is a cone with radius 2 and height 4, and $\frac13\pi r^2h = \dfrac{16\pi}{3}$ too ✓.

$$V = V_1 - V_2 = 8\pi - \frac{16\pi}{3} = \mathbf{\frac{8\pi}{3} \approx 8.38}$$

This earns (1 mark). Don't square the difference, $\left(\sqrt{x} - \dfrac x2\right)^2$. That is a different solid.

**Revise:** [[mathematics/06-calculus/03-calculus-2/03-applications|Applications of Integration]].

</details>

### (c) The length of a curve
<!-- q: open id="024d4826" marks="5" -->

Find the length of $y = \dfrac{x^3}{6} + \dfrac{1}{2x}$ from $x = 1$ to $x = 2$. (Hint: $1 + \left(\dfrac{dy}{dx}\right)^2$ is a perfect square.) (5 marks)

<details><summary>Solution</summary>

$\dfrac{dy}{dx} = \dfrac{x^2}{2} - \dfrac{1}{2x^2}$ (1 mark). Square it and add 1:

$$1 + \frac{x^4}{4} - \frac12 + \frac{1}{4x^4} = \frac{x^4}{4} + \frac12 + \frac{1}{4x^4} = \left(\frac{x^2}{2} + \frac{1}{2x^2}\right)^2$$

This earns (2 marks).

$$\begin{aligned}
s &= \int_a^b \sqrt{1 + \left(\tfrac{dy}{dx}\right)^2}\,dx &&\text{put the square in; the root undoes it} \\
&= \int_1^2\left(\frac{x^2}{2} + \frac{1}{2x^2}\right)dx &&\text{integrate} \\
&= \left[\frac{x^3}{6} - \frac{1}{2x}\right]_1^2 &&\text{put the limits in} \\
&= \left(\frac43 - \frac14\right) - \left(\frac16 - \frac12\right) &&\text{subtract} \\
&= \mathbf{\frac{17}{12} \approx 1.417}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/03-applications|Applications of Integration]].

</details>

## Question 6

### (a) No formula will do
<!-- q: open id="43102287" marks="6" -->

$\sin(x^2)$ has no antiderivative that you can write with ordinary functions. Estimate $\displaystyle\int_0^1 \sin(x^2)\,dx$ with 4 strips, using (i) the trapezium rule, (ii) Simpson's rule. (iii) The true value is 0.3103. Find the percentage error of each. Use 4 decimal places in (i) and (ii). (6 marks)

| $x$ | 0 | 0.25 | 0.5 | 0.75 | 1 |
|---|---|---|---|---|---|
| $\sin(x^2)$ | 0 | 0.0625 | 0.2474 | 0.5333 | 0.8415 |

<details><summary>Solution</summary>

The width of a strip is $h = 0.25$. (The angles are in radians.)

**(i)**

$$\begin{aligned}
T &= \frac h2(y_0 + 2y_1 + 2y_2 + 2y_3 + y_4) &&\text{put the values in} \\
&= 0.125(0 + 0.1250 + 0.4948 + 1.0666 + 0.8415) &&\text{add} \\
&= 0.125 \times 2.5279 &&\text{multiply} \\
&= \mathbf{0.3160}
\end{aligned}$$

This earns (2 marks).

**(ii)**

$$\begin{aligned}
S &= \frac h3(y_0 + 4y_1 + 2y_2 + 4y_3 + y_4) &&\text{put the values in} \\
&= \frac{0.25}{3}(0 + 0.2500 + 0.4948 + 2.1332 + 0.8415) &&\text{add} \\
&= \frac{0.25}{3} \times 3.7195 &&\text{multiply} \\
&= \mathbf{0.3100}
\end{aligned}$$

This earns (2 marks).

**(iii)** Divide each error by the true value:

- Trapezium: $\dfrac{0.3160 - 0.3103}{0.3103} \times 100 = \mathbf{1.8\%}$ (1 mark).
- Simpson: $\dfrac{0.3103 - 0.3100}{0.3103} \times 100 = \mathbf{0.1\%}$ (1 mark).

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/01-riemann-sums|Riemann Sums]], [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/02-quadrature-rules-1|Simpson's Rule and Gaussian Quadrature]].

</details>

### (b) A gutter
<!-- q: open id="8888dc42" marks="9" -->

A roof gutter is shaped like a U. Its floor is 10 cm wide and 2 cm thick. On top of the floor stand two walls, each 1 cm wide and 10 cm tall, one at each end. Find (i) the height of its centroid above the bottom, (ii) its second moment of area about the flat line through the centroid, (iii) its radius of gyration about that line. (9 marks)

<details><summary>Solution</summary>

![A U-shape: a floor 10 cm wide and 2 cm thick with two walls 10 cm tall, and a dashed line through the centroid 4 cm above the bottom](../../mathematics/images/geg128-m3-gutter.svg)

**(i)** Split the shape into the floor and the walls. The two walls are at the same height, so treat them as one piece.

| Piece | Area (cm²) | Height of its middle (cm) |
|---|---|---|
| Floor | $10 \times 2 = 20$ | 1 |
| Two walls | $2 \times 1 \times 10 = 20$ | $2 + 5 = 7$ |

This earns (1 mark).

$$\bar{y} = \frac{A_1y_1 + A_2y_2}{A_1 + A_2} = \frac{20 \times 1 + 20 \times 7}{40} = \frac{160}{40} = \mathbf{4 \text{ cm}}$$

This earns (2 marks).

**(ii)** Move each piece to the centroid line with $I = \dfrac{bh^3}{12} + Ad^2$. Each middle is $d = 3$ cm from the line.

- Floor: $\dfrac{10 \times 2^3}{12} + 20 \times 3^2 = 6.67 + 180 = 186.67$ cm⁴ (2 marks).
- Walls, 2 cm wide together: $\dfrac{2 \times 10^3}{12} + 20 \times 3^2 = 166.67 + 180 = 346.67$ cm⁴ (2 marks).

Add them: $I = 186.67 + 346.67 = \mathbf{533.3 \text{ cm}^4}$ (1 mark).

**(iii)**

$$k = \sqrt{\frac IA} = \sqrt{\frac{533.3}{40}} = \sqrt{13.33} = \mathbf{3.65 \text{ cm}}$$

This earns (1 mark).

**Revise:** [[statics/07-moments-of-inertia|Moments of Inertia]].

</details>

## About this mock exam

We hold no past paper for GEG 128, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Between them, its six questions touch every topic in the course outline. Every number is checked, and every picture drawn, by `scripts/diagrams/geg128_mocks.py`.
