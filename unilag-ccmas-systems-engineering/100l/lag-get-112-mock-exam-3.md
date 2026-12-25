---
id: c5179d26-e44c-4191-a83c-947e7ce2269c
kind: exam
minutes: 120
choose: 4
---

# LAG-GET 112 Mock Exam 3

This last mock covers all of LAG-GET 112: counting, probability, Bayes' theorem, random variables, the main distributions, sampling, graphs of data, principal components and Excel. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Four-digit numbers
<!-- q: open id="7aeff6ad" marks="5" -->

Using the digits 1, 2, 3, 4, 5 and 6, with no digit repeated, how many four-digit numbers can you make? How many of them are even? (5 marks)

<details><summary>Solution</summary>

**All of them.** The order matters, since 1234 and 4321 are different numbers. So this is a permutation of 4 from 6:

$$\begin{aligned}
P(n, k) &= \frac{n!}{(n - k)!} &&\text{put } n = 6 \text{ and } k = 4 \\
&= \frac{6!}{2!} &&\text{cancel } 2! \\
&= 6 \times 5 \times 4 \times 3 &&\text{multiply} \\
&= \mathbf{360}
\end{aligned}$$

This earns (2 marks).

**The even ones.** An even number ends in 2, 4 or 6, so fill the **last** place first: 3 choices (1 mark). Then 5, 4 and 3 digits are left for the other places (1 mark).

$$3 \times 5 \times 4 \times 3 = \mathbf{180}$$

This earns (1 mark). It is half of them, which makes sense: half of the six digits are even.

**Revise:** [[mathematics/02-discrete-math/06-combinatorics-and-counting|Combinatorics and Counting]].

</details>

### (b) Football and basketball
<!-- q: open id="08cac5a2" marks="4" -->

In a class of 40 students, 25 play football, 18 play basketball and 8 play both. How many play neither? (4 marks)

<details><summary>Solution</summary>

If you add 25 and 18, the 8 who play both are counted twice. So take them away once:

$$\begin{aligned}
|F \cup B| &= |F| + |B| - |F \cap B| &&\text{put the values in} \\
&= 25 + 18 - 8 &&\text{add and subtract} \\
&= 35
\end{aligned}$$

This earns (3 marks). So $40 - 35 = \mathbf{5}$ play neither (1 mark).

**Revise:** [[mathematics/02-discrete-math/06-combinatorics-and-counting|Combinatorics and Counting]].

</details>

### (c) Two balls from a bag
<!-- q: open id="425f45ba" marks="6" -->

A bag has 5 red balls and 3 blue ones. Two balls are taken out, one after the other, and the first is **not** put back. Find the probability that (i) both are red, (ii) there is one of each colour. (6 marks)

<details><summary>Solution</summary>

**(i)** For the first ball, 5 of the 8 are red. After taking a red one, 4 of the 7 left are red (1 mark).

$$\begin{aligned}
P(\text{both red}) &= P(R_1) \times P(R_2 \mid R_1) &&\text{put the values in} \\
&= \frac58 \times \frac47 &&\text{multiply} \\
&= \frac{20}{56} = \mathbf{\frac{5}{14}} \approx 0.357
\end{aligned}$$

This earns (2 marks).

**(ii)** It can be red then blue, **or** blue then red (1 mark).

$$\begin{aligned}
P &= \frac58 \times \frac37 + \frac38 \times \frac57 &&\text{multiply} \\
&= \frac{15}{56} + \frac{15}{56} &&\text{add} \\
&= \frac{30}{56} = \mathbf{\frac{15}{28}} \approx 0.536
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/05-probability-statistics/03-probability/01-probability|Probability]].

</details>

## Question 2

### (a) Three suppliers
<!-- q: open id="be77c22f" marks="9" -->

A shop buys phone chargers from three suppliers. X supplies 50%, Y supplies 30% and Z supplies 20%. The bad ones are 1% of X's, 2% of Y's and 5% of Z's. A customer returns a bad charger. Find the probability that it came from Z. Which supplier is the most likely, and which should the shop talk to? (9 marks)

<details><summary>Solution</summary>

Multiply along each path:

| Supplier | Share | Bad rate | Share × bad rate |
|---|---|---|---|
| X | 0.50 | 0.01 | 0.005 |
| Y | 0.30 | 0.02 | 0.006 |
| Z | 0.20 | 0.05 | 0.010 |

This earns (3 marks). Add them for the chance that any charger is bad: $0.005 + 0.006 + 0.010 = 0.021$ (2 marks).

$$\begin{aligned}
P(Z \mid \text{bad}) &= \frac{P(\text{bad} \mid Z)\,P(Z)}{P(\text{bad})} &&\text{put the values in} \\
&= \frac{0.010}{0.021} &&\text{divide} \\
&= \mathbf{0.476}
\end{aligned}$$

This earns (3 marks). The others are $\frac{0.005}{0.021} = 0.238$ for X and $\frac{0.006}{0.021} = 0.286$ for Y. So **Z is the most likely**, even though it supplies the fewest chargers. The shop should talk to **Z** (1 mark).

**Revise:** [[machine-learning/04-probability-and-statistics/03-bayes-theorem|Bayes' Theorem]].

</details>

### (b) Spam in a table
<!-- q: open id="cc27cc6f" marks="6" -->

Out of 200 emails, this many contain the word "free":

| | Contains "free" | Does not | Total |
|---|---|---|---|
| Spam | 45 | 15 | 60 |
| Not spam | 5 | 135 | 140 |
| Total | 50 | 150 | 200 |

Find $P(\text{spam})$ and $P(\text{spam} \mid \text{"free"})$. Are being spam and containing "free" independent? Check that Bayes' theorem gives the same second answer. (6 marks)

<details><summary>Solution</summary>

$P(\text{spam}) = \dfrac{60}{200} = \mathbf{0.3}$ (1 mark).

If you already know that the email contains "free", you only look at that column: $P(\text{spam} \mid \text{"free"}) = \dfrac{45}{50} = \mathbf{0.9}$ (1 mark).

**Not independent** (1 mark). Knowing about the word changed the probability from 0.3 to 0.9 (1 mark).

**With Bayes' theorem:** $P(\text{"free"} \mid \text{spam}) = \dfrac{45}{60} = 0.75$ and $P(\text{"free"}) = \dfrac{50}{200} = 0.25$ (1 mark).

$$\frac{0.75 \times 0.3}{0.25} = \frac{0.225}{0.25} = \mathbf{0.9}$$

It is the same ✓ (1 mark).

**Revise:** [[machine-learning/04-probability-and-statistics/03-bayes-theorem|Bayes' Theorem]].

</details>

## Question 3

A fair coin is thrown 3 times. Let $X$ be the number of heads.

### (a) The distribution of heads
<!-- q: sketch id="b95100d5" marks="6" -->

Write down the distribution of $X$, and draw it as a bar graph. (6 marks)

<details><summary>Solution</summary>

There are $2 \times 2 \times 2 = 8$ equally likely results: TTT, HTT, THT, TTH, HHT, HTH, THH and HHH (1 mark). Count the heads in each one:

| $x$ | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| $P(X = x)$ | $\frac18$ | $\frac38$ | $\frac38$ | $\frac18$ |

This earns (2 marks). They add up to $\frac88 = 1$ ✓ (1 mark).

![A bar graph of the number of heads in 3 throws: 1/8 at 0, 3/8 at 1, 3/8 at 2 and 1/8 at 3](../../mathematics/images/lag112-m3-heads.svg)

The drawing earns (2 marks).

**What to check in your drawing:**

- There are four separate bars, at 0, 1, 2 and 3.
- The two in the middle are three times as tall as the ones at the ends.
- The upright axis is labelled as probability.

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Distributions]].

</details>

### (b) Mean and variance
<!-- q: open id="81e76bc6" marks="5" -->

Find $E[X]$ and $\operatorname{Var}(X)$ from the distribution. Check both of them with the binomial formulas. (5 marks)

<details><summary>Solution</summary>

$$E[X] = 0\left(\tfrac18\right) + 1\left(\tfrac38\right) + 2\left(\tfrac38\right) + 3\left(\tfrac18\right) = \frac{0 + 3 + 6 + 3}{8} = \frac{12}{8} = \mathbf{1.5}$$

This earns (1 mark).

$$E[X^2] = 0\left(\tfrac18\right) + 1\left(\tfrac38\right) + 4\left(\tfrac38\right) + 9\left(\tfrac18\right) = \frac{0 + 3 + 12 + 9}{8} = \frac{24}{8} = 3$$

This earns (1 mark).

$$\operatorname{Var}(X) = E[X^2] - (E[X])^2 = 3 - 1.5^2 = 3 - 2.25 = \mathbf{0.75}$$

This earns (1 mark).

**Check:** this is binomial with $n = 3$ and $p = 0.5$. The mean is $np = 3 \times 0.5 = 1.5$ ✓ (1 mark). The variance is $np(1 - p) = 3 \times 0.5 \times 0.5 = 0.75$ ✓ (1 mark).

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Distributions]].

</details>

### (c) Two people throw
<!-- q: open id="9c75f971" marks="4" -->

Ada throws the coin 3 times and Bola throws another coin 3 times. Let $T$ be the total number of heads. Find $E[T]$ and $\operatorname{Var}(T)$. Which of the two rules that you used needs the throws to be independent? (4 marks)

<details><summary>Solution</summary>

- $E[T] = 1.5 + 1.5 = \mathbf{3}$ (1 mark).
- $\operatorname{Var}(T) = 0.75 + 0.75 = \mathbf{1.5}$ (1 mark).

Means **always** add, independent or not (1 mark). **Variances** add only when the two are independent. Here they are, because Bola's coin doesn't know what Ada's did (1 mark).

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Distributions]].

</details>

## Question 4

### (a) Late buses
<!-- q: open id="457ec31c" marks="7" -->

A bus is late with probability 0.1 each day, and each day is independent. Over 10 days, find the probability that it is late on at most one day. Find the mean and the variance of the number of late days. Take $0.9^{10} = 0.3487$ and $0.9^9 = 0.3874$. (7 marks)

<details><summary>Solution</summary>

This is binomial with $n = 10$ and $p = 0.1$ (1 mark). "At most one" means 0 or 1.

$$P(X = 0) = (0.9)^{10} = 0.3487$$

This earns (1 mark).

$$P(X = 1) = \binom{10}{1}(0.1)^1(0.9)^9 = 10 \times 0.1 \times 0.3874 = 0.3874$$

This earns (2 marks).

$$P(X \le 1) = 0.3487 + 0.3874 = \mathbf{0.7361}$$

This earns (1 mark). The mean is $np = 10 \times 0.1 = \mathbf{1}$ day (1 mark). The variance is $np(1 - p) = 10 \times 0.1 \times 0.9 = \mathbf{0.9}$ (1 mark).

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Distributions]].

</details>

### (b) Exam scores
<!-- q: open id="0bc10775" marks="8" -->

The scores of 500 students are normally distributed, with mean 60 and standard deviation 12. (i) About how many students scored more than 78? (ii) The top 2.28% get a prize. What score do you need for one? You may use $\Phi(1.5) = 0.9332$ and $\Phi(2.0) = 0.9772$. (8 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
z &= \frac{x - \mu}{\sigma} &&\text{put the values in} \\
&= \frac{78 - 60}{12} &&\text{subtract, then divide} \\
&= 1.5
\end{aligned}$$

This earns (1 mark). "More than" is $1 - \Phi(1.5) = 1 - 0.9332 = 0.0668$ (2 marks). Out of 500 students, that is $500 \times 0.0668 = 33.4$, so **about 33 students** (1 mark).

**(ii)** If 2.28% are above the score, then $1 - 0.0228 = 0.9772$ are below it (1 mark). From the table, $z = 2$ (1 mark). Now go backwards:

$$\begin{aligned}
z &= \frac{x - \mu}{\sigma} &&\text{put the values in} \\
2 &= \frac{x - 60}{12} &&\text{multiply both sides by 12} \\
24 &= x - 60 &&\text{add 60 to both sides} \\
x &= \mathbf{84}
\end{aligned}$$

This earns (2 marks).

![A bell curve with mean 60 and standard deviation 12. The area above 78, 0.0668, is shaded, and the smaller area above 84, 0.0228, is shaded darker](../../mathematics/images/lag112-m3-normal.svg)

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Distributions]].

</details>

## Question 5

### (a) A scatter plot
<!-- q: sketch id="bb0a18d7" marks="5" -->

Six second-hand cars have these ages and prices:

| Age (years) | 1 | 2 | 4 | 5 | 7 | 9 |
|---|---|---|---|---|---|---|
| Price (₦ million) | 12 | 10 | 8 | 7 | 4 | 3 |

Draw a scatter plot, and describe the relationship in one sentence. (5 marks)

<details><summary>Solution</summary>

![A scatter plot of price against age for six cars, falling from (1, 12) to (9, 3)](../../mathematics/images/lag112-m3-scatter.svg)

The axes with labels earn (1 mark), and the six points earn (2 marks).

The points **fall** from left to right, so this is a **negative** relationship (1 mark). In words: the older the car, the lower its price (1 mark).

**What to check in your drawing:**

- Age is on one axis and price on the other, both with units.
- There are six points, and they are **not** joined up.
- They go down from left to right.

**Revise:** [[mathematics/05-probability-statistics/01-descriptive-statistics/01-descriptive-statistics|Descriptive Statistics]].

</details>

### (b) Which graph?
<!-- q: open id="5c965bbb" marks="4" -->

Say whether you would use a bar chart or a histogram for each of these, and why: (i) the number of students in each faculty, (ii) the weights of 200 babies. Give one difference in how the two graphs are drawn. (4 marks)

<details><summary>Solution</summary>

(i) A **bar chart**. Faculties are names, or categories, with no number scale between them (1 mark).

(ii) A **histogram**. Weight is measured on a continuous scale, so you group the babies into classes, such as 2.5 to 3.0 kg (1 mark).

**The difference:** in a bar chart, the bars have gaps between them. In a histogram they touch, because one class starts where the last one stops (1 mark). Also, in a histogram it is the **area** of a bar that shows the frequency, not just its height (1 mark).

**Revise:** [[mathematics/05-probability-statistics/01-descriptive-statistics/01-descriptive-statistics|Descriptive Statistics]].

</details>

### (c) Bags of cement
<!-- q: open id="6aeea1eb" marks="6" -->

A machine fills bags with a mean of 50 kg and a standard deviation of 1.2 kg. An inspector weighs a random sample of 36 bags. Find the probability that their average is below 49.7 kg. We were not told that the weights are normal. Why can we still use the normal table? You may use $\Phi(1.5) = 0.9332$. (6 marks)

<details><summary>Solution</summary>

**The standard error:**

$$\begin{aligned}
\text{SE} &= \frac{\sigma}{\sqrt{n}} &&\text{put the values in} \\
&= \frac{1.2}{\sqrt{36}} &&\text{take the root, then divide} \\
&= 0.2
\end{aligned}$$

This earns (2 marks).

$$z = \frac{49.7 - 50}{0.2} = \frac{-0.3}{0.2} = -1.5$$

This earns (1 mark). The curve is the same on both sides, so $\Phi(-1.5) = 1 - 0.9332 = \mathbf{0.0668}$ (1 mark).

**Why it is allowed:** the **central limit theorem** says that the **averages** of big samples are close to normal, whatever the shape of the single weights (1 mark). A sample of 36 is usually big enough (1 mark).

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/01-inference|Inference]].

</details>

## Question 6

### (a) How many components?
<!-- q: open id="7b3b5206" marks="5" -->

A dataset with four features has the eigenvalues 5, 3, 1.5 and 0.5. How many principal components must you keep to hold on to at least 90% of the variance? Show the running total. (5 marks)

<details><summary>Solution</summary>

The total variance is $5 + 3 + 1.5 + 0.5 = 10$ (1 mark). Keep adding, starting from the biggest:

| Components kept | Variance kept | Share |
|---|---|---|
| 1 | 5 | 50% |
| 2 | 8 | 80% |
| 3 | 9.5 | **95%** |
| 4 | 10 | 100% |

This earns (3 marks). Two are not enough, and three pass 90%. So keep $\mathbf{3}$ (1 mark).

**Revise:** [[machine-learning/06-classical-ml/30-dimensionality-reduction-pca|Principal Component Analysis]].

</details>

### (b) Project a point
<!-- q: open id="fe7ae77f" marks="4" -->

After centring, a point is $(3, 1)$. The first principal component is the direction $u = \dfrac{1}{\sqrt2}(1, 1)$. Find the score of the point on it. What does "projecting" do to the data? (4 marks)

<details><summary>Solution</summary>

The score is the dot product: multiply the matching numbers, then add.

$$\begin{aligned}
\text{score} &= (3, 1) \cdot \frac{1}{\sqrt2}(1, 1) &&\text{multiply matching numbers and add} \\
&= \frac{3 + 1}{\sqrt2} &&\text{add} \\
&= \frac{4}{\sqrt2} &&\text{divide} \\
&= \mathbf{2.828}
\end{aligned}$$

This earns (3 marks). Projecting drops each point straight onto the line of the component. Two numbers become one, which is how far along the line the point is (1 mark).

**Revise:** [[machine-learning/06-classical-ml/30-dimensionality-reduction-pca|Principal Component Analysis]].

</details>

### (c) Probability in Excel
<!-- q: open id="42279067" marks="6" -->

Write one Excel formula for each question. Then say what `TRUE` or `FALSE` does in your second formula.

1. The number of ways to choose 3 students from 12.
2. The probability of **at most** 2 sixes in 10 throws of a fair die.
3. The probability that a normal value with mean 60 and standard deviation 12 is **more than** 78.
4. The sample standard deviation of the numbers in `B2` to `B31`. (6 marks)

<details><summary>Solution</summary>

1. `=COMBIN(12,3)`, which gives 220 (1 mark).
2. `=BINOM.DIST(2,10,1/6,TRUE)`, which gives 0.7752 (1 mark).
3. `=1-NORM.DIST(78,60,12,TRUE)`, which gives 0.0668 (2 marks). The function only gives "less than", so take it away from 1.
4. `=STDEV.S(B2:B31)` (1 mark).

`TRUE` adds up everything from 0 to 2, which is "at most 2". `FALSE` would give only the chance of **exactly** 2 (1 mark).

**Revise:** [[excel/03-everyday-functions|Everyday Functions]].

</details>

## About this mock exam

We hold no past paper for LAG-GET 112, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Between them, its six questions touch every topic in the course content. Every number is checked, and every picture drawn, by `scripts/diagrams/lagget112_mocks.py`.
