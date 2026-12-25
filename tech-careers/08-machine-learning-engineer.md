---
id: 88ccb67d-beb7-4211-9f12-a6d9adbf73cc
---

# Machine Learning Engineer

**A machine learning engineer builds models that learn from data (to spot fraud, recommend a product, read a scan, translate a sentence) and then puts them into real products, where they run reliably for millions of users.**

## Before you start
<!-- bite: e52cfc55-89ad-4a07-8a22-563faea1f1dd -->

You've read [[tech-careers/06-data-scientist|Data Scientist]] and [[tech-careers/07-data-engineer|Data Engineer]].

After this lesson you will be able to:

- describe a machine learning engineer's normal day, and how the job differs from a data scientist's and an AI engineer's;
- say what the hiring numbers show, and why the job often asks for a master's;
- list the skills and maths the job needs, in order, with the vault's subjects for each;
- describe the project that proves you can do the job;
- say how Nigerians get into machine learning engineering.

## What a machine learning engineer is
<!-- bite: b6f4ebf8-aecb-4c95-8f3f-3e1d7d363dcb -->

When your bank flags a payment as fraud, a trained model made that call. Machine learning engineers build those models. What does it take?

Compare the neighbours:

- A **data scientist** ([[tech-careers/06-data-scientist|lesson 06]]) uses models to *understand* something and help people decide.
- A **machine learning engineer** *builds and ships* models that make decisions inside a product, every second.
- An **AI engineer** ([[tech-careers/09-ai-engineer|lesson 09]]) mostly *uses* models someone else trained, like the big language models, and builds products on top.

## Think of it like this
<!-- bite: 85e44176-858d-4681-8f86-2cb9edce9fbb -->

Think of training a new staff member at a bank to spot fake cheques. You show them thousands of real and fake cheques (the training data), test them on cheques they've never seen (evaluation), and only then put them on the counter (deployment). Then you keep checking: when fraudsters change tactics, the staff member needs retraining.

A machine learning engineer does all of that, for a model instead of a person.

Where the picture stops working: a person can explain why they thought a cheque was fake. Many models can't, which is part of why evaluation is so careful.

## Terms used in this lesson
<!-- bite: 86f81a89-18ae-4880-90c7-6a964e0c5055 -->

1. **Model**: A model is a program whose behaviour was learned from examples rather than written as rules by a person.
2. **Training**: Training is showing a model lots of examples so it adjusts itself to get the answers right.
3. **Evaluation**: Evaluation is testing a trained model on data it has never seen, to find out how good it really is.
4. **Deep learning**: Deep learning is machine learning with large neural networks, behind image recognition, speech and language models.
5. **GPU**: A GPU is a chip that does thousands of calculations at once, which is what training big models needs.

## 1. A normal day
<!-- bite: 15cdc9c1-2fea-4f95-ad1c-c01b808be8eb -->

![One normal day for a machine learning engineer: stand-up, preparing training data, launching and watching a training run, evaluating the model, shipping it behind an API](images/tc-ml-day.svg)

1. **9:00, stand-up.**
2. **9:30, prepare the training data**: new fraud cases from last month, labelled and checked for mistakes.
3. **11:00, launch a training run** on GPUs. It runs for hours; keep an eye on it.
4. **13:00, evaluate**: is the new model *really* better than the one in production? On which kinds of payment is it worse?
5. **15:00, ship it** behind an API, first to a small share of traffic, watching closely.

## 1. A normal day: what it tells you
<!-- bite: 549f735c-da82-4b9d-bde3-d4d26bd6626d -->

The model itself is one part. **Data, evaluation and serving** are most of the work, and they're where models fail in real life. That's why employers want engineers, not just people who can train a model in a notebook.

## 2. Where it's heading: strong, but not 2022
<!-- bite: 6755731c-1a5b-4e74-ae67-c814710fb661 -->

Indeed Hiring Lab compared US machine learning engineer adverts in early 2025 with two earlier points:

![Indeed Hiring Lab: US machine learning engineer postings in early 2025 were 59% above early 2020 but 47% below their early 2022 peak](images/tc-ml-indeed.svg)

- **59% above** early 2020, at a time when most tech titles were *below* it ([[tech-careers/03-frontend-developer-and-design-engineer|lesson 03]]'s chart: software engineers −49%).
- **47% below** the early-2022 peak, when everyone was hiring.

So the job is still in demand, much more than most of tech, but it's no longer the hiring frenzy of 2022.

## 2. Where it's heading: AI engineer is number one
<!-- bite: 4f891c56-56bd-45e2-be38-afddfb1e32e0 -->

LinkedIn's *Jobs on the Rise 2026* says **AI engineer**, the title it uses for machine learning engineers too, is the **#1 fastest-growing job in the US**, for the second year running.

![PwC Global AI Jobs Barometer: workers with AI skills were paid 25% more than others in the same job in the 2024 edition, 56% more in the 2025 edition](images/tc-ai-premium.svg)

And AI skills pay: PwC found workers with AI skills earned **56%** more than others in the same job ([[tech-careers/01-how-to-choose-a-tech-career|lesson 01]]).

## 2. Where it's heading: why a master's helps
<!-- bite: c71fbc11-4bf7-46db-b4d4-9fac37fc3be0 -->

The US Bureau of Labor Statistics puts the research end of this work under **computer and information research scientists**: projected to grow **22%** from 2025 to 2035, with a typical entry point of a **master's degree**.

That's why many machine learning jobs ask for a master's or PhD: the maths is heavy, and the competition is stiff. But plenty of machine learning engineers got in another way: as software engineers who moved across, proving the skill with projects (section 4).

## 3. What you need to know
<!-- bite: b7a200a2-09ac-4290-a193-a452f8e4f6f6 -->

![The route through the vault for machine learning engineering: Python and the maths, ML foundations and data, evaluation and classical ML, deep learning, building and fine-tuning, then MLOps](images/tc-ml-route.svg)

Learn them in the order the picture shows; the next part lists each one with its subject.

## 3. What you need to know, in order
<!-- bite: 56e8a04c-c11e-42cd-8281-8ec8ca7dae90 -->

1. [[programming-fundamentals/index|Programming Fundamentals]] (Python), [[git/index|Git]], and the maths: [[mathematics/04-linear-algebra/index|linear algebra]], [[mathematics/06-calculus/02-calculus-1/01-preview/01-preview|calculus]], [[mathematics/05-probability-statistics/index|probability and statistics]].
2. [[machine-learning/01-foundations-of-ml/index|ML foundations]], [[machine-learning/02-python-and-data-tools/index|Python and data tools]], [[machine-learning/03-working-with-data/index|working with data]].
3. [[machine-learning/05-model-evaluation/index|Model evaluation]] and [[machine-learning/06-classical-ml/index|classical ML]].
4. [[machine-learning/07-linear-algebra-calculus-and-optimisation/index|The maths of learning]], then [[machine-learning/08-deep-learning/index|deep learning]], [[machine-learning/09-computer-vision/index|computer vision]] and [[machine-learning/10-sequence-models-and-nlp/index|sequence models and NLP]].
5. [[machine-learning/12-building-and-fine-tuning/index|Building and fine-tuning models]].
6. [[machine-learning/13-mlops/index|MLOps]]: serving and monitoring models in production ([[tech-careers/10-ai-infrastructure-engineer|lesson 10]] goes deeper).

## 4. How people get in
<!-- bite: abc708c3-143d-492d-8039-c00b79806436 -->

**Three routes** ([[tech-careers/01-how-to-choose-a-tech-career|lesson 01]]'s picture):

1. **Master's or PhD** in machine learning, computer science, statistics or a related field. The most common route for research-heavy roles.
2. **Software engineer first** ([[tech-careers/02-software-engineer|lesson 02]]), then move across inside a company that does ML. Often the most practical route.
3. **Data scientist first** ([[tech-careers/06-data-scientist|lesson 06]]), adding engineering: production code, serving, monitoring.

## 4. How people get in: the proof project
<!-- bite: a107f0b2-1520-48ef-9b3f-a60b85607c33 -->

**The proof project:** one model, trained by you on real data, **serving real predictions** behind an API. It should:

1. solve a real problem (detecting fake product reviews, or reading a handwritten form);
2. be compared honestly against a simple baseline: is the fancy model really better?
3. show where it fails, not just its best score;
4. run behind an API with a small web page to try it;
5. be monitored: log its predictions and notice if they drift.

The vault's [[machine-learning/projects|Machine Learning projects]] and [[machine-learning/interview/index|ML interview prep]] give you smaller builds and the questions interviews ask (statistics, evaluation, "how would you build X?").

## 5. The Nigerian angle
<!-- bite: e7b677de-a813-4ec1-a252-bb1572f29cab -->

**Local jobs** are fewer than in software, and mostly in banks and fintechs (fraud and credit scoring), telecoms (predicting which customers will leave) and a few AI start-ups. Credit scoring for people with no credit history is a real Nigerian problem that machine learning helps with.

**Remote jobs and research**: much of this work is done remotely or abroad. Many Nigerians go the master's route abroad, or join global research communities. Nigerian-language AI (Yoruba, Hausa, Igbo, Pidgin) is a real research gap where local knowledge is an advantage.

We haven't found a reliable, recent source for Nigerian machine learning salaries, so this lesson doesn't quote one.

## Common pitfalls
<!-- bite: d8d07b62-9435-49bf-b3b9-a508fa13e338 -->

1. **Skipping the maths.** You can use a library without it, but you can't debug a model that fails strangely. Learn the linear algebra and probability.
2. **Only chasing scores.** A model that's 99% accurate on a tidy dataset and fails on real users is worthless. Evaluate honestly.
3. **Notebooks forever.** Employers want models that run in production. Learn to ship.
4. **Confusing it with AI engineering.** Training models and building products on top of other people's models are different jobs. Know which one you want ([[tech-careers/09-ai-engineer|lesson 09]]).

## Check your understanding
<!-- bite: 30bd691f-a708-4af9-8aa1-198e7031934e -->

1. <!-- q: mcq id="e684e6a2" -->
   Which of these is a machine learning engineer's job, not a data scientist's or an AI engineer's?

   - [ ] analysing why customers left last quarter, for a report
   - [x] training a fraud-detection model and running it inside the payment system
   - [ ] building a chatbot on top of a ready-made language model
   - [ ] presenting an A/B test result to managers

   <details><summary>Answer</summary>

   Training a model and running it inside a product. The report and the A/B test are data science; the chatbot on a ready-made model is AI engineering.

   </details>

2. <!-- q: mcq id="65c87682" -->
   Indeed found US machine learning engineer adverts in early 2025 were 59% above early 2020 and 47% below their early-2022 peak. Which describes the job best?

   - [ ] shrinking below pre-pandemic levels
   - [x] still well above pre-pandemic levels, but off its 2022 peak
   - [ ] at its highest ever
   - [ ] unchanged since 2020

   <details><summary>Answer</summary>

   Still well above 2020, unlike most tech titles, but well below the 2022 hiring peak.

   </details>

## Check your understanding: more questions
<!-- bite: 95cdbd4f-2ff8-4694-b79a-d4f416ef0308 -->

1. <!-- q: exact id="d9217b6f" answer="22" accept="22%" -->
   The US Bureau of Labor Statistics projects computer and information research scientist jobs to grow 22% from 2025 to 2035, with a master's degree the typical entry point. By what percentage? (Type the number.)

   <details><summary>Answer</summary>

   22%.

   </details>

2. <!-- q: open id="21a1e65d" -->
   Your new fraud model scores 97% accuracy. The old model scored 96%. What should you check before shipping it?

   <details><summary>Answer</summary>

   Whether it's better on unseen, recent data and not just on the test set; where it's worse (which kinds of payment); how many real frauds it misses and how many good payments it blocks; then ship it to a small share of traffic first and watch.

   </details>

3. <!-- q: open id="f031bf7b" -->
   Name the three routes into machine learning engineering from this lesson.

   <details><summary>Answer</summary>

   A master's or PhD; software engineer first, then move across; data scientist first, adding engineering.

   </details>

## Before moving on
<!-- bite: dc577052-a1df-4747-84c3-3873021fa3e4 -->

You can tell a machine learning engineer apart from a data scientist and an AI engineer, describe their day, explain what the hiring numbers show and why a master's helps, list the route through the vault, and describe a proof project.

**Next:** [[tech-careers/09-ai-engineer|AI Engineer]]: building products on top of models someone else trained.

## About this lesson
<!-- bite: 26c677af-a272-493d-88c6-587c9bf6eb1b -->

- **Level:** beginner. Part of [[tech-careers/index|Tech Careers]].
- **Sources:** Indeed Hiring Lab, Brendon Bernard, [*The US Tech Hiring Freeze Continues*](https://www.hiringlab.org/2025/07/30/the-us-tech-hiring-freeze-continues/), 30 July 2025 (machine learning engineer postings +59% from early 2020, −47% from the early-2022 peak). LinkedIn, [*A New World of Work*](https://news.linkedin.com/2026/2026-Davos-Press-Release), 14 January 2026 ("AI Engineer remains the #1 U.S. role for the second year running"; Jobs on the Rise data covers jobs started January 2023 to July 2025). PwC, Global AI Jobs Barometer 2025 (56% wage premium; see [[tech-careers/01-how-to-choose-a-tech-career|lesson 01]]). US Bureau of Labor Statistics, [*Occupational Outlook Handbook*: Computer and Information Research Scientists](https://www.bls.gov/ooh/computer-and-information-technology/computer-and-information-research-scientists.htm), 2025–35 edition (22% growth, master's degree typical). Checked 2026-12-09.
- **Not checked:** Nigerian salary figures; none quoted. Big salary figures for top AI labs circulate widely; none we found came from a checkable source, so none are quoted.
- **Pictures:** made by `scripts/diagrams/careers.py`; the normal day is an illustration, not survey data.
- **Written:** 2026-12-09. Reported, not lived.
