---
id: 4a37973b-ae5d-419a-9e3e-f8a13eeb9e5d
kind: exam
minutes: 120
choose: 4
---

# GEG 117 Mock Exam 3

Like the first two, this mock covers all of GEG 117: limits, continuity, differentiability, the rules of differentiation, rates of change, maximum and minimum problems, the mean value theorems, curve sketching, L'Hôpital's rule, Maclaurin and Taylor series, and motion in a straight line. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Limits, and a corner
<!-- q: open id="028ea48c" marks="9" -->

(i) Find $\displaystyle\lim_{x \to -2}\frac{x^2 + 5x + 6}{x + 2}$. (ii) Find $\displaystyle\lim_{x \to 9}\frac{x - 9}{\sqrt x - 3}$. (iii) A function is $f(x) = x^2 + 1$ for $x < 2$, and $f(x) = 7 - x$ for $x \ge 2$. Find its limit as $x \to 2$, and say whether it is differentiable there. (9 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\lim_{x \to -2}\frac{x^2 + 5x + 6}{x + 2} &= \lim_{x \to -2}\frac{(x + 2)(x + 3)}{x + 2} &&\text{cancel } x + 2 \\
&= \lim_{x \to -2}(x + 3) &&\text{put } x = -2 \text{ in} \\
&= \mathbf{1}
\end{aligned}$$

This earns (2 marks).

**(ii)** $x - 9$ is a difference of two squares: $(\sqrt x)^2 - 3^2$.

$$\begin{aligned}
\lim_{x \to 9}\frac{x - 9}{\sqrt x - 3} &= \lim_{x \to 9}\frac{(\sqrt x - 3)(\sqrt x + 3)}{\sqrt x - 3} &&\text{cancel } \sqrt x - 3 \\
&= \lim_{x \to 9}(\sqrt x + 3) &&\text{put } x = 9 \text{ in} \\
&= \mathbf{6}
\end{aligned}$$

This earns (3 marks).

**(iii)** From the left, $2^2 + 1 = 5$. From the right, $7 - 2 = 5$. They agree, so the limit is $\mathbf{5}$ (2 marks).

The slope from the left is $2x = 4$, and from the right it is $-1$ (1 mark). They differ, so there is a corner, and $f$ is **not differentiable** at 2 (1 mark).

![The curve x² + 1 climbs to (2, 5), and the line 7 − x falls away from it. The two make a sharp corner.](../../mathematics/images/geg117-m3-corner.svg)

**Revise:** [[mathematics/06-calculus/02-calculus-1/02-limit-of-function/01-definition|The Limit of a Function]], [[mathematics/06-calculus/02-calculus-1/06-defining-derivative/01-definition|Defining the Derivative]].

</details>

### (b) Two breaks
<!-- q: open id="39e1700e" marks="6" -->

Find the two places where $f(x) = \dfrac{x^2 - 4}{x^2 - 5x + 6}$ is not continuous. For each one, say what kind of break it is, and whether a new value can repair it. (6 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
\frac{x^2 - 4}{x^2 - 5x + 6} &= \frac{(x - 2)(x + 2)}{(x - 2)(x - 3)} &&\text{cancel } x - 2 \text{, when } x \ne 2 \\
&= \frac{x + 2}{x - 3}
\end{aligned}$$

This earns (2 marks). The bottom of the first fraction is 0 at $x = 2$ and at $x = 3$.

- **At $x = 2$:** the limit is $\dfrac{2 + 2}{2 - 3} = \mathbf{-4}$. It exists, so this is a **removable** break. Setting $f(2) = -4$ repairs it (2 marks).
- **At $x = 3$:** the top goes to 5 and the bottom goes to 0, so $f$ grows without end. This is an **infinite** break, and no value can repair it (2 marks).

**Revise:** [[mathematics/06-calculus/02-calculus-1/04-continuity/01-definition|Continuity]].

</details>

## Question 2

### (a) A root from first principles
<!-- q: open id="1361616a" marks="6" -->

Use the definition of the derivative to differentiate $f(x) = \sqrt x$, for $x > 0$. (6 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
f'(x) &= \lim_{h \to 0}\frac{f(x + h) - f(x)}{h} &&\text{put } f \text{ in} \\
&= \lim_{h \to 0}\frac{\sqrt{x + h} - \sqrt x}{h} &&\text{multiply top and bottom by } \sqrt{x + h} + \sqrt x \\
&= \lim_{h \to 0}\frac{(x + h) - x}{h\left(\sqrt{x + h} + \sqrt x\right)} &&\text{subtract on the top, and cancel } h \\
&= \lim_{h \to 0}\frac{1}{\sqrt{x + h} + \sqrt x} &&\text{let } h \to 0 \\
&= \mathbf{\frac{1}{2\sqrt x}}
\end{aligned}$$

The definition earns (1 mark), putting $f$ in earns (1 mark), the algebra earns (3 marks), and the limit earns (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/06-defining-derivative/01-definition|Defining the Derivative]].

</details>

### (b) Rules together
<!-- q: open id="59709912" marks="9" -->

Differentiate, and simplify: (i) $y = x^3e^{2x}$, (ii) $y = \ln\dfrac{1 + x}{1 - x}$, (iii) $y = \sin^2 3x$. (9 marks)

<details><summary>Solution</summary>

**(i)** Product rule.

$$\begin{aligned}
\frac{dy}{dx} &= f'g + fg' &&\text{put } f = x^3 \text{ and } g = e^{2x} \text{ in} \\
&= 3x^2e^{2x} + 2x^3e^{2x} &&\text{take out } x^2e^{2x} \\
&= \mathbf{x^2(3 + 2x)e^{2x}}
\end{aligned}$$

This earns (3 marks).

**(ii)** Split the logarithm first: $y = \ln(1 + x) - \ln(1 - x)$ (1 mark).

$$\begin{aligned}
\frac{dy}{dx} &= \frac{1}{1 + x} + \frac{1}{1 - x} &&\text{use one bottom} \\
&= \frac{(1 - x) + (1 + x)}{(1 + x)(1 - x)} &&\text{add on the top, and multiply on the bottom} \\
&= \mathbf{\frac{2}{1 - x^2}}
\end{aligned}$$

This earns (2 marks).

**(iii)** Chain rule. The inside is $u = \sin 3x$, and $\dfrac{du}{dx} = 3\cos 3x$.

$$\begin{aligned}
\frac{dy}{dx} &= 2u \times \frac{du}{dx} &&\text{put } u \text{ and its derivative in} \\
&= 6\sin 3x\cos 3x &&2\sin A\cos A = \sin 2A \\
&= \mathbf{3\sin 6x}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]].

</details>

## Question 3

### (a) Rolle, twice
<!-- q: open id="d54a836a" marks="10" -->

(i) Show that Rolle's theorem applies to $f(x) = x + \dfrac4x$ on $[1, 4]$, and find $c$. (ii) Prove that $x^5 + 2x - 4 = 0$ has exactly one real solution. (10 marks)

<details><summary>Solution</summary>

**(i)** The only break in $f$ is at $x = 0$, which is outside $[1, 4]$. So $f$ is continuous and differentiable there (1 mark). $f(1) = 1 + 4 = 5$ and $f(4) = 4 + 1 = 5$, so the ends are equal ✓ (1 mark).

$$\begin{aligned}
f'(c) &= 0 &&\text{differentiate, and put } c \text{ in} \\
1 - \frac{4}{c^2} &= 0 &&\text{add } \tfrac{4}{c^2} \text{ to both sides, and multiply by } c^2 \\
c^2 &= 4 &&\text{take the square root of both sides} \\
c &= \pm2
\end{aligned}$$

This earns (2 marks). Only $\mathbf{c = 2}$ is between 1 and 4 (1 mark).

**(ii)** Let $g(x) = x^5 + 2x - 4$, which is a polynomial. $g(1) = -1$ and $g(2) = 32$. The sign changes, so by the **intermediate value theorem** there is at least one solution (2 marks).

Suppose that there were two. Then $g$ would be 0 at both, and by Rolle's theorem $g'(c) = 0$ for some $c$ between them (1 mark). But $g'(x) = 5x^4 + 2$, and $x^4$ is never negative, so $g'$ is always at least 2 (1 mark). That is a contradiction. So there is **exactly one** solution (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/09-mean-value-theorems/01-mean-value-theorems|The Mean Value Theorems]].

</details>

### (b) A growing shadow
<!-- q: open id="224dd2f3" marks="5" -->

A street lamp is 6 m high. A child 1.5 m tall walks straight away from it at 1.2 m/s. How fast is the child's shadow growing? (5 marks)

<details><summary>Solution</summary>

Let the child be $x$ from the lamp, with a shadow of length $s$. The big triangle and the small one have the same shape (1 mark):

$$\begin{aligned}
\frac{s}{1.5} &= \frac{x + s}{6} &&\text{multiply both sides by 6} \\
4s &= x + s &&\text{subtract } s \text{ from both sides} \\
3s &= x &&\text{divide both sides by 3} \\
s &= \frac x3
\end{aligned}$$

This earns (2 marks). Differentiate with respect to time:

$$\begin{aligned}
\frac{ds}{dt} &= \frac13 \times \frac{dx}{dt} &&\text{put } \tfrac{dx}{dt} = 1.2 \text{ in} \\
&= \mathbf{0.4 \text{ m/s}}
\end{aligned}$$

This earns (2 marks). It doesn't depend on where the child is.

![A 6 m lamp and a 1.5 m child. The light passes the top of the child's head and lands at the end of the shadow.](../../mathematics/images/geg117-m3-shadow.svg)

**Revise:** [[mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates|Applications of the Derivative]].

</details>

## Question 4

### (a) The best price for a plate
<!-- q: open id="97414e6c" marks="7" -->

A food seller sells 100 plates a day at ₦800 each. Every time the price goes up by ₦50, 5 fewer plates are sold. Which price brings in the most money in a day, and how much is it? (7 marks)

<details><summary>Solution</summary>

Let the price go up $n$ times. Then the price is $800 + 50n$, and the plates sold are $100 - 5n$ (2 marks).

$$\begin{aligned}
R &= (800 + 50n)(100 - 5n) &&\text{open the brackets} \\
&= 80{,}000 - 4000n + 5000n - 250n^2 &&\text{collect like terms} \\
&= 80{,}000 + 1000n - 250n^2
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\frac{dR}{dn} &= 1000 - 500n &&\text{at a maximum, this is 0} \\
500n &= 1000 &&\text{divide both sides by 500} \\
n &= 2
\end{aligned}$$

This earns (1 mark). $\dfrac{d^2R}{dn^2} = -500$ is negative, so it is a maximum (1 mark).

The price is $800 + 100 = \mathbf{₦900}$. Then 90 plates are sold, and $900 \times 90 = \mathbf{₦81{,}000}$ (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates|Applications of the Derivative]].

</details>

### (b) Up fast, down slowly
<!-- q: open id="c1324d8f" marks="8" -->

Sketch $y = xe^{-x}$. Show its turning point, its point of inflection and its asymptote. (8 marks)

<details><summary>Solution</summary>

**Turning point.** Product rule:

$$\begin{aligned}
\frac{dy}{dx} &= e^{-x} - xe^{-x} &&\text{take out } e^{-x} \\
&= (1 - x)e^{-x}
\end{aligned}$$

$e^{-x}$ is never 0, so $x = 1$ and $y = e^{-1} = 0.368$ (2 marks).

**Second derivative.** The product rule again:

$$\begin{aligned}
\frac{d^2y}{dx^2} &= -e^{-x} - (1 - x)e^{-x} &&\text{take out } e^{-x} \\
&= (x - 2)e^{-x}
\end{aligned}$$

At $x = 1$ it is negative, so $\mathbf{(1, 0.368)}$ is a maximum (1 mark). It changes sign at $x = 2$, where $y = 2e^{-2} = 0.271$. So $\mathbf{(2, 0.271)}$ is a point of inflection (1 mark).

**Asymptote.** As $x \to \infty$, $\dfrac{x}{e^x}$ is $\frac\infty\infty$. L'Hôpital's rule gives $\dfrac{1}{e^x} \to 0$. So $\mathbf{y = 0}$ is an asymptote on the right (1 mark). On the left, $y$ goes to $-\infty$.

The drawing earns (3 marks).

![The curve comes up from below on the left, passes through 0, peaks at (1, 0.368), bends the other way at (2, 0.271), and sinks towards the x-axis.](../../mathematics/images/geg117-m3-xex.svg)

**What to check in your drawing:** the curve passes through $(0, 0)$, peaks at $x = 1$, changes its bend at $x = 2$, and then gets closer and closer to the $x$-axis without touching it.

**Revise:** [[mathematics/06-calculus/02-calculus-1/10-curve-sketching/01-curve-sketching|Curve Sketching]].

</details>

## Question 5

### (a) Three undecided limits
<!-- q: open id="252ef5fa" marks="8" -->

Use L'Hôpital's rule to find (i) $\displaystyle\lim_{x \to 0}\frac{e^x - e^{-x}}{x}$, (ii) $\displaystyle\lim_{x \to \infty}\frac{x^2}{e^{3x}}$, (iii) $\displaystyle\lim_{x \to 0^+}x^x$. (8 marks)

<details><summary>Solution</summary>

**(i)** The form is $\frac00$.

$$\begin{aligned}
\lim_{x \to 0}\frac{e^x - e^{-x}}{x} &= \lim_{x \to 0}\frac{e^x + e^{-x}}{1} &&\text{put } x = 0 \text{ in} \\
&= \mathbf{2}
\end{aligned}$$

This earns (2 marks).

**(ii)** The form is $\frac\infty\infty$.

$$\begin{aligned}
\lim_{x \to \infty}\frac{x^2}{e^{3x}} &= \lim_{x \to \infty}\frac{2x}{3e^{3x}} &&\text{still } \tfrac\infty\infty \text{, so use the rule again} \\
&= \lim_{x \to \infty}\frac{2}{9e^{3x}} &&\text{let } x \to \infty \\
&= \mathbf{0}
\end{aligned}$$

This earns (3 marks).

**(iii)** The form is $0^0$. Call it $y$, so $\ln y = x\ln x$ (1 mark).

$$\begin{aligned}
\lim_{x \to 0^+}\ln y &= \lim_{x \to 0^+}\frac{\ln x}{\frac1x} &&\text{the form is } \tfrac{-\infty}{\infty} \text{, so use the rule} \\
&= \lim_{x \to 0^+}\frac{\frac1x}{-\frac{1}{x^2}} &&\text{turn the bottom over and multiply} \\
&= \lim_{x \to 0^+}(-x) &&\text{put } x = 0 \text{ in} \\
&= 0
\end{aligned}$$

This earns (1 mark). So the limit is $e^0 = \mathbf{1}$ (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/11-lhopitals-rule/01-lhopitals-rule|L'Hôpital's Rule]].

</details>

### (b) How good is the estimate?
<!-- q: open id="4099c0a2" marks="7" -->

(i) By differentiating, find the Maclaurin series of $\sin x$ up to $x^3$. (ii) Use it to estimate $\sin 0.4$ to 5 decimal places. (iii) The series has no $x^4$ term, so the remainder is $\dfrac{\cos c}{5!}x^5$ for some $c$. Use it to find a bound for the error. (7 marks)

<details><summary>Solution</summary>

**(i)** The derivatives of $\sin x$ are $\cos x$, $-\sin x$ and $-\cos x$. At 0 the function and these three are $0, 1, 0, -1$ (2 marks).

$$\begin{aligned}
f(x) &= f(0) + f'(0)x + \frac{f''(0)}{2!}x^2 + \frac{f'''(0)}{3!}x^3 + \cdots &&\text{put the values in} \\
\sin x &= \mathbf{x - \frac{x^3}{6} + \cdots}
\end{aligned}$$

This earns (1 mark).

**(ii)**

$$\begin{aligned}
\sin x &\approx x - \frac{x^3}{6} &&\text{put } x = 0.4 \text{ in} \\
\sin 0.4 &\approx 0.4 - \frac{0.064}{6} &&\text{divide, then subtract} \\
&= \mathbf{0.38933}
\end{aligned}$$

This earns (2 marks).

**(iii)** A cosine is never bigger than 1 in size.

$$\begin{aligned}
|R| &= \frac{|\cos c|}{5!}x^5 &&\text{put 1 in for } |\cos c| \text{, and } x = 0.4 \\
&\le \frac{0.01024}{120} &&\text{divide} \\
&= \mathbf{0.000085}
\end{aligned}$$

This earns (2 marks). The true value is 0.38942, so the error is about 0.00008 ✓.

**Revise:** [[mathematics/06-calculus/08-real-analysis/07-taylor-and-maclaurin-series-1|Taylor and Maclaurin Series 1]], [[mathematics/06-calculus/08-real-analysis/08-taylor-and-maclaurin-series-2|Taylor and Maclaurin Series 2]].

</details>

## Question 6

### (a) The chase
<!-- q: open id="b51e8c7d" marks="7" -->

A car passes a parked motorbike at a steady 20 m/s. At that moment the motorbike starts after it, speeding up at 4 m/s². (i) When does the motorbike catch the car, and how far have they gone? (ii) How fast is the motorbike moving then? (7 marks)

<details><summary>Solution</summary>

**(i)** The car: $s = 20t$ (1 mark). The motorbike: $s = ut + \frac12at^2 = 2t^2$ (1 mark). It catches the car when the two are equal.

$$\begin{aligned}
2t^2 &= 20t &&\text{bring everything to the left} \\
2t^2 - 20t &= 0 &&\text{take out } 2t \\
2t(t - 10) &= 0
\end{aligned}$$

$t = 0$ is the start, so it is $\mathbf{t = 10 \text{ s}}$ (2 marks). They have gone $20 \times 10 = \mathbf{200 \text{ m}}$ (1 mark).

**(ii)**

$$\begin{aligned}
v &= u + at &&\text{put the values in} \\
&= 0 + 4(10) &&\text{multiply} \\
&= \mathbf{40 \text{ m/s}}
\end{aligned}$$

This earns (2 marks). That is twice the speed of the car.

![Distance against time. The car is a straight line, and the motorbike is a curve that starts slowly and meets it at 10 s and 200 m.](../../mathematics/images/geg117-m3-chase.svg)

**Revise:** [[rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1|Kinematics of a Particle 1]].

</details>

### (b) There and back
<!-- q: open id="5f80f7c4" marks="8" -->

A toy train on a straight track is at $s = t^3 - 12t^2 + 36t$ centimetres after $t$ seconds, for $0 \le t \le 6$. Find (i) when it is at rest, and its acceleration at those times, (ii) the distance it travels in the 6 seconds, (iii) its velocity when its acceleration is 0. (8 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
v &= \frac{ds}{dt} &&\text{differentiate } s \\
&= 3t^2 - 24t + 36 &&\text{take out 3} \\
&= 3(t^2 - 8t + 12) &&\text{factorise} \\
&= 3(t - 2)(t - 6)
\end{aligned}$$

So it is at rest at $\mathbf{t = 2 \text{ s}}$ and $\mathbf{t = 6 \text{ s}}$ (2 marks). $a = 6t - 24$, which is $\mathbf{-12 \text{ cm/s}^2}$ at 2 s and $\mathbf{12 \text{ cm/s}^2}$ at 6 s (2 marks).

**(ii)** $s(0) = 0$, $s(2) = 32$ and $s(6) = 0$ (1 mark). So it goes 32 cm out and 32 cm back: $\mathbf{64 \text{ cm}}$ (1 mark).

**(iii)** $a = 0$ when $6t = 24$, so $t = 4$ (1 mark). Then $v = 48 - 96 + 36 = \mathbf{-12 \text{ cm/s}}$: it is on its way back (1 mark).

**Revise:** [[rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1|Kinematics of a Particle 1]].

</details>

## About this mock exam

We hold no past paper for GEG 117, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Between them, its six questions touch every topic in the course content. Every number is checked, and every picture drawn, by `scripts/diagrams/geg117_mocks.py`.
