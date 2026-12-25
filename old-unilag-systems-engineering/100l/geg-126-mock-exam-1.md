---
id: 8592cf23-9467-4f70-8359-72b7eaee41f5
kind: exam
minutes: 120
choose: 4
---

# GEG 126 Mock Exam 1

This mock covers all of GEG 126: real and complex numbers, De Moivre's theorem, inequalities, induction, matrices, systems of linear equations, complex functions and linear programming. Sit it closed book, on paper, in one go.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Sort the numbers
<!-- q: open id="0a8cbc18" marks="4" -->

For each of these numbers, name the **smallest** set it belongs to: natural numbers, integers, rational numbers or irrational numbers. Give a reason each time.

$$-6, \qquad 0.375, \qquad \sqrt{25}, \qquad \sqrt{11}$$ (4 marks)

<details><summary>Solution</summary>

1. $-6$ is an **integer**. It is a whole number, but it is negative, so it is not a natural number (1 mark).
2. $0.375$ is a **rational number**. The decimal stops, and it can be written as the fraction $\frac{375}{1000} = \frac{3}{8}$ (1 mark).
3. $\sqrt{25} = 5$, which is a **natural number**. The root sign was only a disguise (1 mark).
4. $\sqrt{11}$ is an **irrational number**. 11 is not a perfect square, so its root can't be written as a fraction, and its decimal never stops or repeats (1 mark).

**Revise:** [[mathematics/01-core/00-foundations/01-number-systems|Number Systems]].

</details>

### (b) Two inequalities at once
<!-- q: open id="3eaa7b36" marks="5" -->

Solve the system $8 - 3x \ge 2x - 7$ and $2x + 5 > -1$. Show the answer on a number line. (5 marks)

<details><summary>Solution</summary>

**The first inequality:**

$$\begin{aligned}
8 - 3x &\ge 2x - 7 &&\text{subtract } 2x \text{ from both sides} \\
8 - 5x &\ge -7 &&\text{subtract 8 from both sides} \\
-5x &\ge -15 &&\text{divide by } {-5}\text{, and turn the sign round} \\
x &\le 3
\end{aligned}$$

Reaching $-5x \ge -15$ earns (1 mark), and turning the sign to get $x \le 3$ earns (1 mark).

**The second inequality:**

$$\begin{aligned}
2x + 5 &> -1 &&\text{subtract 5 from both sides} \\
2x &> -6 &&\text{divide both sides by 2} \\
x &> -3
\end{aligned}$$

This earns (1 mark).

**Both together:** $\mathbf{-3 < x \le 3}$ (1 mark).

![Three number lines: x ≤ 3, x > −3, and the part they share, −3 < x ≤ 3, with an open circle at −3 and a filled circle at 3](../../mathematics/images/geg126-m1-line.svg)

The number line needs an open circle at $-3$ and a filled circle at 3 (1 mark).

**Revise:** [[mathematics/01-core/02-algebra/06-inequalities/01-inequalities-in-one-unknown|Inequalities 1: One Unknown]].

</details>

### (c) A quadratic inequality
<!-- q: open id="c89eae05" marks="6" -->

Solve $x^2 - 2x - 8 > 0$. Show a sign table. (6 marks)

<details><summary>Solution</summary>

**Factorise.** We need two numbers that multiply to $-8$ and add to $-2$. They are $-4$ and $2$.

$$x^2 - 2x - 8 = (x - 4)(x + 2)$$

This earns (2 marks). The brackets are 0 at $x = 4$ and $x = -2$ (1 mark).

**Test one number in each part:**

| Part | Test | $x - 4$ | $x + 2$ | Product |
|---|---|---|---|---|
| $x < -2$ | $-3$ | $-7$ | $-1$ | $+7$, positive |
| $-2 < x < 4$ | $0$ | $-4$ | $2$ | $-8$, negative |
| $x > 4$ | $5$ | $1$ | $7$ | $+7$, positive |

The table earns (2 marks). We want more than 0, so we take the two outside parts: $\mathbf{x < -2}$ **or** $\mathbf{x > 4}$ (1 mark).

**Revise:** [[mathematics/01-core/02-algebra/06-inequalities/01-inequalities-in-one-unknown|Inequalities 1: One Unknown]].

</details>

## Question 2

### (a) Multiply and divide
<!-- q: open id="3dc3bfa6" marks="5" -->

Given $z_1 = 4 + 3i$ and $z_2 = 2 - i$, find $z_1z_2$ and $\dfrac{z_1}{z_2}$ in the form $a + ib$. (5 marks)

<details><summary>Solution</summary>

**The product.** Open the brackets, and remember that $i^2 = -1$.

$$\begin{aligned}
z_1z_2 &= (4 + 3i)(2 - i) &&\text{open the brackets} \\
&= 8 - 4i + 6i - 3i^2 &&\text{put } {-1} \text{ in place of } i^2 \\
&= 8 - 4i + 6i + 3 &&\text{add the like terms} \\
&= \mathbf{11 + 2i}
\end{aligned}$$

Opening the brackets earns (1 mark), and the answer earns (1 mark).

**The quotient.** Multiply the top and the bottom by the conjugate of the bottom, which is $2 + i$ (1 mark).

$$\begin{aligned}
\frac{z_1}{z_2} &= \frac{(4 + 3i)(2 + i)}{(2 - i)(2 + i)} &&\text{open the brackets} \\
&= \frac{8 + 4i + 6i + 3i^2}{4 - i^2} &&\text{put } {-1} \text{ in place of } i^2 \\
&= \frac{8 + 4i + 6i - 3}{4 + 1} &&\text{add the like terms} \\
&= \frac{5 + 10i}{5} &&\text{divide each part by 5} \\
&= \mathbf{1 + 2i}
\end{aligned}$$

The bottom becoming 5 earns (1 mark), and the answer earns (1 mark).

**Revise:** [[mathematics/01-core/01-numbers/06-complex-numbers/01-complex-numbers|Complex Numbers]].

</details>

### (b) Polar form
<!-- q: open id="24400a31" marks="4" -->

Write $z = -2 + 2i$ in polar form, using the principal argument. (4 marks)

<details><summary>Solution</summary>

**The modulus:**

$$\begin{aligned}
|z| &= \sqrt{x^2 + y^2} &&\text{put the values in} \\
&= \sqrt{(-2)^2 + 2^2} &&\text{square} \\
&= \sqrt{4 + 4} &&\text{add} \\
&= \sqrt{8} = 2\sqrt2
\end{aligned}$$

This earns (1 mark).

**The argument.** $x$ is negative and $y$ is positive, so $z$ is in the second quadrant (1 mark). The reference angle is $\tan^{-1}\frac{2}{2} = \frac{\pi}{4}$. In the second quadrant we take it away from $\pi$:

$$\operatorname{Arg} z = \pi - \frac{\pi}{4} = \frac{3\pi}{4}$$

This earns (1 mark). So $\mathbf{z = 2\sqrt2\left(\cos\frac{3\pi}{4} + i\sin\frac{3\pi}{4}\right)}$ (1 mark).

**Revise:** [[mathematics/01-core/01-numbers/06-complex-numbers/01-complex-numbers|Complex Numbers]].

</details>

### (c) Cube roots of −8
<!-- q: sketch id="1ae2cbcf" marks="6" -->

Find the three cube roots of $-8$ in the form $a + ib$, and draw them on an Argand diagram. (6 marks)

<details><summary>Solution</summary>

**Polar form:** $-8$ is 8 steps from 0, pointing left, so $-8 = 8(\cos\pi + i\sin\pi)$ (1 mark).

**The modulus of each root** is $8^{1/3} = 2$ (1 mark).

**The arguments** are $\dfrac{\pi + 2k\pi}{3}$ for $k = 0, 1, 2$, which gives $\dfrac{\pi}{3}$, $\pi$ and $\dfrac{5\pi}{3}$ (1 mark).

- $k = 0$: $2\left(\cos\frac{\pi}{3} + i\sin\frac{\pi}{3}\right) = 2\left(\frac12 + \frac{\sqrt3}{2}i\right) = \mathbf{1 + i\sqrt3}$
- $k = 1$: $2(\cos\pi + i\sin\pi) = \mathbf{-2}$
- $k = 2$: $2\left(\cos\frac{5\pi}{3} + i\sin\frac{5\pi}{3}\right) = 2\left(\frac12 - \frac{\sqrt3}{2}i\right) = \mathbf{1 - i\sqrt3}$

All three earn (2 marks). Give yourself half of that for two of them.

![The cube roots of −8 on a circle of radius 2: 1 + i√3 at 60°, −2 at 180° and 1 − i√3 at 300°, each 120° from the next](../../mathematics/images/geg126-m1-roots.svg)

The drawing earns (1 mark).

**What to check in your drawing:**

- All three points are on one circle of radius 2 around 0.
- They are equally spaced, $120°$ apart.
- One is on the negative real axis at $-2$, and the other two mirror each other in the real axis.

**Revise:** [[mathematics/01-core/01-numbers/06-complex-numbers/02-de-moivres-theorem-and-roots-of-unity|De Moivre's Theorem and Roots of Unity]].

</details>

## Question 3

### (a) What induction needs
<!-- q: open id="b95e0325" marks="3" -->

Name the two steps of a proof by mathematical induction. Use the picture of a row of dominoes to say why each one is needed. (3 marks)

<details><summary>Solution</summary>

1. **The base case:** prove the statement for the first number, usually $n = 1$. This is pushing the first domino. Without it, nothing falls (1 mark).
2. **The inductive step:** assume the statement is true for $n = k$, and prove that it is then true for $n = k + 1$. This is making sure each domino is close enough to knock down the next one (1 mark).

With both, the first falls, so the second falls, so the third falls, and so on. The statement is true for every natural number (1 mark).

**Revise:** [[mathematics/02-discrete-math/05-induction-and-recursion|Induction and Recursion]].

</details>

### (b) The sum of squares
<!-- q: open id="e84ece18" marks="7" -->

Prove by induction that, for every natural number $n$,

$$1^2 + 2^2 + 3^2 + \dots + n^2 = \frac{n(n + 1)(2n + 1)}{6}$$ (7 marks)

<details><summary>Solution</summary>

**Base case,** $n = 1$. The left side is $1^2 = 1$. The right side is $\dfrac{1(2)(3)}{6} = 1$. They are equal ✓ (1 mark).

**Assume** it is true for $n = k$ (1 mark):

$$1^2 + 2^2 + \dots + k^2 = \frac{k(k + 1)(2k + 1)}{6}$$

**Show it for $n = k + 1$.** The new sum is the old sum plus one more square, $(k + 1)^2$:

$$\begin{aligned}
S_{k+1} &= S_k + (k + 1)^2 &&\text{use what we assumed} \\
&= \frac{k(k + 1)(2k + 1)}{6} + (k + 1)^2 &&\text{put both over 6} \\
&= \frac{k(k + 1)(2k + 1) + 6(k + 1)^2}{6} &&\text{take out } (k + 1) \\
&= \frac{(k + 1)\left[k(2k + 1) + 6(k + 1)\right]}{6} &&\text{open the small brackets} \\
&= \frac{(k + 1)\left[2k^2 + k + 6k + 6\right]}{6} &&\text{add the like terms} \\
&= \frac{(k + 1)\left[2k^2 + 7k + 6\right]}{6} &&\text{factorise} \\
&= \frac{(k + 1)(k + 2)(2k + 3)}{6}
\end{aligned}$$

Adding $(k + 1)^2$ earns (1 mark). Taking out $(k + 1)$ earns (1 mark). Factorising earns (1 mark).

Now put $n = k + 1$ in the formula we want: $\dfrac{(k + 1)(k + 2)(2(k + 1) + 1)}{6} = \dfrac{(k + 1)(k + 2)(2k + 3)}{6}$. It is the same (1 mark).

**Conclusion:** it is true for 1, and true for $k + 1$ whenever it is true for $k$, so it is true for every natural number $n$ (1 mark).

**Revise:** [[mathematics/02-discrete-math/05-induction-and-recursion|Induction and Recursion]].

</details>

### (c) A divisibility proof
<!-- q: open id="6a14cd20" marks="5" -->

Prove by induction that $4^n - 1$ can be divided by 3, with no remainder, for every natural number $n$. (5 marks)

<details><summary>Solution</summary>

"Can be divided by 3" means it is 3 times some whole number.

**Base case,** $n = 1$: $4^1 - 1 = 3$, which is $3 \times 1$ ✓ (1 mark).

**Assume** it is true for $n = k$. So $4^k - 1 = 3m$ for some whole number $m$, which we can also write as $4^k = 3m + 1$ (1 mark).

**Show it for $n = k + 1$:**

$$\begin{aligned}
4^{k+1} - 1 &= 4 \times 4^k - 1 &&\text{put } 3m + 1 \text{ in place of } 4^k \\
&= 4(3m + 1) - 1 &&\text{open the bracket} \\
&= 12m + 4 - 1 &&\text{subtract} \\
&= 12m + 3 &&\text{take out 3} \\
&= 3(4m + 1)
\end{aligned}$$

The working earns (2 marks). $4m + 1$ is a whole number, so $4^{k+1} - 1$ is 3 times a whole number. The statement is therefore true for every natural number $n$ (1 mark).

**Revise:** [[mathematics/02-discrete-math/05-induction-and-recursion|Induction and Recursion]].

</details>

## Question 4

Let $A = \begin{pmatrix}2 & 1\\ 3 & 4\end{pmatrix}$ and $B = \begin{pmatrix}1 & -2\\ 0 & 3\end{pmatrix}$.

### (a) Does the order matter?
<!-- q: open id="f595ea05" marks="5" -->

Find $AB$ and $BA$. What do your answers show about multiplying matrices? (5 marks)

<details><summary>Solution</summary>

Each entry is a row of the first matrix times a column of the second.

$$AB = \begin{pmatrix}2(1) + 1(0) & 2(-2) + 1(3)\\ 3(1) + 4(0) & 3(-2) + 4(3)\end{pmatrix} = \begin{pmatrix}\mathbf{2} & \mathbf{-1}\\ \mathbf{3} & \mathbf{6}\end{pmatrix}$$

This earns (2 marks).

$$BA = \begin{pmatrix}1(2) + (-2)(3) & 1(1) + (-2)(4)\\ 0(2) + 3(3) & 0(1) + 3(4)\end{pmatrix} = \begin{pmatrix}\mathbf{-4} & \mathbf{-7}\\ \mathbf{9} & \mathbf{12}\end{pmatrix}$$

This earns (2 marks). $AB \ne BA$, so **the order matters**. We say matrix multiplication is not commutative (1 mark).

**Revise:** [[mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants|Matrices and Determinants]].

</details>

### (b) A 3 × 3 determinant
<!-- q: open id="00e6f599" marks="5" -->

Find the determinant of $C = \begin{pmatrix}1 & 2 & 3\\ 0 & 4 & 1\\ 2 & -1 & 5\end{pmatrix}$, and say whether $C$ has an inverse. (5 marks)

<details><summary>Solution</summary>

Go along the top row. For each entry, cover its row and its column, and use the $2 \times 2$ that is left. The signs go $+, -, +$.

$$\begin{aligned}
\det C &= 1\begin{vmatrix}4 & 1\\ -1 & 5\end{vmatrix} - 2\begin{vmatrix}0 & 1\\ 2 & 5\end{vmatrix} + 3\begin{vmatrix}0 & 4\\ 2 & -1\end{vmatrix} &&\text{work out each small one} \\
&= 1(20 + 1) - 2(0 - 2) + 3(0 - 8) &&\text{work out the brackets} \\
&= 1(21) - 2(-2) + 3(-8) &&\text{multiply} \\
&= 21 + 4 - 24 &&\text{add and subtract} \\
&= \mathbf{1}
\end{aligned}$$

The first line earns (1 mark), the three small determinants earn (2 marks), and the answer earns (1 mark). It is not 0, so $C$ **has an inverse** (1 mark).

**Revise:** [[mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants|Matrices and Determinants]].

</details>

### (c) Solve with the inverse
<!-- q: open id="abf587f2" marks="5" -->

Find $A^{-1}$, and use it to solve $2x + y = 4$ and $3x + 4y = 11$. (5 marks)

<details><summary>Solution</summary>

**The determinant:** $\det A = ad - bc = 2(4) - 1(3) = 8 - 3 = 5$ (1 mark).

**The inverse:** swap the two numbers on the main diagonal, change the signs of the other two, and divide by the determinant.

$$A^{-1} = \frac{1}{\det A}\begin{pmatrix}d & -b\\ -c & a\end{pmatrix} = \mathbf{\frac15\begin{pmatrix}4 & -1\\ -3 & 2\end{pmatrix}}$$

This earns (2 marks).

**Solve:** the equations are $A\begin{pmatrix}x\\y\end{pmatrix} = \begin{pmatrix}4\\11\end{pmatrix}$, so

$$\begin{pmatrix}x\\y\end{pmatrix} = \frac15\begin{pmatrix}4 & -1\\ -3 & 2\end{pmatrix}\begin{pmatrix}4\\11\end{pmatrix} = \frac15\begin{pmatrix}16 - 11\\ -12 + 22\end{pmatrix} = \frac15\begin{pmatrix}5\\10\end{pmatrix} = \begin{pmatrix}1\\2\end{pmatrix}$$

So $\mathbf{x = 1}$ and $\mathbf{y = 2}$ (2 marks). Check: $2(1) + 2 = 4$ ✓ and $3(1) + 4(2) = 11$ ✓.

**Revise:** [[mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants|Matrices and Determinants]].

</details>

## Question 5

### (a) Prices at the bookshop
<!-- q: open id="9a7dd97a" marks="9" -->

Three friends buy pencils, biros and rulers at the same shop.

| | Pencils | Biros | Rulers | Paid |
|---|---|---|---|---|
| Ada | 1 | 1 | 1 | ₦600 |
| Bola | 2 | 3 | 1 | ₦1,100 |
| Chidi | 1 | 2 | 3 | ₦1,400 |

Write the system of equations as an augmented matrix. Use row reduction to find the price of each item. (9 marks)

<details><summary>Solution</summary>

Let $x$, $y$ and $z$ be the prices of a pencil, a biro and a ruler, **in hundreds of naira**, so that the numbers stay small.

$$\left[\begin{array}{ccc|c}1 & 1 & 1 & 6\\ 2 & 3 & 1 & 11\\ 1 & 2 & 3 & 14\end{array}\right]$$

This earns (2 marks).

**Clear the first column.** Take 2 × row 1 from row 2, and take row 1 from row 3:

$$\left[\begin{array}{ccc|c}1 & 1 & 1 & 6\\ 0 & 1 & -1 & -1\\ 0 & 1 & 2 & 8\end{array}\right]$$

This earns (2 marks).

**Clear the second column.** Take row 2 from row 3:

$$\left[\begin{array}{ccc|c}1 & 1 & 1 & 6\\ 0 & 1 & -1 & -1\\ 0 & 0 & 3 & 9\end{array}\right]$$

This is row echelon form: a staircase of zeros (2 marks).

**Work from the bottom row up:**

1. $3z = 9$, so $z = 3$.
2. $y - z = -1$, so $y - 3 = -1$, and $y = 2$.
3. $x + y + z = 6$, so $x + 2 + 3 = 6$, and $x = 1$.

These earn (2 marks). A pencil is **₦100**, a biro is **₦200** and a ruler is **₦300** (1 mark). Check with Chidi: $100 + 2(200) + 3(300) = 1{,}400$ ✓.

**Revise:** [[mathematics/04-linear-algebra/03-systems-of-linear-equations/01-gaussian-elimination|Gaussian Elimination]].

</details>

### (b) One, none or many
<!-- q: open id="1a6c999a" marks="6" -->

For the system $x + 2y = 5$ and $3x + ky = m$, find the values of $k$ and $m$ that give:

1. exactly one solution,
2. no solution,
3. infinitely many solutions. (6 marks)

<details><summary>Solution</summary>

Take 3 × row 1 from row 2:

$$\left[\begin{array}{cc|c}1 & 2 & 5\\ 3 & k & m\end{array}\right] \quad\longrightarrow\quad \left[\begin{array}{cc|c}1 & 2 & 5\\ 0 & k - 6 & m - 15\end{array}\right]$$

This earns (2 marks). The last row says $(k - 6)y = m - 15$.

1. **One solution:** we must be able to divide by $k - 6$, so $\mathbf{k \ne 6}$, with any $m$ (1 mark).
2. **No solution:** the row says $0 = $ something that isn't 0, so $\mathbf{k = 6}$ and $\mathbf{m \ne 15}$. The lines are parallel (2 marks).
3. **Infinitely many:** the row says $0 = 0$, so $\mathbf{k = 6}$ and $\mathbf{m = 15}$. Both equations are the same line (1 mark).

**Revise:** [[mathematics/04-linear-algebra/03-systems-of-linear-equations/01-gaussian-elimination|Gaussian Elimination]].

</details>

## Question 6

A tailor makes shirts and gowns. A shirt takes 1 hour to cut and 1 hour to sew. A gown takes 1 hour to cut and 3 hours to sew. She has 8 hours for cutting and 18 hours for sewing. She makes a profit of ₦2,000 on a shirt and ₦5,000 on a gown.

### (a) Set up the model
<!-- q: open id="7b0dbdfe" marks="3" -->

Let $x$ be the number of shirts and $y$ the number of gowns. Write down the linear program. (3 marks)

<details><summary>Solution</summary>

- **What she wants most:** maximise the profit $P = 2x + 5y$, in thousands of naira (1 mark).
- **Cutting:** $x + y \le 8$. **Sewing:** $x + 3y \le 18$ (1 mark).
- She can't make a negative number of clothes: $x \ge 0$ and $y \ge 0$ (1 mark).

**Revise:** [[operations-research/03-the-geometry-of-linear-programs|The Geometry of Linear Programs]], [[mathematics/01-core/02-algebra/06-inequalities/02-systems-of-inequalities|Inequalities 2: Systems with Two Unknowns]].

</details>

### (b) Draw the feasible region
<!-- q: sketch id="fecda8cf" marks="4" -->

Draw the feasible region on a graph, and mark every corner with its coordinates. (4 marks)

<details><summary>Solution</summary>

$x + y = 8$ goes through $(8, 0)$ and $(0, 8)$. $x + 3y = 18$ goes through $(18, 0)$ and $(0, 6)$ (1 mark).

**Where they meet:** take the first equation from the second.

$$\begin{aligned}
(x + 3y) - (x + y) &= 18 - 8 &&\text{subtract on both sides} \\
2y &= 10 &&\text{divide both sides by 2} \\
y &= 5
\end{aligned}$$

Then $x + 5 = 8$, so $x = 3$. They meet at $(3, 5)$ (1 mark).

![The feasible region for x + y ≤ 8 and x + 3y ≤ 18 with corners (0, 0), (8, 0), (3, 5) and (0, 6)](../../mathematics/images/geg126-m1-region.svg)

The right region, with its four corners, earns (2 marks).

**What to check in your drawing:**

- Both lines are solid and cross the axes at the right places.
- The region is the part near $(0, 0)$, under **both** lines.
- The corners are $(0, 0)$, $(8, 0)$, $(3, 5)$ and $(0, 6)$.

**Revise:** [[mathematics/01-core/02-algebra/06-inequalities/02-systems-of-inequalities|Inequalities 2: Systems with Two Unknowns]].

</details>

### (c) The best plan
<!-- q: open id="0324137f" marks="3" -->

Find how many shirts and gowns give the most profit, and state that profit. (3 marks)

<details><summary>Solution</summary>

The best value is always at a corner, so test each one in $P = 2x + 5y$:

| Corner | $2x + 5y$ | Profit |
|---|---|---|
| $(0, 0)$ | $0 + 0$ | 0 |
| $(8, 0)$ | $16 + 0$ | 16 |
| $(3, 5)$ | $6 + 25$ | **31** |
| $(0, 6)$ | $0 + 30$ | 30 |

The table earns (2 marks). She should make **3 shirts and 5 gowns**, for a profit of **₦31,000** (1 mark).

**Revise:** [[operations-research/03-the-geometry-of-linear-programs|The Geometry of Linear Programs]].

</details>

### (d) The logarithm of a complex number
<!-- q: open id="0f6e1d6b" marks="5" -->

Find the principal value of $\ln(-1 + i)$, and then write down all its values. (5 marks)

<details><summary>Solution</summary>

The formula is $\operatorname{Ln} z = \ln|z| + i\operatorname{Arg} z$ (1 mark).

- **Modulus:** $|z| = \sqrt{(-1)^2 + 1^2} = \sqrt2$, and $\ln\sqrt2 = 0.3466$ (1 mark).
- **Argument:** second quadrant, so $\operatorname{Arg} z = \pi - \frac{\pi}{4} = \frac{3\pi}{4} = 2.3562$ (1 mark).

So $\operatorname{Ln}(-1 + i) = \mathbf{0.3466 + 2.3562i}$ (1 mark).

Turning a full circle, $2\pi$, brings you back to the same point. So all the values are $\mathbf{0.3466 + i\left(\frac{3\pi}{4} + 2n\pi\right)}$, for $n = 0, \pm1, \pm2, \dots$ (1 mark).

**Revise:** [[mathematics/06-calculus/09-complex-analysis/01-complex-functions|Complex Functions]].

</details>

## About this mock exam

We hold no past paper for GEG 126, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Between them, its six questions touch every topic in the course outline. Every number is checked, and every picture drawn, by `scripts/diagrams/geg126_mocks.py`.
