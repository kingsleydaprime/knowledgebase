---
id: 5dbe2ff1-971b-4480-a6bb-e57143023f52
kind: exam
minutes: 120
choose: 4
---

# GEG 126 Mock Exam 2

Like Mock 1, this one covers all of GEG 126: real and complex numbers, De Moivre's theorem, inequalities, induction, matrices, systems of linear equations, complex functions and linear programming. Its questions lean more on proofs. Sit it closed book, on paper, in one go.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) A famous proof
<!-- q: open id="dd17384b" marks="6" -->

Prove that $\sqrt3$ is irrational. You may use this fact: if 3 divides $a^2$, then 3 divides $a$. (6 marks)

<details><summary>Solution</summary>

We pretend that $\sqrt3$ **is** a fraction, and show that this leads to nonsense. This is called proof by contradiction.

**Suppose** $\sqrt3 = \dfrac{a}{b}$, where $a$ and $b$ are whole numbers and the fraction is in its lowest terms. So nothing except 1 divides both of them (1 mark).

$$\begin{aligned}
\sqrt3 &= \frac{a}{b} &&\text{square both sides} \\
3 &= \frac{a^2}{b^2} &&\text{multiply both sides by } b^2 \\
3b^2 &= a^2
\end{aligned}$$

This earns (1 mark). So $a^2$ is 3 times something. That means 3 divides $a^2$, and so 3 divides $a$ (1 mark).

**Write** $a = 3c$, where $c$ is a whole number, and put it in:

$$\begin{aligned}
3b^2 &= a^2 &&\text{put } 3c \text{ in place of } a \\
3b^2 &= (3c)^2 &&\text{square} \\
3b^2 &= 9c^2 &&\text{divide both sides by 3} \\
b^2 &= 3c^2
\end{aligned}$$

This earns (1 mark). So 3 divides $b^2$, and so 3 divides $b$ too (1 mark).

But now 3 divides both $a$ and $b$, and we said that nothing except 1 does. That is a contradiction, so our "suppose" was wrong: $\sqrt3$ **is irrational** (1 mark).

**Revise:** [[mathematics/01-core/00-foundations/01-number-systems|Number Systems]].

</details>

### (b) The unknown at the bottom
<!-- q: open id="65baba24" marks="5" -->

Solve $\dfrac{2x + 1}{x - 3} < 1$. (5 marks)

<details><summary>Solution</summary>

We don't know whether $x - 3$ is positive or negative, so we must not multiply by it. Bring everything to one side instead.

$$\begin{aligned}
\frac{2x + 1}{x - 3} &< 1 &&\text{subtract 1 from both sides} \\
\frac{2x + 1}{x - 3} - 1 &< 0 &&\text{put them over one bottom} \\
\frac{2x + 1 - (x - 3)}{x - 3} &< 0 &&\text{open the bracket} \\
\frac{2x + 1 - x + 3}{x - 3} &< 0 &&\text{add the like terms} \\
\frac{x + 4}{x - 3} &< 0
\end{aligned}$$

This earns (2 marks). The critical values are $x = -4$ and $x = 3$ (1 mark).

| Part | Test | $x + 4$ | $x - 3$ | Fraction |
|---|---|---|---|---|
| $x < -4$ | $-5$ | $-1$ | $-8$ | positive |
| $-4 < x < 3$ | $0$ | $4$ | $-3$ | **negative** |
| $x > 3$ | $4$ | $8$ | $1$ | positive |

The table earns (1 mark). We want less than 0, so $\mathbf{-4 < x < 3}$ (1 mark).

![Number line for −4 < x < 3 with open circles at both ends](../../mathematics/images/geg126-m2-line.svg)

**Revise:** [[mathematics/01-core/02-algebra/06-inequalities/01-inequalities-in-one-unknown|Inequalities 1: One Unknown]].

</details>

### (c) A modulus
<!-- q: open id="3800102b" marks="4" -->

Solve $|5 - 2x| \le 3$. (4 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
|5 - 2x| &\le 3 &&\text{write it as a double inequality} \\
-3 \le 5 - 2x &\le 3 &&\text{subtract 5 from all three parts} \\
-8 \le -2x &\le -2 &&\text{divide by } {-2}\text{, and turn both signs round} \\
4 \ge x &\ge 1
\end{aligned}$$

The double inequality earns (1 mark), subtracting earns (1 mark), and turning both signs earns (1 mark). Read from the small end, the answer is $\mathbf{1 \le x \le 4}$ (1 mark).

**Revise:** [[mathematics/01-core/02-algebra/06-inequalities/01-inequalities-in-one-unknown|Inequalities 1: One Unknown]].

</details>

## Question 2

### (a) A big power
<!-- q: open id="8bcd2edf" marks="5" -->

Use De Moivre's theorem to find $(\sqrt3 + i)^6$. (5 marks)

<details><summary>Solution</summary>

**Polar form.** The modulus is $\sqrt{(\sqrt3)^2 + 1^2} = \sqrt{3 + 1} = 2$ (1 mark). The point is in the first quadrant, so the argument is $\tan^{-1}\frac{1}{\sqrt3} = \frac{\pi}{6}$ (1 mark).

**De Moivre's theorem:** raise the modulus to the power, and multiply the angle by it.

$$\begin{aligned}
z^n &= r^n(\cos n\theta + i\sin n\theta) &&\text{put the values in} \\
(\sqrt3 + i)^6 &= 2^6\left(\cos\frac{6\pi}{6} + i\sin\frac{6\pi}{6}\right) &&\text{work out the power and the angle} \\
&= 64(\cos\pi + i\sin\pi) &&\cos\pi = -1 \text{ and } \sin\pi = 0 \\
&= 64(-1 + 0i) &&\text{multiply} \\
&= \mathbf{-64}
\end{aligned}$$

Using the theorem earns (2 marks), and the answer earns (1 mark).

**Revise:** [[mathematics/01-core/01-numbers/06-complex-numbers/02-de-moivres-theorem-and-roots-of-unity|De Moivre's Theorem and Roots of Unity]].

</details>

### (b) A formula for cos 3θ
<!-- q: open id="af18952b" marks="6" -->

Use De Moivre's theorem to show that $\cos 3\theta = 4\cos^3\theta - 3\cos\theta$. (6 marks)

<details><summary>Solution</summary>

Write $c$ for $\cos\theta$ and $s$ for $\sin\theta$. De Moivre's theorem with $n = 3$ says

$$\cos 3\theta + i\sin 3\theta = (c + is)^3$$

This earns (1 mark). Now open the bracket:

$$\begin{aligned}
(c + is)^3 &= c^3 + 3c^2(is) + 3c(is)^2 + (is)^3 &&\text{use } i^2 = -1 \text{ and } i^3 = -i \\
&= c^3 + 3ic^2s - 3cs^2 - is^3
\end{aligned}$$

This earns (2 marks). The two sides are equal, so their **real parts** are equal:

$$\begin{aligned}
\cos 3\theta &= c^3 - 3cs^2 &&\text{put } 1 - c^2 \text{ in place of } s^2 \\
&= c^3 - 3c(1 - c^2) &&\text{open the bracket} \\
&= c^3 - 3c + 3c^3 &&\text{add the like terms} \\
&= 4c^3 - 3c
\end{aligned}$$

Taking the real parts earns (1 mark), using $s^2 = 1 - c^2$ earns (1 mark), and the end result, $\mathbf{\cos 3\theta = 4\cos^3\theta - 3\cos\theta}$, earns (1 mark).

**Revise:** [[mathematics/01-core/01-numbers/06-complex-numbers/02-de-moivres-theorem-and-roots-of-unity|De Moivre's Theorem and Roots of Unity]].

</details>

### (c) Cube roots of unity
<!-- q: open id="58365d16" marks="4" -->

$\omega$ is a cube root of 1, and $\omega \ne 1$. Show that $1 + \omega + \omega^2 = 0$, and use it to find $(1 + \omega)^3$. (4 marks)

<details><summary>Solution</summary>

Since $\omega^3 = 1$, we have $\omega^3 - 1 = 0$, and this factorises:

$$(\omega - 1)(1 + \omega + \omega^2) = 0$$

This earns (1 mark). We are told that $\omega \ne 1$, so the first bracket is not 0. The second one must be: $1 + \omega + \omega^2 = 0$ (1 mark).

$$\begin{aligned}
1 + \omega + \omega^2 &= 0 &&\text{subtract } \omega^2 \text{ from both sides} \\
1 + \omega &= -\omega^2 &&\text{cube both sides} \\
(1 + \omega)^3 &= -\omega^6 &&\omega^6 = (\omega^3)^2 = 1^2 = 1 \\
(1 + \omega)^3 &= \mathbf{-1}
\end{aligned}$$

Reaching $1 + \omega = -\omega^2$ earns (1 mark), and the answer earns (1 mark).

**Revise:** [[mathematics/01-core/01-numbers/06-complex-numbers/02-de-moivres-theorem-and-roots-of-unity|De Moivre's Theorem and Roots of Unity]].

</details>

## Question 3

### (a) The sum of odd numbers
<!-- q: open id="5aeb28fe" marks="7" -->

Prove by induction that $1 + 3 + 5 + \dots + (2n - 1) = n^2$ for every natural number $n$. (7 marks)

<details><summary>Solution</summary>

**Base case,** $n = 1$. The left side is 1. The right side is $1^2 = 1$ ✓ (1 mark).

**Assume** it is true for $n = k$: $1 + 3 + 5 + \dots + (2k - 1) = k^2$ (1 mark).

**Show it for $n = k + 1$.** The next odd number is $2(k + 1) - 1 = 2k + 1$ (1 mark). Add it:

$$\begin{aligned}
S_{k+1} &= S_k + (2k + 1) &&\text{use what we assumed} \\
&= k^2 + 2k + 1 &&\text{factorise} \\
&= (k + 1)^2
\end{aligned}$$

Using the assumption earns (1 mark), and factorising earns (1 mark). That is the formula with $n = k + 1$ (1 mark).

**Conclusion:** it is true for 1, and each number passes it on to the next, so it is true for every natural number $n$ (1 mark).

![The squares 1, 4, 9 and 16 built from odd numbers of small squares: 1, then 3 more, then 5 more, then 7 more, each added as an L shape](../../mathematics/images/geg126-m2-odd.svg)

The picture shows why it works: each odd number is an L shape that turns one square into the next bigger square.

**Revise:** [[mathematics/02-discrete-math/05-induction-and-recursion|Induction and Recursion]].

</details>

### (b) An inequality by induction
<!-- q: open id="b37011d2" marks="5" -->

Prove by induction that $2^n > n$ for every natural number $n$. (5 marks)

<details><summary>Solution</summary>

**Base case,** $n = 1$: $2^1 = 2$, and $2 > 1$ ✓ (1 mark).

**Assume** $2^k > k$ (1 mark).

**Show it for $n = k + 1$:**

$$\begin{aligned}
2^k &> k &&\text{multiply both sides by 2} \\
2^{k+1} &> 2k &&\text{write } 2k \text{ as } k + k \\
2^{k+1} &> k + k
\end{aligned}$$

This earns (1 mark). And $k$ is at least 1, so $k + k \ge k + 1$. Putting the two together, $2^{k+1} > k + 1$ (1 mark).

So it is true for every natural number $n$ (1 mark).

**Revise:** [[mathematics/02-discrete-math/05-induction-and-recursion|Induction and Recursion]].

</details>

### (c) Find the mistake
<!-- q: open id="44d3fceb" marks="3" -->

A student writes: "Assume $k = k + 1$. Add 1 to both sides: $k + 1 = k + 2$. So by induction $n = n + 1$ for every natural number $n$." What is wrong with this proof? (3 marks)

<details><summary>Solution</summary>

The step from $k$ to $k + 1$ is actually fine (1 mark). What is missing is the **base case** (1 mark). With $n = 1$, the statement says $1 = 2$, which is false. So there is no first domino to push, and nothing has been proved (1 mark).

**Revise:** [[mathematics/02-discrete-math/05-induction-and-recursion|Induction and Recursion]].

</details>

## Question 4

### (a) A matrix and its transpose
<!-- q: open id="348417d9" marks="4" -->

Given $A = \begin{pmatrix}1 & 2 & 0\\ 3 & -1 & 4\end{pmatrix}$, write down $A^T$ and find $AA^T$. (4 marks)

<details><summary>Solution</summary>

The transpose turns rows into columns:

$$A^T = \begin{pmatrix}1 & 3\\ 2 & -1\\ 0 & 4\end{pmatrix}$$

This earns (1 mark). $A$ is $2 \times 3$ and $A^T$ is $3 \times 2$, so the answer is $2 \times 2$ (1 mark).

$$AA^T = \begin{pmatrix}1(1) + 2(2) + 0(0) & 1(3) + 2(-1) + 0(4)\\ 3(1) + (-1)(2) + 4(0) & 3(3) + (-1)(-1) + 4(4)\end{pmatrix} = \begin{pmatrix}\mathbf{5} & \mathbf{1}\\ \mathbf{1} & \mathbf{26}\end{pmatrix}$$

This earns (2 marks).

**Revise:** [[mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants|Matrices and Determinants]].

</details>

### (b) When there is no inverse
<!-- q: open id="1ecd646e" marks="5" -->

Find the values of $k$ for which $M = \begin{pmatrix}k & 2\\ 8 & k\end{pmatrix}$ has no inverse. What does $M$ do to the area of a shape for those values of $k$? (5 marks)

<details><summary>Solution</summary>

A matrix has no inverse when its determinant is 0 (1 mark).

$$\begin{aligned}
\det M &= 0 &&\text{use } ad - bc \\
k(k) - 2(8) &= 0 &&\text{multiply} \\
k^2 - 16 &= 0 &&\text{add 16 to both sides} \\
k^2 &= 16 &&\text{take the square root, both signs} \\
k &= \mathbf{4} \text{ or } \mathbf{-4}
\end{aligned}$$

This earns (3 marks): one for the equation, and one for each value.

The determinant is the number that areas are multiplied by. Here it is 0, so $M$ **squashes every shape flat onto a line**, with area 0. You can't un-squash it, and that is why there is no inverse (1 mark).

**Revise:** [[mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants|Matrices and Determinants]].

</details>

### (c) Cramer's rule
<!-- q: open id="913af0b1" marks="6" -->

Use Cramer's rule to solve $3x - 2y = 7$ and $x + 4y = 7$. (6 marks)

<details><summary>Solution</summary>

**The main determinant,** from the numbers in front of $x$ and $y$:

$$D = \begin{vmatrix}3 & -2\\ 1 & 4\end{vmatrix} = 3(4) - (-2)(1) = 12 + 2 = 14$$

This earns (2 marks).

**For $x$,** put the right-hand sides in the first column:

$$D_x = \begin{vmatrix}7 & -2\\ 7 & 4\end{vmatrix} = 7(4) - (-2)(7) = 28 + 14 = 42$$

This earns (1 mark).

**For $y$,** put them in the second column:

$$D_y = \begin{vmatrix}3 & 7\\ 1 & 7\end{vmatrix} = 3(7) - 7(1) = 21 - 7 = 14$$

This earns (1 mark). Then

$$x = \frac{D_x}{D} = \frac{42}{14} = \mathbf{3}, \qquad y = \frac{D_y}{D} = \frac{14}{14} = \mathbf{1}$$

These earn (2 marks). Check: $3(3) - 2(1) = 7$ ✓ and $3 + 4(1) = 7$ ✓.

**Revise:** [[mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants|Matrices and Determinants]].

</details>

## Question 5

### (a) Row reduction
<!-- q: open id="241eb9ba" marks="9" -->

Solve this system by reducing the augmented matrix to row echelon form.

$$\begin{aligned}
x + 2y - z &= 2 \\
2x + 3y + z &= 9 \\
3x - y + 2z &= 9
\end{aligned}$$ (9 marks)

<details><summary>Solution</summary>

$$\left[\begin{array}{ccc|c}1 & 2 & -1 & 2\\ 2 & 3 & 1 & 9\\ 3 & -1 & 2 & 9\end{array}\right]$$

This earns (1 mark).

**Clear the first column.** Take 2 × row 1 from row 2, and 3 × row 1 from row 3:

$$\left[\begin{array}{ccc|c}1 & 2 & -1 & 2\\ 0 & -1 & 3 & 5\\ 0 & -7 & 5 & 3\end{array}\right]$$

This earns (3 marks).

**Clear the second column.** Take 7 × row 2 from row 3:

$$\left[\begin{array}{ccc|c}1 & 2 & -1 & 2\\ 0 & -1 & 3 & 5\\ 0 & 0 & -16 & -32\end{array}\right]$$

This earns (2 marks).

**Work from the bottom row up:**

1. $-16z = -32$, so $\mathbf{z = 2}$ (1 mark).
2. $-y + 3z = 5$, so $-y + 6 = 5$, and $\mathbf{y = 1}$ (1 mark).
3. $x + 2y - z = 2$, so $x + 2 - 2 = 2$, and $\mathbf{x = 2}$ (1 mark).

Check in the third equation: $3(2) - 1 + 2(2) = 9$ ✓.

**Revise:** [[mathematics/04-linear-algebra/03-systems-of-linear-equations/01-gaussian-elimination|Gaussian Elimination]].

</details>

### (b) A system with a spare unknown
<!-- q: open id="2a8bb380" marks="6" -->

Use row reduction to show that this system has infinitely many solutions. Write down all of them.

$$x + y + z = 4, \qquad x - y + z = 2, \qquad 2x + 2z = 6$$ (6 marks)

<details><summary>Solution</summary>

$$\left[\begin{array}{ccc|c}1 & 1 & 1 & 4\\ 1 & -1 & 1 & 2\\ 2 & 0 & 2 & 6\end{array}\right] \longrightarrow \left[\begin{array}{ccc|c}1 & 1 & 1 & 4\\ 0 & -2 & 0 & -2\\ 0 & -2 & 0 & -2\end{array}\right] \longrightarrow \left[\begin{array}{ccc|c}1 & 1 & 1 & 4\\ 0 & -2 & 0 & -2\\ 0 & 0 & 0 & 0\end{array}\right]$$

First we took row 1 from row 2, and 2 × row 1 from row 3 (1 mark). Then we took row 2 from row 3 (1 mark).

The last row says $0 = 0$. That is true, but it tells us nothing new. Only 2 useful equations are left for 3 unknowns, so there are **infinitely many solutions** (1 mark).

- Row 2: $-2y = -2$, so $y = 1$ (1 mark).
- Row 1: $x + 1 + z = 4$, so $x = 3 - z$ (1 mark).

$z$ is **free**: choose any number $t$ for it. The solutions are $\mathbf{x = 3 - t,\; y = 1,\; z = t}$ (1 mark). For example, $t = 0$ gives $(3, 1, 0)$, and $t = 1$ gives $(2, 1, 1)$.

**Revise:** [[mathematics/04-linear-algebra/03-systems-of-linear-equations/01-gaussian-elimination|Gaussian Elimination]].

</details>

## Question 6

### (a) Draw a system
<!-- q: sketch id="b10c5b2f" marks="6" -->

Draw the region given by $x + 2y \le 10$, $3x + y \le 15$, $x \ge 0$ and $y \ge 0$. Find all its corners. (6 marks)

<details><summary>Solution</summary>

$x + 2y = 10$ goes through $(10, 0)$ and $(0, 5)$. $3x + y = 15$ goes through $(5, 0)$ and $(0, 15)$ (2 marks).

**Where they meet.** From the second line, $y = 15 - 3x$. Put it in the first:

$$\begin{aligned}
x + 2y &= 10 &&\text{put } 15 - 3x \text{ in place of } y \\
x + 2(15 - 3x) &= 10 &&\text{open the bracket} \\
x + 30 - 6x &= 10 &&\text{collect the } x \text{ terms} \\
30 - 5x &= 10 &&\text{subtract 30 from both sides} \\
-5x &= -20 &&\text{divide both sides by } {-5} \\
x &= 4
\end{aligned}$$

Then $y = 15 - 3(4) = 3$, so the corner is $\mathbf{(4, 3)}$ (2 marks).

![The region for x + 2y ≤ 10 and 3x + y ≤ 15 with corners (0, 0), (5, 0), (4, 3) and (0, 5)](../../mathematics/images/geg126-m2-region.svg)

The right region, with its corners marked, earns (2 marks).

**What to check in your drawing:**

- Both lines are solid.
- The region touches both axes and is under both lines.
- The corners are $(0, 0)$, $(5, 0)$, $(4, 3)$ and $(0, 5)$.

**Revise:** [[mathematics/01-core/02-algebra/06-inequalities/02-systems-of-inequalities|Inequalities 2: Systems with Two Unknowns]].

</details>

### (b) The largest value
<!-- q: open id="0fb31e66" marks="4" -->

The region $x + 2y \le 10$, $3x + y \le 15$, $x \ge 0$, $y \ge 0$ has corners $(0, 0)$, $(5, 0)$, $(4, 3)$ and $(0, 5)$. Find the largest value of $P = 3x + 4y$ in it. Why is it enough to test only the corners? (4 marks)

<details><summary>Solution</summary>

| Corner | $3x + 4y$ | $P$ |
|---|---|---|
| $(0, 0)$ | $0 + 0$ | 0 |
| $(5, 0)$ | $15 + 0$ | 15 |
| $(4, 3)$ | $12 + 12$ | **24** |
| $(0, 5)$ | $0 + 20$ | 20 |

The table earns (2 marks). The largest value is $\mathbf{24}$, at $(4, 3)$ (1 mark).

**Why only the corners?** Lines of equal $P$ are parallel. Slide one across the region in the direction where $P$ grows. The last point it touches before it leaves is always a corner, or a whole edge, which has corners at its ends (1 mark).

**Revise:** [[operations-research/03-the-geometry-of-linear-programs|The Geometry of Linear Programs]].

</details>

### (c) A limit and a size
<!-- q: open id="9aa82eac" marks="5" -->

(i) Show that $\lim_{z \to 0}\dfrac{\operatorname{Re} z}{z}$ does not exist. (ii) Find $|e^{2 + 3i}|$. (5 marks)

<details><summary>Solution</summary>

**(i)** In the complex plane you can walk towards 0 from any direction, and a limit must give the same value from all of them.

- **Along the real axis,** $z = x$. The real part of $x$ is $x$, so $\dfrac{\operatorname{Re} z}{z} = \dfrac{x}{x} = 1$ (1 mark).
- **Along the imaginary axis,** $z = iy$. The real part of $iy$ is 0, so $\dfrac{\operatorname{Re} z}{z} = \dfrac{0}{iy} = 0$ (1 mark).

The two values are different, so **the limit does not exist** (1 mark).

**(ii)** The size of $e^{x + iy}$ comes only from the real part: $|e^{x + iy}| = e^x$ (1 mark). Here $x = 2$, so $|e^{2 + 3i}| = e^2 = \mathbf{7.389}$ (1 mark).

**Revise:** [[mathematics/06-calculus/09-complex-analysis/01-complex-functions|Complex Functions]].

</details>

## About this mock exam

We hold no past paper for GEG 126, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Between them, its six questions touch every topic in the course outline. Every number is checked, and every picture drawn, by `scripts/diagrams/geg126_mocks.py`.
