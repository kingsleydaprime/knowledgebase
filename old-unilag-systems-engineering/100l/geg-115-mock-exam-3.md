---
id: 36274e42-4ef3-49cd-91d8-82c79845a717
kind: exam
minutes: 120
choose: 4
---

# GEG 115 Mock Exam 3

This last mock covers all of GEG 115: sets, logic, Boolean algebra and circuits, relations and functions, induction and recursion, sequences and the Cauchy criterion, series and their tests, and power series. This one has more questions from real life. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Sixty farmers
<!-- q: open id="447d2197" marks="8" -->

Each of 60 farmers grows at least one of maize, yam and cassava. 34 grow maize, 30 grow yam and 27 grow cassava. 14 grow maize and yam, 11 grow yam and cassava, and 12 grow maize and cassava. Find how many grow (i) all three, (ii) only maize. Fill in a Venn diagram. (8 marks)

<details><summary>Solution</summary>

**(i)** Let $x$ be the number who grow all three. Add the singles, take away the pairs, and add back the three (1 mark):

$$\begin{aligned}
|M \cup Y \cup C| &= |M| + |Y| + |C| - |M \cap Y| - |Y \cap C| - |M \cap C| + x &&\text{put the values in} \\
60 &= 34 + 30 + 27 - 14 - 11 - 12 + x &&\text{add and subtract} \\
60 &= 54 + x &&\text{subtract 54 from both sides} \\
\mathbf{6} &= x
\end{aligned}$$

This earns (3 marks).

**(ii)** Now work outwards from the middle. Maize and yam only: $14 - 6 = 8$. Maize and cassava only: $12 - 6 = 6$. Yam and cassava only: $11 - 6 = 5$ (1 mark).

Only maize: $34 - 8 - 6 - 6 = \mathbf{14}$ (1 mark).

![Three overlapping circles for maize, yam and cassava. All three: 6. Two only: 8, 6 and 5. One only: 14, 11 and 10.](../../mathematics/images/geg115-m3-venn.svg)

**What to check in your drawing:** the middle has 6, the three two-way parts have 8, 6 and 5, and the outer parts have 14 (maize), 11 (yam) and 10 (cassava). They add up to 60 (2 marks).

**Revise:** [[mathematics/01-core/01-numbers/04-sets/01-sets|Sets]].

</details>

### (b) Simplify the sets
<!-- q: open id="e4a21438" marks="4" -->

Simplify (i) $(A \cap B) \cup (A \cap B')$, (ii) $A \cap (A' \cup B)$. (4 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
(A \cap B) \cup (A \cap B') &= A \cap (B \cup B') &&B \cup B' \text{ is everything, } U \\
&= A \cap U &&\text{being in everything adds nothing} \\
&= \mathbf{A}
\end{aligned}$$

This earns (2 marks).

**(ii)**

$$\begin{aligned}
A \cap (A' \cup B) &= (A \cap A') \cup (A \cap B) &&\text{nothing is both in } A \text{ and not in } A \\
&= \emptyset \cup (A \cap B) &&\text{joining the empty set adds nothing} \\
&= \mathbf{A \cap B}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/02-discrete-math/04-sets-relations-and-functions|Sets, Relations and Functions]].

</details>

### (c) In, or inside?
<!-- q: open id="727d3c5c" marks="3" -->

Let $S = \{1, 2, \{3\}\}$. True or false, with a reason: (i) $3 \in S$, (ii) $\{1\} \subseteq S$, (iii) $\emptyset \subseteq S$. (3 marks)

<details><summary>Solution</summary>

**(i) False.** The elements of $S$ are 1, 2 and the set $\{3\}$. The number 3 is inside a box inside $S$, and that is not the same (1 mark).

**(ii) True.** $\{1\}$ is a subset, because its only element, 1, is in $S$ (1 mark).

**(iii) True.** The empty set has no element that could fail to be in $S$ (1 mark).

**Revise:** [[mathematics/01-core/01-numbers/04-sets/01-sets|Sets]], [[mathematics/02-discrete-math/04-sets-relations-and-functions|Sets, Relations and Functions]].

</details>

## Question 2

### (a) If it rains
<!-- q: open id="d9511ee7" marks="6" -->

Take the statement "if it rains, the match is cancelled". (i) Write its converse, its inverse and its contrapositive. (ii) Use a truth table to show which of the three is equivalent to it. (6 marks)

<details><summary>Solution</summary>

**(i)** Let $p$ be "it rains" and $q$ "the match is cancelled". The statement is $p \to q$.

- **Converse**, $q \to p$: if the match is cancelled, it rains.
- **Inverse**, $\neg p \to \neg q$: if it doesn't rain, the match isn't cancelled.
- **Contrapositive**, $\neg q \to \neg p$: if the match isn't cancelled, it doesn't rain.

This earns (3 marks).

**(ii)**

| $p$ | $q$ | $p \to q$ | $q \to p$ | $\neg p \to \neg q$ | $\neg q \to \neg p$ |
|---|---|---|---|---|---|
| T | T | **T** | T | T | **T** |
| T | F | **F** | T | T | **F** |
| F | T | **T** | F | F | **T** |
| F | F | **T** | T | T | **T** |

This earns (2 marks). Only the last column matches the first one in every row, so only the **contrapositive** is equivalent (1 mark).

**Revise:** [[mathematics/02-discrete-math/02-logic|Logic]].

</details>

### (b) One light, two switches
<!-- q: open id="94d28116" marks="5" -->

A light on a staircase has a switch $A$ downstairs and a switch $B$ upstairs. It is on ($F = 1$) when exactly one of the switches is up (1). (i) Write $F$ in terms of $A$ and $B$. (ii) Draw the circuit with NOT, AND and OR gates. (iii) A NOT gate takes 2 transistors, and a 2-input AND or OR gate takes 6. How many transistors is that? (5 marks)

<details><summary>Solution</summary>

**(i)** Exactly one is up: either $A$ is down and $B$ is up, or $A$ is up and $B$ is down. So $\mathbf{F = \overline{A}B + A\overline{B}}$ (1 mark).

**(ii)**

![A and B each go through a NOT gate. One AND gate takes NOT A and B, the other takes A and NOT B, and an OR gate joins them to give F.](../../mathematics/images/geg115-m3-circuit.svg)

The drawing earns (2 marks). **What to check in your drawing:** two NOT gates, two AND gates with the inputs $\overline{A}, B$ and $A, \overline{B}$, and one OR gate with the output $F$.

**(iii)** Two NOTs, two ANDs and one OR (1 mark): $2 \times 2 + 2 \times 6 + 6 = \mathbf{22}$ transistors (1 mark).

**Revise:** [[how-computers-work/04-logic/02-boolean-algebra|Boolean Algebra]], [[how-computers-work/04-logic/01-gates-from-transistors|Gates from Transistors]].

</details>

### (c) Break the bar
<!-- q: open id="e7044948" marks="4" -->

Simplify $\overline{\overline{A} + B} + AB$ as far as you can. (4 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
\overline{\overline{A} + B} + AB &= \overline{\overline{A}} \cdot \overline{B} + AB &&\text{two bars cancel} \\
&= A\overline{B} + AB &&\text{factorise} \\
&= A(\overline{B} + B) &&\overline{B} + B = 1 \\
&= A \cdot 1 &&\text{multiplying by 1 changes nothing} \\
&= \mathbf{A}
\end{aligned}$$

De Morgan's law, in the first line, earns (2 marks), and the rest earns (2 marks). The switch $B$ makes no difference at all.

**Revise:** [[how-computers-work/04-logic/02-boolean-algebra|Boolean Algebra]].

</details>

## Question 3

### (a) As many even numbers as numbers
<!-- q: open id="d89f53b3" marks="4" -->

Show that the set of even numbers $\{2, 4, 6, \ldots\}$ is the same size as the set of all the whole numbers $\{1, 2, 3, \ldots\}$. (4 marks)

<details><summary>Solution</summary>

Two sets are the same size if there is a **bijection** between them: a perfect matching, with nobody left out and nobody shared (1 mark). Match $n$ with $f(n) = 2n$ (1 mark): 1 with 2, 2 with 4, 3 with 6, and so on.

- **One-to-one:** if $2a = 2b$, then $a = b$ (1 mark).
- **Onto:** every even number is $2n$ for the whole number that is half of it (1 mark).

So $f$ is a **bijection**, and the two sets are the same size. Strange, because one is inside the other! Only an infinite set can do that.

**Revise:** [[mathematics/02-discrete-math/04-sets-relations-and-functions|Sets, Relations and Functions]].

</details>

### (b) Who divides whom
<!-- q: open id="53085250" marks="5" -->

On $\{1, 2, 3, 4, 6, 12\}$, let $a \mid b$ mean "$a$ divides $b$ with no remainder". Show that this is a partial order, and give two pairs of numbers that can't be compared. (5 marks)

<details><summary>Solution</summary>

- **Reflexive:** $a = 1 \times a$, so $a \mid a$ (1 mark).
- **Antisymmetric:** if $a \mid b$, then $a \le b$. If $b \mid a$ too, then $b \le a$. So $a = b$ (1 mark).
- **Transitive:** if $b = ka$ and $c = mb$, then $c = mka$, so $a \mid c$ (1 mark).

All three hold, so it is a **partial order**. It isn't a total order, because some pairs can't be compared: neither of **2 and 3** divides the other, and neither of **3 and 4** does. (4 and 6 is the only other pair.) Any two of these earn (2 marks).

![The six numbers with lines going up from each to the ones it divides: 1 at the bottom, then 2 and 3, then 4 and 6, and 12 at the top.](../../mathematics/images/geg115-m3-order.svg)

**Revise:** [[mathematics/02-discrete-math/04-sets-relations-and-functions|Sets, Relations and Functions]].

</details>

### (c) Looking back two steps
<!-- q: open id="d3f4688c" marks="6" -->

A sequence has $a_1 = 3$, $a_2 = 5$ and $a_n = 3a_{n-1} - 2a_{n-2}$ for $n \ge 3$. (i) Find $a_3$ and $a_4$. (ii) Prove by strong induction that $a_n = 2^n + 1$ for every $n \ge 1$. (6 marks)

<details><summary>Solution</summary>

**(i)** $a_3 = 3 \times 5 - 2 \times 3 = \mathbf{9}$ and $a_4 = 3 \times 9 - 2 \times 5 = \mathbf{17}$ (1 mark).

**(ii)** **First steps.** The rule looks back **two** places, so check two: $2^1 + 1 = 3$ ✓ and $2^2 + 1 = 5$ ✓ (1 mark).

**Next step.** Take any $n \ge 3$, and suppose that the formula is true for every place before $n$. Then $a_{n-1} = 2^{n-1} + 1$ and $a_{n-2} = 2^{n-2} + 1$ (1 mark).

$$\begin{aligned}
a_n &= 3a_{n-1} - 2a_{n-2} &&\text{put the two formulas in} \\
&= 3(2^{n-1} + 1) - 2(2^{n-2} + 1) &&\text{open the brackets; } 2 \times 2^{n-2} = 2^{n-1} \\
&= 3 \cdot 2^{n-1} + 3 - 2^{n-1} - 2 &&\text{collect like terms} \\
&= 2 \cdot 2^{n-1} + 1 &&2 \times 2^{n-1} = 2^n \\
&= \mathbf{2^n + 1}
\end{aligned}$$

This earns (2 marks). So by strong induction it is true for **every** $n \ge 1$ (1 mark).

**Revise:** [[mathematics/02-discrete-math/05-induction-and-recursion|Induction and Recursion]].

</details>

## Question 4

### (a) A fish pond
<!-- q: open id="f4880a1b" marks="7" -->

A fish farmer starts with 100 fish. Every month 40% of the fish are sold, and then 200 new ones are put in. So $a_1 = 100$ and $a_{n+1} = 0.6a_n + 200$. (i) Find $a_2$ and $a_3$. (ii) Show that the number of fish increases but never passes 500. (iii) What number does it settle on? (7 marks)

<details><summary>Solution</summary>

**(i)** $a_2 = 0.6 \times 100 + 200 = \mathbf{260}$ and $a_3 = 0.6 \times 260 + 200 = \mathbf{356}$ (2 marks).

**(ii)** **Ceiling:** $a_1 = 100 < 500$. If $a_n < 500$, then $a_{n+1} < 0.6 \times 500 + 200 = 500$. So no term ever reaches 500 (1 mark).

**Increasing:** $a_{n+1} - a_n = 0.6a_n + 200 - a_n = 200 - 0.4a_n$. Because $a_n < 500$, $0.4a_n < 200$, so this is positive (2 marks).

**(iii)** It is increasing with a ceiling, so by the monotone convergence theorem it converges to some $L$ (1 mark).

$$\begin{aligned}
L &= 0.6L + 200 &&\text{subtract } 0.6L \text{ from both sides} \\
0.4L &= 200 &&\text{divide both sides by } 0.4 \\
L &= \mathbf{500}
\end{aligned}$$

This earns (1 mark). At 500 fish, the 200 sold each month are exactly the 200 put in.

![Dots for the number of fish: 100, 260, 356, 413.6 and on, climbing towards the dashed line at 500.](../../mathematics/images/geg115-m3-pond.svg)

**Revise:** [[mathematics/06-calculus/08-real-analysis/02-sequences-and-convergence-2|Sequences and Convergence 2]].

</details>

### (b) Two limits
<!-- q: open id="93dac292" marks="4" -->

Find (i) $\displaystyle\lim_{n \to \infty}\frac{(2n - 1)(n + 4)}{n^2 + 1}$, (ii) $\displaystyle\lim_{n \to \infty}\left(n - \sqrt{n^2 - 4n}\right)$. (4 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
a_n &= \frac{(2n - 1)(n + 4)}{n^2 + 1} &&\text{open the brackets} \\
&= \frac{2n^2 + 7n - 4}{n^2 + 1} &&\text{divide top and bottom by } n^2 \\
&= \frac{2 + \frac7n - \frac{4}{n^2}}{1 + \frac{1}{n^2}} &&\text{let } n \to \infty \\
&\to \mathbf{2}
\end{aligned}$$

This earns (2 marks).

**(ii)**

$$\begin{aligned}
a_n &= n - \sqrt{n^2 - 4n} &&\text{multiply top and bottom by } n + \sqrt{n^2 - 4n} \\
&= \frac{n^2 - (n^2 - 4n)}{n + \sqrt{n^2 - 4n}} &&\text{subtract on the top} \\
&= \frac{4n}{n + \sqrt{n^2 - 4n}} &&\text{divide top and bottom by } n \\
&= \frac{4}{1 + \sqrt{1 - \frac4n}} &&\text{let } n \to \infty \\
&\to \mathbf{2}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/08-real-analysis/01-sequences-and-convergence-1|Sequences and Convergence 1]].

</details>

### (c) Small steps that add up to little
<!-- q: open id="937f3a92" marks="4" -->

Let $S_n = \dfrac12 + \dfrac14 + \cdots + \dfrac{1}{2^n}$. Show that $S_n$ is a Cauchy sequence, and find the smallest $N$ for which your working gives $|S_m - S_n| < 0.001$ for all $m > n \ge N$. (4 marks)

<details><summary>Solution</summary>

Take $m > n$. The terms up to place $n$ cancel, and what is left is a piece of a geometric series:

$$\begin{aligned}
|S_m - S_n| &= \frac{1}{2^{n+1}} + \frac{1}{2^{n+2}} + \cdots + \frac{1}{2^m} &&\text{let it go on forever; that only makes it bigger} \\
&< \frac{1}{2^{n+1}} + \frac{1}{2^{n+2}} + \cdots &&\text{use } \tfrac{a}{1 - r} \text{ with } a = \tfrac{1}{2^{n+1}}\text{, } r = \tfrac12 \\
&= \mathbf{\frac{1}{2^n}}
\end{aligned}$$

This earns (2 marks). That goes to 0, so for any $\varepsilon > 0$ it is less than $\varepsilon$ from some place on. So $S_n$ is **Cauchy** (1 mark).

For 0.001 we need $\dfrac{1}{2^n} \le \dfrac{1}{1000}$, so $2^n \ge 1000$. $2^9 = 512$ is too small, and $2^{10} = 1024$ is enough. So $\mathbf{N = 10}$ (1 mark).

**Revise:** [[mathematics/06-calculus/08-real-analysis/02-sequences-and-convergence-2|Sequences and Convergence 2]].

</details>

## Question 5

### (a) A decimal that never ends
<!-- q: open id="77f9e3d4" marks="4" -->

Use a geometric series to write 0.2777… as a fraction. (4 marks)

<details><summary>Solution</summary>

$0.2777\ldots = 0.2 + (0.07 + 0.007 + 0.0007 + \cdots)$. The bracket is geometric, with $a = 0.07$ and $r = 0.1$ (1 mark).

$$\begin{aligned}
S &= \frac{a}{1 - r} &&\text{put the values in} \\
&= \frac{0.07}{0.9} &&\text{multiply top and bottom by 100} \\
&= \frac{7}{90}
\end{aligned}$$

This earns (1 mark). Now add the 0.2, which is $\dfrac{18}{90}$:

$$\begin{aligned}
0.2777\ldots &= \frac{18}{90} + \frac{7}{90} &&\text{add} \\
&= \frac{25}{90} &&\text{divide top and bottom by 5} \\
&= \mathbf{\frac{5}{18}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/08-real-analysis/03-series-and-convergence-tests-1|Series and Convergence Tests 1]].

</details>

### (b) Choose the test
<!-- q: open id="704ecd8e" marks="8" -->

Test each series, and name the test you use: (i) $\displaystyle\sum_{n=1}^\infty\left(\frac{n}{2n + 5}\right)^n$, (ii) $\displaystyle\sum_{n=1}^\infty\frac{\sqrt n}{n^2 + 1}$, (iii) $\displaystyle\sum_{n=1}^\infty\frac{(-1)^n n}{n + 2}$. (8 marks)

<details><summary>Solution</summary>

**(i) Root test**, because the whole term is to the power $n$ (1 mark).

$$\begin{aligned}
\sqrt[n]{a_n} &= \frac{n}{2n + 5} &&\text{divide top and bottom by } n \\
&= \frac{1}{2 + \frac5n} &&\text{let } n \to \infty \\
&\to \mathbf{\frac12}
\end{aligned}$$

$\dfrac12 < 1$, so it **converges** (2 marks).

**(ii) Comparison test.** Taking the 1 away makes the bottom smaller, so the fraction gets bigger:

$$0 < \frac{\sqrt n}{n^2 + 1} < \frac{\sqrt n}{n^2} = \frac{1}{n^{3/2}}$$

This earns (2 marks). $\sum\dfrac{1}{n^{3/2}}$ is a p-series with $p = \dfrac32 > 1$, which converges. Ours is smaller, so it **converges** (1 mark).

**(iii) Divergence test.** $\dfrac{n}{n + 2}$ goes to 1, so the terms jump between numbers near $-1$ and near 1. They don't go to 0 (1 mark). So it **diverges** (1 mark).

**Revise:** [[mathematics/06-calculus/08-real-analysis/03-series-and-convergence-tests-1|Series and Convergence Tests 1]], [[mathematics/06-calculus/08-real-analysis/04-series-and-convergence-tests-2|Series and Convergence Tests 2]].

</details>

### (c) Find the mistake
<!-- q: open id="8770d924" marks="3" -->

A student writes: "$\dfrac{1}{\sqrt n}$ goes to 0 as $n$ grows, so $\displaystyle\sum_{n=1}^\infty\frac{1}{\sqrt n}$ converges." What is wrong, and what is the right answer? (3 marks)

<details><summary>Solution</summary>

The divergence test only works one way. If the terms **don't** go to 0, the series diverges. If they **do** go to 0, the test says nothing (1 mark). The harmonic series is the famous example (1 mark).

$\sum\dfrac{1}{\sqrt n}$ is a p-series with $p = \dfrac12$. That isn't more than 1, so it **diverges** (1 mark).

**Revise:** [[mathematics/06-calculus/08-real-analysis/03-series-and-convergence-tests-1|Series and Convergence Tests 1]].

</details>

## Question 6

### (a) Even powers
<!-- q: open id="fbc896d3" marks="6" -->

Find the interval of convergence of $\displaystyle\sum_{n=0}^\infty\frac{(-1)^n x^{2n}}{(n + 1)4^n}$. (6 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
\left|\frac{a_{n+1}}{a_n}\right| &= \left|\frac{x^{2n+2}}{(n + 2)4^{n+1}} \times \frac{(n + 1)4^n}{x^{2n}}\right| &&\text{cancel } x^{2n} \text{ and } 4^n \\
&= \frac{x^2}{4} \times \frac{n + 1}{n + 2} &&\text{let } n \to \infty \\
&\to \frac{x^2}{4}
\end{aligned}$$

This earns (2 marks). It converges when $\dfrac{x^2}{4} < 1$, so $x^2 < 4$, which is $|x| < 2$. So $\mathbf{R = 2}$ (1 mark).

At **both** ends, $x^2 = 4$, so $x^{2n} = 4^n$, and the series is $\sum\dfrac{(-1)^n}{n + 1}$ (1 mark). The signs change, and $\dfrac{1}{n + 1}$ decreases to 0, so it converges (1 mark).

The interval is $\mathbf{[-2, 2]}$ (1 mark).

![A number line with centre 0 and a thick bar from −2 to 2. Both ends are filled in.](../../mathematics/images/geg115-m3-interval.svg)

**Revise:** [[mathematics/06-calculus/08-real-analysis/05-power-series-1|Power Series 1]].

</details>

### (b) Differentiate, then use it
<!-- q: open id="22606a3f" marks="5" -->

Start from $\dfrac{1}{1 - x} = 1 + x + x^2 + x^3 + \cdots$ for $|x| < 1$. (i) Show that $\displaystyle\sum_{n=1}^\infty nx^n = \frac{x}{(1 - x)^2}$. (ii) Add up $\dfrac15 + \dfrac{2}{25} + \dfrac{3}{125} + \dfrac{4}{625} + \cdots$ (5 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\frac{1}{1 - x} &= 1 + x + x^2 + x^3 + \cdots &&\text{differentiate both sides} \\
\frac{1}{(1 - x)^2} &= 1 + 2x + 3x^2 + \cdots &&\text{multiply both sides by } x \\
\frac{x}{(1 - x)^2} &= x + 2x^2 + 3x^3 + \cdots
\end{aligned}$$

The right side is $\sum nx^n$ (3 marks).

**(ii)** This is $\sum nx^n$ with $x = \dfrac15$, which is inside the interval.

$$\begin{aligned}
\sum_{n=1}^\infty nx^n &= \frac{x}{(1 - x)^2} &&\text{put } x = \tfrac15 \text{ in} \\
&= \frac{\frac15}{\left(\frac45\right)^2} &&\text{square the bottom} \\
&= \frac15 \div \frac{16}{25} &&\text{turn it over and multiply} \\
&= \frac15 \times \frac{25}{16} &&\text{multiply} \\
&= \mathbf{\frac{5}{16}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/08-real-analysis/06-power-series-2|Power Series 2]].

</details>

### (c) An area from a series
<!-- q: open id="60dc073c" marks="4" -->

Use the first two terms of a power series to estimate $\displaystyle\int_0^{0.2}\frac{1}{1 - x^3}\,dx$. (4 marks)

<details><summary>Solution</summary>

Put $x^3$ in place of $x$ in the geometric series: $\dfrac{1}{1 - x^3} = 1 + x^3 + x^6 + \cdots$ for $|x| < 1$ (1 mark).

$$\begin{aligned}
\int_0^{0.2}\frac{1}{1 - x^3}\,dx &= \int_0^{0.2}(1 + x^3 + \cdots)\,dx &&\text{integrate each term} \\
&= \left[x + \frac{x^4}{4} + \cdots\right]_0^{0.2} &&\text{put the limits in} \\
&\approx 0.2 + \frac{0.0016}{4} &&\text{divide, then add} \\
&= \mathbf{0.2004}
\end{aligned}$$

This earns (3 marks). The next term is $\dfrac{0.2^7}{7} = 0.0000018$, so all four figures are right.

**Revise:** [[mathematics/06-calculus/08-real-analysis/06-power-series-2|Power Series 2]].

</details>

## About this mock exam

We hold no past paper for GEG 115, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Between them, its six questions touch every topic in the course outline. Every number is checked, and every picture drawn, by `scripts/diagrams/geg115_mocks.py`.
