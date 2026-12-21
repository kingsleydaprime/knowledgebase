# Data Science

## What data science is

**Data science is using data, statistics and simple models to answer real questions, so people can make better decisions.**

A data scientist asks a question, explores the data, runs experiments, and explains what the answer is and how sure we can be. Where the [[machine-learning/index|ML engineer]] ships a model as software and the [[ai-engineering/index|AI engineer]] builds on models someone else trained, the data scientist usually delivers an answer, a recommendation or a finding.

The maths it stands on is in [[machine-learning/04-probability-and-statistics/index|Machine Learning's probability and statistics section]], and so is the Python data stack (NumPy, pandas). Much of the modelling is in the [[machine-learning/index|machine learning subject]] and [[machine-learning/02-python-and-data-tools/index|Python and data tools]], so this subject teaches what is special to data science (statistics, exploring data, charts, experiments, cause and effect) and links to the shared parts instead of repeating them.

## Three subjects, three jobs

Data science, machine learning and AI engineering used to be one subject called "AI & ML". They are three jobs that share some basics, so each is its own subject now.

| Subject | The question it answers | What you produce | Do you train models? |
|---|---|---|---|
| [[data-science/index\|Data Science]] | "What does the data tell us?" | an answer or insight, often a report | sometimes, mostly simpler models |
| [[machine-learning/index\|Machine Learning]] | "How do we build a model and run it reliably in a real product?" | a trained model running as software | **yes** |
| [[ai-engineering/index\|AI Engineering]] | "How do we build a product on top of models others have trained?" | an app that uses models like Claude or GPT | **no**, you use existing ones |

## By the end you'll be able to

- summarise a dataset with averages, spread, shape and correlation;
- build a confidence interval, run a hypothesis test and read a p-value correctly;
- explore a new dataset step by step before modelling it;
- pick the right chart and show data without misleading anyone;
- design an A/B test whose answer you can trust;
- tell correlation from causation and spot a confounder.

## Lessons

0. [[data-science/00-introduction|00 — Introduction to Data Science]]: what this subject is about, what is special to data science, what it borrows from machine learning, and what to have ready before lesson 01.
1. [[data-science/01-the-data-scientist-role|01 — The Data Scientist Role]]: data scientist versus ML engineer versus analyst, the range from describing what happened to recommending what to do, the workflow, and why explaining results is half the job.
2. [[data-science/02-descriptive-statistics|02 — Descriptive Statistics]]: averages, spread, the shape of a distribution and correlation, used to summarise data honestly.
3. [[data-science/03-inferential-statistics|03 — Inferential Statistics]]: sampling, the central limit theorem, confidence intervals, hypothesis tests, p-values and the common tests.
4. [[data-science/04-exploratory-data-analysis|04 — Exploratory Data Analysis]]: a step-by-step way to understand data before you model it.
5. [[data-science/05-data-visualization|05 — Data Visualization]]: choosing the right chart, the libraries and BI tools, and showing data without misleading.
6. [[data-science/06-experimentation-and-ab-testing|06 — Experimentation and A/B Testing]]: designing experiments that give answers you can trust.
7. [[data-science/07-causal-inference-and-econometrics|07 — Causal Inference and Econometrics]]: correlation versus causation, confounders, regression used to explain rather than predict, and time series.

## What it draws on elsewhere

- [[machine-learning/04-probability-and-statistics/index|Probability & Statistics (foundations)]] — the probability these lessons build on
- [[machine-learning/03-working-with-data/index|Working with Data]] — cleaning and reshaping data, shared with machine learning
- [[machine-learning/06-classical-ml/index|Classical ML]] — the models a data scientist uses, here to understand data rather than to deploy
- [[machine-learning/01-foundations-of-ml/09-the-ml-toolkit/index|The ML Toolkit]] — Python, pandas and scikit-learn (data scientists also often use **R** for statistics)

## About this subject

- **Level:** beginner to advanced. Lessons 00–02 are for beginners; causal inference (07) is the hardest.
- **Before you start:** basic Python, and the probability in Probability & Statistics (above).
- **Source:** the [roadmap.sh AI and data scientist roadmap](https://roadmap.sh/ai-data-scientist).

## Related
- [[machine-learning/index|Machine Learning]] · [[ai-engineering/index|AI Engineering]] — the two sibling subjects
- [[machine-learning/04-probability-and-statistics/index|Machine Learning: Probability and Statistics]] and [[machine-learning/02-python-and-data-tools/index|Python and Data Tools]] — the maths and Python tools this subject uses
- [[data-science/projects|Projects]]
