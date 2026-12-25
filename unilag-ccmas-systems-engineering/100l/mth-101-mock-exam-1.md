---
id: 155ea31d-3981-418d-b7e2-ed7af13e8961
kind: exam
minutes: 120
choose: 4
---

# MTH 101 Mock Exam 1

This mock covers all of MTH 101: sets, real numbers, induction, sequences, series, quadratic equations, the binomial theorem, complex numbers, De Moivre's theorem and roots, trigonometric functions of any angle, and the addition and factor formulae. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Sports day
<!-- q: open id="a34b8ee8" marks="8" -->

90 students were asked which sports they play. 48 play football, 35 play basketball and 30 run athletics. 15 do football and basketball, 14 do football and athletics, and 12 do basketball and athletics. 6 do all three. Draw a Venn diagram, and find how many do (i) none of the three, (ii) exactly one of them, (iii) football or basketball but not athletics. (8 marks)

<details><summary>Solution</summary>

Start from the middle, with the 6 who do all three. The 15, 14 and 12 already include those 6, so take them out (1 mark):

- Football and basketball only: $15 - 6 = 9$.
- Football and athletics only: $14 - 6 = 8$.
- Basketball and athletics only: $12 - 6 = 6$ (1 mark).

Now what is left of each circle:

- Football only: $48 - 9 - 8 - 6 = 25$.
- Basketball only: $35 - 9 - 6 - 6 = 14$.
- Athletics only: $30 - 8 - 6 - 6 = 10$ (2 marks).

![Three overlapping circles for football, basketball and athletics. All three: 6. Two only: 9, 8 and 6. One only: 25, 14 and 10. Outside: 12.](../../mathematics/images/mth101-m1-venn.svg)

**(i)** Inside the circles: $25 + 14 + 10 + 9 + 8 + 6 + 6 = 78$. So $90 - 78 = \mathbf{12}$ do none (2 marks).

**(ii)** $25 + 14 + 10 = \mathbf{49}$ do exactly one (1 mark).

**(iii)** Everything in the football and basketball circles that is outside athletics: $25 + 14 + 9 = \mathbf{48}$ (1 mark).

**What to check in your drawing:** a box with three circles that all overlap, 6 in the middle, all seven numbers in their own places, and 12 outside the circles.

**Revise:** [[mathematics/01-core/01-numbers/04-sets/01-sets|Sets]].

</details>

### (b) Rational or not?
<!-- q: open id="3fdf3807" marks="7" -->

(i) Write the repeating decimal $0.272727\ldots$ as a fraction in its lowest terms. (ii) Prove that $\sqrt3$ is irrational. (7 marks)

<details><summary>Solution</summary>

**(i)** Two digits repeat, so multiply by 100.

$$\begin{aligned}
x &= 0.272727\ldots &&\text{multiply both sides by 100} \\
100x &= 27.272727\ldots &&\text{subtract the first line from this one} \\
99x &= 27 &&\text{divide both sides by 99} \\
x &= \frac{27}{99} &&\text{divide top and bottom by 9} \\
x &= \mathbf{\frac{3}{11}}
\end{aligned}$$

Multiplying by 100 and subtracting earns (2 marks), and the fraction earns (1 mark).

**(ii)** Suppose that $\sqrt3$ is rational. Then $\sqrt3 = \dfrac pq$, where $p$ and $q$ are whole numbers with no common factor (1 mark).

$$\begin{aligned}
\sqrt3 &= \frac pq &&\text{square both sides} \\
3 &= \frac{p^2}{q^2} &&\text{multiply both sides by } q^2 \\
3q^2 &= p^2
\end{aligned}$$

So 3 divides $p^2$, and because 3 is prime, 3 divides $p$. Write $p = 3k$ (1 mark).

$$\begin{aligned}
3q^2 &= p^2 &&\text{put } p = 3k \text{ in} \\
3q^2 &= 9k^2 &&\text{divide both sides by 3} \\
q^2 &= 3k^2
\end{aligned}$$

So 3 divides $q$ too (1 mark). But we said that $p$ and $q$ have no common factor. That is a contradiction, so $\sqrt3$ is **irrational** (1 mark).

**Revise:** [[mathematics/01-core/00-foundations/01-number-systems|Number Systems]].

</details>

## Question 2

### (a) Neighbours multiplied
<!-- q: open id="ce099a2b" marks="7" -->

Prove by induction that $1 \times 2 + 2 \times 3 + 3 \times 4 + \cdots + n(n + 1) = \dfrac{n(n + 1)(n + 2)}{3}$ for every whole number $n \ge 1$. (7 marks)

<details><summary>Solution</summary>

**First step, $n = 1$.** The left side is $1 \times 2 = 2$. The right side is $\dfrac{1 \times 2 \times 3}{3} = 2$ ✓ (1 mark).

**Next step.** Suppose that it is true for $n = k$: $1 \times 2 + \cdots + k(k + 1) = \dfrac{k(k + 1)(k + 2)}{3}$ (1 mark). The next term is $(k + 1)(k + 2)$. Add it (1 mark):

$$\begin{aligned}
1 \times 2 + \cdots + k(k + 1) + (k + 1)(k + 2) &= \frac{k(k + 1)(k + 2)}{3} + (k + 1)(k + 2) &&\text{use one bottom} \\
&= \frac{k(k + 1)(k + 2) + 3(k + 1)(k + 2)}{3} &&\text{take out } (k + 1)(k + 2) \\
&= \mathbf{\frac{(k + 1)(k + 2)(k + 3)}{3}}
\end{aligned}$$

This earns (3 marks). It is the formula with $k + 1$ in place of $n$. So if it is true for $k$, it is true for $k + 1$. It is true for 1, so it is true for **every** $n \ge 1$ (1 mark).

**Revise:** [[mathematics/02-discrete-math/05-induction-and-recursion|Induction and Recursion]].

</details>

### (b) Closing in on a number
<!-- q: open id="9e5d3394" marks="8" -->

Let $a_n = \dfrac{4n + 1}{n + 3}$. (i) Find the limit of the sequence. (ii) Show that it is increasing. (iii) From which term on is $a_n$ always within 0.1 of the limit? (8 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
a_n &= \frac{4n + 1}{n + 3} &&\text{divide top and bottom by } n \\
&= \frac{4 + \frac1n}{1 + \frac3n} &&\text{let } n \to \infty \\
&\to \mathbf{4}
\end{aligned}$$

This earns (2 marks).

**(ii)**

$$\begin{aligned}
a_{n+1} - a_n &= \frac{4n + 5}{n + 4} - \frac{4n + 1}{n + 3} &&\text{use one bottom} \\
&= \frac{(4n + 5)(n + 3) - (4n + 1)(n + 4)}{(n + 4)(n + 3)} &&\text{open the brackets on the top} \\
&= \frac{4n^2 + 17n + 15 - 4n^2 - 17n - 4}{(n + 4)(n + 3)} &&\text{collect like terms} \\
&= \mathbf{\frac{11}{(n + 4)(n + 3)}}
\end{aligned}$$

This earns (2 marks). It is always positive, so the sequence is **increasing** (1 mark).

**(iii)**

$$\begin{aligned}
|a_n - 4| &= \left|\frac{4n + 1 - 4(n + 3)}{n + 3}\right| &&\text{open the bracket and collect} \\
&= \left|\frac{-11}{n + 3}\right| &&\text{drop the minus} \\
&= \frac{11}{n + 3}
\end{aligned}$$

This earns (1 mark). We need it to be less than 0.1:

$$\begin{aligned}
\frac{11}{n + 3} &< 0.1 &&\text{multiply both sides by } n + 3 \\
11 &< 0.1(n + 3) &&\text{multiply both sides by 10} \\
110 &< n + 3 &&\text{subtract 3 from both sides} \\
107 &< n
\end{aligned}$$

This earns (1 mark). So it holds from $\mathbf{n = 108}$ on (1 mark).

**Revise:** [[mathematics/06-calculus/08-real-analysis/01-sequences-and-convergence-1|Sequences and Convergence 1]], [[mathematics/06-calculus/08-real-analysis/02-sequences-and-convergence-2|Sequences and Convergence 2]].

</details>

## Question 3

### (a) A bouncing ball, and a test
<!-- q: open id="4b4c94a3" marks="8" -->

(i) A ball is dropped from a height of 10 m. After each bounce it rises to $\dfrac35$ of the height it fell from. How far does it travel altogether before it stops? (ii) Test $\displaystyle\sum_{n=1}^\infty \frac{n^2}{3^n}$ for convergence. (8 marks)

<details><summary>Solution</summary>

**(i)** It falls 10 m once. After that it goes up and down each height, so each one counts twice. The first bounce rises $\frac35 \times 10 = 6$ m (1 mark). The heights after the bounces, 6, 3.6, 2.16, …, are a geometric series with $a = 6$ and $r = \frac35$, and $|r| < 1$ (1 mark).

$$\begin{aligned}
S &= \frac{a}{1 - r} &&\text{put the values in} \\
&= \frac{6}{1 - \frac35} &&\text{subtract} \\
&= \frac{6}{\frac25} &&\text{turn it over and multiply} \\
&= 15
\end{aligned}$$

This earns (1 mark). The total is $10 + 2 \times 15 = \mathbf{40 \text{ m}}$ (1 mark).

![The path of the ball: it falls 10 metres, rises to 6, then 3.6, then 2.16, and on, each bounce lower than the last.](../../mathematics/images/mth101-m1-bounce.svg)

**(ii)** There is a power with $n$ in it, so use the ratio test (1 mark).

$$\begin{aligned}
\frac{a_{n+1}}{a_n} &= \frac{(n + 1)^2}{3^{n+1}} \times \frac{3^n}{n^2} &&\text{cancel } 3^n \\
&= \frac13 \times \left(\frac{n + 1}{n}\right)^2 &&\text{let } n \to \infty \\
&\to \mathbf{\frac13}
\end{aligned}$$

This earns (2 marks). $\frac13 < 1$, so it **converges** (1 mark).

**Revise:** [[mathematics/06-calculus/08-real-analysis/03-series-and-convergence-tests-1|Series and Convergence Tests 1]], [[mathematics/06-calculus/08-real-analysis/04-series-and-convergence-tests-2|Series and Convergence Tests 2]].

</details>

### (b) New roots from old ones
<!-- q: open id="c1655b5b" marks="7" -->

$\alpha$ and $\beta$ are the roots of $2x^2 - 6x + 3 = 0$. Without solving it, find (i) $\alpha^2 + \beta^2$, (ii) the equation whose roots are $\dfrac\alpha\beta$ and $\dfrac\beta\alpha$. (7 marks)

<details><summary>Solution</summary>

$\alpha + \beta = -\dfrac{-6}{2} = 3$ and $\alpha\beta = \dfrac32$ (2 marks).

**(i)**

$$\begin{aligned}
\alpha^2 + \beta^2 &= (\alpha + \beta)^2 - 2\alpha\beta &&\text{put the values in} \\
&= 3^2 - 2\left(\frac32\right) &&\text{square, and multiply} \\
&= 9 - 3 &&\text{subtract} \\
&= \mathbf{6}
\end{aligned}$$

This earns (2 marks).

**(ii)**

$$\begin{aligned}
\text{New sum} &= \frac\alpha\beta + \frac\beta\alpha &&\text{use one bottom} \\
&= \frac{\alpha^2 + \beta^2}{\alpha\beta} &&\text{put the values in} \\
&= \frac{6}{\frac32} &&\text{turn it over and multiply} \\
&= 4
\end{aligned}$$

This earns (1 mark). New product: $\dfrac\alpha\beta \times \dfrac\beta\alpha = 1$ (1 mark).

So the equation is $\mathbf{x^2 - 4x + 1 = 0}$ (1 mark).

**Revise:** [[mathematics/01-core/02-algebra/04-quadratic-equations/02-the-theory-of-quadratic-equations-2|The Theory of Quadratic Equations 2]].

</details>

## Question 4

### (a) Expand, then use it
<!-- q: open id="a5cbbe7e" marks="8" -->

(i) Expand $(2 - x)^5$. (ii) Use the terms up to $x^2$ to estimate $1.99^5$. (8 marks)

<details><summary>Solution</summary>

**(i)** Row 5 of Pascal's triangle is 1, 5, 10, 10, 5, 1 (1 mark). Here $a = 2$ and $b = -x$.

$$\begin{aligned}
(a + b)^5 &= a^5 + 5a^4b + 10a^3b^2 + 10a^2b^3 + 5ab^4 + b^5 &&\text{put the values in} \\
(2 - x)^5 &= 32 + 5(16)(-x) + 10(8)(x^2) + 10(4)(-x^3) + 5(2)(x^4) - x^5 &&\text{multiply} \\
&= \mathbf{32 - 80x + 80x^2 - 40x^3 + 10x^4 - x^5}
\end{aligned}$$

Putting the values in earns (2 marks), and the answer earns (2 marks).

**(ii)** $1.99 = 2 - 0.01$, so $x = 0.01$ (1 mark).

$$\begin{aligned}
(2 - x)^5 &\approx 32 - 80x + 80x^2 &&\text{put } x = 0.01 \text{ in} \\
1.99^5 &\approx 32 - 80(0.01) + 80(0.0001) &&\text{multiply} \\
&= 32 - 0.8 + 0.008 &&\text{add} \\
&= \mathbf{31.208}
\end{aligned}$$

This earns (2 marks). The calculator says 31.20796.

**Revise:** [[mathematics/01-core/02-algebra/09-binomial-theorem/01-the-binomial-theorem-1|The Binomial Theorem 1]].

</details>

### (b) Two terms from a long expansion
<!-- q: open id="d8f98630" marks="7" -->

In the expansion of $\left(3x^2 - \dfrac1x\right)^9$, find (i) the term independent of $x$, (ii) the coefficient of $x^3$. (7 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
T_{r+1} &= \binom nr a^{n-r}b^r &&\text{put the values in} \\
&= \binom9r (3x^2)^{9-r}\left(-\frac1x\right)^r &&\text{open the powers} \\
&= \binom9r 3^{9-r}x^{18-2r} \times \frac{(-1)^r}{x^r} &&\text{put the } x\text{s together} \\
&= \binom9r 3^{9-r}(-1)^r x^{18-3r}
\end{aligned}$$

This earns (2 marks).

**(i)** No $x$ means $18 - 3r = 0$, so $r = 6$ (1 mark).

$$\begin{aligned}
T_7 &= \binom96 3^3(-1)^6 &&\text{work out each part} \\
&= 84 \times 27 \times 1 &&\text{multiply} \\
&= \mathbf{2268}
\end{aligned}$$

This earns (1 mark).

**(ii)** $18 - 3r = 3$ gives $3r = 15$, so $r = 5$ (1 mark).

$$\begin{aligned}
\text{Coefficient} &= \binom95 3^4(-1)^5 &&\text{work out each part} \\
&= 126 \times 81 \times (-1) &&\text{multiply} \\
&= \mathbf{-10{,}206}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/01-core/02-algebra/09-binomial-theorem/01-the-binomial-theorem-1|The Binomial Theorem 1]].

</details>

## Question 5

### (a) On the Argand diagram
<!-- q: open id="d36f01cf" marks="8" -->

Let $z = 2 + 3i$ and $w = 1 - i$. Find (i) $zw$, (ii) $\dfrac zw$, (iii) $|z|$. (iv) Show $z$, $w$ and $z + w$ on an Argand diagram. (8 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
zw &= (2 + 3i)(1 - i) &&\text{open the brackets} \\
&= 2 - 2i + 3i - 3i^2 &&i^2 = -1 \\
&= 2 - 2i + 3i + 3 &&\text{collect like terms} \\
&= \mathbf{5 + i}
\end{aligned}$$

This earns (2 marks).

**(ii)**

$$\begin{aligned}
\frac zw &= \frac{2 + 3i}{1 - i} &&\text{multiply top and bottom by the conjugate, } 1 + i \\
&= \frac{(2 + 3i)(1 + i)}{(1 - i)(1 + i)} &&\text{open the brackets} \\
&= \frac{2 + 2i + 3i + 3i^2}{1 - i^2} &&i^2 = -1 \\
&= \frac{2 + 5i - 3}{1 + 1} &&\text{collect like terms} \\
&= \mathbf{\frac{-1 + 5i}{2}}
\end{aligned}$$

This earns (3 marks).

**(iii)** $|z| = \sqrt{2^2 + 3^2} = \mathbf{\sqrt{13}}$ (1 mark).

**(iv)** $z + w = \mathbf{3 + 2i}$. The drawing earns (2 marks).

![An Argand diagram. z is at (2, 3), w is at (1, −1), and z + w is at (3, 2), the far corner of the parallelogram they make.](../../mathematics/images/mth101-m1-argand.svg)

**What to check in your drawing:** the real axis across and the imaginary axis up, both labelled, with $z$ at $(2, 3)$, $w$ at $(1, -1)$ below the real axis, and $z + w$ at $(3, 2)$, the fourth corner of a parallelogram.

**Revise:** [[mathematics/01-core/01-numbers/06-complex-numbers/01-complex-numbers|Complex Numbers]].

</details>

### (b) Powers and roots
<!-- q: open id="5974537c" marks="7" -->

(i) Use De Moivre's theorem to find $(\sqrt3 + i)^6$. (ii) Find all the solutions of $z^3 = -8$. (7 marks)

<details><summary>Solution</summary>

**(i)** Modulus: $\sqrt{3 + 1} = 2$. Argument: $\tan^{-1}\dfrac{1}{\sqrt3} = \dfrac\pi6$, in the first quadrant (1 mark).

$$\begin{aligned}
(\sqrt3 + i)^6 &= \left[2\left(\cos\frac\pi6 + i\sin\frac\pi6\right)\right]^6 &&\text{use De Moivre's theorem} \\
&= 2^6(\cos\pi + i\sin\pi) &&\cos\pi = -1 \text{ and } \sin\pi = 0 \\
&= \mathbf{-64}
\end{aligned}$$

This earns (2 marks).

**(ii)** $-8$ has modulus 8 and argument $\pi$. So each root has modulus $8^{1/3} = 2$, and argument $\dfrac{\pi + 2k\pi}{3}$ for $k = 0, 1, 2$ (2 marks). That is $\dfrac\pi3$, $\pi$ and $\dfrac{5\pi}{3}$.

- $k = 0$: $2\left(\cos\dfrac\pi3 + i\sin\dfrac\pi3\right) = \mathbf{1 + i\sqrt3}$
- $k = 1$: $2(\cos\pi + i\sin\pi) = \mathbf{-2}$
- $k = 2$: $2\left(\cos\dfrac{5\pi}{3} + i\sin\dfrac{5\pi}{3}\right) = \mathbf{1 - i\sqrt3}$

The three roots earn (2 marks).

![The three cube roots of −8 on a circle of radius 2, equally spaced: 1 + i√3, −2 and 1 − i√3.](../../mathematics/images/mth101-m1-roots.svg)

**Revise:** [[mathematics/01-core/01-numbers/06-complex-numbers/02-de-moivres-theorem-and-roots-of-unity|De Moivre's Theorem and Roots of Unity]].

</details>

## Question 6

### (a) A slice of a circle
<!-- q: open id="f87e2450" marks="7" -->

(i) A sector of a circle has radius 12 cm and angle 150°. Write the angle in radians, and find the length of the arc and the area of the sector. (ii) Without a calculator, find $\sin 210°$, $\cos 300°$ and $\tan 225°$. (7 marks)

<details><summary>Solution</summary>

**(i)** $150° = 150 \times \dfrac{\pi}{180} = \mathbf{\dfrac{5\pi}{6}}$ (1 mark).

$$\begin{aligned}
\text{Arc} &= r\theta &&\text{put the values in} \\
&= 12 \times \frac{5\pi}{6} &&\text{multiply} \\
&= 10\pi &&\text{work it out} \\
&= \mathbf{31.4 \text{ cm}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{Area} &= \frac12r^2\theta &&\text{put the values in} \\
&= \frac12 \times 144 \times \frac{5\pi}{6} &&\text{multiply} \\
&= 60\pi &&\text{work it out} \\
&= \mathbf{188.5 \text{ cm}^2}
\end{aligned}$$

This earns (2 marks).

![A sector of radius 12 cm and angle 150°, with its arc marked 10π cm and its area 60π square centimetres.](../../mathematics/images/mth101-m1-sector.svg)

**(ii)** Find the quadrant for the sign, then the angle to the $x$-axis for the size.

- $210°$ is in quadrant III, 30° past 180°, where sine is negative: $\sin 210° = -\sin 30° = \mathbf{-\frac12}$ (1 mark).
- $300°$ is in quadrant IV, 60° before 360°, where cosine is positive: $\cos 300° = \cos 60° = \mathbf{\frac12}$ (1 mark).
- $225°$ is in quadrant III, 45° past 180°, where tangent is positive: $\tan 225° = \tan 45° = \mathbf{1}$ (1 mark).

**Revise:** [[mathematics/03-geometry-trigonometry/04-trigonometry/02-graphs-and-identities|Trigonometric Graphs and Identities]].

</details>

### (b) Adding angles, and subtracting sines
<!-- q: open id="9dbb7958" marks="8" -->

(i) $A$ and $B$ are acute angles with $\sin A = \dfrac35$ and $\cos B = \dfrac{5}{13}$. Find $\sin(A + B)$ exactly. (ii) Solve $\sin 5\theta - \sin 3\theta = 0$ for $0° \le \theta \le 90°$. (8 marks)

<details><summary>Solution</summary>

**(i)** Use $\sin^2 + \cos^2 = 1$ for the missing two. Both angles are acute, so take the positive roots.

- $\cos A = \sqrt{1 - \frac{9}{25}} = \sqrt{\frac{16}{25}} = \frac45$ (1 mark).
- $\sin B = \sqrt{1 - \frac{25}{169}} = \sqrt{\frac{144}{169}} = \frac{12}{13}$ (1 mark).

$$\begin{aligned}
\sin(A + B) &= \sin A\cos B + \cos A\sin B &&\text{put the values in} \\
&= \frac35 \times \frac{5}{13} + \frac45 \times \frac{12}{13} &&\text{multiply} \\
&= \frac{15}{65} + \frac{48}{65} &&\text{add} \\
&= \mathbf{\frac{63}{65}}
\end{aligned}$$

This earns (2 marks).

**(ii)** Halfway between $5\theta$ and $3\theta$ is $4\theta$, and half the gap is $\theta$.

$$\begin{aligned}
\sin P - \sin Q &= 2\cos\frac{P + Q}{2}\sin\frac{P - Q}{2} &&\text{put } P = 5\theta \text{ and } Q = 3\theta \text{ in} \\
\sin 5\theta - \sin 3\theta &= 2\cos 4\theta\sin\theta
\end{aligned}$$

This earns (2 marks). It must be 0, so one of the two factors is 0:

- $\sin\theta = 0$ gives $\theta = 0°$.
- $\cos 4\theta = 0$, with $4\theta$ up to 360°, gives $4\theta = 90°, 270°$, so $\theta = 22.5°, 67.5°$ (1 mark).

So $\boldsymbol{\theta = 0°, 22.5°, 67.5°}$ (1 mark).

**Revise:** [[mathematics/03-geometry-trigonometry/04-trigonometry/02-graphs-and-identities|Trigonometric Graphs and Identities]], [[mathematics/03-geometry-trigonometry/04-trigonometry/06-the-factor-formulae|The Factor Formulae]].

</details>

## About this mock exam

We hold no past paper for MTH 101, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Between them, its six questions touch every topic in the course content. Every number is checked, and every picture drawn, by `scripts/diagrams/mth101_mocks.py`.
