---
id: 97935f6a-b6bb-46e3-915f-f0b744c6cd03
kind: exam
minutes: 120
choose: 4
---

# GEG 115 Mock Exam 2

Like Mock 1, this one covers all of GEG 115: sets, logic, Boolean algebra and circuits, relations and functions, induction and recursion, sequences and the Cauchy criterion, series and their tests, and power series. This time there are more proofs. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) At the market
<!-- q: open id="97ebec59" marks="6" -->

Of 80 shoppers at a market, 52 bought rice, 41 bought beans and 6 bought neither. Find how many bought (i) both, (ii) rice but not beans, (iii) beans but not rice. Draw the Venn diagram. (6 marks)

<details><summary>Solution</summary>

$80 - 6 = 74$ shoppers bought at least one of the two (1 mark).

**(i)** Let $R$ be the rice buyers and $B$ the beans buyers.

$$\begin{aligned}
|R \cup B| &= |R| + |B| - |R \cap B| &&\text{put the values in} \\
74 &= 52 + 41 - |R \cap B| &&\text{add} \\
74 &= 93 - |R \cap B| &&\text{add } |R \cap B| \text{ to both sides} \\
74 + |R \cap B| &= 93 &&\text{subtract 74 from both sides} \\
|R \cap B| &= \mathbf{19}
\end{aligned}$$

This earns (2 marks).

**(ii)** $52 - 19 = \mathbf{33}$ (1 mark).

**(iii)** $41 - 19 = \mathbf{22}$ (1 mark).

![Two overlapping circles. Rice only 33, both 19, beans only 22, and 6 outside.](../../mathematics/images/geg115-m2-venn.svg)

**What to check in your drawing:** two overlapping circles in a box, with 33, 19 and 22 inside and 6 outside, adding up to 80 (1 mark).

**Revise:** [[mathematics/01-core/01-numbers/04-sets/01-sets|Sets]].

</details>

### (b) Prove a law of sets
<!-- q: open id="80b92413" marks="5" -->

Prove that $A \setminus (B \cup C) = (A \setminus B) \cap (A \setminus C)$ for all sets $A$, $B$ and $C$. (5 marks)

<details><summary>Solution</summary>

Follow one element $x$, and turn the set signs into logic (1 mark).

$$\begin{aligned}
x \in A \setminus (B \cup C) &\iff x \in A \text{ and not } (x \in B \text{ or } x \in C) &&\text{use De Morgan's law} \\
&\iff x \in A \text{ and } x \notin B \text{ and } x \notin C &&\text{say "}x \in A\text{" twice; it changes nothing} \\
&\iff (x \in A \text{ and } x \notin B) \text{ and } (x \in A \text{ and } x \notin C) &&\text{turn it back into sets} \\
&\iff x \in (A \setminus B) \cap (A \setminus C)
\end{aligned}$$

This earns (3 marks). Every step works in both directions, so the two sets have exactly the same elements. So they are **equal** (1 mark).

**Revise:** [[mathematics/02-discrete-math/04-sets-relations-and-functions|Sets, Relations and Functions]], [[mathematics/02-discrete-math/02-logic|Logic]].

</details>

### (c) Pairs
<!-- q: open id="fbc969a4" marks="4" -->

Let $A = \{1, 2\}$ and $B = \{x, y, z\}$. (i) List $A \times B$. (ii) How many different relations are there from $A$ to $B$? (4 marks)

<details><summary>Solution</summary>

**(i)** $\{(1, x), (1, y), (1, z), (2, x), (2, y), (2, z)\}$. There are $2 \times 3 = \mathbf{6}$ pairs (2 marks).

**(ii)** A relation from $A$ to $B$ is any subset of $A \times B$ (1 mark). A set with 6 elements has $2^6 = \mathbf{64}$ subsets, so there are 64 relations (1 mark).

**Revise:** [[mathematics/02-discrete-math/04-sets-relations-and-functions|Sets, Relations and Functions]].

</details>

## Question 2

### (a) Good and bad arguments
<!-- q: open id="bf8526ae" marks="5" -->

Write each argument with letters, and say whether it is valid. (i) If the generator is on, there is light. If there is light, the fan works. The fan doesn't work. So the generator isn't on. (ii) If it rained, the road is wet. The road is wet. So it rained. (5 marks)

<details><summary>Solution</summary>

**(i)** Let $p$ be "the generator is on", $q$ "there is light" and $r$ "the fan works". From $p \to q$, $q \to r$ and $\neg r$, conclude $\neg p$ (1 mark).

- $p \to q$ and $q \to r$ give $p \to r$ (hypothetical syllogism).
- $p \to r$ and $\neg r$ give $\neg p$ (modus tollens).

So it is **valid** (2 marks).

**(ii)** Let $p$ be "it rained" and $q$ "the road is wet". From $p \to q$ and $q$, conclude $p$. Take $p$ false and $q$ true: a water tanker leaked on the road. Both of the starting statements are true, and the conclusion is false. So it is **not valid**. This mistake is called affirming the consequent (2 marks).

**Revise:** [[mathematics/02-discrete-math/02-logic|Logic]].

</details>

### (b) Say the opposite
<!-- q: open id="9f5161ea" marks="3" -->

Let $F(x, y)$ mean "$y$ is a friend of $x$" and $S(y)$ mean "$y$ can swim". Write "every student has a friend who can swim" with quantifiers, and then write its negation, both in symbols and in words. (3 marks)

<details><summary>Solution</summary>

$\forall x\, \exists y\, (F(x, y) \wedge S(y))$ (1 mark).

To negate it, swap each quantifier and negate what is inside, using De Morgan's law: $\mathbf{\exists x\, \forall y\, (\neg F(x, y) \vee \neg S(y))}$ (1 mark).

In words: **there is a student none of whose friends can swim** (1 mark).

**Revise:** [[mathematics/02-discrete-math/02-logic|Logic]].

</details>

### (c) Three judges
<!-- q: open id="085c0090" marks="7" -->

Three judges $A$, $B$ and $C$ each press a button (1) or don't (0). A lamp $F$ must light when at least two of them press. (i) Write the truth table. (ii) Write $F$ as a sum of products. (iii) Simplify it, and draw the circuit. (7 marks)

<details><summary>Solution</summary>

**(i)** (1 mark)

| $A$ | $B$ | $C$ | $F$ |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
| 0 | 0 | 1 | 0 |
| 0 | 1 | 0 | 0 |
| 0 | 1 | 1 | **1** |
| 1 | 0 | 0 | 0 |
| 1 | 0 | 1 | **1** |
| 1 | 1 | 0 | **1** |
| 1 | 1 | 1 | **1** |

**(ii)** Write one product for each row where $F = 1$, with a bar over each letter that is 0 there (2 marks):

$$\mathbf{F = \overline{A}BC + A\overline{B}C + AB\overline{C} + ABC}$$

**(iii)** $ABC + ABC = ABC$, so we may write $ABC$ three times and give one to each of the others:

$$\begin{aligned}
F &= (\overline{A}BC + ABC) + (A\overline{B}C + ABC) + (AB\overline{C} + ABC) &&\text{factorise each bracket} \\
&= BC(\overline{A} + A) + AC(\overline{B} + B) + AB(\overline{C} + C) &&\overline{A} + A = 1\text{, and so on} \\
&= \mathbf{BC + AC + AB}
\end{aligned}$$

This earns (2 marks).

![Three AND gates, for A and B, A and C, and B and C, all feeding one OR gate whose output is F.](../../mathematics/images/geg115-m2-circuit.svg)

The drawing earns (2 marks). **What to check in your drawing:** three AND gates with the pairs $AB$, $AC$ and $BC$, all going into one OR gate (or two 2-input ORs), with the output marked $F$.

**Revise:** [[how-computers-work/04-logic/02-boolean-algebra|Boolean Algebra]], [[how-computers-work/04-logic/01-gates-from-transistors|Gates from Transistors]].

</details>

## Question 3

### (a) One-to-one and onto
<!-- q: open id="a9544a72" marks="5" -->

$f: \mathbb{Z} \to \mathbb{Z}$ and $g: \mathbb{R} \to \mathbb{R}$ have the same rule: $f(n) = 2n + 1$ and $g(x) = 2x + 1$. Which of them are injective, and which are surjective? Give the inverse of the one that has an inverse. (5 marks)

<details><summary>Solution</summary>

**Injective (one-to-one):** suppose two inputs give the same output. $2a + 1 = 2b + 1$ gives $2a = 2b$, so $a = b$. So **both** are injective (2 marks).

**Surjective (onto):** can every number come out? $2n + 1$ is always odd when $n$ is an integer, so $f$ never gives 4. So $f$ is **not** surjective (1 mark). For $g$, to get any real number $y$, solve for $x$:

$$\begin{aligned}
y &= 2x + 1 &&\text{subtract 1 from both sides} \\
y - 1 &= 2x &&\text{divide both sides by 2} \\
\frac{y - 1}{2} &= x
\end{aligned}$$

There is always an answer, so $g$ is surjective (1 mark). $g$ is both, so it has an inverse: $\mathbf{g^{-1}(y) = \dfrac{y - 1}{2}}$ (1 mark).

**Revise:** [[mathematics/02-discrete-math/04-sets-relations-and-functions|Sets, Relations and Functions]].

</details>

### (b) Does the recursion stop?
<!-- q: open id="40d012af" marks="5" -->

(i) What does it mean for an order to be well-founded, and why does recursion need that? (ii) Let $T(0) = 0$, and $T(n) = 1 + T(\lfloor n/2 \rfloor)$ for $n \ge 1$, where $\lfloor \; \rfloor$ means "round down". Find $T(13)$. (iii) Why would the same idea fail on the positive real numbers, if you halve without rounding? (5 marks)

<details><summary>Solution</summary>

**(i)** An order is **well-founded** if you can't go down forever: there is no endless chain in which each thing is smaller than the one before. Recursion needs it because each call goes to something smaller, so without it the calls might never end (2 marks).

**(ii)** Follow the calls: $13 \to 6 \to 3 \to 1 \to 0$ (1 mark). That is 4 steps, and each one adds 1, so $T(13) = \mathbf{4}$ (1 mark).

**(iii)** $1 > \frac12 > \frac14 > \frac18 > \cdots$ goes down forever and never reaches 0. The positive real numbers are **not well-founded**, so the recursion never stops (1 mark).

**Revise:** [[mathematics/02-discrete-math/05-induction-and-recursion|Induction and Recursion]].

</details>

### (c) Always divisible
<!-- q: open id="72dabc91" marks="5" -->

Prove by induction that $n^3 + 2n$ can be divided by 3, with no remainder, for every whole number $n \ge 1$. (5 marks)

<details><summary>Solution</summary>

**First step, $n = 1$:** $1 + 2 = 3$, which can be divided by 3 ✓ (1 mark).

**Next step.** Suppose that $k^3 + 2k = 3m$ for some whole number $m$ (1 mark). Then

$$\begin{aligned}
(k + 1)^3 + 2(k + 1) &= k^3 + 3k^2 + 3k + 1 + 2k + 2 &&\text{put } k^3 + 2k \text{ together} \\
&= (k^3 + 2k) + 3k^2 + 3k + 3 &&\text{replace } k^3 + 2k \text{ with } 3m \\
&= 3m + 3k^2 + 3k + 3 &&\text{take out the 3} \\
&= 3(m + k^2 + k + 1)
\end{aligned}$$

This earns (2 marks). That is 3 times a whole number. So it is true for $k + 1$ too, and by induction it is true for **every** $n \ge 1$ (1 mark).

**Revise:** [[mathematics/02-discrete-math/05-induction-and-recursion|Induction and Recursion]].

</details>

## Question 4

### (a) Squeezing and dividing
<!-- q: open id="d0ee41ac" marks="4" -->

Find (i) $\displaystyle\lim_{n \to \infty}\frac{(-1)^n}{n + 3}$, (ii) $\displaystyle\lim_{n \to \infty}\frac{3 \cdot 2^n + 5}{2^n - 1}$. (4 marks)

<details><summary>Solution</summary>

**(i)** Every term is between $-\dfrac{1}{n + 3}$ and $\dfrac{1}{n + 3}$. Both of those go to 0, so by the squeeze theorem the limit is $\mathbf{0}$ (2 marks).

**(ii)** The strongest thing in the bottom is $2^n$.

$$\begin{aligned}
a_n &= \frac{3 \cdot 2^n + 5}{2^n - 1} &&\text{divide top and bottom by } 2^n \\
&= \frac{3 + \frac{5}{2^n}}{1 - \frac{1}{2^n}} &&\text{let } n \to \infty \\
&\to \mathbf{3}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/08-real-analysis/01-sequences-and-convergence-1|Sequences and Convergence 1]].

</details>

### (b) Prove the limit
<!-- q: open id="8ef6319b" marks="5" -->

Use the definition of a limit to prove that $\displaystyle\lim_{n \to \infty}\frac{5n - 2}{n + 1} = 5$. Find an $N$ that works for $\varepsilon = 0.07$. (5 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
|a_n - L| &= \left|\frac{5n - 2}{n + 1} - 5\right| &&\text{put 5 over the same bottom} \\
&= \left|\frac{5n - 2 - 5(n + 1)}{n + 1}\right| &&\text{open the bracket} \\
&= \left|\frac{5n - 2 - 5n - 5}{n + 1}\right| &&\text{collect like terms} \\
&= \frac{7}{n + 1}
\end{aligned}$$

This earns (2 marks). Now make it less than $\varepsilon$:

$$\begin{aligned}
\frac{7}{n + 1} &< \varepsilon &&\text{multiply both sides by } n + 1 \\
7 &< \varepsilon(n + 1) &&\text{divide both sides by } \varepsilon \\
\frac7\varepsilon &< n + 1 &&\text{subtract 1 from both sides} \\
\frac7\varepsilon - 1 &< n
\end{aligned}$$

So for any $\varepsilon > 0$, choose a whole number $N \ge 1$ with $N \ge \dfrac7\varepsilon - 1$. Then $|a_n - 5| < \varepsilon$ for every $n > N$, which is what the definition asks for (2 marks). For $\varepsilon = 0.07$: $\dfrac{7}{0.07} - 1 = 100 - 1$, so $\mathbf{N = 99}$ (1 mark).

**Revise:** [[mathematics/06-calculus/08-real-analysis/01-sequences-and-convergence-1|Sequences and Convergence 1]].

</details>

### (c) One settles, one doesn't
<!-- q: open id="cda35269" marks="6" -->

(i) Show that $a_n = \dfrac{n^2}{2^n}$ is decreasing from $n = 3$ onwards, and explain why it must converge. (ii) Use the Cauchy criterion to show that $b_n = \dfrac{(-1)^n n}{n + 1}$ diverges. (6 marks)

<details><summary>Solution</summary>

**(i)** All the terms are positive, so divide:

$$\begin{aligned}
\frac{a_{n+1}}{a_n} &= \frac{(n + 1)^2}{2^{n+1}} \times \frac{2^n}{n^2} &&\text{cancel } 2^n \\
&= \frac12\left(\frac{n + 1}{n}\right)^2 &&\tfrac{n + 1}{n} = 1 + \tfrac1n \\
&= \frac12\left(1 + \frac1n\right)^2
\end{aligned}$$

For $n \ge 3$, $1 + \dfrac1n \le \dfrac43$, so the ratio is at most $\dfrac12 \times \dfrac{16}{9} = \mathbf{\dfrac89}$, which is less than 1. So it is decreasing (2 marks). The terms never go below 0. Decreasing with a floor, so by the monotone convergence theorem it **converges** (1 mark).

**(ii)** Take two neighbours. One is positive and the other is negative, so the distance between them is the sum of their sizes:

$$|b_{n+1} - b_n| = \frac{n + 1}{n + 2} + \frac{n}{n + 1} \ge \frac23 + \frac12 = \mathbf{\frac76}$$

because both fractions only grow as $n$ grows from 1 (2 marks). So for $\varepsilon = 1$ no $N$ works. The sequence is **not Cauchy**, so it **diverges** (1 mark).

**Revise:** [[mathematics/06-calculus/08-real-analysis/02-sequences-and-convergence-2|Sequences and Convergence 2]].

</details>

## Question 5

### (a) It folds up
<!-- q: open id="efcce3e1" marks="5" -->

Find the total of $\displaystyle\sum_{n=1}^\infty \frac{4}{(n + 1)(n + 2)}$. (5 marks)

<details><summary>Solution</summary>

Split each term: $\dfrac{4}{(n + 1)(n + 2)} = \dfrac{4}{n + 1} - \dfrac{4}{n + 2}$ (2 marks). (Check: the top is $4(n + 2) - 4(n + 1) = 4$ ✓.)

$$\begin{aligned}
S_n &= \left(\frac42 - \frac43\right) + \left(\frac43 - \frac44\right) + \cdots + \left(\frac{4}{n + 1} - \frac{4}{n + 2}\right) &&\text{everything in the middle cancels} \\
&= 2 - \frac{4}{n + 2} &&\text{let } n \to \infty \\
&\to \mathbf{2}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[mathematics/06-calculus/08-real-analysis/03-series-and-convergence-tests-1|Series and Convergence Tests 1]].

</details>

### (b) The integral test
<!-- q: open id="da6221f6" marks="5" -->

Use the integral test to decide whether $\displaystyle\sum_{n=1}^\infty ne^{-n^2}$ converges. Say first why the test can be used. (5 marks)

<details><summary>Solution</summary>

Let $f(x) = xe^{-x^2}$. For $x \ge 1$ it is positive and continuous. Its derivative is $e^{-x^2}(1 - 2x^2)$, which is negative for $x \ge 1$, so it is decreasing. So the test can be used (2 marks).

Let $u = x^2$, so $du = 2x\,dx$ and $x\,dx = \frac12\,du$. The integral of $\frac12e^{-u}$ is $-\frac12e^{-u}$.

$$\begin{aligned}
\int_1^\infty xe^{-x^2}\,dx &= \lim_{b \to \infty}\left[-\frac12e^{-x^2}\right]_1^b &&\text{put the limits in} \\
&= \lim_{b \to \infty}\left(-\frac12e^{-b^2} + \frac12e^{-1}\right) &&e^{-b^2} \text{ goes to 0} \\
&= \mathbf{\frac{1}{2e} \approx 0.184}
\end{aligned}$$

This earns (2 marks). The integral converges, so the series **converges** (1 mark).

**Revise:** [[mathematics/06-calculus/08-real-analysis/03-series-and-convergence-tests-1|Series and Convergence Tests 1]].

</details>

### (c) With and without the signs
<!-- q: open id="bde19eb8" marks="5" -->

Does $\displaystyle\sum_{n=1}^\infty \frac{(-1)^{n+1}}{2n + 1}$ converge absolutely, conditionally or not at all? (5 marks)

<details><summary>Solution</summary>

**With the signs:** $b_n = \dfrac{1}{2n + 1}$ is positive, decreasing and goes to 0. By the alternating series test, it converges (2 marks).

**Without the signs:** compare $\dfrac{1}{2n + 1}$ with $\dfrac1n$.

$$\begin{aligned}
\frac{1}{2n + 1} \div \frac1n &= \frac{n}{2n + 1} &&\text{divide top and bottom by } n \\
&= \frac{1}{2 + \frac1n} &&\text{let } n \to \infty \\
&\to \mathbf{\frac12}
\end{aligned}$$

That is a number bigger than 0, and $\sum\dfrac1n$ diverges, so this one diverges too (2 marks). It converges only with the signs, so it converges **conditionally** (1 mark).

**Revise:** [[mathematics/06-calculus/08-real-analysis/04-series-and-convergence-tests-2|Series and Convergence Tests 2]].

</details>

## Question 6

### (a) Both ends
<!-- q: open id="d0be811c" marks="7" -->

Find the interval of convergence of $\displaystyle\sum_{n=1}^\infty \frac{(x + 3)^n}{n^2\,2^n}$. (7 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
\left|\frac{a_{n+1}}{a_n}\right| &= \left|\frac{(x + 3)^{n+1}}{(n + 1)^2\,2^{n+1}} \times \frac{n^2\,2^n}{(x + 3)^n}\right| &&\text{cancel } (x + 3)^n \text{ and } 2^n \\
&= \frac{|x + 3|}{2} \times \frac{n^2}{(n + 1)^2} &&\text{let } n \to \infty \\
&\to \frac{|x + 3|}{2}
\end{aligned}$$

This earns (3 marks). It converges when $|x + 3| < 2$, so $\mathbf{R = 2}$ (1 mark). The centre is $-3$, so the ends are $-5$ and $-1$.

- $x = -1$: the series is $\sum\dfrac{1}{n^2}$, a p-series with $p = 2$. It converges (1 mark).
- $x = -5$: the series is $\sum\dfrac{(-1)^n}{n^2}$. It converges absolutely (1 mark).

Both ends work, so the interval is $\mathbf{[-5, -1]}$ (1 mark).

![A number line with centre −3 and a thick bar from −5 to −1. Both ends are filled in.](../../mathematics/images/geg115-m2-interval.svg)

**Revise:** [[mathematics/06-calculus/08-real-analysis/05-power-series-1|Power Series 1]].

</details>

### (b) Multiply
<!-- q: open id="bbd0780c" marks="4" -->

Multiply $1 + 2x + 3x^2 + 4x^3 + \cdots$ by $1 - x + x^2 - x^3 + \cdots$, up to $x^3$. (4 marks)

<details><summary>Solution</summary>

For each power, find every pair that makes it:

- **Constant:** $1 \times 1 = 1$.
- **$x$:** $1 \times (-1) + 2 \times 1 = 1$ (1 mark).
- **$x^2$:** $1 \times 1 + 2 \times (-1) + 3 \times 1 = 2$ (1 mark).
- **$x^3$:** $1 \times (-1) + 2 \times 1 + 3 \times (-1) + 4 \times 1 = 2$ (1 mark).

The product is $\mathbf{1 + x + 2x^2 + 2x^3 + \cdots}$ (1 mark).

**Revise:** [[mathematics/06-calculus/08-real-analysis/06-power-series-2|Power Series 2]].

</details>

### (c) Divide
<!-- q: open id="435b1193" marks="4" -->

Find the power series for $\dfrac{1 + x}{1 - 2x}$ up to $x^3$, and say where it works. (4 marks)

<details><summary>Solution</summary>

Call it $c_0 + c_1x + c_2x^2 + c_3x^3 + \cdots$. Then $(1 - 2x)(c_0 + c_1x + c_2x^2 + \cdots) = 1 + x$ (1 mark). Match the powers:

- **Constant:** $c_0 = 1$.
- **$x$:** $c_1 - 2c_0 = 1$, so $c_1 = 3$.
- **$x^2$:** $c_2 - 2c_1 = 0$, so $c_2 = 6$.
- **$x^3$:** $c_3 - 2c_2 = 0$, so $c_3 = 12$ (1 mark).

$$\frac{1 + x}{1 - 2x} = \mathbf{1 + 3x + 6x^2 + 12x^3 + \cdots}$$

This earns (1 mark). It is built from the geometric series with $r = 2x$, so it works for $|2x| < 1$, which is $\mathbf{|x| < \frac12}$ (1 mark).

**Revise:** [[mathematics/06-calculus/08-real-analysis/06-power-series-2|Power Series 2]].

</details>

## About this mock exam

We hold no past paper for GEG 115, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Between them, its six questions touch every topic in the course outline. Every number is checked, and every picture drawn, by `scripts/diagrams/geg115_mocks.py`.
