---
id: 8c10aecb-92e5-4345-aaa7-1cdc432ee077
kind: exam
minutes: 120
choose: 4
---

# GEG 115 Mock Exam 1

This mock covers all of GEG 115: sets, logic, Boolean algebra and circuits, relations and functions, induction and recursion, sequences and the Cauchy criterion, series and their tests, and power series. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) How do they get to school?
<!-- q: open id="65efd431" marks="8" -->

120 students were asked how they travel to school. 70 take a danfo, 55 take the BRT bus and 45 take a keke. 30 use danfo and BRT, 25 use danfo and keke, and 20 use BRT and keke. 12 use all three. Draw a Venn diagram, and find how many use (i) none of the three, (ii) exactly one of them, (iii) exactly two of them. (8 marks)

<details><summary>Solution</summary>

Start from the middle, with the 12 who use all three. "30 use danfo and BRT" includes those 12, so take them out (1 mark):

- Danfo and BRT only: $30 - 12 = 18$.
- Danfo and keke only: $25 - 12 = 13$.
- BRT and keke only: $20 - 12 = 8$ (1 mark).

Now what is left of each circle:

- Danfo only: $70 - 18 - 13 - 12 = 27$.
- BRT only: $55 - 18 - 8 - 12 = 17$.
- Keke only: $45 - 13 - 8 - 12 = 12$ (2 marks).

![Three overlapping circles for danfo, BRT and keke. All three: 12. Two only: 18, 13 and 8. One only: 27, 17 and 12. Outside: 13.](../../mathematics/images/geg115-m1-venn.svg)

**(i)** Inside the circles: $27 + 17 + 12 + 18 + 13 + 8 + 12 = 107$. So $120 - 107 = \mathbf{13}$ use none (2 marks).

**(ii)** $27 + 17 + 12 = \mathbf{56}$ use exactly one (1 mark).

**(iii)** $18 + 13 + 8 = \mathbf{39}$ use exactly two (1 mark).

**What to check in your drawing:** a box with three circles that all overlap, 12 in the middle, all seven numbers in their own places, and 13 outside the circles.

**Revise:** [[mathematics/01-core/01-numbers/04-sets/01-sets|Sets]].

</details>

### (b) Checking De Morgan's law
<!-- q: open id="e1491a45" marks="7" -->

Let $U = \{1, 2, 3, \ldots, 12\}$. $A$ is the set of multiples of 3 in $U$, and $B$ is the set of factors of 12. (i) List $A$ and $B$. (ii) Find $A \cap B$, $A \cup B$ and $A \setminus B$. (iii) Show that $(A \cup B)' = A' \cap B'$ for these sets. (7 marks)

<details><summary>Solution</summary>

**(i)** $A = \{3, 6, 9, 12\}$ and $B = \{1, 2, 3, 4, 6, 12\}$ (2 marks).

**(ii)** In both, in at least one, and in $A$ but not in $B$ (2 marks):

- $A \cap B = \mathbf{\{3, 6, 12\}}$
- $A \cup B = \mathbf{\{1, 2, 3, 4, 6, 9, 12\}}$
- $A \setminus B = \mathbf{\{9\}}$

**(iii)** The dash means "everything in $U$ that is not in the set".

- Left side: $(A \cup B)' = \mathbf{\{5, 7, 8, 10, 11\}}$ (1 mark).
- $A' = \{1, 2, 4, 5, 7, 8, 10, 11\}$ and $B' = \{5, 7, 8, 9, 10, 11\}$ (1 mark).
- Right side: $A' \cap B' = \{5, 7, 8, 10, 11\}$. The two sides are the same ✓ (1 mark).

**Revise:** [[mathematics/01-core/01-numbers/04-sets/01-sets|Sets]], [[mathematics/02-discrete-math/04-sets-relations-and-functions|Sets, Relations and Functions]].

</details>

## Question 2

### (a) Two ways to say one thing
<!-- q: open id="5b67333b" marks="5" -->

Use a truth table to show that $(p \wedge q) \to r$ and $p \to (q \to r)$ are equivalent. (5 marks)

<details><summary>Solution</summary>

An implication is false only when its left side is true and its right side is false (1 mark).

| $p$ | $q$ | $r$ | $p \wedge q$ | $(p \wedge q) \to r$ | $q \to r$ | $p \to (q \to r)$ |
|---|---|---|---|---|---|---|
| T | T | T | T | **T** | T | **T** |
| T | T | F | T | **F** | F | **F** |
| T | F | T | F | **T** | T | **T** |
| T | F | F | F | **T** | T | **T** |
| F | T | T | F | **T** | T | **T** |
| F | T | F | F | **T** | F | **T** |
| F | F | T | F | **T** | T | **T** |
| F | F | F | F | **T** | T | **T** |

The left statement's columns earn (1 mark) and the right statement's columns earn (2 marks). The two bold columns match in all 8 rows, so the statements are **equivalent** (1 mark).

**Revise:** [[mathematics/02-discrete-math/02-logic|Logic]].

</details>

### (b) Simplify
<!-- q: open id="79757d49" marks="5" -->

Simplify the Boolean expression $F = AB + A(B + C) + B(B + C)$, naming the law at each step. (5 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
F &= AB + A(B + C) + B(B + C) &&\text{open the brackets (distributive law)} \\
&= AB + AB + AC + BB + BC &&BB = B \text{ and } AB + AB = AB \text{ (idempotent law)} \\
&= AB + AC + B + BC &&\text{put the terms with } B \text{ together} \\
&= B + AB + BC + AC &&B + AB = B \text{ (absorption law)} \\
&= B + BC + AC &&B + BC = B \text{ (absorption law)} \\
&= \mathbf{B + AC}
\end{aligned}$$

Opening the brackets earns (1 mark), the three laws, used and named, earn (3 marks), and the answer earns (1 mark).

**Revise:** [[how-computers-work/04-logic/02-boolean-algebra|Boolean Algebra]].

</details>

### (c) What the simplifying saves
<!-- q: open id="23b38f91" marks="5" -->

Draw the logic circuit for $B + AC$. A 2-input AND gate or OR gate takes 6 transistors. How many transistors does this circuit need, and how many does the circuit for $AB + A(B + C) + B(B + C)$ need, if $B + C$ is built only once? (5 marks)

<details><summary>Solution</summary>

![A and C go into an AND gate. Its output and B go into an OR gate, whose output is F.](../../mathematics/images/geg115-m1-circuit.svg)

The drawing earns (2 marks). **What to check in your drawing:** $A$ and $C$ enter an AND gate, its output and $B$ enter an OR gate, and the output is marked $F$.

- Simplified: 1 AND and 1 OR, so $2 \times 6 = \mathbf{12}$ transistors (1 mark).
- Before: one OR for $B + C$, three ANDs, and two ORs to join the three parts. That is 6 gates, so $6 \times 6 = \mathbf{36}$ transistors (2 marks).

The same job, with a third of the transistors.

**Revise:** [[how-computers-work/04-logic/01-gates-from-transistors|Gates from Transistors]], [[how-computers-work/04-logic/02-boolean-algebra|Boolean Algebra]].

</details>

## Question 3

### (a) All the subsets
<!-- q: open id="ecfbf95b" marks="4" -->

(i) List every subset of $\{a, b, c\}$. (ii) How many subsets does a set with 10 elements have, and why? (4 marks)

<details><summary>Solution</summary>

**(i)** $\emptyset$, $\{a\}$, $\{b\}$, $\{c\}$, $\{a, b\}$, $\{a, c\}$, $\{b, c\}$, $\{a, b, c\}$. There are $\mathbf{8}$ (2 marks). Don't forget the empty set and the full set.

**(ii)** Each element is either in the subset or out of it. That is 2 choices, 10 times over (1 mark): $2^{10} = \mathbf{1024}$ (1 mark).

**Revise:** [[mathematics/02-discrete-math/04-sets-relations-and-functions|Sets, Relations and Functions]].

</details>

### (b) An equivalence relation
<!-- q: open id="37e10dab" marks="5" -->

On the integers, say that $a \sim b$ when $a - b$ can be divided by 5 with no remainder. Show that $\sim$ is an equivalence relation, and say how many equivalence classes it has. (5 marks)

<details><summary>Solution</summary>

It must pass three tests.

- **Reflexive:** $a - a = 0 = 5 \times 0$, so $a \sim a$ (1 mark).
- **Symmetric:** if $a - b = 5k$, then $b - a = 5(-k)$. So if $a \sim b$, then $b \sim a$ (1 mark).
- **Transitive:** if $a - b = 5k$ and $b - c = 5m$, then add them: $a - c = 5(k + m)$. So $a \sim c$ (2 marks).

All three hold, so it is an equivalence relation. Two numbers are together when they leave the same remainder after dividing by 5. The remainders are 0, 1, 2, 3 and 4, so there are $\mathbf{5}$ **classes** (1 mark).

**Revise:** [[mathematics/02-discrete-math/04-sets-relations-and-functions|Sets, Relations and Functions]].

</details>

### (c) A proof by induction
<!-- q: open id="ec07fa0f" marks="6" -->

Prove by induction that $3 + 7 + 11 + \cdots + (4n - 1) = n(2n + 1)$ for every whole number $n \ge 1$. (6 marks)

<details><summary>Solution</summary>

**First step, $n = 1$.** The left side is 3. The right side is $1 \times (2 + 1) = 3$ ✓ (1 mark).

**Next step.** Suppose that it is true for $n = k$: $3 + 7 + \cdots + (4k - 1) = k(2k + 1)$ (1 mark). Now add the next term, which is $4(k + 1) - 1 = 4k + 3$ (1 mark):

$$\begin{aligned}
3 + 7 + \cdots + (4k - 1) + (4k + 3) &= k(2k + 1) + 4k + 3 &&\text{open the bracket} \\
&= 2k^2 + k + 4k + 3 &&\text{collect like terms} \\
&= 2k^2 + 5k + 3 &&\text{factorise} \\
&= (k + 1)(2k + 3) &&\text{write } 2k + 3 \text{ as } 2(k + 1) + 1 \\
&= (k + 1)\big(2(k + 1) + 1\big)
\end{aligned}$$

This earns (2 marks). That is the formula with $k + 1$ in place of $n$. So if it is true for $k$, it is true for $k + 1$. It is true for 1, so it is true for **every** $n \ge 1$ (1 mark).

**Revise:** [[mathematics/02-discrete-math/05-induction-and-recursion|Induction and Recursion]].

</details>

## Question 4

### (a) Two limits
<!-- q: open id="bffdf559" marks="5" -->

Find (i) $\displaystyle\lim_{n \to \infty}\frac{5n^2 - 3n}{2n^2 + 9}$, (ii) $\displaystyle\lim_{n \to \infty}\left(\sqrt{n^2 + 8n} - n\right)$. (5 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
a_n &= \frac{5n^2 - 3n}{2n^2 + 9} &&\text{divide top and bottom by } n^2 \\
&= \frac{5 - \frac3n}{2 + \frac{9}{n^2}} &&\text{let } n \to \infty \\
&\to \mathbf{\frac52}
\end{aligned}$$

This earns (2 marks).

**(ii)**

$$\begin{aligned}
a_n &= \sqrt{n^2 + 8n} - n &&\text{multiply top and bottom by } \sqrt{n^2 + 8n} + n \\
&= \frac{n^2 + 8n - n^2}{\sqrt{n^2 + 8n} + n} &&\text{subtract on the top} \\
&= \frac{8n}{\sqrt{n^2 + 8n} + n} &&\text{divide top and bottom by } n \\
&= \frac{8}{\sqrt{1 + \frac8n} + 1} &&\text{let } n \to \infty \\
&\to \frac{8}{1 + 1} &&\text{divide} \\
&= \mathbf{4}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[mathematics/06-calculus/08-real-analysis/01-sequences-and-convergence-1|Sequences and Convergence 1]].

</details>

### (b) A sequence built from itself
<!-- q: open id="49b0e716" marks="6" -->

Let $a_1 = 2$ and $a_{n+1} = \dfrac{a_n + 6}{2}$. (i) Write the first four terms. (ii) Show that the sequence is increasing and never passes 6. (iii) Find its limit. (6 marks)

<details><summary>Solution</summary>

**(i)** $a_1 = 2$, $a_2 = \dfrac{2 + 6}{2} = 4$, $a_3 = \dfrac{4 + 6}{2} = 5$, $a_4 = \dfrac{5 + 6}{2} = \mathbf{5.5}$ (1 mark).

**(ii)** **Ceiling:** $a_1 = 2 < 6$. If $a_n < 6$, then $a_{n+1} < \dfrac{6 + 6}{2} = 6$. So by induction every term is below 6 (2 marks).

**Increasing:**

$$\begin{aligned}
a_{n+1} - a_n &= \frac{a_n + 6}{2} - a_n &&\text{use one bottom} \\
&= \frac{a_n + 6 - 2a_n}{2} &&\text{collect like terms} \\
&= \frac{6 - a_n}{2}
\end{aligned}$$

That is positive, because $a_n < 6$. So it is increasing (1 mark).

**(iii)** It is increasing with a ceiling, so it converges to some number $L$ (1 mark).

$$\begin{aligned}
L &= \frac{L + 6}{2} &&\text{multiply both sides by 2} \\
2L &= L + 6 &&\text{subtract } L \text{ from both sides} \\
\mathbf{L} &= \mathbf{6}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[mathematics/06-calculus/08-real-analysis/02-sequences-and-convergence-2|Sequences and Convergence 2]].

</details>

### (c) The Cauchy criterion
<!-- q: open id="f599bec9" marks="4" -->

State what it means for a sequence to be Cauchy. Show that $a_n = 3 - \dfrac2n$ is a Cauchy sequence, and find an $N$ that works for $\varepsilon = 0.01$. (4 marks)

<details><summary>Solution</summary>

A sequence is **Cauchy** if, for every $\varepsilon > 0$, there is a whole number $N$ such that $|a_m - a_n| < \varepsilon$ for all $m, n > N$ (1 mark).

Take $m > n$:

$$\begin{aligned}
|a_m - a_n| &= \left|3 - \frac2m - 3 + \frac2n\right| &&\text{subtract the 3s} \\
&= \frac2n - \frac2m &&\text{leaving out } \tfrac2m \text{ makes it bigger} \\
&< \frac2n
\end{aligned}$$

This earns (2 marks). It is less than $\varepsilon$ when $n > \dfrac2\varepsilon$, so choose any whole number $N \ge \dfrac2\varepsilon$. For $\varepsilon = 0.01$: $\mathbf{N = 200}$ (1 mark).

**Revise:** [[mathematics/06-calculus/08-real-analysis/02-sequences-and-convergence-2|Sequences and Convergence 2]].

</details>

## Question 5

### (a) Drilling a borehole
<!-- q: open id="c88d45dc" marks="5" -->

A drill cuts 9 m in the first hour. The ground gets harder, so each hour it cuts only $\dfrac23$ of what it cut in the hour before. (i) How deep is it after 3 hours? (ii) Water is at 30 m. Will the drill ever reach it? (5 marks)

<details><summary>Solution</summary>

**(i)** The hours give 9, then $9 \times \frac23 = 6$, then $6 \times \frac23 = 4$. The depth is $9 + 6 + 4 = \mathbf{19 \text{ m}}$ (2 marks).

**(ii)** This is a geometric series with $a = 9$ and $r = \dfrac23$. $|r| < 1$, so it has a total (1 mark):

$$\begin{aligned}
S &= \frac{a}{1 - r} &&\text{put the values in} \\
&= \frac{9}{1 - \frac23} &&\text{subtract} \\
&= \frac{9}{\frac13} &&\text{turn it over and multiply} \\
&= \mathbf{27 \text{ m}}
\end{aligned}$$

Even if it drills forever, it never passes 27 m. So **no**, it never reaches the water (2 marks).

![Bars for the depth after each hour: 9, 15, 19, 21.7 and on, never passing the dashed line at 27 m. The water is lower, at 30 m.](../../mathematics/images/geg115-m1-drill.svg)

**Revise:** [[mathematics/06-calculus/08-real-analysis/03-series-and-convergence-tests-1|Series and Convergence Tests 1]].

</details>

### (b) Converge or diverge?
<!-- q: open id="2dc5d43d" marks="10" -->

Test each series, and name the test you use: (i) $\displaystyle\sum_{n=1}^\infty \frac{n^2}{3n^2 + 1}$, (ii) $\displaystyle\sum_{n=1}^\infty \frac{5^n}{n!}$, (iii) $\displaystyle\sum_{n=1}^\infty \frac{2n + 1}{n^3 + n}$. (10 marks)

<details><summary>Solution</summary>

**(i) Divergence test.** Divide top and bottom by $n^2$: $a_n = \dfrac{1}{3 + \frac{1}{n^2}}$, which goes to $\dfrac13$. The terms don't go to 0, so it **diverges** (2 marks).

**(ii) Ratio test**, because of the factorial (1 mark).

$$\begin{aligned}
\frac{a_{n+1}}{a_n} &= \frac{5^{n+1}}{(n + 1)!} \times \frac{n!}{5^n} &&\text{cancel } 5^n \text{ and } n! \\
&= \frac{5}{n + 1} &&\text{let } n \to \infty \\
&\to \mathbf{0}
\end{aligned}$$

$0 < 1$, so it **converges** (3 marks).

**(iii) Limit comparison test.** The strongest powers give $\dfrac{2n}{n^3} = \dfrac{2}{n^2}$, so compare with $b_n = \dfrac{1}{n^2}$ (1 mark).

$$\begin{aligned}
\frac{a_n}{b_n} &= \frac{n^2(2n + 1)}{n^3 + n} &&\text{open the bracket} \\
&= \frac{2n^3 + n^2}{n^3 + n} &&\text{divide top and bottom by } n^3 \\
&= \frac{2 + \frac1n}{1 + \frac{1}{n^2}} &&\text{let } n \to \infty \\
&\to \mathbf{2}
\end{aligned}$$

2 is a number bigger than 0, so the two series do the same thing (2 marks). $\sum\dfrac{1}{n^2}$ is a p-series with $p = 2 > 1$, which converges. So ours **converges** (1 mark).

**Revise:** [[mathematics/06-calculus/08-real-analysis/03-series-and-convergence-tests-1|Series and Convergence Tests 1]], [[mathematics/06-calculus/08-real-analysis/04-series-and-convergence-tests-2|Series and Convergence Tests 2]].

</details>

## Question 6

### (a) Where does it work?
<!-- q: open id="7e9cc530" marks="8" -->

Find the radius and the interval of convergence of $\displaystyle\sum_{n=1}^\infty \frac{(x - 1)^n}{n\,4^n}$. (8 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
\left|\frac{a_{n+1}}{a_n}\right| &= \left|\frac{(x - 1)^{n+1}}{(n + 1)4^{n+1}} \times \frac{n\,4^n}{(x - 1)^n}\right| &&\text{cancel } (x - 1)^n \text{ and } 4^n \\
&= \frac{|x - 1|}{4} \times \frac{n}{n + 1} &&\text{let } n \to \infty \\
&\to \frac{|x - 1|}{4}
\end{aligned}$$

This earns (3 marks). It converges when this is less than 1, which is $|x - 1| < 4$. So $\mathbf{R = 4}$ (1 mark). The centre is 1, so the ends are $1 - 4 = -3$ and $1 + 4 = 5$ (1 mark).

- $x = 5$: the terms are $\dfrac{4^n}{n\,4^n} = \dfrac1n$. The harmonic series diverges (1 mark).
- $x = -3$: the terms are $\dfrac{(-4)^n}{n\,4^n} = \dfrac{(-1)^n}{n}$. The signs change, and $\dfrac1n$ decreases to 0, so it converges (1 mark).

The interval is $\mathbf{[-3, 5)}$ (1 mark).

![A number line with centre 1 and a thick bar from −3 to 5. The end at −3 is filled in and the end at 5 is open.](../../mathematics/images/geg115-m1-interval.svg)

**Revise:** [[mathematics/06-calculus/08-real-analysis/05-power-series-1|Power Series 1]].

</details>

### (b) A logarithm from a fraction
<!-- q: open id="63e8a4a6" marks="7" -->

(i) Write $\dfrac{2}{1 + 2x}$ as a power series, up to $x^3$, and say where it works. (ii) Integrate it to find a power series for $\ln(1 + 2x)$. (iii) Use the first three terms to estimate $\ln 1.3$. (7 marks)

<details><summary>Solution</summary>

**(i)** Use $\dfrac{1}{1 - r} = 1 + r + r^2 + r^3 + \cdots$ with $r = -2x$ (1 mark).

$$\begin{aligned}
\frac{2}{1 + 2x} &= 2 \times \frac{1}{1 - (-2x)} &&\text{use the geometric series} \\
&= 2(1 - 2x + 4x^2 - 8x^3 + \cdots) &&\text{open the bracket} \\
&= \mathbf{2 - 4x + 8x^2 - 16x^3 + \cdots}
\end{aligned}$$

This earns (1 mark). It works when $|-2x| < 1$, which is $|x| < \dfrac12$ (1 mark).

**(ii)** The derivative of $\ln(1 + 2x)$ is $\dfrac{2}{1 + 2x}$. So integrate each term from 0 to $x$:

$$\ln(1 + 2x) = \mathbf{2x - 2x^2 + \frac{8x^3}{3} - 4x^4 + \cdots}$$

This earns (2 marks).

**(iii)** $1 + 2x = 1.3$ gives $x = 0.15$, which is inside the interval (1 mark).

$$\begin{aligned}
\ln(1 + 2x) &\approx 2x - 2x^2 + \frac{8x^3}{3} &&\text{put } x = 0.15 \text{ in} \\
&= 0.3 - 0.045 + 0.009 &&\text{add} \\
&= \mathbf{0.264}
\end{aligned}$$

This earns (1 mark). The true value is 0.2624, so three terms are already close.

**Revise:** [[mathematics/06-calculus/08-real-analysis/06-power-series-2|Power Series 2]].

</details>

## About this mock exam

We hold no past paper for GEG 115, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Between them, its six questions touch every topic in the course outline. Every number is checked, and every picture drawn, by `scripts/diagrams/geg115_mocks.py`.
