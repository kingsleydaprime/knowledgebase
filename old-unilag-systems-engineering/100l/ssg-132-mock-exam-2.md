---
id: e5944fff-abad-4fba-952c-ddb3062ddf2c
kind: exam
minutes: 120
choose: 4
---

# SSG 132 Mock Exam 2

This mock covers all of SSG 132: operations on sets and the axioms of set theory; vectors, resultants and direction cosines; limits, continuity and differentiability; derivatives, rates of change, and greatest and least values; the mean value theorems, curve sketching and L'Hôpital's rule; vector functions, Maclaurin and Taylor series; and forces in equilibrium, Lami's theorem, the polygon of forces, distributed forces, centroids and motion in a straight line. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) There and back
<!-- q: open id="f9c2b4df" marks="5" -->

A trolley moves along a straight rail. After $t$ seconds it is $s = t^3 - 6t^2 + 9t$ metres from the start. Find (i) when it is at rest, (ii) its acceleration at $t = 4$, (iii) the total distance it travels in the first 4 seconds. (5 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
v &= \frac{ds}{dt} &&\text{differentiate } s \\
&= 3t^2 - 12t + 9 &&\text{put it equal to 0, and factorise} \\
0 &= 3(t - 1)(t - 3) &&\text{read off the roots} \\
t &= \mathbf{1 \text{ s and } 3 \text{ s}}
\end{aligned}$$

This earns (2 marks).

**(ii)** $a = \dfrac{dv}{dt} = 6t - 12 = \mathbf{12 \text{ m/s}^2}$ at $t = 4$ (1 mark).

**(iii)** It turns at 1 s and at 3 s. The positions are $s(0) = 0$, $s(1) = 4$, $s(3) = 0$ and $s(4) = 4$ (1 mark). So it goes $4 + 4 + 4 = \mathbf{12 \text{ m}}$ (1 mark).

**Revise:** [[rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1|Kinematics of a Particle 1]].

</details>

### (b) Round a pole
<!-- q: open id="7929bd95" marks="5" -->

A toy plane on a string is at $\mathbf r = 4\cos3t\,\mathbf i + 4\sin3t\,\mathbf j$ metres. (i) Find its velocity. (ii) Show that its speed never changes. (iii) Show that its acceleration always points at the pole, which is at the origin. (5 marks)

<details><summary>Solution</summary>

**(i)** $\mathbf v = \dfrac{d\mathbf r}{dt} = \mathbf{-12\sin3t\,\mathbf i + 12\cos3t\,\mathbf j}$ (1 mark).

**(ii)** Speed:

$$\begin{aligned}
|\mathbf v| &= \sqrt{144\sin^2 3t + 144\cos^2 3t} &&\sin^2 + \cos^2 = 1 \\
&= \mathbf{12 \text{ m/s}}
\end{aligned}$$

There is no $t$ in it, so it never changes. This earns (2 marks).

**(iii)** $\mathbf a = \dfrac{d\mathbf v}{dt} = -36\cos3t\,\mathbf i - 36\sin3t\,\mathbf j$ (1 mark). That is $\mathbf{a = -9\,r}$. The minus sign means "the opposite way to $\mathbf r$", which is back to the pole (1 mark).

**Revise:** [[mathematics/06-calculus/07-vector-calculus/01-vector-functions|Vector Functions]].

</details>

### (c) A plate with a corner cut off
<!-- q: open id="4d4ac19d" marks="5" -->

A square 2 cm wide is cut from one corner of a flat rectangle, 6 cm by 4 cm. The rectangle had corners at $(0, 0)$ and $(6, 4)$, and the piece came from the corner $(6, 4)$. Find the centroid of what is left. (5 marks)

<details><summary>Solution</summary>

![The plate with the corner missing, and its centroid at (2.6, 1.8).](../../statics/images/s132-m2-corner.svg)

Treat the missing square as a **negative** area (1 mark):

| Part | $A$ | $x$ | $y$ | $Ax$ | $Ay$ |
| :--- | ---: | ---: | ---: | ---: | ---: |
| rectangle | 24 | 3 | 2 | 72 | 48 |
| cut off | −4 | 5 | 3 | −20 | −12 |
| **total** | 20 | | | 52 | 36 |

This earns (2 marks).

$\bar x = \dfrac{\sum Ax}{\sum A} = \dfrac{52}{20} = \mathbf{2.6 \text{ cm}}$ (1 mark), and $\bar y = \dfrac{36}{20} = \mathbf{1.8 \text{ cm}}$ (1 mark).

**Revise:** [[statics/06-centroids-and-centres-of-gravity|Centroids and Centres of Gravity]].

</details>

## Question 2

### (a) Two newspapers
<!-- q: open id="e69e02e5" marks="5" -->

Of 60 readers, 35 read the first paper, 28 read the second, and 8 read neither. (i) How many read both? (ii) How many read exactly one? (iii) What is $|A' \cap B'|$, if $A$ and $B$ are the two groups of readers? (5 marks)

<details><summary>Solution</summary>

**(i)** The number who read at least one is $|A \cup B| = 60 - 8 = 52$ (1 mark).

$$\begin{aligned}
|A \cup B| &= |A| + |B| - |A \cap B| &&\text{make } |A \cap B| \text{ the subject} \\
|A \cap B| &= |A| + |B| - |A \cup B| &&\text{put the values in} \\
&= 35 + 28 - 52 &&\text{add, then take away} \\
&= \mathbf{11}
\end{aligned}$$

This earns (2 marks).

**(ii)** $52 - 11 = \mathbf{41}$ (1 mark).

**(iii)** By De Morgan it is $(A \cup B)'$, the ones who read neither: $\mathbf{8}$ (1 mark).

**Revise:** [[mathematics/01-core/01-numbers/04-sets/01-sets|Sets]].

</details>

### (b) The catalogue of catalogues
<!-- q: open id="fe4627fe" marks="5" -->

A library wants one catalogue that lists exactly those catalogues that don't list themselves. (i) Show that it can't exist. (ii) Write the set that has the same trouble, and give its name. (iii) Which axiom removes the trouble, and how? (5 marks)

<details><summary>Solution</summary>

**(i)** Does the new catalogue list itself? If it **does**, it is one that lists itself, so it must not be there (1 mark). If it **doesn't**, it is one that doesn't list itself, so it must be there (1 mark). Both answers fail.

**(ii)** $\mathbf{R = \{x \mid x \notin x\}}$, from Russell's paradox (1 mark).

**(iii)** The axiom of **separation** (1 mark). A property can only pick elements out of **a set you already have**, as in $\{x \in A \mid \ldots\}$, so $R$ can't be written down from nowhere (1 mark).

**Revise:** [[mathematics/02-discrete-math/11-axiomatic-set-theory|Axiomatic Set Theory]].

</details>

### (c) The third angle
<!-- q: open id="53d2b240" marks="5" -->

A force of 200 N makes 60° with the $x$ axis, 60° with the $y$ axis, and an acute angle $\gamma$ with the $z$ axis. Find (i) $\gamma$, (ii) the force as a vector. (5 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\cos^2\alpha + \cos^2\beta + \cos^2\gamma &= 1 &&\text{put the values in} \\
\tfrac14 + \tfrac14 + \cos^2\gamma &= 1 &&\text{take } \frac12 \text{ from both sides} \\
\cos^2\gamma &= \tfrac12 &&\text{take the positive root, because } \gamma \text{ is acute} \\
\gamma &= \mathbf{45°}
\end{aligned}$$

This earns (3 marks).

**(ii)** Force = size × direction cosines: $200(0.5, 0.5, 0.7071)$ (1 mark) $= \mathbf{(100, 100, 141) \text{ N}}$ (1 mark).

**Revise:** [[mathematics/04-linear-algebra/02-vectors/05-direction-cosines|Direction Cosines]], [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1]].

</details>

## Question 3

### (a) A ball on a smooth wall
<!-- q: open id="62188d72" marks="5" -->

A ball of weight 80 N hangs against a smooth wall from a string that makes 40° with the wall. Use Lami's theorem to find (i) the tension, (ii) the push of the wall. (5 marks)

<details><summary>Solution</summary>

Three forces meet at the centre of the ball: $W$ straight down, $N$ level, away from the wall, and $T$ along the string.

The angle between $W$ and $N$ is 90°, between $N$ and $T$ it is $90° + 40° = 130°$, and between $T$ and $W$ it is $180° - 40° = 140°$ (1 mark).

$$\begin{aligned}
\frac{T}{\sin90°} = \frac{N}{\sin140°} &= \frac{W}{\sin130°} &&\text{put } W = 80 \text{ in} \\
&= 104.4 &&\text{multiply by each sine}
\end{aligned}$$

This earns (2 marks).

**(i)** $T = 104.4\sin90° = \mathbf{104 \text{ N}}$ (1 mark).

**(ii)** $N = 104.4\sin140° = \mathbf{67.1 \text{ N}}$ (1 mark).

**Revise:** [[statics/03-lamis-theorem-and-the-polygon-of-forces|Lami's Theorem and the Polygon of Forces]].

</details>

### (b) Three ropes on a post
<!-- q: open id="74c2782e" marks="5" -->

Three level ropes pull a post: 8 N to the east, 6 N at 60° north of east, and 4 N at 60° north of west. (i) Describe how to find the resultant by drawing. (ii) Find it by calculation. (5 marks)

<details><summary>Solution</summary>

![The three pulls tip to tail, with the resultant of 12.5 N from start to end.](../../statics/images/s132-m2-polygon.svg)

**(i)** Choose a scale. Draw the forces **tip to tail**, each in its own direction (1 mark). The line **from the start to the end** is the resultant (1 mark).

**(ii)** East: $R_x = 8 + 6\cos60° - 4\cos60° = 9$ N. North: $R_y = 6\sin60° + 4\sin60° = 8.66$ N (1 mark).

$$\begin{aligned}
&= \sqrt{81 + 75} &&\text{add, and take the root} \\
&= \mathbf{12.5 \text{ N}}
\end{aligned}$$

This earns (1 mark). Its angle is $\tan^{-1}\dfrac{8.66}{9} = \mathbf{43.9°}$ north of east (1 mark).

**Revise:** [[statics/03-lamis-theorem-and-the-polygon-of-forces|Lami's Theorem and the Polygon of Forces]], [[statics/02-equilibrium-of-coplanar-forces|Equilibrium of Coplanar Forces]].

</details>

### (c) A load that grows
<!-- q: open id="dd905c5a" marks="5" -->

A light beam $AB$, 6 m long, rests on supports at its ends. A load grows evenly from 0 at $A$ to 300 N/m at $B$, and a 200 N box stands at the middle. Find the two support forces. (5 marks)

<details><summary>Solution</summary>

![The beam with a triangle of load, the 200 N box, and the support forces of 400 N and 700 N.](../../statics/images/s132-m2-beam.svg)

The triangle of load is worth $\frac12wL = \frac12 \times 300 \times 6 = \mathbf{900 \text{ N}}$ (1 mark), acting $\frac23L = 4$ m from $A$ (1 mark).

Take moments about $A$:

$$\begin{aligned}
R_B \times 6 &= 900 \times 4 + 200 \times 3 &&\text{multiply, and add} \\
6R_B &= 4200 &&\text{divide both sides by 6} \\
R_B &= \mathbf{700 \text{ N}}
\end{aligned}$$

This earns (2 marks). Up = down: $R_A = 1100 - 700 = \mathbf{400 \text{ N}}$ (1 mark).

**Revise:** [[statics/05-distributed-forces|Distributed Forces]], [[statics/02-equilibrium-of-coplanar-forces|Equilibrium of Coplanar Forces]].

</details>

## Question 4

### (a) Join the pieces
<!-- q: open id="2a725523" marks="5" -->

(i) Find $\displaystyle\lim_{x\to0}\frac{\sin3x}{x}$, using $\displaystyle\lim_{u\to0}\frac{\sin u}{u} = 1$. (ii) Let $f(x) = x^2 + 1$ for $x < 2$ and $f(x) = ax - 1$ for $x \ge 2$. Find $a$ so that $f$ is continuous at 2. (5 marks)

<details><summary>Solution</summary>

**(i)** Multiply the top and the bottom by 3: $\dfrac{\sin3x}{x} = 3 \times \dfrac{\sin3x}{3x}$ (1 mark). The fraction goes to 1, so the limit is $\mathbf{3}$ (1 mark).

**(ii)** From the left, $f$ goes to $2^2 + 1 = 5$ (1 mark). At 2 and from the right it is $2a - 1$ (1 mark).

$$\begin{aligned}
2a - 1 &= 5 &&\text{add 1 to both sides, then divide by 2} \\
a &= \mathbf{3}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/02-limit-of-function/01-definition|Limit of a Function]], [[mathematics/06-calculus/02-calculus-1/04-continuity/01-definition|Continuity]].

</details>

### (b) Is the join smooth?
<!-- q: open id="99d35b3d" marks="5" -->

(i) Differentiate $f(x) = \dfrac1x$ from first principles. (ii) Let $g(x) = x^2$ for $x \le 1$ and $g(x) = 2x - 1$ for $x > 1$. Is $g$ differentiable at 1? (5 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
f'(x) &= \lim_{h\to0}\frac{f(x + h) - f(x)}{h} &&\text{put the function in} \\
&= \lim_{h\to0}\frac1h\left(\frac{1}{x + h} - \frac1x\right) &&\text{put the brackets over one bottom} \\
&= \lim_{h\to0}\frac1h \times \frac{-h}{x(x + h)} &&\text{cancel } h \text{, and let } h \text{ go to 0} \\
&= \mathbf{-\frac{1}{x^2}}
\end{aligned}$$

This earns (3 marks).

**(ii)** The pieces meet: $1^2 = 1$ and $2(1) - 1 = 1$. From the left the slope goes to $2(1) = 2$, and from the right it is 2 (1 mark). The two sides agree, so **yes**, and $g'(1) = 2$ (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/06-defining-derivative/01-definition|Defining the Derivative]].

</details>

### (c) Three derivatives
<!-- q: open id="deba1959" marks="5" -->

Differentiate (i) $x^2\cos x$, (ii) $\ln(5x^2 + 1)$, (iii) $\dfrac{\sin x}{x}$. (5 marks)

<details><summary>Solution</summary>

**(i)** The product rule:

$$\begin{aligned}
(uv)' &= u'v + uv' &&\text{put } u = x^2 \text{ and } v = \cos x \text{ in} \\
&= \mathbf{2x\cos x - x^2\sin x}
\end{aligned}$$

This earns (2 marks).

**(ii)** The chain rule: the inside's derivative over the inside, $\mathbf{\dfrac{10x}{5x^2 + 1}}$ (1 mark).

**(iii)** The quotient rule:

$$\begin{aligned}
\left(\frac uv\right)' &= \frac{u'v - uv'}{v^2} &&\text{put } u = \sin x \text{ and } v = x \text{ in} \\
&= \mathbf{\frac{x\cos x - \sin x}{x^2}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]].

</details>

## Question 5

### (a) Caught by arithmetic
<!-- q: open id="0ee8b156" marks="5" -->

(i) Find the $c$ of Rolle's theorem for $f(x) = x^2 - 10x + 16$ on $[2, 8]$. (ii) A lorry covers 210 km in 2.5 hours, on a road with a limit of 80 km/h. Prove that it broke the limit. (5 marks)

<details><summary>Solution</summary>

**(i)** $f(2) = 0$ and $f(8) = 0$, and $f$ is smooth, so the theorem holds (1 mark). $f'(c) = 2c - 10 = 0$ gives $\mathbf{c = 5}$ (1 mark).

**(ii)** Its average speed is $\dfrac{210}{2.5} = \mathbf{84 \text{ km/h}}$ (1 mark). Its position is a smooth function of time, so by the **mean value theorem** (1 mark) there was a moment when its speed was exactly 84 km/h. That is **more than 80** (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/09-mean-value-theorems/01-mean-value-theorems|The Mean Value Theorems]].

</details>

### (b) A kite
<!-- q: open id="4f88a51c" marks="5" -->

A kite flies 60 m above a child's hand. The wind carries it away, level, at 4 m/s, and the string is straight. How fast must the child let out the string when 100 m of it is out? (5 marks)

<details><summary>Solution</summary>

![The kite 60 m up and 80 m along, with 100 m of string.](../../mathematics/images/s132-m2-kite.svg)

Let $x$ be the distance along the ground, and $s$ the string. **Knowns:** $s = 100$ m, $\dfrac{dx}{dt} = 4$ m/s, and $x = \sqrt{100^2 - 60^2} = 80$ m (1 mark). **Unknown:** $\dfrac{ds}{dt} = ?$

$$\begin{aligned}
s^2 &= x^2 + 60^2 &&\text{differentiate both sides with respect to } t \\
2s\frac{ds}{dt} &= 2x\frac{dx}{dt} &&\text{divide both sides by } 2s \\
\frac{ds}{dt} &= \frac xs\,\frac{dx}{dt} &&\text{put the values in} \\
&= \frac{80}{100} \times 4 &&\text{multiply} \\
&= \mathbf{3.2 \text{ m/s}}
\end{aligned}$$

This earns (4 marks).

**Revise:** [[mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates|Applications of Derivatives]].

</details>

### (c) A box from a square
<!-- q: open id="f8ecf258" marks="5" -->

Equal squares of side $x$ cm are cut from the corners of a square card, 12 cm wide. The sides are folded up to make an open box. Find the greatest volume it can have. (5 marks)

<details><summary>Solution</summary>

The base is $12 - 2x$ wide and the height is $x$ (1 mark).

$$\begin{aligned}
V &= x(12 - 2x)^2 &&\text{differentiate, with the product rule} \\
\frac{dV}{dx} &= (12 - 2x)^2 - 4x(12 - 2x) &&\text{take out } 12 - 2x \\
&= (12 - 2x)(12 - 6x) &&\text{put it equal to 0} \\
x &= 6 \text{ or } 2
\end{aligned}$$

This earns (2 marks). $x = 6$ leaves no base, so $\mathbf{x = 2}$. The derivative is positive before 2 and negative after it, so this is a maximum (1 mark).

$V = 2 \times 8^2 = \mathbf{128 \text{ cm}^3}$ (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates|Applications of Derivatives]].

</details>

## Question 6

### (a) Up, then fading away
<!-- q: open id="b26aa15c" marks="8" -->

For $y = \dfrac{2x}{x^2 + 1}$, find (i) where it meets the axes, (ii) its asymptote, (iii) its turning points, and which kind each one is. (iv) Sketch it. (8 marks)

<details><summary>Solution</summary>

**(i)** $y = 0$ only when $x = 0$: it meets both axes at $\mathbf{(0, 0)}$ (1 mark).

**(ii)** The bottom is never 0, so there is no upright one. For big $x$, the bottom wins and $y$ goes to 0, so the asymptote is $\mathbf{y = 0}$ (1 mark).

**(iii)**

$$\begin{aligned}
\frac{dy}{dx} &= \frac{2(x^2 + 1) - 2x \times 2x}{(x^2 + 1)^2} &&\text{tidy up the top} \\
&= \frac{2(1 - x^2)}{(x^2 + 1)^2} &&\text{put it equal to 0} \\
x &= 1 \text{ or } -1
\end{aligned}$$

This earns (3 marks). Between $-1$ and 1 the slope is positive, and outside it is negative. So $\mathbf{(1, 1)}$ is a **maximum** (1 mark), and $\mathbf{(-1, -1)}$ is a **minimum** (1 mark).

**(iv)** From just under the axis, down to $(-1, -1)$, up through the origin to $(1, 1)$, and back **down towards the axis** (1 mark).

![The curve with a minimum at (−1, −1), a maximum at (1, 1), and the x axis as its asymptote.](../../mathematics/images/s132-m2-curve.svg)

**Revise:** [[mathematics/06-calculus/02-calculus-1/10-curve-sketching/01-curve-sketching|Curve Sketching]].

</details>

### (b) A limit and an estimate
<!-- q: open id="d1bde630" marks="7" -->

(i) Find $\displaystyle\lim_{x\to0}\frac{1 - \cos2x}{x^2}$ by L'Hôpital's rule. (ii) Write the Taylor series of $\cos x$ about $\dfrac\pi3$ (60°) as far as the square term. (iii) Use it to estimate $\cos62°$ to 4 decimal places. (7 marks)

<details><summary>Solution</summary>

**(i)** It is 0 over 0 (1 mark).

$$\begin{aligned}
\lim_{x\to0}\frac{1 - \cos2x}{x^2} &= \lim_{x\to0}\frac{2\sin2x}{2x} &&\text{still 0 over 0, so differentiate again} \\
&= \lim_{x\to0}\frac{4\cos2x}{2} &&\text{put } x = 0 \text{ in} \\
&= \mathbf{2}
\end{aligned}$$

This earns (2 marks).

**(ii)** With a step $h$ from $a$:

$$\begin{aligned}
f(a + h) &\approx f(a) + hf'(a) + \frac{h^2}{2}f''(a) &&\text{put } f = \cos \text{ and } a = \frac\pi3 \text{ in} \\
\cos\left(\tfrac\pi3 + h\right) &\approx \mathbf{0.5 - 0.8660h - 0.25h^2}
\end{aligned}$$

This earns (2 marks).

**(iii)** The step is 2°, which is $h = \dfrac{2\pi}{180} = 0.03491$ radians (1 mark).

$0.5 - 0.03023 - 0.00030 = \mathbf{0.4695}$ (1 mark).

**Revise:** [[mathematics/06-calculus/02-calculus-1/11-lhopitals-rule/01-lhopitals-rule|L'Hôpital's Rule]], [[mathematics/06-calculus/08-real-analysis/08-taylor-and-maclaurin-series-2|Taylor and Maclaurin Series 2]].

</details>

## About this mock exam

We hold no past paper for SSG 132, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/ssg132_mocks.py`.
