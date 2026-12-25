---
id: 98763de8-cdd9-4678-a0a7-a625dec524d8
kind: exam
minutes: 120
choose: 4
---

# SSG 132 Mock Exam 1

This mock covers all of SSG 132: operations on sets and the axioms of set theory; vectors, resultants and direction cosines; limits, continuity and differentiability; derivatives, rates of change, and greatest and least values; the mean value theorems, curve sketching and L'Hôpital's rule; vector functions, Maclaurin and Taylor series; and forces in equilibrium, Lami's theorem, the polygon of forces, distributed forces, centroids and motion in a straight line. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Primes and odd numbers
<!-- q: open id="b43f0411" marks="5" -->

Let $U = \{1, 2, \ldots, 10\}$, $A$ = the prime numbers in $U$ and $B$ = the odd numbers in $U$. Find (i) $A \cup B$, (ii) $A \setminus B$. (iii) Show that $(A \cup B)' = A' \cap B'$ for these sets. (5 marks)

<details><summary>Solution</summary>

$A = \{2, 3, 5, 7\}$ and $B = \{1, 3, 5, 7, 9\}$.

**(i)** $\mathbf{\{1, 2, 3, 5, 7, 9\}}$ (1 mark).

**(ii)** Start with $A$ and cross out what is odd: $\mathbf{\{2\}}$ (1 mark).

**(iii)** The left side is everything outside the union: $\{4, 6, 8, 10\}$ (1 mark).

For the right side, $A' = \{1, 4, 6, 8, 9, 10\}$ and $B' = \{2, 4, 6, 8, 10\}$ (1 mark). What is on both lists is $\mathbf{\{4, 6, 8, 10\}}$, the same set (1 mark).

**Revise:** [[mathematics/01-core/01-numbers/04-sets/01-sets|Sets]].

</details>

### (b) The same set, or not?
<!-- q: open id="541f2def" marks="5" -->

(i) State the axiom of extensionality. (ii) Which of these equal $\{1, 2\}$: $\{2, 1, 2\}$, $\{1, \{2\}\}$? Give reasons. (iii) Write down the power set of $\{1, \{2\}\}$. (5 marks)

<details><summary>Solution</summary>

**(i)** Two sets are **equal if they have exactly the same elements** (1 mark).

**(ii)** $\{2, 1, 2\}$ **is equal**: its elements are 1 and 2, and repeats don't count (1 mark). $\{1, \{2\}\}$ **is not**: it holds the set $\{2\}$, not the number 2 (1 mark).

**(iii)** Take or leave each of the two elements. That gives $2^2 = 4$ subsets (1 mark):

$$\mathbf{\{\ \emptyset,\ \{1\},\ \{\{2\}\},\ \{1, \{2\}\}\ \}}$$

This earns (1 mark).

**Revise:** [[mathematics/02-discrete-math/11-axiomatic-set-theory|Axiomatic Set Theory]].

</details>

### (c) A rope in a room
<!-- q: open id="23de4682" marks="5" -->

A rope runs in a straight line from $A(1, 2, 0)$ to $B(3, 3, 2)$, in metres. Find (i) the vector $\overrightarrow{AB}$ and its length, (ii) its direction cosines, (iii) the components of a pull of 90 N along it, from $A$ to $B$. (5 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\overrightarrow{AB} &= B - A &&\text{put the values in, and subtract} \\
&= \mathbf{(2, 1, 2)} &&\text{find the length, } \sqrt{4 + 1 + 4} \\
|\overrightarrow{AB}| &= \mathbf{3 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**(ii)** Divide each component by the length: $\mathbf{\left(\frac23, \frac13, \frac23\right)}$ (1 mark).

**(iii)** Force = size × direction cosines: $90\left(\frac23, \frac13, \frac23\right) = \mathbf{(60, 30, 60) \text{ N}}$ (2 marks).

**Revise:** [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1]], [[mathematics/04-linear-algebra/02-vectors/05-direction-cosines|Direction Cosines]].

</details>

## Question 2

### (a) Fill in the hole
<!-- q: open id="35306e51" marks="5" -->

(i) Find $\displaystyle\lim_{x\to3}\frac{x^2 - 9}{x - 3}$. (ii) A function is $f(x) = \dfrac{x^2 - 9}{x - 3}$ for $x \neq 3$, and $f(3) = k$. Find $k$ so that $f$ is continuous at 3. (iii) Find $\displaystyle\lim_{x\to\infty}\frac{2x^2 + 1}{x^2 - 5}$. (5 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\frac{x^2 - 9}{x - 3} &= \frac{(x - 3)(x + 3)}{x - 3} &&\text{cancel } x - 3 \text{, because } x \neq 3 \\
&= x + 3 &&\text{let } x \text{ go to 3} \\
\lim &= \mathbf{6}
\end{aligned}$$

This earns (2 marks).

**(ii)** Continuous at 3 means that the limit equals the value: $\mathbf{k = 6}$ (1 mark).

**(iii)** Divide the top and the bottom by $x^2$ (1 mark): $\dfrac{2 + 1/x^2}{1 - 5/x^2}$. The small fractions go to 0, so the limit is $\mathbf{2}$ (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/02-limit-of-function/01-definition|Limit of a Function]], [[mathematics/06-calculus/02-calculus-1/04-continuity/01-definition|Continuity]].

</details>

### (b) From first principles
<!-- q: open id="1800217e" marks="5" -->

(i) Differentiate $f(x) = x^2 + 3x$ from first principles. (ii) Show that $g(x) = |x - 2|$ is not differentiable at $x = 2$. (5 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
f'(x) &= \lim_{h\to0}\frac{f(x + h) - f(x)}{h} &&\text{put the function in} \\
&= \lim_{h\to0}\frac{(x + h)^2 + 3(x + h) - x^2 - 3x}{h} &&\text{open the brackets, and cancel} \\
&= \lim_{h\to0}\frac{2xh + h^2 + 3h}{h} &&\text{divide each term by } h \\
&= \lim_{h\to0}(2x + h + 3) &&\text{let } h \text{ go to 0} \\
&= \mathbf{2x + 3}
\end{aligned}$$

This earns (3 marks).

**(ii)** The slope from 2 to $2 + h$ is $\dfrac{|h| - 0}{h}$. It is 1 when $h > 0$ and $-1$ when $h < 0$ (1 mark). The two sides disagree, so **the limit does not exist**, and $g$ is not differentiable at 2 (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/06-defining-derivative/01-definition|Defining the Derivative]].

</details>

### (c) Three derivatives
<!-- q: open id="48b0766b" marks="5" -->

Differentiate (i) $x^3\ln x$, (ii) $\sin(4x^3)$, (iii) $\dfrac{e^{2x}}{x + 1}$. (5 marks)

<details><summary>Solution</summary>

**(i)** The product rule:

$$\begin{aligned}
(uv)' &= u'v + uv' &&\text{put } u = x^3 \text{ and } v = \ln x \text{ in} \\
&= 3x^2\ln x + x^3 \times \frac1x &&\text{cancel} \\
&= \mathbf{3x^2\ln x + x^2}
\end{aligned}$$

This earns (2 marks).

**(ii)** The chain rule, outside then inside: $\mathbf{12x^2\cos(4x^3)}$ (1 mark).

**(iii)** The quotient rule:

$$\begin{aligned}
\left(\frac uv\right)' &= \frac{u'v - uv'}{v^2} &&\text{put } u = e^{2x} \text{ and } v = x + 1 \text{ in} \\
&= \frac{2e^{2x}(x + 1) - e^{2x}}{(x + 1)^2} &&\text{take out } e^{2x} \\
&= \mathbf{\frac{e^{2x}(2x + 1)}{(x + 1)^2}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]].

</details>

## Question 3

### (a) An oil patch
<!-- q: open id="1d6dc723" marks="5" -->

Oil leaks onto still water and makes a round patch. Its radius grows at 0.5 m/s. When the radius is 6 m, how fast are (i) the area and (ii) the edge of the patch growing? (5 marks)

<details><summary>Solution</summary>

**(i)** **Knowns:** $r = 6$ m, $\dfrac{dr}{dt} = 0.5$ m/s. **Unknown:** $\dfrac{dA}{dt} = ?$

$$\begin{aligned}
A &= \pi r^2 &&\text{differentiate both sides with respect to } t \\
\frac{dA}{dt} &= 2\pi r\,\frac{dr}{dt} &&\text{put the values in} \\
&= 2\pi \times 6 \times 0.5 &&\text{multiply} \\
&= \mathbf{18.8 \text{ m}^2/\text{s}}
\end{aligned}$$

This earns (3 marks).

**(ii)** The edge is $C = 2\pi r$, so $\dfrac{dC}{dt} = 2\pi\dfrac{dr}{dt} = 2\pi \times 0.5$ (1 mark) $= \mathbf{3.14 \text{ m/s}}$ (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates|Applications of Derivatives]].

</details>

### (b) Two pens
<!-- q: open id="4ff60ff5" marks="5" -->

A farmer has 120 m of fence. It must go round a rectangle and also make one wall across the middle, parallel to the shorter sides. Find the lengths that give the greatest area, and that area. (5 marks)

<details><summary>Solution</summary>

![A rectangle x metres long and y metres wide, with one wall across the middle.](../../mathematics/images/s132-m1-pens.svg)

Let the length be $x$ and the width $y$. There are two lengths and three widths: $2x + 3y = 120$, so $x = 60 - 1.5y$ (1 mark).

$$\begin{aligned}
A &= xy &&\text{put } x = 60 - 1.5y \text{ in} \\
&= 60y - 1.5y^2 &&\text{differentiate} \\
\frac{dA}{dy} &= 60 - 3y &&\text{put it equal to 0} \\
y &= \mathbf{20 \text{ m}}
\end{aligned}$$

This earns (2 marks).

Then $x = 60 - 30 = \mathbf{30 \text{ m}}$ and the area is $\mathbf{600 \text{ m}^2}$ (1 mark). The second derivative is $-3$, which is negative, so it is a **maximum** (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates|Applications of Derivatives]].

</details>

### (c) A tangent like the chord
<!-- q: open id="c6f27856" marks="5" -->

(i) State the mean value theorem. (ii) Find the $c$ that it promises for $f(x) = x^3 + x$ on $[0, 3]$. (5 marks)

<details><summary>Solution</summary>

**(i)** If $f$ is **continuous on $[a, b]$ and differentiable on $(a, b)$** (1 mark), then there is a $c$ between $a$ and $b$ with $\mathbf{f'(c) = \dfrac{f(b) - f(a)}{b - a}}$ (1 mark).

**(ii)** $f(0) = 0$ and $f(3) = 30$, so the chord has slope $\frac{30}{3} = 10$ (1 mark).

$$\begin{aligned}
f'(c) &= 10 &&\text{put } f'(c) = 3c^2 + 1 \text{ in} \\
3c^2 + 1 &= 10 &&\text{take 1 from both sides, then divide by 3} \\
c^2 &= 3 &&\text{take the root that lies between 0 and 3} \\
c &= \mathbf{1.73}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/02-calculus-1/09-mean-value-theorems/01-mean-value-theorems|The Mean Value Theorems]].

</details>

## Question 4

### (a) Sketch a cubic
<!-- q: open id="0ba4d988" marks="8" -->

For $y = x^3 - 6x^2 + 9x$, find (i) where it meets the axes, (ii) its turning points, and which kind each one is, (iii) its point of inflection. (iv) Sketch it. (8 marks)

<details><summary>Solution</summary>

**(i)** $y = x(x - 3)^2$, so it meets the $x$ axis at $\mathbf{x = 0}$ and $\mathbf{x = 3}$ (1 mark). It meets the $y$ axis at 0 (1 mark).

**(ii)**

$$\begin{aligned}
\frac{dy}{dx} &= 3x^2 - 12x + 9 &&\text{put it equal to 0, and factorise} \\
0 &= 3(x - 1)(x - 3) &&\text{read off the roots} \\
x &= 1 \text{ or } 3
\end{aligned}$$

This earns (1 mark). Also $\dfrac{d^2y}{dx^2} = 6x - 12$ (1 mark). At $x = 1$ it is $-6$, so $\mathbf{(1, 4)}$ is a **maximum** (1 mark). At $x = 3$ it is $+6$, so $\mathbf{(3, 0)}$ is a **minimum** (1 mark).

**(iii)** $6x - 12 = 0$ at $x = 2$, and the sign changes there: $\mathbf{(2, 2)}$ (1 mark).

**(iv)** It comes up from below, turns at $(1, 4)$, touches the axis at 3, and goes up. A **smooth curve through all the points** (1 mark).

![The cubic, with a maximum at (1, 4), an inflection at (2, 2) and a minimum that touches the x axis at 3.](../../mathematics/images/s132-m1-cubic.svg)

**Revise:** [[mathematics/06-calculus/02-calculus-1/10-curve-sketching/01-curve-sketching|Curve Sketching]].

</details>

### (b) One limit, two ways
<!-- q: open id="942ce667" marks="7" -->

(i) Use L'Hôpital's rule to find $\displaystyle\lim_{x\to0}\frac{e^x - 1 - x}{x^2}$. (ii) Write the Maclaurin series of $e^x$ as far as $x^3$. (iii) Use it to find the same limit. (iv) Use the terms as far as $x^2$ to estimate $e^{0.1}$. (7 marks)

<details><summary>Solution</summary>

**(i)** Both the top and the bottom go to 0, so the rule may be used (1 mark).

$$\begin{aligned}
\lim_{x\to0}\frac{e^x - 1 - x}{x^2} &= \lim_{x\to0}\frac{e^x - 1}{2x} &&\text{still 0 over 0, so differentiate again} \\
&= \lim_{x\to0}\frac{e^x}{2} &&\text{put } x = 0 \text{ in} \\
&= \mathbf{\tfrac12}
\end{aligned}$$

This earns (2 marks).

**(ii)** $e^x = \mathbf{1 + x + \dfrac{x^2}{2} + \dfrac{x^3}{6} + \ldots}$ (1 mark).

**(iii)** Take away $1 + x$ and divide by $x^2$: $\frac12 + \frac x6 + \ldots$ (1 mark). As $x$ goes to 0, it goes to $\mathbf{\frac12}$ (1 mark).

**(iv)** $1 + 0.1 + 0.005 = \mathbf{1.105}$ (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/11-lhopitals-rule/01-lhopitals-rule|L'Hôpital's Rule]], [[mathematics/06-calculus/08-real-analysis/07-taylor-and-maclaurin-series-1|Taylor and Maclaurin Series 1]].

</details>

## Question 5

### (a) Four pulls
<!-- q: open id="b5fee078" marks="5" -->

Four forces act on a ring: 10 N east, 7 N north, 4 N west and 1 N north. (i) Find their resultant. (ii) If the forces are drawn tip to tail, which fifth force closes the polygon? (5 marks)

<details><summary>Solution</summary>

![Four arrows tip to tail, and the resultant of 10 N from the start to the end.](../../statics/images/s132-m1-polygon.svg)

**(i)** East: $R_x = 10 - 4 = 6$ N. North: $R_y = 7 + 1 = 8$ N (1 mark).

$$\begin{aligned}
&= \sqrt{36 + 64} &&\text{add, and take the root} \\
&= \mathbf{10 \text{ N}}
\end{aligned}$$

This earns (1 mark). Its angle is $\tan^{-1}\frac86 = \mathbf{53.1°}$ north of east (1 mark).

**(ii)** It must go from the end back to the start: $\mathbf{10 \text{ N}}$ (1 mark), pointing the **opposite way**, 53.1° south of west (1 mark).

**Revise:** [[statics/02-equilibrium-of-coplanar-forces|Equilibrium of Coplanar Forces]], [[statics/03-lamis-theorem-and-the-polygon-of-forces|Lami's Theorem and the Polygon of Forces]].

</details>

### (b) A lamp on two ropes
<!-- q: open id="51b227b3" marks="5" -->

A 120 N lamp hangs from two ropes, which make 45° and 60° with the ceiling. (i) State Lami's theorem. (ii) Find both tensions. (5 marks)

<details><summary>Solution</summary>

**(i)** If three forces at a point are in equilibrium, **each force is proportional to the sine of the angle between the other two** (1 mark).

**(ii)** Let $T_1$ be the rope at 45° and $T_2$ the one at 60°. The angle between the ropes is $180° - 45° - 60° = 75°$. Between $T_2$ and the weight it is $90° + 60° = 150°$, and between $T_1$ and the weight $90° + 45° = 135°$ (1 mark).

$$\begin{aligned}
\frac{T_1}{\sin150°} = \frac{T_2}{\sin135°} &= \frac{W}{\sin75°} &&\text{put } W = 120 \text{ in} \\
&= 124.2 &&\text{multiply by each sine} \\
T_1 = 124.2\sin150° &= \mathbf{62.1 \text{ N}} &&\text{do the same for } T_2 \\
T_2 = 124.2\sin135° &= \mathbf{87.8 \text{ N}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[statics/03-lamis-theorem-and-the-polygon-of-forces|Lami's Theorem and the Polygon of Forces]].

</details>

### (c) A shelf
<!-- q: open id="7250b8c3" marks="5" -->

A beam $AB$ is 6 m long and rests on supports at its ends. It carries a uniform load of 100 N/m along its whole length and a box of 300 N, 2 m from $A$. Find the two support forces. (5 marks)

<details><summary>Solution</summary>

![The beam with its even load, the 300 N box, and the support forces of 500 N and 400 N.](../../statics/images/s132-m1-beam.svg)

The spread load is worth $wL = 100 \times 6 = \mathbf{600 \text{ N}}$, acting at the middle, 3 m from $A$ (2 marks).

Take moments about $A$, so that $R_A$ drops out:

$$\begin{aligned}
R_B \times 6 &= 600 \times 3 + 300 \times 2 &&\text{multiply, and add} \\
6R_B &= 2400 &&\text{divide both sides by 6} \\
R_B &= \mathbf{400 \text{ N}}
\end{aligned}$$

This earns (2 marks). Up = down: $R_A = 900 - 400 = \mathbf{500 \text{ N}}$ (1 mark).

**Revise:** [[statics/05-distributed-forces|Distributed Forces]], [[statics/02-equilibrium-of-coplanar-forces|Equilibrium of Coplanar Forces]].

</details>

## Question 6

### (a) A step
<!-- q: open id="4a15b333" marks="5" -->

A flat plate has corners at $(0, 0)$, $(8, 0)$, $(8, 2)$, $(4, 2)$, $(4, 6)$ and $(0, 6)$, in centimetres. Find its centroid. (5 marks)

<details><summary>Solution</summary>

![The step-shaped plate cut into two rectangles, with the centroid at (3, 2.5).](../../statics/images/s132-m1-step.svg)

Cut it into two rectangles (1 mark):

| Part | $A$ | $x$ | $y$ | $Ax$ | $Ay$ |
| :--- | ---: | ---: | ---: | ---: | ---: |
| bottom, 8 by 2 | 16 | 4 | 1 | 64 | 16 |
| top, 4 by 4 | 16 | 2 | 4 | 32 | 64 |
| **total** | 32 | | | 96 | 80 |

This earns (2 marks).

$\bar x = \dfrac{\sum Ax}{\sum A} = \dfrac{96}{32} = \mathbf{3 \text{ cm}}$ (1 mark), and $\bar y = \dfrac{\sum Ay}{\sum A} = \dfrac{80}{32} = \mathbf{2.5 \text{ cm}}$ (1 mark).

**Revise:** [[statics/06-centroids-and-centres-of-gravity|Centroids and Centres of Gravity]].

</details>

### (b) Between two stops
<!-- q: open id="4f619eff" marks="5" -->

A bus starts from rest and speeds up at 2 m/s² for 5 s. It then keeps a steady speed for 10 s, and brakes evenly to rest in 4 s. Find (i) its top speed, (ii) its braking deceleration, (iii) the distance between the stops. (5 marks)

<details><summary>Solution</summary>

**(i)** $v = u + at = 0 + 2 \times 5 = \mathbf{10 \text{ m/s}}$ (1 mark).

**(ii)** It loses 10 m/s in 4 s: $\mathbf{2.5 \text{ m/s}^2}$ (1 mark).

**(iii)** Distance = average speed × time. The three parts are $5 \times 5 = 25$ m, $10 \times 10 = 100$ m (1 mark) and $5 \times 4 = 20$ m (1 mark). The total is $\mathbf{145 \text{ m}}$ (1 mark).

**Revise:** [[rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1|Kinematics of a Particle 1]].

</details>

### (c) A drone
<!-- q: open id="7584f4ec" marks="5" -->

A drone is at $\mathbf r = t^2\,\mathbf i + t^3\,\mathbf j + 6t\,\mathbf k$ metres after $t$ seconds. When $t = 1$, find (i) its velocity, (ii) its speed, (iii) its acceleration. (5 marks)

<details><summary>Solution</summary>

**(i)** Differentiate each part:

$$\begin{aligned}
\mathbf v &= \frac{d\mathbf r}{dt} &&\text{differentiate } \mathbf r \\
&= 2t\,\mathbf i + 3t^2\,\mathbf j + 6\,\mathbf k &&\text{put } t = 1 \text{ in} \\
&= \mathbf{(2, 3, 6) \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

**(ii)** $|\mathbf v| = \sqrt{4 + 9 + 36} = \mathbf{7 \text{ m/s}}$ (1 mark).

**(iii)** Differentiate again: $\mathbf a = 2\,\mathbf i + 6t\,\mathbf j$ (1 mark). At $t = 1$ it is $\mathbf{(2, 6, 0) \text{ m/s}^2}$ (1 mark).

**Revise:** [[mathematics/06-calculus/07-vector-calculus/01-vector-functions|Vector Functions]].

</details>

## About this mock exam

We hold no past paper for SSG 132, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/ssg132_mocks.py`.
