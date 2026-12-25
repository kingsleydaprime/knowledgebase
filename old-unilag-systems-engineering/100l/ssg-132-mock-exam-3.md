---
id: 6339f9e7-c567-447a-a86c-4db1ab375050
kind: exam
minutes: 120
choose: 4
---

# SSG 132 Mock Exam 3

This mock covers all of SSG 132: operations on sets and the axioms of set theory; vectors, resultants and direction cosines; limits, continuity and differentiability; derivatives, rates of change, and greatest and least values; the mean value theorems, curve sketching and L'Hôpital's rule; vector functions, Maclaurin and Taylor series; and forces in equilibrium, Lami's theorem, the polygon of forces, distributed forces, centroids and motion in a straight line. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) A rocket's direction
<!-- q: open id="57f1a84b" marks="5" -->

A model rocket starts with a velocity of $7\,\mathbf k$ m/s. Its acceleration is $\mathbf a = 2\,\mathbf i + 2t\,\mathbf j$ m/s². When $t = 2$ s, find (i) its velocity, (ii) its speed, (iii) the direction cosines of the way it is moving. (5 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\mathbf v &= \int\mathbf a\,dt &&\text{put } \mathbf a \text{ in, and integrate} \\
&= 2t\,\mathbf i + t^2\,\mathbf j + \mathbf C &&\mathbf v = 7\,\mathbf k \text{ at } t = 0 \text{, so } \mathbf C = 7\,\mathbf k \\
&= 2t\,\mathbf i + t^2\,\mathbf j + 7\,\mathbf k &&\text{put } t = 2 \text{ in} \\
&= \mathbf{(4, 4, 7) \text{ m/s}}
\end{aligned}$$

This earns (3 marks).

**(ii)** $\sqrt{16 + 16 + 49} = \mathbf{9 \text{ m/s}}$ (1 mark).

**(iii)** Divide each component by the length: $\mathbf{\left(\frac49, \frac49, \frac79\right)}$ (1 mark).

**Revise:** [[mathematics/06-calculus/07-vector-calculus/01-vector-functions|Vector Functions]], [[mathematics/04-linear-algebra/02-vectors/05-direction-cosines|Direction Cosines]], [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1]].

</details>

### (b) The cheapest tin
<!-- q: open id="69eb10ea" marks="5" -->

A closed tin must hold $250\pi$ cm³. Find the radius and the height that use the least metal. (5 marks)

<details><summary>Solution</summary>

**Knowns:** $\pi r^2h = 250\pi$, so $h = \dfrac{250}{r^2}$ (1 mark). **Unknown:** the $r$ that makes the surface $S$ least.

$$\begin{aligned}
S &= 2\pi r^2 + 2\pi rh &&\text{put } h = 250/r^2 \text{ in} \\
&= 2\pi r^2 + \frac{500\pi}{r} &&\text{differentiate} \\
\frac{dS}{dr} &= 4\pi r - \frac{500\pi}{r^2} &&\text{put it equal to 0, and multiply by } r^2/4\pi \\
r^3 &= 125 &&\text{take the cube root} \\
r &= \mathbf{5 \text{ cm}}
\end{aligned}$$

This earns (2 marks). Then $h = \dfrac{250}{25} = \mathbf{10 \text{ cm}}$ (1 mark).

The second derivative is $4\pi + \dfrac{1000\pi}{r^3}$, which is positive, so it is a **minimum** (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates|Applications of Derivatives]].

</details>

### (c) Blowing up a balloon
<!-- q: open id="244eb063" marks="5" -->

Air goes into a round balloon at 100 cm³/s. When its radius is 5 cm, how fast are (i) the radius and (ii) the surface area growing? For a sphere, $V = \frac43\pi r^3$ and $S = 4\pi r^2$. (5 marks)

<details><summary>Solution</summary>

**(i)** **Knowns:** $\dfrac{dV}{dt} = 100$, $r = 5$. **Unknown:** $\dfrac{dr}{dt} = ?$

$$\begin{aligned}
V &= \tfrac43\pi r^3 &&\text{differentiate both sides with respect to } t \\
\frac{dV}{dt} &= 4\pi r^2\,\frac{dr}{dt} &&\text{divide both sides by } 4\pi r^2 \\
\frac{dr}{dt} &= \frac{100}{4\pi \times 25} &&\text{divide} \\
&= \mathbf{0.318 \text{ cm/s}}
\end{aligned}$$

This earns (3 marks).

**(ii)** $\dfrac{dS}{dt} = 8\pi r\dfrac{dr}{dt} = 8\pi \times 5 \times 0.3183$ (1 mark) $= \mathbf{40 \text{ cm}^2/\text{s}}$ (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates|Applications of Derivatives]].

</details>

## Question 2

### (a) Three subjects
<!-- q: open id="fb5fdaf2" marks="5" -->

Of 80 students, 40 take Maths, 35 Physics and 30 Chemistry. 15 take Maths and Physics, 12 Maths and Chemistry, 10 Physics and Chemistry, and 6 take all three. (i) Draw a Venn diagram. How many take (ii) none of them, (iii) exactly one? (5 marks)

<details><summary>Solution</summary>

**(i)** Start in the middle with 6. The overlaps of two only are $15 - 6 = 9$, $12 - 6 = 6$ and $10 - 6 = 4$ (1 mark). Then Maths only is $40 - 9 - 6 - 6 = 19$, Physics only $35 - 9 - 4 - 6 = 16$, and Chemistry only $30 - 6 - 4 - 6 = 14$ (1 mark).

![Three circles with 19, 16 and 14 in one only, 9, 6 and 4 in two, 6 in the middle and 6 outside.](../../mathematics/images/s132-m3-venn.svg)

**(ii)** All seven parts add up to $19 + 16 + 14 + 9 + 6 + 4 + 6 = 74$ (1 mark). So $80 - 74 = \mathbf{6}$ take none (1 mark).

**(iii)** $19 + 16 + 14 = \mathbf{49}$ (1 mark).

**Revise:** [[mathematics/01-core/01-numbers/04-sets/01-sets|Sets]].

</details>

### (b) Building with axioms
<!-- q: open id="3f446e60" marks="5" -->

In set theory, $0 = \emptyset$ and the next number after $n$ is $n \cup \{n\}$. (i) Write 4 as a set of earlier numbers. (ii) Is $2 \in 4$? Is $2 \subseteq 4$? (iii) $A$ and $B$ are sets. Which axiom shows that $A \setminus B$ is a set? Write it in the way the axiom allows. (5 marks)

<details><summary>Solution</summary>

**(i)** $4 = 3 \cup \{3\} = \mathbf{\{0, 1, 2, 3\}}$ (1 mark).

**(ii)** 2 is one of the elements of 4, so **yes, $2 \in 4$** (1 mark). Also $2 = \{0, 1\}$, and both 0 and 1 are in 4, so **yes, $2 \subseteq 4$** (1 mark).

**(iii)** The axiom of **separation** (1 mark). Start inside $A$, and pick: $\mathbf{A \setminus B = \{x \in A \mid x \notin B\}}$ (1 mark).

**Revise:** [[mathematics/02-discrete-math/11-axiomatic-set-theory|Axiomatic Set Theory]].

</details>

### (c) A bound without a calculator
<!-- q: open id="5e5e8863" marks="5" -->

Use the mean value theorem to prove that $\sqrt{1 + x} < 1 + \dfrac x2$ for every $x > 0$. (5 marks)

<details><summary>Solution</summary>

Let $f(t) = \sqrt{1 + t}$ on $[0, x]$. It is continuous there and differentiable inside (1 mark), with $f'(t) = \dfrac{1}{2\sqrt{1 + t}}$ (1 mark).

$$\begin{aligned}
\frac{f(x) - f(0)}{x - 0} &= f'(c) &&\text{put the function in} \\
\frac{\sqrt{1 + x} - 1}{x} &= \frac{1}{2\sqrt{1 + c}}
\end{aligned}$$

This is true for some $c$ between 0 and $x$ (1 mark).

Because $c > 0$, $\sqrt{1 + c} > 1$, so the right side is **less than $\frac12$** (1 mark). Multiply by $x$, which is positive, and add 1: $\mathbf{\sqrt{1 + x} < 1 + \dfrac x2}$ (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/09-mean-value-theorems/01-mean-value-theorems|The Mean Value Theorems]].

</details>

## Question 3

### (a) A limit, and a hidden root
<!-- q: open id="bcd0e52d" marks="5" -->

(i) Find $\displaystyle\lim_{x\to4}\frac{\sqrt x - 2}{x - 4}$. (ii) Show that $x^3 + x - 5 = 0$ has a solution between 1 and 2. (5 marks)

<details><summary>Solution</summary>

**(i)** The bottom is $x - 4 = (\sqrt x - 2)(\sqrt x + 2)$ (1 mark). Cancel, which leaves $\dfrac{1}{\sqrt x + 2}$. At $x = 4$ this is $\mathbf{\frac14}$ (1 mark).

**(ii)** Let $f(x) = x^3 + x - 5$. Then $f(1) = -3$ and $f(2) = 5$ (1 mark). $f$ is a polynomial, so it is **continuous** (1 mark). By the **intermediate value theorem** it must pass through 0 on its way from $-3$ to 5 (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/02-limit-of-function/01-definition|Limit of a Function]], [[mathematics/06-calculus/02-calculus-1/04-continuity/01-definition|Continuity]].

</details>

### (b) A root from first principles
<!-- q: open id="392e0385" marks="5" -->

(i) Differentiate $f(x) = \sqrt x$ from first principles. (ii) Show that $f$ is not differentiable at $x = 0$. (5 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
f'(x) &= \lim_{h\to0}\frac{\sqrt{x + h} - \sqrt x}{h} &&\text{multiply top and bottom by } \sqrt{x + h} + \sqrt x \\
&= \lim_{h\to0}\frac{(x + h) - x}{h(\sqrt{x + h} + \sqrt x)} &&\text{the top is } h \text{, so cancel it} \\
&= \lim_{h\to0}\frac{1}{\sqrt{x + h} + \sqrt x} &&\text{let } h \text{ go to 0} \\
&= \mathbf{\frac{1}{2\sqrt x}}
\end{aligned}$$

This earns (3 marks).

**(ii)** At 0 the slope from 0 to $h$ is $\dfrac{\sqrt h}{h} = \dfrac{1}{\sqrt h}$ (1 mark). As $h$ goes to 0 it grows without end, so **there is no limit**, and no derivative there (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/06-defining-derivative/01-definition|Defining the Derivative]].

</details>

### (c) Three derivatives
<!-- q: open id="be6fd422" marks="5" -->

Differentiate (i) $e^{3x}\cos x$, (ii) $(x^2 + 3)^5$, (iii) $\dfrac{\ln x}{x^2}$. (5 marks)

<details><summary>Solution</summary>

**(i)** The product rule:

$$\begin{aligned}
(uv)' &= u'v + uv' &&\text{put } u = e^{3x} \text{ and } v = \cos x \text{ in} \\
&= 3e^{3x}\cos x - e^{3x}\sin x &&\text{take out } e^{3x} \\
&= \mathbf{e^{3x}(3\cos x - \sin x)}
\end{aligned}$$

This earns (2 marks).

**(ii)** The chain rule: $5(x^2 + 3)^4 \times 2x = \mathbf{10x(x^2 + 3)^4}$ (1 mark).

**(iii)** The quotient rule:

$$\begin{aligned}
\left(\frac uv\right)' &= \frac{u'v - uv'}{v^2} &&\text{put } u = \ln x \text{ and } v = x^2 \text{ in} \\
&= \frac{x - 2x\ln x}{x^4} &&\text{divide the top and the bottom by } x \\
&= \mathbf{\frac{1 - 2\ln x}{x^3}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]].

</details>

## Question 4

### (a) A curve like a W
<!-- q: open id="4242f754" marks="8" -->

For $y = x^4 - 2x^2$, find (i) where it meets the $x$ axis, (ii) its turning points, and which kind each one is, (iii) its points of inflection. (iv) Sketch it. (8 marks)

<details><summary>Solution</summary>

**(i)** $y = x^2(x^2 - 2)$, so $\mathbf{x = 0}$ and $\mathbf{x = \pm1.41}$ (1 mark).

**(ii)**

$$\begin{aligned}
\frac{dy}{dx} &= 4x^3 - 4x &&\text{put it equal to 0, and factorise} \\
0 &= 4x(x - 1)(x + 1) &&\text{read off the roots} \\
x &= 0,\ 1 \text{ or } -1
\end{aligned}$$

This earns (2 marks). Also $\dfrac{d^2y}{dx^2} = 12x^2 - 4$. At 0 it is $-4$, so $\mathbf{(0, 0)}$ is a **maximum** (1 mark). At $\pm1$ it is 8, so $\mathbf{(1, -1)}$ and $\mathbf{(-1, -1)}$ are **minimums** (1 mark).

**(iii)** $12x^2 = 4$ gives $x = \pm0.577$ (1 mark), and the sign changes at both. There $y = \frac19 - \frac23 = -\frac59$, so they are $\mathbf{(\pm0.577, -0.556)}$ (1 mark).

**(iv)** A **W shape**, the same on both sides of the $y$ axis (1 mark).

![The W-shaped curve: a maximum at the origin and minimums at (1, −1) and (−1, −1).](../../mathematics/images/s132-m3-w.svg)

**Revise:** [[mathematics/06-calculus/02-calculus-1/10-curve-sketching/01-curve-sketching|Curve Sketching]].

</details>

### (b) A race, and a wave
<!-- q: open id="d94d08c4" marks="7" -->

(i) Find $\displaystyle\lim_{x\to\infty}\frac{x^2}{e^x}$. (ii) Find the Maclaurin series of $\cos x$ as far as $x^4$, showing where each number comes from. (iii) Use it to estimate $\cos0.5$ to 4 decimal places. (7 marks)

<details><summary>Solution</summary>

**(i)** Both go to infinity, so L'Hôpital's rule may be used (1 mark).

$$\begin{aligned}
\lim_{x\to\infty}\frac{x^2}{e^x} &= \lim_{x\to\infty}\frac{2x}{e^x} &&\text{still infinity over infinity, so differentiate again} \\
&= \lim_{x\to\infty}\frac{2}{e^x} &&\text{the bottom grows without end} \\
&= \mathbf{0}
\end{aligned}$$

This earns (2 marks).

**(ii)** The derivatives of $\cos x$ are $-\sin x$, $-\cos x$, $\sin x$ and $\cos x$. At 0, the function and these four are $1, 0, -1, 0, 1$ (1 mark).

$$\begin{aligned}
f(x) &= f(0) + xf'(0) + \frac{x^2}{2!}f''(0) + \frac{x^3}{3!}f'''(0) + \frac{x^4}{4!}f''''(0) + \ldots &&\text{put the values in} \\
\cos x &= \mathbf{1 - \frac{x^2}{2} + \frac{x^4}{24} - \ldots}
\end{aligned}$$

This earns (2 marks).

**(iii)** $1 - 0.125 + 0.0026 = \mathbf{0.8776}$ (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/11-lhopitals-rule/01-lhopitals-rule|L'Hôpital's Rule]], [[mathematics/06-calculus/08-real-analysis/07-taylor-and-maclaurin-series-1|Taylor and Maclaurin Series 1]].

</details>

## Question 5

### (a) A box on a smooth ramp
<!-- q: open id="c80ad008" marks="5" -->

A box of weight 130 N is held still on a smooth ramp by a rope along the slope. The ramp rises 5 m for every 13 m along it. (i) Write down the conditions for coplanar forces to be in equilibrium. Find (ii) the tension, (iii) the push of the ramp. (5 marks)

<details><summary>Solution</summary>

**(i)** $\sum F_x = 0$, $\sum F_y = 0$ and $\sum M = 0$: **the parts in two directions add up to zero, and so do the moments about any one point** (2 marks).

**(ii)** $\sin\theta = \frac{5}{13}$, so $\cos\theta = \frac{12}{13}$ (1 mark). Along the slope:

$$T = W\sin\theta = 130 \times \tfrac{5}{13} = \mathbf{50 \text{ N}}$$

This earns (1 mark).

**(iii)** At right angles to the slope: $N = W\cos\theta = 130 \times \frac{12}{13} = \mathbf{120 \text{ N}}$ (1 mark).

**Revise:** [[statics/02-equilibrium-of-coplanar-forces|Equilibrium of Coplanar Forces]].

</details>

### (b) Three strings on a ring
<!-- q: open id="45008b12" marks="5" -->

Three strings pull on a small ring, which stays still. The angle between $P$ and $Q$ is 100°, between $Q$ and $R$ it is 120°, and between $R$ and $P$ it is 140°. $R = 50$ N. Find $P$ and $Q$. (5 marks)

<details><summary>Solution</summary>

![The ring with P, Q and R, and the angles 100°, 120° and 140° between them.](../../statics/images/s132-m3-ring.svg)

Each force goes with the angle between the **other two**: $P$ with 120°, $Q$ with 140° and $R$ with 100° (2 marks).

$$\begin{aligned}
\frac{P}{\sin120°} = \frac{Q}{\sin140°} &= \frac{R}{\sin100°} &&\text{put } R = 50 \text{ in} \\
&= 50.77 &&\text{multiply by each sine} \\
P = 50.77\sin120° &= \mathbf{44.0 \text{ N}} &&\text{do the same for } Q \\
Q = 50.77\sin140° &= \mathbf{32.6 \text{ N}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[statics/03-lamis-theorem-and-the-polygon-of-forces|Lami's Theorem and the Polygon of Forces]].

</details>

### (c) Close the polygon
<!-- q: open id="a0077aec" marks="5" -->

Forces of 12 N east, 20 N north, 5 N west and 4 N north act at a point. (i) Find their resultant. (ii) A fifth force keeps the point still. Find it, and say what the five arrows look like when they are drawn tip to tail. (5 marks)

<details><summary>Solution</summary>

**(i)** East: $R_x = 12 - 5 = 7$ N. North: $R_y = 20 + 4 = 24$ N (1 mark).

$$\begin{aligned}
&= \sqrt{49 + 576} &&\text{add, and take the root} \\
&= \mathbf{25 \text{ N}}
\end{aligned}$$

This earns (1 mark). Its angle is $\tan^{-1}\frac{24}{7} = \mathbf{73.7°}$ north of east (1 mark).

**(ii)** The fifth force is $\mathbf{25 \text{ N}}$ the opposite way, 73.7° south of west (1 mark). The arrows make a **closed polygon**: the last one ends where the first began (1 mark).

**Revise:** [[statics/03-lamis-theorem-and-the-polygon-of-forces|Lami's Theorem and the Polygon of Forces]], [[statics/02-equilibrium-of-coplanar-forces|Equilibrium of Coplanar Forces]].

</details>

## Question 6

### (a) Sand on half a plank
<!-- q: open id="ce2fec77" marks="5" -->

A uniform plank $AB$, 8 m long and of weight 200 N, rests on supports at its ends. Sand lies evenly on the half nearer $B$, at 150 N/m. Find the two support forces. (5 marks)

<details><summary>Solution</summary>

![The plank with sand on its right half, and the support forces of 250 N and 550 N.](../../statics/images/s132-m3-beam.svg)

The sand is worth $150 \times 4 = \mathbf{600 \text{ N}}$ (1 mark), acting at the middle of its own half, 6 m from $A$ (1 mark).

Take moments about $A$. The plank's weight acts 4 m from it.

$$\begin{aligned}
R_B \times 8 &= 600 \times 6 + 200 \times 4 &&\text{multiply, and add} \\
8R_B &= 4400 &&\text{divide both sides by 8} \\
R_B &= \mathbf{550 \text{ N}}
\end{aligned}$$

This earns (2 marks). Up = down: $R_A = 800 - 550 = \mathbf{250 \text{ N}}$ (1 mark).

**Revise:** [[statics/05-distributed-forces|Distributed Forces]], [[statics/02-equilibrium-of-coplanar-forces|Equilibrium of Coplanar Forces]].

</details>

### (b) Under a falling curve
<!-- q: open id="1b4ea9d6" marks="5" -->

Find the centroid of the area between $y = 4 - x^2$ and the axes, from $x = 0$ to $x = 2$. (5 marks)

<details><summary>Solution</summary>

![The area under y = 4 − x² from 0 to 2, with its centroid at (0.75, 1.6).](../../statics/images/s132-m3-area.svg)

The area: $A = \displaystyle\int_0^2(4 - x^2)\,dx = 8 - \tfrac83 = \tfrac{16}{3}$ (1 mark).

$$\begin{aligned}
\bar x &= \frac1A\int_0^2 xy\,dx &&\text{put } y = 4 - x^2 \text{ in} \\
&= \frac{3}{16}\int_0^2(4x - x^3)\,dx &&\text{integrate: } 8 - 4 = 4 \\
&= \mathbf{0.75}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\bar y &= \frac1A\int_0^2\tfrac12y^2\,dx &&\text{put } y = 4 - x^2 \text{ in} \\
&= \frac{3}{32}\int_0^2(16 - 8x^2 + x^4)\,dx &&\text{integrate: } 32 - \frac{64}{3} + \frac{32}{5} = \frac{256}{15} \\
&= \mathbf{1.6}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[statics/06-centroids-and-centres-of-gravity|Centroids and Centres of Gravity]].

</details>

### (c) A stone from a cliff
<!-- q: open id="ccd2875d" marks="5" -->

A stone is thrown straight up at 20 m/s from the edge of a cliff 25 m high, and falls past the edge to the beach. Take $g = 10$ m/s². Find (i) its greatest height above the beach, (ii) when it lands, (iii) its speed as it lands. (5 marks)

<details><summary>Solution</summary>

**(i)** At the top $v = 0$:

$$\begin{aligned}
v^2 &= u^2 - 2gh &&\text{put the values in} \\
0 &= 400 - 20h &&\text{add } 20h \text{, then divide both sides by 20} \\
h &= 20 \text{ m}
\end{aligned}$$

This earns (1 mark). So it is $25 + 20 = \mathbf{45 \text{ m}}$ above the beach (1 mark).

**(ii)** Upwards is positive, and the beach is at $s = -25$:

$$\begin{aligned}
s &= ut - \tfrac12gt^2 &&\text{put the values in} \\
-25 &= 20t - 5t^2 &&\text{collect on the left, and divide by 5} \\
t^2 - 4t - 5 &= 0 &&\text{factorise: } (t - 5)(t + 1) = 0 \\
t &= \mathbf{5 \text{ s}}
\end{aligned}$$

This earns (2 marks).

**(iii)** $v = u - gt = 20 - 50 = -30$, so it lands at $\mathbf{30 \text{ m/s}}$, downwards (1 mark).

**Revise:** [[rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1|Kinematics of a Particle 1]].

</details>

## About this mock exam

We hold no past paper for SSG 132, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/ssg132_mocks.py`.
