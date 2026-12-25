---
id: f4d54cef-c404-488d-aec3-baa15c1e36f1
kind: exam
minutes: 120
choose: 4
---

# SSG 141 Mock Exam 1

This mock covers all of SSG 141: inequalities, linear programming, induction, matrices, systems of equations, integration and its methods, improper integrals, reduction formulae, areas, volumes and lengths, numerical integration, and moments of inertia. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Two inequalities at once
<!-- q: open id="b8e39831" marks="4" -->

Solve the system $2x + 1 > 5$ and $3x - 4 \le 11$. (4 marks)

<details><summary>Solution</summary>

Solve each one alone.

$$\begin{aligned}
2x + 1 &> 5 &&\text{subtract 1 from both sides} \\
2x &> 4 &&\text{divide both sides by 2} \\
x &> 2
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
3x - 4 &\le 11 &&\text{add 4 to both sides} \\
3x &\le 15 &&\text{divide both sides by 3} \\
x &\le 5
\end{aligned}$$

This earns (1 mark). Both must be true, so keep only the overlap: $\mathbf{2 < x \le 5}$ (2 marks).

**Revise:** [[mathematics/01-core/02-algebra/06-inequalities/01-inequalities-in-one-unknown|Inequalities 1]].

</details>

### (b) The snack seller
<!-- q: sketch id="27deca3f" marks="11" -->

A woman fries trays of chin chin ($x$) and puff-puff ($y$). A tray of chin chin takes 2 kg of flour, and a tray of puff-puff takes 1 kg. She has 10 kg of flour. She can sell at most 6 trays in all. Her profit is ₦500 on a tray of chin chin and ₦400 on a tray of puff-puff. Write this as a linear programme, draw the region, and find the best plan. (11 marks)

<details><summary>Solution</summary>

**The programme.** Make $P = 500x + 400y$ as big as possible (1 mark), where:

- $2x + y \le 10$ (flour)
- $x + y \le 6$ (trays)
- $x \ge 0$ and $y \ge 0$, because nobody fries $-2$ trays

This earns (2 marks).

![The region under both lines, with corners (0, 0), (5, 0), (4, 2) and (0, 6). The best corner is (4, 2)](../../mathematics/images/ssg141-m1-region.svg)

The drawing earns (3 marks). The two lines meet where $2x + y = 10$ and $x + y = 6$. Take the second from the first: $x = 4$, so $y = 2$ (2 marks).

**Test every corner,** because the best plan is always at one (2 marks):

| Corner | $P = 500x + 400y$ |
|---|---|
| $(0, 0)$ | 0 |
| $(5, 0)$ | 2500 |
| $(4, 2)$ | $2000 + 800 = \mathbf{2800}$ |
| $(0, 6)$ | 2400 |

She should fry **4 trays of chin chin and 2 of puff-puff**, for a profit of **₦2,800** (1 mark).

**What to check in your drawing:**

- The flour line goes from $(5, 0)$ to $(0, 10)$, and the tray line from $(6, 0)$ to $(0, 6)$.
- The shaded part is under **both** lines and touches the point $(0, 0)$.

**Revise:** [[operations-research/03-the-geometry-of-linear-programs|The Geometry of Linear Programs]], [[mathematics/01-core/02-algebra/06-inequalities/02-systems-of-inequalities|Inequalities 2]].

</details>

## Question 2

### (a) The sum of the odd numbers
<!-- q: open id="ffb2c4f4" marks="6" -->

Prove by induction that $1 + 3 + 5 + \cdots + (2n - 1) = n^2$ for every whole number $n \ge 1$. (6 marks)

<details><summary>Solution</summary>

Induction is like a line of dominoes. Show that the first one falls, and that each one knocks down the next.

**The first domino, $n = 1$.** The left side is $1$, and the right side is $1^2 = 1$ ✓ (1 mark).

**Suppose it is true for $n = k$:** $1 + 3 + \cdots + (2k - 1) = k^2$ (1 mark).

**Show it for $n = k + 1$.** The next odd number is $2(k + 1) - 1 = 2k + 1$ (1 mark). Add it to both sides:

$$\begin{aligned}
1 + 3 + \cdots + (2k - 1) + (2k + 1) &= k^2 + 2k + 1 &&\text{factorise} \\
&= (k + 1)^2
\end{aligned}$$

This earns (2 marks). That is the same formula with $k + 1$ in place of $n$. So it is true for every $n \ge 1$ (1 mark).

**Revise:** [[mathematics/02-discrete-math/05-induction-and-recursion|Induction]].

</details>

### (b) Solve with the inverse
<!-- q: open id="771a5c8d" marks="5" -->

Write $3x + y = 9$ and $5x + 2y = 16$ as one matrix equation, and solve it with the inverse matrix. (5 marks)

<details><summary>Solution</summary>

$$\begin{pmatrix}3 & 1\\ 5 & 2\end{pmatrix}\begin{pmatrix}x\\ y\end{pmatrix} = \begin{pmatrix}9\\ 16\end{pmatrix}$$

This earns (1 mark). The determinant is $3 \times 2 - 1 \times 5 = 1$ (1 mark). For the inverse, swap the 3 and the 2, change the signs of the other two, and divide by the determinant:

$$\begin{aligned}
\begin{pmatrix}x\\ y\end{pmatrix} &= \begin{pmatrix}2 & -1\\ -5 & 3\end{pmatrix}\begin{pmatrix}9\\ 16\end{pmatrix} &&\text{multiply rows by the column} \\
&= \begin{pmatrix}18 - 16\\ -45 + 48\end{pmatrix} &&\text{add} \\
&= \begin{pmatrix}2\\ 3\end{pmatrix}
\end{aligned}$$

The inverse earns (1 mark). So $x = \mathbf{2}$ and $y = \mathbf{3}$ (2 marks).

**Revise:** [[mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants|Matrices and Determinants]].

</details>

### (c) Two shops
<!-- q: open id="731a84f1" marks="4" -->

Shop A sells 10 loaves and 5 tins of milk in a day. Shop B sells 8 loaves and 12 tins. A loaf costs ₦1,200 and a tin of milk costs ₦700. Use one matrix multiplication to find what each shop takes in. (4 marks)

<details><summary>Solution</summary>

Put one shop in each row, and the prices in a column:

$$\begin{pmatrix}10 & 5\\ 8 & 12\end{pmatrix}\begin{pmatrix}1200\\ 700\end{pmatrix} = \begin{pmatrix}12000 + 3500\\ 9600 + 8400\end{pmatrix} = \begin{pmatrix}15500\\ 18000\end{pmatrix}$$

Setting it up earns (2 marks). Shop A takes in **₦15,500** and Shop B takes in **₦18,000** (2 marks).

**Revise:** [[mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants|Matrices and Determinants]].

</details>

## Question 3

### (a) Row reduction
<!-- q: open id="efcca269" marks="9" -->

Use row reduction to solve $x + y + z = 6$, $\;2x + 3y + z = 11$, $\;x + 2y + 3z = 14$. (9 marks)

<details><summary>Solution</summary>

Write only the numbers. The aim is a staircase of zeros at the bottom left, which is called **row echelon form**.

$$\left(\begin{array}{ccc|c}1 & 1 & 1 & 6\\ 2 & 3 & 1 & 11\\ 1 & 2 & 3 & 14\end{array}\right)$$

This earns (1 mark). Take 2 × row 1 from row 2, and row 1 from row 3:

$$\left(\begin{array}{ccc|c}1 & 1 & 1 & 6\\ 0 & 1 & -1 & -1\\ 0 & 1 & 2 & 8\end{array}\right)$$

This earns (2 marks). Take row 2 from row 3:

$$\left(\begin{array}{ccc|c}1 & 1 & 1 & 6\\ 0 & 1 & -1 & -1\\ 0 & 0 & 3 & 9\end{array}\right)$$

This earns (2 marks). Now start at the bottom and climb:

- Row 3: $3z = 9$, so $z = \mathbf{3}$ (1 mark).
- Row 2: $y - 3 = -1$, so $y = \mathbf{2}$ (1 mark).
- Row 1: $x + 2 + 3 = 6$, so $x = \mathbf{1}$ (1 mark).

**Check** in the second equation: $2(1) + 3(2) + 3 = 11$ ✓ (1 mark).

**Revise:** [[mathematics/04-linear-algebra/03-systems-of-linear-equations/01-gaussian-elimination|Gaussian Elimination]].

</details>

### (b) The two fundamental theorems
<!-- q: open id="6a1f05f2" marks="6" -->

(i) Work out $\displaystyle\int_1^2(6x^2 - 2x)\,dx$. (ii) Find $\dfrac{d}{dx}\displaystyle\int_2^x(t^3 + 1)\,dt$. (iii) Say in one sentence what the two theorems tell us together. (6 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\int_1^2(6x^2 - 2x)\,dx &= \Big[2x^3 - x^2\Big]_1^2 &&\text{put the limits in} \\
&= (16 - 4) - (2 - 1) &&\text{subtract} \\
&= \mathbf{11}
\end{aligned}$$

This earns (3 marks).

**(ii)** Differentiating undoes the integral, so just swap $t$ for $x$: $\mathbf{x^3 + 1}$. The 2 doesn't matter (2 marks).

**(iii)** Differentiating and integrating undo each other, which is why an area can be found by subtracting two values of an antiderivative (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration and Integration by Parts]], [[mathematics/06-calculus/03-calculus-2/07-mean-value-theorems-for-integrals|Mean Value Theorems for Integrals]].

</details>

## Question 4

### (a) Partial fractions
<!-- q: open id="c98dbb17" marks="5" -->

Find $\displaystyle\int \frac{3x + 1}{(x - 1)(x + 3)}\,dx$. (5 marks)

<details><summary>Solution</summary>

Split it into two simple fractions:

$$\frac{3x + 1}{(x - 1)(x + 3)} = \frac{A}{x - 1} + \frac{B}{x + 3}$$

Multiply both sides by the whole bottom: $3x + 1 = A(x + 3) + B(x - 1)$ (1 mark).

- Put $x = 1$: $4 = 4A$, so $A = 1$ (1 mark).
- Put $x = -3$: $-8 = -4B$, so $B = 2$ (1 mark).

$$\int \left(\frac{1}{x - 1} + \frac{2}{x + 3}\right)dx = \mathbf{\ln|x - 1| + 2\ln|x + 3| + C}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/02-partial-fractions|Partial Fractions]].

</details>

### (b) A change of variable
<!-- q: open id="a78369a9" marks="4" -->

Work out $\displaystyle\int_0^2 3x^2\sqrt{x^3 + 1}\,dx$. (4 marks)

<details><summary>Solution</summary>

Let $u = x^3 + 1$, so $du = 3x^2\,dx$ (1 mark). When $x = 0$, $u = 1$. When $x = 2$, $u = 9$ (1 mark).

$$\begin{aligned}
\int_0^2 3x^2\sqrt{x^3 + 1}\,dx &= \int_1^9 u^{1/2}\,du &&\text{integrate} \\
&= \left[\frac23u^{3/2}\right]_1^9 &&\text{put the limits in} \\
&= \frac23(27 - 1) &&\text{subtract, then multiply} \\
&= \mathbf{\frac{52}{3}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/04-change-of-variables-and-special-methods|Change of Variables]].

</details>

### (c) Areas that never end
<!-- q: open id="253e0482" marks="6" -->

Work out each integral, or show that it diverges: (i) $\displaystyle\int_1^\infty \frac{1}{x^3}\,dx$, (ii) $\displaystyle\int_1^\infty \frac{1}{\sqrt{x}}\,dx$. (6 marks)

<details><summary>Solution</summary>

Stop at an ordinary number $b$ first, and then let $b$ grow without end (1 mark).

**(i)**

$$\begin{aligned}
\int_1^\infty x^{-3}\,dx &= \lim_{b \to \infty}\left[-\frac{1}{2x^2}\right]_1^b &&\text{put the limits in} \\
&= \lim_{b \to \infty}\left(-\frac{1}{2b^2} + \frac12\right) &&\tfrac{1}{2b^2} \text{ goes to 0} \\
&= \mathbf{\frac12}
\end{aligned}$$

This earns (3 marks).

**(ii)** $\displaystyle\int_1^b x^{-1/2}\,dx = \Big[2\sqrt{x}\Big]_1^b = 2\sqrt{b} - 2$. As $b$ grows, this grows forever, so the integral **diverges** (2 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/05-improper-integrals|Improper Integrals]].

</details>

## Question 5

### (a) Between a line and a curve
<!-- q: open id="ccc7bf1f" marks="5" -->

Find the area between $y = x + 2$ and $y = x^2$. (5 marks)

<details><summary>Solution</summary>

They meet where $x^2 = x + 2$. So $x^2 - x - 2 = 0$, which is $(x - 2)(x + 1) = 0$. That gives $x = -1$ and $x = 2$ (2 marks). Between them, the line is on top (try $x = 0$: 2 against 0).

$$\begin{aligned}
A &= \int_{-1}^2(x + 2 - x^2)\,dx &&\text{integrate} \\
&= \left[\frac{x^2}{2} + 2x - \frac{x^3}{3}\right]_{-1}^2 &&\text{put the limits in} \\
&= \frac{10}{3} - \left(-\frac76\right) &&\text{subtract} \\
&= \mathbf{\frac92}
\end{aligned}$$

This earns (3 marks).

![The line y = x + 2 and the curve y = x², with the area between them from −1 to 2 shaded](../../mathematics/images/ssg141-m1-area.svg)

**Revise:** [[mathematics/06-calculus/03-calculus-2/03-applications|Applications of Integration]].

</details>

### (b) A length and a volume
<!-- q: open id="01f37afd" marks="4" -->

(i) Find the length of the curve $y = \frac23x^{3/2}$ from $x = 0$ to $x = 3$. (ii) Write down, but don't work out, the integral for the volume when the region under this curve is spun round the $x$-axis. (4 marks)

<details><summary>Solution</summary>

**(i)** $\dfrac{dy}{dx} = x^{1/2}$, so $\left(\dfrac{dy}{dx}\right)^2 = x$ (1 mark).

$$\begin{aligned}
s &= \int_a^b \sqrt{1 + \left(\tfrac{dy}{dx}\right)^2}\,dx &&\text{put the parts in} \\
&= \int_0^3 \sqrt{1 + x}\,dx &&\text{integrate} \\
&= \left[\frac23(1 + x)^{3/2}\right]_0^3 &&\text{put the limits in} \\
&= \frac23(8 - 1) &&\text{multiply} \\
&= \mathbf{\frac{14}{3}}
\end{aligned}$$

This earns (2 marks).

**(ii)** $V = \pi\displaystyle\int_0^3 y^2\,dx = \pi\int_0^3 \frac49x^3\,dx$ (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/03-applications|Applications of Integration]].

</details>

### (c) Powers of sine and cosine
<!-- q: open id="1e007040" marks="3" -->

You may use $I_n = \dfrac{n - 1}{n}I_{n-2}$ for $\displaystyle\int_0^{\pi/2}\sin^nx\,dx$ and for $\displaystyle\int_0^{\pi/2}\cos^nx\,dx$. Find $\displaystyle\int_0^{\pi/2}\cos^5x\,dx$ and $\displaystyle\int_0^{\pi/2}\sin^6x\,dx$. (3 marks)

<details><summary>Solution</summary>

5 is odd, so we land on $I_1 = 1$. 6 is even, so we land on $I_0 = \dfrac{\pi}{2}$ (1 mark).

$$I_5 = \frac45 \cdot \frac23 \cdot 1 = \mathbf{\frac{8}{15}}$$

This earns (1 mark).

$$I_6 = \frac56 \cdot \frac34 \cdot \frac12 \cdot \frac{\pi}{2} = \mathbf{\frac{5\pi}{32}}$$

This earns (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/06-reduction-formulae|Reduction Formulae]].

</details>

### (d) The average height
<!-- q: open id="6f8dc8b7" marks="3" -->

Find the average value of $f(x) = 3x^2$ on $[0, 2]$, and the point $c$ where $f$ is equal to it. (3 marks)

<details><summary>Solution</summary>

$$\bar{f} = \frac12\int_0^2 3x^2\,dx = \frac12\Big[x^3\Big]_0^2 = \frac82 = \mathbf{4}$$

This earns (2 marks). Then $3c^2 = 4$, so $c = \sqrt{\dfrac43} = \mathbf{1.155}$. The negative root is outside the stretch (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/07-mean-value-theorems-for-integrals|Mean Value Theorems for Integrals]].

</details>

## Question 6

### (a) Two estimates
<!-- q: open id="7887db22" marks="6" -->

Estimate $\displaystyle\int_0^2 \sqrt{1 + x^3}\,dx$ with 4 strips, using (i) the trapezium rule, (ii) Simpson's rule. Give 3 decimal places, and use this table:

| $x$ | 0 | 0.5 | 1 | 1.5 | 2 |
|---|---|---|---|---|---|
| $y$ | 1 | 1.0607 | 1.4142 | 2.0917 | 3 | (6 marks)

<details><summary>Solution</summary>

The width of a strip is $h = 0.5$.

**(i)**

$$\begin{aligned}
T &= \frac h2(y_0 + 2y_1 + 2y_2 + 2y_3 + y_4) &&\text{put the values in} \\
&= 0.25(1 + 2.1214 + 2.8284 + 4.1834 + 3) &&\text{add} \\
&= 0.25 \times 13.1332 &&\text{multiply} \\
&= \mathbf{3.283}
\end{aligned}$$

This earns (3 marks).

**(ii)**

$$\begin{aligned}
S &= \frac h3(y_0 + 4y_1 + 2y_2 + 4y_3 + y_4) &&\text{put the values in} \\
&= \frac{0.5}{3}(1 + 4.2428 + 2.8284 + 8.3668 + 3) &&\text{add} \\
&= \frac{0.5}{3} \times 19.438 &&\text{multiply} \\
&= \mathbf{3.240}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/01-riemann-sums|Riemann Sums]], [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/02-quadrature-rules-1|Simpson's Rule]].

</details>

### (b) A wooden beam
<!-- q: open id="18091bcd" marks="9" -->

A beam's end is a rectangle 60 mm wide and 120 mm tall. Find its second moment of area (i) about the flat line through its centroid, (ii) about its base, using the parallel-axis theorem. (iii) Find its radius of gyration about the centroid line. (iv) How many times stiffer is it than the same beam laid on its side? (9 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
I_c &= \frac{bh^3}{12} &&\text{put the values in} \\
&= \frac{60 \times 120^3}{12} &&\text{work it out} \\
&= \mathbf{8\,640\,000 \text{ mm}^4}
\end{aligned}$$

This earns (2 marks).

**(ii)** The area is $A = 60 \times 120 = 7200$ mm². From the centroid to the base is $d = 60$ mm (1 mark).

$$\begin{aligned}
I &= I_c + Ad^2 &&\text{put the values in} \\
&= 8\,640\,000 + 7200 \times 3600 &&\text{multiply} \\
&= 8\,640\,000 + 25\,920\,000 &&\text{add} \\
&= \mathbf{34\,560\,000 \text{ mm}^4}
\end{aligned}$$

This earns (2 marks).

**(iii)**

$$k = \sqrt{\frac{I_c}{A}} = \sqrt{\frac{8\,640\,000}{7200}} = \sqrt{1200} = \mathbf{34.6 \text{ mm}}$$

This earns (2 marks).

**(iv)** On its side, $b = 120$ and $h = 60$: $I = \dfrac{120 \times 60^3}{12} = 2\,160\,000$ mm⁴ (1 mark). And $8\,640\,000 \div 2\,160\,000 = 4$, so it is **4 times** stiffer standing up (1 mark).

**Revise:** [[statics/07-moments-of-inertia|Moments of Inertia]].

</details>

## About this mock exam

We hold no past paper for SSG 141, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Between them, its six questions touch every topic in the course outline. Every number is checked, and every picture drawn, by `scripts/diagrams/ssg141_mocks.py`.
