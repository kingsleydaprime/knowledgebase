---
id: 7d2becbe-6623-43a7-a00e-0fcfaeda496f
---

# Naive Bayes 1: The Three Naive Bayes Classifiers

KNN used distance and decision trees used questions. But can a model decide with probability instead? That's naive Bayes.

## Before you start
<!-- bite: bd228c71-9f6e-4173-9efb-aad57e8b2d9c -->

You should know what a probability is and have met Bayes theorem, from [[machine-learning/04-probability-and-statistics/03-bayes-theorem|Conditional Probability & Bayes' Theorem]].

After this lesson you will be able to:

- say why naive Bayes models are so fast;
- choose between GaussianNB, BernoulliNB and MultinomialNB for a dataset;
- explain the "naive" assumption and its cost;
- classify an example by hand from yes/no features: score each class, pick the bigger, and turn the scores into a probability.

## What naive Bayes is
<!-- bite: e51bedca-eef1-44cb-86fa-d5cef5315d72 -->

Naive Bayes classifiers predict a class using probability. KNN used distance and decision trees used questions; naive Bayes looks at each feature on its own and collects simple statistics for each class.

Next: why naive Bayes is so fast, then its three kinds.

## Why naive Bayes is fast
<!-- bite: 9339db7f-12f7-435d-8484-06bf1ed76f23 -->

The reason that naive Bayes models are efficient is that they learn parameters by looking at each feature individually and collect simple per-class statistics from each feature.

## The three naive Bayes classifiers
<!-- bite: 7cbec1c3-99cd-498b-ad60-310dbb2b3cdd -->

There are three kinds of naive Bayes classifiers implemented in scikit-learn: **GaussianNB**, **BernoulliNB** and **MultinomialNB**.

But what's the difference between them? It comes down to what kind of data each one expects.

| Classifier | What it assumes | What it stores or is used for |
| --- | --- | --- |
| **GaussianNB** | Can be applied to any continuous data | Stores the average value as well as the standard deviation of each feature for each class |
| **BernoulliNB** | Assumes binary data | Mostly used in text data classification |
| **MultinomialNB** | Assumes count data (that is, each feature represents an integer count of something, like how often a word appears in a sentence) | Takes into account the average value of each feature for the class. Mostly used in text data classification |

The naive Bayes models share many strengths and weaknesses of the linear models. They are very fast to train and predict.

Linear models? We meet them properly in [[machine-learning/06-classical-ml/23-linear-models-1|Linear Models 1]]. For now: they predict from a weighted sum of the features, and like naive Bayes they are quick.

## The naive assumption, and when to use it
<!-- bite: 33fab239-45f7-436a-84e7-8e7eda1e4676 -->

Bayes' theorem is back from [[machine-learning/04-probability-and-statistics/03-bayes-theorem|Bayes' Theorem]]. In short: it turns "how likely is this evidence if the class is true?" into "how likely is the class, now that I've seen the evidence?"

Applies [[machine-learning/04-probability-and-statistics/03-bayes-theorem|Bayes' theorem]] with a "naive" assumption: that all features are independent given the class. That assumption is almost always false, yet the model works surprisingly well anyway — especially for **text classification** (spam filtering, sentiment):

```python
from sklearn.naive_bayes import MultinomialNB
MultinomialNB().fit(X_train, y_train)   # great for word-count / TF-IDF text features
```

But what does "independent" mean here? That once you know the class, knowing one feature tells you nothing extra about another. In real emails, "free" and "cash" clearly travel together, so the assumption is false, and the model still does well.

Extremely fast to train and predict, works with little data, and a strong baseline for text. Its probability estimates are poorly calibrated (the independence assumption), so trust the *ranking* more than the exact probabilities.

## Scoring a class by hand
<!-- bite: df86405f-7438-4b43-b0ff-244ae27a5895 -->

Bayes' theorem says $P(\text{class} \mid \text{evidence}) = \frac{P(\text{evidence} \mid \text{class}) \, P(\text{class})}{P(\text{evidence})}$. The bottom, $P(\text{evidence})$, is the same for every class, so to *compare* classes we can drop it. With the naive assumption, the evidence probability splits into one factor per feature:

$$
\text{score(class)} = P(\text{class}) \times P(x_1 \mid \text{class}) \times P(x_2 \mid \text{class}) \times \dots
$$

The class with the bigger score wins. To get a real probability back, divide each score by the total of all the scores.

For yes/no features (the BernoulliNB kind), a feature that is **present** uses $P(\text{feature} \mid \text{class})$, and a feature that is **absent** uses $1 - P(\text{feature} \mid \text{class})$.

## Seeing a score being built
<!-- bite: afeab60c-7c88-42e5-8582-cfad9a3115fb -->

![A naive Bayes score built stage by stage, with small made-up numbers. Both classes start at their prior, 0.5. Class A is multiplied by 0.8 for feature 1 and 0.5 for feature 2, giving 0.4 then 0.2. Class B is multiplied by 0.2 and 0.5, giving 0.1 then 0.05. The bigger score wins; dividing each by the total, 0.25, turns them into probabilities 0.8 and 0.2](../images/sweep-nb-score-chain.svg)

Small made-up numbers, one stage at a time. Each class starts at its prior and is multiplied by one factor per feature, so its bar shrinks: class A to 0.2, class B to 0.05. The bigger score wins, and dividing by the total, 0.25, gives probabilities 0.8 and 0.2.

Next: four worked examples on the same small spam dataset.

## The training counts
<!-- bite: b916c51b-da89-4bab-849a-752cfa1646d0 -->

The first row of the table below is the prior. But what is a prior? It's how common a class is before you look at the email at all.

Ten emails: 4 spam and 6 normal. For each one we note two yes/no features: does it have a link, and does it say "win"?

| | Spam (4) | Normal (6) |
|---|---|---|
| Prior | $\frac{4}{10} = 0.4$ | $\frac{6}{10} = 0.6$ |
| Has a link | 3 of 4, so $\frac{3}{4}$ | 2 of 6, so $\frac{2}{6}$ |
| Says "win" | 2 of 4, so $\frac{2}{4}$ | 1 of 6, so $\frac{1}{6}$ |

Counting these is all the training there is.

## Worked example 1: both clues present
<!-- bite: 3b657da8-92c3-4d27-a464-4ffe68fb2c77 -->

A new email has a link **and** says "win".

$$
\text{score(Spam)} = 0.4 \times \tfrac{3}{4} \times \tfrac{2}{4} = 0.15 \qquad \text{score(Normal)} = 0.6 \times \tfrac{2}{6} \times \tfrac{1}{6} \approx 0.033
$$

Spam wins. As a probability:

$$
P(\text{Spam} \mid \text{link, win}) = \frac{0.15}{0.15 + 0.033} \approx 0.818
$$

## Seeing example 1
<!-- bite: 2d6c3a63-978d-47b3-a2dd-ac107fbfd980 -->

Each row multiplies the prior by one factor per feature. The bars are the scores.

![Naive Bayes, an email with a link that says win: Spam scores 0.4 × 3/4 × 2/4 = 0.15 and Normal scores 0.6 × 2/6 × 1/6 ≈ 0.033, so spam wins with probability 0.818.](../images/nb1-ex1-both-clues.svg)

## Worked example 2: a clue that is missing
<!-- bite: 723a4f0c-0f81-44b5-817b-370aff35b668 -->

A new email has a link but does **not** say "win". The "win" factor becomes $1 - P(\text{win} \mid \text{class})$:

$$
\text{score(Spam)} = 0.4 \times \tfrac{3}{4} \times \left(1 - \tfrac{2}{4}\right) = 0.15 \qquad \text{score(Normal)} = 0.6 \times \tfrac{2}{6} \times \left(1 - \tfrac{1}{6}\right) \approx 0.167
$$

Now **Normal** wins, just: $\frac{0.167}{0.15 + 0.167} \approx 0.526$. Most normal emails don't say "win", so its absence is evidence for Normal. Leaving out the missing feature would wrongly give Spam.

## Seeing example 2
<!-- bite: fc337267-117c-4935-bb24-285835d1e7c8 -->

The only change from example 1 is the "win" factor, and it flips the answer.

![Naive Bayes, an email with a link that does not say win: Spam scores 0.4 × 3/4 × (1 − 2/4) = 0.15 and Normal scores 0.6 × 2/6 × (1 − 1/6) ≈ 0.167, so normal wins with probability 0.526.](../images/nb1-ex2-missing-clue.svg)

## Worked example 3: no clues at all
<!-- bite: 05ba9d4f-3225-4ef1-810b-ae134aca06d2 -->

A new email has no link and doesn't say "win". Both factors use $1 - P$:

$$
\text{score(Spam)} = 0.4 \times \tfrac{1}{4} \times \tfrac{2}{4} = 0.05 \qquad \text{score(Normal)} = 0.6 \times \tfrac{4}{6} \times \tfrac{5}{6} \approx 0.333
$$

Normal wins clearly: $\frac{0.333}{0.05 + 0.333} \approx 0.870$. Here the prior (0.6 against 0.4) and both absences all point the same way.

## Seeing example 3
<!-- bite: 93b9fbdb-e232-44ba-9935-43081c93a55e -->

Every factor leans Normal, so its bar is far longer.

![Naive Bayes, an email with no link and no win: Spam scores 0.4 × 1/4 × 2/4 = 0.05 and Normal scores 0.6 × 4/6 × 5/6 ≈ 0.333, so normal wins with probability 0.870.](../images/nb1-ex3-no-clues.svg)

## Worked example 4: the zero problem
<!-- bite: 1bdf9f9b-3c7f-42f9-a59d-560947bbb131 -->

Add a third feature: a `.exe` attachment. 2 of the 4 spam emails had one, and none of the 6 normal ones did. A new email has a link and a `.exe` file, but no "win":

$$
\text{score(Spam)} = 0.4 \times \tfrac{3}{4} \times \tfrac{2}{4} \times \tfrac{2}{4} = 0.075 \qquad \text{score(Normal)} = 0.6 \times \tfrac{2}{6} \times \tfrac{5}{6} \times \tfrac{0}{6} = 0
$$

One factor of $\frac{0}{6}$ makes the whole Normal score 0, so spam gets probability $\frac{0.075}{0.075 + 0} = 1$. The model is *certain*, just because 6 normal emails happened to have no `.exe`. That is too sure. [[machine-learning/06-classical-ml/19-naive-bayes-3|Naive Bayes 3]] fixes it by adding one to every count.

## Seeing example 4
<!-- bite: 847a700a-dfcd-48b0-9354-2a3a3d0f24b8 -->

The Normal row has a zero in it, so its bar vanishes.

![Naive Bayes, the zero problem: an email with a link and a .exe file but no win. Spam scores 0.4 × 3/4 × 2/4 × 2/4 = 0.075; Normal has never seen a .exe, so its factor is 0/6 and its whole score is 0, giving spam probability 1.](../images/nb1-ex4-zero.svg)

## Check your understanding
<!-- bite: 35e1a9fa-e459-4c05-8793-5d8be775d2b2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="07dfa2f6" -->
   Your features are word counts in emails (how often each word appears). Which naive Bayes classifier fits?

   - [ ] GaussianNB
   - [ ] BernoulliNB
   - [x] MultinomialNB

   <details><summary>Answer</summary>

   MultinomialNB, because it assumes count data.

   </details>

2. <!-- q: mcq id="d07db619" -->
   Your features are heights and weights in centimetres and kilograms. Which one fits?

   - [x] GaussianNB
   - [ ] BernoulliNB
   - [ ] MultinomialNB

   <details><summary>Answer</summary>

   GaussianNB, because it can be applied to any continuous data.

   </details>

3. <!-- q: gap id="d17da3fb" answers="bernoullinb|bernoulli" -->
   Fill in the gap. Each feature only says whether a word appears or not (0 or 1). The classifier that assumes binary data like this is ___.

   <details><summary>Answer</summary>

   BernoulliNB. Like MultinomialNB, it is mostly used for text classification.

   </details>

4. <!-- q: mcq id="23cff539" -->
   Naive Bayes gives an email "0.97 spam". How far should you trust that exact number?

   - [ ] Fully, it is a calibrated probability
   - [x] Trust the ranking more than the exact probability

   <details><summary>Answer</summary>

   Trust the ranking. Because the independence assumption is false, the probability estimates are poorly calibrated, even though the classifications are often good.

   </details>

5. <!-- q: open id="82c46fbe" -->
   What is "naive" about naive Bayes?

   <details><summary>Answer</summary>

   It assumes every feature is independent of the others once we know the class. That is almost never fully true, yet the model still works well, especially for text.

   </details>

## Check your understanding: worked problems
<!-- bite: 2d6cf2c8-d510-4ae9-8a04-dc255902c2b2 -->

Work each one out on paper first, then answer.

1. <!-- q: exact id="2c9e5f10" answer="0.8" accept="4/5|80%" -->
   Half of all emails are spam. A link appears in 80% of spam and 20% of normal emails. An email has a link. Using naive Bayes with this one feature, what is the probability it is spam?

   <details><summary>Answer</summary>

   0.8. Spam: $0.5 \times 0.8 = 0.4$. Normal: $0.5 \times 0.2 = 0.1$. $\frac{0.4}{0.4 + 0.1} = 0.8$.

   </details>

2. <!-- q: exact id="b6f1a3e8" answer="0.865385" sigfigs="2" -->
   $P(\text{Spam}) = 0.3$ and $P(\text{Normal}) = 0.7$. Feature A appears in 60% of spam and 20% of normal emails. Feature B appears in 50% of spam and 10% of normal emails. An email has both A and B. What is the probability it is spam?

   <details><summary>Answer</summary>

   About 0.87. Spam: $0.3 \times 0.6 \times 0.5 = 0.09$. Normal: $0.7 \times 0.2 \times 0.1 = 0.014$. $\frac{0.09}{0.09 + 0.014} \approx 0.865$.

   </details>

3. <!-- q: mcq id="7d40e2b9" -->
   $P(\text{Spam}) = 0.3$ and $P(\text{Normal}) = 0.7$. Feature A appears in 60% of spam and 20% of normal emails. Feature B appears in 50% of spam and 10% of normal emails. An email has A but **not** B. Which class wins?

   - [ ] Spam
   - [x] Normal

   <details><summary>Answer</summary>

   Normal. Spam: $0.3 \times 0.6 \times (1 - 0.5) = 0.09$. Normal: $0.7 \times 0.2 \times (1 - 0.1) = 0.126$. Normal wins, with probability $\frac{0.126}{0.216} \approx 0.58$.

   </details>

4. <!-- q: mcq id="e8a25c47" -->
   In training, the word "invoice" appeared in 3 of 5 normal emails and 0 of 5 spam emails, and no smoothing is used. A new email contains "invoice" plus three words that are very common in spam. What does naive Bayes say?

   - [ ] Spam, because three clues beat one
   - [x] Normal, with probability 1, because the spam score is 0
   - [ ] A tie

   <details><summary>Answer</summary>

   Normal, with probability 1. $P(\text{invoice} \mid \text{Spam}) = \frac{0}{5} = 0$ makes the whole spam score 0, whatever the other words say. This is the zero problem that add-one smoothing fixes.

   </details>

5. <!-- q: exact id="31f8b6d2" answer="0.25" accept="1/4" -->
   A naive Bayes model gives an email the scores 0.02 for Spam and 0.06 for Normal. What is the probability that it is spam?

   <details><summary>Answer</summary>

   0.25. $\frac{0.02}{0.02 + 0.06} = \frac{0.02}{0.08} = 0.25$.

   </details>

## Before moving on
<!-- bite: e489fc59-53e0-4004-a62e-faadcb69c7fa -->

Naive Bayes learns per-class statistics from each feature on its own, which makes it very fast to train and predict. GaussianNB is for continuous data, BernoulliNB for binary data and MultinomialNB for counts.

**Next:** [[machine-learning/06-classical-ml/18-naive-bayes-2|Naive Bayes 2]]. You know MultinomialNB is the one for word counts. Parts 2 to 4 open it up and build a spam filter with it, by hand and then in code.

## About this lesson
<!-- bite: a3a71c10-1d13-47cb-9e53-b4b8262ed090 -->

**Level:** Intermediate. Part 1 of 4 on naive Bayes. **Covers:** why naive Bayes is efficient, the three scikit-learn naive Bayes classifiers, the independence assumption, and four worked classifications by hand from yes/no features (both clues, a missing clue, no clues, the zero problem). **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. Their numbers are asserted by `scripts/diagrams/ml_more_examples_2.py`.
