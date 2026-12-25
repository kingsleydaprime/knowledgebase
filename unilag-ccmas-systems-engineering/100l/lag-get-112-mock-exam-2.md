---
id: bdff6034-4cfb-4559-8335-59759a938f94
kind: exam
minutes: 120
choose: 4
---

# LAG-GET 112 Mock Exam 2

Like Mock 1, this one covers all of LAG-GET 112: counting, probability, Bayes' theorem, random variables, the main distributions, sampling, graphs of data, principal components and Excel. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Plate numbers
<!-- q: open id="24b0d746" marks="4" -->

A plate number has 3 letters followed by 3 digits, such as ABC 123. Letters and digits may repeat. How many plate numbers are possible? How many are possible if no letter and no digit may repeat? (4 marks)

<details><summary>Solution</summary>

**With repeats.** There are 26 choices for each letter and 10 for each digit. Multiply them all:

$$26 \times 26 \times 26 \times 10 \times 10 \times 10 = \mathbf{17{,}576{,}000}$$

This earns (2 marks).

**Without repeats.** Each time you use one, there is one fewer left:

$$26 \times 25 \times 24 \times 10 \times 9 \times 8 = 15{,}600 \times 720 = \mathbf{11{,}232{,}000}$$

This earns (2 marks).

**Revise:** [[mathematics/02-discrete-math/06-combinatorics-and-counting|Combinatorics and Counting]].

</details>

### (b) A photograph
<!-- q: open id="9a69ac80" marks="5" -->

Five friends stand in a line for a photograph. In how many ways can they stand if two of them, Ada and Bola, (i) must be next to each other, (ii) must **not** be next to each other? (5 marks)

<details><summary>Solution</summary>

**(i)** Tie Ada and Bola together and treat them as one person. Now there are 4 "people" to arrange: $4! = 24$ ways (1 mark). Inside the pair, they can stand as Ada–Bola or Bola–Ada, which is $2! = 2$ ways (1 mark).

$$4! \times 2! = 24 \times 2 = \mathbf{48}$$

This earns (1 mark).

**(ii)** All the ways together are $5! = 120$ (1 mark). Take away the ones where they are together:

$$120 - 48 = \mathbf{72}$$

This earns (1 mark).

**Revise:** [[mathematics/02-discrete-math/06-combinatorics-and-counting|Combinatorics and Counting]].

</details>

### (c) Two dice
<!-- q: open id="e034b7e7" marks="6" -->

Two fair dice are thrown. Find the probability that (i) the total is 7, (ii) at least one of them shows a 6, (iii) the total is 10 or more. (6 marks)

<details><summary>Solution</summary>

Each die has 6 faces, so there are $6 \times 6 = 36$ equally likely results.

![A 6 by 6 grid of the totals of two dice. The six 7s on the diagonal are marked, and so are the six results with a total of 10 or more](../../mathematics/images/lag112-m2-dice.svg)

**(i)** The pairs are (1, 6), (2, 5), (3, 4), (4, 3), (5, 2) and (6, 1). There are 6 of them (1 mark). So $P = \frac{6}{36} = \mathbf{\frac16}$ (1 mark).

**(ii)** Go through the opposite, "no 6 at all". Each die has 5 faces that aren't 6, so $P(\text{no 6}) = \frac56 \times \frac56 = \frac{25}{36}$ (1 mark). Then $1 - \frac{25}{36} = \mathbf{\frac{11}{36}}$ (1 mark).

**(iii)** A total of 10 comes in 3 ways, 11 in 2 ways and 12 in 1 way. That is 6 ways (1 mark). So $P = \frac{6}{36} = \mathbf{\frac16}$ (1 mark).

**Revise:** [[mathematics/05-probability-statistics/03-probability/01-probability|Probability]].

</details>

## Question 2

In a town, 1% of the people have a certain disease. A test is positive for 95% of the people who have it. It is also positive, by mistake, for 10% of the people who don't have it.

### (a) A positive test
<!-- q: open id="9ba92332" marks="8" -->

A person picked at random tests positive. Find the probability that they really have the disease. (8 marks)

<details><summary>Solution</summary>

Let $D$ be "has the disease" and $+$ be "the test is positive".

**What we know:** $P(D) = 0.01$, so $P(\text{not } D) = 0.99$. Also $P(+ \mid D) = 0.95$ and $P(+ \mid \text{not } D) = 0.10$ (2 marks).

**The chance of any positive test:**

$$\begin{aligned}
P(+) &= P(+ \mid D)P(D) + P(+ \mid \text{not } D)P(\text{not } D) &&\text{put the values in} \\
&= 0.95 \times 0.01 + 0.10 \times 0.99 &&\text{multiply} \\
&= 0.0095 + 0.099 &&\text{add} \\
&= 0.1085
\end{aligned}$$

This earns (3 marks).

**Bayes' theorem:**

$$\begin{aligned}
P(D \mid +) &= \frac{P(+ \mid D)\,P(D)}{P(+)} &&\text{put the values in} \\
&= \frac{0.0095}{0.1085} &&\text{divide} \\
&= \mathbf{0.0876}
\end{aligned}$$

This earns (3 marks). So it is about 9 in 100.

**Revise:** [[machine-learning/04-probability-and-statistics/03-bayes-theorem|Bayes' Theorem]].

</details>

### (b) Why so small?
<!-- q: open id="0f84ece5" marks="4" -->

The test finds 95% of the sick people, yet a positive result means only about a 9% chance of being sick. Explain why, by imagining 10,000 people. (4 marks)

<details><summary>Solution</summary>

Out of 10,000 people, 100 are sick and 9,900 are healthy (1 mark). The test is positive for 95 of the sick people, and by mistake for 10% of the healthy ones, which is 990 (1 mark). So 1,085 people get a positive result, and only 95 of them are sick (1 mark).

The disease is rare, so there are far more healthy people. A small mistake on a big crowd gives more false alarms than there are sick people (1 mark).

**Revise:** [[machine-learning/04-probability-and-statistics/03-bayes-theorem|Bayes' Theorem]].

</details>

### (c) A second test
<!-- q: open id="a5f4768a" marks="3" -->

The person with the positive result takes the test again, and we use 0.0876 as the new starting probability. Assume that the two tests are independent. Find the probability that they have the disease if the second test is also positive. (3 marks)

<details><summary>Solution</summary>

The answer from the first test becomes the starting point, or **prior**, for the second one. So $P(D) = 0.0876$ and $P(\text{not } D) = 0.9124$ (1 mark).

$$\begin{aligned}
P(D \mid +) &= \frac{0.95 \times 0.0876}{0.95 \times 0.0876 + 0.10 \times 0.9124} &&\text{multiply} \\
&= \frac{0.08322}{0.08322 + 0.09124} &&\text{add the bottom} \\
&= \frac{0.08322}{0.17446} &&\text{divide} \\
&= \mathbf{0.477}
\end{aligned}$$

This earns (2 marks). Two positives moved it from 1% to about 48%.

**Revise:** [[machine-learning/04-probability-and-statistics/03-bayes-theorem|Bayes' Theorem]].

</details>

## Question 3

### (a) A game of dice
<!-- q: open id="d5065674" marks="8" -->

You throw a fair die. If it shows 6, you win ₦600. If it shows 5, you win ₦300. For anything else, you lose ₦150. Let $X$ be the money you gain. Write down the distribution of $X$, and find its mean and standard deviation. Would you play this game many times? (8 marks)

<details><summary>Solution</summary>

**The distribution.** The faces 1, 2, 3 and 4 all lose, so losing has probability $\frac46$:

| $x$ (₦) | 600 | 300 | −150 |
|---|---|---|---|
| $P(X = x)$ | $\frac16$ | $\frac16$ | $\frac46$ |

This earns (2 marks).

**The mean:**

$$\begin{aligned}
E[X] &= \sum x\,P(X = x) &&\text{put the values in} \\
&= 600\left(\tfrac16\right) + 300\left(\tfrac16\right) - 150\left(\tfrac46\right) &&\text{multiply} \\
&= 100 + 50 - 100 &&\text{add and subtract} \\
&= \mathbf{50}
\end{aligned}$$

This earns (2 marks).

**The standard deviation:**

$$\begin{aligned}
E[X^2] &= 360000\left(\tfrac16\right) + 90000\left(\tfrac16\right) + 22500\left(\tfrac46\right) &&\text{multiply} \\
&= 60000 + 15000 + 15000 &&\text{add} \\
&= 90000
\end{aligned}$$

This earns (1 mark).

$$\operatorname{Var}(X) = E[X^2] - (E[X])^2 = 90000 - 50^2 = 87500$$

This earns (1 mark). The standard deviation is $\sqrt{87500} = \mathbf{₦295.80}$ (1 mark).

**Would you play?** Over many games you gain about ₦50 a game, so yes. But the standard deviation is large, so a short run can still lose you money (1 mark).

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Distributions]].

</details>

### (b) A continuous variable
<!-- q: open id="2d1f63f1" marks="7" -->

A bus comes at a random time $X$, in hours, with density $f(x) = kx$ for $0 \le x \le 2$, and 0 everywhere else. Draw the density, find $k$, and find $P(X < 1)$. You may use the area of a triangle in place of integration. (7 marks)

<details><summary>Solution</summary>

$f(x) = kx$ is a straight line that starts at 0 and reaches the height $2k$ at $x = 2$. So the density is a triangle (1 mark).

**The whole area under a density is 1** (1 mark).

$$\begin{aligned}
\tfrac12 \times \text{base} \times \text{height} &= 1 &&\text{put the values in} \\
\tfrac12 \times 2 \times 2k &= 1 &&\text{multiply} \\
2k &= 1 &&\text{divide both sides by 2} \\
k &= \mathbf{\tfrac12}
\end{aligned}$$

This earns (2 marks).

**$P(X < 1)$ is the area from 0 to 1.** That is a smaller triangle, with base 1 and height $f(1) = \frac12$ (1 mark).

$$P(X < 1) = \tfrac12 \times 1 \times \tfrac12 = \mathbf{\tfrac14}$$

This earns (1 mark).

![The density f(x) = x/2, a triangle from 0 to 2 with height 1 at x = 2. The part from 0 to 1 is shaded and has area 0.25](../../mathematics/images/lag112-m2-density.svg)

The drawing earns (1 mark). The bus is more likely to come late: only a quarter of the area is in the first hour.

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Distributions]].

</details>

## Question 4

### (a) Trying until it works
<!-- q: open id="c2a4c33e" marks="5" -->

A generator starts with probability 0.25 each time you pull the rope, and each pull is independent. Find the probability that it first starts on the **third** pull. How many pulls do you expect to need? (5 marks)

<details><summary>Solution</summary>

We are waiting for the **first success**, so this is **geometric** with $p = 0.25$ (1 mark).

To start on the third pull, it must fail, fail, and then start:

$$\begin{aligned}
P(X = 3) &= (1 - p)^2\,p &&\text{put the values in} \\
&= 0.75^2 \times 0.25 &&\text{square} \\
&= 0.5625 \times 0.25 &&\text{multiply} \\
&= \mathbf{0.1406}
\end{aligned}$$

This earns (3 marks). On average you need $E[X] = \dfrac{1}{p} = \dfrac{1}{0.25} = \mathbf{4}$ pulls (1 mark).

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Distributions]].

</details>

### (b) Bad bulbs
<!-- q: open id="7cced184" marks="6" -->

In a big batch, 1% of the bulbs are bad. A box holds 200 bulbs. Use the Poisson distribution to find the probability that a box has (i) no bad bulb, (ii) two or more bad bulbs. Take $e^{-2} = 0.1353$. Why is Poisson allowed here, when this is really a binomial problem? (6 marks)

<details><summary>Solution</summary>

The average number of bad bulbs in a box is $\lambda = np = 200 \times 0.01 = 2$ (1 mark).

**(i)** $P(X = 0) = \dfrac{2^0 e^{-2}}{0!} = e^{-2} = \mathbf{0.1353}$ (1 mark).

**(ii)** $P(X = 1) = \dfrac{2^1 e^{-2}}{1!} = 2 \times 0.1353 = 0.2706$ (1 mark).

$$\begin{aligned}
P(X \ge 2) &= 1 - P(X = 0) - P(X = 1) &&\text{put the values in} \\
&= 1 - 0.1353 - 0.2706 &&\text{subtract} \\
&= \mathbf{0.5941}
\end{aligned}$$

This earns (2 marks).

**Why it is allowed:** there are many tries (200), and each one has a very small chance (0.01). In that case the binomial and the Poisson with $\lambda = np$ give almost the same answers, and Poisson is less work (1 mark).

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Distributions]].

</details>

### (c) Name the distribution
<!-- q: open id="bcb175c1" marks="4" -->

Name the distribution that fits each story: (i) the number of heads in 20 throws of a coin, (ii) the number of messages you get in an hour, (iii) the number of times you play a lottery until you first win, (iv) the heights of thousands of adult women. (4 marks)

<details><summary>Solution</summary>

1. **Binomial:** a fixed number of tries, 20, and we count the successes (1 mark).
2. **Poisson:** we count events that come at an average rate, with no fixed number of tries (1 mark).
3. **Geometric:** we count the tries until the first success (1 mark).
4. **Normal:** a height is a measurement that comes from many small effects added together, so the values make a bell shape (1 mark).

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Distributions]].

</details>

## Question 5

The ages of 40 people at a clinic are:

| Age | 0–10 | 10–20 | 20–40 | 40–50 |
|---|---|---|---|---|
| Number of people | 5 | 12 | 16 | 7 |

### (a) A histogram with unequal classes
<!-- q: sketch id="41227f5f" marks="7" -->

Draw a histogram of the ages. Show how you found the height of each bar. Which class is the busiest for its width? (7 marks)

<details><summary>Solution</summary>

The class 20–40 is twice as wide as the others, so the height must be the **frequency density** (1 mark):

$$\text{frequency density} = \frac{\text{frequency}}{\text{class width}}$$

| Age | Frequency | Width | Density |
|---|---|---|---|
| 0–10 | 5 | 10 | 0.5 |
| 10–20 | 12 | 10 | **1.2** |
| 20–40 | 16 | 20 | 0.8 |
| 40–50 | 7 | 10 | 0.7 |

This earns (2 marks).

![A histogram with bars of height 0.5 for 0 to 10, 1.2 for 10 to 20, 0.8 for 20 to 40 and 0.7 for 40 to 50. The bars touch](../../mathematics/images/lag112-m2-hist.svg)

The drawing earns (3 marks). The busiest class for its width is $\mathbf{10\text{–}20}$. The class 20–40 has more people only because it is wider (1 mark).

**What to check in your drawing:**

- The bars touch each other.
- The bar for 20–40 is twice as wide as the others.
- The upright axis says "frequency density", and the heights are 0.5, 1.2, 0.8 and 0.7.

**Revise:** [[mathematics/05-probability-statistics/01-descriptive-statistics/01-descriptive-statistics|Descriptive Statistics]].

</details>

### (b) Estimate the mean
<!-- q: open id="b0054955" marks="3" -->

Estimate the mean age. Why is it only an estimate? (3 marks)

<details><summary>Solution</summary>

Pretend that everyone in a class is at its middle: 5, 15, 30 and 45.

$$\begin{aligned}
\bar{x} &\approx \frac{\sum f m}{\sum f} &&\text{put the values in} \\
&= \frac{5(5) + 12(15) + 16(30) + 7(45)}{40} &&\text{multiply} \\
&= \frac{25 + 180 + 480 + 315}{40} &&\text{add} \\
&= \frac{1000}{40} &&\text{divide} \\
&= \mathbf{25}
\end{aligned}$$

This earns (2 marks). It is an estimate because the table hides the real ages. We guessed that they sit at the middle of each class (1 mark).

**Revise:** [[mathematics/05-probability-statistics/01-descriptive-statistics/01-descriptive-statistics|Descriptive Statistics]].

</details>

### (c) How big a sample?
<!-- q: open id="497c65f5" marks="5" -->

The daily sales of a kiosk have a standard deviation of ₦4,000. You take a random sample of $n$ days and find the average. (i) Find the standard error of the average for $n = 64$. (ii) How many days do you need to cut that standard error in half? (iii) What does the central limit theorem say about the shape of the averages? (5 marks)

<details><summary>Solution</summary>

**(i)**

$$\text{SE} = \frac{\sigma}{\sqrt{n}} = \frac{4000}{\sqrt{64}} = \frac{4000}{8} = \mathbf{₦500}$$

This earns (1 mark).

**(ii)** We want ₦250.

$$\begin{aligned}
\frac{4000}{\sqrt{n}} &= 250 &&\text{multiply both sides by } \sqrt{n} \\
4000 &= 250\sqrt{n} &&\text{divide both sides by 250} \\
16 &= \sqrt{n} &&\text{square both sides} \\
n &= \mathbf{256}
\end{aligned}$$

This earns (2 marks). That is **four times** as many days, just to cut the error in half (1 mark).

**(iii)** When $n$ is big, the averages follow a shape close to the **normal** bell curve, even if the daily sales themselves don't (1 mark).

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/01-inference|Inference]].

</details>

## Question 6

### (a) PCA from the data
<!-- q: open id="a9755586" marks="9" -->

Three points are $(1, 1)$, $(2, 3)$ and $(3, 2)$. Centre the data, find the covariance matrix (divide by $n - 1$), and find the share of the total variance carried by the first principal component. For a matrix $\begin{pmatrix}a & b\\ b & a\end{pmatrix}$, you may use the eigenvalues $a + b$ and $a - b$. (9 marks)

<details><summary>Solution</summary>

**Centre it.** The mean of the first numbers is $\frac{1 + 2 + 3}{3} = 2$. The mean of the second numbers is $\frac{1 + 3 + 2}{3} = 2$ (1 mark). Take the means away: $(-1, -1)$, $(0, 1)$, $(1, 0)$ (1 mark).

**The variances and the covariance,** with $n - 1 = 2$:

- $\operatorname{var}(x) = \dfrac{(-1)^2 + 0^2 + 1^2}{2} = \dfrac{2}{2} = 1$ (1 mark).
- $\operatorname{var}(y) = \dfrac{(-1)^2 + 1^2 + 0^2}{2} = \dfrac{2}{2} = 1$ (1 mark).
- $\operatorname{cov}(x, y) = \dfrac{(-1)(-1) + (0)(1) + (1)(0)}{2} = \dfrac12 = 0.5$ (1 mark).

$$C = \begin{pmatrix}\mathbf{1} & \mathbf{0.5}\\ \mathbf{0.5} & \mathbf{1}\end{pmatrix}$$

This earns (1 mark).

**The eigenvalues** are $1 + 0.5 = \mathbf{1.5}$ and $1 - 0.5 = \mathbf{0.5}$ (2 marks). The first component carries $\dfrac{1.5}{1.5 + 0.5} = \dfrac{1.5}{2} = \mathbf{75\%}$ of the variance (1 mark).

**Revise:** [[machine-learning/06-classical-ml/30-dimensionality-reduction-pca|Principal Component Analysis]].

</details>

### (b) What will Excel show?
<!-- q: open id="c7d88b0a" marks="6" -->

A sheet holds 6, 9, 15, 9 and 11 in the cells `A1` to `A5`. Say what Excel shows for each formula:

1. `=SUM(A1:A5)/5`
2. `=MEDIAN(A1:A5)`
3. `=COUNTIF(A1:A5,">9")`
4. `=IF(A3>=15,"Big","Small")`
5. `=A1+A2*2`

Then cell `B1` holds `=A1*$A$5`. Give the formula that you get when you copy it to `B3`. (6 marks)

<details><summary>Solution</summary>

1. The total is 50, and $50 \div 5 = \mathbf{10}$ (1 mark).
2. In order: 6, 9, **9**, 11, 15. The middle one is $\mathbf{9}$ (1 mark).
3. Only 15 and 11 are more than 9, so $\mathbf{2}$ (1 mark).
4. `A3` is 15, and 15 is greater than or equal to 15, so **Big** (1 mark).
5. Multiplying goes first: $9 \times 2 = 18$, then $6 + 18 = \mathbf{24}$ (1 mark).

In `B3`, the formula is `=A3*$A$5`. `A1` moved down two rows, and `$A$5` stayed (1 mark).

**Revise:** [[excel/02-cells-formulas-and-references|Cells, Formulas and References]], [[excel/03-everyday-functions|Everyday Functions]].

</details>

## About this mock exam

We hold no past paper for LAG-GET 112, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Between them, its six questions touch every topic in the course content. Every number is checked, and every picture drawn, by `scripts/diagrams/lagget112_mocks.py`.
