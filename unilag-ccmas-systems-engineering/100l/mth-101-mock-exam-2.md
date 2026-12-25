---
id: 39578155-2c7e-46c5-a60a-a5aaf4a35f6b
kind: exam
minutes: 120
choose: 4
---

# MTH 101 Mock Exam 2

Like Mock 1, this one covers all of MTH 101: sets, real numbers, induction, sequences, series, quadratic equations, the binomial theorem, complex numbers, De Moivre's theorem and roots, trigonometric functions of any angle, and the addition and factor formulae. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Primes and odd numbers
<!-- q: open id="d8681392" marks="7" -->

Let $U = \{1, 2, 3, \ldots, 15\}$. $A$ is the set of prime numbers in $U$, and $B$ is the set of odd numbers in $U$. (i) List $A$ and $B$. (ii) Find $A \cap B$ and $A \setminus B$. (iii) Show that $(A \cap B)' = A' \cup B'$ for these sets. (7 marks)

<details><summary>Solution</summary>

**(i)** $A = \mathbf{\{2, 3, 5, 7, 11, 13\}}$ and $B = \mathbf{\{1, 3, 5, 7, 9, 11, 13, 15\}}$ (2 marks). 1 is not a prime number.

**(ii)**

- In both: $A \cap B = \mathbf{\{3, 5, 7, 11, 13\}}$ (1 mark).
- In $A$ but not in $B$: $A \setminus B = \mathbf{\{2\}}$ (1 mark). 2 is the only even prime.

**(iii)** The dash means "everything in $U$ that is not in the set".

- Left side: $(A \cap B)' = \mathbf{\{1, 2, 4, 6, 8, 9, 10, 12, 14, 15\}}$ (1 mark).
- $A' = \mathbf{\{1, 4, 6, 8, 9, 10, 12, 14, 15\}}$ and $B' = \mathbf{\{2, 4, 6, 8, 10, 12, 14\}}$ (1 mark).
- Right side: everything in at least one of those two is $\{1, 2, 4, 6, 8, 9, 10, 12, 14, 15\}$. The two sides are the same ✓ (1 mark).

**Revise:** [[mathematics/01-core/01-numbers/04-sets/01-sets|Sets]].

</details>

### (b) The number that decides
<!-- q: open id="12509df8" marks="8" -->

The equation $x^2 + (k - 2)x + (k + 1) = 0$ has a number $k$ in it. Find (i) the values of $k$ that give equal roots, (ii) the values of $k$ that give no real roots, (iii) the repeated root when $k = 8$. (8 marks)

<details><summary>Solution</summary>

$a = 1$, $b = k - 2$ and $c = k + 1$.

$$\begin{aligned}
D &= b^2 - 4ac &&\text{put the values in} \\
&= (k - 2)^2 - 4(1)(k + 1) &&\text{open the brackets} \\
&= k^2 - 4k + 4 - 4k - 4 &&\text{collect like terms} \\
&= k^2 - 8k &&\text{take out } k \\
&= \mathbf{k(k - 8)}
\end{aligned}$$

This earns (3 marks).

**(i)** Equal roots mean $D = 0$. So $k(k - 8) = 0$, and $\mathbf{k = 0}$ or $\mathbf{k = 8}$ (1 mark).

**(ii)** No real roots means $D < 0$. $D$ can only change sign at 0 and 8, so test one number in each stretch: $k = -1$ gives 9, $k = 1$ gives $-7$, and $k = 9$ gives 9 (1 mark). It is negative only in the middle, so $\mathbf{0 < k < 8}$ (1 mark).

![The curve k(k − 8). It is below 0 between k = 0 and k = 8, and above 0 on both sides.](../../mathematics/images/mth101-m2-range.svg)

**(iii)** With $k = 8$ the equation is $x^2 + 6x + 9 = 0$, which is $(x + 3)^2 = 0$ (1 mark). So $\mathbf{x = -3}$ (1 mark).

**Revise:** [[mathematics/01-core/02-algebra/04-quadratic-equations/02-the-theory-of-quadratic-equations-2|The Theory of Quadratic Equations 2]].

</details>

## Question 2

### (a) Always a multiple of 5
<!-- q: open id="5e238139" marks="7" -->

Prove by induction that $6^n + 4$ can be divided by 5 with no remainder, for every whole number $n \ge 1$. (7 marks)

<details><summary>Solution</summary>

**First step, $n = 1$.** $6^1 + 4 = 10 = 5 \times 2$ ✓ (1 mark).

**Next step.** Suppose that it is true for $n = k$. Then $6^k + 4 = 5m$ for some whole number $m$, so $6^k = 5m - 4$ (2 marks). Now look at $n = k + 1$:

$$\begin{aligned}
6^{k+1} + 4 &= 6 \times 6^k + 4 &&\text{put } 6^k = 5m - 4 \text{ in} \\
&= 6(5m - 4) + 4 &&\text{open the bracket} \\
&= 30m - 24 + 4 &&\text{collect the numbers} \\
&= 30m - 20 &&\text{take out 5} \\
&= \mathbf{5(6m - 4)}
\end{aligned}$$

This earns (3 marks). $6m - 4$ is a whole number, so this is a multiple of 5. If it is true for $k$, it is true for $k + 1$. It is true for 1, so it is true for **every** $n \ge 1$ (1 mark).

**Revise:** [[mathematics/02-discrete-math/05-induction-and-recursion|Induction and Recursion]].

</details>

### (b) Two limits
<!-- q: open id="07a4a81a" marks="8" -->

Find (i) $\displaystyle\lim_{n \to \infty}\frac{3n^2 + 5}{n^2 + 2n}$, (ii) $\displaystyle\lim_{n \to \infty}\left(\sqrt{n^2 + 12n} - n\right)$. (iii) Does the sequence $a_n = (-1)^n + \dfrac1n$ converge? Give a reason. (8 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
a_n &= \frac{3n^2 + 5}{n^2 + 2n} &&\text{divide top and bottom by } n^2 \\
&= \frac{3 + \frac{5}{n^2}}{1 + \frac2n} &&\text{let } n \to \infty \\
&\to \mathbf{3}
\end{aligned}$$

This earns (2 marks).

**(ii)**

$$\begin{aligned}
a_n &= \sqrt{n^2 + 12n} - n &&\text{multiply top and bottom by } \sqrt{n^2 + 12n} + n \\
&= \frac{n^2 + 12n - n^2}{\sqrt{n^2 + 12n} + n} &&\text{subtract on the top} \\
&= \frac{12n}{\sqrt{n^2 + 12n} + n} &&\text{divide top and bottom by } n \\
&= \frac{12}{\sqrt{1 + \frac{12}{n}} + 1} &&\text{let } n \to \infty \\
&\to \frac{12}{1 + 1} &&\text{divide} \\
&= \mathbf{6}
\end{aligned}$$

This earns (4 marks).

**(iii)** When $n$ is even, $a_n = 1 + \dfrac1n$, which goes to 1. When $n$ is odd, $a_n = -1 + \dfrac1n$, which goes to $-1$ (1 mark). The terms never settle on one number, so it **diverges** (1 mark).

**Revise:** [[mathematics/06-calculus/08-real-analysis/01-sequences-and-convergence-1|Sequences and Convergence 1]], [[mathematics/06-calculus/08-real-analysis/02-sequences-and-convergence-2|Sequences and Convergence 2]].

</details>

## Question 3

### (a) Roots that are not on the line
<!-- q: open id="9cb3dcdf" marks="7" -->

(i) Solve $z^2 - 4z + 13 = 0$. (ii) Find the modulus of each root. (iii) Show the two roots on an Argand diagram, and say how they are related. (7 marks)

<details><summary>Solution</summary>

**(i)** $a = 1$, $b = -4$, $c = 13$.

$$\begin{aligned}
z &= \frac{-b \pm \sqrt{b^2 - 4ac}}{2a} &&\text{put the values in} \\
&= \frac{4 \pm \sqrt{16 - 52}}{2} &&\text{subtract} \\
&= \frac{4 \pm \sqrt{-36}}{2} &&\sqrt{-36} = 6i \\
&= \frac{4 \pm 6i}{2} &&\text{divide both parts by 2} \\
&= \mathbf{2 \pm 3i}
\end{aligned}$$

This earns (3 marks).

**(ii)** $|2 + 3i| = \sqrt{2^2 + 3^2} = \mathbf{\sqrt{13}}$, and $|2 - 3i|$ is the same (1 mark).

**(iii)** The drawing earns (2 marks).

![An Argand diagram with 2 + 3i above the real axis and 2 − 3i the same distance below it.](../../mathematics/images/mth101-m2-argand.svg)

They are **conjugates**: each is the mirror image of the other in the real axis (1 mark).

**What to check in your drawing:** both axes labelled, one root at $(2, 3)$ and the other at $(2, -3)$, straight below it and the same distance from the real axis.

**Revise:** [[mathematics/01-core/01-numbers/06-complex-numbers/01-complex-numbers|Complex Numbers]], [[mathematics/01-core/02-algebra/04-quadratic-equations/01-the-theory-of-quadratic-equations-1|The Theory of Quadratic Equations 1]].

</details>

### (b) Three times the angle, and five roots
<!-- q: open id="9d314bc3" marks="8" -->

(i) Use De Moivre's theorem and a binomial expansion to show that $\sin 3\theta = 3\sin\theta - 4\sin^3\theta$. (ii) Write down the five fifth roots of 1, and show them on a circle. (8 marks)

<details><summary>Solution</summary>

**(i)** Write $c$ for $\cos\theta$ and $s$ for $\sin\theta$. By De Moivre's theorem, $(c + is)^3 = \cos 3\theta + i\sin 3\theta$ (1 mark).

$$\begin{aligned}
(c + is)^3 &= c^3 + 3c^2(is) + 3c(is)^2 + (is)^3 &&i^2 = -1 \text{ and } i^3 = -i \\
&= c^3 + 3ic^2s - 3cs^2 - is^3
\end{aligned}$$

This earns (1 mark). Match the parts that have $i$ (1 mark):

$$\begin{aligned}
\sin 3\theta &= 3c^2s - s^3 &&\text{put } c^2 = 1 - s^2 \text{ in} \\
&= 3(1 - s^2)s - s^3 &&\text{open the bracket} \\
&= 3s - 3s^3 - s^3 &&\text{collect like terms} \\
&= \mathbf{3s - 4s^3}
\end{aligned}$$

This earns (2 marks). With $s = \sin\theta$, that is the answer.

**(ii)** $1 = \cos 0 + i\sin 0$, so the roots have modulus 1 and arguments $\dfrac{2k\pi}{5}$. They are $\boldsymbol{z = \cos\dfrac{2k\pi}{5} + i\sin\dfrac{2k\pi}{5}}$ for $k = 0, 1, 2, 3, 4$ (2 marks). The drawing earns (1 mark).

![The five fifth roots of 1 on a circle of radius 1, 72° apart, starting at 1 on the real axis.](../../mathematics/images/mth101-m2-roots.svg)

**What to check in your drawing:** a circle of radius 1, one root at 1 on the real axis, and the others equally spaced, 72° apart.

**Revise:** [[mathematics/01-core/01-numbers/06-complex-numbers/02-de-moivres-theorem-and-roots-of-unity|De Moivre's Theorem and Roots of Unity]].

</details>

## Question 4

### (a) A square root without a calculator
<!-- q: open id="ae0c0bbc" marks="8" -->

(i) Expand $\sqrt{1 + 4x}$ up to the term in $x^3$. (ii) For which values of $x$ does it work? (iii) Use it to estimate $\sqrt{1.04}$ to 6 decimal places. (8 marks)

<details><summary>Solution</summary>

**(i)** It is $(1 + 4x)^{1/2}$, so $n = \frac12$ and $u = 4x$.

$$\begin{aligned}
(1 + u)^n &= 1 + nu + \frac{n(n - 1)}{2!}u^2 + \frac{n(n - 1)(n - 2)}{3!}u^3 + \cdots &&\text{put } n = \tfrac12 \text{ in} \\
(1 + u)^{1/2} &= 1 + \frac12u - \frac18u^2 + \frac{1}{16}u^3 - \cdots &&\text{put } u = 4x \text{ in} \\
(1 + 4x)^{1/2} &= 1 + \frac12(4x) - \frac18(16x^2) + \frac{1}{16}(64x^3) - \cdots &&\text{multiply} \\
&= \mathbf{1 + 2x - 2x^2 + 4x^3 - \cdots}
\end{aligned}$$

The formula earns (1 mark), the three numbers earn (2 marks), and the answer earns (1 mark).

**(ii)** $|4x| < 1$, which is $\mathbf{|x| < \dfrac14}$ (1 mark).

**(iii)** $1 + 4x = 1.04$ gives $x = 0.01$, which is inside the range (1 mark).

$$\begin{aligned}
\sqrt{1 + 4x} &\approx 1 + 2x - 2x^2 + 4x^3 &&\text{put } x = 0.01 \text{ in} \\
\sqrt{1.04} &\approx 1 + 2(0.01) - 2(0.0001) + 4(0.000001) &&\text{multiply} \\
&= 1 + 0.02 - 0.0002 + 0.000004 &&\text{add} \\
&= \mathbf{1.019804}
\end{aligned}$$

This earns (2 marks). The calculator gives the same 6 decimal places.

**Revise:** [[mathematics/01-core/02-algebra/09-binomial-theorem/02-the-binomial-theorem-2|The Binomial Theorem 2]].

</details>

### (b) Find the bracket
<!-- q: open id="209128ac" marks="7" -->

The first three terms of $(1 + ax)^n$, where $n$ is a whole number, are $1 + 12x + 60x^2$. Find $a$ and $n$. (7 marks)

<details><summary>Solution</summary>

The expansion starts $1 + nax + \dfrac{n(n - 1)}{2}a^2x^2$. Match it with what we are given:

- $x$: $na = 12$ (1 mark).
- $x^2$: $\dfrac{n(n - 1)}{2}a^2 = 60$ (1 mark).

$$\begin{aligned}
\frac{n(n - 1)}{2}a^2 &= 60 &&\text{multiply both sides by 2} \\
n(n - 1)a^2 &= 120 &&\text{open the bracket} \\
n^2a^2 - na^2 &= 120 &&n^2a^2 = (na)^2 \text{ and } na^2 = (na)a \\
(na)^2 - (na)a &= 120 &&\text{put } na = 12 \text{ in} \\
144 - 12a &= 120 &&\text{add } 12a \text{ to both sides, and subtract 120} \\
24 &= 12a &&\text{divide both sides by 12} \\
\mathbf{2} &\;\mathbf{= a}
\end{aligned}$$

This earns (3 marks). Then $n = \dfrac{12}{2}$, so $\mathbf{n = 6}$ (1 mark).

**Check:** $(1 + 2x)^6$ starts $1 + 6(2x) + 15(4x^2) = 1 + 12x + 60x^2$ ✓ (1 mark).

**Revise:** [[mathematics/01-core/02-algebra/09-binomial-theorem/01-the-binomial-theorem-1|The Binomial Theorem 1]].

</details>

## Question 5

### (a) Do they settle?
<!-- q: open id="6d068152" marks="8" -->

Test each series, and name the test you use: (i) $\displaystyle\sum_{n=1}^\infty \frac{n + 4}{n^3 + 2}$, (ii) $\displaystyle\sum_{n=1}^\infty \frac{(-1)^{n+1}}{\sqrt n}$. For (ii), say whether the convergence is absolute or conditional. (8 marks)

<details><summary>Solution</summary>

**(i) Limit comparison test.** The strongest powers give $\dfrac{n}{n^3} = \dfrac{1}{n^2}$, so compare with $b_n = \dfrac{1}{n^2}$ (1 mark).

$$\begin{aligned}
\frac{a_n}{b_n} &= \frac{n^2(n + 4)}{n^3 + 2} &&\text{open the bracket} \\
&= \frac{n^3 + 4n^2}{n^3 + 2} &&\text{divide top and bottom by } n^3 \\
&= \frac{1 + \frac4n}{1 + \frac{2}{n^3}} &&\text{let } n \to \infty \\
&\to \mathbf{1}
\end{aligned}$$

This earns (2 marks). 1 is a number bigger than 0, so the two series do the same thing. $\sum\dfrac{1}{n^2}$ is a p-series with $p = 2 > 1$, which converges. So ours **converges** (1 mark).

**(ii) Alternating series test.** The signs take turns. Without the signs, the terms are $\dfrac{1}{\sqrt n}$, which get smaller each time and go to 0. So it **converges** (2 marks).

Now take all the signs away: $\sum\dfrac{1}{\sqrt n}$ is a p-series with $p = \frac12 \le 1$, which diverges (1 mark). It converges only with the help of its signs, so the convergence is **conditional** (1 mark).

**Revise:** [[mathematics/06-calculus/08-real-analysis/03-series-and-convergence-tests-1|Series and Convergence Tests 1]], [[mathematics/06-calculus/08-real-analysis/04-series-and-convergence-tests-2|Series and Convergence Tests 2]].

</details>

### (b) What kind of number?
<!-- q: open id="eed60c33" marks="7" -->

(i) For each of $-4$, $\sqrt{16}$, $\dfrac{22}{7}$, $\sqrt5$ and $\pi$, say whether it is an integer, a rational number that is not an integer, or an irrational number. (ii) Write $0.131313\ldots$ as a fraction. (iii) $\sqrt5$ is irrational. Use that to prove that $2 + \sqrt5$ is irrational. (7 marks)

<details><summary>Solution</summary>

**(i)** (3 marks), losing one for each mistake:

- **Integers:** $-4$, and $\sqrt{16}$ because it is 4.
- **Rational, not an integer:** $\dfrac{22}{7}$. It is a fraction of two whole numbers.
- **Irrational:** $\sqrt5$ and $\pi$. ($\frac{22}{7}$ is only close to $\pi$, not equal to it.)

**(ii)**

$$\begin{aligned}
x &= 0.131313\ldots &&\text{multiply both sides by 100} \\
100x &= 13.131313\ldots &&\text{subtract the first line from this one} \\
99x &= 13 &&\text{divide both sides by 99} \\
x &= \mathbf{\frac{13}{99}}
\end{aligned}$$

This earns (2 marks).

**(iii)** Suppose that $2 + \sqrt5$ is rational, and call it $q$. Then $\sqrt5 = q - 2$ (1 mark). A rational number minus 2 is still rational, so $\sqrt5$ would be rational. But it isn't. So $2 + \sqrt5$ is **irrational** (1 mark).

**Revise:** [[mathematics/01-core/00-foundations/01-number-systems|Number Systems]].

</details>

## Question 6

### (a) High tide and low tide
<!-- q: open id="2166329b" marks="8" -->

(i) The depth of water at a jetty, $t$ hours after midnight, is $d = 5 + 2\sin(30t)°$ metres. Find the greatest and least depth, the time for one full cycle, and the first two times when the depth is 6 m. (ii) Solve $\sin\theta = -\dfrac{\sqrt3}{2}$ for $0° \le \theta < 360°$. (8 marks)

<details><summary>Solution</summary>

**(i)** A sine is never above 1 or below $-1$.

- Greatest: $5 + 2(1) = \mathbf{7 \text{ m}}$. Least: $5 + 2(-1) = \mathbf{3 \text{ m}}$ (1 mark).
- One cycle is 360°, so $30t = 360$ and $t = \mathbf{12 \text{ hours}}$ (1 mark).

$$\begin{aligned}
5 + 2\sin(30t)° &= 6 &&\text{subtract 5 from both sides} \\
2\sin(30t)° &= 1 &&\text{divide both sides by 2} \\
\sin(30t)° &= \frac12
\end{aligned}$$

This earns (1 mark). Sine is $\frac12$ at 30° and at $180° - 30° = 150°$. So $30t = 30$ or $30t = 150$ (1 mark), and $\mathbf{t = 1}$ or $\mathbf{t = 5}$: 1 a.m. and 5 a.m. (1 mark).

![The depth over 24 hours: a wave between 3 m and 7 m. It first reaches 6 m at t = 1 and t = 5.](../../mathematics/images/mth101-m2-tide.svg)

**(ii)** $\sin 60° = \dfrac{\sqrt3}{2}$, so the angle to the $x$-axis is 60° (1 mark). Sine is negative in quadrants III and IV (1 mark):

- Quadrant III: $180° + 60° = 240°$.
- Quadrant IV: $360° - 60° = 300°$.

So $\boldsymbol{\theta = 240°, 300°}$ (1 mark).

**Revise:** [[mathematics/03-geometry-trigonometry/04-trigonometry/02-graphs-and-identities|Trigonometric Graphs and Identities]].

</details>

### (b) Prove it, then find it
<!-- q: open id="fc405a84" marks="7" -->

(i) Show that $\dfrac{\cos A - \cos 3A}{\sin 3A - \sin A} = \tan 2A$. (ii) Use an addition formula to find $\cos 15°$ exactly. (7 marks)

<details><summary>Solution</summary>

**(i)** For both, halfway between the angles is $2A$. The top is $\cos A - \cos 3A$, with $P = A$ and $Q = 3A$, so $\dfrac{P - Q}{2} = -A$.

$$\begin{aligned}
\cos A - \cos 3A &= -2\sin 2A\sin(-A) &&\sin(-A) = -\sin A \\
&= 2\sin 2A\sin A
\end{aligned}$$

This earns (2 marks). The bottom is $\sin 3A - \sin A = 2\cos 2A\sin A$ (1 mark).

$$\begin{aligned}
\frac{\cos A - \cos 3A}{\sin 3A - \sin A} &= \frac{2\sin 2A\sin A}{2\cos 2A\sin A} &&\text{cancel } 2\sin A \\
&= \frac{\sin 2A}{\cos 2A} &&\text{sine over cosine is tangent} \\
&= \mathbf{\tan 2A}
\end{aligned}$$

This earns (1 mark).

**(ii)** $15° = 45° - 30°$ (1 mark).

$$\begin{aligned}
\cos(A - B) &= \cos A\cos B + \sin A\sin B &&\text{put } A = 45° \text{ and } B = 30° \text{ in} \\
\cos 15° &= \cos 45°\cos 30° + \sin 45°\sin 30° &&\text{use the exact values} \\
&= \frac{\sqrt2}{2} \times \frac{\sqrt3}{2} + \frac{\sqrt2}{2} \times \frac12 &&\text{multiply} \\
&= \frac{\sqrt6}{4} + \frac{\sqrt2}{4} &&\text{add} \\
&= \mathbf{\frac{\sqrt6 + \sqrt2}{4}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/03-geometry-trigonometry/04-trigonometry/06-the-factor-formulae|The Factor Formulae]], [[mathematics/03-geometry-trigonometry/04-trigonometry/02-graphs-and-identities|Trigonometric Graphs and Identities]].

</details>

## About this mock exam

We hold no past paper for MTH 101, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Between them, its six questions touch every topic in the course content. Every number is checked, and every picture drawn, by `scripts/diagrams/mth101_mocks.py`.
