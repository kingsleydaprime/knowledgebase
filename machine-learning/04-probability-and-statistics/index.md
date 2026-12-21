# 04 — Probability and Statistics

**This section is the probability and statistics machine learning uses: distributions, averages and spread, and Bayes' theorem.** It comes just before [[machine-learning/06-classical-ml/index|Classical ML]] because naive Bayes, Bayesian networks and the statistical classifiers there are built on it.

Probability and statistics give machine learning the vocabulary for **uncertainty** — which matters because almost nothing a model outputs is a certainty. An LLM doesn't pick "the" next word, it picks from a probability distribution over possible next words; a classifier doesn't say "this is a cat," it says "97% cat."

## What you'll be able to do

By the end of this section you will be able to:

- describe a distribution and tell discrete from continuous ones;
- work out a mean and a variance, and say why both matter when judging a model;
- use conditional probability and Bayes' theorem to turn evidence into a belief;
- explain why cross-entropy loss and LLM sampling are probability in action.

## Reading order
1. [[01-distributions|01 — Probability Distributions]] — the normal distribution, discrete vs continuous, how LLM token sampling works
2. [[02-expectation-and-variance|02 — Expectation and Variance]] — mean and spread, why both matter for evaluating a model honestly
3. [[03-bayes-theorem|03 — Conditional Probability & Bayes' Theorem]] — conditional probability, and flipping "evidence given hypothesis" into "hypothesis given evidence"

## Why loss functions are built on probability

Training a classifier usually means training it to output something that behaves like a probability distribution over possible classes (summing to 1 across all classes — see [[01-distributions|distributions]]). The standard loss function for this, **cross-entropy loss**, comes directly from probability theory: it measures how far the model's predicted probability distribution is from the true one (which puts 100% on the correct answer). "Minimize cross-entropy loss" is literally "make the model's probability estimates as close to certain-and-correct as possible" — the gradient descent machine in [[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization|optimization]] grinds toward this using the derivatives covered in the calculus notes.

## Why LLM output looks the way it does

Every token an LLM generates comes from a probability distribution over its entire vocabulary (see [[01-distributions|distributions]]) — the model computes "given everything so far, how likely is each possible next token," and a sampling strategy picks one. This is why the same prompt can give different outputs on different runs, and why "temperature" changes how random vs. predictable the output feels.

## Gotchas

- A model reporting "97% confidence" is reporting its *own* estimated probability, which is not the same as it actually being right 97% of the time — see the calibration gotcha in [[02-expectation-and-variance|expectation-and-variance]].
- Average performance hides variance — see [[02-expectation-and-variance|expectation-and-variance]] for why the mean alone can hide a model that's usually great but occasionally catastrophic.

## Related
[[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization|Optimization]] — loss functions are built on these ideas

- [[ai-engineering/02-how-llms-work/index|How LLMs Work]] — token sampling is exactly a probability distribution in action

[[machine-learning/01-foundations-of-ml/02-what-is-a-model|What Is a Model]]

[[mathematics/05-probability-statistics/index|Mathematics: Probability and Statistics]] — the same topics in much more depth

## About this section

- **Level:** beginner to intermediate; Bayes' theorem is intermediate.
- **Sources:** the roadmap.sh machine-learning roadmap; the fuller treatment is in Mathematics: Probability and Statistics.
- **Not covered yet:** inferential statistics (hypothesis testing, confidence intervals).
