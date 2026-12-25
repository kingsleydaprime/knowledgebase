---
id: 66c7892a-cea6-4013-b8b5-900e6270095c
---

# Introduction to Data Science

**Data science is using data, statistics and simple models to answer real questions, so people can make better decisions and know how sure we can be.**

## Before you start
<!-- bite: 20883b3c-a5f5-4306-85d7-09dabb4a5bbe -->

This subject stands on foundations built elsewhere. Its probability and statistics basis is [[machine-learning/04-probability-and-statistics/index|Probability and Statistics]] in Machine Learning, and its Python data stack is that subject's [[machine-learning/02-python-and-data-tools/index|Python and Data Tools]]. Neither must be mastered before [[data-science/01-the-data-scientist-role|lesson 01]], which is about the role, but either may be worth returning to when a later lesson uses it. Nothing needs installing here.

Before [[data-science/01-the-data-scientist-role|lesson 01]], have one question in mind that data could genuinely settle: whether a change worked, why customers left, what is likely next. You need neither data nor method here. A real question lets each later topic be tested against honest answering.

By the end of this lesson you can:

- say in your own words what data science is for;
- say how a data scientist differs from an analyst and a machine-learning engineer;
- name the route and what it borrows elsewhere;
- say what you will have done, and what to have ready before [[data-science/01-the-data-scientist-role|lesson 01]].

## What data science is
<!-- bite: 77f89e73-5b2a-43c6-bf63-8d5c62f64c5e -->

The subject exists because many questions are not settled by looking at a total. Something changed, a subgroup behaved differently, two things moved together, or an average hides the people who matter. Answering well enough to act needs statistics, exploration and, for causal claims, experimental or careful observational reasoning.

Its distinctive pillars are statistics, exploratory analysis, visualisation, experimentation and causal inference. Shared modelling is cross-linked from [[machine-learning/index|Machine Learning]] rather than duplicated, because a data scientist uses simpler models mainly for insight.

That is the boundary with neighbours. The analyst mainly describes what happened and turns stored data into decisions. The machine-learning engineer trains a model and ships it as reliable software. The data scientist's deliverable is usually an answer, recommendation or communicated finding, with an honest statement of uncertainty.

## Think of it like this
<!-- bite: dc8ec85b-2fae-4371-a2a9-59f662cbb5de -->

Think of a careful investigator with a notebook. They begin with a sharp question, gather evidence wider than the first striking clue, test a favoured explanation against awkward facts, and report not only the conclusion but how much weight it can bear.

Data science shares that discipline. A pattern in a spreadsheet is a clue, not yet an answer. The work is to frame the question, explore without fooling yourself, choose a method strong enough for the claim, and communicate both finding and uncertainty.

The analogy stops at repeatability. A case is usually closed once; business data keeps arriving, samples can be biased by who was recorded, and last quarter's answer may not survive new conditions. Investigators also rarely get a controlled experiment on demand, which is why experimentation and causal reasoning occupy the later route.

## What you'll learn in this subject
<!-- bite: a4c7517e-a93e-44e0-ad63-5cab919d3def -->

Read in order, from the role into honest summarising, judging whether results are real, understanding before modelling, showing without misleading, experimenting, and separating cause from coincidence.

- **The Data Scientist Role** — beside analyst and machine-learning engineer, the analytics spectrum, the workflow, and communication.
- **Descriptive Statistics** — tendency, dispersion, shape and correlation, summarising data honestly.
- **Inferential Statistics** — sampling, intervals, hypothesis testing and p-values, judging whether a result is real.
- **Exploratory Data Analysis** — understanding data systematically before modelling it.
- **Data Visualization** — the right chart, libraries and business-intelligence tools, without misleading.
- **Experimentation & A/B Testing** — experiments that give trustworthy answers.
- **Causal Inference & Econometrics** — causation versus correlation, confounding, inference by regression, and time series.

Beyond its own lessons, it links out to probability foundations, to working with data, and to classical models used for insight rather than deployment. By the end you will frame answerable questions, summarise and explore honestly, judge noise against reality, test causation, and present answers with uncertainty intact.

## Check your understanding
<!-- bite: 7e05c33b-9ea7-497f-bcaf-74379b8ea734 -->

Try each one before you open the answer.

1. <!-- q: mcq id="fcc00724" -->
   Two numbers rose together last month and a team wants to announce that one caused the other. What must happen before that claim is earned?
   - [x] Checking whether the result is real and whether cause is separated from coincidence
   - [ ] Publishing the chart, because two rising lines are proof enough
   - [ ] Shipping a production model, because the pattern is strong
   - [ ] Asking a dashboard for the same totals again

   <details><summary>Answer</summary>

   Checking reality and causation. A pattern is a clue, not an answer; experiments or causal reasoning must come before claiming one thing caused another.

   </details>

2. <!-- q: open id="5d34d3f3" -->
   In your own words, what does a data scientist usually produce, and how does that differ from what a machine-learning engineer produces?

   <details><summary>Answer</summary>

   Model answer: a data scientist usually produces an answer, recommendation or communicated finding, often with uncertainty stated. A machine-learning engineer produces a trained model running reliably in a real product. The deliverable differs.

   </details>

3. <!-- q: gap id="f9987cd6" answers="causal|causation" -->
   Exploratory analysis helps you understand data before modelling it, while ___ inference is concerned with whether one thing actually caused another.

   <details><summary>Answer</summary>

   Causal. Correlation describes numbers moving together; causal inference asks whether one produced the other.

   </details>

## Before moving on
<!-- bite: ea96b08f-b24d-4a39-84a4-1d7c6dd7924c -->

This subject answers real questions from data with statistical honesty: frame, summarise and explore, judge reality, experiment where cause matters, and communicate with uncertainty. Shared modelling and maths foundations are borrowed from machine learning.

**Done when** you can summarise in your own words what data science is for, name its pillars and route, and say what you will have done. Have ready before [[data-science/01-the-data-scientist-role|lesson 01]]: awareness of the borrowed foundations, and one real question data might settle.

**Next:** [[data-science/01-the-data-scientist-role|The Data Scientist Role]] — the scientist beside the analyst and the machine-learning engineer, and why communication is half the job.

## Related
<!-- bite: 6fce5903-6af7-400e-8a68-2ac33972b491 -->

- [[data-science/index|Data Science]] — the subject index, with reading order and what the track borrows elsewhere.
- [[data-science/01-the-data-scientist-role|The Data Scientist Role]] — [[data-science/01-the-data-scientist-role|lesson 01]], where role, spectrum and workflow are taught properly.

## About this lesson
<!-- bite: 17b45905-0b5b-4a83-b9f3-95268713c942 -->

**Level:** Beginner at the start of the route. **Covers:** what this subject is about, its pillars of statistics, exploration, visualisation, experimentation and causal inference, and what it borrows from machine learning. **Sources:** the Data Science subject index and [[data-science/01-the-data-scientist-role|lesson 01]].
