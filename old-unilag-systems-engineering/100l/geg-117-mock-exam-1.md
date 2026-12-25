---
id: 5a4fb63f-8dd7-40ef-b6ff-0278ed077cb1
kind: exam
minutes: 120
choose: 4
---

# GEG 117 Mock Exam 1

This mock covers all of GEG 117: limits, continuity, differentiability, the rules of differentiation, rates of change, maximum and minimum problems, the mean value theorems, curve sketching, L'Hôpital's rule, Maclaurin and Taylor series, and motion in a straight line. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Three limits
<!-- q: open id="e273e220" marks="6" -->

Without L'Hôpital's rule, find (i) $\displaystyle\lim_{x \to 5}\frac{x^2 - 2x - 15}{x - 5}$, (ii) $\displaystyle\lim_{x \to 0}\frac{\sqrt{x + 25} - 5}{x}$, (iii) $\displaystyle\lim_{x \to \infty}\frac{4x^2 - x}{2x^2 + 7}$. (6 marks)

<details><summary>Solution</summary>

**(i)** Putting 5 in gives $\frac00$, so look for a common factor.

$$\begin{aligned}
\lim_{x \to 5}\frac{x^2 - 2x - 15}{x - 5} &= \lim_{x \to 5}\frac{(x - 5)(x + 3)}{x - 5} &&\text{cancel } x - 5 \\
&= \lim_{x \to 5}(x + 3) &&\text{put } x = 5 \text{ in} \\
&= \mathbf{8}
\end{aligned}$$

This earns (2 marks).

**(ii)** There is a root, so multiply the top and the bottom by $\sqrt{x + 25} + 5$.

$$\begin{aligned}
\lim_{x \to 0}\frac{\sqrt{x + 25} - 5}{x} &= \lim_{x \to 0}\frac{(x + 25) - 25}{x\left(\sqrt{x + 25} + 5\right)} &&\text{subtract on the top, and cancel } x \\
&= \lim_{x \to 0}\frac{1}{\sqrt{x + 25} + 5} &&\text{put } x = 0 \text{ in} \\
&= \mathbf{\frac{1}{10}}
\end{aligned}$$

This earns (2 marks).

**(iii)** Divide the top and the bottom by $x^2$.

$$\begin{aligned}
\lim_{x \to \infty}\frac{4x^2 - x}{2x^2 + 7} &= \lim_{x \to \infty}\frac{4 - \frac1x}{2 + \frac{7}{x^2}} &&\text{let } x \to \infty \\
&= \frac42 &&\text{divide} \\
&= \mathbf{2}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/02-calculus-1/02-limit-of-function/01-definition|The Limit of a Function]].

</details>

### (b) Three pieces, no gaps
<!-- q: open id="a89ee440" marks="9" -->

A function is $f(x) = x^2$ for $x \le 1$, $f(x) = ax + b$ for $1 < x < 3$, and $f(x) = 2x + 9$ for $x \ge 3$. (i) Find $a$ and $b$ so that $f$ is continuous everywhere. (ii) With those values, is $f$ differentiable at $x = 1$? (9 marks)

<details><summary>Solution</summary>

**(i)** Each piece is continuous on its own. We need the pieces to meet at $x = 1$ and at $x = 3$ (1 mark).

- At $x = 1$: $a + b = 1^2 = 1$ (1 mark).
- At $x = 3$: $3a + b = 2(3) + 9 = 15$ (1 mark).

$$\begin{aligned}
(3a + b) - (a + b) &= 15 - 1 &&\text{subtract on both sides} \\
2a &= 14 &&\text{divide both sides by 2} \\
a &= \mathbf{7}
\end{aligned}$$

Then $b = 1 - 7$, so $\mathbf{b = -6}$ (2 marks).

![The curve x² meets the line 7x − 6 at x = 1, and that line meets 2x + 9 at x = 3. There are no gaps, but there are corners.](../../mathematics/images/geg117-m1-pieces.svg)

**(ii)** Find the slope on each side of $x = 1$:

- From the left, the slope of $x^2$ is $2x = 2$ (1 mark).
- From the right, the slope of $7x - 6$ is $7$ (1 mark).

The two are different, so there is a corner, and $f$ is **not differentiable** at $x = 1$ (1 mark). Continuous is not enough for differentiable (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/04-continuity/01-definition|Continuity]], [[mathematics/06-calculus/02-calculus-1/06-defining-derivative/01-definition|Defining the Derivative]].

</details>

## Question 2

### (a) Three derivatives
<!-- q: open id="1aebfcb3" marks="9" -->

Differentiate (i) $y = x^4\ln x$, (ii) $y = \dfrac{x^2 + 1}{x - 3}$, (iii) $y = \cos(x^3 + 1)$. (9 marks)

<details><summary>Solution</summary>

**(i)** Product rule, with $f = x^4$ and $g = \ln x$.

$$\begin{aligned}
\frac{dy}{dx} &= f'g + fg' &&\text{put the parts in} \\
&= 4x^3\ln x + x^4 \times \frac1x &&\text{cancel an } x \\
&= \mathbf{4x^3\ln x + x^3}
\end{aligned}$$

This earns (3 marks).

**(ii)** Quotient rule, with $f = x^2 + 1$ and $g = x - 3$.

$$\begin{aligned}
\frac{dy}{dx} &= \frac{f'g - fg'}{g^2} &&\text{put the parts in} \\
&= \frac{2x(x - 3) - (x^2 + 1)}{(x - 3)^2} &&\text{open the brackets on the top} \\
&= \mathbf{\frac{x^2 - 6x - 1}{(x - 3)^2}}
\end{aligned}$$

This earns (3 marks).

**(iii)** Chain rule. The inside is $u = x^3 + 1$, and $\dfrac{du}{dx} = 3x^2$.

$$\begin{aligned}
\frac{dy}{dx} &= \frac{dy}{du} \times \frac{du}{dx} &&\text{put the parts in} \\
&= -\sin u \times 3x^2 &&\text{put } u = x^3 + 1 \text{ back} \\
&= \mathbf{-3x^2\sin(x^3 + 1)}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]].

</details>

### (b) From first principles
<!-- q: open id="7a356620" marks="6" -->

Use the definition of the derivative to differentiate $f(x) = 2x^2 - 5x$. (6 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
f'(x) &= \lim_{h \to 0}\frac{f(x + h) - f(x)}{h} &&\text{put } f \text{ in} \\
&= \lim_{h \to 0}\frac{2(x + h)^2 - 5(x + h) - 2x^2 + 5x}{h} &&\text{open the brackets} \\
&= \lim_{h \to 0}\frac{2x^2 + 4xh + 2h^2 - 5x - 5h - 2x^2 + 5x}{h} &&\text{collect like terms} \\
&= \lim_{h \to 0}\frac{4xh + 2h^2 - 5h}{h} &&\text{cancel } h \\
&= \lim_{h \to 0}(4x + 2h - 5) &&\text{let } h \to 0 \\
&= \mathbf{4x - 5}
\end{aligned}$$

The definition earns (1 mark), putting $f$ in earns (1 mark), the algebra earns (3 marks), and the limit earns (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/06-defining-derivative/01-definition|Defining the Derivative]].

</details>

## Question 3

### (a) Filling a funnel
<!-- q: open id="bc6aafb4" marks="8" -->

A tank is a cone with its point at the bottom. It is 6 m deep, and its top has a radius of 3 m. Water runs in at 2 m³ per minute. How fast is the water level rising when the water is 2 m deep? The volume of a cone is $V = \frac13\pi r^2h$. (8 marks)

<details><summary>Solution</summary>

Let the water be $h$ deep, with a surface of radius $r$. The water makes a small cone of the same shape as the tank, so $\dfrac rh = \dfrac36$ and $r = \dfrac h2$ (2 marks).

$$\begin{aligned}
V &= \frac13\pi r^2h &&\text{put } r = \tfrac h2 \text{ in} \\
&= \frac13\pi \times \frac{h^2}{4} \times h &&\text{multiply} \\
&= \frac{\pi h^3}{12}
\end{aligned}$$

This earns (2 marks). Now differentiate with respect to time, using the chain rule:

$$\begin{aligned}
\frac{dV}{dt} &= \frac{3\pi h^2}{12} \times \frac{dh}{dt} &&\text{simplify the fraction} \\
\frac{dV}{dt} &= \frac{\pi h^2}{4} \times \frac{dh}{dt} &&\text{put } \tfrac{dV}{dt} = 2 \text{ and } h = 2 \text{ in} \\
2 &= \pi \times \frac{dh}{dt} &&\text{divide both sides by } \pi \\
\frac{dh}{dt} &= \frac2\pi &&\text{work it out} \\
&= \mathbf{0.637 \text{ m per minute}}
\end{aligned}$$

Differentiating earns (2 marks), and the answer earns (2 marks).

![A cone with its point down, 6 m deep and 3 m in radius at the top. The water is 2 m deep, and its surface has a radius of 1 m.](../../mathematics/images/geg117-m1-cone.svg)

**Revise:** [[mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates|Applications of the Derivative]].

</details>

### (b) The cheapest tank
<!-- q: open id="5bd6dbc4" marks="7" -->

An open tank with a square base must hold 32 m³. Find the side of the base and the height that use the least metal, and find that area of metal. (7 marks)

<details><summary>Solution</summary>

Let the base be $x$ by $x$, and the height $h$. The volume is $x^2h = 32$, so $h = \dfrac{32}{x^2}$ (1 mark).

$$\begin{aligned}
S &= x^2 + 4xh &&\text{put } h = \tfrac{32}{x^2} \text{ in} \\
&= x^2 + \frac{128}{x}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\frac{dS}{dx} &= 2x - \frac{128}{x^2} &&\text{at a minimum, this is 0} \\
2x &= \frac{128}{x^2} &&\text{multiply both sides by } x^2 \text{, and divide by 2} \\
x^3 &= 64 &&\text{take the cube root} \\
x &= \mathbf{4 \text{ m}}
\end{aligned}$$

This earns (2 marks). $\dfrac{d^2S}{dx^2} = 2 + \dfrac{256}{x^3}$ is positive, so it is a minimum (1 mark).

Then $h = \dfrac{32}{16} = \mathbf{2 \text{ m}}$, and $S = 16 + 32 = \mathbf{48 \text{ m}^2}$ (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates|Applications of the Derivative]].

</details>

## Question 4

### (a) A flat place between two zeros
<!-- q: open id="f85105a0" marks="6" -->

State Rolle's theorem. Show that it applies to $f(x) = x^3 - 2x^2$ on $[0, 2]$, and find the $c$ that it promises. (6 marks)

<details><summary>Solution</summary>

If $f$ is **continuous** on $[a, b]$, **differentiable** on $(a, b)$, and $f(a) = f(b)$, then some $c$ between $a$ and $b$ has $f'(c) = 0$ (2 marks).

Here $f$ is a polynomial, so it is continuous and differentiable everywhere. $f(0) = 0$ and $f(2) = 8 - 8 = 0$, so the ends are equal ✓ (1 mark).

$$\begin{aligned}
f'(c) &= 0 &&\text{differentiate, and put } c \text{ in} \\
3c^2 - 4c &= 0 &&\text{take out } c \\
c(3c - 4) &= 0
\end{aligned}$$

This earns (2 marks). So $c = 0$ or $c = \dfrac43$. Only $\mathbf{c = \dfrac43}$ is strictly between 0 and 2 (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/09-mean-value-theorems/01-mean-value-theorems|The Mean Value Theorems]].

</details>

### (b) Sketch a cubic
<!-- q: open id="368d5a27" marks="9" -->

Sketch $y = x^3 - 12x + 16$. Show its turning points, its point of inflection, and where it meets both axes. You may use $x^3 - 12x + 16 = (x - 2)^2(x + 4)$. (9 marks)

<details><summary>Solution</summary>

**Axes.** $x = 0$ gives $y = 16$. $y = 0$ gives $\mathbf{x = 2}$ (twice) and $\mathbf{x = -4}$ (2 marks).

**Turning points.**

$$\begin{aligned}
\frac{dy}{dx} &= 3x^2 - 12 &&\text{at a turning point, this is 0} \\
3x^2 &= 12 &&\text{divide both sides by 3} \\
x^2 &= 4 &&\text{take the square root of both sides} \\
x &= \pm2
\end{aligned}$$

$y(-2) = -8 + 24 + 16 = 32$, and $y(2) = 8 - 24 + 16 = 0$ (2 marks).

$\dfrac{d^2y}{dx^2} = 6x$. At $x = -2$ it is negative, so $\mathbf{(-2, 32)}$ is a maximum. At $x = 2$ it is positive, so $\mathbf{(2, 0)}$ is a minimum (1 mark).

**Inflection.** $6x = 0$ at $x = 0$, and the sign changes there. So it is at $\mathbf{(0, 16)}$ (1 mark).

The drawing earns (3 marks).

![The cubic crosses the x-axis at −4, climbs to (−2, 32), falls through (0, 16), touches the axis at 2 and climbs again.](../../mathematics/images/geg117-m1-cubic.svg)

**What to check in your drawing:** the curve comes from the bottom left, crosses the $x$-axis at $-4$, turns at $(-2, 32)$, passes $(0, 16)$, only **touches** the axis at 2, and leaves at the top right. All the points are labelled.

**Revise:** [[mathematics/06-calculus/02-calculus-1/10-curve-sketching/01-curve-sketching|Curve Sketching]].

</details>

## Question 5

### (a) Undecided forms
<!-- q: open id="9656ef80" marks="8" -->

Use L'Hôpital's rule to find (i) $\displaystyle\lim_{x \to 0}\frac{e^{4x} - 1}{\sin 2x}$, (ii) $\displaystyle\lim_{x \to 0}\frac{1 - \cos 3x}{x^2}$, (iii) $\displaystyle\lim_{x \to 0^+}x^2\ln x$. (8 marks)

<details><summary>Solution</summary>

**(i)** The form is $\frac00$.

$$\begin{aligned}
\lim_{x \to 0}\frac{e^{4x} - 1}{\sin 2x} &= \lim_{x \to 0}\frac{4e^{4x}}{2\cos 2x} &&\text{put } x = 0 \text{ in} \\
&= \frac42 &&\text{divide} \\
&= \mathbf{2}
\end{aligned}$$

This earns (2 marks).

**(ii)** The form is $\frac00$.

$$\begin{aligned}
\lim_{x \to 0}\frac{1 - \cos 3x}{x^2} &= \lim_{x \to 0}\frac{3\sin 3x}{2x} &&\text{still } \tfrac00 \text{, so use the rule again} \\
&= \lim_{x \to 0}\frac{9\cos 3x}{2} &&\text{put } x = 0 \text{ in} \\
&= \mathbf{\frac92}
\end{aligned}$$

This earns (3 marks).

**(iii)** The form is $0 \times (-\infty)$, so put $x^2$ on the bottom, as $\dfrac{1}{x^2}$.

$$\begin{aligned}
\lim_{x \to 0^+}x^2\ln x &= \lim_{x \to 0^+}\frac{\ln x}{x^{-2}} &&\text{the form is } \tfrac{-\infty}{\infty} \text{, so use the rule} \\
&= \lim_{x \to 0^+}\frac{x^{-1}}{-2x^{-3}} &&\text{divide the powers} \\
&= \lim_{x \to 0^+}\left(-\frac{x^2}{2}\right) &&\text{put } x = 0 \text{ in} \\
&= \mathbf{0}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[mathematics/06-calculus/02-calculus-1/11-lhopitals-rule/01-lhopitals-rule|L'Hôpital's Rule]].

</details>

### (b) A logarithm by hand
<!-- q: open id="6020ffd5" marks="7" -->

(i) By differentiating, find the Maclaurin series of $f(x) = \ln(1 + 2x)$ up to $x^3$. (ii) Use it to estimate $\ln 1.1$ to 4 decimal places. (7 marks)

<details><summary>Solution</summary>

**(i)**

| | derivative | at 0 |
| :--- | :--- | :--- |
| $f$ | $\ln(1 + 2x)$ | 0 |
| $f'$ | $2(1 + 2x)^{-1}$ | 2 |
| $f''$ | $-4(1 + 2x)^{-2}$ | $-4$ |
| $f'''$ | $16(1 + 2x)^{-3}$ | 16 |

The table earns (3 marks).

$$\begin{aligned}
f(x) &= f(0) + f'(0)x + \frac{f''(0)}{2!}x^2 + \frac{f'''(0)}{3!}x^3 + \cdots &&\text{put the values in} \\
&= 0 + 2x - \frac42x^2 + \frac{16}{6}x^3 - \cdots &&\text{simplify the fractions} \\
&= \mathbf{2x - 2x^2 + \frac83x^3 - \cdots}
\end{aligned}$$

This earns (2 marks).

**(ii)** $1 + 2x = 1.1$ gives $x = 0.05$ (1 mark).

$$\begin{aligned}
\ln(1 + 2x) &\approx 2x - 2x^2 + \frac83x^3 &&\text{put } x = 0.05 \text{ in} \\
\ln 1.1 &\approx 0.1 - 0.005 + 0.00033 &&\text{add} \\
&= \mathbf{0.0953}
\end{aligned}$$

This earns (1 mark). The calculator gives 0.0953 too.

**Revise:** [[mathematics/06-calculus/08-real-analysis/07-taylor-and-maclaurin-series-1|Taylor and Maclaurin Series 1]].

</details>

## Question 6

### (a) Forward, back, forward again
<!-- q: open id="44e54a34" marks="9" -->

A particle moves on a straight line. After $t$ seconds it is at $s = 2t^3 - 21t^2 + 60t$ metres. Find (i) when it is at rest, (ii) when its acceleration is 0, (iii) the distance that it travels in the first 6 seconds. (9 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
v &= \frac{ds}{dt} &&\text{differentiate } s \\
&= 6t^2 - 42t + 60 &&\text{take out 6} \\
&= 6(t^2 - 7t + 10) &&\text{factorise} \\
&= 6(t - 2)(t - 5)
\end{aligned}$$

This earns (2 marks). $v = 0$ at $\mathbf{t = 2 \text{ s}}$ and $\mathbf{t = 5 \text{ s}}$ (1 mark).

**(ii)**

$$\begin{aligned}
a &= \frac{dv}{dt} &&\text{differentiate } v \\
&= 12t - 42 &&\text{set it equal to 0, and solve} \\
t &= \mathbf{3.5 \text{ s}}
\end{aligned}$$

This earns (2 marks).

**(iii)** It turns round at 2 s and at 5 s. The positions (2 marks):

| $t$ | 0 | 2 | 5 | 6 |
| :--- | :-: | :-: | :-: | :-: |
| $s$ | 0 | 52 | 25 | 36 |

So it moves 52 forward, 27 back and 11 forward. The distance is $52 + 27 + 11 = \mathbf{90 \text{ m}}$ (2 marks).

![Position against time: up to 52 m at 2 s, down to 25 m at 5 s, and up to 36 m at 6 s.](../../mathematics/images/geg117-m1-motion.svg)

**Revise:** [[rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1|Kinematics of a Particle 1]].

</details>

### (b) Between two bus stops
<!-- q: open id="d48ca443" marks="6" -->

A bus starts from rest and speeds up at 2 m/s² for 8 seconds. It holds that speed for 20 seconds, and then slows down at 4 m/s² until it stops. Find its greatest speed, and the distance between the two stops. (6 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
v &= u + at &&\text{put the values in} \\
&= 0 + 2(8) &&\text{multiply} \\
&= \mathbf{16 \text{ m/s}}
\end{aligned}$$

This earns (1 mark). To stop from 16 m/s at 4 m/s² takes $\dfrac{16}{4} = 4$ s (1 mark).

The distance is the area under the velocity-time graph:

$$\begin{aligned}
\text{Distance} &= \text{triangle} + \text{rectangle} + \text{triangle} &&\text{put the sides in} \\
&= \tfrac12(8)(16) + 20(16) + \tfrac12(4)(16) &&\text{multiply} \\
&= 64 + 320 + 32 &&\text{add} \\
&= \mathbf{416 \text{ m}}
\end{aligned}$$

Each area earns (1 mark), (1 mark) and (1 mark), and the total earns (1 mark).

![The velocity graph is a trapezium: up to 16 m/s in 8 s, level for 20 s, and down in 4 s.](../../mathematics/images/geg117-m1-bus.svg)

**Revise:** [[rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1|Kinematics of a Particle 1]].

</details>

## About this mock exam

We hold no past paper for GEG 117, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Between them, its six questions touch every topic in the course content. Every number is checked, and every picture drawn, by `scripts/diagrams/geg117_mocks.py`.
