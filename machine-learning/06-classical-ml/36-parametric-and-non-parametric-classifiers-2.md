---
id: 437cd6e3-d672-4d5d-930a-2dfb02b63cb1
---

# Parametric and Non-Parametric Classifiers 2: A Gaussian Against a Parzen Window

Fitting a bell curve and counting nearby points can give different answers on the same data.

## Before you start
<!-- bite: 52aab220-a3ed-4e7b-b8a7-4a6a80589555 -->

Read [[machine-learning/06-classical-ml/35-parametric-and-non-parametric-classifiers-1|Parametric and Non-Parametric Classifiers 1]] first. It helps to know the normal distribution from [[machine-learning/04-probability-and-statistics/index|Probability and Statistics]].

After this lesson you will be able to:

1. fit a Gaussian to a class (mean and variance) and work out its density step by step;
2. estimate a density with a Parzen window of any width, by hand;
3. show with an example how a wrong shape assumption makes a parametric classifier fail.

## What this lesson compares
<!-- bite: 56ffa4df-1e4f-4f50-ab6d-185d9c6dc6dd -->

Parametric and Non-Parametric Classifiers 1 gave the definitions. Here they meet on one small dataset. A parametric classifier fits a Gaussian to each class; a non-parametric one counts the training points near the new example. On this data they give different answers.

Next: the Gaussian, then the Parzen window, then why they disagree.

## Parametric in action: fit a Gaussian
<!-- bite: 3a42dc17-046c-4fa5-8e79-92b75602b5a7 -->

Here's a one-feature problem. Class A has values 1, 2, 2, 9, 10. Class B has 5, 5, 6, 6, 7. A new example has value **7.5**. Which class?

A parametric classifier assumes each class is a Gaussian (bell curve) and estimates two parameters per class:

**Class A.** Mean = (1 + 2 + 2 + 9 + 10) / 5 = **4.8**. Variance = the average squared distance from the mean = (3.8² + 2.8² + 2.8² + 4.2² + 5.2²) / 5 = 74.8 / 5 = **14.96**.

**Class B.** Mean = (5 + 5 + 6 + 6 + 7) / 5 = **5.8**. Variance = (0.8² + 0.8² + 0.2² + 0.2² + 1.2²) / 5 = 2.8 / 5 = **0.56**.

## The Gaussian's verdict
<!-- bite: 2c962c7f-e4c2-4bc1-96f4-6746d6476989 -->

The Gaussian density, stated in words first: it's highest at the mean, and falls away the further you go, faster when the variance is small.

$$p(x) = \frac{1}{\sqrt{2\pi\sigma^2}} \, e^{-(x-\mu)^2 / 2\sigma^2}$$

where $\mu$ is the mean and $\sigma^2$ the variance. Put in $x = 7.5$:

1. Class A ($\mu = 4.8$, $\sigma^2 = 14.96$): $p \approx 0.081$.
2. Class B ($\mu = 5.8$, $\sigma^2 = 0.56$): $p \approx 0.040$.

Class A's density is higher, so the parametric classifier says **A**.

Now look at the data again. The nearest A value to 7.5 is 9, which is 1.5 away. The nearest B value is 7, only 0.5 away. Does "A" look right to you?

## Seeing the Gaussian's verdict
<!-- bite: 66eadd5e-a17f-450f-9790-b5c4d29b412d -->

![The Gaussian's verdict at x = 7.5. Class A's points, 1, 2, 2, 9 and 10, give a wide bell with mean 4.8 and variance 14.96; class B's points, 5, 5, 6, 6 and 7, a narrow one with mean 5.8 and variance 0.56. At 7.5 the A curve is 0.081 high and the B curve 0.040, so the parametric classifier says A, even though the nearest point, 7, is a B](../images/sweep-pnp-gaussian-verdict.svg)

Each class's fitted bell, with its training points as dots. At 7.5 the wide A curve (0.081) stands above the narrow B curve (0.040), so the verdict is A, though the nearest point, 7, is a B.

## Non-parametric in action: a Parzen window
<!-- bite: 0cc01e2d-1ceb-4e4a-bed0-629fe7307b0e -->

A **Parzen window** estimate makes no assumption about shape. To estimate the density at $x$, put a window of fixed width around $x$, count the training points of each class inside it, and divide by (number of points × window width).

Use a window from 6.5 to 8.5 (1 either side of 7.5, so width 2):

1. Class A: no points inside (A's points are 1, 2, 2, 9, 10). Density = 0 / (5 × 2) = **0**.
2. Class B: one point inside, the 7. Density = 1 / (5 × 2) = **0.1**.

The Parzen window says **B**. So does KNN with $k = 3$: the three nearest points to 7.5 are 7, 6 and 6, all class B.

## Why they disagree
<!-- bite: 365ba4f3-9c67-4744-9f50-5629f8fb54ac -->

Here's the picture:

![One feature from 0 to 11. Class A points at 1, 2, 2, 9 and 10 sit in two clumps; class B points at 5, 5, 6, 6 and 7 sit in one. The Gaussian fitted to A is a wide hump centred on 4.8, covering the empty middle; the Gaussian fitted to B is a narrow peak at 5.8. At the new point 7.5 the wide A curve is higher, but the only nearby data point, 7, is B.](../images/pr-parametric-vs-parzen.svg)

Class A isn't one bell. It's two clumps, one at 1–2 and one at 9–10, with *nothing* in between. A single Gaussian can't represent that, so it draws one wide hump right across the empty middle, and claims A is fairly likely at 7.5, where A has no data at all. That's exactly the disadvantage from Pattern Recognition 2: performance drops when the assumptions about the distribution are wrong.

The Parzen window and KNN look only at the points actually near 7.5, so they get it right.

## Worked example 2: the densities, step by step
<!-- bite: 6118d055-8f31-4957-9f62-1d7dfc012831 -->

The verdict gave $p \approx 0.081$ for A and $p \approx 0.040$ for B. Here is where they come from, one step at a time, at $x = 7.5$:

| Step | Class A ($\mu = 4.8$, $\sigma^2 = 14.96$) | Class B ($\mu = 5.8$, $\sigma^2 = 0.56$) |
|---|---|---|
| $(x - \mu)^2$ | $2.7^2 = 7.29$ | $1.7^2 = 2.89$ |
| divide by $2\sigma^2$ | $\frac{7.29}{29.92} = 0.2436$ | $\frac{2.89}{1.12} = 2.580$ |
| $e^{-\text{that}}$ | $e^{-0.2436} = 0.784$ | $e^{-2.580} = 0.0758$ |
| $\frac{1}{\sqrt{2\pi\sigma^2}}$ | $\frac{1}{\sqrt{94.0}} = 0.1031$ | $\frac{1}{\sqrt{3.519}} = 0.533$ |
| multiply | $0.1031 \times 0.784 = 0.0808$ | $0.533 \times 0.0758 = 0.0404$ |

B's front factor is bigger (its bell is narrow, so it is tall), but 7.5 is $\frac{1.7}{\sqrt{0.56}} \approx 2.3$ standard deviations from B's mean, so the exponential crushes it. A's bell is wide, so 7.5 is still close to its middle.

## Seeing example 2
<!-- bite: be940321-eb77-4edc-9860-76d27dde9727 -->

Each column is one step of the formula. The last column is the density.

![The Gaussian density at x = 7.5, step by step. Class A: squared gap 7.29, divided by 29.92 is 0.2436, e to the minus that is 0.784, times 0.1031 gives 0.0808. Class B: squared gap 2.89, divided by 1.12 is 2.580, e to the minus that is 0.0758, times 0.533 gives 0.0404.](../images/pnp1-ex2-densities.svg)

## Worked example 3: when the bell does fit
<!-- bite: 8986ff1c-3add-4063-9675-47a25f594312 -->

The Gaussian failed because class A was two clumps. Here each class really is one clump. Class C: 3, 4, 4, 5. Class D: 8, 9, 9, 10. A new value is $x = 6$.

**Fit.** C has mean 4 and variance $\frac{1 + 0 + 0 + 1}{4} = 0.5$. D has mean 9 and variance 0.5 too.

**Densities.** With $\sigma^2 = 0.5$, the front factor is $\frac{1}{\sqrt{2\pi \times 0.5}} = \frac{1}{\sqrt{\pi}} \approx 0.5642$ for both, and $2\sigma^2 = 1$:

$$
p_C(6) = 0.5642 \times e^{-(6 - 4)^2} = 0.5642 \times e^{-4} \approx 0.0103 \qquad p_D(6) = 0.5642 \times e^{-9} \approx 0.00007
$$

The Gaussian says **C**, and so does the data: the nearest point to 6 is 5, a C. When the shape assumption is right, the parametric model is right too, and it only had to store four numbers.

## Seeing example 3
<!-- bite: a0dcbfd5-7856-4fc7-8563-76c4b38d7796 -->

Two narrow bells, one per class, and the new value between them.

![Two Gaussians: class C at 3, 4, 4, 5 with mean 4, class D at 8, 9, 9, 10 with mean 9, both with variance 0.5. At x = 6 the C curve is about 0.0103 high and the D curve about 0.00007, so C.](../images/pnp1-ex3-bell-fits.svg)

## Worked example 4: the window width matters
<!-- bite: dcbd3e27-728e-42f9-8b1a-f1bd8c360d6f -->

Back to A = 1, 2, 2, 9, 10 and B = 5, 5, 6, 6, 7, at $x = 7.5$. A Parzen window has one setting, its width $h$, and it changes the answer.

| Width | Window | A inside | B inside | A density | B density | Verdict |
|---|---|---|---|---|---|---|
| 0.5 | 7.25 to 7.75 | 0 | 0 | 0 | 0 | no answer |
| 2 | 6.5 to 8.5 | 0 | 1 (the 7) | 0 | $\frac{1}{5 \times 2} = 0.1$ | B |
| 6 | 4.5 to 10.5 | 2 (9, 10) | 5 | $\frac{2}{5 \times 6} \approx 0.0667$ | $\frac{5}{5 \times 6} \approx 0.1667$ | B |

Too narrow, and the window is empty: no verdict at all. Wider, and more points count, so the estimate gets smoother. Make it wide enough and it blurs every clump together, which is the same mistake the single Gaussian made. The width is a hyperparameter you tune.

## Seeing example 4
<!-- bite: a86eec0a-f129-43b2-9389-c0451fc5c0fd -->

Three windows of different widths, all centred on 7.5.

![The points of A at 1, 2, 2, 9, 10 and B at 5, 5, 6, 6, 7 on a number line, with three windows around 7.5: width 0.5 holds no points, no answer; width 2 holds one B, density 0.1 against 0; width 6 holds two A and five B, densities 0.0667 against 0.1667.](../images/pnp1-ex4-window-width.svg)

## Terms used in this lesson
<!-- bite: 449788c8-54bf-46b7-99d6-1e5662e78513 -->

1. **Gaussian**: This is also known as the **normal distribution** or bell curve. It's described by two parameters, the mean and the variance.
2. **Variance ($\sigma^2$)**: This is the average squared distance of the values from their mean. It measures spread.
3. **Parzen window**: This is also known as **kernel density estimation** with a box-shaped kernel. It estimates density at a point by counting training points inside a fixed window around it.

## Common pitfalls and traps
<!-- bite: 61307a11-1858-46d9-95e4-aa2cb199047d -->

- **Thinking parametric is always worse.** When the assumed shape is right, parametric classifiers need far less data and are more reliable. They fail only when the shape is wrong.
- **Forgetting the window width.** A Parzen window that is too narrow can be empty and give no answer; one that is too wide blurs the clumps together.

## Check your understanding
<!-- bite: cf7bc5e8-9274-4276-83c0-ee60cff16117 -->

Try each one before you open the answer.

1. <!-- q: exact id="0894d622" answer="2.66667" sigfigs="3" accept="8/3" -->
   A class has the values 2, 4 and 6. A parametric classifier fits a Gaussian, using the average squared distance from the mean as the variance. What is the variance?

   <details><summary>Answer</summary>

   The mean is 4. The squared distances are 4, 0 and 4, which add to 8. Divided by 3 values: 8/3 ≈ 2.67.

   </details>

2. <!-- q: exact id="bc4a0e45" answer="0.25" accept="1/4" -->
   A class has six training values: 3, 4, 4, 8, 9, 10. Using a Parzen window from 3 to 5 (1 either side of 4, width 2), estimate the density at 4 as (points in window) / (number of points × width).

   <details><summary>Answer</summary>

   Points in [3, 5]: 3, 4 and 4, so 3 points. Density = 3 / (6 × 2) = 3/12 = 0.25.

   </details>

3. <!-- q: open id="b709fbd0" -->
   In this lesson's example, the Gaussian classifier labelled 7.5 as class A, while the Parzen window and KNN said class B. Explain why the Gaussian got it wrong.

   <details><summary>Answer</summary>

   Class A's data is in two separate clumps (1–2 and 9–10) with nothing in between, but a single Gaussian can only make one bell shape. It fits a wide hump centred on 4.8 that spreads right across the empty middle, so it gives A a fairly high density at 7.5 even though no A point is near there. The assumption about the shape of A's distribution was wrong. The non-parametric methods only look at the points actually near 7.5, where the closest is a B.

   </details>

## Check your understanding: worked problems
<!-- bite: 2b56b727-1b2b-4a54-98d2-223322973a4b -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="e5c3a719" answer="0.241971" sigfigs="3" -->
   A class is fitted with a Gaussian of mean 2 and variance 1. What is its density at $x = 3$?

   <details><summary>Answer</summary>

   About 0.242. $\frac{1}{\sqrt{2\pi}} \times e^{-(3 - 2)^2 / 2} = 0.3989 \times e^{-0.5} = 0.3989 \times 0.6065 \approx 0.242$.

   </details>

2. <!-- q: exact id="0d8b6f24" answer="0.398942" sigfigs="3" -->
   A class is fitted with a Gaussian of mean 2 and variance 1. What is its density at its own mean, $x = 2$?

   <details><summary>Answer</summary>

   About 0.399. At the mean the exponent is $e^0 = 1$, so the density is just the front factor $\frac{1}{\sqrt{2\pi}} \approx 0.399$, the top of the bell.

   </details>

3. <!-- q: exact id="7a1e9c50" answer="0.125" accept="1/8" -->
   A class has the training values 1, 3, 4 and 8. Using a Parzen window from 2 to 6 (width 4), what is the density estimate at $x = 4$?

   <details><summary>Answer</summary>

   0.125. Two points, 3 and 4, fall inside. Density $= \frac{2}{4 \times 4} = \frac{2}{16} = 0.125$.

   </details>

## Before moving on
<!-- bite: 89ac1471-5996-41ee-a04c-d38313a3c488 -->

You're done when you can fit a Gaussian and a Parzen window by hand, work a Gaussian density out step by step, and explain why they can disagree.

Recap: on the two-clump example, the Gaussian says A at 7.5 while the Parzen window and KNN correctly say B, because A isn't one bell. When each class really is one clump, the Gaussian is right too. The Parzen window's width changes its answer.

**Next:** [[machine-learning/06-classical-ml/37-parametric-and-non-parametric-classifiers-3|Parametric and Non-Parametric Classifiers 3]] covers the process of building and testing a supervised classifier, and the first measure for comparing classifiers, kappa.

## About this lesson
<!-- bite: 76516457-364c-4990-b6ad-f2bc93f1e505 -->

**Level:** intermediate. Lesson 36 of the classical ML section, part 2 of 4 on parametric and non-parametric classifiers. It covers a Gaussian fit and a Parzen window by hand, an example where they disagree, the densities worked step by step, a case where the Gaussian fits, and how the Parzen window width changes the answer. Split from the longer lesson on 2026-12-04, so each part fits one sitting.

**Source:** the course paper, Y. Kumar and G. Sahoo, *Analysis of Parametric & Non Parametric Classifiers for Classification Technique using WEKA*, International Journal of Information Technology and Computer Science, 2012, section I. The worked numbers are computed and asserted by `scripts/diagrams/ml_pattern_recognition.py` and, for examples 2–4, `scripts/diagrams/ml_more_examples_4.py`.
