---
id: 8483be5e-bdbe-42a6-bb95-04dfc19dae7c
kind: exam
minutes: 120
choose: 4
---

# GEG 126 Mock Exam 3

This last mock covers all of GEG 126: real and complex numbers, De Moivre's theorem, inequalities, induction, matrices, systems of linear equations, complex functions and linear programming. It has more questions set in real life. Sit it closed book, on paper, in one go.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Staying inside the set
<!-- q: open id="dae2587d" marks="5" -->

A set is **closed** under an operation if doing that operation on its members always gives another member. Say whether each statement is true or false. Give a reason or an example.

1. The natural numbers are closed under subtraction.
2. The integers are closed under division.
3. The rational numbers are closed under addition.
4. The irrational numbers are closed under multiplication.
5. The irrational numbers are closed under addition. (5 marks)

<details><summary>Solution</summary>

1. **False.** $3 - 5 = -2$, which is not a natural number (1 mark).
2. **False.** $1 \div 2 = \frac12$, which is not an integer (1 mark).
3. **True.** $\dfrac{a}{b} + \dfrac{c}{d} = \dfrac{ad + bc}{bd}$. The top and bottom are still integers, and the bottom is not 0 (1 mark).
4. **False.** $\sqrt2 \times \sqrt2 = 2$, which is rational (1 mark).
5. **False.** $\sqrt5 + (-\sqrt5) = 0$, which is rational (1 mark).

One example is enough to show that a statement is false. To show it is true, you need a reason that covers every case.

**Revise:** [[mathematics/01-core/00-foundations/01-number-systems|Number Systems]].

</details>

### (b) Far from zero
<!-- q: open id="1df1624e" marks="5" -->

Solve $|3x + 2| > 8$, and show the answer on a number line. (5 marks)

<details><summary>Solution</summary>

"More than 8 steps from 0" means past 8 on the right, **or** past $-8$ on the left (1 mark).

**On the right:**

$$\begin{aligned}
3x + 2 &> 8 &&\text{subtract 2 from both sides} \\
3x &> 6 &&\text{divide both sides by 3} \\
x &> 2
\end{aligned}$$

This earns (1 mark).

**On the left:**

$$\begin{aligned}
3x + 2 &< -8 &&\text{subtract 2 from both sides} \\
3x &< -10 &&\text{divide both sides by 3} \\
x &< -\tfrac{10}{3}
\end{aligned}$$

This earns (1 mark). The answer is $\mathbf{x < -\frac{10}{3}}$ **or** $\mathbf{x > 2}$ (1 mark).

![Number line with two separate stretches: left of −10/3 and right of 2, both with open circles](../../mathematics/images/geg126-m3-line.svg)

The number line shows two separate stretches, with open circles at $-\frac{10}{3}$ and 2 (1 mark).

**Revise:** [[mathematics/01-core/02-algebra/06-inequalities/01-inequalities-in-one-unknown|Inequalities 1: One Unknown]].

</details>

### (c) Bring it to one side first
<!-- q: open id="4fccad6c" marks="5" -->

Solve $x^2 + 3x \le 10$. (5 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
x^2 + 3x &\le 10 &&\text{subtract 10 from both sides} \\
x^2 + 3x - 10 &\le 0 &&\text{factorise: } 5 \times (-2) = -10 \text{ and } 5 + (-2) = 3 \\
(x + 5)(x - 2) &\le 0
\end{aligned}$$

This earns (2 marks). The critical values are $-5$ and $2$ (1 mark).

| Part | Test | $x + 5$ | $x - 2$ | Product |
|---|---|---|---|---|
| $x < -5$ | $-6$ | $-1$ | $-8$ | $+8$, positive |
| $-5 < x < 2$ | $0$ | $5$ | $-2$ | $-10$, **negative** |
| $x > 2$ | $3$ | $8$ | $1$ | $+8$, positive |

The table earns (1 mark). The sign is $\le$, so the ends are included: $\mathbf{-5 \le x \le 2}$ (1 mark).

**Revise:** [[mathematics/01-core/02-algebra/06-inequalities/01-inequalities-in-one-unknown|Inequalities 1: One Unknown]].

</details>

## Question 2

### (a) Find the complex number
<!-- q: open id="a46b1189" marks="4" -->

Find the real numbers $x$ and $y$ such that $(x + iy)(2 + i) = 5 + 5i$. (4 marks)

<details><summary>Solution</summary>

Divide both sides by $2 + i$, using its conjugate, $2 - i$ (1 mark).

$$\begin{aligned}
x + iy &= \frac{5 + 5i}{2 + i} &&\text{multiply top and bottom by } 2 - i \\
&= \frac{(5 + 5i)(2 - i)}{(2 + i)(2 - i)} &&\text{open the brackets} \\
&= \frac{10 - 5i + 10i - 5i^2}{4 - i^2} &&\text{put } {-1} \text{ in place of } i^2 \\
&= \frac{10 - 5i + 10i + 5}{5} &&\text{add the like terms} \\
&= \frac{15 + 5i}{5} &&\text{divide each part by 5} \\
&= 3 + i
\end{aligned}$$

The working earns (2 marks). So $\mathbf{x = 3}$ and $\mathbf{y = 1}$ (1 mark).

**Revise:** [[mathematics/01-core/01-numbers/06-complex-numbers/01-complex-numbers|Complex Numbers]].

</details>

### (b) The third quadrant
<!-- q: open id="b01f2deb" marks="4" -->

Find the modulus and the principal argument of $z = -\sqrt3 - i$. (4 marks)

<details><summary>Solution</summary>

**The modulus:** $|z| = \sqrt{(-\sqrt3)^2 + (-1)^2} = \sqrt{3 + 1} = \mathbf{2}$ (1 mark).

**The argument.** Both parts are negative, so $z$ is in the third quadrant (1 mark). The reference angle is $\tan^{-1}\frac{1}{\sqrt3} = \frac{\pi}{6}$ (1 mark). In the third quadrant,

$$\operatorname{Arg} z = -\left(\pi - \frac{\pi}{6}\right) = \mathbf{-\frac{5\pi}{6}}$$

This earns (1 mark). A calculator alone gives $\frac{\pi}{6}$, which points into the first quadrant, so always check the quadrant.

**Revise:** [[mathematics/01-core/01-numbers/06-complex-numbers/01-complex-numbers|Complex Numbers]].

</details>

### (c) Fourth roots
<!-- q: sketch id="7ff9cea8" marks="7" -->

Find all the solutions of $z^4 = -4$ in the form $a + ib$, and draw them on an Argand diagram. (7 marks)

<details><summary>Solution</summary>

**Polar form:** $-4 = 4(\cos\pi + i\sin\pi)$ (1 mark).

**The modulus of each root:** $4^{1/4} = \sqrt2$ (1 mark).

**The arguments:** $\dfrac{\pi + 2k\pi}{4}$ for $k = 0, 1, 2, 3$, which gives $\dfrac{\pi}{4}, \dfrac{3\pi}{4}, \dfrac{5\pi}{4}, \dfrac{7\pi}{4}$ (1 mark).

For $k = 0$: $\sqrt2\left(\cos\frac{\pi}{4} + i\sin\frac{\pi}{4}\right) = \sqrt2\left(\frac{1}{\sqrt2} + \frac{1}{\sqrt2}i\right) = 1 + i$. The others are the same size, with different signs.

The four roots are $\mathbf{1 + i}$, $\mathbf{-1 + i}$, $\mathbf{-1 - i}$ and $\mathbf{1 - i}$ (2 marks).

![The four fourth roots of −4 at 1 + i, −1 + i, −1 − i and 1 − i, the corners of a square on the circle of radius √2](../../mathematics/images/geg126-m3-roots.svg)

The drawing earns (2 marks).

**What to check in your drawing:**

- All four points are on one circle of radius $\sqrt2$, about 1.41, around 0.
- They are $90°$ apart and make a square.
- None of them is on an axis.

**Revise:** [[mathematics/01-core/01-numbers/06-complex-numbers/02-de-moivres-theorem-and-roots-of-unity|De Moivre's Theorem and Roots of Unity]].

</details>

## Question 3

### (a) A sum of products
<!-- q: open id="80096b2d" marks="8" -->

Prove by induction that, for every natural number $n$,

$$1 \cdot 2 + 2 \cdot 3 + 3 \cdot 4 + \dots + n(n + 1) = \frac{n(n + 1)(n + 2)}{3}$$ (8 marks)

<details><summary>Solution</summary>

**Base case,** $n = 1$. The left side is $1 \cdot 2 = 2$. The right side is $\dfrac{1(2)(3)}{3} = 2$ ✓ (1 mark).

**Assume** it is true for $n = k$ (1 mark):

$$1 \cdot 2 + 2 \cdot 3 + \dots + k(k + 1) = \frac{k(k + 1)(k + 2)}{3}$$

**Show it for $n = k + 1$.** The next term is $(k + 1)(k + 2)$ (1 mark). Add it:

$$\begin{aligned}
S_{k+1} &= S_k + (k + 1)(k + 2) &&\text{use what we assumed} \\
&= \frac{k(k + 1)(k + 2)}{3} + (k + 1)(k + 2) &&\text{put both over 3} \\
&= \frac{k(k + 1)(k + 2) + 3(k + 1)(k + 2)}{3} &&\text{take out } (k + 1)(k + 2) \\
&= \frac{(k + 1)(k + 2)(k + 3)}{3}
\end{aligned}$$

Using the assumption earns (1 mark), one fraction earns (1 mark), and taking out the common part earns (1 mark).

That is the formula with $n = k + 1$ (1 mark). So it is true for 1, and each number passes it on to the next. It is true for every natural number $n$ (1 mark).

**Revise:** [[mathematics/02-discrete-math/05-induction-and-recursion|Induction and Recursion]].

</details>

### (b) Divisible by 5
<!-- q: open id="064250c0" marks="7" -->

Prove by induction that $7^n - 2^n$ can be divided by 5, with no remainder, for every natural number $n$. (7 marks)

<details><summary>Solution</summary>

**Base case,** $n = 1$: $7 - 2 = 5$, which is $5 \times 1$ ✓ (1 mark).

**Assume** $7^k - 2^k = 5m$ for some whole number $m$ (1 mark). So $7^k = 5m + 2^k$ (1 mark).

**Show it for $n = k + 1$:**

$$\begin{aligned}
7^{k+1} - 2^{k+1} &= 7 \times 7^k - 2 \times 2^k &&\text{put } 5m + 2^k \text{ in place of } 7^k \\
&= 7(5m + 2^k) - 2 \times 2^k &&\text{open the bracket} \\
&= 35m + 7 \times 2^k - 2 \times 2^k &&\text{7 of them take away 2 of them} \\
&= 35m + 5 \times 2^k &&\text{take out 5} \\
&= 5(7m + 2^k)
\end{aligned}$$

The working earns (3 marks). $7m + 2^k$ is a whole number, so this can be divided by 5. The statement is true for every natural number $n$ (1 mark).

**Revise:** [[mathematics/02-discrete-math/05-induction-and-recursion|Induction and Recursion]].

</details>

## Question 4

Let $A = \begin{pmatrix}1 & 2\\ 3 & 5\end{pmatrix}$ and $B = \begin{pmatrix}2 & 0\\ 1 & -1\end{pmatrix}$.

### (a) Check a rule
<!-- q: open id="09e68173" marks="6" -->

Find $\det A$, $\det B$ and $AB$. Then show that $\det(AB) = \det A \times \det B$ for these matrices. (6 marks)

<details><summary>Solution</summary>

- $\det A = 1(5) - 2(3) = 5 - 6 = \mathbf{-1}$ (1 mark).
- $\det B = 2(-1) - 0(1) = -2 - 0 = \mathbf{-2}$ (1 mark).

$$AB = \begin{pmatrix}1(2) + 2(1) & 1(0) + 2(-1)\\ 3(2) + 5(1) & 3(0) + 5(-1)\end{pmatrix} = \begin{pmatrix}\mathbf{4} & \mathbf{-2}\\ \mathbf{11} & \mathbf{-5}\end{pmatrix}$$

This earns (2 marks).

$$\det(AB) = 4(-5) - (-2)(11) = -20 + 22 = \mathbf{2}$$

This earns (1 mark). And $\det A \times \det B = (-1)(-2) = 2$. They are equal ✓ (1 mark).

**Revise:** [[mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants|Matrices and Determinants]].

</details>

### (b) Find the inverse and prove it
<!-- q: open id="9b73a2a6" marks="5" -->

Find $A^{-1}$, and show by multiplying that it is correct. (5 marks)

<details><summary>Solution</summary>

$\det A = 1(5) - 2(3) = -1$ (1 mark). Swap the main diagonal, change the other two signs, and divide by $-1$:

$$A^{-1} = \frac{1}{-1}\begin{pmatrix}5 & -2\\ -3 & 1\end{pmatrix} = \begin{pmatrix}\mathbf{-5} & \mathbf{2}\\ \mathbf{3} & \mathbf{-1}\end{pmatrix}$$

This earns (2 marks).

$$AA^{-1} = \begin{pmatrix}1(-5) + 2(3) & 1(2) + 2(-1)\\ 3(-5) + 5(3) & 3(2) + 5(-1)\end{pmatrix} = \begin{pmatrix}1 & 0\\ 0 & 1\end{pmatrix}$$

This earns (1 mark). That is the identity matrix, $I$, so the inverse is correct (1 mark).

**Revise:** [[mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants|Matrices and Determinants]].

</details>

### (c) What a determinant does to area
<!-- q: open id="40e0e58d" marks="4" -->

A designer applies $T = \begin{pmatrix}3 & 1\\ 1 & 2\end{pmatrix}$ to a logo with an area of 4 cm². Find the new area. What would it mean if the determinant were negative? (4 marks)

<details><summary>Solution</summary>

The determinant is the number that every area is multiplied by (1 mark).

$$\det T = 3(2) - 1(1) = 6 - 1 = 5$$

This earns (1 mark). The new area is $5 \times 4 = \mathbf{20}$ **cm²** (1 mark). A negative determinant would mean that the logo is also **flipped over**, like its reflection in a mirror (1 mark).

**Revise:** [[mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants|Matrices and Determinants]].

</details>

## Question 5

### (a) Currents in a circuit
<!-- q: open id="c921cb72" marks="9" -->

A 14 V battery sends a current $I_1$ through a 2 Ω resistor. The current then splits into $I_2$, through a 4 Ω resistor, and $I_3$, through an 8 Ω resistor.

![A circuit: a 14 V battery and a 2 Ω resistor in series, feeding a 4 Ω and an 8 Ω resistor side by side. I1 splits into I2 and I3](../../mathematics/images/geg126-m3-circuit.svg)

The laws of circuits give these equations:

$$I_1 - I_2 - I_3 = 0, \qquad 2I_1 + 4I_2 = 14, \qquad 4I_2 - 8I_3 = 0$$

Use row reduction to find the three currents. (9 marks)

<details><summary>Solution</summary>

$$\left[\begin{array}{ccc|c}1 & -1 & -1 & 0\\ 2 & 4 & 0 & 14\\ 0 & 4 & -8 & 0\end{array}\right]$$

This earns (2 marks). Be careful with the 0s: they stand for the current that is missing from each equation.

**Clear the first column.** Take 2 × row 1 from row 2:

$$\left[\begin{array}{ccc|c}1 & -1 & -1 & 0\\ 0 & 6 & 2 & 14\\ 0 & 4 & -8 & 0\end{array}\right]$$

This earns (1 mark).

**Make it easier.** Divide row 3 by 4, then swap it with row 2, so that we don't have to work with fractions:

$$\left[\begin{array}{ccc|c}1 & -1 & -1 & 0\\ 0 & 1 & -2 & 0\\ 0 & 6 & 2 & 14\end{array}\right]$$

This earns (1 mark).

**Clear the second column.** Take 6 × row 2 from row 3:

$$\left[\begin{array}{ccc|c}1 & -1 & -1 & 0\\ 0 & 1 & -2 & 0\\ 0 & 0 & 14 & 14\end{array}\right]$$

This earns (2 marks).

**Work from the bottom row up:**

1. $14I_3 = 14$, so $\mathbf{I_3 = 1}$ **A** (1 mark).
2. $I_2 - 2I_3 = 0$, so $\mathbf{I_2 = 2}$ **A** (1 mark).
3. $I_1 - I_2 - I_3 = 0$, so $I_1 = 2 + 1$ and $\mathbf{I_1 = 3}$ **A** (1 mark).

Check: $2(3) + 4(2) = 14$ ✓.

**Revise:** [[mathematics/04-linear-algebra/03-systems-of-linear-equations/01-gaussian-elimination|Gaussian Elimination]].

</details>

### (b) Equations that disagree
<!-- q: open id="3293b5f4" marks="6" -->

Use row reduction to show that this system has no solution. What number should replace the 4 to give it solutions?

$$x + y + z = 2, \qquad 2x + 3y - z = 5, \qquad x + 2y - 2z = 4$$ (6 marks)

<details><summary>Solution</summary>

$$\left[\begin{array}{ccc|c}1 & 1 & 1 & 2\\ 2 & 3 & -1 & 5\\ 1 & 2 & -2 & 4\end{array}\right] \longrightarrow \left[\begin{array}{ccc|c}1 & 1 & 1 & 2\\ 0 & 1 & -3 & 1\\ 0 & 1 & -3 & 2\end{array}\right] \longrightarrow \left[\begin{array}{ccc|c}1 & 1 & 1 & 2\\ 0 & 1 & -3 & 1\\ 0 & 0 & 0 & 1\end{array}\right]$$

First we took 2 × row 1 from row 2, and row 1 from row 3 (2 marks). Then we took row 2 from row 3 (1 mark).

The last row says $0 = 1$. That can never be true, so there is **no solution** (1 mark).

**To repair it,** the last row must say $0 = 0$. Call the new number $c$. After the first step the last entry of row 3 is $c - 2$, and after the second it is $c - 2 - 1 = c - 3$ (1 mark). So $c - 3 = 0$, and $\mathbf{c = 3}$ (1 mark).

**Revise:** [[mathematics/04-linear-algebra/03-systems-of-linear-equations/01-gaussian-elimination|Gaussian Elimination]].

</details>

## Question 6

A poultry farmer mixes maize and soya to feed her birds. Each kilogram of maize gives 1 unit of protein and 2 units of energy. Each kilogram of soya gives 3 units of protein and 1 unit of energy. The mixture needs **at least** 9 units of protein and **at least** 8 units of energy. Maize costs ₦300 a kilogram and soya ₦500 a kilogram.

### (a) Model and region
<!-- q: sketch id="15abe8a7" marks="6" -->

Let $x$ be the kilograms of maize and $y$ the kilograms of soya. Write down the inequalities, draw the feasible region, and find its corners. (6 marks)

<details><summary>Solution</summary>

- **Protein:** $x + 3y \ge 9$ (1 mark).
- **Energy:** $2x + y \ge 8$, with $x \ge 0$ and $y \ge 0$ (1 mark).

$x + 3y = 9$ goes through $(9, 0)$ and $(0, 3)$. $2x + y = 8$ goes through $(4, 0)$ and $(0, 8)$.

**Where they meet.** From the energy line, $y = 8 - 2x$:

$$\begin{aligned}
x + 3y &= 9 &&\text{put } 8 - 2x \text{ in place of } y \\
x + 3(8 - 2x) &= 9 &&\text{open the bracket} \\
x + 24 - 6x &= 9 &&\text{collect the } x \text{ terms} \\
24 - 5x &= 9 &&\text{subtract 24 from both sides} \\
-5x &= -15 &&\text{divide both sides by } {-5} \\
x &= 3
\end{aligned}$$

Then $y = 8 - 2(3) = 2$. The corner is $\mathbf{(3, 2)}$ (2 marks).

![The region above both lines x + 3y = 9 and 2x + y = 8, with corners (0, 8), (3, 2) and (9, 0), going on forever up and to the right](../../mathematics/images/geg126-m3-region.svg)

The right region earns (2 marks).

**What to check in your drawing:**

- The shaded side is the one **away** from $(0, 0)$, because both signs are $\ge$.
- The corners are $(0, 8)$, $(3, 2)$ and $(9, 0)$.
- The region is not closed. It goes on forever up and to the right.

**Revise:** [[mathematics/01-core/02-algebra/06-inequalities/02-systems-of-inequalities|Inequalities 2: Systems with Two Unknowns]], [[operations-research/03-the-geometry-of-linear-programs|The Geometry of Linear Programs]].

</details>

### (b) The cheapest mixture
<!-- q: open id="bd79372c" marks="4" -->

The feasible mixtures have corners $(0, 8)$, $(3, 2)$ and $(9, 0)$, where $x$ is kilograms of maize and $y$ is kilograms of soya. Maize costs ₦300 a kilogram and soya ₦500. Find the cheapest mixture and its cost. Why does this problem have no most expensive mixture? (4 marks)

<details><summary>Solution</summary>

The cost in hundreds of naira is $C = 3x + 5y$ (1 mark).

| Corner | $3x + 5y$ | $C$ |
|---|---|---|
| $(0, 8)$ | $0 + 40$ | 40 |
| $(3, 2)$ | $9 + 10$ | **19** |
| $(9, 0)$ | $27 + 0$ | 27 |

The table earns (1 mark). The cheapest is **3 kg of maize and 2 kg of soya**, which costs **₦1,900** (1 mark).

The region goes on forever up and to the right. She could always buy one more kilogram and pay more, so there is no most expensive mixture (1 mark).

**Revise:** [[operations-research/03-the-geometry-of-linear-programs|The Geometry of Linear Programs]].

</details>

### (c) An equation with e
<!-- q: open id="a4d210d2" marks="5" -->

Find every complex number $z$ for which $e^z = 2i$. (5 marks)

<details><summary>Solution</summary>

Write $z = x + iy$. Then $e^z = e^x(\cos y + i\sin y)$, so $e^x$ is the modulus and $y$ is the argument (1 mark).

**The modulus** of $2i$ is 2. So $e^x = 2$, and $x = \ln 2 = 0.6931$ (1 mark).

**The argument** of $2i$ is $\frac{\pi}{2}$, because it points straight up (1 mark). A full turn of $2\pi$ brings you back to the same place, so $y = \frac{\pi}{2} + 2n\pi$ (1 mark).

So $\mathbf{z = \ln 2 + i\left(\frac{\pi}{2} + 2n\pi\right)}$, for $n = 0, \pm1, \pm2, \dots$ (1 mark). A real number $x$ has only one natural logarithm, but a complex number has infinitely many.

**Revise:** [[mathematics/06-calculus/09-complex-analysis/01-complex-functions|Complex Functions]].

</details>

## About this mock exam

We hold no past paper for GEG 126, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Between them, its six questions touch every topic in the course outline. Every number is checked, and every picture drawn, by `scripts/diagrams/geg126_mocks.py`.
