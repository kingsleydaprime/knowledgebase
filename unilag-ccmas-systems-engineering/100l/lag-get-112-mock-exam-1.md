---
id: 5ca9fda1-0545-4166-82db-beeb01140f47
kind: exam
minutes: 120
choose: 4
---

# LAG-GET 112 Mock Exam 1

This mock covers all of LAG-GET 112: counting, probability, Bayes' theorem, random variables, the main distributions, sampling, graphs of data, principal components and Excel. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Letters of LAGOS
<!-- q: open id="adc5bf3b" marks="4" -->

In how many ways can the letters of the word LAGOS be arranged in a line? How many of these start with a vowel? (4 marks)

<details><summary>Solution</summary>

**All the arrangements.** All five letters are different. There are 5 choices for the first place, 4 for the second, and so on.

$$5! = 5 \times 4 \times 3 \times 2 \times 1 = \mathbf{120}$$

This earns (2 marks).

**Starting with a vowel.** The vowels are A and O, so there are 2 choices for the first place (1 mark). The other 4 letters can follow in $4! = 24$ ways.

$$2 \times 4! = 2 \times 24 = \mathbf{48}$$

This earns (1 mark).

**Revise:** [[mathematics/02-discrete-math/06-combinatorics-and-counting|Combinatorics and Counting]].

</details>

### (b) A committee
<!-- q: open id="32a6eec2" marks="5" -->

A committee of 4 is picked at random from 6 men and 5 women. Find the probability that it has exactly 2 women. (5 marks)

<details><summary>Solution</summary>

In a committee, the order doesn't matter, so use combinations: $\displaystyle\binom{n}{k} = \frac{n!}{k!(n - k)!}$.

- **Pick 2 of the 5 women:** $\binom{5}{2} = \frac{5 \times 4}{2 \times 1} = 10$ ways (1 mark).
- **Pick the other 2 from the 6 men:** $\binom{6}{2} = \frac{6 \times 5}{2 \times 1} = 15$ ways (1 mark).
- **Do both:** "and" means multiply, so $10 \times 15 = 150$ ways (1 mark).
- **All possible committees:** $\binom{11}{4} = \frac{11 \times 10 \times 9 \times 8}{4 \times 3 \times 2 \times 1} = 330$ (1 mark).

$$P = \frac{\text{ways we want}}{\text{all the ways}} = \frac{150}{330} = \frac{5}{11} \approx \mathbf{0.4545}$$

This earns (1 mark).

**Revise:** [[mathematics/02-discrete-math/06-combinatorics-and-counting|Combinatorics and Counting]], [[mathematics/05-probability-statistics/03-probability/01-probability|Probability]].

</details>

### (c) Two events
<!-- q: open id="1112b3a4" marks="6" -->

For two events, $P(A) = 0.5$, $P(B) = 0.4$ and $P(A \cap B) = 0.2$. Find $P(A \cup B)$ and $P(A \mid B)$. Are $A$ and $B$ independent? Are they mutually exclusive? (6 marks)

<details><summary>Solution</summary>

**$A$ or $B$:** add them, then take away the overlap, because it was counted twice.

$$\begin{aligned}
P(A \cup B) &= P(A) + P(B) - P(A \cap B) &&\text{put the values in} \\
&= 0.5 + 0.4 - 0.2 &&\text{add and subtract} \\
&= \mathbf{0.7}
\end{aligned}$$

This earns (2 marks).

**$A$, given that $B$ has happened:**

$$\begin{aligned}
P(A \mid B) &= \frac{P(A \cap B)}{P(B)} &&\text{put the values in} \\
&= \frac{0.2}{0.4} &&\text{divide} \\
&= \mathbf{0.5}
\end{aligned}$$

This earns (2 marks).

**Independent?** Knowing that $B$ happened left the chance of $A$ at 0.5, the same as before. So **yes, they are independent** (1 mark).

**Mutually exclusive?** That would mean they can't both happen. But $P(A \cap B) = 0.2$, which is not 0. So **no** (1 mark).

**Revise:** [[mathematics/05-probability-statistics/03-probability/01-probability|Probability]].

</details>

## Question 2

A factory has two machines. Machine A makes 60% of the bottles, and 2% of its bottles leak. Machine B makes the other 40%, and 5% of its bottles leak.

### (a) Draw the tree
<!-- q: sketch id="68efd048" marks="4" -->

Draw a probability tree for the machine and whether the bottle leaks. Write the probability at the end of each path. (4 marks)

<details><summary>Solution</summary>

The first pair of branches is the machine, and the second pair is what happens after it. Multiply along each path.

![A probability tree. Machine A, 0.6, splits into leaks 0.02, giving 0.012, and fine 0.98, giving 0.588. Machine B, 0.4, splits into leaks 0.05, giving 0.020, and fine 0.95, giving 0.380](../../mathematics/images/lag112-m1-tree.svg)

**What to check in your drawing:**

- The first branches are 0.6 and 0.4 (1 mark).
- The second branches are 0.02 and 0.98 for A, and 0.05 and 0.95 for B (1 mark).
- The ends are 0.012, 0.588, 0.020 and 0.380 (1 mark).
- The four ends add up to 1 (1 mark).

**Revise:** [[machine-learning/04-probability-and-statistics/03-bayes-theorem|Bayes' Theorem]], [[mathematics/05-probability-statistics/03-probability/01-probability|Probability]].

</details>

### (b) Which machine?
<!-- q: open id="e7abd2b1" marks="7" -->

A bottle is picked at random, and it leaks. Find the probability that machine B made it. (7 marks)

<details><summary>Solution</summary>

**First, the chance that any bottle leaks.** It can happen through A **or** through B, so add the two paths:

$$\begin{aligned}
P(L) &= P(A)P(L \mid A) + P(B)P(L \mid B) &&\text{put the values in} \\
&= 0.6 \times 0.02 + 0.4 \times 0.05 &&\text{multiply} \\
&= 0.012 + 0.020 &&\text{add} \\
&= 0.032
\end{aligned}$$

The formula earns (1 mark), and the answer earns (2 marks).

**Then turn it round with Bayes' theorem:**

$$\begin{aligned}
P(B \mid L) &= \frac{P(L \mid B)\,P(B)}{P(L)} &&\text{put the values in} \\
&= \frac{0.05 \times 0.4}{0.032} &&\text{multiply the top} \\
&= \frac{0.020}{0.032} &&\text{divide} \\
&= \mathbf{0.625}
\end{aligned}$$

The formula earns (1 mark), putting the values in earns (2 marks), and the answer earns (1 mark).

**Revise:** [[machine-learning/04-probability-and-statistics/03-bayes-theorem|Bayes' Theorem]].

</details>

### (c) Say it with real bottles
<!-- q: open id="03b3c829" marks="4" -->

Explain the answer 0.625 to someone who hates formulas, by imagining 1,000 bottles. Why is it bigger than 40%? (4 marks)

<details><summary>Solution</summary>

Out of 1,000 bottles, A makes 600 and B makes 400 (1 mark). From A, 2% of 600 is 12 leaking bottles. From B, 5% of 400 is 20 (1 mark). So 32 bottles leak, and 20 of them came from B: $\frac{20}{32} = 0.625$ (1 mark).

B makes only 40% of the bottles, but its bottles leak more often. So once you know that a bottle leaks, B becomes the bigger suspect (1 mark).

**Revise:** [[machine-learning/04-probability-and-statistics/03-bayes-theorem|Bayes' Theorem]].

</details>

## Question 3

The number of phone calls $X$ that a small shop gets in an hour has this distribution, where $k$ is a missing number:

| $x$ | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| $P(X = x)$ | 0.1 | 0.3 | $k$ | 0.2 |

### (a) Find the missing number
<!-- q: open id="03c93d89" marks="3" -->

Find $k$, and then find $P(X \ge 2)$. (3 marks)

<details><summary>Solution</summary>

Something must happen, so all the probabilities add up to 1 (1 mark).

$$\begin{aligned}
0.1 + 0.3 + k + 0.2 &= 1 &&\text{add the numbers} \\
0.6 + k &= 1 &&\text{subtract 0.6 from both sides} \\
k &= \mathbf{0.4}
\end{aligned}$$

This earns (1 mark). "2 or more" is 2 or 3, so $P(X \ge 2) = 0.4 + 0.2 = \mathbf{0.6}$ (1 mark).

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Distributions]].

</details>

### (b) The expected value
<!-- q: open id="bb4d830f" marks="3" -->

Use $k = 0.4$ to find $E[X]$, and say what it means. (3 marks)

<details><summary>Solution</summary>

Multiply each value by its probability, and add:

$$\begin{aligned}
E[X] &= \sum x\,P(X = x) &&\text{put the values in} \\
&= 0(0.1) + 1(0.3) + 2(0.4) + 3(0.2) &&\text{multiply} \\
&= 0 + 0.3 + 0.8 + 0.6 &&\text{add} \\
&= \mathbf{1.7}
\end{aligned}$$

This earns (2 marks). It means that over many hours, the shop gets **1.7 calls an hour on average**. No single hour has 1.7 calls (1 mark).

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Distributions]].

</details>

### (c) Variance and standard deviation
<!-- q: open id="03f749f5" marks="5" -->

Use $k = 0.4$ and $E[X] = 1.7$ to find the variance and the standard deviation of $X$. (5 marks)

<details><summary>Solution</summary>

**First, $E[X^2]$.** Square each value before you multiply by its probability:

$$\begin{aligned}
E[X^2] &= \sum x^2\,P(X = x) &&\text{put the values in} \\
&= 0(0.1) + 1(0.3) + 4(0.4) + 9(0.2) &&\text{multiply} \\
&= 0 + 0.3 + 1.6 + 1.8 &&\text{add} \\
&= 3.7
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\operatorname{Var}(X) &= E[X^2] - (E[X])^2 &&\text{put the values in} \\
&= 3.7 - 1.7^2 &&\text{square} \\
&= 3.7 - 2.89 &&\text{subtract} \\
&= \mathbf{0.81}
\end{aligned}$$

This earns (2 marks). The standard deviation is $\sqrt{0.81} = \mathbf{0.9}$ calls (1 mark).

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Distributions]].

</details>

### (d) Discrete or continuous?
<!-- q: open id="0b81d519" marks="4" -->

Say whether each of these is a discrete or a continuous random variable, with a reason: (i) the number of calls in an hour, (ii) the length of a call. For the second one, what is the probability that a call lasts **exactly** 2 minutes? (4 marks)

<details><summary>Solution</summary>

(i) **Discrete.** You count calls: 0, 1, 2, 3. There is nothing between 1 and 2 (1 mark).

(ii) **Continuous.** You measure time, and it can be any value: 2 minutes, 2.1 minutes, 2.137 minutes (1 mark).

The probability of **exactly** 2 minutes is **0** (1 mark). There are endlessly many possible lengths, so no single one has any probability. Only a stretch, such as "between 1.9 and 2.1 minutes", has some. It is the area under the curve over that stretch (1 mark).

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Distributions]].

</details>

## Question 4

### (a) Seeds in a farm
<!-- q: open id="b32e50a5" marks="6" -->

A seed grows with probability 0.2. A farmer plants 5 seeds, and each one grows or fails on its own. Find the probability that (i) exactly 2 grow, (ii) at least one grows. (6 marks)

<details><summary>Solution</summary>

There is a fixed number of tries, and each one is a success or a failure, so this is **binomial** with $n = 5$ and $p = 0.2$ (1 mark).

**(i)**

$$\begin{aligned}
P(X = k) &= \binom{n}{k}p^k(1 - p)^{n - k} &&\text{put the values in} \\
P(X = 2) &= \binom{5}{2}(0.2)^2(0.8)^3 &&\text{work out each part} \\
&= 10 \times 0.04 \times 0.512 &&\text{multiply} \\
&= \mathbf{0.2048}
\end{aligned}$$

This earns (3 marks).

**(ii)** "At least one" is everything except "none" (1 mark).

$$\begin{aligned}
P(X \ge 1) &= 1 - P(X = 0) &&\text{put the values in} \\
&= 1 - (0.8)^5 &&\text{work out the power} \\
&= 1 - 0.32768 &&\text{subtract} \\
&= \mathbf{0.6723}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Distributions]].

</details>

### (b) Cars at a toll gate
<!-- q: open id="da4e6f0c" marks="4" -->

Cars reach a toll gate at an average of 3 a minute, at random. Find the probability that exactly 2 cars come in the next minute. Take $e^{-3} = 0.0498$. (4 marks)

<details><summary>Solution</summary>

We are counting things that happen at a steady average rate, so this is **Poisson** with $\lambda = 3$ (1 mark).

$$\begin{aligned}
P(X = k) &= \frac{\lambda^k e^{-\lambda}}{k!} &&\text{put the values in} \\
P(X = 2) &= \frac{3^2 \times 0.0498}{2!} &&\text{work out the top and the bottom} \\
&= \frac{0.4482}{2} &&\text{divide} \\
&= \mathbf{0.2241}
\end{aligned}$$

The formula earns (1 mark), and the working earns (2 marks). With the full value of $e^{-3}$ it is 0.2240, and both are accepted.

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Distributions]].

</details>

### (c) Bags of rice
<!-- q: open id="d399f4f4" marks="5" -->

Bags of rice have a normal distribution of weights, with mean 50 kg and standard deviation 2 kg. Find the probability that a bag weighs (i) less than 53 kg, (ii) between 48 kg and 52 kg. You may use $\Phi(1.0) = 0.8413$ and $\Phi(1.5) = 0.9332$. (5 marks)

<details><summary>Solution</summary>

Change each weight to a $z$-score. It says how many standard deviations you are from the mean.

**(i)**

$$\begin{aligned}
z &= \frac{x - \mu}{\sigma} &&\text{put the values in} \\
&= \frac{53 - 50}{2} &&\text{subtract, then divide} \\
&= 1.5
\end{aligned}$$

This earns (1 mark). So $P(X < 53) = \Phi(1.5) = \mathbf{0.9332}$ (1 mark).

**(ii)** 48 is $z = -1$ and 52 is $z = 1$ (1 mark). The curve is the same on both sides, so $\Phi(-1) = 1 - 0.8413 = 0.1587$ (1 mark).

$$P(48 < X < 52) = 0.8413 - 0.1587 = \mathbf{0.6826}$$

This earns (1 mark).

![Two bell curves with mean 50 and standard deviation 2. The first is shaded below 53, an area of 0.9332. The second is shaded between 48 and 52, an area of 0.6826](../../mathematics/images/lag112-m1-normal.svg)

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Distributions]].

</details>

## Question 5

### (a) Stem and leaf
<!-- q: sketch id="c216ef16" marks="6" -->

These are the scores of 15 students: 34, 41, 47, 52, 38, 45, 56, 63, 41, 50, 49, 58, 36, 44, 61. Draw a stem-and-leaf plot, and use it to find the median and the mode. (6 marks)

<details><summary>Solution</summary>

![A stem-and-leaf plot. Stem 3 has leaves 4, 6, 8. Stem 4 has 1, 1, 4, 5, 7, 9. Stem 5 has 0, 2, 6, 8. Stem 6 has 1, 3. The eighth leaf, 47, is circled](../../mathematics/images/lag112-m1-stem.svg)

The right stems and leaves, in order, earn (3 marks). The key earns (1 mark).

There are 15 values, so the median is the 8th. Count along the leaves: 34, 36, 38, 41, 41, 44, 45, **47**. The median is $\mathbf{47}$ (1 mark). The only score that comes twice is $\mathbf{41}$, so that is the mode (1 mark).

**What to check in your drawing:**

- The stems 3, 4, 5 and 6 go down the side.
- The leaves in each row go from small to big, and 41 is there twice.
- There is a key, such as "4 | 7 means 47".

**Revise:** [[mathematics/05-probability-statistics/01-descriptive-statistics/01-descriptive-statistics|Descriptive Statistics]].

</details>

### (b) The boss's salary
<!-- q: open id="a7c764f5" marks="4" -->

Seven workers earn these amounts a month, in thousands of naira: 60, 65, 70, 75, 80, 90, 400. Find the mean and the median. Which one describes a usual worker better, and why? (4 marks)

<details><summary>Solution</summary>

**Mean:** $\dfrac{60 + 65 + 70 + 75 + 80 + 90 + 400}{7} = \dfrac{840}{7} = 120$, so **₦120,000** (1 mark).

**Median:** they are already in order, and the 4th of the 7 is 75, so **₦75,000** (1 mark).

The **median** is better (1 mark). Six of the seven earn less than the mean. One big salary, 400, pulled the mean up, but it didn't move the median at all (1 mark).

**Revise:** [[mathematics/05-probability-statistics/01-descriptive-statistics/01-descriptive-statistics|Descriptive Statistics]].

</details>

### (c) The average of a sample
<!-- q: open id="9095d235" marks="5" -->

The time that customers spend at a bank has mean 20 minutes and standard deviation 6 minutes. A random sample of 36 customers is taken. Find the probability that their **average** time is more than 22 minutes. You may use $\Phi(2.0) = 0.9772$. (5 marks)

<details><summary>Solution</summary>

By the **central limit theorem**, the average of a big sample is close to normal, whatever the shape of the original times (1 mark). Its mean is still 20, but its standard deviation is smaller. This is called the standard error:

$$\begin{aligned}
\text{SE} &= \frac{\sigma}{\sqrt{n}} &&\text{put the values in} \\
&= \frac{6}{\sqrt{36}} &&\text{take the root, then divide} \\
&= 1
\end{aligned}$$

This earns (2 marks).

$$z = \frac{22 - 20}{1} = 2$$

This earns (1 mark). "More than" is what is left after "less than": $1 - 0.9772 = \mathbf{0.0228}$ (1 mark).

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/01-inference|Inference]].

</details>

## Question 6

### (a) Principal components
<!-- q: open id="a3fd0549" marks="8" -->

Two features of a dataset have the covariance matrix $C = \begin{pmatrix}4 & 2\\ 2 & 4\end{pmatrix}$. Show that $(1, 1)$ and $(1, -1)$ are eigenvectors of $C$, and find their eigenvalues. What share of the total variance does the first principal component carry? What would you do with this answer? (8 marks)

<details><summary>Solution</summary>

An eigenvector is a direction that the matrix only stretches and never turns. So multiply, and see if you get the same direction back.

$$\begin{pmatrix}4 & 2\\ 2 & 4\end{pmatrix}\begin{pmatrix}1\\ 1\end{pmatrix} = \begin{pmatrix}4 + 2\\ 2 + 4\end{pmatrix} = \begin{pmatrix}6\\ 6\end{pmatrix} = 6\begin{pmatrix}1\\ 1\end{pmatrix}$$

So $(1, 1)$ is an eigenvector, with eigenvalue $\mathbf{6}$ (2 marks).

$$\begin{pmatrix}4 & 2\\ 2 & 4\end{pmatrix}\begin{pmatrix}1\\ -1\end{pmatrix} = \begin{pmatrix}4 - 2\\ 2 - 4\end{pmatrix} = \begin{pmatrix}2\\ -2\end{pmatrix} = 2\begin{pmatrix}1\\ -1\end{pmatrix}$$

So $(1, -1)$ is an eigenvector, with eigenvalue $\mathbf{2}$ (2 marks).

The bigger eigenvalue is the first principal component, so it is the direction $(1, 1)$ (1 mark). Its share is

$$\frac{6}{6 + 2} = \frac{6}{8} = \mathbf{75\%}$$

This earns (2 marks). You could keep only this one direction in place of two features, and still keep 75% of the spread (1 mark).

![Points stretched along the direction (1, 1), with a long arrow for PC 1, eigenvalue 6, and a short arrow at right angles for PC 2, eigenvalue 2](../../mathematics/images/lag112-m1-pca.svg)

**Revise:** [[machine-learning/06-classical-ml/30-dimensionality-reduction-pca|Principal Component Analysis]].

</details>

### (b) A shop in Excel
<!-- q: open id="05f15da3" marks="7" -->

A shopkeeper has this sheet. The tax rate is in cell `F1`.

| | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| **1** | Item | Price | Number | Cost | Tax | 0.075 |
| **2** | Cement | 2500 | 4 | | | |
| **3** | Paint | 1200 | 10 | | | |
| **4** | Nails | 800 | 5 | | | |
| **5** | Tiles | 4000 | 3 | | | |

Write the formula for: (i) the cost in `D2`, (ii) the tax in `E2`, so that it can be copied down to `E5`, (iii) the total of all four costs, (iv) how many costs are more than 10,000. For (ii), say why your formula needs the `$` sign. Then give the answers that Excel shows for (iii) and (iv). (7 marks)

<details><summary>Solution</summary>

1. `=B2*C2` (1 mark).
2. `=D2*$F$1` (2 marks). Without the `$`, copying down would change `F1` to `F2`, `F3` and `F4`. Those cells are empty, so the tax would be 0. The `$` keeps it at `F1` (1 mark).
3. `=SUM(D2:D5)` (1 mark).
4. `=COUNTIF(D2:D5,">10000")` (1 mark).

The costs are 10,000, 12,000, 4,000 and 12,000. So (iii) shows **38000**, and (iv) shows **2**. The 10,000 isn't counted, because it is not **more than** 10,000 (1 mark).

**Revise:** [[excel/02-cells-formulas-and-references|Cells, Formulas and References]], [[excel/03-everyday-functions|Everyday Functions]].

</details>

## About this mock exam

We hold no past paper for LAG-GET 112, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Between them, its six questions touch every topic in the course content. Every number is checked, and every picture drawn, by `scripts/diagrams/lagget112_mocks.py`.
