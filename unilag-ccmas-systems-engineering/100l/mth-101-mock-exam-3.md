---
id: 5fd431f0-5532-4399-b7b3-346703c6eb05
kind: exam
minutes: 120
choose: 4
---

# MTH 101 Mock Exam 3

Like the first two, this mock covers all of MTH 101: sets, real numbers, induction, sequences, series, quadratic equations, the binomial theorem, complex numbers, De Moivre's theorem and roots, trigonometric functions of any angle, and the addition and factor formulae. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Breakfast at the junction
<!-- q: open id="f098fd99" marks="8" -->

70 people passed a food stand one morning. 35 bought akara, 30 bought moi moi and 28 bought puff-puff. 12 bought akara and moi moi, 10 bought akara and puff-puff, and 9 bought moi moi and puff-puff. 5 bought nothing. Find (i) how many bought all three, (ii) how many bought only akara, (iii) how many bought exactly two things. Draw the Venn diagram. (8 marks)

<details><summary>Solution</summary>

**(i)** $70 - 5 = 65$ people bought something (1 mark). Let $x$ be the number who bought all three.

$$\begin{aligned}
|A \cup M \cup P| &= |A| + |M| + |P| - |A \cap M| - |A \cap P| - |M \cap P| + x &&\text{put the values in} \\
65 &= 35 + 30 + 28 - 12 - 10 - 9 + x &&\text{work out the numbers} \\
65 &= 62 + x &&\text{subtract 62 from both sides} \\
\mathbf{3} &\;\mathbf{= x}
\end{aligned}$$

This earns (3 marks).

**(ii)** Take the 3 out of each pair: akara and moi moi only is $12 - 3 = 9$, akara and puff-puff only is $10 - 3 = 7$, and moi moi and puff-puff only is $9 - 3 = 6$ (1 mark). So only akara is $35 - 9 - 7 - 3 = \mathbf{16}$ (1 mark).

**(iii)** Exactly two: $9 + 7 + 6 = \mathbf{22}$ (1 mark).

The drawing earns (1 mark).

![Three overlapping circles for akara, moi moi and puff-puff. All three: 3. Two only: 9, 7 and 6. One only: 16, 12 and 12. Outside: 5.](../../mathematics/images/mth101-m3-venn.svg)

**What to check in your drawing:** 3 in the middle, 9, 7 and 6 around it, 16, 12 and 12 in the outer parts, and 5 outside the circles. All of them add up to 70.

**Revise:** [[mathematics/01-core/01-numbers/04-sets/01-sets|Sets]].

</details>

### (b) A sum with powers of 2
<!-- q: open id="07790ab3" marks="7" -->

Prove by induction that $1 + 2(2) + 3(2^2) + 4(2^3) + \cdots + n(2^{n-1}) = (n - 1)2^n + 1$ for every whole number $n \ge 1$. (7 marks)

<details><summary>Solution</summary>

**First step, $n = 1$.** The left side is 1. The right side is $(1 - 1)2^1 + 1 = 1$ ✓ (1 mark).

**Next step.** Suppose that it is true for $n = k$: $1 + 2(2) + \cdots + k(2^{k-1}) = (k - 1)2^k + 1$ (1 mark). The next term is $(k + 1)2^k$. Add it (1 mark):

$$\begin{aligned}
1 + 2(2) + \cdots + k(2^{k-1}) + (k + 1)2^k &= (k - 1)2^k + 1 + (k + 1)2^k &&\text{put the } 2^k \text{ terms together} \\
&= (k - 1 + k + 1)2^k + 1 &&\text{collect like terms} \\
&= 2k \times 2^k + 1 &&2 \times 2^k = 2^{k+1} \\
&= \mathbf{k\,2^{k+1} + 1}
\end{aligned}$$

This earns (3 marks). With $k + 1$ in place of $n$, the formula says $(k + 1 - 1)2^{k+1} + 1$, which is the same thing. So if it is true for $k$, it is true for $k + 1$. It is true for 1, so it is true for **every** $n \ge 1$ (1 mark).

**Revise:** [[mathematics/02-discrete-math/05-induction-and-recursion|Induction and Recursion]].

</details>

## Question 2

### (a) Each term makes the next
<!-- q: open id="cccb2e22" marks="8" -->

Let $a_1 = 1$ and $a_{n+1} = \sqrt{2a_n + 8}$. (i) Find $a_2$ and $a_3$ to 2 decimal places. (ii) Show that every term is below 4. (iii) Show that the sequence is increasing. (iv) Say why it converges, and find its limit. (8 marks)

<details><summary>Solution</summary>

**(i)** $a_2 = \sqrt{2 + 8} = \sqrt{10} = \mathbf{3.16}$, and $a_3 = \sqrt{2(3.162) + 8} = \sqrt{14.325} = \mathbf{3.78}$ (1 mark).

**(ii)** $a_1 = 1 < 4$. If $a_n < 4$, then $a_{n+1} < \sqrt{2(4) + 8} = \sqrt{16} = 4$. So by induction every term is **below 4** (2 marks).

**(iii)** All the terms are positive, so compare squares:

$$\begin{aligned}
a_{n+1}^2 - a_n^2 &= 2a_n + 8 - a_n^2 &&\text{factorise} \\
&= (4 - a_n)(2 + a_n)
\end{aligned}$$

Both brackets are positive, because $0 < a_n < 4$. So $a_{n+1} > a_n$, and it is **increasing** (2 marks).

**(iv)** It is increasing with a ceiling, so it converges to some number $L$ (1 mark).

$$\begin{aligned}
L &= \sqrt{2L + 8} &&\text{square both sides} \\
L^2 &= 2L + 8 &&\text{bring everything to one side} \\
L^2 - 2L - 8 &= 0 &&\text{factorise} \\
(L - 4)(L + 2) &= 0
\end{aligned}$$

The terms are positive, so $L$ can't be $-2$. So $\mathbf{L = 4}$ (2 marks).

![Dots for the sequence 1, 3.16, 3.78, 3.95 and on, climbing to the dashed line at 4.](../../mathematics/images/mth101-m3-seq.svg)

**Revise:** [[mathematics/06-calculus/08-real-analysis/02-sequences-and-convergence-2|Sequences and Convergence 2]].

</details>

### (b) True or false?
<!-- q: open id="99fb7f17" marks="7" -->

(i) Write $0.41666\ldots$ as a fraction in its lowest terms. (ii) Say whether each statement is true or false, with a short proof or an example: the sum of two rational numbers is always rational; the product of two irrational numbers is always irrational. (7 marks)

<details><summary>Solution</summary>

**(i)** One digit repeats, but only after two others. Multiply by 100 and by 1000, so that both have only 6s after the point.

$$\begin{aligned}
x &= 0.41666\ldots &&\text{multiply by 1000, and by 100} \\
1000x &= 416.666\ldots \text{ and } 100x = 41.666\ldots &&\text{subtract the second from the first} \\
900x &= 375 &&\text{divide both sides by 900} \\
x &= \frac{375}{900} &&\text{divide top and bottom by 75} \\
x &= \mathbf{\frac{5}{12}}
\end{aligned}$$

This earns (3 marks).

**(ii)** The first is **true** (1 mark). Take two rational numbers $\dfrac pq$ and $\dfrac rs$, where the letters are integers and the bottoms aren't 0. Then $\dfrac pq + \dfrac rs = \dfrac{ps + qr}{qs}$, and that is again an integer over an integer that isn't 0 (1 mark).

The second is **false** (1 mark). $\sqrt2$ is irrational, but $\sqrt2 \times \sqrt2 = 2$, which is rational (1 mark). One example that breaks the rule is enough.

**Revise:** [[mathematics/01-core/00-foundations/01-number-systems|Number Systems]].

</details>

## Question 3

### (a) The price of an orange
<!-- q: open id="662a00c3" marks="8" -->

A trader spends ₦6,000 on oranges. If each orange had cost ₦50 less, the same money would have bought 4 more. Find the price of one orange, and how many the trader bought. (8 marks)

<details><summary>Solution</summary>

Let the price be $x$ naira. The trader buys $\dfrac{6000}{x}$ oranges. At the lower price it would be $\dfrac{6000}{x - 50}$, and that is 4 more (2 marks).

$$\begin{aligned}
\frac{6000}{x - 50} - \frac{6000}{x} &= 4 &&\text{multiply both sides by } x(x - 50) \\
6000x - 6000(x - 50) &= 4x(x - 50) &&\text{open the brackets} \\
6000x - 6000x + 300{,}000 &= 4x^2 - 200x &&\text{collect like terms} \\
300{,}000 &= 4x^2 - 200x &&\text{divide both sides by 4} \\
75{,}000 &= x^2 - 50x &&\text{subtract 75,000 from both sides} \\
0 &= x^2 - 50x - 75{,}000
\end{aligned}$$

This earns (3 marks). $a = 1$, $b = -50$, $c = -75{,}000$.

$$\begin{aligned}
x &= \frac{-b \pm \sqrt{b^2 - 4ac}}{2a} &&\text{put the values in} \\
&= \frac{50 \pm \sqrt{2500 + 300{,}000}}{2} &&\text{add, then take the square root} \\
&= \frac{50 \pm 550}{2}
\end{aligned}$$

So $x = 300$ or $x = -250$ (1 mark). A price can't be negative, so one orange cost $\mathbf{₦300}$ (1 mark). The trader bought $\dfrac{6000}{300} = \mathbf{20}$ oranges (1 mark).

**Check:** at ₦250, $6000 \div 250 = 24$, which is 4 more ✓.

**Revise:** [[mathematics/01-core/02-algebra/04-quadratic-equations/01-the-theory-of-quadratic-equations-1|The Theory of Quadratic Equations 1]].

</details>

### (b) From a fraction to an angle
<!-- q: open id="e132beaf" marks="7" -->

Let $z = \dfrac{1 + 3i}{1 - 2i}$. (i) Write $z$ as $x + iy$. (ii) Find its modulus and its principal argument. (iii) Show it on an Argand diagram, and write it in polar form. (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
z &= \frac{1 + 3i}{1 - 2i} &&\text{multiply top and bottom by the conjugate, } 1 + 2i \\
&= \frac{(1 + 3i)(1 + 2i)}{(1 - 2i)(1 + 2i)} &&\text{open the brackets} \\
&= \frac{1 + 2i + 3i + 6i^2}{1 - 4i^2} &&i^2 = -1 \\
&= \frac{-5 + 5i}{5} &&\text{divide both parts by 5} \\
&= \mathbf{-1 + i}
\end{aligned}$$

This earns (3 marks).

**(ii)** Modulus: $|z| = \sqrt{(-1)^2 + 1^2} = \mathbf{\sqrt2}$ (1 mark). It is in the second quadrant, and the angle to the real axis is $\tan^{-1}1 = \dfrac\pi4$. So the principal argument is $\pi - \dfrac\pi4 = \mathbf{\dfrac{3\pi}{4}}$ (1 mark).

**(iii)** The drawing earns (1 mark). $\boldsymbol{z = \sqrt2\left(\cos\dfrac{3\pi}{4} + i\sin\dfrac{3\pi}{4}\right)}$ (1 mark).

![An Argand diagram with z at (−1, 1). Its distance from 0 is √2 and its angle from the positive real axis is 3π/4.](../../mathematics/images/mth101-m3-argand.svg)

**What to check in your drawing:** $z$ at $(-1, 1)$, up and to the left, with the angle measured from the **positive** real axis.

**Revise:** [[mathematics/01-core/01-numbers/06-complex-numbers/01-complex-numbers|Complex Numbers]].

</details>

## Question 4

### (a) Four corners
<!-- q: open id="6390a001" marks="8" -->

Find all the solutions of $z^4 = -4$ in the form $x + iy$, and show them on an Argand diagram. (8 marks)

<details><summary>Solution</summary>

$-4$ is on the negative real axis, so its modulus is 4 and its argument is $\pi$ (1 mark).

Each root has modulus $4^{1/4} = \sqrt2$ (1 mark), and argument $\dfrac{\pi + 2k\pi}{4}$ for $k = 0, 1, 2, 3$. Those are $\dfrac\pi4$, $\dfrac{3\pi}{4}$, $\dfrac{5\pi}{4}$ and $\dfrac{7\pi}{4}$ (2 marks).

The cosine and sine of each of these are $\pm\dfrac{\sqrt2}{2}$, and $\sqrt2 \times \dfrac{\sqrt2}{2} = 1$. So:

- $k = 0$: $\mathbf{1 + i}$
- $k = 1$: $\mathbf{-1 + i}$
- $k = 2$: $\mathbf{-1 - i}$
- $k = 3$: $\mathbf{1 - i}$

The four roots earn (3 marks), and the drawing earns (1 mark).

![The four fourth roots of −4 at the corners of a square: 1 + i, −1 + i, −1 − i and 1 − i, on a circle of radius √2.](../../mathematics/images/mth101-m3-roots.svg)

**Check:** $(1 + i)^2 = 2i$, and $(2i)^2 = -4$ ✓.

**What to check in your drawing:** four points at the corners of a square with its centre at 0, one in each quadrant.

**Revise:** [[mathematics/01-core/01-numbers/06-complex-numbers/02-de-moivres-theorem-and-roots-of-unity|De Moivre's Theorem and Roots of Unity]].

</details>

### (b) Two in the middle
<!-- q: open id="ece5f477" marks="7" -->

(i) Find the two middle terms of $(2x + y)^5$. (ii) Find the sum of all the coefficients in the expansion, without expanding. (7 marks)

<details><summary>Solution</summary>

**(i)** There are $5 + 1 = 6$ terms, so the middle two are the 3rd and the 4th. They have $r = 2$ and $r = 3$ (1 mark).

$$\begin{aligned}
T_{r+1} &= \binom nr a^{n-r}b^r &&\text{put } r = 2 \text{ in} \\
T_3 &= \binom52 (2x)^3y^2 &&\text{work out each part} \\
&= 10 \times 8x^3 \times y^2 &&\text{multiply} \\
&= \mathbf{80x^3y^2}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
T_{r+1} &= \binom nr a^{n-r}b^r &&\text{put } r = 3 \text{ in} \\
T_4 &= \binom53 (2x)^2y^3 &&\text{work out each part} \\
&= 10 \times 4x^2 \times y^3 &&\text{multiply} \\
&= \mathbf{40x^2y^3}
\end{aligned}$$

This earns (2 marks).

**(ii)** Put $x = 1$ and $y = 1$. Every power becomes 1, and only the coefficients are left (1 mark). So their sum is $(2 + 1)^5 = 3^5 = \mathbf{243}$ (1 mark).

**Revise:** [[mathematics/01-core/02-algebra/09-binomial-theorem/01-the-binomial-theorem-1|The Binomial Theorem 1]].

</details>

## Question 5

### (a) A cube root by hand
<!-- q: open id="85547457" marks="8" -->

(i) Expand $\sqrt[3]{8 - x}$ up to the term in $x^2$, and say for which $x$ it works. (ii) Use it to estimate $\sqrt[3]{7.9}$ to 5 decimal places. (8 marks)

<details><summary>Solution</summary>

**(i)** Get a 1 in front first.

$$\begin{aligned}
(8 - x)^{1/3} &= \left[8\left(1 - \frac x8\right)\right]^{1/3} &&\text{give the power to each part} \\
&= 8^{1/3}\left(1 - \frac x8\right)^{1/3} &&\text{work out } 8^{1/3} \\
&= 2\left(1 - \frac x8\right)^{1/3}
\end{aligned}$$

This earns (2 marks). Now use $n = \frac13$ and $u = -\dfrac x8$.

$$\begin{aligned}
2(1 + u)^n &= 2\left[1 + nu + \frac{n(n - 1)}{2!}u^2 + \cdots\right] &&\text{put } n = \tfrac13 \text{ in} \\
&= 2\left[1 + \frac13u - \frac19u^2 + \cdots\right] &&\text{put } u = -\tfrac x8 \text{ in} \\
&= 2\left[1 - \frac{x}{24} - \frac{x^2}{576} - \cdots\right] &&\text{open the bracket} \\
&= \mathbf{2 - \frac{x}{12} - \frac{x^2}{288} - \cdots}
\end{aligned}$$

This earns (3 marks). It works when $\left|\dfrac x8\right| < 1$, which is $\mathbf{|x| < 8}$ (1 mark).

**(ii)** $7.9 = 8 - 0.1$, so $x = 0.1$.

$$\begin{aligned}
\sqrt[3]{8 - x} &\approx 2 - \frac{x}{12} - \frac{x^2}{288} &&\text{put } x = 0.1 \text{ in} \\
\sqrt[3]{7.9} &\approx 2 - \frac{0.1}{12} - \frac{0.01}{288} &&\text{divide} \\
&= 2 - 0.0083333 - 0.0000347 &&\text{subtract} \\
&= \mathbf{1.99163}
\end{aligned}$$

This earns (2 marks). The calculator gives the same 5 decimal places.

**Revise:** [[mathematics/01-core/02-algebra/09-binomial-theorem/02-the-binomial-theorem-2|The Binomial Theorem 2]].

</details>

### (b) One tablet a day
<!-- q: open id="fec392b2" marks="7" -->

(i) A patient takes a 200 mg tablet every day. By the next day, 30% of the drug in the body is still there. How much is in the body just after the third tablet, and what does the amount just after a tablet settle to in the long run? (ii) Test $\displaystyle\sum_{n=1}^\infty \frac{2n + 1}{5n - 2}$ for convergence. (7 marks)

<details><summary>Solution</summary>

**(i)** Just after the third tablet there is 200 from today, $0.3 \times 200 = 60$ from yesterday, and $0.3 \times 60 = 18$ from the day before. Together: $200 + 60 + 18 = \mathbf{278 \text{ mg}}$ (2 marks).

In the long run it is a geometric series with $a = 200$ and $r = 0.3$, and $|r| < 1$ (1 mark).

$$\begin{aligned}
S &= \frac{a}{1 - r} &&\text{put the values in} \\
&= \frac{200}{1 - 0.3} &&\text{subtract} \\
&= \frac{200}{0.7} &&\text{divide} \\
&= \mathbf{285.7 \text{ mg}}
\end{aligned}$$

This earns (1 mark).

![Bars for the amount just after each tablet: 200, 260, 278, 283.4 and on, settling below the dashed line at 285.7 mg.](../../mathematics/images/mth101-m3-dose.svg)

**(ii)** Use the divergence test: do the terms go to 0? (1 mark)

$$\begin{aligned}
a_n &= \frac{2n + 1}{5n - 2} &&\text{divide top and bottom by } n \\
&= \frac{2 + \frac1n}{5 - \frac2n} &&\text{let } n \to \infty \\
&\to \mathbf{\frac25}
\end{aligned}$$

This earns (1 mark). The terms go to $\frac25$, not to 0, so the series **diverges** (1 mark).

**Revise:** [[mathematics/06-calculus/08-real-analysis/03-series-and-convergence-tests-1|Series and Convergence Tests 1]].

</details>

## Question 6

### (a) A turning wheel, and an equation
<!-- q: open id="4a463f95" marks="8" -->

(i) A bicycle wheel of radius 35 cm turns through 240° without slipping. Write 240° in radians, and find how far the bicycle moves. (ii) Solve $2\cos^2\theta - \cos\theta - 1 = 0$ for $0° \le \theta < 360°$. (8 marks)

<details><summary>Solution</summary>

**(i)** $240° = 240 \times \dfrac{\pi}{180} = \mathbf{\dfrac{4\pi}{3}}$ radians (1 mark). The bicycle moves as far as the arc that touches the road:

$$\begin{aligned}
s &= r\theta &&\text{put the values in} \\
&= 35 \times \frac{4\pi}{3} &&\text{multiply} \\
&= \mathbf{146.6 \text{ cm}}
\end{aligned}$$

This earns (2 marks).

![A wheel of radius 35 cm with an angle of 240° marked. The arc is 146.6 cm long, and the wheel rolls the same distance along the road.](../../mathematics/images/mth101-m3-wheel.svg)

**(ii)** It is a quadratic with $\cos\theta$ in the place of $x$. Write $c$ for $\cos\theta$.

$$\begin{aligned}
2c^2 - c - 1 &= 0 &&\text{split } {-c} \text{ into } {-2c} + c \\
2c^2 - 2c + c - 1 &= 0 &&\text{take } 2c \text{ out of the first two terms} \\
2c(c - 1) + 1(c - 1) &= 0 &&\text{take out the bracket } (c - 1) \\
(c - 1)(2c + 1) &= 0
\end{aligned}$$

This earns (2 marks). So $\cos\theta = 1$ or $\cos\theta = -\dfrac12$ (1 mark).

- $\cos\theta = 1$ gives $\theta = 0°$.
- $\cos\theta = -\dfrac12$: $\cos 60° = \dfrac12$, and cosine is negative in quadrants II and III. So $\theta = 180° - 60° = 120°$ and $\theta = 180° + 60° = 240°$ (1 mark).

So $\boldsymbol{\theta = 0°, 120°, 240°}$ (1 mark).

**Revise:** [[mathematics/03-geometry-trigonometry/04-trigonometry/02-graphs-and-identities|Trigonometric Graphs and Identities]], [[mathematics/01-core/02-algebra/04-quadratic-equations/01-the-theory-of-quadratic-equations-1|The Theory of Quadratic Equations 1]].

</details>

### (b) Exact values
<!-- q: open id="531cba6a" marks="7" -->

(i) Find $\cos 105° + \cos 15°$ exactly. (ii) $A$ is an acute angle with $\cos A = \dfrac45$. Find $\sin 2A$ and $\cos 2A$ exactly. (7 marks)

<details><summary>Solution</summary>

**(i)** Halfway is $\dfrac{105 + 15}{2} = 60°$, and half the gap is $\dfrac{105 - 15}{2} = 45°$ (1 mark).

$$\begin{aligned}
\cos P + \cos Q &= 2\cos\frac{P + Q}{2}\cos\frac{P - Q}{2} &&\text{put the values in} \\
&= 2\cos 60°\cos 45° &&\text{use the exact values} \\
&= 2 \times \frac12 \times \frac{\sqrt2}{2} &&\text{multiply} \\
&= \mathbf{\frac{\sqrt2}{2}}
\end{aligned}$$

This earns (2 marks).

**(ii)** $\sin A = \sqrt{1 - \frac{16}{25}} = \sqrt{\frac{9}{25}} = \frac35$, positive because $A$ is acute (1 mark).

$$\begin{aligned}
\sin 2A &= 2\sin A\cos A &&\text{put the values in} \\
&= 2 \times \frac35 \times \frac45 &&\text{multiply} \\
&= \mathbf{\frac{24}{25}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\cos 2A &= \cos^2A - \sin^2A &&\text{put the values in} \\
&= \frac{16}{25} - \frac{9}{25} &&\text{subtract} \\
&= \mathbf{\frac{7}{25}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/03-geometry-trigonometry/04-trigonometry/06-the-factor-formulae|The Factor Formulae]], [[mathematics/03-geometry-trigonometry/04-trigonometry/02-graphs-and-identities|Trigonometric Graphs and Identities]].

</details>

## About this mock exam

We hold no past paper for MTH 101, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Between them, its six questions touch every topic in the course content. Every number is checked, and every picture drawn, by `scripts/diagrams/mth101_mocks.py`.
