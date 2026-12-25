---
id: ea0ef02a-c335-4b36-a48b-fa527d55d131
kind: exam
minutes: 120
choose: 4
---

# GEG 117 Mock Exam 2

Like Mock 1, this one covers all of GEG 117: limits, continuity, differentiability, the rules of differentiation, rates of change, maximum and minimum problems, the mean value theorems, curve sketching, L'Hôpital's rule, Maclaurin and Taylor series, and motion in a straight line. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Fill the hole, find the root
<!-- q: open id="6360ebdd" marks="8" -->

(i) A function is $f(x) = \dfrac{x^2 + x - 12}{x - 3}$ for $x \ne 3$, and $f(3) = k$. Find the $k$ that makes $f$ continuous at $x = 3$. (ii) Show that $e^x = 3 - x$ has a solution between 0 and 1. (8 marks)

<details><summary>Solution</summary>

**(i)** Continuous at 3 means that $\displaystyle\lim_{x \to 3}f(x) = f(3)$ (1 mark).

$$\begin{aligned}
\lim_{x \to 3}\frac{x^2 + x - 12}{x - 3} &= \lim_{x \to 3}\frac{(x - 3)(x + 4)}{x - 3} &&\text{cancel } x - 3 \\
&= \lim_{x \to 3}(x + 4) &&\text{put } x = 3 \text{ in} \\
&= 7
\end{aligned}$$

This earns (2 marks). So $\mathbf{k = 7}$ (1 mark).

**(ii)** Let $g(x) = e^x + x - 3$. A solution of the equation is a place where $g(x) = 0$ (1 mark).

- $g(0) = 1 + 0 - 3 = \mathbf{-2}$
- $g(1) = e + 1 - 3 = \mathbf{0.718}$ (1 mark)

$g$ is continuous, because $e^x$ and $x - 3$ are (1 mark). It goes from below 0 to above 0. So by the **intermediate value theorem**, it is 0 somewhere between 0 and 1 (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/04-continuity/01-definition|Continuity]].

</details>

### (b) A limit and a smooth join
<!-- q: open id="e347faef" marks="7" -->

(i) Find $\displaystyle\lim_{x \to 1}\frac{\frac{1}{x + 3} - \frac14}{x - 1}$. (ii) A function is $g(x) = x^2$ for $x \le 1$, and $g(x) = 2x - 1$ for $x > 1$. Is it differentiable at $x = 1$? (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\frac{\frac{1}{x + 3} - \frac14}{x - 1} &= \frac{4 - (x + 3)}{4(x + 3)(x - 1)} &&\text{subtract on the top} \\
&= \frac{-(x - 1)}{4(x + 3)(x - 1)} &&\text{cancel } x - 1 \\
&= \frac{-1}{4(x + 3)} &&\text{let } x \to 1 \\
&\to \mathbf{-\frac{1}{16}}
\end{aligned}$$

This earns (3 marks).

**(ii)** First, is it continuous? From the left, $1^2 = 1$. From the right, $2(1) - 1 = 1$. They meet ✓ (1 mark).

Now the slopes. From the left, $2x = 2$. From the right, 2 (2 marks). They are equal, so $g$ **is differentiable** at 1, and $\mathbf{g'(1) = 2}$ (1 mark).

![The curve x² runs into the line 2x − 1 at x = 1 with the same slope, so there is no corner.](../../mathematics/images/geg117-m2-join.svg)

**Revise:** [[mathematics/06-calculus/02-calculus-1/02-limit-of-function/01-definition|The Limit of a Function]], [[mathematics/06-calculus/02-calculus-1/06-defining-derivative/01-definition|Defining the Derivative]].

</details>

## Question 2

### (a) A promise about slopes
<!-- q: open id="abd1be36" marks="9" -->

(i) State the mean value theorem, and find its $c$ for $f(x) = \ln x$ on $[1, e]$. (ii) Use the theorem to prove that $|\sin b - \sin a| \le |b - a|$ for all $a$ and $b$. (9 marks)

<details><summary>Solution</summary>

**(i)** If $f$ is continuous on $[a, b]$ and differentiable on $(a, b)$, then some $c$ between $a$ and $b$ has $f'(c) = \dfrac{f(b) - f(a)}{b - a}$ (2 marks).

$\ln x$ is continuous and differentiable for every positive $x$ ✓ (1 mark).

$$\begin{aligned}
f'(c) &= \frac{f(b) - f(a)}{b - a} &&\text{put the values in} \\
\frac1c &= \frac{1 - 0}{e - 1} &&\text{turn both sides upside down} \\
c &= \mathbf{e - 1}
\end{aligned}$$

This earns (2 marks). It is about 1.72, which is between 1 and 2.72 ✓.

**(ii)** If $a = b$, both sides are 0. If not, use $f(x) = \sin x$, which is smooth everywhere (1 mark).

$$\begin{aligned}
\frac{\sin b - \sin a}{b - a} &= \cos c &&\text{take the size of both sides} \\
\frac{|\sin b - \sin a|}{|b - a|} &= |\cos c| &&\text{a cosine is never bigger than 1 in size} \\
\frac{|\sin b - \sin a|}{|b - a|} &\le 1 &&\text{multiply both sides by } |b - a| \\
|\sin b - \sin a| &\;\mathbf{\le |b - a|}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[mathematics/06-calculus/02-calculus-1/09-mean-value-theorems/01-mean-value-theorems|The Mean Value Theorems]].

</details>

### (b) Blowing up a balloon
<!-- q: open id="1bcc3e09" marks="6" -->

Air goes into a round balloon at 100 cm³ per second. When the radius is 5 cm, how fast is (i) the radius growing, (ii) the surface area growing? Use $V = \frac43\pi r^3$ and $A = 4\pi r^2$. (6 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
V &= \frac43\pi r^3 &&\text{differentiate with respect to time} \\
\frac{dV}{dt} &= 4\pi r^2 \times \frac{dr}{dt} &&\text{put } \tfrac{dV}{dt} = 100 \text{ and } r = 5 \text{ in} \\
100 &= 100\pi \times \frac{dr}{dt} &&\text{divide both sides by } 100\pi \\
\frac{dr}{dt} &= \frac1\pi &&\text{work it out} \\
&= \mathbf{0.318 \text{ cm/s}}
\end{aligned}$$

This earns (3 marks).

**(ii)**

$$\begin{aligned}
A &= 4\pi r^2 &&\text{differentiate with respect to time} \\
\frac{dA}{dt} &= 8\pi r \times \frac{dr}{dt} &&\text{put } r = 5 \text{ and } \tfrac{dr}{dt} = \tfrac1\pi \text{ in} \\
&= 40\pi \times \frac1\pi &&\text{cancel } \pi \\
&= \mathbf{40 \text{ cm}^2\text{/s}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates|Applications of the Derivative]].

</details>

## Question 3

### (a) Two numbers
<!-- q: open id="8d0bc6a4" marks="6" -->

Two positive numbers $x$ and $y$ add up to 30. Find the numbers that make $x^2y$ as big as possible, and find that biggest value. (6 marks)

<details><summary>Solution</summary>

$y = 30 - x$, so $P = x^2(30 - x) = 30x^2 - x^3$, with $x$ between 0 and 30 (2 marks).

$$\begin{aligned}
\frac{dP}{dx} &= 60x - 3x^2 &&\text{at a maximum, this is 0} \\
0 &= 3x(20 - x)
\end{aligned}$$

$x$ is positive, so $x = 20$ (2 marks). $\dfrac{d^2P}{dx^2} = 60 - 6x = -60$ there, which is negative, so it is a maximum (1 mark).

So $\mathbf{x = 20}$, $\mathbf{y = 10}$, and $P = 400 \times 10 = \mathbf{4000}$ (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates|Applications of the Derivative]].

</details>

### (b) A curve with a slanted guide
<!-- q: open id="7b6e030d" marks="9" -->

Sketch $y = \dfrac{x^2}{x - 1}$. Show its turning points and both asymptotes. You may use $\dfrac{x^2}{x - 1} = x + 1 + \dfrac{1}{x - 1}$. (9 marks)

<details><summary>Solution</summary>

**Asymptotes.** The bottom is 0 at $x = 1$, so $\mathbf{x = 1}$ is a vertical asymptote (1 mark). For big $x$, $\dfrac{1}{x - 1}$ goes to 0, so $\mathbf{y = x + 1}$ is a slant asymptote (1 mark).

**Turning points.**

$$\begin{aligned}
\frac{dy}{dx} &= \frac{2x(x - 1) - x^2}{(x - 1)^2} &&\text{open the bracket, and collect} \\
&= \frac{x^2 - 2x}{(x - 1)^2} &&\text{take out } x \\
&= \frac{x(x - 2)}{(x - 1)^2}
\end{aligned}$$

This earns (2 marks). It is 0 at $x = 0$, where $y = 0$, and at $x = 2$, where $y = 4$ (1 mark).

From $1 + x + (x - 1)^{-1}$, $\dfrac{d^2y}{dx^2} = \dfrac{2}{(x - 1)^3}$. At $x = 0$ it is $-2$, so $\mathbf{(0, 0)}$ is a maximum. At $x = 2$ it is $2$, so $\mathbf{(2, 4)}$ is a minimum (1 mark).

The drawing earns (3 marks).

![Two branches. The left one peaks at (0, 0) and dives beside x = 1. The right one comes down beside x = 1, turns at (2, 4), and follows the line y = x + 1.](../../mathematics/images/geg117-m2-slant.svg)

**What to check in your drawing:** both asymptotes drawn as dashed lines, a left branch below the slanted line with its top at $(0, 0)$, and a right branch above the slanted line with its bottom at $(2, 4)$. The minimum is higher than the maximum, and that is fine, because the curve is broken at $x = 1$.

**Revise:** [[mathematics/06-calculus/02-calculus-1/10-curve-sketching/01-curve-sketching|Curve Sketching]].

</details>

## Question 4

### (a) Three more derivatives
<!-- q: open id="bb3d7619" marks="8" -->

(i) Differentiate $y = \ln(\sin x)$. (ii) Differentiate $y = xe^{-x^2}$. (iii) Use $\tan x = \dfrac{\sin x}{\cos x}$ to show that $\dfrac{d}{dx}\tan x = \sec^2x$. (8 marks)

<details><summary>Solution</summary>

**(i)** Chain rule. The inside is $u = \sin x$.

$$\begin{aligned}
\frac{dy}{dx} &= \frac1u \times \frac{du}{dx} &&\text{put } u = \sin x \text{ in} \\
&= \frac{\cos x}{\sin x} &&\text{cosine over sine is cotangent} \\
&= \mathbf{\cot x}
\end{aligned}$$

This earns (2 marks).

**(ii)** Product rule, with the chain rule for $e^{-x^2}$, whose derivative is $-2xe^{-x^2}$ (1 mark).

$$\begin{aligned}
\frac{dy}{dx} &= f'g + fg' &&\text{put the parts in} \\
&= e^{-x^2} + x\left(-2xe^{-x^2}\right) &&\text{take out } e^{-x^2} \\
&= \mathbf{(1 - 2x^2)e^{-x^2}}
\end{aligned}$$

This earns (2 marks).

**(iii)**

$$\begin{aligned}
\frac{d}{dx}\tan x &= \frac{f'g - fg'}{g^2} &&\text{put } f = \sin x \text{ and } g = \cos x \text{ in} \\
&= \frac{\cos x\cos x - \sin x(-\sin x)}{\cos^2x} &&\text{multiply} \\
&= \frac{\cos^2x + \sin^2x}{\cos^2x} &&\text{the top is 1} \\
&= \frac{1}{\cos^2x} &&\text{one over cosine is secant} \\
&= \mathbf{\sec^2x}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]].

</details>

### (b) It fits the equation
<!-- q: open id="59977086" marks="7" -->

If $y = e^{2x}\sin x$, show that $\dfrac{d^2y}{dx^2} - 4\dfrac{dy}{dx} + 5y = 0$. (7 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
\frac{dy}{dx} &= f'g + fg' &&\text{put } f = e^{2x} \text{ and } g = \sin x \text{ in} \\
&= 2e^{2x}\sin x + e^{2x}\cos x &&\text{take out } e^{2x} \\
&= \mathbf{e^{2x}(2\sin x + \cos x)}
\end{aligned}$$

This earns (2 marks). The product rule again:

$$\begin{aligned}
\frac{d^2y}{dx^2} &= 2e^{2x}(2\sin x + \cos x) + e^{2x}(2\cos x - \sin x) &&\text{collect like terms} \\
&= \mathbf{e^{2x}(3\sin x + 4\cos x)}
\end{aligned}$$

This earns (3 marks). Now put all three in, with $e^{2x}$ taken out:

$$\begin{aligned}
\frac{d^2y}{dx^2} - 4\frac{dy}{dx} + 5y &= e^{2x}(3\sin x + 4\cos x - 8\sin x - 4\cos x + 5\sin x) &&\text{collect like terms} \\
&= e^{2x} \times 0 &&\text{multiply} \\
&= \mathbf{0}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]].

</details>

## Question 5

### (a) Three races
<!-- q: open id="3e24569a" marks="8" -->

Use L'Hôpital's rule to find (i) $\displaystyle\lim_{x \to 1}\frac{x^5 - 1}{x^2 - 1}$, (ii) $\displaystyle\lim_{x \to 0}\left(\frac1x - \frac{1}{\sin x}\right)$, (iii) $\displaystyle\lim_{x \to \infty}\left(1 + \frac4x\right)^x$. (8 marks)

<details><summary>Solution</summary>

**(i)** The form is $\frac00$.

$$\begin{aligned}
\lim_{x \to 1}\frac{x^5 - 1}{x^2 - 1} &= \lim_{x \to 1}\frac{5x^4}{2x} &&\text{put } x = 1 \text{ in} \\
&= \mathbf{\frac52}
\end{aligned}$$

This earns (2 marks).

**(ii)** The form is $\infty - \infty$, so use one bottom.

$$\begin{aligned}
\lim_{x \to 0}\left(\frac1x - \frac{1}{\sin x}\right) &= \lim_{x \to 0}\frac{\sin x - x}{x\sin x} &&\text{this is } \tfrac00 \text{, so use the rule} \\
&= \lim_{x \to 0}\frac{\cos x - 1}{\sin x + x\cos x} &&\text{still } \tfrac00 \text{, so use the rule again} \\
&= \lim_{x \to 0}\frac{-\sin x}{2\cos x - x\sin x} &&\text{put } x = 0 \text{ in} \\
&= \mathbf{0}
\end{aligned}$$

This earns (3 marks).

**(iii)** The form is $1^\infty$. Call it $y$, so $\ln y = x\ln\left(1 + \dfrac4x\right)$.

$$\begin{aligned}
\lim_{x \to \infty}\ln y &= \lim_{x \to \infty}\frac{\ln\left(1 + \frac4x\right)}{\frac1x} &&\text{this is } \tfrac00 \text{, so use the rule} \\
&= \lim_{x \to \infty}\frac{\frac{1}{1 + \frac4x} \times \left(-\frac{4}{x^2}\right)}{-\frac{1}{x^2}} &&\text{cancel } -\tfrac{1}{x^2} \\
&= \lim_{x \to \infty}\frac{4}{1 + \frac4x} &&\text{let } x \to \infty \\
&= 4
\end{aligned}$$

This earns (2 marks). So the limit is $\mathbf{e^4}$ (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/11-lhopitals-rule/01-lhopitals-rule|L'Hôpital's Rule]].

</details>

### (b) One degree past 60°
<!-- q: open id="6a8ec0ee" marks="7" -->

Write the Taylor series of $\cos x$ about $x = \dfrac\pi3$, up to the squared term. Use it to estimate $\cos 61°$ to 4 decimal places. (7 marks)

<details><summary>Solution</summary>

$f = \cos x$, $f' = -\sin x$ and $f'' = -\cos x$. At $\dfrac\pi3$ they are $\dfrac12$, $-\dfrac{\sqrt3}{2}$ and $-\dfrac12$ (2 marks).

$$\begin{aligned}
f(x) &\approx f(a) + f'(a)(x - a) + \frac{f''(a)}{2!}(x - a)^2 &&\text{put the values in} \\
\cos x &\approx \mathbf{\frac12 - \frac{\sqrt3}{2}\left(x - \frac\pi3\right) - \frac14\left(x - \frac\pi3\right)^2}
\end{aligned}$$

This earns (2 marks). The step is $1° = \dfrac{\pi}{180} = 0.01745$ radians (1 mark).

$$\begin{aligned}
\cos 61° &\approx 0.5 - 0.8660(0.01745) - 0.25(0.01745)^2 &&\text{multiply} \\
&= 0.5 - 0.01511 - 0.00008 &&\text{subtract} \\
&= \mathbf{0.4848}
\end{aligned}$$

This earns (2 marks). The calculator gives 0.4848 too.

**Revise:** [[mathematics/06-calculus/08-real-analysis/08-taylor-and-maclaurin-series-2|Taylor and Maclaurin Series 2]].

</details>

## Question 6

### (a) Straight up
<!-- q: open id="15515d74" marks="8" -->

A ball is thrown straight up from the ground at 25 m/s. Take $g = 10$ m/s². Find (i) its greatest height, (ii) how long it is in the air, (iii) the two times when it is 20 m high. (8 marks)

<details><summary>Solution</summary>

Take up as positive, so $a = -10$ and $u = 25$.

**(i)** At the top, $v = 0$.

$$\begin{aligned}
v^2 &= u^2 + 2as &&\text{put the values in} \\
0 &= 625 - 20s &&\text{add } 20s \text{, then divide by 20} \\
s &= \mathbf{31.25 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**(ii)** It is back on the ground when $s = 0$.

$$\begin{aligned}
s &= ut + \tfrac12at^2 &&\text{put the values in} \\
0 &= 25t - 5t^2 &&\text{take out } 5t \\
0 &= 5t(5 - t)
\end{aligned}$$

$t = 0$ is the throw, so it is in the air for $\mathbf{5 \text{ s}}$ (3 marks).

**(iii)**

$$\begin{aligned}
20 &= 25t - 5t^2 &&\text{bring everything to the left} \\
5t^2 - 25t + 20 &= 0 &&\text{divide both sides by 5} \\
t^2 - 5t + 4 &= 0 &&\text{factorise} \\
(t - 1)(t - 4) &= 0
\end{aligned}$$

So $\mathbf{t = 1 \text{ s}}$ on the way up, and $\mathbf{t = 4 \text{ s}}$ on the way down (3 marks).

![Height against time: 20 m at 1 s, 31.25 m at 2.5 s, 20 m again at 4 s, and the ground at 5 s.](../../mathematics/images/geg117-m2-ball.svg)

**Revise:** [[rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1|Kinematics of a Particle 1]].

</details>

### (b) A piston
<!-- q: open id="e5ea0ae7" marks="7" -->

A piston moves on a straight line, and after $t$ seconds it is at $s = 5\sin 2t$ centimetres. (i) Find its velocity and its acceleration. (ii) Show that $a = -4s$. (iii) Find its greatest speed, and where it is then. (7 marks)

<details><summary>Solution</summary>

**(i)** Differentiate twice, with the chain rule.

$$\begin{aligned}
v &= \frac{ds}{dt} &&\text{differentiate } s \\
&= \mathbf{10\cos 2t \text{ cm/s}}
\end{aligned}$$

$$\begin{aligned}
a &= \frac{dv}{dt} &&\text{differentiate } v \\
&= \mathbf{-20\sin 2t \text{ cm/s}^2}
\end{aligned}$$

This earns (3 marks).

**(ii)** $-20\sin 2t = -4 \times 5\sin 2t$, and $5\sin 2t$ is $s$. So $\mathbf{a = -4s}$ (2 marks).

**(iii)** A cosine is never bigger than 1 in size, so the greatest speed is $\mathbf{10 \text{ cm/s}}$ (1 mark). Then $\cos 2t = \pm1$, so $\sin 2t = 0$ and $\mathbf{s = 0}$: it is in the middle (1 mark).

**Revise:** [[rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1|Kinematics of a Particle 1]].

</details>

## About this mock exam

We hold no past paper for GEG 117, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Between them, its six questions touch every topic in the course content. Every number is checked, and every picture drawn, by `scripts/diagrams/geg117_mocks.py`.
