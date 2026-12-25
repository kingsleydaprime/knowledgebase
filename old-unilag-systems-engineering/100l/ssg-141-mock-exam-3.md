---
id: 3412e077-8e21-441c-9861-22950f27e60c
kind: exam
minutes: 120
choose: 4
---

# SSG 141 Mock Exam 3

This last mock covers all of SSG 141: inequalities, linear programming, induction, matrices, systems of equations, integration and its methods, improper integrals, reduction formulae, areas, volumes and lengths, numerical integration, and moments of inertia. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Far from −1
<!-- q: open id="335f8a9a" marks="5" -->

Solve the system $|x + 1| > 4$ and $|x| \le 6$. (5 marks)

<details><summary>Solution</summary>

$|x + 1| > 4$ says that $x + 1$ is **more** than 4 steps from 0. So it is above 4 or below $-4$ (1 mark):

- $x + 1 > 4$ gives $x > 3$.
- $x + 1 < -4$ gives $x < -5$.

This earns (1 mark). $|x| \le 6$ means $-6 \le x \le 6$ (1 mark). Now keep the overlap: $\mathbf{-6 \le x < -5}$ or $\mathbf{3 < x \le 6}$ (2 marks).

![Three number lines. |x + 1| > 4 is left of −5 and right of 3. |x| ≤ 6 is from −6 to 6. The overlap is from −6 to −5 and from 3 to 6](../../mathematics/images/ssg141-m3-line.svg)

**Revise:** [[mathematics/01-core/02-algebra/06-inequalities/01-inequalities-in-one-unknown|Inequalities 1]].

</details>

### (b) The carpenter
<!-- q: sketch id="14af0467" marks="8" -->

A carpenter makes $x$ tables and $y$ chairs a week. He makes at most 4 tables and at most 5 chairs. A table takes 1 day of his team's time and a chair takes 2 days, and the team has 12 working days a week in all. The profit is ₦5,000 on a table and ₦4,000 on a chair. Draw the region, list its corners, and find the best plan. (8 marks)

<details><summary>Solution</summary>

Make $P = 5000x + 4000y$ as big as possible, where $x \le 4$, $y \le 5$, $x + 2y \le 12$, $x \ge 0$ and $y \ge 0$ (2 marks).

![The region with corners (0, 0), (4, 0), (4, 4), (2, 5) and (0, 5). The best corner is (4, 4)](../../mathematics/images/ssg141-m3-region.svg)

The drawing earns (2 marks).

The slanting line meets $x = 4$ where $4 + 2y = 12$, so $y = 4$. It meets $y = 5$ where $x + 10 = 12$, so $x = 2$ (2 marks).

| Corner | $P = 5000x + 4000y$ |
|---|---|
| $(0, 0)$ | 0 |
| $(4, 0)$ | 20,000 |
| $(4, 4)$ | $20{,}000 + 16{,}000 = \mathbf{36{,}000}$ |
| $(2, 5)$ | 30,000 |
| $(0, 5)$ | 20,000 |

This earns (1 mark). The best plan is **4 tables and 4 chairs**, for **₦36,000** (1 mark).

**What to check in your drawing:**

- There is an upright line at $x = 4$ and a flat line at $y = 5$.
- The slanting line cuts off the top right corner.
- The region has five corners.

**Revise:** [[operations-research/03-the-geometry-of-linear-programs|The Geometry of Linear Programs]], [[mathematics/01-core/02-algebra/06-inequalities/02-systems-of-inequalities|Inequalities 2]].

</details>

### (c) Why the corners?
<!-- q: open id="500f89b1" marks="2" -->

In linear programming, why is it enough to test the corners? (2 marks)

<details><summary>Solution</summary>

All the plans with the same profit lie on one straight line. Slide that line in the direction of more profit (1 mark). The last place where it still touches the region is always a corner, or a whole edge between two corners (1 mark).

**Revise:** [[operations-research/03-the-geometry-of-linear-programs|The Geometry of Linear Programs]].

</details>

## Question 2

### (a) The sum of the squares
<!-- q: open id="143f017d" marks="7" -->

Prove by induction that $1^2 + 2^2 + \cdots + n^2 = \dfrac{n(n + 1)(2n + 1)}{6}$ for every whole number $n \ge 1$. (7 marks)

<details><summary>Solution</summary>

**The first one, $n = 1$:** the left side is 1, and the right side is $\dfrac{1 \times 2 \times 3}{6} = 1$ ✓ (1 mark).

**Suppose it is true for $n = k$:** $1^2 + \cdots + k^2 = \dfrac{k(k + 1)(2k + 1)}{6}$ (1 mark).

**Show it for $n = k + 1$.** Add $(k + 1)^2$ to both sides (1 mark). The right side becomes:

$$\begin{aligned}
\frac{k(k + 1)(2k + 1)}{6} + (k + 1)^2 &= \frac{(k + 1)\big[k(2k + 1) + 6(k + 1)\big]}{6} &&\text{open the inner brackets} \\
&= \frac{(k + 1)(2k^2 + 7k + 6)}{6} &&\text{factorise} \\
&= \frac{(k + 1)(k + 2)(2k + 3)}{6}
\end{aligned}$$

This earns (3 marks). That is the same formula with $k + 1$ in place of $n$, because $2(k + 1) + 1 = 2k + 3$. So it is true for every $n \ge 1$ (1 mark).

**Revise:** [[mathematics/02-discrete-math/05-induction-and-recursion|Induction]].

</details>

### (b) Does the order matter?
<!-- q: open id="60b63044" marks="4" -->

Let $A = \begin{pmatrix}1 & 2\\ 3 & 4\end{pmatrix}$ and $B = \begin{pmatrix}2 & 0\\ 1 & 3\end{pmatrix}$. Find $AB$ and $BA$. What do they show? (4 marks)

<details><summary>Solution</summary>

Multiply each row of the first by each column of the second:

$$AB = \begin{pmatrix}2 + 2 & 0 + 6\\ 6 + 4 & 0 + 12\end{pmatrix} = \begin{pmatrix}4 & 6\\ 10 & 12\end{pmatrix}$$

This earns (1 mark).

$$BA = \begin{pmatrix}2 + 0 & 4 + 0\\ 1 + 9 & 2 + 12\end{pmatrix} = \begin{pmatrix}2 & 4\\ 10 & 14\end{pmatrix}$$

This earns (1 mark). They are different, so in matrix multiplication the **order matters**. With ordinary numbers it doesn't: $2 \times 3 = 3 \times 2$ (2 marks).

**Revise:** [[mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants|Matrices and Determinants]].

</details>

### (c) A secret code
<!-- q: open id="3067abe8" marks="4" -->

Letters are turned into numbers: A = 1, B = 2, C = 3, D = 4, and so on. Pairs of them are hidden by multiplying by $M = \begin{pmatrix}2 & 1\\ 1 & 1\end{pmatrix}$. You receive the pair $\begin{pmatrix}11\\ 7\end{pmatrix}$. Find the two letters. (4 marks)

<details><summary>Solution</summary>

To undo a multiplication, use the inverse. The determinant is $2 - 1 = 1$, so $M^{-1} = \begin{pmatrix}1 & -1\\ -1 & 2\end{pmatrix}$ (2 marks).

$$\begin{pmatrix}1 & -1\\ -1 & 2\end{pmatrix}\begin{pmatrix}11\\ 7\end{pmatrix} = \begin{pmatrix}11 - 7\\ -11 + 14\end{pmatrix} = \begin{pmatrix}4\\ 3\end{pmatrix}$$

This earns (1 mark). 4 is **D** and 3 is **C** (1 mark).

**Revise:** [[mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants|Matrices and Determinants]].

</details>

## Question 3

### (a) Row echelon form
<!-- q: open id="32cfc6fb" marks="8" -->

Reduce the augmented matrix to row echelon form, and solve $x - y + 2z = 5$, $\;2x + y - z = 1$, $\;x + 2y - z = 2$. (8 marks)

<details><summary>Solution</summary>

$$\left(\begin{array}{ccc|c}1 & -1 & 2 & 5\\ 2 & 1 & -1 & 1\\ 1 & 2 & -1 & 2\end{array}\right)$$

This earns (1 mark). Take 2 × row 1 from row 2, and row 1 from row 3:

$$\left(\begin{array}{ccc|c}1 & -1 & 2 & 5\\ 0 & 3 & -5 & -9\\ 0 & 3 & -3 & -3\end{array}\right)$$

This earns (2 marks). Take row 2 from row 3:

$$\left(\begin{array}{ccc|c}1 & -1 & 2 & 5\\ 0 & 3 & -5 & -9\\ 0 & 0 & 2 & 6\end{array}\right)$$

This earns (2 marks). That is row echelon form. Climb from the bottom:

- $2z = 6$, so $z = \mathbf{3}$ (1 mark).
- $3y - 15 = -9$, so $3y = 6$ and $y = \mathbf{2}$ (1 mark).
- $x - 2 + 6 = 5$, so $x = \mathbf{1}$ (1 mark).

**Revise:** [[mathematics/04-linear-algebra/03-systems-of-linear-equations/01-gaussian-elimination|Gaussian Elimination]].

</details>

### (b) Where did it go?
<!-- q: open id="0d07b5d7" marks="7" -->

A toy car moves along a line with velocity $v = 3t^2 - 12t + 9$ m/s. For the first 3 seconds, find (i) how far it is from where it started, (ii) the total distance it moved. Which fundamental theorem did you use, and why do the two answers differ? (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\int_0^3(3t^2 - 12t + 9)\,dt &= \Big[t^3 - 6t^2 + 9t\Big]_0^3 &&\text{put the limits in} \\
&= 27 - 54 + 27 &&\text{add} \\
&= \mathbf{0 \text{ m}}
\end{aligned}$$

This earns (2 marks). It is back where it started.

**(ii)** $v = 3(t - 1)(t - 3)$, so it stops at $t = 1$ and turns back (1 mark).

- From 0 to 1: $1 - 6 + 9 = 4$ m forwards.
- From 1 to 3: $0 - 4 = -4$, which is 4 m backwards.

The total distance is $4 + 4 = \mathbf{8}$ **m** (2 marks).

We found the area by subtracting two values of an antiderivative, which is the **second fundamental theorem** (1 mark). The two answers differ because an integral counts backward movement as negative, so the two parts cancelled (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration and Integration by Parts]].

</details>

## Question 4

### (a) A repeated bracket
<!-- q: open id="4957b7d0" marks="5" -->

Find $\displaystyle\int \frac{2x + 1}{(x - 2)^2}\,dx$. (5 marks)

<details><summary>Solution</summary>

The bracket is squared, so we need one fraction for each power:

$$\frac{2x + 1}{(x - 2)^2} = \frac{A}{x - 2} + \frac{B}{(x - 2)^2}$$

This earns (1 mark). Multiply by $(x - 2)^2$: $2x + 1 = A(x - 2) + B$. Put $x = 2$: $B = 5$. Compare the $x$ terms: $A = 2$ (2 marks).

$$\int\left(\frac{2}{x - 2} + \frac{5}{(x - 2)^2}\right)dx = \mathbf{2\ln|x - 2| - \frac{5}{x - 2} + C}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/02-partial-fractions|Partial Fractions]].

</details>

### (b) An odd power of sine
<!-- q: open id="023e9e3b" marks="5" -->

Work out $\displaystyle\int_0^\pi \sin^3x\,dx$. (5 marks)

<details><summary>Solution</summary>

Break one sine off, and use $\sin^2x = 1 - \cos^2x$. So $\sin^3x = (1 - \cos^2x)\sin x$ (1 mark).

Let $u = \cos x$, so $du = -\sin x\,dx$. The limits become $\cos 0 = 1$ and $\cos\pi = -1$ (2 marks).

$$\begin{aligned}
\int_0^\pi \sin^3x\,dx &= -\int_1^{-1}(1 - u^2)\,du &&\text{swap the limits, and drop the minus} \\
&= \int_{-1}^1(1 - u^2)\,du &&\text{integrate} \\
&= \left[u - \frac{u^3}{3}\right]_{-1}^1 &&\text{put the limits in} \\
&= \frac23 - \left(-\frac23\right) &&\text{subtract} \\
&= \mathbf{\frac43}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/04-change-of-variables-and-special-methods|Change of Variables]].

</details>

### (c) Endlessly long
<!-- q: open id="e97e6e01" marks="5" -->

Show that $\displaystyle\int_0^\infty \frac{1}{4 + x^2}\,dx$ converges, and find its value. (5 marks)

<details><summary>Solution</summary>

We know that $\displaystyle\int \frac{1}{a^2 + x^2}\,dx = \frac1a\tan^{-1}\frac xa$, and here $a = 2$ (1 mark). Stop at $b$, then let $b$ grow:

$$\begin{aligned}
\int_0^\infty \frac{1}{4 + x^2}\,dx &= \lim_{b \to \infty}\left[\frac12\tan^{-1}\frac x2\right]_0^b &&\text{put the limits in} \\
&= \lim_{b \to \infty}\frac12\tan^{-1}\frac b2 - 0 &&\text{a huge tangent means an angle near } \tfrac{\pi}{2} \\
&= \frac12 \times \frac{\pi}{2} &&\text{multiply} \\
&= \mathbf{\frac{\pi}{4}}
\end{aligned}$$

This earns (3 marks). It settles on a number, so it **converges** (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/05-improper-integrals|Improper Integrals]], [[mathematics/06-calculus/03-calculus-2/04-change-of-variables-and-special-methods|Change of Variables]].

</details>

## Question 5

### (a) The length of a curve
<!-- q: open id="97a291fe" marks="5" -->

Find the length of $y = \dfrac{x^2}{8} - \ln x$ from $x = 1$ to $x = 2$. (Hint: $1 + \left(\dfrac{dy}{dx}\right)^2$ is a perfect square.) (5 marks)

<details><summary>Solution</summary>

$\dfrac{dy}{dx} = \dfrac x4 - \dfrac1x$ (1 mark). Square it, and add 1:

$$\begin{aligned}
1 + \left(\frac x4 - \frac1x\right)^2 &= 1 + \frac{x^2}{16} - \frac12 + \frac{1}{x^2} &&\text{collect the numbers} \\
&= \frac{x^2}{16} + \frac12 + \frac{1}{x^2} &&\text{write it as a square} \\
&= \left(\frac x4 + \frac1x\right)^2
\end{aligned}$$

This earns (2 marks). The root and the square cancel:

$$\begin{aligned}
s &= \int_1^2\left(\frac x4 + \frac1x\right)dx &&\text{integrate} \\
&= \left[\frac{x^2}{8} + \ln x\right]_1^2 &&\text{put the limits in} \\
&= \frac12 + \ln 2 - \frac18 &&\text{subtract} \\
&= \mathbf{\frac38 + \ln 2} \approx 1.068
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/03-applications|Applications of Integration]].

</details>

### (b) The volume of a ball
<!-- q: open id="8f52f554" marks="5" -->

Spin the half circle $y = \sqrt{9 - x^2}$, from $x = -3$ to $x = 3$, round the $x$-axis. Find the volume. Check it with the formula for a ball, $\dfrac43\pi r^3$. What is the area of the half circle itself? (5 marks)

<details><summary>Solution</summary>

Each slice is a disc of radius $y$, and $y^2 = 9 - x^2$ (1 mark).

$$\begin{aligned}
V &= \pi\int_{-3}^3(9 - x^2)\,dx &&\text{integrate} \\
&= \pi\left[9x - \frac{x^3}{3}\right]_{-3}^3 &&\text{put the limits in} \\
&= \pi\big(18 - (-18)\big) &&\text{subtract} \\
&= \mathbf{36\pi}
\end{aligned}$$

This earns (2 marks). **Check:** $\dfrac43\pi(27) = 36\pi$ ✓ (1 mark). The half circle has an area of $\dfrac12\pi(3)^2 = \dfrac{9\pi}{2}$ (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/03-applications|Applications of Integration]].

</details>

### (c) Down the stairs
<!-- q: open id="cd89b2c1" marks="5" -->

For $I_n = \displaystyle\int_0^{\pi/2}\cos^nx\,dx$, you may use $I_n = \dfrac{n - 1}{n}I_{n-2}$. Work out $I_0$ and $I_1$, and then $I_7$ and $I_8$. (5 marks)

<details><summary>Solution</summary>

- $I_0 = \displaystyle\int_0^{\pi/2}1\,dx = \mathbf{\frac{\pi}{2}}$ (1 mark).
- $I_1 = \Big[\sin x\Big]_0^{\pi/2} = \mathbf{1}$ (1 mark).

7 is odd, so it lands on $I_1$:

$$I_7 = \frac67 \cdot \frac45 \cdot \frac23 \cdot 1 = \mathbf{\frac{16}{35}}$$

This earns (1 mark). 8 is even, so it lands on $I_0$:

$$I_8 = \frac78 \cdot \frac56 \cdot \frac34 \cdot \frac12 \cdot \frac{\pi}{2} = \mathbf{\frac{35\pi}{256}}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/06-reduction-formulae|Reduction Formulae]].

</details>

## Question 6

### (a) The promised point
<!-- q: open id="c45254a1" marks="4" -->

Find the average value of $f(x) = \dfrac1x$ on $[1, e]$, and the number $c$ that the mean value theorem promises. Would the theorem apply on $[-1, 1]$? (4 marks)

<details><summary>Solution</summary>

$$\bar{f} = \frac{1}{e - 1}\int_1^e \frac1x\,dx = \frac{1}{e - 1}\Big[\ln x\Big]_1^e = \mathbf{\frac{1}{e - 1}} \approx 0.582$$

This earns (2 marks). Then $\dfrac1c = \dfrac{1}{e - 1}$, so $c = \mathbf{e - 1} \approx 1.718$, which is between 1 and $e$ (1 mark).

**No.** On $[-1, 1]$ the function has a break at $x = 0$, and the theorem needs a continuous function (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/07-mean-value-theorems-for-integrals|Mean Value Theorems for Integrals]].

</details>

### (b) Finding π
<!-- q: open id="9c1733c2" marks="4" -->

$\displaystyle\int_0^1 \frac{4}{1 + x^2}\,dx$ is exactly $\pi$. Estimate it with 4 strips, using (i) the trapezium rule, (ii) Simpson's rule. Give 4 decimal places, and use this table:

| $x$ | 0 | 0.25 | 0.5 | 0.75 | 1 |
|---|---|---|---|---|---|
| $y$ | 4 | 3.7647 | 3.2 | 2.56 | 2 | (4 marks)

<details><summary>Solution</summary>

The width of a strip is $h = 0.25$.

**(i)**

$$T = \frac h2(y_0 + 2y_1 + 2y_2 + 2y_3 + y_4) = 0.125(4 + 7.5294 + 6.4 + 5.12 + 2) = \mathbf{3.1312}$$

This earns (2 marks).

**(ii)**

$$S = \frac h3(y_0 + 4y_1 + 2y_2 + 4y_3 + y_4) = \frac{0.25}{3}(4 + 15.0588 + 6.4 + 10.24 + 2) = \mathbf{3.1416}$$

This earns (2 marks). Simpson's rule has already found $\pi$ to 4 decimal places!

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/01-riemann-sums|Riemann Sums]], [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/02-quadrature-rules-1|Simpson's Rule]].

</details>

### (c) A T-shape
<!-- q: open id="09eee665" marks="7" -->

A T-shape has a top plate 80 mm wide and 20 mm thick, standing on a leg 20 mm wide and 80 mm tall. Find the height of its centroid, its second moment of area about the flat line through the centroid, and its radius of gyration. (7 marks)

<details><summary>Solution</summary>

**The centroid.** Measure from the bottom. Each piece has an area of $20 \times 80 = 1600$ mm². The leg's centre is at 40 mm, and the plate's centre is at $80 + 10 = 90$ mm.

$$\bar{y} = \frac{A_1y_1 + A_2y_2}{A_1 + A_2} = \frac{1600 \times 40 + 1600 \times 90}{3200} = \mathbf{65 \text{ mm}}$$

This earns (2 marks).

![A T-shape with the leg's centre at 40 mm, the plate's centre at 90 mm, and the dashed line through the centroid at 65 mm](../../mathematics/images/ssg141-m3-tee.svg)

**The second moment.** Each piece is $d = 25$ mm from that line. Use $\dfrac{bh^3}{12} + Ad^2$ for each.

$$\begin{aligned}
I_{\text{leg}} &= \frac{20 \times 80^3}{12} + 1600 \times 25^2 &&\text{work out each part} \\
&= 853\,333 + 1\,000\,000 &&\text{add} \\
&= 1\,853\,333
\end{aligned}$$

$$\begin{aligned}
I_{\text{plate}} &= \frac{80 \times 20^3}{12} + 1600 \times 25^2 &&\text{work out each part} \\
&= 53\,333 + 1\,000\,000 &&\text{add} \\
&= 1\,053\,333
\end{aligned}$$

This earns (3 marks). Add them: $I = \mathbf{2\,906\,667 \text{ mm}^4}$ (to the nearest whole number) (1 mark).

$$k = \sqrt{\frac IA} = \sqrt{\frac{2\,906\,667}{3200}} = \mathbf{30.1 \text{ mm}}$$

This earns (1 mark).

**Revise:** [[statics/07-moments-of-inertia|Moments of Inertia]].

</details>

## About this mock exam

We hold no past paper for SSG 141, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Between them, its six questions touch every topic in the course outline. Every number is checked, and every picture drawn, by `scripts/diagrams/ssg141_mocks.py`.
