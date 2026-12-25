---
id: 3ee8ca35-8f09-4fca-978a-0044fba7e87c
kind: exam
minutes: 120
choose: 4
---

# MTH 102 Mock Exam 3

This last mock covers all of MTH 102: limits, continuity, differentiation, maximum and minimum problems, curve sketching, integration, reduction formulae, areas and volumes, and the trapezium and Simpson's rules. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Three limits
<!-- q: open id="613b4e1b" marks="6" -->

Find each limit: (i) $\displaystyle\lim_{x \to 2}\frac{x^3 - 8}{x - 2}$, (ii) $\displaystyle\lim_{x \to 4}\frac{\sqrt{x} - 2}{x - 4}$, (iii) $\displaystyle\lim_{x \to \infty}\frac{5x - 1}{2x + 3}$. For (i), you may use $x^3 - 8 = (x - 2)(x^2 + 2x + 4)$. (6 marks)

<details><summary>Solution</summary>

**(i)** Cancel $x - 2$, and $x^2 + 2x + 4$ is left. At $x = 2$, that is $4 + 4 + 4 = \mathbf{12}$ (2 marks).

**(ii)** The bottom is a difference of two squares: $x - 4 = (\sqrt{x} - 2)(\sqrt{x} + 2)$. Cancel $\sqrt{x} - 2$:

$$\begin{aligned}
\lim_{x \to 4}\frac{\sqrt{x} - 2}{x - 4} &= \lim_{x \to 4}\frac{1}{\sqrt{x} + 2} &&\text{put } x = 4 \\
&= \mathbf{\frac14}
\end{aligned}$$

This earns (2 marks).

**(iii)** Divide the top and the bottom by $x$:

$$\begin{aligned}
\lim_{x \to \infty}\frac{5x - 1}{2x + 3} &= \lim_{x \to \infty}\frac{5 - \frac1x}{2 + \frac3x} &&\text{a number over a huge } x \text{ goes to 0} \\
&= \mathbf{\frac52}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/02-calculus-1/02-limit-of-function/01-definition|The Limit of a Function]], [[mathematics/06-calculus/02-calculus-1/10-curve-sketching/01-curve-sketching|Curve Sketching]].

</details>

### (b) The missing value
<!-- q: open id="5517cdc4" marks="4" -->

A function is $f(x) = x + 2$ for $x < 1$, $f(1) = a$, and $f(x) = 4 - x$ for $x > 1$. Find $a$ so that $f$ is continuous at $x = 1$. Which three things did you need to be true? (4 marks)

<details><summary>Solution</summary>

From the left, $x + 2$ goes to 3. From the right, $4 - x$ goes to 3. They agree, so the limit is 3, and $a = \mathbf{3}$ (2 marks).

![A roof shape: the line y = x + 2 going up to (1, 3), then the line y = 4 − x going down from it](../../mathematics/images/mth102-m3-roof.svg)

The three things are: $f(1)$ exists, the limit at 1 exists, and the two are equal (2 marks).

**Revise:** [[mathematics/06-calculus/02-calculus-1/04-continuity/01-definition|Continuity]].

</details>

### (c) From first principles
<!-- q: open id="4064f9dd" marks="5" -->

Use the definition of the derivative to differentiate $f(x) = x^3$. You may use $(x + h)^3 = x^3 + 3x^2h + 3xh^2 + h^3$. (5 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
f'(x) &= \lim_{h \to 0}\frac{f(x + h) - f(x)}{h} &&\text{put } f(x) = x^3 \\
&= \lim_{h \to 0}\frac{x^3 + 3x^2h + 3xh^2 + h^3 - x^3}{h} &&\text{cancel } x^3 \\
&= \lim_{h \to 0}\frac{3x^2h + 3xh^2 + h^3}{h} &&\text{divide each term by } h \\
&= \lim_{h \to 0}(3x^2 + 3xh + h^2) &&\text{let } h \text{ go to 0} \\
&= \mathbf{3x^2}
\end{aligned}$$

The definition earns (1 mark), the working earns (3 marks), and the answer earns (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/06-defining-derivative/01-definition|Defining the Derivative]].

</details>

## Question 2

### (a) Differentiate
<!-- q: open id="e4745449" marks="7" -->

Differentiate: (i) $y = x^2e^{3x}$, (ii) $y = \sqrt{x^2 + 9}$, (iii) $y = \dfrac{3x + 1}{x - 2}$. (7 marks)

<details><summary>Solution</summary>

**(i)** Product rule, with the chain rule for $e^{3x}$:

$$\frac{dy}{dx} = 2xe^{3x} + 3x^2e^{3x} = \mathbf{xe^{3x}(2 + 3x)}$$

This earns (2 marks).

**(ii)** Write it as a power, $(x^2 + 9)^{1/2}$, and use the chain rule:

$$\frac{dy}{dx} = \frac12(x^2 + 9)^{-1/2} \times 2x = \mathbf{\frac{x}{\sqrt{x^2 + 9}}}$$

This earns (2 marks).

**(iii)** Quotient rule:

$$\begin{aligned}
\frac{dy}{dx} &= \frac{f'g - fg'}{g^2} &&\text{put the parts in} \\
&= \frac{3(x - 2) - (3x + 1)(1)}{(x - 2)^2} &&\text{open the brackets} \\
&= \frac{3x - 6 - 3x - 1}{(x - 2)^2} &&\text{collect like terms} \\
&= \mathbf{\frac{-7}{(x - 2)^2}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]].

</details>

### (b) A leaking tank
<!-- q: open id="318c86be" marks="5" -->

Water leaks from a tank. After $t$ minutes, it holds $V = 2t^2 - 40t + 200$ litres, until it is empty. (i) Find the average rate of change over the first 5 minutes. (ii) Find the rate at exactly $t = 5$. (iii) When is the tank empty? (5 marks)

<details><summary>Solution</summary>

**(i)** $V(0) = 200$ and $V(5) = 50 - 200 + 200 = 50$.

$$\frac{V(5) - V(0)}{5 - 0} = \frac{50 - 200}{5} = \mathbf{-30 \text{ litres a minute}}$$

This earns (2 marks).

**(ii)** The rate at one instant is the derivative: $\dfrac{dV}{dt} = 4t - 40$. At $t = 5$ it is $20 - 40 = \mathbf{-20}$ litres a minute (2 marks). It is slower than the average, because the leak slows down as the tank empties.

**(iii)** $2t^2 - 40t + 200 = 2(t - 10)^2$. This is 0 at $t = \mathbf{10}$ minutes (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/06-defining-derivative/01-definition|Defining the Derivative]].

</details>

### (c) Read the numbers
<!-- q: open id="9876d795" marks="3" -->

For some curve, $f(3) = 5$, $f'(3) = -2$ and $f''(3) = 4$. Say in plain words what each number tells you about the curve at $x = 3$. (3 marks)

<details><summary>Solution</summary>

- $f(3) = 5$: the curve passes through the point $(3, 5)$ (1 mark).
- $f'(3) = -2$: it is going **down** there, with a slope of $-2$ (1 mark).
- $f''(3) = 4$: this is positive, so it bends like a **cup** there. The slope is getting less steep, and a valley may be coming (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/06-defining-derivative/01-definition|Defining the Derivative]], [[mathematics/06-calculus/02-calculus-1/10-curve-sketching/01-curve-sketching|Curve Sketching]].

</details>

## Question 3

### (a) The cheapest tin
<!-- q: open id="2fa4c911" marks="9" -->

A closed tin is a cylinder that must hold $54\pi$ cm³. Find the radius and the height that use the least metal, and find the area of metal used. (9 marks)

<details><summary>Solution</summary>

![A closed cylinder with radius r and height h, with its surface opened out: two circles and a rectangle with length 2πr and height h](../../mathematics/images/mth102-m3-tin.svg)

The volume is $\pi r^2h = 54\pi$, so $h = \dfrac{54}{r^2}$ (1 mark). The metal is two circles and a rectangle rolled into a tube:

$$\begin{aligned}
S &= 2\pi r^2 + 2\pi rh &&\text{put } h = \tfrac{54}{r^2} \\
&= 2\pi r^2 + \frac{108\pi}{r}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\frac{dS}{dr} &= 4\pi r - \frac{108\pi}{r^2} &&\text{put it equal to 0} \\
4\pi r - \frac{108\pi}{r^2} &= 0 &&\text{multiply both sides by } r^2 \\
4\pi r^3 - 108\pi &= 0 &&\text{add } 108\pi \text{ to both sides} \\
4\pi r^3 &= 108\pi &&\text{divide both sides by } 4\pi \\
r^3 &= 27 &&\text{take the cube root} \\
r &= \mathbf{3 \text{ cm}}
\end{aligned}$$

This earns (3 marks). Then $h = \dfrac{54}{9} = \mathbf{6}$ **cm** (1 mark).

**Is it a minimum?** $\dfrac{d^2S}{dr^2} = 4\pi + \dfrac{216\pi}{r^3}$, which is positive for every radius. So yes (1 mark).

$$S = 2\pi(9) + \frac{108\pi}{3} = 18\pi + 36\pi = \mathbf{54\pi} \approx 169.6 \text{ cm}^2$$

This earns (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates|Applications of the Derivative]].

</details>

### (b) A sliding ladder
<!-- q: open id="6153863c" marks="6" -->

A 13 m ladder leans on a wall. Its foot slides away from the wall at 1.2 m/s. How fast is the top coming down when the foot is 5 m from the wall? (6 marks)

<details><summary>Solution</summary>

Let the foot be $x$ m from the wall, and the top $y$ m up. By Pythagoras, $x^2 + y^2 = 169$ (1 mark).

When $x = 5$, $y^2 = 169 - 25 = 144$, so $y = 12$ (1 mark).

Differentiate the equation with respect to time, **before** you put any numbers in:

$$2x\frac{dx}{dt} + 2y\frac{dy}{dt} = 0$$

This earns (2 marks).

$$\begin{aligned}
2(5)(1.2) + 2(12)\frac{dy}{dt} &= 0 &&\text{multiply} \\
12 + 24\frac{dy}{dt} &= 0 &&\text{subtract 12 from both sides} \\
24\frac{dy}{dt} &= -12 &&\text{divide both sides by 24} \\
\frac{dy}{dt} &= \mathbf{-0.5 \text{ m/s}}
\end{aligned}$$

This earns (2 marks). The minus sign says that the top is coming **down**, at 0.5 m/s.

**Revise:** [[mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates|Applications of the Derivative]].

</details>

## Question 4

### (a) A slant asymptote
<!-- q: sketch id="b49fa66a" marks="10" -->

Sketch $y = x + \dfrac9x$. Show its asymptotes and turning points, and explain why it never cuts the $x$-axis. (10 marks)

<details><summary>Solution</summary>

**Asymptotes.** $x$ can't be 0, so $\mathbf{x = 0}$ is one (1 mark). For a huge $x$, the $\dfrac9x$ dies away, so the curve hugs $\mathbf{y = x}$ (1 mark).

**The $x$-axis.** $x + \dfrac9x = 0$ would need $x^2 = -9$. No real number has a negative square, so it never cuts it (1 mark).

**Turning points.**

$$\begin{aligned}
\frac{dy}{dx} &= 1 - \frac{9}{x^2} &&\text{put it equal to 0} \\
1 - \frac{9}{x^2} &= 0 &&\text{multiply both sides by } x^2 \\
x^2 - 9 &= 0 &&\text{add 9 to both sides} \\
x^2 &= 9 &&\text{take the square root} \\
x &= \pm 3
\end{aligned}$$

This earns (2 marks). The points are $(3, 6)$ and $(-3, -6)$ (1 mark).

**Which kind?** $\dfrac{d^2y}{dx^2} = \dfrac{18}{x^3}$. It is positive at $x = 3$, so $\mathbf{(3, 6)}$ is a minimum. It is negative at $x = -3$, so $\mathbf{(-3, -6)}$ is a maximum (2 marks).

![The curve y = x + 9/x in two pieces, with a minimum at (3, 6), a maximum at (−3, −6), and the dashed line y = x](../../mathematics/images/mth102-m3-slant.svg)

The drawing earns (2 marks).

**What to check in your drawing:**

- There are two pieces, one at the top right and one at the bottom left.
- Neither piece touches the $y$-axis or the $x$-axis.
- Far away, both get close to the dashed line $y = x$.

**Revise:** [[mathematics/06-calculus/02-calculus-1/10-curve-sketching/01-curve-sketching|Curve Sketching]].

</details>

### (b) Cup or cap?
<!-- q: open id="f88a211b" marks="5" -->

For $y = x^3 - 3x^2$, find where the curve is concave up, where it is concave down, and its point of inflection. (5 marks)

<details><summary>Solution</summary>

$\dfrac{dy}{dx} = 3x^2 - 6x$, and $\dfrac{d^2y}{dx^2} = 6x - 6$ (2 marks).

- For $x > 1$ it is positive, so the curve is **concave up**, a cup (1 mark).
- For $x < 1$ it is negative, so the curve is **concave down**, a cap (1 mark).

The bend changes at $x = 1$, where $y = 1 - 3 = -2$. So the point of inflection is $\mathbf{(1, -2)}$ (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/10-curve-sketching/01-curve-sketching|Curve Sketching]].

</details>

## Question 5

### (a) Substitution
<!-- q: open id="8e34be80" marks="4" -->

Work out $\displaystyle\int_0^4 x\sqrt{x^2 + 9}\,dx$. (4 marks)

<details><summary>Solution</summary>

Let $u = x^2 + 9$, so $x\,dx = \dfrac{du}{2}$ (1 mark). When $x = 0$, $u = 9$. When $x = 4$, $u = 25$ (1 mark).

$$\begin{aligned}
\int_0^4 x\sqrt{x^2 + 9}\,dx &= \frac12\int_9^{25} u^{1/2}\,du &&\text{integrate} \\
&= \frac12\left[\frac23u^{3/2}\right]_9^{25} &&\text{put the limits in} \\
&= \frac13(125 - 27) &&\text{subtract} \\
&= \mathbf{\frac{98}{3}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/04-change-of-variables-and-special-methods|Change of Variables]].

</details>

### (b) The integral of ln x
<!-- q: open id="a57a8f3f" marks="4" -->

Work out $\displaystyle\int_1^e \ln x\,dx$. (4 marks)

<details><summary>Solution</summary>

Think of it as $\ln x \times 1$. Choose $u = \ln x$ and $dv = dx$. Then $du = \dfrac1x\,dx$ and $v = x$ (1 mark).

$$\begin{aligned}
\int_1^e \ln x\,dx &= \Big[x\ln x\Big]_1^e - \int_1^e x \cdot \frac1x\,dx &&\text{cancel, then integrate} \\
&= \Big[x\ln x - x\Big]_1^e &&\text{put the limits in} \\
&= (e - e) - (0 - 1) &&\text{subtract} \\
&= \mathbf{1}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration and Integration by Parts]].

</details>

### (c) A circle in disguise
<!-- q: open id="642afb86" marks="7" -->

Use $x = 3\sin\theta$ to work out $\displaystyle\int_0^3 \sqrt{9 - x^2}\,dx$. Then check your answer with the area of a circle. (7 marks)

<details><summary>Solution</summary>

$dx = 3\cos\theta\,d\theta$ (1 mark). The root is $\sqrt{9 - 9\sin^2\theta} = 3\cos\theta$ (1 mark). At $x = 0$, $\theta = 0$. At $x = 3$, $\sin\theta = 1$, so $\theta = \dfrac{\pi}{2}$ (1 mark).

$$\begin{aligned}
\int_0^3 \sqrt{9 - x^2}\,dx &= \int_0^{\pi/2} 9\cos^2\theta\,d\theta &&\text{use } \cos^2\theta = \tfrac{1 + \cos 2\theta}{2} \\
&= \frac92\int_0^{\pi/2}(1 + \cos 2\theta)\,d\theta &&\text{integrate} \\
&= \frac92\left[\theta + \frac{\sin 2\theta}{2}\right]_0^{\pi/2} &&\text{put the limits in} \\
&= \frac92 \cdot \frac{\pi}{2} &&\text{multiply} \\
&= \mathbf{\frac{9\pi}{4}}
\end{aligned}$$

This earns (3 marks).

**Check:** $y = \sqrt{9 - x^2}$ is a circle of radius 3, and from 0 to 3 we have a quarter of it: $\dfrac14\pi(3)^2 = \dfrac{9\pi}{4}$ ✓ (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/04-change-of-variables-and-special-methods|Change of Variables]].

</details>

## Question 6

### (a) Powers of tan
<!-- q: open id="5ba37911" marks="6" -->

Let $I_n = \displaystyle\int_0^{\pi/4}\tan^nx\,dx$. Use $\tan^2x = \sec^2x - 1$ to show that $I_n = \dfrac{1}{n - 1} - I_{n-2}$ for $n \ge 2$. Given that $I_1 = \frac12\ln 2$, find $I_3$. (6 marks)

<details><summary>Solution</summary>

Split off $\tan^2x$:

$$\begin{aligned}
I_n &= \int_0^{\pi/4}\tan^{n-2}x(\sec^2x - 1)\,dx &&\text{open the bracket} \\
&= \int_0^{\pi/4}\tan^{n-2}x\sec^2x\,dx - I_{n-2}
\end{aligned}$$

This earns (2 marks). Let $u = \tan x$, so $du = \sec^2x\,dx$, and the limits become 0 and 1. The first integral is $\displaystyle\int_0^1 u^{n-2}\,du = \left[\frac{u^{n-1}}{n - 1}\right]_0^1 = \frac{1}{n - 1}$ (2 marks). So $I_n = \dfrac{1}{n - 1} - I_{n-2}$, as asked.

$$I_3 = \frac12 - I_1 = \mathbf{\frac12 - \frac12\ln 2} \approx 0.1534$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/06-reduction-formulae|Reduction Formulae]].

</details>

### (b) Area above and below
<!-- q: open id="1b00d64d" marks="5" -->

For $y = x^2 - 2x$ from $x = 0$ to $x = 3$, find (i) the integral, (ii) the total area between the curve and the $x$-axis. Why are they different? (5 marks)

<details><summary>Solution</summary>

Integrating gives $\dfrac{x^3}{3} - x^2$.

**(i)** $\displaystyle\int_0^3(x^2 - 2x)\,dx = (9 - 9) - 0 = \mathbf{0}$ (1 mark).

**(ii)** $x(x - 2) = 0$ at $x = 0$ and $x = 2$, so the curve crosses the axis at 2. Do each side alone (1 mark):

- From 0 to 2: $\dfrac83 - 4 = -\dfrac43$. It is below the axis, and its area is $\dfrac43$.
- From 2 to 3: $0 - \left(-\dfrac43\right) = \dfrac43$.

The total area is $\dfrac43 + \dfrac43 = \mathbf{\dfrac83}$ (2 marks).

![The curve y = x² − 2x. The part from 0 to 2 is below the axis and the part from 2 to 3 is above it. Each has an area of 4/3](../../mathematics/images/mth102-m3-updown.svg)

An integral counts the area below the axis as negative, so the two parts cancelled (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/03-applications|Applications of Integration]].

</details>

### (c) No formula for this one
<!-- q: open id="575996ca" marks="4" -->

Estimate $\displaystyle\int_0^1 e^{-x^2}\,dx$ with 4 strips, using (i) the trapezium rule, (ii) Simpson's rule. Give 4 decimal places, and use this table:

| $x$ | 0 | 0.25 | 0.5 | 0.75 | 1 |
|---|---|---|---|---|---|
| $e^{-x^2}$ | 1 | 0.9394 | 0.7788 | 0.5698 | 0.3679 | (4 marks)

<details><summary>Solution</summary>

The width of a strip is $h = 0.25$.

**(i)**

$$\begin{aligned}
T &= \frac{h}{2}(y_0 + 2y_1 + 2y_2 + 2y_3 + y_4) &&\text{put the values in} \\
&= 0.125(1 + 1.8788 + 1.5576 + 1.1396 + 0.3679) &&\text{add} \\
&= 0.125 \times 5.9439 &&\text{multiply} \\
&= \mathbf{0.7430}
\end{aligned}$$

This earns (2 marks).

**(ii)**

$$\begin{aligned}
S &= \frac{h}{3}(y_0 + 4y_1 + 2y_2 + 4y_3 + y_4) &&\text{put the values in} \\
&= \frac{0.25}{3}(1 + 3.7576 + 1.5576 + 2.2792 + 0.3679) &&\text{add} \\
&= \frac{0.25}{3} \times 8.9623 &&\text{multiply} \\
&= \mathbf{0.7469}
\end{aligned}$$

This earns (2 marks). The true value is 0.7468, so Simpson's rule is very close.

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/01-riemann-sums|Riemann Sums]], [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/02-quadrature-rules-1|Simpson's Rule]].

</details>

## About this mock exam

We hold no past paper for MTH 102, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Between them, its six questions touch every topic in the course content. Every number is checked, and every picture drawn, by `scripts/diagrams/mth102_mocks.py`.
