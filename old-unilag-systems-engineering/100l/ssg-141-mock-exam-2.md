---
id: e6563fb3-15c5-4838-8e58-b65e956919f4
kind: exam
minutes: 120
choose: 4
---

# SSG 141 Mock Exam 2

Like Mock 1, this one covers all of SSG 141: inequalities, linear programming, induction, matrices, systems of equations, integration and its methods, improper integrals, reduction formulae, areas, volumes and lengths, numerical integration, and moments of inertia. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) A square in the inequality
<!-- q: open id="575df71c" marks="5" -->

Solve the system $x^2 - 5x + 4 < 0$ and $2x - 1 \ge 3$. (5 marks)

<details><summary>Solution</summary>

**The first one.** Factorise: $(x - 1)(x - 4) < 0$. The brackets are 0 at $x = 1$ and $x = 4$ (1 mark). Test $x = 2$: $(1)(-2) = -2$, which is negative. Test $x = 0$: $(-1)(-4) = 4$, which is positive. So it is true for $1 < x < 4$ (2 marks).

**The second one.**

$$\begin{aligned}
2x - 1 &\ge 3 &&\text{add 1 to both sides} \\
2x &\ge 4 &&\text{divide both sides by 2} \\
x &\ge 2
\end{aligned}$$

This earns (1 mark). The overlap is $\mathbf{2 \le x < 4}$ (1 mark).

**Revise:** [[mathematics/01-core/02-algebra/06-inequalities/01-inequalities-in-one-unknown|Inequalities 1]].

</details>

### (b) The cheapest feed
<!-- q: sketch id="7d3ad1f3" marks="10" -->

A farmer mixes bags of feed A ($x$) and feed B ($y$). Feed A costs ₦200 a bag and gives 2 units of energy and 1 unit of protein. Feed B costs ₦300 a bag and gives 1 unit of energy and 3 units of protein. The animals need at least 8 units of energy and at least 9 units of protein. Draw the region, and find the cheapest mix. (10 marks)

<details><summary>Solution</summary>

**The programme.** Make $C = 200x + 300y$ as small as possible, where $2x + y \ge 8$, $x + 3y \ge 9$, $x \ge 0$ and $y \ge 0$ (2 marks).

![The region above both lines, with corners (0, 8), (3, 2) and (9, 0). The cheapest corner is (3, 2)](../../mathematics/images/ssg141-m2-region.svg)

"At least" means **above** the lines, so the region goes on forever upwards. That's fine, because we want the smallest cost. The drawing earns (3 marks).

**Where the lines meet.** From the first, $y = 8 - 2x$. Put it into the second:

$$\begin{aligned}
x + 3(8 - 2x) &= 9 &&\text{open the bracket} \\
x + 24 - 6x &= 9 &&\text{collect the } x \text{ terms} \\
24 - 5x &= 9 &&\text{subtract 24 from both sides} \\
-5x &= -15 &&\text{divide both sides by } {-5} \\
x &= 3
\end{aligned}$$

So $y = 8 - 6 = 2$ (2 marks).

| Corner | $C = 200x + 300y$ |
|---|---|
| $(0, 8)$ | 2400 |
| $(3, 2)$ | $600 + 600 = \mathbf{1200}$ |
| $(9, 0)$ | 1800 |

This earns (2 marks). The cheapest mix is **3 bags of A and 2 bags of B**, for **₦1,200** (1 mark).

**What to check in your drawing:**

- The energy line goes from $(4, 0)$ to $(0, 8)$, and the protein line from $(9, 0)$ to $(0, 3)$.
- The shaded part is on the side away from $(0, 0)$.

**Revise:** [[operations-research/03-the-geometry-of-linear-programs|The Geometry of Linear Programs]], [[mathematics/01-core/02-algebra/06-inequalities/02-systems-of-inequalities|Inequalities 2]].

</details>

## Question 2

### (a) Always divisible by 5
<!-- q: open id="00d47d80" marks="6" -->

Prove by induction that $6^n - 1$ is divisible by 5 for every whole number $n \ge 1$. (6 marks)

<details><summary>Solution</summary>

**The first one, $n = 1$:** $6 - 1 = 5$, which is divisible by 5 ✓ (1 mark).

**Suppose it is true for $n = k$.** Then $6^k - 1 = 5m$ for some whole number $m$, so $6^k = 5m + 1$ (1 mark).

**Show it for $n = k + 1$:**

$$\begin{aligned}
6^{k+1} - 1 &= 6 \times 6^k - 1 &&\text{put } 6^k = 5m + 1 \\
&= 6(5m + 1) - 1 &&\text{open the bracket} \\
&= 30m + 5 &&\text{take out 5} \\
&= 5(6m + 1)
\end{aligned}$$

This earns (3 marks). It is 5 times a whole number, so it is divisible by 5. By induction, it is true for every $n \ge 1$ (1 mark).

**Revise:** [[mathematics/02-discrete-math/05-induction-and-recursion|Induction]].

</details>

### (b) A 3 by 3 determinant
<!-- q: open id="1619f67e" marks="4" -->

Find the determinant of $\begin{pmatrix}2 & 1 & 3\\ 0 & 4 & 1\\ 5 & 2 & 1\end{pmatrix}$. (4 marks)

<details><summary>Solution</summary>

Go along the top row. For each number, cover its row and its column, and find the small determinant that is left. The signs go $+, -, +$ (1 mark).

$$\begin{aligned}
\det &= 2(4 \times 1 - 1 \times 2) - 1(0 \times 1 - 1 \times 5) + 3(0 \times 2 - 4 \times 5) &&\text{work out the brackets} \\
&= 2(2) - 1(-5) + 3(-20) &&\text{multiply} \\
&= 4 + 5 - 60 &&\text{add} \\
&= \mathbf{-51}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants|Matrices and Determinants]].

</details>

### (c) When there is no inverse
<!-- q: open id="2fa6353c" marks="5" -->

For which values of $k$ does $\begin{pmatrix}k & 3\\ 12 & k\end{pmatrix}$ have no inverse? What does a determinant of 0 mean for the two lines $kx + 3y = 1$ and $12x + ky = 1$? (5 marks)

<details><summary>Solution</summary>

There is no inverse when the determinant is 0, because you would have to divide by it (1 mark).

$$\begin{aligned}
k \times k - 3 \times 12 &= 0 &&\text{multiply} \\
k^2 - 36 &= 0 &&\text{add 36 to both sides} \\
k^2 &= 36 &&\text{take the square root} \\
k &= \mathbf{6} \text{ or } k = \mathbf{-6}
\end{aligned}$$

This earns (2 marks). A determinant of 0 means that the two lines have the same slope (1 mark). So they never cross at a single point: they are parallel, or they are the same line (1 mark).

**Revise:** [[mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants|Matrices and Determinants]].

</details>

## Question 3

### (a) None, or endlessly many
<!-- q: open id="28d80a17" marks="8" -->

Use row reduction on $x + y + z = 3$, $\;x + 2y + 3z = 7$, $\;2x + 3y + 4z = k$. For which $k$ are there solutions? Find them all. (8 marks)

<details><summary>Solution</summary>

$$\left(\begin{array}{ccc|c}1 & 1 & 1 & 3\\ 1 & 2 & 3 & 7\\ 2 & 3 & 4 & k\end{array}\right)$$

Take row 1 from row 2, and 2 × row 1 from row 3:

$$\left(\begin{array}{ccc|c}1 & 1 & 1 & 3\\ 0 & 1 & 2 & 4\\ 0 & 1 & 2 & k - 6\end{array}\right)$$

This earns (2 marks). Take row 2 from row 3:

$$\left(\begin{array}{ccc|c}1 & 1 & 1 & 3\\ 0 & 1 & 2 & 4\\ 0 & 0 & 0 & k - 10\end{array}\right)$$

This earns (1 mark). The last row says $0 = k - 10$.

- If $k$ isn't 10, that is impossible, so there is **no solution** (1 mark).
- If $k = \mathbf{10}$, the last row says $0 = 0$, which tells us nothing new. So $z$ is free (1 mark).

Let $z = t$, any number. Row 2 gives $y = 4 - 2t$ (1 mark). Row 1 gives $x = 3 - y - z = 3 - (4 - 2t) - t = -1 + t$ (1 mark). So the solutions are $\mathbf{(-1 + t,\; 4 - 2t,\; t)}$. For example, $t = 0$ gives $(-1, 4, 0)$ (1 mark).

**Revise:** [[mathematics/04-linear-algebra/03-systems-of-linear-equations/01-gaussian-elimination|Gaussian Elimination]].

</details>

### (b) Tickets at the gate
<!-- q: open id="0caf57a0" marks="7" -->

Three adults and two children pay ₦8,000 at a park. One adult and four children pay ₦6,000. Write a matrix equation, and find the price of each ticket. (7 marks)

<details><summary>Solution</summary>

Let an adult ticket cost $a$ and a child's ticket cost $c$. Then $3a + 2c = 8000$ and $a + 4c = 6000$ (1 mark).

$$\begin{pmatrix}3 & 2\\ 1 & 4\end{pmatrix}\begin{pmatrix}a\\ c\end{pmatrix} = \begin{pmatrix}8000\\ 6000\end{pmatrix}$$

This earns (1 mark). The determinant is $12 - 2 = 10$ (1 mark).

$$\begin{aligned}
\begin{pmatrix}a\\ c\end{pmatrix} &= \frac{1}{10}\begin{pmatrix}4 & -2\\ -1 & 3\end{pmatrix}\begin{pmatrix}8000\\ 6000\end{pmatrix} &&\text{multiply rows by the column} \\
&= \frac{1}{10}\begin{pmatrix}20000\\ 10000\end{pmatrix} &&\text{divide by 10} \\
&= \begin{pmatrix}2000\\ 1000\end{pmatrix}
\end{aligned}$$

This earns (3 marks). An adult pays **₦2,000** and a child pays **₦1,000** (1 mark).

**Revise:** [[mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants|Matrices and Determinants]], [[mathematics/04-linear-algebra/03-systems-of-linear-equations/01-gaussian-elimination|Gaussian Elimination]].

</details>

## Question 4

### (a) Differentiate an integral
<!-- q: open id="c8e642d8" marks="4" -->

Find (i) $\dfrac{d}{dx}\displaystyle\int_0^x \sqrt{1 + t^2}\,dt$, (ii) $\dfrac{d}{dx}\displaystyle\int_0^{x^2} e^t\,dt$. (4 marks)

<details><summary>Solution</summary>

**(i)** By the first fundamental theorem, swap $t$ for $x$: $\mathbf{\sqrt{1 + x^2}}$ (2 marks).

**(ii)** Put the end, $x^2$, in place of $t$. Then multiply by the derivative of the end, which is $2x$ (1 mark). The answer is $\mathbf{2xe^{x^2}}$ (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration and Integration by Parts]], [[mathematics/06-calculus/03-calculus-2/07-mean-value-theorems-for-integrals|Mean Value Theorems for Integrals]].

</details>

### (b) A definite integral
<!-- q: open id="a7484fd9" marks="3" -->

Work out $\displaystyle\int_1^4\left(\sqrt{x} + \frac{1}{\sqrt{x}}\right)dx$. (3 marks)

<details><summary>Solution</summary>

Write them as powers, $x^{1/2} + x^{-1/2}$:

$$\begin{aligned}
\int_1^4\left(x^{1/2} + x^{-1/2}\right)dx &= \left[\frac23x^{3/2} + 2x^{1/2}\right]_1^4 &&\text{put the limits in} \\
&= \left(\frac{16}{3} + 4\right) - \left(\frac23 + 2\right) &&\text{subtract} \\
&= \mathbf{\frac{20}{3}}
\end{aligned}$$

Integrating earns (2 marks), and the answer earns (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration and Integration by Parts]].

</details>

### (c) Integration by parts
<!-- q: open id="d86909c5" marks="4" -->

Work out $\displaystyle\int_1^e x^2\ln x\,dx$. (4 marks)

<details><summary>Solution</summary>

Choose $u = \ln x$ and $dv = x^2\,dx$, so $du = \dfrac1x\,dx$ and $v = \dfrac{x^3}{3}$ (1 mark).

$$\begin{aligned}
\int_1^e x^2\ln x\,dx &= \left[\frac{x^3}{3}\ln x\right]_1^e - \int_1^e \frac{x^2}{3}\,dx &&\text{integrate} \\
&= \left[\frac{x^3}{3}\ln x - \frac{x^3}{9}\right]_1^e &&\text{put the limits in} \\
&= \left(\frac{e^3}{3} - \frac{e^3}{9}\right) - \left(0 - \frac19\right) &&\text{put them over 9} \\
&= \mathbf{\frac{2e^3 + 1}{9}} \approx 4.575
\end{aligned}$$

This earns (3 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration and Integration by Parts]].

</details>

### (d) A tangent swap
<!-- q: open id="c4313684" marks="4" -->

Use $x = 2\tan\theta$ to work out $\displaystyle\int_0^2 \frac{1}{4 + x^2}\,dx$. Why wouldn't partial fractions help here? (4 marks)

<details><summary>Solution</summary>

$dx = 2\sec^2\theta\,d\theta$, and $4 + x^2 = 4(1 + \tan^2\theta) = 4\sec^2\theta$ (1 mark). At $x = 0$, $\theta = 0$. At $x = 2$, $\tan\theta = 1$, so $\theta = \dfrac{\pi}{4}$ (1 mark).

$$\int_0^{\pi/4} \frac{2\sec^2\theta}{4\sec^2\theta}\,d\theta = \int_0^{\pi/4} \frac12\,d\theta = \mathbf{\frac{\pi}{8}}$$

This earns (1 mark). Partial fractions need a bottom that factorises, and $4 + x^2$ has no real factors, because it is never 0 (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/04-change-of-variables-and-special-methods|Change of Variables]], [[mathematics/06-calculus/03-calculus-2/02-partial-fractions|Partial Fractions]].

</details>

## Question 5

### (a) Endlessly tall
<!-- q: open id="78ade2f5" marks="5" -->

Work out each integral, or show that it diverges: (i) $\displaystyle\int_0^4 \frac{1}{\sqrt{x}}\,dx$, (ii) $\displaystyle\int_0^1 \frac{1}{x^2}\,dx$. (5 marks)

<details><summary>Solution</summary>

Both functions shoot up at $x = 0$. So start at a small $t$, and let $t$ slide down to 0 (1 mark).

**(i)**

$$\begin{aligned}
\int_0^4 x^{-1/2}\,dx &= \lim_{t \to 0^+}\Big[2\sqrt{x}\Big]_t^4 &&\text{put the limits in} \\
&= \lim_{t \to 0^+}(4 - 2\sqrt{t}) &&\sqrt{t} \text{ goes to 0} \\
&= \mathbf{4}
\end{aligned}$$

This earns (2 marks).

**(ii)** $\left[-\dfrac1x\right]_t^1 = -1 + \dfrac1t$. As $t$ goes to 0, $\dfrac1t$ grows forever, so it **diverges** (2 marks).

**Revise:** [[mathematics/06-calculus/03-calculus-2/05-improper-integrals|Improper Integrals]].

</details>

### (b) A reduction formula
<!-- q: open id="f5692b2d" marks="5" -->

Let $I_n = \displaystyle\int_0^\infty x^ne^{-x}\,dx$. Show that $I_n = nI_{n-1}$ for $n \ge 1$, and find $I_4$. You may use the fact that $x^ne^{-x}$ goes to 0 as $x$ goes to infinity. (5 marks)

<details><summary>Solution</summary>

By parts, with $u = x^n$ and $dv = e^{-x}\,dx$. Then $du = nx^{n-1}\,dx$ and $v = -e^{-x}$ (1 mark).

$$\begin{aligned}
I_n &= \Big[-x^ne^{-x}\Big]_0^\infty + n\int_0^\infty x^{n-1}e^{-x}\,dx &&\text{the bracket is 0 at both ends} \\
&= 0 + nI_{n-1}
\end{aligned}$$

This earns (2 marks). The easy one is $I_0 = \displaystyle\int_0^\infty e^{-x}\,dx = 1$ (1 mark). So

$$I_4 = 4 \times 3 \times 2 \times 1 \times I_0 = \mathbf{24}$$

This earns (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/06-reduction-formulae|Reduction Formulae]].

</details>

### (c) A bowl
<!-- q: open id="229e3d03" marks="5" -->

The region under $y = x^2$ from $x = 0$ to $x = 2$ is spun round the **$y$-axis**. Find the volume with cylindrical shells. Then write down, but don't work out, the integral for the length of the curve from $x = 0$ to $x = 2$. (5 marks)

<details><summary>Solution</summary>

A shell is a thin tube with radius $x$, height $y = x^2$ and thickness $dx$ (1 mark).

$$\begin{aligned}
V &= 2\pi\int_a^b x\,f(x)\,dx &&\text{put } f(x) = x^2 \\
&= 2\pi\int_0^2 x^3\,dx &&\text{integrate} \\
&= 2\pi\left[\frac{x^4}{4}\right]_0^2 &&\text{put the limits in} \\
&= \mathbf{8\pi}
\end{aligned}$$

This earns (3 marks). For the length, $\dfrac{dy}{dx} = 2x$, so $s = \displaystyle\int_0^2 \sqrt{1 + 4x^2}\,dx$ (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/03-applications|Applications of Integration]].

</details>

## Question 6

### (a) The average temperature
<!-- q: open id="657b67ae" marks="5" -->

For 6 hours, the temperature is $T(t) = 24 + 6t - t^2$ °C. Find the average, and the times at which the temperature is equal to it. Which theorem says that there must be at least one? (5 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
\bar{T} &= \frac16\int_0^6(24 + 6t - t^2)\,dt &&\text{integrate} \\
&= \frac16\left[24t + 3t^2 - \frac{t^3}{3}\right]_0^6 &&\text{put the limits in} \\
&= \frac16(144 + 108 - 72) &&\text{add, then divide} \\
&= \mathbf{30\ °C}
\end{aligned}$$

This earns (2 marks). Now solve $24 + 6t - t^2 = 30$. That is $t^2 - 6t + 6 = 0$, so $t = 3 \pm \sqrt3$. The times are $\mathbf{1.27}$ and $\mathbf{4.73}$ hours (2 marks). It is the **mean value theorem for integrals**, and it applies because $T$ is continuous (1 mark).

**Revise:** [[mathematics/06-calculus/03-calculus-2/07-mean-value-theorems-for-integrals|Mean Value Theorems for Integrals]].

</details>

### (b) Across a river
<!-- q: open id="a5cf733a" marks="4" -->

A river is 12 m wide. Its depth is measured every 3 m: 0, 2, 3, 2 and 0 metres. Estimate the area of the cross-section with (i) the trapezium rule, (ii) Simpson's rule. (4 marks)

<details><summary>Solution</summary>

The width of a strip is $h = 3$.

**(i)**

$$T = \frac h2(y_0 + 2y_1 + 2y_2 + 2y_3 + y_4) = \frac32(0 + 4 + 6 + 4 + 0) = \mathbf{21 \text{ m}^2}$$

This earns (2 marks).

**(ii)**

$$S = \frac h3(y_0 + 4y_1 + 2y_2 + 4y_3 + y_4) = 1(0 + 8 + 6 + 8 + 0) = \mathbf{22 \text{ m}^2}$$

This earns (2 marks).

**Revise:** [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/01-riemann-sums|Riemann Sums]], [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/02-quadrature-rules-1|Simpson's Rule]].

</details>

### (c) A round pole
<!-- q: open id="93e3f78f" marks="6" -->

A pole's end is a circle of radius 3 cm. Find its second moment of area about a line through its centre, and then about a line that touches its edge. Find the radius of gyration about the edge line. (6 marks)

<details><summary>Solution</summary>

**Through the centre:** $I_c = \dfrac{\pi r^4}{4} = \dfrac{81\pi}{4} = \mathbf{63.6 \text{ cm}^4}$ (1 mark).

**About the edge:** $A = \pi r^2 = 9\pi$, and $d = 3$ cm (1 mark).

$$\begin{aligned}
I &= I_c + Ad^2 &&\text{put the values in} \\
&= \frac{81\pi}{4} + 9\pi \times 9 &&\text{multiply} \\
&= \frac{81\pi}{4} + 81\pi &&\text{add} \\
&= \frac{405\pi}{4} \approx \mathbf{318.1 \text{ cm}^4}
\end{aligned}$$

This earns (2 marks).

![A circle of radius 3 cm with a dashed line through its centre and another one touching its edge, 3 cm away](../../mathematics/images/ssg141-m2-circle.svg)

**The radius of gyration:**

$$k = \sqrt{\frac IA} = \sqrt{\frac{405\pi/4}{9\pi}} = \sqrt{11.25} = \mathbf{3.35 \text{ cm}}$$

This earns (2 marks).

**Revise:** [[statics/07-moments-of-inertia|Moments of Inertia]].

</details>

## About this mock exam

We hold no past paper for SSG 141, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Between them, its six questions touch every topic in the course outline. Every number is checked, and every picture drawn, by `scripts/diagrams/ssg141_mocks.py`.
